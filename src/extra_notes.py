"""Autumn / Wedding companion EOP notes for the ON LOOP songbook.

Sources:
  * 秋日私语 - Everyone Piano Music-10298, 「C调简单版」 2 pages.
  * 梦中的婚礼 - Everyone Piano EOPM-316 companion .eop, 「C调简版」.

Canon is intentionally NOT built here: the earlier Everyone Piano
「三声部简单版」 was the wrong arrangement.  Its replacement is the literal
Tan8 《卡农（成人易学难度版）》 transcription in ``canon_tan8.py``.

Each .eop was converted to MIDI with emizuki/eop2midi.  Their source metadata
(hand timing, velocity grouping, written ledger) is preserved below.

Hand mapping
  autumn: velocity >= 90 is right-hand melody; < 90 is left hand.
  wedding-c: eop2midi wrote the left-hand layer with velocity 0.  This file is
          special: every note_on (even velocity 0) is an onset and is paired
          with the following note_off; all velocity-0 notes are left hand.

The source EOPs have small EOP release gaps; we add them back to get written
durations.  Autumn's printed edition has one 2/4 bar (measure 22).  As this
practice app's bar grid is 4 beats, that arrangement is re-barred by absolute
time into 4-beat study bars (音高、时值、顺序不变; only the barlines reflow).
"""
from __future__ import annotations

from collections import defaultdict
import math
from dataclasses import dataclass
from pathlib import Path

import mido
from notes import Note, Bar

DATA = Path(__file__).resolve().parent / "data"
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


@dataclass
class _Song:
    key: str
    file: str
    add_dur: float
    include_zero_note_on: bool
    rebar: bool
    id: str


SONGS = [
    _Song("autumn", "autumn.mid", 0.05, False, True, "autumn"),
    _Song("wedding", "wedding-c.mid", 0.10, True, False, "wedding"),
]


def _read(path, add_dur, include_zero):
    mid = mido.MidiFile(str(path))
    tick = 0
    active = defaultdict(list)
    raw = []
    for msg in mid.tracks[1]:
        tick += msg.time
        if msg.type == "note_on" and (include_zero or msg.velocity > 0):
            active[(msg.channel, msg.note)].append(tick)
        elif msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0 and not include_zero):
            queue = active[(msg.channel, msg.note)]
            if not queue:
                continue
            start = queue.pop(0)
            raw.append([start, max(1, tick - start), msg.note])
    zero = min(x[0] for x in raw)
    return [(a - zero, b - zero, n, round((b - a) / 480.0 + add_dur, 4))
            for a, b, n in raw]


def _hand(song, midi, velocity):  # velocity is reconstructed below
    if song.key == "autumn":
        return "R" if velocity >= 90 else "L"
    if song.key == "canon":
        return "R" if velocity >= 90 else "L"
    if song.key == "wedding":
        return "R" if velocity > 0 else "L"
    raise KeyError(song.key)


def load_events(song):
    """Return events (start_beat_after_offset, dur, midi, hand), all in 4/4-time units."""
    mid = mido.MidiFile(str(DATA / song.file))
    tick = 0
    active = defaultdict(list)
    raw = []
    for msg in mid.tracks[1]:
        tick += msg.time
        if msg.type == "note_on" and (song.include_zero_note_on or msg.velocity > 0):
            active[(msg.channel, msg.note)].append((tick, msg.velocity))
        elif msg.type == "note_off" or (msg.type == "note_on" and msg.velocity == 0 and not song.include_zero_note_on):
            queue = active[(msg.channel, msg.note)]
            if not queue:
                continue
            start, velocity = queue.pop(0)
            dur = round((tick - start) / 480.0 + song.add_dur, 4)
            raw.append((start, dur, msg.note, velocity))
    zero = min(x[0] for x in raw)
    out = []
    for start, dur, midi, velocity in raw:
        beat = (start - zero) / 480.0
        if song.rebar:
            bar0 = int(beat // 4)
            local = round(beat - bar0 * 4, 4)
        else:
            bar0 = int(beat // 4)
            local = round(beat - bar0 * 4, 4)
        # cross-bar sustain is left as a written duration.  The app allows
        # the beginning of a bar to carry its tie-length within/over the bar;
        # noteheads always start in this bar.
        out.append((bar0, local, dur, midi, _hand(song, midi, velocity)))
    return out


def _chord_guess(bar, events_all):
    # Placeholder: use the bass pitch class as the chord label until curated
    # per-song maps below; see CHORDS.
    pass


# ---------------------------------------------------------------- chords
def _chord_quality(pcs, root):
    m3 = pcs.get((root + 3) % 12, 0)
    M3 = pcs.get((root + 4) % 12, 0)
    if m3 > M3 * 1.25:
        return "m"
    if M3 > m3 * 1.25:
        return ""
    if m3 and not M3:
        return "m"
    return ""


def auto_chords(bars):
    out = []
    for b in bars:
        # Weight by sounding time, take all notes.  Bass is the lowest left
        # hand pitch near the start of the study bar.
        pc = defaultdict(float)
        for n in b.rh + b.lh:
            pc[n.midi % 12] += n.dur
        lh = sorted(b.lh, key=lambda x: (x.start, x.midi))
        bass = (lh[0].midi if lh else min((n.midi for n in b.rh), default=60)) % 12
        root = bass
        q = _chord_quality(pc, root)
        out.append((0.0, NAMES[root] + q))
    return out


def _make_bars(events, sections, total_bars):
    by = defaultdict(lambda: {"R": [], "L": []})
    for b, local, dur, midi, hand in events:
        if b < 0 or b >= total_bars:
            continue
        name = NAMES[midi % 12] + str(midi // 12 - 1)
        by[b][hand].append(Note(name, local, dur, hand, tonic=60))
    bars = []
    for i in range(total_bars):
        rh = sorted(by[i]["R"], key=lambda x: (x.start, x.midi))
        lh = sorted(by[i]["L"], key=lambda x: (x.start, x.midi))
        section = next((s for (lo, hi, s) in sections if lo <= i + 1 <= hi), "尾声")
        bars.append(Bar(i + 1, section, section, [], rh, lh, key_sig="C"))
    return bars


SECTIONS = {
    "autumn": [(1, 2, "前奏"), (3, 14, "前段"), (15, 21, "中段"), (22, 27, "尾声")],
    "wedding": [(1, 8, "前段"), (9, 24, "中段"), (25, 36, "后段"), (37, 43, "尾声")],
}

SONG_DATA = {}
for _song in SONGS:
    _events = load_events(_song)
    _max_end = max(local + dur + b * 4 for b, local, dur, midi, hand in _events)
    _n = math.ceil(_max_end / 4 - 1e-9)
    _bars = _make_bars(_events, SECTIONS[_song.key], _n)
    # Chord symbols from these denser EOP markings were not unambiguous
    # enough to publish; keep the field blank instead of printing guessed
    # harmony.  The actual notes and bass remain in every bar.
    for b in _bars:
        b.chords = []
    SONG_DATA[_song.key] = {"bars": _bars, "bars_count": _n, "events": _events}
    # _chord_guess placeholder kept for external debug; nothing uses it.

AUTUMN_BARS = SONG_DATA["autumn"]["bars"]
WEDDING_BARS = SONG_DATA["wedding"]["bars"]

# The real Tan8 Canon is a separate, literal transcription.  Keep the key in
# SONG_DATA so existing callers can still use one map for all three extras.
import canon_tan8 as _canon_tan8  # noqa: E402  (defined after the EOP parser)

SONG_DATA["canon"] = {
    "bars": _canon_tan8.BARS,
    "bars_count": len(_canon_tan8.BARS),
    "events": None,
    "source": "tan8",
}
CANON_BARS = _canon_tan8.BARS
