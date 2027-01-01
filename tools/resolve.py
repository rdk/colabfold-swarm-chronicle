#!/usr/bin/env python3
"""Pin/refresh cross-repo inputs.lock.json for colabfold-chronicle."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

from chron_common import (
    AGENTS_MIRROR_DIR,
    CHRON_ROOT,
    DEV_NOTES_DIR,
    INLINE_LINK_RE,
    LIT_DIR,
    STATE_DIR,
    atomic_write_json,
    atomic_write_text,
    load_json_dir_readonly,
    load_jsonl,
    load_repo_records,
    utc_now_iso,
)


def _git_head(path: Path) -> str:
    if not (path / ".git").exists():
        return ""
    res = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"], capture_output=True, text=True, check=False)
    return res.stdout.strip() if res.returncode == 0 else ""


def _collect_cited_lit_ids(root: Path) -> set[str]:
    recs = load_repo_records(root)
    cited: set[str] = set()
    for ev in recs["events"]:
        for key in ("cites", "evidence"):
            for ref in ev.get(key) or []:
                s = str(ref)
                if s.startswith(("lit:", "trick:", "obs:")):
                    cited.add(s)
    for coll in ("arcs", "lessons", "essays", "chapters"):
        for item in recs[coll].values():
            meta = item["meta"]
            for key in ("cites", "evidence", "support", "covers"):
                for ref in meta.get(key) or []:
                    s = str(ref)
                    if s.startswith(("lit:", "trick:", "obs:")):
                        cited.add(s)
            for ref in INLINE_LINK_RE.findall(item["body"]):
                if ref.startswith(("lit:", "trick:", "obs:")):
                    cited.add(ref)
    return cited


def _collect_cited_comment_ids(root: Path) -> set[str]:
    recs = load_repo_records(root)
    cited: set[str] = set()
    for coll in ("dispatches", "arcs", "lessons", "essays", "chapters"):
        for item in recs[coll].values():
            meta = item["meta"]
            for key in ("cites", "evidence", "support", "covers"):
                for ref in meta.get(key) or []:
                    s = str(ref)
                    if s.startswith("cmt:gh-"):
                        cited.add(s[len("cmt:gh-") :])
            for en in meta.get("evidence_notes") or []:
                if isinstance(en, dict):
                    for ref in en.get("refs") or []:
                        s = str(ref)
                        if s.startswith("cmt:gh-"):
                            cited.add(s[len("cmt:gh-") :])
            for ref in INLINE_LINK_RE.findall(item["body"]):
                if ref.startswith("cmt:gh-"):
                    cited.add(ref[len("cmt:gh-") :])
    return cited


def _resolve_comment_urls(root: Path, cids: set[str]) -> dict[str, str]:
    if not cids:
        return {}
    found: dict[str, str] = {}
    prefix = "https://github.com/sokrypton/"
    for r in load_json_dir_readonly(STATE_DIR / "comments"):
        cid = r.get("comment_id")
        if cid is not None and str(cid) in cids:
            u = str(r.get("url") or "").strip()
            if u.startswith(prefix):
                found[f"cmt:gh-{cid}"] = u
    pdir = root / "raw" / "prs"
    if pdir.is_dir():
        for p in sorted(pdir.glob("*_comments*.jsonl")):
            if not p.is_file():
                continue
            for _, obj in load_jsonl(p):
                cid = obj.get("id")
                if cid is not None and str(cid) in cids and f"cmt:gh-{cid}" not in found:
                    u = str(obj.get("html_url") or "").strip()
                    if u.startswith(prefix):
                        found[f"cmt:gh-{cid}"] = u
    mpath = root / "raw" / "MANIFEST.json"
    if mpath.is_file():
        mdata = json.loads(mpath.read_text(encoding="utf-8"))
        for src in mdata.get("sources") or []:
            rel = src.get("relpath")
            sname = str(src.get("source") or "")
            if not rel:
                continue
            p = Path(rel)
            if not p.is_absolute():
                p = root / p
            if not p.is_file():
                continue
            inum = sname.split("#", 1)[1] if sname.startswith("gh:sokrypton/colabfold-agents#") else ""
            for _, obj in load_jsonl(p):
                cid = obj.get("id")
                if cid is None:
                    cid = obj.get("comment_id")
                if cid is None or str(cid) not in cids or f"cmt:gh-{cid}" in found:
                    continue
                u = str(obj.get("html_url") or "").strip()
                if not u and inum:
                    u = f"https://github.com/sokrypton/colabfold-agents/issues/{inum}#issuecomment-{cid}"
                if u.startswith(prefix):
                    found[f"cmt:gh-{cid}"] = u
    return dict(sorted(found.items()))


def sync_pin(root: Path = CHRON_ROOT, lit_dir: Path = LIT_DIR) -> dict:
    manifest = json.loads((lit_dir / "export" / "manifest.json").read_text(encoding="utf-8"))
    all_ids = manifest.get("ids") or {}
    cited_ids: dict[str, dict[str, object]] = {}
    for cid in sorted(_collect_cited_lit_ids(root)):
        entry = all_ids.get(cid)
        if isinstance(entry, dict):
            cited_ids[cid] = {
                "status": entry.get("status", "active"),
                "title": entry.get("title", ""),
                "type": entry.get("type", cid.split(":", 1)[0]),
            }
    comment_urls = _resolve_comment_urls(root, _collect_cited_comment_ids(root))
    lock = {
        "pinned_at": utc_now_iso(),
        "colabfold_lit": {
            "contract_version": manifest.get("contract_version"),
            "content_hash": manifest.get("content_hash"),
            "counts": manifest.get("counts"),
            "cited_ids": cited_ids,
        },
        "comment_urls": comment_urls,
        "colabfold_dev_notes_head": _git_head(DEV_NOTES_DIR),
        "colabfold_agents_head": _git_head(AGENTS_MIRROR_DIR),
    }
    atomic_write_json(root / "inputs.lock.json", lock)
    return lock


def check_xref(root: Path = CHRON_ROOT, lit_dir: Path = LIT_DIR, apply: bool = False) -> dict:
    """Check xref_wanted.jsonl requests against colabfold-lit/export/manifest.json."""
    xfile = root / "xref_wanted.jsonl"
    rows = [obj for _, obj in load_jsonl(xfile)] if xfile.is_file() else []
    manifest = json.loads((lit_dir / "export" / "manifest.json").read_text(encoding="utf-8"))
    all_ids = manifest.get("ids") or {}
    now = utc_now_iso()
    updated_rows: list[dict] = []
    fulfilled = 0
    opened = 0
    items: list[dict] = []
    for row in rows:
        sid = str(row.get("suggested_id") or "")
        new_row = dict(row)
        if sid and sid in all_ids:
            fulfilled += 1
            new_row["status"] = "fulfilled"
            new_row["fulfilled_id"] = sid
            new_row["fulfilled_at"] = row.get("fulfilled_at") or now
            items.append({"suggested_id": sid, "status": "fulfilled", "fulfilled_id": sid})
        else:
            opened += 1
            new_row["status"] = "open"
            items.append({"suggested_id": sid, "status": "open"})
        updated_rows.append(new_row)
    if apply and xfile.is_file():
        atomic_write_text(
            xfile,
            "\n".join(json.dumps(r, sort_keys=True) for r in updated_rows) + ("\n" if updated_rows else ""),
        )
    return {"total": len(rows), "fulfilled": fulfilled, "open": opened, "applied": apply, "items": items}


def main() -> int:
    ap = argparse.ArgumentParser(description="Manage inputs.lock.json pins and xref_wanted.jsonl status")
    ap.add_argument("cmd", choices=["sync-pin", "check-xref"])
    ap.add_argument("--root", type=Path, default=CHRON_ROOT)
    ap.add_argument("--lit-dir", type=Path, default=LIT_DIR)
    ap.add_argument("--apply", action="store_true", help="Write fulfillment status back to xref_wanted.jsonl (for check-xref)")
    args = ap.parse_args()
    if args.cmd == "check-xref":
        res = check_xref(args.root, args.lit_dir, apply=args.apply)
        print(json.dumps(res, indent=2))
        return 0
    lock = sync_pin(args.root, args.lit_dir)
    print(json.dumps(lock, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
