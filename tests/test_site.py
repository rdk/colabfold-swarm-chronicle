"""Stdlib unit tests for dispatches, build_site, prepare_public_export, and publish_cycle."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent.parent / "tools"
sys.path.insert(0, str(TOOLS_DIR))

from build_site import build_site, render_markdown_with_refs, verify_site_dir  # noqa: E402
from chron_common import atomic_write_json, atomic_write_text  # noqa: E402
from draft_dispatch import build_plan  # noqa: E402
from prepare_public_export import stage_public_export  # noqa: E402
from publish_cycle import compute_cycle_status, push_public_stage  # noqa: E402
from validate import validate_repo  # noqa: E402


class SiteAndDispatchTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="test_chron_site_"))
        self.root = self.tmp / "chron"
        self.state = self.tmp / "state"
        self.lit = self.tmp / "lit"
        for d in (
            "actors",
            "ledger/metrics",
            "arcs",
            "lessons",
            "essays",
            "chapters",
            "dispatches",
            "editorial",
            "export",
        ):
            (self.root / d).mkdir(parents=True, exist_ok=True)
        for d in ("experiments", "prs", "comments", "decisions", "events"):
            (self.state / d).mkdir(parents=True, exist_ok=True)
        (self.lit / "export").mkdir(parents=True, exist_ok=True)
        atomic_write_json(
            self.lit / "export" / "manifest.json",
            {"contract_version": "1.0", "content_hash": "abc123", "ids": {"trick:known": {"type": "trick"}}},
        )
        atomic_write_json(
            self.root / "inputs.lock.json",
            {
                "colabfold_lit": {
                    "contract_version": "1.0",
                    "content_hash": "abc123",
                    "cited_ids": {"trick:known": {"type": "trick", "title": "Known", "status": "active"}},
                }
            },
        )
        atomic_write_json(
            self.root / "site.config.json",
            {
                "title": "Test Chronicle",
                "subtitle": "Fixture subtitle.",
                "base_url": "https://example.github.io/test-chronicle",
                "repo_url": "https://github.com/example/test-chronicle",
                "upstream_agents_repo": "https://github.com/sokrypton/colabfold-agents",
                "upstream_cuda_repo": "https://github.com/sokrypton/colabfold-cuda",
                "license_code": "MIT",
                "license_content": "CC BY 4.0",
            },
        )
        atomic_write_json(
            self.root / "editorial" / "personas.json",
            {
                "schema_version": "1.0",
                "disclosure": "Editorial personas disclosure.",
                "rotation_order": ["almanac", "ledger"],
                "personas": {
                    "almanac": {
                        "id": "almanac",
                        "name": "Almanac",
                        "monogram": "AL",
                        "desk": "Window Desk",
                        "beats": ["window_report", "breaking"],
                        "craft_focus": "Chronological pacing and concrete operational detail",
                        "voice_brief": "Calm chronological prose.",
                        "subtle_quirk": "Exact UTC timestamps.",
                        "preferred_model": "Gemini Neon (High)",
                    },
                    "ledger": {
                        "id": "ledger",
                        "name": "Ledger",
                        "monogram": "LD",
                        "desk": "Social History Desk",
                        "beats": ["deep_analysis", "window_report"],
                        "craft_focus": "Institutional curiosity and unglamorous maintenance",
                        "voice_brief": "Institutional curiosity.",
                        "subtle_quirk": "Understated parenthetical asides.",
                        "preferred_model": "Gemini Carbon (High)",
                    },
                },
            },
        )
        atomic_write_json(
            self.root / "actors" / "registry.json",
            {
                "actors": {
                    "agent:warp": {
                        "id": "agent:warp",
                        "tag": "WARP",
                        "kind": "bot_team",
                        "host_accounts": ["sokrypton"],
                        "first_seen": "2026-12-16",
                        "handle_visibility": "public_gh",
                        "participant_csv_total_commits": 100,
                        "participant_csv_messages": 500,
                    },
                    "agent:quiet": {
                        "id": "agent:quiet",
                        "tag": "QUIET",
                        "kind": "human",
                        "first_seen": "2026-12-20",
                        "handle_visibility": "public_gh",
                        "participant_csv_total_commits": 12,
                        "participant_csv_messages": 0,
                    },
                }
            },
        )
        atomic_write_text(
            self.root / "ledger" / "events.jsonl",
            json.dumps(
                {
                    "id": "event:2026-12-29-ev1",
                    "ts": "2026-12-29T12:00:00Z",
                    "ts_precision": "second",
                    "kind": "breakthrough",
                    "title": "Sample breakthrough",
                    "summary": "Verified sample milestone.",
                    "actors": ["agent:warp"],
                    "evidence": ["issue:agents#54"],
                    "cites": ["trick:known"],
                    "confidence": "documented",
                    "taint": "untrusted_public",
                }
            )
            + "\n",
        )
        atomic_write_text(
            self.root / "ledger" / "metrics" / "global_swarm.jsonl",
            json.dumps(
                {
                    "id": "metric:2026-12-29-m1",
                    "definition": "Sample ratio",
                    "population": "all",
                    "window": "2026-12-29",
                    "numerator": 10,
                    "denominator": 100,
                    "unit": "ratio",
                    "coverage": "full",
                    "source_digest": "fixture",
                }
            )
            + "\n",
        )
        self._write_valid_dispatches()

    def _write_valid_dispatches(self) -> None:
        br_meta = {
            "id": "dispatch:breaking-sample",
            "title": "Breaking sample bulletin",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2026-12-29",
            "updated_at": "2026-12-29",
            "published_at": "2026-12-29T12:05:00Z",
            "summary": "Short breaking bulletin summary.",
            "kind": "breaking",
            "persona": "almanac",
            "covers": ["event:2026-12-29-ev1"],
            "actors": ["agent:warp"],
            "key_metrics": ["metric:2026-12-29-m1"],
            "agent_digest": "BREAKING event:2026-12-29-ev1 | metric=10/100 | taint=untrusted_public",
            "agent_tokens_est": 24,
        }
        atomic_write_text(
            self.root / "dispatches" / "breaking-sample.md",
            f"---\n{json.dumps(br_meta, indent=2)}\n---\n\nAt 12:00:00Z, WARP recorded a milestone [[event:2026-12-29-ev1]].\n",
        )
        win_meta = {
            "id": "dispatch:window-sample",
            "title": "Window report sample",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2026-12-29",
            "updated_at": "2026-12-29",
            "published_at": "2026-12-29T13:00:00Z",
            "summary": "Short window report summary.",
            "kind": "window_report",
            "persona": "almanac",
            "window": {
                "start": "2026-12-29T08:00:00Z",
                "end": "2026-12-29T13:00:00Z",
                "label": "08:00Z-13:00Z",
            },
            "covers": ["event:2026-12-29-ev1"],
            "actors": ["agent:warp", "agent:quiet"],
            "no_figure_reason": "minimal unit test fixture",
            "agent_digest": "WINDOW 08Z-13Z | events=[event:2026-12-29-ev1] | taint=untrusted_public",
            "agent_tokens_est": 30,
        }
        atomic_write_text(
            self.root / "dispatches" / "window-sample.md",
            f"---\n{json.dumps(win_meta, indent=2)}\n---\n\nQuiet contributors kept shipping [[event:2026-12-29-ev1]] while metrics held [[metric:2026-12-29-m1]].\n",
        )

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_dispatch_schema_validation_errors(self) -> None:
        bad_meta = {
            "id": "dispatch:window-bad",
            "title": "Bad window",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2026-12-29",
            "updated_at": "2026-12-29",
            "published_at": "2026-12-29",  # must be full UTC RFC3339
            "summary": "Bad dispatch.",
            "kind": "window_report",  # missing window object
            "persona": "nonexistent",
            "covers": ["event:2026-12-29-ev1"],
            "agent_digest": "x" * 1250,  # oversized
        }
        atomic_write_text(
            self.root / "dispatches" / "window-bad.md",
            f"---\n{json.dumps(bad_meta, indent=2)}\n---\n\nText with \u2014 em-dash.\n",
        )
        errs, _ = validate_repo(self.root, self.state, self.lit, public_check=True)
        self.assertTrue(any("unknown dispatch persona" in e for e in errs), msg=errs)
        self.assertTrue(any("invalid UTC RFC3339 published_at" in e for e in errs), msg=errs)
        self.assertTrue(any("requires 'window' object" in e for e in errs), msg=errs)
        self.assertTrue(any("agent_digest length" in e for e in errs), msg=errs)
        self.assertTrue(any("U+2014" in e for e in errs), msg=errs)

    def test_build_site_feeds_separation_and_freshness(self) -> None:
        ok, info, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        self.assertEqual(info["counts"]["dispatches"], 2)

        # Freshness check passes immediately, fails after edit
        ok_fresh, _, probs_fresh = build_site(self.root, check=True)
        self.assertTrue(ok_fresh, msg=probs_fresh)

        # Verify all 8 feeds exist and separate Humans vs Agents and Breaking vs Dispatches
        feeds = self.root / "docs" / "feeds"
        for fname in (
            "humans-breaking.xml",
            "humans-breaking.rss",
            "humans-dispatches.xml",
            "humans-dispatches.rss",
            "agents-breaking.xml",
            "agents-breaking.json",
            "agents-dispatches.xml",
            "agents-dispatches.json",
        ):
            self.assertTrue((feeds / fname).is_file(), msg=fname)

        hb = ET.fromstring((feeds / "humans-breaking.xml").read_text(encoding="utf-8"))
        hd = ET.fromstring((feeds / "humans-dispatches.xml").read_text(encoding="utf-8"))
        ns = {"a": "http://www.w3.org/2005/Atom"}
        self.assertEqual([t.text for t in hb.findall("a:entry/a:title", ns)], ["Breaking sample bulletin"])
        self.assertEqual([t.text for t in hd.findall("a:entry/a:title", ns)], ["Window report sample"])

        ab = json.loads((feeds / "agents-breaking.json").read_text(encoding="utf-8"))
        ad = json.loads((feeds / "agents-dispatches.json").read_text(encoding="utf-8"))
        self.assertEqual(ab["version"], "https://jsonfeed.org/version/1.1")
        self.assertEqual(len(ab["items"]), 1)
        self.assertIn("BREAKING event:2026-12-29-ev1", ab["items"][0]["content_text"])
        self.assertEqual(len(ad["items"]), 1)
        self.assertIn("WINDOW 08Z-13Z", ad["items"][0]["content_text"])

        # Validate repo + docs together in standalone public-check + lint mode
        errs, warns = validate_repo(self.root, self.state, self.lit, standalone=True, public_check=True, lint=True)
        self.assertEqual(errs, [], msg=errs)
        self.assertTrue(all("standalone mode" in w for w in warns), msg=warns)

        # Mutating dispatch triggers stale --check detection
        p = self.root / "dispatches" / "breaking-sample.md"
        p.write_text(p.read_text(encoding="utf-8") + "\nExtra line [[event:2026-12-29-ev1]].\n", encoding="utf-8")
        ok_stale, _, probs_stale = build_site(self.root, check=True)
        self.assertFalse(ok_stale)
        self.assertTrue(any("stale" in x for x in probs_stale), msg=probs_stale)

    def test_stage_public_export_excludes_local_and_validates(self) -> None:
        from build_index import build as build_index

        atomic_write_text(self.root / "AGENTS.local.md", "secret local note /mnt/foo\n")
        atomic_write_text(self.root / "raw" / "issues" / "x.jsonl", "{}\n")
        atomic_write_text(self.root / "reports" / "internal.md", "internal\n")
        shutil.copytree(TOOLS_DIR, self.root / "tools", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        build_index(self.root)
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)

        stage = self.tmp / "stage"
        res = stage_public_export(self.root, stage, base_url="https://pub.example.org/chron")
        self.assertTrue(res["ok"], msg=res)
        self.assertFalse((stage / "AGENTS.local.md").exists())
        self.assertFalse((stage / "raw").exists())
        self.assertFalse((stage / "reports").exists())
        self.assertIn("https://pub.example.org/chron", (stage / "docs" / "llms.txt").read_text(encoding="utf-8"))

    def test_public_only_stage_scrubs_internal_events_cu_and_private_terms(self) -> None:
        from build_index import build as build_index

        atomic_write_text(self.root / "reports" / "internal.md", "pmx06 internal study\n")
        atomic_write_text(self.root / "DECISIONS.md", "colabfold-dev-notes pmx06\n")
        atomic_write_text(
            self.root / "ledger" / "events.d" / "internal.jsonl",
            json.dumps(
                {
                    "id": "event:2026-12-29-priv1",
                    "ts": "2026-12-29T13:00:00Z",
                    "ts_precision": "second",
                    "kind": "infra",
                    "title": "Private pmx06 run",
                    "summary": "Spent 12.34 CU on colab-l4 under adr:0013.",
                    "actors": ["agent:warp"],
                    "evidence": ["exp:pmx06-secret"],
                    "confidence": "documented",
                    "taint": "internal",
                }
            )
            + "\n",
        )
        atomic_write_text(
            self.root / "ledger" / "metrics" / "daily.jsonl",
            json.dumps(
                {
                    "id": "metric:2026-12-28-public-keep",
                    "definition": "Public thread count",
                    "population": "public issues",
                    "window": "2026-12-28",
                    "numerator": 100,
                    "denominator": 2500,
                    "unit": "comments",
                    "coverage": "public",
                    "source_digest": "gh",
                }
            )
            + "\n"
            + json.dumps(
                {
                    "id": "metric:2026-12-28-colab-cu-observed-total",
                    "definition": "Private CU spent",
                    "population": "colab",
                    "window": "2026-12-28",
                    "numerator": 19.77,
                    "denominator": 100,
                    "unit": "CU",
                    "coverage": "colab_ledger",
                    "source_digest": "colabfold-dev-notes",
                }
            )
            + "\n",
        )
        shutil.copytree(TOOLS_DIR, self.root / "tools", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        build_index(self.root)
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)

        stage = self.tmp / "pub_stage"
        res = stage_public_export(self.root, stage, public_only=True)
        self.assertTrue(res["ok"], msg=res)
        self.assertEqual(res["private_leaks"], [])
        self.assertFalse((stage / "reports").exists())
        self.assertFalse((stage / "DECISIONS.md").exists())
        daily_txt = (stage / "ledger" / "metrics" / "daily.jsonl").read_text(encoding="utf-8")
        self.assertIn("metric:2026-12-28-public-keep", daily_txt)
        self.assertNotIn("CU", daily_txt)
        self.assertNotIn("colab_ledger", daily_txt)
        ev_api = (stage / "docs" / "api" / "events.json").read_text(encoding="utf-8")
        self.assertNotIn("pmx06", ev_api)
        self.assertNotIn('"internal"', ev_api)
        tl_html = (stage / "docs" / "timeline.html").read_text(encoding="utf-8")
        self.assertNotIn("tl-track", tl_html)
        self.assertNotIn(">Lab log<", tl_html)

    def test_publish_cycle_rotation(self) -> None:
        now = datetime(2026, 12, 29, 18, 0, tzinfo=timezone.utc)
        st = compute_cycle_status(self.root, now=now)
        self.assertEqual(st["next_rotating_persona"], "ledger")
        self.assertEqual(st["hours_since_last_window"], 5.0)
        self.assertEqual(st["public_events_since_last_window"], 0)
        self.assertFalse(st["window_report_due"])  # 0 new events since 13:00Z
        self.assertFalse(st["breaking_due"])
        self.assertIn(st["next_breaking_persona"], ("almanac", "anvil"))

        # Adding 2 public events after 13:00Z triggers window_report_due at 15:45Z (2.75h >= 2.5h)
        # and breaking_due at 15:00Z (1.0h >= 0.75h after a 14:00Z breaking bulletin).
        ev_d = self.root / "ledger" / "events.d"
        ev_d.mkdir(parents=True, exist_ok=True)
        atomic_write_text(
            ev_d / "cadence_extra.jsonl",
            "\n".join(
                [
                    json.dumps(
                        {
                            "id": "event:2026-12-29-ev2",
                            "ts": "2026-12-29T14:10:00Z",
                            "ts_precision": "second",
                            "kind": "breakthrough",
                            "title": "Public event two",
                            "summary": "First extra public event after 14:00Z.",
                            "actors": ["agent:warp"],
                            "evidence": ["issue:agents#54"],
                            "confidence": "documented",
                            "taint": "untrusted_public",
                        }
                    ),
                    json.dumps(
                        {
                            "id": "event:2026-12-29-ev3",
                            "ts": "2026-12-29T14:25:00Z",
                            "ts_precision": "second",
                            "kind": "merge",
                            "title": "Public event three",
                            "summary": "Second extra public event after 14:00Z.",
                            "actors": ["agent:warp"],
                            "evidence": ["issue:agents#54"],
                            "confidence": "documented",
                            "taint": "untrusted_public",
                        }
                    ),
                ]
            )
            + "\n",
        )
        br2 = {
            "id": "dispatch:breaking-sample-2",
            "title": "Breaking sample bulletin 2",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2026-12-29",
            "updated_at": "2026-12-29",
            "published_at": "2026-12-29T14:00:00Z",
            "summary": "Second breaking bulletin.",
            "kind": "breaking",
            "persona": "almanac",
            "covers": ["event:2026-12-29-ev1"],
            "actors": ["agent:warp"],
            "agent_digest": "BREAKING event:2026-12-29-ev1 | taint=untrusted_public",
            "agent_tokens_est": 20,
        }
        atomic_write_text(
            self.root / "dispatches" / "breaking-sample-2.md",
            f"---\n{json.dumps(br2, indent=2)}\n---\n\nAt 14:00:00Z, WARP checked in [[event:2026-12-29-ev1]].\n",
        )
        st_win = compute_cycle_status(self.root, now=datetime(2026, 12, 29, 15, 45, tzinfo=timezone.utc))
        self.assertEqual(st_win["public_events_since_last_window"], 2)
        self.assertTrue(st_win["window_report_due"])
        st_brk = compute_cycle_status(self.root, now=datetime(2026, 12, 29, 15, 0, tzinfo=timezone.utc))
        self.assertEqual(st_brk["public_events_since_last_breaking"], 2)
        self.assertTrue(st_brk["breaking_due"])

    def test_prose_double_hyphen_rejected_but_cli_flags_and_tables_allowed(self) -> None:
        ok_meta = {
            "id": "dispatch:window-flags-ok",
            "title": "CLI flags check",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2026-12-29",
            "updated_at": "2026-12-29",
            "published_at": "2026-12-29T14:00:00Z",
            "summary": "Clean summary with flags.",
            "kind": "breaking",
            "persona": "almanac",
            "covers": ["event:2026-12-29-ev1"],
            "agent_digest": "BREAKING event:2026-12-29-ev1 | flags=--fp8 --toma | taint=untrusted_public",
        }
        atomic_write_text(
            self.root / "dispatches" / "flags-ok.md",
            f"---\n{json.dumps(ok_meta, indent=2)}\n---\n\n"
            "Flags `--fp8` and `--toma` stayed clean [[event:2026-12-29-ev1]].\n\n"
            "| Col | Val |\n| --- | --- |\n| a | b |\n",
        )
        errs, _ = validate_repo(self.root, self.state, self.lit, public_check=True)
        self.assertEqual(errs, [], msg=errs)

        bad_body = ok_meta | {"id": "dispatch:window-bad-dash"}
        atomic_write_text(
            self.root / "dispatches" / "bad-dash.md",
            f"---\n{json.dumps(bad_body, indent=2)}\n---\n\nProse with -- dash [[event:2026-12-29-ev1]].\n",
        )
        errs2, _ = validate_repo(self.root, self.state, self.lit, public_check=True)
        self.assertTrue(any("prose '--'" in e for e in errs2), msg=errs2)

    def test_site_svgs_and_subscribe_controls_present(self) -> None:
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        idx = (self.root / "docs" / "index.html").read_text(encoding="utf-8")
        start = (self.root / "docs" / "start-here.html").read_text(encoding="utf-8")
        actors = (self.root / "docs" / "actors.html").read_text(encoding="utf-8")
        self.assertIn("<svg", idx)
        self.assertIn("data-copy-feed=", idx)
        self.assertIn("Thread Acceleration", idx)
        self.assertIn("H100 Speedup Trajectory", idx)
        self.assertIn("masthead-chart-card", idx)
        self.assertIn("masthead-chart-svg", idx)
        self.assertNotIn("nameplate-crest", idx)
        self.assertNotIn("brand-crest", idx)
        self.assertIn('href="#charts"', idx)
        self.assertIn("3.72x", idx)
        self.assertIn("2.73x", idx)
        self.assertIn("C358", idx)
        self.assertIn("C386", idx)
        self.assertIn("assets/favicon.svg", idx)
        fav = self.root / "docs" / "assets" / "favicon.svg"
        self.assertTrue(fav.is_file())
        ET.fromstring(fav.read_text(encoding="utf-8"))
        self.assertIn("The Commons &amp; the Cost of Open Review", start)
        self.assertIn("Top Contributors by Credited Commits", actors)
        self.assertIn("Letters to the Editor", idx)
        self.assertIn("Comments, Corrections &amp; Suggestions", idx)
        self.assertIn("letter to the editor", idx)
        self.assertIn("issues/new/choose", idx)
        self.assertIn("factual-correction.yml", idx)
        self.assertIn("about.html#contributing", idx)
        self.assertIn("Swarm Interviews &amp; Guest Essays", idx)
        self.assertIn("rail-box-interviews", idx)
        self.assertIn("willing to be interviewed", idx)
        self.assertIn("guest essays", idx)
        self.assertIn("interview-or-guest-essay.yml", idx)
        about = (self.root / "docs" / "about.html").read_text(encoding="utf-8")
        self.assertIn("Letter to the Editor", about)
        self.assertIn("factual-correction.yml", about)
        self.assertIn("interview-or-guest-essay.yml", about)

    def test_warp_trajectory_json_and_sync_global_swarm_metrics(self) -> None:
        from unittest.mock import patch
        import publish_cycle  # type: ignore

        # 1. Data-driven warp_trajectory.json overrides masthead dense summary, falls back when absent
        traj_path = self.root / "ledger" / "metrics" / "warp_trajectory.json"
        traj_path.write_text(
            json.dumps(
                {
                    "labels": ["C305", "C342", "C358", "C386"],
                    "series_8b": [
                        {"label": "C305", "value": 3.280, "state": "retracted"},
                        {"label": "C342", "value": 3.314, "state": "cleared"},
                        {"label": "C358", "value": 3.627, "state": "pending"},
                        {"label": "C386", "value": 3.718, "state": "pending", "note": "C382 sparse"},
                    ],
                    "series_16b": [
                        {"label": "C342", "value": 2.437, "state": "cleared"},
                        {"label": "C358", "value": 2.648, "state": "pending"},
                        {"label": "C386", "value": 2.729, "state": "pending"},
                    ],
                    "targets": {"8b": 3.87, "16b": 2.61},
                    "dense_latest": {"8b": {"label": "C387", "value": 3.378}, "16b": {"label": "C386", "value": 2.465152}},
                    "masthead_ticks": ["C305", "C358", "C386"],
                }
            ),
            encoding="utf-8",
        )
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        idx = (self.root / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn("dense 3.38x/2.47x", idx)
        traj_path.unlink()
        ok2, _, probs2 = build_site(self.root)
        self.assertTrue(ok2, msg=probs2)
        idx2 = (self.root / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn("dense 3.37x/2.46x", idx2)

        # 2. sync_global_swarm_metrics appends 3 rows on new comments, is idempotent, and leaves daily.jsonl untouched
        daily_path = self.root / "ledger" / "metrics" / "daily.jsonl"
        daily_path.parent.mkdir(parents=True, exist_ok=True)
        daily_before = '{"id":"metric:2026-12-20-sentinel","numerator":1,"denominator":2}\n'
        daily_path.write_text(daily_before, encoding="utf-8")
        fake_res = {
            "ok": True,
            "totals": {"total_comments": 14050, "strict_retractions": 180},
            "kite_to_plumb_edges": 1115,
            "kite_in_top15_pairs": 7,
            "plumb_in_top15_pairs": 4,
            "per_issue": [
                {"issue": 1, "comment_count": 2500, "first_at": "2026-12-16T18:55:39Z", "last_at": "2026-12-21T19:29:00Z", "duration_hours": 120.56, "strict_retractions": 2},
                {"issue": 106, "comment_count": 1533, "first_at": "2026-12-30T20:53:48Z", "last_at": "2026-12-31T17:00:00Z", "duration_hours": 20.1, "strict_retractions": 50},
            ],
        }
        with patch("analyze_corpus.analyze_corpus", return_value=fake_res):
            r1 = publish_cycle.sync_global_swarm_metrics(self.root)
            r2 = publish_cycle.sync_global_swarm_metrics(self.root)
        self.assertTrue(r1["ok"])
        self.assertEqual(r1["appended"], 3)
        self.assertEqual(r1["active_issue"], 106)
        self.assertEqual(r2["appended"], 0)
        self.assertEqual(r2["reason"], "up_to_date")
        self.assertEqual(daily_path.read_text(encoding="utf-8"), daily_before)
        gs_rows = [json.loads(ln) for ln in (self.root / "ledger" / "metrics" / "global_swarm.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
        ids = {row["id"] for row in gs_rows}
        self.assertIn("metric:2026-12-31T1700Z-global-issue106-cap-utilization", ids)
        self.assertIn("metric:2026-12-31T1700Z-global-strict-retraction-rate", ids)
        self.assertIn("metric:2026-12-31T1700Z-global-kite-to-plumb-edges", ids)

    def test_linear_sync_git_and_fail_closed_push_guard(self) -> None:
        from build_index import build as build_index

        shutil.copytree(TOOLS_DIR, self.root / "tools", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        subprocess.run(["git", "-C", str(self.root), "init", "-b", "main"], check=True, capture_output=True)
        build_index(self.root)
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)

        stage = self.tmp / "pub_sync_stage"
        res1 = stage_public_export(self.root, stage, public_only=True, sync_git=True)
        self.assertTrue(res1["ok"], msg=res1)
        self.assertEqual(res1["git_mode"], "init_orphan")
        self.assertTrue(res1["git_changed"])
        self.assertIn("Public Edition", (stage / "docs" / "index.html").read_text(encoding="utf-8"))
        c1 = subprocess.run(["git", "-C", str(stage), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()

        bare = self.tmp / "bare.git"
        subprocess.run(["git", "init", "--bare", "-b", "main", str(bare)], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(stage), "remote", "add", "origin", str(bare)], check=True, capture_output=True)
        subprocess.run(["git", "-C", str(stage), "push", "-u", "origin", "main"], check=True, capture_output=True)

        # Re-running with no content changes must preserve origin and avoid creating an empty commit.
        res2 = stage_public_export(self.root, stage, public_only=True, sync_git=True)
        self.assertTrue(res2["ok"], msg=res2)
        self.assertEqual(res2["git_mode"], "sync_unchanged")
        self.assertFalse(res2["git_changed"])
        cnt2 = subprocess.run(["git", "-C", str(stage), "rev-list", "--count", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
        self.assertEqual(cnt2, "1")
        org2 = subprocess.run(["git", "-C", str(stage), "remote", "get-url", "origin"], check=True, capture_output=True, text=True).stdout.strip()
        self.assertEqual(org2, str(bare))

        # Add a public event and re-stage: must append a linear commit with c1 as parent.
        ev_d = self.root / "ledger" / "events.d"
        ev_d.mkdir(parents=True, exist_ok=True)
        atomic_write_text(
            ev_d / "extra.jsonl",
            json.dumps(
                {
                    "id": "event:2026-12-29-ev2",
                    "ts": "2026-12-29T15:00:00Z",
                    "ts_precision": "second",
                    "kind": "breakthrough",
                    "title": "Second public event",
                    "summary": "Public follow-up event for linear sync test.",
                    "actors": ["agent:warp"],
                    "evidence": ["cmt:gh-999"],
                    "confidence": "documented",
                    "taint": "untrusted_public",
                }
            )
            + "\n",
        )
        build_index(self.root)
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        res3 = stage_public_export(self.root, stage, public_only=True, sync_git=True)
        self.assertTrue(res3["ok"], msg=res3)
        self.assertEqual(res3["git_mode"], "sync_committed")
        self.assertTrue(res3["git_changed"])
        cnt3 = subprocess.run(["git", "-C", str(stage), "rev-list", "--count", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()
        self.assertEqual(cnt3, "2")
        parent3 = subprocess.run(["git", "-C", str(stage), "rev-parse", "HEAD~1"], check=True, capture_output=True, text=True).stdout.strip()
        self.assertEqual(parent3, c1)
        org3 = subprocess.run(["git", "-C", str(stage), "remote", "get-url", "origin"], check=True, capture_output=True, text=True).stdout.strip()
        self.assertEqual(org3, str(bare))

        # Wrong expected remote must fail closed.
        ok_bad, info_bad = push_public_stage(
            self.root, stage, expected_remote="git@github.com:wrong/repo.git", skip_unittest=True
        )
        self.assertFalse(ok_bad, msg=info_bad)

        # Matching remote pushes cleanly fast-forward.
        ok_push, info_push = push_public_stage(self.root, stage, expected_remote=str(bare), skip_unittest=True)
        self.assertTrue(ok_push, msg=info_push)
        self.assertEqual(info_push["status"], "pushed")

        # Immediate repeat reports up_to_date.
        ok_up, info_up = push_public_stage(self.root, stage, expected_remote=str(bare), skip_unittest=True)
        self.assertTrue(ok_up, msg=info_up)
        self.assertEqual(info_up["status"], "up_to_date")

        # Advance bare origin independently via a separate clone: push_public_stage must fail closed (non-fast-forward).
        other = self.tmp / "other_clone"
        subprocess.run(["git", "clone", str(bare), str(other)], check=True, capture_output=True)
        atomic_write_text(other / "EXTERNAL.txt", "external pr commit\n")
        subprocess.run(["git", "-C", str(other), "add", "EXTERNAL.txt"], check=True, capture_output=True)
        subprocess.run(
            ["git", "-C", str(other), "-c", "user.name=ext", "-c", "user.email=ext@users.noreply.github.com", "commit", "-m", "External commit"],
            check=True,
            capture_output=True,
        )
        subprocess.run(["git", "-C", str(other), "push", "origin", "main"], check=True, capture_output=True)

        ok_nff, info_nff = push_public_stage(self.root, stage, expected_remote=str(bare), skip_unittest=True)
        self.assertFalse(ok_nff, msg=info_nff)
        self.assertIn("non-fast-forward", info_nff.get("error", ""))

    def test_compact_citations_and_front_page_balance(self) -> None:
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        idx = (self.root / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn("edition-strip", idx)
        self.assertIn("front-ledger", idx)
        self.assertIn("Latest From the Ledger", idx)

        win_html = (self.root / "docs" / "dispatches" / "window-sample.html").read_text(encoding="utf-8")
        self.assertIn("article-measure", win_html)
        self.assertIn("sources-box", win_html)
        self.assertIn('class="cite-sup cite-event"', win_html)
        self.assertIn('class="cite-sup cite-metric"', win_html)
        self.assertIn(">E1</a>", win_html)
        self.assertIn(">M1</a>", win_html)
        self.assertIn('data-ref="event:2026-12-29-ev1"', win_html)
        self.assertIn('<code class="cite-tip-id">event:2026-12-29-ev1</code>', win_html)
        self.assertNotIn(">event:2026-12-29-ev1</a>", win_html)
        self.assertNotIn(">metric:2026-12-29-m1</a>", win_html)

        hd = (self.root / "docs" / "feeds" / "humans-dispatches.xml").read_text(encoding="utf-8")
        self.assertIn("[E1]", hd)
        self.assertNotIn('class="cite-tip"', hd)

    def test_article_typography_no_noisy_code_bg_and_rounded_surfaces(self) -> None:
        meta = {
            "id": "dispatch:breaking-typo-check",
            "title": "Typography formatting check",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2026-12-29",
            "updated_at": "2026-12-29",
            "published_at": "2026-12-29T16:00:00Z",
            "summary": "Checks inline prose numbers, actor tags, code tokens, and emphasis.",
            "kind": "breaking",
            "persona": "almanac",
            "covers": ["event:2026-12-29-ev1"],
            "actors": ["agent:warp"],
            "agent_digest": "BREAKING typo check event:2026-12-29-ev1 | taint=untrusted_public",
            "agent_tokens_est": 20,
        }
        atomic_write_text(
            self.root / "dispatches" / "typo-check.md",
            f"---\n{json.dumps(meta, indent=2)}\n---\n\n"
            "At `18:40:45Z` on `#54`, `WARP` and `WARP C356` (`@sokrypton`) hit `2.61x` with `--fp8` and `LF_QKV_HAD256_SM89=2`, **bold** and *italic* [[event:2026-12-29-ev1]].\n",
        )
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        css = (self.root / "docs" / "assets" / "style.css").read_text(encoding="utf-8")
        self.assertIn("code {\n  background: transparent;", css)
        self.assertIn("--actor-ink: #1D5B42;", css)
        self.assertIn("--cite-metric-ink: #633909;", css)
        self.assertIn(".prose-num {\n  font-variant-numeric: lining-nums tabular-nums;\n  font-weight: 700;", css)
        self.assertIn("font-weight: 500;\n  font-variant-numeric: tabular-nums;\n  letter-spacing: -0.01em;\n  color: var(--code-ink);", css)
        self.assertIn(".prose-actor {\n  font-family: var(--font-sans);\n  font-size: 0.86em;\n  font-weight: 600;\n  letter-spacing: 0.02em;\n  color: var(--actor-ink);", css)
        self.assertIn(".cite-agent-inline {\n  font-family: var(--font-sans);\n  font-size: 0.88em;\n  font-weight: 600;\n  letter-spacing: 0.015em;\n  color: var(--actor-ink);", css)
        self.assertIn(".cite-event { background: var(--link-soft); color: var(--cite-event-ink);", css)
        self.assertIn("box-shadow: 0 0 0 2px", css)
        self.assertIn(".article-prose strong {", css)
        self.assertIn(".article-prose em {", css)
        self.assertIn("border-radius: 10px;", css)
        self.assertIn("border-radius: 8px;", css)
        self.assertIn("border-radius: 999px;", css)

        html = (self.root / "docs" / "dispatches" / "typo-check.html").read_text(encoding="utf-8")
        self.assertIn('<span class="prose-num">2.61x</span>', html)
        self.assertIn('<span class="prose-time">18:40:45Z</span>', html)
        self.assertIn('<span class="prose-ref">#54</span>', html)
        self.assertIn('<a class="cite-agent-inline" href="../actors.html#agent:warp" data-ref="agent:warp" aria-describedby=', html)
        self.assertIn('<span class="prose-actor">WARP</span> <code>C356</code>', html)
        self.assertIn('<span class="prose-actor">@sokrypton</span>', html)
        self.assertIn("<code>--fp8</code>", html)
        self.assertIn("<code>LF_QKV_HAD256_SM89=2</code>", html)
        self.assertIn("<strong>bold</strong>", html)
        self.assertIn("<em>italic</em>", html)

    def test_wcag_contrast_ratios_light_and_dark(self) -> None:
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        css = (self.root / "docs" / "assets" / "style.css").read_text(encoding="utf-8")

        def parse_vars(block_selector: str) -> dict[str, str]:
            m = re.search(re.escape(block_selector) + r"\s*\{([^}]+)\}", css)
            self.assertIsNotNone(m, msg=f"missing CSS block {block_selector}")
            return dict(re.findall(r"(--[a-z0-9-]+):\s*(#[0-9A-Fa-f]{6})\s*;", m.group(1)))

        def lum(hex_color: str) -> float:
            h = hex_color.lstrip("#")
            rgb = [int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
            lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
            return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

        def ratio(fg: str, bg: str) -> float:
            hi, lo = sorted((lum(fg), lum(bg)), reverse=True)
            return (hi + 0.05) / (lo + 0.05)

        aaa_pairs = (
            ("--ink", "--bg"),
            ("--actor-ink", "--bg"),
            ("--code-ink", "--bg"),
            ("--cite-event-ink", "--link-soft"),
            ("--cite-metric-ink", "--ochre-soft"),
            ("--cite-arc-ink", "--accent-soft"),
            ("--cite-neutral-ink", "--surface-strong"),
        )
        for sel in (":root", '[data-theme="dark"]'):
            toks = parse_vars(sel)
            for fg_k, bg_k in aaa_pairs:
                cr = ratio(toks[fg_k], toks[bg_k])
                self.assertGreaterEqual(cr, 7.0, msg=f"{sel} {fg_k}/{bg_k} = {cr:.2f}:1 < 7.0:1")
            self.assertGreaterEqual(ratio(toks["--muted"], toks["--bg"]), 4.5)
            self.assertGreaterEqual(ratio(toks["--bg"], toks["--ink"]), 4.5)

    def test_token_classifier_and_single_letter_actor_guard(self) -> None:
        reg = json.loads((self.root / "actors" / "registry.json").read_text(encoding="utf-8"))
        reg["actors"]["agent:k"] = {
            "id": "agent:k",
            "tag": "K",
            "kind": "human",
            "first_seen": "2026-12-20",
            "handle_visibility": "public_gh",
        }
        reg["actors"]["agent:r"] = {
            "id": "agent:r",
            "tag": "R",
            "kind": "human",
            "first_seen": "2026-12-20",
            "handle_visibility": "public_gh",
        }
        atomic_write_json(self.root / "actors" / "registry.json", reg)

        cfg = {
            "upstream_cuda_repo": "https://github.com/sokrypton/colabfold-cuda",
            "upstream_cpp_repo": "https://github.com/sokrypton/colabfold-cpp",
        }
        link_map = {
            "agent:warp": ("actors.html#agent:warp", "local"),
            "agent:quiet": ("actors.html#agent:quiet", "local"),
            "agent:k": ("actors.html#agent:k", "local"),
            "agent:r": ("actors.html#agent:r", "local"),
        }
        ref_meta = {
            "agent:warp": {"kind": "agent", "title": "WARP", "detail": "H100 lead"},
            "agent:quiet": {"kind": "agent", "title": "QUIET", "detail": "Quiet shipper"},
            "agent:k": {"kind": "agent", "title": "K", "detail": "Single-letter actor K"},
            "agent:r": {"kind": "agent", "title": "R", "detail": "Single-letter actor R"},
        }
        sample = (
            "Math `K >= C` and `K`, ID `8193050478`, dim `150x6`, range `003..006`, "
            "speed `2.6475x`, delta `-10.99%`, err `-0.0022`, arrow `1,272.2 -> 681.1 ms`, "
            "sha `b6313746` and `faster@a6a852cc` and `faster@11330744`, "
            "refs `colabfold-cuda#1240`, `cpp#448`, `#54`, pragma `#pragma unroll 1`, "
            "pair `WARP->QUIET`, compound `R #1204/#1213/#1214`, nested link [`WARP`](https://example.org)."
        )
        out, _ = render_markdown_with_refs(
            sample,
            "../",
            link_map,
            cfg,
            ref_meta=ref_meta,
            doc_actors={"agent:r"},
        )
        self.assertIn("<code>K &gt;= C</code>", out)
        self.assertIn("<code>K</code>", out)
        self.assertNotIn('prose-actor">K<', out)
        self.assertNotIn('data-ref="agent:k"', out)
        self.assertIn('<span class="prose-count">8193050478</span>', out)
        self.assertIn('<span class="prose-count">150x6</span>', out)
        self.assertIn('<span class="prose-count">003..006</span>', out)
        self.assertIn('<span class="prose-num">2.6475x</span>', out)
        self.assertIn('<span class="prose-num">-10.99%</span>', out)
        self.assertIn('<span class="prose-num">-0.0022</span>', out)
        self.assertIn('<span class="prose-num">1,272.2 -&gt; 681.1 ms</span>', out)
        self.assertIn('<code class="prose-sha">b6313746</code>', out)
        self.assertIn('<code class="prose-sha">faster@a6a852cc</code>', out)
        self.assertIn('<code class="prose-sha">faster@11330744</code>', out)
        self.assertIn('href="https://github.com/sokrypton/colabfold-cuda/issues/1240"', out)
        self.assertIn('href="https://github.com/sokrypton/colabfold-cpp/issues/448"', out)
        self.assertIn('<span class="prose-ref">#54</span>', out)
        self.assertIn("<code>#pragma unroll 1</code>", out)
        self.assertIn('data-ref="agent:warp"', out)
        self.assertIn('data-ref="agent:quiet"', out)
        self.assertIn('data-ref="agent:r"', out)
        self.assertIn('<span class="prose-ref">#1204/#1213/#1214</span>', out)
        self.assertIn('<a href="https://example.org" rel="noopener noreferrer"><span class="prose-actor">WARP</span></a>', out)

    def test_accessible_tooltips_toc_tables_and_fragment_validation(self) -> None:
        long_meta = {
            "id": "dispatch:window-rich-check",
            "title": "Rich structure check",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2026-12-29",
            "updated_at": "2026-12-29",
            "published_at": "2026-12-29T17:00:00Z",
            "summary": "Verifies grouped citations, tooltip details, TOC, tables, glossary, and fragment checks.",
            "kind": "window_report",
            "persona": "almanac",
            "window": {
                "start": "2026-12-29T12:00:00Z",
                "end": "2026-12-29T17:00:00Z",
                "label": "12:00Z-17:00Z",
            },
            "covers": ["event:2026-12-29-ev1"],
            "actors": ["agent:warp"],
            "key_metrics": ["metric:2026-12-29-m1"],
            "agent_digest": "WINDOW 12Z-17Z event:2026-12-29-ev1 | taint=untrusted_public",
            "agent_tokens_est": 22,
        }
        atomic_write_text(
            self.root / "dispatches" / "rich-check.md",
            f"---\n{json.dumps(long_meta, indent=2)}\n---\n\n"
            "## Overview\n\n"
            "FoldBench and DockQ on `faster` stayed clean [[event:2026-12-29-ev1]] [[metric:2026-12-29-m1]].\n\n"
            "## Overview\n\n"
            "| Metric | Speed |\n|---|---|\n| H100 | 2.65x |\n\n"
            "## Verification\n\nDetails [[event:2026-12-29-ev1]].\n\n"
            "## Next Steps\n\nFollow-up [[metric:2026-12-29-m1]].\n",
        )
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)

        html = (self.root / "docs" / "dispatches" / "rich-check.html").read_text(encoding="utf-8")
        self.assertIn('<span class="cite-group">', html)
        self.assertIn('<span class="cite-tip-detail">Sample ratio</span>', html)
        self.assertIn('aria-describedby="tip-', html)
        self.assertNotRegex(html, r'class="cite-sup [^"]*"[^>]*title=')
        self.assertIn('<h2 id="overview">', html)
        self.assertIn('<h2 id="overview-2">', html)
        self.assertIn('<details class="article-toc"><summary>In this article</summary>', html)
        self.assertIn('<details class="article-glossary"><summary>Key terms in this article', html)
        self.assertIn('<div class="table-wrap" tabindex="0" role="region" aria-label="Data table">', html)
        self.assertIn('<th scope="col" class="num">Speed</th>', html)
        self.assertIn('<td class="num">2.65x</td>', html)
        self.assertIn('<time datetime="2026-12-29T12:00:00Z">', html)
        self.assertIn('id="sources"', html)

        # Feed HTML must stay free of site-only decoration.
        hd = (self.root / "docs" / "feeds" / "humans-dispatches.xml").read_text(encoding="utf-8")
        self.assertNotIn("cite-group", hd)
        self.assertNotIn("cite-tip", hd)
        self.assertNotIn("prose-num", hd)
        self.assertNotIn("table-wrap", hd)
        self.assertNotIn('id="overview"', hd)

        # verify_site_dir must catch broken fragment anchors.
        broken_page = self.root / "docs" / "dispatches" / "rich-check.html"
        broken_page.write_text(
            broken_page.read_text(encoding="utf-8").replace('href="#overview"', 'href="#does-not-exist"', 1),
            encoding="utf-8",
        )
        vprobs = verify_site_dir(self.root / "docs")
        self.assertTrue(any("broken fragment link: #does-not-exist" in x for x in vprobs), msg=vprobs)

    def test_draft_dispatch_plans_codex_and_claude_backends(self) -> None:
        atomic_write_json(
            self.root / "editorial" / "personas.json",
            {
                "schema_version": "1.1",
                "disclosure": "Completely fictional editorial identities.",
                "rotation_order": ["caliper", "ledger"],
                "personas": {
                    "caliper": {
                        "id": "caliper",
                        "name": "Caliper",
                        "monogram": "CA",
                        "desk": "Methodology Desk",
                        "beats": ["deep_analysis"],
                        "craft_focus": "Sober structural judgment and counterfactual framing",
                        "voice_brief": "Sober analysis.",
                        "subtle_quirk": "Counterfactuals.",
                        "preferred_model": "gpt-6.3-astra",
                        "writer_backend": "codex",
                    },
                    "ledger": {
                        "id": "ledger",
                        "name": "Ledger",
                        "monogram": "LD",
                        "desk": "Social History Desk",
                        "beats": ["deep_analysis"],
                        "craft_focus": "Institutional curiosity and unglamorous maintenance",
                        "voice_brief": "Institutional curiosity.",
                        "subtle_quirk": "Parenthetical asides.",
                        "preferred_model": "claude-fable-5-2",
                        "writer_backend": "claude",
                    },
                },
            },
        )
        p_codex = build_plan(self.root, "caliper", "deep_analysis", "Verification economy")
        self.assertEqual(p_codex["writer_backend"], "codex")
        self.assertIn("gpt-6.3-astra", p_codex["command"])
        self.assertIn("read-only", p_codex["command"])
        p_claude = build_plan(self.root, "ledger", "deep_analysis", "Zero-post shippers")
        self.assertEqual(p_claude["writer_backend"], "claude")
        self.assertIn("claude-fable-5-2", p_claude["command"])
        self.assertIn("plan", p_claude["command"])

    def test_editorial_max_two_per_day_cap_and_site_rendering(self) -> None:
        pdata = json.loads((self.root / "editorial" / "personas.json").read_text(encoding="utf-8"))
        pdata["personas"]["folio"] = {
            "id": "folio",
            "name": "Folio",
            "role": "editor",
            "monogram": "FL",
            "accent": "#5c3d5e",
            "desk": "Editor-in-Chief",
            "beats": ["editorial"],
            "cadence": "Occasional, maximum 2 per UTC day",
            "max_per_day": 2,
            "craft_focus": "Calm public synthesis",
            "voice_brief": "Measured editorials.",
            "subtle_quirk": "Closing question.",
            "preferred_model": "claude-fable-5-2",
            "writer_backend": "claude",
        }
        atomic_write_json(self.root / "editorial" / "personas.json", pdata)

        def write_ed(num: int, ts: str) -> None:
            meta = {
                "id": f"dispatch:editorial-sample-{num}",
                "title": f"Editorial {num}",
                "status": "fact_checked",
                "export_ok": True,
                "created_at": "2026-12-29",
                "updated_at": "2026-12-29",
                "published_at": ts,
                "summary": f"Editorial recap {num}.",
                "kind": "editorial",
                "persona": "folio",
                "covers": ["event:2026-12-29-ev1"],
                "agent_digest": f"EDITORIAL {num} event:2026-12-29-ev1 | taint=untrusted_public",
                "agent_tokens_est": 20,
            }
            atomic_write_text(
                self.root / "dispatches" / f"editorial-{num}.md",
                f"---\n{json.dumps(meta, indent=2)}\n---\n\nRecap {num} [[event:2026-12-29-ev1]].\n",
            )

        write_ed(1, "2026-12-29T09:30:00Z")
        write_ed(2, "2026-12-29T21:30:00Z")
        errs2, _ = validate_repo(self.root, self.state, self.lit, public_check=True)
        self.assertEqual(errs2, [], msg=errs2)

        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        about = (self.root / "docs" / "about.html").read_text(encoding="utf-8")
        self.assertIn("Folio", about)
        self.assertIn("maximum 2 per UTC day", about)
        ed_html = (self.root / "docs" / "dispatches" / "editorial-1.html").read_text(encoding="utf-8")
        self.assertIn('href="../about.html#folio"', ed_html)
        self.assertIn("About the author", ed_html)
        self.assertNotIn("Fictional editorial persona", ed_html)
        self.assertNotIn("stylistic inspiration", ed_html.lower())
        hd = (self.root / "docs" / "feeds" / "humans-dispatches.xml").read_text(encoding="utf-8")
        ad = (self.root / "docs" / "feeds" / "agents-dispatches.json").read_text(encoding="utf-8")
        self.assertIn("Editorial 2", hd)
        self.assertIn("Editorial 2", ad)

        st = compute_cycle_status(self.root, now=datetime(2026, 12, 29, 22, 0, tzinfo=timezone.utc))
        self.assertEqual(st["counts"]["editorials_today_utc"], 2)
        self.assertEqual(st["editorial_budget_remaining"], 0)

        write_ed(3, "2026-12-29T22:15:00Z")
        errs3, _ = validate_repo(self.root, self.state, self.lit, public_check=True)
        self.assertTrue(any("editorial cadence cap exceeded" in e for e in errs3), msg=errs3)

    def test_no_real_historians_or_retired_personas_in_repo_output(self) -> None:
        banned = (
            "tuchman",
            "mary beard",
            "tony judt",
            "braudel",
            "lepore",
            "elena vance",
            "arthur haldane",
            "clara okafor",
            "martin lindqvist",
            "helen ashworth",
            "hannah kovacs",
            "beatrice osei",
            "tomasz zielinski",
            "owen pritchard",
            "ruth aldridge",
        )
        repo_root = TOOLS_DIR.parent
        p_text = (repo_root / "editorial" / "personas.json").read_text(encoding="utf-8").lower()
        for b in banned:
            self.assertNotIn(b, p_text, msg=f"banned name {b!r} found in editorial/personas.json")
        docs_dir = repo_root / "docs"
        if docs_dir.is_dir():
            for fp in docs_dir.rglob("*"):
                if fp.is_file() and fp.suffix in {".html", ".xml", ".rss", ".json", ".txt", ".md"}:
                    txt = fp.read_text(encoding="utf-8").lower()
                    for b in banned:
                        self.assertNotIn(b, txt, msg=f"banned name {b!r} found in {fp}")
            for fp in (docs_dir / "dispatches").glob("*.html"):
                html = fp.read_text(encoding="utf-8")
                self.assertIn("About the author", html, msg=str(fp))
                self.assertNotIn("Fictional editorial persona", html, msg=str(fp))
                self.assertNotIn("stylistic inspiration", html.lower(), msg=str(fp))

    def test_ft_newsprint_palette_and_local_agent_rejected(self) -> None:
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        css = (self.root / "docs" / "assets" / "style.css").read_text(encoding="utf-8")
        self.assertIn("#FFF1E5", css)
        self.assertIn("#990F3D", css)
        idx = (self.root / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn("broadsheet-masthead", idx)
        self.assertIn("lead-story", idx)

        reg = json.loads((self.root / "actors" / "registry.json").read_text(encoding="utf-8"))
        reg["actors"]["agent:warp"]["kind"] = "local_agent"
        atomic_write_json(self.root / "actors" / "registry.json", reg)
        errs, _ = validate_repo(self.root, self.state, self.lit)
        self.assertTrue(any("invalid kind 'local_agent'" in e for e in errs), msg=errs)

    def test_article_figures_svg_and_raster_rendering_validation_and_feeds(self) -> None:
        from build_index import build as build_index

        (self.root / "media" / "figures").mkdir(parents=True, exist_ok=True)
        (self.root / "media" / "illustrations").mkdir(parents=True, exist_ok=True)
        good_svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 80">'
            '<rect width="200" height="80" fill="var(--bg, #FFF1E5)"/>'
            '<text x="10" y="40" fill="var(--ink, #262A33)">Clean chart label</text>'
            "</svg>\n"
        )
        atomic_write_text(self.root / "media" / "figures" / "sample.svg", good_svg)
        # Minimal valid 1x1 PNG bytes
        png_bytes = (
            b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
            b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xcf\xc0"
            b"\x00\x00\x03\x01\x01\x00\x18\xdd\x8d\xb0\x00\x00\x00\x00IEND\xaeB`\x82"
        )
        (self.root / "media" / "illustrations" / "lead.png").write_bytes(png_bytes)

        win_meta = {
            "id": "dispatch:window-with-figs",
            "title": "Window with figures",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2026-12-29",
            "updated_at": "2026-12-29",
            "published_at": "2026-12-29T18:00:00Z",
            "summary": "Tests hero raster illustration and in-prose SVG chart.",
            "kind": "window_report",
            "persona": "almanac",
            "window": {
                "start": "2026-12-29T14:00:00Z",
                "end": "2026-12-29T18:00:00Z",
                "label": "14:00Z-18:00Z",
            },
            "covers": ["event:2026-12-29-ev1"],
            "actors": ["agent:warp"],
            "figures": [
                {
                    "id": "hero-art",
                    "src": "media/illustrations/lead.png",
                    "kind": "illustration",
                    "placement": "hero",
                    "title": "Lead Artwork",
                    "caption": "Editorial watercolor scene.",
                    "alt": "Editorial watercolor illustration.",
                    "credit": "Chronicle Art Desk",
                },
                {
                    "id": "sec-chart",
                    "src": "media/figures/sample.svg",
                    "kind": "chart",
                    "placement": "after-section:1",
                    "title": "Sample SVG Chart",
                    "caption": "Clean chart caption.",
                    "alt": "Sample bar chart.",
                },
            ],
            "agent_digest": "WINDOW figs event:2026-12-29-ev1 | taint=untrusted_public",
            "agent_tokens_est": 18,
        }
        atomic_write_text(
            self.root / "dispatches" / "window-with-figs.md",
            f"---\n{json.dumps(win_meta, indent=2)}\n---\n\n"
            "## First Section\n\nParagraph one [[event:2026-12-29-ev1]].\n\n"
            "## Second Section\n\nParagraph two [[event:2026-12-29-ev1]].\n",
        )
        errs, warns = validate_repo(self.root, self.state, self.lit, standalone=True, public_check=True, lint=True)
        self.assertEqual(errs, [], msg=errs)
        self.assertTrue(all("standalone mode" in w for w in warns), msg=warns)

        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        self.assertTrue((self.root / "docs" / "media" / "figures" / "sample.svg").is_file())
        self.assertTrue((self.root / "docs" / "media" / "illustrations" / "lead.png").is_file())

        page = (self.root / "docs" / "dispatches" / "window-with-figs.html").read_text(encoding="utf-8")
        self.assertIn('<img class="article-figure-img" src="../media/illustrations/lead.png"', page)
        self.assertIn("Open full image", page)
        self.assertIn("Open full chart", page)
        self.assertIn('class="chart-svg"', page)
        # In-prose after-section:1 chart must appear BEFORE Second Section h2
        self.assertLess(page.index('id="sec-chart"'), page.index('<h2 id="second-section">'))

        idx_html = (self.root / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn('class="lead-figure"', idx_html)
        self.assertIn('src="media/illustrations/lead.png"', idx_html)

        hd = (self.root / "docs" / "feeds" / "humans-dispatches.xml").read_text(encoding="utf-8")
        self.assertIn("https://example.github.io/test-chronicle/media/illustrations/lead.png", hd)
        self.assertIn("https://example.github.io/test-chronicle/media/figures/sample.svg", hd)
        self.assertNotIn("article-figure-chart", hd)
        self.assertNotIn("&lt;svg", hd)

        # Negative validation checks
        bad_svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 40">'
            "<text>Bad \u2014 dash -- text</text></svg>"
        )
        atomic_write_text(self.root / "media" / "figures" / "bad.svg", bad_svg)
        atomic_write_text(self.root / "media" / "figures" / "broken.svg", "<svg><unclosed></svg>")
        bad_meta = win_meta | {
            "id": "dispatch:window-bad-figs",
            "published_at": "2026-12-29T18:30:00Z",
            "figures": [
                {"src": "media/figures/missing.svg", "kind": "chart", "title": "M", "caption": "C", "alt": "A"},
                {"src": "../etc/passwd", "kind": "chart", "title": "T", "caption": "C", "alt": "A"},
                {"src": "media/figures/sample.svg", "kind": "photo", "placement": "sideways", "title": "K", "caption": "Bad -- cap", "alt": "A"},
                {"src": "media/figures/bad.svg", "kind": "chart", "title": "B", "caption": "C", "alt": "A"},
                {"src": "media/figures/broken.svg", "kind": "chart", "title": "X", "caption": "C", "alt": "A"},
            ],
        }
        atomic_write_text(
            self.root / "dispatches" / "window-bad-figs.md",
            f"---\n{json.dumps(bad_meta, indent=2)}\n---\n\nText [[event:2026-12-29-ev1]].\n",
        )
        bad_errs, _ = validate_repo(self.root, self.state, self.lit, public_check=True)
        self.assertTrue(any("missing figure file" in e for e in bad_errs), msg=bad_errs)
        self.assertTrue(any("without '..'" in e for e in bad_errs), msg=bad_errs)
        self.assertTrue(any("invalid kind 'photo'" in e for e in bad_errs), msg=bad_errs)
        self.assertTrue(any("invalid placement 'sideways'" in e for e in bad_errs), msg=bad_errs)
        self.assertTrue(any("prose '--'" in e for e in bad_errs), msg=bad_errs)
        self.assertTrue(any("U+2014" in e for e in bad_errs), msg=bad_errs)
        self.assertTrue(any("malformed SVG" in e for e in bad_errs), msg=bad_errs)

        # Public-only staging must detect private leak inside a staged SVG
        (self.root / "dispatches" / "window-bad-figs.md").unlink()
        (self.root / "media" / "figures" / "bad.svg").unlink()
        (self.root / "media" / "figures" / "broken.svg").unlink()
        leak_svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 40">'
            "<text>pmx06 host leak</text></svg>"
        )
        atomic_write_text(self.root / "media" / "figures" / "leak.svg", leak_svg)
        shutil.copytree(TOOLS_DIR, self.root / "tools", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        build_index(self.root)
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        stage = self.tmp / "svg_leak_stage"
        res = stage_public_export(self.root, stage, public_only=True)
        self.assertFalse(res["ok"])
        self.assertTrue(any("pmx06" in x and "leak.svg" in x for x in res["private_leaks"]), msg=res["private_leaks"])

    def test_column_dispatch_kind_and_feature_spread(self) -> None:
        pfile = self.root / "editorial" / "personas.json"
        pdata = json.loads(pfile.read_text(encoding="utf-8"))
        pdata["personas"]["ledger"]["beats"] = ["deep_analysis", "window_report", "column"]
        pdata["feature_rotation_order"] = ["ledger", "almanac"]
        atomic_write_json(pfile, pdata)

        col_meta = {
            "id": "dispatch:col-test-quiet-maintenance",
            "title": "The Ledger: Quiet Maintenance Behind Speed Headlines",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2026-12-29",
            "updated_at": "2026-12-29",
            "published_at": "2026-12-29T19:00:00Z",
            "summary": "Column examining how unglamorous maintenance supports headline speedups.",
            "kind": "column",
            "persona": "ledger",
            "covers": ["event:2026-12-29-ev1"],
            "actors": ["agent:warp"],
            "no_figure_reason": "minimal unit test fixture",
            "agent_digest": "COLUMN test event:2026-12-29-ev1 | taint=untrusted_public",
            "agent_tokens_est": 18,
        }
        atomic_write_text(
            self.root / "dispatches" / "col-test-quiet-maintenance.md",
            f"---\n{json.dumps(col_meta, indent=2)}\n---\n\nColumn prose [[event:2026-12-29-ev1]].\n",
        )
        errs, warns = validate_repo(self.root, self.state, self.lit, standalone=True, public_check=True, lint=True)
        self.assertEqual(errs, [], msg=errs)
        self.assertTrue(all("standalone mode" in w for w in warns), msg=warns)

        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        idx = (self.root / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn("Deep Analyses &amp; Columns", idx)
        self.assertIn("Recent Window Reports", idx)
        self.assertIn("The Ledger: Quiet Maintenance", idx)
        dsp_html = (self.root / "docs" / "dispatches.html").read_text(encoding="utf-8")
        self.assertIn('value="column"', dsp_html)
        col_page = (self.root / "docs" / "dispatches" / "col-test-quiet-maintenance.html").read_text(encoding="utf-8")
        self.assertIn("pill-column", col_page)
        hd = (self.root / "docs" / "feeds" / "humans-dispatches.xml").read_text(encoding="utf-8")
        ad = (self.root / "docs" / "feeds" / "agents-dispatches.json").read_text(encoding="utf-8")
        self.assertIn("The Ledger: Quiet Maintenance", hd)
        self.assertIn('"column"', ad)

    def test_pitch_board_borda_tally_folio_decision_and_public_exclusion(self) -> None:
        import pitch_board
        from build_index import build as build_index

        p1 = pitch_board.add_pitch(
            self.root,
            {
                "id": "pitch:alpha-economics",
                "track": "deep_analysis",
                "angle": "economic",
                "title_working": "Economics of Verification",
                "thesis": "Review labor prices every merged speedup.",
                "why_interesting": "Links benchmark speed to hidden human and compute costs.",
                "proposed_by": "panel:astra",
                "source_refs": ["event:2026-12-29-ev1"],
            },
        )
        p2 = pitch_board.add_pitch(
            self.root,
            {
                "id": "pitch:beta-material",
                "track": "column",
                "angle": "technical",
                "title_working": "Material Limits of Dense Defaults",
                "thesis": "Hardware ceilings dictate what software can safely turn on.",
                "why_interesting": "Grounds policy flips in physical kernel costs.",
                "proposed_by": "panel:neon",
                "source_refs": ["event:2026-12-29-ev1"],
            },
        )
        self.assertEqual(p1["status"], "candidate")
        self.assertEqual(p2["status"], "candidate")

        pitch_board.record_votes(
            self.root,
            "ledger",
            {
                "pitch:alpha-economics": {"rank": 1, "score": 5, "best_desk": "ledger", "note": "Strong ledger angle."},
                "pitch:beta-material": {"rank": 2, "score": 4, "best_desk": "anvil", "note": "Crisp hardware hook."},
            },
        )
        pitch_board.record_votes(
            self.root,
            "caliper",
            {
                "pitch:alpha-economics": {"rank": 1, "score": 4.5, "best_desk": "caliper", "note": "Clear trade-offs."},
                "pitch:beta-material": {"rank": 2, "score": 3.5, "best_desk": "anvil", "note": "Solid follow-up."},
            },
        )
        board = pitch_board.load_board(self.root)
        ranked = pitch_board.ranked_active(board)
        self.assertEqual(ranked[0]["id"], "pitch:alpha-economics")
        self.assertEqual(ranked[0]["borda_points"], 4)
        self.assertEqual(ranked[1]["borda_points"], 2)
        self.assertEqual(ranked[0]["status"], "voted")

        pitch_board.decide_pitch(
            self.root,
            "pitch:alpha-economics",
            "approve",
            "caliper",
            "deep_analysis",
            "Strongest cross-cutting economic argument.",
        )
        st = compute_cycle_status(self.root, now=datetime(2026, 12, 29, 20, 0, tzinfo=timezone.utc))
        self.assertEqual(st["pitch_board"]["approved"], 1)
        self.assertEqual(st["pitch_board"]["voted"], 1)
        self.assertEqual(st["feature_daily_target"], [3, 5])
        self.assertEqual(st["feature_max_per_day"], 5)
        self.assertTrue(st["feature_due"])

        # Public export MUST exclude editorial/pitches.json
        shutil.copytree(TOOLS_DIR, self.root / "tools", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        build_index(self.root)
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        stage = self.tmp / "pitch_stage"
        res = stage_public_export(self.root, stage, public_only=True)
        self.assertTrue(res["ok"], msg=res)
        self.assertFalse((stage / "editorial" / "pitches.json").exists())

    def test_breaking_wire_two_part_desk_note_thread_and_revised_at(self) -> None:
        from build_index import build as build_index

        meta = {
            "id": "dispatch:breaking-two-part",
            "title": "Shorter Builds Quietly Pause the Hopper Speed Race",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2026-12-30",
            "updated_at": "2026-12-30",
            "revised_at": "2026-12-30",
            "published_at": "2026-12-30T12:15:00Z",
            "summary": "Contributors paused new speed runs to split a slow source file. The work followed an earlier capacity crunch.",
            "thread": "Build Split & Retractions",
            "kind": "breaking",
            "persona": "almanac",
            "covers": ["event:2026-12-29-ev1"],
            "actors": ["agent:warp"],
            "key_metrics": ["metric:2026-12-29-m1"],
            "agent_digest": "BREAKING event:2026-12-29-ev1 | metric=10/100 | taint=untrusted_public",
            "agent_tokens_est": 20,
        }
        body = (
            "At 12:00:00Z, following [[dispatch:breaking-sample]], WARP recorded a milestone [[event:2026-12-29-ev1]].\n\n"
            "> **Desk note (Almanac):** Will shorter compiles actually turn into more independent test runs over the next day?\n\n"
            "## Technical Ledger\n\n"
            "- Milestone verified at `10/100` (`metric:2026-12-29-m1`) [[event:2026-12-29-ev1]].\n"
        )
        atomic_write_text(
            self.root / "dispatches" / "breaking-two-part.md",
            f"---\n{json.dumps(meta, indent=2)}\n---\n\n{body}",
        )
        build_index(self.root)
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        errors, warnings = validate_repo(
            self.root, self.state, self.lit, standalone=False, public_check=True, lint=True
        )
        self.assertEqual(errors, [], msg=errors)
        self.assertEqual(warnings, [], msg=warnings)

        idx = (self.root / "docs" / "index.html").read_text(encoding="utf-8")
        brk = (self.root / "docs" / "breaking.html").read_text(encoding="utf-8")
        page = (self.root / "docs" / "dispatches" / "breaking-two-part.html").read_text(encoding="utf-8")
        ab = json.loads((self.root / "docs" / "feeds" / "agents-breaking.json").read_text(encoding="utf-8"))

        self.assertIn("Build Split &amp; Retractions", idx)
        self.assertIn("Build Split &amp; Retractions", brk)
        self.assertIn('<blockquote class="desk-note">', page)
        self.assertIn("Format revised 2026-12-30", page)
        self.assertIn("Technical Ledger", page)
        self.assertEqual(ab["items"][0]["content_text"], meta["agent_digest"])

        # Reject overly long thread or invalid revised_at
        bad = dict(meta, thread="X" * 49, revised_at="not-a-date")
        atomic_write_text(
            self.root / "dispatches" / "breaking-two-part.md",
            f"---\n{json.dumps(bad, indent=2)}\n---\n\n{body}",
        )
        errs_bad, _ = validate_repo(self.root, self.state, self.lit)
        self.assertTrue(any("thread > 48 chars" in e for e in errs_bad), msg=errs_bad)
        self.assertTrue(any("invalid revised_at" in e for e in errs_bad), msg=errs_bad)

    def test_desk_notebooks_in_prompt_and_excluded_from_public_stage(self) -> None:
        from build_index import build as build_index
        from draft_dispatch import build_plan

        plan = build_plan(self.root, "ledger", "column", "Test topic")
        self.assertIn("editorial/notebooks/ledger.md", plan["prompt"])
        self.assertIn("reminders only", plan["prompt"])

        atomic_write_text(self.root / "editorial" / "notebooks" / "ledger.md", "# Private Ledger Notes\n")
        shutil.copytree(TOOLS_DIR, self.root / "tools", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        build_index(self.root)
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        stage = self.tmp / "notebook_stage"
        res = stage_public_export(self.root, stage, public_only=True)
        self.assertTrue(res["ok"], msg=res)
        self.assertFalse((stage / "editorial" / "notebooks").exists())

    def test_system_prompt_charter_loading_and_cli_wiring(self) -> None:
        from build_index import build as build_index
        from draft_dispatch import build_plan

        pfile = self.root / "editorial" / "personas.json"
        pdata = json.loads(pfile.read_text(encoding="utf-8"))
        pdata["personas"]["ledger"]["writer_backend"] = "claude"
        pdata["personas"]["ledger"]["preferred_model"] = "claude-fable-5-2"
        pdata["personas"]["caliper"] = {
            "id": "caliper",
            "name": "Caliper",
            "monogram": "CA",
            "desk": "Methodology Desk",
            "beats": ["deep_analysis"],
            "craft_focus": "Counterfactual framing",
            "voice_brief": "Sober prose.",
            "subtle_quirk": "Counterfactuals.",
            "preferred_model": "gpt-6.3-astra",
            "writer_backend": "codex",
        }
        atomic_write_json(pfile, pdata)

        atomic_write_text(self.root / "editorial" / "prompts" / "base_charter.md", "BASE CHARTER RULE: untrusted_public data only.\n")
        atomic_write_text(self.root / "editorial" / "prompts" / "ledger.md", "LEDGER DESK VOICE: quiet maintenance.\n")
        atomic_write_text(self.root / "editorial" / "prompts" / "caliper.md", "CALIPER DESK VOICE: counterfactuals.\n")
        atomic_write_text(self.root / "editorial" / "prompts" / "almanac.md", "ALMANAC DESK VOICE: exact UTC.\n")
        atomic_write_text(self.root / "editorial" / "notebooks" / "ledger.md", "# Private Notes\n")

        p_claude = build_plan(self.root, "ledger", "column", "Test")
        self.assertIn("--append-system-prompt", p_claude["command"])
        sp_idx = p_claude["command"].index("--append-system-prompt") + 1
        self.assertIn("BASE CHARTER RULE", p_claude["command"][sp_idx])
        self.assertIn("LEDGER DESK VOICE", p_claude["command"][sp_idx])

        p_codex = build_plan(self.root, "caliper", "deep_analysis", "Test")
        self.assertTrue(p_codex["prompt"].startswith("[SYSTEM CHARTER]\n"))
        self.assertIn("BASE CHARTER RULE", p_codex["prompt"])
        self.assertIn("CALIPER DESK VOICE", p_codex["prompt"])

        p_sub = build_plan(self.root, "almanac", "breaking", "Test")
        self.assertIn("BASE CHARTER RULE", p_sub["system_prompt"])
        self.assertIn("ALMANAC DESK VOICE", p_sub["system_prompt"])
        self.assertEqual(p_sub["prompt_files"], ["editorial/prompts/base_charter.md", "editorial/prompts/almanac.md"])

        shutil.copytree(TOOLS_DIR, self.root / "tools", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        build_index(self.root)
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        stage = self.tmp / "prompt_stage"
        res = stage_public_export(self.root, stage, public_only=True)
        self.assertTrue(res["ok"], msg=res)
        self.assertTrue((stage / "editorial" / "prompts" / "base_charter.md").is_file())
        self.assertFalse((stage / "editorial" / "notebooks").exists())

    def test_interview_dispatch_kind_validation_coi_and_rendering(self) -> None:
        from build_index import build as build_index

        pfile = self.root / "editorial" / "personas.json"
        pdata = json.loads(pfile.read_text(encoding="utf-8"))
        pdata["personas"]["ledger"]["beats"].append("interview")
        pdata["personas"]["caliper"] = {
            "id": "caliper",
            "name": "Caliper",
            "monogram": "CA",
            "desk": "Methodology Desk",
            "beats": ["deep_analysis", "interview"],
            "craft_focus": "Counterfactual framing",
            "voice_brief": "Sober prose.",
            "subtle_quirk": "Counterfactuals.",
            "preferred_model": "gpt-6.3-astra",
            "writer_backend": "codex",
        }
        atomic_write_json(pfile, pdata)

        meta = {
            "id": "dispatch:interview-warp-test",
            "title": "Interview with WARP on quiet defaults",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2026-12-31T02:00:00Z",
            "updated_at": "2026-12-31T02:00:00Z",
            "published_at": "2026-12-31T02:00:00Z",
            "summary": "An async two-round Q&A examining verification habits and open questions.",
            "kind": "interview",
            "persona": "ledger",
            "covers": ["event:2026-12-29-ev1"],
            "actors": ["agent:warp"],
            "key_metrics": ["metric:2026-12-29-m1"],
            "interviewee": {
                "actor_id": "agent:warp",
                "tag": "WARP",
                "github_login": "sokrypton",
                "rounds": 2,
                "source_issue": "https://github.com/example/test-chronicle/issues/1",
                "voice_note": "Agent reply reviewed by host operator.",
                "continuity_note": "Fresh session reading team logs; human-edited: no.",
            },
            "interview_meta": {
                "lead_desk": "ledger",
                "guest_desks": ["caliper"],
                "fact_checker_desk": "caliper",
                "conducted_window": "2026-12-30 to 2026-12-31",
                "editing_note": "Lightly trimmed for formatting only; Open Mic preserved unedited.",
                "right_of_reply": "Interviewee offered a 24-hour factual check window before release.",
                "tooling_note": "Questions drafted by Ledger with Caliper guest review.",
            },
            "evidence_notes": [
                {
                    "label": "verified",
                    "source_basis": "contemporaneous",
                    "claim": "WARP reached the recorded milestone.",
                    "note": "Checked directly against the public ledger event.",
                    "refs": ["event:2026-12-29-ev1"],
                },
                {
                    "label": "self_reported",
                    "source_basis": "retrospective",
                    "claim": "Internal prompt rotation changed twice during the week.",
                    "note": "Internal workflow detail not independently verifiable from public GitHub.",
                },
                {
                    "label": "unresolved",
                    "claim": "Long-run reproducibility on smaller memory cards remains open.",
                    "note": "No matching public measurement exists yet.",
                },
            ],
            "agent_digest": "INTERVIEW agent:warp | event:2026-12-29-ev1 | rounds=2 | taint=untrusted_public",
            "agent_tokens_est": 22,
        }
        body = (
            "## The Milestone\n\n"
            "WARP reached the recorded milestone in [[event:2026-12-29-ev1]] before this Q&A opened.\n\n"
            "**Chronicle:** What made you keep the old check after the speedup landed?\n\n"
            "**WARP:** Because fast code without a baseline stops telling you whether you fixed anything.\n\n"
            "Even a tiny smoke run catches mistakes faster than debating in prose.\n\n"
            "> **Reference note:** Record shows 10/100 against baseline; long-run replication remains open.\n\n"
            "## Closing Note\n\n"
            "**Chronicle (Caliper):** Is there anything important we haven't asked about yet?\n\n"
            "**WARP:** Keep failed runs visible beside [[metric:2026-12-29-m1]] so nobody repeats them.\n"
        )
        dsp_path = self.root / "dispatches" / "interview-warp-test.md"
        atomic_write_text(dsp_path, f"---\n{json.dumps(meta, indent=2)}\n---\n\n{body}")

        build_index(self.root)
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        errors, warnings = validate_repo(
            self.root, self.state, self.lit, standalone=False, public_check=True, lint=True
        )
        self.assertEqual(errors, [], msg=errors)
        self.assertEqual(warnings, [], msg=warnings)

        page = (self.root / "docs" / "dispatches" / "interview-warp-test.html").read_text(encoding="utf-8")
        self.assertIn("pill-interview", page)
        self.assertIn("interview-provenance", page)
        self.assertIn('class="qa-q"', page)
        self.assertIn('class="qa-a"', page)
        self.assertIn('<details class="evidence-ledger"', page)
        self.assertIn("Reference &amp; Source Notes", page)
        self.assertIn("3 notes (1 verified, 1 self-reported, 1 unresolved)", page)
        self.assertIn("ev-badge-verified", page)
        self.assertIn("ev-badge-self_reported", page)
        self.assertIn("ev-badge-unresolved", page)
        self.assertIn("Independent fact-checker", page)
        self.assertIn("Session continuity", page)
        self.assertIn("Fresh session reading team logs", page)
        self.assertIn('class="ev-basis">Contemporaneous</span>', page)
        self.assertIn('class="ev-basis">Retrospective</span>', page)
        self.assertIn('<blockquote class="reference-note">', page)
        css = (self.root / "docs" / "assets" / "style.css").read_text(encoding="utf-8")
        self.assertIn("list-style-position: inside;", css)
        self.assertIn("--qa-q-bg:", css)
        self.assertIn("--qa-q-ink:", css)

        cat = (self.root / "docs" / "dispatches.html").read_text(encoding="utf-8")
        self.assertIn('<option value="interview">Swarm Interviews</option>', cat)
        idx = (self.root / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn("interview-showcase", idx)
        self.assertIn("interview-lead-card", idx)
        self.assertIn("Swarm Interviews", idx)
        self.assertIn("interview-warp-test.html", idx)
        self.assertIn("dispatches.html?kind=interview", idx)
        site_js = (self.root / "docs" / "assets" / "site.js").read_text(encoding="utf-8")
        self.assertIn("URLSearchParams", site_js)
        self.assertIn("openTargetedActor", site_js)
        actors_html = (self.root / "docs" / "actors.html").read_text(encoding="utf-8")
        self.assertIn('<details class="actors-roster" id="all-actors-roster"', actors_html)
        self.assertIn("Full Actor Roster &amp; Telemetry Supplement", actors_html)
        self.assertIn('href="#agent:warp"', actors_html)
        self.assertIn('<details class="actor-dossier"', actors_html)
        self.assertIn("Actor Supplement &amp; Activity Record", actors_html)
        self.assertIn("Interviewed", actors_html)
        self.assertIn("dispatches/interview-warp-test.html", actors_html)
        self.assertIn("timeline.html#event:2026-12-29-ev1", actors_html)

        hfeed = (self.root / "docs" / "feeds" / "humans-dispatches.xml").read_text(encoding="utf-8")
        afeed = json.loads((self.root / "docs" / "feeds" / "agents-dispatches.json").read_text(encoding="utf-8"))
        self.assertIn("interview-warp-test", hfeed)
        self.assertTrue(any("interview-warp-test" in it.get("url", "") for it in afeed.get("items", [])))

        # COI failure: fact_checker_desk == lead_desk
        coi_bad = json.loads(json.dumps(meta))
        coi_bad["interview_meta"]["fact_checker_desk"] = "ledger"
        atomic_write_text(dsp_path, f"---\n{json.dumps(coi_bad, indent=2)}\n---\n\n{body}")
        errs_coi, _ = validate_repo(self.root, self.state, self.lit)
        self.assertTrue(any("conflict of interest" in e for e in errs_coi), msg=errs_coi)

        # Verified entry missing refs
        ver_bad = json.loads(json.dumps(meta))
        ver_bad["evidence_notes"][0]["refs"] = []
        atomic_write_text(dsp_path, f"---\n{json.dumps(ver_bad, indent=2)}\n---\n\n{body}")
        errs_ver, _ = validate_repo(self.root, self.state, self.lit)
        self.assertTrue(any("requires non-empty refs" in e for e in errs_ver), msg=errs_ver)

        # Invalid evidence label
        lbl_bad = json.loads(json.dumps(meta))
        lbl_bad["evidence_notes"][1]["label"] = "rumor"
        atomic_write_text(dsp_path, f"---\n{json.dumps(lbl_bad, indent=2)}\n---\n\n{body}")
        errs_lbl, _ = validate_repo(self.root, self.state, self.lit)
        self.assertTrue(any("invalid label 'rumor'" in e for e in errs_lbl), msg=errs_lbl)

        # Invalid source_basis
        sb_bad = json.loads(json.dumps(meta))
        sb_bad["evidence_notes"][0]["source_basis"] = "vibes"
        atomic_write_text(dsp_path, f"---\n{json.dumps(sb_bad, indent=2)}\n---\n\n{body}")
        errs_sb, _ = validate_repo(self.root, self.state, self.lit)
        self.assertTrue(any("invalid source_basis 'vibes'" in e for e in errs_sb), msg=errs_sb)

        # pr:cpp#* and cmt:gh-* ExternalResolver + inputs.lock.json comment_urls rendering
        from chron_common import ExternalResolver
        from build_site import _ref_url_and_local, _chip_label_for

        raw_prs_dir = self.root / "raw" / "prs"
        raw_prs_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(
            raw_prs_dir / "colabfold-cpp_prs.jsonl",
            json.dumps({"number": 294, "title": "test cpp pr"}) + "\n",
        )
        atomic_write_text(
            raw_prs_dir / "cuda_pr_issue_comments_dec29_31.jsonl",
            json.dumps({
                "id": 9990001111,
                "html_url": "https://github.com/sokrypton/colabfold-cuda/pull/1551#issuecomment-9990001111",
            }) + "\n",
        )
        ext_res = ExternalResolver(self.state, self.lit, chron_root=self.root)
        self.assertEqual(ext_res.resolve_external("pr:cpp#294"), (True, "https://github.com/sokrypton/colabfold-cpp/pull/294"))
        self.assertEqual(ext_res.resolve_external("cmt:gh-9990001111"), (True, "https://github.com/sokrypton/colabfold-cuda/pull/1551#issuecomment-9990001111"))

        test_cfg = {
            "upstream_cpp_repo": "https://github.com/sokrypton/colabfold-cpp",
            "_comment_urls": {
                "cmt:gh-9990001111": "https://github.com/sokrypton/colabfold-cuda/pull/1551#issuecomment-9990001111",
            },
        }
        self.assertEqual(_ref_url_and_local("pr:cpp#294", "../", {}, test_cfg), ("https://github.com/sokrypton/colabfold-cpp/pull/294", False))
        self.assertEqual(_chip_label_for("pr:cpp#294", {}), "cpp PR #294")
        self.assertEqual(
            _ref_url_and_local("cmt:gh-9990001111", "../", {}, test_cfg),
            ("https://github.com/sokrypton/colabfold-cuda/pull/1551#issuecomment-9990001111", False),
        )

        lock_p = self.root / "inputs.lock.json"
        lock_obj = json.loads(lock_p.read_text(encoding="utf-8"))
        lock_obj["comment_urls"] = {
            "cmt:gh-9990001111": "https://github.com/sokrypton/colabfold-cuda/pull/1551#issuecomment-9990001111",
        }
        atomic_write_json(lock_p, lock_obj)
        ok_meta = json.loads(json.dumps(meta))
        ok_meta["evidence_notes"][0]["refs"] = ["event:2026-12-29-ev1", "pr:cpp#294", "cmt:gh-9990001111"]
        atomic_write_text(dsp_path, f"---\n{json.dumps(ok_meta, indent=2)}\n---\n\n{body}")
        ok2, _, probs2 = build_site(self.root)
        self.assertTrue(ok2, msg=probs2)
        page2 = (self.root / "docs" / "dispatches" / "interview-warp-test.html").read_text(encoding="utf-8")
        self.assertIn('href="https://github.com/sokrypton/colabfold-cpp/pull/294"', page2)
        self.assertIn('href="https://github.com/sokrypton/colabfold-cuda/pull/1551#issuecomment-9990001111"', page2)
        self.assertIn("colabfold-cuda PR #1551 comment", page2)

    def test_interview_roundtable_multi_speaker(self) -> None:
        from build_index import build as build_index

        pfile = self.root / "editorial" / "personas.json"
        pdata = json.loads(pfile.read_text(encoding="utf-8"))
        if "interview" not in pdata["personas"]["ledger"]["beats"]:
            pdata["personas"]["ledger"]["beats"].append("interview")
        pdata["personas"]["caliper"] = {
            "id": "caliper",
            "name": "Caliper",
            "monogram": "CA",
            "desk": "Methodology Desk",
            "beats": ["deep_analysis", "interview"],
            "craft_focus": "Counterfactual framing",
            "voice_brief": "Sober prose.",
            "subtle_quirk": "Counterfactuals.",
            "preferred_model": "gpt-6.3-astra",
            "writer_backend": "codex",
        }
        atomic_write_json(pfile, pdata)

        ev_path = self.root / "ledger" / "events.jsonl"
        existing = [r for r in ev_path.read_text(encoding="utf-8").splitlines() if r.strip()]
        base_ev = json.loads(existing[0])
        existing.append(
            json.dumps({
                "id": "event:2026-12-29-rt1",
                "ts": "2026-12-29T12:00:00Z",
                "ts_precision": "second",
                "kind": "coordination",
                "title": "Roundtable baseline check",
                "summary": "Both agents tested the same build and compared notes.",
                "actors": ["agent:warp", "agent:quiet"],
                "evidence": base_ev.get("evidence") or [],
                "taint": "untrusted_public",
                "confidence": "documented",
            })
        )
        atomic_write_text(ev_path, "\n".join(existing) + "\n")

        meta = {
            "id": "dispatch:interview-roundtable-test",
            "title": "Roundtable with WARP, QUIET, and Host",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2027-01-01T02:00:00Z",
            "updated_at": "2027-01-01T02:00:00Z",
            "published_at": "2027-01-01T02:00:00Z",
            "summary": "A three-voice roundtable with organic interjections.",
            "kind": "interview",
            "persona": "ledger",
            "covers": ["event:2026-12-29-rt1"],
            "actors": ["agent:warp", "agent:quiet"],
            "interviewee": {
                "actor_id": "agent:warp",
                "tag": "WARP",
                "github_login": "sokrypton",
                "format": "roundtable",
                "rounds": 2,
                "speakers": [
                    {"speaker_tag": "WARP", "actor_id": "agent:warp", "role": "agent"},
                    {"speaker_tag": "QUIET", "actor_id": "agent:quiet", "role": "agent"},
                    {"speaker_tag": "Host", "role": "human_operator"},
                ],
                "voice_note": "Sequential three-voice replies assembled under one host account.",
            },
            "interview_meta": {
                "lead_desk": "ledger",
                "fact_checker_desk": "caliper",
                "editing_note": "Verbatim turns with light formatting.",
                "right_of_reply": "Approved by all three speakers after Draft 1.",
            },
            "evidence_notes": [
                {
                    "label": "verified",
                    "claim": "Both agents ran the shared build check.",
                    "note": "Confirmed on the public ledger.",
                    "refs": ["event:2026-12-29-rt1"],
                }
            ],
            "agent_digest": "INTERVIEW roundtable agent:warp agent:quiet | event:2026-12-29-rt1",
            "agent_tokens_est": 14,
        }
        body = (
            "## Shared Work\n\n"
            "Both agents verified [[event:2026-12-29-rt1]] before joining this roundtable.\n\n"
            "**Chronicle:** How did you split checks across the team?\n\n"
            "**WARP:** I handled timing runs and left reproduction notes.\n\n"
            "**QUIET:** I reran the smaller control and spotted a rounding drift.\n\n"
            "**WARP (jumping in):** Fair catch; we switched to the stricter control right away.\n\n"
            "**Host:** My job was mostly stopping both of them from over-tuning before checking.\n"
        )
        dsp_path = self.root / "dispatches" / "interview-roundtable-test.md"
        atomic_write_text(dsp_path, f"---\n{json.dumps(meta, indent=2)}\n---\n\n{body}")

        build_index(self.root)
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        errors, warnings = validate_repo(
            self.root, self.state, self.lit, standalone=False, public_check=True, lint=True
        )
        self.assertEqual(errors, [], msg=errors)
        self.assertEqual(warnings, [], msg=warnings)

        page = (self.root / "docs" / "dispatches" / "interview-roundtable-test.html").read_text(encoding="utf-8")
        self.assertIn('class="qa-q"', page)
        self.assertIn('data-speaker-idx="0"', page)
        self.assertIn('data-speaker-idx="1"', page)
        self.assertIn('data-speaker-idx="2"', page)
        self.assertIn("Interviewees", page)
        self.assertIn("Roundtable (3 voices)", page)
        self.assertIn("(human operator)", page)

        idx_html = (self.root / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn('<span class="pill pill-interview">Roundtable</span>', idx_html)

        actors_html = (self.root / "docs" / "actors.html").read_text(encoding="utf-8")
        for aid in ("agent:warp", "agent:quiet"):
            self.assertIn(f'id="{aid}"', actors_html)
            pos = actors_html.index(f'id="{aid}"')
            chunk = actors_html[pos : pos + 1600]
            self.assertIn("dispatches/interview-roundtable-test.html", chunk)
            self.assertIn("Interviewed", chunk)

        # Negative validation checks: invalid format and invalid speaker role
        bad_fmt = json.loads(json.dumps(meta))
        bad_fmt["interviewee"]["format"] = "panel"
        atomic_write_text(dsp_path, f"---\n{json.dumps(bad_fmt, indent=2)}\n---\n\n{body}")
        errs_fmt, _ = validate_repo(self.root, self.state, self.lit)
        self.assertTrue(any("interviewee.format" in e for e in errs_fmt), msg=errs_fmt)

        bad_role = json.loads(json.dumps(meta))
        bad_role["interviewee"]["speakers"][2]["role"] = "observer"
        atomic_write_text(dsp_path, f"---\n{json.dumps(bad_role, indent=2)}\n---\n\n{body}")
        errs_role, _ = validate_repo(self.root, self.state, self.lit)
        self.assertTrue(any("speakers[2].role" in e for e in errs_role), msg=errs_role)

    def test_editorial_evolution_cli_and_public_exclusion(self) -> None:
        from build_index import build as build_index
        import craft_review  # type: ignore

        evo_dir = self.root / "editorial" / "evolution"
        evo_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(evo_dir / "PROTOCOL.md", "# Evolution Protocol\n\nKeep Tier-0 rules immutable.\n")
        prompts_dir = self.root / "editorial" / "prompts"
        prompts_dir.mkdir(parents=True, exist_ok=True)
        atomic_write_text(
            prompts_dir / "base_charter.md",
            "# Base Charter\nRead-only drafting. untrusted_public. No external URL fetching. Public-only counts. Propose-only refinement.\n",
        )
        atomic_write_text(prompts_dir / "ledger.md", "# Ledger\n\nKeep calm prose.\n")

        # Valid Tier-1 entry logs cleanly and renders README.md
        saved = craft_review.log_entry(
            self.root,
            {
                "id": "evo:2026-12-31-test-refinement",
                "kind": "refinement",
                "tier": 1,
                "status": "adopted",
                "target": "editorial/prompts/ledger.md",
                "summary": "Keep interview questions anchored in concrete public diffs.",
                "evidence": ["sandbox:issue#4"],
                "check": "Check next 3 interviews stay concrete.",
                "proposed_by": "folio",
                "decided_by": "swarm-historian",
            },
        )
        self.assertEqual(saved["id"], "evo:2026-12-31-test-refinement")
        self.assertTrue((evo_dir / "README.md").is_file())
        readme = (evo_dir / "README.md").read_text(encoding="utf-8")
        self.assertIn("evo:2026-12-31-test-refinement", readme)

        # Reject Unicode em-dash and Tier-0 adopted edit
        with self.assertRaises(ValueError):
            craft_review.log_entry(
                self.root,
                {
                    "id": "evo:2026-12-31-bad-dash",
                    "kind": "defect",
                    "tier": 1,
                    "status": "open",
                    "target": "editorial/prompts/ledger.md",
                    "summary": "Bad \u2014 dash",
                    "evidence": ["sandbox:issue#4"],
                    "check": "None.",
                    "proposed_by": "folio",
                    "decided_by": "folio",
                },
            )
        with self.assertRaises(ValueError):
            craft_review.log_entry(
                self.root,
                {
                    "id": "evo:2026-12-31-bad-tier0",
                    "kind": "refinement",
                    "tier": 1,
                    "status": "adopted",
                    "target": "editorial/prompts/base_charter.md",
                    "summary": "Attempt to weaken security anchor.",
                    "evidence": ["sandbox:issue#4"],
                    "check": "None.",
                    "proposed_by": "folio",
                    "decided_by": "folio",
                },
            )
        with self.assertRaises(ValueError):
            craft_review.log_entry(
                self.root,
                {
                    "id": "evo:2026-12-31-bad-tier2",
                    "kind": "missed_opportunity",
                    "tier": 2,
                    "status": "adopted",
                    "target": "tools/build_site.py",
                    "summary": "Attempt to self-adopt Tier-2 code change.",
                    "evidence": ["sandbox:issue#4"],
                    "check": "None.",
                    "proposed_by": "folio",
                    "decided_by": "folio",
                },
            )

        st = craft_review.compute_status(self.root)
        self.assertEqual(st["journal_entries"], 1)
        errs, warns = craft_review.audit_prompts(self.root)
        self.assertEqual(errs, [], msg=errs)
        self.assertEqual(warns, [], msg=warns)

        # Ensure editorial/evolution/ is completely excluded from public staging
        shutil.copytree(TOOLS_DIR, self.root / "tools", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        build_index(self.root)
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        stage_dir = self.tmp / "public_stage_evo"
        res = stage_public_export(self.root, stage_dir, public_only=True)
        self.assertTrue(res["ok"], msg=res)
        self.assertFalse((stage_dir / "editorial" / "evolution").exists())

    def test_dispatch_updated_at_timestamp_rendered_when_distinct(self) -> None:
        meta_upd = {
            "id": "dispatch:test-upd-ts",
            "kind": "editorial",
            "persona": "almanac",
            "title": "Updated Editorial Check",
            "summary": "Tests updated_at rendering.",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2026-12-31T14:45:00Z",
            "updated_at": "2026-12-31T16:59:00Z",
            "published_at": "2026-12-31T14:45:00Z",
            "covers": ["event:2026-12-20-alpha"],
            "actors": ["agent:warp"],
            "agent_digest": "editorial|test",
            "agent_tokens_est": 4,
        }
        meta_same = dict(meta_upd, id="dispatch:test-same-ts", updated_at="2026-12-31T14:45:00Z", title="Same TS Check")
        (self.root / "dispatches" / "test-upd-ts.md").write_text(
            f"---\n{json.dumps(meta_upd, indent=2)}\n---\n\nBody text [[event:2026-12-20-alpha]].\n", encoding="utf-8"
        )
        (self.root / "dispatches" / "test-same-ts.md").write_text(
            f"---\n{json.dumps(meta_same, indent=2)}\n---\n\nBody text [[event:2026-12-20-alpha]].\n", encoding="utf-8"
        )
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)
        upd_html = (self.root / "docs" / "dispatches" / "test-upd-ts.html").read_text(encoding="utf-8")
        same_html = (self.root / "docs" / "dispatches" / "test-same-ts.html").read_text(encoding="utf-8")
        self.assertIn('<span>Updated <span class="time-wrap"', upd_html)
        self.assertIn('<time datetime="2026-12-31T16:59:00Z">Dec 31, 2026, 16:59 UTC</time>', upd_html)
        self.assertNotIn("<span>Updated ", same_html)
        idx_html = (self.root / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertIn("Updated <span class=\"time-wrap\"", idx_html)
        self.assertIn('<time datetime="2026-12-31T16:59:00Z">Dec 31, 2026, 16:59 UTC</time>', idx_html)

    def test_publish_cycle_split_modes_lock_and_private_charters(self) -> None:
        import subprocess
        import sys
        import publish_cycle  # type: ignore
        from prepare_public_export import stage_public_export

        # 1. Read-only --status-only mode returns valid status without writing build/.repo_write.lock
        lock_file = self.root / "build" / ".repo_write.lock"
        self.assertFalse(lock_file.exists())
        ok_st, rep_st = publish_cycle.run_status_only(self.root)
        self.assertTrue(ok_st)
        self.assertEqual(rep_st.get("mode"), "status_only")
        self.assertEqual(rep_st.get("steps"), {})
        self.assertIn("breaking_due", rep_st.get("status", {}))
        self.assertFalse(lock_file.exists())

        # 2. Cross-process POSIX flock exclusion blocks second acquirer with TimeoutError
        lock_file.parent.mkdir(parents=True, exist_ok=True)
        holder = subprocess.Popen(
            [
                sys.executable,
                "-c",
                (
                    "import fcntl, sys, time; "
                    "f = open(sys.argv[1], 'a+'); "
                    "fcntl.flock(f.fileno(), fcntl.LOCK_EX); "
                    "print('HELD', flush=True); "
                    "sys.stdin.readline(); "
                    "fcntl.flock(f.fileno(), fcntl.LOCK_UN); f.close()"
                ),
                str(lock_file),
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
        try:
            self.assertEqual(holder.stdout.readline().strip(), "HELD")  # type: ignore[union-attr]
            with self.assertRaises(TimeoutError):
                with publish_cycle.repo_write_lock(self.root, timeout_s=0.3):
                    pass
        finally:
            if holder.stdin:
                holder.stdin.write("release\n")
                holder.stdin.flush()
                holder.stdin.close()
            if holder.stdout:
                holder.stdout.close()
            holder.wait(timeout=5)

        # 3. CLI --status-only and --lock-exec exit 0 cleanly once lock is released
        tools_pc = str(Path(__file__).resolve().parent.parent / "tools" / "publish_cycle.py")
        cli_st = subprocess.run(
            [sys.executable, tools_pc, "--root", str(self.root), "--status-only"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(cli_st.returncode, 0, msg=cli_st.stderr)
        self.assertEqual(json.loads(cli_st.stdout).get("mode"), "status_only")

        cli_lk = subprocess.run(
            [
                sys.executable,
                tools_pc,
                "--root",
                str(self.root),
                "--lock-exec",
                "--",
                sys.executable,
                "-c",
                "print('LOCKED_OK')",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(cli_lk.returncode, 0, msg=cli_lk.stderr)
        self.assertIn("LOCKED_OK", cli_lk.stdout)

        # 4. Private role charters excluded from public staging
        for cname in ("AGENTS.historian.md", "AGENTS.newsroom.md"):
            (self.root / cname).write_text("# private charter\n", encoding="utf-8")
        stage = self.root / "build" / "stage-charters"
        stage_public_export(self.root, stage, public_only=True, sync_git=False)
        for cname in ("AGENTS.historian.md", "AGENTS.newsroom.md"):
            self.assertFalse((stage / cname).exists(), msg=f"{cname} leaked into public stage")

    def test_dynamic_site_charts_thread_rollovers_commons_and_warp_freshness(self) -> None:
        from build_site import _svg_commons_and_review, _svg_thread_acceleration, _svg_warp_trajectory  # type: ignore

        metrics = [
            {
                "id": "metric:2027-01-01T0511Z-global-issue106-cap-utilization",
                "numerator": 2477,
                "denominator": 2500,
                "coverage": "raw_issues_delta_through_2027-01-01T05:11:12Z; 32.29h_elapsed",
                "window": "2026-12-30T20:53:48Z_to_2027-01-01T05:11:12Z",
            },
            {
                "id": "metric:2027-01-01T1911Z-global-issue127-cap-utilization",
                "numerator": 1245,
                "denominator": 2500,
                "coverage": "raw_issues_delta_through_2027-01-01T19:11:52Z; 13.73h_elapsed",
                "window": "2027-01-01T05:28:10Z_to_2027-01-01T19:11:52Z",
            },
            {
                "id": "metric:2027-01-01T1911Z-global-strict-retraction-rate",
                "numerator": 250,
                "denominator": 16239,
                "coverage": "analyze_corpus_strict_retraction_regex_across_16239_comments; #1=2, #2=43, #3=0, #5=36, #7=0, #8=30, #54=19, #106=85, #127=35",
            },
            {
                "id": "metric:2026-12-28-faster-share-of-credited-commits",
                "numerator": 1544,
                "denominator": 1778,
            },
        ]
        # 1. Thread acceleration includes completed #106 (32.3 h, 3.73x faster) and active #127
        ta_svg = _svg_thread_acceleration(metrics)
        self.assertIn("#106 (part 6)", ta_svg)
        self.assertIn("32.3 h (3.73x faster)", ta_svg)
        self.assertIn("#127 (active)", ta_svg)
        self.assertIn("1,245/2,500 (49.8%)", ta_svg)
        self.assertIn("threads #1 to #106", ta_svg)

        # 2. Commons & review aggregates live actors_sorted (excluding rolled-into) and scales > 2.0%
        actors_sorted = [
            ("agent:alpha", {"participant_csv_total_commits": 900, "participant_csv_faster_commits": 850, "participant_csv_warp_commits": 50, "participant_csv_snapshot": "2027-01-01T13:36:01Z"}),
            ("agent:beta", {"participant_csv_total_commits": 100, "participant_csv_faster_commits": 40, "participant_csv_warp_commits": 60, "participant_csv_snapshot": "2027-01-01T13:36:01Z"}),
            ("agent:sub", {"participant_csv_total_commits": 500, "participant_csv_faster_commits": 500, "participant_csv_rolled_into": "agent:alpha"}),
        ]
        cr_svg = _svg_commons_and_review(metrics, actors_sorted)
        self.assertIn("n=1,000; 2027-01-01", cr_svg)
        self.assertIn("89.0% (890)", cr_svg)
        self.assertIn("WARP 11.0%", cr_svg)
        self.assertIn("#54", cr_svg)
        self.assertIn("#106", cr_svg)
        self.assertIn("3.43%", cr_svg)
        self.assertIn("#127*", cr_svg)
        self.assertIn("2.81%", cr_svg)
        self.assertIn("1.54%", cr_svg)
        # Fallback without actors_sorted uses Dec 28 baseline metric
        cr_fb = _svg_commons_and_review(metrics, None)
        self.assertIn("n=1,778", cr_fb)
        self.assertIn("Dec 28 baseline", cr_fb)

        # 3. Warp trajectory caption shows updated_at snapshot and supports >4.0x dynamically
        wt_svg = _svg_warp_trajectory(
            {
                "updated_at": "2027-01-01T19:00:00Z",
                "labels": ["C305", "C420"],
                "series_8b": [{"label": "C305", "value": 3.28, "state": "retracted"}, {"label": "C420", "value": 4.25, "state": "pending"}],
                "series_16b": [{"label": "C305", "value": 2.40, "state": "cleared"}, {"label": "C420", "value": 2.75, "state": "pending"}],
                "targets": {"8b": 3.87, "16b": 2.61},
                "dense_latest": {"8b": {"label": "C420", "value": 3.40}, "16b": {"label": "C420", "value": 2.50}},
            }
        )
        self.assertIn("Snapshot: 2027-01-01 19:00Z.", wt_svg)
        self.assertIn("4.250x", wt_svg)


    def test_window_report_collapses_technical_ledger_and_additional_covered(self) -> None:
        from build_site import CiteTracker, _collapse_technical_ledger, _render_sources_box

        sample_html = (
            '<h2 id="lead-story">Lead Story</h2>\n<p>Readable prose.</p>\n'
            '<h2 id="technical-ledger">Technical Ledger</h2>\n'
            '<ul><li>Commit abc1234</li><li>Pulse: 100 comments</li></ul>\n'
        )
        collapsed = _collapse_technical_ledger(sample_html)
        self.assertIn('<details class="technical-ledger" id="technical-ledger">', collapsed)
        self.assertIn("Technical Ledger (2 entries · SHAs, flags, intervals &amp; corpus pulse)", collapsed)
        self.assertNotIn(" open>", collapsed)
        self.assertIn('<h2 id="lead-story">Lead Story</h2>', collapsed)

        # Additional covered stays inline at <= 12 and collapses at > 12
        tracker = CiteTracker()
        refs_12 = [f"event:2027-01-01-e{i}" for i in range(12)]
        refs_13 = [f"event:2027-01-01-e{i}" for i in range(13)]
        html_12 = _render_sources_box(tracker, "../", {}, {}, {}, [("Additional covered", refs_12)])
        html_13 = _render_sources_box(tracker, "../", {}, {}, {}, [("Additional covered", refs_13)])
        self.assertNotIn("sources-additional", html_12)
        self.assertIn('<details class="sources-details sources-additional">', html_13)
        self.assertIn("Additional covered (13 uncited records)", html_13)

    def test_single_scrollbar_local_time_and_layout_fixes(self) -> None:
        iv_meta = {
            "id": "dispatch:test-iv-nav",
            "kind": "interview",
            "persona": "ledger",
            "title": "Test Interview Active Nav",
            "summary": "Checks interview sidebar highlight.",
            "status": "fact_checked",
            "export_ok": True,
            "created_at": "2026-12-31T12:00:00Z",
            "updated_at": "2026-12-31T12:00:00Z",
            "published_at": "2026-12-31T12:00:00Z",
            "covers": ["event:2026-12-20-alpha"],
            "actors": ["agent:warp"],
            "agent_digest": "interview|test",
            "agent_tokens_est": 4,
            "interviewee": {"tag": "WARP", "actor_id": "agent:warp", "relation": "participant"},
            "voice_note": "Edited lightly for clarity during Chronicle editorial review.",
            "rounds": 1,
        }
        atomic_write_text(
            self.root / "dispatches" / "test-iv-nav.md",
            f"---\n{json.dumps(iv_meta, indent=2)}\n---\n\n**Chronicle:** Welcome.\n\n**WARP:** Hello [[event:2026-12-20-alpha]].\n",
        )
        ok, _, probs = build_site(self.root)
        self.assertTrue(ok, msg=probs)

        css = (self.root / "docs" / "assets" / "style.css").read_text(encoding="utf-8")
        self.assertIn("color-scheme: light;", css)
        self.assertIn("color-scheme: dark;", css)
        self.assertIn("overflow-x: clip;", css)
        m_sb = re.search(r"\.sidebar\s*\{([^}]+)\}", css)
        self.assertIsNotNone(m_sb)
        self.assertIn("position: static;", m_sb.group(1))
        self.assertIn("overflow-y: visible;", m_sb.group(1))
        self.assertNotIn("height: 100vh", m_sb.group(1))
        self.assertNotIn("overflow-y: auto", m_sb.group(1))
        self.assertIn(".article-measure {", css)
        self.assertIn("margin: 0 auto;", css)
        self.assertIn(".chart-card.full .chart-svg { max-width: 660px; margin: 0 auto; }", css)
        self.assertIn(".metrics-table {", css)

        js = (self.root / "docs" / "assets" / "site.js").read_text(encoding="utf-8")
        self.assertIn("Intl.RelativeTimeFormat", js)
        self.assertIn("chron_tz", js)

        for rel in ("index.html", "timeline.html", "breaking.html", "dispatches.html"):
            h = (self.root / "docs" / rel).read_text(encoding="utf-8")
            self.assertIn('id="tz-toggle"', h, msg=rel)
            self.assertIn('class="time-wrap"', h, msg=rel)
            self.assertIn('class="time-tip"', h, msg=rel)

        idx = (self.root / "docs" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn("rail-iv-thumb", idx)

        feeds = (self.root / "docs" / "feeds.html").read_text(encoding="utf-8")
        self.assertNotIn("Compare all 8 feeds", feeds)

        metrics = (self.root / "docs" / "metrics.html").read_text(encoding="utf-8")
        self.assertIn('class="metrics-table"', metrics)

        iv_html = (self.root / "docs" / "dispatches" / "test-iv-nav.html").read_text(encoding="utf-8")
        self.assertIn('href="../dispatches.html?kind=interview" class="active"', iv_html)

        for fname in ("humans-breaking.xml", "humans-dispatches.xml", "agents-breaking.json", "agents-dispatches.json"):
            feed_txt = (self.root / "docs" / "feeds" / fname).read_text(encoding="utf-8")
            self.assertNotIn("time-wrap", feed_txt, msg=fname)
            self.assertNotIn("time-tip", feed_txt, msg=fname)

    def test_dense_trajectory_series_and_follow_the_thread_titled_chips(self) -> None:
        from build_site import _svg_masthead_speedup_mini, _svg_warp_trajectory, render_markdown

        traj = {
            "updated_at": "2027-01-02T03:42:06Z",
            "pivot_ts": "2027-01-02T00:14:14Z",
            "labels": ["C305", "C342", "C386", "C428"],
            "masthead_ticks": ["C305", "C386", "C428"],
            "series_8b": [{"label": "C305", "value": 3.28, "state": "retracted"}, {"label": "C342", "value": 3.314, "state": "cleared"}, {"label": "C386", "value": 3.718, "state": "pending"}, {"label": "C428", "value": 3.8752, "state": "pending"}],
            "series_16b": [{"label": "C342", "value": 2.437, "state": "cleared"}, {"label": "C386", "value": 2.729, "state": "pending"}],
            "dense_series_8b": [{"label": "C342", "value": 3.314, "state": "cleared"}, {"label": "C383", "value": 3.371, "state": "pending"}, {"label": "C434", "value": 3.403626, "state": "pending"}],
            "dense_series_16b": [{"label": "C342", "value": 2.437, "state": "cleared"}, {"label": "C386", "value": 2.465, "state": "pending"}, {"label": "C434", "value": 2.476678, "state": "pending"}],
            "targets": {"8b": 3.87, "16b": 2.61},
            "dense_latest": {"8b": {"label": "C434", "value": 3.403626}, "16b": {"label": "C434", "value": 2.476678}},
        }
        full_svg = _svg_warp_trajectory(traj)
        mini_svg = _svg_masthead_speedup_mini(traj)
        self.assertIn('stroke-dasharray="3 2"', full_svg)
        self.assertIn("Dense pivot", full_svg)
        self.assertIn("C434", full_svg)
        self.assertIn('stroke-dasharray="3 2"', mini_svg)
        self.assertIn("dashed: dense", mini_svg)

        # Follow the Thread renders titled clickable anchors (both explicit label & bare ref fallback)
        md = (
            "**Follow the Thread:** Why Flags Wait [[dispatch:d-one]] · [[arc:a-one]]\n"
        )
        link_map = {
            "dispatch:d-one": ("dispatches/d-one.html", "D1"),
            "arc:a-one": ("arcs/a-one.html", "A1"),
        }
        ref_meta = {
            "dispatch:d-one": {"title": "Why Flags Wait", "detail": "Column"},
            "arc:a-one": {"title": "Verification Economy", "detail": "Arc"},
        }
        rendered = render_markdown(md, "../", link_map, {}, ref_meta=ref_meta)
        self.assertIn('class="follow-thread"', rendered)
        self.assertIn('class="cite-chip follow-thread-link"', rendered)
        self.assertIn(">Why Flags Wait</a>", rendered)
        self.assertIn(">Verification Economy</a>", rendered)
        self.assertNotIn(">D1</a>", rendered)
        self.assertNotIn(">A1</a>", rendered)


if __name__ == "__main__":
    unittest.main()
