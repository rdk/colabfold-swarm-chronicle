#!/usr/bin/env python3
"""Deterministic, pure-stdlib FT-style SVG article chart generator with XML & bounds checks."""

from __future__ import annotations

import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
CHRON_ROOT = TOOLS_DIR.parent
FIG_DIR = CHRON_ROOT / "media" / "figures"

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from charts import batch_latest, dispatches_dec29, dispatches_dec30, features, latest_pulse, library
from charts.common import audit_svg


def collect_charts() -> dict[str, object]:
    merged: dict[str, object] = {}
    for mod in (batch_latest, dispatches_dec30, dispatches_dec29, library, latest_pulse, features):
        for fname, builder in mod.CHARTS.items():
            if fname in merged:
                raise ValueError(f"Duplicate chart filename: {fname}")
            merged[fname] = builder
    return merged


def main() -> int:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    charts = collect_charts()
    all_errs: list[str] = []
    for fname, builder in charts.items():
        content = builder()
        all_errs.extend(audit_svg(fname, content))
        path = FIG_DIR / fname
        path.write_text(content, encoding="utf-8")
        print(f"wrote {path.relative_to(CHRON_ROOT)} ({len(content)} bytes)")
    if all_errs:
        for e in all_errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print(f"audit OK: {len(charts)} SVG chart(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
