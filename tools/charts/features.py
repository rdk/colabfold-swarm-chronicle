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


CHARTS = {
    "analysis-fifty-batches-from-main-drift.svg": build_fifty_batches_from_main_drift,
}
