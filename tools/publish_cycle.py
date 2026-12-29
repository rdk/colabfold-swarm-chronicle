#!/usr/bin/env python3
"""Deterministic pre/post wrapper for ongoing local publishing cycles."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from chron_common import CHRON_ROOT, load_personas, load_repo_records


def _run_py(root: Path, script: str, *args: str) -> tuple[bool, str]:
    res = subprocess.run([sys.executable, script, *args], cwd=str(root), capture_output=True, text=True, check=False)
    out = (res.stdout + res.stderr).strip()
    return res.returncode == 0, out


def _parse_utc(ts: str) -> datetime | None:
    s = (ts or "").strip()
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S.%fZ"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def compute_cycle_status(root: Path = CHRON_ROOT, now: datetime | None = None) -> dict[str, Any]:
    now_dt = now or datetime.now(timezone.utc)
    recs = load_repo_records(root)
    pdata = load_personas(root)
    rotation = list(pdata.get("rotation_order") or sorted((pdata.get("personas") or {}).keys()))

    dispatches = list(recs.get("dispatches", {}).values())
    windows = [d for d in dispatches if d["meta"].get("kind") == "window_report"]
    windows.sort(key=lambda d: str(d["meta"].get("published_at", "")), reverse=True)
    breaking = [d for d in dispatches if d["meta"].get("kind") == "breaking"]
    breaking.sort(key=lambda d: str(d["meta"].get("published_at", "")), reverse=True)

    last_win = windows[0]["meta"] if windows else None
    last_win_ts = _parse_utc(str((last_win or {}).get("published_at", "")))
    hours_since_window = round((now_dt - last_win_ts).total_seconds() / 3600.0, 2) if last_win_ts else None

    next_persona = rotation[0] if rotation else ""
    if last_win and rotation:
        lp = str(last_win.get("persona", ""))
        if lp in rotation:
            next_persona = rotation[(rotation.index(lp) + 1) % len(rotation)]

    last_disp_ts = max(
        (_parse_utc(str(d["meta"].get("published_at", ""))) for d in dispatches),
        default=None,
    )
    events_since_window = 0
    for ev in recs["events"]:
        ets = _parse_utc(str(ev.get("ts", "")))
        if ets and (last_win_ts is None or ets > last_win_ts):
            events_since_window += 1

    peer_q = root / "build" / "peer_queue.jsonl"
    peer_queue_lines = 0
    if peer_q.is_file():
        peer_queue_lines = sum(1 for ln in peer_q.read_text(encoding="utf-8").splitlines() if ln.strip())

    today_utc = now_dt.strftime("%Y-%m-%d")
    editorials_today = sum(
        1
        for d in dispatches
        if d["meta"].get("kind") == "editorial" and str(d["meta"].get("published_at", "")).startswith(today_utc)
    )

    return {
        "now_utc": now_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "counts": {
            "actors": len(recs["actors"]),
            "events": len(recs["events"]),
            "metrics": len(recs["metrics"]),
            "dispatches": len(dispatches),
            "window_reports": len(windows),
            "breaking": len(breaking),
            "editorials_today_utc": editorials_today,
        },
        "editorial_budget_remaining": max(0, 2 - editorials_today),
        "last_window_report": (last_win or {}).get("id"),
        "last_window_published_at": (last_win or {}).get("published_at"),
        "hours_since_last_window": hours_since_window,
        "events_since_last_window": events_since_window,
        "window_report_due": (hours_since_window is None) or (hours_since_window >= 4.0 and events_since_window >= 2),
        "last_dispatch_at": last_disp_ts.strftime("%Y-%m-%dT%H:%M:%SZ") if last_disp_ts else None,
        "next_rotating_persona": next_persona,
        "peer_queue_pending": peer_queue_lines,
    }


def run_prepare(root: Path = CHRON_ROOT, skip_network: bool = False) -> tuple[bool, dict[str, Any]]:
    steps: dict[str, dict[str, Any]] = {}
    ok_all = True
    if not skip_network:
        for label, cmd in (
            ("harvest", ("tools/harvest.py", "--background")),
            ("analyze_corpus", ("tools/analyze_corpus.py",)),
            ("sync_actors", ("tools/sync_actors.py", "--add-missing", "--apply")),
            ("resolve_sync_pin", ("tools/resolve.py", "sync-pin")),
            ("resolve_check_xref", ("tools/resolve.py", "check-xref", "--apply")),
        ):
            ok, out = _run_py(root, *cmd)
            steps[label] = {"ok": ok, "summary": out[:400]}
            if not ok:
                ok_all = False
    status = compute_cycle_status(root)
    return ok_all, {"ok": ok_all, "steps": steps, "status": status}


def run_finalize(root: Path = CHRON_ROOT) -> tuple[bool, dict[str, Any]]:
    steps: dict[str, dict[str, Any]] = {}
    ok_all = True
    for label, cmd in (
        ("resolve_sync_pin", ("tools/resolve.py", "sync-pin")),
        ("build_index", ("tools/build_index.py",)),
        ("build_index_check", ("tools/build_index.py", "--check")),
        ("build_site", ("tools/build_site.py",)),
        ("build_site_check", ("tools/build_site.py", "--check")),
        ("validate_full", ("tools/validate.py", "--public-check", "--lint")),
        ("validate_standalone", ("tools/validate.py", "--standalone", "--public-check", "--lint")),
        ("prepare_public_stage", ("tools/prepare_public_export.py", "--stage-dir", "build/public-stage", "--public-only", "--init-orphan-git")),
    ):
        ok, out = _run_py(root, *cmd)
        steps[label] = {"ok": ok, "summary": out[:400]}
        if not ok:
            ok_all = False
    return ok_all, {"ok": ok_all, "steps": steps, "status": compute_cycle_status(root)}


def main() -> int:
    ap = argparse.ArgumentParser(description="Prepare or finalize an ongoing local publishing cycle")
    ap.add_argument("--root", type=Path, default=CHRON_ROOT)
    ap.add_argument("--prepare", action="store_true", help="Refresh harvest/actors/pins and emit rotation status")
    ap.add_argument("--finalize", action="store_true", help="Rebuild index + site, validate, and audit public export")
    ap.add_argument("--skip-network", action="store_true", help="Skip gh api harvest/sync steps during --prepare")
    args = ap.parse_args()

    if args.finalize:
        ok, report = run_finalize(args.root)
    else:
        ok, report = run_prepare(args.root, skip_network=args.skip_network)
    print(json.dumps(report, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
