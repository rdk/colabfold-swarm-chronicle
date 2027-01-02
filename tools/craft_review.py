#!/usr/bin/env python3
"""Pure-stdlib CLI for the private Editorial Self-Evaluation & Evolution loop."""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

from chron_common import (
    CHRON_ROOT,
    atomic_write_text,
    find_prose_double_hyphen,
    loads_strict_json,
    parse_frontmatter_md,
    scan_public_leaks,
    utc_now_iso,
)

EVOLUTION_DIR = "editorial/evolution"
JOURNAL_FILE = "editorial/evolution/journal.jsonl"
README_FILE = "editorial/evolution/README.md"
PROMPTS_DIR = "editorial/prompts"
INTERVIEW_PROTOCOL_FILE = "editorial/INTERVIEW_PROTOCOL.md"

VALID_KINDS = {"defect", "missed_opportunity", "refinement", "reversion", "retrospective"}
VALID_TIERS = {1, 2}
VALID_STATUSES = {"open", "adopted", "deferred", "retired", "proposed_human", "reverted"}
ID_RE = re.compile(r"^evo:[0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z0-9][a-z0-9-]{2,80}$")

DESK_PROMPT_MAX_BYTES = 3800
DESK_PROMPT_MAX_LINES = 35
DESK_PROMPT_FILES = ("almanac.md", "anvil.md", "ledger.md", "caliper.md", "folio.md")
TIER0_ANCHORS = (
    "Read-only drafting",
    "untrusted_public",
    "No external URL fetching",
    "Public-only counts",
    "Propose-only refinement",
)
TIER0_TARGET_KEYWORDS = ("base_charter", "security", "quarantine", "isolation")


def _check_clean_text(label: str, text: str) -> None:
    if "\u2014" in text:
        raise ValueError(f"{label}: contains Unicode em-dash U+2014")
    if find_prose_double_hyphen(text):
        raise ValueError(f"{label}: contains spaced prose '--'")
    leaks = scan_public_leaks(text)
    if leaks:
        raise ValueError(f"{label}: leak pattern(s) detected: {','.join(leaks)}")


def load_journal(root: Path = CHRON_ROOT) -> list[dict[str, Any]]:
    path = root / JOURNAL_FILE
    if not path.is_file():
        return []
    entries: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        obj = loads_strict_json(line)
        if not isinstance(obj, dict):
            raise ValueError(f"{JOURNAL_FILE}:{lineno}: expected JSON object")
        eid = str(obj.get("id") or "")
        if not ID_RE.match(eid):
            raise ValueError(f"{JOURNAL_FILE}:{lineno}: invalid id {eid!r}")
        if eid in seen_ids:
            raise ValueError(f"{JOURNAL_FILE}:{lineno}: duplicate id {eid!r}")
        seen_ids.add(eid)
        entries.append(obj)
    return entries


def prompt_budgets(root: Path = CHRON_ROOT) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    pdir = root / PROMPTS_DIR
    if not pdir.is_dir():
        return out
    for fp in sorted(pdir.glob("*.md")):
        raw = fp.read_bytes()
        text = raw.decode("utf-8")
        lines = len(text.splitlines())
        exempt = fp.name == "base_charter.md"
        over = (not exempt) and (len(raw) > DESK_PROMPT_MAX_BYTES or lines > DESK_PROMPT_MAX_LINES)
        out[fp.name] = {
            "bytes": len(raw),
            "lines": lines,
            "max_bytes": None if exempt else DESK_PROMPT_MAX_BYTES,
            "max_lines": None if exempt else DESK_PROMPT_MAX_LINES,
            "exempt": exempt,
            "over_budget": over,
        }
    return out


def _recent_dispatch_count(root: Path, since_ts: str | None) -> int:
    count = 0
    for dirname in ("dispatches", "essays"):
        dpath = root / dirname
        if not dpath.is_dir():
            continue
        for md in sorted(dpath.glob("*.md")):
            try:
                meta, _ = parse_frontmatter_md(md)
            except Exception:
                continue
            ts = str(meta.get("published_at") or meta.get("created_at") or "")
            if not since_ts or ts > since_ts:
                count += 1
    return count


def compute_status(root: Path = CHRON_ROOT) -> dict[str, Any]:
    entries = load_journal(root)
    by_status = Counter(str(e.get("status") or "") for e in entries)
    by_kind = Counter(str(e.get("kind") or "") for e in entries)
    retro_ts = sorted(str(e.get("ts") or "") for e in entries if e.get("kind") == "retrospective")
    last_retro = retro_ts[-1] if retro_ts else None
    open_signals = sum(
        1
        for e in entries
        if e.get("status") == "open" and e.get("kind") in {"defect", "missed_opportunity", "refinement"}
    )
    proposed_human = [
        {"id": e["id"], "target": e.get("target"), "summary": e.get("summary")}
        for e in entries
        if e.get("status") == "proposed_human"
    ]
    disp_since = _recent_dispatch_count(root, last_retro)
    budgets = prompt_budgets(root)
    over_budget = [k for k, v in budgets.items() if v["over_budget"]]
    return {
        "journal_entries": len(entries),
        "by_status": dict(sorted(by_status.items())),
        "by_kind": dict(sorted(by_kind.items())),
        "last_retrospective_at": last_retro,
        "dispatches_since_last_retro": disp_since,
        "open_signals": open_signals,
        "proposed_human_items": proposed_human,
        "prompt_budgets": budgets,
        "over_budget_prompts": over_budget,
        "retrospective_due": bool(open_signals > 0 or disp_since >= 2),
    }


def audit_prompts(root: Path = CHRON_ROOT) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    pdir = root / PROMPTS_DIR
    targets: list[Path] = sorted(pdir.glob("*.md")) if pdir.is_dir() else []
    proto = root / INTERVIEW_PROTOCOL_FILE
    if proto.is_file():
        targets.append(proto)

    if not targets:
        errors.append("no editorial prompt files found")
        return errors, warnings

    for fp in targets:
        rel = fp.relative_to(root).as_posix()
        text = fp.read_text(encoding="utf-8")
        if "\u2014" in text:
            errors.append(f"{rel}: contains Unicode em-dash U+2014")
        if find_prose_double_hyphen(text):
            errors.append(f"{rel}: contains spaced prose '--'")
        if fp.name in DESK_PROMPT_FILES:
            nbytes = len(text.encode("utf-8"))
            nlines = len(text.splitlines())
            if nbytes > DESK_PROMPT_MAX_BYTES or nlines > DESK_PROMPT_MAX_LINES:
                warnings.append(
                    f"{rel}: exceeds soft desk prompt budget ({nlines}/{DESK_PROMPT_MAX_LINES} lines, "
                    f"{nbytes}/{DESK_PROMPT_MAX_BYTES} bytes)"
                )

    charter = pdir / "base_charter.md"
    if not charter.is_file():
        errors.append("editorial/prompts/base_charter.md missing")
    else:
        ctext = charter.read_text(encoding="utf-8")
        for anchor in TIER0_ANCHORS:
            if anchor not in ctext:
                errors.append(f"editorial/prompts/base_charter.md: missing Tier-0 anchor {anchor!r}")

    return errors, warnings


def validate_entry(
    entry: dict[str, Any],
    existing_ids: set[str],
    allow_tier0_note: bool = False,
    human_approved: bool = False,
) -> dict[str, Any]:
    required = ("id", "kind", "tier", "status", "target", "summary", "evidence", "check", "proposed_by", "decided_by")
    for k in required:
        if k not in entry:
            raise ValueError(f"missing required field {k!r}")
    eid = str(entry["id"]).strip()
    if not ID_RE.match(eid):
        raise ValueError(f"invalid id {eid!r} (expected evo:YYYY-MM-DD-slug)")
    if eid in existing_ids:
        raise ValueError(f"duplicate id {eid!r}")
    kind = str(entry["kind"]).strip()
    if kind not in VALID_KINDS:
        raise ValueError(f"invalid kind {kind!r} (expected one of {sorted(VALID_KINDS)})")
    tier = int(entry["tier"])
    if tier not in VALID_TIERS:
        raise ValueError(f"invalid tier {tier!r} (expected 1 or 2; Tier 0 is immutable)")
    status = str(entry["status"]).strip()
    if status not in VALID_STATUSES:
        raise ValueError(f"invalid status {status!r} (expected one of {sorted(VALID_STATUSES)})")
    target = str(entry["target"]).strip()
    if not target:
        raise ValueError("target must be non-empty")
    low_target = target.lower()
    if tier == 1 and status == "adopted" and any(kw in low_target for kw in TIER0_TARGET_KEYWORDS) and not allow_tier0_note:
        raise ValueError(f"refusing Tier-1 adopted edit targeting Tier-0 anchor {target!r} (use --allow-tier0-note for observation only)")
    if tier == 2 and status == "adopted":
        dec_low = str(entry.get("decided_by") or "").lower()
        if not (human_approved and ("user" in dec_low or "human" in dec_low)):
            raise ValueError("Tier-2 structural changes must be logged as proposed_human until human approval (--human-approved with user/human in decided_by)")

    evidence = entry["evidence"]
    if not isinstance(evidence, list) or not all(isinstance(x, str) and x.strip() for x in evidence):
        raise ValueError("evidence must be a list of non-empty strings")
    if status == "adopted" and len(evidence) == 0:
        raise ValueError("adopted Tier-1 entry requires non-empty evidence list")

    summary = str(entry["summary"]).strip()
    check = str(entry["check"]).strip()
    proposed_by = str(entry["proposed_by"]).strip()
    decided_by = str(entry["decided_by"]).strip()
    for lbl, val in (
        ("target", target),
        ("summary", summary),
        ("check", check),
        ("proposed_by", proposed_by),
        ("decided_by", decided_by),
    ):
        if not val:
            raise ValueError(f"{lbl} must be non-empty")
        _check_clean_text(f"{eid}.{lbl}", val)
    for idx, ev in enumerate(evidence):
        _check_clean_text(f"{eid}.evidence[{idx}]", ev)

    ts = str(entry.get("ts") or utc_now_iso()).strip()
    return {
        "id": eid,
        "ts": ts,
        "kind": kind,
        "tier": tier,
        "status": status,
        "target": target,
        "summary": summary,
        "evidence": [x.strip() for x in evidence],
        "check": check,
        "proposed_by": proposed_by,
        "decided_by": decided_by,
    }


def render_dashboard(root: Path = CHRON_ROOT) -> Path:
    entries = load_journal(root)
    st = compute_status(root)
    lines: list[str] = [
        "# Editorial Evolution Dashboard (Private)",
        "",
        "Strictly local and excluded from public staging. See [PROTOCOL.md](PROTOCOL.md) for the 3-tier governance boundary and update rules.",
        "",
        "## Status Summary",
        "",
        f"- **Journal entries:** {st['journal_entries']}",
        f"- **Open signals:** {st['open_signals']}",
        f"- **Tier-2 human-approval queue:** {len(st['proposed_human_items'])}",
        f"- **Last retrospective:** {st['last_retrospective_at'] or 'none yet'}",
        f"- **Dispatches/essays since last retrospective:** {st['dispatches_since_last_retro']}",
        f"- **Retrospective due:** {'yes' if st['retrospective_due'] else 'no'}",
        "",
        "## Prompt Budgets",
        "",
        "| Prompt | Lines | Bytes | Budget | Status |",
        "| --- | ---: | ---: | --- | --- |",
    ]
    for name, info in st["prompt_budgets"].items():
        if info["exempt"]:
            budget = "Tier-0 exempt"
            state = "exempt"
        else:
            budget = f"<= {info['max_lines']} lines, <= {info['max_bytes']} B"
            state = "OVER" if info["over_budget"] else "ok"
        lines.append(f"| `{name}` | {info['lines']} | {info['bytes']} | {budget} | {state} |")

    open_rows = [e for e in entries if e.get("status") == "open"]
    lines.extend(["", "## Open Signals & Missed Opportunities", ""])
    if not open_rows:
        lines.append("None currently open.")
    else:
        for e in open_rows:
            lines.append(f"- `{e['id']}` ({e['kind']}, tier {e['tier']}, `{e['target']}`): {e['summary']}")

    prop_rows = [e for e in entries if e.get("status") == "proposed_human"]
    lines.extend(["", "## Tier-2 Human-Approval Queue", ""])
    if not prop_rows:
        lines.append("None awaiting approval.")
    else:
        for e in prop_rows:
            lines.append(f"- `{e['id']}` (`{e['target']}`): {e['summary']} Check: {e['check']}")

    recent = [e for e in reversed(entries) if e.get("status") not in {"open", "proposed_human"}][:12]
    lines.extend(["", "## Recent Craft Decisions & Reversions", ""])
    if not recent:
        lines.append("No decisions logged yet.")
    else:
        for e in recent:
            lines.append(
                f"- `{e['id']}` [{e['status']} | {e['kind']} | tier {e['tier']}] "
                f"`{e['target']}` ({e['decided_by']}): {e['summary']} "
                f"Evidence: {', '.join(e['evidence'])}. Check: {e['check']}"
            )

    text = "\n".join(lines) + "\n"
    _check_clean_text(README_FILE, text)
    out = root / README_FILE
    atomic_write_text(out, text)
    return out


def log_entry(
    root: Path,
    entry: dict[str, Any],
    allow_tier0_note: bool = False,
    human_approved: bool = False,
) -> dict[str, Any]:
    existing = load_journal(root)
    existing_ids = {str(e["id"]) for e in existing}
    clean = validate_entry(entry, existing_ids, allow_tier0_note=allow_tier0_note, human_approved=human_approved)
    path = root / JOURNAL_FILE
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(e, sort_keys=True) for e in existing]
    lines.append(json.dumps(clean, sort_keys=True))
    atomic_write_text(path, "\n".join(lines) + "\n")
    render_dashboard(root)
    return clean


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Private Editorial Self-Evaluation & Evolution CLI")
    parser.add_argument("--root", type=Path, default=CHRON_ROOT, help="Chronicle repository root")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status", help="Print JSON status of journal, signals, and prompt budgets")
    sub.add_parser("audit-prompts", help="Validate prompt hygiene, Tier-0 anchors, and soft budgets")
    sub.add_parser("render", help="Regenerate editorial/evolution/README.md")

    p_log = sub.add_parser("log", help="Append one validated entry to editorial/evolution/journal.jsonl")
    p_log.add_argument("--file", type=Path, help="JSON file containing one journal entry object")
    p_log.add_argument("--id")
    p_log.add_argument("--ts")
    p_log.add_argument("--kind", choices=sorted(VALID_KINDS))
    p_log.add_argument("--tier", type=int, choices=sorted(VALID_TIERS))
    p_log.add_argument("--status", choices=sorted(VALID_STATUSES))
    p_log.add_argument("--target")
    p_log.add_argument("--summary")
    p_log.add_argument("--evidence", help="Comma-separated evidence anchors")
    p_log.add_argument("--check")
    p_log.add_argument("--proposed-by")
    p_log.add_argument("--decided-by")
    p_log.add_argument("--allow-tier0-note", action="store_true", help="Allow log-only observation referencing Tier-0 terms")
    p_log.add_argument("--human-approved", action="store_true", help="Confirm explicit user/human approval when logging a Tier-2 adopted entry")

    args = parser.parse_args(argv)
    root = args.root.resolve()

    if args.cmd == "status":
        print(json.dumps(compute_status(root), indent=2))
        return 0
    if args.cmd == "audit-prompts":
        errs, warns = audit_prompts(root)
        for w in warns:
            print(f"WARN: {w}")
        for e in errs:
            print(f"ERROR: {e}")
        print(f"craft_review audit-prompts: {len(errs)} error(s), {len(warns)} warning(s)")
        return 1 if errs else 0
    if args.cmd == "render":
        out = render_dashboard(root)
        print(json.dumps({"ok": True, "rendered": out.relative_to(root).as_posix()}))
        return 0
    if args.cmd == "log":
        if args.file:
            payload = loads_strict_json(args.file.read_text(encoding="utf-8"))
        else:
            ev_list = [x.strip() for x in (args.evidence or "").split(",") if x.strip()]
            payload = {
                "id": args.id or "",
                "ts": args.ts or utc_now_iso(),
                "kind": args.kind or "",
                "tier": args.tier,
                "status": args.status or "",
                "target": args.target or "",
                "summary": args.summary or "",
                "evidence": ev_list,
                "check": args.check or "",
                "proposed_by": args.proposed_by or "",
                "decided_by": args.decided_by or "",
            }
        try:
            saved = log_entry(
                root,
                payload,
                allow_tier0_note=bool(args.allow_tier0_note),
                human_approved=bool(args.human_approved),
            )
        except Exception as exc:
            print(json.dumps({"ok": False, "error": str(exc)}))
            return 1
        print(json.dumps({"ok": True, "entry": saved}, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
