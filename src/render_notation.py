"""Engrave the study-arrangement bars as a dual staff + number-notation system.

Everything is drawn as SVG.  The music font (Bravura) is converted to
ordinary outline paths, so the result is self-contained and reproducible.
"""
from __future__ import annotations

import math
from collections import defaultdict
from xml.sax.saxutils import escape

from glyphs import (
    glyph, glyph_left_baseline, glyph_defs, glyph_info,
    G_CLEF, F_CLEF, BRACE, NOTE_BLACK, NOTE_WHOLE, REST_QUARTER,
    REST_HALF, REST_WHOLE, SHARP, DOT, FERMATA, TIME_4,
)

# ---- page colours ---------------------------------------------------------
INK = "#15352C"
INK_SOFT = "#5C7168"
PAPER = "#F7F1E2"
CARD = "#FFFDF6"
MELODY = "#D7583B"
ACCOMP = "#0E716B"
GOLD = "#F2C14E"
LINE = "#9BAEA3"

# ---- geometry -------------------------------------------------------------
SP = 11.0                    # one staff space, in poster pixels
STAFF_H = 4 * SP
NW = 295 * (4 * SP / 1000)   # black-notehead width in pixels
NH = 250 * (4 * SP / 1000)   # black-notehead height in pixels

BAR_W = 339.5
BARS_X0 = 272.0
BARS_X1 = BARS_X0 + 4 * BAR_W
BARS_PAD = 26.0

# The system function leaves room above the treble staff for ledger-line
# stems (up to B5), chord symbols and bar numbers.
Y_BARNUM = 8.0
Y_CHORD = 31.0
Y_RH_TOP = 100.0
Y_LH_TOP = 180.0
Y_JR = 268.0
Y_JL = 324.0
SYSTEM_H = 360.0

USED_GLYPHS = set()


class SvgDoc:
    def __init__(self):
        self.parts: list[str] = []

    def add(self, s: str):
        self.parts.append(s)

    def rect(self, x, y, w, h, fill, rx=0, stroke="none", sw=1, opacity=None, extra=""):
        op = f' opacity="{opacity}"' if opacity is not None else ""
        self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{op} {extra}/>')

    def line(self, x1, y1, x2, y2, stroke=INK, sw=1.2, opacity=1, dash=None, cap="round"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
                 f'stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}" stroke-linecap="{cap}"{d}/>')

    def circle(self, cx, cy, r, fill="none", stroke="none", sw=1, opacity=1):
        self.add(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}"/>')

    def text(self, x, y, s, size=24, fill=INK, family="Hiragino Sans GB", weight=400,
             anchor="start", italic=False, spacing=None, opacity=1, extra=""):
        st = f'font-family="{family}" font-size="{size}" font-weight="{weight}" fill="{fill}"'
        if italic:
            st += ' font-style="italic"'
        if spacing is not None:
            st += f' letter-spacing="{spacing}"'
        if opacity != 1:
            st += f' opacity="{opacity}"'
        self.add(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" {st} {extra}>{escape(str(s))}</text>')

    def path(self, d, fill="none", stroke="none", sw=1.0, opacity=1, cap="round", join="round"):
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                 f'opacity="{opacity}" stroke-linecap="{cap}" stroke-linejoin="{join}"/>')

    def render(self) -> str:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" '
                f'xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}">\n'
                + glyph_defs(list(USED_GLYPHS)) + "\n" + "\n".join(self.parts) + "\n</svg>\n")

    height = 0
    width = 1700


# ---------------------------------------------------------------------------
# geometry helpers
# ---------------------------------------------------------------------------
def event_x(bar_index: int, beat: float) -> float:
    usable = BAR_W - 2 * BARS_PAD
    return BARS_X0 + bar_index * BAR_W + BARS_PAD + (beat / 4.0) * usable


def staff_y(hand: str, step: int, top: float) -> float:
    """Vertical position for a diatonic staff step (C0=0)."""
    if hand == "R":
        return top + (38 - step) * (SP / 2.0)  # top line F5
    return top + (26 - step) * (SP / 2.0)      # top line A3


def y_of(note, hand: str, top: float) -> float:
    return staff_y(hand, note.step, top)


def staff_block_lines(doc: SvgDoc, x0: float, x1: float, top: float):
    for i in range(5):
        doc.line(x0, top + i * SP, x1, top + i * SP, INK, 0.95, 0.90)


def _g(cp, cx, cy, scale, color):
    USED_GLYPHS.add(cp)
    return glyph(cp, cx, cy, scale, color)


def _gleft(cp, x, baseline, scale, color):
    USED_GLYPHS.add(cp)
    return glyph_left_baseline(cp, x, baseline, scale, color)


def draw_clef_key_time(doc: SvgDoc, rh_top: float, lh_top: float, first: bool, key: str = "D"):
    """Treble + bass clefs, two-sharp key signature, optional 4/4."""
    s = 4 * SP / 1000.0
    # brace
    USED_GLYPHS.add(BRACE)
    brace_scale = (lh_top + STAFF_H - rh_top + 1.0) / 1001.0
    doc.add(_gleft(BRACE, 63.0, lh_top + STAFF_H + 0.2, brace_scale, INK))
    # clefs
    doc.add(_gleft(G_CLEF, 92.0, rh_top + 3.0 * SP, s, INK))
    doc.add(_gleft(F_CLEF, 92.0, lh_top + 1.0 * SP, s, INK))
    # key signature: D major = F# C#; F-sharp major = six sharps
    # (the F-sharp project uses the same six-sharp signature for its
    # D-sharp-minor material); C major has no sharps or flats.
    signatures = {
        "D": {"R": [38, 35], "L": [24, 21]},
        "F#": {"R": [38, 35, 39, 36, 33, 37], "L": [24, 21, 25, 22, 19, 23]},
        "G": {"R": [38], "L": [24]},
        "F": {"R": [34], "L": [20]},
        "C": {"R": [], "L": []},
    }
    sig = signatures.get(key, {"R": [], "L": []})
    for i, step in enumerate(sig["R"]):
        if key == "F":
            doc.text(143.5 + 14.0 * i, staff_y("R", step, rh_top) + SP * 0.78,
                     "♭", size=SP * 1.8, fill=INK, family="Baskerville", weight=700)
        else:
            doc.add(_g(SHARP, 143.5 + 14.0 * i, staff_y("R", step, rh_top), s, INK))
    for i, step in enumerate(sig["L"]):
        if key == "F":
            doc.text(143.5 + 14.0 * i, staff_y("L", step, lh_top) + SP * 0.78,
                     "♭", size=SP * 1.8, fill=INK, family="Baskerville", weight=700)
        else:
            doc.add(_g(SHARP, 143.5 + 14.0 * i, staff_y("L", step, lh_top), s, INK))
    if first:
        # keep the time signature to the right of even a six-sharp key sig
        tx = 196.0 + max(0, len(sig["R"]) - 2) * 14.0
        doc.add(_g(TIME_4, tx, rh_top + 2 * SP, s, INK))
        doc.add(_g(TIME_4, tx + 22.0, rh_top + 2 * SP, s, INK))
        doc.add(_g(TIME_4, tx, lh_top + 2 * SP, s, INK))
        doc.add(_g(TIME_4, tx + 22.0, lh_top + 2 * SP, s, INK))


def ledger_line_ys(hand: str, top: float, step: int) -> list[float]:
    """Ledger lines needed for a note that sits outside the five lines."""
    if hand == "R":
        hi, lo = 38, 30
    else:
        hi, lo = 26, 18
    ys = []
    if step > hi:
        k = hi + 2
        while k <= step:
            ys.append(staff_y(hand, k, top))
            k += 2
    elif step < lo:
        k = lo - 2
        while k >= step:
            ys.append(staff_y(hand, k, top))
            k -= 2
    return ys


def gaps_for_events(events) -> list[tuple[float, float]]:
    """Uncovered beat intervals, assuming no chords except the coda."""
    if not events:
        return [(0.0, 4.0)]
    # Merge intervals to be robust (whole-note chords overlap)
    spans = sorted((n.start, n.start + n.dur) for n in events)
    merged = []
    for s, e in spans:
        if merged and s <= merged[-1][1] + 1e-7:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    gaps = []
    cur = 0.0
    for s, e in merged:
        if s > cur + 1e-7:
            gaps.append((cur, s))
        cur = max(cur, e)
    if cur < 4 - 1e-7:
        gaps.append((cur, 4.0))
    return gaps


def draw_staff_rests(doc: SvgDoc, bar_index: int, rh_events, lh_events, rh_top, lh_top):
    rk = SP / 11.0
    for hand, events, top in (("R", rh_events, rh_top), ("L", lh_events, lh_top)):
        color = INK
        for s, e in gaps_for_events(events):
            if e - s >= 3.99:
                # whole-bar rest: hang from the 4th line (which is top+SP on both staves)
                cx = BARS_X0 + bar_index * BAR_W + BAR_W / 2
                doc.rect(cx - 8.5 * rk, top + SP, 17 * rk, 5.0 * rk, INK)
            else:
                # quarter rests at the centre of each whole beat in the gap
                b = s
                while b < e - 1e-7:
                    if e - b >= 0.999:
                        cx = event_x(bar_index, b + 0.5)
                        doc.add(_g(REST_QUARTER, cx, top + 2 * SP, 4 * SP / 1000.0, color))
                    b += 1
    # barline at the right edge (drawn by caller too)


def draw_dots_for_jianpu(doc: SvgDoc, x: float, base: float, dots: int, color: str, opacity=1.0, size: float = 27):
    # one dot is a small filled circle with a quiet halo-like fill
    k = size / 27.0
    if dots > 0:
        for i in range(dots):
            doc.circle(x, base - 21.0 * k - i * 7.0 * k, 2.6 * k, color, opacity=opacity)
    elif dots < 0:
        for i in range(-dots):
            doc.circle(x, base + 20.0 * k + i * 8.0 * k, 2.6 * k, color, opacity=opacity)


def jianpu_digit(doc: SvgDoc, x: float, base: float, digit: str, dots: int, dur: float,
                  color: str, opacity=1.0, size=27):
    """Draw a jianpu digit with octave dots and duration underlines."""
    # A little cream halo keeps the figure readable over the tinted band.
    doc.rect(x - size * 0.42, base - size * 0.86, size * 0.84, size * 1.06,
             PAPER, rx=4, opacity=0.78)
    doc.text(x, base, digit, size=size, fill=color, family="Baskerville",
             weight=700, anchor="middle", opacity=opacity)
    draw_dots_for_jianpu(doc, x, base, dots, color, opacity=opacity, size=size)
    # duration underlines are drawn per beat group by draw_jianpu_voice


def _tie_pairs(events):
    """Return (attack_index, continuation_index) for tied notes (monophonic)."""
    ev = list(events)
    pairs = []
    for i, a in enumerate(ev):
        if not a.tie_next:
            continue
        target = None
        for j, b in enumerate(ev):
            if j != i and b.hand == a.hand and b.name == a.name and abs(b.start - (a.start + a.dur)) < 1e-6:
                target = j
                break
        if target is not None:
            pairs.append((i, target))
    return pairs


def _draw_staff_voice_mono(doc: SvgDoc, events, hand: str, bar_index: int, top: float):
    """Draw noteheads, stems, beams and ties for one monophonic voice."""
    color = MELODY if hand == "R" else ACCOMP
    ev = sorted(events, key=lambda n: (n.start, n.midi))
    if not ev:
        return
    nw = NW
    k = SP / 11.0
    # y, x per event
    xs = [event_x(bar_index, n.start) for n in ev]
    ys = [y_of(n, hand, top) for n in ev]
    up = hand == "R"
    s_font = 4 * SP / 1000.0

    # ---- ledger lines ----
    for n, x, y in zip(ev, xs, ys):
        for ly in ledger_line_ys(hand, top, n.step):
            doc.line(x - 13.5 * k, ly, x + 13.5 * k, ly, INK, 1.4, 0.95, cap="butt")

    # ---- beams are grouped inside each beat ----
    groups = defaultdict(list)
    long_indices = []
    for i, n in enumerate(ev):
        if n.dur < 0.8:
            groups[int(math.floor(n.start + 1e-7))].append(i)
        else:
            long_indices.append(i)

    stem_x = [x + (nw * 0.43 if up else -nw * 0.43) for x in xs]
    tip_y = [0.0] * len(ev)

    # ---- process beamed groups & short-note stems ----
    def draw_beam_line(i0, i1, offset, thick=4.6 * k):
        # first/last stem x and y are already in stem_x/tip_y
        x0, x1 = stem_x[i0], stem_x[i1]
        y0, y1 = tip_y[i0] + offset, tip_y[i1] + offset
        # extend tiny caps so the beam clearly touches the stems
        xa, xb = x0 - 1.2, x1 + 1.2
        if abs(x1 - x0) < 1e-3:
            # A chord onset has several noteheads at the same x.  There is
            # no sloping beam segment to draw between two such points; the
            # individual stems were already drawn.
            return
        m = (y1 - y0) / (x1 - x0)
        ya = y0 + m * (xa - x0)
        yb = y0 + m * (xb - x0)
        h = thick / 2
        doc.path(f"M {xa:.2f} {ya-h:.2f} L {xb:.2f} {yb-h:.2f} "
                 f"L {xb:.2f} {yb+h:.2f} L {xa:.2f} {ya+h:.2f} Z",
                 fill=color)

    processed = set()
    for bidx, inds in sorted(groups.items()):
        inds = sorted(inds, key=lambda i: ev[i].start)
        processed.update(inds)
        if len(inds) == 1:
            i = inds[0]
            # single short note: a small flag instead of a beam
            tip_y[i] = ys[i] + (-3.3 * SP if up else 3.3 * SP)
            doc.line(stem_x[i], ys[i], stem_x[i], tip_y[i], color, 1.8, cap="butt")
            # hand-drawn flag tail
            dir = -1 if up else 1
            doc.path(f"M {stem_x[i]:.2f} {tip_y[i]:.2f} C {stem_x[i]+9*k:.2f} {tip_y[i]+dir*2*k:.2f}, "
                     f"{stem_x[i]+11*k:.2f} {tip_y[i]-dir*11*k:.2f}, {stem_x[i]+5*k:.2f} {tip_y[i]-dir*18*k:.2f}",
                     stroke=color, sw=2.2)
            continue
        # initial tip positions
        for i in inds:
            tip_y[i] = ys[i] + (-3.4 * SP if up else 3.4 * SP)
        # interpolate a straight beam from first to last tip
        i0, i1 = inds[0], inds[-1]
        if stem_x[i1] != stem_x[i0]:
            m = (tip_y[i1] - tip_y[i0]) / (stem_x[i1] - stem_x[i0])
        else:
            m = 0
        b = tip_y[i0] - m * stem_x[i0]
        minlen = 2.55 * SP
        if up:
            shift = max(0.0, minlen - min(ys[i] - (m * stem_x[i] + b) for i in inds))
            shift_up = -shift
            for i in inds:
                tip_y[i] = m * stem_x[i] + b + shift_up
        else:
            shift = max(0.0, minlen - min((m * stem_x[i] + b) - ys[i] for i in inds))
            for i in inds:
                tip_y[i] = m * stem_x[i] + b + shift
        for i in inds:
            doc.line(stem_x[i], ys[i], stem_x[i], tip_y[i], color, 1.8, cap="butt")
        draw_beam_line(i0, i1, 0)
        # secondary beams for contiguous sixteenths
        run_start = None
        for k, i in enumerate(inds):
            is16 = ev[i].dur <= 0.2501
            if is16 and run_start is None:
                run_start = k
            if (not is16 or k == len(inds) - 1) and run_start is not None:
                run_end = k if not is16 else k
                if is16 and k == len(inds) - 1:
                    run_end = k
                elif not is16:
                    run_end = k - 1
                if run_end > run_start:
                    off = 0.62 * SP * (1 if up else -1)
                    draw_beam_line(inds[run_start], inds[run_end], off, thick=4.1 * k)
                run_start = None
        # if a single 16th stayed inside a group, add its short beam stub
        # (not needed for this arrangement, but harmless to support)

    # ---- long notes (quarter, half, whole) ----
    for i in long_indices:
        n = ev[i]
        if n.dur >= 3.99:
            # whole-note chord; caller draws special coda
            continue
        if n.dur >= 1.99:
            tip_y[i] = ys[i] + (-3.0 * SP if up else 3.0 * SP)
        else:
            tip_y[i] = ys[i] + (-3.45 * SP if up else 3.45 * SP)
        doc.line(stem_x[i], ys[i], stem_x[i], tip_y[i], color, 1.8, cap="butt")

    # ---- noteheads ----
    for i, n in enumerate(ev):
        doc.add(_g(NOTE_BLACK, xs[i], ys[i], s_font, color))
        # tiny light centre dot for open-looking familiarity? keep solid black noteheads.

    # ---- ties ----
    for a, b in _tie_pairs(ev):
        dir = -1 if up else 1  # above by default for melody, below for LH
        ymid = (ys[a] + ys[b]) / 2.0
        # use a tie arc clear of stems: short horizontal span
        x_a, x_b = xs[a] + nw * 0.38, xs[b] - nw * 0.38
        arc = 0.68 * SP * dir
        d = (f"M {x_a:.2f} {ymid:.2f} C {x_a+6*k:.2f} {ymid+arc:.2f}, "
             f"{x_b-6*k:.2f} {ymid+arc:.2f}, {x_b:.2f} {ymid:.2f}")
        doc.path(d, stroke=INK, sw=1.55 * k, opacity=0.92)



def draw_staff_voice(doc: SvgDoc, events, hand: str, bar_index: int, top: float):
    """Chord-tolerant staff voice: one beam/stem skeleton plus extra chord heads.

    The public Piano-Keyboard EOP arrangement puts 1-4 notes at many right-hand
    onsets.  The old renderer expected one note per onset and divided by a
    zero-width beam for chords.  Use the lowest RH note (or highest LH note) as
    the stem anchor, then add the remaining chord noteheads/ledger lines.
    """
    if not events:
        return
    groups = defaultdict(list)
    for n in events:
        groups[round(n.start, 4)].append(n)
    anchors = []
    for start in sorted(groups):
        g = groups[start]
        anchors.append(min(g, key=lambda n: n.midi) if hand == "R"
                       else max(g, key=lambda n: n.midi))
    _draw_staff_voice_mono(doc, anchors, hand, bar_index, top)

    # extra chord notes (same onset as an anchor): noteheads + ledger lines only;
    # the anchor's stem runs past them so they visually belong to the chord.
    anchor_ids = {id(x) for x in anchors}
    color = MELODY if hand == "R" else ACCOMP
    s_font = 4 * SP / 1000.0
    extras = [n for n in events if id(n) not in anchor_ids]
    for n in extras:
        x = event_x(bar_index, n.start)
        y = y_of(n, hand, top)
        for ly in ledger_line_ys(hand, top, n.step):
            doc.line(x - 1.7 * SP, ly, x + 1.7 * SP, ly, INK, 1.25, 0.95, cap="butt")
        doc.add(_g(NOTE_BLACK, x, y, s_font, color))

    # chromatic notes: the digit carries the accidental too; put a sharp by
    # the staff notehead as well (only G-sharp in the D score, F-sharp in C).
    for n in events:
        if n.degree.startswith("#"):
            doc.add(_g(SHARP, event_x(bar_index, n.start) - NW * 1.0,
                       y_of(n, hand, top), s_font * 0.95, INK))

def draw_jianpu_voice(doc: SvgDoc, events, hand: str, bar_index: int, base: float, size: float = 27):
    color = MELODY if hand == "R" else ACCOMP
    ev = sorted(events, key=lambda n: (n.start, n.midi))
    sf = size / 27.0
    # rests
    for s, e in gaps_for_events(events):
        if e - s >= 3.99:
            for k in range(4):
                cx = event_x(bar_index, k + 0.5)
                doc.text(cx, base, "0", size=size, fill=INK_SOFT, family="Baskerville",
                         weight=700, anchor="middle", opacity=0.58)
        else:
            b = s
            while b < e - 1e-7:
                if e - b >= 0.999:
                    cx = event_x(bar_index, b + 0.5)
                    doc.text(cx, base, "0", size=size, fill=INK_SOFT, family="Baskerville",
                             weight=700, anchor="middle", opacity=0.58)
                b += 1

    # digits
    for n in ev:
        cx = event_x(bar_index, n.start)
        op = 0.38 if n.tie else 1.0
        jianpu_digit(doc, cx, base, n.degree, n.dot_shift, n.dur, color, opacity=op, size=size)
        # finger number sits beneath the digit, unless this is a tied continuation
        if n.finger and not n.tie and hand == "R":
            # only print on attacks; small note-like number below the digit
            doc.circle(cx, base + 26.2 * sf, 7.6 * sf, fill=GOLD, opacity=0.95)
            doc.text(cx, base + 29.9 * sf, str(n.finger), size=12 * sf, fill=INK,
                     family="Baskerville", weight=700, anchor="middle")

    # grouped duration underlines (the jianpu equivalent of beams)
    groups = defaultdict(list)
    for idx, n in enumerate(ev):
        if n.dur < 0.8:
            groups[int(math.floor(n.start + 1e-7))].append(idx)
    for inds in groups.values():
        inds = sorted(inds, key=lambda k: ev[k].start)
        x0 = event_x(bar_index, ev[inds[0]].start) - 10.5 * sf
        x1 = event_x(bar_index, ev[inds[-1]].start) + 10.5 * sf
        doc.line(x0, base + 6.5 * sf, x1, base + 6.5 * sf, color, 1.65 * sf, 0.95, cap="butt")
        run = None
        for k, idx in enumerate(inds):
            is16 = ev[idx].dur <= 0.2501
            if is16 and run is None:
                run = k
            if (not is16 or k == len(inds) - 1) and run is not None:
                end = k if is16 else k - 1
                if end >= run:
                    xa = event_x(bar_index, ev[inds[run]].start) - 10.5 * sf
                    xb = event_x(bar_index, ev[inds[end]].start) + 10.5 * sf
                    doc.line(xa, base + 11.5 * sf, xb, base + 11.5 * sf, color, 1.65 * sf, 0.95, cap="butt")
                run = None

    # ties in jianpu
    for a, b in _tie_pairs(ev):
        x1 = event_x(bar_index, ev[a].start)
        x2 = event_x(bar_index, ev[b].start)
        top_dot = max(ev[a].dot_shift, 0) > 0 or max(ev[b].dot_shift, 0) > 0
        lift = (34 if top_dot else 27) * sf
        d = (f"M {x1:.2f} {base-lift:.2f} Q {(x1+x2)/2:.2f} {base-lift-15*sf:.2f}, "
             f"{x2:.2f} {base-lift:.2f}")
        doc.path(d, stroke=color, sw=1.35 * sf, opacity=0.9)


def draw_chord_labels(doc: SvgDoc, bar: Bar, bar_index: int, base_y: float, barnum_y: float = 0.0):
    chords = list(bar.chords)
    # show each distinct chord once per half-bar (skip repeated chord symbol)
    prev = None
    for beat, ch in chords:
        if ch == prev:
            continue
        prev = ch
        label = ch.replace("F#m", "F♯m").replace("F#", "F♯").replace("#", "♯")
        x = event_x(bar_index, beat) - 3
        # tiny leading tick
        doc.circle(x - 9, base_y - 7, 2.3, MELODY if beat == 0 else INK_SOFT)
        doc.text(x, base_y, label, size=20, fill=INK, family="Baskerville",
                 weight=700, anchor="start", italic=True)
    # bar number
    doc.text(BARS_X0 + bar_index * BAR_W + 2, barnum_y + 9,
             f"{bar.n:02d}", size=15.5, fill=INK_SOFT, family="Hiragino Sans GB", weight=600,
             anchor="start", spacing=0.8)


def draw_system(doc: SvgDoc, bars, top: float, first: bool = False, key: str = "D"):
    """Draw bars (normally 4) starting at absolute y=`top`."""
    rh_top = top + Y_RH_TOP
    lh_top = top + Y_LH_TOP
    jr = top + Y_JR
    jl = top + Y_JL
    # faint band behind number notation
    doc.rect(80, top + 236, 1550, 104, "#EFE8D7", rx=18, opacity=0.75)
    # staff lines
    staff_block_lines(doc, 84, BARS_X1, rh_top)
    staff_block_lines(doc, 84, BARS_X1, lh_top)
    draw_clef_key_time(doc, rh_top, lh_top, first, key)
    # barlines / separators
    for i in range(len(bars) + 1):
        x = BARS_X0 + i * BAR_W
        doc.line(x, rh_top, x, lh_top + STAFF_H, INK, 1.15, 0.78, cap="butt")
    # one shared terminal at right
    doc.line(BARS_X1, rh_top, BARS_X1, lh_top + STAFF_H, INK, 1.15, 0.78, cap="butt")
    for i, bar in enumerate(bars):
        # clear the bar number zone (already drawn via text)
        draw_chord_labels(doc, bar, i, top + Y_CHORD, top + Y_BARNUM)
        draw_staff_rests(doc, i, bar.rh, bar.lh, rh_top, lh_top)
        draw_staff_voice(doc, bar.rh, "R", i, rh_top)
        draw_staff_voice(doc, bar.lh, "L", i, lh_top)
        draw_jianpu_voice(doc, bar.rh, "R", i, jr)
        draw_jianpu_voice(doc, bar.lh, "L", i, jl)
    # labels at far left of the number-notation band
    doc.text(104, jr + 8, "右手 · 简谱", size=13.5, fill=MELODY, weight=600, anchor="start")
    doc.text(104, jl + 8, "左手 · 简谱", size=13.5, fill=ACCOMP, weight=600, anchor="start")
    return SYSTEM_H


def draw_coda(doc: SvgDoc, bar, top: float, key: str = "D"):
    """A short single-bar coda chord with a callout panel."""
    rh_top = top + 74
    lh_top = top + 150
    x0 = 84
    x1 = 646
    staff_block_lines(doc, x0, x1, rh_top)
    staff_block_lines(doc, x0, x1, lh_top)
    draw_clef_key_time(doc, rh_top, lh_top, False, key)
    doc.line(BARS_X0, rh_top, BARS_X0, lh_top + STAFF_H, INK, 1.15, 0.82, cap="butt")
    doc.line(614, rh_top, 614, lh_top + STAFF_H, INK, 2.2, 0.9, cap="butt")
    doc.line(621, rh_top, 621, lh_top + STAFF_H, INK, 1.0, 0.9, cap="butt")
    s_font = 4 * SP / 1000.0
    USED_GLYPHS.add(NOTE_WHOLE)
    cx = BARS_X0 + 112
    for n in bar.rh:
        y = y_of(n, "R", rh_top)
        for ly in ledger_line_ys("R", rh_top, n.step):
            doc.line(cx - 20, ly, cx + 20, ly, INK, 1.4, 0.95, cap="butt")
        doc.add(_g(NOTE_WHOLE, cx, y, s_font, MELODY))
    for n in bar.lh:
        y = y_of(n, "L", lh_top)
        for ly in ledger_line_ys("L", lh_top, n.step):
            doc.line(cx - 20, ly, cx + 20, ly, INK, 1.4, 0.95, cap="butt")
        doc.add(_g(NOTE_WHOLE, cx, y, s_font, ACCOMP))
    USED_GLYPHS.add(FERMATA)
    doc.add(_g(FERMATA, cx, rh_top - 3.6 * SP, s_font * 0.95, GOLD))
    # bar number / tempo-ish caption above
    doc.text(BARS_X0 + 2, rh_top - 60, "13", size=15, fill=INK_SOFT,
             family="Baskerville", weight=700)
    doc.text(BARS_X0 + 30, rh_top - 60, "尾声 · 四拍长音", size=18, fill=INK_SOFT, weight=600)
    # callout panel
    px, py, pw, ph = 690, top + 26, 900, 230
    doc.rect(px, py, pw, ph, CARD, rx=26, stroke="#E4DAC3", sw=1.5)
    doc.rect(px, py, 7, ph, GOLD, rx=3.5)
    if key == "C":
        chord_label, lh_text, rh_text, read_text = "C", "C2 · E2 · G2 · C3", "C4 · E4", "C · E · G"
    else:
        chord_label, lh_text, rh_text, read_text = "D", "D2 · F♯2 · A2 · D3", "D4 · F♯4", "D · F♯ · A"
    doc.text(px + 34, py + 42, f"最后一下：{chord_label} 大三和弦", size=32, fill=INK, weight=600)
    doc.text(px + 34, py + 86, "左手", size=17, fill=ACCOMP, weight=700)
    doc.text(px + 82, py + 86, lh_text, size=25, fill=ACCOMP, family="Baskerville", weight=700)
    doc.text(px + 330, py + 86, "右手", size=17, fill=MELODY, weight=700)
    doc.text(px + 378, py + 86, rh_text, size=25, fill=MELODY, family="Baskerville", weight=700)
    doc.text(px + 34, py + 126, "两只手一起落下，按住四拍；让踏板和余音自然消失。", size=19, fill=INK, weight=400)
    doc.text(px + 34, py + 164, f"简谱同时读 1 · 3 · 5，五线谱读 {read_text} ——同一个 {chord_label} 大三和弦。", size=19, fill=INK, weight=400)
    doc.text(px + 34, py + 204, "先做「呼吸」：抬手 → 同时落键 → 数 1 2 3 4 → 慢慢抬踏板。", size=19, fill=INK_SOFT, weight=400)
    # tiny chord diagram: 3 stacked circles
    doc.text(px + pw - 72, py + 61, chord_label, size=64, fill=GOLD, family="Baskerville", weight=700,
             anchor="middle", italic=True)
    doc.text(px + pw - 72, py + 88, "MAJOR", size=12, fill=INK_SOFT, family="Baskerville",
             weight=700, anchor="middle", spacing=2)
    return 286.0
