"""Shared pieces for the Late Edition SVG plates.

Standard library only: both generators import this, and the stats workflow
runs without installing anything. Colours are the portfolio's design tokens
(whitejack5/src/app/tokens.css). Fonts are the subsetted woff2 faces in
fonts/, embedded as data URIs because an SVG loaded through <img> cannot
fetch external resources.
"""

import base64
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"

# Late Edition tokens
PAPER = "#F3EFE4"
PAPER2 = "#E9E2D2"
PAPER3 = "#DDD4C0"
INK = "#10121C"
INK2 = "#2B2E3D"
DIM = "#5B5D6B"
LINE = "#CFC6B4"
LINE2 = "#8D8778"
COBALT = "#2545E8"
COBALT_DEEP = "#17279A"
COBALT_BRIGHT = "#7C96FF"
ACID = "#EFE64C"
NIGHT = "#0F111B"
NIGHT2 = "#181B29"
NIGHT_LINE = "#2E3245"
NIGHT_INK = "#F3EFE4"
NIGHT_DIM = "#A8AAB6"

# Contribution levels: c0 paper-3 + line outline, then cobalt mixed into
# paper-2 at 24 / 46 / 72 % (oklab) and solid cobalt.
CELL = [PAPER3, "#B5C2DD", "#88A3E4", "#547BE8", COBALT]
CELL_STROKE = LINE

FACES = {
    "b400": ("bricolage-400.woff2", "Bricolage", "400", "normal"),
    "b600": ("bricolage-600.woff2", "Bricolage", "600", "normal"),
    "b800": ("bricolage-800.woff2", "Bricolage", "800", "normal"),
    "serif": ("serif-italic.woff2", "Instrument Serif", "400", "italic"),
    "m400": ("mono-400.woff2", "JBMono", "400", "normal"),
    "m700": ("mono-700.woff2", "JBMono", "700", "normal"),
}


def esc(s) -> str:
    return (
        str(s)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def face_css(keys) -> str:
    out = []
    for k in keys:
        fn, fam, weight, style = FACES[k]
        b64 = base64.b64encode((FONTS / fn).read_bytes()).decode("ascii")
        out.append(
            f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{b64}) "
            f"format('woff2');font-weight:{weight};font-style:{style};font-display:swap}}"
        )
    return "".join(out)


def svg_open(w: int, h: int, title: str, faces, extra_css: str = "") -> str:
    # No fill in the text rule: CSS beats presentation attributes, so a
    # default fill here would paint every night-ground or accent text ink.
    # Only declare the helper classes whose faces this plate embeds.
    style = (
        face_css(faces)
        + "text{font-family:'Bricolage',ui-sans-serif,sans-serif}"
    )
    if any(k.startswith("m") for k in faces):
        style += ".m{font-family:'JBMono',ui-monospace,monospace}"
    if "serif" in faces:
        style += ".s{font-family:'Instrument Serif',Georgia,serif;font-style:italic}"
    style += extra_css
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
        f"<style>{style}</style>"
    )


def text(
    x: float,
    y: float,
    s: str,
    size: float,
    weight: int = 400,
    fill: str = INK,
    anchor: str | None = None,
    tracking: float = 0.0,
    cls: str = "",
) -> str:
    attrs = [
        f'x="{x:.1f}"',
        f'y="{y:.1f}"',
        f'font-size="{size:g}"',
        f'font-weight="{weight}"',
        f'fill="{fill}"',
    ]
    if cls:
        attrs.append(f'class="{cls}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    if tracking:
        attrs.append(f'letter-spacing="{tracking * size:.2f}"')
    return f'<text {" ".join(attrs)} xml:space="preserve">{esc(s)}</text>'


def card(w: int, h: int, fill: str = PAPER, stroke: str = INK) -> str:
    """The flat paper plate: 26px radius, 1px ink border, no shadow."""
    return (
        f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="26" '
        f'fill="{fill}" stroke="{stroke}"/>'
    )
