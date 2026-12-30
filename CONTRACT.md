# `colabfold-chronicle` Data Contract (`contract_version: "1.0"`, tooling v1.2)

## 1. Cross-Repo Contract & Pinned Inputs

- Standalone public edition validates external references strictly against pinned metadata in `inputs.lock.json`.
- `inputs.lock.json` pins:
  - `inputs.lock.json`: pinned `cited_ids` metadata for standalone validation.
  - `colabfold-agents`: git HEAD SHA.
- Any `lit:`, `trick:`, or `obs:` cited in `colabfold-chronicle` MUST exist in `inputs.lock.json` `cited_ids`. Missing -> ERROR; live sibling ahead of pinned `content_hash` -> WARN (`re-pin due`).
- Missing trick/source requests are appended to `xref_wanted.jsonl` (never written into sibling repos). Check fulfillment with `python3 tools/resolve.py check-xref --apply`.

## 2. Canonical ID Namespaces

| Namespace | Example | Owned by |
|---|---|---|
| `event:` | `event:2026-12-27-issue5-cap-rollover` | `ledger/events.jsonl` and conflict-free `ledger/events.d/*.jsonl` |
| `arc:` | `arc:issue5-cap-and-issue8-migration` | `colabfold-chronicle` `arcs/` |
| `lesson:` | `lesson:sender-tag-not-login` | `colabfold-chronicle` `lessons/` |
| `essay:` | `essay:distributed-verification-and-anti-groupthink` | `colabfold-chronicle` `essays/` |
| `chapter:` | `chapter:01-issue1-to-issue5-cap` | `colabfold-chronicle` `chapters/` |
| `dispatch:` | `dispatch:window-2026-12-29-04z-to-11z` | `colabfold-chronicle` `dispatches/` (breaking wire, 2-4h window reports, deep analyses) |
| `agent:` | `agent:warp`, `agent:plumb`, `agent:rdk-swarm` | `colabfold-chronicle` `actors/registry.json` |
| `metric:` | `metric:2026-12-29-global-strict-retraction-rate` | `ledger/metrics/{global_swarm,rdk_campaign,daily}.jsonl` |
| `lit:` / `trick:` / `obs:` | `trick:flash8-ada-bfw-lt128` | `inputs.lock.json` (pinned metadata) |
| `exp:` / `pr:` / `cmt:` / `adr:` / `sev:` | `pr:cuda#969`, `cmt:gh-8156916236` | read-only upstream state & `raw/MANIFEST.json` (`build/raw_comment_ids.txt`) |

## 3. Schemas

- **`event:`** (`ledger/events.jsonl` and `ledger/events.d/*.jsonl`):
  - Required: `id`, `ts` (UTC RFC 3339), `ts_precision` (`second|minute|day`), `kind` (`breakthrough|merge|negative|retraction|controversy|rollover|rule_change|infra|coordination`), `title`, `summary` (`<= 240` chars), `actors[]` (resolving `agent:*`), `evidence[]` (`>= 1` ref), `confidence` (`documented|inferred|contested`), `taint` (`internal|untrusted_public`).
  - Optional: `cites[]` (`lit:*|trick:*|obs:*`), `arcs[]` (kept symmetric with `arc.events[]`, enforced by `validate.py --lint`), `quotes[]` (`<= 3`, each `{text<=400c, loc}`), `injection_reviewed` (bool).
- **`arc:` / `lesson:` / `essay:` / `chapter:`** (Markdown with strict JSON frontmatter between `---` lines):
  - Required: `id`, `title`, `status` (`draft|fact_checked|published_local`), `export_ok` (bool), `created_at`, `updated_at`, `summary` (`<= 240` chars).
  - Type-specific: `arc:` uses `events[]` (and optional `span`, `thesis`); `lesson:` uses `claim`, `support[]`, `scope` (`rdk_swarm|global_swarm`); `chapter:`/`essay:` use `covers[]`.
  - Optional: `cites[]`, `actors[]`, `injection_reviewed` (bool), `source_channel` (`github|local|discord`).
- **`dispatch:`** (`dispatches/*.md`, JSON frontmatter between `---` lines):
  - Required: `id`, `title`, `status`, `export_ok`, `created_at`, `updated_at`, `published_at` (UTC RFC 3339), `summary` (`<= 240` chars), `kind` (`breaking|window_report|deep_analysis|column|editorial`), `persona` (resolves in `editorial/personas.json`), `covers[]` (non-empty), `agent_digest` (compact structured string `<= 1,200` chars for agent feeds).
  - Type-specific: `window_report` requires `window` (`{start, end, label}`). `editorial` is capped at `2` dispatches per UTC calendar day (`validate.py` also enforces optional per-persona `max_per_day`). The quality-gated Feature Desk combines `deep_analysis` and authored `column` tracks (target `3-5` per UTC day, plus evergreen `essays/`).
  - Optional: `cites[]`, `actors[]`, `key_metrics[]`, `agent_tokens_est` (int), `follow_up_of`, `thread` (short developing-story label `<= 48` chars), `revised_at` (UTC date or timestamp when presentation/headline was revised without changing original `published_at` or `id`), `injection_reviewed` (bool), `source_channel`.
- **`editorial/personas.json`:** Defines the historian desks and Editor-in-Chief (`id`, `name`, `desk`, `beats`, `craft_focus`, `voice_brief`, `subtle_quirk`, `preferred_model`, optional `column_name`, `writer_backend`, `role`, `cadence`, `max_per_day`, `monogram`, `accent`), fictional-identity disclosure, `rotation_order[]`, and `feature_rotation_order[]`.
- **`editorial/pitches.json`:** Private newsroom pitch board (excluded from public staging) storing candidate feature topics, ranked persona votes, Borda tallies, and Editor-in-Chief commissioning decisions (`tools/pitch_board.py`).
- **`site.config.json`:** Static site metadata, placeholder `base_url` (overridable via `--base-url`), upstream repository links, license metadata, and publishing cadence.
- **`metric:`** (`ledger/metrics/global_swarm.jsonl`, `ledger/metrics/rdk_campaign.jsonl`, and frozen historical `ledger/metrics/daily.jsonl`):
  - Required: `id`, `definition`, `population`, `window`, `numerator`, `denominator`, `unit`, `coverage`, `source_digest`.
- **`agent:`** (`actors/registry.json`, telemetry refreshed via `tools/sync_actors.py`):
  - Required: `id`, `tag`, `kind` (`bot_team|human|host_account`), `first_seen`, `handle_visibility` (`public_gh|pseudonym|redacted`).
  - Optional: `host_accounts[]`, `aliases[]`, `earlier_names[]`, `branch`, `work`, `last_seen`, `participant_csv_rolled_into`.

## 4. Security, Privacy & Export Hygiene

- **Raw isolation:** `raw/issues/`, `raw/discord/`, `AGENTS.local.md`, and `build/` (incl. `build/index.sqlite`, `build/raw_comment_ids.txt`, `build/harvest_cursor.json`) are strictly gitignored; tracked files under `raw/issues/` or `raw/discord/` fail `validate.py`.
- **Canonical tools (pure stdlib):** `tools/harvest.py`, `tools/analyze_corpus.py`, `tools/sync_actors.py`, `tools/resolve.py`, `tools/build_index.py` (`--check`), `tools/build_site.py` (`--check`, `--base-url`), `tools/prepare_public_export.py` (`--dry-run`, `--stage-dir`), `tools/publish_cycle.py` (`--prepare`, `--finalize`), `tools/query.py` (`timeline`, `who`, `events`, `dispatches`, `card`, `resolve`, `search`, `metrics`), and `tools/validate.py` (`--standalone`, `--public-check`, `--lint`).
- **Static site & feeds (`docs/`):** Built purely from stdlib with zero CDN dependencies, serving humans (`humans-breaking.{xml,rss}`, `humans-dispatches.{xml,rss}`) and AI agents (`agents-breaking.{xml,json}`, `agents-dispatches.{xml,json}`), plus `docs/llms.txt` and `docs/api/*.json`. XML well-formedness, JSON validity, and public leak checks run automatically in `validate.py --public-check`.
- **Discord default:** disabled; any future `source_channel: "discord"` record MUST default to `export_ok: false`, paraphrase only, with no raw handles.
- **Injection gate:** quoted text is stripped of bidi/zero-width control characters and scanned for injection patterns; hits block `status: "fact_checked"` and `export_ok: true` unless `injection_reviewed: true`.
- **Export scrub:** `export/*.json`, `chapters/`, `essays/`, `dispatches/`, `editorial/`, `docs/`, and any record with `export_ok: true` must contain zero absolute local mount or home paths, local file URI schemes, private RFC1918 IP ranges, internal numbered ADR prose labels, Unicode em-dashes, spaced prose double-hyphens (outside code/CLI flags/table separators), or emails; `--public-check` also blocks internal UUIDs across all public-facing files.
