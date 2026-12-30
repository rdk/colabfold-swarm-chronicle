#!/usr/bin/env python3
"""Pure-stdlib Editorial Pitch Board with Borda voting and Folio commissioning decisions."""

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
    atomic_write_json,
    find_prose_double_hyphen,
    loads_strict_json,
    scan_public_leaks,
    utc_now_iso,
)

PITCH_ID_RE = re.compile(r"^pitch:[a-z0-9][a-z0-9-]{2,80}$")
VALID_TRACKS = {"deep_analysis", "column", "essay"}
VALID_ANGLES = {"technical", "economic", "sociological", "methodological", "institutional", "follow_up"}
VALID_STATUSES = {"candidate", "voted", "approved", "published", "deferred", "rejected"}
VALID_VERDICTS = {"approve", "defer", "reject"}
VERDICT_TO_STATUS = {"approve": "approved", "defer": "deferred", "reject": "rejected"}
DEFAULT_DESKS = {"almanac", "ledger", "caliper", "anvil"}


def board_path(root: Path) -> Path:
    return root / "editorial" / "pitches.json"


def empty_board() -> dict[str, Any]:
    return {
        "schema_version": "1.0",
        "updated_at": utc_now_iso(),
        "pitches": [],
    }


def load_board(root: Path) -> dict[str, Any]:
    p = board_path(root)
    if not p.is_file():
        return empty_board()
    data = loads_strict_json(p.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("pitches"), list):
        raise ValueError(f"{p}: invalid pitch board structure")
    return data


def save_board(root: Path, board: dict[str, Any]) -> None:
    board["updated_at"] = utc_now_iso()
    atomic_write_json(board_path(root), board)


def _check_clean_text(label: str, text: str) -> None:
    if "\u2014" in text:
        raise ValueError(f"{label}: contains Unicode em-dash U+2014")
    if find_prose_double_hyphen(text):
        raise ValueError(f"{label}: contains prose ' -- '")
    leaks = scan_public_leaks(text)
    if leaks:
        raise ValueError(f"{label}: leak(s) detected: {','.join(leaks)}")


def recompute_tallies(board: dict[str, Any]) -> dict[str, Any]:
    pitches = board.get("pitches") or []
    # Determine max rank N submitted by each persona across all pitches so Borda = N - r + 1.
    max_rank_by_persona: dict[str, int] = {}
    for p in pitches:
        for pid, ballot in (p.get("votes") or {}).items():
            r = ballot.get("rank")
            if isinstance(r, int) and r >= 1:
                prev = max_rank_by_persona.get(pid, 0)
                if r > prev:
                    max_rank_by_persona[pid] = r

    for p in pitches:
        votes = p.get("votes") or {}
        borda = 0
        scores: list[float] = []
        desks: Counter[str] = Counter()
        for pid, ballot in votes.items():
            n_ranked = max_rank_by_persona.get(pid, 0)
            r = ballot.get("rank")
            if isinstance(r, int) and 1 <= r <= n_ranked:
                borda += n_ranked - r + 1
            sc = ballot.get("score")
            if isinstance(sc, (int, float)) and not isinstance(sc, bool):
                scores.append(float(sc))
            bd = str(ballot.get("best_desk") or "").strip()
            if bd:
                desks[bd] += 1
        p["borda_points"] = borda
        p["avg_score"] = round(sum(scores) / len(scores), 2) if scores else 0.0
        p["recommended_desk"] = sorted(desks.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if desks else ""
        if votes and p.get("status") == "candidate":
            p["status"] = "voted"
    return board


def board_summary(root: Path) -> dict[str, int]:
    if not board_path(root).is_file():
        return {"candidates": 0, "voted": 0, "approved": 0, "published": 0, "deferred": 0, "rejected": 0}
    board = load_board(root)
    counts: Counter[str] = Counter(str(p.get("status", "candidate")) for p in (board.get("pitches") or []))
    return {
        "candidates": counts["candidate"],
        "voted": counts["voted"],
        "approved": counts["approved"],
        "published": counts["published"],
        "deferred": counts["deferred"],
        "rejected": counts["rejected"],
    }


def add_pitch(root: Path, item: dict[str, Any]) -> dict[str, Any]:
    board = load_board(root)
    pid = str(item.get("id") or "").strip()
    if not PITCH_ID_RE.match(pid):
        raise ValueError(f"invalid pitch id {pid!r} (expected pitch:<slug>)")
    if any(p.get("id") == pid for p in board["pitches"]):
        raise ValueError(f"duplicate pitch id {pid!r}")
    track = str(item.get("track") or "").strip()
    if track not in VALID_TRACKS:
        raise ValueError(f"invalid track {track!r} (expected {sorted(VALID_TRACKS)})")
    angle = str(item.get("angle") or "").strip()
    if angle not in VALID_ANGLES:
        raise ValueError(f"invalid angle {angle!r} (expected {sorted(VALID_ANGLES)})")
    for req in ("title_working", "thesis", "why_interesting", "proposed_by"):
        val = str(item.get(req) or "").strip()
        if not val:
            raise ValueError(f"missing required field {req!r}")
        _check_clean_text(f"{pid}.{req}", val)
    refs = item.get("source_refs") or []
    if not isinstance(refs, list):
        raise ValueError("source_refs must be a list")
    rec = {
        "id": pid,
        "created_at": str(item.get("created_at") or utc_now_iso()),
        "status": "candidate",
        "track": track,
        "angle": angle,
        "title_working": str(item["title_working"]).strip(),
        "thesis": str(item["thesis"]).strip(),
        "why_interesting": str(item["why_interesting"]).strip(),
        "proposed_by": str(item["proposed_by"]).strip(),
        "follow_up_of": item.get("follow_up_of") or None,
        "source_refs": [str(x).strip() for x in refs if str(x).strip()],
        "votes": {},
        "borda_points": 0,
        "avg_score": 0.0,
        "recommended_desk": "",
        "folio_decision": None,
        "published_id": None,
    }
    board["pitches"].append(rec)
    recompute_tallies(board)
    save_board(root, board)
    return rec


def record_votes(root: Path, persona: str, ballots: dict[str, dict[str, Any]]) -> dict[str, Any]:
    if not persona:
        raise ValueError("persona is required")
    board = load_board(root)
    by_id = {p["id"]: p for p in board["pitches"]}
    updated: list[str] = []
    seen_ranks: set[int] = set()
    for pid, b in ballots.items():
        if pid not in by_id:
            raise ValueError(f"unknown pitch id {pid!r}")
        rank = b.get("rank")
        if not isinstance(rank, int) or isinstance(rank, bool) or rank < 1:
            raise ValueError(f"{pid}: rank must be a positive integer")
        if rank in seen_ranks:
            raise ValueError(f"duplicate rank {rank} in ballot for {persona}")
        seen_ranks.add(rank)
        score = b.get("score")
        if not isinstance(score, (int, float)) or isinstance(score, bool) or not (1 <= float(score) <= 5):
            raise ValueError(f"{pid}: score must be between 1 and 5")
        best_desk = str(b.get("best_desk") or "").strip()
        if best_desk and best_desk not in DEFAULT_DESKS:
            raise ValueError(f"{pid}: invalid best_desk {best_desk!r} (expected {sorted(DEFAULT_DESKS)})")
        note = str(b.get("note") or "").strip()
        if note:
            _check_clean_text(f"{pid}.vote.{persona}.note", note)
        by_id[pid].setdefault("votes", {})[persona] = {
            "rank": rank,
            "score": float(score),
            "best_desk": best_desk,
            "note": note,
        }
        updated.append(pid)
    recompute_tallies(board)
    save_board(root, board)
    return {"persona": persona, "voted_count": len(updated), "pitches": sorted(updated)}


def decide_pitch(
    root: Path,
    pitch_id: str,
    verdict: str,
    desk: str,
    track: str,
    rationale: str,
) -> dict[str, Any]:
    if verdict not in VALID_VERDICTS:
        raise ValueError(f"invalid verdict {verdict!r} (expected {sorted(VALID_VERDICTS)})")
    if track not in VALID_TRACKS:
        raise ValueError(f"invalid track {track!r} (expected {sorted(VALID_TRACKS)})")
    if verdict == "approve" and desk not in DEFAULT_DESKS:
        raise ValueError(f"invalid assigned desk {desk!r} (expected {sorted(DEFAULT_DESKS)})")
    _check_clean_text(f"{pitch_id}.rationale", rationale)
    board = load_board(root)
    for p in board["pitches"]:
        if p.get("id") == pitch_id:
            p["status"] = VERDICT_TO_STATUS[verdict]
            p["track"] = track
            p["folio_decision"] = {
                "verdict": verdict,
                "assigned_desk": desk,
                "track": track,
                "rationale": rationale.strip(),
                "decided_at": utc_now_iso(),
            }
            save_board(root, board)
            return p
    raise ValueError(f"unknown pitch id {pitch_id!r}")


def mark_published(root: Path, pitch_id: str, published_id: str) -> dict[str, Any]:
    if not published_id.startswith(("dispatch:", "essay:")):
        raise ValueError(f"published_id must start with dispatch: or essay:, got {published_id!r}")
    board = load_board(root)
    for p in board["pitches"]:
        if p.get("id") == pitch_id:
            p["status"] = "published"
            p["published_id"] = published_id
            p["published_at"] = utc_now_iso()
            save_board(root, board)
            return p
    raise ValueError(f"unknown pitch id {pitch_id!r}")


def ranked_active(board: dict[str, Any], include_all: bool = False) -> list[dict[str, Any]]:
    allowed = VALID_STATUSES if include_all else {"candidate", "voted", "approved"}
    rows = [p for p in (board.get("pitches") or []) if p.get("status") in allowed]
    rows.sort(
        key=lambda p: (
            -int(p.get("borda_points") or 0),
            -float(p.get("avg_score") or 0.0),
            str(p.get("id") or ""),
        )
    )
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description="Manage the private Chronicle Editorial Pitch Board")
    ap.add_argument("--root", type=Path, default=CHRON_ROOT)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init")
    sub.add_parser("summary")

    pa = sub.add_parser("add")
    pa.add_argument("--file", type=Path, help="JSON file with one pitch object or a list of pitch objects")
    pa.add_argument("--id")
    pa.add_argument("--track", choices=sorted(VALID_TRACKS))
    pa.add_argument("--angle", choices=sorted(VALID_ANGLES))
    pa.add_argument("--title-working")
    pa.add_argument("--thesis")
    pa.add_argument("--why-interesting")
    pa.add_argument("--proposed-by")
    pa.add_argument("--follow-up-of")
    pa.add_argument("--source-refs", default="", help="Comma-separated canonical refs")

    pv = sub.add_parser("vote")
    pv.add_argument("--persona", required=True)
    pv.add_argument("--file", type=Path, required=True, help="JSON object mapping pitch_id -> {rank, score, best_desk, note}")

    pt = sub.add_parser("tally")
    pt.add_argument("--json", action="store_true")
    pt.add_argument("--all", action="store_true")

    pd = sub.add_parser("decide")
    pd.add_argument("--id", required=True)
    pd.add_argument("--verdict", required=True, choices=sorted(VALID_VERDICTS))
    pd.add_argument("--desk", default="")
    pd.add_argument("--track", required=True, choices=sorted(VALID_TRACKS))
    pd.add_argument("--rationale", required=True)

    pm = sub.add_parser("mark-published")
    pm.add_argument("--id", required=True)
    pm.add_argument("--published-id", required=True)

    args = ap.parse_args()
    try:
        if args.cmd == "init":
            p = board_path(args.root)
            if not p.is_file():
                save_board(args.root, empty_board())
            print(json.dumps({"ok": True, "path": str(p)}))
            return 0

        if args.cmd == "summary":
            print(json.dumps(board_summary(args.root), indent=2))
            return 0

        if args.cmd == "add":
            if args.file:
                payload = loads_strict_json(args.file.read_text(encoding="utf-8"))
                items = payload if isinstance(payload, list) else [payload]
                added = [add_pitch(args.root, it)["id"] for it in items]
                print(json.dumps({"ok": True, "added": added}, indent=2))
            else:
                refs = [x.strip() for x in (args.source_refs or "").split(",") if x.strip()]
                rec = add_pitch(
                    args.root,
                    {
                        "id": args.id,
                        "track": args.track,
                        "angle": args.angle,
                        "title_working": args.title_working,
                        "thesis": args.thesis,
                        "why_interesting": args.why_interesting,
                        "proposed_by": args.proposed_by,
                        "follow_up_of": args.follow_up_of,
                        "source_refs": refs,
                    },
                )
                print(json.dumps({"ok": True, "added": [rec["id"]]}, indent=2))
            return 0

        if args.cmd == "vote":
            ballots = loads_strict_json(args.file.read_text(encoding="utf-8"))
            if not isinstance(ballots, dict):
                raise ValueError("vote file must be a JSON object mapping pitch_id to ballot")
            res = record_votes(args.root, args.persona, ballots)
            print(json.dumps({"ok": True, **res}, indent=2))
            return 0

        if args.cmd == "tally":
            board = recompute_tallies(load_board(args.root))
            rows = ranked_active(board, include_all=args.all)
            if args.json:
                print(json.dumps({"updated_at": board.get("updated_at"), "pitches": rows}, indent=2))
            else:
                print(f"{'Borda':>5} {'Avg':>4} {'V':>2} {'Status':<10} {'Track':<14} {'Angle':<15} {'Desk':<8} ID / Working Title")
                for p in rows:
                    print(
                        f"{int(p.get('borda_points') or 0):>5} "
                        f"{float(p.get('avg_score') or 0.0):>4.2f} "
                        f"{len(p.get('votes') or {}):>2} "
                        f"{str(p.get('status', '')):<10} "
                        f"{str(p.get('track', '')):<14} "
                        f"{str(p.get('angle', '')):<15} "
                        f"{str(p.get('recommended_desk') or '-'):<8} "
                        f"{p['id']} | {p['title_working']}"
                    )
            return 0

        if args.cmd == "decide":
            rec = decide_pitch(args.root, args.id, args.verdict, args.desk, args.track, args.rationale)
            print(json.dumps({"ok": True, "id": rec["id"], "status": rec["status"], "folio_decision": rec["folio_decision"]}, indent=2))
            return 0

        if args.cmd == "mark-published":
            rec = mark_published(args.root, args.id, args.published_id)
            print(json.dumps({"ok": True, "id": rec["id"], "status": rec["status"], "published_id": rec["published_id"]}, indent=2))
            return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
