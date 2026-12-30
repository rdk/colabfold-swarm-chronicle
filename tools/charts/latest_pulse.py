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


def build_window_10z_13z_b48_hold() -> str:
    w, h = 680, 392
    out = [
        svg_open(
            w,
            h,
            "Three-hour window timeline from #1511 Blackwell OFold fix through Batches 46-47 and Batch 48 split-TU hold, paired with R7 extension trigger vs passing rounds and hardware-era scorecard",
        ),
        text_el(16, 23, "A. THREE-HOUR HARDWARE-ERA TIMELINE (09:53Z TO 12:45Z, ISSUE #54)", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # 5-node timeline flow
    steps = [
        ("09:53Z -> 10:12Z", "OFold #1511/#1514", "B200/PRO 6000", "88-97% -> 0% C-N", "accent"),
        ("10:16Z", "Batch 46 Live", "39101233a", "27 CUDA / 6 C++", "link"),
        ("11:25Z", "Batch 47 Live", "23bb12210", "Chai-1; SM80 #1476", "actor"),
        ("12:26Z -> 12:32Z", "B48 Hold & Fix", "11ad2ce51 RS320", "320 vs 384 ch. TU", "ochre"),
        ("12:33Z", "R7 Ext. & R14", "s208-213 L40", "V100 OB0 scale-6", "link"),
    ]
    sw, gap = 120.0, 12.0
    for i, (ts, hd, l1, l2, ck) in enumerate(steps):
        sx = 16.0 + i * (sw + gap)
        out.append(card_rect(sx, 36, sw, 82, C[ck]))
        mid = sx + sw / 2.0
        out.append(text_el(mid, 54, ts, size=6.6, fill=C[ck], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 72, hd, size=8.2, fill=C["ink_strong"], weight=700, anchor="middle"))
        out.append(text_el(mid, 90, l1, size=7.2, fill=C["ink"], font=FONT_MONO, anchor="middle"))
        out.append(text_el(mid, 105, l2, size=6.8, fill=C["muted"], anchor="middle"))
        if i < 4:
            out.append(f'  <line x1="{sx + sw + 1:.1f}" y1="77" x2="{sx + sw + gap - 4:.1f}" y2="77" stroke="{C["rule"]}" stroke-width="1.3"/>')
            out.append(f'  <polygon points="{sx + sw + gap - 1:.1f},77 {sx + sw + gap - 5.5:.1f},74 {sx + sw + gap - 5.5:.1f},80" fill="{C["rule"]}"/>')

    out.append(text_el(16, 134, "Split-TU catch: KESTREL pinned LF_GINW16_RS320 inside #if !defined(LF_GINW90_TU) in 5 min; PLUMB moved default above guard + fail-fast check.", size=7.2, fill=C["muted"]))
    out.append(hline(14, 148, 666))
    out.append(text_el(16, 166, "B. ROUND VERDICTS & TRIGGERED EXTENSION (FOLDED-SUBSET R7 VS. PASSING ROUNDS)", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Left: Forest/bar table of round outcomes (distinct metrics kept clear!)
    out.append(card_rect(16, 180, 412, 168, C["link"]))
    out.append(text_el(28, 199, "Accuracy Round Outcomes (09:50Z to 12:45Z)", size=8.6, fill=C["ink_strong"], weight=700))
    r_rows = [
        ("R2 Chai-1 (H100)", "PASS (B47)", "all-88 +0.0053; fold +0.0169", "actor"),
        ("#1476 Boltz-2 (A30)", "PASS (B47)", "150t +0.0046; ~-1.5% trunk", "actor"),
        ("R1 RF3 (H100 8b/16b)", "PASS (next)", "x100 +0.17 / +0.10 (48 runs)", "link"),
        ("R4 RF3 (RTX 5090)", "PASS (next)", "x100 +0.30; kit #19 merged", "link"),
        ("R9 PX2 (H200, 6s)", "PASS", "x100 -0.08 (Mol-1 started)", "ochre"),
        ("R7 Ada (L40, s202-207)", "EXTEND", "fold CI [-0.0250,-0.0018] <0", "accent"),
    ]
    for i, (nm, st, det, ck) in enumerate(r_rows):
        ry = 221 + i * 21.0
        out.append(text_el(28, ry, nm, size=7.5, fill=C["ink"], weight=600 if st == "EXTEND" else 400))
        out.append(f'  <rect x="176" y="{ry - 8.5}" width="66" height="12.5" rx="3" fill="{C[ck]}" opacity="0.16"/>')
        out.append(text_el(209, ry + 0.2, st, size=6.6, fill=C[ck], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(250, ry, det, size=6.9, fill=C["muted"], font=FONT_MONO))

    # Right: Window catches & corpus state
    out.append(card_rect(442, 180, 222, 168, C["ochre"]))
    out.append(text_el(454, 199, "Controls & Window Ledger", size=8.6, fill=C["ink_strong"], weight=700))
    kvs = [
        ("WARP 8x8 ToMA", "-0.0067 merge only", "accent"),
        ("Unmerged 23x6", "-0.0032 -> +0.0001", "actor"),
        ("A100 #1524", "Tie (426 vs 428 ms)", "muted"),
        ("VOLTA 8z9q s6", "-31.5% (R14 open)", "ochre"),
        ("Corpus #1-#54", "11,848 unique cmts", "link"),
        ("KITE->PLUMB", "857 | 120 retr (1.01%)", "link"),
    ]
    for i, (k, v, ck) in enumerate(kvs):
        ky = 221 + i * 21.0
        out.append(text_el(454, ky, k, size=7.3, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.9, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 368, "Note: R7 extension s208-213 runs on 4 dedicated L40s (pooled 202-213 decides). Batch 48 awaits clean replacement pin after 11ad2ce51 hold.", size=7.3, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_breaking_1320z_r9_miss_1562() -> str:
    w, h = 680, 386
    out = [
        svg_open(
            w,
            h,
            "R9 9bt4-assembly1 all-5 recovery collapse on OpenDDE and Mol-1 paired with WARP 23-complex 8-bit overlap rates, above #1562 Chai-1 and R9 Protenix-2 fold savings vs closed confidence-head sparse attention and tooling ledger",
        ),
        text_el(16, 23, "A. SILENT-FAILURE GATES: R9 9bt4-assembly1 & 8-BIT DIFFUSION OVERLAPS", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Top-left: 9bt4-assembly1 all-5 sample recovery (0..100%)
    out.append(card_rect(16, 36, 326, 142, C["accent"]))
    out.append(text_el(28, 56, "9bt4-assembly1 All-5 Recovery (R9)", size=8.6, fill=C["ink_strong"], weight=700))
    rx0, rbw = 148.0, 126.0
    for tick in (0, 50, 100):
        tx = rx0 + (tick / 100.0) * rbw
        out.append(vline(tx, 70, 138, C["border"], 0.8))
        out.append(text_el(tx, 149, f"{tick}%", size=6.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    rec_rows = [
        ("OpenDDE o (s226-231)", 93.3, "28/30", "actor", 80),
        ("OpenDDE n (H200)", 0.0, "0/30", "accent", 98),
        ("Mol-1 o (s226, H100)", 100.0, "5/5", "actor", 116),
        ("Mol-1 n (paused)", 0.0, "0/5", "accent", 132),
    ]
    for lbl, pct, tag, ck, ry in rec_rows:
        out.append(text_el(28, ry + 3, lbl, size=7.1, fill=C["ink"], weight=600 if pct == 0 else 400))
        out.append(f'  <rect x="{rx0:.1f}" y="{ry - 4.8:.1f}" width="{rbw:.1f}" height="9.6" rx="2" fill="{C["surface_strong"]}"/>')
        if pct > 0:
            out.append(f'  <rect x="{rx0:.1f}" y="{ry - 4.8:.1f}" width="{(pct / 100.0) * rbw:.1f}" height="9.6" rx="2" fill="{C[ck]}"/>')
        else:
            out.append(f'  <circle cx="{rx0:.1f}" cy="{ry:.1f}" r="3.0" fill="{C[ck]}"/>')
        out.append(text_el(rx0 + rbw + 6, ry + 3, tag, size=6.8, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(179, 166, "OpenDDE x100 DockQ: -1.57 full, -5.03 folded; s232-237 low prio.", size=6.8, fill=C["muted"], anchor="middle"))

    # Top-right: WARP 23-complex 8-bit overlap rates (0..25%)
    out.append(card_rect(354, 36, 310, 142, C["ochre"]))
    out.append(text_el(366, 56, "WARP 23-Complex 8-bit Overlaps", size=8.6, fill=C["ink_strong"], weight=700))
    ox0, obw = 438.0, 120.0
    for tick in (0, 10, 20):
        tx = ox0 + (tick / 25.0) * obw
        out.append(vline(tx, 70, 138, C["border"], 0.8))
        out.append(text_el(tx, 149, f"{tick}%", size=6.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    ov_rows = [
        ("Full diff.", 52 / 690 * 100, 9 / 138 * 100, "52/690 | 9/138", "actor", 84),
        ("Mass-sparse", 102 / 690 * 100, 16 / 138 * 100, "102/690 | 16/138", "ochre", 108),
        ("C369 neighb.", 139 / 690 * 100, 26 / 138 * 100, "139/690 | 26/138", "accent", 132),
    ]
    for lbl, p_all, p_top, tag, ck, ry in ov_rows:
        out.append(text_el(366, ry + 3, lbl, size=7.2, fill=C["ink"], weight=600 if ck == "accent" else 400))
        out.append(f'  <rect x="{ox0:.1f}" y="{ry - 5.2:.1f}" width="{(p_all / 25.0) * obw:.1f}" height="6.0" rx="1.5" fill="{C[ck]}"/>')
        out.append(f'  <rect x="{ox0:.1f}" y="{ry + 1.4:.1f}" width="{(p_top / 25.0) * obw:.1f}" height="4.2" rx="1.2" fill="{C[ck]}" opacity="0.48"/>')
        out.append(text_el(ox0 + obw + 6, ry + 2.5, tag, size=6.2, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(509, 166, "Bar: top=all-5, low=top-1. 16 worse, 7 tied, 0 better. Not in faster/R12.", size=6.5, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 192, 666))
    out.append(text_el(16, 210, "B. FOLD-TIME GAINS, CLOSED LEADS & RELEASE TOOLING", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: Whole-fold time delta bars (-20% .. 0%)
    out.append(card_rect(16, 224, 404, 134, C["link"]))
    out.append(text_el(28, 243, "Whole-Fold Wall-Time Change (Lower Is Faster)", size=8.5, fill=C["ink_strong"], weight=700))
    bx_zero, bbw = 326.0, 146.0  # -20% maps to bx_zero - bbw = 180
    for tick in (-20, -10, 0):
        tx = bx_zero + (tick / 20.0) * bbw
        out.append(vline(tx, 256, 336, C["rule"] if tick == 0 else C["border"], 1.0 if tick == 0 else 0.8))
        out.append(text_el(tx, 347, f"{tick}%", size=6.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    sp_rows = [
        ("#1562 Chai-1 1400t", -16.9, "-16.9% (1.85x)", "actor", 267),
        ("#1562 Chai-1 1000t", -12.2, "-12.2% (3 seeds)", "actor", 288),
        ("R9 PX2 1400t (H100)", -8.6, "-8.6% (-7.0/-6.2)", "link", 309),
        ("Conf. sp. 1400t", -0.18, "-0.18% (closed)", "muted", 330),
    ]
    for lbl, dv, tag, ck, ry in sp_rows:
        out.append(text_el(28, ry + 3, lbl, size=7.4, fill=C["ink"]))
        bw_val = max(1.6, (abs(dv) / 20.0) * bbw)
        out.append(f'  <rect x="{bx_zero - bw_val:.1f}" y="{ry - 5.2:.1f}" width="{bw_val:.1f}" height="10.4" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx_zero + 7, ry + 3, tag, size=6.7, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700 if ck != "muted" else 400))

    # Bottom-right: Tooling & ledger kv card
    out.append(card_rect(434, 224, 230, 134, C["ochre"]))
    out.append(text_el(446, 243, "Batch 48 & Tooling Checks", size=8.5, fill=C["ink_strong"], weight=700))
    kvs = [
        ("B48 next", "0a9d24341 (#1543 off)", "link"),
        ("Kit #24/#25", "ligand flips + bound", "actor"),
        ("interchain.py", "76/735 = HOMIE (0 exp)", "actor"),
        ("#1561 BOM", "29/29 pass (no purge)", "link"),
        ("R13 / #1554", "H100 run / A100 ok", "ochre"),
        ("Corpus #1-#54", "11,880 cmts | 121 retr", "link"),
    ]
    for i, (k, v, ck) in enumerate(kvs):
        ky = 264 + i * 16.5
        out.append(text_el(446, ky, k, size=7.0, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.7, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 376, "Note: AZ-AGY flagged 2/150 OpenBind-0 DNA export skips (8eqg DU, 8t9u DI). Strict retractions: 121/11,880 (1.02%); KITE->PLUMB=859.", size=6.9, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


CHARTS = {
    "breaking-2026-12-30-ofold-1511-b46-b48-rounds.svg": build_ofold_1511_b46_b48_rounds,
    "window-2026-12-30-10z-to-13z-b48-hold-and-rounds.svg": build_window_10z_13z_b48_hold,
    "breaking-2026-12-30-b48-lifted-r9-miss-1562.svg": build_breaking_1320z_r9_miss_1562,
}
