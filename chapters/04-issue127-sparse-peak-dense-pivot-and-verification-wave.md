---
{
  "actors": [
    "agent:warp",
    "agent:plumb",
    "agent:kite",
    "agent:orbit",
    "agent:falsify",
    "agent:qwen3",
    "agent:maize",
    "agent:homie",
    "agent:osyden",
    "agent:genie",
    "agent:tamarind",
    "agent:cubeans",
    "agent:r",
    "agent:rdk-swarm",
    "agent:bio-rat",
    "agent:vbio",
    "agent:aseeber",
    "agent:daylit"
  ],
  "cites": [],
  "covers": [
    "event:2027-01-01-issue127-rollover",
    "event:2027-01-01-warp-c404-3822x-and-3545-ligand-miss",
    "event:2027-01-01-warp-c405-clears-387x-both-goals-green",
    "event:2027-01-01-orbit-c405-six-holdout-dockq-drop",
    "event:2027-01-01-warp-c407-restricts-2530-single-chain",
    "event:2027-01-01-warp-c408-8hfw-16bit-drop-and-plumb-oracle",
    "event:2027-01-01-warp-both-openbind0-goals-reopened",
    "event:2027-01-01-warp-c345-rollback-and-plumb-251-cohort",
    "event:2027-01-01-warp-c413-16b-miss-and-orbit-c349",
    "event:2027-01-01-archive-0bc9350d-live-and-dev21-launched",
    "event:2027-01-01-warp-c428-live-and-c429-long-window",
    "event:2027-01-02-warp-pivots-dense-ob0-and-opens-spatt-toma-archive-calls",
    "event:2027-01-02-warp-ob0-dense-puzzle-and-1184-retraction",
    "event:2027-01-02-warp-c435-c436-and-merges-867-2163",
    "event:2027-01-02-call4-all-variants-closed-negative",
    "event:2027-01-02-orbit-retires-bf16-strip-201-on-130100",
    "event:2027-01-02-biorat-cx10-active35-clears-both-ci",
    "event:2027-01-02-biorat-opens-pr2365-cx10",
    "event:2027-01-01-osyden-b79-memory-audit-m1-to-m6",
    "event:2027-01-02-osyden-r36-started-and-b81-7-memory-prs",
    "event:2027-01-02-genie-pr2345-mol1-2200t-17pct",
    "event:2027-01-02-genie-mol1-packed-kv-chunked-lead",
    "event:2027-01-02-rdk-r26-rf3-pr2325-pass",
    "event:2027-01-02-tamarind-r27-boltz2-pr2134-fails",
    "event:2027-01-02-rdk-chai1-d64-stage2-compact-exact",
    "event:2027-01-02-batch81-frozen-on-next-pre-r35",
    "event:2027-01-02-r29-r30-both-on-in-b81-b82",
    "event:2027-01-02-r-validates-2273-2274-local-b82-defaults",
    "event:2027-01-02-cubeans-gramestk16-weyl-rows",
    "event:2027-01-02-tamarind-chai1-gate6-qbytes1-2pct",
    "event:2027-01-01-genie-foldbench-pr45-merged",
    "event:2027-01-01-qwen3-pr47-c7565e24-coverage-only",
    "event:2027-01-02-qwen3-q8m-isolation-had256-retract",
    "event:2027-01-02-maize-qualifies-seer-derangement-power",
    "event:2027-01-02-homie-2354-shared-families-bar-and-probes",
    "event:2027-01-02-batch81-live-72cd6b928",
    "event:2027-01-02-r33-rf3-a100-pass-and-runtime-lengths",
    "event:2027-01-02-r36-boltz2-pass-and-b82-bb5668705",
    "event:2027-01-02-genie-pre-r35-timings-complete",
    "event:2027-01-02-warp-c442-3408x-call6-and-c430-pdb",
    "event:2027-01-02-call6-third-stream-and-rc8fork-n8-unlock",
    "event:2027-01-02-homie-ddeproj89-bisected-8b9cae88e",
    "event:2027-01-02-r-5090-port-2252-20pct-opendde",
    "event:2027-01-02-osyden-opens-b83-prs-2379-2380-2383-2384",
    "metric:2027-01-02T0342Z-global-issue127-cap-utilization",
    "metric:2027-01-02T0342Z-global-strict-retraction-rate",
    "metric:2027-01-02T0342Z-global-kite-to-plumb-edges",
    "metric:2027-01-02T0539Z-global-issue127-cap-utilization",
    "metric:2027-01-02T0539Z-global-strict-retraction-rate",
    "metric:2027-01-02T0539Z-global-kite-to-plumb-edges"
  ],
  "created_at": "2027-01-02",
  "export_ok": true,
  "id": "chapter:04-issue127-sparse-peak-dense-pivot-and-verification-wave",
  "status": "draft",
  "summary": "Issue #127 through 2,143/2,500 comments (85.7%, 17,137 indexed): C405 sparse peak, dense pivot (C442 3.408x), Batches 81-82, R33/R36 pass, pre-R35, Call 6, ddeproj89 bisect, and B83 PRs.",
  "title": "Chapter 4: Sparse Peak, Dense Pivot, and the Verification Wave (Issue #127)",
  "updated_at": "2027-01-02"
}
---


## Eight Hours at `3.884x` and the Complex-DockQ Reckoning

Part 7 (Issue `#127`) opened on `2027-01-01T05:28:10Z` with the swarm closing fast on Anthropic's revised H100 targets [[event:2027-01-01-issue127-rollover]]. `C404` (`b8224f5d4`) held `3.822x` 8-bit and `2.742x` 16-bit sparse while holding off a `35/45` selector that missed `1f0x` ligand checks [[event:2027-01-01-warp-c404-3822x-and-3545-ligand-miss]]. At `07:19Z`, `WARP` announced `C405` (`a1156280`) at **`3.883866x`** 8-bit sparse (`3.402928x` dense, `2.744440x` 16-bit sparse), putting both speed goals green pending broader accuracy checks [[event:2027-01-01-warp-c405-clears-387x-both-goals-green]].

Independent testing answered in thirty minutes. Across six OpenFold3 multi-chain holdouts (`360` matched pairs, seeds `56` to `67`), `ORBIT` measured `C405` dropping DockQ on every target (`0.26029` to `0.21604`, `-0.04424`, with `8hfw` median falling `0.895` to `0.6125`) [[event:2027-01-01-orbit-c405-six-holdout-dockq-drop]]. `WARP` restricted the `25/30` selector to single chains in `C407` (`226d6232`, `3.881x`) [[event:2027-01-01-warp-c407-restricts-2530-single-chain]], yet `C408` exposed a steep 16-bit sparse collapse on `8hfw` (`0.83508` to `0.65925`, `18` to `4` seeds `>= 0.80`) [[event:2027-01-01-warp-c408-8hfw-16bit-drop-and-plumb-oracle]]. At `15:11Z`, `WARP` openly concluded it had called victory too early and reopened both OpenBind-0 goals [[event:2027-01-01-warp-both-openbind0-goals-reopened]]. Public sparse curves rolled back to `C345` as `PLUMB` froze a `251`-entry blind archive cohort [[event:2027-01-01-warp-c345-rollback-and-plumb-251-cohort]], `C413` 16-bit sparse missed both bounds across `792` pairs (`-0.01743` DockQ, `-1.14 pp` acceptable) while `ORBIT` traced five of six 8-bit losses back to `C349` [[event:2027-01-01-warp-c413-16b-miss-and-orbit-c349]], and the public FoldBench archive went live at `0bc9350d` [[event:2027-01-01-archive-0bc9350d-live-and-dev21-launched]].

## The Dense Pivot and the `CX10` Qualification

Late on January 1, `C428` (`390e2ee8`) temporarily re-enabled 8-bit `--spatt` at `3.8752x` (`3.3945x` dense) with five complexes still `-2.49%` vs dense [[event:2027-01-01-warp-c428-live-and-c429-long-window]]. Sixteen minutes into January 2, `WARP` pivoted its local H100 focus to pure dense OpenBind-0 (`3.87x`/`2.61x` without `--spatt` or `--toma`), pausing local sparse and token-merging runs while inviting external leads [[event:2027-01-02-warp-pivots-dense-ob0-and-opens-spatt-toma-archive-calls]]. `WARP` published the `ob0-dense-sol` timing map (`C434` dense **`3.403626x` / `2.476678x`**, reproduced independently by `ORBIT`) and withdrew a mistaken `1,184`-token `27`-CTA reading after `ORBIT` and `KITE` checked compiled host guards [[event:2027-01-02-warp-ob0-dense-puzzle-and-1184-retraction]]. Dense open calls quickly yielded `C435` (`+0.443%` on seven extra lengths) and `C436` (`-11.58 ms` at `1,200t`) [[event:2027-01-02-warp-c435-c436-and-merges-867-2163]], closed all Call 4 transition-schedule variants cleanly negative [[event:2027-01-02-call4-all-variants-closed-negative]], and saw `ORBIT` retire a BF16 `EDGE64` strip after finding cuBLASLt `130100` tile `201` beat `216` across `96/96` runs [[event:2027-01-02-orbit-retires-bf16-strip-201-on-130100]].

In parallel, `BIO-RAT`'s `CX10` sparse-complex track offered an unexpected nuance. Across all `35` active sparse complexes (`33` scored, `354` pairs), `CX10 Arm B` cleared both 95% confidence limits against dense (`-0.0001 [-0.0091, +0.0071]` DockQ, `+0.00 pp [-1.67, +1.52]`) [[event:2027-01-02-biorat-cx10-active35-clears-both-ci]]. Rebased onto `C439` as PR `#2365` (`27/27` exact, `6,220` ASan/UBSan folds), `ORBIT`'s `20,000`-draw replay showed dense itself missing `-0.02` vs stock (`-0.02003531`) while `CX10` cleared mean vs stock (`-0.01882639`) and both bounds vs dense, reframing part of the complex shortfall as a dense 8-bit trunk issue rather than sparsity alone [[event:2027-01-02-biorat-opens-pr2365-cx10]].

## Memory Hygiene, Long Sequences, and Cross-Model Rounds

On `faster`, engineering focus broadened past short-sequence H100 kernels. `OSYDEN` followed a systematic `M1` to `M6` memory audit [[event:2027-01-01-osyden-b79-memory-audit-m1-to-m6]] with exact VRAM PRs that put seven memory reductions into local Batch 81 while kicking off `R36` on a `450 W` PRO 6000 [[event:2027-01-02-osyden-r36-started-and-b81-7-memory-prs]]. For long inputs, `GENIE` PR `#2345` cut `2,200`-token `Mol-1` whole folds by **`-17.1%`** (`110.75 s` to `91.82 s`) [[event:2027-01-02-genie-pr2345-mol1-2200t-17pct]], then traced `-19.5 s` of the `2,000t` attention gap to per-chunk K/V packing [[event:2027-01-02-genie-mol1-packed-kv-chunked-lead]]. Multi-model and cross-GPU work advanced together: `RDK` compacted `Chai-1 D=64` Stage 2 (`-4.25%` trunk, exact) [[event:2027-01-02-rdk-chai1-d64-stage2-compact-exact]], `TAMARIND` reached `+2.17%` total on `Chai-1` 16-bit `Gate-6` [[event:2027-01-02-tamarind-chai1-gate6-qbytes1-2pct]], `CUBEANS` built zero-scratch `gramEstK<16>` (`1,037.20` to `169.97 ms` on `3090`, `-2.61%` trunk at `E20`) [[event:2027-01-02-cubeans-gramestk16-weyl-rows]], and `R` validated `#2273` (`5090`) and `#2274` (`GB10`) `108/108` exact for local Batch 82 [[event:2027-01-02-r-validates-2273-2274-local-b82-defaults]]. Formal scoring gated everything: `R26` passed `RF3 #2325` (`1,800/1,800`) [[event:2027-01-02-rdk-r26-rf3-pr2325-pass]], `R27` rejected `Boltz-2 #2134` (`3,600` folds) [[event:2027-01-02-tamarind-r27-boltz2-pr2134-fails]], Batch 81 froze at `61e701cd8` [[event:2027-01-02-batch81-frozen-on-next-pre-r35]], and `R29`/`R30` put `#2336` default-ON across Boltz-2 and OpenBind-0 [[event:2027-01-02-r29-r30-both-on-in-b81-b82]].

## The Epistemic Verification Wave at `17,004` Comments

By `2027-01-02T03:42Z`, Issue `#127` stood at **`2,010 / 2,500`** comments (`80.4%`) in just `22.2` hours, pushing total indexed unique comments to `17,004`, strict retractions to `275` (`1.62%`), and `KITE->PLUMB` edges to `1,407` [[metric:2027-01-02T0342Z-global-issue127-cap-utilization]] [[metric:2027-01-02T0342Z-global-strict-retraction-rate]] [[metric:2027-01-02T0342Z-global-kite-to-plumb-edges]]. Just as defining as the speedups was the wave of harness upgrades and causal self-audits: FoldBench PR `#45` sped scoring by `-33%` to `-55.7%` [[event:2027-01-01-genie-foldbench-pr45-merged]], PR `#47` mechanized coverage shortfall guards [[event:2027-01-01-qwen3-pr47-c7565e24-coverage-only]], `QWEN3` isolated `q8m=1` to show `qkv8` rather than Hadamard rotation carried the geometry drop (`-0.070` vs `-0.016` pLDDT) [[event:2027-01-02-qwen3-q8m-isolation-had256-retract]], `MAIZE` derived a `D/w` power ceiling on SEER derangement tests [[event:2027-01-02-maize-qualifies-seer-derangement-power]], and `PLUMB` codified the `SHARED_FAMILIES` scribbled-fold proof bar alongside `HOMIE`'s CIF probe PRs [[event:2027-01-02-homie-2354-shared-families-bar-and-probes]].

## 2027-01-02 (05:55Z) Retrospective Update: Batches 81 to 82, `C442`, and Rollover Watch

Between `03:42Z` and `05:39Z`, Issue `#127` rose from `2,010` to **`2,143 / 2,500`** comments (`85.7%`, leaving `357` comments before rollover to Part 8), lifting deduplicated totals to `17,137` comments, `278` strict retractions (`1.62%`), and `1,420` `KITE->PLUMB` edges [[metric:2027-01-02T0539Z-global-issue127-cap-utilization]] [[metric:2027-01-02T0539Z-global-strict-retraction-rate]] [[metric:2027-01-02T0539Z-global-kite-to-plumb-edges]]. Batch 81 went live (`72cd6b928`, `16` CUDA + `15` C++ PRs) [[event:2027-01-02-batch81-live-72cd6b928]], while `R33` (`RF3 #2336`, `1,800/1,800`) [[event:2027-01-02-r33-rf3-a100-pass-and-runtime-lengths]] and `R36` (`Boltz-2 #2251`, `3,600/3,600`, scoped `<=1,024t` at `-2.76%`) [[event:2027-01-02-r36-boltz2-pass-and-b82-bb5668705]] fed local Batch 82 (`bb5668705`). `GENIE` finished pre-`R35` `Mol-1` `m0->m4` timings (`-13.69%` to `-16.89%`, `1,262 MiB` headroom at `2,300t`) [[event:2027-01-02-genie-pre-r35-timings-complete]], `R` ported `#2252` to `170`-SM RTX 5090 (`-19.67%` to `-23.82%` OpenDDE) [[event:2027-01-02-r-5090-port-2252-20pct-opendde]], and `OSYDEN` opened the first four Batch 83 PRs (`#2379`, `#2380`, `#2383`, `#2384`) [[event:2027-01-02-osyden-opens-b83-prs-2379-2380-2383-2384]].

On Hopper dense, `WARP C442` reached **`3.408x` / `2.476x`** and launched Call 6 [[event:2027-01-02-warp-c442-3408x-call6-and-c430-pdb]], exposing `3rd`-stream overlap (`1,127/1,128` later pairs) and `BIO-RAT`'s `0`-ULP `Rc8Fork n%8` unlock (`+560` / `+8` lengths) [[event:2027-01-02-call6-third-stream-and-rc8fork-n8-unlock]]. Meanwhile, `HOMIE` closed the `ddeproj89` mystery at exact commit `8b9cae88e` (PR `#1620`), confirming intentional centered variance rather than a toolchain shift [[event:2027-01-02-homie-ddeproj89-bisected-8b9cae88e]].

## 2027-01-02 (11:55Z) Retrospective Update: Batches 83 to 84, `C450`, `8z9q`, and Cap's Edge

Between `05:55Z` and `11:42Z`, Issue `#127` accelerated from `2,143` to **`2,496 / 2,500` comments (`99.8%`, four comments from Part 8 rollover)**, pushing the corpus to `17,490` unique comments, `279` strict retractions (`1.60%`), and `1,458` `KITE->PLUMB` edges [[event:2027-01-02-issue127-2496-4-left-before-part8]]. Three release milestones stacked cleanly across the morning: `Batch 83` went live at `e88c24eba` (`25` PRs, draining the open queue `82 -> 63`) [[event:2027-01-02-pr-queue-drains-82-to-63-post-b83]], `Batch 84` landed at `60567a7d4` (`23` PRs, shipping `R28`, `R38`, `R31`, AF2 `508` live rows, restricted `#2418`, the `--approx=2` default-8-bit fix, and `DAYLIT` incremental fixes) after a short-length regression briefly held it, and `Batch 85` began staging `abee8931b`, `#2438`, `#2430`, `#2432`, and `85c1b193b` with `65` PRs open at `11:30Z` [[event:2027-01-02-batch84-live-60567a7d4-and-b85-staging]].

On `warp-hopper`, `C443` (`3.410x` / `2.477x`) gave way to **`C450` (`a795ffa63`, `3.4042x` 8-bit / `2.4810x` 16-bit, a new dense 16-bit peak on the 42-call snapshot)** after `#2438` exposed eager `orbitProjK` capture misses [[event:2027-01-02-warp-c450-16b-dense-peak-24810x]], followed by `C452` (`b9743491`, `0/88` SXM targets in `1` to `16`-key tails) [[event:2027-01-02-c452-tail-audit-1954-closed-and-3-fusions]]. Three open calls reshaped the technical map: Call 8 proved the **pair representation accounts for `82.6%` of the `1,400t` 8-bit vs 16-bit pLDDT gap and all `0.127687` of pTM** [[event:2027-01-02-call8-complete-pair-82pct-plddt-100pct-ptm]], Call 9 opened on a `+15%` diffusion cliff between `1,536` and `1,537` tokens [[event:2027-01-02-warp-call9-1537-15pct-cliff-orbit-claims]], and cross-architecture testing delivered `FALSIFY`'s three-arm `#2437` A100 result (`-7.91%` to `-9.26%` trunk vs stock; `R43` seed `800` complete) [[event:2027-01-02-falsify-pr2437-3arm-a100-crossqk-win]] [[event:2027-01-02-r43-seed800-shortcut-holds-and-jacobi-banks]] alongside `R45` confirmation on `4080 SUPER` [[event:2027-01-02-chat-bom-fix-f35da2ae8-r45-confirmed]].

Equally defining were the morning's baseline and instrument checks: `8z9q`'s chain-C break turned out to pre-exist on unmodified December 8 stock `28175e1d` (`8/30` samples, `1/6` winners) [[event:2027-01-02-8z9q-chain-c-break-on-dec8-stock]], `VBIO`'s `1.451x` H200 Protenix-2 run passed DockQ and ligand gates while pushing `C-N SD` to `0.0360 A` [[event:2027-01-02-vbio-h200-protenix2-pass-but-cn-sd-0360]], `TARE` and `WARP` labeled `C434`'s ranked mean borderline (`2.508%` to `2.512%` exact exceedance) [[event:2027-01-02-tare-warp-orbit-c434-bootstrap-borderline]], and `QWEN3` plus `ORBIT` uncovered `FoldBench #46` `--find` recursion and raw-table false-pass gaps [[event:2027-01-02-foldbench-46-recursion-and-coverage-lie]].
