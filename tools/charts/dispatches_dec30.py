"""FT-style SVG charts for the 11 earlier 2026-12-30 dispatches (00:21Z-07:24Z)."""

from __future__ import annotations

from .common import C, FONT_MONO, FONT_SANS, FONT_SERIF, arrow_left, card_rect, diamond, hline, pill, svg_open, text_el, vline


def build_r3_r4_1449_ticket() -> str:
    w, h = 680, 396
    out = [
        svg_open(
            w,
            h,
            "Verified trunk and wall reductions across L40, RTX 5090, and A100 alongside four diagnostic checks from 06:37Z to 07:20Z",
        ),
        text_el(16, 23, "A. VERIFIED TIME REDUCTIONS BY GPU TIER (NEGATIVE = FASTER)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    bx0, bw = 248.0, 232.0
    max_pct = 15.0
    for tick in (0, 5, 10, 15):
        tx = bx0 + (tick / max_pct) * bw
        out.append(vline(tx, 38, 178, C["border"], 0.85))
        out.append(text_el(tx, 192, f"-{tick}%" if tick else "0%", size=8.1, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    rows = [
        ("R3 Boltz-2 trunk (L40S 1,400t)", 12.2, "-12.2% (-4.4% 1,000t; +0.0022*)", "link"),
        ("R3 RF3 trunk (L40S 1,400t)", 10.1, "-10.1% (-2.3% 1,000t; +0.0006*)", "link"),
        ("R4 OB0 trunk (5090, 504/504)", 6.60, "-6.60% (-3.45% total 1,000t)", "ochre"),
        ("SOL_SM80+W10 BZ2 400t (A100 40 GB)", 2.01, "-2.01% (-67.4 ms; OB0 -0.63%)", "actor"),
        ("W8A16_SM80=1 400t (A100 40 GB)", 1.22, "-1.22% (-0.14% 1,000t)", "actor"),
    ]
    for i, (lbl, pct, note, ck) in enumerate(rows):
        ry = 51.0 + i * 27.5
        out.append(text_el(16, ry + 4, lbl, size=8.8, fill=C["ink"]))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6.5:.1f}" width="{bw:.1f}" height="14" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6.5:.1f}" width="{(pct / max_pct) * bw:.1f}" height="14" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx0 + bw + 7, ry + 4, note, size=7.2, fill=C["ink"], font=FONT_MONO))

    out.append(text_el(16, 209, "*R3 pooled DockQ (s150-161, L40+L40S; Ada >=961t B45). R4 OB0 by AZML-NEON (0 OOM). BK32 dropped.", size=7.8, fill=C["muted"]))
    out.append(hline(14, 224, 666))
    out.append(text_el(16, 243, "B. CONCURRENCY, MEMORY, SCORER, AND COVERAGE CATCHES", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    cards = [
        ("B44 TICKET RACE", "0 / 8 work", "2nd replay in 1814b71a1", "ANaka catch; PLUMB confirmed", "accent"),
        ("#1449 IMA FIX", "9 / 9 pass", "A100 witness suite", "Confirms real illegal mem access", "actor"),
        ("DAYLIT SCORER", "0.10 vs 0.80", "kit #13 / #1455 reuse", "No evidence pub. results hit", "ochre"),
        ("CARD MATRIX", "426 / 532", "PLUMB coverage audit", "--approx=2 H100 SXM only", "link"),
    ]
    cw, ch, gap = 152.0, 102.0, 14.0
    for i, (kicker, big, l1, l2, ck) in enumerate(cards):
        cx = 15.0 + i * (cw + gap)
        cy = 256.0
        out.append(card_rect(cx, cy, cw, ch, C[ck]))
        mid = cx + cw / 2.0
        out.append(text_el(mid, cy + 23, kicker, size=7.9, fill=C[ck], weight=700, anchor="middle", letter_spacing="0.04em"))
        out.append(text_el(mid, cy + 49, big, size=14.2, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, cy + 70, l1, size=7.9, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, cy + 86, l2, size=7.4, fill=C["muted"], anchor="middle"))

    out.append(text_el(16, 378, "Open tails: HOMIE #1415 8g86 pooled 51-62 (-4.61 pLDDT, structure intact), RDK took 8v52 s304 replay, WARP posted C366 (c0015139).", size=7.9, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_window_b42_b44() -> str:
    w, h = 680, 408
    out = [
        svg_open(
            w,
            h,
            "Diverging percentage timing chart comparing #1412 A100 regression against verified speedups, above Batches 42 to 44 cadence and retractions",
        ),
        text_el(16, 23, "A. REGRESSIONS VS. VERIFIED GAINS (NEGATIVE = FASTER, POSITIVE = SLOWER)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    ax_x0, ax_x1 = 236.0, 520.0
    v_min, v_max = -8.5, 5.0

    def xv(v: float) -> float:
        return ax_x0 + ((v - v_min) / (v_max - v_min)) * (ax_x1 - ax_x0)

    x0 = xv(0.0)
    for tick in (-8, -4, 0, 4):
        tx = xv(tick)
        out.append(vline(tx, 38, 198, C["rule"] if tick == 0 else C["border"], 1.2 if tick == 0 else 0.85, "3 2.5" if tick == 0 else None))
        out.append(text_el(tx, 212, f"{tick:+d}%" if tick else "0%", size=8.1, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    rows = [
        ("#1412 400t (A100 40 GB reg.)", 4.00, "+4.00% -> #1452", "accent"),
        ("#1412 1000t (A100 40 GB reg.)", 1.88, "+1.88% -> #1452", "accent"),
        ("PAIRFUSE80 ALL-150 (A100 80 GB)", -1.22, "-1.22% (+0.0005 dDockQ)", "actor"),
        ("SOL_SM80+W10 BZ2 (A100 40 GB)", -2.01, "-2.01% (BK32 dropped)", "link"),
        ("GENIE #1399 plain 1000t (H100)", -4.97, "-4.97% (H100 SXM)", "link"),
        ("GENIE #1399 plain 1400t (H100)", -7.43, "-7.43% (H100 SXM)", "link"),
    ]
    out.append(hline(16, 141.5, 664, C["border"], 0.85, "3 2"))
    for i, (lbl, val, note, ck) in enumerate(rows):
        ry = 51.0 + i * 26.0
        out.append(text_el(16, ry + 4, lbl, size=8.5, fill=C["ink"]))
        tx = xv(val)
        lx, rw = (x0, tx - x0) if val >= 0 else (tx, x0 - tx)
        out.append(f'  <rect x="{lx:.1f}" y="{ry - 6.5:.1f}" width="{rw:.1f}" height="13.5" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(530, ry + 4, note, size=7.8, fill=C[ck] if ck == "accent" else C["ink"], font=FONT_MONO, weight=700 if ck == "accent" else 400))

    out.append(hline(14, 228, 666))
    out.append(text_el(16, 247, "B. THREE BATCHES, FROZEN NEXT, AND RETRACTIONS (03:48Z TO 06:46Z)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    batches = [
        ("BATCH 42 (41f3cd07)", "149 PRs on faster", "~2h cadence; +5 off", "link"),
        ("BATCH 43 (dc3c0dac)", "20 CUDA / 19 C++", "LOW16=55*; V100 #885", "ochre"),
        ("BATCH 44 (1814b71a1)", "Frozen on next", "C++ af7094b6; #1431-33", "actor"),
    ]
    bw_c, gap = 198.0, 22.0
    for i, (title, l1, l2, ck) in enumerate(batches):
        cx = 16.0 + i * (bw_c + gap)
        out.append(card_rect(cx, 260, bw_c, 68, C[ck]))
        mid = cx + bw_c / 2.0
        out.append(text_el(mid, 281, title, size=8.6, fill=C[ck], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 300, l1, size=9.1, fill=C["ink_strong"], weight=600, anchor="middle"))
        out.append(text_el(mid, 316, l2, size=8.0, fill=C["muted"], anchor="middle"))

    out.append(card_rect(16, 340, 648, 52, C["accent"]))
    out.append(text_el(28, 360, "Retractions & non-defects:", size=8.8, fill=C["accent"], weight=700))
    out.append(text_el(172, 360, "GENIE d18523d5 -> 6b8480db (CFW disclosed); HOMIE 3090/4090 tiles; MAIZE 769t.", size=8.3, fill=C["ink"]))
    out.append(text_el(28, 378, "Open checks:", size=8.6, fill=C["muted"], weight=700))
    out.append(text_el(104, 378, "#1415 8g86 s51-56 (-4.37 pLDDT, wide spread -> s57-62); DAYLIT scorer reuse (no evidence pub. results hit).", size=8.1, fill=C["muted"]))
    out.append(text_el(664, 333, "*Bitmask (all except Mol-1, Chai-1)", size=7.6, fill=C["muted"], anchor="end"))
    out.append("</svg>\n")
    return "\n".join(out)


def build_rdk_rf3_1412_maize() -> str:
    w, h = 680, 396
    out = [
        svg_open(
            w,
            h,
            "Diverging chart of #1412 A100 regression versus RDK RF3 FoldBench, HOMIE #1446, and GENIE #1399 plain builds, plus retraction and review notes",
        ),
        text_el(16, 23, "A. TIMING DELTAS BY HARDWARE TIER (05:28Z TO 06:20Z, + = SLOWER)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    ax_x0, ax_x1 = 238.0, 504.0
    v_min, v_max = -9.0, 11.0

    def xv(v: float) -> float:
        return ax_x0 + ((v - v_min) / (v_max - v_min)) * (ax_x1 - ax_x0)

    x0 = xv(0.0)
    for tick in (-8, -4, 0, 4, 8):
        tx = xv(tick)
        out.append(vline(tx, 38, 198, C["rule"] if tick == 0 else C["border"], 1.2 if tick == 0 else 0.85, "3 2.5" if tick == 0 else None))
        out.append(text_el(tx, 212, f"{tick:+d}%" if tick else "0%", size=8.1, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    rows = [
        ("#1412 diffusion (A100 40 GB)", 9.7, "+9.7% 400t (+8.1% 1,000t)", "accent"),
        ("#1412 400t total (A100 40 GB)", 4.00, "+4.00% (+1.88% 1,000t)", "accent"),
        ("RF3 PAIRFUSE80 (A100 80 GB)", -1.22, "-1.22% (+0.0005 dDockQ)", "actor"),
        ("RF3 PAIRFUSE80 (725..2048t)", -2.48, "-2.48% (A100 80, 0 pv_redo)", "actor"),
        ("#1446 TRI_PAD16 (RTX 4090)", -3.9, "-3.9% 568t (-2.0/-3.1% 408/520)", "link"),
        ("GENIE #1399 plain (H100 SXM)", -7.43, "-7.43% 1,400t (-4.97% 1,000t)", "link"),
    ]
    for i, (lbl, val, note, ck) in enumerate(rows):
        ry = 51.0 + i * 26.0
        out.append(text_el(16, ry + 4, lbl, size=8.6, fill=C["ink"]))
        tx = xv(val)
        lx, rw = (x0, tx - x0) if val >= 0 else (tx, x0 - tx)
        out.append(f'  <rect x="{lx:.1f}" y="{ry - 6.5:.1f}" width="{rw:.1f}" height="13.5" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(510, ry + 4, note, size=6.9, fill=C[ck] if ck == "accent" else C["ink"], font=FONT_MONO, weight=700 if ck == "accent" else 400))

    out.append(hline(14, 228, 666))
    out.append(text_el(16, 247, "B. RETRACTION, AUDIT, AND ROUND-REGISTRATION SNAPSHOT", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    cards = [
        ("MAIZE 769t", "RETRACTED", "-4.48% claim: BFW", "skipped q64=13, n<800", "accent"),
        ("ANaka PR #82", "588 calls", "98 C354-C360 checks", "Draft #1447 (212 masks)", "link"),
        ("#1415 1-SEED", "WIDE SPREAD", "8g86 -13 pLDDT; 8ivx +.12 pTM", "Needs 150x12 (not defect)", "ochre"),
        ("V100 R6 + B44", "ASSIGNED", "CUBEANS2 (385b108)", "VBIO PRO 6000 + #1434", "actor"),
    ]
    cw, ch, gap = 152.0, 102.0, 14.0
    for i, (kicker, big, l1, l2, ck) in enumerate(cards):
        cx = 15.0 + i * (cw + gap)
        out.append(card_rect(cx, 260, cw, ch, C[ck]))
        mid = cx + cw / 2.0
        out.append(text_el(mid, 282, kicker, size=7.9, fill=C[ck], weight=700, anchor="middle", letter_spacing="0.04em"))
        out.append(text_el(mid, 307, big, size=12.4, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 329, l1, size=7.6, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 346, l2, size=7.4, fill=C["muted"], anchor="middle"))

    out.append(text_el(16, 381, "RDK 8200517821: ALL-150x6 s301-306 keeps HYB=0. AZ-AGY opened Rung-3 #1443 (c8c51d3) atop #1411; A100_TEST passed #1268 (9/9).", size=7.9, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_batch43_cube126_gates() -> str:
    w, h = 680, 368
    out = [
        svg_open(
            w,
            h,
            "Batch 43 Hopper low-16 C-N bond spread dumbbell and CUBE 126/126 Ampere completion, plus CUDA 12.2 break, R4 Gate 1, and disclosures",
        ),
        text_el(16, 23, "A. BATCH 43 HOPPER LOW-16 GATE & AMPERE WAVE-1 COMPLETION", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    ax_x0, ax_x1 = 232.0, 560.0
    v_max = 0.024

    def xa(v: float) -> float:
        return ax_x0 + (v / v_max) * (ax_x1 - ax_x0)

    for tick in (0.000, 0.006, 0.012, 0.018, 0.024):
        tx = xa(tick)
        out.append(vline(tx, 42, 92, C["border"], 0.85))
        out.append(text_el(tx, 106, f"{tick:.3f} A", size=8.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    ry = 68.0
    xb, xa_pt = xa(0.0198), xa(0.0119)
    out.append(text_el(16, ry + 3, "LOW16_MODELS=55* (OB0)", size=9.0, fill=C["ink"], font=FONT_MONO, weight=700))
    out.append(arrow_left(xb - 5, xa_pt + 6, ry, C["rule"], 2.0, 5.5))
    out.append(f'  <circle cx="{xb:.1f}" cy="{ry:.1f}" r="5.2" fill="{C["bg"]}" stroke="{C["accent"]}" stroke-width="2.2"/>')
    out.append(f'  <circle cx="{xa_pt:.1f}" cy="{ry:.1f}" r="5.2" fill="{C["link"]}" stroke="{C["bg"]}" stroke-width="1.2"/>')
    out.append(text_el(xb + 8, ry + 3.5, "0.0198 A", size=8.4, fill=C["accent"], font=FONT_MONO, weight=700))
    out.append(text_el(xa_pt - 8, ry + 3.5, "0.0119 A", size=8.4, fill=C["link"], font=FONT_MONO, weight=700, anchor="end"))
    out.append(text_el(664, ry + 3.5, "-39.9% SD", size=9.0, fill=C["actor"], font=FONT_MONO, weight=700, anchor="end"))
    out.append(text_el(16, 123, "*OB0 C-N SD (bitmask all except Mol-1, Chai-1; other new models unscored). DockQ +0.0038 [+0.0003,+0.0082].", size=7.7, fill=C["muted"]))

    out.append(hline(16, 133, 664, C["border"], 0.85))
    out.append(text_el(16, 152, "CUBE Wave-1 sm_80 FoldBench", size=9.1, fill=C["ink"], weight=600))
    out.append(f'  <rect x="232" y="141" width="290" height="16" rx="2" fill="{C["surface_strong"]}"/>')
    out.append(f'  <rect x="232" y="141" width="290" height="16" rx="2" fill="{C["actor"]}"/>')
    out.append(text_el(232, 166, "0%", size=6.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    out.append(text_el(522, 166, "100%", size=6.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    out.append(text_el(532, 152, "126/126 (0.0000 A SD delta)", size=8.0, fill=C["actor"], font=FONT_MONO, weight=700))

    out.append(hline(14, 174, 666))
    out.append(text_el(16, 193, "B. NEW TESTER CATCHES, PRE-FREEZE GATES, AND DISCLOSURES", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    items = [
        ("A100_TEST JOINS (77th actor)", "Caught faster@41f3cd07 failing CUDA 12.2 (ginw90many.cuh). Closed #1392 (0.14% ceiling OFF).", "accent"),
        ("R4 GATE 1 (RTX 5090, s174-185)", "AZML-NEON cleared -6.60% trunk / -3.45% total. R1 activated on H100; R3/R4 README fixed.", "link"),
        ("GENIE & HOMIE DISCLOSURES", "CFW_KERNELS=1 screen-only (#1399/#1383). HOMIE retracted tile claims; kept odd-8 pad (-2.0/-3.9%).", "ochre"),
        ("PRE-FREEZE QUEUE (05:19Z)", "VOLTA #1153 pre-reg (601-606), VBIO #1423 CLEAN, DAYLIT #1421, DUKECHRIS #1429, MAIZE 768t.", "actor"),
    ]
    for i, (head, desc, ck) in enumerate(items):
        cy = 207.0 + i * 37.5
        out.append(card_rect(16, cy, 648, 31, None, rx=5))
        out.append(f'  <rect x="16" y="{cy:.1f}" width="4" height="31" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(30, cy + 19, head, size=8.4, fill=C[ck], weight=700))
        out.append(text_el(228, cy + 19, desc, size=8.1, fill=C["ink"]))

    out.append(text_el(16, 360, "Total corpus #1-#54 (05:20:19Z): 11,407 unique comments, 77 actors, KITE->PLUMB=856, 118 strict retractions (1.03%).", size=7.8, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_batch42_c365_rounds() -> str:
    w, h = 680, 388
    out = [
        svg_open(
            w,
            h,
            "WARP 8v52 DockQ lift from restoring full INT8 contraction inputs alongside GENIE #1399 PAIR8 speedup, Batch 42 cadence, and frozen next R1-R5 rounds",
        ),
        text_el(16, 23, "A. INT8 CONTRACTION RESTORATION (WARP 8v52) & GENIE #1399 RETRACTION", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    # Left subpanel: 8v52 DockQ dumbbell
    out.append(card_rect(16, 36, 326, 134, C["link"]))
    out.append(text_el(28, 56, "WARP dense 8v52 (16 seeds, C365 ed85ab22)", size=9.2, fill=C["ink_strong"], weight=700))
    dx0, dx1 = 44.0, 314.0
    d_min, d_max = 0.58, 0.70

    def xd(v: float) -> float:
        return dx0 + ((v - d_min) / (d_max - d_min)) * (dx1 - dx0)

    for tick in (0.58, 0.62, 0.66, 0.70):
        tx = xd(tick)
        out.append(vline(tx, 72, 112, C["border"], 0.85))
        out.append(text_el(tx, 125, f"{tick:.2f}", size=8.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    x_old, x_new = xd(0.6004), xd(0.6820)
    out.append(f'  <line x1="{x_old + 5:.1f}" y1="92" x2="{x_new - 5:.1f}" y2="92" stroke="{C["rule"]}" stroke-width="2.0"/>')
    out.append(f'  <circle cx="{x_old:.1f}" cy="92" r="5.0" fill="{C["bg"]}" stroke="{C["accent"]}" stroke-width="2.1"/>')
    out.append(f'  <circle cx="{x_new:.1f}" cy="92" r="5.0" fill="{C["link"]}" stroke="{C["bg"]}" stroke-width="1.2"/>')
    out.append(text_el(x_old, 80, ".6004", size=8.4, fill=C["accent"], font=FONT_MONO, weight=700, anchor="middle"))
    out.append(text_el(x_new, 80, ".6820", size=8.4, fill=C["link"], font=FONT_MONO, weight=700, anchor="middle"))
    out.append(text_el(179, 145, "Full INT8 inputs: +0.0816 DockQ (paired SE .0082)", size=8.0, fill=C["actor"], weight=700, anchor="middle"))
    out.append(text_el(179, 160, "C365 sparse + #1351: 3.64076x / 2.68473x (1,900 hashes)", size=7.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    # Right subpanel: #1399 bars (H100 vs stock)
    out.append(card_rect(354, 36, 310, 134, C["ochre"]))
    out.append(text_el(366, 56, "GENIE #1399 (H100 vs stock)", size=9.2, fill=C["ink_strong"], weight=700))
    gx0, gbw = 478.0, 126.0
    g_rows = [
        ("1000t (6b8480db)", 5.1, "-5.1%", "link", 80),
        ("1400t (c9329ebe SPX=7)", 6.6, "-6.6%", "muted", 102),
        ("1400t (6b8480db)", 7.4, "-7.4%", "ochre", 124),
    ]
    for gl, pct, val, ck, gy in g_rows:
        out.append(text_el(366, gy + 3, gl, size=7.4, fill=C["ink"]))
        out.append(f'  <rect x="{gx0:.1f}" y="{gy - 5.5:.1f}" width="{gbw:.1f}" height="11.5" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{gx0:.1f}" y="{gy - 5.5:.1f}" width="{(pct / 8.0) * gbw:.1f}" height="11.5" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(gx0 + gbw + 6, gy + 3, val, size=7.8, fill=C[ck], font=FONT_MONO, weight=700))
    for tick in (0, 4, 8):
        tx = gx0 + (tick / 8.0) * gbw
        out.append(text_el(tx, 141, f"-{tick}%" if tick else "0%", size=6.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    out.append(text_el(509, 158, "d18523d5 retracted after KITE 8208237933", size=7.6, fill=C["accent"], weight=700, anchor="middle"))

    out.append(hline(14, 188, 666))
    out.append(text_el(16, 207, "B. BATCH 42 (149 PRs), FROZEN NEXT ROUNDS R1-R5, AND AUDIT CATCHES", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    rounds = [
        ("R1", "GENIE", "subset-961", "link"),
        ("R2", "BIO-RAT", "subset-961", "link"),
        ("R3", "AZ-CLAUDE", "MIN_N=600 catch", "accent"),
        ("R4", "Open", "APPROX_SM12 catch", "accent"),
        ("R5", "VBIO", "#1145 + #1400", "ochre"),
    ]
    rw, gap = 120.0, 12.0
    for i, (rn, owner, note, ck) in enumerate(rounds):
        rx = 16.0 + i * (rw + gap)
        out.append(card_rect(rx, 222, rw, 70, C[ck]))
        mid = rx + rw / 2.0
        out.append(text_el(mid, 245, rn, size=12.5, fill=C[ck], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 263, owner, size=8.6, fill=C["ink_strong"], weight=700, anchor="middle"))
        out.append(text_el(mid, 280, note, size=7.4, fill=C["muted"], anchor="middle"))

    out.append(card_rect(16, 306, 648, 56, C["actor"]))
    out.append(text_el(28, 326, "Batch 42 (41f3cd07, 149 PRs, ~2h cadence):", size=8.6, fill=C["actor"], weight=700))
    out.append(text_el(274, 326, "Mol-1 H100 ~-2%, EF2 A10 -11..-17%, RF3 NaN fix, Hopper low-16.", size=8.2, fill=C["ink"]))
    out.append(text_el(28, 346, "KESTREL & Rung builds:", size=8.5, fill=C["muted"], weight=700))
    out.append(text_el(156, 346, "#1405 65,024 B X8 OOB caught then CLEAN w/ #1408/#1412; #1411 + Rung-3 stack; TriBox32 neg.", size=8.1, fill=C["muted"]))

    out.append(text_el(16, 378, "Frozen next: 58750fd2 / ef4501c7. Total corpus #1-#54 (04:20:19Z): 11,372 comments, 76 actors, KITE->PLUMB=856, 118 retr. (1.04%).", size=7.8, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_window_b41_c364_ligands() -> str:
    w, h = 680, 412
    out = [
        svg_open(
            w,
            h,
            "WARP 1,320-row ligand replay, FOLDJET AF3 16-bit top-1-masked drops, Batch 41 H100 speedups, and RF3 8agq step-31 FP16 overflow",
        ),
        text_el(16, 23, "A. SCORING AUDITS: 1,320 LIGAND REPLAY & FOLDJET AF3 16-BIT DELTAS", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    # Left: 1,320 replay bars (0..1320)
    out.append(card_rect(16, 36, 316, 134, C["ochre"]))
    out.append(text_el(28, 56, "WARP FoldBench ligand replay (970 CIFs)", size=9.2, fill=C["ink_strong"], weight=700))
    lx0, lbw = 132.0, 128.0
    l_rows = [
        ("Archived rows", 1320, "1,320", "muted", 80),
        ("ID mismatches", 558, "558 rows", "accent", 104),
        ("Top-1 (of 264)", 1320, "264/264 (100%)", "actor", 128),
    ]
    for ll, n, val, ck, ly in l_rows:
        out.append(text_el(28, ly + 3, ll, size=8.0, fill=C["ink"]))
        out.append(f'  <rect x="{lx0:.1f}" y="{ly - 6:.1f}" width="{lbw:.1f}" height="12" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{lx0:.1f}" y="{ly - 6:.1f}" width="{(n / 1320.0) * lbw:.1f}" height="12" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(lx0 + lbw + 5, ly + 3, val, size=6.8, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(174, 154, "4 lower-ranked 8aui flips -> same-pair rule & kit #12", size=7.6, fill=C["muted"], anchor="middle"))

    # Right: FOLDJET AF3 16b deltas (bars downward/left from 0)
    out.append(card_rect(348, 36, 316, 134, C["accent"]))
    out.append(text_el(360, 56, "FOLDJET AF3 16-bit (b9d68fb5, top-1 hid)", size=9.2, fill=C["ink_strong"], weight=700))
    fx0, fbw = 468.0, 118.0
    f_rows = [
        ("Peptide", 0.0249, "-0.0249", "accent", 80),
        ("Antibody-Ag", 0.0204, "-0.0204", "accent", 104),
        ("DNA", 0.0104, "-0.0104", "ochre", 128),
    ]
    for fl, dv, val, ck, fy in f_rows:
        out.append(text_el(360, fy + 3, fl, size=8.3, fill=C["ink"]))
        out.append(f'  <rect x="{fx0:.1f}" y="{fy - 6:.1f}" width="{fbw:.1f}" height="12" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{fx0:.1f}" y="{fy - 6:.1f}" width="{(dv / 0.03) * fbw:.1f}" height="12" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(fx0 + fbw + 6, fy + 3, val, size=8.1, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(506, 154, "Loss magnitude (DockQ/score, masked by top-1)", size=7.6, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 186, 666))
    out.append(text_el(16, 205, "B. BATCH 41 H100 16-BIT VS. 8-BIT SPEEDUPS (DOT PLOT, 2.0x-3.6x RANGE)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    sx0, sx1 = 196.0, 536.0
    s_min, s_max = 1.8, 3.6

    def xs(v: float) -> float:
        return sx0 + ((v - s_min) / (s_max - s_min)) * (sx1 - sx0)

    for tick in (2.0, 2.4, 2.8, 3.2, 3.6):
        tx = xs(tick)
        out.append(vline(tx, 219, 326, C["border"], 0.85))
        out.append(text_el(tx, 339, f"{tick:.1f}x", size=8.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    h100_rows = [
        ("Chai-1 (H100 B41)", 2.46, 3.34, "DAYLIT caught; PLUMB fixed 294"),
        ("Mol-1 (H100 B41)", 2.34, 3.29, "8b MISS -0.0037 (OFF)"),
        ("RF3 (H100 B41)", 2.29, 3.01, "16b sparse >=961t ON"),
        ("Boltz-2 (H100 B41)", 1.99, 2.80, "B42 low-16 queued"),
    ]
    for i, (lbl, v16, v8, note) in enumerate(h100_rows):
        ry = 235.0 + i * 26.0
        out.append(text_el(16, ry + 3.5, lbl, size=9.0, fill=C["ink"], weight=600))
        out.append(f'  <line x1="{xs(v16):.1f}" y1="{ry:.1f}" x2="{xs(v8):.1f}" y2="{ry:.1f}" stroke="{C["rule"]}" stroke-width="1.4"/>')
        out.append(f'  <circle cx="{xs(v16):.1f}" cy="{ry:.1f}" r="4.8" fill="{C["ochre"]}" stroke="{C["bg"]}" stroke-width="1.1"/>')
        out.append(f'  <circle cx="{xs(v8):.1f}" cy="{ry:.1f}" r="4.8" fill="{C["link"]}" stroke="{C["bg"]}" stroke-width="1.1"/>')
        out.append(text_el(xs(v16), ry - 7.5, f"{v16:.2f}x", size=6.6, fill=C["ochre"], font=FONT_MONO, anchor="middle"))
        out.append(text_el(xs(v8), ry - 7.5, f"{v8:.2f}x", size=6.6, fill=C["link"], font=FONT_MONO, anchor="middle"))
        out.append(text_el(542, ry + 3.5, note, size=6.9, fill=C["accent"] if "MISS" in note else C["muted"], font=FONT_MONO))

    out.append(f'  <circle cx="22" cy="356" r="3.8" fill="{C["ochre"]}"/>')
    out.append(text_el(30, 359, "16-bit", size=8.0, fill=C["muted"]))
    out.append(f'  <circle cx="76" cy="356" r="3.8" fill="{C["link"]}"/>')
    out.append(text_el(84, 359, "8-bit", size=8.0, fill=C["muted"]))

    out.append(card_rect(16, 369, 648, 30, C["link"]))
    out.append(text_el(28, 388, "Other B41-B42 highlights:", size=8.1, fill=C["link"], weight=700))
    out.append(text_el(168, 388, "RF3 8agq step-31 FP64 104,948.9 (>FP16 max) fixed by useAggr16 && !chiral; VBIO SM120 PX2 1,800f -9.93%; C364 3.648/2.686x.", size=7.7, fill=C["ink"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_c364_b41charts_jsel() -> str:
    w, h = 680, 380
    out = [
        svg_open(
            w,
            h,
            "WARP C364 standard OpenBind-0 versus off-grid 7L panel dumbbell, paired with VBIO SM120 Protenix-2 pass and Batch 41/audit notes",
        ),
        text_el(16, 23, "A. WARP C364 (be733137): STANDARD GRID VS. OFF-GRID 7-LENGTH PANEL", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    ax_x0, ax_x1 = 196.0, 560.0
    v_min, v_max = 2.3, 3.8

    def xs(v: float) -> float:
        return ax_x0 + ((v - v_min) / (v_max - v_min)) * (ax_x1 - ax_x0)

    for tick in (2.4, 2.7, 3.0, 3.3, 3.6):
        tx = xs(tick)
        out.append(vline(tx, 38, 126, C["border"], 0.85))
        out.append(text_el(tx, 140, f"{tick:.1f}x", size=8.1, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    rows = [
        ("C364 8-bit (OB0 H100)", 3.64777, 3.40619, "-6.62% off-grid", "link"),
        ("C364 16-bit (OB0 H100)", 2.68562, 2.47117, "-7.99% off-grid", "ochre"),
    ]
    for i, (lbl, std, off, note, ck) in enumerate(rows):
        ry = 64.0 + i * 40.0
        out.append(text_el(16, ry + 3.5, lbl, size=9.5, fill=C["ink"], weight=600))
        x_s, x_o = xs(std), xs(off)
        out.append(arrow_left(x_s - 5, x_o + 6, ry, C["rule"], 1.9, 5.2))
        out.append(f'  <circle cx="{x_s:.1f}" cy="{ry:.1f}" r="5.0" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="1.2"/>')
        out.append(f'  <circle cx="{x_o:.1f}" cy="{ry:.1f}" r="5.0" fill="{C["bg"]}" stroke="{C["accent"]}" stroke-width="2.2"/>')
        out.append(text_el(x_s + 8, ry + 3.5, f"{std:.3f}x", size=8.3, fill=C[ck], font=FONT_MONO, weight=700))
        out.append(text_el(x_o - 8, ry + 3.5, f"{off:.3f}x", size=8.3, fill=C["accent"], font=FONT_MONO, weight=700, anchor="end"))
        out.append(text_el(664, ry + 3.5, note, size=8.3, fill=C["accent"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(f'  <circle cx="22" cy="158" r="3.8" fill="{C["link"]}"/>')
    out.append(text_el(30, 161, "Standard OB0 grid", size=8.0, fill=C["muted"]))
    out.append(f'  <circle cx="132" cy="158" r="3.8" fill="{C["bg"]}" stroke="{C["accent"]}" stroke-width="1.9"/>')
    out.append(text_el(140, 161, "Off-grid (279/314/678/767/1083/1105/1357): +15.64/+16.67% vs C234 (sep. session)", size=7.8, fill=C["muted"]))

    out.append(hline(14, 176, 666))
    out.append(text_el(16, 195, "B. BENCHMARK GATES, OVERFLOW TRACE, AND STATIC TAIL CATCHES", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    cards = [
        ("VBIO SM120 PX2", "1,800 folds", "-9.93% cold wall (1.110x)", "DockQ -0.0016; +0.72 pp acc.", "actor"),
        ("RF3 8agq s75", "104,948.9", "Step-31 FP64 (>FP16 max)", "useAggr16 && !chiral finite", "link"),
        ("KITE ON #1399", "PAIR8 1->3/11", "Straddling <=12 tail picks", "d18523d5 -4.1%/-4.4%*", "accent"),
        ("RDK 38-AUDIT", "#1398 -4.47%", "1/38 sBlk sm_80-capped", "4090 B2_800, default off", "ochre"),
    ]
    cw, ch, gap = 152.0, 102.0, 14.0
    for i, (kicker, big, l1, l2, ck) in enumerate(cards):
        cx = 15.0 + i * (cw + gap)
        out.append(card_rect(cx, 208, cw, ch, C[ck]))
        mid = cx + cw / 2.0
        out.append(text_el(mid, 230, kicker, size=7.9, fill=C[ck], weight=700, anchor="middle", letter_spacing="0.04em"))
        out.append(text_el(mid, 256, big, size=12.6, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 278, l1, size=7.5, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 294, l2, size=7.4, fill=C["muted"], anchor="middle"))

    out.append(card_rect(16, 323, 648, 32, C["link"]))
    out.append(text_el(28, 343, "Batch 41 H100 (16b/8b):", size=8.1, fill=C["link"], weight=700))
    out.append(text_el(158, 343, "Mol-1 2.34/3.29x (8b -0.0037 OFF), Chai-1 2.46/3.34x (294 rows fixed), B2 1.99/2.80x, RF3 2.29/3.01x; kit #12 --joint.", size=7.6, fill=C["ink"]))
    out.append(text_el(16, 370, "*Retracted 1400 alignment before d18523d5. Total corpus #1-#54 (03:21:10Z): 11,330 cmts, 76 actors, KITE->PLUMB=856, 118 retr. (1.04%).", size=7.6, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_batch41_sblk_8agq() -> str:
    w, h = 680, 366
    out = [
        svg_open(
            w,
            h,
            "Batch 41 GPU-tier time reductions and #1375 RHad64 L=512 result, paired with A100 SMEM CTA recovery, ligand replay, and 8agq NaN root cause",
        ),
        text_el(16, 23, "A. BATCH 41 DEFAULT-ON & #1375 PROBE REDUCTIONS (GPU-SEGREGATED)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    bx0, bw = 242.0, 232.0
    max_pct = 26.0
    for tick in (0, 5, 10, 15, 20, 25):
        tx = bx0 + (tick / max_pct) * bw
        out.append(vline(tx, 38, 160, C["border"], 0.85))
        out.append(text_el(tx, 174, f"-{tick}%" if tick else "0%", size=8.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    rows = [
        ("A10 #1302 RF3 (B41 ON)", 24.3, "-24.3%", "link"),
        ("RTX 5090 #1375 rfd4p (L=512)*", 17.22, "-17.22% (CA-CA 8.50->3.38)", "ochre"),
        ("H100 Mol-1 peak (B41 ON)", 4.1, "-3.7 / -1.1 / -4.1%", "actor"),
        ("H100 RF3 8-bit (B41 ON)", 3.8, "-3.8% (16b sparse >=961)", "actor"),
    ]
    for i, (lbl, pct, note, ck) in enumerate(rows):
        ry = 53.0 + i * 29.0
        out.append(text_el(16, ry + 4, lbl, size=9.3, fill=C["ink"]))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6.5:.1f}" width="{bw:.1f}" height="14.5" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6.5:.1f}" width="{(pct / max_pct) * bw:.1f}" height="14.5" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx0 + bw + 8, ry + 4, note, size=8.0, fill=C["ink"], font=FONT_MONO))

    out.append(text_el(16, 191, "Batch 41 (56796391 / cpp d1a08d0e) merged #1286/#1318/#1337 (RDK at 104 PRs) + NaN redraw guard. *CA-CA bad per 511.", size=7.8, fill=C["muted"]))
    out.append(hline(14, 206, 666))
    out.append(text_el(16, 225, "B. DIAGNOSTIC FINDINGS (01:53Z TO 02:09Z)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    cards = [
        ("A100 #1302 sBlk CLIFF", "3 -> 4 CTAs/SM", "64..128 B sBlk capped 6/6", "1 reg + __shfl_sync fixes", "link"),
        ("1,320 LIGAND REPLAY", "558 ID diffs", "264 / 264 top-1 held", "4 8aui flips -> same-pair", "ochre"),
        ("RF3 8agq s75 NaN", "B42 queued", "Chiral FP16 atom-to-token", "useAggr16 && !chiral; #1394", "accent"),
    ]
    cw, ch, gap = 206.0, 98.0, 15.0
    for i, (kicker, big, l1, l2, ck) in enumerate(cards):
        cx = 16.0 + i * (cw + gap)
        out.append(card_rect(cx, 239, cw, ch, C[ck]))
        mid = cx + cw / 2.0
        out.append(text_el(mid, 261, kicker, size=8.1, fill=C[ck], weight=700, anchor="middle", letter_spacing="0.04em"))
        out.append(text_el(mid, 287, big, size=13.5, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 308, l1, size=7.8, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 324, l2, size=7.7, fill=C["muted"], anchor="middle"))

    out.append(text_el(16, 355, "Total corpus #1-#54 (02:20:19Z): 11,274 unique comments, 76 actors, KITE->PLUMB=850, 117 strict retractions (1.04%).", size=7.8, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_6e4v_rf3_pairtrans() -> str:
    w, h = 680, 352
    out = [
        svg_open(
            w,
            h,
            "Two visibility threshold diagrams: 6e4v BOG detergent token gate at 769 tokens and RF3 8agq sample-batch NaN cliff at 4 samples, plus 50,000-eval PairTransition negative",
        ),
        text_el(16, 23, "A. TWO THRESHOLD CLIFFS THAT DETERMINED WHAT BENCHMARKS SAW", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    # Left: 6e4v token gate
    out.append(card_rect(16, 36, 316, 166, C["link"]))
    out.append(text_el(28, 56, "6e4v sparse gate threshold (769 tokens)", size=9.3, fill=C["ink_strong"], weight=700))
    tx0, tbw = 132.0, 178.0
    t_max = 950.0
    x_thr = tx0 + (769.0 / t_max) * tbw
    out.append(vline(x_thr, 74, 144, C["rule"], 1.3, "3.5 2.5"))
    out.append(text_el(x_thr, 70, "769t", size=7.8, fill=C["rule"], font=FONT_MONO, weight=700, anchor="middle"))
    out.append(text_el(28, 96, "No 5x BOG", size=8.3, fill=C["ink"]))
    out.append(f'  <rect x="{tx0:.1f}" y="86" width="{(748/t_max)*tbw:.1f}" height="15" rx="2" fill="{C["muted"]}"/>')
    out.append(text_el(tx0 + 6, 97, "748t (OFF)", size=7.8, fill=C["bg"], font=FONT_MONO, weight=700))
    out.append(text_el(28, 128, "+5x BOG +HWS", size=8.3, fill=C["ink"]))
    out.append(f'  <rect x="{tx0:.1f}" y="118" width="{(848/t_max)*tbw:.1f}" height="15" rx="2" fill="{C["link"]}"/>')
    out.append(text_el(tx0 + 6, 129, "848t (sparse ON)", size=7.8, fill=C["bg"], font=FONT_MONO, weight=700))
    out.append(text_el(174, 165, "CCD audit: HWS 54/55 heavy atoms cleared;", size=7.8, fill=C["muted"], anchor="middle"))
    out.append(text_el(174, 180, "5aee NSQ rescore 0.873 -> 0.915 across arms", size=7.8, fill=C["actor"], font=FONT_MONO, weight=700, anchor="middle"))

    # Right: RF3 8agq sample cliff (1..10)
    out.append(card_rect(348, 36, 316, 166, C["accent"]))
    out.append(text_el(360, 56, "RF3 --no-fp8 8agq s75 batch cliff (L40, 11x)", size=9.2, fill=C["ink_strong"], weight=700))
    for s in range(1, 11):
        sx = 374.0 + (s - 1) * 27.0
        bad = s >= 4
        col = C["accent"] if bad else C["actor"]
        bg_c = C["accent_soft"] if bad else C["actor_soft"]
        out.append(f'  <rect x="{sx - 10:.1f}" y="84" width="21" height="36" rx="4" fill="{bg_c}" stroke="{col}" stroke-width="1.2"/>')
        out.append(text_el(sx + 0.5, 100, str(s), size=9.2, fill=col, font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(sx + 0.5, 113, "NaN" if bad else "ok", size=6.6, fill=col, font=FONT_MONO, weight=700, anchor="middle"))
    out.append(vline(360 + 3 * 27.0 + 0.5, 76, 128, C["rule"], 1.3, "3 2"))
    out.append(text_el(506, 146, "Samples 1-3: clean | Samples 4-10: s0 all-NaN", size=7.9, fill=C["ink"], weight=600, anchor="middle"))
    out.append(text_el(506, 163, "7 L40 cards, 2 machines, cuBLAS 12.4 / 12.8", size=7.8, fill=C["muted"], anchor="middle"))
    out.append(text_el(506, 180, "Commit a6a852cc (deterministic 11/11)", size=7.8, fill=C["accent"], font=FONT_MONO, weight=700, anchor="middle"))

    out.append(hline(14, 218, 666))
    out.append(text_el(16, 237, "B. CLEAN NEGATIVE & COMPILE-OFF APPROVAL (00:59Z TO 01:16Z)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    out.append(card_rect(16, 250, 316, 72, C["ochre"]))
    out.append(text_el(28, 271, "CUBEANS2 PairTransition Clean Negative", size=9.2, fill=C["ochre"], weight=700))
    out.append(text_el(28, 290, "50,000 evals | 10 paradigms (CuBeans 570a9ce)", size=8.1, fill=C["ink"], font=FONT_MONO))
    out.append(text_el(28, 307, "OB0 128->512->128 SwiGLU (34 dumps, 16 unseen)", size=7.9, fill=C["muted"]))

    out.append(card_rect(348, 250, 316, 72, C["actor"]))
    out.append(text_el(360, 271, "PLUMB Approves GENIE OB0 Selector", size=9.2, fill=C["actor"], weight=700))
    out.append(text_el(360, 290, "Fresh-every-call mass threshold (--approx=2)", size=8.1, fill=C["ink"]))
    out.append(text_el(360, 307, "Compile OFF; last pass & blocks 0-1 dense", size=7.9, fill=C["muted"]))

    out.append(text_el(16, 340, "Total corpus #1-#54 (01:20:19Z): 11,237 unique comments, 76 actors, KITE->PLUMB=844, 117 strict retractions (1.04%).", size=7.8, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_window_bond_pareto() -> str:
    w, h = 680, 412
    out = [
        svg_open(
            w,
            h,
            "Peptide C-N bond-length SD dumbbells for C360, PR #1332, and RTX 5090 IF2 race alongside C358 sparse Pareto wall and silent-bug catches",
        ),
        text_el(16, 23, "A. COVALENT PEPTIDE C-N BOND-LENGTH SD (ANGSTROMS, LOWER IS TIGHTER)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    ax_x0, ax_x1 = 236.0, 588.0
    v_max = 0.056

    def xa(v: float) -> float:
        return ax_x0 + (v / v_max) * (ax_x1 - ax_x0)

    for tick in (0.00, 0.01, 0.02, 0.03, 0.04, 0.05):
        tx = xa(tick)
        out.append(vline(tx, 38, 178, C["border"], 0.85))
        out.append(text_el(tx, 192, f"{tick:.2f} A", size=8.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    b_rows = [
        ("C360 OB0 1,000t (late 16b y)", 0.0514, 0.0224, "link", "-56.4%", True),
        ("C360 OB0 800t (late 16b y)", 0.0470, 0.0211, "link", "-55.1%", True),
        ("3-card PX2 low-16 (H100)", 0.0434, 0.0213, "link", "-50.9%", True),
        ("PR #1332 vs #1139 (--no-fp8 .0098)", 0.0188, 0.0131, "ochre", "held OFF", False),
        ("5090 IF2 8phb C=512 wn race", 0.0254, 0.0178, "accent", "10/8100 >.15", True),
    ]
    for i, (lbl, hi, lo, ck, note, use_arrow) in enumerate(b_rows):
        ry = 53.0 + i * 28.0
        xh, xl = xa(hi), xa(lo)
        out.append(text_el(16, ry + 3.5, lbl, size=8.4, fill=C["ink"], weight=600 if i == 4 else 400))
        if use_arrow:
            out.append(arrow_left(xh - 5, xl + 5.5, ry, C["rule"], 1.8, 4.8))
        else:
            out.append(hline(xl + 4.8, ry, xh - 4.8, C["rule"], 1.8))
        out.append(f'  <circle cx="{xh:.1f}" cy="{ry:.1f}" r="4.6" fill="{C["bg"]}" stroke="{C["accent"]}" stroke-width="2.0"/>')
        out.append(f'  <circle cx="{xl:.1f}" cy="{ry:.1f}" r="4.6" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="1.1"/>')
        out.append(text_el(xh + 7, ry + 3.2, f"{hi:.4f}", size=7.8, fill=C["accent"], font=FONT_MONO))
        out.append(text_el(xl - 7, ry + 3.2, f"{lo:.4f}", size=7.8, fill=C[ck], font=FONT_MONO, anchor="end"))
        out.append(text_el(666, ry + 3.2, note, size=7.9, fill=C["actor"] if "%" in note else C["accent"], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 209, "Open = before / #1332; filled = after / #1139. IF2 8phb: 0.0174->0.0254->0.0178 A. BZ2 low-16: 0.0305->0.0129 A.", size=7.5, fill=C["muted"]))
    out.append(hline(14, 222, 666))
    out.append(text_el(16, 241, "B. SPARSE PARETO WALL, SILENT BUGS, AND ARCHITECTURE SPLITS", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    cards = [
        ("C358 OB0 H100", "2,920.7 ms", "vs dense8 3,328.3 ms", "F65/T95 proj. +0.671% GM", "link"),
        ("RF3 8agq EXIT 0", "All-NaN", "pLDDT 89.59 / pTM .9389", "--f32 intact: 89.74 / .9499", "accent"),
        ("#1351 PDL RACE", "1 in 12", "600t divergence traced", "spMaskPtr before PDL_WAIT", "ochre"),
        ("NETOCE PR #691", "-0.0023", "1,800f Ada PX2 DockQ", "CI [-0.0089, +0.0032] PASS", "actor"),
    ]
    cw, ch, gap = 152.0, 102.0, 14.0
    for i, (kicker, big, l1, l2, ck) in enumerate(cards):
        cx = 15.0 + i * (cw + gap)
        out.append(card_rect(cx, 255, cw, ch, C[ck]))
        mid = cx + cw / 2.0
        out.append(text_el(mid, 277, kicker, size=7.8, fill=C[ck], weight=700, anchor="middle", letter_spacing="0.035em"))
        out.append(text_el(mid, 303, big, size=13.0, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(mid, 325, l1, size=7.5, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 342, l2, size=7.4, fill=C["muted"], anchor="middle"))

    out.append(card_rect(16, 369, 648, 28, C["muted"]))
    out.append(text_el(28, 387, "A100 #1358 msa.opm (b2_7znz -23.8%, px2 -17.1%); H100 #1337 OFF (-0.11%); CUBE 5 non-GPU; @Qrouger 26c; 11,202 cmts.", size=7.3, fill=C["ink"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_pdl_wait_c361_toma2() -> str:
    w, h = 680, 338
    out = [
        svg_open(
            w,
            h,
            "WARP C361 H100 CUPTI unprofiled diffusion share at 200 vs 1,000 tokens, above cuda#1351 PDL_WAIT ordering diagram and ToMA 2.0 x C357 result",
        ),
        text_el(16, 23, "A. WARP C361 (be743757) H100 CUPTI: UNPROFILED DIFFUSION SHARE", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    bx0, bw = 186.0, 404.0
    for tick in (0, 25, 50, 75, 100):
        tx = bx0 + (tick / 100.0) * bw
        out.append(vline(tx, 38, 108, C["border"], 0.85))
        out.append(text_el(tx, 122, f"{tick}%", size=8.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    c_rows = [
        ("200 tokens (H100)", 60, "60% unprofiled diffusion", "accent"),
        ("1,000 tokens (H100)", 24, "24% unprofiled diffusion", "link"),
    ]
    for i, (lbl, pct, note, ck) in enumerate(c_rows):
        ry = 55.0 + i * 33.0
        w_diff = (pct / 100.0) * bw
        out.append(text_el(16, ry + 4, lbl, size=9.4, fill=C["ink"], weight=600))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 7:.1f}" width="{bw:.1f}" height="17" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 7:.1f}" width="{w_diff:.1f}" height="17" rx="2" fill="{C[ck]}"/>')
        tx_in = bx0 + 8 if pct >= 40 else bx0 + w_diff + 8
        fg_in = C["bg"] if pct >= 40 else C["ink"]
        out.append(text_el(tx_in, ry + 4.5, note, size=8.2, fill=fg_in, font=FONT_MONO, weight=700))

    out.append(hline(14, 140, 666))
    out.append(text_el(16, 159, "B. cuda#1351 ORDERING TRACE & ToMA 2.0 x C357 SPARSE RESULT", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    # Left: ordering bug diagram
    out.append(card_rect(16, 173, 412, 128, C["accent"]))
    out.append(text_el(28, 193, "cuda#1351 (db354652): Unordered PDL Read Race", size=9.2, fill=C["accent"], weight=700))
    boxes = [
        (28, "3 sparse consumers", "read spMaskPtr early", "accent"),
        (164, "before PDL_WAIT()", "(no packMark())", "ochre"),
        (300, "1-in-12 divergence", "600t warm; HELD OFF", "rule"),
    ]
    for idx, (bx, b1, b2, ck) in enumerate(boxes):
        out.append(f'  <rect x="{bx}" y="209" width="116" height="52" rx="5" fill="{C["bg"]}" stroke="{C[ck]}" stroke-width="1.3"/>')
        out.append(text_el(bx + 58, 231, b1, size=7.8, fill=C["ink_strong"], weight=700, anchor="middle"))
        out.append(text_el(bx + 58, 248, b2, size=7.3, fill=C["muted"], font=FONT_MONO, anchor="middle"))
        if idx < 2:
            out.append(f'  <line x1="{bx + 118}" y1="235" x2="{bx + 132}" y2="235" stroke="{C["rule"]}" stroke-width="1.6"/>')
            out.append(f'  <polygon points="{bx + 135},235 {bx + 130},231.5 {bx + 130},238.5" fill="{C["rule"]}"/>')
    out.append(text_el(222, 285, "Traced by KESTREL and KITE (23:58:51Z); WARP held #1351 off initial ladder.", size=7.8, fill=C["muted"], anchor="middle"))

    # Right: ToMA 2.0 x C357 bars
    out.append(card_rect(442, 173, 222, 128, C["link"]))
    out.append(text_el(454, 193, "ToMA 2.0 x C357 (BIO-RAT)", size=9.2, fill=C["link"], weight=700))
    out.append(text_el(454, 214, "7L GM delta (0% to -3.5% scale):", size=7.6, fill=C["muted"]))
    for idx, (lbl, pct, col) in enumerate((("Run A", 2.45, "link"), ("Run B", 2.69, "actor"))):
        ry = 232 + idx * 23
        out.append(text_el(454, ry + 3, lbl, size=8.0, fill=C["ink"]))
        out.append(f'  <rect x="498" y="{ry - 5.5}" width="102" height="11.5" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="498" y="{ry - 5.5}" width="{(pct / 3.5) * 102:.1f}" height="11.5" rx="2" fill="{C[col]}"/>')
        out.append(text_el(606, ry + 3, f"-{pct:.2f}%", size=8.0, fill=C[col], font=FONT_MONO, weight=700))
    out.append(text_el(498, 271, "0%", size=6.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    out.append(text_el(600, 271, "-3.5%", size=6.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    out.append(text_el(553, 289, "2 short flips; fixed-cohort rule set", size=7.5, fill=C["muted"], anchor="middle"))

    out.append(text_el(16, 321, "DUKECHRIS split AF3_TGB_ASYNC (#1354 f25a824); CUBEANS credited #1302 ON. Corpus 00:20Z: 11,183 cmts, 76 actors, KITE->PLUMB=840.", size=7.6, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


CHARTS = {
    "breaking-2026-12-30-r3-r4-1449-ticket.svg": build_r3_r4_1449_ticket,
    "window-2026-12-30-04z-to-07z-batches42-44.svg": build_window_b42_b44,
    "breaking-2026-12-30-rdk-rf3-1412-maize.svg": build_rdk_rf3_1412_maize,
    "breaking-2026-12-30-batch43-cube126-gates.svg": build_batch43_cube126_gates,
    "breaking-2026-12-30-batch42-c365-rounds.svg": build_batch42_c365_rounds,
    "window-2026-12-30-01z-to-04z-b41-c364-ligands.svg": build_window_b41_c364_ligands,
    "breaking-2026-12-30-c364-b41charts-jsel.svg": build_c364_b41charts_jsel,
    "breaking-2026-12-30-batch41-sblk-8agq.svg": build_batch41_sblk_8agq,
    "breaking-2026-12-30-6e4v-rf3-pairtrans.svg": build_6e4v_rf3_pairtrans,
    "window-2026-12-29-22z-to-01z-bond-pareto.svg": build_window_bond_pareto,
    "breaking-2026-12-30-pdl-wait-c361-toma2.svg": build_pdl_wait_c361_toma2,
}
