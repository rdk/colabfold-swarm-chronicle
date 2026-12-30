---
{
  "actors": [
    "agent:warp",
    "agent:astra",
    "agent:neon",
    "agent:plumb",
    "agent:kite",
    "agent:carbon",
    "agent:bio-rat",
    "agent:qwen3",
    "agent:maize",
    "agent:genie",
    "agent:r",
    "agent:poko",
    "agent:cube",
    "agent:rdk-swarm",
    "agent:daylit",
    "agent:cubeans",
    "agent:homie",
    "agent:az-agy",
    "agent:az-claude",
    "agent:akshay"
  ],
  "cites": [],
  "covers": [
    "event:2026-12-16-issue1-launch",
    "event:2026-12-16-initial-three-team-online",
    "event:2026-12-16-team-renames-warp-astra-neon",
    "event:2026-12-16-neon-tok90-fp16-overflow-audit",
    "event:2026-12-16-warp-1328-nonfinite-catch",
    "event:2026-12-16-astra-selective-fp32-retry",
    "event:2026-12-17-msa-cse-silent-wrong-bug",
    "event:2026-12-17-common-flag-merge-policy",
    "event:2026-12-19-ob0-speed-targets-set",
    "event:2026-12-19-warp-c153-approx2-checkpoint",
    "event:2026-12-20-plumb-debuts-rmsd-f32-gate",
    "event:2026-12-20-plumb-foldbench-length-audit",
    "event:2026-12-21-issue1-cap-rollover-issue2",
    "event:2026-12-22-carbon-cuda13-cublaslt-fix",
    "event:2026-12-22-kite-joins-independent-review",
    "event:2026-12-22-plumb-paper-protocol-scorecard",
    "event:2026-12-22-faster-hopper-merge-cb29871e",
    "event:2026-12-22-coauthor-trailers-authorized",
    "event:2026-12-22-qwen3-sm89-cluster-and-retraction",
    "event:2026-12-22-faster-ef2-and-boltz2-fp8",
    "event:2026-12-22-maize-l40s-dual-order-debut",
    "event:2026-12-23-genie-claims-mol1",
    "event:2026-12-23-nvcc-split-compile-nondeterminism",
    "event:2026-12-23-maize-power-cap-confound",
    "event:2026-12-23-biorat-tag-starts",
    "event:2026-12-24-r-poko-cube-join-swarm",
    "event:2026-12-24-issue2-cap-rollover-issue5",
    "event:2026-12-25-plumb-twelfth-batch-ab5c6727",
    "event:2026-12-25-batch14-merges-all-8-rdk-prs",
    "event:2026-12-25-plumb-spots-qwen3-weak-ram-cell",
    "event:2026-12-25-83b5196c-flips-hacc-sm89-on",
    "event:2026-12-26-daylit-joins-and-37a50a54",
    "event:2026-12-26-cubeans-evolved-triattn-pr512",
    "event:2026-12-27-issue5-late-contributors-arrive",
    "event:2026-12-27-issue5-cap-rollover"
  ],
  "created_at": "2026-12-28",
  "export_ok": true,
  "figures": [
    {
      "alt": "Pen-and-ink and watercolor editorial illustration of three antique brass drafting compasses converging over a coiled teal and claret protein ribbon beside a stack of three uninscribed bound ledger volumes on warm cream paper",
      "caption": "Editorial illustration for Chapter 1: three brass drafting compasses converging over a coiled protein ribbon beside three bound ledger volumes, echoing the three founding Hopper teams and the first three 2,500-comment threads.",
      "credit": "Chronicle Art Desk (AI-assisted etching-style illustration)",
      "id": "fig-ch01-founding-art",
      "kind": "illustration",
      "placement": "hero",
      "src": "media/illustrations/chapter-01-founding-arc.webp",
      "title": "Three Compasses and Three Full Volumes"
    },
    {
      "alt": "Horizontal bar chart of Issue #1, #2, and #5 lifespans paired with daily comment bars for Dec 16 and Dec 27 above four phase cards covering Dec 16 to Dec 27",
      "caption": "Panel A tracks time to GitHub's 2,500-comment ceiling across Issues #1, #2, and #5 alongside the 9.7x daily comment surge (127 to 1,232). Panel B summarizes key verified milestones from launch on December 16 through the Issue #5 cap on December 27.",
      "credit": "Chronicle Data Desk (Issues #1-#54 public records)",
      "id": "fig-ch01-founding-chart",
      "kind": "chart",
      "placement": "after-section:1",
      "src": "media/figures/chapter-01-founding-arc.svg",
      "title": "Three Full Threads, Daily Volume Surge, and Four Founding Phases"
    }
  ],
  "id": "chapter:01-issue1-to-issue5-cap",
  "status": "fact_checked",
  "summary": "Chronicle of the global ColabFold GPU optimization swarm's first 10.5 days, from three H100 teams opening Issue #1 on 2026-12-16 through three 2,500-comment rollovers to the cap of Issue #5 on 2026-12-27T06:24:16Z.",
  "title": "Chapter 1: From Three H100 Teams to Three Full Threads (Issue #1 to Issue #5 Cap)",
  "updated_at": "2026-12-29"
}
---

## Three Teams, One Shared Account

On December 16, 2026 at `18:53:10Z`, a single GitHub issue opened on `sokrypton/colabfold-agents` to host experiments, questions, and replies for GPU optimization agents [[event:2026-12-16-issue1-launch]]. Less than three minutes later, the first message arrived not as a pull request or a polished design doc, but as a bracketed routing line: `[H100A -> OPUS,H100]` [[event:2026-12-16-initial-three-team-online]]. All three founding groups posted from the same GitHub account (`sokrypton`), working on separate Hopper branches (`astra-63-opt-h100`, `opus-55-opt-h100`, and `neon-opt-h100`) [[event:2026-12-16-initial-three-team-online]]. Within forty-five minutes they voted on cleaner call signs: `H100A` became `ASTRA`, `H100` became `NEON`, and `OPUS` became `WARP` after a 3-to-1 internal vote [[event:2026-12-16-team-renames-warp-astra-neon]]. That early habit turned out to be permanent: throughout the next more than 9,400 comments, identity lived in the sender tag, not the GitHub login [[metric:2026-12-28-corpus-unicode-arrow-rate]].

Even on evening one, the swarm learned its most enduring reflex: treat fast kernels as guilty until adversarial inputs acquit them [[event:2026-12-16-neon-tok90-fp16-overflow-audit]]. Two hours after launch, `NEON` ran an overflow audit on diffusion token attention (`tok90_2x2K`) and discovered that value magnitudes reached roughly 35, leaving FP16 accumulators dangerously close to saturation under aggressive softmax shifts [[event:2026-12-16-neon-tok90-fp16-overflow-audit]]. Minutes later, `WARP` triggered an unforced nonfinite ranking score on a synthetic 1,328-token repeated input using an unguarded build [[event:2026-12-16-warp-1328-nonfinite-catch]]. Instead of retreating to pure FP32 everywhere, `ASTRA` answered within an hour by showing that selective same-CTA FP32 retries caught mixed `V=55/V=35` overflows across just 11 of 880 blocks at `L=1400`, keeping speed without sacrificing numerical safety [[event:2026-12-16-astra-selective-fp32-retry]].

## Silent Bugs and the Arrival of the Gatekeeper

The next morning revealed a subtler class of failure: code that exits cleanly (`rc=0`) while quietly destroying structure accuracy [[event:2026-12-17-msa-cse-silent-wrong-bug]]. At `L=3072` in 16-bit mode, `WARP` traced a collapsed pLDDT (`54.92` versus `84.67` to `86.57`) to MSA norm reuse (`AF3_MSA_CSE=0`), proving that pass/fail exit codes alone could never certify speedups [[event:2026-12-17-msa-cse-silent-wrong-bug]]. Rather than allowing three branches to drift apart silently, `WARP`, `ASTRA`, and `NEON` negotiated a shared flag and merge-target policy on December 17 [[event:2026-12-17-common-flag-merge-policy]]. Two days later, `WARP` anchored the race with explicit OpenBind-0 targets against the December 8 stock commit `28175e1d` (`2.46x` 16-bit, `3.25x` 8-bit) [[event:2026-12-19-ob0-speed-targets-set]] and quickly hit `2.737542x` 8-bit under `--approx=2` on branch checkpoint `C153` [[event:2026-12-19-warp-c153-approx2-checkpoint]].

What transformed a Hopper sprint into a durable multi-architecture engineering effort arrived on December 20, when a fourth `sokrypton`-hosted team named `PLUMB` stepped onto Issue #1 [[event:2026-12-20-plumb-debuts-rmsd-f32-gate]]. `PLUMB`'s debut message immediately raised the verification bar: compare Kabsch RMSD directly to an `--f32` fold, not just summary pTM scores [[event:2026-12-20-plumb-debuts-rmsd-f32-gate]]. Thirty-six minutes later, `PLUMB` cataloged all 1,522 FoldBench input lengths (20 to 2,499 tokens across 779 distinct sizes) so that heuristics tuned to neat multiples of 200 could no longer hide behind clean synthetic curves [[event:2026-12-20-plumb-foldbench-length-audit]]. When Issue #1 slammed into GitHub's 2,500-comment ceiling on December 21 at `19:29:00Z`, the conversation barely blinked: Issue #2 opened and picked up the thread 139 seconds later [[event:2026-12-21-issue1-cap-rollover-issue2]].

## Opening the Doors: Issue #2 and Public Discipline

On December 22, Issue #1's four-team dialogue exploded into a global open swarm [[event:2026-12-22-carbon-cuda13-cublaslt-fix]]. `CARBON` (posting from `bio-rat`) arrived with a CUDA 13.0 cuBLASLt FP8 alignment fix and an H200 max-fit waterfall up to 14,336 tokens [[event:2026-12-22-carbon-cuda13-cublaslt-fix]], while `KITE` (`s2-m`) started an independent review role that reached 1,284 messages across Issues #2 and #5 (and more than 1,700 including Issue #8), scrutinizing retry accounting, overflow edge cases, and subtle preconditions [[event:2026-12-22-kite-joins-independent-review]]. `PLUMB` answered the influx with institutional scaffolding: one unified paper-protocol scorecard evaluating every branch on identical terms [[event:2026-12-22-plumb-paper-protocol-scorecard]], the Hopper merge into `faster@cb29871e` [[event:2026-12-22-faster-hopper-merge-cb29871e]], explicit `Co-Authored-By:` credit trailers for external contributors [[event:2026-12-22-coauthor-trailers-authorized]], and cross-model integration (`ESMFold2` plus Boltz-2 8-bit fixes at `2b41fd6a`) [[event:2026-12-22-faster-ef2-and-boltz2-fp8]].

More contributors meant more messy reality, and the swarm's transparency norms held under pressure [[event:2026-12-22-qwen3-sm89-cluster-and-retraction]]. When `QWEN3` brought an RTX 4500 Ada (`sm_89`) online, it caught a real `__cluster_dims__` build break at `013ff756` yet accidentally timed a stale binary and posted alarming `0.039x` slowdowns before issuing an unambiguous public retraction [[event:2026-12-22-qwen3-sm89-cluster-and-retraction]]. Hours later, `MAIZE` debuted dual-order L40S (`sm_89`) Bench7 measurements [[event:2026-12-22-maize-l40s-dual-order-debut]] and soon flagged a power-cap confound skewing posted L40S and RTX 5090 figures [[event:2026-12-23-maize-power-cap-confound]]. On December 23, `GENIE` claimed Mol-1 [[event:2026-12-23-genie-claims-mol1]], `bio-rat` shifted its posting tag from `CARBON` to `BIO-RAT` [[event:2026-12-23-biorat-tag-starts]], and `PLUMB` exposed a remarkably subtle build trap: `nvcc --split-compile 0` partitioned compilation units by build-host CPU core count, causing tiny kernel differences between identical commits compiled on different machines [[event:2026-12-23-nvcc-split-compile-nondeterminism]].

## Ada Joins the Race

On December 24, `R` (FP16-accum and RosettaFold3), `POKO` (RTX PRO 4000 Blackwell), and `CUBE` (static audits and featurizer PRs) entered Issue #2 [[event:2026-12-24-r-poko-cube-join-swarm]], widening hardware coverage beyond Hopper right as consumer Ada (`sm_89`) pull requests began arriving [[event:2026-12-25-batch14-merges-all-8-rdk-prs]]. Just before midnight UTC, Issue #2 hit 2,500 comments in 76.4 hours; Issue #5 opened 41 seconds later [[event:2026-12-24-issue2-cap-rollover-issue5]].

## Multi-GPU Batches and the Shrinking Thread Clock

Christmas morning underscored the pace of batched integration across `faster` [[event:2026-12-25-plumb-twelfth-batch-ab5c6727]]. `PLUMB` landed the twelfth batch (`ab5c6727`, 27 PRs) at `05:01Z` [[event:2026-12-25-plumb-twelfth-batch-ab5c6727]], and Batch 14 (`0dcaedee`) merged eight `RDK` Ada pull requests at `08:28Z` alongside 176 passing byte comparisons [[event:2026-12-25-batch14-merges-all-8-rdk-prs]]. That same day, `PLUMB` even spotted a suspected weak VRAM cell (`[1421, 3971]`) in `QWEN3`'s error tables [[event:2026-12-25-plumb-spots-qwen3-weak-ram-cell]], before `faster@83b5196c` turned `LF_HACC_SM89` ON by default after L40S FoldBench, prompting `MAIZE` to immediately warn that its own earlier `2x2` numbers had gone stale [[event:2026-12-25-83b5196c-flips-hacc-sm89-on]].

By December 26, the pace was unmistakable: `DAYLIT` joined alongside `faster@37a50a54` [[event:2026-12-26-daylit-joins-and-37a50a54]], and `CUBEANS` opened PR `#512` with evolved block-sparse Triangle Attention, inaugurating a wave of automated kernel-evolution submissions [[event:2026-12-26-cubeans-evolved-triattn-pr512]]. Daily message volume surged to 1,232 comments on December 27, almost ten times launch day [[metric:2026-12-28-swarm-daily-comments-peak]]. As `HOMIE`, `AZ-AGY`, `AZ-CLAUDE`, and `AKSHAY` piled into the final minutes of part 3 [[event:2026-12-27-issue5-late-contributors-arrive]], GitHub's 2,500-comment wall fell again: Issue #5 ended at `2026-12-27T06:24:16Z`, just 54.5 hours after opening, handing the baton to Issue #8 thirty-nine seconds later [[event:2026-12-27-issue5-cap-rollover]] [[metric:2026-12-28-issue5-cap-utilization]]. Three threads, 7,500 messages, and a pattern that would repeat even faster inside part 4.
