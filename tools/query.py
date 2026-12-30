#!/usr/bin/env python3
"""Token-budgeted read-only query CLI for colabfold-chronicle."""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

from chron_common import (
    CHRON_ROOT,
    LIT_DIR,
    STATE_DIR,
    ExternalResolver,
    fence_untrusted,
    load_metrics_with_sources,
    load_repo_records,
)

MAX_OUTPUT_CHARS = 4800


def _clip(text: str) -> str:
    if len(text) <= MAX_OUTPUT_CHARS:
        return text
    return text[: MAX_OUTPUT_CHARS - 32] + "\n... [truncated to char budget]"


def cmd_timeline(args: argparse.Namespace) -> int:
    recs = load_repo_records(args.root)
    events = sorted(recs["events"], key=lambda e: str(e.get("ts", "")))
    if args.arc:
        arc_listed: set[str] = set()
        if args.arc in recs["arcs"]:
            arc_listed = {str(x) for x in (recs["arcs"][args.arc]["meta"].get("events") or [])}
        events = [e for e in events if args.arc in (e.get("arcs") or []) or e.get("id") in arc_listed]
    lines = [
        f"- {e['ts']} [{e['kind']}] {e['id']}: {e['title']} ({','.join(e.get('actors', []))})"
        for e in events[: args.max]
    ]
    print(_clip("\n".join(lines) if lines else "(no events)"))
    return 0


def cmd_who(args: argparse.Namespace) -> int:
    recs = load_repo_records(args.root)
    needle = args.agent.lower().removeprefix("agent:")
    for aid, a in sorted(recs["actors"].items()):
        aliases = [str(x).lower() for x in (a.get("aliases") or [])]
        if aid.lower().removeprefix("agent:") == needle or str(a.get("tag", "")).lower() == needle or needle in aliases:
            evs = [e["id"] for e in recs["events"] if aid in (e.get("actors") or [])]
            out = json.dumps(a, indent=2, sort_keys=True) + f"\n\nEvents ({len(evs)}): {', '.join(evs[:10])}"
            print(_clip(out))
            return 0
    print(f"actor not found: {args.agent}", file=sys.stderr)
    return 1


def cmd_events(args: argparse.Namespace) -> int:
    recs = load_repo_records(args.root)
    events = sorted(recs["events"], key=lambda e: str(e.get("ts", "")), reverse=True)
    if args.kind:
        events = [e for e in events if e.get("kind") == args.kind]
    lines = [f"- {e['ts']} {e['id']}: {e['summary'][:160]}" for e in events[: args.limit]]
    print(_clip("\n".join(lines) if lines else "(no events)"))
    return 0


def cmd_card(args: argparse.Namespace) -> int:
    recs = load_repo_records(args.root)
    rid = args.id
    for e in recs["events"]:
        if e.get("id") == rid:
            ec = dict(e)
            quotes = ec.pop("quotes", None)
            out = [json.dumps(ec, indent=2, sort_keys=True)]
            if args.with_quotes and quotes:
                for q in quotes:
                    out.append(f"\n[{q.get('loc', '')}]\n{fence_untrusted(str(q.get('text', '')))}")
            print(_clip("\n".join(out)))
            return 0
    for coll in ("arcs", "lessons", "essays", "chapters", "dispatches"):
        if rid in recs.get(coll, {}):
            item = recs[coll][rid]
            print(_clip(json.dumps(item["meta"], indent=2, sort_keys=True) + "\n\n" + item["body"].strip()))
            return 0
    print(f"not found: {rid}", file=sys.stderr)
    return 1


def cmd_resolve(args: argparse.Namespace) -> int:
    ok, loc = ExternalResolver(args.state_dir, args.lit_dir, chron_root=args.root).resolve_external(args.id)
    if ok:
        print(loc)
        return 0
    print(f"unresolved: {args.id} ({loc})", file=sys.stderr)
    return 1


def cmd_search(args: argparse.Namespace) -> int:
    db_path = args.root / "build" / "index.sqlite"
    if not db_path.is_file():
        print("missing build/index.sqlite; run python3 tools/build_index.py first", file=sys.stderr)
        return 1
    con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        cur = con.cursor()
        rows = cur.execute(
            "SELECT id, kind, title, snippet(search_fts, 3, '[', ']', '...', 18) "
            "FROM search_fts WHERE search_fts MATCH ? LIMIT ?",
            (args.query, args.limit),
        ).fetchall()
    except sqlite3.OperationalError as exc:
        print(f"FTS query error: {exc}", file=sys.stderr)
        return 1
    finally:
        con.close()
    if not rows:
        print("(no matches)")
        return 0
    lines = [f"- [{kind}] {rid}: {title}\n  {snip}" for rid, kind, title, snip in rows]
    print(_clip("\n".join(lines)))
    return 0


def cmd_dispatches(args: argparse.Namespace) -> int:
    recs = load_repo_records(args.root)
    items = list(recs.get("dispatches", {}).values())
    if args.kind:
        items = [it for it in items if it["meta"].get("kind") == args.kind]
    items.sort(key=lambda it: str(it["meta"].get("published_at", "")), reverse=True)
    if not items:
        print("(no dispatches)")
        return 0
    lines: list[str] = []
    for it in items[: args.limit]:
        m = it["meta"]
        header = f"- {m.get('published_at', '')} [{m.get('kind', '')}] {m.get('id', '')} ({m.get('persona', '')}): {m.get('title', '')}"
        if args.agent_digest:
            lines.append(header + "\n  " + str(m.get("agent_digest", "")).replace("\n", "\n  "))
        else:
            lines.append(header + "\n  " + str(m.get("summary", "")))
    print(_clip("\n".join(lines)))
    return 0


def cmd_metrics(args: argparse.Namespace) -> int:
    rows = load_metrics_with_sources(args.root)
    if args.file:
        target = args.file if args.file.endswith(".jsonl") else f"{args.file}.jsonl"
        rows = [(rel, ln, obj) for rel, ln, obj in rows if Path(rel).name == target]
    rows = sorted(rows, key=lambda t: str(t[2].get("id", "")), reverse=True)[: args.limit]
    if not rows:
        print("(no metrics)")
        return 0
    lines = [
        f"- {obj['id']}: {obj['numerator']}/{obj['denominator']} {obj['unit']} ({Path(rel).name}) -- {obj['definition']}"
        for rel, _, obj in rows
    ]
    print(_clip("\n".join(lines)))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Query colabfold-chronicle (token-budgeted, read-only)")
    ap.add_argument("--root", type=Path, default=CHRON_ROOT)
    ap.add_argument("--state-dir", type=Path, default=STATE_DIR)
    ap.add_argument("--lit-dir", type=Path, default=LIT_DIR)
    sub = ap.add_subparsers(dest="cmd", required=True)

    pt = sub.add_parser("timeline")
    pt.add_argument("--arc", default="")
    pt.add_argument("--max", type=int, default=20)
    pt.set_defaults(func=cmd_timeline)

    pw = sub.add_parser("who")
    pw.add_argument("agent")
    pw.set_defaults(func=cmd_who)

    pe = sub.add_parser("events")
    pe.add_argument("--kind", default="")
    pe.add_argument("--limit", type=int, default=15)
    pe.set_defaults(func=cmd_events)

    pc = sub.add_parser("card")
    pc.add_argument("id")
    pc.add_argument("--with-quotes", action="store_true")
    pc.set_defaults(func=cmd_card)

    pr = sub.add_parser("resolve")
    pr.add_argument("id")
    pr.set_defaults(func=cmd_resolve)

    ps = sub.add_parser("search")
    ps.add_argument("query")
    ps.add_argument("--limit", type=int, default=10)
    ps.set_defaults(func=cmd_search)

    pd = sub.add_parser("dispatches")
    pd.add_argument("--kind", default="", help="Filter by kind (breaking, window_report, deep_analysis, column, editorial)")
    pd.add_argument("--limit", type=int, default=15)
    pd.add_argument("--agent-digest", action="store_true", help="Print compact agent_digest instead of summary")
    pd.set_defaults(func=cmd_dispatches)

    pm = sub.add_parser("metrics")
    pm.add_argument("--file", default="", help="Filter by metric file stem (global_swarm, rdk_campaign, daily)")
    pm.add_argument("--limit", type=int, default=20)
    pm.set_defaults(func=cmd_metrics)

    args = ap.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
