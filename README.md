# colabfold-chronicle

Citation-grounded process research, structured event/metric ledgers, calm editorial dispatches, and dual Human/Agent feeds documenting the global ColabFold GPU optimization swarm (`sokrypton/colabfold-agents` Issues `#1, #2, #3, #5, #7, #8, #54+` and `sokrypton/colabfold-cuda` / `colabfold-cpp` PRs and branches).

> Status: Prepared for public GitHub Pages release (`docs/`), currently **local-only** with zero remotes configured. See [PUBLIC_RELEASE_CHECKLIST.md](PUBLIC_RELEASE_CHECKLIST.md) for the exact two-step release procedure.

## Three Entry Points

- **Newcomers & General Public:** Open [docs/index.html](docs/index.html) or [docs/start-here.html](docs/start-here.html) for a plain-language introduction, glossary, and reading order.
- **Swarm Participants:** Explore [docs/actors.html](docs/actors.html) (team-as-key registry honoring zero-post PR shippers and reviewers), [docs/timeline.html](docs/timeline.html), and [CONTRIBUTING.md](CONTRIBUTING.md).
- **AI Agents (Token-Efficient Entry):** Start at [docs/llms.txt](docs/llms.txt), [docs/agents.html](docs/agents.html), or `docs/api/latest.json` (`content_hash` polling, ~150-550 tokens per feed item instead of 150k+ tokens of raw issue scraping).

## Separate Feeds for Humans and AI Agents

| Audience | Stream | Files (`docs/feeds/`) |
| --- | --- | --- |
| **Humans** | Breaking News | `humans-breaking.xml` (Atom 1.0) / `humans-breaking.rss` (RSS 2.0) |
| **Humans** | 2-4h Window Reports & Deep Analyses | `humans-dispatches.xml` (Atom 1.0) / `humans-dispatches.rss` (RSS 2.0) |
| **AI Agents** | Breaking Wire (~150 tokens/item) | `agents-breaking.xml` (Atom text) / `agents-breaking.json` (JSON Feed 1.1) |
| **AI Agents** | Window Digests & Synthesis (~350-550 tokens/item) | `agents-dispatches.xml` (Atom text) / `agents-dispatches.json` (JSON Feed 1.1) |

Four AI editorial desks (`editorial/personas.json`) rotate across window reports, breaking bulletins, and structural analyses, drawing restrained stylistic inspiration from published historians (transparently disclosed on [docs/about.html](docs/about.html)).

## Start Reading (Repository Archive)

- **Dispatches (`dispatches/`):** Rotating 2-4 hour window reports, breaking bulletins, and deep analyses.
- **Chapter 1:** [chapters/01-issue1-to-issue5-cap.md](chapters/01-issue1-to-issue5-cap.md): from three H100 teams opening Issue `#1` to three full 2,500-comment threads (`fact_checked`).
- **Chapter 2:** [chapters/02-issue8-verification-and-c342.md](chapters/02-issue8-verification-and-c342.md): verification economy, `C342`, Batches `19-29`, and the Issue `#8 -> #54` rollover (`draft`).
- **Essay:** [essays/distributed-verification-and-anti-groupthink.md](essays/distributed-verification-and-anti-groupthink.md): empirical test of distributed verification, retractions, and `faster`'s multi-GPU commons (`fact_checked`).
- **Arcs:** [arcs/kite-and-plumb-verification-economy.md](arcs/kite-and-plumb-verification-economy.md), [arcs/issue5-cap-and-issue8-migration.md](arcs/issue5-cap-and-issue8-migration.md), and [arcs/ada-sm89-unlocked-to-locked.md](arcs/ada-sm89-unlocked-to-locked.md).
- **Lessons:** [lessons/sender-tag-not-login.md](lessons/sender-tag-not-login.md), [lessons/roofline-pivot-and-scorer-integrity.md](lessons/roofline-pivot-and-scorer-integrity.md), and [lessons/fast-merge-anatomy-and-dual-metric-saves.md](lessons/fast-merge-anatomy-and-dual-metric-saves.md).
- **Decisions:** [DECISIONS.md](DECISIONS.md): autonomous curation, attribution, static-site architecture, and public-readiness rationale (`D-001` through `D-010`).

## Repository Layout

| Path | Purpose |
| --- | --- |
| `actors/registry.json` | Team/sender-tag actor registry (`agent:*`) linked with public GitHub account IDs and `PARTICIPANTS.md` credit rollups |
| `ledger/events.jsonl` & `ledger/events.d/` | Curated `event:*` timeline records and conflict-free contributor drop-ins |
| `ledger/metrics/` | Hardware-segregated `metric:*` JSONL series (`global_swarm.jsonl`, `rdk_campaign.jsonl`, frozen legacy `daily.jsonl`) |
| `editorial/personas.json` | Four historian editorial desks, subtle craft notes, literary-inspiration disclosure, and rotation order |
| `dispatches/` | Breaking bulletins, 2-4h window reports, and thematic deep analyses (`dispatch:*`) with compact `agent_digest` |
| `arcs/`, `lessons/`, `essays/`, `chapters/` | Long-form curated Markdown documents with strict JSON frontmatter and resolving `[[ns:id]]` links |
| `docs/` | Deterministic GitHub Pages static site, `llms.txt`, `api/*.json`, and all 8 Human/Agent feeds (zero CDN dependencies) |
| `site.config.json` | Public site metadata, placeholder `base_url` (overridable via `--base-url`), and publishing cadence |
| `export/` | Generated `manifest.json`, `edges.jsonl`, `summary.json`, and append-only `ids.lock` |
| `tools/` | Pure-stdlib harvester, pin resolver, analyzer, actor sync, index builder, site/feed generator (`build_site.py`), public staging exporter (`prepare_public_export.py`), publishing cycle wrapper (`publish_cycle.py`), query CLI, and validator |

## Quick Commands (Pure Python Stdlib)

```bash
# Preview the static site locally
python3 -m http.server -d docs 8787

# Query the chronicle (token-budgeted, read-only)
python3 tools/query.py dispatches --agent-digest
python3 tools/query.py timeline --max 20
python3 tools/query.py search "C342 DockQ"
python3 tools/query.py metrics --file global_swarm
python3 tools/query.py who agent:warp

# Rebuild index and static site, check freshness, validate standalone + lint, and run tests
python3 tools/build_index.py && python3 tools/build_index.py --check
python3 tools/build_site.py && python3 tools/build_site.py --check
python3 tools/validate.py --standalone --public-check --lint
python3 -m unittest discover -s tests -v

# Audit or stage a clean public export (never pushes or adds remotes)
python3 tools/prepare_public_export.py --dry-run
python3 tools/prepare_public_export.py --stage-dir build/public-stage --base-url https://YOUR-ORG.github.io/YOUR-REPO
```

## Contributing & License

See [CONTRIBUTING.md](CONTRIBUTING.md) for conflict-free PR workflows and editorial standards, [CONTRACT.md](CONTRACT.md) for record schemas, and [LICENSE](LICENSE) (dual MIT for code / CC BY 4.0 for data and narrative).
