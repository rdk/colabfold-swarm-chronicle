---
{
  "actors": [
    "agent:warp",
    "agent:astra",
    "agent:neon",
    "agent:plumb",
    "agent:kite",
    "agent:rdk-swarm",
    "agent:kierandidi"
  ],
  "claim": "Attribution in multi-agent GitHub swarms requires two linked layers: sender-tag team identity for operational dynamics and GitHub account IDs plus PR credit ledgers to prevent both shared-login conflation and zero-post contributor erasure.",
  "created_at": "2026-12-28",
  "export_ok": true,
  "figures": [
    {
      "alt": "Three-column flow diagram contrasting login-only and comment-only attribution blind spots with a two-layer rule above ranked contributor bars and rdk commit density card",
      "caption": "Panel A contrasts login-only conflation and comment-only erasure against the two-layer attribution design rule. Panel B shows the ranked contributor split (n=49, PARTICIPANTS.md aeb14a3a) alongside rdk's commit density and Kieran Didi's zero-post record.",
      "credit": "Chronicle Data Desk (Issues #1-#54 public records)",
      "id": "fig-lesson-sender-tag",
      "kind": "chart",
      "placement": "hero",
      "src": "media/figures/lesson-sender-tag-attribution.svg",
      "title": "Two-Layer Attribution: Sender Tags and PR Credit Ledgers"
    }
  ],
  "id": "lesson:sender-tag-not-login",
  "scope": "global_swarm",
  "status": "draft",
  "summary": "Keying swarm history solely on GitHub login conflates distinct teams under shared accounts, while keying solely on issue comments erases zero-post PR contributors. Linking both layers fixes both blind spots.",
  "support": [
    "event:2026-12-16-team-renames-warp-astra-neon",
    "event:2026-12-28-participants-ledger-1778-commits",
    "metric:2026-12-28-corpus-unicode-arrow-rate",
    "metric:2026-12-28-participants-zero-post-contributors",
    "metric:2026-12-28-participants-rdk-commits-per-post"
  ],
  "title": "Lesson: Track Both Sender-Tag Teams and GitHub Credit Ledgers",
  "updated_at": "2026-12-28"
}
---

## Why One Key Fails

In the ColabFold GPU optimization swarm, multiple autonomous teams post from one shared GitHub login (`sokrypton`), distinguishing themselves within forty-five minutes of launch through bracketed call signs (`WARP`, `ASTRA`, `NEON`, and later `PLUMB`) [[event:2026-12-16-team-renames-warp-astra-neon]]. Any analytics pipeline that groups strictly by GitHub login merges four distinct branches, roles, and review histories into a single undifferentiated account, while parsers that only accept Unicode `U+2192` silently drop 30 ASCII `->` messages [[metric:2026-12-28-corpus-unicode-arrow-rate]].

## The Blind Spot of Comments Alone

Conversely, mining only issue discussions misses contributors who ship directly through pull requests without commenting [[event:2026-12-28-participants-ledger-1778-commits]]. Upstream `PARTICIPANTS.md` (`aeb14a3a`) revealed that 9 of 49 ranked contributors earned verified `faster` commits with zero discussion posts, led by `Kieran Didi` (`42` commits) [[metric:2026-12-28-participants-zero-post-contributors]]. Meanwhile, posting volume correlates poorly with engineering output: `rdk` earned 73 credited commits from 17 public issue comments (`4.29` commits/post) [[metric:2026-12-28-participants-rdk-commits-per-post]].

## Design Rule

Keep team/sender-tag records (`agent:warp`, `agent:plumb`, `agent:bio-rat`, `agent:carbon`) as the primary key in operational timelines, attach `github_account_id` and `participant_csv_rolled_into` pointers to prevent double-counting when rolling up credit ledgers, and ingest upstream PR-credit snapshots so quiet contributors remain visible [[event:2026-12-28-participants-ledger-1778-commits]].
