"""Extract Bravura (SIL OFL) glyph outlines as regular SVG paths.

Using paths instead of SVG text keeps the engraving independent of how
fontconfig happens to treat Private Use Area glyphs on a given machine.
Coordinates inside each glyph are y-up font units; the helper applies a
y-flip and returns the SVG element string.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

FONT_PATH = Path(__file__).resolve().parent.parent / "assets" / "fonts" / "Bravura.otf"
_FONT = TTFont(str(FONT_PATH))
_GLYPH_SET = _FONT.getGlyphSet()
_CMAP = _FONT.getBestCmap()
UPM = _FONT["head"].unitsPerEm


@lru_cache(maxsize=None)
def glyph_info(codepoint: int):
    gn = _CMAP[codepoint]
    pen = SVGPathPen(_GLYPH_SET)
    _GLYPH_SET[gn].draw(pen)
    bp = BoundsPen(_GLYPH_SET)
    _GLYPH_SET[gn].draw(bp)
    return pen.getCommands(), bp.bounds, _GLYPH_SET[gn].width


def glyph_defs(codepoints: list[int]) -> str:
    out = ['<defs>']
    for cp in sorted(set(codepoints)):
        d, bounds, _ = glyph_info(cp)
        out.append(f'<path id="glyph-{cp:04X}" d="{d}"/>')
    out.append('</defs>')
    return "\n".join(out)


def glyph(cp: int, center_x: float, center_y: float, scale: float, color: str = "#14352D") -> str:
    """Place a glyph so that its bounding box is centred on (center_x, center_y).

    `scale` is the font-size divided by 1000 (Bravura's em size).  A value
    of 4*staff_space/1000 produces a notehead about 1.18 staff spaces wide.
    """
    _, (x0, y0, x1, y1), _ = glyph_info(cp)
    cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2
    tx = center_x - cx * scale
    ty = center_y + cy * scale
    return (f'<use xlink:href="#glyph-{cp:04X}" '
            f'transform="translate({tx:.2f},{ty:.2f}) scale({scale:.5f},{-scale:.5f})" fill="{color}"/>')


def glyph_left_baseline(cp: int, x: float, baseline_y: float, scale: float, color: str = "#14352D") -> str:
    """Place glyph using the usual music-font origin (left edge, baseline)."""
    return (f'<use xlink:href="#glyph-{cp:04X}" '
            f'transform="translate({x:.2f},{baseline_y:.2f}) scale({scale:.5f},{-scale:.5f})" fill="{color}"/>')


# SMuFL codepoints used by the poster
G_CLEF = 0xE050
F_CLEF = 0xE062
BRACE = 0xE000
NOTE_BLACK = 0xE0A4
NOTE_WHOLE = 0xE0A2
REST_QUARTER = 0xE4E5
REST_HALF = 0xE4E4
REST_WHOLE = 0xE4E3
SHARP = 0xE262
DOT = 0xE1E7
FERMATA = 0xE4C0
TIME_4 = 0xE084
