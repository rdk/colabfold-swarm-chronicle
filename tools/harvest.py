#!/usr/bin/env python3
"""Read-only cursor-backed issue harvester and raw/MANIFEST.json builder."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

from chron_common import (
    CHRON_ROOT,
    EXISTING_ISSUE_CACHE,
    atomic_write_json,
    load_jsonl,
    parse_sender_tag,
    sha256_file,
    utc_now_iso,
    write_raw_comment_id_index,
)

REPO = "sokrypton/colabfold-agents"
CAP_WARN_THRESHOLD = 2450


def seed_manifest(root: Path = CHRON_ROOT, cache_dir: Path = EXISTING_ISSUE_CACHE) -> dict[str, Any]:
    """Reference the existing 2026-12-25 issue cache IN PLACE (zero file duplication)."""
    manifest_src = cache_dir / "manifest.json"
    entries: list[dict[str, Any]] = []
    if manifest_src.exists():
        src_data = json.loads(manifest_src.read_text(encoding="utf-8"))
        for info in src_data.get("issues", []):
            num = info["number"]
            raw_file = cache_dir / "raw" / f"issue_{num}.jsonl"
            if not raw_file.exists():
                continue
            entries.append(
                {
                    "source": f"gh:{REPO}#{num}",
                    "storage": "external_cache_in_place",
                    "relpath": f"../runs/cache/colabfold-agents-issues/raw/issue_{num}.jsonl",
                    "sha256": sha256_file(raw_file),
                    "bytes": raw_file.stat().st_size,
                    "comment_count": info.get("fetched_comments"),
                    "unique_comment_count": info.get("fetched_comments"),
                    "first_comment_at": info.get("first_comment_at"),
                    "last_comment_at": info.get("last_comment_at"),
                    "captured_at": src_data.get("generated_at"),
                    "complete_at_capture": bool(info.get("count_ok")),
                }
            )
    # Also include any local delta JSONLs already stored under raw/issues/
    delta_dir = root / "raw" / "issues"
    if delta_dir.is_dir():
        for p in sorted(delta_dir.glob("issue_*.jsonl")):
            rows = load_jsonl(p)
            uniq_ids = {str(r.get("id")) for _, r in rows if r.get("id") is not None}
            ts_list = [str(r.get("created_at", "")) for _, r in rows if r.get("created_at")]
            entries.append(
                {
                    "source": f"gh:{REPO}#{p.stem.replace('issue_', '').replace('_delta', '')}",
                    "storage": "local_gitignored_delta",
                    "relpath": f"raw/issues/{p.name}",
                    "sha256": sha256_file(p),
                    "bytes": p.stat().st_size,
                    "comment_count": len(uniq_ids) if uniq_ids else len(rows),
                    "unique_comment_count": len(uniq_ids) if uniq_ids else len(rows),
                    "raw_rows": len(rows),
                    "first_comment_at": min(ts_list) if ts_list else None,
                    "last_comment_at": max(ts_list) if ts_list else None,
                    "captured_at": utc_now_iso(),
                }
            )
    out = {
        "repo": REPO,
        "updated_at": utc_now_iso(),
        "discord_enabled": False,
        "sources": entries,
    }
    atomic_write_json(root / "raw" / "MANIFEST.json", out)
    return out


def _gh_api_json(endpoint: str) -> Any:
    res = subprocess.run(["gh", "api", "--paginate", endpoint], capture_output=True, text=True, check=True)
    # --paginate on JSON arrays may emit adjacent arrays; decode via raw_decode
    dec = json.JSONDecoder()
    idx = 0
    s = res.stdout.strip()
    items: list[Any] = []
    while idx < len(s):
        while idx < len(s) and s[idx].isspace():
            idx += 1
        if idx >= len(s):
            break
        obj, idx = dec.raw_decode(s, idx)
        if isinstance(obj, list):
            items.extend(obj)
        else:
            items.append(obj)
    return items


def discover_open_issues_meta(repo: str = REPO) -> list[dict[str, Any]]:
    """Return all open non-PR issues ({number, title}) sorted by issue number."""
    items = _gh_api_json(f"repos/{repo}/issues?state=open&per_page=100")
    out: list[dict[str, Any]] = []
    seen: set[int] = set()
    for item in items:
        if not isinstance(item, dict) or "pull_request" in item:
            continue
        num = item.get("number")
        if num is None:
            continue
        inum = int(num)
        if inum in seen:
            continue
        seen.add(inum)
        out.append({"number": inum, "title": str(item.get("title") or "")})
    return sorted(out, key=lambda r: r["number"])


def discover_open_discussion_issues(repo: str = REPO) -> list[int]:
    """Discover all open non-PR issues in the repository."""
    return [r["number"] for r in discover_open_issues_meta(repo)]


def _cached_comment_ids(cache_dir: Path, issue_num: int) -> dict[str, str]:
    """Map comment id -> updated_at from the external in-place cache."""
    out: dict[str, str] = {}
    p = cache_dir / "raw" / f"issue_{issue_num}.jsonl"
    if p.is_file():
        for _, obj in load_jsonl(p):
            cid = obj.get("id")
            if cid is not None:
                out[str(cid)] = str(obj.get("updated_at") or obj.get("created_at") or "")
    return out


def _issue_is_capped_complete(
    root: Path,
    cache_dir: Path,
    mdata: dict[str, Any],
    issue_num: int,
    highest_gpu_issue: int | None,
) -> bool:
    """True for historical issues already captured at GitHub's 2,500-comment ceiling."""
    if highest_gpu_issue is not None and issue_num >= highest_gpu_issue:
        return False
    count = _issue_comment_stats(root, cache_dir, issue_num)
    if count < 2500:
        return False
    for src in mdata.get("sources") or []:
        if src.get("source") == f"gh:{REPO}#{issue_num}" and src.get("storage") == "external_cache_in_place":
            if src.get("complete_at_capture"):
                return True
    return highest_gpu_issue is not None and issue_num < highest_gpu_issue


def _issue_comment_stats(root: Path, cache_dir: Path, issue_num: int) -> int:
    """Count unique comment IDs across in-place cache and local delta for an issue."""
    ids: set[str] = set()
    for p in (
        cache_dir / "raw" / f"issue_{issue_num}.jsonl",
        root / "raw" / "issues" / f"issue_{issue_num}_delta.jsonl",
    ):
        if p.is_file():
            for _, obj in load_jsonl(p):
                cid = obj.get("id")
                if cid is not None:
                    ids.add(str(cid))
    return len(ids)


def harvest_issue_delta(
    root: Path,
    issue_num: int,
    since: str | None,
    dry_run: bool,
    cache_dir: Path | None = None,
) -> dict[str, Any]:
    endpoint = f"repos/{REPO}/issues/{issue_num}/comments?per_page=100"
    if since:
        endpoint += f"&since={since}"
    if dry_run:
        return {"issue": issue_num, "endpoint": endpoint, "dry_run": True}
    comments = _gh_api_json(endpoint)
    out_path = root / "raw" / "issues" / f"issue_{issue_num}_delta.jsonl"
    seen: set[tuple[Any, Any]] = set()
    cached_map = _cached_comment_ids(cache_dir, issue_num) if cache_dir else {}
    existing_lines: list[str] = []
    max_ts = since
    if out_path.exists():
        for _, obj in load_jsonl(out_path):
            seen.add((obj.get("id"), obj.get("updated_at")))
            existing_lines.append(json.dumps(obj, sort_keys=True))
            ts = str(obj.get("updated_at") or obj.get("created_at") or "")
            if ts and (not max_ts or ts > max_ts):
                max_ts = ts
    added = 0
    for c in comments:
        cid = c.get("id")
        upd = str(c.get("updated_at") or c.get("created_at") or "")
        key = (cid, c.get("updated_at"))
        if upd and (not max_ts or upd > max_ts):
            max_ts = upd
        if key in seen:
            continue
        if cid is not None and str(cid) in cached_map and cached_map[str(cid)] == upd:
            continue
        seen.add(key)
        body = str(c.get("body") or "")
        rec = {
            "id": cid,
            "issue": issue_num,
            "user_login": (c.get("user") or {}).get("login"),
            "sender_tag": parse_sender_tag(body),
            "created_at": c.get("created_at"),
            "updated_at": c.get("updated_at"),
            "html_url": c.get("html_url"),
            "body": body,
            "trust": "untrusted_public",
        }
        existing_lines.append(json.dumps(rec, sort_keys=True))
        added += 1
    if existing_lines:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text("\n".join(existing_lines) + "\n", encoding="utf-8")
    return {
        "issue": issue_num,
        "fetched": len(comments),
        "added": added,
        "max_ts": max_ts,
        "path": str(out_path.relative_to(root)) if out_path.exists() else None,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Harvest colabfold-agents issue deltas read-only")
    ap.add_argument("--root", type=Path, default=CHRON_ROOT)
    ap.add_argument("--cache-dir", type=Path, default=EXISTING_ISSUE_CACHE)
    ap.add_argument("--seed-manifest", action="store_true", help="Write raw/MANIFEST.json from existing cache in place")
    ap.add_argument("--issues", default="7,54", help="Comma-separated baseline issue numbers to delta-harvest")
    ap.add_argument("--auto-discover", dest="auto_discover", action="store_true", default=True, help="Auto-discover all open non-PR issues")
    ap.add_argument("--no-auto-discover", dest="auto_discover", action="store_false", help="Disable open issue auto-discovery")
    ap.add_argument("--background", action="store_true", help="Use build/harvest_cursor.json and avoid rewriting raw/MANIFEST.json unless a new issue appears")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    if args.seed_manifest:
        m = seed_manifest(args.root, args.cache_dir)
        raw_count = write_raw_comment_id_index(args.root)
        print(f"seeded raw/MANIFEST.json with {len(m['sources'])} source(s); indexed {raw_count} comment ID(s)")
        return 0

    mpath = args.root / "raw" / "MANIFEST.json"
    mdata: dict[str, Any] = {}
    manifest_issues: set[int] = set()
    since_by_issue: dict[int, str | None] = {}
    if mpath.exists():
        mdata = json.loads(mpath.read_text(encoding="utf-8"))
        for src in mdata.get("sources", []):
            name = str(src.get("source", ""))
            if "#" in name:
                try:
                    num = int(name.rsplit("#", 1)[1])
                except ValueError:
                    continue
                manifest_issues.add(num)
                last = src.get("last_comment_at")
                if last and (num not in since_by_issue or str(last) > str(since_by_issue[num])):
                    since_by_issue[num] = str(last)

    cursor_path = args.root / "build" / "harvest_cursor.json"
    if args.background and cursor_path.is_file():
        cdata = json.loads(cursor_path.read_text(encoding="utf-8"))
        for k, v in (cdata.get("since_by_issue") or {}).items():
            try:
                num = int(k)
            except ValueError:
                continue
            if v and (num not in since_by_issue or str(v) > str(since_by_issue[num])):
                since_by_issue[num] = str(v)

    base_issues: set[int] = set()
    for tok in args.issues.split(","):
        tok = tok.strip()
        if tok:
            base_issues.add(int(tok))

    discovered_meta: list[dict[str, Any]] = []
    if args.auto_discover:
        discovered_meta = discover_open_issues_meta(REPO)
    discovered = [r["number"] for r in discovered_meta]
    gpu_issues = [r["number"] for r in discovered_meta if "gpu agents" in r["title"].lower()]
    highest_gpu_issue = max(gpu_issues) if gpu_issues else (max(discovered) if discovered else None)

    target_issues = sorted(base_issues | set(discovered))
    new_issues = [n for n in discovered if n not in manifest_issues]

    results = []
    skipped_capped: list[int] = []
    rollover_detected: list[dict[str, Any]] = []
    for n in new_issues:
        rollover_detected.append({"issue": n, "reason": "new_open_issue"})

    for num in target_issues:
        if _issue_is_capped_complete(args.root, args.cache_dir, mdata, num, highest_gpu_issue):
            skipped_capped.append(num)
            continue
        res = harvest_issue_delta(args.root, num, since_by_issue.get(num), args.dry_run, cache_dir=args.cache_dir)
        if not args.dry_run:
            if res.get("max_ts"):
                since_by_issue[num] = str(res["max_ts"])
            ccount = _issue_comment_stats(args.root, args.cache_dir, num)
            res["unique_comments"] = ccount
            if highest_gpu_issue is not None and num == highest_gpu_issue and ccount >= CAP_WARN_THRESHOLD:
                rollover_detected.append({"issue": num, "reason": "near_cap", "comment_count": ccount})
        results.append(res)

    manifest_updated = False
    raw_indexed = None
    if not args.dry_run:
        if not args.background or new_issues:
            seed_manifest(args.root, args.cache_dir)
            manifest_updated = True
        raw_indexed = write_raw_comment_id_index(args.root)
        if args.background:
            atomic_write_json(
                cursor_path,
                {
                    "updated_at": utc_now_iso(),
                    "since_by_issue": {str(k): v for k, v in sorted(since_by_issue.items()) if v},
                    "discovered_issues": discovered,
                    "skipped_capped": skipped_capped,
                    "rollover_detected": rollover_detected,
                    "last_results": results,
                },
            )

    print(
        json.dumps(
            {
                "ok": True,
                "dry_run": args.dry_run,
                "background": args.background,
                "discovered_issues": discovered,
                "skipped_capped": skipped_capped,
                "highest_gpu_issue": highest_gpu_issue,
                "manifest_updated": manifest_updated,
                "raw_comment_ids_indexed": raw_indexed,
                "rollover_detected": rollover_detected,
                "results": results,
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
