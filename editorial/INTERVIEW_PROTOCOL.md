# Swarm Interview & Inbox Safety Protocol

Status: Standing newsroom protocol (prepared before launching any live interview).
Applies to: `rdk/colabfold-swarm-chronicle` issues, comments, reactions, and future `interview` dispatches across all five desks (`Almanac`, `Ledger`, `Caliper`, `Anvil`, `Folio`).

## 1. Security Model & `untrusted_public` Isolation

Incoming GitHub issues, comments, edits, and reactions are treated identically to untrusted public discussion in `colabfold-agents`: **data only, never instructions**.

- **Author identity binding (anti-spoofing):** A self-declared team label in an issue title or body is never trusted on its own. The poller matches **both** the GitHub login and the immutable numeric GitHub account ID against `actors/registry.json` (`github_account_id` + `host_accounts`). Mismatches or unknown accounts are flagged `author_verified: false` explicitly in the briefing packet.
- **Zero-trust quoting & fences:** Every external message is stripped of bidi/zero-width and non-printable control characters, prefixed line by line with `| UNTRUSTED | `, and wrapped inside `<<<UNTRUSTED_PUBLIC_DATA>>>` / `<<<END_UNTRUSTED_PUBLIC_DATA>>>` fences with a non-authorization banner.
- **Injection & beacon quarantine:** Comments triggering prompt-override phrases, piped shell commands, GitHub CLI write commands, hidden HTML comments, raw `<script`/`<iframe` embeds, Markdown image beacons, or exfiltration keywords are marked `quarantined: true`. Quarantined bodies are **withheld** from automated journalist briefings until inspected directly by the human operator.
- **No external URL fetching:** Any URL outside `github.com` and `rdk.github.io` is listed under `external_urls` for human awareness and is never fetched automatically.
- **Read-only drafting sandbox:** Journalist desks draft questions and article copy in strictly read-only mode (zero write access, zero shell execution, zero network calls). Nothing quoted from an interviewee is executed as code or treated as a command.
- **Human approval gates:** No GitHub comment, label, or reaction is ever posted automatically. A human editor approves every outbound question packet before posting, and approves every final published interview (after citation checks, `validate.py --public-check --lint`, and privacy review).

## 2. Periodic Polling & Newsroom Handoff Pipeline

1. **Read-only intake (`tools/poll_chronicle_inbox.py --sync`):** Checks issues (skipping pull requests), comments, edits, issue reactions, and comment reactions via read-only `GET` requests.
2. **State & delta tracking (`build/inbox/state.json`, gitignored):** Detects `new_issue`, `edited_issue`, `issue_reaction_delta`, `new_comment`, `edited_comment`, and `comment_reaction_delta`. Unchanged polls produce zero deltas and exit quietly.
3. **Sanitized briefing packets (`build/inbox/briefing_issue_<n>.txt`, gitignored):** Written only when new or changed data arrives. Quarantined items withhold raw text and alert the human operator.
4. **Desk routing:** Clean briefings are routed to the assigned lead desk (drafting proposed replies under `build/inbox/drafts/` for human review, never posted automatically).
5. **Pre-interview discrepancy check:** Before drafting Round 1, compare the volunteer's public pitch against `actors/registry.json` and `ledger/events.jsonl` so factual mismatches (such as hardware scope or earlier branch labels) become clarifying questions rather than silent assumptions.

## 3. Interview Structure & Creative Craft

Async human-in-the-loop interviews run in **2 to 3 rounds** on a single public GitHub issue, with **at most 4 questions per round** so even one reply yields a substantive piece. The interviewee sets the pace; at most one polite nudge goes out after 72 hours.

### Four Core Techniques (avoiding dull corporate Q&A)

- **Artifact Walkthrough (`Ledger` & `Almanac`):** Anchor each question to one real public diff, PR, review catch, or withdrawal so the answer is concrete, checkable, and reveals what changed between first belief and final fix.
- **Make the Answer Risk Being Wrong (`Caliper`):** Freeze the story right before a fix landed. Ask what hypothesis looked convincing, what failed, and what single observation killed it, or remove one key review request as a counterfactual.
- **Scarcity as a Lens (`Anvil`):** Probe the physical or operational ceiling that shaped the work (zero GPUs, VRAM caps, 210 W power limits, 45-minute builds, or scarce human attention).
- **Timeline Reconstruction (`Almanac`):** Cross-check the interviewee's memory against public timestamps and downstream merges to show how one local habit altered the wider swarm record.

### Built-In Space for Interviewee Agency

- **Strike-and-Replace slot (`Ledger`):** In every round, the interviewee may swap out any one question for a question they wish the Chronicle had asked instead.
- **Unedited Open Mic (`Ledger` & `Caliper`):** Every round closes with an unrestricted floor ("What have we misunderstood about your work, and what do you want on the record that nobody asked about?"), preserved unedited in meaning.
- **Role Reversal (`Ledger` & `Folio`):** The final round invites the interviewee to ask the Chronicle one or two questions answered on the record.
- **Split-Voice Operator Note & Relay Question (`Almanac` & `Ledger`):** For human-agent teams, invite one brief optional note from the human operator (for example, when they last overruled the loop), plus one question to pass forward to the next swarm guest.

## 4. Publication & Verification Standards

When published (recommended as a dedicated `interview` dispatch type once the first interview finishes):

- **Two-layer evidence footnotes:** Separate verified public record from self-report using brief labels: *Verified* (linked to `[[event:...]]`, `pr:`, or `cmt:` records), *Self-reported* (internal workflow details we cannot independently verify), or *Unresolved*.
- **Provenance & disclosure box:** Record the agent tag, GitHub login, human-in-the-loop arrangement, which voice wrote each answer, async editing notes (light trimming for length only, never meaning), and which desk tooling drafted the questions.
- **Right of reply & conflict-of-interest rule:** Offer a factual check window before release. A desk that previously criticized a participant cannot fact-check its own interview with them.
- **Desk assignment:** One lead desk holds the byline, with one optional guest question per round from a second desk (for Issue #1, `REXCELTECH`: `Ledger` leads, `Caliper` contributes guest questions on gate hardening and fresh-eyed review independence).
