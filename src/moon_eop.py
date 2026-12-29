"""Parse the complete Everyone Piano score of 月亮代表我的心 (邓丽君).

Source: https://tw.everyonepiano.com/Music-5446.html (2-page 雙手簡譜)
The site's public .eop was converted with emizuki/eop2midi.  The piece is
40 bars in C major, 4/4, quarter=70.  The MIDI has no channel split, but the
arrangement's two hands are clearly separated by velocity:
    right-hand melody (with a few high chord tones) >= 90
    left-hand broken-chord accompaniment < 90
The converter leaves a 1120-tick lead-in; the first sounded note starts there.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import mido

MIDI = Path(__file__).resolve().parent / "data" / "moon-eop.mid"
BARS = 40
LEAD_IN = 1120  # ticks; first note is at this position in the converted MIDI
# All MIDI durations are shortened by ~28 ticks (a small release gap).  The
# notated values are on the half-beat grid (0.5, 1, 1.5, 2, 2.5, 3, 4 beats).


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
            raw.append((start - LEAD_IN, tick - LEAD_IN, msg.note, velocity))
    return raw


_RAW = _read()


def events_for_bar(bar):
    """Return (start_beat, notated_duration, midi, hand) for one bar."""
    out = []
    for start, end, note, vel in _RAW:
        if (bar - 1) * 1920 <= start < bar * 1920:
            raw_dur = (end - start) / 480.0
            # EOP writes staccato-ish release gaps; restore the written value.
            dur = round((raw_dur + 0.0584) * 2) / 2.0
            beat = round((start - (bar - 1) * 1920) / 480.0, 4)
            out.append((beat, dur, note, "R" if vel >= 90 else "L"))
    return sorted(out, key=lambda x: (x[0], 0 if x[3] == "L" else 1, x[2]))


# LH chord symbols read directly from the score's broken-chord spellings.
# Bars 19, 35 and 39 switch from D (power chord, no written third) to G at beat 2.
CHORDS = {
    1: ["C"], 2: ["C"], 3: ["F"], 4: ["G"], 5: ["C"], 6: ["Em"], 7: ["F"], 8: ["G"],
    9: ["C"], 10: ["Am"], 11: ["D"], 12: ["G"], 13: ["C"], 14: ["Em"], 15: ["F"], 16: ["G"],
    17: ["C"], 18: ["Am"], 19: ["D", "G"], 20: ["C"], 21: ["C"], 22: ["Em"], 23: ["F"], 24: ["C"],
    25: ["C"], 26: ["Em"], 27: ["D"], 28: ["G"], 29: ["C"], 30: ["Em"], 31: ["F"], 32: ["G"],
    33: ["C"], 34: ["Am"], 35: ["D", "G"], 36: ["C"], 37: ["C"], 38: ["Am"], 39: ["D", "G"], 40: ["C"],
}
# Simple phrase blocks.  The first 4 bars are the standard instrumental intro.
SECTIONS = {
    "intro": (1, 4), "theme-a": (5, 20), "chorus": (21, 32), "ending": (33, 40),
}


def section_for(bar):
    if bar <= 4:
        return "前奏"
    if bar <= 20:
        return "主歌"
    if bar <= 32:
        return "副歌"
    return "尾声"


def chords_for_bar(bar):
    labels = CHORDS[bar]
    if len(labels) == 1:
        return [(0.0, labels[0])]
    return [(0.0, labels[0]), (2.0, labels[1])]
