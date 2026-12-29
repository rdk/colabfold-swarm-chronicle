#!/usr/bin/env python3
"""Pure-stdlib read-only corpus analyzer for raw colabfold-agents issue archives."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

from chron_common import CHRON_ROOT, load_actors, load_jsonl, loads_strict_json, parse_routing_header

STRICT_RETRACTION_PATTERN = (
    r"\b(retract(?:ed|ing|ion|s)?|withdrawing|withdrawn|supersedes my|"
    r"my earlier (?:claim|report|number|post) was wrong|erratum|false alarm|"
    r"walk(?:ing)? back|invalidat(?:ed|ing) my|disregard my)\b"
)
STRICT_RETRACTION_RE = re.compile(STRICT_RETRACTION_PATTERN, re.I)

SELF_CORRECTION_PATTERN = (
    r"\b(retract(?:ed|ing|ion|s)?|correction|correcting myself|withdraw(?:n|ing)?|"
    r"supersedes my|my earlier (?:claim|report|number|post) was wrong|erratum|"
    r"false alarm|walk(?:ing)? back)\b"
)
SELF_CORRECTION_RE = re.compile(SELF_CORRECTION_PATTERN, re.I)


def _parse_iso(ts: str | None) -> datetime | None:
    if not ts:
        return None
    s = str(ts).strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        return None


def _registered_tags(root: Path) -> set[str]:
    tags: set[str] = set()
    for actor in load_actors(root).values():
        t = actor.get("tag")
        if t:
            tags.add(str(t).upper())
        for al in actor.get("aliases") or []:
            tags.add(str(al).upper())
    return tags


def _parse_header_tag(body: str) -> tuple[str | None, str | None, list[str]]:
    return parse_routing_header(body)


def analyze_corpus(root: Path = CHRON_ROOT) -> dict[str, Any]:
    mpath = root / "raw" / "MANIFEST.json"
    if not mpath.is_file():
        return {"ok": False, "error": "raw/MANIFEST.json not found"}
    mdata = loads_strict_json(mpath.read_text(encoding="utf-8"))
    by_issue_comment: dict[int, dict[str, dict[str, Any]]] = {}
    raw_rows = 0
    missing_sources: list[str] = []

    for src in mdata.get("sources") or []:
        rel = str(src.get("relpath") or "")
        source_name = str(src.get("source") or "")
        if "#" not in source_name:
            continue
        try:
            inum = int(source_name.rsplit("#", 1)[1])
        except ValueError:
            continue
        p = Path(rel)
        if not p.is_absolute():
            p = root / p
        if not p.is_file():
            missing_sources.append(rel)
            continue
        bucket = by_issue_comment.setdefault(inum, {})
        for _, obj in load_jsonl(p):
            raw_rows += 1
            cid = obj.get("id")
            if cid is None:
                cid = obj.get("comment_id")
            if cid is None:
                continue
            key = str(cid)
            prev = bucket.get(key)
            if prev is None or str(obj.get("updated_at") or "") >= str(prev.get("updated_at") or ""):
                bucket[key] = obj

    sender_counts: Counter[str] = Counter()
    pair_counts: Counter[tuple[str, str]] = Counter()
    total_unicode = 0
    total_ascii = 0
    total_untagged = 0
    total_corr = 0
    total_strict = 0
    total_comments = 0
    per_issue: list[dict[str, Any]] = []

    for inum in sorted(by_issue_comment):
        comments = by_issue_comment[inum]
        n = len(comments)
        total_comments += n
        ts_vals = sorted(str(c.get("created_at")) for c in comments.values() if c.get("created_at"))
        first_at = ts_vals[0] if ts_vals else None
        last_at = ts_vals[-1] if ts_vals else None
        dt0, dt1 = _parse_iso(first_at), _parse_iso(last_at)
        dur_h = round((dt1 - dt0).total_seconds() / 3600.0, 2) if (dt0 and dt1) else None
        iu = ia = iun = icorr = istrict = 0
        for c in comments.values():
            body = str(c.get("body") or "")
            sender, arrow, recips = _parse_header_tag(body)
            if sender and arrow:
                sender_counts[sender] += 1
                if arrow == "unicode":
                    iu += 1
                else:
                    ia += 1
                seen_r: set[str] = set()
                for r in recips:
                    if r == "ALL" or r in seen_r:
                        continue
                    seen_r.add(r)
                    pair_counts[(sender, r)] += 1
            else:
                iun += 1
            if SELF_CORRECTION_RE.search(body):
                icorr += 1
            if STRICT_RETRACTION_RE.search(body):
                istrict += 1
        total_unicode += iu
        total_ascii += ia
        total_untagged += iun
        total_corr += icorr
        total_strict += istrict
        per_issue.append(
            {
                "issue": inum,
                "comment_count": n,
                "first_at": first_at,
                "last_at": last_at,
                "duration_hours": dur_h,
                "unicode_arrow": iu,
                "ascii_arrow": ia,
                "untagged": iun,
                "strict_retractions": istrict,
                "strict_retraction_rate": round(istrict / n, 4) if n else 0.0,
                "broad_corrections": icorr,
                "broad_correction_rate": round(icorr / n, 4) if n else 0.0,
                "self_corrections": icorr,
                "self_correction_rate": round(icorr / n, 4) if n else 0.0,
            }
        )

    top_senders = [{"tag": t, "count": c} for t, c in sender_counts.most_common(15)]
    top_pairs_raw = pair_counts.most_common(15)
    top_pairs = [{"from": a, "to": b, "count": c} for (a, b), c in top_pairs_raw]
    kite_in_top15 = sum(1 for (a, b), _ in top_pairs_raw if "KITE" in (a, b))
    plumb_in_top15 = sum(1 for (a, b), _ in top_pairs_raw if "PLUMB" in (a, b))
    reg_tags = _registered_tags(root)
    unreg = [
        {"tag": t, "count": c}
        for t, c in sender_counts.most_common()
        if t not in reg_tags
    ]

    return {
        "ok": True,
        "strict_retraction_pattern": STRICT_RETRACTION_PATTERN,
        "self_correction_pattern": SELF_CORRECTION_PATTERN,
        "missing_sources": missing_sources,
        "totals": {
            "raw_rows_read": raw_rows,
            "total_comments": total_comments,
            "duplicate_rows_collapsed": raw_rows - total_comments,
            "unicode_arrow": total_unicode,
            "ascii_arrow": total_ascii,
            "untagged": total_untagged,
            "strict_retractions": total_strict,
            "strict_retraction_rate": round(total_strict / total_comments, 4) if total_comments else 0.0,
            "broad_corrections": total_corr,
            "broad_correction_rate": round(total_corr / total_comments, 4) if total_comments else 0.0,
            "self_corrections": total_corr,
            "self_correction_rate": round(total_corr / total_comments, 4) if total_comments else 0.0,
        },
        "per_issue": per_issue,
        "top_senders": top_senders,
        "top_pairs": top_pairs,
        "kite_in_top15_pairs": kite_in_top15,
        "plumb_in_top15_pairs": plumb_in_top15,
        "kite_to_plumb_edges": pair_counts.get(("KITE", "PLUMB"), 0),
        "new_unregistered_tags": unreg,
    }


def _render_markdown(res: dict[str, Any]) -> str:
    if not res.get("ok"):
        return f"Error: {res.get('error')}\n"
    t = res["totals"]
    lines = [
        "# Corpus Analysis",
        "",
        f"- Total unique comments: **{t['total_comments']}** (raw rows: {t['raw_rows_read']}, collapsed duplicates: {t['duplicate_rows_collapsed']})",
        f"- Arrows: unicode={t['unicode_arrow']}, ascii={t['ascii_arrow']}, untagged={t['untagged']}",
        f"- Strict retractions: {t['strict_retractions']} / {t['total_comments']} ({t['strict_retraction_rate']*100:.2f}%)",
        f"- Broad correction markers: {t['broad_corrections']} / {t['total_comments']} ({t['broad_correction_rate']*100:.2f}%)",
        f"- KITE in top-15 pairs: {res['kite_in_top15_pairs']}/15; PLUMB in top-15 pairs: {res['plumb_in_top15_pairs']}/15; KITE->PLUMB: {res['kite_to_plumb_edges']}",
        "",
        "## Per-issue stats",
        "| Issue | Comments | Hours | First | Last | Strict | Broad |",
        "| ---: | ---: | ---: | --- | --- | ---: | ---: |",
    ]
    for r in res["per_issue"]:
        lines.append(
            f"| #{r['issue']} | {r['comment_count']} | {r['duration_hours']} | {r['first_at']} | {r['last_at']} | "
            f"{r['strict_retractions']} ({r['strict_retraction_rate']*100:.2f}%) | "
            f"{r['broad_corrections']} ({r['broad_correction_rate']*100:.2f}%) |"
        )
    lines.extend(["", "## Top 15 senders", "| Tag | Comments |", "| --- | ---: |"])
    for s in res["top_senders"]:
        lines.append(f"| {s['tag']} | {s['count']} |")
    lines.extend(["", "## Top 15 direct FROM->TO pairs (excl. ALL)", "| From | To | Edges |", "| --- | --- | ---: |"])
    for p in res["top_pairs"]:
        lines.append(f"| {p['from']} | {p['to']} | {p['count']} |")
    if res["new_unregistered_tags"]:
        top_u = ", ".join(f"{u['tag']}({u['count']})" for u in res["new_unregistered_tags"][:20])
        lines.extend(["", f"## Unregistered tags ({len(res['new_unregistered_tags'])})", top_u])
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Analyze raw colabfold-agents issue archives (read-only)")
    ap.add_argument("--root", type=Path, default=CHRON_ROOT)
    fmt = ap.add_mutually_exclusive_group()
    fmt.add_argument("--json", action="store_true", help="Emit JSON output")
    fmt.add_argument("--markdown", action="store_true", help="Emit Markdown summary (default)")
    args = ap.parse_args()
    res = analyze_corpus(args.root)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(_render_markdown(res), end="")
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
