#!/usr/bin/env python3
"""Deterministic, pure-stdlib FT-style SVG article chart generator with XML & bounds checks."""

from __future__ import annotations

import html
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

CHRON_ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = CHRON_ROOT / "media" / "figures"

FONT_SANS = 'Lato, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
FONT_SERIF = 'Georgia, "Iowan Old Style", "Palatino Linotype", serif'
FONT_MONO = 'ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace'

C = {
    "bg": "var(--bg, #FFF1E5)",
    "surface": "var(--surface, #F7E4D4)",
    "surface_strong": "var(--surface-strong, #ECD5C1)",
    "ink": "var(--ink, #262A33)",
    "ink_strong": "var(--ink-strong, #14171D)",
    "muted": "var(--muted, #5F564F)",
    "border": "var(--border, #D8C3B0)",
    "rule": "var(--rule-strong, #33302E)",
    "link": "var(--link, #0D5C75)",
    "link_soft": "var(--link-soft, #E1ECEF)",
    "ochre": "var(--ochre, #8C5A1E)",
    "ochre_soft": "var(--ochre-soft, #F2DFC6)",
    "accent": "var(--accent, #990F3D)",
    "accent_soft": "var(--accent-soft, #F3DCE0)",
    "actor": "var(--actor-ink, #1D5B42)",
    "actor_soft": "var(--actor-soft, #DCECE4)",
}


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def svg_open(w: int, h: int, aria: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(aria)}">\n'
        f'  <rect x="0" y="0" width="{w}" height="{h}" rx="6" fill="{C["bg"]}"/>\n'
    )


def text_el(
    x: float,
    y: float,
    txt: str,
    *,
    size: float = 10.5,
    fill: str | None = None,
    font: str = FONT_SANS,
    weight: int = 400,
    anchor: str = "start",
    letter_spacing: str | None = None,
) -> str:
    ls = f' letter-spacing="{letter_spacing}"' if letter_spacing else ""
    return (
        f'  <text x="{x:.1f}" y="{y:.1f}" fill="{fill or C["ink"]}" font-family="{esc(font)}" '
        f'font-size="{size:.1f}" font-weight="{weight}" text-anchor="{anchor}"{ls}>{esc(txt)}</text>'
    )


def build_caliper_passing_mean() -> str:
    w, h = 680, 444
    out = [
        svg_open(
            w,
            h,
            "Forest plot of R3, R1, R4, and V100 #1153 DockQ mean estimates alongside retained caveats, plus 8g86 calibration shift and Mol-1 adaptive sparse status",
        ),
        text_el(16, 23, "A. PASSING DOCKQ MEANS VS. RETAINED CAVEATS (BATCHES 45 & 46)", size=9.2, fill=C["muted"], weight=700, letter_spacing="0.06em"),
        text_el(664, 23, "DockQ delta (vs. baseline)", size=8.8, fill=C["muted"], anchor="end"),
    ]

    ax_x0, ax_x1 = 216.0, 436.0
    v_min, v_max = -0.008, 0.010

    def x_val(v: float) -> float:
        return ax_x0 + ((v - v_min) / (v_max - v_min)) * (ax_x1 - ax_x0)

    top_y, bot_y = 40.0, 232.0
    for tick in (-0.008, -0.004, 0.0, 0.004, 0.008):
        tx = x_val(tick)
        if tick == 0.0:
            out.append(f'  <line x1="{tx:.1f}" y1="{top_y - 4:.1f}" x2="{tx:.1f}" y2="{bot_y:.1f}" stroke="{C["rule"]}" stroke-width="1.2" stroke-dasharray="3 2.5"/>')
        else:
            out.append(f'  <line x1="{tx:.1f}" y1="{top_y:.1f}" x2="{tx:.1f}" y2="{bot_y:.1f}" stroke="{C["border"]}" stroke-width="0.9"/>')
        lbl = "0.000" if tick == 0.0 else f"{tick:+.3f}"
        out.append(text_el(tx, bot_y + 13, lbl, size=8.2, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    rows = [
        ("R3 Boltz-2 (Ada, s150-161)", 0.0022, 0.0003, 0.0048, "link", "ci", "+0.0022  PASS, Batch 45"),
        ("R3 RF3 (Ada, s150-161)", 0.0006, -0.0060, 0.0083, "link", "ci", "+0.0006  PASS, Batch 45"),
        ("R1 Boltz-2 8b (H100, 48/48)", 0.0000, -0.0023, 0.0020, "link", "ci", "-0.00*   B45 (RF3 OOM 23/48)"),
        ("R1 Boltz-2 16b (H100, 48/48)", 0.0004, -0.0004, 0.0013, "link", "ci", "+0.04*   PASS, Batch 45"),
        ("R4 OpenBind-0 (5090, 504/504)", 0.0027, None, None, "link", "pt", "+0.0027  B46 (0 OOM)"),
        ("R4 Boltz-2 (5090, 480/480)", 0.0032, None, None, "ochre", "pt", "+0.0032  B46 (8oqr OOM excl.)"),
        ("V100 #1153 RF3 (B+C vs A)", -0.0004, None, None, "link", "pt", "-0.0004  PASS, Batch 46"),
        ("V100 #1153 Boltz-2 (B+C vs A)", -0.0030, None, None, "accent", "pt", "-0.0030  B46 (-2.45 pp LB; 8oqr)"),
    ]

    for i, (label, est, lo, hi, col_k, kind, note) in enumerate(rows):
        cy = 52.0 + i * 23.0
        if i % 2 == 1:
            out.append(f'  <rect x="12" y="{cy - 10.5:.1f}" width="656" height="21" rx="3" fill="{C["surface"]}" opacity="0.65"/>')
        col = C[col_k]
        out.append(text_el(16, cy + 3.5, label, size=9.6, fill=C["ink"], weight=600 if col_k in ("accent", "ochre") else 400))
        if lo is not None and hi is not None:
            out.append(f'  <line x1="{x_val(lo):.1f}" y1="{cy:.1f}" x2="{x_val(hi):.1f}" y2="{cy:.1f}" stroke="{col}" stroke-width="2.1" stroke-linecap="round"/>')
            out.append(f'  <line x1="{x_val(lo):.1f}" y1="{cy - 3.6:.1f}" x2="{x_val(lo):.1f}" y2="{cy + 3.6:.1f}" stroke="{col}" stroke-width="1.4"/>')
            out.append(f'  <line x1="{x_val(hi):.1f}" y1="{cy - 3.6:.1f}" x2="{x_val(hi):.1f}" y2="{cy + 3.6:.1f}" stroke="{col}" stroke-width="1.4"/>')
        px = x_val(est)
        if kind == "ci":
            out.append(f'  <circle cx="{px:.1f}" cy="{cy:.1f}" r="4.0" fill="{col}" stroke="{C["bg"]}" stroke-width="1.1"/>')
        else:
            out.append(f'  <polygon points="{px:.1f},{cy - 4.8:.1f} {px + 4.8:.1f},{cy:.1f} {px:.1f},{cy + 4.8:.1f} {px - 4.8:.1f},{cy:.1f}" fill="{col}" stroke="{C["bg"]}" stroke-width="1.0"/>')
        out.append(text_el(448, cy + 3.3, note, size=8.6, fill=col if col_k == "accent" else C["ink"], font=FONT_MONO, weight=600 if col_k == "accent" else 400))

    # Legend below axis
    out.append(f'  <circle cx="22" cy="264" r="3.6" fill="{C["link"]}"/>')
    out.append(text_el(31, 267, "Mean with CI bar (R3, R1)", size=8.4, fill=C["muted"]))
    out.append(f'  <polygon points="154,260 158,264 154,268 150,264" fill="{C["ochre"]}"/>')
    out.append(text_el(163, 267, "Point est. from PLUMB B46 ruling (CI not in summary)", size=8.4, fill=C["muted"]))
    out.append(text_el(664, 267, "*R1 scaled from x100 DockQ", size=8.2, fill=C["muted"], anchor="end"))

    # Divider
    out.append(f'  <line x1="14" y1="281" x2="666" y2="281" stroke="{C["border"]}" stroke-width="1.0"/>')
    out.append(text_el(16, 299, "B. WHERE A SINGLE SUMMARY NUMBER WOULD MISLEAD", size=9.2, fill=C["muted"], weight=700, letter_spacing="0.06em"))

    # Card 1: 8g86 calibration shift
    out.append(f'  <rect x="16" y="310" width="316" height="118" rx="6" fill="{C["surface"]}" stroke="{C["border"]}" stroke-width="1"/>')
    out.append(f'  <rect x="16" y="310" width="316" height="3" rx="1.5" fill="{C["ochre"]}"/>')
    out.append(text_el(28, 330, "#1415 on 8g86 (12 pairs, 960 interfaces)", size=10.0, fill=C["ink_strong"], weight=700))
    out.append(text_el(28, 349, "Confidence (pLDDT)", size=8.8, fill=C["muted"]))
    out.append(f'  <line x1="176" y1="340" x2="176" y2="386" stroke="{C["rule"]}" stroke-width="1.0" stroke-dasharray="2.5 2"/>')
    out.append(f'  <rect x="122" y="342" width="54" height="12" rx="2" fill="{C["ochre"]}"/>')
    out.append(text_el(184, 352, "-4.61 pLDDT", size=9.0, fill=C["ochre"], font=FONT_MONO, weight=700))
    out.append(text_el(28, 376, "Structure (mean lDDT)", size=8.8, fill=C["muted"]))
    out.append(f'  <rect x="176" y="368" width="24" height="12" rx="2" fill="{C["actor"]}"/>')
    out.append(text_el(208, 378, "+0.0083 lDDT", size=9.0, fill=C["actor"], font=FONT_MONO, weight=700))
    out.append(f'  <rect x="28" y="395" width="292" height="22" rx="4" fill="{C["actor_soft"]}"/>')
    out.append(text_el(174, 410, "Calibration shift, not a confirmed worse fold", size=8.7, fill=C["actor"], weight=700, anchor="middle"))

    # Card 2: Mol-1 adaptive sparse
    out.append(f'  <rect x="348" y="310" width="316" height="118" rx="6" fill="{C["surface"]}" stroke="{C["border"]}" stroke-width="1"/>')
    out.append(f'  <rect x="348" y="310" width="316" height="3" rx="1.5" fill="{C["accent"]}"/>')
    out.append(text_el(360, 330, "Mol-1 LF_SPARSE_GRID80_ADAPTIVE=1", size=9.8, fill=C["ink_strong"], font=FONT_MONO, weight=700))
    # Mini horizontal comparison bars (max 11%)
    bx0, bw_max = 456.0, 132.0
    m_bars = [
        ("#1150 ref.", 10.31, "-10.31%", "muted", 349),
        ("1,000t wall", 6.1, "-6.1%", "link", 367),
        ("1,400t wall", 6.6, "-6.6%", "link", 385),
    ]
    for ml, pct, val, ck, my in m_bars:
        out.append(text_el(360, my + 3, ml, size=8.6, fill=C["muted"]))
        out.append(f'  <rect x="{bx0:.1f}" y="{my - 6:.1f}" width="{bw_max:.1f}" height="11" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{bx0:.1f}" y="{my - 6:.1f}" width="{(pct / 11.0) * bw_max:.1f}" height="11" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx0 + bw_max + 7, my + 3, val, size=8.6, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(f'  <rect x="360" y="395" width="292" height="22" rx="4" fill="{C["accent_soft"]}"/>')
    out.append(text_el(506, 410, "conf +20%, 10 A shift: KEPT OFF (3 seed pairs)", size=8.5, fill=C["accent"], weight=700, anchor="middle"))

    out.append("</svg>\n")
    return "\n".join(out)


def build_anvil_c367_hardware() -> str:
    w, h = 680, 382
    out = [
        svg_open(
            w,
            h,
            "H100 SXM speedup comparison keeping default sparse separate from diffusion ToMA, plus cross-card time reductions on RTX 4070 Ti and RTX 5090",
        ),
        text_el(16, 23, "A. H100 SXM SPEEDUP: DEFAULT SPARSE VS. DIFFUSION ToMA (SEPARATE TRACKS)", size=9.1, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]

    ax_x0, ax_x1 = 178.0, 646.0
    v_min, v_max = 2.45, 3.95

    def xs(v: float) -> float:
        return ax_x0 + ((v - v_min) / (v_max - v_min)) * (ax_x1 - ax_x0)

    for tick in (2.5, 2.75, 3.0, 3.25, 3.5, 3.75):
        tx = xs(tick)
        out.append(f'  <line x1="{tx:.1f}" y1="36" x2="{tx:.1f}" y2="128" stroke="{C["border"]}" stroke-width="0.85"/>')
        out.append(text_el(tx, 141, f"{tick:.2f}x", size=8.2, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    # Target lines
    x_t16 = xs(2.61)
    x_t8 = xs(3.87)
    out.append(f'  <line x1="{x_t16:.1f}" y1="36" x2="{x_t16:.1f}" y2="128" stroke="{C["ochre"]}" stroke-width="1.2" stroke-dasharray="3.5 2.5"/>')
    out.append(text_el(x_t16, 32, "16b target 2.61x", size=8.0, fill=C["ochre"], weight=700, anchor="middle"))
    out.append(f'  <line x1="{x_t8:.1f}" y1="36" x2="{x_t8:.1f}" y2="128" stroke="{C["link"]}" stroke-width="1.2" stroke-dasharray="3.5 2.5"/>')
    out.append(text_el(x_t8, 32, "8b target 3.87x", size=8.0, fill=C["link"], weight=700, anchor="end"))

    # Row 1: 8-bit
    y8 = 64.0
    out.append(text_el(16, y8 + 3, "8-bit stack (#1353+#1411+#1443)", size=9.2, fill=C["ink"], weight=600))
    x8a, x8b = xs(3.653931), xs(3.722954)
    out.append(f'  <line x1="{x8a + 5:.1f}" y1="{y8:.1f}" x2="{x8b - 6:.1f}" y2="{y8:.1f}" stroke="{C["rule"]}" stroke-width="1.8"/>')
    out.append(f'  <circle cx="{x8a:.1f}" cy="{y8:.1f}" r="5.0" fill="{C["link"]}" stroke="{C["bg"]}" stroke-width="1.2"/>')
    out.append(f'  <polygon points="{x8b:.1f},{y8 - 5.8:.1f} {x8b + 5.8:.1f},{y8:.1f} {x8b:.1f},{y8 + 5.8:.1f} {x8b - 5.8:.1f},{y8:.1f}" fill="{C["accent"]}" stroke="{C["bg"]}" stroke-width="1.1"/>')
    out.append(text_el(x8a - 11, y8 - 8, "3.654x sparse", size=8.3, fill=C["link"], font=FONT_MONO, weight=700, anchor="end"))
    out.append(text_el(x8b + 9, y8 - 8, "3.723x ToMA*", size=8.3, fill=C["accent"], font=FONT_MONO, weight=700, anchor="middle"))
    out.append(text_el(x8a - 2, y8 + 16, "-1.85% warm (14/14 cells faster)", size=8.1, fill=C["muted"], anchor="middle"))

    # Row 2: 16-bit
    y16 = 107.0
    out.append(text_el(16, y16 + 3, "16-bit stack (#1353+#1411+#1443)", size=9.2, fill=C["ink"], weight=600))
    x16a, x16b = xs(2.690550), xs(2.759161)
    out.append(f'  <line x1="{x16a + 5:.1f}" y1="{y16:.1f}" x2="{x16b - 6:.1f}" y2="{y16:.1f}" stroke="{C["rule"]}" stroke-width="1.8"/>')
    out.append(f'  <circle cx="{x16a:.1f}" cy="{y16:.1f}" r="5.0" fill="{C["ochre"]}" stroke="{C["bg"]}" stroke-width="1.2"/>')
    out.append(f'  <polygon points="{x16b:.1f},{y16 - 5.8:.1f} {x16b + 5.8:.1f},{y16:.1f} {x16b:.1f},{y16 + 5.8:.1f} {x16b - 5.8:.1f},{y16:.1f}" fill="{C["accent"]}" stroke="{C["bg"]}" stroke-width="1.1"/>')
    out.append(text_el(x16b + 10, y16 + 3, "2.691x sparse -> 2.759x ToMA* (-2.49% warm)", size=8.4, fill=C["ink"], font=FONT_MONO))

    # Legend + footnote
    out.append(f'  <circle cx="22" cy="158" r="4.0" fill="{C["link"]}"/>')
    out.append(text_el(31, 161, "Default sparse target", size=8.2, fill=C["muted"]))
    out.append(f'  <polygon points="146,153.5 150.5,158 146,162.5 141.5,158" fill="{C["accent"]}"/>')
    out.append(text_el(155, 161, "*Diffusion ToMA (atom merging off, tracked separately). C367 sparse: 3.659x / 2.689x.", size=8.2, fill=C["muted"]))

    # Divider
    out.append(f'  <line x1="14" y1="175" x2="666" y2="175" stroke="{C["border"]}" stroke-width="1.0"/>')
    out.append(text_el(16, 194, "B. CROSS-CARD TIME REDUCTIONS & MEMORY RELIEF", size=9.1, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    bx0, bw = 236.0, 240.0
    max_pct = 28.0
    for tick in (0, 10, 20):
        tx = bx0 + (tick / max_pct) * bw
        out.append(f'  <line x1="{tx:.1f}" y1="205" x2="{tx:.1f}" y2="338" stroke="{C["border"]}" stroke-width="0.85"/>')
        out.append(text_el(tx, 352, f"-{tick}%" if tick else "0%", size=8.2, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    b_rows = [
        ("RTX 4070 Ti (12 GB) EF2-Fast trunk", 25.8, "-25.8% (1,000t)", "link"),
        ("RTX 4070 Ti (12 GB) EF2-Fast wall", 24.7, "-24.7% (1.33x; -992 MiB peak)", "link"),
        ("RTX 5090 R4 RF3 Gate 1 (1,000t)", 7.19, "-7.19% trunk", "ochre"),
        ("RTX 5090 R4 Boltz-2 trunk (480/480)", 6.75, "-6.75% (+0.0104 DockQ; 8oqr OOM)", "ochre"),
        ("RTX 4070 Ti #1498 encoder (job share)", 0.08, "<0.08% (-4.0..-5.8% encoder)", "muted"),
    ]
    for i, (lbl, pct, val, ck) in enumerate(b_rows):
        ry = 216.0 + i * 25.5
        out.append(text_el(16, ry + 4, lbl, size=9.3, fill=C["ink"]))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6:.1f}" width="{bw:.1f}" height="14" rx="2" fill="{C["surface_strong"]}"/>')
        bar_len = max(3.0, (pct / max_pct) * bw)
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6:.1f}" width="{bar_len:.1f}" height="14" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx0 + bw + 8, ry + 4, val, size=8.3, fill=C["ink"], font=FONT_MONO))

    out.append(text_el(16, 370, "Batch 45 staged on next (05c33d730 / f7b1cca2f). All timings separated strictly by GPU tier.", size=8.1, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_folio_bond_and_layers() -> str:
    w, h = 680, 336
    out = [
        svg_open(
            w,
            h,
            "Dumbbell chart of C-N bond-length spread reduction under the low-16 gate, above a five-layer flow diagram of overnight verification scaffolding",
        ),
        text_el(16, 23, "A. C-N BOND-LENGTH SPREAD RESTORED BY LOW-16 GATE (ANGSTROMS, LOWER IS TIGHTER)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]

    ax_x0, ax_x1 = 228.0, 588.0
    v_max = 0.048

    def xa(v: float) -> float:
        return ax_x0 + (v / v_max) * (ax_x1 - ax_x0)

    for tick in (0.00, 0.01, 0.02, 0.03, 0.04):
        tx = xa(tick)
        out.append(f'  <line x1="{tx:.1f}" y1="36" x2="{tx:.1f}" y2="142" stroke="{C["border"]}" stroke-width="0.85"/>')
        out.append(text_el(tx, 155, f"{tick:.2f} A", size=8.2, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    b_rows = [
        ("Boltz-2 (H100, L40S, PRO 6000)", 0.0305, 0.0129, "-57.7%"),
        ("Protenix-2 (3-card gate)", 0.0434, 0.0213, "-50.9%"),
        ("Hopper B43 (bitmask 55*)", 0.0198, 0.0119, "-39.9%"),
    ]
    for i, (lbl, before, after, drop) in enumerate(b_rows):
        ry = 56.0 + i * 33.0
        xb, xa_pt = xa(before), xa(after)
        out.append(text_el(16, ry + 3.5, lbl, size=9.7, fill=C["ink"], weight=600))
        out.append(f'  <line x1="{xb - 5:.1f}" y1="{ry:.1f}" x2="{xa_pt + 6:.1f}" y2="{ry:.1f}" stroke="{C["rule"]}" stroke-width="2.0"/>')
        # small arrowhead pointing left toward tightened spread
        out.append(f'  <polygon points="{xa_pt + 5.5:.1f},{ry:.1f} {xa_pt + 11.5:.1f},{ry - 3.6:.1f} {xa_pt + 11.5:.1f},{ry + 3.6:.1f}" fill="{C["rule"]}"/>')
        out.append(f'  <circle cx="{xb:.1f}" cy="{ry:.1f}" r="5.0" fill="{C["bg"]}" stroke="{C["accent"]}" stroke-width="2.2"/>')
        out.append(f'  <circle cx="{xa_pt:.1f}" cy="{ry:.1f}" r="5.0" fill="{C["link"]}" stroke="{C["bg"]}" stroke-width="1.2"/>')
        out.append(text_el(xb + 8, ry + 3.2, f"{before:.4f}", size=8.4, fill=C["accent"], font=FONT_MONO, weight=600))
        out.append(text_el(xa_pt - 8, ry + 3.2, f"{after:.4f}", size=8.4, fill=C["link"], font=FONT_MONO, weight=700, anchor="end"))
        out.append(text_el(664, ry + 3.5, drop, size=9.2, fill=C["actor"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(f'  <circle cx="22" cy="173" r="4.0" fill="{C["bg"]}" stroke="{C["accent"]}" stroke-width="2.0"/>')
    out.append(text_el(31, 176, "Before low-16 gate", size=8.2, fill=C["muted"]))
    out.append(f'  <circle cx="136" cy="173" r="4.0" fill="{C["link"]}"/>')
    out.append(text_el(145, 176, "After low-16 gate", size=8.2, fill=C["muted"]))
    out.append(text_el(664, 176, "*LF_DIFF_LOW16_MODELS=55: bitmask (all except Mol-1, Chai-1)", size=8.0, fill=C["muted"], anchor="end"))

    # Divider
    out.append(f'  <line x1="14" y1="193" x2="666" y2="193" stroke="{C["border"]}" stroke-width="1.0"/>')
    out.append(text_el(16, 212, "B. THE FIVE OVERNIGHT VERIFICATION LAYERS (00:00Z TO 08:20Z)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    layers = [
        ("1. BOND GATE", "C-N spread in A", "#1234 OB0-only", "link"),
        ("2. SAME-PAIR", "558/1,320 IDs", "kit #12 --joint", "link"),
        ("3. FROZEN NEXT", "~2h B42 cadence", "subset-961 R1-R5", "ochre"),
        ("4. OPEN BENCHES", "IMA & ticket race", "scorer reuse bug", "accent"),
        ("5. DOUBT LOGGED", "8g86 calibration", "8v52; 78-83", "actor"),
    ]
    bw_box, bh_box, gap = 118.0, 82.0, 15.0
    for i, (step, l1, l2, ck) in enumerate(layers):
        bx = 15.0 + i * (bw_box + gap)
        by = 226.0
        out.append(f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bw_box:.1f}" height="{bh_box:.1f}" rx="7" fill="{C["surface"]}" stroke="{C["border"]}" stroke-width="1.0"/>')
        out.append(f'  <rect x="{bx:.1f}" y="{by:.1f}" width="{bw_box:.1f}" height="4" rx="2" fill="{C[ck]}"/>')
        cx = bx + bw_box / 2.0
        out.append(text_el(cx, by + 25, step, size=8.3, fill=C[ck], weight=700, anchor="middle", letter_spacing="0.04em"))
        out.append(text_el(cx, by + 48, l1, size=8.9, fill=C["ink_strong"], weight=600, anchor="middle"))
        out.append(text_el(cx, by + 66, l2, size=8.2, fill=C["muted"], font=FONT_MONO, anchor="middle"))
        if i < len(layers) - 1:
            ax_l = bx + bw_box + 2.5
            ax_r = bx + bw_box + gap - 2.5
            ay_m = by + bh_box / 2.0
            out.append(f'  <line x1="{ax_l:.1f}" y1="{ay_m:.1f}" x2="{ax_r - 3:.1f}" y2="{ay_m:.1f}" stroke="{C["rule"]}" stroke-width="1.5"/>')
            out.append(f'  <polygon points="{ax_r:.1f},{ay_m:.1f} {ax_r - 4.5:.1f},{ay_m - 3.2:.1f} {ax_r - 4.5:.1f},{ay_m + 3.2:.1f}" fill="{C["rule"]}"/>')

    out.append(text_el(16, 325, "Physical geometry, matched scoring, frozen branches, independent testers, and explicit uncertainty together decide what ships.", size=8.1, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_almanac_nvfp4_and_b44() -> str:
    w, h = 680, 388
    out = [
        svg_open(
            w,
            h,
            "Blackwell NVFP4 and MXFP4 throughput relative to MXFP8 alongside MXFP6 throttling, plus Batch 44 and R1 gate completion and corroboration",
        ),
        text_el(16, 23, "A. BLACKWELL sm_120a / sm_121a ISA THROUGHPUT RELATIVE TO MXFP8 (agents #88)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]

    bx0, bw = 208.0, 266.0
    v_max = 2.2

    def xmul(v: float) -> float:
        return bx0 + (v / v_max) * bw

    for tick in (0.0, 0.5, 1.0, 1.5, 2.0):
        tx = xmul(tick)
        if tick == 1.0:
            out.append(f'  <line x1="{tx:.1f}" y1="36" x2="{tx:.1f}" y2="132" stroke="{C["rule"]}" stroke-width="1.2" stroke-dasharray="3 2.5"/>')
        else:
            out.append(f'  <line x1="{tx:.1f}" y1="36" x2="{tx:.1f}" y2="132" stroke="{C["border"]}" stroke-width="0.85"/>')
        out.append(text_el(tx, 145, f"{tick:.1f}x", size=8.2, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    isa_rows = [
        ("NVFP4 / MXFP4 + Had-16", 1.99, "1.99x  1,975 TF 5090; 502 TF GB10", "link"),
        ("MXFP8 (baseline reference)", 1.00, "1.00x  baseline", "muted"),
        ("MXFP6 (RTX 5090)", 0.50, "0.50x  throttled on RTX 5090", "accent"),
    ]
    for i, (lbl, mult, note, ck) in enumerate(isa_rows):
        ry = 53.0 + i * 29.0
        out.append(text_el(16, ry + 4, lbl, size=9.6, fill=C["ink"], weight=600 if ck != "muted" else 400))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 7:.1f}" width="{bw:.1f}" height="16" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 7:.1f}" width="{(mult / v_max) * bw:.1f}" height="16" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx0 + bw + 8, ry + 4, note, size=8.3, fill=C[ck] if ck == "accent" else C["ink"], font=FONT_MONO, weight=600 if ck == "accent" else 400))

    out.append(text_el(16, 164, "mxf4nvf4.m16n8k64 instruction benchmark posted by R (07:22:44Z); opt-in PR #1457 opened.", size=8.1, fill=C["muted"]))

    # Divider
    out.append(f'  <line x1="14" y1="179" x2="666" y2="179" stroke="{C["border"]}" stroke-width="1.0"/>')
    out.append(text_el(16, 198, "B. 07:22Z TO 08:20Z GATE COMPLETION & VERIFICATION STATUS", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Left completion bars
    gx0, gbw = 176.0, 166.0
    g_rows = [
        ("B44 L40 (AZ-CLAUDE)", 70, 70, "70/70 byte match", "link"),
        ("B44 PRO 6000 (VBIO)", 42, 42, "42/42 byte match", "link"),
        ("R1 Boltz-2 (PLUMB)", 48, 48, "48/48 PASS (B45)", "actor"),
        ("R1 RF3 (GENIE)", 23, 48, "23/48 OOM, restart", "ochre"),
    ]
    for i, (lbl, num, den, note, ck) in enumerate(g_rows):
        ry = 222.0 + i * 34.0
        pct = num / den
        out.append(text_el(16, ry + 4, lbl, size=9.3, fill=C["ink"], weight=600))
        out.append(f'  <rect x="{gx0:.1f}" y="{ry - 6.5:.1f}" width="{gbw:.1f}" height="15" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{gx0:.1f}" y="{ry - 6.5:.1f}" width="{pct * gbw:.1f}" height="15" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(gx0 + gbw + 7, ry + 4, note, size=8.0, fill=C[ck], font=FONT_MONO, weight=700))

    out.append(text_el(16, 365, "R1 Boltz-2: 8b -0.00 [-0.23,+0.20], 16b +0.04 [-0.04,+0.13] x100 DockQ. CUDA #1478 landed 7 fixes on main.", size=8.0, fill=C["muted"]))

    # Right summary card
    out.append(f'  <rect x="448" y="209" width="218" height="148" rx="6" fill="{C["surface"]}" stroke="{C["border"]}" stroke-width="1"/>')
    out.append(f'  <rect x="448" y="209" width="218" height="3" rx="1.5" fill="{C["link"]}"/>')
    out.append(text_el(460, 229, "Cross-Checks & Rulings", size=9.8, fill=C["ink_strong"], font=FONT_SERIF, weight=700))
    items = [
        ("#1365 corroborated", "HOMIE -5.8% | RDK -5.83%", "link"),
        ("8g86 (12 pairs)", "pLDDT -4.61 | lDDT +0.0083", "actor"),
        ("8v52 RF3 s304", "NOT REPRODUCED (0-BYTE)", "muted"),
        ("R5 PRO 6000", "Closed +0.58/+1.27/+0.55%", "ochre"),
        ("OpenDDE 72-77", "CI miss -> 78-83 granted", "accent"),
    ]
    for idx, (head, sub, ck) in enumerate(items):
        iy = 248.0 + idx * 21.0
        out.append(f'  <circle cx="462" cy="{iy - 3:.1f}" r="2.6" fill="{C[ck]}"/>')
        out.append(text_el(470, iy, f"{head}:", size=8.1, fill=C["ink_strong"], weight=700))
        out.append(text_el(470, iy + 9.5, sub, size=7.8, fill=C["muted"], font=FONT_MONO))

    out.append("</svg>\n")
    return "\n".join(out)


def audit_svg(name: str, svg_text: str) -> list[str]:
    errs: list[str] = []
    if "\u2014" in svg_text:
        errs.append(f"{name}: contains Unicode em-dash U+2014")
    if re.search(r"\s--\s", svg_text):
        errs.append(f"{name}: contains prose ' -- '")
    try:
        root = ET.fromstring(svg_text)
    except ET.ParseError as exc:
        return [f"{name}: malformed XML: {exc}"]
    vb = root.attrib.get("viewBox", "")
    parts = vb.split()
    if len(parts) != 4:
        errs.append(f"{name}: missing/invalid viewBox {vb!r}")
        return errs
    _, _, vw, vh = [float(x) for x in parts]
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag == "text":
            x = float(elem.attrib.get("x", "0"))
            y = float(elem.attrib.get("y", "0"))
            if x < -1 or x > vw + 1 or y < 0 or y > vh + 1:
                errs.append(f"{name}: text out of bounds ({x},{y}) for {elem.text!r}")
        for attr in ("fill", "stroke"):
            val = elem.attrib.get(attr, "")
            if val.startswith("var(") and "#" not in val:
                errs.append(f"{name}: CSS var {val!r} missing #hex fallback")
    return errs


def main() -> int:
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    charts = {
        "window-2026-12-30-07z-to-10z-passing-mean.svg": build_caliper_passing_mean(),
        "breaking-2026-12-30-c367-toma-hardware-snapshot.svg": build_anvil_c367_hardware(),
        "editorial-2026-12-30-bond-gate-and-scaffolding.svg": build_folio_bond_and_layers(),
        "breaking-2026-12-30-nvfp4-and-b44-gates.svg": build_almanac_nvfp4_and_b44(),
    }
    all_errs: list[str] = []
    for fname, content in charts.items():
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
