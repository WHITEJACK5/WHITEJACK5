"""Build the subsetted woff2 faces the generated SVGs embed.

Source faces live in ``fonts/src/`` (git-ignored, not shipped) and are the
latin subsets Next.js downloaded for the portfolio's Late Edition build:

  BricolageGrotesque.woff2     variable, wght 200..800  (display + body)
  InstrumentSerif-Italic.woff2 italic serif             (emphasis)
  JetBrainsMono.woff2          variable, wght 400..800  (figures + plate heads)

Upstream: https://fonts.google.com/specimen/Bricolage+Grotesque,
https://fonts.google.com/specimen/Instrument+Serif,
https://fonts.google.com/specimen/JetBrains+Mono -- all SIL OFL 1.1, licence
texts sit beside the outputs in fonts/.

Run:  python scripts/build_fonts.py   (needs fonttools + brotli)
"""

import pathlib
import sys

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "fonts" / "src"
FONTS = ROOT / "fonts"

# ASCII printable plus the typographic marks the editorial copy uses.
ASCII = "".join(chr(c) for c in range(0x20, 0x7F))
EXTRAS = "\u2014\u2013\u2018\u2019\u201c\u201d\u00b7\u00d7\u2026\u2022\u00e9"

JOBS = [
    ("BricolageGrotesque.woff2", 400, "bricolage-400.woff2"),
    ("BricolageGrotesque.woff2", 600, "bricolage-600.woff2"),
    ("BricolageGrotesque.woff2", 800, "bricolage-800.woff2"),
    ("InstrumentSerif-Italic.woff2", None, "serif-italic.woff2"),
    ("JetBrainsMono.woff2", 400, "mono-400.woff2"),
    ("JetBrainsMono.woff2", 700, "mono-700.woff2"),
]


def build(src_name: str, wght: int | None, out_name: str) -> None:
    src = SRC / src_name
    if not src.exists():
        sys.exit(f"missing source font: {src}")
    font = TTFont(str(src))
    if "fvar" in font and wght is not None:
        font = instantiateVariableFont(font, {"wght": wght})

    opts = subset.Options()
    opts.flavor = "woff2"
    opts.layout_features = []
    opts.hinting = False
    opts.desubroutinize = True
    opts.notdef_outline = True
    opts.recalc_bounds = True

    subsetter = subset.Subsetter(options=opts)
    subsetter.populate(text=ASCII + EXTRAS)
    subsetter.subset(font)

    out = FONTS / out_name
    font.flavor = "woff2"
    font.save(str(out))
    print(f"{out_name:22} {out.stat().st_size:>7,} bytes")


def main() -> int:
    for src, wght, out in JOBS:
        build(src, wght, out)
    print("\nLicences: SIL OFL 1.1 -- see fonts/OFL-*.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
