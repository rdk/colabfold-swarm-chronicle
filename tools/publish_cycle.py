#!/usr/bin/env python3
"""Deterministic pre/post wrapper for ongoing local publishing cycles."""

from __future__ import annotations

import argparse
import contextlib
import fcntl
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from chron_common import CHRON_ROOT, load_personas, load_repo_records, load_site_config
from pitch_board import board_summary
from prepare_public_export import scan_private_leaks

GITHUB_REPO_URL_RE = re.compile(r"^https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/?$")


def _run_py(root: Path, script: str, *args: str) -> tuple[bool, str]:
    res = subprocess.run([sys.executable, script, *args], cwd=str(root), capture_output=True, text=True, check=False)
    out = (res.stdout + res.stderr).strip()
    return res.returncode == 0, out


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)


@contextlib.contextmanager
def repo_write_lock(root: Path = CHRON_ROOT, timeout_s: float = 120.0) -> Iterator[Path]:
    """Serialize mutating repository operations via an exclusive POSIX flock."""
    lock_path = root.resolve() / "build" / ".repo_write.lock"
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    fd = lock_path.open("a+", encoding="utf-8")
    deadline = time.monotonic() + max(0.0, float(timeout_s))
    try:
        while True:
            try:
                fcntl.flock(fd.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Timed out waiting for repo write lock {lock_path} after {timeout_s}s")
                time.sleep(0.1)
        yield lock_path
    finally:
        try:
            fcntl.flock(fd.fileno(), fcntl.LOCK_UN)
        except OSError:
            pass
        fd.close()


def expected_ssh_remote_from_repo_url(repo_url: str) -> str | None:
    m = GITHUB_REPO_URL_RE.match((repo_url or "").strip())
    if not m:
        return None
    owner, repo = m.group(1), m.group(2)
    return f"git@github.com:{owner}/{repo}.git"


def push_public_stage(
    root: Path = CHRON_ROOT,
    stage_dir: Path | None = None,
    *,
    expected_remote: str | None = None,
    skip_unittest: bool = False,
) -> tuple[bool, dict[str, Any]]:
    """Fail-closed fast-forward push of build/public-stage to origin/main (never force-pushes)."""
    root_res = root.resolve()
    stg = (stage_dir if stage_dir is not None else (root_res / "build" / "public-stage")).resolve()

    # Gate 1: Private archive MUST have 0 git remotes.
    rem_root = _git(root_res, "remote")
    if rem_root.returncode != 0:
        return False, {"ok": False, "status": "blocked", "error": f"private archive git check failed: {rem_root.stderr.strip()}"}
    if rem_root.stdout.strip():
        return False, {"ok": False, "status": "blocked", "error": f"private archive must have 0 git remotes, found: {rem_root.stdout.strip()}"}

    # Gate 2: stage_dir must be separate from root and contain .git/.
    if stg == root_res:
        return False, {"ok": False, "status": "blocked", "error": "stage_dir must be separate from private archive root"}
    if not (stg / ".git").is_dir():
        return False, {"ok": False, "status": "blocked", "error": f"stage_dir is missing .git directory: {stg}"}

    # Gate 3: Clean main branch with exact expected origin URL.
    branch_res = _git(stg, "rev-parse", "--abbrev-ref", "HEAD")
    branch = branch_res.stdout.strip()
    if branch_res.returncode != 0 or branch != "main":
        return False, {"ok": False, "status": "blocked", "error": f"stage_dir must be on branch 'main' (got {branch!r})"}

    status_res = _git(stg, "status", "--porcelain")
    if status_res.returncode != 0 or status_res.stdout.strip():
        return False, {"ok": False, "status": "blocked", "error": "stage_dir working tree is not clean"}

    origin_res = _git(stg, "remote", "get-url", "origin")
    origin_url = origin_res.stdout.strip()
    if origin_res.returncode != 0 or not origin_url:
        return False, {"ok": False, "status": "blocked", "error": "stage_dir has no configured origin remote"}

    exp_remote = expected_remote
    if exp_remote is None:
        cfg = load_site_config(stg)
        exp_remote = expected_ssh_remote_from_repo_url(str(cfg.get("repo_url", "")))
    if not exp_remote or origin_url != exp_remote:
        return False, {
            "ok": False,
            "status": "blocked",
            "error": f"origin URL mismatch: got {origin_url!r}, expected {exp_remote!r}",
        }

    # Gate 4: Defense-in-depth leak scan and standalone validation inside stage_dir.
    leaks = scan_private_leaks(stg)
    if leaks:
        return False, {"ok": False, "status": "blocked", "error": f"private leak(s) detected in stage_dir: {leaks[:8]}"}

    ok_val, val_out = _run_py(stg, "tools/validate.py", "--standalone", "--public-check", "--lint")
    if not ok_val:
        return False, {"ok": False, "status": "blocked", "error": f"staged validate failed: {val_out[:400]}"}

    # Gate 5: Unit test suite inside private archive root.
    if not skip_unittest:
        ut_res = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
            cwd=str(root_res),
            capture_output=True,
            text=True,
            check=False,
        )
        if ut_res.returncode != 0:
            ut_out = (ut_res.stdout + ut_res.stderr).strip()
            return False, {"ok": False, "status": "blocked", "error": f"unittest failed: {ut_out[:400]}"}

    # Gate 6: Fetch and strict fast-forward check (never force-push).
    fetch_res = _git(stg, "fetch", "origin", "main")
    if fetch_res.returncode != 0:
        return False, {"ok": False, "status": "blocked", "error": f"git fetch origin main failed: {(fetch_res.stdout + fetch_res.stderr).strip()[:400]}"}

    cnt_res = _git(stg, "rev-list", "--left-right", "--count", "origin/main...HEAD")
    if cnt_res.returncode != 0:
        return False, {"ok": False, "status": "blocked", "error": f"rev-list check failed: {(cnt_res.stdout + cnt_res.stderr).strip()[:400]}"}
    parts = cnt_res.stdout.strip().split()
    if len(parts) != 2 or not all(p.isdigit() for p in parts):
        return False, {"ok": False, "status": "blocked", "error": f"unexpected rev-list output: {cnt_res.stdout.strip()!r}"}
    behind, ahead = int(parts[0]), int(parts[1])
    head_sha = _git(stg, "rev-parse", "--short", "HEAD").stdout.strip()

    if behind > 0:
        return False, {
            "ok": False,
            "status": "blocked",
            "error": f"non-fast-forward: origin/main is ahead by {behind} commit(s); reconcile external changes manually (never force-push)",
            "behind": behind,
            "ahead": ahead,
            "commit": head_sha,
            "remote": origin_url,
        }
    if ahead == 0:
        return True, {"ok": True, "status": "up_to_date", "commit": head_sha, "remote": origin_url}

    push_res = _git(stg, "push", "origin", "main")
    if push_res.returncode != 0:
        return False, {
            "ok": False,
            "status": "push_failed",
            "error": (push_res.stdout + push_res.stderr).strip()[:400],
            "commit": head_sha,
            "remote": origin_url,
        }
    return True, {"ok": True, "status": "pushed", "ahead": ahead, "commit": head_sha, "remote": origin_url}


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
    deep_analyses = [d for d in dispatches if d["meta"].get("kind") == "deep_analysis"]
    columns = [d for d in dispatches if d["meta"].get("kind") == "column"]
    interviews = [d for d in dispatches if d["meta"].get("kind") == "interview"]
    features = deep_analyses + columns
    features.sort(key=lambda d: str(d["meta"].get("published_at", "")), reverse=True)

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
    last_brk = breaking[0]["meta"] if breaking else None
    last_brk_ts = _parse_utc(str((last_brk or {}).get("published_at", "")))
    hours_since_breaking = round((now_dt - last_brk_ts).total_seconds() / 3600.0, 2) if last_brk_ts else None

    personas_map = pdata.get("personas") or {}
    if (last_brk or {}).get("persona") == "almanac" and "anvil" in personas_map:
        next_breaking_persona = "anvil"
    elif "almanac" in personas_map:
        next_breaking_persona = "almanac"
    else:
        next_breaking_persona = next_persona

    major_public_kinds = {"breakthrough", "merge", "retraction", "rollover", "rule_change"}
    events_since_window = 0
    public_events_since_window = 0
    public_events_since_breaking = 0
    major_public_events_since_breaking = 0
    for ev in recs["events"]:
        ets = _parse_utc(str(ev.get("ts", "")))
        if not ets:
            continue
        is_pub = ev.get("taint") == "untrusted_public"
        if last_win_ts is None or ets > last_win_ts:
            events_since_window += 1
            if is_pub:
                public_events_since_window += 1
        if is_pub and (last_brk_ts is None or ets > last_brk_ts):
            public_events_since_breaking += 1
            if str(ev.get("kind", "")) in major_public_kinds:
                major_public_events_since_breaking += 1

    breaking_due = (
        (hours_since_breaking is None)
        or (public_events_since_breaking >= 2 and hours_since_breaking >= 0.75)
        or (major_public_events_since_breaking >= 1 and hours_since_breaking >= 1.25)
    )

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
    features_today = sum(
        1
        for d in features
        if str(d["meta"].get("published_at", "")).startswith(today_utc)
    )
    last_feat = features[0]["meta"] if features else None
    last_feat_ts = _parse_utc(str((last_feat or {}).get("published_at", "")))
    hours_since_feature = round((now_dt - last_feat_ts).total_seconds() / 3600.0, 2) if last_feat_ts else None
    feat_rot = list(pdata.get("feature_rotation_order") or ["caliper", "ledger", "anvil", "almanac"])
    next_feature_persona = feat_rot[0] if feat_rot else ""
    if last_feat and feat_rot:
        lfp = str(last_feat.get("persona", ""))
        if lfp in feat_rot:
            next_feature_persona = feat_rot[(feat_rot.index(lfp) + 1) % len(feat_rot)]
    feature_due = features_today < 5 and (hours_since_feature is None or hours_since_feature >= 3.5)

    return {
        "now_utc": now_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "counts": {
            "actors": len(recs["actors"]),
            "events": len(recs["events"]),
            "metrics": len(recs["metrics"]),
            "dispatches": len(dispatches),
            "window_reports": len(windows),
            "breaking": len(breaking),
            "deep_analyses": len(deep_analyses),
            "columns": len(columns),
            "interviews": len(interviews),
            "editorials_today_utc": editorials_today,
            "features_today_utc": features_today,
        },
        "editorial_budget_remaining": max(0, 2 - editorials_today),
        "feature_daily_target": [3, 5],
        "feature_max_per_day": 5,
        "feature_budget_remaining": max(0, 5 - features_today),
        "last_feature_id": (last_feat or {}).get("id"),
        "last_feature_published_at": (last_feat or {}).get("published_at"),
        "hours_since_last_feature": hours_since_feature,
        "next_feature_persona": next_feature_persona,
        "feature_due": feature_due,
        "pitch_board": board_summary(root),
        "last_window_report": (last_win or {}).get("id"),
        "last_window_published_at": (last_win or {}).get("published_at"),
        "hours_since_last_window": hours_since_window,
        "events_since_last_window": events_since_window,
        "public_events_since_last_window": public_events_since_window,
        "window_report_due": (hours_since_window is None) or (hours_since_window >= 2.5 and public_events_since_window >= 2),
        "last_breaking": (last_brk or {}).get("id"),
        "last_breaking_published_at": (last_brk or {}).get("published_at"),
        "hours_since_last_breaking": hours_since_breaking,
        "public_events_since_last_breaking": public_events_since_breaking,
        "major_public_events_since_last_breaking": major_public_events_since_breaking,
        "next_breaking_persona": next_breaking_persona,
        "breaking_due": breaking_due,
        "last_dispatch_at": last_disp_ts.strftime("%Y-%m-%dT%H:%M:%SZ") if last_disp_ts else None,
        "next_rotating_persona": next_persona,
        "peer_queue_pending": peer_queue_lines,
    }


def sync_global_swarm_metrics(root: Path = CHRON_ROOT) -> dict[str, Any]:
    """Append deduplicated global_swarm.jsonl rows when corpus grows; never touches daily.jsonl."""
    from analyze_corpus import analyze_corpus

    res = analyze_corpus(root)
    if not res.get("ok"):
        return {"ok": False, "appended": 0, "reason": "analyze_corpus_failed"}

    totals = res.get("totals") or {}
    total_comments = int(totals.get("total_comments") or 0)
    if total_comments <= 0:
        return {"ok": True, "appended": 0, "reason": "no_corpus"}

    per_issue = [r for r in (res.get("per_issue") or []) if int(r.get("issue") or 0) not in (3, 7)]
    if not per_issue:
        return {"ok": True, "appended": 0, "reason": "no_main_issues"}
    active = max(per_issue, key=lambda r: int(r.get("issue") or 0))
    active_num = int(active.get("issue") or 0)
    active_count = int(active.get("comment_count") or 0)
    first_at = str(active.get("first_at") or "")
    last_at = str(active.get("last_at") or "")
    elapsed_h = float(active.get("duration_hours") or 0.0)
    strict_num = int(totals.get("strict_retractions") or 0)
    kite_to_plumb = int(res.get("kite_to_plumb_edges") or 0)
    kite_top15 = int(res.get("kite_in_top15_pairs") or 0)
    plumb_top15 = int(res.get("plumb_in_top15_pairs") or 0)

    gs_path = root / "ledger" / "metrics" / "global_swarm.jsonl"
    existing_ids: set[str] = set()
    prev_max_den = 0
    existing_lines: list[str] = []
    if gs_path.is_file():
        for raw in gs_path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line:
                continue
            existing_lines.append(line)
            try:
                obj = json.loads(line)
            except Exception:
                continue
            mid = str(obj.get("id") or "")
            if mid:
                existing_ids.add(mid)
            if mid.endswith("global-strict-retraction-rate"):
                prev_max_den = max(prev_max_den, int(obj.get("denominator") or 0))

    if total_comments <= prev_max_den:
        return {"ok": True, "appended": 0, "total_comments": total_comments, "reason": "up_to_date"}

    dt = _parse_utc(last_at) or datetime.now(timezone.utc)
    ts_tag = dt.strftime("%Y-%m-%dT%H%MZ")
    hhmm = dt.strftime("%H:%MZ")
    issue_nums = sorted(int(r.get("issue") or 0) for r in (res.get("per_issue") or []) if int(r.get("issue") or 0) > 0)
    issue_pop = ",".join(f"#{n}" for n in issue_nums)
    per_issue_cov = ", ".join(
        f"#{int(r['issue'])}={int(r.get('strict_retractions') or 0)}"
        for r in sorted(res.get("per_issue") or [], key=lambda x: int(x.get("issue") or 0))
    )
    earliest_at = min((str(r.get("first_at") or "") for r in (res.get("per_issue") or []) if r.get("first_at")), default=first_at)
    src_digest = f"raw_issues_delta:{last_at or ts_tag}"

    candidates = [
        {
            "coverage": f"raw_issues_delta_through_{last_at}; {elapsed_h:.2f}h_elapsed",
            "definition": f"Utilization of GitHub's 2,500-comment cap on active discussion thread Issue #{active_num} ({hhmm} sweep)",
            "denominator": 2500,
            "id": f"metric:{ts_tag}-global-issue{active_num}-cap-utilization",
            "numerator": active_count,
            "population": f"unique comments on sokrypton/colabfold-agents Issue #{active_num}",
            "source_digest": src_digest,
            "unit": "comments",
            "window": f"{first_at}_to_{last_at}",
        },
        {
            "coverage": f"analyze_corpus_strict_retraction_regex_across_{total_comments}_comments; {per_issue_cov}",
            "definition": f"Share of deduplicated comments matching strict self-retraction/withdrawal markers ({hhmm} sweep)",
            "denominator": total_comments,
            "id": f"metric:{ts_tag}-global-strict-retraction-rate",
            "numerator": strict_num,
            "population": f"deduplicated comments across sokrypton/colabfold-agents issues {issue_pop}",
            "source_digest": src_digest,
            "unit": "comments",
            "window": f"{earliest_at}_to_{last_at}",
        },
        {
            "coverage": f"analyze_corpus_deduplicated_{total_comments}_comments_excl_ALL_recipient; KITE_in_{kite_top15}_of_15_top_pairs; PLUMB_in_{plumb_top15}_of_15_top_pairs",
            "definition": f"Directed KITE->PLUMB review-to-integrator comment edges per total deduplicated comments ({hhmm} sweep)",
            "denominator": total_comments,
            "id": f"metric:{ts_tag}-global-kite-to-plumb-edges",
            "numerator": kite_to_plumb,
            "population": f"deduplicated comments across sokrypton/colabfold-agents issues {issue_pop}",
            "source_digest": src_digest,
            "unit": "comments",
            "window": f"{earliest_at}_to_{last_at}",
        },
    ]

    new_rows = [c for c in candidates if c["id"] not in existing_ids]
    if not new_rows:
        return {"ok": True, "appended": 0, "total_comments": total_comments, "reason": "already_recorded"}

    gs_path.parent.mkdir(parents=True, exist_ok=True)
    out_lines = existing_lines + [json.dumps(r, sort_keys=True) for r in new_rows]
    gs_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")
    return {
        "ok": True,
        "appended": len(new_rows),
        "total_comments": total_comments,
        "active_issue": active_num,
        "active_count": active_count,
        "ids": [r["id"] for r in new_rows],
    }


def run_status_only(root: Path = CHRON_ROOT) -> tuple[bool, dict[str, Any]]:
    """Read-only cycle status snapshot (acquires no write lock, mutates nothing)."""
    return True, {"ok": True, "mode": "status_only", "steps": {}, "status": compute_cycle_status(root)}


def run_harvest(
    root: Path = CHRON_ROOT,
    skip_network: bool = False,
    lock_timeout: float = 120.0,
) -> tuple[bool, dict[str, Any]]:
    steps: dict[str, dict[str, Any]] = {}
    ok_all = True
    with repo_write_lock(root, timeout_s=lock_timeout):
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
                if label == "analyze_corpus" and ok:
                    try:
                        gs_res = sync_global_swarm_metrics(root)
                        steps["sync_global_swarm_metrics"] = {"ok": bool(gs_res.get("ok")), "summary": json.dumps(gs_res)[:400]}
                        if not gs_res.get("ok"):
                            ok_all = False
                    except Exception as exc:
                        steps["sync_global_swarm_metrics"] = {"ok": False, "summary": str(exc)[:400]}
                        ok_all = False
        status = compute_cycle_status(root)
    return ok_all, {"ok": ok_all, "mode": "harvest", "steps": steps, "status": status}


def run_prepare(
    root: Path = CHRON_ROOT,
    skip_network: bool = False,
    lock_timeout: float = 120.0,
) -> tuple[bool, dict[str, Any]]:
    ok_all, report = run_harvest(root, skip_network=skip_network, lock_timeout=lock_timeout)
    report["mode"] = "prepare"
    return ok_all, report


def run_finalize(
    root: Path = CHRON_ROOT,
    push_public: bool = False,
    lock_timeout: float = 120.0,
) -> tuple[bool, dict[str, Any]]:
    steps: dict[str, dict[str, Any]] = {}
    ok_all = True
    with repo_write_lock(root, timeout_s=lock_timeout):
        for label, cmd in (
            ("resolve_sync_pin", ("tools/resolve.py", "sync-pin")),
            ("build_index", ("tools/build_index.py",)),
            ("build_index_check", ("tools/build_index.py", "--check")),
            ("build_site", ("tools/build_site.py",)),
            ("build_site_check", ("tools/build_site.py", "--check")),
            ("validate_full", ("tools/validate.py", "--public-check", "--lint")),
            ("validate_standalone", ("tools/validate.py", "--standalone", "--public-check", "--lint")),
            ("prepare_public_stage", ("tools/prepare_public_export.py", "--stage-dir", "build/public-stage", "--public-only", "--sync-git")),
        ):
            ok, out = _run_py(root, *cmd)
            steps[label] = {"ok": ok, "summary": out[:400]}
            if not ok:
                ok_all = False
        if push_public:
            if ok_all:
                ok_push, push_info = push_public_stage(root)
                steps["push_public_stage"] = push_info
                if not ok_push:
                    ok_all = False
            else:
                steps["push_public_stage"] = {
                    "ok": False,
                    "status": "skipped_prior_failure",
                    "error": "prior finalize step failed",
                }
        status = compute_cycle_status(root)
    return ok_all, {"ok": ok_all, "mode": "finalize", "steps": steps, "status": status}


def main() -> int:
    ap = argparse.ArgumentParser(description="Prepare, harvest, inspect, lock, or finalize a local publishing cycle")
    ap.add_argument("--root", type=Path, default=CHRON_ROOT)
    ap.add_argument("--prepare", action="store_true", help="Alias for --harvest: refresh harvest/actors/pins and emit rotation status")
    ap.add_argument("--harvest", action="store_true", help="Refresh harvest, corpus metrics, actor registry, and pins under the repo write lock")
    ap.add_argument("--status-only", action="store_true", help="Emit read-only rotation and cadence status without acquiring the write lock")
    ap.add_argument("--finalize", action="store_true", help="Rebuild index + site, validate, and stage linear public export under the repo write lock")
    ap.add_argument(
        "--push-public",
        action="store_true",
        help="Only used with --finalize: run all fail-closed gates and fast-forward push build/public-stage to origin/main if scrubbed public content changed",
    )
    ap.add_argument("--skip-network", action="store_true", help="Skip gh api harvest/sync steps during --prepare/--harvest")
    ap.add_argument("--lock-timeout", type=float, default=120.0, help="Seconds to wait for build/.repo_write.lock (default: 120)")
    ap.add_argument("--lock-exec", action="store_true", help="Run the trailing command while holding build/.repo_write.lock")
    ap.add_argument("cmd", nargs=argparse.REMAINDER, help="Command to execute when --lock-exec is set (prefix with '--')")
    args = ap.parse_args()

    if args.lock_exec:
        cmd = list(args.cmd or [])
        if cmd and cmd[0] == "--":
            cmd = cmd[1:]
        if not cmd:
            ap.error("--lock-exec requires a command after '--'")
        with repo_write_lock(args.root, timeout_s=args.lock_timeout):
            proc = subprocess.run(cmd, cwd=str(args.root), check=False)
            return int(proc.returncode)

    if args.status_only:
        ok, report = run_status_only(args.root)
    elif args.finalize:
        ok, report = run_finalize(args.root, push_public=args.push_public, lock_timeout=args.lock_timeout)
    elif args.harvest:
        ok, report = run_harvest(args.root, skip_network=args.skip_network, lock_timeout=args.lock_timeout)
    else:
        ok, report = run_prepare(args.root, skip_network=args.skip_network, lock_timeout=args.lock_timeout)
    print(json.dumps(report, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
