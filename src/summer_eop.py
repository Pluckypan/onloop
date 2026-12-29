"""Parse the complete Everyone Piano Summer score (EOP -> MIDI conversion).

The .eop source is Everyone Piano's 3-page full arrangement (uploaded by
`Crystal`, https://www.everyonepiano.cn/Music-6.html).  It was converted with
emizuki/eop2midi.  In this v200 file the note-on velocity carries the hand:
60 = left hand and 100 = right hand.  The converter keeps the file's initial
1.6-second pre-roll, so we subtract the first onset to align bar 1 to 0.
The result is 54 performed bars: the repeat signs/D.S.-al-Coda of the
3-page printed score are already unfolded.  Time signature is 4/4.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path

import mido

MIDI = Path(__file__).resolve().parent / "data" / "summer-eop.mid"
PC = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def _read():
    mid = mido.MidiFile(str(MIDI))
    tick = 0
    active = defaultdict(list)
    raw = []
    for msg in mid.tracks[1]:
        tick += msg.time
        if msg.type == "note_on" and msg.velocity > 0:
            active[(msg.channel, msg.note)].append((tick, msg.velocity))
        elif msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0):
            queue = active[(msg.channel, msg.note)]
            if not queue:
                continue
            start, velocity = queue.pop(0)
            raw.append((start, tick, msg.note, velocity))
    zero = min(start for start, *_ in raw)
    return [(start - zero, end - zero, note, vel) for start, end, note, vel in raw]


_RAW = _read()
BARS = 54
# The printed score marks 1=G from printed measure 19 through 30.  After the
# EOP repeat/D.S. unfolding that is performed bars 24-35 (12 bars).  The only
# C-natural note-writing is inside this region, but absence of C# alone is not
# enough to detect it: bars 24-27/32-35 avoid both C and C#.
G_BARS = list(range(24, 36))

def chords_for_bar(bar):
    """Root + third -> chord symbol; two chord slots (beat 0 and 2) per bar."""
    out = []
    for half in (0, 2):
        lo = (bar - 1) * 1920 + half * 480
        hi = lo + 960
        pc = Counter()
        for start, end, note, vel in _RAW:
            if start < hi and end > lo:
                pc[note % 12] += min(end, hi) - max(start, lo)
        bass = min((n for s, _, n, _ in _RAW if lo <= s < hi), default=None)
        if bass is None:
            continue
        root = bass % 12
        major3 = pc[(root + 4) % 12]
        minor3 = pc[(root + 3) % 12]
        # With no third sounding (intro broken chords) use the diatonic
        # quality of the D-major collection, with E as the raised V.
        minorish = root in {11, 6, 1, 8, 3, 10}
        if major3 > minor3 * 1.2:
            quality = ""
        elif minor3 > major3 * 1.2:
            quality = "m"
        elif minor3 and not major3:
            quality = "m"
        else:
            quality = "m" if minorish else ""
        symbol = PC[root] + quality
        if not out or out[-1][1] != symbol:
            out.append((float(half), symbol))
    return out


def events_for_bar(bar):
    """Return (start_beat, duration_beats, midi, hand) records for one bar."""
    out = []
    for start, end, note, vel in _RAW:
        if (bar - 1) * 1920 <= start < bar * 1920:
            out.append((round((start - (bar - 1) * 1920) / 480, 4),
                        round((end - start) / 480, 4), note,
                        "R" if vel == 100 else "L"))
    return sorted(out, key=lambda x: (x[0], 0 if x[3] == "L" else 1, x[2]))
