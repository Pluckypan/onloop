"""The full 40-bar Moon Represents My Heart (月亮代表我的心) arrangement.

All notes come from Everyone Piano's two-page 鄧麗君 EOP score (0005446):
right-hand melody plus the left-hand broken-chord accompaniment, in C major,
4/4 at quarter=70.  The EOP events are separated into hands by their velocity:
melody >= 90, accompaniment < 90 (this matches the printed two-hand layout).
The parsed duration includes EOP's small release gap; we restore written
durations to the half-beat grid used by the score.
"""
from __future__ import annotations

from dataclasses import replace
from notes import Note, Bar
import moon_eop as me

SHARP_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def build_bars():
    bars = []
    for n in range(1, me.BARS + 1):
        rh, lh = [], []
        for beat, dur, midi, hand in me.events_for_bar(n):
            note = Note(SHARP_NAMES[midi % 12] + str(midi // 12 - 1), beat, dur,
                        hand, tonic=60)
            (rh if hand == "R" else lh).append(note)
        rh.sort(key=lambda x: (x.start, x.midi))
        lh.sort(key=lambda x: (x.start, x.midi))
        if n == 11:
            # Printed bar 11 has LH 2–6–2–♯4–6–; the A4 (degree 6) is held
            # for two beats.  The EOP performance shortened that note to one
            # beat, so restore the written dash before making the score.
            lh = [replace(x, dur=2.0) if abs(x.start - 2.0) < 1e-6 and x.midi == 69
                  else x for x in lh]
        section = me.section_for(n)
        bars.append(Bar(n, section, section, me.chords_for_bar(n), rh, lh,
                        key_sig="C"))
    return bars


BARS = build_bars()
