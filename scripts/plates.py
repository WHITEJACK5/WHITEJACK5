"""Generate the editorial SVG plates: the masthead and the chapter openers.

The README carries its custom typography as committed SVG plates, because
GitHub strips <style>, classes and inline <svg> from README markdown. The
plates follow the portfolio's "Late Edition" design system: warm paper ground,
midnight ink, one cobalt accent, acid highlighter, night ground at the close.

Every plate embeds the subsetted woff2 faces from fonts/ as data URIs (SVGs
loaded through <img> cannot fetch external resources). Text metrics for layout
come from those same files.

Run:  python scripts/plates.py   (needs fonttools + brotli)
"""

import base64
import pathlib

from fontTools.ttLib import TTFont

from platekit import (
    ACID,
    COBALT,
    DIM,
    FONTS,
    INK,
    INK2,
    LINE2,
    NIGHT,
    NIGHT_DIM,
    NIGHT_INK,
    NIGHT_LINE,
    PAPER,
    PAPER2,
    ROOT,
    FACES,
    card,
    svg_open,
    text,
)

HD = ROOT / "hd"
ASSETS = ROOT / "assets"

_metrics_cache: dict[str, tuple] = {}


def metrics(key: str):
    if key not in _metrics_cache:
        ft = TTFont(str(FONTS / FACES[key][0]))
        _metrics_cache[key] = (ft.getBestCmap(), ft["hmtx"].metrics, ft["head"].unitsPerEm)
    return _metrics_cache[key]


def tw(s: str, key: str, size: float, tracking: float = 0.0) -> float:
    """Advance width of text in user units, including tracking between glyphs."""
    cmap, hmtx, upem = metrics(key)
    total = sum(hmtx[cmap.get(ord(ch), ".notdef")][0] for ch in s)
    return total / upem * size + tracking * size * max(0, len(s) - 1)


def write(path: pathlib.Path, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body + "</svg>\n", encoding="utf-8")
    rel = path.relative_to(ROOT).as_posix()
    print(f"{rel:22} {path.stat().st_size:>7,} bytes")


# ---------------------------------------------------------------- masthead


def masthead() -> str:
    w, h = 846, 568
    title = (
        "WHITEJACK5. Applied AI engineer and full-stack builder. "
        "Tackling the stride."
    )
    s = svg_open(
        w,
        h,
        title,
        ["b400", "b600", "b800", "serif", "m400", "m700"],
        ".px{image-rendering:pixelated}",
    )
    s += card(w, h)

    # Folio strip
    s += f'<rect x="32" y="29" width="9" height="9" fill="{COBALT}"/>'
    s += text(49, 39, "github.com/WHITEJACK5", 12, 700, INK, cls="m")
    s += text(814, 39, "19.03N 73.01E, Navi Mumbai", 12, 400, DIM, anchor="end", cls="m")

    # Double rule under the folio
    s += f'<line x1="32" y1="52" x2="814" y2="52" stroke="{INK}" stroke-width="2"/>'
    s += f'<line x1="32" y1="57" x2="814" y2="57" stroke="{INK}" stroke-width="1"/>'

    # Nameplate, sized to fill the 782px measure
    name = "WHITEJACK5"
    name_size = round(782 / tw(name, "b800", 100, -0.045) * 100, 1)
    s += text(32, 166, name, name_size, 800, INK, tracking=-0.045)

    # Deck: grotesque + the one serif italic accent, "Tackling the stride."
    deck_y = 258
    s += text(32, deck_y, "Tackling the", 58, 800, INK, tracking=-0.04)
    serif_x = 32 + tw("Tackling the", "b800", 58, -0.04) + 13
    s += text(round(serif_x, 1), deck_y, "stride.", 84, 400, COBALT, cls="s")

    s += text(32, 306, "Applied AI engineer & full-stack builder.", 18, 600, INK2)
    s += text(32, 334, "Fraud risk engines, calibrated models,", 15, 400, DIM)
    s += text(32, 356, "interfaces that make them usable.", 15, 400, DIM)

    # Status line on an acid highlighter block
    status = "Open to internships and AI engineering roles."
    status_w = tw(status, "b600", 16)
    s += f'<rect x="25" y="451" width="{status_w + 14:.1f}" height="26" fill="{ACID}"/>'
    s += text(32, 466, status, 16, 600, INK)

    # Portrait plate: night ground, 1-bit dithered print, acid offset block
    px, py, pw, ph, r = 596, 198, 206, 275, 18
    s += (
        f'<rect x="{px + 10}" y="{py + 10}" width="{pw}" height="{ph}" rx="{r}" '
        f'fill="{ACID}"/>'
    )
    s += (
        f'<clipPath id="portrait"><rect x="{px}" y="{py}" width="{pw}" '
        f'height="{ph}" rx="{r}"/></clipPath>'
    )
    b64 = base64.b64encode((ASSETS / "stride-portrait.png").read_bytes()).decode("ascii")
    s += (
        f'<image x="{px}" y="{py}" width="{pw}" height="{ph}" '
        f'preserveAspectRatio="xMidYMid slice" clip-path="url(#portrait)" '
        f'class="px" href="data:image/png;base64,{b64}"/>'
    )
    s += (
        f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="{r}" '
        f'fill="none" stroke="{NIGHT}" stroke-width="1"/>'
    )

    # Footer rule + record line
    s += f'<line x1="32" y1="512" x2="814" y2="512" stroke="{INK}" stroke-width="1"/>'
    s += f'<line x1="32" y1="517" x2="814" y2="517" stroke="{INK}" stroke-width="2"/>'
    s += text(
        32, 544,
        "B.Tech in Artificial Intelligence & ML, RAIT, Navi Mumbai, 2024\u20132028",
        12, 400, DIM, cls="m",
    )
    s += text(814, 544, "GPA 8.8/10", 12, 700, INK, anchor="end", cls="m")
    return s


# ---------------------------------------------------------------- chapters

CHAPTERS = [
    {
        "slug": "who",
        "num": "01",
        "name": "Who",
        "note": "handle WHITEJACK5",
        "title": "The person behind the numbers.",
    },
    {
        "slug": "work",
        "num": "02",
        "name": "Work",
        "note": "03 flagships, synced index",
        "title": "Systems that survive review.",
    },
    {
        "slug": "commits",
        "num": "03",
        "name": "Commits",
        "note": "live from github.com/WHITEJACK5",
        "title": "The graph is the ledger.",
    },
    {
        "slug": "toolbox",
        "num": "04",
        "name": "Toolbox",
        "note": "core first, explored second",
        "title": "The machine room.",
    },
]


def running_head(
    s,
    num,
    name,
    note,
    *,
    num_fill=COBALT,
    name_fill=INK,
    note_fill=DIM,
    rule_fill=LINE2,
) -> str:
    """Chapter running head: number, name, a flexed rule, one fact."""
    y = 44
    num_w = tw(num, "serif", 24)
    name_x = 32 + num_w + 12
    name_w = tw(name, "b600", 16)
    note_w = tw(note, "b400", 13)
    s += text(32, y, num, 24, 400, num_fill, cls="s")
    s += text(round(name_x, 1), y, name, 16, 600, name_fill)
    s += text(814, y, note, 13, 400, note_fill, anchor="end")
    x1 = name_x + name_w + 16
    x2 = 814 - note_w - 16
    s += (
        f'<line x1="{x1:.1f}" y1="38.5" x2="{x2:.1f}" y2="38.5" '
        f'stroke="{rule_fill}" stroke-width="1"/>'
    )
    return s


def chapter(ch: dict) -> str:
    w, h = 846, 152
    title = f'{ch["num"]} {ch["name"]}. {ch["title"]}'
    s = svg_open(w, h, title, ["b400", "b600", "b800", "serif"])
    s += card(w, h, fill=PAPER2)
    s = running_head(s, ch["num"], ch["name"], ch["note"])
    s += text(31.5, 121, ch["title"], 50, 800, INK, tracking=-0.04)
    return s


def signal() -> str:
    w, h = 846, 214
    title = "05 Signal. Let\u2019s build something measurable and explainable."
    s = svg_open(w, h, title, ["b400", "b600", "b800", "serif"])
    s += card(w, h, fill=NIGHT, stroke=NIGHT_LINE)
    s = running_head(
        s, "05", "Signal", "open to internships and AI engineering roles",
        num_fill=ACID, name_fill=NIGHT_INK, note_fill=NIGHT_DIM, rule_fill=NIGHT_LINE,
    )
    s += text(32, 116, "Let\u2019s build something", 46, 800, NIGHT_INK, tracking=-0.04)
    s += text(32, 176, "measurable", 56, 400, ACID, cls="s")
    x2 = 32 + tw("measurable", "serif", 56) + 14
    s += text(round(x2, 1), 176, "and explainable.", 46, 800, NIGHT_INK, tracking=-0.04)
    return s


def main() -> None:
    write(ASSETS / "masthead.svg", masthead())
    for ch in CHAPTERS:
        write(HD / f'{ch["slug"]}.svg', chapter(ch))
    write(HD / "signal.svg", signal())
    print("fonts read from", FONTS)


if __name__ == "__main__":
    main()
