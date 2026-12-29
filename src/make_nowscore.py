#!/usr/bin/env python3
"""Generate compact, full-width one-measure staff + jianpu SVGs.

The old snippets were a scaled-down four-bar system cropped to one bar.  This
version widens the measure to fill the practice console while shrinking the
staff and numbered notation.  It is deliberately generated separately from
the PDF posters (whose notation size must stay unchanged).
"""
from __future__ import annotations

import base64
import json
import math
import re
from pathlib import Path

import render_notation as rn
from render_notation import (
    SvgDoc, INK, INK_SOFT, MELODY, ACCOMP, GOLD,
    draw_clef_key_time, draw_staff_rests, draw_staff_voice,
    jianpu_digit, staff_block_lines, event_x,
)
from notes import BARS
from transpose import to_c_bars

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
C_BARS = to_c_bars()

# Wider + shorter than the poster geometry: the bar fills the score canvas.
W = 1000.0
H_NORMAL = 178.0
H_CODA = 178.0
CHORD_BASE = 24.0
RH_TOP = 44.0
LH_TOP = 100.0

# Apply the compact geometry to the shared drawing primitives.  This process
# only builds the snippets, so poster geometry in other scripts is untouched.
rn.SP = 8.5
rn.STAFF_H = 4 * rn.SP
rn.NW = 295 * (4 * rn.SP / 1000)
rn.NH = 250 * (4 * rn.SP / 1000)
rn.BAR_W = 716.0
rn.BARS_PAD = 30.0
BAR_RIGHT = rn.BARS_X0 + rn.BAR_W


def chord_labels(doc, bar, base=CHORD_BASE):
    prev = None
    for beat, ch in bar.chords:
        if ch == prev:
            continue
        prev = ch
        label = ch.replace("F#m", "F♯m").replace("F#", "F♯").replace("#", "♯")
        x = event_x(0, beat) - 2
        doc.circle(x - 7, base - 5, 1.9, MELODY if beat == 0 else INK_SOFT)
        doc.text(x, base, label, size=17, fill=INK, family="Baskerville",
                 weight=700, anchor="start", italic=True)


def attach_degrees(doc, events, hand, top, size=15):
    """Write the jianpu scale-degree digit beside the matching staff note.

    Octave is already unambiguous from the staff position, so octave dots are
    intentionally omitted here.  This keeps the combined staff compact while
    every number sits on the exact same x/y as its note.
    """
    color = MELODY if hand == "R" else ACCOMP
    for n in sorted(events, key=lambda z: (z.start, z.midi)):
        x = event_x(0, n.start) + rn.SP * 1.55
        base = rn.y_of(n, hand, top) + size * 0.34
        jianpu_digit(doc, x, base, n.degree, 0, n.dur, color,
                     opacity=(0.38 if n.tie else 1.0), size=size)


def whole_chord(doc, notes, hand, top):
    s_font = 4 * rn.SP / 1000.0
    cx = event_x(0, 0)
    for n in notes:
        y = rn.y_of(n, hand, top)
        for ly in rn.ledger_line_ys(hand, top, n.step):
            doc.line(cx - 1.7 * rn.SP, ly, cx + 1.7 * rn.SP, ly, INK, 1.25, 0.95, cap="butt")
        doc.add(rn._g(rn.NOTE_WHOLE, cx, y, s_font, MELODY if hand == "R" else ACCOMP))


def svg_height(svg: str) -> float:
    """Return the height declared by one of our generated SVG<svg> snippets."""
    m = re.search(r'<svg[^>]*\bheight="([0-9.]+)"', svg[:600])
    return float(m.group(1)) if m else H_NORMAL


def svg_height_from_uri(uri: str) -> float:
    """Return the height of a ``data:image/svg+xml;base64,...`` bar snippet."""
    if not uri.startswith("data:image/svg+xml;base64,"):
        return H_NORMAL
    head = base64.b64decode(uri.split(",", 1)[1][:800]).decode("utf-8", "replace")
    m = re.search(r'<svg[^>]*\bheight="([0-9.]+)"', head)
    return float(m.group(1)) if m else H_NORMAL


def render_bar(bar, key):
    rn.USED_GLYPHS.clear()
    # The Summer coda is a simultaneous whole-note chord; a project may also
    # write its coda as a rolled arpeggio (spread starts) — draw that normally.
    coda = (bar.n == len(BARS)
            and bool(bar.rh) and bool(bar.lh)
            and all(n.start == 0 for n in bar.rh)
            and all(n.start == 0 for n in bar.lh))
    doc = SvgDoc()
    doc.width = int(W)
    # Reserve headroom from the actual highest note/ledger line of THIS bar,
    # not from a fixed box.  The old fixed 178px canvas clipped high treble
    # notes (and their jianpu digits) above the top edge.
    ys = []
    for events, hand, top in ((bar.rh, "R", RH_TOP), (bar.lh, "L", LH_TOP)):
        ys.extend(rn.y_of(n, hand, top) for n in events)
    top_shift = max(0.0, 16.0 - min(ys)) if ys else 0.0
    base_h = H_CODA if coda else H_NORMAL
    bottom_extra = max(0.0, max(ys) + top_shift + 8.0 - base_h) if ys else 0.0
    doc.height = int(math.ceil(base_h + top_shift + bottom_extra))
    rh_top = RH_TOP + top_shift
    lh_top = LH_TOP + top_shift

    staff_block_lines(doc, 84, W - 12, rh_top)
    staff_block_lines(doc, 84, W - 12, lh_top)
    draw_clef_key_time(doc, rh_top, lh_top, True, bar.key_sig or key)
    for x in (rn.BARS_X0, BAR_RIGHT):
        doc.line(x, rh_top, x, lh_top + rn.STAFF_H, INK, 1.1, 0.78, cap="butt")

    chord_labels(doc, bar, CHORD_BASE + top_shift)

    if coda:
        # Whole-note chord (not black noteheads), matching the poster's ending.
        whole_chord(doc, bar.rh, "R", rh_top)
        whole_chord(doc, bar.lh, "L", lh_top)
        attach_degrees(doc, bar.rh, "R", rh_top, size=12)
        attach_degrees(doc, bar.lh, "L", lh_top, size=12)
    else:
        draw_staff_rests(doc, 0, bar.rh, bar.lh, rh_top, lh_top)
        draw_staff_voice(doc, bar.rh, "R", 0, rh_top)
        draw_staff_voice(doc, bar.lh, "L", 0, lh_top)
        attach_degrees(doc, bar.rh, "R", rh_top)
        attach_degrees(doc, bar.lh, "L", lh_top)
    return doc.render()


def main():
    out = {"C": [], "D": []}
    for key, bars in (("C", C_BARS), ("D", BARS)):
        for i, bar in enumerate(bars):
            svg = render_bar(bar, key)
            uri = "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")
            out[key].append(uri)
            if i in (0, 4, 11, 12):
                (Path("/tmp") / f"nowscore-{key}-{bar.n:02d}.svg").write_text(svg, encoding="utf-8")
    (OUT / "nowscore-snippets.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    for key in out:
        sizes = [len(x) for x in out[key]]
        print(key, "bars", len(sizes), "min", min(sizes), "max", max(sizes), "sum", sum(sizes))
    print("GEOM", "W", int(W), "x0", event_x(0, 0), "x1", event_x(0, 4), "normalH", H_NORMAL, "codaH", H_CODA)


if __name__ == "__main__":
    main()
