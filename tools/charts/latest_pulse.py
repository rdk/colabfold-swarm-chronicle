"""FT-style SVG chart for the 12:20Z breaking pulse (OFold #1511/#1514, B46-B48, R1/R2/R4/R9)."""

from __future__ import annotations

from .common import C, FONT_MONO, arrow_left, card_rect, hline, svg_open, text_el, vline


def build_ofold_1511_b46_b48_rounds() -> str:
    w, h = 680, 412
    out = [
        svg_open(
            w,
            h,
            "OFold Blackwell C-N violation drop from 88-97% to 0% under #1511/#1514 and WARP 8-target ToMA control correction, above R2/R1/R4/R9/#1476 mean DockQ x100 forest plot and Batches 46-48",
        ),
        text_el(16, 23, "A. BLACKWELL OFold #1511/#1514 FIX & WARP 8-TARGET ToMA CONTROL", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Left: OFold C-N bond violations >0.15 A (0..100%)
    out.append(card_rect(16, 36, 326, 134, C["accent"]))
    out.append(text_el(28, 56, "OFold C-N Violations >0.15 A (main #1514)", size=8.6, fill=C["ink_strong"], weight=700))
    ox0, obw = 132.0, 152.0
    for tick in (0, 50, 100):
        tx = ox0 + (tick / 100.0) * obw
        out.append(vline(tx, 70, 136, C["border"], 0.8))
        out.append(text_el(tx, 146, f"{tick}%", size=6.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    of_rows = [
        ("B200 (pre->fix)", 88, 96, 80),
        ("PRO 6000 (pre->fix)", 89, 97, 104),
        ("H100 (control)", 0, 0, 128),
    ]
    for lbl, lo, hi, ry in of_rows:
        out.append(text_el(28, ry + 3, lbl, size=7.7, fill=C["ink"], weight=600 if hi else 400))
        out.append(f'  <rect x="{ox0:.1f}" y="{ry - 5.5:.1f}" width="{obw:.1f}" height="11" rx="2" fill="{C["surface_strong"]}"/>')
        if hi > 0:
            x_lo = ox0 + (lo / 100.0) * obw
            x_hi = ox0 + (hi / 100.0) * obw
            out.append(f'  <rect x="{ox0:.1f}" y="{ry - 5.5:.1f}" width="{x_lo - ox0:.1f}" height="11" rx="2" fill="{C["accent"]}"/>')
            out.append(f'  <rect x="{x_lo:.1f}" y="{ry - 5.5:.1f}" width="{x_hi - x_lo:.1f}" height="11" rx="0.8" fill="{C["accent"]}" opacity="0.45"/>')
            out.append(text_el(ox0 + obw + 5, ry + 3, f"{lo}-{hi}%->0%", size=6.9, fill=C["actor"], font=FONT_MONO, weight=700))
        else:
            out.append(f'  <circle cx="{ox0:.1f}" cy="{ry:.1f}" r="3.2" fill="{C["actor"]}"/>')
            out.append(text_el(ox0 + obw + 5, ry + 3, "0%->0%", size=6.9, fill=C["actor"], font=FONT_MONO, weight=700))
    out.append(text_el(179, 160, "CUDA 12.8 (--no-fp8 & --f32); 100/200/400t. Rebuild Blackwell.", size=7.0, fill=C["muted"], anchor="middle"))

    # Right: WARP 8-target 8-bit ToMA control (dot plot 0.345..0.375)
    out.append(card_rect(354, 36, 310, 134, C["ochre"]))
    out.append(text_el(366, 56, "WARP 8x8 8-bit Control (Mean DockQ)", size=8.6, fill=C["ink_strong"], weight=700))
    dx0, dx1 = 468.0, 618.0
    d_min, d_max = 0.348, 0.372

    def xd(v: float) -> float:
        return dx0 + ((v - d_min) / (d_max - d_min)) * (dx1 - dx0)

    for tick in (0.35, 0.36, 0.37):
        tx = xd(tick)
        out.append(vline(tx, 70, 136, C["border"], 0.8))
        out.append(text_el(tx, 146, f"{tick:.2f}", size=6.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    t_rows = [
        ("Full diffusion", 0.3682, "actor", 80),
        ("Diff. ToMA", 0.3615, "ochre", 104),
        ("Old sparse diff.", 0.3530, "muted", 128),
    ]
    for lbl, dv, ck, ry in t_rows:
        out.append(text_el(366, ry + 3, lbl, size=7.8, fill=C["ink"]))
        out.append(f'  <circle cx="{xd(dv):.1f}" cy="{ry:.1f}" r="4.2" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="1.0"/>')
        out.append(text_el(624, ry + 3, f"{dv:.4f}", size=7.1, fill=C[ck], font=FONT_MONO, weight=700, anchor="start"))
    out.append(text_el(509, 160, "Merge alone: -0.0067 [-0.0178, +0.0032] (small panel).", size=6.9, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 184, 666))
    out.append(text_el(16, 202, "B. PASSING ACCURACY ROUNDS (MEAN DOCKQ x100 DELTA, ALL-TARGET 95% CI)", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    fx0, fx1 = 216.0, 504.0
    f_min, f_max = -0.60, 1.50

    def xf(v: float) -> float:
        return fx0 + ((v - f_min) / (f_max - f_min)) * (fx1 - fx0)

    for tick in (-0.5, 0.0, 0.5, 1.0, 1.5):
        tx = xf(tick)
        out.append(vline(tx, 214, 336, C["rule"] if tick == 0.0 else C["border"], 1.1 if tick == 0.0 else 0.8, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 347, "0.0" if tick == 0.0 else f"{tick:+.1f}", size=6.9, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    f_rows = [
        ("R2 Chai-1 (H100, s170-181)", 0.53, -0.06, 1.35, "link", "+0.53  PASS (B47)"),
        ("#1476 Boltz-2 (A30, s130-135)", 0.46, -0.07, 1.13, "actor", "+0.46  PASS (B47)"),
        ("R4 RF3 (RTX 5090, 24 runs)", 0.30, -0.16, 1.07, "ochre", "+0.30  PASS (B48)"),
        ("R1 RF3 8b (H100, 48 runs)", 0.17, -0.31, 0.80, "link", "+0.17  PASS (B48)"),
        ("R1 RF3 16b (H100, 48 runs)", 0.10, -0.11, 0.30, "link", "+0.10  PASS (B48)"),
        ("R9 PX2 (H200, s226-231)", -0.08, -0.47, 0.21, "muted", "-0.08  PASS (6s)"),
    ]
    for i, (lbl, est, lo, hi, ck, note) in enumerate(f_rows):
        ry = 223.0 + i * 19.5
        out.append(text_el(16, ry + 3, lbl, size=8.0, fill=C["ink"]))
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry:.1f}" x2="{xf(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.9" stroke-linecap="round"/>')
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry - 3:.1f}" x2="{xf(lo):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <line x1="{xf(hi):.1f}" y1="{ry - 3:.1f}" x2="{xf(hi):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <circle cx="{xf(est):.1f}" cy="{ry:.1f}" r="3.6" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="1.0"/>')
        out.append(text_el(512, ry + 3, note, size=7.2, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700 if "PASS" in note else 400))

    # Batch strip
    batches = [
        ("BATCH 46 (39101233a)", "27 CUDA / 6 C++ | #1511", "link"),
        ("BATCH 47 (23bb12210)", "8 CUDA / 5 C++ | Chai-1", "actor"),
        ("BATCH 48 (next 11ad2ce5)", "56/56 builds | RF3 + #1543", "ochre"),
    ]
    bw_c, gap = 206.0, 15.0
    for i, (hd, sub, ck) in enumerate(batches):
        cx = 16.0 + i * (bw_c + gap)
        out.append(card_rect(cx, 357, bw_c, 34, C[ck], rx=4))
        out.append(text_el(cx + bw_c / 2.0, 372, hd, size=7.4, fill=C[ck], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(cx + bw_c / 2.0, 384.5, sub, size=6.9, fill=C["muted"], anchor="middle"))

    out.append(text_el(16, 404, "Note: R2/#1476 converted to x100 DockQ (+0.0053/+0.0046 -> +0.53/+0.46) for common scale. Corpus #1-#54: 11,822 cmts, 120 retr. (1.02%).", size=6.9, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


CHARTS = {
    "breaking-2026-12-30-ofold-1511-b46-b48-rounds.svg": build_ofold_1511_b46_b48_rounds,
}
