#!/usr/bin/env python3
"""Pure-stdlib read-only actor telemetry sync from PARTICIPANTS CSV and local corpus."""

from __future__ import annotations

import argparse
import csv
import io
import json
import re
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

from chron_common import CHRON_ROOT, atomic_write_json, load_jsonl, loads_strict_json, parse_routing_header

REPO = "sokrypton/colabfold-agents"
_AUTO_WORK_RE = re.compile(r"^Participant tracked in PARTICIPANTS\.md \(\d+ credited commits?, \d+ messages?\)$")


def _slugify(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s or "unknown"


def _fetch_live_csv(repo: str = REPO) -> str:
    res = subprocess.run(
        ["gh", "api", "-H", "Accept: application/vnd.github.raw", f"repos/{repo}/contents/participants/participant-activity.csv"],
        capture_output=True,
        text=True,
        check=True,
    )
    return res.stdout


def _scan_local_corpus(root: Path) -> dict[str, dict[str, Any]]:
    mpath = root / "raw" / "MANIFEST.json"
    if not mpath.is_file():
        return {}
    mdata = loads_strict_json(mpath.read_text(encoding="utf-8"))
    by_issue_comment: dict[int, dict[str, dict[str, Any]]] = {}
    for src in mdata.get("sources") or []:
        rel = str(src.get("relpath") or "")
        sname = str(src.get("source") or "")
        if "#" not in sname or not rel:
            continue
        try:
            inum = int(sname.rsplit("#", 1)[1])
        except ValueError:
            continue
        p = Path(rel)
        if not p.is_absolute():
            p = root / p
        if not p.is_file():
            continue
        bucket = by_issue_comment.setdefault(inum, {})
        for _, obj in load_jsonl(p):
            cid = obj.get("id")
            if cid is None:
                continue
            k = str(cid)
            prev = bucket.get(k)
            if prev is None or str(obj.get("updated_at") or "") >= str(prev.get("updated_at") or ""):
                bucket[k] = obj

    stats: dict[str, dict[str, Any]] = {}
    for inum in sorted(by_issue_comment):
        for c in by_issue_comment[inum].values():
            sender, arrow, _ = parse_routing_header(str(c.get("body") or ""))
            if not sender:
                continue
            st = stats.setdefault(sender, {"count": 0, "issues": set(), "last_seen": "", "ascii": 0})
            st["count"] += 1
            st["issues"].add(inum)
            if arrow == "ascii":
                st["ascii"] += 1
            ts = str(c.get("created_at") or "")
            if ts and ts > st["last_seen"]:
                st["last_seen"] = ts
    return stats


def _int_or_zero(val: Any) -> int:
    try:
        return int(val)
    except (TypeError, ValueError):
        return 0


def sync_actors(
    root: Path = CHRON_ROOT,
    csv_text: str | None = None,
    add_missing: bool = False,
    apply: bool = False,
) -> dict[str, Any]:
    reg_path = root / "actors" / "registry.json"
    reg_doc = loads_strict_json(reg_path.read_text(encoding="utf-8"))
    actors: dict[str, dict[str, Any]] = reg_doc.get("actors", {})

    if csv_text is None:
        csv_text = _fetch_live_csv(REPO)
    csv_rows = list(csv.DictReader(io.StringIO(csv_text)))

    login_counts = Counter(str(r.get("github_login") or "").lower() for r in csv_rows if r.get("github_login"))
    shared_logins = {lg for lg, cnt in login_counts.items() if cnt > 1}

    # Build lookup maps for existing actors
    by_tag: dict[str, list[str]] = {}
    by_alias: dict[str, list[str]] = {}
    by_gh_id_primary: dict[str, list[str]] = {}
    by_login_primary: dict[str, list[str]] = {}
    for aid, a in actors.items():
        by_tag.setdefault(str(a.get("tag") or "").upper(), []).append(aid)
        for al in a.get("aliases") or []:
            by_alias.setdefault(str(al).upper(), []).append(aid)
        if not a.get("participant_csv_rolled_into"):
            gid = a.get("github_account_id")
            if gid is not None:
                by_gh_id_primary.setdefault(str(gid), []).append(aid)
            for h in a.get("host_accounts") or []:
                by_login_primary.setdefault(str(h).lower(), []).append(aid)

    updated_csv: list[str] = []
    added_csv: list[str] = []
    ambiguous: list[dict[str, Any]] = []

    for row in csv_rows:
        pname = str(row.get("participant") or "").strip()
        login = str(row.get("github_login") or "").strip()
        gid = str(row.get("github_account_id") or "").strip()
        if not pname:
            continue

        matched_aid: str | None = None
        candidates = list(dict.fromkeys(by_tag.get(pname.upper(), []) + by_alias.get(pname.upper(), [])))
        if len(candidates) == 1:
            matched_aid = candidates[0]
        elif len(candidates) > 1:
            ambiguous.append({"participant": pname, "login": login, "candidates": candidates})
            continue
        elif login.lower() not in shared_logins:
            id_cands = by_gh_id_primary.get(gid, []) if gid else []
            lg_cands = by_login_primary.get(login.lower(), []) if login else []
            c2 = list(dict.fromkeys(id_cands or lg_cands))
            # Filter out sokrypton-like teams if somehow sharing ID
            if len(c2) == 1:
                matched_aid = c2[0]
            elif len(c2) > 1:
                ambiguous.append({"participant": pname, "login": login, "candidates": c2})
                continue

        if matched_aid is not None:
            a = actors[matched_aid]
            if a.get("participant_csv_rolled_into"):
                # Never overwrite rolled-in sub-tag with total commits
                continue
            a["participant_csv_rank"] = _int_or_zero(row.get("rank"))
            a["participant_csv_total_commits"] = _int_or_zero(row.get("total_commits"))
            a["participant_csv_faster_commits"] = _int_or_zero(row.get("faster_commits"))
            a["participant_csv_warp_commits"] = _int_or_zero(row.get("warp_commits"))
            a["participant_csv_messages"] = _int_or_zero(row.get("messages"))
            a["participant_csv_snapshot"] = str(row.get("snapshot_utc") or "")
            if gid and a.get("github_account_id") is None:
                a["github_account_id"] = int(gid) if gid.isdigit() else gid
            if _AUTO_WORK_RE.match(str(a.get("work") or "")):
                tot = _int_or_zero(row.get("total_commits"))
                msgs = _int_or_zero(row.get("messages"))
                a["work"] = f"Participant tracked in PARTICIPANTS.md ({tot} credited commits, {msgs} messages)"
            updated_csv.append(matched_aid)
        elif add_missing:
            aid = f"agent:{_slugify(pname)}"
            if aid in actors:
                ambiguous.append({"participant": pname, "login": login, "candidates": [aid], "reason": "slug_collision"})
                continue
            msgs = _int_or_zero(row.get("messages"))
            tot = _int_or_zero(row.get("total_commits"))
            last_post = str(row.get("last_post_utc") or "")
            first_seen = last_post[:10] if last_post else str(row.get("snapshot_utc") or "")[:10]
            kind = "human" if msgs == 0 else "bot_team"
            actors[aid] = {
                "aliases": [login] if login and login.lower() != pname.lower() else [],
                "first_seen": first_seen or "2026-12-28",
                "github_account_id": int(gid) if gid.isdigit() else gid,
                "handle_visibility": "public_gh",
                "host_accounts": [login] if login else [],
                "id": aid,
                "issues_seen": [],
                "kind": kind,
                "last_seen": last_post,
                "message_count_corpus": 0,
                "participant_csv_faster_commits": _int_or_zero(row.get("faster_commits")),
                "participant_csv_messages": msgs,
                "participant_csv_rank": _int_or_zero(row.get("rank")),
                "participant_csv_snapshot": str(row.get("snapshot_utc") or ""),
                "participant_csv_total_commits": tot,
                "participant_csv_warp_commits": _int_or_zero(row.get("warp_commits")),
                "tag": pname,
                "work": f"Participant tracked in PARTICIPANTS.md ({tot} credited commits, {msgs} messages)",
            }
            by_tag.setdefault(pname.upper(), []).append(aid)
            added_csv.append(aid)

    # Refresh local corpus message_count_corpus, issues_seen, last_seen
    corpus_stats = _scan_local_corpus(root)
    updated_corpus: list[str] = []
    unregistered_corpus: list[dict[str, Any]] = []
    tag_lookup: dict[str, str] = {}
    for aid, a in actors.items():
        tag_lookup[str(a.get("tag") or "").upper()] = aid
        for al in a.get("aliases") or []:
            tag_lookup[str(al).upper()] = aid
    for tag_u, st in sorted(corpus_stats.items()):
        aid = tag_lookup.get(tag_u)
        if aid is None:
            unregistered_corpus.append({"tag": tag_u, "count": st["count"]})
            continue
        a = actors[aid]
        a["message_count_corpus"] = st["count"]
        existing_issues = {int(x) for x in (a.get("issues_seen") or []) if str(x).isdigit()}
        a["issues_seen"] = sorted(existing_issues | st["issues"])
        if st["last_seen"] and st["last_seen"] > str(a.get("last_seen") or ""):
            a["last_seen"] = st["last_seen"]
        if st["ascii"]:
            a["ascii_arrow_messages"] = st["ascii"]
        updated_corpus.append(aid)

    reg_doc["actors"] = dict(sorted(actors.items()))
    if apply and not ambiguous:
        atomic_write_json(reg_path, reg_doc)

    return {
        "ok": not ambiguous,
        "applied": bool(apply and not ambiguous),
        "total_actors": len(actors),
        "csv_rows": len(csv_rows),
        "updated_csv": len(updated_csv),
        "added_csv": added_csv,
        "updated_corpus": len(updated_corpus),
        "ambiguous": ambiguous,
        "unregistered_corpus": sorted(unregistered_corpus, key=lambda r: (-r["count"], r["tag"])),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Sync actors/registry.json telemetry from PARTICIPANTS CSV and local corpus")
    ap.add_argument("--root", type=Path, default=CHRON_ROOT)
    ap.add_argument("--csv-file", type=Path, default=None, help="Read participant-activity.csv from disk instead of gh api")
    ap.add_argument("--add-missing", action="store_true", help="Add new CSV participants missing from actors/registry.json")
    ap.add_argument("--apply", action="store_true", help="Write updated actors/registry.json atomically")
    args = ap.parse_args()

    csv_text = args.csv_file.read_text(encoding="utf-8") if args.csv_file else None
    res = sync_actors(args.root, csv_text=csv_text, add_missing=args.add_missing, apply=args.apply)
    print(json.dumps(res, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
