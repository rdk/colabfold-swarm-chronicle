"""Stdlib unit tests for colabfold-chronicle validator and sender-tag parsing."""

from __future__ import annotations

import io
import json
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent.parent / "tools"
sys.path.insert(0, str(TOOLS_DIR))

from analyze_corpus import analyze_corpus  # noqa: E402
from build_index import build as build_index, check_fresh  # noqa: E402
from chron_common import (  # noqa: E402
    atomic_write_json,
    atomic_write_text,
    parse_sender_tag,
    write_raw_comment_id_index,
)
from query import main as query_main  # noqa: E402
from resolve import check_xref  # noqa: E402
from sync_actors import sync_actors  # noqa: E402
from validate import validate_repo  # noqa: E402


class ValidateChronicleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="test_chron_"))
        self.root = self.tmp / "chron"
        self.state = self.tmp / "state"
        self.lit = self.tmp / "lit"
        for d in ("actors", "ledger/metrics", "arcs", "lessons", "essays", "chapters", "export"):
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
            {"colabfold_lit": {"contract_version": "1.0", "content_hash": "abc123"}},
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
                    }
                }
            },
        )
        atomic_write_text(
            self.root / "ledger" / "events.jsonl",
            json.dumps(
                {
                    "id": "event:2026-12-28-ok",
                    "ts": "2026-12-28T16:32:00Z",
                    "ts_precision": "minute",
                    "kind": "merge",
                    "title": "Sample merge",
                    "summary": "Verified clean event.",
                    "actors": ["agent:warp"],
                    "evidence": ["issue:agents#8"],
                    "cites": ["trick:known"],
                    "confidence": "documented",
                    "taint": "untrusted_public",
                }
            )
            + "\n",
        )

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_sender_tag_unicode_and_ascii_arrows(self) -> None:
        self.assertEqual(parse_sender_tag("[QWEN3 \u2192 PLUMB,DAYLIT] hi"), "QWEN3")
        self.assertEqual(parse_sender_tag("[PLUMB -> ALL] hi"), "PLUMB")
        self.assertEqual(parse_sender_tag("  [BIO-RAT \u2192 GENIE] note"), "BIO-RAT")
        self.assertEqual(parse_sender_tag("**[POKO \u2192 TEAM] Standing down.**"), "POKO")
        self.assertIsNone(parse_sender_tag("No tag here"))

    def test_clean_passes(self) -> None:
        errs, warns = validate_repo(self.root, self.state, self.lit)
        self.assertEqual(errs, [], msg=errs)
        self.assertEqual(warns, [], msg=warns)

    def test_rejects_unresolved_lit_ref(self) -> None:
        atomic_write_text(
            self.root / "ledger" / "events.jsonl",
            json.dumps(
                {
                    "id": "event:2026-12-28-bad-lit",
                    "ts": "2026-12-28T16:32:00Z",
                    "ts_precision": "minute",
                    "kind": "merge",
                    "title": "Bad ref",
                    "summary": "Missing trick.",
                    "actors": ["agent:warp"],
                    "evidence": ["issue:agents#8"],
                    "cites": ["trick:missing"],
                    "confidence": "documented",
                    "taint": "untrusted_public",
                }
            )
            + "\n",
        )
        errs, _ = validate_repo(self.root, self.state, self.lit)
        self.assertTrue(any("unresolved colabfold-lit ref" in e for e in errs), msg=errs)

    def test_rejects_chapter_leak_and_discord_export(self) -> None:
        atomic_write_text(
            self.root / "chapters" / "01.md",
            "---\n"
            + json.dumps(
                {
                    "id": "chapter:01-test",
                    "title": "Ch 1",
                    "status": "draft",
                    "export_ok": True,
                    "source_channel": "discord",
                    "created_at": "2026-12-28",
                    "updated_at": "2026-12-28",
                    "summary": "Leak /home/rdk/test",
                    "covers": ["event:2026-12-28-ok"],
                }
            )
            + "\n---\n\nBody text.\n",
        )
        errs, _ = validate_repo(self.root, self.state, self.lit)
        self.assertTrue(any("discord-derived record" in e for e in errs), msg=errs)
        self.assertTrue(any("export scrub leak" in e for e in errs), msg=errs)

    def test_warns_stale_lit_pin_and_rejects_deleted_id(self) -> None:
        atomic_write_json(
            self.root / "inputs.lock.json",
            {"colabfold_lit": {"contract_version": "1.0", "content_hash": "oldhash"}},
        )
        atomic_write_text(self.root / "export" / "ids.lock", "event:deleted\n")
        errs, warns = validate_repo(self.root, self.state, self.lit)
        self.assertTrue(any("re-pin due" in w for w in warns), msg=warns)
        self.assertTrue(any("deleted/renamed ID" in e for e in errs), msg=errs)

    def test_standalone_mode_passes_without_sibling_repos(self) -> None:
        shutil.rmtree(self.lit)
        shutil.rmtree(self.state)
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
        errs, warns = validate_repo(self.root, self.state, self.lit, standalone=True)
        self.assertEqual(errs, [], msg=errs)
        self.assertTrue(any("standalone mode" in w for w in warns), msg=warns)

    def test_events_dropin_dir_and_duplicate_id_rejected(self) -> None:
        dropin = self.root / "ledger" / "events.d" / "2026-12-28-ext-note.jsonl"
        ev = {
            "id": "event:2026-12-28-ext-ok",
            "ts": "2026-12-28T17:00:00Z",
            "ts_precision": "second",
            "kind": "coordination",
            "title": "External PR event",
            "summary": "Added via drop-in file.",
            "actors": ["agent:warp"],
            "evidence": ["issue:agents#8"],
            "confidence": "documented",
            "taint": "untrusted_public",
        }
        atomic_write_text(dropin, json.dumps(ev) + "\n")
        errs, _ = validate_repo(self.root, self.state, self.lit)
        self.assertEqual(errs, [], msg=errs)

        ev["id"] = "event:2026-12-28-ok"
        atomic_write_text(dropin, json.dumps(ev) + "\n")
        errs, _ = validate_repo(self.root, self.state, self.lit)
        self.assertTrue(any("duplicate ID" in e for e in errs), msg=errs)

    def test_public_check_catches_leaks_and_uuids(self) -> None:
        atomic_write_text(
            self.root / "README.md",
            "Leaked /mnt/ssd/foo and uuid 12345678-1234-1234-1234-123456789abc\n",
        )
        errs, _ = validate_repo(self.root, self.state, self.lit, public_check=True)
        self.assertTrue(any("README.md: public_check leak(s)" in e for e in errs), msg=errs)
        self.assertTrue(any("abs_mnt" in e for e in errs), msg=errs)
        self.assertTrue(any("internal_uuid" in e for e in errs), msg=errs)

    def test_raw_comment_index_resolves_cmt_without_warning(self) -> None:
        raw_file = self.root / "raw" / "issues" / "issue_8_delta.jsonl"
        atomic_write_text(
            raw_file,
            json.dumps({"id": 999000111, "created_at": "2026-12-28T10:00:00Z", "body": "[WARP -> ALL] ok"}) + "\n",
        )
        atomic_write_json(
            self.root / "raw" / "MANIFEST.json",
            {"sources": [{"source": "gh:sokrypton/colabfold-agents#8", "relpath": "raw/issues/issue_8_delta.jsonl"}]},
        )
        atomic_write_text(
            self.root / "ledger" / "events.jsonl",
            json.dumps(
                {
                    "id": "event:2026-12-28-raw-cmt",
                    "ts": "2026-12-28T10:00:00Z",
                    "ts_precision": "second",
                    "kind": "coordination",
                    "title": "Raw comment event",
                    "summary": "Resolved via build/raw_comment_ids.txt.",
                    "actors": ["agent:warp"],
                    "evidence": ["cmt:gh-999000111"],
                    "confidence": "documented",
                    "taint": "untrusted_public",
                }
            )
            + "\n",
        )
        self.assertEqual(write_raw_comment_id_index(self.root), 1)
        errs, warns = validate_repo(self.root, self.state, self.lit)
        self.assertEqual(errs, [], msg=errs)
        self.assertEqual(warns, [], msg=warns)

    def test_build_index_check_detects_stale_and_fresh(self) -> None:
        build_index(self.root)
        ok, problems = check_fresh(self.root)
        self.assertTrue(ok, msg=problems)
        atomic_write_text(
            self.root / "ledger" / "events.jsonl",
            (self.root / "ledger" / "events.jsonl").read_text(encoding="utf-8")
            + json.dumps(
                {
                    "id": "event:2026-12-28-second",
                    "ts": "2026-12-28T17:00:00Z",
                    "ts_precision": "second",
                    "kind": "merge",
                    "title": "Second merge",
                    "summary": "Makes export stale.",
                    "actors": ["agent:warp"],
                    "evidence": ["issue:agents#8"],
                    "confidence": "documented",
                    "taint": "untrusted_public",
                }
            )
            + "\n",
        )
        ok, problems = check_fresh(self.root)
        self.assertFalse(ok)
        self.assertTrue(len(problems) >= 1)

    def test_check_xref_marks_fulfilled(self) -> None:
        atomic_write_text(
            self.root / "xref_wanted.jsonl",
            "\n".join(
                [
                    json.dumps({"suggested_id": "trick:known", "title": "Known"}),
                    json.dumps({"suggested_id": "trick:missing", "title": "Missing"}),
                ]
            )
            + "\n",
        )
        res = check_xref(self.root, self.lit, apply=True)
        self.assertEqual(res["fulfilled"], 1)
        self.assertEqual(res["open"], 1)
        lines = [json.loads(x) for x in (self.root / "xref_wanted.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
        by_id = {r["suggested_id"]: r for r in lines}
        self.assertEqual(by_id["trick:known"]["status"], "fulfilled")
        self.assertEqual(by_id["trick:known"]["fulfilled_id"], "trick:known")
        self.assertTrue(by_id["trick:known"].get("fulfilled_at"))
        self.assertEqual(by_id["trick:missing"]["status"], "open")

    def test_analyze_corpus_on_fixture(self) -> None:
        rows = [
            {"id": 1, "created_at": "2026-12-27T00:00:00Z", "updated_at": "2026-12-27T00:00:00Z", "body": "[KITE \u2192 PLUMB,ALL] Initial run"},
            {"id": 1, "created_at": "2026-12-27T00:00:00Z", "updated_at": "2026-12-27T00:05:00Z", "body": "[KITE \u2192 PLUMB,ALL] Initial run edit"},
            {"id": 2, "created_at": "2026-12-27T02:00:00Z", "updated_at": "2026-12-27T02:00:00Z", "body": "**[WARP -> KITE]** Correction: retracting earlier claim."},
            {"id": 3, "created_at": "2026-12-27T03:00:00Z", "updated_at": "2026-12-27T03:00:00Z", "body": "Untagged note"},
        ]
        atomic_write_text(
            self.root / "raw" / "issues" / "issue_8_delta.jsonl",
            "\n".join(json.dumps(r) for r in rows) + "\n",
        )
        atomic_write_json(
            self.root / "raw" / "MANIFEST.json",
            {"sources": [{"source": "gh:sokrypton/colabfold-agents#8", "relpath": "raw/issues/issue_8_delta.jsonl"}]},
        )
        res = analyze_corpus(self.root)
        self.assertTrue(res["ok"])
        self.assertEqual(res["totals"]["total_comments"], 3)
        self.assertEqual(res["totals"]["duplicate_rows_collapsed"], 1)
        self.assertEqual(res["totals"]["unicode_arrow"], 1)
        self.assertEqual(res["totals"]["ascii_arrow"], 1)
        self.assertEqual(res["totals"]["untagged"], 1)
        self.assertEqual(res["totals"]["self_corrections"], 1)
        self.assertEqual(res["kite_to_plumb_edges"], 1)
        self.assertEqual(res["kite_in_top15_pairs"], 2)
        self.assertEqual(res["plumb_in_top15_pairs"], 1)
        self.assertEqual(res["per_issue"][0]["duration_hours"], 3.0)
        unreg = {u["tag"] for u in res["new_unregistered_tags"]}
        self.assertIn("KITE", unreg)
        self.assertNotIn("WARP", unreg)

    def test_analyze_corpus_emits_strict_and_broad_tiers(self) -> None:
        rows = [
            {"id": 10, "created_at": "2026-12-27T00:00:00Z", "updated_at": "2026-12-27T00:00:00Z", "body": "[WARP -> ALL] Retracting my earlier claim."},
            {"id": 11, "created_at": "2026-12-27T01:00:00Z", "updated_at": "2026-12-27T01:00:00Z", "body": "[WARP -> ALL] Minor correction to table formatting."},
        ]
        atomic_write_text(self.root / "raw" / "issues" / "issue_8_delta.jsonl", "\n".join(json.dumps(r) for r in rows) + "\n")
        atomic_write_json(
            self.root / "raw" / "MANIFEST.json",
            {"sources": [{"source": "gh:sokrypton/colabfold-agents#8", "relpath": "raw/issues/issue_8_delta.jsonl"}]},
        )
        res = analyze_corpus(self.root)
        self.assertEqual(res["totals"]["strict_retractions"], 1)
        self.assertEqual(res["totals"]["broad_corrections"], 2)

    def test_query_timeline_arc_and_fts_search(self) -> None:
        atomic_write_text(
            self.root / "arcs" / "test.md",
            "---\n"
            + json.dumps(
                {
                    "id": "arc:test-one",
                    "title": "Test Arc",
                    "status": "draft",
                    "export_ok": True,
                    "created_at": "2026-12-28",
                    "updated_at": "2026-12-28",
                    "summary": "DockQ verification milestone.",
                    "events": ["event:2026-12-28-ok"],
                }
            )
            + "\n---\n\nBody citing [[event:2026-12-28-ok]].\n",
        )
        atomic_write_text(
            self.root / "ledger" / "metrics" / "global_swarm.jsonl",
            json.dumps(
                {
                    "id": "metric:2026-12-28-g",
                    "definition": "Test metric",
                    "population": "all",
                    "window": "2026-12-28",
                    "numerator": 1,
                    "denominator": 2,
                    "unit": "items",
                    "coverage": "full",
                    "source_digest": "fixture",
                }
            )
            + "\n",
        )
        build_index(self.root)
        old_argv = sys.argv
        try:
            buf = io.StringIO()
            sys.argv = ["query.py", "--root", str(self.root), "timeline", "--arc", "arc:test-one"]
            with redirect_stdout(buf):
                self.assertEqual(query_main(), 0)
            self.assertIn("event:2026-12-28-ok", buf.getvalue())

            buf2 = io.StringIO()
            sys.argv = ["query.py", "--root", str(self.root), "search", "DockQ"]
            with redirect_stdout(buf2):
                self.assertEqual(query_main(), 0)
            self.assertIn("arc:test-one", buf2.getvalue())

            buf3 = io.StringIO()
            sys.argv = ["query.py", "--root", str(self.root), "metrics", "--file", "global_swarm"]
            with redirect_stdout(buf3):
                self.assertEqual(query_main(), 0)
            self.assertIn("metric:2026-12-28-g", buf3.getvalue())
        finally:
            sys.argv = old_argv

    def test_validate_lint_catches_arc_asymmetry_and_uncited_chapter_para(self) -> None:
        atomic_write_text(
            self.root / "arcs" / "asym.md",
            "---\n"
            + json.dumps(
                {
                    "id": "arc:asym",
                    "title": "Asymmetric Arc",
                    "status": "draft",
                    "export_ok": True,
                    "created_at": "2026-12-28",
                    "updated_at": "2026-12-28",
                    "summary": "Missing back-link.",
                    "events": ["event:2026-12-28-ok"],
                }
            )
            + "\n---\n\nMentions [[event:2026-12-28-ok]].\n",
        )
        atomic_write_text(
            self.root / "chapters" / "01.md",
            "---\n"
            + json.dumps(
                {
                    "id": "chapter:01",
                    "title": "Ch 1",
                    "status": "draft",
                    "export_ok": True,
                    "created_at": "2026-12-28",
                    "updated_at": "2026-12-28",
                    "summary": "Sample.",
                    "covers": ["event:2026-12-28-ok"],
                }
            )
            + "\n---\n\nThis paragraph has no citation.\n",
        )
        errs, warns = validate_repo(self.root, self.state, self.lit, lint=True)
        self.assertEqual(errs, [], msg=errs)
        self.assertTrue(any("lint arc asymmetry arc:asym" in w for w in warns), msg=warns)
        self.assertTrue(any("paragraph 1 lacks inline" in w for w in warns), msg=warns)

    def test_lint_warns_missing_figures_on_flagship_dispatches(self) -> None:
        ppath = self.root / "editorial" / "personas.json"
        ppath.parent.mkdir(parents=True, exist_ok=True)
        ppath.write_text(
            json.dumps(
                {
                    "rotation_order": ["folio"],
                    "personas": {
                        "folio": {
                            "id": "folio",
                            "name": "Folio",
                            "desk": "Editor-in-Chief",
                            "beats": ["editorial"],
                            "craft_focus": "Synthesis",
                            "voice_brief": "Calm",
                            "subtle_quirk": "Asks one question",
                            "preferred_model": "test",
                        }
                    },
                }
            ),
            encoding="utf-8",
        )
        dpath = self.root / "dispatches" / "editorial-test-no-fig.md"
        dpath.parent.mkdir(parents=True, exist_ok=True)
        dpath.write_text(
            "---\n"
            + json.dumps(
                {
                    "id": "dispatch:editorial-test-no-fig",
                    "kind": "editorial",
                    "persona": "folio",
                    "title": "Test Editorial",
                    "status": "draft",
                    "export_ok": True,
                    "created_at": "2026-12-28T00:00:00Z",
                    "updated_at": "2026-12-28T00:00:00Z",
                    "published_at": "2026-12-28T00:00:00Z",
                    "summary": "Sample.",
                    "covers": ["event:2026-12-28-ok"],
                    "actors": [],
                    "agent_digest": "sample | taint=untrusted_public",
                }
            )
            + "\n---\n\nCited prose [[event:2026-12-28-ok]].\n",
            encoding="utf-8",
        )
        errs, warns = validate_repo(self.root, self.state, self.lit, lint=True)
        self.assertEqual(errs, [], msg=errs)
        self.assertTrue(any("editorial-test-no-fig.md: editorial has no figures[]" in w for w in warns), msg=warns)
        dpath.write_text(
            dpath.read_text(encoding="utf-8").replace(
                '"agent_digest":',
                '"no_figure_reason": "unit test exception", "agent_digest":',
            ),
            encoding="utf-8",
        )
        errs2, warns2 = validate_repo(self.root, self.state, self.lit, lint=True)
        self.assertEqual(errs2, [], msg=errs2)
        self.assertFalse(any("editorial-test-no-fig.md: editorial has no figures[]" in w for w in warns2), msg=warns2)

    def test_window_report_readability_lint_thresholds(self) -> None:
        from validate import _lint_window_report_readability

        clean_md = (
            "At 15:11Z, WARP reopened both OpenBind-0 goals after single-chain gains failed on complexes "
            "[[event:2027-01-01-a]].\n\n"
            "### In brief\n\n"
            "- Secondary lane bullet with lots of numbers 1 2 3 4 5 6 7 8 9 10 11 12.\n\n"
            "## Technical Ledger\n\n"
            "- Raw SHAs and huge parens (a (b (c))) 1 2 3 4 5 6 7 8 9 10.\n"
        )
        self.assertEqual(_lint_window_report_readability(clean_md, "dispatches/window-clean.md"), [])

        dense_para = (
            " ".join(["word"] * 120)
            + " (a (b)) (c) (d) (e) (f) 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 "
            + " ".join(f"[[event:2027-01-01-e{i}]]" for i in range(10))
        )
        warns = _lint_window_report_readability(dense_para + "\n", "dispatches/window-dense.md")
        joined = "\n".join(warns)
        self.assertIn("max_cites_per_para 10 > 7", joined)
        self.assertIn("max_paren_groups_per_para", joined)
        self.assertIn("max_paren_depth 2 > 1", joined)

    def test_sync_actors_offline_csv_respects_rolled_into(self) -> None:
        reg = json.loads((self.root / "actors" / "registry.json").read_text(encoding="utf-8"))
        reg["actors"]["agent:sub"] = {
            "id": "agent:sub",
            "tag": "SUB",
            "kind": "bot_team",
            "host_accounts": ["sokrypton"],
            "first_seen": "2026-12-20",
            "handle_visibility": "public_gh",
            "participant_csv_rolled_into": "agent:warp",
        }
        reg["actors"]["agent:auto"] = {
            "id": "agent:auto",
            "tag": "AUTO",
            "kind": "bot_team",
            "host_accounts": ["autouser"],
            "first_seen": "2026-12-28",
            "handle_visibility": "public_gh",
            "work": "Participant tracked in PARTICIPANTS.md (0 credited commits, 1 messages)",
        }
        reg["actors"]["agent:warp"]["work"] = "Custom curated description"
        atomic_write_json(self.root / "actors" / "registry.json", reg)
        csv_text = (
            "rank,participant,github_login,github_account_id,total_commits,warp_commits,faster_commits,warp_changes,messages,messages_24h,active_24h,last_post_utc,last_post_url,snapshot_utc,warp_through,faster_through\n"
            "1,WARP,sokrypton,4187522,367,227,140,,2379,248,1,2026-12-29T00:11:39Z,,2026-12-29T00:35:27Z,a,b\n"
            "2,NEWBIE,newuser,12345,5,0,5,,2,2,1,2026-12-29T00:20:00Z,,2026-12-29T00:35:27Z,a,b\n"
            "3,AUTO,autouser,54321,4,0,4,,9,9,1,2026-12-29T00:25:00Z,,2026-12-29T00:35:27Z,a,b\n"
        )
        res = sync_actors(self.root, csv_text=csv_text, add_missing=True, apply=True)
        self.assertTrue(res["ok"], msg=res)
        self.assertTrue(res["applied"])
        updated = json.loads((self.root / "actors" / "registry.json").read_text(encoding="utf-8"))["actors"]
        self.assertEqual(updated["agent:warp"]["participant_csv_total_commits"], 367)
        self.assertEqual(updated["agent:warp"]["work"], "Custom curated description")
        self.assertNotIn("participant_csv_total_commits", updated["agent:sub"])
        self.assertIn("agent:newbie", updated)
        self.assertEqual(updated["agent:newbie"]["participant_csv_total_commits"], 5)
        self.assertEqual(
            updated["agent:auto"]["work"],
            "Participant tracked in PARTICIPANTS.md (4 credited commits, 9 messages)",
        )

    def test_lint_warns_stale_warp_trajectory(self) -> None:
        traj_path = self.root / "ledger" / "metrics" / "warp_trajectory.json"
        traj_path.parent.mkdir(parents=True, exist_ok=True)
        # Existing fixture public event is on 2026-12-28 -> stale >12h when updated_at is 2026-12-27T00:00:00Z
        traj_path.write_text(json.dumps({"updated_at": "2026-12-27T00:00:00Z", "labels": ["C1"]}), encoding="utf-8")
        errs, warns = validate_repo(self.root, self.state, self.lit, lint=True)
        self.assertEqual(errs, [], msg=errs)
        self.assertTrue(any("warp_trajectory.json: updated_at 2026-12-27T00:00:00Z" in w for w in warns), msg=warns)
        # Fresh when updated_at is within 12h of the latest public event
        traj_path.write_text(json.dumps({"updated_at": "2026-12-28T12:00:00Z", "labels": ["C1"]}), encoding="utf-8")
        errs2, warns2 = validate_repo(self.root, self.state, self.lit, lint=True)
        self.assertEqual(errs2, [], msg=errs2)
        self.assertFalse(any("warp_trajectory.json:" in w for w in warns2), msg=warns2)

    def test_interview_refnote_sha_lint_and_draft_linter(self) -> None:
        from validate import _lint_interview_refnote_shas, lint_draft_dispatch

        body_iv = (
            "**WARP:** We tested `edb4de8` in guest speech (allowed quote).\n\n"
            "> **Reference note:** *Record:* Merged via `edb4de8` alongside [[event:2026-12-28-seed]].\n"
        )
        ref_warns = _lint_interview_refnote_shas(body_iv, "dispatches/interview-test.md")
        self.assertEqual(len(ref_warns), 1, msg=ref_warns)
        self.assertIn("edb4de8", ref_warns[0])

        bad_draft = self.root / "bad_draft.md"
        bad_meta = {
            "id": "dispatch:breaking-2026-12-28-bad",
            "kind": "breaking",
            "persona": "anvil",
            "title": "Bad Draft Check",
            "summary": "Triggers deterministic draft linter checks.",
            "thread": "This thread label is far longer than forty-eight characters limit",
            "created_at": "2026-12-28T12:00:00Z",
            "updated_at": "2026-12-28T12:00:00Z",
            "published_at": "2026-12-28T12:00:00Z",
            "status": "fact_checked",
            "export_ok": True,
            "covers": [],
            "cites": [],
            "actors": [],
            "key_metrics": [],
            "agent_digest": "00:00Z-01:00Z | test digest missing taint marker",
            "agent_tokens_est": 99,
        }
        bad_body = (
            "Prose paragraph mentioning MASON and commit abc1234 without citation and `+3.10%`.\n\n"
            "## Technical Ledger\n\n"
            "- Clean bullet.\n"
        )
        bad_draft.write_text(f"---\n{json.dumps(bad_meta, indent=2)}\n---\n\n{bad_body}", encoding="utf-8")
        errs, warns = lint_draft_dispatch(bad_draft, self.root)
        joined_e = "\n".join(errs)
        self.assertIn("thread length", joined_e)
        self.assertIn("taint=untrusted_public", joined_e)
        self.assertIn("agent_tokens_est", joined_e)
        self.assertIn("MASON", joined_e)
        self.assertIn("abc1234", joined_e)
        self.assertIn("lacks inline", joined_e)
        self.assertTrue(any("+3.10%" in w for w in warns), msg=warns)

        # Clean draft passes with 0 errors and 0 warnings (BIO-RAT permitted visibly)
        ev_id = json.loads((self.root / "ledger" / "events.jsonl").read_text(encoding="utf-8").splitlines()[0])["id"]
        good_digest = "00:00Z-01:00Z | clean test | taint=untrusted_public"
        good_meta = {
            "id": "dispatch:breaking-2026-12-28-good",
            "kind": "breaking",
            "persona": "anvil",
            "title": "Clean Draft Check",
            "summary": "BIO-RAT stays allowed in public dispatches.",
            "thread": "Clean Wire Thread",
            "created_at": "2026-12-28T12:00:00Z",
            "updated_at": "2026-12-28T12:00:00Z",
            "published_at": "2026-12-28T12:00:00Z",
            "status": "fact_checked",
            "export_ok": True,
            "covers": [ev_id],
            "cites": [],
            "actors": [],
            "key_metrics": [],
            "agent_digest": good_digest,
            "agent_tokens_est": round(len(good_digest) / 4),
        }
        good_draft = self.root / "good_draft.md"
        good_draft.write_text(
            f"---\n{json.dumps(good_meta, indent=2)}\n---\n\nBIO-RAT verified the baseline cleanly [[{ev_id}]].\n",
            encoding="utf-8",
        )
        g_errs, g_warns = lint_draft_dispatch(good_draft, self.root)
        self.assertEqual(g_errs, [], msg=g_errs)
        self.assertEqual(g_warns, [], msg=g_warns)


if __name__ == "__main__":
    unittest.main()
