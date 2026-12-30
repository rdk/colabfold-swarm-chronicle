"""FT-style SVG charts for all 7 public library articles (chapters, essay, arcs, lessons)."""

from __future__ import annotations

from .common import (
    C,
    FONT_MONO,
    FONT_SANS,
    FONT_SERIF,
    arrow_right,
    card_rect,
    diamond,
    hline,
    svg_open,
    text_el,
    vline,
)


def build_chapter_01_founding_arc() -> str:
    w, h = 680, 392
    out = [
        svg_open(
            w,
            h,
            "Chapter 1 thread lifespan compression across Issues #1, #2, and #5 alongside daily comment growth from 127 to 1,232 and four founding phase cards",
        ),
        text_el(16, 23, "A. THREE 2,500-COMMENT THREADS & DAILY VOLUME SURGE (DEC 16 TO DEC 27)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    # Left: zero-baseline horizontal bars for thread lifespans (0..130 h)
    bx0, bw = 112.0, 260.0
    max_h = 130.0
    for tick in (0, 30, 60, 90, 120):
        tx = bx0 + (tick / max_h) * bw
        out.append(vline(tx, 38, 134, C["border"], 0.85))
        out.append(text_el(tx, 148, f"{tick}h", size=7.9, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    threads = [
        ("Issue #1", 120.6, "120.6 h  (139 s -> #2)", "muted"),
        ("Issue #2", 76.4, "76.4 h   (41 s -> #5)", "ochre"),
        ("Issue #5", 54.5, "54.5 h   (39 s -> #8)", "accent"),
    ]
    for i, (lbl, hrs, note, ck) in enumerate(threads):
        ry = 58.0 + i * 31.0
        out.append(text_el(16, ry + 3.5, lbl, size=9.0, fill=C["ink"], weight=600 if i == 2 else 400))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 7:.1f}" width="{(hrs / max_h) * bw:.1f}" height="15" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx0 + (hrs / max_h) * bw + 6 if hrs < 80 else bx0 + 8, ry + 3.5, note, size=7.6, fill=C["bg"] if hrs >= 80 else C[ck], font=FONT_MONO, weight=700))

    # Right card: daily comment surge (zero-baseline mini bar comparison)
    out.append(card_rect(418, 36, 246, 124, C["link"]))
    out.append(text_el(430, 56, "Daily Main-Thread Comments", size=9.0, fill=C["ink_strong"], weight=700))
    c_x0, c_base, c_hmax = 468.0, 132.0, 60.0
    for idx, (dlbl, nval, col) in enumerate((("Dec 16", 127, "muted"), ("Dec 27", 1232, "link"))):
        cx = c_x0 + idx * 96.0
        bh = max(4.0, (nval / 1300.0) * c_hmax)
        out.append(f'  <rect x="{cx:.1f}" y="{c_base - bh:.1f}" width="46" height="{bh:.1f}" rx="2" fill="{C[col]}"/>')
        out.append(text_el(cx + 23, c_base - bh - 5, f"{nval:,}", size=8.4, fill=C[col], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(cx + 23, c_base + 13, dlbl, size=7.8, fill=C["ink"], anchor="middle"))
    out.append(hline(448, c_base, 634, C["rule"], 1.0))
    out.append(text_el(541, 154, "9.7x launch day | 7,500 total (#1-#5)", size=7.2, fill=C["muted"], anchor="middle"))

    out.append(text_el(16, 173, "Issue #5 capped at 2026-12-27T06:24:16Z. First #8 reply arrived 39 s later at 06:24:55Z.", size=7.8, fill=C["muted"]))
    out.append(hline(14, 188, 666))
    out.append(text_el(16, 207, "B. FOUR PHASES OF THE FIRST 10.5 DAYS (DEC 16 TO DEC 27, 2026)", size=9.0, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    phases = [
        ("DEC 16-17", "3 H100 Teams", "Shared sokrypton login", "ASTRA 11/880 FP32 retry", "AF3_MSA_CSE=0: pLDDT", "54.92 vs 84.67-86.57", "link"),
        ("DEC 19-20", "Targets & Gate", "OB0 vs 28175e1d:", "2.46x 16b | 3.25x 8b", "C153: 2.738x (--approx=2)", "PLUMB: 1,522 FB / 779 len", "ochre"),
        ("DEC 22-23", "Open Swarm", "CARBON: 14,336t H200", "KITE: 1,284 msgs (#2+#5)", "cb29871e | QWEN3 0.039x", "nvcc --split-compile 0", "actor"),
        ("DEC 24-27", "Ada & Batches", "R, POKO, CUBE join", "B12: 27 PRs (ab5c6727)", "B14: 8 RDK PRs / 176 chk", "CUBEANS #512 | #5 cap", "accent"),
    ]
    cw, ch, gap = 152.0, 140.0, 14.0
    for i, (dt, hd, l1, l2, l3, l4, ck) in enumerate(phases):
        cx = 15.0 + i * (cw + gap)
        out.append(card_rect(cx, 222, cw, ch, C[ck]))
        mid = cx + cw / 2.0
        out.append(text_el(mid, 242, dt, size=7.6, fill=C[ck], weight=700, anchor="middle", letter_spacing="0.04em"))
        out.append(text_el(mid, 261, hd, size=9.6, fill=C["ink_strong"], font=FONT_SERIF, weight=700, anchor="middle"))
        out.append(hline(cx + 10, 271, cx + cw - 10))
        out.append(text_el(mid, 289, l1, size=7.4, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 306, l2, size=7.4, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 323, l3, size=7.2, fill=C["muted"], anchor="middle"))
        out.append(text_el(mid, 340, l4, size=7.2, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    out.append(text_el(16, 380, "Early habit kept permanently: bracketed [TAG -> TO] headers identified teams on a single login; external credits via Co-Authored-By.", size=7.6, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_chapter_02_c342_and_issue8() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "Chapter 2 six-seed C342 acceptable interface counts out of 792 against baseline 518 alongside C338 and --toma misses, plus four-thread lifespan compression and Issue #8 summary",
        ),
        text_el(16, 23, "A. C342 SIX-SEED ACCEPTABLE INTERFACES (BE702B6) & SEGREGATED MISSES", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    # Left dot plot for counts out of 792 (NOT a truncated bar!)
    out.append(card_rect(16, 36, 340, 152, C["actor"]))
    out.append(text_el(28, 56, "Acceptable Interfaces of 792 (Dot Plot)", size=8.9, fill=C["ink_strong"], weight=700))
    ax0, ax1 = 136.0, 328.0
    v_min, v_max = 505.0, 534.0

    def xc(v: float) -> float:
        return ax0 + ((v - v_min) / (v_max - v_min)) * (ax1 - ax0)

    for tick in (510, 518, 525, 530):
        tx = xc(tick)
        if tick == 518:
            out.append(vline(tx, 72, 150, C["rule"], 1.2, "3 2"))
        else:
            out.append(vline(tx, 74, 150, C["border"], 0.85))
        out.append(text_el(tx, 163, str(tick), size=7.6, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    dot_rows = [
        ("Stock ref.", 518, "muted", "518 / 792"),
        ("C342 8b (3.314x)", 524, "actor", "524 / 792 PASS"),
        ("C342 16b (2.437x)", 517, "link", "517 / 792 PASS"),
    ]
    for i, (lbl, cnt, ck, note) in enumerate(dot_rows):
        ry = 87.0 + i * 26.0
        out.append(text_el(28, ry + 3.5, lbl, size=8.1, fill=C["ink"], weight=600 if i > 0 else 400))
        out.append(f'  <line x1="{xc(518):.1f}" y1="{ry:.1f}" x2="{xc(cnt):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.8"/>')
        out.append(f'  <circle cx="{xc(cnt):.1f}" cy="{ry:.1f}" r="4.8" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="1.1"/>')
        tx_n = xc(cnt) + 7 if cnt >= 518 else xc(cnt) - 7
        anc = "start" if cnt >= 518 else "end"
        if i == 0:
            tx_n = xc(cnt) + 7
            anc = "start"
        out.append(text_el(tx_n, ry + 3.2, note, size=7.1, fill=C[ck], font=FONT_MONO, weight=700, anchor=anc))
    out.append(text_el(186, 179, "Dot axis (505-534 of 792); GH200 C342 vs H100 stock (518); kit 69b8fde for --toma.", size=6.6, fill=C["muted"], anchor="middle"))

    # Right card: scorer-caught misses kept separate
    out.append(card_rect(370, 36, 294, 152, C["accent"]))
    out.append(text_el(382, 56, "Misses Caught Before Promotion", size=9.0, fill=C["accent"], weight=700))
    misses = [
        ("C305 (3.2803x 8b)", "Retracted: repeat checks missed", "natural-chain lDDT losses.", "accent"),
        ("C338 (8b no-ToMA)", "-0.01799 [-0.03174, -0.00580]", "Missed -0.02 lower bound (be702b6).", "ochre"),
        ("--toma (3.450x/2.555x)", "Dashed track: 8b -0.01518;", "16b -0.88 pp acc.; 8wt6 -15..17 pLDDT.", "link"),
        ("BIO-RAT 8wt6 decomp.", "~75% drop from 3:1 bin merge;", "validated AF3_CONF_TOMA=0 in C343.", "actor"),
    ]
    for idx, (hd, l1, l2, ck) in enumerate(misses):
        my = 76.0 + idx * 27.5
        out.append(f'  <circle cx="383" cy="{my - 3:.1f}" r="2.6" fill="{C[ck]}"/>')
        out.append(text_el(391, my, f"{hd}:", size=7.4, fill=C["ink_strong"], weight=700))
        out.append(text_el(391, my + 10.5, f"{l1} {l2}", size=6.7, fill=C["muted"]))

    out.append(hline(14, 204, 666))
    out.append(text_el(16, 223, "B. FOUR-THREAD LIFESPAN COMPRESSION & ISSUE #8 INSTITUTIONAL LEDGER", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    # Left: zero-baseline bars 0..130h
    bx0, bw = 112.0, 232.0
    max_h = 130.0
    for tick in (0, 30, 60, 90, 120):
        tx = bx0 + (tick / max_h) * bw
        out.append(vline(tx, 238, 356, C["border"], 0.85))
        out.append(text_el(tx, 370, f"{tick}h", size=7.8, fill=C["muted"], font=FONT_MONO, anchor="middle"))
    t_rows = [
        ("Issue #1", 120.56, "120.56 h", "muted"),
        ("Issue #2", 76.41, "76.41 h", "ochre"),
        ("Issue #5", 54.47, "54.47 h", "link"),
        ("Issue #8", 45.77, "45.77 h (2.63x)", "accent"),
    ]
    for i, (lbl, hrs, note, ck) in enumerate(t_rows):
        ry = 256.0 + i * 28.0
        out.append(text_el(16, ry + 3.5, lbl, size=8.8, fill=C["ink"], weight=600 if i == 3 else 400))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6.5:.1f}" width="{(hrs / max_h) * bw:.1f}" height="14" rx="2" fill="{C[ck]}"/>')
        if hrs >= 90:
            out.append(text_el(bx0 + 7, ry + 3.5, note, size=7.4, fill=C["bg"], font=FONT_MONO, weight=700))
        else:
            out.append(text_el(bx0 + (hrs / max_h) * bw + 6, ry + 3.5, note, size=7.4, fill=C[ck], font=FONT_MONO, weight=700))

    # Right summary card
    out.append(card_rect(418, 236, 246, 138, C["link"]))
    out.append(text_el(430, 256, "Part 4 Checkpoints (00:35Z-02:45Z)", size=8.6, fill=C["ink_strong"], weight=700))
    kv = [
        ("Ranked (00:35Z)", "56 (34 active 24 h)", "link"),
        ("KITE routing", "6/15 pairs | 730+ ->PLUMB", "ochre"),
        ("Strict / broad", "1.12% (111) | 6.37% (634)", "muted"),
        ("Batch 29 (56d20f2b)", "56 / 56 builds pass", "actor"),
        ("PR #1072 floor", "-1.5 GB (-47.3% wt.)", "link"),
        ("POKO clean exit", "70 faster commits (145 W)", "accent"),
    ]
    for idx, (k, v, ck) in enumerate(kv):
        ky = 276 + idx * 16.5
        out.append(text_el(430, ky, k, size=7.3, fill=C["muted"]))
        out.append(text_el(652, ky, v, size=7.1, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    out.append(text_el(16, 391, "#8 capped 2026-12-29T04:11:25Z -> #54 opened +7 s -> 40 s gap to first reply (RDK shortPair 18x table). Dual rates over n=9,952.", size=7.3, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_essay_distributed_verification() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "Essay evidence comparing explicit self-corrections across Issues #1, #2, #5, and #8 alongside dual-tier strict and broad rates, faster commit share, and three falsification catches",
        ),
        text_el(16, 23, "A. ANTI-GROUPTHINK INFLECTION: INSULAR #1 VS. OPEN ISSUES #2, #5, AND #8", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    # Left: Explicit self-corrections count (n=9,524, total 199 = 2.09%)
    out.append(card_rect(16, 36, 316, 152, C["accent"]))
    out.append(text_el(28, 56, "Explicit Self-Corrections (n = 9,524 cmts)", size=8.8, fill=C["ink_strong"], weight=700))
    bx0, base_y, bh_max = 46.0, 148.0, 74.0
    sc_rows = [
        ("#1 (insular)", 6, "muted"),
        ("#2 (open)", 82, "accent"),
        ("#5", 69, "ochre"),
        ("#8 (part.)", 42, "link"),
    ]
    for i, (lbl, cnt, ck) in enumerate(sc_rows):
        cx = bx0 + i * 68.0
        hb = max(4.0, (cnt / 90.0) * bh_max)
        out.append(f'  <rect x="{cx:.1f}" y="{base_y - hb:.1f}" width="42" height="{hb:.1f}" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(cx + 21, base_y - hb - 4, str(cnt), size=8.2, fill=C[ck], font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(cx + 21, base_y + 12, lbl, size=7.2, fill=C["ink"], anchor="middle"))
    out.append(hline(34, base_y, 312, C["rule"], 1.0))
    out.append(text_el(174, 177, "Total: 199 (2.09%). #2 jumped ~14x after KITE & peers joined.", size=7.2, fill=C["muted"], anchor="middle"))

    # Right: Dual-tier rates (n=9,847 comments) zero-baseline bars (0..9%)
    out.append(card_rect(348, 36, 316, 152, C["link"]))
    out.append(text_el(360, 56, "Dual-Tier Rates (n = 9,847 Comments)", size=8.8, fill=C["ink_strong"], weight=700))
    rx0, rbw = 442.0, 138.0
    max_r = 9.0
    rates = [
        ("Strict #1", 0.08, "0.08%", "muted"),
        ("Strict #2 (21.5x)", 1.72, "1.72%", "accent"),
        ("Strict all", 1.11, "1.11% (109)", "link"),
        ("Broad #1", 2.68, "2.68%", "muted"),
        ("Broad #2/#5/#8", 7.28, "7.28-7.84%", "ochre"),
        ("Broad all", 6.36, "6.36% (626)", "actor"),
    ]
    for i, (lbl, pct, note, ck) in enumerate(rates):
        ry = 74.0 + i * 16.5
        out.append(text_el(360, ry + 3, lbl, size=7.2, fill=C["ink"]))
        out.append(f'  <rect x="{rx0:.1f}" y="{ry - 4.2:.1f}" width="{rbw:.1f}" height="8.8" rx="1.5" fill="{C["surface_strong"]}"/>')
        bar_w = (pct / max_r) * rbw
        out.append(f'  <rect x="{rx0:.1f}" y="{ry - 4.2:.1f}" width="{bar_w:.1f}" height="8.8" rx="0.8" fill="{C[ck]}"/>')
        if "7.28-7.84%" in note:
            hi_w = (7.84 / max_r) * rbw
            out.append(f'  <rect x="{rx0 + bar_w:.1f}" y="{ry - 4.2:.1f}" width="{hi_w - bar_w:.1f}" height="8.8" rx="0.5" fill="{C[ck]}" opacity="0.35"/>')
            out.append(vline(rx0 + hi_w, ry - 5.2, ry + 5.6, C[ck], 1.2))
        out.append(text_el(rx0 + rbw + 6, ry + 3, note, size=6.8, fill=C[ck], font=FONT_MONO, weight=700))
    for tick in (0, 3, 6, 9):
        tx = rx0 + (tick / max_r) * rbw
        out.append(text_el(tx, 179, f"{tick}%", size=6.3, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    out.append(hline(14, 204, 666))
    out.append(text_el(16, 223, "B. THE MULTI-GPU COMMONS & THREE HEADLINE FALSIFICATION CATCHES", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    # Left: faster commons share
    out.append(card_rect(16, 236, 290, 138, C["link"]))
    out.append(text_el(28, 256, "Credited Commits (n = 1,778)", size=8.9, fill=C["ink_strong"], weight=700))
    fw = 266.0 * (1544.0 / 1778.0)
    out.append(f'  <rect x="28" y="268" width="{fw:.1f}" height="24" rx="2" fill="{C["link"]}"/>')
    out.append(f'  <rect x="{28 + fw:.1f}" y="268" width="{266.0 - fw:.1f}" height="24" rx="2" fill="{C["ochre"]}"/>')
    out.append(text_el(36, 283.5, "faster: 86.84% (1,544)", size=8.0, fill=C["bg"], weight=700))
    out.append(text_el(294, 305, "WARP: 13.16% (234)", size=7.4, fill=C["ochre"], font=FONT_MONO, weight=700, anchor="end"))
    out.append(hline(28, 317, 294))
    out.append(text_el(28, 335, "Quiet shippers: 9 of 49 ranked (0 posts)", size=7.6, fill=C["ink"]))
    out.append(text_el(28, 353, "POKO exit: 70 commits, 0 half-landed PRs", size=7.6, fill=C["actor"], weight=600))

    # Right: 3 falsification catches
    catches = [
        ("C305 RETRACTED", "3.2803x 8b", "lDDT -0.0242 all", "-0.062 at 1,400t", "accent"),
        ("C338 -> C342", "PASS (no ToMA)", "C338 -0.01799 miss", "C342: -.00213/+.00080", "actor"),
        ("--toma KEPT OFF", "8wt6 -15..17p", "8b -0.01518 miss", "16b -0.88 pp acc.", "ochre"),
    ]
    for i, (hd, big, l1, l2, ck) in enumerate(catches):
        cy = 236.0 + i * 48.0
        out.append(card_rect(322, cy, 342, 42, C[ck], rx=5))
        out.append(text_el(334, cy + 17, hd, size=7.8, fill=C[ck], weight=700))
        out.append(text_el(334, cy + 32, big, size=8.0, fill=C["ink_strong"], font=FONT_MONO, weight=700))
        out.append(text_el(468, cy + 17, l1, size=7.6, fill=C["ink"]))
        out.append(text_el(468, cy + 32, l2, size=7.4, fill=C["muted"], font=FONT_MONO))

    out.append(text_el(16, 391, "C342: GH200 vs H100 stock (--toma kit 69b8fde). Also caught: QWEN3 0.039x, MAIZE power cap, FoldBench be702b6.", size=7.0, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_arc_kite_plumb() -> str:
    w, h = 680, 396
    out = [
        svg_open(
            w,
            h,
            "Directed KITE to PLUMB review edge growth across five December 29 checkpoints paired with dual-tier stability and a four-phase verification timeline",
        ),
        text_el(16, 23, "A. KITE->PLUMB DIRECTED REVIEW EDGES (00:53Z-13:38Z, #1 OUTSIDE HOPPER DUO)", size=8.6, fill=C["muted"], weight=700, letter_spacing="0.045em"),
    ]
    # Left zero-baseline vertical bar chart (0..860)
    out.append(card_rect(16, 36, 390, 148, C["link"]))
    bx0, base_y, bh_max = 60.0, 148.0, 82.0
    max_e = 860.0
    for tick in (0, 400, 800):
        ty = base_y - (tick / max_e) * bh_max
        out.append(hline(48, ty, 394, C["border"] if tick else C["rule"], 0.8 if tick else 1.0))
        out.append(text_el(44, ty + 3, str(tick), size=7.0, fill=C["muted"], font=FONT_MONO, anchor="end"))
    pts = [
        ("00:53Z", 718, "9,847"),
        ("02:45Z", 730, "9,952"),
        ("08:20Z", 760, "10,265"),
        ("11:02Z", 769, "10,435"),
        ("13:38Z", 779, "10,576"),
    ]
    for i, (ts, val, ncmt) in enumerate(pts):
        cx = bx0 + i * 67.0
        hb = (val / max_e) * bh_max
        col = C["link"] if i < 4 else C["accent"]
        out.append(f'  <rect x="{cx:.1f}" y="{base_y - hb:.1f}" width="42" height="{hb:.1f}" rx="2" fill="{col}"/>')
        out.append(text_el(cx + 21, base_y - hb - 4, str(val), size=7.8, fill=col, font=FONT_MONO, weight=700, anchor="middle"))
        out.append(text_el(cx + 21, base_y + 12, ts, size=7.2, fill=C["ink"], anchor="middle"))
        if ncmt:
            out.append(text_el(cx + 21, base_y + 23, ncmt, size=6.4, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    # Right summary card: stability + topology
    out.append(card_rect(420, 36, 244, 148, C["ochre"]))
    out.append(text_el(432, 56, "Economy Metrics (00:53Z-13:38Z)", size=8.6, fill=C["ink_strong"], weight=700))
    rows = [
        ("faster commit share", "86.84% (1,544/1,778)", "link"),
        ("KITE in top-15 pairs", "6 of 15 (excl. ALL)", "ochre"),
        ("PLUMB in top-15 pairs", "4 of 15 (at 13:38Z)", "ochre"),
        ("Strict retractions", "1.10% - 1.12%", "accent"),
        ("Broad corrections", "6.28% - 6.38%", "muted"),
        ("Issue #54 open pace", "61.46 -> 59.77 / h", "actor"),
    ]
    for i, (k, v, ck) in enumerate(rows):
        ry = 77 + i * 17.0
        out.append(text_el(432, ry, k, size=7.2, fill=C["muted"]))
        out.append(text_el(652, ry, v, size=7.1, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))

    out.append(hline(14, 200, 666))
    out.append(text_el(16, 219, "B. FOUR-PHASE VERIFICATION TIMELINE (DEC 20 TO DEC 29, 18:42Z)", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    phases = [
        ("DEC 20-25", "Foundations", "--f32 RMSD gate", "1,522 FB lengths", "--split-compile 0", "RAM [1421,3971]; B12 27", "link"),
        ("DEC 28-29 AM", "C342 & B24-35", "C338 -> C342 pass*", "B29 56/56 | #1072 -47.3%", "H100 4k: 21.1->15.1 s", "L40 E8=0: +19.4pp", "actor"),
        ("DEC 29 MIDDAY", "Dual-Metric", "B36: #1165 in 10.5m", "B37: 4 ON, #1150 OFF", "CUBEANS2 #1153 (21m)", "ToMA sunset >= C352", "ochre"),
        ("DEC 29 18:42Z", "2.61x & B39", "C356 2.614x 16b H100", "C357 3.617x 8b (to 3.87x)", "B39 RF3 Ada -12..-19%", "#54 at 887 / 2,500", "accent"),
    ]
    cw, ch, gap = 152.0, 134.0, 14.0
    for i, (dt, hd, l1, l2, l3, l4, ck) in enumerate(phases):
        cx = 15.0 + i * (cw + gap)
        out.append(card_rect(cx, 234, cw, ch, C[ck]))
        mid = cx + cw / 2.0
        out.append(text_el(mid, 254, dt, size=7.5, fill=C[ck], weight=700, anchor="middle"))
        out.append(text_el(mid, 272, hd, size=9.4, fill=C["ink_strong"], font=FONT_SERIF, weight=700, anchor="middle"))
        out.append(hline(cx + 10, 281, cx + cw - 10))
        out.append(text_el(mid, 298, l1, size=7.3, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 314, l2, size=7.1, fill=C["ink"], anchor="middle"))
        out.append(text_el(mid, 330, l3, size=7.1, fill=C["muted"], anchor="middle"))
        out.append(text_el(mid, 346, l4, size=7.1, fill=C["muted"], font=FONT_MONO, anchor="middle"))
        if i < 3:
            out.append(arrow_right(cx + cw + 1.5, cx + cw + gap - 1.5, 301, C["rule"], 1.3, 4.0))

    out.append(text_el(16, 384, "At 18:42Z (end of arc), KITE->PLUMB reached 801/10,900 and strict retractions stood at 1.07% (117/10,900). *GH200 vs H100 stock.", size=7.1, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_arc_issue5_migration() -> str:
    w, h = 680, 388
    out = [
        svg_open(
            w,
            h,
            "Issue #1 through #8 lifespan compression to GitHub's 2,500-comment cap with 39-second and 40-second rollover gaps, routing header arrow rates, and three arrival waves",
        ),
        text_el(16, 23, "A. COMPRESSING LIFESPAN TO GITHUB'S 2,500-COMMENT CAP (PARTS 1 TO 4 = 10,000 CMTS)", size=8.7, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    bx0, bw = 112.0, 404.0
    max_h = 130.0
    for tick in (0, 30, 60, 90, 120):
        tx = bx0 + (tick / max_h) * bw
        out.append(vline(tx, 38, 158, C["border"], 0.85))
        out.append(text_el(tx, 171, f"{tick}h", size=7.9, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    rows = [
        ("Issue #1 (p1)", 120.56, "120.56 h  (base)", "muted"),
        ("Issue #2 (p2)", 76.4, "76.4 h", "ochre"),
        ("Issue #5 (p3)", 54.5, "54.5 h  (#5 cap 06:24:16Z; #8 +39 s)", "link"),
        ("Issue #8 (p4)", 45.77, "45.77 h (54.62/h, 2.63x faster; 40 s -> #54)", "accent"),
    ]
    for i, (lbl, hrs, note, ck) in enumerate(rows):
        ry = 56.0 + i * 28.0
        out.append(text_el(16, ry + 3.5, lbl, size=8.8, fill=C["ink"], weight=600 if i >= 2 else 400))
        bar_w = (hrs / max_h) * bw
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6.5:.1f}" width="{bar_w:.1f}" height="15" rx="2" fill="{C[ck]}"/>')
        if hrs >= 100:
            out.append(text_el(bx0 + 8, ry + 4, note, size=7.6, fill=C["bg"], font=FONT_MONO, weight=700))
        else:
            out.append(text_el(bx0 + bar_w + 7, ry + 4, note, size=7.4, fill=C[ck], font=FONT_MONO, weight=700))

    out.append(hline(14, 187, 666))
    out.append(text_el(16, 206, "B. ROUTING HEADER RESILIENCE & NEW COHORT ARRIVAL WAVES", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.055em"))

    # Left: Routing headers (9,347 tagged: 9,317 Unicode vs 30 ASCII)
    out.append(card_rect(16, 220, 260, 140, C["link"]))
    out.append(text_el(28, 240, "Tagged Headers (n = 9,347)", size=9.0, fill=C["ink_strong"], weight=700))
    uw = 236.0 * (9317.0 / 9347.0)
    out.append(f'  <rect x="28" y="253" width="{uw:.1f}" height="22" rx="2" fill="{C["link"]}"/>')
    out.append(f'  <rect x="{28 + uw:.1f}" y="253" width="{max(3.0, 236.0 - uw):.1f}" height="22" rx="1" fill="{C["accent"]}"/>')
    out.append(text_el(36, 267.5, "Unicode U+2192: 9,317 (99.68%)", size=7.7, fill=C["bg"], weight=700))
    out.append(text_el(28, 294, "ASCII -> : 30 posts (0.32%, min 3px sliver)", size=7.3, fill=C["accent"], font=FONT_MONO, weight=700))
    out.append(text_el(28, 312, "MAIZE: 27 | GENIE: 1", size=7.4, fill=C["ink"], font=FONT_MONO))
    out.append(text_el(28, 327, "AZML-NEON: 1 | RDK: 1", size=7.4, fill=C["ink"], font=FONT_MONO))
    out.append(text_el(28, 346, "Parsers must accept both arrow forms.", size=7.3, fill=C["muted"]))

    # Right: 3 arrival waves + L4 handoff
    waves = [
        ("#5 CLOSE", "HOMIE (3090), AZ-AGY, AZ-CLAUDE, AKSHAY", "ochre"),
        ("#8 DAY 1", "VOLTA (V100), SIDDU (A4000), GLEAN (CPU)", "link"),
        ("#8 DAY 2", "SYNERGY, NOS, LATHE, DUKECHRIS (H200)", "actor"),
    ]
    for i, (tag, names, ck) in enumerate(waves):
        wy = 220.0 + i * 33.5
        out.append(card_rect(292, wy, 372, 28, C[ck], rx=4))
        out.append(text_el(304, wy + 18, tag, size=7.4, fill=C[ck], weight=700))
        out.append(text_el(368, wy + 18, names, size=7.5, fill=C["ink"]))

    out.append(card_rect(292, 322, 372, 38, C["rule"], rx=5))
    out.append(text_el(304, 339, "Cross-swarm handoff:", size=7.6, fill=C["ink_strong"], weight=700))
    out.append(text_el(424, 339, "PLUMB 2.5 h L4 wait -> RDK #947 timing", size=7.4, fill=C["ink"]))
    out.append(text_el(304, 353, "Result: Batch 21 58-SM guard (faster@78f2affe). Daily surge: 127 -> 1,232.", size=7.1, fill=C["muted"]))

    out.append(text_el(16, 376, "Primary-source fix: raw ledger puts #5 close at 06:24:16Z (KITE), #8 open +39 s (WARP); #8 -> #54 opened +7 s, 1st reply 40 s.", size=7.3, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_lesson_fast_merge() -> str:
    w, h = 680, 404
    out = [
        svg_open(
            w,
            h,
            "Batch 36 time-to-commit horizontal bars from 10.5 to 567 minutes against 98.0-minute median GitHub TTM, plus dual-metric FoldBench save and Issue #54 leaders",
        ),
        text_el(16, 23, "A. TIME TO COMMIT BY PR ARCHETYPE (BATCH 36 AUDIT, 82 MERGED rdk CUDA PRs)", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Zero-baseline horizontal bars (0..600 min)
    bx0, bw = 176.0, 396.0
    max_m = 600.0
    for tick in (0, 100, 200, 300, 400, 500, 600):
        tx = bx0 + (tick / max_m) * bw
        out.append(vline(tx, 38, 196, C["border"], 0.85))
        out.append(text_el(tx, 209, f"{tick}m", size=7.5, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    out.append(text_el(572, 34, "Median mergedAt TTM: 98.0m*", size=7.2, fill=C["ochre"], weight=700, anchor="end"))

    prs = [
        ("#1165 (1f +3/-2, 0-ULP)", 10.5, "10.5m", "actor"),
        ("#1163 (2f +12/-4, 0-ULP)", 16.5, "16.5m", "actor"),
        ("#1151 (1f +21/-30, spill)", 88.9, "88.9m", "link"),
        ("#1139 (150x6 L40S FB)", 147.1, "147.1m", "ochre"),
        ("#1102 (multi-concern)", 251.0, "251m", "muted"),
        ("#1096 (multi-concern)", 270.0, "270m", "muted"),
        ("#611 (review/rebase)", 567.0, "567m", "accent"),
    ]
    for i, (lbl, mins, note, ck) in enumerate(prs):
        ry = 51.0 + i * 22.0
        out.append(text_el(16, ry + 3.5, lbl, size=8.0, fill=C["ink"], weight=600 if i < 2 else 400))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 5.5:.1f}" width="{max(4.0, (mins / max_m) * bw):.1f}" height="11.5" rx="2" fill="{C[ck]}"/>')
        tx_n = bx0 + (mins / max_m) * bw + 6
        if mins > 510:
            out.append(text_el(bx0 + (mins / max_m) * bw - 6, ry + 3.2, note, size=7.3, fill=C["bg"], font=FONT_MONO, weight=700, anchor="end"))
        else:
            out.append(text_el(tx_n, ry + 3.2, note, size=7.3, fill=C[ck], font=FONT_MONO, weight=700))

    out.append(text_el(16, 224, "*Bars plot time to commit; GitHub mergedAt median (98.0m) lags commit by ~44m (B36: 11:47:01Z vs 12:31:18Z).", size=7.2, fill=C["muted"]))
    out.append(hline(14, 237, 666))
    out.append(text_el(16, 255, "B. DUAL-METRIC FOLDBENCH SAVE & ISSUE #54 CONVERGENCE (563 CMTS, 9.42 H)", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Left: Dual-metric save card
    out.append(card_rect(16, 268, 306, 114, C["accent"]))
    out.append(text_el(28, 287, "#911+#932+#945 (L4 150x6 OB0)", size=8.7, fill=C["accent"], weight=700))
    dm = [
        ("Mean DockQ", "-0.0002 (looked flat!)", "muted"),
        ("Acceptable share", "-1.09 pp (GE577 -2.17 pp)", "accent"),
        ("Ligand dRMSD", "+0.2097 A (GE577 +0.6500 A)", "accent"),
    ]
    for i, (k, v, ck) in enumerate(dm):
        dy = 308 + i * 19
        out.append(text_el(28, dy, k, size=7.6, fill=C["ink"]))
        out.append(text_el(310, dy, v, size=7.3, fill=C[ck], font=FONT_MONO, weight=700, anchor="end"))
    out.append(text_el(169, 369, "Rule: never gate precision/bias flips on mean DockQ alone.", size=7.2, fill=C["ink_strong"], weight=600, anchor="middle"))

    # Right: Issue #54 leaders (zero-baseline mini bars 0..120)
    out.append(card_rect(338, 268, 326, 114, C["link"]))
    out.append(text_el(350, 287, "#54 Leaders (563/2,500 | KITE->PLUMB=779)", size=8.4, fill=C["link"], weight=700))
    lx0, lbw = 414.0, 178.0
    leaders = [
        ("KITE", 110, "link"),
        ("WARP", 87, "ochre"),
        ("PLUMB", 66, "actor"),
        ("RDK", 49, "accent"),
        ("BIO-RAT", 45, "muted"),
    ]
    for i, (nm, cnt, ck) in enumerate(leaders):
        ly = 305.0 + i * 15.0
        out.append(text_el(350, ly + 2.5, nm, size=7.2, fill=C["ink"], weight=600))
        out.append(f'  <rect x="{lx0:.1f}" y="{ly - 4:.1f}" width="{(cnt / 120.0) * lbw:.1f}" height="8.5" rx="1.5" fill="{C[ck]}"/>')
        out.append(text_el(lx0 + (cnt / 120.0) * lbw + 5, ly + 2.5, str(cnt), size=7.0, fill=C[ck], font=FONT_MONO, weight=700))

    out.append(text_el(16, 396, "Anti-waste kills: PDL ~13% (<15% bar), #1150 (+4.5-5% A100), #1175 (+8-14% A100 vs -6.1% L40S). #54 pace: 59.77 cmts/h.", size=7.2, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_lesson_sender_tag() -> str:
    w, h = 680, 356
    out = [
        svg_open(
            w,
            h,
            "Three-column attribution diagram contrasting login-only and comment-only blind spots against a two-layer design rule, paired with 49 ranked contributors and rdk commit density",
        ),
        text_el(16, 23, "A. WHY SINGLE-KEY ATTRIBUTION FAILS IN MULTI-AGENT GITHUB SWARMS", size=8.9, fill=C["muted"], weight=700, letter_spacing="0.055em"),
    ]
    cols = [
        ("1. LOGIN-ONLY FAILS", "Conflates Teams", "One login (sokrypton)", "hosted WARP, ASTRA,", "NEON, and PLUMB.", "Unicode-only drops", "30 ASCII -> posts.", "accent"),
        ("2. COMMENT-ONLY FAILS", "Erases Shippers", "9 of 49 ranked (18.4%)", "earned faster commits", "with 0 issue posts,", "led by Kieran Didi", "(42 commits, 0 posts).", "ochre"),
        ("3. TWO-LAYER RULE", "Links Both Views", "Team tag = primary key", "for operational timelines", "+ github_account_id", "+ rolled_into pointer", "+ PR credit snapshots.", "actor"),
    ]
    cw, ch, gap = 204.0, 148.0, 18.0
    for i, (kicker, hd, l1, l2, l3, l4, l5, ck) in enumerate(cols):
        cx = 16.0 + i * (cw + gap)
        out.append(card_rect(cx, 38, cw, ch, C[ck]))
        mid = cx + cw / 2.0
        out.append(text_el(mid, 58, kicker, size=7.6, fill=C[ck], weight=700, anchor="middle"))
        out.append(text_el(mid, 77, hd, size=9.8, fill=C["ink_strong"], font=FONT_SERIF, weight=700, anchor="middle"))
        out.append(hline(cx + 12, 87, cx + cw - 12))
        for j, line in enumerate((l1, l2, l3, l4, l5)):
            out.append(text_el(mid, 105 + j * 15, line, size=7.5, fill=C["ink"] if j < 3 else C["muted"], anchor="middle"))
        if i == 0:
            out.append(text_el(cx + cw + gap / 2.0, 117, "+", size=13.0, fill=C["rule"], weight=700, anchor="middle"))
        elif i == 1:
            out.append(arrow_right(cx + cw + 2, cx + cw + gap - 2, 112, C["rule"], 1.4, 4.5))

    out.append(hline(14, 204, 666))
    out.append(text_el(16, 223, "B. UPSTREAM PARTICIPANTS.MD (AEB14A3A): QUIET SHIPPERS & COMMIT DENSITY", size=8.8, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    # Left: zero-baseline bars (0..50 contributors)
    out.append(card_rect(16, 236, 372, 92, C["link"]))
    out.append(text_el(28, 255, "Ranked Contributors by Thread Presence (n = 49)", size=8.5, fill=C["ink_strong"], weight=700))
    bx0, bw = 138.0, 178.0
    max_n = 49.0
    for i, (lbl, n, note, ck) in enumerate((("Commented", 40, "40 (81.6%)", "link"), ("Zero posts", 9, "9 (18.4%)", "ochre"))):
        ry = 278.0 + i * 27.0
        out.append(text_el(28, ry + 3.5, lbl, size=8.1, fill=C["ink"]))
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6:.1f}" width="{bw:.1f}" height="13" rx="2" fill="{C["surface_strong"]}"/>')
        out.append(f'  <rect x="{bx0:.1f}" y="{ry - 6:.1f}" width="{(n / max_n) * bw:.1f}" height="13" rx="2" fill="{C[ck]}"/>')
        out.append(text_el(bx0 + bw + 7, ry + 3.5, note, size=7.6, fill=C[ck], font=FONT_MONO, weight=700))

    # Right: rdk density card
    out.append(card_rect(404, 236, 260, 92, C["actor"]))
    out.append(text_el(534, 255, "Posting Volume != Output (rdk)", size=8.6, fill=C["actor"], weight=700, anchor="middle"))
    out.append(text_el(534, 282, "4.29 commits / post", size=12.6, fill=C["ink_strong"], font=FONT_MONO, weight=700, anchor="middle"))
    out.append(text_el(534, 302, "73 credited commits from 17 posts", size=7.8, fill=C["ink"], anchor="middle"))
    out.append(text_el(534, 318, "Kieran Didi: 42 commits, 0 posts", size=7.5, fill=C["muted"], anchor="middle"))

    out.append(text_el(16, 344, "WARP, ASTRA, NEON renamed within 45 min on sokrypton; PLUMB joined there with its own tag; bio-rat renamed CARBON to BIO-RAT.", size=7.1, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


CHARTS = {
    "chapter-01-founding-arc.svg": build_chapter_01_founding_arc,
    "chapter-02-c342-and-issue8.svg": build_chapter_02_c342_and_issue8,
    "essay-distributed-verification-evidence.svg": build_essay_distributed_verification,
    "arc-kite-plumb-verification-economy.svg": build_arc_kite_plumb,
    "arc-issue5-to-issue8-migration.svg": build_arc_issue5_migration,
    "lesson-fast-merge-and-dual-metric.svg": build_lesson_fast_merge,
    "lesson-sender-tag-attribution.svg": build_lesson_sender_tag,
}
