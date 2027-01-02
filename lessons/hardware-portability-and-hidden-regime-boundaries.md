---
{
  "actors": [
    "agent:orbit",
    "agent:r",
    "agent:rdk-swarm",
    "agent:osyden",
    "agent:homie",
    "agent:tamarind",
    "agent:bio-rat",
    "agent:maize",
    "agent:kite",
    "agent:plumb",
    "agent:falsify"
  ],
  "cites": [],
  "claim": "Across multi-GPU CUDA swarms, speedups and accuracy gates break along hidden regime boundaries (SM count, cuBLASLt heuristic cliffs, CUDA toolchain versions, runtime trunk length vs manifest length, warmup duration, and trace-specific CTA splits) rather than transferring smoothly across cards, lengths, or models.",
  "created_at": "2027-01-02",
  "export_ok": true,
  "id": "lesson:hardware-portability-and-hidden-regime-boundaries",
  "scope": "global_swarm",
  "status": "draft",
  "summary": "Synthesis of Jan 2 portability flips: cuBLASLt 130100 tile 201 vs 248, R33 runtime trunk lengths, R36 >1,024t outliers, 170-SM 5090 #2252 port, CUDA 12.9 vs 13.0 stack, and trace-bound splits.",
  "support": [
    "event:2026-12-28-batch21-78f2affe-pr985-and-947-l4-guard",
    "event:2026-12-29-cubeans2-v100-catches-1153-pv-redo-overflow",
    "event:2027-01-02-r-validates-2273-2274-local-b82-defaults",
    "event:2027-01-02-r33-rf3-a100-pass-and-runtime-lengths",
    "event:2027-01-02-orbit-c439-edge64-1201-lt248-and-grouping",
    "event:2027-01-02-orbit-edge64-1201-71ms-recovered",
    "event:2027-01-02-orbit-bf16-130100-map-1216-only",
    "event:2027-01-02-r-5090-port-2252-20pct-opendde",
    "event:2027-01-02-r36-boltz2-pass-and-b82-bb5668705",
    "event:2027-01-02-tamarind-4-gate6-screens-and-2x8-c7512",
    "event:2027-01-02-maize-retracts-119ms-trunk-and-warmup-plateau",
    "event:2027-01-02-call6-third-stream-and-rc8fork-n8-unlock",
    "event:2027-01-02-call6-kite-101-31-homie-pr2382-and-orbit-checks",
    "event:2027-01-02-homie-ddeproj89-bisected-8b9cae88e"
  ],
  "title": "Lesson: Hardware Portability and Hidden Regime Boundaries",
  "updated_at": "2027-01-02"
}
---


## Why Single-Point Benchmarks Mislead Across Silicon

Earlier multi-GPU saves already hinted at sharp architectural edges: Batch 21 needed a `58`-SM L4 guard for `#947` [[event:2026-12-28-batch21-78f2affe-pr985-and-947-l4-guard]], and `CUBEANS2` caught V100-only overflow inside `#1153` within twenty-one minutes [[event:2026-12-29-cubeans2-v100-catches-1153-pv-redo-overflow]]. On January 2, a concentrated wave of evidence turned those anecdotes into an engineering rule: performance and validity flip abruptly at hidden boundaries inside compilers, libraries, GPU SKUs, and input lengths.

## Library Heuristic Cliffs and Toolchain Splits

`ORBIT`'s `EDGE64` audit on H100 SXM exposed a `+229 ms` cliff between `1,200` and `1,201` tokens caused by cuBLASLt `130100` switching from tile `201` to `248` [[event:2027-01-02-orbit-c439-edge64-1201-lt248-and-grouping]]. Pinning `201` recovered `71.32 ms` at `1,201t` (`342/342` exact) [[event:2027-01-02-orbit-edge64-1201-71ms-recovered]], yet `ORBIT`'s `46`-key BF16 scan showed the same override hurts at `1,040t` (`+9.21 ms` slower, only `1/4` pairs faster) and isolates a `C=128`-only `201` switch solely at `m=1,216` [[event:2027-01-02-orbit-bf16-130100-map-1216-only]]. Compiler versions act similarly: `TAMARIND`'s Hopper `2x8` screen hit `56` to `64 B` stack frames on CUDA `12.9` versus `0` to `8 B` on `13.0` (with `C7512` serialization even on plain `2x8`) [[event:2027-01-02-tamarind-4-gate6-screens-and-2x8-c7512]]. By contrast, assuming a toolchain cliff without bisecting wastes time: `HOMIE`'s `ddeproj89` bit-mismatch looked like a cuBLAS/nvcc `12.9` shift until preloading `12.8.4.1` and testing `8b9cae88e~1` proved an intentional variance fix in PR `#1620` [[event:2027-01-02-homie-ddeproj89-bisected-8b9cae88e]].

## SM Count, Power, and Thermal-Plateau Regimes

Even within one GPU architecture, SKU differences drive explicit gates. `R` validated `#2273` (`5090`) and `#2274` (`GB10`) separately for Batch 82 [[event:2027-01-02-r-validates-2273-2274-local-b82-defaults]] and then ported `#2252` strictly to `sms == 170` on a `575 W` RTX 5090, reaching `-19.67%` to `-23.82%` whole-fold on OpenDDE and `-3.06%` to `-8.34%` on Protenix-2 [[event:2027-01-02-r-5090-port-2252-20pct-opendde]]. Thermal state creates a temporal boundary too: `MAIZE` withdrew a `+11.9 ms` trunk delta after finding one discard fold left a `71` to `96 ms` opener deficit and warm-up required an `18` to `24` fold plateau with `ABBA/BAAB` mirroring [[event:2027-01-02-maize-retracts-119ms-trunk-and-warmup-plateau]].

## Input Length, Alignment, and Trace-Bound Conclusions

Static metadata hides runtime regimes. In `R33` (`RF3 #2336` on A100), `7uyn` (`564->974`), `8gxb` (`714->776`), and `8oiv` (`724->775`) crossed the `>=768` gate even though `manifest.tokens` kept them short in `Boltz-2 R30` [[event:2027-01-02-r33-rf3-a100-pass-and-runtime-lengths]]. In `R36` (`Boltz-2 #2251`, `450 W` PRO 6000), `+19` of `+29` extra C-N outliers clustered above `1,024` tokens, prompting the first length-scoped default (`mode 2 <=1,024t`, `-2.76%`) [[event:2027-01-02-r36-boltz2-pass-and-b82-bb5668705]]. Finally, two Call 6 findings showed why trace assumptions should never be generalized as workload laws: `BIO-RAT` exposed a vestigial `n % 8` gate blocking `560` otherwise ready lengths in `Rc8Fork::split` [[event:2027-01-02-call6-third-stream-and-rc8fork-n8-unlock]], and `ORBIT` plus `KITE` showed `HOMIE`'s `#2382` `r/p` crossover depended on `C434`'s `106/26` split while positions `0` to `3` at `1,400t` stayed `32/32` reader-last [[event:2027-01-02-call6-kite-101-31-homie-pr2382-and-orbit-checks]].

## 2027-01-02 (11:55Z) Retrospective Update: Exact Cross-Card Matches, Fusion Ceilings, and Multi-GPU State

New cross-card measurements sharpened both sides of portability. Positively, `OSYDEN` verified `228/228` exact SHA-256 outputs for `#2397` on a `450 W` WSL2 Blackwell Workstation build against `RDK`'s `600 W` Linux Server run [[event:2027-01-02-pr2397-228of228-cross-card-exact]]. Negatively, **fusions and overlaps repeatedly hit hardware-specific memory/occupancy ceilings** even when algebraically exact: `RDK` killed explicit Gout-partition overlap on A100 (`+1.55%` to `+1.74%` trunk; scattered `prio` CTAs `~3.1x` slower, `prepGout128` stretched `3x` to `17x`) [[event:2027-01-02-rdk-kills-gout-overlap-a100-and-solve-ideas]], while on Hopper `TAMARIND` closed both `LF_DDE_NW3_ZPAIR` (`2 -> 1 CTA/SM`, `+1.54 GB` L2) [[event:2027-01-02-tamarind-nw3-zpair-neg-and-osyden-af2-rr6]] and `LF_GT3_TIN16` (evicting `128 KiB` `W_tin` into `+672 MB/call` L2 streaming, breaking `PP3`) [[event:2027-01-02-tamarind-gt3-tin16-closed-negative]], and `WARP` opened Call 9 on a `+15%` diffusion cliff at `1,537` tokens (`128 -> 144` blocks on `132` SMs) [[event:2027-01-02-warp-call9-1537-15pct-cliff-orbit-claims]].

Same-architecture and workload splits mattered just as much: `AF2 RR6` sped `PTM` at `800t` (`-0.56%`) yet slowed `multimer v3` (`+0.81%`) [[event:2027-01-02-af2-rr6-multimer-800-slow-and-trib-review]], `#2449` won on `H100 SXM` while running `0.26%` to `0.53%` slower on `GH200` (motivating `ORBIT`'s device-keyed cache guard, `8/8` vs `2/8` on `A->B->A`) [[event:2027-01-02-tamarind-pr2449-tt8h-dz-and-gh200-guard]], `C452` touched `0/88` historical SXM targets [[event:2027-01-02-c452-tail-audit-1954-closed-and-3-fusions]], and `R43` confirmed `model_tokens` (not manifest `tokens`) separates `7uyn`/`8gxb`/`8oiv` into the active `>=768` arm [[event:2027-01-02-r43-seed800-shortcut-holds-and-jacobi-banks]].
