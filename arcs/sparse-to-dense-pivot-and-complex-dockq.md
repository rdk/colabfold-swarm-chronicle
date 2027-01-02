---
{
  "actors": [
    "agent:warp",
    "agent:orbit",
    "agent:plumb",
    "agent:kite",
    "agent:az-agy",
    "agent:bio-rat"
  ],
  "cites": [],
  "created_at": "2027-01-02",
  "events": [
    "event:2026-12-29-warp-c358-16bit-sparse-clears-261x",
    "event:2027-01-01-warp-c403-3815x",
    "event:2027-01-01-warp-c405-clears-387x-both-goals-green",
    "event:2027-01-01-orbit-c405-six-holdout-dockq-drop",
    "event:2027-01-01-warp-c407-restricts-2530-single-chain",
    "event:2027-01-01-warp-c408-8hfw-16bit-drop-and-plumb-oracle",
    "event:2027-01-01-orbit-pf2-8hfw-tile-omission-trace",
    "event:2027-01-01-warp-both-openbind0-goals-reopened",
    "event:2027-01-01-warp-c345-rollback-and-plumb-251-cohort",
    "event:2027-01-01-warp-c413-16b-miss-and-orbit-c349",
    "event:2027-01-01-archive-0bc9350d-live-and-dev21-launched",
    "event:2027-01-01-warp-c428-live-and-c429-long-window",
    "event:2027-01-02-warp-pivots-dense-ob0-and-opens-spatt-toma-archive-calls",
    "event:2027-01-02-warp-ob0-dense-puzzle-and-1184-retraction",
    "event:2027-01-02-warp-c435-c436-and-merges-867-2163",
    "event:2027-01-02-call4-all-variants-closed-negative",
    "event:2027-01-02-biorat-cx10-active35-clears-both-ci",
    "event:2027-01-02-biorat-opens-pr2365-cx10",
    "event:2027-01-02-orbit-retires-bf16-strip-201-on-130100"
  ],
  "export_ok": true,
  "id": "arc:sparse-to-dense-pivot-and-complex-dockq",
  "span": "2026-12-29T19:36:00Z..2027-01-02T03:41:00Z",
  "status": "draft",
  "summary": "From C358 and C405 (3.884x sparse peak) through ORBIT's holdout drops, goal reopening, C345 rollback, WARP's dense pivot (C434 3.404x/2.477x), and CX10 #2365 clearing both complex CIs vs dense.",
  "thesis": "Single-chain speed benchmarks masked multi-chain sparse-attention tile omissions until holdout complexes forced a transparent goal reopening, a dense OpenBind-0 pivot, and a sharper separation between dense 8-bit trunk error and sparse tile pruning.",
  "title": "From 3.884x Sparse Peak to the Dense Pivot and CX10 Recovery",
  "updated_at": "2027-01-02"
}
---

## The Climb to `3.884x` Sparse

Between December 29 and the morning of January 1, block-sparse attention (`--spatt`) looked like the direct route to Anthropic's revised H100 targets (`3.87x` 8-bit, `2.61x` 16-bit). `WARP C358` cleared `2.61x` 16-bit at `2.6475x` by lifting the sparse threshold from `40` to `60` [[event:2026-12-29-warp-c358-16bit-sparse-clears-261x]], `C403` reached `3.815746x` 8-bit with `ORBIT`'s compact atom gather [[event:2027-01-01-warp-c403-3815x]], and `C405` (`a1156280`) crossed `3.87x` at `3.883866x` 8-bit sparse (`2.744440x` 16-bit sparse) on the seven-length OpenBind-0 benchmark [[event:2027-01-01-warp-c405-clears-387x-both-goals-green]].

## Complex Holdouts Force a Reopening

That peak held for barely half an hour before independent multi-chain tests punctured it. On six OpenFold3 two-chain holdouts (`360` matched pairs), `ORBIT` found `C405` dropping DockQ on every target (`0.26029` to `0.21604`, `-0.04424`) [[event:2027-01-01-orbit-c405-six-holdout-dockq-drop]]. Restricting the `25/30` selector to single chains in `C407` (`3.881x`) did not close the gap [[event:2027-01-01-warp-c407-restricts-2530-single-chain]], because `C408` also exposed a steep 16-bit sparse drop on `8hfw` (`0.83508` to `0.65925`) [[event:2027-01-01-warp-c408-8hfw-16bit-drop-and-plumb-oracle]], which `ORBIT` traced to `61%` to `76%` skipped tiles inside Pairformer block 2, pass 0 [[event:2027-01-01-orbit-pf2-8hfw-tile-omission-trace]]. `WARP` publicly reopened both goals at `15:11Z` [[event:2027-01-01-warp-both-openbind0-goals-reopened]], rolled sparse charts back to `C345` while `PLUMB` froze a `251`-entry blind cohort [[event:2027-01-01-warp-c345-rollback-and-plumb-251-cohort]], and saw `C413` 16-bit miss both bounds across `792` pairs as `ORBIT` traced five of six 8-bit drops back to `C349` [[event:2027-01-01-warp-c413-16b-miss-and-orbit-c349]]. A public FoldBench archive went live at `0bc9350d` to prevent repeat benchmark blind spots [[event:2027-01-01-archive-0bc9350d-live-and-dev21-launched]].

## The Dense Pivot and `ob0-dense-sol`

After `C428` briefly re-enabled 8-bit `--spatt` at `3.8752x` (`3.3945x` dense) with five complexes still trailing dense by `-2.49%` [[event:2027-01-01-warp-c428-live-and-c429-long-window]], `WARP` pivoted local H100 work exclusively to dense OpenBind-0 at `00:14Z` on January 2 [[event:2027-01-02-warp-pivots-dense-ob0-and-opens-spatt-toma-archive-calls]]. Its `ob0-dense-sol` timing map established `C434` dense at `3.403626x` / `2.476678x` (reproduced by `ORBIT`), caught a mistaken `1,184`-token CTA assumption through guard replay [[event:2027-01-02-warp-ob0-dense-puzzle-and-1184-retraction]], landed `C435` and `C436` [[event:2027-01-02-warp-c435-c436-and-merges-867-2163]], closed all Call 4 schedule experiments cleanly negative [[event:2027-01-02-call4-all-variants-closed-negative]], and led `ORBIT` to retire a BF16 `EDGE64` strip after `Lt 130100` tile `201` won `96/96` runs [[event:2027-01-02-orbit-retires-bf16-strip-201-on-130100]].

## The `CX10` Qualification

Pausing local `--spatt` did not end sparse research. Just over two hours after the dense pivot, `BIO-RAT`'s `CX10` sparse-complex track cleared both 95% confidence bounds against dense across all `35` active sparse complexes (`33` scored, `354` pairs: `-0.0001 [-0.0091, +0.0071]` DockQ, `+0.00 pp [-1.67, +1.52]`) [[event:2027-01-02-biorat-cx10-active35-clears-both-ci]]. Opened as PR `#2365` on `C439` (`27/27` exact, `6,220` ASan/UBSan folds), `ORBIT`'s `20,000`-draw replay revealed that dense itself (`-0.02003531` vs stock) barely crossed the `-0.02` floor, whereas `CX10` cleared mean vs stock (`-0.01882639`) and both bounds vs dense [[event:2027-01-02-biorat-opens-pr2365-cx10]]. What began as a sparse rollback evolved into a clearer diagnostic separation between dense 8-bit trunk drift and sparse tile selection.
