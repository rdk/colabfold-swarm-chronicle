#!/usr/bin/env python3
"""Build colabfold-chronicle exports and disposable SQLite FTS5 index."""

from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path
from typing import Any

from chron_common import (
    CHRON_ROOT,
    CONTRACT_VERSION,
    atomic_write_json,
    atomic_write_text,
    compute_content_hash,
    load_ids_lock,
    load_repo_records,
    loads_strict_json,
    utc_now_iso,
    write_raw_comment_id_index,
)


def _collect_edges(recs: dict[str, Any]) -> list[dict[str, str]]:
    edges: list[dict[str, str]] = []
    for ev in sorted(recs["events"], key=lambda r: str(r.get("id", ""))):
        eid = str(ev["id"])
        for a in ev.get("actors") or []:
            edges.append({"source": eid, "target": str(a), "relation": "actor"})
        for x in ev.get("evidence") or []:
            edges.append({"source": eid, "target": str(x), "relation": "evidence"})
        for c in ev.get("cites") or []:
            edges.append({"source": eid, "target": str(c), "relation": "cites"})
        for ar in ev.get("arcs") or []:
            edges.append({"source": eid, "target": str(ar), "relation": "in_arc"})
    for coll, rel_keys in (
        ("arcs", ("events", "cites")),
        ("lessons", ("support", "cites")),
        ("essays", ("covers", "cites")),
        ("chapters", ("covers", "cites")),
        ("dispatches", ("covers", "cites", "actors")),
    ):
        for rid, item in sorted(recs.get(coll, {}).items()):
            m = item["meta"]
            for rk in rel_keys:
                for tgt in m.get(rk) or []:
                    edges.append({"source": rid, "target": str(tgt), "relation": rk})
    return edges


def _build_sqlite(db_path: Path, recs: dict[str, Any]) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp.", suffix=".sqlite", dir=str(db_path.parent))
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        con = sqlite3.connect(str(tmp_path))
        cur = con.cursor()
        cur.executescript(
            """
            CREATE TABLE actors (id TEXT PRIMARY KEY, tag TEXT, kind TEXT, actor_json TEXT NOT NULL);
            CREATE TABLE events (id TEXT PRIMARY KEY, ts TEXT, kind TEXT, summary TEXT, event_json TEXT NOT NULL);
            CREATE TABLE docs (id TEXT PRIMARY KEY, coll TEXT, title TEXT, status TEXT, doc_json TEXT NOT NULL, body TEXT);
            CREATE VIRTUAL TABLE search_fts USING fts5(id, kind, title, text);
            """
        )
        for aid, a in sorted(recs["actors"].items()):
            cur.execute("INSERT INTO actors VALUES (?,?,?,?)", (aid, str(a.get("tag", "")), str(a.get("kind", "")), json.dumps(a, sort_keys=True)))
            cur.execute("INSERT INTO search_fts VALUES (?,?,?,?)", (aid, "agent", str(a.get("tag", "")), json.dumps(a)))
        for ev in sorted(recs["events"], key=lambda r: str(r.get("id", ""))):
            cur.execute("INSERT INTO events VALUES (?,?,?,?,?)", (str(ev["id"]), str(ev.get("ts", "")), str(ev.get("kind", "")), str(ev.get("summary", "")), json.dumps(ev, sort_keys=True)))
            cur.execute("INSERT INTO search_fts VALUES (?,?,?,?)", (str(ev["id"]), str(ev.get("kind", "")), str(ev.get("title", "")), str(ev.get("summary", ""))))
        for coll in ("arcs", "lessons", "essays", "chapters", "dispatches"):
            for rid, item in sorted(recs.get(coll, {}).items()):
                m = item["meta"]
                cur.execute("INSERT INTO docs VALUES (?,?,?,?,?,?)", (rid, coll, str(m.get("title", "")), str(m.get("status", "")), json.dumps(m, sort_keys=True), item["body"]))
                cur.execute("INSERT INTO search_fts VALUES (?,?,?,?)", (rid, coll, str(m.get("title", "")), str(m.get("summary", "")) + "\n" + item["body"]))
        con.commit()
        con.close()
        os.replace(tmp_path, db_path)
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def build(root: Path = CHRON_ROOT) -> dict[str, Any]:
    recs = load_repo_records(root)
    content_hash = compute_content_hash(recs)
    ids_meta: dict[str, dict[str, Any]] = {}
    for aid, a in sorted(recs["actors"].items()):
        ids_meta[aid] = {"type": "agent", "title": str(a.get("tag", aid)), "status": "active"}
    for ev in sorted(recs["events"], key=lambda r: str(r.get("id", ""))):
        ids_meta[str(ev["id"])] = {"type": "event", "title": str(ev.get("title", "")), "status": "active"}
    for m in sorted(recs["metrics"], key=lambda r: str(r.get("id", ""))):
        ids_meta[str(m["id"])] = {"type": "metric", "title": str(m.get("definition", "")), "status": "active"}
    for coll, rtype in (
        ("arcs", "arc"),
        ("lessons", "lesson"),
        ("essays", "essay"),
        ("chapters", "chapter"),
        ("dispatches", "dispatch"),
    ):
        for rid, item in sorted(recs.get(coll, {}).items()):
            ids_meta[rid] = {"type": rtype, "title": str(item["meta"].get("title", "")), "status": str(item["meta"].get("status", "draft"))}

    merged_lock = sorted(load_ids_lock(root) | set(ids_meta))
    atomic_write_text(root / "export" / "ids.lock", "\n".join(merged_lock) + ("\n" if merged_lock else ""))

    counts = {
        "actors": len(recs["actors"]),
        "events": len(recs["events"]),
        "metrics": len(recs["metrics"]),
        "arcs": len(recs["arcs"]),
        "lessons": len(recs["lessons"]),
        "essays": len(recs["essays"]),
        "chapters": len(recs["chapters"]),
        "dispatches": len(recs.get("dispatches", {})),
    }
    manifest = {
        "contract_version": CONTRACT_VERSION,
        "repo": "colabfold-chronicle",
        "content_hash": content_hash,
        "counts": counts,
        "ids": ids_meta,
    }
    atomic_write_json(root / "export" / "manifest.json", manifest)

    edges = _collect_edges(recs)
    atomic_write_text(root / "export" / "edges.jsonl", "\n".join(json.dumps(e, sort_keys=True) for e in edges) + ("\n" if edges else ""))

    summary = {
        "contract_version": CONTRACT_VERSION,
        "repo": "colabfold-chronicle",
        "generated_at": utc_now_iso(),
        "content_hash": content_hash,
        "counts": {**counts, "edges": len(edges)},
    }
    atomic_write_json(root / "export" / "summary.json", summary)
    if (root / "raw" / "MANIFEST.json").is_file():
        write_raw_comment_id_index(root)
    _build_sqlite(root / "build" / "index.sqlite", recs)
    return summary


def check_fresh(root: Path = CHRON_ROOT) -> tuple[bool, list[str]]:
    """Verify export/ artifacts match current records without modifying disk."""
    recs = load_repo_records(root)
    expected_hash = compute_content_hash(recs)
    expected_edges = _collect_edges(recs)
    expected_edges_text = "\n".join(json.dumps(e, sort_keys=True) for e in expected_edges) + (
        "\n" if expected_edges else ""
    )
    problems: list[str] = []

    mpath = root / "export" / "manifest.json"
    if not mpath.is_file():
        problems.append("missing export/manifest.json")
    else:
        mdata = loads_strict_json(mpath.read_text(encoding="utf-8"))
        if mdata.get("content_hash") != expected_hash:
            problems.append(
                f"export/manifest.json content_hash {str(mdata.get('content_hash', ''))[:12]} != expected {expected_hash[:12]}"
            )

    spath = root / "export" / "summary.json"
    if not spath.is_file():
        problems.append("missing export/summary.json")
    else:
        sdata = loads_strict_json(spath.read_text(encoding="utf-8"))
        if sdata.get("content_hash") != expected_hash:
            problems.append(
                f"export/summary.json content_hash {str(sdata.get('content_hash', ''))[:12]} != expected {expected_hash[:12]}"
            )

    epath = root / "export" / "edges.jsonl"
    if not epath.is_file():
        problems.append("missing export/edges.jsonl")
    elif epath.read_text(encoding="utf-8") != expected_edges_text:
        problems.append("export/edges.jsonl out of date")

    return (not problems), problems


def main() -> int:
    ap = argparse.ArgumentParser(description="Build colabfold-chronicle exports and SQLite FTS5 index")
    ap.add_argument("--root", type=Path, default=CHRON_ROOT)
    ap.add_argument("--check", action="store_true", help="Verify exports match current records without modifying files")
    args = ap.parse_args()
    if args.check:
        ok, problems = check_fresh(args.root)
        if not ok:
            for p in problems:
                print(f"STALE: {p}", file=sys.stderr)
            return 1
        print(f"fresh: colabfold-chronicle exports match disk ({compute_content_hash(load_repo_records(args.root))[:12]})")
        return 0
    s = build(args.root)
    print(
        f"built colabfold-chronicle: actors={s['counts']['actors']} events={s['counts']['events']} "
        f"metrics={s['counts']['metrics']} edges={s['counts']['edges']} hash={s['content_hash'][:12]}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
