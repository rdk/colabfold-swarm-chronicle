"""Shared FT palette, SVG primitives, and automated geometry/hygiene checks."""

from __future__ import annotations

import html
import math
import re
import xml.etree.ElementTree as ET

FONT_SANS = 'Lato, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
FONT_SERIF = 'Georgia, "Iowan Old Style", "Palatino Linotype", serif'
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"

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

PRIVATE_TERM_RE = re.compile(
    r"\b(?:pmx06|vast-5090|colab-a100|colab-l4|colabfold-dev-notes|colabfold-lit|colab_ledger|state_experiments|Cycle\s+0\d\d|adr:00\d\d|ADR\s+00\d\d)\b|\b\d+\.\d+\s*CU\b|/mnt/|/home/",
    re.I,
)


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


def diamond(cx: float, cy: float, r: float, fill: str, stroke: str | None = None, sw: float = 1.0) -> str:
    st = f' stroke="{stroke}" stroke-width="{sw:.1f}"' if stroke else ""
    return (
        f'  <polygon points="{cx:.1f},{cy - r:.1f} {cx + r:.1f},{cy:.1f} '
        f'{cx:.1f},{cy + r:.1f} {cx - r:.1f},{cy:.1f}" fill="{fill}"{st}/>'
    )


def hline(x1: float, y: float, x2: float, color: str | None = None, sw: float = 1.0, dash: str | None = None) -> str:
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'  <line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{color or C["border"]}" stroke-width="{sw:.1f}"{da}/>'


def vline(x: float, y1: float, y2: float, color: str | None = None, sw: float = 1.0, dash: str | None = None) -> str:
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return f'  <line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="{color or C["border"]}" stroke-width="{sw:.1f}"{da}/>'


def arrow_right(x1: float, x2: float, y: float, color: str | None = None, sw: float = 1.5, head: float = 4.5) -> str:
    col = color or C["rule"]
    return (
        f'  <line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2 - head + 1.5:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="{sw:.1f}"/>\n'
        f'  <polygon points="{x2:.1f},{y:.1f} {x2 - head:.1f},{y - head * 0.72:.1f} {x2 - head:.1f},{y + head * 0.72:.1f}" fill="{col}"/>'
    )


def arrow_left(x_right: float, x_left: float, y: float, color: str | None = None, sw: float = 1.8, head: float = 5.5) -> str:
    col = color or C["rule"]
    return (
        f'  <line x1="{x_right:.1f}" y1="{y:.1f}" x2="{x_left + head - 1.5:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="{sw:.1f}"/>\n'
        f'  <polygon points="{x_left:.1f},{y:.1f} {x_left + head:.1f},{y - head * 0.65:.1f} {x_left + head:.1f},{y + head * 0.65:.1f}" fill="{col}"/>'
    )


def card_rect(x: float, y: float, w: float, h: float, accent: str | None = None, rx: float = 6.0) -> str:
    parts = [f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" fill="{C["surface"]}" stroke="{C["border"]}" stroke-width="1"/>']
    if accent:
        parts.append(f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="3.5" rx="1.75" fill="{accent}"/>')
    return "\n".join(parts)


def pill(x: float, y: float, w: float, h: float, label: str, bg: str, fg: str, size: float = 8.4) -> str:
    return (
        f'  <rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" fill="{bg}"/>\n'
        + text_el(x + w / 2.0, y + h / 2.0 + size * 0.34, label, size=size, fill=fg, weight=700, anchor="middle")
    )


def estimate_text_width(txt: str, size: float, font: str, weight: int) -> float:
    if not txt:
        return 0.0
    if "monospace" in font:
        factor = 0.60
    else:
        factor = 0.56 if weight >= 700 else 0.52
    # Slightly discount narrow punctuation/spaces
    narrow = sum(1 for ch in txt if ch in ".,:;|!ilI()[]' ")
    effective_len = len(txt) - 0.32 * narrow
    return max(0.0, effective_len * size * factor)


def audit_svg(name: str, svg_text: str) -> list[str]:
    errs: list[str] = []
    if "\u2014" in svg_text:
        errs.append(f"{name}: contains Unicode em-dash U+2014")
    if re.search(r"\s--\s", svg_text):
        errs.append(f"{name}: contains prose ' -- '")
    pm = PRIVATE_TERM_RE.search(svg_text)
    if pm:
        errs.append(f"{name}: contains private term {pm.group(0)!r}")
    try:
        root = ET.fromstring(svg_text)
    except ET.ParseError as exc:
        return [f"{name}: malformed XML: {exc}"]
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        errs.append(f"{name}: root element missing SVG xmlns (got {root.tag!r})")
    vb = root.attrib.get("viewBox", "")
    parts = vb.split()
    if len(parts) != 4:
        errs.append(f"{name}: missing/invalid viewBox {vb!r}")
        return errs
    _, _, vw, vh = [float(x) for x in parts]
    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        for dim_k in ("width", "height", "r"):
            dv = elem.attrib.get(dim_k)
            if dv is not None and not dv.endswith("%"):
                try:
                    fv = float(dv)
                except ValueError:
                    errs.append(f"{name}: non-numeric {dim_k}={dv!r}")
                else:
                    if not math.isfinite(fv) or fv < 0:
                        errs.append(f"{name}: invalid {dim_k}={dv!r}")
        if tag == "text":
            x = float(elem.attrib.get("x", "0"))
            y = float(elem.attrib.get("y", "0"))
            size = float(elem.attrib.get("font-size", "10"))
            font = elem.attrib.get("font-family", FONT_SANS)
            weight = int(elem.attrib.get("font-weight", "400"))
            anchor = elem.attrib.get("text-anchor", "start")
            txt = "".join(elem.itertext())
            if x < -1 or x > vw + 1 or y < 0 or y > vh + 1:
                errs.append(f"{name}: text anchor out of bounds ({x},{y}) for {txt!r}")
            est_w = estimate_text_width(txt, size, font, weight)
            if anchor == "middle":
                left, right = x - est_w / 2.0, x + est_w / 2.0
            elif anchor == "end":
                left, right = x - est_w, x
            else:
                left, right = x, x + est_w
            if left < 2.0 or right > vw - 2.0:
                errs.append(f"{name}: text likely clips horizontally [{left:.1f}, {right:.1f}] vs [2, {vw-2:.0f}] for {txt!r}")
        for attr in ("fill", "stroke"):
            val = elem.attrib.get(attr, "")
            if val.startswith("var(") and "#" not in val:
                errs.append(f"{name}: CSS var {val!r} missing #hex fallback")
    return errs
