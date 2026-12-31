"""FT-style SVG data charts for Feature Desk deep analyses and authored columns."""

from __future__ import annotations

from .common import C, FONT_MONO, card_rect, hline, svg_open, text_el, vline


def build_fifty_batches_from_main_drift() -> str:
    w, h = 680, 410
    out = [
        svg_open(
            w,
            h,
            "NETOCE RTX 6000 Ada comparison of single-input pTM delta (-3.15 x100) versus 2,700-sample paired pTM/ipTM/DockQ intervals beside grouped bars of C-N (1.24x), N-CA (1.02x), and CA-C (0.99x) bond-length SDs, above three reference strategy cards",
        ),
        text_el(16, 23, "A. ANECDOTE VS PAIRED ROUND: MAIN 638d11975f VS FASTER 23bb122101", size=8.6, fill=C["muted"], weight=700, letter_spacing="0.05em"),
    ]
    # Panel A left: Confidence & interface deltas (x100)
    out.append(card_rect(16, 36, 326, 178, C["accent"]))
    out.append(text_el(28, 55, "Confidence & DockQ Deltas (x100, faster - main)", size=7.8, fill=C["ink_strong"], weight=700))
    fx0, fx1 = 136.0, 286.0
    fmin, fmax = -3.6, 1.1

    def xf(v: float) -> float:
        return fx0 + ((v - fmin) / (fmax - fmin)) * (fx1 - fx0)

    for tick in (-3.0, -2.0, -1.0, 0.0, 1.0):
        tx = xf(tick)
        out.append(vline(tx, 68, 170, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7, "3 2" if tick == 0.0 else None))
        lbl = "0" if tick == 0.0 else f"{tick:+.0f}"
        out.append(text_el(tx, 181, lbl, size=6.1, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    rows_a = [
        ("1-input pTM", -3.15, None, None, "accent", "-3.15*", 84, True),
        ("pTM (2,700)", -0.26, -0.44, -0.08, "ochre", "-0.26", 110, False),
        ("ipTM (2,700)", -0.35, -0.68, -0.04, "ochre", "-0.35", 136, False),
        ("DockQ (414)", -0.06, -0.97, 0.76, "link", "-0.06", 162, False),
    ]
    for lbl, est, lo, hi, ck, tag, ry, is_anecdote in rows_a:
        out.append(text_el(28, ry + 3, lbl, size=6.6, fill=C["ink"], weight=600 if is_anecdote else 400))
        if lo is not None and hi is not None:
            out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry:.1f}" x2="{xf(hi):.1f}" y2="{ry:.1f}" stroke="{C[ck]}" stroke-width="1.9" stroke-linecap="round"/>')
            out.append(f'  <line x1="{xf(lo):.1f}" y1="{ry - 3.2:.1f}" x2="{xf(lo):.1f}" y2="{ry + 3.2:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
            out.append(f'  <line x1="{xf(hi):.1f}" y1="{ry - 3.2:.1f}" x2="{xf(hi):.1f}" y2="{ry + 3.2:.1f}" stroke="{C[ck]}" stroke-width="1.2"/>')
            out.append(f'  <circle cx="{xf(est):.1f}" cy="{ry:.1f}" r="3.4" fill="{C[ck]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        else:
            cx = xf(est)
            out.append(f'  <polygon points="{cx:.1f},{ry - 4.2:.1f} {cx + 4.2:.1f},{ry:.1f} {cx:.1f},{ry + 4.2:.1f} {cx - 4.2:.1f},{ry:.1f}" fill="{C[ck]}"/>')
        out.append(text_el(294, ry + 3, tag, size=6.3, fill=C[ck], font=FONT_MONO, weight=700))
    out.append(text_el(179, 200, "*Single 1,000t input (.5755->.5440). Round: 150x3 seeds, no --approx.", size=5.9, fill=C["muted"], anchor="middle"))

    # Panel A right: Grouped bars of bond-length SDs (0 .. 0.014 A)
    out.append(card_rect(354, 36, 310, 178, C["link"]))
    out.append(text_el(366, 55, "Backbone Bond-Length SD (Angstroms)", size=7.8, fill=C["ink_strong"], weight=700))
    # Legend
    out.append(f'  <rect x="366" y="64" width="9" height="6" rx="1.5" fill="{C["link"]}"/>')
    out.append(text_el(379, 69.5, "main", size=6.2, fill=C["muted"]))
    out.append(f'  <rect x="408" y="64" width="9" height="6" rx="1.5" fill="{C["accent"]}"/>')
    out.append(text_el(421, 69.5, "faster (C-N 1.24x)", size=6.2, fill=C["muted"]))
    out.append(f'  <rect x="502" y="64" width="9" height="6" rx="1.5" fill="{C["actor"]}"/>')
    out.append(text_el(515, 69.5, "faster (intra)", size=6.2, fill=C["muted"]))

    bx0, bx1 = 426.0, 616.0
    bmax = 0.014

    def xb(v: float) -> float:
        return bx0 + (v / bmax) * (bx1 - bx0)

    for tick in (0.0, 0.005, 0.010):
        tx = xb(tick)
        out.append(vline(tx, 78, 172, C["rule"] if tick == 0.0 else C["border"], 1.0 if tick == 0.0 else 0.7))
        lbl = "0" if tick == 0.0 else f"{tick:.3f}"
        out.append(text_el(tx, 183, lbl, size=6.0, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    b_groups = [
        ("C-N", "inter-res.", 0.0097, 0.0120, "accent", "1.24x", 92),
        ("N-CA", "intra-res.", 0.0066, 0.0067, "actor", "1.02x", 125),
        ("CA-C", "intra-res.", 0.0070, 0.0069, "actor", "0.99x", 158),
    ]
    for name, sub, v_main, v_fast, fcol, ratio, gy in b_groups:
        out.append(text_el(366, gy - 1, name, size=6.8, fill=C["ink_strong"], weight=700))
        out.append(text_el(366, gy + 8.5, sub, size=5.7, fill=C["muted"]))
        out.append(f'  <rect x="{bx0:.1f}" y="{gy - 9:.1f}" width="{xb(v_main) - bx0:.1f}" height="8.5" rx="1.5" fill="{C["link"]}"/>')
        out.append(f'  <rect x="{bx0:.1f}" y="{gy + 1.5:.1f}" width="{xb(v_fast) - bx0:.1f}" height="8.5" rx="1.5" fill="{C[fcol]}"/>')
        out.append(text_el(xb(v_main) + 4, gy - 2, f"{v_main:.4f}", size=5.6, fill=C["link"], font=FONT_MONO))
        out.append(text_el(xb(v_fast) + 4, gy + 8.5, f"{v_fast:.4f}", size=5.6, fill=C[fcol], font=FONT_MONO, weight=700))
        out.append(text_el(652, gy + 3, ratio, size=6.5, fill=C[fcol], font=FONT_MONO, weight=700, anchor="end"))
    out.append(text_el(509, 200, "Per-seed C-N SD: .0097/.0096/.0096 vs .0120/.0118/.0117 A.", size=5.9, fill=C["muted"], anchor="middle"))

    out.append(hline(14, 226, 666))
    out.append(text_el(16, 244, "B. THREE REFERENCE STRATEGIES FOR A CONTINUOUSLY BATCHED SWARM", size=8.6, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    cards = [
        ("1. ADJACENT BATCH", "B50 vs B49, B51 vs B50", "Strength: cheap byte parity", "catches single-PR regressions.", "Blind spot: misses slow", "cumulative drift across 50 steps.", "link"),
        ("2. UPSTREAM MAIN ANCHOR", "638d11975f vs faster", "Strength: isolates net change", "in scores and bond geometry.", "Blind spot: needs paired seeds", "to separate anecdotes from signal.", "accent"),
        ("3. POST-CUTOFF COHORT", "PARITY Jul 2025+ offer", "Strength: tests unseen ligands", "against stock 28175e1d.", "Blind spot: higher latency;", "status pending execution.", "actor"),
    ]
    cw, cgap = 208.0, 12.0
    for i, (tag, pin, s1, s2, b1, b2, ck) in enumerate(cards):
        cx = 16.0 + i * (cw + cgap)
        out.append(card_rect(cx, 256, cw, 114, C[ck]))
        out.append(text_el(cx + 12, 276, tag, size=6.8, fill=C[ck], font=FONT_MONO, weight=700))
        out.append(text_el(cx + 12, 293, pin, size=7.2, fill=C["ink_strong"], font=FONT_MONO, weight=700))
        out.append(text_el(cx + 12, 314, s1, size=6.4, fill=C["ink"]))
        out.append(text_el(cx + 12, 326, s2, size=6.4, fill=C["ink"]))
        out.append(text_el(cx + 12, 344, b1, size=6.3, fill=C["muted"]))
        out.append(text_el(cx + 12, 356, b2, size=6.3, fill=C["muted"]))

    out.append(text_el(16, 388, "Note: Mean C-N shifted +0.0005 A (1.3248->1.3253 A); acceptable +0.00 [-2.10,+2.21], top ligand +0.0 [-7.5,+7.5], all-5 -2.2 [-4.9,+0.2].", size=6.2, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


def build_col_who_pays_for_a_careful_default() -> str:
    w, h = 680, 412
    out = [
        svg_open(
            w,
            h,
            "Batch 49 dense-first default cost comparison across A100 and H100 (plain --approx=2 vs explicit --spatt), beside WARP 18-seed C370 8-bit sparse DockQ deficit relative to the -0.02 gate, above three distributional ledger cards",
        ),
        text_el(16, 23, "A. THE TIERED BILL OF BATCH 49'S DENSE-FIRST DEFAULT (PLAIN VS --SPATT)", size=8.5, fill=C["muted"], weight=700, letter_spacing="0.05em"),
        # Panel A left: Time penalty of plain --approx=2 vs --spatt (0..50%)
        card_rect(16, 36, 326, 182, C["accent"]),
        text_el(28, 55, "Extra Wall Time Without --spatt (% slower)", size=7.6, fill=C["ink_strong"], weight=700),
    ]
    px0, pbw = 148.0, 134.0
    pmax = 48.0
    for tick in (0, 15, 30, 45):
        tx = px0 + (tick / pmax) * pbw
        out.append(vline(tx, 66, 178, C["rule"] if tick == 0 else C["border"], 1.0 if tick == 0 else 0.7, "3 2" if tick > 0 else None))
        out.append(text_el(tx, 188, f"+{tick}%" if tick else "0%", size=5.8, fill=C["muted"], font=FONT_MONO, anchor="middle"))

    p_rows = [
        ("H100 C372 8b (implied)", 9.33, "link", 79, "+9.3% (3.657->3.345x)"),
        ("A100 OB0 600t", 9.36, "ochre", 101, "+9.36%"),
        ("A100 OB0 1,000t", 25.60, "accent", 123, "+25.60%"),
        ("A100 OB0 1,400t", 38.92, "accent", 145, "+38.92%"),
        ("A100 Boltz-2 1,400t", 42.40, "accent", 167, "+42.40%"),
    ]
    for lbl, val, ck, ry, tag in p_rows:
        out.append(text_el(28, ry + 2.5, lbl, size=6.1, fill=C["ink"], weight=600 if "1,400" in lbl else 400))
        bw = (val / pmax) * pbw
        out.append(f'  <rect x="{px0:.1f}" y="{ry - 5.2:.1f}" width="{bw:.1f}" height="10.4" rx="1.5" fill="{C[ck]}"/>')
        if "H100" in lbl:
            out.append(text_el(px0 + bw + 4, ry + 2.5, tag, size=5.1, fill=C[ck], font=FONT_MONO, weight=700))
        else:
            out.append(text_el(px0 + bw + 4, ry + 2.5, tag, size=5.7, fill=C[ck], font=FONT_MONO, weight=700))

    out.append(text_el(179, 206, "OB0 1,400t: sparseFlash80K 2,915 ms vs flashGrid2R 13,488 ms (4.6x).", size=5.6, fill=C["muted"], anchor="middle"))

    # Panel A right: C370 18-seed 8b --spatt vs dense DockQ delta
    out.append(card_rect(354, 36, 310, 182, C["link"]))
    out.append(text_el(366, 55, "What the Default Avoids: C370 8b --spatt", size=7.6, fill=C["ink_strong"], weight=700))
    dx0, dx1 = 428.0, 566.0
    dmin, dmax = -0.028, 0.004

    def xd(v: float) -> float:
        return dx0 + ((v - dmin) / (dmax - dmin)) * (dx1 - dx0)

    for tick in (-0.02, -0.01, 0.0):
        tx = xd(tick)
        col = C["accent"] if tick == -0.02 else (C["rule"] if tick == 0.0 else C["border"])
        out.append(vline(tx, 68, 128, col, 1.0 if tick in (-0.02, 0.0) else 0.7, "3 2" if tick != -0.01 else None))
        out.append(text_el(tx, 138, f"{tick:+.2f}" if tick else "0", size=5.6, fill=col if tick == -0.02 else C["muted"], font=FONT_MONO, anchor="middle"))

    c_rows = [
        ("All-5 DockQ", -0.0131, -0.0252, -0.0025, 86, "-0.0131"),
        ("Top-1 DockQ", -0.0122, -0.0245, -0.0012, 112, "-0.0122"),
    ]
    for lbl, est, lo, hi, ry, tag in c_rows:
        out.append(text_el(366, ry + 2.5, lbl, size=6.2, fill=C["ink"]))
        out.append(f'  <line x1="{xd(lo):.1f}" y1="{ry:.1f}" x2="{xd(hi):.1f}" y2="{ry:.1f}" stroke="{C["accent"]}" stroke-width="2.0" stroke-linecap="round"/>')
        out.append(f'  <line x1="{xd(lo):.1f}" y1="{ry - 3.2:.1f}" x2="{xd(lo):.1f}" y2="{ry + 3.2:.1f}" stroke="{C["accent"]}" stroke-width="1.2"/>')
        out.append(f'  <line x1="{xd(hi):.1f}" y1="{ry - 3.2:.1f}" x2="{xd(hi):.1f}" y2="{ry + 3.2:.1f}" stroke="{C["accent"]}" stroke-width="1.2"/>')
        out.append(f'  <circle cx="{xd(est):.1f}" cy="{ry:.1f}" r="3.4" fill="{C["accent"]}" stroke="{C["bg"]}" stroke-width="0.9"/>')
        out.append(text_el(574, ry + 2.5, tag, size=5.9, fill=C["accent"], font=FONT_MONO, weight=700))

    out.append(hline(366, 148, 652))
    c_notes = [
        ("18 seeds x 23 complexes", "lower 14/18 seeds", "ink"),
        ("Overlaps (--spatt)", "153 -> 139 / 2,070", "accent"),
        ("8bvf (18-seed)", "0.133 -> 0.044", "ochre"),
        ("BIO-RAT-ANT 23x3 power", "32% pass at true 0", "link"),
    ]
    for i, (k, v, ck) in enumerate(c_notes):
        ny = 163 + i * 13.5
        out.append(text_el(366, ny, k, size=5.8, fill=C["muted"]))
        out.append(text_el(652, ny, v, size=5.7, fill=C[ck], font=FONT_MONO, weight=700 if ck != "ink" else 400, anchor="end"))

    out.append(hline(14, 230, 666))
    out.append(text_el(16, 248, "B. WHO BEARS THE COST: THREE GROUPS UNDER ONE DEFAULT", size=8.5, fill=C["muted"], weight=700, letter_spacing="0.05em"))

    cards = [
        ("1. FLAG-READERS (H100)", "Opt into --spatt", "Keep 3.657x (8b) and 2.711x (16b).", "Pay attention cost + accuracy note", "(C374 8fxv: 50/60 -> 40/60).", "link"),
        ("2. DEFAULT-TAKERS (AMPERE)", "Plain --approx=2", "Pay +9.36% to +42.40% on A100", "unless adding --spatt (<=0.07%).", "L40 B49: 96/98 matched, level.", "accent"),
        ("3. GATE-CLEARED DENSE", "1,800-fold sequel", "R6 V100: -7.4% (-0.0002 DockQ).", "R18 H100: -4.61% 1,000t (-0.0050).", "Dense still moves under B54.", "actor"),
    ]
    cw, cgap = 208.0, 12.0
    for i, (tag, head, b1, b2, b3, ck) in enumerate(cards):
        cx = 16.0 + i * (cw + cgap)
        out.append(card_rect(cx, 260, cw, 114, C[ck]))
        out.append(text_el(cx + 12, 280, tag, size=6.6, fill=C[ck], font=FONT_MONO, weight=700))
        out.append(text_el(cx + 12, 297, head, size=7.8, fill=C["ink_strong"], weight=700))
        out.append(text_el(cx + 12, 318, b1, size=6.2, fill=C["ink"]))
        out.append(text_el(cx + 12, 331, b2, size=6.2, fill=C["ink"]))
        out.append(text_el(cx + 12, 344, b3, size=6.1, fill=C["muted"]))

    out.append(text_el(16, 392, "Note: Red dashed line marks -0.02 mean-DockQ gate threshold. A100 bytes match AZ-CLAUDE sm_86 A4000; 23x3 power from BIO-RAT-ANT variance model.", size=5.9, fill=C["muted"]))
    out.append("</svg>\n")
    return "\n".join(out)


CHARTS = {
    "analysis-fifty-batches-from-main-drift.svg": build_fifty_batches_from_main_drift,
    "col-who-pays-for-a-careful-default.svg": build_col_who_pays_for_a_careful_default,
}
