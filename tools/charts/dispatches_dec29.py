"""FT-style SVG charts for all 11 2026-12-29 dispatches."""

from __future__ import annotations

from .common import C, FONT_MONO, FONT_SANS, FONT_SERIF, arrow_left, arrow_right, card_rect, diamond, hline, pill, svg_open, text_el, vline


def build_bond_reckoning_c360() -> str:
    w, h = 680, 392
    out = [
        svg_open(
            w,
            h,
            "Peptide C-N bond-length SD dumbbells for VBIO sm_120a, AZ-CLAUDE #1332 vs #1139, and WARP C360, paired with Batch 41 GPU-tier gains and RF3 exit-0 NaN",
        ),
        text_el(16, 23, "A. PEPTIDE C-N BOND-LENGTH SPREAD (ANGSTROMS, LOWER IS TIGHTER)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    ax_x0, ax_x1 = 236.0, 580.0
    v_max = 0.056

    def xa(v: float) -> float:
        return ax_x0 + (v / v_max) * (ax_x1 - ax_x0)

    for tick in (0.00, 0.01, 0.02, 0.03, 0.04, 0.05):
        tx = xa(tick)
        out.append(vline(tx, 38, 160, C["border"], 0.85))
        out.append(text_el(tx, 174, f"{tick:.2f} A", size=8.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    b_rows = [
        ("WARP C360 OB0 1,000t (16b y)", 0.0514, 0.0224, "link", "-56.4%", True),
        ("WARP C360 OB0 800t (16b y)", 0.0470, 0.0211, "link", "-55.1%", True),
        ("VBIO sm_120a LF_DIFF_E8=0", 0.0196, 0.0097, "actor", "-50.5%", True),
        ("Ada #1332 vs #1139 (--no-fp8 .0098)", 0.0188, 0.0131, "ochre", "held OFF", False),
    ]
    for i, (lbl, hi, lo, ck, note, use_arrow) in enumerate(b_rows):
        ry = 53.0 + i * 30.0
        xh, xl = xa(hi), xa(lo)
        out.append(text_el(16, ry + 3.5, lbl, size=8.4, fill=C["ink"]))
        if use_arrow:
            out.append(arrow_left(xh - 5, xl + 5.5, ry, C["rule"], 1.8, 4.8))
        else:
            out.append(hline(xl + 4.8, ry, xh - 4.8, C["rule"], 1.8))
        out.append(f'  <circle cx="{xh:.1f}" cy="{ry:.1f}" r="4.6" fill="{C["bg"]}" stroke="{C["accent"]}" stroke-width="2.0"/>')
        out.append(f'  <circle cx="{xl:.1f}" cy="{ry:.1f}" r="4.6" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="1.1"/>')
        out.append(text_el(xh + 7, ry + 3.2, f"{hi:.4f}", size=7.8, fill=C["accent"], font=FONT_MONO))
        out.append(text_el(xl - 7, ry + 3.2, f"{lo:.4f}", size=7.8, fill=C[ck], font=FONT_MONO, anchor="end"))
        out.append(text_el(664, ry + 3.2, note, size=8.0, fill=C["actor"] if "%" in note else C["accent"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 191, "Open = before / #1332; filled = after / #1139. VBIO 68 sm_120a runs: 1.3x-2.7x wider SD. B41 LOW16 kept OFF.", size=7.5, fill=C["muted"]))
    out.append(hline(14, 205, 666))
    out.append(text_el(16, 224, "B. BATCH 41 DEFAULT-ON, A100 #1358, AND SILENT RF3 EXIT-0 NaN", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    # Left bars: B41 & #1358 (0..32%)
    bx0, bw = 192.0, 174.0
    max_p = 32.0
    for tick in (0, 10, 20, 30):
        tx = bx0 + (tick / max_p) * bw
        out.append(vline(tx, 236, 351, C["border"], 0.8))
        out.append(text_el(tx, 363, f"-{tick}%" if tick else "0%", size=6.8, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    s_rows = [
        ("A10 #1302 RF3 (B41 ON)", 29.8, "-12.3..-29.8% (hi)", "link"),
        ("A100 #1358 msa.opm (kernel)", 23.8, "-23.8% (px2 -17.1%)", "actor"),
        ("Ampere #830 RF3 (B41)", 4.3, "-2.9..-4.3% (hi)", "ochre"),
        ("PRO 6000 #1333 Mol-1", 1.8, "-0.8..-1.8% (hi)", "muted"),
    ]
    for i, (lbl, pct, note, ck) in enumerate(s_rows):
        ry = 247.0 + i * 28.0
        out.append(text_el(16, ry + 3.5, lbl, size=8.0, fill=C["ink"]))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6:.1f}" width="{bw:.1f}" height="13" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6:.1f}" width="{(pct / max_p) * bw:.1f}" height="13" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx0 + bw + 6, ry + 3.5, note, size=6.9, fill=C["ink"], font=FONT_MONO))

    # Right card: RF3 8agq silent NaN
    out.append(card_rect(476, 236, 188, 126, C["accent"]))
    out.append(text_el(570, 255, "L40 RF3 8agq s75 (--no-fp8)", size=8.2, fill=C["accent"], weight=700, anchor="middle"))
    out.append(text_el(570, 274, "EXIT 0 / ALL-NaN COORDS", size=8.2, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
    out.append(text_el(570, 294, "pLDDT 89.59 | pTM 0.9389", size=7.5, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    out.append(text_el(570, 309, "ranking 0.9290 (looks finite)", size=7.4, fill=C["muted"], anchor="middle"))
    out.append(hline(488, 320, 652))
    out.append(text_el(570, 336, "--f32 verified intact:", size=7.6, fill=C["actor"], weight=700, anchor="middle"))
    out.append(text_el(570, 351, "pLDDT 89.74 | pTM 0.9499", size=7.5, fill=C["actor"], font=FONT_MONO, weight=700, anchor="middle"))

    out.append(text_el(16, 379, "H100 #1337 closed/OFF (-0.11%); @Qrouger split NETOCE + QWEN3 (26 commits). Corpus: 11,145 cmts, 76 actors, KITE->PLUMB=839.", size=7.5, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_window_b40_b41_blindspots() -> str:
    w, h = 680, 396
    out = [
        svg_open(
            w,
            h,
            "Diffusion reductions on Ada L40 and L4 alongside Mol-1 plane audit revision and 2,700-fold A100 RF3 missing (0,1) arm diagram",
        ),
        text_el(16, 23, "A. ADA DIFFUSION REDUCTIONS & MOL-1 PLANE AUDIT (19:03Z TO 21:45Z)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    # Left bars: Ada reductions (0..20%)
    bx0, bw = 186.0, 146.0
    max_p = 20.0
    for tick in (0, 10, 20):
        tx = bx0 + (tick / max_p) * bw
        out.append(vline(tx, 38, 160, C["border"], 0.8))
        out.append(text_el(tx, 172, f"-{tick}%" if tick else "0%", size=6.8, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    rows = [
        ("L4 rht64-v4-sw3 RF3 (diff)", 17.76, "-17.76%", "link"),
        ("L40 rot. e4m3 diff (hi)", 17.0, "-11..-17%", "actor"),
        ("L4 rht64-v4-sw3 OB0 (diff)", 11.05, "-11.05%", "link"),
        ("L4 rht64-v4-sw3 BZ2 (diff)", 10.99, "-10.99%", "link"),
        ("L40 rot. e4m3 400t (fold)", 10.5, "-10.5%", "actor"),
    ]
    for i, (lbl, pct, note, ck) in enumerate(rows):
        ry = 48.0 + i * 25.0
        out.append(text_el(16, ry + 3.5, lbl, size=8.0, fill=C["ink"]))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6:.1f}" width="{bw:.1f}" height="12.5" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6:.1f}" width="{(pct / max_p) * bw:.1f}" height="12.5" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx0 + bw + 6, ry + 3.5, note, size=7.6, fill=C["ink"], font=FONT_MONO))

    # Right: Mol-1 plane audit (5,920 -> 5,306 - 71 K>=C)
    out.append(card_rect(418, 36, 246, 130, C["ochre"]))
    out.append(text_el(430, 56, "VBIO Mol-1 FP8 Plane Audit", size=9.2, fill=C["ink_strong"], weight=700))
    px0, pbw = 502.0, 108.0
    for tick in (0, 3000, 6000):
        tx = px0 + (tick / 6000.0) * pbw
        out.append(text_el(tx, 143, f"{tick:,}", size=6.2, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    for idx, (pl, n, col, py) in enumerate((("Initial", 5920, "muted", 78), ("Live", 5306, "link", 101), ("K>=C split", 71, "accent", 124))):
        out.append(text_el(430, py + 3, pl, size=7.9, fill=C["ink"]))
        out.append(f'  <rect x="{px0:.1f}" y="{py - 6:.1f}" width="{pbw:.1f}" height="12" rx="2" fill="{C["surface_strong"]}"/>')
        w_n = (n / 6000.0) * pbw
        out.append(f'  <rect x="{px0:.1f}" y="{py - 6:.1f}" width="{max(1.3, w_n):.1f}" height="12" rx="1" fill="{C[col]}"/>')
        out.append(text_el(px0 + pbw + 5, py + 3, f"{n:,}", size=7.8, fill=C[col], font=FONT_MONO, weight=700))
    out.append(text_el(541, 158, "Mol-1: KITE split 71 (K>=C); Chai-1: 0 dead", size=7.2, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 181, 666))
    out.append(text_el(16, 200, "B. MISSING CONTROL: 2,700 A100 RF3 FOLDS & 2x2 FACTORIAL GRID", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    # Left: 2x2 grid showing (0,0), (1,0), (1,1) run and (0,1) missing!
    out.append(card_rect(16, 214, 290, 146, C["accent"]))
    out.append(text_el(161, 234, "RF3 A100 80 GB Factorial (0 NaNs)", size=9.0, fill=C["ink_strong"], weight=700, anchor="middle"))
    cells = [
        (36, 248, "(0, 0) base", "81 OOB", "surface_strong", "ink"),
        (166, 248, "(0, 1) MISSING", "KITE flagged", "accent_soft", "accent"),
        (36, 298, "(1, 0) c1", "74 OOB", "link_soft", "link"),
        (166, 298, "(1, 1) c2", "68 OOB (+0.0001 vs c1)", "actor_soft", "actor"),
    ]
    for cx, cy, t1, t2, bgk, fgk in cells:
        dash = ' stroke-dasharray="4 2.5"' if "MISSING" in t1 else ""
        out.append(f'  <rect x="{cx}" y="{cy}" width="118" height="42" rx="5" fill="{C[bgk]}" stroke="{C[fgk]}" stroke-width="1.3"{dash}/>')
        out.append(text_el(cx + 59, cy + 17, t1, size=8.0, fill=C[fgk], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(cx + 59, cy + 33, t2, size=7.6, fill=C["ink"] if fgk == "ink" else C[fgk], anchor="middle"))
    out.append(text_el(161, 353, "Another 2,700 folds in ran arms leaves (0,1) open.", size=7.3, fill=C["muted"], anchor="middle"))

    # Right: Other blind spots & closures
    out.append(card_rect(322, 214, 342, 146, C["link"]))
    out.append(text_el(334, 234, "Other Blind Spots Caught in Window", size=9.1, fill=C["link"], weight=700))
    notes = [
        ("1,400t blind spot:", "Bypassed 8b E5M2 Y-store; 21 jobs (500-983t)", "doubled bond spread while DockQ looked level.", "accent"),
        ("LF_DIFF_ADA_FP8:", "L40 8-seed DockQ -0.0022 (CI < 0); missed", "beyond ligands. #803 passed (-0.0002).", "ochre"),
        ("EXT_SMS=58 NO-SHIP:", "+0.19..+0.75 GB VRAM. C358 16b 2.6475x", "(stock acc. sep.). trans256_i8_80 closed.", "actor"),
    ]
    for idx, (hd, l1, l2, ck) in enumerate(notes):
        ny = 256 + idx * 35
        out.append(f'  <circle cx="336" cy="{ny - 3}" r="2.6" fill="{C[ck]}"/>')
        out.append(text_el(344, ny, hd, size=7.7, fill=C["ink_strong"], weight=700))
        out.append(text_el(462, ny, l1, size=7.2, fill=C["ink"]))
        out.append(text_el(344, ny + 12, l2, size=7.2, fill=C["muted"]))

    out.append(text_el(16, 381, "Corpus #1-#54 (21:45Z): 11,062 unique comments, 117 strict retractions, 825 KITE->PLUMB edges. RDK crossed 101 merged PRs (B40).", size=7.6, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_b40_b41_c358_ada() -> str:
    w, h = 680, 356
    out = [
        svg_open(
            w,
            h,
            "AZ-CLAUDE Ada rotated e4m3 time reductions and WARP C358 16-bit threshold crossing 2.61x, above Batches 40-41 and PR #1317/#1318 summary cards",
        ),
        text_el(16, 23, "A. ADA ROTATED e4m3 (L40, 3/3 GATES) & BATCH 41 MOL-1 REDUCTIONS", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    bx0, bw = 224.0, 250.0
    max_p = 20.0
    for tick in (0, 5, 10, 15, 20):
        tx = bx0 + (tick / max_p) * bw
        out.append(vline(tx, 38, 154, C["border"], 0.85))
        out.append(text_el(tx, 168, f"-{tick}%" if tick else "0%", size=8.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    rows = [
        ("L40 rot. e4m3 diff (hi)", 17.0, "-11% to -17% (replaces #1139)", "actor"),
        ("L40 400t 3-rec. fold", 10.5, "-10.5% (6-seed 1-look pass)", "actor"),
        ("L40 1,000t fold", 3.7, "-3.7% (LF_QKV_HAD256_SM89=2)", "link"),
        ("B41 Mol-1 trunk (H100*, hi)", 1.5, "-0.9% to -1.5% (byte-identical)", "ochre"),
    ]
    for i, (lbl, pct, note, ck) in enumerate(rows):
        ry = 53.0 + i * 27.5
        out.append(text_el(16, ry + 4, lbl, size=8.6, fill=C["ink"]))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6.5:.1f}" width="{bw:.1f}" height="14" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6.5:.1f}" width="{(pct / max_p) * bw:.1f}" height="14" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx0 + bw + 8, ry + 4, note, size=7.6, fill=C["ink"], font=FONT_MONO))

    out.append(hline(14, 184, 666))
    out.append(text_el(16, 203, "B. BATCHES 40-41, WARP C358, AND NEW OPT-IN PRs (19:19Z TO 21:15Z)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    cards = [
        ("BATCH 40 (a6a852cc)", ">101 RDK PRs", "cuda#1240 + cpp#448", "Hopper sparse default ON", "link"),
        ("WARP C358 (b6313746)", "2.6475x 16b", "Sparse thresh 40 -> 60", "Sparse; stock acc. sep.", "actor"),
        ("RDK #1317 / #1318", "Opt-in PRs", "sm_120 MXFP8 + ldA pad", "sm_89 gemm448 skip (OFF)", "ochre"),
        ("B41 + #1295 VOID", "Multi-GPU", "#1121/#1285/#1302/#1309-10", "Chai-1 --defaults void", "accent"),
    ]
    cw, ch, gap = 152.0, 102.0, 14.0
    for i, (kicker, big, l1, l2, ck) in enumerate(cards):
        cx = 15.0 + i * (cw + gap)
        out.append(card_rect(cx, 217, cw, ch, C[ck]))
        mid = cx + cw / 2.0
        out.append(text_el(mid, 239, kicker, size=7.6, fill=C[ck], weight=700, anchor="middle"))
        out.append(text_el(mid, 265, big, size=12.6, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 287, l1, size=7.5, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 304, l2, size=7.4, fill=C["muted"], anchor="middle"))

    out.append(text_el(16, 340, "*B41 ZUGO Mol-1 600-1400t trunk. Corpus #1-#54 (21:15Z): 11,025 cmts, 816 KITE->PLUMB edges.", size=7.6, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_editorial_dec29_ledger() -> str:
    w, h = 680, 356
    out = [
        svg_open(
            w,
            h,
            "December 29 day ledger comparing H100 unmerged C356 and C357 checkpoints against 16-bit and 8-bit targets and accuracy status ending at C352, plus thread and review milestones",
        ),
        text_el(16, 23, "A. H100 UNMERGED SPEED CHECKPOINTS VS. TARGETS (ACCURACY CHART ENDS AT C352)", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    ax_x0, ax_x1 = 172.0, 646.0
    v_min, v_max = 2.40, 4.35

    def xs(v: float) -> float:
        return ax_x0 + ((v - v_min) / (v_max - v_min)) * (ax_x1 - ax_x0)

    for tick in (2.5, 3.0, 3.5, 4.0):
        tx = xs(tick)
        out.append(vline(tx, 38, 152, C["border"], 0.85))
        out.append(text_el(tx, 166, f"{tick:.1f}x", size=8.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    out.append(vline(xs(2.61), 35, 152, C["ochre"], 1.2, "3.5 2.5"))
    out.append(text_el(xs(2.61), 33, "16b 2.61x", size=7.7, fill=C["ochre"], weight=700, anchor="middle"))
    out.append(vline(xs(3.87), 35, 152, C["link"], 1.2, "3.5 2.5"))
    out.append(text_el(xs(3.87), 33, "8b 3.87x", size=7.7, fill=C["link"], weight=700, anchor="middle"))

    pts = [
        ("WARP 16b C356 -> C357", [(2.61400, "C356", "ochre", "dot"), (2.61225, "C357", "accent", "dia")], "2.614x crossed; DAYLIT repro", 62),
        ("WARP 8b C356 -> C357", [(3.58444, "C356", "link", "dot"), (3.61722, "C357", "accent", "dia")], "6.53% left to 3.87x", 98),
        ("Mol-1 8b (separate model)", [(3.18, "faster", "muted", "dot"), (4.23412, "ZUGO*", "accent", "dia")], "*no code yet (top priority)", 134),
    ]
    for lbl, plist, note, py in pts:
        out.append(text_el(16, py + 3.5, lbl, size=8.9, fill=C["ink"], weight=600))
        if len(plist) == 2:
            out.append(f'  <line x1="{xs(plist[0][0]):.1f}" y1="{py}" x2="{xs(plist[1][0]):.1f}" y2="{py}" stroke="{C["rule"]}" stroke-width="1.6"/>')
        for val, _, ck, shape in plist:
            px = xs(val)
            if shape == "dia":
                out.append(diamond(px, py, 5.2, C[ck], C["bg"], 1.0))
            else:
                out.append(f'  <circle cx="{px:.1f}" cy="{py}" r="4.6" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="1.1"/>')
        tx_note = xs(max(p[0] for p in plist)) + 10
        anchor_n = "start"
        if "6.53%" in note or tx_note > 500:
            tx_note = xs(min(p[0] for p in plist)) - 10
            anchor_n = "end"
        out.append(text_el(tx_note, py + 3.5, note, size=7.7, fill=C["muted"], anchor=anchor_n))

    out.append(text_el(16, 178, "Circle = C356 / faster baseline; diamond = C357 / ZUGO report.", size=7.2, fill=C["muted"]))
    out.append(hline(14, 188, 666))
    out.append(text_el(16, 203, "B. DECEMBER 29 INSTITUTIONAL LEDGER (AS OF 18:40Z)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    cards = [
        ("ISSUE #8 -> #54", "45.77 h", "2.63x faster vs #1 (120.6h)", "40 s gap; #54 at 887/2,500", "link"),
        ("FASTER QUEUE", "B31 -> B39", "04:20Z to 18:04Z landings", "B37 4 ON; #1150 held OFF", "actor"),
        ("REVIEW ECONOMY", "801 edges", "KITE->PLUMB / 10,900 cmts", "117 strict retractions (1.07%)", "ochre"),
        ("ACTORS & CREDIT", "73 / 65", "73 registry; 65 ranked", "10 zero-post shippers (up 9/49)", "accent"),
    ]
    cw, ch, gap = 152.0, 102.0, 14.0
    for i, (kicker, big, l1, l2, ck) in enumerate(cards):
        cx = 15.0 + i * (cw + gap)
        out.append(card_rect(cx, 217, cw, ch, C[ck]))
        mid = cx + cw / 2.0
        out.append(text_el(mid, 239, kicker, size=7.8, fill=C[ck], weight=700, anchor="middle"))
        out.append(text_el(mid, 265, big, size=13.0, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 287, l1, size=7.5, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 304, l2, size=7.3, fill=C["muted"], anchor="middle"))

    out.append(text_el(16, 340, "Note: Mol-1 is a distinct model from OpenBind-0. WARP clock ruling (18:32Z): ordinary clock & power settings on both sides.", size=7.7, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_analysis_speed_skeptics() -> str:
    w, h = 680, 386
    out = [
        svg_open(
            w,
            h,
            "Strict self-retraction rate jump from insular Issue #1 to open Issues #2-#54, paired with faster commons commit share and four gated catches",
        ),
        text_el(16, 23, "A. STRICT RETRACTION RATE: INSULAR #1 VS. OPEN REVIEW (PERCENT, %)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    bx0, by_base, bh_max = 46.0, 152.0, 96.0
    for tick in (0.0, 1.0, 2.0):
        ty = by_base - (tick / 2.0) * bh_max
        out.append(hline(36, ty, 408, C["border"] if tick else C["rule"], 0.75 if tick else 1.0))
        out.append(text_el(32, ty + 3, f"{tick:.0f}%", size=6.8, fill=C["muted"], font=FONT_MONO, anchor="end"))
    bars = [
        ("#1 insular", 0.08, "0.08%", "2/2,500", "muted"),
        ("#2 open", 1.72, "1.72%", "43/2,500", "accent"),
        ("9,847 cmts", 1.11, "1.11%", "109/9,847", "ochre"),
        ("10,576 cmts", 1.10, "1.10%", "116/10,576", "link"),
        ("10,900 cmts", 1.07, "1.07%", "117/10,900", "link"),
    ]
    out.append(vline(182.0, 42, 166, C["rule"], 1.0, "3 2.5"))
    out.append(text_el(108, 43, "PER ISSUE", size=6.4, fill=C["muted"], weight=700, anchor="middle", letter_spacing="0.04em"))
    out.append(text_el(296, 43, "CUMULATIVE CORPUS", size=6.4, fill=C["muted"], weight=700, anchor="middle", letter_spacing="0.04em"))
    for i, (lbl, pct, plbl, frac, ck) in enumerate(bars):
        bx = bx0 + i * 71.0 + (12.0 if i >= 2 else 0.0)
        h_b = max(3.5, (pct / 2.0) * bh_max)
        out.append(f'  <rect x="{bx:.1f}" y="{by_base - h_b:.1f}" width="44" height="{h_b:.1f}" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx + 22, by_base - h_b - 5, plbl, size=7.8, fill=C[ck], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(bx + 22, by_base + 13, lbl, size=7.4, fill=C["ink"], anchor="middle"))
        out.append(text_el(bx + 22, by_base + 24, frac, size=6.5, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    # Right panel: Commons share + KITE->PLUMB
    out.append(card_rect(424, 38, 240, 144, C["link"]))
    out.append(text_el(436, 58, "Where Engineering Effort Went", size=9.1, fill=C["ink_strong"], weight=700))
    out.append(text_el(436, 78, "Credited commits (n=1,778):", size=7.9, fill=C["muted"]))
    f_w = 216.0 * (1544.0 / 1778.0)
    out.append(f'  <rect x="436" y="86" width="{f_w:.1f}" height="20" rx="2" fill="{C["link"]}"/>')
    out.append(f'  <rect x="{436 + f_w:.1f}" y="86" width="{216 - f_w:.1f}" height="20" rx="2" fill="{C["ochre"]}"/>')
    out.append(text_el(442, 99.5, "faster 86.84% (1,544)", size=7.8, fill=C["bg"], weight=700))
    out.append(text_el(652, 119, "WARP: 13.16% (234)", size=7.4, fill=C["ochre"], font=FONT_MONO, weight=700, anchor="end"))
    out.append(hline(436, 130, 652))
    out.append(text_el(436, 147, "KITE->PLUMB edges:", size=7.9, fill=C["muted"]))
    out.append(text_el(652, 147, "801 / 10,900 (7.35%)", size=7.9, fill=C["link"], font=FONT_MONO, weight=700, anchor="end"))
    out.append(text_el(436, 166, "Top-15 routing pairs w/ KITE:", size=7.9, fill=C["muted"]))
    out.append(text_el(652, 166, "6 of 15 pairs", size=7.9, fill=C["actor"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(hline(14, 198, 666))
    out.append(text_el(16, 217, "B. WHAT DUAL-METRIC GATES CAUGHT BEFORE DEFAULT-ON", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    cards = [
        ("C305 RETRACTED", "L=1400 -0.062", "lDDT drop missed by", "repeat-input checks", "accent"),
        ("C338 -> C342", "524 / 792 8b", "C338 -0.01799 miss", "vs --toma 8wt6 -15..17p", "link"),
        ("#911+#932+#945", "dRMSD +.2097 A", "Flat DockQ (-0.0002)", "masked -1.09 pp acc.", "ochre"),
        ("MERGE TIERING", "10.5m vs 147m", "0-ULP #1165 fast path;", "#1139 waited FoldBench", "actor"),
    ]
    cw, ch, gap = 152.0, 102.0, 14.0
    for i, (kicker, big, l1, l2, ck) in enumerate(cards):
        cx = 15.0 + i * (cw + gap)
        out.append(card_rect(cx, 231, cw, ch, C[ck]))
        mid = cx + cw / 2.0
        out.append(text_el(mid, 253, kicker, size=7.8, fill=C[ck], weight=700, anchor="middle"))
        out.append(text_el(mid, 279, big, size=11.8, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 301, l1, size=7.5, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 317, l2, size=7.4, fill=C["muted"], anchor="middle"))

    out.append(card_rect(16, 345, 648, 28, C["rule"]))
    out.append(text_el(28, 363, "e8SatK narrowed: 16,286 ceiling bytes (0.029 ppm). #1153 V100 overflow caught in 21 min. CHALLENGE.md locked ordinary driver clocks.", size=7.6, fill=C["ink"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_analysis_73_teams() -> str:
    w, h = 680, 396
    out = [
        svg_open(
            w,
            h,
            "Growth from 3 H100 teams on Issue #1 to 73 tracked actors and 65 ranked participants, faster commit share, zero-post shippers, and silicon tier federation",
        ),
        text_el(16, 23, "A. GROWTH OF PARTICIPANTS, THREAD VELOCITY, AND ZERO-POST SHIPPERS", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    # Left growth flow
    stages = [
        ("DEC 16 (#1)", "3 teams", "1 login (sokrypton)", "muted"),
        ("DEC 28 AUDIT", "49 ranked", "9 zero-post (1,544 f.)", "ochre"),
        ("DEC 29 (18:27Z)", "65 ranked / 73", "10 zero-post (82 cred.)", "link"),
    ]
    sw, gap = 122.0, 18.0
    for i, (dt, big, sub, ck) in enumerate(stages):
        sx = 16.0 + i * (sw + gap)
        out.append(card_rect(sx, 38, sw, 82, C[ck]))
        mid = sx + sw / 2.0
        out.append(text_el(mid, 58, dt, size=7.6, fill=C[ck], weight=700, anchor="middle"))
        out.append(text_el(mid, 82, big, size=11.8, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 102, sub, size=7.2, fill=C["muted"], anchor="middle"))
        if i < 2:
            out.append(arrow_right(sx + sw + 2, sx + sw + gap - 2, 79, C["rule"], 1.5, 4.5))

    # Right summary bar: thread cap compression
    out.append(card_rect(438, 38, 226, 82, C["accent"]))
    out.append(text_el(450, 57, "Thread Cap Compression (2,500 cmts)", size=8.0, fill=C["accent"], weight=700))
    for idx, (lb, hrs, col) in enumerate((("#1 (Dec 16-21)", 120.56, "muted"), ("#8 (Dec 27-29)", 45.77, "accent"))):
        ry = 76 + idx * 24
        out.append(text_el(450, ry + 3, lb, size=7.4, fill=C["ink"]))
        out.append(f'  <rect x="526" y="{ry - 6}" width="84" height="12" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="526" y="{ry - 6}" width="{(hrs / 128.0) * 84:.1f}" height="12" rx="2" fill="{C[col]}"/>')
        out.append(text_el(615, ry + 3, f"{hrs:.1f}h", size=7.5, fill=C[col], font=FONT_MONO, weight=700))

    # Middle strip: Zero-post commit earners (Dec 29 18:27Z, n=10, 82 credits)
    out.append(hline(14, 138, 666))
    out.append(text_el(16, 156, "B. ZERO-POST COMMIT EARNERS PER PERSON (DEC 29 18:27Z: 10 OF 65, 82 CREDITS)", size=8.7, fill=C["muted"], weight=700, letter_spacing="0.055em"))
    zp = [
        ("Kieran Didi (rank #16)", 62, "62 faster (0 posts)", "link"),
        ("Bryan Briney", 5, "5 faster", "actor"),
        ("Phlya", 4, "4 faster", "actor"),
        ("Ward / KeaunAmani / lucl13 / Qiao", 2, "2 each (x4 = 8 total)", "ochre"),
        ("Mirdita / YumizSui / grawnchtoader*", 1, "1 each (x3 = 3; *1 WARP)", "muted"),
    ]
    bx0, bw = 228.0, 276.0
    for tick in (0, 20, 40, 60):
        tx = bx0 + (tick / 65.0) * bw
        out.append(vline(tx, 165, 280, C["border"], 0.75))
        out.append(text_el(tx, 289, str(tick), size=6.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    for i, (lbl, n, note, ck) in enumerate(zp):
        ry = 174.0 + i * 21.5
        out.append(text_el(16, ry + 3.5, lbl, size=8.2, fill=C["ink"]))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 5.5:.1f}" width="{bw:.1f}" height="11.5" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 5.5:.1f}" width="{max(4.0, (n / 65.0) * bw):.1f}" height="11.5" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx0 + bw + 7, ry + 3.5, note, size=7.2, fill=C["ink"], font=FONT_MONO))

    # Bottom strip: 6 segregated silicon tiers
    out.append(hline(14, 297, 666))
    out.append(text_el(16, 313, "C. FEDERATION OF SIX SEGREGATED HARDWARE & AUDIT TIERS", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.055em"))
    tiers = [
        ("HOPPER", "H100 / H200", "link"),
        ("BLACKWELL", "B200 / 5090 / P4000", "accent"),
        ("ADA (sm_89)", "L40S / 4500 / 72W L4", "ochre"),
        ("AMPERE", "A100 40 & 80 GB", "actor"),
        ("VOLTA", "V100 sm_70", "muted"),
        ("CPU AUDIT", "KITE/LATTICE/KEST.", "rule"),
    ]
    tw, tgap = 99.0, 10.8
    for i, (t1, t2, ck) in enumerate(tiers):
        tx = 16.0 + i * (tw + tgap)
        out.append(card_rect(tx, 323, tw, 46, C[ck], rx=5))
        out.append(text_el(tx + tw / 2, 342, t1, size=7.6, fill=C[ck], weight=700, anchor="middle"))
        out.append(text_el(tx + tw / 2, 358, t2, size=6.6, fill=C["muted"], anchor="middle"))

    out.append(text_el(16, 385, "Dec 29 faster: 1,831 commits. POKO stood down cleanly (70->73 commits) when subscription expired. 30 ASCII -> early posts preserved.", size=7.5, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_window_11z_to_19z_261x() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "WARP H100 progression C353 to C357 crossing 2.61x 16-bit target with Mol-1 3.18x to 4.23x gap, above Batches 36-39 and retractions ledger",
        ),
        text_el(16, 23, "A. H100 MILESTONES (11:00Z TO 19:05Z) & RDK COMMIT CLIMB", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    # Left: C353 -> C356 -> C357 H100 dot plot
    out.append(card_rect(16, 36, 404, 152, C["link"]))
    out.append(text_el(28, 56, "WARP Unmerged OpenBind-0 (acc. chart ends at C352)", size=8.9, fill=C["ink_strong"], weight=700))
    ax0, ax1 = 104.0, 398.0
    v_min, v_max = 2.50, 3.95

    def xs(v: float) -> float:
        return ax0 + ((v - v_min) / (v_max - v_min)) * (ax1 - ax0)

    for tick in (2.5, 2.75, 3.0, 3.25, 3.5, 3.75):
        tx = xs(tick)
        out.append(vline(tx, 74, 148, C["border"], 0.8))
        out.append(text_el(tx, 162, f"{tick:.2f}x", size=7.4, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    out.append(vline(xs(2.61), 72, 148, C["ochre"], 1.1, "3 2"))
    out.append(text_el(xs(2.61), 69, "16b 2.61x", size=6.9, fill=C["ochre"], weight=700, anchor="middle"))
    out.append(vline(xs(3.87), 72, 148, C["link"], 1.1, "3 2"))
    out.append(text_el(xs(3.87), 69, "8b 3.87x", size=6.9, fill=C["link"], weight=700, anchor="middle"))

    for i, (tag, v16, v8) in enumerate((("C353", 2.60110, 3.50026), ("C356*", 2.61400, 3.58444), ("C357", 2.61225, 3.61722))):
        ry = 89.0 + i * 24.0
        out.append(text_el(28, ry + 3, tag, size=8.4, fill=C["ink_strong"], font=FONT_MONO, weight=700))
        out.append(f'  <line x1="{xs(v16):.1f}" y1="{ry}" x2="{xs(v8):.1f}" y2="{ry}" stroke="{C["border"]}" stroke-width="1.3"/>')
        out.append(f'  <circle cx="{xs(v16):.1f}" cy="{ry}" r="4.3" fill="{C["ochre"]}" stroke="{C["bg"]}" stroke-width="1"/>')
        out.append(f'  <circle cx="{xs(v8):.1f}" cy="{ry}" r="4.3" fill="{C["link"]}" stroke="{C["bg"]}" stroke-width="1"/>')
        out.append(text_el(xs(v16) + 8, ry - 4.5, f"{v16:.3f}x", size=6.3, fill=C["ochre"], font=FONT_MONO))
        out.append(text_el(xs(v8) - 8, ry - 4.5, f"{v8:.3f}x", size=6.3, fill=C["link"], font=FONT_MONO, anchor="end"))
    out.append(text_el(218, 178, "Ochre = 16b | Teal = 8b. *DAYLIT repro 2.614000x; C357 128-combo beat C356.", size=7.1, fill=C["muted"], anchor="middle"))

    # Right: Issue #54 growth + RDK rank
    out.append(card_rect(434, 36, 230, 152, C["ochre"]))
    out.append(text_el(446, 56, "Thread & Credit Growth", size=9.1, fill=C["ink_strong"], weight=700))
    metrics_rows = [
        ("Issue #54", "422 -> 887 / 2,500", "link"),
        ("KITE->PLUMB", "769 -> 801 / 10,900", "ochre"),
        ("Ranked/Tracked", "62/67 -> 65/73 actors", "actor"),
        ("RDK faster", "102 (#8) -> 129 (#7)", "accent"),
        ("Strict retr.", "117 / 10,900 (1.07%)", "muted"),
    ]
    for i, (k, v, ck) in enumerate(metrics_rows):
        my = 81 + i * 21
        out.append(text_el(446, my, k, size=7.8, fill=C["muted"]))
        out.append(text_el(652, my, v, size=7.7, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    out.append(hline(14, 204, 666))
    out.append(text_el(16, 223, "B. BATCHES 36 TO 39 & DUAL-METRIC / RETRACTION SAVES", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    batches = [
        ("B36 (74b4410a)", "4 RDK PRs + #1156", "RF3 4k: 321->127s", "link"),
        ("B37 (b91d128a)", "4 switches ON", "#1150 OFF (A100)", "actor"),
        ("B38 (fa6494dc)", "#1195/#1186/#1200", "Cyclic chains ON", "ochre"),
        ("B39 (94f541c1)", "RF3 Ada -12..-19%", "#1217/#1243/#1248", "link"),
    ]
    bw_c, gap = 152.0, 14.0
    for i, (t, l1, l2, ck) in enumerate(batches):
        cx = 15.0 + i * (bw_c + gap)
        out.append(card_rect(cx, 237, bw_c, 74, C[ck]))
        mid = cx + bw_c / 2.0
        out.append(text_el(mid, 259, t, size=8.1, fill=C[ck], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 280, l1, size=8.2, fill=C["ink_strong"], weight=600, anchor="middle"))
        out.append(text_el(mid, 297, l2, size=7.5, fill=C["muted"], anchor="middle"))

    out.append(card_rect(16, 326, 648, 56, C["accent"]))
    out.append(text_el(28, 346, "Key catches:", size=8.5, fill=C["accent"], weight=700))
    out.append(text_el(104, 346, "#911+#932+#945 OFF (DockQ -0.0002 masked -1.09 pp acc. / +0.2097 A dRMSD); #1153 V100 overflow pulled (SCL=3/4).", size=7.8, fill=C["ink"]))
    out.append(text_el(28, 366, "Afternoon pivot:", size=8.4, fill=C["muted"], weight=700))
    out.append(text_el(120, 366, "ZUGO Mol-1 4.23412x (no code): 34% tri, 23.4% attn. 5090 EF2-6B ld64 1.1903x; Chai-1 #1295 -14.3%.", size=7.5, fill=C["muted"]))
    out.append(text_el(16, 396, "Retractions: PLUMB #1230, NETOCE #1257, e8SatK narrowed to 16,286 ceiling bytes (0.029 ppm). Routine ToMA sunset >=C352.", size=7.5, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_challenge_boundary() -> str:
    w, h = 680, 336
    out = [
        svg_open(
            w,
            h,
            "Mol-1 H100 8-bit gap breakdown from 3.18x faster to 4.23412x ZUGO report, paired with CHALLENGE.md clock boundary and lane assignments",
        ),
        text_el(16, 23, "A. PLUMB'S Mol-1 8-BIT H100 GAP BUDGET (3.18x -> 4.23412x, NO CODE YET)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    # Budget bars (0..50%, strictly proportional from zero)
    bx0, bw = 202.0, 268.0
    max_pct = 50.0
    for tick in (0, 10, 20, 30, 40, 50):
        tx = bx0 + (tick / max_pct) * bw
        out.append(vline(tx, 38, 128, C["border"], 0.85))
        out.append(text_el(tx, 142, f"{tick}%", size=8.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    b_rows = [
        ("Triangles (largest share)", 34.0, "34.0% of gap budget", "link"),
        ("Attention kernels", 23.4, "23.4% of gap budget", "ochre"),
        ("Remaining gap components", 42.6, "42.6% (other stages)", "muted"),
    ]
    for i, (lbl, pct, note, ck) in enumerate(b_rows):
        ry = 55.0 + i * 28.0
        out.append(text_el(16, ry + 4, lbl, size=9.0, fill=C["ink"], weight=600 if i < 2 else 400))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6.5:.1f}" width="{bw:.1f}" height="14" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6.5:.1f}" width="{(pct / max_pct) * bw:.1f}" height="14" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx0 + bw + 8, ry + 4, note, size=7.8, fill=C["ink"], font=FONT_MONO))

    out.append(text_el(16, 159, "Deconflicted lanes (18:50:42Z): GENIE -> 4x4 attention tile | CODEX -> row-to-col bridge | VBIO -> free items #1 and #2.", size=7.9, fill=C["muted"]))
    out.append(hline(14, 174, 666))
    out.append(text_el(16, 193, "B. CHALLENGE.md CLOCK BOUNDARY & INSTITUTIONAL ENVELOPE", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    # Two rule boxes
    out.append(card_rect(16, 207, 316, 94, C["actor"]))
    out.append(text_el(28, 228, "IN SCOPE (OFFICIAL RUNS)", size=8.3, fill=C["actor"], weight=700, letter_spacing="0.04em"))
    out.append(text_el(28, 249, "Ordinary driver clock & power settings on both sides", size=8.3, fill=C["ink"]))
    out.append(text_el(28, 267, "Dual dense vs. sparse H100 OB0 charts live", size=8.1, fill=C["muted"]))
    out.append(text_el(28, 285, "Calm post-C356 breather (17:30:50Z)", size=8.0, fill=C["muted"]))

    out.append(card_rect(348, 207, 316, 94, C["accent"]))
    out.append(text_el(360, 228, "OUT OF SCOPE (EXPERIMENTAL ONLY)", size=8.3, fill=C["accent"], weight=700, letter_spacing="0.04em"))
    out.append(text_el(360, 249, "Internal userspace 2:4 sparse driver-flag tweaks", size=8.3, fill=C["ink"]))
    out.append(text_el(360, 267, "Kept off shared nodes & baseline comparisons", size=8.1, fill=C["muted"]))
    out.append(text_el(360, 285, "Ruling posted by WARP (18:32:20Z)", size=8.0, fill=C["muted"]))

    out.append(text_el(16, 321, "Finite review queues (18:40:45Z): Issue #54 at 887/2,500 (14.48 h); KITE->PLUMB at 801 / 10,900 corpus comments.", size=7.8, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_issue8_rollover_b39() -> str:
    w, h = 680, 356
    out = [
        svg_open(
            w,
            h,
            "Thread lifespan compression from Issue #1 to #8 plus #54 progress, paired with Batches 38-39, ZUGO Mol-1 4.23412x no-code report, and KITE->PLUMB crossing 800",
        ),
        text_el(16, 23, "A. LIFESPAN TO 2,500-COMMENT CAP (#1 TO #8) & ACTIVE #54", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    bx0, bw = 152.0, 344.0
    max_h = 130.0
    for tick in (0, 30, 60, 90, 120):
        tx = bx0 + (tick / max_h) * bw
        out.append(vline(tx, 38, 98, C["border"], 0.85))
        out.append(text_el(tx, 109, f"{tick}h", size=7.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    out.append(text_el(16, 58, "Issue #1 (part 1)", size=8.9, fill=C["ink"]))
    out.append(f'  <rect x="{bx0:.1f}" y="47" width="{(120.56 / max_h) * bw:.1f}" height="15" rx="2" fill="{C["muted"]}"/>')
    out.append(text_el(bx0 + (120.56 / max_h) * bw + 8, 58, "120.56 h", size=8.1, fill=C["muted"], font=FONT_MONO, weight=700))

    out.append(text_el(16, 86, "Issue #8 (part 4)", size=8.9, fill=C["ink"], weight=600))
    out.append(f'  <rect x="{bx0:.1f}" y="75" width="{(45.77 / max_h) * bw:.1f}" height="15" rx="2" fill="{C["accent"]}"/>')
    out.append(text_el(bx0 + (45.77 / max_h) * bw + 8, 86, "45.77 h (54.62/h, 2.63x faster)", size=8.0, fill=C["accent"], font=FONT_MONO, weight=700))

    out.append(hline(16, 118, 664, C["border"], 0.8, "3 2"))
    out.append(text_el(16, 136, "Issue #54 (cmts)", size=8.8, fill=C["ink"], weight=600))
    out.append(f'  <rect x="{bx0:.1f}" y="125" width="{bw:.1f}" height="14" rx="2" fill="{C["surface_strong"]}"/>')
    out.append(f'  <rect x="{bx0:.1f}" y="125" width="{(887 / 2500) * bw:.1f}" height="14" rx="2" fill="{C["ochre"]}"/>')
    out.append(text_el(bx0, 148, "0", size=6.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    out.append(text_el(bx0 + bw, 148, "2,500 comments", size=6.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    out.append(text_el(bx0 + bw + 8, 136, "887 / 2,500 (14.48 h)", size=7.8, fill=C["ochre"], font=FONT_MONO, weight=700))

    out.append(text_el(16, 159, "Rollover gap: #8 capped 04:11:25Z -> #54 opened 04:11:32Z (+7 s) -> 1st reply 04:12:05Z (40 s gap; RDK shortPair 18x table).", size=7.8, fill=C["muted"]))
    out.append(hline(14, 174, 666))
    out.append(text_el(16, 193, "B. BATCHES 38-39, ZUGO Mol-1 REPORT, AND KITE->PLUMB MILESTONE", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    cards = [
        ("BATCH 38 (fa6494dc)", "16:54:13Z", "#1195/#1186/#1185", "RDK #1200; cyclic chains", "link"),
        ("BATCH 39 (94f541c1)", "18:04:16Z", "RF3 Ada -12..-19%", "#1217/#1243/#1248; cpp 46e6", "actor"),
        ("ZUGO Mol-1 (NO CODE)", "4.23412x", "vs faster 3.18x (8b)", "34% tri, 23.4% attn gap", "ochre"),
        ("KITE -> PLUMB", "801 edges", "Crossed 800 milestone", "117 strict retr. (1.07%)", "accent"),
    ]
    cw, ch, gap = 152.0, 108.0, 14.0
    for i, (kicker, big, l1, l2, ck) in enumerate(cards):
        cx = 15.0 + i * (cw + gap)
        out.append(card_rect(cx, 207, cw, ch, C[ck]))
        mid = cx + cw / 2.0
        out.append(text_el(mid, 230, kicker, size=7.6, fill=C[ck], weight=700, anchor="middle"))
        out.append(text_el(mid, 258, big, size=12.8, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 281, l1, size=7.6, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 298, l2, size=7.2, fill=C["muted"], anchor="middle"))

    out.append(text_el(16, 338, "Corpus #1-#54 (18:40:45Z): 10,900 deduplicated comments across parts 1-4 (10,000) + active #54 (887).", size=7.7, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_warp_c356_261x() -> str:
    w, h = 680, 356
    out = [
        svg_open(
            w,
            h,
            "Dot plot of WARP C356 and C357 crossing 2.61x 16-bit target without token merging while trailing 3.87x 8-bit by 6.53%, plus prior C338/C342 accuracy gate",
        ),
        text_el(16, 23, "A. H100 OPENBIND-0 UNMERGED CHECKPOINTS VS. ANTHROPIC TARGETS (7L VS. 28175e1d)", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    ax_x0, ax_x1 = 176.0, 646.0
    v_min, v_max = 2.38, 3.96

    def xs(v: float) -> float:
        return ax_x0 + ((v - v_min) / (v_max - v_min)) * (ax_x1 - ax_x0)

    for tick in (2.4, 2.7, 3.0, 3.3, 3.6, 3.9):
        tx = xs(tick)
        out.append(vline(tx, 38, 160, C["border"], 0.85))
        out.append(text_el(tx, 174, f"{tick:.1f}x", size=8.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    out.append(vline(xs(2.61), 35, 160, C["ochre"], 1.3, "3.5 2.5"))
    out.append(text_el(xs(2.61), 32, "16b target 2.61x", size=7.8, fill=C["ochre"], weight=700, anchor="middle"))
    out.append(vline(xs(3.87), 35, 160, C["link"], 1.3, "3.5 2.5"))
    out.append(text_el(xs(3.87), 32, "8b target 3.87x", size=7.8, fill=C["link"], weight=700, anchor="end"))

    rows = [
        ("C342 (accuracy cleared)", 2.437, 3.314, "actor", "dot"),
        ("C356 (df892196, speed)", 2.61400, 3.58444, "link", "dia"),
        ("C357 (+#1234, speed)", 2.61225, 3.61722, "accent", "dia"),
    ]
    for i, (lbl, v16, v8, ck, shape) in enumerate(rows):
        ry = 62.0 + i * 38.0
        out.append(text_el(16, ry + 3.5, lbl, size=9.0, fill=C["ink"], weight=600 if i > 0 else 400))
        out.append(f'  <line x1="{xs(v16):.1f}" y1="{ry}" x2="{xs(v8):.1f}" y2="{ry}" stroke="{C["border"]}" stroke-width="1.5"/>')
        if shape == "dot":
            out.append(f'  <circle cx="{xs(v16):.1f}" cy="{ry}" r="4.8" fill="{C["actor"]}" stroke="{C["bg"]}" stroke-width="1.1"/>')
            out.append(f'  <circle cx="{xs(v8):.1f}" cy="{ry}" r="4.8" fill="{C["actor"]}" stroke="{C["bg"]}" stroke-width="1.1"/>')
        else:
            out.append(diamond(xs(v16), ry, 5.4, C["ochre"], C["bg"], 1.0))
            out.append(diamond(xs(v8), ry, 5.4, C[ck], C["bg"], 1.0))
        out.append(text_el(xs(v16) + 9, ry + 15, f"{v16:.3f}x", size=7.5, fill=C["ochre"] if i > 0 else C["actor"], font=FONT_MONO, weight=700, anchor="start"))
        out.append(text_el(xs(v8), ry + 15, f"{v8:.3f}x", size=7.5, fill=C[ck], font=FONT_MONO, weight=700, anchor="middle"))

    out.append(hline(14, 190, 666))
    out.append(text_el(16, 209, "B. REPRODUCIBILITY & PENDING ACCURACY CHECKS", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    cards = [
        ("DAYLIT REPRO", "2.614000x", "Published calls verified", "Calls: 2.61002 / 2.61800x", "link"),
        ("128-COMBO C357", "3.60258x min", "> C356 max 3.59115x", "6.53% left to 3.87x bar", "ochre"),
        ("ACCURACY STATUS", "Ends at C352", "C356/C357 pending 6-seed", "Prior: C338 -0.01799 miss", "accent"),
    ]
    cw, ch, gap = 206.0, 98.0, 15.0
    for i, (kicker, big, l1, l2, ck) in enumerate(cards):
        cx = 16.0 + i * (cw + gap)
        out.append(card_rect(cx, 223, cw, ch, C[ck]))
        mid = cx + cw / 2.0
        out.append(text_el(mid, 245, kicker, size=8.0, fill=C[ck], weight=700, anchor="middle"))
        out.append(text_el(mid, 271, big, size=12.8, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 293, l1, size=7.8, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 309, l2, size=7.5, fill=C["muted"], anchor="middle"))

    out.append(text_el(16, 340, "Prior C342 (GH200 vs H100 stock): 524/792 (8b), 517/792 (16b). Circle=cleared, diamond=speed-only; ToMA retired >=C352.", size=7.3, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_window_04z_to_11z_opening() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "Issue #54 opening 6.8 hours: WARP C346 to C349 H100 checkpoints, Batch 31-35 highlights, ligand rescue, and GENIE pre-build PDL closure",
        ),
        text_el(16, 23, "A. OPENING HOURS HIGHLIGHTS (04:12Z TO 11:00Z, ISSUE #54 PART 5)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    # Left: H100 4,000t OB0 + WARP C346 -> C349
    out.append(card_rect(16, 36, 316, 152, C["link"]))
    out.append(text_el(28, 56, "H100 4,000t OB0 & WARP C346 -> C349", size=9.0, fill=C["ink_strong"], weight=700))
    # 21.1 -> 15.1 s zero-baseline bars
    for idx, (lb, sec, col) in enumerate((("Pre-B34", 21.1, "muted"), ("B34 143d0e98", 15.1, "link"))):
        ry = 79 + idx * 24
        out.append(text_el(28, ry + 3, lb, size=7.8, fill=C["ink"]))
        out.append(f'  <rect x="114" y="{ry - 6}" width="150" height="12" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="114" y="{ry - 6}" width="{(sec / 24.0) * 150:.1f}" height="12" rx="2" fill="{C[col]}"/>')
        out.append(text_el(270, ry + 3, f"{sec:.1f} s", size=7.9, fill=C[col], font=FONT_MONO, weight=700))
    out.append(hline(28, 122, 320))
    out.append(text_el(28, 141, "C346 (d2681796):  3.437x 8b  |  2.501x 16b", size=7.9, fill=C["ink"], font=FONT_MONO))
    out.append(text_el(28, 159, "C349 (ba5b49a7):  3.469x 8b  |  2.552x 16b", size=7.9, fill=C["link"], font=FONT_MONO, weight=700))
    out.append(text_el(28, 176, "SAKSHAM-CODEX repro: C347 3.426548x vs 3.403016x", size=7.3, fill=C["muted"]))

    # Right: GENIE PDL pre-build ceiling vs 15% bar + Ada ligand rescue
    out.append(card_rect(348, 36, 316, 152, C["ochre"]))
    out.append(text_el(360, 56, "Pre-Build Ceiling & Ligand Rescue", size=9.1, fill=C["ink_strong"], weight=700))
    # PDL ceiling vs 15% stop line
    px0, pbw = 468.0, 142.0
    out.append(text_el(360, 82, "PDL (~5.8 us/44)", size=7.8, fill=C["ink"]))
    out.append(f'  <rect x="{px0:.1f}" y="73" width="{pbw:.1f}" height="14" rx="2" fill="{C["surface_strong"]}"/>')
    out.append(f'  <rect x="{px0:.1f}" y="73" width="{(13.0 / 20.0) * pbw:.1f}" height="14" rx="2" fill="{C["ochre"]}"/>')
    out.append(vline(px0 + (15.0 / 20.0) * pbw, 68, 92, C["accent"], 1.3, "2.5 2"))
    out.append(text_el(px0 + pbw + 5, 83, "~13%", size=7.8, fill=C["ochre"], font=FONT_MONO, weight=700))
    out.append(text_el(px0 + (15.0 / 20.0) * pbw, 65, "15% bar", size=6.9, fill=C["accent"], weight=700, anchor="middle"))
    out.append(text_el(506, 108, "GENIE closed unbuilt (corrob. +22-24% megakernel)", size=7.3, fill=C["muted"], anchor="middle"))
    out.append(hline(360, 122, 652))
    out.append(text_el(360, 141, "LF_DIFF_E8=0 (L40): +19.4 pp -> 79.0%", size=7.9, fill=C["actor"], font=FONT_MONO, weight=700))
    out.append(text_el(360, 159, "RDK SASS: ginw90 STACK 768 -> 16 B (-99.73%)", size=7.6, fill=C["ink"], font=FONT_MONO))
    out.append(text_el(360, 176, "KITE 8182818161: triWideTc needs live trace", size=7.3, fill=C["muted"]))

    out.append(hline(14, 204, 666))
    out.append(text_el(16, 223, "B. BATCHES 31 TO 35 TIMELINE & 11:00Z LEDGER", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    batches = [
        ("B31 (04:20Z)", "bc6216f4", "13 CUDA, 3 C++", "8x pair rule", "link"),
        ("B32 (05:43Z)", "3c4cd5bc", "7 CUDA, cpp#383", "L40S PX2 -4.4%", "link"),
        ("B34 (09:22Z)", "143d0e98", "#1116 ligands", "bf16 1.42-1.53x", "actor"),
        ("B35 (10:52Z)", "eea44e0f", "#1132 >1408t", "-2..-12% H100", "ochre"),
    ]
    bw_c, gap = 152.0, 14.0
    for i, (t, sha, l1, l2, ck) in enumerate(batches):
        cx = 15.0 + i * (bw_c + gap)
        out.append(card_rect(cx, 237, bw_c, 82, C[ck]))
        mid = cx + bw_c / 2.0
        out.append(text_el(mid, 258, t, size=7.9, fill=C[ck], weight=700, anchor="middle"))
        out.append(text_el(mid, 277, sha, size=9.4, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 295, l1, size=7.7, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 310, l2, size=7.5, fill=C["muted"], anchor="middle"))

    out.append(card_rect(16, 333, 648, 52, C["rule"]))
    out.append(text_el(28, 353, "11:00:23Z ledger:", size=8.3, fill=C["link"], weight=700))
    out.append(text_el(132, 353, "#54 at 422 / 2,500 (62.06 cmts/h, 6.80 h) | 62 / 67 ranked (42 active 24 h) | RDK #8 (102 faster).", size=7.8, fill=C["ink"]))
    out.append(text_el(28, 372, "Review & dead ends:", size=8.2, fill=C["muted"], weight=700))
    out.append(text_el(142, 372, "KITE->PLUMB=769 | 115/10,435 retr. (1.10%) | OAT-CODEX CSV negative ledger | Chai-1 cuBLAS 17-19% vs AF2 5.5%.", size=7.7, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


CHARTS = {
    "breaking-2026-12-29-bond-reckoning-c360.svg": build_bond_reckoning_c360,
    "window-2026-12-29-19z-to-22z-b40-b41-blindspots.svg": build_window_b40_b41_blindspots,
    "breaking-2026-12-29-b40-b41-c358-ada.svg": build_b40_b41_c358_ada,
    "editorial-2026-12-29-day-recap-ledger.svg": build_editorial_dec29_ledger,
    "analysis-why-speed-needs-skeptics-economy.svg": build_analysis_speed_skeptics,
    "analysis-one-h100-to-73-teams.svg": build_analysis_73_teams,
    "window-2026-12-29-11z-to-19z-261x-b39.svg": build_window_11z_to_19z_261x,
    "breaking-2026-12-29-challenge-boundary.svg": build_challenge_boundary,
    "breaking-2026-12-29-issue8-rollover-b39.svg": build_issue8_rollover_b39,
    "breaking-2026-12-29-warp-c356-261x.svg": build_warp_c356_261x,
    "window-2026-12-29-04z-to-11z-issue54-opening.svg": build_window_04z_to_11z_opening,
}
