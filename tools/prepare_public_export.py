#!/usr/bin/env python3
"""Pure-stdlib public release audit and scrubbed public-only staging exporter.

Never creates git remotes, never pushes, never publishes online.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from chron_common import CHRON_ROOT, load_site_config

FORBIDDEN_STAGE_PREFIXES = ("raw/", "build/", ".git/")
FORBIDDEN_STAGE_FILES = {"AGENTS.local.md", "AGENTS.historian.md", "AGENTS.newsroom.md"}
PRIVATE_ONLY_FILES = {
    "AGENTS.local.md",
    "AGENTS.historian.md",
    "AGENTS.newsroom.md",
    "xref_wanted.jsonl",
    "DECISIONS.md",
    "PUBLIC_RELEASE_CHECKLIST.md",
    "editorial/pitches.json",
    "arcs/ada-sm89-unlocked-to-locked.md",
    "lessons/roofline-pivot-and-scorer-integrity.md",
    "ledger/metrics/rdk_campaign.jsonl",
}
PRIVATE_ONLY_PREFIXES = ("editorial/notebooks/", "editorial/evolution/")
PRIVATE_ARCS = {"arc:ada-sm89-unlocked-to-locked"}
PRIVATE_ACTOR_ALIASES = {
    "pmx06-worker",
    "colab-l4-worker",
    "lab-worker",
    "lab-coordinator",
    "side-researcher",
    "campaign-manager",
    "coordinator",
}
PRIVATE_METRIC_ROW_RE = re.compile(
    r"pmx06|colab_ledger|colab-l4|colab-a100|vast-5090|adr00|adr:00|"
    r"state_experiments|lab-4090|lab_4090|4090|rdk-pr|rdk-exp|rdk-adr|"
    r"\bCU\b|colabfold-dev-notes",
    re.I,
)
PRIVATE_LEAK_PATTERNS: dict[str, re.Pattern[str]] = {
    "pmx06": re.compile(r"\bpmx06\b", re.I),
    "vast_5090": re.compile(r"\bvast-5090\b", re.I),
    "colab_a100": re.compile(r"\bcolab-a100\b", re.I),
    "colab_l4": re.compile(r"\bcolab-l4\b", re.I),
    "unlocked_4070tis": re.compile(r"rtx4070tis-unlocked|ad103_experimental", re.I),
    "private_sibling_repo": re.compile(r"\b(?:colabfold-dev-notes|colabfold-lit|colab_ledger|state_experiments)\b", re.I),
    "adr_ref": re.compile(r"\b(?:adr:00\d\d|ADR\s+00\d\d)\b"),
    "private_exp_id": re.compile(r"\bexp:(?:pmx06|lab-|colab-|stage2b)", re.I),
    "cu_spend": re.compile(r"\b\d+\.\d+\s*CU\b", re.I),
    "internal_worker": re.compile(r"\b(?:novelty-architect|sass-radar|pr-auditor|bug-hunter)\b", re.I),
    "internal_cycle": re.compile(r"\bCycle\s+0\d\d\b"),
    "internal_taint": re.compile(r'"taint"\s*:\s*"internal"'),
    "lab_log_badge": re.compile(r">Lab log<"),
}
SCAN_SUFFIXES = {".md", ".json", ".jsonl", ".html", ".xml", ".rss", ".js", ".txt", ".yml", ".yaml", ".toml", ".svg"}
NOREPLY_OR_SAFE_EMAIL_RE = re.compile(r"@users\.noreply\.github\.com$", re.I)


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)


def _run_py(cwd: Path, script: str, *args: str) -> tuple[bool, str]:
    res = subprocess.run([sys.executable, script, *args], cwd=str(cwd), capture_output=True, text=True, check=False)
    out = (res.stdout + res.stderr).strip()
    return res.returncode == 0, out


def scan_private_leaks(stage_dir: Path) -> list[str]:
    leaks: list[str] = []
    for p in sorted(stage_dir.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(stage_dir)
        rel_str = rel.as_posix()
        if rel_str.startswith(("tools/", "tests/", ".git/", ".github/")):
            continue
        if p.suffix.lower() not in SCAN_SUFFIXES:
            continue
        try:
            txt = p.read_text(encoding="utf-8")
        except Exception:
            continue
        for label, rx in PRIVATE_LEAK_PATTERNS.items():
            m = rx.search(txt)
            if m:
                leaks.append(f"{rel_str}: {label} ({m.group(0)})")
    return leaks


def _scrub_public_stage(stage_dir: Path) -> None:
    # 1. Scrub actors/registry.json aliases & work string for neutral public view
    reg_path = stage_dir / "actors" / "registry.json"
    if reg_path.is_file():
        reg = json.loads(reg_path.read_text(encoding="utf-8"))
        rdk = (reg.get("actors") or {}).get("agent:rdk-swarm")
        if isinstance(rdk, dict):
            aliases = [a for a in (rdk.get("aliases") or []) if a not in PRIVATE_ACTOR_ALIASES]
            rdk["aliases"] = aliases
            rdk["work"] = "Multi-GPU optimization team across Ada, Ampere, Hopper, and Blackwell GPUs"
        reg_path.write_text(json.dumps(reg, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    # 2. Filter events to public-only and strip private evidence/arc/cite refs
    event_files: list[Path] = []
    ev_main = stage_dir / "ledger" / "events.jsonl"
    if ev_main.is_file():
        event_files.append(ev_main)
    ev_d = stage_dir / "ledger" / "events.d"
    if ev_d.is_dir():
        event_files.extend(sorted(ev_d.glob("*.jsonl")))
    for ef in event_files:
        kept: list[str] = []
        for raw in ef.read_text(encoding="utf-8").splitlines():
            if not raw.strip():
                continue
            ev = json.loads(raw)
            if ev.get("taint") == "internal":
                continue
            if "evidence" in ev:
                ev["evidence"] = [
                    x for x in (ev.get("evidence") or [])
                    if not str(x).startswith(("exp:", "adr:"))
                ]
                if not ev["evidence"]:
                    continue
            if "arcs" in ev:
                arcs = [a for a in (ev.get("arcs") or []) if a not in PRIVATE_ARCS]
                if arcs:
                    ev["arcs"] = arcs
                else:
                    ev.pop("arcs", None)
            if "cites" in ev:
                cites = [c for c in (ev.get("cites") or []) if str(c).startswith("lit:")]
                if cites:
                    ev["cites"] = cites
                else:
                    ev.pop("cites", None)
            kept.append(json.dumps(ev, sort_keys=True))
        if kept:
            ef.write_text("\n".join(kept) + "\n", encoding="utf-8")
        elif ef != ev_main:
            ef.unlink()
        else:
            ef.write_text("", encoding="utf-8")

    # 3. Filter ledger/metrics/daily.jsonl to strictly public swarm metrics
    daily = stage_dir / "ledger" / "metrics" / "daily.jsonl"
    if daily.is_file():
        kept_m = [
            raw for raw in daily.read_text(encoding="utf-8").splitlines()
            if raw.strip() and not PRIVATE_METRIC_ROW_RE.search(raw)
        ]
        if kept_m:
            daily.write_text("\n".join(kept_m) + "\n", encoding="utf-8")
        else:
            daily.unlink()

    # 4. Scrub inputs.lock.json to drop private repo SHA and non-lit cited_ids
    lock_path = stage_dir / "inputs.lock.json"
    if lock_path.is_file():
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
        lock.pop("colabfold_dev_notes_head", None)
        cl = lock.get("colabfold_lit")
        if isinstance(cl, dict):
            cited = cl.get("cited_ids") or {}
            pub_cited = {
                k: v for k, v in cited.items()
                if str(k).startswith("lit:")
            }
            cl["cited_ids"] = pub_cited
        curls = lock.get("comment_urls")
        if isinstance(curls, dict):
            lock["comment_urls"] = {
                str(k): str(v)
                for k, v in sorted(curls.items())
                if str(k).startswith("cmt:gh-") and str(v).startswith("https://github.com/sokrypton/")
            }
        lock_path.write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    # 5. Scrub private sibling repo names from staged CONTRACT.md
    contract = stage_dir / "CONTRACT.md"
    if contract.is_file():
        ctext = contract.read_text(encoding="utf-8")
        ctext = ctext.replace(
            "- `colabfold-chronicle` depends on `colabfold-lit` (one-way DAG: upstream operational state -> `colabfold-lit` -> `colabfold-chronicle`).",
            "- Standalone public edition validates external references strictly against pinned metadata in `inputs.lock.json`.",
        )
        ctext = ctext.replace(
            "  - `colabfold-lit`: `export/manifest.json` `content_hash`, `contract_version`, and `cited_ids` metadata for standalone validation (refreshed via `python3 tools/resolve.py sync-pin`).\n",
            "  - `inputs.lock.json`: pinned `cited_ids` metadata for standalone validation.\n",
        )
        ctext = ctext.replace(
            "  - `colabfold-dev-notes`: git HEAD SHA (snapshot context; live working tree may be ahead).\n",
            "",
        )
        ctext = ctext.replace(
            "MUST exist in `colabfold-lit`'s manifest (or `inputs.lock.json` `cited_ids` under `--standalone`).",
            "MUST exist in `inputs.lock.json` `cited_ids`.",
        )
        ctext = ctext.replace("`colabfold-lit` (pinned manifest)", "`inputs.lock.json` (pinned metadata)")
        contract.write_text(ctext, encoding="utf-8")

    # 6. Drop stale export/ids.lock and stale docs/ so both regenerate cleanly for public-only IDs
    ids_lock = stage_dir / "export" / "ids.lock"
    if ids_lock.is_file():
        ids_lock.unlink()
    docs_dir = stage_dir / "docs"
    if docs_dir.is_dir():
        shutil.rmtree(docs_dir)


def audit_repo(root: Path = CHRON_ROOT, include_reports: bool = False) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    notes: list[str] = []

    rem = _git(root, "remote", "-v")
    if rem.stdout.strip():
        warnings.append("git remote configured (expected local-only before manual release)")

    bad_tracked = _git(root, "ls-files", "--", "raw/issues", "raw/discord", "build", "AGENTS.local.md")
    if bad_tracked.stdout.strip():
        errors.append(f"forbidden tracked files: {bad_tracked.stdout.strip().splitlines()}")

    log_res = _git(root, "log", "--format=%h|%ae|%ce")
    bad_emails: list[str] = []
    if log_res.returncode == 0:
        for line in log_res.stdout.splitlines():
            parts = line.split("|")
            if len(parts) != 3:
                continue
            sha, ae, ce = parts
            for em in (ae, ce):
                if em and not NOREPLY_OR_SAFE_EMAIL_RE.search(em):
                    bad_emails.append(f"{sha}:{em}")
    if bad_emails:
        warnings.append(f"non-noreply emails in local git history: {', '.join(bad_emails[:5])}")

    hist_check = _git(root, "log", "--format=%h", "-S", "Interactive Side-Research", "--", "AGENTS.md")
    if hist_check.stdout.strip():
        shas = hist_check.stdout.strip().splitlines()
        notes.append(f"local-only AGENTS.md present in earlier commits ({', '.join(shas)}); use orphan public branch on release")

    pmx = _git(root, "grep", "-l", "pmx06")
    if pmx.stdout.strip():
        notes.append(f"pmx06 label appears in {len(pmx.stdout.strip().splitlines())} tracked file(s) in private archive (scrubbed by default in --public-only stage)")

    reports_dir = root / "reports"
    if reports_dir.is_dir() and not include_reports:
        rfiles = [p.name for p in sorted(reports_dir.glob("*.md"))]
        if rfiles:
            notes.append(f"reports/ ({len(rfiles)} file(s)) excluded from public stage by default; pass --include-reports if desired")

    for label, cmd in (
        ("build_index --check", ("tools/build_index.py", "--check")),
        ("build_site --check", ("tools/build_site.py", "--check")),
        ("validate --standalone --public-check --lint", ("tools/validate.py", "--standalone", "--public-check", "--lint")),
    ):
        ok, out = _run_py(root, *cmd)
        if not ok:
            errors.append(f"{label} failed: {out}")

    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "notes": notes,
        "release_commands_preview": [
            "python3 tools/prepare_public_export.py --stage-dir build/public-stage --public-only --repo-url https://github.com/rdk/colabfold-swarm-chronicle --base-url https://rdk.github.io/colabfold-swarm-chronicle --sync-git",
            "# Inspect build/public-stage, verify linear commit lineage and private_leaks == [], then push fast-forward only.",
        ],
    }


def stage_public_export(
    root: Path = CHRON_ROOT,
    stage_dir: Path | None = None,
    base_url: str | None = None,
    repo_url: str | None = None,
    include_reports: bool = False,
    public_only: bool = True,
    init_orphan_git: bool = False,
    sync_git: bool = False,
) -> dict[str, Any]:
    if stage_dir is None:
        raise ValueError("stage_dir required")
    stage_dir = stage_dir.resolve()
    if stage_dir == root.resolve():
        raise ValueError("stage_dir must be separate from repo root")

    work_dir = stage_dir.parent / f".{stage_dir.name}.staging"
    old_dir = stage_dir.parent / f".{stage_dir.name}.old"
    for tmp_d in (work_dir, old_dir):
        if tmp_d.exists():
            shutil.rmtree(tmp_d)
    work_dir.mkdir(parents=True, exist_ok=True)

    copied = 0
    for src in sorted(root.rglob("*")):
        if not src.is_file():
            continue
        rel = src.relative_to(root)
        rel_str = rel.as_posix()
        if any(rel_str.startswith(p) for p in FORBIDDEN_STAGE_PREFIXES):
            continue
        if rel_str in FORBIDDEN_STAGE_FILES or "__pycache__" in rel.parts or src.suffix == ".pyc":
            continue
        if not include_reports and rel_str.startswith("reports/"):
            continue
        if public_only and rel_str in PRIVATE_ONLY_FILES:
            continue
        if public_only and any(rel_str.startswith(p) for p in PRIVATE_ONLY_PREFIXES):
            continue
        dst = work_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied += 1

    if public_only:
        _scrub_public_stage(work_dir)

    if base_url or repo_url or public_only:
        cfg = load_site_config(work_dir)
        if base_url:
            cfg["base_url"] = base_url.rstrip("/")
        if repo_url:
            cfg["repo_url"] = repo_url.rstrip("/")
        if public_only or base_url or repo_url:
            cfg["public_status"] = "public_live"
        (work_dir / "site.config.json").write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")

    errors: list[str] = []
    if public_only:
        for label, cmd in (
            ("staged build_index", ("tools/build_index.py",)),
            ("staged build_site", ("tools/build_site.py",)),
        ):
            ok, out = _run_py(work_dir, *cmd)
            if not ok:
                errors.append(f"{label} failed: {out}")
    elif base_url or repo_url:
        ok, out = _run_py(work_dir, "tools/build_site.py")
        if not ok:
            errors.append(f"staged build_site failed: {out}")

    for label, cmd in (
        ("staged build_index --check", ("tools/build_index.py", "--check")),
        ("staged build_site --check", ("tools/build_site.py", "--check")),
        ("staged validate --standalone --public-check --lint", ("tools/validate.py", "--standalone", "--public-check", "--lint")),
    ):
        ok, out = _run_py(work_dir, *cmd)
        if not ok:
            errors.append(f"{label} failed: {out}")

    private_leaks = scan_private_leaks(work_dir) if public_only else []
    if private_leaks:
        errors.append(f"private leak(s) detected: {private_leaks[:12]}")

    counts: dict[str, Any] = {}
    short_hash = "edition"
    sum_path = work_dir / "export" / "summary.json"
    if sum_path.is_file():
        try:
            sum_data = json.loads(sum_path.read_text(encoding="utf-8"))
            counts = sum_data.get("counts") or {}
            raw_hash = str(sum_data.get("content_hash") or "").strip()
            if raw_hash:
                short_hash = raw_hash[:12]
        except ValueError:
            pass

    commit_sha: str | None = None
    git_mode: str | None = None
    git_changed = False
    if not errors and (sync_git or init_orphan_git):
        if sync_git and (stage_dir / ".git").is_dir():
            prev_sum_path = stage_dir / "export" / "summary.json"
            if prev_sum_path.is_file() and sum_path.is_file():
                try:
                    prev_sum = json.loads(prev_sum_path.read_text(encoding="utf-8"))
                    cur_sum = json.loads(sum_path.read_text(encoding="utf-8"))
                    prev_cmp = {k: v for k, v in prev_sum.items() if k != "generated_at"}
                    cur_cmp = {k: v for k, v in cur_sum.items() if k != "generated_at"}
                    if prev_cmp == cur_cmp:
                        shutil.copy2(prev_sum_path, sum_path)
                except ValueError:
                    pass
            prev_lock_path = stage_dir / "inputs.lock.json"
            cur_lock_path = work_dir / "inputs.lock.json"
            if prev_lock_path.is_file() and cur_lock_path.is_file():
                try:
                    prev_lock = json.loads(prev_lock_path.read_text(encoding="utf-8"))
                    cur_lock = json.loads(cur_lock_path.read_text(encoding="utf-8"))
                    prev_lcmp = {k: v for k, v in prev_lock.items() if k != "pinned_at"}
                    cur_lcmp = {k: v for k, v in cur_lock.items() if k != "pinned_at"}
                    if prev_lcmp == cur_lcmp:
                        shutil.copy2(prev_lock_path, cur_lock_path)
                except ValueError:
                    pass
            shutil.copytree(stage_dir / ".git", work_dir / ".git", symlinks=True)
            add_res = _git(work_dir, "add", "-A")
            if add_res.returncode != 0:
                errors.append(f"sync git add failed: {(add_res.stdout + add_res.stderr).strip()}")
            else:
                diff_res = _git(work_dir, "diff", "--cached", "--quiet")
                if diff_res.returncode == 0:
                    git_mode = "sync_unchanged"
                    git_changed = False
                    commit_sha = _git(work_dir, "rev-parse", "--short", "HEAD").stdout.strip()
                elif diff_res.returncode == 1:
                    cmt_res = _git(
                        work_dir,
                        "-c",
                        "user.name=rdk",
                        "-c",
                        "user.email=rdk@users.noreply.github.com",
                        "commit",
                        "-m",
                        f"Sync public edition ({short_hash})",
                    )
                    if cmt_res.returncode != 0:
                        errors.append(f"sync git commit failed: {(cmt_res.stdout + cmt_res.stderr).strip()}")
                    else:
                        git_mode = "sync_committed"
                        git_changed = True
                        commit_sha = _git(work_dir, "rev-parse", "--short", "HEAD").stdout.strip()
                else:
                    errors.append(f"sync git diff check failed: {(diff_res.stdout + diff_res.stderr).strip()}")
        else:
            init_res = _git(work_dir, "init", "-b", "main")
            add_res = _git(work_dir, "add", "-A")
            cmt_res = _git(
                work_dir,
                "-c",
                "user.name=rdk",
                "-c",
                "user.email=rdk@users.noreply.github.com",
                "commit",
                "-m",
                "Initial public release of ColabFold Swarm Chronicle",
            )
            if init_res.returncode != 0 or add_res.returncode != 0 or cmt_res.returncode != 0:
                errors.append(f"orphan git init failed: {(init_res.stderr + add_res.stderr + cmt_res.stderr).strip()}")
            else:
                git_mode = "init_orphan"
                git_changed = True
                commit_sha = _git(work_dir, "rev-parse", "--short", "HEAD").stdout.strip()

    if not errors:
        if stage_dir.exists():
            stage_dir.rename(old_dir)
        work_dir.rename(stage_dir)
        if old_dir.exists():
            shutil.rmtree(old_dir)
    else:
        if work_dir.exists():
            shutil.rmtree(work_dir)

    return {
        "ok": not errors,
        "public_only": public_only,
        "stage_dir": str(stage_dir),
        "copied": copied,
        "counts": counts,
        "private_leaks": private_leaks,
        "orphan_commit": commit_sha if git_mode == "init_orphan" else None,
        "commit": commit_sha,
        "git_mode": git_mode,
        "git_changed": git_changed,
        "errors": errors,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit and optionally stage a scrubbed public-only export (never pushes)")
    ap.add_argument("--root", type=Path, default=CHRON_ROOT)
    ap.add_argument("--dry-run", action="store_true", help="Run public release audit only (default)")
    ap.add_argument("--stage-dir", type=Path, default=None, help="Copy scrubbed public files into PATH and validate standalone")
    ap.add_argument("--base-url", default=None, help="Override site base_url in staged export")
    ap.add_argument("--repo-url", default=None, help="Override site repo_url in staged export")
    ap.add_argument("--include-reports", action="store_true", help="Include reports/ in the public stage")
    ap.add_argument("--public-only", action="store_true", default=True, help="Scrub all private/internal lab events, CU spend, and sibling refs (default ON)")
    ap.add_argument("--include-internal", action="store_true", help="Disable public-only scrubbing and mirror internal lab records")
    ap.add_argument("--init-orphan-git", action="store_true", help="Initialize a fresh 1-commit orphan git repo inside --stage-dir (0 remotes)")
    ap.add_argument(
        "--sync-git",
        action="store_true",
        help="Preserve existing git history/origin in --stage-dir and append a linear commit only when scrubbed public files change; initializes a 1-commit main branch if missing",
    )
    args = ap.parse_args()

    public_only = not args.include_internal
    audit = audit_repo(args.root, include_reports=args.include_reports)
    if args.stage_dir is not None:
        staged = stage_public_export(
            args.root,
            args.stage_dir,
            base_url=args.base_url,
            repo_url=args.repo_url,
            include_reports=args.include_reports,
            public_only=public_only,
            init_orphan_git=args.init_orphan_git,
            sync_git=args.sync_git,
        )
        print(json.dumps({"audit": audit, "stage": staged}, indent=2))
        return 0 if (audit["ok"] and staged["ok"]) else 1

    print(json.dumps(audit, indent=2))
    return 0 if audit["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
