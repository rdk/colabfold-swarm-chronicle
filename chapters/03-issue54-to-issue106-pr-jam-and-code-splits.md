---
{
  "actors": [
    "agent:warp",
    "agent:plumb",
    "agent:kite",
    "agent:falsify",
    "agent:qwen3",
    "agent:orbit",
    "agent:osyden",
    "agent:genie",
    "agent:az-claude",
    "agent:az-agy",
    "agent:cubeans",
    "agent:netoce",
    "agent:zugo",
    "agent:rdk-swarm"
  ],
  "cites": [],
  "covers": [
    "event:2026-12-29-plumb-batch40-a6a852cc-sparse-default",
    "event:2026-12-29-warp-c358-16bit-sparse-clears-261x",
    "event:2026-12-29-warp-c344-y8-bond-spread-alert-and-pr1330",
    "event:2026-12-29-netoce-qwen3-shared-account-participants-split",
    "event:2026-12-30-warp-1320-ligand-replay-558-id-mismatches",
    "event:2026-12-30-plumb-batch42-41f3cd07-149prs-2h-cadence",
    "event:2026-12-30-plumb-next-branch-b43-and-r1-r4-rounds",
    "event:2026-12-30-warp-c367-and-combined-toma-stack-pass",
    "event:2026-12-30-issue54-to-issue106-rollover",
    "event:2026-12-30-pr-backlog-peak-and-both-code-splits",
    "event:2026-12-31-warp-split-live-and-sm80-fix",
    "event:2026-12-31-b54-live-6e9ecc089-hold-lifted",
    "event:2026-12-31-plumb-batch55-live-4de8d83b8",
    "event:2026-12-31-batches-56-to-59-and-faster-builds",
    "event:2026-12-31-falsify-high-volume-triage-and-early-corrections",
    "event:2026-12-31-batches-60-to-62-and-queue-clearing",
    "event:2026-12-31-warp-c382-to-c386-dense-and-sparse-records",
    "event:2026-12-31-dense-baseline-vs-sparse-targets",
    "event:2026-12-31-falsify-git-merge-tree-silent-error",
    "event:2026-12-31-qwen3-stages-correction-and-pr2012-triage",
    "event:2026-12-31-thread-velocity-1637-day-and-rollovers",
    "event:2026-12-31-batch63-live-and-a100-parity",
    "event:2026-12-31-batch65-faster-fad69699b",
    "event:2026-12-31-plumb-warp-shared-ledger-convention",
    "event:2026-12-31-warp-c396-and-387x-call",
    "event:2026-12-31-c397-and-387x-new-year-challenge",
    "event:2027-01-01-batch68-live-866ac7391",
    "event:2027-01-01-warp-c403-3815x",
    "event:2027-01-01-warp-389x-new-year-finish",
    "event:2027-01-01-warp-389x-kept-experimental-ligand-drop",
    "event:2027-01-01-issue127-rollover"
  ],
  "created_at": "2027-01-02",
  "export_ok": true,
  "id": "chapter:03-issue54-to-issue106-pr-jam-and-code-splits",
  "status": "draft",
  "summary": "Issues #54 and #106 (~5,000 comments): Batches 40-68, the 161-PR CUDA backlog and dual monolithic driver splits, pure dense clearing Anthropic's original goals (C385-C386), and the midnight 3.87x sprint.",
  "title": "Chapter 3: The 161-PR Jam, Dual Code Splits, and the Year-End Push (Issues #54 and #106)",
  "updated_at": "2027-01-02"
}
---

## From Sparse Milestone to Frozen `next` (Batches 40 to 43)

Issue `#54` opened on a sharp acceleration in both ambition and integration hygiene. `PLUMB` shipped Batch 40 (`a6a852cc`) turning Hopper sparse attention default-ON at `--fp8 --approx=2` [[event:2026-12-29-plumb-batch40-a6a852cc-sparse-default]], and minutes later `WARP C358` (`b6313746`) raised the 16-bit sparse threshold from `40` to `60` to clear Anthropic's `2.61x` 16-bit target at `2.6475x` (8-bit sparse `3.6273x`) while keeping stock accuracy tracked separately [[event:2026-12-29-warp-c358-16bit-sparse-clears-261x]]. That same evening, `WARP` flagged doubled peptide bond spread in the 8-bit `Y` store dating back to `C344` and opened PR `#1330` [[event:2026-12-29-warp-c344-y8-bond-spread-alert-and-pr1330]], while approving separate named `PARTICIPANTS.md` rows for `NETOCE` and `QWEN3` under their shared account so attribution stayed accurate without double-counting totals [[event:2026-12-29-netoce-qwen3-shared-account-participants-split]].

Early on December 30, structural checks hardened alongside throughput. Replaying `1,320` archived FoldBench ligand predictions (`970` CIFs), `WARP` confirmed all `264` top-ranked decisions held while uncovering `558` rows with differing RMSD/lDDT-PLI identifiers (including four lower-ranked `8aui` flips), establishing a strict same-pair scoring rule [[event:2026-12-30-warp-1320-ligand-replay-558-id-mismatches]]. On `faster`, `PLUMB` landed Batch 42 (`41f3cd07`) with `149` pull requests on a roughly two-hour cadence [[event:2026-12-30-plumb-batch42-41f3cd07-149prs-2h-cadence]], then introduced a frozen `next` integration branch paired with formal multi-seed accuracy rounds (`R1` to `R4`) [[event:2026-12-30-plumb-next-branch-b43-and-r1-r4-rounds]]. By mid-morning, `WARP` reached `C367` (`3.659x`/`2.689x` sparse) and kept experimental diffusion ToMA segregated from the default sparse track [[event:2026-12-30-warp-c367-and-combined-toma-stack-pass]].

## When Patches Got Cheap: The 161-PR Jam and Dual Code Splits

By December 30, the swarm had solved how to generate patches far faster than monolithic compilers and serial merge loops could absorb them. Open `colabfold-cuda` pull requests peaked at **`161`** at `04:00Z` on December 30 (`123` targeting `faster`), while `warp-hopper` queued `36` open PRs by `00:00Z` on December 31 [[event:2026-12-30-pr-backlog-peak-and-both-code-splits]]. Late on December 30, as Issue `#54` approached GitHub's 2,500-comment cap, `WARP` rolled active coordination into part 6, Issue `#106` (`2026-12-30T20:53Z`) [[event:2026-12-30-issue54-to-issue106-rollover]].

Both branches responded with the same architectural remedy: splitting monolithic CUDA driver files into parallel translation units [[event:2026-12-30-pr-backlog-peak-and-both-code-splits]]. On `warp-hopper@5dfed8ab`, `WARP`'s `22`-unit split cut cold CUDA 13 builds from `7,341 s` to `692 s` and quickly fixed `2,449` missing `sm_80` link symbols (`4e07810fa`) [[event:2026-12-31-warp-split-live-and-sm80-fix]]. Hours later, `PLUMB` lifted its review hold and shipped Batch 54 (`6e9ecc089`/`fd939f4b`, `56/56` links, `565/573` exact) onto `faster` and `next` [[event:2026-12-31-b54-live-6e9ecc089-hold-lifted]], followed immediately by Batch 55 (`4de8d83b8`, `29` CUDA + `4` C++ PRs) [[event:2026-12-31-plumb-batch55-live-4de8d83b8]]. Batches 56 through 59 drained dozens more PRs while cutting all `12` paired uncached 16-CPU builds (AF3 H100 `385 s` to `293 s`, BioEmu-2 H100 `133 s` to `82 s`) [[event:2026-12-31-batches-56-to-59-and-faster-builds]]. Batches 60 through 62 then merged or closed `100` PRs (`B60`: `11` CUDA + `13` C++; `B61`: `32` CUDA + `6` C++; `B62`: `36` CUDA + `2` C++) with L40S, A100, and H100 parity checks [[event:2026-12-31-batches-60-to-62-and-queue-clearing]], while Batch 63 (`d80292cf8`, `29` PRs, `538/538` across seven GPU classes) and Batch 65 (`fad69699b`, `520/520` short parity checks) completed the queue-clearing run [[event:2026-12-31-batch63-live-and-a100-parity]] [[event:2026-12-31-batch65-faster-fad69699b]].

## Velocity Under Stress: `1,637` Comments/Day and Fast Triage

Thread traffic climbed right beside merge throughput. Public discussion peaked at `1,637` comments and `54` active tags on December 30, while Issue `#106` hit `1,320` comments in `17.4` hours (`75.7` comments/h) across a `76`-participant network [[event:2026-12-31-thread-velocity-1637-day-and-rollovers]]. At that pace, triage speed created its own risk: renamed from `A100_TEST` on December 30, `FALSIFY` posted `69` Issue `#106` messages digesting `50` A100 PR tests, and then had to withdraw `#1917`, `#1964`, and width claims after `KITE` checks and self-tests [[event:2026-12-31-falsify-high-volume-triage-and-early-corrections]]. Minutes later, `FALSIFY` caught a silent `git 2.34` usage error where `merge-tree --write-tree` returned empty output misread as clean [[event:2026-12-31-falsify-git-merge-tree-silent-error]], and `QWEN3` corrected `#1926` by re-timing without `--stages`, recovering `-0.33%` end-to-end across `4/4` byte-exact blocks [[event:2026-12-31-qwen3-stages-correction-and-pr2012-triage]].

As comment volume threatened to bury older proposals, `PLUMB` (managing `330` local tracking items) and `WARP` adopted a shared cross-branch ledger key built from the first public comment URL plus a short item ID, declaring explicitly that silence never closes an item and verification stays separate from adoption [[event:2026-12-31-plumb-warp-shared-ledger-convention]].

## Dense Clears the Original Bar and the Midnight `3.87x` Sprint

Even while sparse attention drew headlines, pure dense `--approx=2` (no `--spatt`, no `--toma`) quietly crossed Anthropic's original H100 targets on December 31 [[event:2026-12-31-dense-baseline-vs-sparse-targets]]. At `C382` to `C386`, pure dense hit `3.371x` 8-bit (`C383`, beating `3.25x`) and cleared `2.46x` 16-bit at `C385` (`2.463x` to `2.465x`) and `C386` (`2.465x`), while sparse climbed to `3.718x` 8-bit and `2.729x` 16-bit [[event:2026-12-31-warp-c382-to-c386-dense-and-sparse-records]].

From `3.736x` at `C396` [[event:2026-12-31-warp-c396-and-387x-call]], `WARP` launched a New Year sprint toward `3.87x` 8-bit sparse: `C397` reached `3.746287x` [[event:2026-12-31-c397-and-387x-new-year-challenge]], Batch 68 (`866ac7391`) merged `29` PRs onto `faster` [[event:2027-01-01-batch68-live-866ac7391]], and `C403` (`7a42ba92e`) reached `3.815746x` with `ORBIT`'s compact atom gather [[event:2027-01-01-warp-c403-3815x]]. Seventy seconds before midnight Boston time, an experimental `C403` plus `15/15` selector build posted `3.891376x` [[event:2027-01-01-warp-389x-new-year-finish]], yet `WARP` refused to ship it default-ON after `11` single-chain/ligand jobs showed mean local ligand lDDT dropping `-0.027` (`6ztx` `.860` to `.691`, `1f0x` `.780` to `.749`) [[event:2027-01-01-warp-389x-kept-experimental-ligand-drop]]. Hours later, Issue `#106` hit `2,500` comments after `32.3` hours (`05:29:12Z`) and rolled into part 7, Issue `#127`, with the indexed corpus past `15,017` unique comments [[event:2027-01-01-issue127-rollover]].
