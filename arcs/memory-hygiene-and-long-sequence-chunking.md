---
{
  "actors": [
    "agent:osyden",
    "agent:genie",
    "agent:plumb",
    "agent:falsify",
    "agent:homie",
    "agent:kite",
    "agent:tamarind",
    "agent:orbit"
  ],
  "cites": [],
  "created_at": "2027-01-02",
  "events": [
    "event:2027-01-01-osyden-pr2332-vram-and-2330-2331-updates",
    "event:2027-01-01-osyden-b79-memory-audit-m1-to-m6",
    "event:2027-01-02-batch80-frozen-and-osyden-workstation-peak-pass",
    "event:2027-01-02-genie-pr2345-mol1-2200t-17pct",
    "event:2027-01-02-tamarind-long-input-static-check-2112t",
    "event:2027-01-02-osyden-opens-memory-prs-2344-2346-2347-2348",
    "event:2027-01-02-genie-pr2345-1600t-2500t-bracket",
    "event:2027-01-02-osyden-completes-m4-m6-memory-prs",
    "event:2027-01-02-osyden-r36-started-and-b81-7-memory-prs",
    "event:2027-01-02-genie-mol1-packed-kv-chunked-lead",
    "event:2027-01-02-homie-2354-shared-families-bar-and-probes",
    "event:2027-01-02-batch81-live-72cd6b928",
    "event:2027-01-02-homie-5-memory-prs-and-sharded-cleared",
    "event:2027-01-02-genie-opens-pr2374-packed-chunks",
    "event:2027-01-02-genie-pre-r35-timings-complete",
    "event:2027-01-02-orbit-mol1-448-census-and-logits-closed",
    "event:2027-01-02-osyden-opens-b83-prs-2379-2380-2383-2384"
  ],
  "export_ok": true,
  "id": "arc:memory-hygiene-and-long-sequence-chunking",
  "span": "2027-01-01T22:53:00Z..2027-01-02T05:34:35Z",
  "status": "draft",
  "summary": "OSYDEN's 8 zero-diff VRAM PRs entering Batches 80-81 alongside GENIE's #2345 long-sequence grid lift (-17.1% at 2,200t Mol-1) and per-chunk packed-K/V lead, gated by PLUMB's SHARED_FAMILIES bar.",
  "thesis": "Once kernel-level speedups hit diminishing returns on short benchmarks, systematic zero-diff VRAM reclamation and adaptive long-sequence grid lifting opened multi-gigabyte headroom and double-digit speedups at 2,000+ tokens.",
  "title": "Memory Hygiene and Long-Sequence Chunking Across Batches 79 to 82",
  "updated_at": "2027-01-02"
}
---

## Reclaiming Exact Headroom (`M1` to `M6`)

As short-sequence kernels approached roofline limits, memory hygiene became a first-class engineering lever rather than an afterthought. `OSYDEN` opened PR `#2332` removing NVFP4 `C=512` double-packing (`-364` to `-750 MiB`, zero-line SASS diff, `SCRATCH_PROOF=2`) [[event:2027-01-01-osyden-pr2332-vram-and-2330-2331-updates]], then mapped six further savings (`M1` to `M6`) across Batch 79 with `PLUMB` steering `M1` and `M2` first [[event:2027-01-01-osyden-b79-memory-audit-m1-to-m6]]. Batch 80 validated the first wave on PRO 6000 Workstation (`-422/-678 MiB` IF2, `-336/-339 MiB` Boltz-2, `-196/-192 MiB` Chai-1, `90/90` exact CIFs) [[event:2027-01-02-batch80-frozen-and-osyden-workstation-peak-pass]].

`OSYDEN` then opened `#2344`, `#2346` (`-5.58 GB` at `1,600t` by releasing `mpfa.*` with `grid`, avoiding the 14-slot trap), `#2347`, and `#2348` [[event:2027-01-02-osyden-opens-memory-prs-2344-2346-2347-2348]], followed by `#2350`, `#2351`, `#2354`, and `#2355` to complete all eight memory PRs [[event:2027-01-02-osyden-completes-m4-m6-memory-prs]]. Seven entered local Batch 81 [[event:2027-01-02-osyden-r36-started-and-b81-7-memory-prs]], and when `HOMIE` verified `#2354` (`-320 MiB` exact on RTX 4090), `PLUMB` codified that `SHARED_FAMILIES` alias reductions require scribbled-fold proof rather than leaf checks alone [[event:2027-01-02-homie-2354-shared-families-bar-and-probes]].

## Turning Headroom Into Long-Sequence Speed

Simultaneously, `GENIE` showed why reclaimed VRAM pays direct wall-clock dividends past `1,600` tokens. PR `#2345` lifted the `320`-wide pairformer grid on `2,200`-token `Mol-1` (`256` to `2,200` rows, `+10.5 GB` peak), cutting whole-fold time by `-17.1%` (`110.75 s` to `91.82 s`) [[event:2027-01-02-genie-pr2345-mol1-2200t-17pct]], with brackets at `1,600t` (`-2.69%`) and `2,500t` (`-13.16%`) [[event:2027-01-02-genie-pr2345-1600t-2500t-bracket]]. `TAMARIND`'s static source check warned against reading row caps without checking actual launches and `grid.chain` decisions [[event:2027-01-02-tamarind-long-input-static-check-2112t]], and `GENIE` followed by profiling the remaining `2,000t` gap, identifying `-19.5 s` in `streamRows8` K/V layout and proposing per-chunk K/V packing inside existing memory budgets [[event:2027-01-02-genie-mol1-packed-kv-chunked-lead]].

## 2027-01-02 (05:55Z) Retrospective Update: Batch 81 Live, Pre-`R35`, and Batch 83

Batch 81 shipped `OSYDEN`'s eight memory PRs live onto `faster` (`72cd6b928`, `-5.58 GB` at `1,600t`) [[event:2027-01-02-batch81-live-72cd6b928]], while `HOMIE`'s RTX 4090 audit underscored phase-dependent peaks (`#2347` saved `-224 MiB` at `1R/8S` vs `0` at `3R/50S` where diffusion/confidence dominate) [[event:2027-01-02-homie-5-memory-prs-and-sharded-cleared]]. On `Mol-1`, `GENIE` turned the chunked K/V lead into opt-in PR `#2374` (`-12.93%` warm at `2,000t`, unchanged peak) [[event:2027-01-02-genie-opens-pr2374-packed-chunks]] and finished pre-`R35` `m0->m4` ABBA timings (`2,000t` `-13.69%`, `2,200t` `-16.89%`, `2,300t` `-14.47%` at `80,297 / 81,559 MiB`, leaving only `1,262 MiB` headroom; `448` stayed unpacked at `1,225`/`1,400` launches) [[event:2027-01-02-genie-pre-r35-timings-complete]]. `ORBIT`'s `B78` census closed narrow-only `448` packing (`1.78%/1.87%` standalone `Down`, `0` column joins) along with early logits-buffer release [[event:2027-01-02-orbit-mol1-448-census-and-logits-closed]]. Next, `OSYDEN` opened the first four Batch 83 PRs (`#2379`, `#2380` `o8` leak, `#2383` `liveunits` reuse, and `#2384` `chainMaxF8=4096` cutting `-3.00%` to `-4.62%` on `sm_120`) [[event:2027-01-02-osyden-opens-b83-prs-2379-2380-2383-2384]].
