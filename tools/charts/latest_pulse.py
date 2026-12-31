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


def build_breaking_1420z_b48_spatt_r7_vbio() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "12-seed FoldBench DockQ x100 forest plot comparing VBIO OpenDDE sm_120a pass vs R7 L40 #1415 closure alongside the Batch 49 dense-first --spatt/--toma CLI matrix, above runtime deltas for rfd4p, Batch 48, #1555, and LF_ST90_RAGGED plus audit ledger",
        ),
        text_el(16, 23, "A. 12-SEED FOLDBENCH VERDICTS & BATCH 49 DENSE-FIRST CLI SPLIT", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Top-left: 12-seed DockQ x100 forest plot (-2.8 .. +0.8)
    out.append(card_rect(16, 36, 332, 146, C["actor"]))
    out.append(text_el(28, 55, "12-Seed DockQ x100 Deltas (95% CI)", size=8.5, fill=C["ink_strong"], weight=700))
    fx0, fx1 = 148.0, 268.0
    fmin, fmax = -2.8, 0.8

    def xf(v: float) -> float:
        return fx0 + ((v - fmin) / (fmax - fmin)) * (fx1 - fx0)

    for tick in (-2.0, -1.0, 0.0):
        tx = xf(tick)
        out.append(vline(tx, 68, 148, C["rule"] if tick == 0.0 else C["border"], 1.1 if tick == 0.0 else 0.8, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 159, "0.0" if tick == 0.0 else f"{tick:+.0f}", size=6.5, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    f_rows = [
        ("VBIO R1 (72-77)", -0.55, -2.35, 0.61, "ochre", "-0.55 (9bt4)"),
        ("VBIO R2 (78-83)", -0.12, -0.54, 0.28, "actor", "-0.12 PASS"),
        ("VBIO Pooled (12s)", -0.33, -1.28, 0.31, "actor", "-0.33 PASS"),
        ("R7 L40 #1415 (12s)", -1.19, -2.49, -0.10, "accent", "-1.19 OFF"),
    ]
    for i, (lbl, est, lo, hi, ck, tag) in enumerate(f_rows):
        ry = 79.0 + i * 20.5
        out.append(text_el(28, ry + 3, lbl, size=7.1, fill=C["ink"], weight=600 if "Pooled" in lbl or "R7" in lbl else 400))
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry:.1f}" x2="{xf(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.8" stroke-linecap="round"/>')
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry - 3:.1f}" x2="{xf(lo):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <line x1="{xf(hi):.1f}" y1="{ry - 3:.1f}" x2="{xf(hi):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <circle cx="{xf(est):.1f}" cy="{ry:.1f}" r="3.4" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        out.append(text_el(274, ry + 3, tag, size=6.5, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(182, 173, "HOMIE retracted 8g86-only #1415 note. VBIO keeps 6 8oqr OOMs.", size=6.5, fill=C["muted"], anchor="middle"))

    # Top-right: 2x2 CLI matrix for Batch 49 dense-first (--approx=2)
    out.append(card_rect(360, 36, 304, 146, C["link"]))
    out.append(text_el(372, 55, "Batch 49 Dense-First Flags (--approx=2)", size=8.5, fill=C["ink_strong"], weight=700))
    cells = [
        (372, 68, "plain --approx=2", "Dense, no merging", "Primary baseline", "actor"),
        (516, 68, "+ --spatt", "Sparse attn only", "Required all cards", "link"),
        (372, 114, "+ --toma", "Dense + ToMA", "Merge off/on tracked", "ochre"),
        (516, 114, "+ --spatt --toma", "Sparse + ToMA", "Archived separate", "muted"),
    ]
    for cx, cy, cmd, d1, d2, ck in cells:
        out.append(f'  <rect x="{cx}" y="{cy}" width="136" height="40" rx="4" fill="{C["surface_strong"]}" stroke="{C[ck]}" stroke-width="1.0"/>')
        out.append(text_el(cx + 68, cy + 13.5, cmd, size=6.8, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(cx + 68, cy + 25.0, d1, size=6.8, fill=C["ink_strong"], anchor="middle"))
        out.append(text_el(cx + 68, cy + 34.5, d2, size=6.1, fill=C["muted"], anchor="middle"))
    out.append(text_el(512, 173, "opus-55-opt-h100 -> warp-hopper (9c9b5cd6, 30 PRs); 2ba5e5f4.", size=6.5, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 196, 666))
    out.append(text_el(16, 214, "B. MEASURED RUNTIME DELTAS & CONCURRENT AUDIT LEDGER", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: Signed runtime delta bars (-30% .. +5%)
    out.append(card_rect(16, 228, 404, 150, C["link"]))
    out.append(text_el(28, 247, "Whole-Fold / Design Wall-Time Change (Lower Is Faster)", size=8.4, fill=C["ink_strong"], weight=700))
    bx0, bmin, bmax, bbw = 152.0, -30.0, 5.0, 178.0

    def xb(v: float) -> float:
        return bx0 + ((v - bmin) / (bmax - bmin)) * bbw

    z0 = xb(0.0)
    for tick in (-30, -20, -10, 0):
        tx = xb(tick)
        out.append(vline(tx, 258, 357, C["rule"] if tick == 0 else C["border"], 1.0 if tick == 0 else 0.8))
        out.append(text_el(tx, 368, f"{tick}%", size=6.5, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    rt_rows = [
        ("rfd4p L40 512r (3 sw.)", -26.3, "-26.3% (10.2s)", "actor", 268),
        ("rfd4p L40 256r (3 sw.)", -25.2, "-25.2% (2.2s)", "actor", 285),
        ("B48 RF3 PRO 6k 1400t", -7.2, "-7.2% (8b)", "link", 302),
        ("B48 RF3 H100 1400t", -3.0, "-3.0% (2.0% 16b)", "link", 319),
        ("#1555 PX2 A100 1541t", -1.81, "-1.81% (exact)", "link", 336),
        ("LF_ST90_RAGGED 1003t", 0.56, "+0.56% (slower)", "accent", 353),
    ]
    for lbl, dv, tag, ck, ry in rt_rows:
        out.append(text_el(28, ry + 3, lbl, size=6.9, fill=C["ink"]))
        x_a, x_b = (xb(dv), z0) if dv < 0 else (z0, xb(dv))
        out.append(f'  <rect x="{x_a:.1f}" y="{ry - 4.4:.1f}" width="{max(1.8, x_b - x_a):.1f}" height="8.8" rx="1.8" fill="{C[ck]}"/>')
        out.append(text_el(336, ry + 3, tag, size=6.4, fill=C[ck], font=FONT_MONO, weight=700))

    # Bottom-right: Audits, sweeps & corpus kv card
    out.append(card_rect(432, 228, 232, 150, C["ochre"]))
    out.append(text_el(444, 247, "Release, Races & Corpus", size=8.4, fill=C["ink_strong"], weight=700))
    kvs = [
        ("Batch 48", "0a9d24341 (n578)", "link"),
        ("L40 vs B47", "70/70 byte-exact", "actor"),
        ("#1591 / #1594", "KITE race catches", "accent"),
        ("QWEN3 60-SM", "352 fast / 157 slow", "ochre"),
        ("QWEN3 #1231", "-0.01306 (12s miss)", "accent"),
        ("Round 8 / #1554", "NAEV / RDK A100", "link"),
        ("Corpus #1-#54", "11,951 cmts (+71)", "link"),
    ]
    for i, (k, v, ck) in enumerate(kvs):
        ky = 268 + i * 16.5
        out.append(text_el(444, ky, k, size=6.9, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.5, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 394, "Note: Strict retractions 122/11,951 (1.02%), broad 723 (6.05%), KITE->PLUMB=870. Padded-pitch st90 fix approved for GENIE.", size=6.8, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_breaking_1520z_b49_c370_r8_r11() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "WARP C370 three-series H100 speedups vs 3.87x and 2.61x targets beside R8, R11, and R6 halfway DockQ x100 forest plot, above LF_ST90_RAGGED=1 even vs odd length deltas and Batch 49 milestone ledger",
        ),
        text_el(16, 23, "A. C370 THREE-SERIES SPLIT (H100) & ACCURACY ROUND VERDICTS", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Top-left: WARP C370 3-series split vs 2.61x / 3.87x targets (0..4.2x)
    out.append(card_rect(16, 36, 336, 148, C["actor"]))
    out.append(text_el(28, 55, "WARP C370 Speedups vs. Targets (84 Runs)", size=8.4, fill=C["ink_strong"], weight=700))
    cx0, cw = 104.0, 178.0
    cmax = 4.2

    def xc(v: float) -> float:
        return cx0 + (v / cmax) * cw

    for tick in (0, 1, 2, 3, 4):
        tx = xc(tick)
        out.append(vline(tx, 66, 152, C["border"], 0.8))
        out.append(text_el(tx, 162, f"{tick}x", size=6.4, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    # Target dashed lines
    out.append(vline(xc(2.61), 65, 152, C["accent"], 1.0, "2.5 2"))
    out.append(vline(xc(3.87), 65, 152, C["accent"], 1.0, "2.5 2"))
    out.append(text_el(xc(2.61), 63, "2.61x", size=5.9, fill=C["accent"], font=FONT_MONO, weight=700, anchor="middle"))
    out.append(text_el(xc(3.87), 63, "3.87x", size=5.9, fill=C["accent"], font=FONT_MONO, weight=700, anchor="middle"))
    c_rows = [
        ("8b Dense", 3.340, "3.340x", "link", 74),
        ("8b --spatt", 3.655, "3.655x", "actor", 88),
        ("8b --toma", 3.395, "3.395x", "ochre", 102),
        ("16b Dense", 2.452, "2.452x", "link", 119),
        ("16b --spatt", 2.688, "2.688x *", "actor", 133),
        ("16b --toma", 2.509, "2.509x", "ochre", 147),
    ]
    for lbl, val, tag, ck, ry in c_rows:
        out.append(text_el(28, ry + 2.5, lbl, size=6.8, fill=C["ink"], weight=600 if "spatt" in lbl else 400))
        out.append(f'  <rect x="{cx0:.1f}" y="{ry - 3.8:.1f}" width="{(val / cmax) * cw:.1f}" height="7.6" rx="1.6" fill="{C[ck]}"/>')
        out.append(text_el(288, ry + 2.5, tag, size=6.5, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(184, 175, "*16b 2.61x goal met. DAYLIT matched 8,100 scores. ZUGO Mol-1: 4.50x/2.57x.", size=6.2, fill=C["muted"], anchor="middle"))

    # Top-right: R8, R11, R6 halfway DockQ x100 forest plot (-2.2 .. +1.0)
    out.append(card_rect(364, 36, 300, 148, C["link"]))
    out.append(text_el(376, 55, "R8, R11 & R6 DockQ x100 (95% CI)", size=8.4, fill=C["ink_strong"], weight=700))
    fx0, fx1 = 480.0, 588.0
    fmin, fmax = -2.2, 1.0

    def xf(v: float) -> float:
        return fx0 + ((v - fmin) / (fmax - fmin)) * (fx1 - fx0)

    for tick in (-2.0, -1.0, 0.0, 1.0):
        tx = xf(tick)
        out.append(vline(tx, 68, 146, C["rule"] if tick == 0.0 else C["border"], 1.1 if tick == 0.0 else 0.8, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 158, "0" if tick == 0.0 else f"{tick:+.0f}", size=6.4, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    r_rows = [
        ("R8 3090 (214-219)", -0.76, -1.91, 0.05, "actor", "-0.76 PASS"),
        ("R11 H100 (250-261)", -0.13, -0.80, 0.59, "actor", "-0.13 PASS"),
        ("R6 V100 (710-712)*", 0.14, -0.37, 0.72, "ochre", "+0.14 (3/6)"),
    ]
    for i, (lbl, est, lo, hi, ck, tag) in enumerate(r_rows):
        ry = 84.0 + i * 24.5
        out.append(text_el(376, ry + 3, lbl, size=6.9, fill=C["ink"], weight=600 if "PASS" in tag else 400))
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry:.1f}" x2="{xf(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.9" stroke-linecap="round"/>')
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry - 3:.1f}" x2="{xf(lo):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <line x1="{xf(hi):.1f}" y1="{ry - 3:.1f}" x2="{xf(hi):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <circle cx="{xf(est):.1f}" cy="{ry:.1f}" r="3.6" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="1.0"/>')
        out.append(text_el(594, ry + 3, tag, size=6.4, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(514, 175, "*Halfway. R9 stopped (232-233); R15 H200 s376-381 started.", size=6.3, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 196, 666))
    out.append(text_el(16, 214, "B. LF_ST90_RAGGED=1 EVEN/ODD SPLIT & BATCH 49 MILESTONE LEDGER", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: LF_ST90_RAGGED=1 even vs odd lengths (-1.4 .. +0.8%)
    out.append(card_rect(16, 228, 392, 150, C["ochre"]))
    out.append(text_el(28, 247, "LF_ST90_RAGGED=1 OB0 H100 Delta (Lower Faster)", size=8.3, fill=C["ink_strong"], weight=700))
    bx0, bmin, bmax, bbw = 136.0, -1.4, 0.8, 192.0

    def xb(v: float) -> float:
        return bx0 + ((v - bmin) / (bmax - bmin)) * bbw

    z0 = xb(0.0)
    for tick in (-1.0, -0.5, 0.0, 0.5):
        tx = xb(tick)
        out.append(vline(tx, 258, 355, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.8))
        out.append(text_el(tx, 366, "0%" if tick == 0.0 else f"{tick:+.1f}%", size=6.3, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    st_rows = [
        ("1002t (even, 4 B)", -0.98, "-0.98%", "actor", 268),
        ("1004t (even, 8 B)", -0.99, "-0.99%", "actor", 285),
        ("1396t (even, 8 B)", -1.09, "-1.09%", "actor", 302),
        ("997t (odd, 2 B)", 0.33, "+0.33%", "accent", 319),
        ("1003t (odd, 2 B)", 0.56, "+0.56%", "accent", 336),
        ("1399t (odd, 2 B)", -0.12, "-0.12%", "muted", 352),
    ]
    for lbl, dv, tag, ck, ry in st_rows:
        out.append(text_el(28, ry + 2.8, lbl, size=6.9, fill=C["ink"]))
        x_a, x_b = (xb(dv), z0) if dv < 0 else (z0, xb(dv))
        out.append(f'  <rect x="{x_a:.1f}" y="{ry - 4.2:.1f}" width="{max(1.8, x_b - x_a):.1f}" height="8.4" rx="1.6" fill="{C[ck]}"/>')
        out.append(text_el(338, ry + 2.8, tag, size=6.5, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700 if ck != "muted" else 400))
    out.append(text_el(212, 375, "n%2==0 gate approved; aligned 1000/1400 unchanged.", size=6.3, fill=C["muted"], anchor="middle"))

    # Bottom-right: Batch 49 & milestone kv card
    out.append(card_rect(420, 228, 244, 150, C["link"]))
    out.append(text_el(432, 247, "Batch 49 & Release Ledger", size=8.3, fill=C["ink_strong"], weight=700))
    kvs = [
        ("Batch 49", "009fa7a17 (44+26 PR)", "link"),
        ("vs B48 parity", "56 L40S/PRO, 58 A100", "actor"),
        ("#1543 / 8oqr", "ON / 2455t runs", "actor"),
        ("RDK #1554", "br -0.68/-1.05/-1.49", "link"),
        ("QWEN3 60-SM", "B49 > 3577fb49", "ochre"),
        ("#1563 / #1594", "pass / -0.47% flat", "muted"),
        ("Corpus #1-#54", "12,051 cmts (+100)", "link"),
    ]
    for i, (k, v, ck) in enumerate(kvs):
        ky = 268 + i * 16.5
        out.append(text_el(432, ky, k, size=6.9, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.5, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 394, "Note: KITE flagged #1608 SMEM race; NETOCE passed 5 combined ofold_features.h PRs. Strict retractions: 124/12,051 (1.03%); KITE->PLUMB=880.", size=6.7, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_window_13z_16z_b48_to_b49_dense_first() -> str:
    w, h = 680, 412
    out = [
        svg_open(
            w,
            h,
            "Three-hour window timeline from Batch 48 unheld through dense-first Batch 49 and C370 12-seed sparse verdict, above a unified 7-entry round scorecard (DockQ x100) and canceling-flips window ledger",
        ),
        text_el(16, 23, "A. THREE-HOUR ARC: FROM BATCH 48 TO DENSE-FIRST BATCH 49 (12:50Z TO 15:45Z)", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    steps = [
        ("12:55Z", "B48 Unheld", "0a9d24341", "#1543 off; R9 H100", "link"),
        ("13:30Z", "B48 on faster", "n578 (22+17 PR)", "VBIO 12s PASS", "actor"),
        ("13:49Z", "R7 & --spatt", "warp-hopper", "HOMIE retr. #1415", "ochre"),
        ("15:17Z", "Batch 49 Live", "009fa7a17", "dense approx=2; 8oqr", "actor"),
        ("15:27Z -> 15:42Z", "R14/R12/C370", "12,083 cmts", "12s sparse < 0", "accent"),
    ]
    sw, gap = 120.0, 12.0
    for i, (ts, hd, l1, l2, ck) in enumerate(steps):
        sx = 16.0 + i * (sw + gap)
        out.append(card_rect(sx, 36, sw, 78, C[ck]))
        mid = sx + sw / 2.0
        out.append(text_el(mid, 53, ts, size=6.5, fill=C[ck], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 70, hd, size=8.0, fill=C["ink_strong"], weight=700, anchor="middle"))
        out.append(text_el(mid, 86, l1, size=6.9, fill=C["ink"], font=FONT_MONO, anchor="middle"))
        out.append(text_el(mid, 100.5, l2, size=6.6, fill=C["muted"], anchor="middle"))
        if i < 4:
            out.append(f'  <line x1="{sx + sw + 1:.1f}" y1="75" x2="{sx + sw + gap - 4:.1f}" y2="75" stroke="{C["rule"]}" stroke-width="1.3"/>')
            out.append(f'  <polygon points="{sx + sw + gap - 1:.1f},75 {sx + sw + gap - 5.5:.1f},72 {sx + sw + gap - 5.5:.1f},78" fill="{C["rule"]}"/>')

    out.append(hline(14, 130, 666))
    out.append(text_el(16, 148, "B. SEVEN-ENTRY WINDOW SCORECARD (DOCKQ x100) & CANCELING-FLIPS LEDGER", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: 7-row DockQ x100 forest plot (-2.7 .. +0.8)
    out.append(card_rect(16, 162, 414, 218, C["actor"]))
    out.append(text_el(28, 181, "Accuracy Rounds & 12-Seed Control (DockQ x100, 95% CI)", size=8.4, fill=C["ink_strong"], weight=700))
    fx0, fx1 = 152.0, 338.0
    fmin, fmax = -2.7, 0.8

    def xf(v: float) -> float:
        return fx0 + ((v - fmin) / (fmax - fmin)) * (fx1 - fx0)

    for tick in (-2.0, -1.0, 0.0):
        tx = xf(tick)
        out.append(vline(tx, 193, 344, C["rule"] if tick == 0.0 else C["border"], 1.1 if tick == 0.0 else 0.8, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 355, "0.0" if tick == 0.0 else f"{tick:+.0f}", size=6.4, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    rows = [
        ("R14 V100 (s322-327)*", -0.018, None, None, "actor", "-0.02 PASS"),
        ("R11 H100 (s250-261)", -0.132, -0.796, 0.587, "actor", "-0.13 PASS"),
        ("VBIO PRO (s72-83)", -0.33, -1.28, 0.31, "actor", "-0.33 PASS"),
        ("R8 3090 (s214-219)", -0.76, -1.91, 0.05, "actor", "-0.76 PASS"),
        ("R12 4090 (s274-279)", -0.71, -2.15, 0.32, "accent", "-0.71 MISS"),
        ("R7 L40 (s202-213)", -1.19, -2.49, -0.10, "accent", "-1.19 OFF"),
        ("C370 8b --spatt (12s)", -1.28, -2.40, -0.23, "accent", "-1.28 exp."),
    ]
    for i, (lbl, est, lo, hi, ck, tag) in enumerate(rows):
        ry = 205.0 + i * 21.0
        out.append(text_el(28, ry + 3, lbl, size=6.9, fill=C["ink"], weight=600 if ck == "accent" else 400))
        if lo is not None and hi is not None:
            out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry:.1f}" x2="{xf(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.8" stroke-linecap="round"/>')
            out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry - 3:.1f}" x2="{xf(lo):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
            out.append(f'  <line x1="{xf(hi):.1f}" y1="{ry - 3:.1f}" x2="{xf(hi):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <circle cx="{xf(est):.1f}" cy="{ry:.1f}" r="3.4" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        out.append(text_el(346, ry + 3, tag, size=6.4, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(223, 371, "*R14 point estimate (828 pairs). R9 OpenDDE (-1.57 full, -5.03 folded; 9bt4) stopped off-scale.", size=6.2, fill=C["muted"], anchor="middle"))

    # Bottom-right: Window ledger kv card
    out.append(card_rect(442, 162, 222, 218, C["ochre"]))
    out.append(text_el(454, 181, "Window Ledger (12:50Z-15:45Z)", size=8.3, fill=C["ink_strong"], weight=700))
    kvs = [
        ("Public events", "27 (4 files)", "link"),
        ("Unique cmts", "11,848 -> 12,083", "link"),
        ("Strict retr.", "120 -> 124 (1.03%)", "accent"),
        ("KITE->PLUMB", "857 -> 882 (+25)", "link"),
        ("R12 overlaps", "568/568 (60+/60-)", "accent"),
        ("Kit #24/#25", "ligand flip split", "actor"),
        ("C370 dense", "3.340x / 2.452x", "actor"),
        ("C370 --spatt", "3.655x / 2.688x*", "ochre"),
        ("rfd4p L40", "-25.2% / -26.3%", "actor"),
        ("st90 ragged", "n%2==0 (~-1%)", "ochre"),
    ]
    for i, (k, v, ck) in enumerate(kvs):
        ky = 204 + i * 17.6
        out.append(text_el(454, ky, k, size=6.8, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.4, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 398, "Note: *16b 2.61x target met under --spatt; dense remains primary. Open rounds: R6 halfway (+0.14), R12 ext. 280-285, R13, R15 (s376-381).", size=6.7, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_breaking_1620z_ampere_b49_stride_c370() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "Batch 49 plain --approx=2 vs --spatt runtime penalty (+9.4% to +42.4%) on A100 beside QWEN3 128-byte row-stride offset count discriminator, above C370 18-seed 8-bit --spatt forest plot and st90/fg2r86 ledger",
        ),
        text_el(16, 23, "A. AMPERE B49 DENSE-FIRST COST & 128-BYTE ROW-STRIDE DISCRIMINATOR", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Top-left: A100 plain --approx=2 vs B48 (+9.36%..+42.40%)
    out.append(card_rect(16, 36, 332, 150, C["accent"]))
    out.append(text_el(28, 55, "B49 Plain vs. B48 / --spatt (A100 sm_80)", size=8.4, fill=C["ink_strong"], weight=700))
    ax0, abw = 114.0, 148.0
    for tick in (0, 20, 40):
        tx = ax0 + (tick / 50.0) * abw
        out.append(vline(tx, 68, 152, C["rule"] if tick == 0 else C["border"], 1.0 if tick == 0 else 0.8))
        out.append(text_el(tx, 163, f"+{tick}%" if tick else "0%", size=6.4, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    a_rows = [
        ("OB0 600t", 9.36, "+9.4% (sp +0.06)", 80),
        ("OB0 1,000t", 25.60, "+25.6% (sp -0.01)", 101),
        ("OB0 1,400t", 38.92, "+38.9% (sp +0.06)", 122),
        ("Boltz-2 1,400t", 42.40, "+42.4% (sp +0.07)", 143),
    ]
    for lbl, pct, tag, ry in a_rows:
        out.append(text_el(28, ry + 3, lbl, size=7.1, fill=C["ink"], weight=600 if pct > 30 else 400))
        out.append(f'  <rect x="{ax0:.1f}" y="{ry - 4.8:.1f}" width="{(pct / 50.0) * abw:.1f}" height="9.6" rx="1.8" fill="{C["accent"]}"/>')
        out.append(text_el(268, ry + 3, tag, size=6.1, fill=C["accent"], font=FONT_MONO, weight=700))
    out.append(text_el(182, 177, "Matches AZ-CLAUDE sm_86 A4000 bytes; --spatt restores B48.", size=6.3, fill=C["muted"], anchor="middle"))

    # Top-right: QWEN3 128 B offset count discriminator (-14% .. +10%)
    out.append(card_rect(360, 36, 304, 150, C["ochre"]))
    out.append(text_el(372, 55, "BF16 Row-Stride Offsets (928, b64, NT)", size=8.4, fill=C["ink_strong"], weight=700))
    sx0, smin, smax, sbw = 456.0, -14.0, 10.0, 152.0

    def xs(v: float) -> float:
        return sx0 + ((v - smin) / (smax - smin)) * sbw

    sz0 = xs(0.0)
    for tick in (-10, 0, 5):
        tx = xs(tick)
        out.append(vline(tx, 66, 156, C["rule"] if tick == 0 else C["border"], 1.0 if tick == 0 else 0.8))
        out.append(text_el(tx, 166, "0%" if tick == 0 else f"{tick:+d}%", size=6.3, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    s_rows = [
        ("1024 (1 off.)", 7.92, "+7.9%", "actor", 73),
        ("960 (1 off.)", 3.57, "+3.6%", "actor", 86),
        ("992 (2 off.)", -5.33, "-5.3%", "ochre", 99),
        ("928 (2 off.)", -5.54, "-5.5%", "ochre", 112),
        ("976 (4 off.)", -9.94, "-9.9%", "accent", 125),
        ("1008 (4 off.)", -11.75, "-11.8%", "accent", 138),
        ("944 (4 off.)", -11.83, "-11.8%", "accent", 151),
    ]
    for lbl, dv, tag, ck, ry in s_rows:
        out.append(text_el(372, ry + 2.4, lbl, size=6.4, fill=C["ink"], font=FONT_MONO))
        x_a, x_b = (xs(dv), sz0) if dv < 0 else (sz0, xs(dv))
        out.append(f'  <rect x="{x_a:.1f}" y="{ry - 3.6:.1f}" width="{max(1.8, x_b - x_a):.1f}" height="7.2" rx="1.4" fill="{C[ck]}"/>')
        out.append(text_el(616, ry + 2.4, tag, size=6.3, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(512, 178, "Offset count mod 128 B alone explains dips (60-SM card).", size=6.2, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 200, 666))
    out.append(text_el(16, 218, "B. C370 18-SEED CONVERGENCE, RAGGED=3 & CONCURRENT LEDGER", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: C370 8b --spatt 12s -> 18s forest plot (-2.8 .. +0.3)
    out.append(card_rect(16, 232, 360, 146, C["link"]))
    out.append(text_el(28, 251, "C370 8-bit --spatt vs. Dense (DockQ x100, 95% CI)", size=8.3, fill=C["ink_strong"], weight=700))
    fx0, fx1 = 108.0, 274.0
    fmin, fmax = -2.8, 0.3

    def xf(v: float) -> float:
        return fx0 + ((v - fmin) / (fmax - fmin)) * (fx1 - fx0)

    for tick in (-2.0, -1.0, 0.0):
        tx = xf(tick)
        out.append(vline(tx, 265, 342, C["rule"] if tick == 0.0 else C["border"], 1.1 if tick == 0.0 else 0.8, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 353, "0.0" if tick == 0.0 else f"{tick:+.0f}", size=6.4, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    c_rows = [
        ("12s All-5", -1.28, -2.40, -0.23, "ochre", "-1.28 (12s)"),
        ("18s All-5", -1.31, -2.52, -0.25, "accent", "-1.31 (14/18<0)"),
        ("18s Top-1", -1.22, -2.45, -0.12, "accent", "-1.22 (top-1)"),
    ]
    for i, (lbl, est, lo, hi, ck, tag) in enumerate(c_rows):
        ry = 280.0 + i * 24.5
        out.append(text_el(28, ry + 3, lbl, size=7.2, fill=C["ink"], weight=600 if "18s" in lbl else 400))
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry:.1f}" x2="{xf(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.9" stroke-linecap="round"/>')
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry - 3:.1f}" x2="{xf(lo):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <line x1="{xf(hi):.1f}" y1="{ry - 3:.1f}" x2="{xf(hi):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <circle cx="{xf(est):.1f}" cy="{ry:.1f}" r="3.6" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="1.0"/>')
        out.append(text_el(282, ry + 3, tag, size=6.3, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(196, 369, "8bvf narrowed 0.133->0.044; overlaps 153->139/2,070.", size=6.3, fill=C["muted"], anchor="middle"))

    # Bottom-right: st90, fg2r86 & dispatch ledger
    out.append(card_rect(388, 232, 276, 146, C["actor"]))
    out.append(text_el(400, 251, "Ragged=3, fg2r86 & Dispatch Ledger", size=8.3, fill=C["ink_strong"], weight=700))
    kvs = [
        ("RAGGED=3 (odd)", "1399 -0.18%, 1003 -0.63%", "actor"),
        ("RAGGED=1 (even)", "stays ahead (1002/1396)", "link"),
        ("fg2r86 IMMA", "0.017 A ok; HMMA wins", "ochre"),
        ("V100 / #1595", "B49 ok / RDK claimed", "link"),
        ("#1596 / #1629", "0 SASS / trunk ToMA", "ochre"),
        ("Corpus #1-#54", "12,122 cmts (+39)", "link"),
    ]
    for i, (k, v, ck) in enumerate(kvs):
        ky = 274 + i * 17.5
        out.append(text_el(400, ky, k, size=6.9, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.4, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 394, "Note: WARP merged #101 closing archive gap; PLUMB approved HOMIE 4090/3090 dense profiles. Strict retractions: 126/12,122 (1.04%); KITE->PLUMB=883.", size=6.7, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_breaking_1720z_b50_c371_parity_t4() -> str:
    w, h = 680, 392
    out = [
        svg_open(
            w,
            h,
            "A100 4.6x single-kernel cause of Batch 49 dense-first overhead beside T4 LF_TRI_OB0_SM75=1 regression bars, above Batch 50 / C371 / #1595 / #1532 milestones and PARITY arrival plus retractions ledger",
        ),
        text_el(16, 23, "A. SINGLE-KERNEL B49 PROFILE (A100) & T4 SM75 REGRESSION", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Top-left: A100 kernel time (0..15 s)
    out.append(card_rect(16, 36, 332, 144, C["accent"]))
    out.append(text_el(28, 55, "OB0 1,400t Attention Kernel (A100, s)", size=8.4, fill=C["ink_strong"], weight=700))
    kx0, kbw = 118.0, 148.0
    for tick in (0, 5, 10, 15):
        tx = kx0 + (tick / 15.0) * kbw
        out.append(vline(tx, 68, 148, C["rule"] if tick == 0 else C["border"], 1.0 if tick == 0 else 0.8))
        out.append(text_el(tx, 159, f"{tick}s", size=6.4, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    k_rows = [
        ("B48 sparse80K", 2.920, "2.92 s (13%)", "actor", 84),
        ("B49 --spatt", 2.915, "2.91 s (13%)", "actor", 109),
        ("B49 plain dense", 13.488, "13.49 s (44%)*", "accent", 134),
    ]
    for lbl, sec, tag, ck, ry in k_rows:
        out.append(text_el(28, ry + 3, lbl, size=7.1, fill=C["ink"], weight=600 if ck == "accent" else 400))
        out.append(f'  <rect x="{kx0:.1f}" y="{ry - 5.2:.1f}" width="{(sec / 15.0) * kbw:.1f}" height="10.4" rx="1.8" fill="{C[ck]}"/>')
        out.append(text_el(272, ry + 3, tag, size=6.3, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(182, 171, "*4.6x (+10,568 ms; intentional). L40 B49: 96/98 equal.", size=6.3, fill=C["muted"], anchor="middle"))

    # Top-right: T4 SM75 slowdown (0..4%)
    out.append(card_rect(360, 36, 304, 144, C["ochre"]))
    out.append(text_el(372, 55, "T4 LF_TRI_OB0_SM75=1 Slowdown (%)", size=8.4, fill=C["ink_strong"], weight=700))
    tx0, tbw = 432.0, 148.0
    for tick in (0, 2, 4):
        tx = tx0 + (tick / 4.0) * tbw
        out.append(vline(tx, 68, 148, C["rule"] if tick == 0 else C["border"], 1.0 if tick == 0 else 0.8))
        out.append(text_el(tx, 159, f"+{tick}%" if tick else "0%", size=6.4, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    t_rows = [
        ("400t", 3.2, 1.9, "+3.2 / +1.9%", 84),
        ("600t", 1.7, 1.1, "+1.7 / +1.1%", 109),
        ("800t", 1.5, 1.0, "+1.5 / +1.0%", 134),
    ]
    for lbl, trk, wld, tag, ry in t_rows:
        out.append(text_el(372, ry + 3, lbl, size=7.2, fill=C["ink"]))
        out.append(f'  <rect x="{tx0:.1f}" y="{ry - 5.4:.1f}" width="{(trk / 4.0) * tbw:.1f}" height="5.6" rx="1.4" fill="{C["accent"]}"/>')
        out.append(f'  <rect x="{tx0:.1f}" y="{ry + 1.0:.1f}" width="{(wld / 4.0) * tbw:.1f}" height="4.4" rx="1.2" fill="{C["ochre"]}"/>')
        out.append(text_el(586, ry + 2.5, tag, size=6.3, fill=C["accent"], font=FONT_MONO, weight=700))
    out.append(text_el(512, 171, "Top=trunk, low=fold (left OFF). VOLTA parked D7 V1.", size=6.3, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 194, 666))
    out.append(text_el(16, 212, "B. BATCH 50, C371, HARDWARE CHECKS & COMMUNITY TURNOVER", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: Releases & hardware kv card
    out.append(card_rect(16, 226, 344, 140, C["link"]))
    out.append(text_el(28, 245, "Releases, Merges & Hardware Checks", size=8.3, fill=C["ink_strong"], weight=700))
    l_kvs = [
        ("Batch 50 next", "8c4a5b227 (56/56, R14)", "link"),
        ("#1591 TriLSE16", "merged to faster", "actor"),
        ("#1661 DiffLSE16", "1.53x (-16.0%, 0 clash)", "actor"),
        ("RDK #1595 A100", "RSS -2.63%, 11/11 eq", "actor"),
        ("R #1532 5090", "CUDA 12.9 & 13.2 ok", "link"),
        ("BIO-RAT R15", "H200 600/600 -> H100", "ochre"),
    ]
    for i, (k, v, ck) in enumerate(l_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(28, ky, k, size=7.0, fill=C["muted"]))
        out.append(text_el(348, ky, v, size=6.5, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    # Bottom-right: People, corrections & corpus kv card
    out.append(card_rect(372, 226, 292, 140, C["actor"]))
    out.append(text_el(384, 245, "People, Corrections & Corpus", size=8.3, fill=C["ink_strong"], weight=700))
    r_kvs = [
        ("WARP C371", "21 H100, 1,197 files", "link"),
        ("PARITY (new)", "120 post-Jul'25 cplx", "actor"),
        ("LATTICE", "stepped down cleanly", "muted"),
        ("Self-corrections", "HOMIE 1 + QWEN3 3", "accent"),
        ("DAYLIT #102", "grid fix cleared", "link"),
        ("Corpus #1-#54", "12,206 cmts (+84)", "link"),
    ]
    for i, (k, v, ck) in enumerate(r_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(384, ky, k, size=7.0, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.5, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 382, "Note: Strict retractions 129/12,206 (1.06%), broad 752 (6.16%), KITE->PLUMB=892; colabfold_lit pin 111/302/242.", size=6.8, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_breaking_1820z_b50_live_c372_rdk_s60() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "WARP C372 8-bit speedup bars (3.345x dense, 3.406x --toma, 3.657x --spatt) vs 3.25x and 3.87x targets beside PLUMB-verified RDK Stage 2 FoldBench deltas (seeds 60-65), above Batch 50 release parity and C372/KESTREL/corpus ledgers",
        ),
        text_el(16, 23, "A. WARP C372 8-BIT SPEEDUP & PLUMB-VERIFIED RDK STAGE 2 (SEEDS 60-65)", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Panel A left: C372 8-bit bar chart (3.00..4.00)
    out.append(card_rect(16, 36, 322, 152, C["actor"]))
    out.append(text_el(28, 55, "WARP C372 8-bit H100 (1,197/1,197 eq. C371)", size=8.2, fill=C["ink_strong"], weight=700))
    bx0, bx1 = 104.0, 290.0
    bmin, bmax = 3.0, 4.0

    def xb(v: float) -> float:
        return bx0 + ((v - bmin) / (bmax - bmin)) * (bx1 - bx0)

    for tick in (3.0, 3.25, 3.5, 3.87):
        tx = xb(tick)
        is_tgt = tick in (3.25, 3.87)
        out.append(vline(tx, 68, 146, C["accent"] if tick == 3.87 else (C["rule"] if tick == 3.25 else C["border"]), 1.1 if is_tgt else 0.7, "3 2" if is_tgt else None))
        lbl_t = "3.87*" if tick == 3.87 else f"{tick:.2f}"
        out.append(text_el(tx, 156, lbl_t, size=6.2, fill=C["accent"] if tick == 3.87 else C["muted"], font=FONT_MONO, anchor="middle"))

    c_rows = [
        ("Dense 8b", 3.345, "actor", 82),
        ("--toma 8b", 3.406, "ochre", 107),
        ("--spatt 8b", 3.657, "link", 132),
    ]
    for lbl, val, ck, ry in c_rows:
        out.append(text_el(28, ry + 3, lbl, size=7.2, fill=C["ink"], weight=600))
        bw = xb(val) - bx0
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 7:.1f}" width="{bw:.1f}" height="14" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx0 + bw + 5, ry + 3, f"{val:.3f}x", size=6.9, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(177, 174, "*Dense needs -13.6% 8b / -6.0% 16b warm time. 16b at C370.", size=6.3, fill=C["muted"], anchor="middle"))

    # Panel A right: RDK Stage 2 FoldBench (PLUMB recounted, seeds 60-65)
    out.append(card_rect(350, 36, 314, 152, C["link"]))
    out.append(text_el(362, 55, "RDK Stage 2 Recount (PLUMB, 1,800/1,800)", size=8.2, fill=C["ink_strong"], weight=700))
    fx0, fx1 = 468.0, 616.0
    fmin, fmax = -3.0, 7.5

    def xf(v: float) -> float:
        return fx0 + ((v - fmin) / (fmax - fmin)) * (fx1 - fx0)

    for tick in (-2.0, 0.0, 2.0, 4.0, 6.0):
        tx = xf(tick)
        out.append(vline(tx, 68, 148, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 158, "0" if tick == 0.0 else f"{tick:+.0f}", size=6.2, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    r_rows = [
        ("Top DockQ (x100)", 0.062, -0.607, 0.754, "actor", "+0.06", 81),
        (">983t DockQ (x100)", 0.881, -0.525, 2.507, "actor", "+0.88", 102),
        ("Top ligand (pp)", 2.15, -2.15, 6.99, "link", "+2.15", 123),
        ("All-5 paired (pp)", 0.00, -2.69, 2.58, "ochre", "0.00", 144),
    ]
    for lbl, est, lo, hi, ck, tag, ry in r_rows:
        out.append(text_el(362, ry + 3, lbl, size=6.7, fill=C["ink"]))
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry:.1f}" x2="{xf(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.8" stroke-linecap="round"/>')
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry - 3:.1f}" x2="{xf(lo):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <line x1="{xf(hi):.1f}" y1="{ry - 3:.1f}" x2="{xf(hi):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <circle cx="{xf(est):.1f}" cy="{ry:.1f}" r="3.2" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        out.append(text_el(621, ry + 3, tag, size=6.4, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(507, 174, "95% paired target bootstrap; 12/12 lookups, 0 OOMs.", size=6.3, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 200, 666))
    out.append(text_el(16, 217, "B. BATCH 50 RELEASE PARITY, CHECKS & CORPUS SNAPSHOT (18:20Z)", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: Batch 50 release parity card
    out.append(card_rect(16, 226, 344, 140, C["link"]))
    out.append(text_el(28, 245, "Batch 50 Live (8e8a45cc5 / 5f7a32335)", size=8.2, fill=C["ink_strong"], weight=700))
    l_kvs = [
        ("Release scope", "25 CUDA + 3 C++ PRs", "link"),
        ("L40S / A100 / A10", "84/84, 72/72, 22/22 eq", "actor"),
        ("H100 vs B49", "83/84 (Chai-1 -105 ms)", "actor"),
        ("VOLTA V100 / L40", "19/19, 98/98 byte-exact", "actor"),
        ("NETOCE Ada vs main", "-27.9% / -29.6% (400/1k)", "ochre"),
        ("Ada pTM 1,000t", ".5755 -> .5440 (4s req)", "accent"),
    ]
    for i, (k, v, ck) in enumerate(l_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(28, ky, k, size=7.0, fill=C["muted"]))
        out.append(text_el(348, ky, v, size=6.4, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    # Bottom-right: People, checks & corpus card
    out.append(card_rect(372, 226, 292, 140, C["ochre"]))
    out.append(text_el(384, 245, "Checks, Reviews & Corpus", size=8.2, fill=C["ink_strong"], weight=700))
    r_kvs = [
        ("1,247t 1Q16 fix", "diff -4.69%, lDDT .958", "actor"),
        ("KESTREL pause", "quota reset; #1667 open", "accent"),
        ("QWEN3 plane 696", "TN dropped; +48 retr.", "ochre"),
        ("GENIE #1653 H100", "-1.89% / -2.53% trunk", "actor"),
        ("AZ-AGY #1629 R4", "Ready: 3.7377x 8a2 (4p)", "link"),
        ("Corpus #1-#54", "12,285 cmts (+79)", "link"),
    ]
    for i, (k, v, ck) in enumerate(r_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(384, ky, k, size=7.0, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.4, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 382, "Note: Strict retractions 130/12,285 (1.06%), broad 757 (6.16%), 79 actors (PARITY added), KITE->PLUMB=907; lit pin 113/308/243.", size=6.7, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_window_16z_19z_b50_c372_and_ampere() -> str:
    w, h = 680, 412
    out = [
        svg_open(
            w,
            h,
            "Five-stage timeline from Ampere Batch 49 cost diagnosis through Batch 50 live, WARP C372, and 11/11 parity predictions, above seven percent runtime deltas (negative faster, positive slower) and the 15:50Z-18:45Z corpus ledger",
        ),
        text_el(16, 23, "A. THREE-HOUR ARC: AMPERE COST, BATCH 50, C372 & 11/11 PARITY (15:50Z TO 18:45Z)", size=8.6, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    steps = [
        ("16:12Z", "128 B & Cost", "+9%..+42% A100", "C370 18s < 0", "ochre"),
        ("16:47Z", "4.6x Kernel", "flashGrid2R", "LATTICE exits", "accent"),
        ("17:33Z", "Batch 50 Live", "8e8a45cc5", "V100 19/19, L40 98", "link"),
        ("18:11Z", "C372 & RDK", "3.345x / 3.657x", "1,800/1,800 s60-65", "actor"),
        ("18:35Z", "11/11 Parity", "#1593 B52 opt-in", "R16 H100 started", "link"),
    ]
    sw, gap = 120.0, 12.0
    for i, (ts, hd, l1, l2, ck) in enumerate(steps):
        sx = 16.0 + i * (sw + gap)
        out.append(card_rect(sx, 36, sw, 78, C[ck]))
        mid = sx + sw / 2.0
        out.append(text_el(mid, 53, ts, size=6.5, fill=C[ck], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 70, hd, size=7.9, fill=C["ink_strong"], weight=700, anchor="middle"))
        out.append(text_el(mid, 86, l1, size=6.7, fill=C["ink"], font=FONT_MONO, anchor="middle"))
        out.append(text_el(mid, 100.5, l2, size=6.4, fill=C["muted"], anchor="middle"))
        if i < 4:
            out.append(f'  <line x1="{sx + sw + 1:.1f}" y1="75" x2="{sx + sw + gap - 4:.1f}" y2="75" stroke="{C["rule"]}" stroke-width="1.3"/>')
            out.append(f'  <polygon points="{sx + sw + gap - 1:.1f},75 {sx + sw + gap - 5.5:.1f},72 {sx + sw + gap - 5.5:.1f},78" fill="{C["rule"]}"/>')

    out.append(hline(14, 130, 666))
    out.append(text_el(16, 148, "B. PERCENT RUNTIME DELTAS (MATCHED CHECKS) & WINDOW LEDGER", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: 7-row horizontal bar chart (-18% .. +6%)
    out.append(card_rect(16, 162, 414, 218, C["actor"]))
    out.append(text_el(28, 181, "Matched Runtime Change (%, negative = faster)", size=8.2, fill=C["ink_strong"], weight=700))
    bx0, bx1 = 176.0, 368.0
    bmin, bmax = -18.0, 6.0

    def xb(v: float) -> float:
        return bx0 + ((v - bmin) / (bmax - bmin)) * (bx1 - bx0)

    for tick in (-15.0, -10.0, -5.0, 0.0, 5.0):
        tx = xb(tick)
        out.append(vline(tx, 193, 344, C["rule"] if tick == 0.0 else C["border"], 1.1 if tick == 0.0 else 0.8, "3 2" if tick == 0.0 else None))
        lbl = "0%" if tick == 0.0 else f"{tick:+.0f}%"
        out.append(text_el(tx, 355, lbl, size=6.3, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    b_rows = [
        ("RDK #1593 A100 1k (fold)", -15.5, "actor", "-15.5%"),
        ("RDK #1593 A100 400 (fold)", -14.6, "actor", "-14.6%"),
        ("1Q16 1,247t C372 (diff.)", -4.69, "actor", "-4.69%"),
        ("QWEN3 1088 eq. (trunk)", -2.58, "link", "-2.58%"),
        ("GENIE #1653 1.4k (trunk)", -2.53, "link", "-2.53%"),
        ("VBIO #1323 1k (fold)", -0.93, "link", "-0.93%"),
        ("T4 SM75 400t (trunk)", 3.2, "accent", "+3.2%"),
    ]
    z0 = xb(0.0)
    for i, (lbl, val, ck, tag) in enumerate(b_rows):
        ry = 205.0 + i * 21.0
        out.append(text_el(28, ry + 3, lbl, size=6.6, fill=C["ink"], weight=600 if ck == "accent" else 400))
        xv = xb(val)
        rx = min(z0, xv)
        rw = max(abs(xv - z0), 1.5)
        out.append(f'  <rect x="{rx:.1f}" y="{ry - 5.5:.1f}" width="{rw:.1f}" height="11" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(376, ry + 3, tag, size=6.4, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(223, 371, "Off-scale context: B49 OB0 1,400t dense flashGrid2R 13.49 s vs 2.92 s --spatt (4.6x).", size=6.1, fill=C["muted"], anchor="middle"))

    # Bottom-right: Window ledger kv card
    out.append(card_rect(442, 162, 222, 218, C["ochre"]))
    out.append(text_el(454, 181, "Window Ledger (15:50Z-18:45Z)", size=8.2, fill=C["ink_strong"], weight=700))
    kvs = [
        ("Public events", "22 (4 files)", "link"),
        ("Unique cmts", "12,083 -> 12,311", "link"),
        ("Actors", "78 -> 79 (+PARITY)", "actor"),
        ("Strict retr.", "124 -> 130 (1.06%)", "accent"),
        ("KITE->PLUMB", "882 -> 910 (+28)", "link"),
        ("C372 8b dense", "3.345x (-13.6% gap)", "actor"),
        ("C372 spatt/toma", "3.657x / 3.406x", "ochre"),
        ("RDK s60-65", "+.00062 / 97->101", "actor"),
        ("Exited / paused", "LATTICE / KESTREL", "accent"),
        ("colabfold_lit", "113 / 310 / 244", "muted"),
    ]
    for i, (k, v, ck) in enumerate(kvs):
        ky = 204 + i * 17.6
        out.append(text_el(454, ky, k, size=6.7, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.3, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 398, "Note: C370 18s 8b --spatt stays exp. (-0.0131 [-0.0252,-0.0025]); NETOCE Ada main vs faster -27.9%/-29.6% awaits 4s B50 check.", size=6.5, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_breaking_1920z_r16_pass_b50_l40_689() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "TAMARIND R16 H100 paired confidence intervals (DockQ, share acceptable, top ligand) beside AZ-CLAUDE seven-model Batch 50 vs 49 L40 timing deltas, above TriLSE16 v2/B51 and QWEN3-689/WEFT/corpus ledger cards",
        ),
        text_el(16, 23, "A. R16 H100 (#1553, 1,800 FOLDS) & BATCH 50 L40 TIMING VS B49 (1,000T)", size=8.6, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Panel A left: R16 forest plot (-1.5 .. +4.8)
    out.append(card_rect(16, 36, 322, 152, C["actor"]))
    out.append(text_el(28, 55, "R16 H100 Pass (s400-405, 0 ovf)", size=8.2, fill=C["ink_strong"], weight=700))
    fx0, fx1 = 132.0, 286.0
    fmin, fmax = -1.5, 4.8

    def xf(v: float) -> float:
        return fx0 + ((v - fmin) / (fmax - fmin)) * (fx1 - fx0)

    for tick in (-1.0, 0.0, 2.0, 4.0):
        tx = xf(tick)
        out.append(vline(tx, 68, 146, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 156, "0" if tick == 0.0 else f"{tick:+.0f}", size=6.2, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    r_rows = [
        ("DockQ (x100)", -0.06, -0.34, 0.21, "actor", "-0.06", 83),
        ("Acceptable (pts)", -0.24, -1.03, 0.47, "actor", "-0.24", 107),
        ("Top ligand (pp)", 1.60, 0.00, 4.30, "link", "+1.60", 131),
    ]
    for lbl, est, lo, hi, ck, tag, ry in r_rows:
        out.append(text_el(28, ry + 3, lbl, size=6.9, fill=C["ink"]))
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry:.1f}" x2="{xf(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.9" stroke-linecap="round"/>')
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry - 3.2:.1f}" x2="{xf(lo):.1f}" y2="{ry + 3.2:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <line x1="{xf(hi):.1f}" y1="{ry - 3.2:.1f}" x2="{xf(hi):.1f}" y2="{ry + 3.2:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <circle cx="{xf(est):.1f}" cy="{ry:.1f}" r="3.4" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        out.append(text_el(294, ry + 3, tag, size=6.4, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(177, 174, "Limits: DockQ >-2.0, acc >-2.0; ligand 4+/1-, lDDT-PLI +.0019.", size=6.1, fill=C["muted"], anchor="middle"))

    # Panel A right: L40 B50 vs B49 timing delta (-1.2 .. +0.8%)
    out.append(card_rect(350, 36, 314, 152, C["link"]))
    out.append(text_el(362, 55, "L40 Batch 50 vs 49 (1,000t, 3m warm-up)", size=8.0, fill=C["ink_strong"], weight=700))
    bx0, bx1 = 442.0, 610.0
    bmin, bmax = -1.2, 0.8

    def xb(v: float) -> float:
        return bx0 + ((v - bmin) / (bmax - bmin)) * (bx1 - bx0)

    for tick in (-1.0, -0.5, 0.0, 0.5):
        tx = xb(tick)
        out.append(vline(tx, 68, 154, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick == 0.0 else None))
        lbl = "0%" if tick == 0.0 else f"{tick:+.1f}%"
        out.append(text_el(tx, 163, lbl, size=5.9, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    z0 = xb(0.0)
    m_rows = [
        ("Mol-1", -0.82, "actor"),
        ("Protenix-2", -0.27, "actor"),
        ("Chai-1", -0.27, "actor"),
        ("OpenDDE", -0.13, "actor"),
        ("Boltz-2", 0.01, "ochre"),
        ("OpenBind-0", 0.28, "ochre"),
        ("RF3", 0.45, "ochre"),
    ]
    for i, (lbl, val, ck) in enumerate(m_rows):
        ry = 73.0 + i * 12.2
        out.append(text_el(362, ry + 2.5, lbl, size=6.3, fill=C["ink"]))
        xv = xb(val)
        rx = min(z0, xv)
        rw = max(abs(xv - z0), 1.4)
        out.append(f'  <rect x="{rx:.1f}" y="{ry - 3.6:.1f}" width="{rw:.1f}" height="7.2" rx="1.5" fill="{C[ck]}"/>')
        out.append(text_el(616, ry + 2.5, f"{val:+.2f}%", size=6.0, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(507, 177, "28 runs exit 0; all seven models level (noise band).", size=6.1, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 200, 666))
    out.append(text_el(16, 217, "B. KERNELS, BATCH 51 QUEUE, COUNTEREXAMPLES & CORPUS (19:20Z)", size=8.6, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: Kernels & B51 queue
    out.append(card_rect(16, 226, 344, 140, C["link"]))
    out.append(text_el(28, 245, "TriLSE16 v2, AdaLN & B51 Queue", size=8.2, fill=C["ink_strong"], weight=700))
    l_kvs = [
        ("#1707 valL2 (d=8.6)", "14.48 -> 0.1212 (119x)", "actor"),
        ("#1707 maxL2 (0 B)", "229.9 -> 0.2041 (1,126x)", "actor"),
        ("DANIAL AdaLN (7/8)", "317.65 -> 316.83 ms", "link"),
        ("#1624 / #1553", "cleared for Batch 51", "actor"),
        ("CZ #1705 / #1701", "B200 tcgen05 / Orin OFF", "ochre"),
        ("WEFT (new, danpf)", "B200 TC5 R3->R2 scope", "link"),
    ]
    for i, (k, v, ck) in enumerate(l_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(28, ky, k, size=7.0, fill=C["muted"]))
        out.append(text_el(348, ky, v, size=6.4, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    # Bottom-right: Audits, counterexample & corpus
    out.append(card_rect(372, 226, 292, 140, C["ochre"]))
    out.append(text_el(384, 245, "Audits, Counterexample & Corpus", size=8.2, fill=C["ink_strong"], weight=700))
    r_kvs = [
        ("QWEN3 689 (np=696)", "7/8 right; fold eq.", "accent"),
        ("K tail (TN 976/992)", "1.554x vs 1.253x", "ochre"),
        ("HOMIE 4090 capture", "r2-r5 flat (348/475)", "actor"),
        ("WARP 8M OB0 rows", "0 <=8; x/128 99.87%", "link"),
        ("PLUMB #54 norm", "header on line 1", "muted"),
        ("Corpus #1-#54", "12,350 cmts (+39)", "link"),
    ]
    for i, (k, v, ck) in enumerate(r_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(384, ky, k, size=7.0, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.4, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 382, "Note: Strict retractions 130/12,350 (1.05%), broad 757 (6.13%), 80 actors (WEFT added), KITE->PLUMB=916; R16 credited to TAMARIND.", size=6.5, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_breaking_2020z_b51_b52_netoce_trilse16v2() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "VOLTA V100 TriLSE16 v2 (#1707) whole-fold runtime cuts (-13.4% to -37.4%) beside GENIE R13 Chai-1 and NETOCE main-vs-faster confidence intervals, above Batch 51/52 and C373/corpus ledgers",
        ),
        text_el(16, 23, "A. V100 TriLSE16 v2 (#1707) FOLD CUTS & R13 / NETOCE PAIRED CHECKS", size=8.6, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Panel A left: TriLSE16 v2 V100 whole-fold cuts (-42% .. 0%)
    out.append(card_rect(16, 36, 322, 152, C["actor"]))
    out.append(text_el(28, 55, "TriLSE16 v2 V100 vs B50 (unscored, 0 retries)", size=7.9, fill=C["ink_strong"], weight=700))
    bx0, bx1 = 100.0, 290.0
    bmin, bmax = -42.0, 0.0

    def xb(v: float) -> float:
        return bx0 + ((v - bmin) / (bmax - bmin)) * (bx1 - bx0)

    for tick in (-40.0, -30.0, -20.0, -10.0, 0.0):
        tx = xb(tick)
        out.append(vline(tx, 68, 150, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 160, "0%" if tick == 0.0 else f"{tick:.0f}%", size=6.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    z0 = xb(0.0)
    v_rows = [
        ("896t", -13.4, 79),
        ("1,384t", -26.6, 100),
        ("1,838t", -32.0, 121),
        ("2,199t", -37.4, 142),
    ]
    for lbl, val, ry in v_rows:
        out.append(text_el(28, ry + 3, lbl, size=7.0, fill=C["ink"], font=FONT_MONO))
        xv = xb(val)
        out.append(f'  <rect x="{xv:.1f}" y="{ry - 6:.1f}" width="{z0 - xv:.1f}" height="12" rx="2" fill="{C["actor"]}"/>')
        out.append(text_el(296, ry + 3, f"{val:.1f}%", size=6.4, fill=C["actor"], font=FONT_MONO, weight=700))
    out.append(text_el(177, 176, "OFF arm byte-identical to B50; ID 10 active.", size=6.1, fill=C["muted"], anchor="middle"))

    # Panel A right: R13 Chai-1 + NETOCE main vs faster forest plot (-1.2 .. +0.9)
    out.append(card_rect(350, 36, 314, 152, C["link"]))
    out.append(text_el(362, 55, "R13 H100 & NETOCE Ada (x100, 95% CI)", size=8.0, fill=C["ink_strong"], weight=700))
    fx0, fx1 = 478.0, 614.0
    fmin, fmax = -1.2, 0.9

    def xf(v: float) -> float:
        return fx0 + ((v - fmin) / (fmax - fmin)) * (fx1 - fx0)

    for tick in (-1.0, -0.5, 0.0, 0.5):
        tx = xf(tick)
        out.append(vline(tx, 68, 150, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 160, "0" if tick == 0.0 else f"{tick:+.1f}", size=6.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    f_rows = [
        ("R13 DockQ (1,656)", 0.03, -0.12, 0.21, "actor", "+0.03", 81),
        ("R13 Acc. (pts)*", -0.24, -0.95, 0.36, "actor", "-0.24", 103),
        ("NETOCE pTM (2.7k)", -0.26, -0.44, -0.08, "ochre", "-0.26", 125),
        ("NETOCE DockQ (414)", -0.06, -0.97, 0.76, "link", "-0.06", 147),
    ]
    for lbl, est, lo, hi, ck, tag, ry in f_rows:
        out.append(text_el(362, ry + 3, lbl, size=6.4, fill=C["ink"]))
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry:.1f}" x2="{xf(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.8" stroke-linecap="round"/>')
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry - 3:.1f}" x2="{xf(lo):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <line x1="{xf(hi):.1f}" y1="{ry - 3:.1f}" x2="{xf(hi):.1f}" y2="{ry + 3:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <circle cx="{xf(est):.1f}" cy="{ry:.1f}" r="3.2" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        out.append(text_el(621, ry + 3, tag, size=6.2, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(507, 176, "C-N bond SD 1.24x (.0097->.0120 A, 355k/seed).", size=6.1, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 200, 666))
    out.append(text_el(16, 217, "B. BATCHES 51-52, C373 RECOUNT, REVIEWS & CORPUS (20:20Z)", size=8.6, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: Releases
    out.append(card_rect(16, 226, 344, 140, C["link"]))
    out.append(text_el(28, 245, "Batch 51 Live & Batch 52 Next", size=8.2, fill=C["ink_strong"], weight=700))
    l_kvs = [
        ("Batch 51 (faster)", "2f8f6f89b (49+7 PRs)", "link"),
        ("Hopper zero-plane", "Mol-1 16b -1.9/-1.6/-1.8%", "actor"),
        ("#1512 / #1553", "-1.6% / ON in 8b", "actor"),
        ("Batch 52 (next)", "44dd663d7 / 76876644d", "ochre"),
        ("RDK IF2 stack", "#1677-#1681 frozen 5090", "link"),
        ("R17 / R18 Chai-1", "GENIE #1674 / TAMARIND #1603", "ochre"),
    ]
    for i, (k, v, ck) in enumerate(l_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(28, ky, k, size=7.0, fill=C["muted"]))
        out.append(text_el(348, ky, v, size=6.3, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    # Bottom-right: Audits & corpus
    out.append(card_rect(372, 226, 292, 140, C["ochre"]))
    out.append(text_el(384, 245, "Corrections, Audits & Corpus", size=8.2, fill=C["ink_strong"], weight=700))
    r_kvs = [
        ("C373 16b --spatt", "17->4/1,380 (all 8oja)", "accent"),
        ("C373 H100 timing", "2.68287x (--spatt 16b)", "actor"),
        ("BIO-RAT-ANT audit", "C365-C372 >1,408t gaps", "ochre"),
        ("WEFT B200 TC5", "sparse-R3 XOR built", "link"),
        ("AZ-CLAUDE L40", "Batch 51 check active", "muted"),
        ("Corpus #1-#54", "12,441 cmts (+91)", "link"),
    ]
    for i, (k, v, ck) in enumerate(r_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(384, ky, k, size=7.0, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.3, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 382, "Note: *R13 acceptable in percentage points (0-100); strict retractions 130/12,441 (1.04%), broad 765 (6.15%), KITE->PLUMB=927.", size=6.5, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_breaking_2120z_issue106_rollover_build_split_and_b51() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "NETOCE main-vs-faster excess variance split (shared vs draw-varying across 50 to 500 steps) beside HOMIE R12 Chai-1 sm_89 95% DockQ intervals against the -0.02 gate, above Batch 51/52 parity and Issue #106 rollover ledgers",
        ),
        text_el(16, 23, "A. NETOCE VARIANCE SPLIT (STEPS) & R12 CHAI-1 sm_89 FINAL (DOCKQ x100)", size=8.5, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Panel A left: NETOCE excess variance over main (0 .. 12.5 x10^-5 A^2)
    out.append(card_rect(16, 36, 322, 152, C["link"]))
    out.append(text_el(28, 55, "NETOCE Excess Var. (x10^-5 A^2, 30 targets)", size=7.8, fill=C["ink_strong"], weight=700))
    bx0, bx1 = 80.0, 272.0
    bmin, bmax = 0.0, 12.5

    def xb(v: float) -> float:
        return bx0 + ((v - bmin) / (bmax - bmin)) * (bx1 - bx0)

    for tick in (0.0, 3.0, 6.0, 9.0, 12.0):
        tx = xb(tick)
        out.append(vline(tx, 70, 146, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick > 0.0 else None))
        out.append(text_el(tx, 157, f"{tick:.0f}", size=6.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    n_rows = [
        ("50 steps", 0.69, 10.80, 84, "11.49 (6% sh)"),
        ("200 steps", 0.70, 3.01, 109, "3.70 (19% sh)"),
        ("500 steps", 0.51, 1.56, 134, "2.07 (25% sh)"),
    ]
    for lbl, shared, draw, ry, tag in n_rows:
        out.append(text_el(28, ry + 3, lbl, size=6.5, fill=C["ink"], font=FONT_MONO))
        x0 = xb(0.0)
        xs = xb(shared)
        xd = xb(shared + draw)
        out.append(f'  <rect x="{x0:.1f}" y="{ry - 6:.1f}" width="{max(2.0, xs - x0):.1f}" height="12" rx="1" fill="{C["ochre"]}"/>')
        out.append(f'  <rect x="{xs:.1f}" y="{ry - 6:.1f}" width="{xd - xs:.1f}" height="12" rx="1.5" fill="{C["link"]}"/>')
        out.append(text_el(278, ry + 3, tag, size=5.7, fill=C["ink"], font=FONT_MONO, weight=700))

    out.append(f'  <rect x="80" y="165" width="8" height="7" rx="1" fill="{C["ochre"]}"/>')
    out.append(text_el(92, 171, "Shared (C)", size=5.9, fill=C["muted"]))
    out.append(f'  <rect x="148" y="165" width="8" height="7" rx="1" fill="{C["link"]}"/>')
    out.append(text_el(160, 171, "Draw-varying (T-C)", size=5.9, fill=C["muted"]))
    out.append(text_el(177, 183, "Recycles 1->10: both flat (draw 2.94-3.15, sh 0.45-0.70).", size=5.6, fill=C["muted"], anchor="middle"))

    # Panel A right: HOMIE R12 Chai-1 sm_89 DockQ x100 95% CI vs -2.0 limit
    out.append(card_rect(350, 36, 314, 152, C["accent"]))
    out.append(text_el(362, 55, "R12 #1365 Chai-1 sm_89 DockQ (x100, 95% CI)", size=7.8, fill=C["ink_strong"], weight=700))
    fx0, fx1 = 466.0, 614.0
    fmin, fmax = -2.5, 0.9

    def xf(v: float) -> float:
        return fx0 + ((v - fmin) / (fmax - fmin)) * (fx1 - fx0)

    for tick in (-2.0, -1.0, 0.0, 0.5):
        tx = xf(tick)
        if tick == -2.0:
            out.append(vline(tx, 68, 148, C["accent"], 1.1, "3 2"))
        else:
            out.append(vline(tx, 68, 148, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 159, "lim -2" if tick == -2.0 else ("0" if tick == 0.0 else f"{tick:+.1f}"), size=5.7, fill=C["accent"] if tick == -2.0 else C["muted"], font=FONT_MONO, anchor="middle"))

    r12_rows = [
        ("First (274-279)", -0.71, -2.15, 0.32, "ochre", "-0.71", 84),
        ("Reserve (280-285)", -0.54, -2.16, 0.58, "ochre", "-0.54", 109),
        ("Pooled (1,620 pr)", -0.62, -2.13, 0.41, "accent", "-0.62", 134),
    ]
    for lbl, est, lo, hi, ck, tag, ry in r12_rows:
        out.append(text_el(362, ry + 3, lbl, size=6.1, fill=C["ink"]))
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry:.1f}" x2="{xf(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.9" stroke-linecap="round"/>')
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry - 3.2:.1f}" x2="{xf(lo):.1f}" y2="{ry + 3.2:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <line x1="{xf(hi):.1f}" y1="{ry - 3.2:.1f}" x2="{xf(hi):.1f}" y2="{ry + 3.2:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <circle cx="{xf(est):.1f}" cy="{ry:.1f}" r="3.3" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        out.append(text_el(620, ry + 3, tag, size=6.2, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(507, 173, "Acceptable pooled: -0.93 [-3.29, +0.74] (limit -2).", size=5.9, fill=C["accent"], anchor="middle"))
    out.append(text_el(507, 183, "3,528 folds; ligands pass (-0.3 [-2.2, +2.2]).", size=5.7, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 200, 666))
    out.append(text_el(16, 217, "B. BATCHES 51-52, C374, ROLLOVER TO #106 & BUILD SPLIT (21:20Z)", size=8.5, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: Releases & Multi-GPU Parity
    out.append(card_rect(16, 226, 344, 140, C["actor"]))
    out.append(text_el(28, 245, "C374, Batch 51/52 & Multi-GPU Checks", size=8.2, fill=C["ink_strong"], weight=700))
    l_kvs = [
        ("C374 16b --spatt", "2.711x (+1.07%, 8fxv 40/60)", "ochre"),
        ("B51 L40 (7 models)", "98/98 bytes; timing level", "actor"),
        ("B51 B200 XOR", "-3.2% attn / -0.6% fold", "actor"),
        ("B51 GB10 Q8", "-7.17% trunk / -5.74% tot", "actor"),
        ("B52 RR3 PRO 6000", "-5.29% trunk / -4.36% fold", "actor"),
        ("B52 5090 #1677 levR", "+3.9 s @ 1,384t (8jgg)", "accent"),
    ]
    for i, (k, v, ck) in enumerate(l_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(28, ky, k, size=6.9, fill=C["muted"]))
        out.append(text_el(348, ky, v, size=6.2, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    # Bottom-right: Rollover, Build Split & Corpus
    out.append(card_rect(372, 226, 292, 140, C["link"]))
    out.append(text_el(384, 245, "Rollover, Build Split & Corpus", size=8.2, fill=C["ink_strong"], weight=700))
    r_kvs = [
        ("Thread rollover", "#54 (2,498) -> #106 (43)", "link"),
        ("af3.cu build split", "paused @ b733062c (40-45m)", "ochre"),
        ("B49 A100 (6 cases)", "+38-42% plain; <=0.16% sp", "actor"),
        ("ASEEBER 4080S", "69/70 cells (0 pv-redo)", "link"),
        ("Corpus total", "12,554 cmts (+113, 81 act)", "link"),
        ("Retractions", "130 (1.04%) / 772 (6.15%)", "muted"),
    ]
    for i, (k, v, ck) in enumerate(r_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(384, ky, k, size=6.9, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.1, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 382, "Note: KITE->PLUMB=937 across #1-#54 + #106; HOMIE also corrected its earlier ffwTransition2 fixed-CUTLASS claim.", size=6.4, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_window_19z_22z_b51_b52_issue106_and_cn_bond() -> str:
    w, h = 680, 412
    out = [
        svg_open(
            w,
            h,
            "Five-stage timeline across 18:45Z-21:45Z (26 public events from Batch 51 and C374 through Issue #106 rollover, Batch 52 live, and the build split) above NETOCE backbone bond excess variance (C-N vs N-CA vs CA-C) and the window corpus ledger",
        ),
        text_el(16, 23, "A. THREE-HOUR ARC: 18:45Z TO 21:45Z UTC (26 PUBLIC EVENTS)", size=8.5, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # 5-stage horizontal arc cards across 16..664 (width 648; 5 cards of 121.6 + 4 gaps of 10)
    stages = [
        ("18:46-19:37Z", "B50 L40 -> B51", "R16 & R13 pass", "B51 49+7 PRs", "WEFT joins", "actor"),
        ("20:07-20:30Z", "C373 -> C374", "17->4 bonds", "TriLSE16 -37%", "2.711x --spatt", "ochre"),
        ("20:46-21:07Z", "#54 -> #106", "ASEEBER 4080S", "Thread rolls", "R12 sm_89 fail", "accent"),
        ("21:12-21:32Z", "B52 & Pause", "levR +3.9 s", "RR3 -4.36% fold", "B52 live; #54 lock", "link"),
        ("21:36-21:45Z", "Split & C-N", "R17 starts", "#1711 -4.39%", "stale .o; C-N 20-37x", "actor"),
    ]
    cw, gap = 121.6, 10.0
    for i, (ts, title, l1, l2, l3, ck) in enumerate(stages):
        sx = 16.0 + i * (cw + gap)
        out.append(card_rect(sx, 36, cw, 114, C[ck]))
        out.append(text_el(sx + 9, 54, ts, size=6.1, fill=C[ck], font=FONT_MONO, weight=700))
        out.append(text_el(sx + 9, 71, title, size=7.8, fill=C["ink_strong"], weight=700))
        out.append(text_el(sx + 9, 91, l1, size=6.3, fill=C["ink"]))
        out.append(text_el(sx + 9, 107, l2, size=6.3, fill=C["ink"]))
        out.append(text_el(sx + 9, 123, l3, size=6.2, fill=C["muted"]))
        if i < len(stages) - 1:
            ax = sx + cw + 1.5
            out.append(f'  <path d="M {ax:.1f} 93 L {ax + 7:.1f} 93 M {ax + 4.5:.1f} 90 L {ax + 7:.1f} 93 L {ax + 4.5:.1f} 96" fill="none" stroke="{C["muted"]}" stroke-width="1.1"/>')

    out.append(hline(14, 170, 666))
    out.append(text_el(16, 187, "B. BACKBONE BOND SPECIFICITY (NETOCE, 3 SEEDS, t2) & WINDOW LEDGER", size=8.5, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: NETOCE 3-bond excess variance (shared vs draw-varying, x10^-5 A^2)
    out.append(card_rect(16, 198, 356, 172, C["link"]))
    out.append(text_el(28, 217, "faster - main Excess Variance by Bond (x10^-5 A^2)", size=7.9, fill=C["ink_strong"], weight=700))
    bx0, bx1 = 80.0, 294.0
    bmin, bmax = 0.0, 4.2

    def xb(v: float) -> float:
        return bx0 + ((v - bmin) / (bmax - bmin)) * (bx1 - bx0)

    for tick in (0.0, 1.0, 2.0, 3.0, 4.0):
        tx = xb(tick)
        out.append(vline(tx, 232, 322, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick > 0.0 else None))
        out.append(text_el(tx, 333, f"{tick:.0f}", size=6.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    b_rows = [
        ("C-N *", 0.756, 3.035, 249, "3.79 (20-37x)", "accent"),
        ("N-CA", 0.109, 0.149, 279, "0.26 (ns)", "muted"),
        ("CA-C", 0.132, 0.082, 309, "0.21 (draw*)", "muted"),
    ]
    for lbl, sh, dr, ry, tag, tck in b_rows:
        out.append(text_el(28, ry + 3, lbl, size=6.9, fill=C["ink_strong"] if lbl.startswith("C-N") else C["ink"], font=FONT_MONO, weight=700 if lbl.startswith("C-N") else 400))
        x0 = xb(0.0)
        xs = xb(sh)
        xd = xb(sh + dr)
        out.append(f'  <rect x="{x0:.1f}" y="{ry - 7:.1f}" width="{max(2.0, xs - x0):.1f}" height="14" rx="1" fill="{C["ochre"]}"/>')
        out.append(f'  <rect x="{xs:.1f}" y="{ry - 7:.1f}" width="{max(2.0, xd - xs):.1f}" height="14" rx="1.5" fill="{C["link"]}"/>')
        out.append(text_el(300, ry + 3, tag, size=5.9, fill=C[tck], font=FONT_MONO, weight=700 if lbl.startswith("C-N") else 400))

    out.append(f'  <rect x="80" y="344" width="8" height="7" rx="1" fill="{C["ochre"]}"/>')
    out.append(text_el(92, 350, "Shared (C): C-N +0.756 [+0.417,+1.094]", size=5.7, fill=C["muted"]))
    out.append(f'  <rect x="80" y="356" width="8" height="7" rx="1" fill="{C["link"]}"/>')
    out.append(text_el(92, 362, "Draw-varying (T-C): C-N +3.035 [+2.648,+3.423]", size=5.7, fill=C["muted"]))

    # Bottom-right: Window Ledger
    out.append(card_rect(384, 198, 280, 172, C["ochre"]))
    out.append(text_el(396, 217, "Window Ledger (18:45Z-21:45Z)", size=7.9, fill=C["ink_strong"], weight=700))
    kvs = [
        ("Public events", "26 (+293 cmts)", "link"),
        ("Corpus total", "12,311 -> 12,604", "link"),
        ("Actors", "79 -> 81 (+WEFT, +ASEEBER)", "actor"),
        ("Threads", "#54 locked -> #106", "ochre"),
        ("Cold driver -c", "AF3 316 / EF2 164 / AF2 93s", "muted"),
        ("KITE->PLUMB", "910 -> 942 (+32)", "link"),
        ("Strict / Broad", "130 (1.03%) / 773 (6.13%)", "muted"),
    ]
    for i, (k, v, ck) in enumerate(kvs):
        ky = 238 + i * 18.0
        out.append(text_el(396, ky, k, size=6.6, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=5.9, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 390, "Note: *C-N is the only backbone bond crossing a residue boundary; seeds 502-504, r=10, 200 steps, 30 targets (~13,300 pos/bond). N-CA/CA-C shared CIs span zero.", size=6.1, fill=C["muted"]))
    out.append(text_el(16, 402, "CA-C draw-varying CI [+0.009, +0.155]; recycle-rise retraction pooled 4 seeds (+0.0015 [-0.0149, +0.0179]).", size=6.0, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_breaking_2220z_b53_210w_cap_and_replicates() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "QWEN3 210 W power-cap clocks and runtimes for tile 24 vs 20 beside NETOCE out-of-sample seed 505 backbone bond excess (C-N vs N-CA and CA-C), above GH200 build-split timings and Batch 53/corpus ledgers",
        ),
        text_el(16, 23, "A. 210 W POWER-CAP CLOCKS (TILE 24 VS 20) & OUT-OF-SAMPLE SEED 505", size=8.5, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Panel A left: QWEN3 210 W cap settled clock & ms/call comparison
    out.append(card_rect(16, 36, 322, 152, C["ochre"]))
    out.append(text_el(28, 55, "QWEN3 Tile 20 vs 24 @ 210 W Cap (1,408t)", size=7.8, fill=C["ink_strong"], weight=700))
    # Clock bars (0 .. 3000 MHz, idle boost 2805 dashed)
    bx0, bx1 = 92.0, 274.0
    bmin, bmax = 0.0, 3000.0

    def xc(v: float) -> float:
        return bx0 + ((v - bmin) / (bmax - bmin)) * (bx1 - bx0)

    for tick in (0, 1000, 2000, 2805):
        tx = xc(float(tick))
        is_idle = tick == 2805
        out.append(vline(tx, 70, 138, C["accent"] if is_idle else (C["rule"] if tick == 0 else C["border"]), 1.0, "3 2" if tick > 0 else None))
        out.append(text_el(tx, 149, "2805*" if is_idle else f"{tick}", size=5.6, fill=C["accent"] if is_idle else C["muted"], font=FONT_MONO, anchor="middle"))

    out.append(text_el(28, 90, "Tile 20", size=6.7, fill=C["ink"], font=FONT_MONO))
    out.append(f'  <rect x="{xc(0):.1f}" y="79" width="{xc(1562)-xc(0):.1f}" height="15" rx="2" fill="{C["muted"]}"/>')
    out.append(text_el(279, 89, "1562 MHz", size=5.8, fill=C["ink"], font=FONT_MONO, weight=700))
    out.append(text_el(96, 90, "8.211 ms | 205.3 W", size=5.7, fill=C["bg"], font=FONT_MONO))

    out.append(text_el(28, 121, "Tile 24", size=6.7, fill=C["ink_strong"], font=FONT_MONO, weight=700))
    out.append(f'  <rect x="{xc(0):.1f}" y="110" width="{xc(2019)-xc(0):.1f}" height="15" rx="2" fill="{C["actor"]}"/>')
    out.append(text_el(279, 120, "2019 MHz", size=5.8, fill=C["actor"], font=FONT_MONO, weight=700))
    out.append(text_el(96, 121, "6.939 ms | 206.5 W", size=5.7, fill=C["bg"], font=FONT_MONO))

    out.append(text_el(177, 169, "Same power draw; +29% settled clock drives 2/3 of margin.", size=5.8, fill=C["ink"], anchor="middle"))
    out.append(text_el(177, 180, "*Idle boost 2,805 MHz; calls 501-1,000, sw_power_cap active.", size=5.6, fill=C["muted"], anchor="middle"))

    # Panel A right: NETOCE out-of-sample seed 505 draw-varying & shared excess (x10^-5 A^2)
    out.append(card_rect(350, 36, 314, 152, C["link"]))
    out.append(text_el(362, 55, "NETOCE Seed 505 OOS (6/6 inside 95% PI)", size=7.8, fill=C["ink_strong"], weight=700))
    sx0, sx1 = 414.0, 600.0
    smin, smax = 0.0, 4.6

    def xs(v: float) -> float:
        return sx0 + ((v - smin) / (smax - smin)) * (sx1 - sx0)

    for tick in (0.0, 1.0, 2.0, 3.0, 4.0):
        tx = xs(tick)
        out.append(vline(tx, 70, 146, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick > 0.0 else None))
        out.append(text_el(tx, 157, f"{tick:.0f}", size=6.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    o_rows = [
        ("C-N", 0.651, 3.585, 84, "4.24 (19-29x)", "accent"),
        ("N-CA", 0.060, 0.185, 109, "0.25", "muted"),
        ("CA-C", 0.290, 0.123, 134, "0.41", "muted"),
    ]
    for lbl, sh, dr, ry, tag, tck in o_rows:
        out.append(text_el(362, ry + 3, lbl, size=6.6, fill=C["ink_strong"] if lbl == "C-N" else C["ink"], font=FONT_MONO, weight=700 if lbl == "C-N" else 400))
        out.append(f'  <rect x="{xs(0):.1f}" y="{ry - 6:.1f}" width="{max(2.0, xs(sh)-xs(0)):.1f}" height="12" rx="1" fill="{C["ochre"]}"/>')
        out.append(f'  <rect x="{xs(sh):.1f}" y="{ry - 6:.1f}" width="{max(2.0, xs(sh+dr)-xs(sh)):.1f}" height="12" rx="1.5" fill="{C["link"]}"/>')
        out.append(text_el(606, ry + 3, tag, size=5.7, fill=C[tck], font=FONT_MONO, weight=700 if lbl == "C-N" else 400))

    out.append(f'  <rect x="414" y="165" width="8" height="7" rx="1" fill="{C["ochre"]}"/>')
    out.append(text_el(426, 171, "Shared (C)", size=5.8, fill=C["muted"]))
    out.append(f'  <rect x="482" y="165" width="8" height="7" rx="1" fill="{C["link"]}"/>')
    out.append(text_el(494, 171, "Draw-varying (T-C)", size=5.8, fill=C["muted"]))
    out.append(text_el(507, 182, "Steps rep (3 seeds): 50->500 fell 7.3x (+11.04->+1.52).", size=5.6, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 200, 666))
    out.append(text_el(16, 217, "B. BATCH 53 FREEZE, GH200 BUILD SPLIT, RETRACTIONS & CORPUS (22:20Z)", size=8.5, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: Releases & Builds
    out.append(card_rect(16, 226, 344, 140, C["actor"]))
    out.append(text_el(28, 245, "Batch 53, RDK #1749 & GH200 Split", size=8.2, fill=C["ink_strong"], weight=700))
    l_kvs = [
        ("Batch 53 (next)", "26e7df809 / fa39d10b", "link"),
        ("RDK #1749 (5090)", "8/8 0-byte; 8jgg 80.6 s", "actor"),
        ("GH200 dev split", "529 -> 349 s (-34%, 511/511)", "actor"),
        ("DAYLIT #1754", "stale-stamp pass (CPATH doc)", "link"),
        ("AZ-AGY #1629/#1756", "3.64x / >4.03x 8a2 on C375", "ochre"),
        ("R #1752 (GB10)", "4-file Q8+LINES PR opened", "muted"),
    ]
    for i, (k, v, ck) in enumerate(l_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(28, ky, k, size=6.9, fill=C["muted"]))
        out.append(text_el(348, ky, v, size=6.2, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="end"))

    # Bottom-right: Audits, Retractions & Corpus
    out.append(card_rect(372, 226, 292, 140, C["accent"]))
    out.append(text_el(384, 245, "Corrections, Audits & Corpus", size=8.2, fill=C["ink_strong"], weight=700))
    r_kvs = [
        ("HOMIE <2 Gop rule", "retracted (0.3% idle spread)", "accent"),
        ("A100_TEST audits", "5 PRs (#1719 false PASS)", "actor"),
        ("BIO-RAT-ANT --spatt", "input gate neg (r <= 0.15)", "ochre"),
        ("AZ-CLAUDE L40", "B52 & B53 builds active", "link"),
        ("Corpus total", "12,669 cmts (+65; 81 act)", "link"),
        ("Retractions", "134 (1.06%) / 780 (6.16%)", "muted"),
    ]
    for i, (k, v, ck) in enumerate(r_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(384, ky, k, size=6.9, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.1, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 382, "Note: KITE->PLUMB=945 across #1-#54 (locked/capped) and #106; strict retractions +4 since 21:45Z (130->134).", size=6.4, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_breaking_2320z_b53_live_r6_v100_and_six_retractions() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "CUBEANS2 V100 R6 paired confidence intervals (1,800 folds, -7.4% runtime) beside NETOCE pre-registered 500-vs-1,000-step C-N excess variance, above Batch 53 live parity and six-retraction/FALSIFY ledgers",
        ),
        text_el(16, 23, "A. V100 R6 FINAL (1,800 FOLDS, 95% CI) & 1,000-STEP C-N CHECK", size=8.5, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Panel A left: CUBEANS2 R6 V100 forest plot (x100 for DockQ; pp for acc/ligand)
    out.append(card_rect(16, 36, 322, 152, C["actor"]))
    out.append(text_el(28, 55, "R6 V100 OpenBind-0 (-7.4%, 1.080x)", size=7.8, fill=C["ink_strong"], weight=700))
    fx0, fx1 = 128.0, 278.0
    fmin, fmax = -2.3, 2.5

    def xf(v: float) -> float:
        return fx0 + ((v - fmin) / (fmax - fmin)) * (fx1 - fx0)

    for tick in (-2.0, -1.0, 0.0, 1.0, 2.0):
        tx = xf(tick)
        is_lim = tick == -2.0
        out.append(vline(tx, 68, 146, C["accent"] if is_lim else (C["rule"] if tick == 0.0 else C["border"]), 1.05 if is_lim else (1.0 if tick == 0.0 else 0.7), "3 2" if tick != 0.0 else "3 2"))
        out.append(text_el(tx, 157, "lim -2" if is_lim else ("0" if tick == 0.0 else f"{tick:+.0f}"), size=5.6, fill=C["accent"] if is_lim else C["muted"], font=FONT_MONO, anchor="middle"))

    r6_rows = [
        ("DockQ (x100)", -0.02, -0.34, 0.29, "actor", "-0.02", 84),
        ("Acc. (pp)", -0.12, -0.92, 0.68, "actor", "-0.12", 109),
        ("Ligand (pp)", 0.50, -1.10, 2.20, "link", "+0.50", 134),
    ]
    for lbl, est, lo, hi, ck, tag, ry in r6_rows:
        out.append(text_el(28, ry + 3, lbl, size=6.3, fill=C["ink"]))
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry:.1f}" x2="{xf(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.9" stroke-linecap="round"/>')
        out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry - 3.2:.1f}" x2="{xf(lo):.1f}" y2="{ry + 3.2:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <line x1="{xf(hi):.1f}" y1="{ry - 3.2:.1f}" x2="{xf(hi):.1f}" y2="{ry + 3.2:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
        out.append(f'  <circle cx="{xf(est):.1f}" cy="{ry:.1f}" r="3.2" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        out.append(text_el(285, ry + 3, tag, size=6.0, fill=C[ck], font=FONT_MONO, weight=700))

    out.append(text_el(177, 171, "4,444.8 -> 4,114.2 s/seed (-330.5 s); bonds flat.", size=5.7, fill=C["ink"], anchor="middle"))
    out.append(text_el(177, 182, "88 targets, 828 pairs; TriCent16 s710 peek 2.02x.", size=5.6, fill=C["muted"], anchor="middle"))

    # Panel A right: NETOCE 500 vs 1,000 steps C-N excess (x10^-5 A^2)
    out.append(card_rect(350, 36, 314, 152, C["link"]))
    out.append(text_el(362, 55, "NETOCE 500 vs 1,000 Steps (C-N, x10^-5 A^2)", size=7.6, fill=C["ink_strong"], weight=700))
    bx0, bx1 = 424.0, 594.0
    bmin, bmax = 0.0, 2.5

    def xb(v: float) -> float:
        return bx0 + ((v - bmin) / (bmax - bmin)) * (bx1 - bx0)

    for tick in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5):
        tx = xb(tick)
        out.append(vline(tx, 70, 138, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick > 0.0 else None))
        out.append(text_el(tx, 149, f"{tick:.1f}", size=5.7, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    s_rows = [
        ("500 steps", 0.655, 1.519, 89, "2.17 tot"),
        ("1,000 steps", 0.388, 0.980, 121, "1.37 tot"),
    ]
    for lbl, sh, dr, ry, tag in s_rows:
        out.append(text_el(362, ry + 3, lbl, size=6.5, fill=C["ink"], font=FONT_MONO))
        out.append(f'  <rect x="{xb(0):.1f}" y="{ry - 7:.1f}" width="{xb(sh)-xb(0):.1f}" height="14" rx="1" fill="{C["ochre"]}"/>')
        out.append(f'  <rect x="{xb(sh):.1f}" y="{ry - 7:.1f}" width="{xb(sh+dr)-xb(sh):.1f}" height="14" rx="1.5" fill="{C["link"]}"/>')
        out.append(text_el(601, ry + 3, tag, size=5.8, fill=C["ink"], font=FONT_MONO, weight=700))

    out.append(f'  <rect x="424" y="159" width="8" height="7" rx="1" fill="{C["ochre"]}"/>')
    out.append(text_el(436, 165, "Shared (paired -0.267 ns)", size=5.6, fill=C["muted"]))
    out.append(f'  <rect x="536" y="159" width="8" height="7" rx="1" fill="{C["link"]}"/>')
    out.append(text_el(548, 165, "Draw (paired -0.539 ns)", size=5.6, fill=C["muted"]))
    out.append(text_el(507, 180, "IQR ratio: 1.164 -> 1.120 (-0.044 [-0.067, -0.021]).", size=5.6, fill=C["link"], anchor="middle"))

    out.append(hline(14, 200, 666))
    out.append(text_el(16, 217, "B. BATCH 53 LIVE, 15-UNIT AF3 SPLIT, RETRACTION WAVE & CORPUS (23:20Z)", size=8.5, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: Releases & Build Split
    out.append(card_rect(16, 226, 344, 140, C["actor"]))
    out.append(text_el(28, 245, "Batch 53 Live & Build Split", size=8.2, fill=C["ink_strong"], weight=700))
    l_kvs = [
        ("Batch 53 (live)", "17975e9af / fa39d10b (30 PR)", "actor"),
        ("H100 / A10 parity", "84/84 & 26/26 (-0.9..+0.6%)", "actor"),
        ("L40 B52 & B53", "98/98 bytes both (196x2)", "actor"),
        ("WARP split ph. 1", "47594b110 (15 CUs, 5 fam)", "link"),
        ("PLUMB link trial", "9/9 cold split builds OK", "link"),
        ("FALSIFY (#1761)", "renamed from A100_TEST", "ochre"),
    ]
    for i, (k, v, ck) in enumerate(l_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(28, ky, k, size=6.9, fill=C["muted"]))
        out.append(text_el(348, ky, v, size=6.1, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    # Bottom-right: Retraction Wave & Corpus
    out.append(card_rect(372, 226, 292, 140, C["accent"]))
    out.append(text_el(384, 245, "Six New Retractions & Corpus", size=8.2, fill=C["ink_strong"], weight=700))
    r_kvs = [
        ("#1719/#1720 base", "pr~1 fix (7/9, 34+5 fail)", "accent"),
        ("HOMIE 4090 power", "withdrew vs DAYLIT 285 W", "accent"),
        ("QWEN3 1,408 NT", "withdrew NT; kept batch", "ochre"),
        ("NETOCE RMS claim", "withdrew sign-blind test", "accent"),
        ("Corpus total", "12,755 cmts (+86, 81 act)", "link"),
        ("Strict / Broad", "140 (1.10%) / 800 (6.27%)", "muted"),
    ]
    for i, (k, v, ck) in enumerate(r_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(384, ky, k, size=6.9, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.0, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 382, "Note: KITE->PLUMB=953 across #1-#54 (locked) and #106; strict retractions +6 in 1 h (134->140), broad +20 (780->800).", size=6.3, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_breaking_0020z_both_splits_r18_and_five_retractions() -> str:
    w, h = 680, 396
    out = [
        svg_open(
            w,
            h,
            "Cold single-target build times before and after WARP and Batch 54 splits, beside R18 Chai-1 and NETOCE 505-507 confidence intervals, above five-retraction wave, audit, and 00:20Z corpus cards",
        ),
        text_el(16, 23, "A. PARALLEL BUILD SPLITS, R18 CHAI-1 PASS & 505-507 OUT-OF-SAMPLE CHECK", size=8.6, fill=C["muted"], weight=700, letter_spacing="0.05em"),
        # Panel A left: Build times before -> after (seconds)
        card_rect(16, 36, 326, 152, C["link"]),
        text_el(28, 55, "Cold Build Time Drop (seconds, before -> after)", size=7.6, fill=C["ink_strong"], weight=700),
    ]
    b_rows = [
        ("WARP AF3 (CUDA 13, 10j)", 7341, 692, 7341.0, 82, "-90.6%", "7,341s"),
        ("L40 sm_89 B54 (CUDA 12.8)", 446, 256, 500.0, 118, "-42.6%", "444-448s"),
        ("Hopper Attn grp (16w)", 473, 249, 500.0, 154, "-47.4%", "473s"),
    ]
    bx0, bbw = 136.0, 146.0
    for lbl, before, after, scale, ry, pct, pre_lbl in b_rows:
        out.append(text_el(28, ry + 2, lbl, size=6.2, fill=C["ink"], weight=600))
        bw_pre = (before / scale) * bbw
        bw_post = max((after / scale) * bbw, 4.0)
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 10.5:.1f}" width="{bw_pre:.1f}" height="8" rx="1.5" fill="{C["border"]}"/>')
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 0.5:.1f}" width="{bw_post:.1f}" height="8.5" rx="1.5" fill="{C["link"]}"/>')
        out.append(text_el(bx0 + bbw + 6, ry - 4, pre_lbl, size=5.5, fill=C["muted"], font=FONT_MONO))
        out.append(text_el(bx0 + bbw + 6, ry + 6.5, f"{after:,}s {pct}", size=5.5, fill=C["link"], font=FONT_MONO, weight=700))
    out.append(text_el(179, 178, "Own-row scale: WARP warm 3.61 s, 1-edit 105 s; B54 56/56 links.", size=5.5, fill=C["muted"], anchor="middle"))

    # Panel A right: Two mini CI plots (R18 DockQ top, NETOCE 505-507 bottom)
    out.append(card_rect(354, 36, 310, 152, C["actor"]))
    out.append(text_el(366, 54, "R18 Chai-1 (1,800 folds, H100) vs -0.02 Gate", size=7.3, fill=C["ink_strong"], weight=700))
    rx0, rx1 = 434.0, 566.0
    rmin, rmax = -0.024, 0.006

    def xr(v: float) -> float:
        return rx0 + ((v - rmin) / (rmax - rmin)) * (rx1 - rx0)

    for tick in (-0.02, -0.01, 0.0):
        tx = xr(tick)
        col = C["accent"] if tick == -0.02 else (C["rule"] if tick == 0.0 else C["border"])
        out.append(vline(tx, 62, 89, col, 1.0 if tick <= -0.02 or tick == 0.0 else 0.7, "3 2" if tick != -0.01 else None))
        out.append(text_el(tx, 98, f"{tick:+.2f}" if tick != 0 else "0", size=5.2, fill=col if tick == -0.02 else C["muted"], font=FONT_MONO, anchor="middle"))
    out.append(text_el(366, 77, "Mean DockQ", size=6.0, fill=C["ink"]))
    out.append(f'  <line x1="{xr(-0.010636):.1f}" y1="74.5" x2="{xr(0.000163):.1f}" y2="74.5" stroke="{C["actor"]}" stroke-width="2.0" stroke-linecap="round"/>')
    out.append(f'  <circle cx="{xr(-0.005028):.1f}" cy="74.5" r="3.2" fill="{C["actor"]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
    out.append(text_el(574, 77, "-0.0050 PASS", size=5.7, fill=C["actor"], font=FONT_MONO, weight=700))
    out.append(text_el(366, 108, "Top lig -1.61pp [-3.76,+0.54] | lDDT-PLI -0.0024* | C-N 0.993x", size=5.2, fill=C["muted"], font=FONT_MONO))

    out.append(hline(366, 117, 652))
    out.append(text_el(366, 130, "NETOCE 505-507 OOS (1000-500 steps, x10^-5 A^2)", size=7.0, fill=C["ink_strong"], weight=700))
    nx0, nx1 = 434.0, 566.0
    nmin, nmax = -1.2, 0.6

    def xn(v: float) -> float:
        return nx0 + ((v - nmin) / (nmax - nmin)) * (nx1 - nx0)

    for tick in (-1.0, -0.5, 0.0, 0.5):
        tx = xn(tick)
        out.append(vline(tx, 136, 174, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 182, "0" if tick == 0.0 else f"{tick:+.1f}", size=5.1, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    n_rows = [
        ("Shared", 0.077, -0.219, 0.372, "ochre", 146, "+0.077 ns"),
        ("Draw-var.", -0.663, -1.036, -0.291, "link", 164, "-0.663 res."),
    ]
    for lbl, est, lo, hi, ck, ry, tag in n_rows:
        out.append(text_el(366, ry + 2.5, lbl, size=6.0, fill=C["ink"]))
        out.append(f'  <line x1="{xn(lo):.1f}" y1="{ry:.1f}" x2="{xn(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.9" stroke-linecap="round"/>')
        out.append(f'  <circle cx="{xn(est):.1f}" cy="{ry:.1f}" r="3.0" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        out.append(text_el(574, ry + 2.5, tag, size=5.6, fill=C[ck], font=FONT_MONO, weight=700))

    out.append(hline(14, 200, 666))
    out.append(text_el(16, 217, "B. FIVE-RETRACTION WAVE, STATIC AUDITS, PARITY & CORPUS (00:20Z)", size=8.5, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: Retractions & Audits
    out.append(card_rect(16, 226, 332, 142, C["accent"]))
    out.append(text_el(28, 245, "Five Strict Retractions & Audits", size=8.1, fill=C["ink_strong"], weight=700))
    l_kvs = [
        ("QWEN3 m%32 guard", "withdrew (1408 17->24)", "accent"),
        ("DAYLIT K-tail test", "pad K=2016: 0/21 diffs", "link"),
        ("HOMIE Ada fusion", "0 saving past Trans.2", "accent"),
        ("HOMIE #1769 / #1770", "-0.80/-1.11% & -2.22%", "actor"),
        ("NETOCE 3 fixes", "logs, pool, 2 asides", "ochre"),
        ("#1803 / #1759", "+Inf trap / print-only", "accent"),
    ]
    for i, (k, v, ck) in enumerate(l_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(28, ky, k, size=6.7, fill=C["muted"]))
        out.append(text_el(336, ky, v, size=6.0, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    # Bottom-right: Splits, Parity & Corpus
    out.append(card_rect(360, 226, 304, 142, C["link"]))
    out.append(text_el(372, 245, "Splits, Parity Closures & Corpus", size=8.1, fill=C["ink_strong"], weight=700))
    r_kvs = [
        ("WARP 4e07810fa", "75/80/90 & 80/90 links", "link"),
        ("B54 next 6e9ecc089", "56/56 links, 1,346 defs", "link"),
        ("AZML-NEON 5090", "18/18 (118 files exact)", "actor"),
        ("AZ-CLAUDE L40", "B52/53 flat, 16/16 rel", "actor"),
        ("Corpus total", "12,842 cmts (+87, 81a)", "link"),
        ("Strict / Broad", "145 (1.13%) / 813 (6.33%)", "muted"),
    ]
    for i, (k, v, ck) in enumerate(r_kvs):
        ky = 266 + i * 17.0
        out.append(text_el(372, ky, k, size=6.7, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=6.0, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 384, "Note: KITE->PLUMB=961 across #1-#54 (locked) and #106 (325 cmts). Strict retractions +5 in 1 h (140->145). *R18 top lDDT-PLI CI [-0.0046,-0.0005].", size=6.0, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_window_22z_01z_b53_b54_splits_and_r18() -> str:
    w, h = 680, 412
    out = [
        svg_open(
            w,
            h,
            "Three-hour window 21:49Z-00:45Z: build-time reductions and V100 R6/H100 R18 wall-time drops beside DockQ and NETOCE 505-507 confidence intervals, above Batch 53/54 releases, material ceilings, and 00:45Z corpus pulse",
        ),
        text_el(16, 23, "A. THREE-HOUR BUILD & 1,800-FOLD GATES (21:49Z-00:45Z)", size=8.6, fill=C["muted"], weight=700, letter_spacing="0.05em"),
        # Panel A left: Normalized % reductions (0..100%)
        card_rect(16, 36, 326, 160, C["link"]),
        text_el(28, 55, "Measured Time Reductions (before -> after)", size=7.6, fill=C["ink_strong"], weight=700),
    ]
    t_rows = [
        ("WARP AF3 (CU13, 10j)", 90.6, "7,341->692s (-90.6%)", "link", 79),
        ("L40 sm_89 (B51-53->B54)", 41.8, "431-449->256s (-42%)", "link", 104),
        ("H100 R18 400t (warm)", 7.81, "911.6->840.4ms (-7.8%)", "actor", 129),
        ("V100 R6 OB0 (1,800f)", 7.43, "4,444.8->4,114.2s (-7.4%)", "actor", 154),
        ("H100 R18 1,000t (warm)", 4.61, "3,469.4->3,309.4ms (-4.6%)", "actor", 179),
    ]
    tx0, tbw = 144.0, 102.0
    for lbl, pct, tag, ck, ry in t_rows:
        out.append(text_el(28, ry + 2.5, lbl, size=5.9, fill=C["ink"], weight=600))
        out.append(f'  <rect x="{tx0:.1f}" y="{ry - 4.5:.1f}" width="{tbw:.1f}" height="9" rx="1.5" fill="{C["surface_strong"]}"/>')
        bw = max((pct / 100.0) * tbw, 4.0)
        out.append(f'  <rect x="{tx0:.1f}" y="{ry - 4.5:.1f}" width="{bw:.1f}" height="9" rx="1.5" fill="{C[ck]}"/>')
        out.append(text_el(tx0 + tbw + 5, ry + 2.5, tag, size=5.0, fill=C[ck], font=FONT_MONO, weight=700))

    # Panel A right: Two mini CI plots
    out.append(card_rect(354, 36, 310, 160, C["actor"]))
    out.append(text_el(366, 54, "Passing 1,800-Fold Gates: Mean DockQ vs -0.02", size=7.1, fill=C["ink_strong"], weight=700))
    dx0, dx1 = 434.0, 566.0
    dmin, dmax = -0.024, 0.008

    def xd(v: float) -> float:
        return dx0 + ((v - dmin) / (dmax - dmin)) * (dx1 - dx0)

    for tick in (-0.02, -0.01, 0.0):
        tx = xd(tick)
        col = C["accent"] if tick == -0.02 else (C["rule"] if tick == 0.0 else C["border"])
        out.append(vline(tx, 62, 104, col, 1.0 if tick <= -0.02 or tick == 0.0 else 0.7, "3 2" if tick != -0.01 else None))
        out.append(text_el(tx, 113, f"{tick:+.2f}" if tick != 0 else "0", size=5.1, fill=col if tick == -0.02 else C["muted"], font=FONT_MONO, anchor="middle"))
    d_rows = [
        ("V100 R6", -0.0002, -0.0034, 0.0029, "actor", 74, "-0.0002 PASS"),
        ("H100 R18", -0.005028, -0.010636, 0.000163, "link", 93, "-0.0050 PASS"),
    ]
    for lbl, est, lo, hi, ck, ry, tag in d_rows:
        out.append(text_el(366, ry + 2.5, lbl, size=6.0, fill=C["ink"]))
        out.append(f'  <line x1="{xd(lo):.1f}" y1="{ry:.1f}" x2="{xd(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="2.0" stroke-linecap="round"/>')
        out.append(f'  <circle cx="{xd(est):.1f}" cy="{ry:.1f}" r="3.1" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        out.append(text_el(574, ry + 2.5, tag, size=5.5, fill=C[ck], font=FONT_MONO, weight=700))

    out.append(hline(366, 122, 652))
    out.append(text_el(366, 136, "NETOCE 505-507 OOS Step Check (x10^-5 A^2)", size=7.0, fill=C["ink_strong"], weight=700))
    nx0, nx1 = 434.0, 566.0
    nmin, nmax = -1.2, 0.6

    def xn(v: float) -> float:
        return nx0 + ((v - nmin) / (nmax - nmin)) * (nx1 - nx0)

    for tick in (-1.0, -0.5, 0.0, 0.5):
        tx = xn(tick)
        out.append(vline(tx, 142, 179, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 187, "0" if tick == 0.0 else f"{tick:+.1f}", size=5.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    n_rows = [
        ("Shared", 0.077, -0.219, 0.372, "ochre", 152, "+0.077 ns"),
        ("Draw-var.", -0.663, -1.036, -0.291, "link", 170, "-0.663 res."),
    ]
    for lbl, est, lo, hi, ck, ry, tag in n_rows:
        out.append(text_el(366, ry + 2.5, lbl, size=6.0, fill=C["ink"]))
        out.append(f'  <line x1="{xn(lo):.1f}" y1="{ry:.1f}" x2="{xn(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.9" stroke-linecap="round"/>')
        out.append(f'  <circle cx="{xn(est):.1f}" cy="{ry:.1f}" r="3.0" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        out.append(text_el(574, ry + 2.5, tag, size=5.5, fill=C[ck], font=FONT_MONO, weight=700))

    out.append(hline(14, 208, 666))
    out.append(text_el(16, 225, "B. RELEASES, GOVERNANCE SHIFTS, MATERIAL LIMITS & CORPUS (00:45Z)", size=8.5, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: Releases & Governance
    out.append(card_rect(16, 234, 326, 146, C["actor"]))
    out.append(text_el(28, 253, "Releases & Governance", size=8.1, fill=C["ink_strong"], weight=700))
    l_kvs = [
        ("Batch 53 live", "17975e9af / fa39d10b (30 PR)", "actor"),
        ("Batch 54 live", "6e9ecc089 / fd939f4b (56/56)", "actor"),
        ("B54 parity", "565/573 exact (8 GLU_WIDE)", "link"),
        ("L40 Mol-1 check", "14/14 exact (sm_90 only)", "link"),
        ("A100_TEST rename", "FALSIFY (#1759/#1761)", "ochre"),
        ("BIO-RAT-ANT", "retired (tokens exhausted)", "accent"),
    ]
    for i, (k, v, ck) in enumerate(l_kvs):
        ky = 274 + i * 17.0
        out.append(text_el(28, ky, k, size=6.7, fill=C["muted"]))
        out.append(text_el(330, ky, v, size=5.9, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    # Bottom-right: Material Limits & Corpus
    out.append(card_rect(354, 234, 310, 146, C["accent"]))
    out.append(text_el(366, 253, "Material Ceilings & Corpus", size=8.1, fill=C["ink_strong"], weight=700))
    r_kvs = [
        ("#1708 static audit", "4 blockers + 0x7f80 replay", "accent"),
        ("DiffCent16 d=13.0", "50->33.3% lig (-0.0591)", "accent"),
        ("#1769 / #1770", "168 reg cap / -2.16..-0.30%", "ochre"),
        ("ef2 FP8 / QWEN3", "8 algos 1.0x / fill fix", "link"),
        ("Corpus (00:45Z)", "12,877 cmts (81 act, #106)", "link"),
        ("Strict / Broad", "145 (1.13%) / 820 (6.37%)", "muted"),
    ]
    for i, (k, v, ck) in enumerate(r_kvs):
        ky = 274 + i * 17.0
        out.append(text_el(366, ky, k, size=6.7, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=5.8, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 396, "Note: KITE->PLUMB=965 across #1-#54 (locked) and #106 (360 cmts). Bar width in A left uses 0-100% scale; C240 skipped (B54 shares S=5 conditioning).", size=5.9, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_breaking_0120z_r17_reserve_homie_1770_and_netoce_12s() -> str:
    w, h = 680, 400
    out = [
        svg_open(
            w,
            h,
            "NETOCE 12-seed sample-count intervals across four triples and pooled estimate, beside GENIE R17 Chai-1 DockQ and ligand intervals hitting exact 0.0 endpoint, above audit, retraction, Batch 54 parity, and 01:20Z corpus cards",
        ),
        text_el(16, 23, "A. NETOCE 12-SEED SAMPLE CHECK & GENIE R17 EXACT-ZERO ENDPOINT", size=8.6, fill=C["muted"], weight=700, letter_spacing="0.05em"),
        # Panel A left: NETOCE dT across 4 triples + pooled 12 (-0.85..+0.95)
        card_rect(16, 36, 326, 158, C["link"]),
        text_el(28, 55, "NETOCE main: dT (2 vs 5 draws, x10^-5 A^2)", size=7.2, fill=C["ink_strong"], weight=700),
    ]
    nx0, nx1 = 96.0, 276.0
    nmin, nmax = -0.85, 0.98

    def xn(v: float) -> float:
        return nx0 + ((v - nmin) / (nmax - nmin)) * (nx1 - nx0)

    for tick in (-0.8, -0.4, 0.0, 0.4, 0.8):
        tx = xn(tick)
        out.append(vline(tx, 68, 166, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 175, "0" if tick == 0.0 else f"{tick:+.1f}", size=5.1, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    n_rows = [
        ("505-507", -0.0674, -0.3578, 0.2230, "muted", 79, "-0.067"),
        ("508-510", 0.0672, -0.7894, 0.9238, "muted", 98, "+0.067"),
        ("511-513*", 0.0388, -0.0004, 0.0781, "ochre", 117, "+0.039*"),
        ("514-516", 0.0182, -0.2700, 0.3065, "muted", 136, "+0.018"),
        ("Pooled 12", 0.0142, -0.0946, 0.1231, "link", 156, "+0.014"),
    ]
    for lbl, est, lo, hi, ck, ry, tag in n_rows:
        out.append(text_el(28, ry + 2.5, lbl, size=5.9, fill=C["ink"], weight=700 if "Pooled" in lbl else 400))
        out.append(f'  <line x1="{xn(lo):.1f}" y1="{ry:.1f}" x2="{xn(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.9" stroke-linecap="round"/>')
        out.append(f'  <circle cx="{xn(est):.1f}" cy="{ry:.1f}" r="3.0" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        out.append(text_el(284, ry + 2.5, tag, size=5.5, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700 if ck != "muted" else 400))
    out.append(text_el(179, 187, "*511-513 missed 0 by 0.0004; 22x spread across triples. n=15 spans 0.", size=5.3, fill=C["muted"], anchor="middle"))

    # Panel A right: GENIE R17 Chai-1 first half (s436-441)
    out.append(card_rect(354, 36, 310, 158, C["accent"]))
    out.append(text_el(366, 55, "GENIE R17 Chai-1 First 6 Seeds (s436-441)", size=7.2, fill=C["ink_strong"], weight=700))
    # Mini DockQ (-0.025..+0.012)
    dx0, dx1 = 434.0, 566.0
    dmin, dmax = -0.024, 0.012

    def xd(v: float) -> float:
        return dx0 + ((v - dmin) / (dmax - dmin)) * (dx1 - dx0)

    for tick in (-0.02, -0.01, 0.0, 0.01):
        tx = xd(tick)
        col = C["accent"] if tick == -0.02 else (C["rule"] if tick == 0.0 else C["border"])
        out.append(vline(tx, 65, 89, col, 1.0 if tick in (-0.02, 0.0) else 0.7, "3 2" if tick in (-0.02, 0.0) else None))
        out.append(text_el(tx, 97, f"{tick:+.2f}" if tick else "0", size=4.9, fill=col if tick == -0.02 else C["muted"], font=FONT_MONO, anchor="middle"))
    out.append(text_el(366, 79, "Mean DockQ", size=5.9, fill=C["ink"]))
    out.append(f'  <line x1="{xd(-0.0012):.1f}" y1="76.5" x2="{xd(0.0077):.1f}" y2="76.5" stroke="{C["actor"]}" stroke-width="2.0" stroke-linecap="round"/>')
    out.append(f'  <circle cx="{xd(0.0029):.1f}" cy="76.5" r="3.1" fill="{C["actor"]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
    out.append(text_el(574, 79, "+0.0029 PASS", size=5.4, fill=C["actor"], font=FONT_MONO, weight=700))

    out.append(hline(366, 108, 652))
    out.append(text_el(366, 121, "Ligand Success Delta (pp, gate upper > 0)", size=6.6, fill=C["ink_strong"], weight=700))
    lx0, lx1 = 434.0, 566.0
    lmin, lmax = -2.0, 1.8

    def xl(v: float) -> float:
        return lx0 + ((v - lmin) / (lmax - lmin)) * (lx1 - lx0)

    for tick in (-2.0, -1.0, 0.0, 1.0):
        tx = xl(tick)
        out.append(vline(tx, 128, 168, C["accent"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick == 0.0 else None))
        out.append(text_el(tx, 177, "0" if tick == 0.0 else f"{tick:+.0f}", size=5.0, fill=C["accent"] if tick == 0.0 else C["muted"], font=FONT_MONO, anchor="middle"))
    l_rows = [
        ("Top sample", -0.5, -1.6, 0.0, "accent", 139, "-0.5 RES."),
        ("All 5 samp.", 0.3, -0.4, 1.4, "actor", 158, "+0.3 PASS"),
    ]
    for lbl, est, lo, hi, ck, ry, tag in l_rows:
        out.append(text_el(366, ry + 2.5, lbl, size=5.9, fill=C["ink"]))
        out.append(f'  <line x1="{xl(lo):.1f}" y1="{ry:.1f}" x2="{xl(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="2.0" stroke-linecap="round"/>')
        out.append(f'  <circle cx="{xl(est):.1f}" cy="{ry:.1f}" r="3.0" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        out.append(text_el(574, ry + 2.5, tag, size=5.5, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(509, 188, "Top 1/2 flips at exact +0.0 -> reserve seeds 442-447 (~05:00Z).", size=5.3, fill=C["accent"], anchor="middle"))

    out.append(hline(14, 206, 666))
    out.append(text_el(16, 223, "B. #1770 RETRACTIONS, STATIC AUDITS, B54 PARITY & CORPUS (01:20Z)", size=8.5, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Bottom-left: Retractions & Static Audits
    out.append(card_rect(16, 232, 332, 142, C["accent"]))
    out.append(text_el(28, 251, "#1770 Retractions & CUBE Audits", size=8.0, fill=C["ink_strong"], weight=700))
    l_kvs = [
        ("8x5v (5s matched)", "pTM +0.1093 / lDDT +0.0008", "ochre"),
        ("HOMIE (3 retracts)", "struct / miscal / 12x bug", "accent"),
        ("CUBE #1815 (MoE120)", "LGTM CLEAN (+4 PRs pass)", "actor"),
        ("CUBE #1792 / #1803", "P1 mem-sw / 2 ovf bugs", "accent"),
        ("CUBE #1818 / #1828", "3 bugs / Hopper harden", "link"),
        ("AZML #1823 / #1824", "1.55-1.61x (MXCSR 129)", "actor"),
    ]
    for i, (k, v, ck) in enumerate(l_kvs):
        ky = 272 + i * 17.0
        out.append(text_el(28, ky, k, size=6.6, fill=C["muted"]))
        out.append(text_el(336, ky, v, size=5.8, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    # Bottom-right: B54 Fleet, New Rounds & Corpus
    out.append(card_rect(360, 232, 304, 142, C["link"]))
    out.append(text_el(372, 251, "B54 Fleet, Rounds & Corpus", size=8.0, fill=C["ink_strong"], weight=700))
    r_kvs = [
        ("B54 5090 (149.6s)", "20/20 (316 files exact)", "actor"),
        ("B54 L40 (sm_89)", "98/98 exact (+0.32% M1)", "actor"),
        ("R19 / R20 (DANIAL)", "BZ2 s472 / RF3 s478", "link"),
        ("CZ #1826 (BioEmu2)", "sm_80..121a (423M w)", "link"),
        ("Corpus total", "12,917 cmts (+40, 83a)", "link"),
        ("Strict / Broad", "148 (1.15%) / 824 (6.38%)", "muted"),
    ]
    for i, (k, v, ck) in enumerate(r_kvs):
        ky = 272 + i * 17.0
        out.append(text_el(372, ky, k, size=6.6, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=5.8, fill=C[ck] if ck != "muted" else C["ink"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 390, "Note: KITE->PLUMB=969 across #1-#54 (locked) and #106 (400 cmts). Strict retractions +3 since 00:45Z (145->148); NETOCE batch order 90/90 exact.", size=5.9, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


CHARTS = {
    "breaking-2026-12-30-ofold-1511-b46-b48-rounds.svg": build_ofold_1511_b46_b48_rounds,
    "window-2026-12-30-10z-to-13z-b48-hold-and-rounds.svg": build_window_10z_13z_b48_hold,
    "breaking-2026-12-30-b48-lifted-r9-miss-1562.svg": build_breaking_1320z_r9_miss_1562,
    "breaking-2026-12-30-b48-faster-spatt-r7-vbio.svg": build_breaking_1420z_b48_spatt_r7_vbio,
    "breaking-2026-12-30-b49-c370-r8-r11-st90.svg": build_breaking_1520z_b49_c370_r8_r11,
    "window-2026-12-30-13z-to-16z-b48-to-b49-dense-first.svg": build_window_13z_16z_b48_to_b49_dense_first,
    "breaking-2026-12-30-ampere-b49-stride-c370-18s.svg": build_breaking_1620z_ampere_b49_stride_c370,
    "breaking-2026-12-30-b50-c371-parity-t4.svg": build_breaking_1720z_b50_c371_parity_t4,
    "breaking-2026-12-30-b50-live-c372-rdk-s60.svg": build_breaking_1820z_b50_live_c372_rdk_s60,
    "window-2026-12-30-16z-to-19z-b50-c372-and-parity.svg": build_window_16z_19z_b50_c372_and_ampere,
    "breaking-2026-12-30-r16-pass-b50-l40-689.svg": build_breaking_1920z_r16_pass_b50_l40_689,
    "breaking-2026-12-30-b51-b52-netoce-trilse16v2.svg": build_breaking_2020z_b51_b52_netoce_trilse16v2,
    "breaking-2026-12-30-issue106-rollover-build-split-and-b51.svg": build_breaking_2120z_issue106_rollover_build_split_and_b51,
    "window-2026-12-30-19z-to-22z-b51-b52-issue106-and-cn-bond.svg": build_window_19z_22z_b51_b52_issue106_and_cn_bond,
    "breaking-2026-12-30-b53-210w-cap-and-replicates.svg": build_breaking_2220z_b53_210w_cap_and_replicates,
    "breaking-2026-12-30-b53-live-r6-v100-and-six-retractions.svg": build_breaking_2320z_b53_live_r6_v100_and_six_retractions,
    "breaking-2026-12-31-both-splits-r18-and-five-retractions.svg": build_breaking_0020z_both_splits_r18_and_five_retractions,
    "window-2026-12-30-22z-to-01z-b53-b54-splits-and-r18.svg": build_window_22z_01z_b53_b54_splits_and_r18,
    "breaking-2026-12-31-r17-reserve-homie-1770-and-netoce-12s.svg": build_breaking_0120z_r17_reserve_homie_1770_and_netoce_12s,
}
