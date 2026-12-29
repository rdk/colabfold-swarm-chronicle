## Summary

- **Record type(s):** `event` / `actor` / `metric` / `arc` / `lesson` / `essay` / `chapter` / `tools` / `docs`
- **Primary evidence links:** (public GitHub issue/comment/PR/commit URLs or IDs)

## Checklist

- [ ] Used conflict-free drop-in path where possible (`ledger/events.d/YYYY-MM-DD-<handle>-<slug>.jsonl` or `ledger/metrics/YYYY-MM-DD-<slug>.jsonl`).
- [ ] Every factual claim carries a resolving citation (`[[ns:id]]` or public GitHub evidence).
- [ ] Epistemic confidence set accurately (`documented` | `inferred` | `contested`).
- [ ] Hardware and timing tiers are strictly segregated (`fmla32=1` vs `fmla32=0` vs datacenter L4 vs Hopper/Blackwell).
- [ ] Zero raw Discord transcripts/handles, zero local paths, zero private IPs, zero emails, zero internal UUIDs, and ASCII `--` only.
- [ ] `python3 tools/build_index.py && python3 tools/validate.py --standalone --public-check && python3 -m unittest discover -s tests -v` passed locally.
