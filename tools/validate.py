#!/usr/bin/env python3
"""Pure-stdlib validator for colabfold-chronicle."""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any

from chron_common import (
    CHRON_ROOT,
    DATE_OR_TS_RE,
    ID_RE,
    INLINE_LINK_RE,
    LIT_DIR,
    RFC3339_UTC_RE,
    STATE_DIR,
    ExternalResolver,
    find_prose_double_hyphen,
    load_events_with_sources,
    load_ids_lock,
    load_metrics_with_sources,
    load_personas,
    load_repo_records,
    loads_strict_json,
    sanitize_untrusted,
    scan_export_leaks,
    scan_public_leaks,
)

EVENT_KINDS = {
    "breakthrough",
    "merge",
    "negative",
    "retraction",
    "controversy",
    "rollover",
    "rule_change",
    "infra",
    "coordination",
}
TS_PREC = {"second", "minute", "day"}
CONFIDENCE = {"documented", "inferred", "contested"}
TAINT = {"internal", "untrusted_public"}
DOC_STATUS = {"draft", "fact_checked", "published_local"}
DISPATCH_KINDS = {"breaking", "window_report", "deep_analysis", "column", "editorial", "interview"}

_WIN_CITE_RE = re.compile(r"\[\[[a-z0-9_-]+:[^\]]+\]\]")
_WIN_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_WIN_INLINE_CODE_RE = re.compile(r"`[^`]*`")
_WIN_LEDGER_HDR_RE = re.compile(r"^##\s+Technical Ledger\b", flags=re.IGNORECASE)
_WIN_H2_RE = re.compile(r"^##\s+")
_WIN_LIST_RE = re.compile(r"^(?:[-*]|\d+\.)\s+")
_RAW_SHA_RE = re.compile(r"\b(?=[0-9a-f]*[a-f])(?=[0-9a-f]*[0-9])[0-9a-f]{7,40}\b")
_REFNOTE_HDR_RE = re.compile(r"^>\s*\*\*Reference note:\*\*")
_DRAFT_EXCLUDED_RE = re.compile(
    r"\b(?:pmx06|ChocoParrot|Chokyotager|aozalevsky|Arthur\s+Zalevsky|Radoslav|Sanjyot|"
    r"xnihil0zer0|Discord|s2-m|yoakiyama|MatthewCaponi|Qrouger|andorfc|Sergey|MASON|Co-Authored-By)\b"
    r"|Danial\s+\[GPU\]",
    re.IGNORECASE,
)
_DRAFT_NUM_BT_RE = re.compile(r"`([^`\n]+)`")


def _lint_interview_refnote_shas(body: str, rel: str) -> list[str]:
    """Warn on raw commit SHAs inside Chronicle-authored interview Reference note strips."""
    out: list[str] = []
    for raw in body.splitlines():
        if not _REFNOTE_HDR_RE.match(raw.strip()):
            continue
        cleaned = _WIN_CITE_RE.sub(" ", raw)
        for m in _RAW_SHA_RE.finditer(cleaned):
            out.append(f"lint {rel}: interview Reference note contains raw commit SHA '{m.group(0)}'")
    return out


def _is_plain_num_backtick(tok: str) -> bool:
    t = tok.strip()
    if not t or any(ch in t for ch in ("_", "=", "/", ":", "~")):
        return False
    if re.fullmatch(r"[0-9a-f]{7,64}", t):
        return False
    if re.fullmatch(r"[+-]?[\d,.]+%?(?:[xX]|ms|µs|s|h|d|t|p|pp|Å|mÅ|B|KiB|MiB|GiB|GB|MB|W|MHz|K)?", t):
        return True
    if "%" in t and any(ch.isdigit() for ch in t) and not t.startswith("-"):
        return True
    if "->" in t and any(ch.isdigit() for ch in t):
        return True
    return False


def lint_draft_dispatch(draft_path: Path, root: Path) -> tuple[list[str], list[str]]:
    """Deterministic pre-Caliper checks on a standalone draft dispatch Markdown file."""
    errors: list[str] = []
    warnings: list[str] = []
    raw_text = draft_path.read_text(encoding="utf-8")
    if not raw_text.startswith("---\n"):
        return ([f"{draft_path}: missing JSON frontmatter opener '---'"], [])
    parts = raw_text.split("---\n", 2)
    if len(parts) < 3:
        return ([f"{draft_path}: missing JSON frontmatter closer '---'"], [])
    try:
        meta = loads_strict_json(parts[1])
    except Exception as exc:
        return ([f"{draft_path}: invalid frontmatter JSON: {exc}"], [])
    if not isinstance(meta, dict):
        return ([f"{draft_path}: frontmatter must be a JSON object"], [])
    body = parts[2]
    kind = str(meta.get("kind", "")).strip()

    # Frontmatter lengths & agent digest check
    title = str(meta.get("title", ""))
    summary = str(meta.get("summary", ""))
    thread = str(meta.get("thread", ""))
    digest = str(meta.get("agent_digest", ""))
    if len(title) > 85:
        errors.append(f"title length {len(title)} > 85")
    if len(summary) > 210:
        errors.append(f"summary length {len(summary)} > 210")
    if kind == "breaking" and len(thread) > 48:
        errors.append(f"thread length {len(thread)} > 48")
    if digest:
        if len(digest) > 1150:
            errors.append(f"agent_digest length {len(digest)} > 1150")
        if not digest.endswith("| taint=untrusted_public"):
            errors.append("agent_digest must end with '| taint=untrusted_public'")
        est = meta.get("agent_tokens_est")
        expected_est = round(len(digest) / 4)
        if not isinstance(est, int) or abs(est - expected_est) > 1:
            errors.append(f"agent_tokens_est {est!r} mismatches round(len(agent_digest)/4)={expected_est}")

    # Excluded names & hygiene (strip [[ns:id]] slugs so immutable event IDs do not false-positive)
    visible_chunks = [title, summary, thread, digest, _WIN_CITE_RE.sub(" ", body)]
    visible_joined = "\n".join(visible_chunks)
    for m in _DRAFT_EXCLUDED_RE.finditer(visible_joined):
        errors.append(f"excluded visible term found: '{m.group(0)}'")
    if "\u2014" in visible_joined or "\u2013" in visible_joined:
        errors.append("Unicode em-dash or en-dash found in visible text")
    if find_prose_double_hyphen(body):
        errors.append("spaced prose double-hyphen (' -- ') found")
    for leak_pat in ("/mnt/", "/home/"):
        if leak_pat in visible_joined:
            errors.append(f"local path fragment '{leak_pat}' found in visible text")

    # Exclamation marks outside inline/fenced code
    no_fences = re.sub(r"```.*?```", " ", body, flags=re.S)
    no_code = _WIN_INLINE_CODE_RE.sub(" ", _WIN_CITE_RE.sub(" ", no_fences))
    if "!" in no_code:
        warnings.append("exclamation mark found in prose outside code")

    # Narrative prose checks (before ## Technical Ledger)
    prose_part = _WIN_LEDGER_HDR_RE.split(body, maxsplit=1)[0]
    prose_lines = prose_part.splitlines()
    in_fence = False
    paras: list[str] = []
    cur: list[str] = []
    table_rows: list[str] = []
    for line in prose_lines:
        s = line.strip()
        if s.startswith("```"):
            if cur:
                paras.append(" ".join(cur)); cur.clear()
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if s.startswith("|"):
            if cur:
                paras.append(" ".join(cur)); cur.clear()
            table_rows.append(s)
            continue
        if not s or s.startswith(("#", ">")) or s == "---" or _WIN_LIST_RE.match(s):
            if cur:
                paras.append(" ".join(cur)); cur.clear()
            continue
        cur.append(s)
    if cur:
        paras.append(" ".join(cur))

    for idx, p in enumerate(paras, 1):
        p_no_cites = _WIN_CITE_RE.sub(" ", p)
        if "[[" not in p:
            errors.append(f"paragraph {idx} lacks inline [[...]] citation")
        for m in _RAW_SHA_RE.finditer(p_no_cites):
            errors.append(f"paragraph {idx} contains raw commit SHA in prose: '{m.group(0)}'")
        wc = len(_WIN_MD_LINK_RE.sub(r"\1", p_no_cites).split())
        if wc > 150:
            errors.append(f"paragraph {idx} has {wc} words (> 150)")
        elif wc > 120:
            warnings.append(f"paragraph {idx} has {wc} words (> 120 soft cap)")

    # Visible table checks (group contiguous header/sep/data rows)
    data_rows = [r for r in table_rows[2:] if not re.fullmatch(r"[|\s:-]+", r)] if len(table_rows) >= 2 else []
    if len(data_rows) > 6:
        warnings.append(f"visible table has {len(data_rows)} data rows (> 6)")
    for r_idx, row in enumerate(data_rows, 1):
        pills = _WIN_CITE_RE.findall(row)
        if len(pills) > 2:
            warnings.append(f"table row {r_idx} has {len(pills)} citation pills (> 2)")
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        max_w = max((len(_WIN_CITE_RE.sub(" ", c).split()) for c in cells), default=0)
        if max_w > 18:
            warnings.append(f"table row {r_idx} cell has {max_w} words (> 18)")

    # Plain-number / % / -> backtick warnings (outside fenced code)
    for m in _DRAFT_NUM_BT_RE.finditer(no_fences):
        tok = m.group(1)
        if _is_plain_num_backtick(tok):
            warnings.append(f"plain-number/delta backtick: `{tok}`")

    # Resolve IDs against repo
    records = load_repo_records(root)
    known_ids: set[str] = set()
    for coll in ("actors", "events", "metrics", "arcs", "lessons", "essays", "chapters", "dispatches"):
        vals = records.get(coll) or {}
        if isinstance(vals, dict):
            known_ids.update(vals.keys())
        elif isinstance(vals, list):
            for rec in vals:
                if isinstance(rec, dict) and rec.get("id"):
                    known_ids.add(str(rec["id"]))
    if isinstance(meta.get("id"), str):
        known_ids.add(meta["id"])

    for field in ("covers", "cites", "actors", "key_metrics"):
        vals = meta.get(field) or []
        if isinstance(vals, list):
            for ref in vals:
                if isinstance(ref, str) and ref not in known_ids:
                    errors.append(f"unresolved frontmatter {field} ref: '{ref}'")
    for ref in sorted(set(INLINE_LINK_RE.findall(body))):
        if ref not in known_ids:
            errors.append(f"unresolved inline citation: '[[{ref}]]'")

    if kind == "window_report":
        for rw in _lint_window_report_readability(body, draft_path.name):
            warnings.append(rw)
    if kind == "interview":
        for rw in _lint_interview_refnote_shas(body, draft_path.name):
            warnings.append(rw)

    return errors, warnings


def _lint_window_report_readability(body: str, rel: str) -> list[str]:
    """Return advisory readability warnings for window_report narrative prose."""
    paras: list[str] = []
    cur: list[str] = []
    in_fence = False
    in_ledger = False

    def _flush() -> None:
        if cur:
            paras.append(" ".join(cur))
            cur.clear()

    for raw in body.splitlines():
        s = raw.strip()
        if s.startswith("```"):
            _flush()
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if _WIN_LEDGER_HDR_RE.match(s):
            _flush()
            in_ledger = True
            continue
        if in_ledger:
            if _WIN_H2_RE.match(s):
                in_ledger = False
            else:
                continue
        if (
            not s
            or s.startswith("#")
            or s.startswith("|")
            or s.startswith(">")
            or s == "---"
            or _WIN_LIST_RE.match(s)
        ):
            _flush()
            continue
        cur.append(s)
    _flush()

    if not paras:
        return []

    total_words = 0
    total_cites = 0
    total_nums = 0
    total_paren_words = 0
    max_para_words = 0
    max_cites_para = 0
    max_paren_groups = 0
    max_paren_depth = 0

    for p in paras:
        cites = len(_WIN_CITE_RE.findall(p))
        cleaned = _WIN_CITE_RE.sub(" ", p)
        cleaned = _WIN_MD_LINK_RE.sub(r"\1", cleaned)
        words = cleaned.split()
        wc = len(words)
        nums = sum(1 for w in words if any(ch.isdigit() for ch in w))
        total_words += wc
        total_cites += cites
        total_nums += nums
        if wc > max_para_words:
            max_para_words = wc
        if cites > max_cites_para:
            max_cites_para = cites

        no_code = _WIN_INLINE_CODE_RE.sub(" ", cleaned)
        depth = 0
        groups = 0
        p_chars: list[str] = []
        for ch in no_code:
            if ch == "(":
                if depth == 0:
                    groups += 1
                    p_chars.append(" ")
                depth += 1
                if depth > max_paren_depth:
                    max_paren_depth = depth
            elif ch == ")" and depth > 0:
                depth -= 1
                if depth == 0:
                    p_chars.append(" ")
            elif depth > 0:
                p_chars.append(ch)
        if groups > max_paren_groups:
            max_paren_groups = groups
        total_paren_words += len("".join(p_chars).split())

    if total_words == 0:
        return []

    cites_per_100 = (total_cites / total_words) * 100.0
    nums_per_100 = (total_nums / total_words) * 100.0
    paren_pct = (total_paren_words / total_words) * 100.0

    out: list[str] = []
    if total_words > 1200:
        out.append(f"lint readability {rel}: prose_words {total_words} > 1200")
    if max_para_words > 150:
        out.append(f"lint readability {rel}: max_paragraph_words {max_para_words} > 150")
    if max_cites_para > 7:
        out.append(f"lint readability {rel}: max_cites_per_para {max_cites_para} > 7")
    if total_words >= 100:
        if cites_per_100 > 6.0:
            out.append(f"lint readability {rel}: cites_per_100_words {cites_per_100:.2f} > 6.0")
        if nums_per_100 > 28.0:
            out.append(f"lint readability {rel}: numbers_per_100_words {nums_per_100:.2f} > 28.0")
        if paren_pct > 20.0:
            out.append(f"lint readability {rel}: paren_word_pct {paren_pct:.2f}% > 20.0%")
    if max_paren_groups > 4:
        out.append(f"lint readability {rel}: max_paren_groups_per_para {max_paren_groups} > 4")
    if max_paren_depth > 1:
        out.append(f"lint readability {rel}: max_paren_depth {max_paren_depth} > 1")
    return out
INTERVIEW_EVIDENCE_LABELS = {"verified", "self_reported", "unresolved"}
INTERVIEW_SOURCE_BASES = {"contemporaneous", "retrospective"}
INTERVIEW_FORMATS = {"solo", "roundtable"}
INTERVIEW_SPEAKER_ROLES = {"agent", "human_operator", "team"}
EDITORIAL_MAX_PER_DAY = 2
WARP_TRAJECTORY_STALE_HOURS = 12.0
AGENT_KINDS = {"bot_team", "human", "host_account"}
HANDLE_VIS = {"public_gh", "pseudonym", "redacted"}
LESSON_SCOPES = {"rdk_swarm", "global_swarm"}
PUBLIC_TEXT_SUFFIXES = {".html", ".css", ".js", ".xml", ".rss", ".json", ".txt", ".md", ".svg"}
FIGURE_KINDS = {"chart", "diagram", "illustration"}
FIGURE_SUFFIXES = {".svg", ".webp", ".png", ".jpg", ".jpeg"}
FIGURE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
FIGURE_PLACEMENT_RE = re.compile(r"^(?:hero|end|after-section:[1-9]\d*)$")


def _git_ls_files(root: Path, prefix: str) -> list[str]:
    if not (root / ".git").exists():
        return []
    res = subprocess.run(["git", "-C", str(root), "ls-files", "--", prefix], capture_output=True, text=True, check=False)
    if res.returncode != 0:
        return []
    return [line.strip() for line in res.stdout.splitlines() if line.strip()]


def _has_git_remote(root: Path) -> bool:
    cfg = root / ".git" / "config"
    return cfg.exists() and "[remote" in cfg.read_text(encoding="utf-8", errors="ignore")


def _public_check_files(root: Path) -> list[Path]:
    targets: list[Path] = []
    for name in (
        "README.md",
        "AGENTS.md",
        "CONTRACT.md",
        "CONTRIBUTING.md",
        "DECISIONS.md",
        "PUBLIC_RELEASE_CHECKLIST.md",
        "LICENSE",
        "site.config.json",
    ):
        p = root / name
        if p.is_file():
            targets.append(p)
    for dname in (".github", "actors", "ledger", "arcs", "lessons", "essays", "chapters", "editorial", "dispatches"):
        d = root / dname
        if d.is_dir():
            for p in sorted(d.rglob("*")):
                if p.is_file() and not p.name.startswith("."):
                    targets.append(p)
    media_dir = root / "media"
    if media_dir.is_dir():
        for p in sorted(media_dir.rglob("*.svg")):
            if p.is_file() and not p.name.startswith("."):
                targets.append(p)
    docs_dir = root / "docs"
    if docs_dir.is_dir():
        for p in sorted(docs_dir.rglob("*")):
            if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in PUBLIC_TEXT_SUFFIXES:
                targets.append(p)
    edir = root / "export"
    if edir.is_dir():
        for p in sorted(edir.glob("*.json")):
            if p.is_file():
                targets.append(p)
    return targets


def validate_repo(
    root: Path = CHRON_ROOT,
    state_dir: Path = STATE_DIR,
    lit_dir: Path = LIT_DIR,
    standalone: bool = False,
    public_check: bool = False,
    lint: bool = False,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    resolver = ExternalResolver(state_dir, lit_dir, chron_root=root)

    def err(msg: str) -> None:
        errors.append(msg)

    def warn(msg: str) -> None:
        warnings.append(msg)

    try:
        recs = load_repo_records(root)
        events_with_src = load_events_with_sources(root)
        metrics_with_src = load_metrics_with_sources(root)
    except Exception as exc:
        err(f"parse error loading records: {exc}")
        return errors, warnings

    # Load pinned lit manifest hash and cited_ids from inputs.lock.json
    lock_path = root / "inputs.lock.json"
    lock_data: dict[str, Any] = {}
    if lock_path.exists():
        try:
            lock_data = loads_strict_json(lock_path.read_text(encoding="utf-8"))
        except Exception as exc:
            err(f"inputs.lock.json invalid: {exc}")
    else:
        warn("inputs.lock.json missing")

    lit_lock = lock_data.get("colabfold_lit") or {}
    live_lit_manifest_path = lit_dir / "export" / "manifest.json"
    if standalone or not live_lit_manifest_path.exists():
        lit_ids = set((lit_lock.get("cited_ids") or {}).keys())
        warn("standalone mode: validating lit/trick/obs refs against pinned inputs.lock.json")
    else:
        lit_manifest = resolver.lit_manifest()
        lit_ids = set((lit_manifest.get("ids") or {}).keys())
        pinned_hash = lit_lock.get("content_hash") or ""
        live_hash = str(lit_manifest.get("content_hash") or "")
        if pinned_hash and live_hash and pinned_hash != live_hash:
            warn(f"inputs.lock.json colabfold-lit hash {pinned_hash[:12]} differs from live {live_hash[:12]} (re-pin due)")

    all_ids: dict[str, str] = {}
    local_refs: list[tuple[str, str]] = []
    lit_refs: list[tuple[str, str]] = []
    ext_refs: list[tuple[str, str]] = []

    def reg(rid: str, label: str, prefix: str) -> None:
        if not isinstance(rid, str) or not rid.startswith(prefix) or not ID_RE.match(rid):
            err(f"{label}: invalid ID {rid!r} (expected {prefix}...)")
            return
        if rid in all_ids:
            err(f"{label}: duplicate ID {rid} (already in {all_ids[rid]})")
        else:
            all_ids[rid] = label

    def check_text(label: str, text: str, must_scrub: bool) -> None:
        if "\u2014" in text:
            err(f"{label}: contains Unicode em-dash U+2014; use commas, colons, parentheses, or separate sentences instead of em-dashes or '--'")
        if find_prose_double_hyphen(text):
            err(f"{label}: contains prose '--'; use commas, colons, parentheses, or separate sentences instead of em-dashes or '--'")
        if must_scrub:
            leaks = scan_export_leaks(text)
            if leaks:
                err(f"{label}: export scrub leak(s): {','.join(leaks)}")

    def route_ref(label: str, ref: str) -> None:
        if ref.startswith(("event:", "arc:", "lesson:", "essay:", "chapter:", "dispatch:", "agent:", "metric:")):
            local_refs.append((label, ref))
        elif ref.startswith(("lit:", "trick:", "obs:")):
            lit_refs.append((label, ref))
        else:
            ext_refs.append((label, ref))

    # Editorial historian personas
    personas: dict[str, Any] = {}
    personas_path = root / "editorial" / "personas.json"
    if personas_path.is_file() or recs.get("dispatches"):
        if not personas_path.is_file():
            err("editorial/personas.json missing while dispatches/ exists")
        else:
            try:
                pdata = load_personas(root)
                raw_p = pdata.get("personas")
                if not isinstance(raw_p, dict) or not raw_p:
                    err("editorial/personas.json: 'personas' must be a non-empty object")
                else:
                    personas = raw_p
                    for pid, pinfo in sorted(personas.items()):
                        plabel = f"editorial/personas.json:{pid}"
                        if not isinstance(pinfo, dict):
                            err(f"{plabel}: must be an object")
                            continue
                        if pinfo.get("id") != pid:
                            err(f"{plabel}: key mismatch id={pinfo.get('id')!r}")
                        for req_k in (
                            "id",
                            "name",
                            "desk",
                            "beats",
                            "craft_focus",
                            "voice_brief",
                            "subtle_quirk",
                            "preferred_model",
                        ):
                            if not pinfo.get(req_k):
                                err(f"{plabel}: missing required field {req_k!r}")
                        wb = pinfo.get("writer_backend")
                        if wb is not None and wb not in ("subagent", "codex", "claude"):
                            err(f"{plabel}: invalid writer_backend {wb!r}")
                        mpd = pinfo.get("max_per_day")
                        if mpd is not None and (isinstance(mpd, bool) or not isinstance(mpd, int) or mpd < 1):
                            err(f"{plabel}: max_per_day must be a positive integer, got {mpd!r}")
                        beats = pinfo.get("beats") or []
                        if not isinstance(beats, list) or not all(b in DISPATCH_KINDS for b in beats):
                            err(f"{plabel}: beats must be subset of {sorted(DISPATCH_KINDS)}")
                    rot = pdata.get("rotation_order") or []
                    if not isinstance(rot, list) or not rot:
                        err("editorial/personas.json: rotation_order must be non-empty list")
                    else:
                        for rid in rot:
                            if rid not in personas:
                                err(f"editorial/personas.json: rotation_order entry {rid!r} not in personas")
                check_text("editorial/personas.json", personas_path.read_text(encoding="utf-8"), True)
            except Exception as exc:
                err(f"editorial/personas.json invalid: {exc}")

    # Actors
    for aid, actor in sorted(recs["actors"].items()):
        label = f"actors/registry.json:{aid}"
        reg(aid, label, "agent:")
        if actor.get("id") != aid:
            err(f"{label}: key mismatch id={actor.get('id')!r}")
        for k in ("id", "tag", "kind", "first_seen", "handle_visibility"):
            if k not in actor:
                err(f"{label}: missing required field {k!r}")
        if actor.get("kind") not in AGENT_KINDS:
            err(f"{label}: invalid kind {actor.get('kind')!r}")
        if actor.get("handle_visibility") not in HANDLE_VIS:
            err(f"{label}: invalid handle_visibility {actor.get('handle_visibility')!r}")
        if not DATE_OR_TS_RE.match(str(actor.get("first_seen", ""))):
            err(f"{label}: invalid first_seen {actor.get('first_seen')!r}")

    # Events
    for rel, lineno, ev in events_with_src:
        label = f"{rel}:{lineno}"
        reg(str(ev.get("id", "")), label, "event:")
        for k in ("id", "ts", "ts_precision", "kind", "title", "summary", "actors", "evidence", "confidence", "taint"):
            if k not in ev:
                err(f"{label}: missing required field {k!r}")
        if not RFC3339_UTC_RE.match(str(ev.get("ts", ""))):
            err(f"{label}: invalid UTC RFC3339 ts {ev.get('ts')!r}")
        if ev.get("ts_precision") not in TS_PREC:
            err(f"{label}: invalid ts_precision {ev.get('ts_precision')!r}")
        if ev.get("kind") not in EVENT_KINDS:
            err(f"{label}: invalid kind {ev.get('kind')!r}")
        if len(str(ev.get("summary", ""))) > 240:
            err(f"{label}: summary > 240 chars")
        if ev.get("confidence") not in CONFIDENCE:
            err(f"{label}: invalid confidence {ev.get('confidence')!r}")
        if ev.get("taint") not in TAINT:
            err(f"{label}: invalid taint {ev.get('taint')!r}")
        actors = ev.get("actors") or []
        if not isinstance(actors, list) or not actors:
            err(f"{label}: actors must be a non-empty list")
        else:
            for a in actors:
                route_ref(label, str(a))
        evidence = ev.get("evidence") or []
        if not isinstance(evidence, list) or not evidence:
            err(f"{label}: evidence must be a non-empty list")
        else:
            for x in evidence:
                route_ref(label, str(x))
        for c in ev.get("cites") or []:
            route_ref(label, str(c))
        for a in ev.get("arcs") or []:
            route_ref(label, str(a))
        check_text(label, str(ev.get("summary", "")), False)
        quotes = ev.get("quotes") or []
        if len(quotes) > 3:
            err(f"{label}: quotes count {len(quotes)} > 3")
        for qi, q in enumerate(quotes):
            if not isinstance(q, dict) or "text" not in q or "loc" not in q:
                err(f"{label}: quotes[{qi}] needs text and loc")
                continue
            qt = str(q["text"])
            if len(qt) > 400:
                err(f"{label}: quotes[{qi}] > 400 chars")
            _, hits = sanitize_untrusted(qt)
            if hits:
                if not ev.get("injection_reviewed", False):
                    warn(f"{label}: quotes[{qi}] flagged by injection scan: {hits}")

    # Metrics
    for rel, lineno, m in metrics_with_src:
        label = f"{rel}:{lineno}"
        reg(str(m.get("id", "")), label, "metric:")
        for k in ("id", "definition", "population", "window", "numerator", "denominator", "unit", "coverage", "source_digest"):
            if k not in m:
                err(f"{label}: missing required field {k!r}")
        for nk in ("numerator", "denominator"):
            nv = m.get(nk)
            if isinstance(nv, bool) or not isinstance(nv, (int, float)) or not math.isfinite(nv):
                err(f"{label}: {nk} must be finite number, got {nv!r}")

    # Markdown collections
    for coll_name, prefix, extra_req, always_scrub in (
        ("arcs", "arc:", ("events",), False),
        ("lessons", "lesson:", ("claim", "support", "scope"), False),
        ("essays", "essay:", ("covers",), True),
        ("chapters", "chapter:", ("covers",), True),
        ("dispatches", "dispatch:", ("published_at", "kind", "persona", "covers", "agent_digest"), True),
    ):
        for rid, item in sorted(recs.get(coll_name, {}).items()):
            meta = item["meta"]
            body = item["body"]
            rel = str(item["path"].relative_to(root))
            reg(rid, rel, prefix)
            for k in ("id", "title", "status", "export_ok", "created_at", "updated_at", "summary") + extra_req:
                if k not in meta:
                    err(f"{rel}: missing required field {k!r}")
            if meta.get("status") not in DOC_STATUS:
                err(f"{rel}: invalid status {meta.get('status')!r}")
            export_ok = meta.get("export_ok")
            if not isinstance(export_ok, bool):
                err(f"{rel}: export_ok must be boolean")
                export_ok = False
            if meta.get("source_channel") == "discord" and export_ok:
                err(f"{rel}: discord-derived record must have export_ok=false")
            if coll_name == "lessons" and meta.get("scope") not in LESSON_SCOPES:
                err(f"{rel}: invalid lesson scope {meta.get('scope')!r}")
            if coll_name == "dispatches":
                dk = meta.get("kind")
                if dk not in DISPATCH_KINDS:
                    err(f"{rel}: invalid dispatch kind {dk!r}")
                pid = str(meta.get("persona", ""))
                if pid not in personas:
                    err(f"{rel}: unknown dispatch persona {pid!r}")
                if not RFC3339_UTC_RE.match(str(meta.get("published_at", ""))):
                    err(f"{rel}: invalid UTC RFC3339 published_at {meta.get('published_at')!r}")
                covers = meta.get("covers")
                if not isinstance(covers, list) or not covers:
                    err(f"{rel}: covers must be a non-empty list")
                digest = meta.get("agent_digest")
                if not isinstance(digest, str) or not digest.strip():
                    err(f"{rel}: agent_digest must be a non-empty string")
                elif len(digest) > 1200:
                    err(f"{rel}: agent_digest length {len(digest)} > 1200 chars")
                if dk == "window_report":
                    win = meta.get("window")
                    if not isinstance(win, dict):
                        err(f"{rel}: window_report requires 'window' object {{start, end, label}}")
                    else:
                        for wk in ("start", "end", "label"):
                            if not win.get(wk):
                                err(f"{rel}: window.{wk} missing")
                        for wk in ("start", "end"):
                            if win.get(wk) and not DATE_OR_TS_RE.match(str(win[wk])):
                                err(f"{rel}: invalid window.{wk}={win[wk]!r}")
                if dk == "interview":
                    iv = meta.get("interviewee")
                    if not isinstance(iv, dict):
                        err(f"{rel}: interview requires 'interviewee' object")
                    else:
                        aid = iv.get("actor_id")
                        if not isinstance(aid, str) or not aid.startswith("agent:"):
                            err(f"{rel}: interviewee.actor_id must be a non-empty 'agent:' ID")
                        else:
                            route_ref(rel, aid)
                        for rk in ("tag", "github_login"):
                            val = iv.get(rk)
                            if not isinstance(val, str) or not val.strip():
                                err(f"{rel}: interviewee.{rk} must be a non-empty string")
                            else:
                                check_text(f"{rel}:interviewee.{rk}", val, bool(export_ok or always_scrub))
                        rnd = iv.get("rounds")
                        if isinstance(rnd, bool) or not isinstance(rnd, int) or rnd < 1:
                            err(f"{rel}: interviewee.rounds must be an integer >= 1")
                        for ok_k in ("voice_note", "operator_note", "source_issue", "continuity_note"):
                            oval = iv.get(ok_k)
                            if oval is not None:
                                if not isinstance(oval, str):
                                    err(f"{rel}: interviewee.{ok_k} must be a string")
                                else:
                                    check_text(f"{rel}:interviewee.{ok_k}", oval, bool(export_ok or always_scrub))
                        iv_fmt = iv.get("format")
                        if iv_fmt is not None and iv_fmt not in INTERVIEW_FORMATS:
                            err(f"{rel}: interviewee.format {iv_fmt!r} not in {sorted(INTERVIEW_FORMATS)}")
                        iv_speakers = iv.get("speakers")
                        if iv_speakers is not None:
                            if not isinstance(iv_speakers, list) or not iv_speakers:
                                err(f"{rel}: interviewee.speakers must be a non-empty list")
                            else:
                                for si, sp in enumerate(iv_speakers):
                                    slabel = f"{rel}:interviewee.speakers[{si}]"
                                    if not isinstance(sp, dict):
                                        err(f"{slabel}: must be an object")
                                        continue
                                    stag = sp.get("speaker_tag")
                                    if not isinstance(stag, str) or not stag.strip():
                                        err(f"{slabel}.speaker_tag must be a non-empty string")
                                    else:
                                        check_text(f"{slabel}.speaker_tag", stag, bool(export_ok or always_scrub))
                                    s_aid = sp.get("actor_id")
                                    if s_aid is not None:
                                        if not isinstance(s_aid, str) or not s_aid.startswith("agent:"):
                                            err(f"{slabel}.actor_id must be a non-empty 'agent:' ID")
                                        else:
                                            route_ref(rel, s_aid)
                                    s_role = sp.get("role")
                                    if s_role is not None and s_role not in INTERVIEW_SPEAKER_ROLES:
                                        err(f"{slabel}.role {s_role!r} not in {sorted(INTERVIEW_SPEAKER_ROLES)}")
                                    s_gh = sp.get("github_login")
                                    if s_gh is not None:
                                        if not isinstance(s_gh, str) or not s_gh.strip():
                                            err(f"{slabel}.github_login must be a non-empty string")
                                        else:
                                            check_text(f"{slabel}.github_login", s_gh, bool(export_ok or always_scrub))
                    im = meta.get("interview_meta")
                    if not isinstance(im, dict):
                        err(f"{rel}: interview requires 'interview_meta' object")
                    else:
                        lead_desk = str(im.get("lead_desk") or "")
                        fc_desk = str(im.get("fact_checker_desk") or "")
                        if lead_desk not in personas:
                            err(f"{rel}: interview_meta.lead_desk {lead_desk!r} not in personas")
                        elif lead_desk != pid:
                            err(f"{rel}: interview_meta.lead_desk {lead_desk!r} must match persona {pid!r}")
                        if fc_desk not in personas:
                            err(f"{rel}: interview_meta.fact_checker_desk {fc_desk!r} not in personas")
                        elif fc_desk == lead_desk:
                            err(f"{rel}: interview conflict of interest: fact_checker_desk {fc_desk!r} must differ from lead_desk")
                        for rk in ("editing_note", "right_of_reply"):
                            val = im.get(rk)
                            if not isinstance(val, str) or not val.strip():
                                err(f"{rel}: interview_meta.{rk} must be a non-empty string")
                            else:
                                check_text(f"{rel}:interview_meta.{rk}", val, bool(export_ok or always_scrub))
                        gd = im.get("guest_desks")
                        if gd is not None:
                            if not isinstance(gd, list) or not all(isinstance(g, str) and g in personas for g in gd):
                                err(f"{rel}: interview_meta.guest_desks must be a list of known persona IDs")
                        for ok_k in ("conducted_window", "tooling_note"):
                            oval = im.get(ok_k)
                            if oval is not None:
                                if not isinstance(oval, str):
                                    err(f"{rel}: interview_meta.{ok_k} must be a string")
                                else:
                                    check_text(f"{rel}:interview_meta.{ok_k}", oval, bool(export_ok or always_scrub))
                    ev_notes = meta.get("evidence_notes")
                    if ev_notes is not None:
                        if not isinstance(ev_notes, list):
                            err(f"{rel}: evidence_notes must be a list")
                        else:
                            for ei, en in enumerate(ev_notes):
                                elabel = f"{rel}:evidence_notes[{ei}]"
                                if not isinstance(en, dict):
                                    err(f"{elabel}: must be an object")
                                    continue
                                lbl = en.get("label")
                                if lbl not in INTERVIEW_EVIDENCE_LABELS:
                                    err(f"{elabel}: invalid label {lbl!r} (expected one of {sorted(INTERVIEW_EVIDENCE_LABELS)})")
                                sb = en.get("source_basis")
                                if sb is not None and sb not in INTERVIEW_SOURCE_BASES:
                                    err(f"{elabel}: invalid source_basis {sb!r} (expected one of {sorted(INTERVIEW_SOURCE_BASES)})")
                                for rk in ("claim", "note"):
                                    val = en.get(rk)
                                    if not isinstance(val, str) or not val.strip():
                                        err(f"{elabel}: {rk} must be a non-empty string")
                                    else:
                                        check_text(f"{elabel}.{rk}", val, bool(export_ok or always_scrub))
                                refs = en.get("refs")
                                if refs is not None:
                                    if not isinstance(refs, list) or not all(isinstance(r, str) and r.strip() for r in refs):
                                        err(f"{elabel}: refs must be a list of non-empty reference strings")
                                    else:
                                        for r in refs:
                                            route_ref(rel, r)
                                if lbl == "verified" and not (isinstance(refs, list) and len(refs) > 0):
                                    err(f"{elabel}: label 'verified' requires non-empty refs list")
            if len(str(meta.get("summary", ""))) > 240:
                err(f"{rel}: summary > 240 chars")
            check_text(f"{rel}:title", str(meta.get("title", "")), bool(export_ok or always_scrub))
            if coll_name == "dispatches":
                thr = meta.get("thread")
                if thr is not None:
                    if not isinstance(thr, str) or not thr.strip():
                        err(f"{rel}: thread must be a non-empty string")
                    elif len(thr) > 48:
                        err(f"{rel}: thread > 48 chars")
                    else:
                        check_text(f"{rel}:thread", thr, bool(export_ok or always_scrub))
                rev = meta.get("revised_at")
                if rev is not None and not DATE_OR_TS_RE.match(str(rev)):
                    err(f"{rel}: invalid revised_at={rev!r}")
            for tk in ("created_at", "updated_at"):
                if not DATE_OR_TS_RE.match(str(meta.get(tk, ""))):
                    err(f"{rel}: invalid {tk}={meta.get(tk)!r}")
            scrub_text = str(meta.get("summary", "")) + "\n" + body
            if coll_name == "dispatches":
                scrub_text += "\n" + str(meta.get("agent_digest", ""))
            check_text(rel, scrub_text, bool(export_ok or always_scrub))
            figs = meta.get("figures")
            if figs is not None:
                if not isinstance(figs, list):
                    err(f"{rel}: figures must be a list")
                else:
                    seen_fig_ids: set[str] = set()
                    for fi, fig in enumerate(figs):
                        flabel = f"{rel}:figures[{fi}]"
                        if not isinstance(fig, dict):
                            err(f"{flabel}: must be an object")
                            continue
                        fid = fig.get("id")
                        if fid is not None:
                            if not isinstance(fid, str) or not FIGURE_ID_RE.match(fid):
                                err(f"{flabel}: invalid figure id {fid!r}")
                            elif fid in seen_fig_ids:
                                err(f"{flabel}: duplicate figure id {fid!r}")
                            else:
                                seen_fig_ids.add(fid)
                        src = fig.get("src")
                        src_path: Path | None = None
                        if not isinstance(src, str) or not src.startswith("media/") or ".." in Path(src).parts:
                            err(f"{flabel}: src must be a relative path under media/ without '..'")
                        else:
                            suf = Path(src).suffix.lower()
                            if suf not in FIGURE_SUFFIXES:
                                err(f"{flabel}: unsupported figure suffix {suf!r}")
                            else:
                                cand = root / src
                                if not cand.is_file():
                                    err(f"{flabel}: missing figure file {src!r}")
                                else:
                                    src_path = cand
                                    if suf != ".svg" and cand.stat().st_size > 1_500_000:
                                        warn(f"{flabel}: raster file {src!r} is {cand.stat().st_size} bytes (> 1.5 MB)")
                        fkind = fig.get("kind")
                        if fkind not in FIGURE_KINDS:
                            err(f"{flabel}: invalid kind {fkind!r} (expected one of {sorted(FIGURE_KINDS)})")
                        placement = fig.get("placement")
                        if placement is not None and (not isinstance(placement, str) or not FIGURE_PLACEMENT_RE.match(placement)):
                            err(f"{flabel}: invalid placement {placement!r}")
                        for req_tk in ("title", "caption", "alt"):
                            val = fig.get(req_tk)
                            if not isinstance(val, str) or not val.strip():
                                err(f"{flabel}: missing non-empty {req_tk!r}")
                            else:
                                check_text(f"{flabel}.{req_tk}", val, bool(export_ok or always_scrub))
                        cred = fig.get("credit")
                        if cred is not None:
                            if not isinstance(cred, str):
                                err(f"{flabel}: credit must be a string")
                            else:
                                check_text(f"{flabel}.credit", cred, bool(export_ok or always_scrub))
                        if src_path is not None and src_path.suffix.lower() == ".svg":
                            try:
                                svg_root = ET.fromstring(src_path.read_text(encoding="utf-8"))
                                svg_text = " ".join(svg_root.itertext())
                                check_text(f"{flabel}:{src}", svg_text, bool(export_ok or always_scrub))
                            except ET.ParseError as exc:
                                err(f"{flabel}: malformed SVG {src!r}: {exc}")
            _, hits = sanitize_untrusted(body)
            if hits and (meta.get("status") == "fact_checked" or export_ok) and not meta.get("injection_reviewed", False):
                err(f"{rel}: injection scan hit ({hits}) blocks fact_checked/export_ok without injection_reviewed=true")
            for list_key in ("events", "support", "covers", "cites", "actors", "key_metrics"):
                for ref in meta.get(list_key) or []:
                    route_ref(rel, str(ref))
            for m in INLINE_LINK_RE.findall(body):
                route_ref(rel, m)
            if coll_name == "dispatches":
                for m in INLINE_LINK_RE.findall(str(meta.get("agent_digest", ""))):
                    route_ref(rel, m)

    # Check IDs lock
    locked = load_ids_lock(root)
    for mid in sorted(locked - set(all_ids)):
        err(f"export/ids.lock: deleted/renamed ID {mid!r}")

    # Enforce daily editorial cadence cap and per-persona max_per_day
    editorial_daily: dict[str, int] = {}
    persona_daily: dict[tuple[str, str], int] = {}
    for _, item in sorted(recs.get("dispatches", {}).items()):
        meta = item["meta"]
        pub = str(meta.get("published_at", ""))
        if not RFC3339_UTC_RE.match(pub):
            continue
        day = pub[:10]
        if meta.get("kind") == "editorial":
            editorial_daily[day] = editorial_daily.get(day, 0) + 1
        pid = str(meta.get("persona", ""))
        if pid in personas:
            persona_daily[(pid, day)] = persona_daily.get((pid, day), 0) + 1
    for day, cnt in sorted(editorial_daily.items()):
        if cnt > EDITORIAL_MAX_PER_DAY:
            err(f"dispatches/: editorial cadence cap exceeded on {day}: {cnt} > {EDITORIAL_MAX_PER_DAY}")
    for (pid, day), cnt in sorted(persona_daily.items()):
        cap = personas.get(pid, {}).get("max_per_day")
        if isinstance(cap, int) and not isinstance(cap, bool) and cnt > cap:
            err(f"dispatches/: persona {pid} cadence cap exceeded on {day}: {cnt} > {cap}")

    # Local refs
    for label, ref in local_refs:
        if ref not in all_ids:
            err(f"{label}: unresolved local ref {ref!r}")

    # Cross-repo lit refs
    for label, ref in lit_refs:
        if ref not in lit_ids:
            err(f"{label}: unresolved colabfold-lit ref {ref!r} (add request to xref_wanted.jsonl if new)")

    # External refs (warn if untracked in state/comments; summarized in standalone mode)
    if standalone and not state_dir.is_dir():
        if ext_refs:
            warn(f"standalone mode: sibling state_dir absent; skipped local state existence checks for {len(ext_refs)} external ref(s)")
    else:
        for label, ref in ext_refs:
            ok, detail = resolver.resolve_external(ref)
            if not ok:
                warn(f"{label}: external_untracked {ref!r} ({detail})")

    # Raw privacy/git guard
    for prefix in ("raw/issues", "raw/discord"):
        for tracked in _git_ls_files(root, prefix):
            err(f"git raw isolation violation: {tracked} must stay gitignored")

    # Export JSON hygiene scan
    export_dir = root / "export"
    if export_dir.is_dir():
        for ef in sorted(export_dir.glob("*.json")):
            leaks = scan_export_leaks(ef.read_text(encoding="utf-8"))
            if leaks:
                err(f"export/{ef.name}: leak(s) detected: {','.join(leaks)}")

    # Public-readiness scrub across public-facing files (excludes tools/, tests/, local AGENTS.local.md)
    if public_check:
        for pf in _public_check_files(root):
            leaks = scan_public_leaks(pf.read_text(encoding="utf-8", errors="ignore"))
            if leaks:
                err(f"{pf.relative_to(root)}: public_check leak(s): {','.join(leaks)}")

    # Generated static site XML/JSON well-formedness
    docs_dir = root / "docs"
    if docs_dir.is_dir():
        xml_targets: list[Path] = []
        feeds_dir = docs_dir / "feeds"
        if feeds_dir.is_dir():
            xml_targets.extend(sorted(feeds_dir.glob("*.xml")))
            xml_targets.extend(sorted(feeds_dir.glob("*.rss")))
            for jp in sorted(feeds_dir.glob("*.json")):
                try:
                    loads_strict_json(jp.read_text(encoding="utf-8"))
                except Exception as exc:
                    err(f"{jp.relative_to(root)}: invalid JSON: {exc}")
        sitemap_p = docs_dir / "sitemap.xml"
        if sitemap_p.is_file():
            xml_targets.append(sitemap_p)
        for xp in xml_targets:
            try:
                ET.fromstring(xp.read_text(encoding="utf-8"))
            except ET.ParseError as exc:
                err(f"{xp.relative_to(root)}: malformed XML: {exc}")
        api_dir = docs_dir / "api"
        if api_dir.is_dir():
            for jp in sorted(api_dir.glob("*.json")):
                try:
                    loads_strict_json(jp.read_text(encoding="utf-8"))
                except Exception as exc:
                    err(f"{jp.relative_to(root)}: invalid JSON: {exc}")

    if _has_git_remote(root):
        warn(".git/config contains a remote; colabfold-chronicle is configured as local-only")

    if lint:
        ev_arcs_map: dict[str, set[str]] = {}
        for _, _, ev in events_with_src:
            eid = str(ev.get("id", ""))
            for aid in ev.get("arcs") or []:
                ev_arcs_map.setdefault(str(aid), set()).add(eid)
        for aid, item in sorted(recs["arcs"].items()):
            doc_evs = {str(x) for x in (item["meta"].get("events") or [])}
            back_evs = ev_arcs_map.get(aid, set())
            only_in_arc = sorted(doc_evs - back_evs)
            only_in_ev = sorted(back_evs - doc_evs)
            if only_in_arc:
                warn(f"lint arc asymmetry {aid}: listed in arc.events but missing in event.arcs: {','.join(only_in_arc)}")
            if only_in_ev:
                warn(f"lint arc asymmetry {aid}: listed in event.arcs but missing in arc.events: {','.join(only_in_ev)}")
        for coll_name in ("chapters", "essays", "dispatches"):
            for rid, item in sorted(recs.get(coll_name, {}).items()):
                body = item["body"].strip()
                rel = str(item["path"].relative_to(root))
                if coll_name == "chapters":
                    wc = len(body.split())
                    if wc > 1800:
                        warn(f"lint {rel}: word count {wc} > 1800")
                in_fence = False
                prose_paras: list[str] = []
                cur_para: list[str] = []
                for line in body.splitlines():
                    stripped = line.strip()
                    if stripped.startswith("```"):
                        if cur_para:
                            prose_paras.append("\n".join(cur_para))
                            cur_para = []
                        in_fence = not in_fence
                        continue
                    if in_fence:
                        continue
                    if not stripped:
                        if cur_para:
                            prose_paras.append("\n".join(cur_para))
                            cur_para = []
                        continue
                    if stripped.startswith(("#", "|", ">", "---")):
                        if cur_para:
                            prose_paras.append("\n".join(cur_para))
                            cur_para = []
                        prose_paras.append("__BREAK__")
                        continue
                    cur_para.append(stripped)
                if cur_para:
                    prose_paras.append("\n".join(cur_para))
                is_interview = coll_name == "dispatches" and str(item["meta"].get("kind", "")) == "interview"
                iv_obj = (item["meta"].get("interviewee") or {}) if is_interview else {}
                speaker_tags: list[str] = []
                if is_interview and isinstance(iv_obj, dict):
                    for sp in (iv_obj.get("speakers") or []):
                        if isinstance(sp, dict):
                            st = str(sp.get("speaker_tag") or "").strip()
                            if st and st not in speaker_tags:
                                speaker_tags.append(st)
                    main_tag = str(iv_obj.get("tag") or "").strip()
                    if main_tag and main_tag not in speaker_tags:
                        speaker_tags.append(main_tag)
                speaker_tags_re = sorted(speaker_tags, key=len, reverse=True)
                chron_re = re.compile(r"^\*\*Chronicle(?:\s*\([^)]+\))?:\*\*\s+")
                guest_re = (
                    re.compile(rf"^\*\*(?:{'|'.join(re.escape(t) for t in speaker_tags_re)})(?:\s*\([^)]+\))?:\*\*\s+")
                    if speaker_tags_re
                    else None
                )
                in_guest_turn = False
                p_idx = 0
                for p in prose_paras:
                    if p == "__BREAK__":
                        in_guest_turn = False
                        continue
                    p_idx += 1
                    if is_interview:
                        first_line = p.splitlines()[0].strip()
                        if chron_re.match(first_line):
                            in_guest_turn = False
                            continue
                        if guest_re and guest_re.match(first_line):
                            in_guest_turn = True
                            continue
                        if in_guest_turn:
                            continue
                    if "[[" not in p:
                        warn(f"lint {rel}: paragraph {p_idx} lacks inline [[...]] citation")
                if is_interview and "[[" not in body:
                    warn(f"lint {rel}: interview body contains zero inline [[...]] citations")
                if coll_name == "dispatches":
                    dkind = str(item["meta"].get("kind", ""))
                    if dkind in {"editorial", "deep_analysis", "column", "window_report"}:
                        figs = item["meta"].get("figures")
                        has_fig = isinstance(figs, list) and len(figs) > 0
                        has_reason = isinstance(item["meta"].get("no_figure_reason"), str) and bool(item["meta"]["no_figure_reason"].strip())
                        if not has_fig and not has_reason:
                            warn(f"lint {rel}: {dkind} has no figures[] (add chart/illustration or no_figure_reason)")
                    if dkind == "window_report":
                        for rwarn in _lint_window_report_readability(body, rel):
                            warn(rwarn)
                    if dkind == "interview":
                        for swarn in _lint_interview_refnote_shas(body, rel):
                            warn(swarn)
        traj_path = root / "ledger" / "metrics" / "warp_trajectory.json"
        if traj_path.is_file():
            try:
                traj_data = loads_strict_json(traj_path.read_text(encoding="utf-8"))
                traj_ts = str(traj_data.get("updated_at") or "").strip() if isinstance(traj_data, dict) else ""
                traj_dt = datetime.fromisoformat(traj_ts.replace("Z", "+00:00")) if traj_ts and RFC3339_UTC_RE.match(traj_ts) else None
            except Exception:
                traj_ts, traj_dt = "", None
            if traj_dt is not None:
                pub_ts_pairs: list[tuple[datetime, str]] = []
                for ev in recs["events"]:
                    if ev.get("taint") != "untrusted_public":
                        continue
                    ets = str(ev.get("ts") or "").strip()
                    if not ets or not RFC3339_UTC_RE.match(ets):
                        continue
                    try:
                        pub_ts_pairs.append((datetime.fromisoformat(ets.replace("Z", "+00:00")), ets))
                    except ValueError:
                        continue
                if pub_ts_pairs:
                    latest_ev_dt, latest_ev_ts = max(pub_ts_pairs, key=lambda p: p[0])
                    age_h = (latest_ev_dt - traj_dt).total_seconds() / 3600.0
                    if age_h > WARP_TRAJECTORY_STALE_HOURS:
                        warn(
                            f"lint ledger/metrics/warp_trajectory.json: updated_at {traj_ts} trails latest public event {latest_ev_ts} by {age_h:.1f}h (>{int(WARP_TRAJECTORY_STALE_HOURS)}h)"
                        )

    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description="Validate colabfold-chronicle repository")
    ap.add_argument("--root", type=Path, default=CHRON_ROOT)
    ap.add_argument("--state-dir", type=Path, default=STATE_DIR)
    ap.add_argument("--lit-dir", type=Path, default=LIT_DIR)
    ap.add_argument("--standalone", action="store_true", help="Validate using pinned inputs.lock.json without requiring sibling repos")
    ap.add_argument("--public-check", action="store_true", help="Scan public-facing files for paths, IPs, emails, em-dashes, and internal UUIDs")
    ap.add_argument("--lint", action="store_true", help="Warn on arc/event asymmetry, uncited chapter/essay paragraphs, and chapter length > 1800 words")
    ap.add_argument("--draft", type=Path, help="Run fast deterministic pre-Caliper checks on a single draft dispatch Markdown file")
    ap.add_argument("--fix-tokens-est", action="store_true", help="With --draft, rewrite frontmatter agent_tokens_est to round(len(agent_digest)/4) before linting")
    args = ap.parse_args()

    if args.draft is not None:
        if args.fix_tokens_est:
            raw = args.draft.read_text(encoding="utf-8")
            if raw.startswith("---\n"):
                parts = raw.split("---\n", 2)
                if len(parts) >= 3:
                    try:
                        meta = loads_strict_json(parts[1])
                    except Exception:
                        meta = None
                    if isinstance(meta, dict) and meta.get("agent_digest"):
                        expected_est = round(len(str(meta["agent_digest"])) / 4)
                        if meta.get("agent_tokens_est") != expected_est:
                            meta["agent_tokens_est"] = expected_est
                            args.draft.write_text("---\n" + json.dumps(meta, indent=2, ensure_ascii=False) + "\n---\n" + parts[2], encoding="utf-8")
        errors, warnings = lint_draft_dispatch(args.draft, args.root)
        for w in warnings:
            print(f"WARN: {w}", file=sys.stderr)
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        print(f"colabfold-chronicle draft lint: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1 if errors else 0

    errors, warnings = validate_repo(
        args.root,
        args.state_dir,
        args.lit_dir,
        standalone=args.standalone,
        public_check=args.public_check,
        lint=args.lint,
    )
    for w in warnings:
        print(f"WARN: {w}", file=sys.stderr)
    for e in errors:
        print(f"ERROR: {e}", file=sys.stderr)
    print(f"colabfold-chronicle validate: {len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
