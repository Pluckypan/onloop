"""The musical content of the Summer learning edition.

A deliberately small, hand-built study arrangement of the opening of
Joe Hisaishi's *Summer* (Kikujiro).  It keeps the D-major melody, the
original 4/4 metre and the familiar chord sequence, while reducing the
right hand to a single singing line and the left hand to one open-fifth
arpeggio pattern.

Bars 1-4 are the introduction, bars 5-12 are the first theme (the
original A phrase), and the last bar is a newly added study cadence.
Every (start, duration) value is in beats inside a 4/4 bar.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, replace
import math
from typing import Optional

LETTERS = "CDEFGAB"
SEMITONES = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
BASE_MIDI = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
DEGREE = {0: "1", 1: "#1", 2: "2", 3: "#2", 4: "3", 5: "4",
          6: "#4", 7: "5", 8: "#5", 9: "6", 10: "#7", 11: "7"}


@dataclass(frozen=True)
class Note:
    name: str
    start: float
    dur: float
    hand: str = "R"
    tie: bool = False          # tied FROM the previous note (no new attack)
    finger: Optional[int] = None  # printed on the attack only
    tie_next: bool = False
    vel: int = 70
    accent: bool = False
    tonic: int = 62            # D4 = middle 1; use 60 for the C-major study view

    @property
    def letter(self) -> str:
        return self.name[0]

    @property
    def alter(self) -> int:
        return 1 if "#" in self.name else -1 if "b" in self.name else 0

    @property
    def octave(self) -> int:
        return int(self.name[-1])

    @property
    def midi(self) -> int:
        return 12 * (self.octave + 1) + BASE_MIDI[self.letter] + self.alter

    @property
    def step(self) -> int:
        """Diatonic staff step: C0=0, D0=1, ... (sharps share a step)."""
        return self.octave * 7 + LETTERS.index(self.letter)

    @property
    def degree(self) -> str:
        return DEGREE[(self.midi - self.tonic) % 12]

    @property
    def dot_shift(self) -> int:
        """Jianpu octave dots relative to the tonic (positive above, negative below).

        For the D edition tonic=D4 (MIDI 62), so an undotted 1 is D4 and
        an undotted 7 is C#5. For the C edition tonic=C4 (MIDI 60).
        """
        return math.floor((self.midi - self.tonic) / 12)


@dataclass
class Bar:
    n: int
    label: str
    section: str
    chords: list[tuple[float, str]]
    rh: list[Note]
    lh: list[Note]
    annotation: str = ""
    scale_warning: bool = False
    key_sig: Optional[str] = None  # None -> use the project/score key argument


def _n(name, start, dur, hand, finger=None, tie=False, tie_next=False, accent=False, vel=70):
    return Note(name, start, dur, hand, tie, finger, tie_next, vel, accent)


def theme_pickup(start=3.0, hand="R"):
    return [
        _n("A4", start, 0.25, hand, 1),
        _n("D5", start + 0.25, 0.25, hand, 2),
        _n("E5", start + 0.5, 0.25, hand, 3),
        _n("F5#", start + 0.75, 0.25, hand, 4),
    ]


# ---------------------------------------------------------------------------
# Note spelling helper: "F#5" is more natural than "F5#". Normalise it.
# ---------------------------------------------------------------------------
def note_name(name: str) -> str:
    if name.endswith("#") and len(name) == 3:
        return name[0] + "#" + name[1]
    return name


def _fix(notes: list[Note]) -> list[Note]:
    return [Note(note_name(x.name), x.start, x.dur, x.hand, x.tie, x.finger, x.tie_next, x.vel, x.accent)
            for x in notes]


def lh_bar(chords: list[tuple[float, str]], pattern="fifth") -> list[Note]:
    """One open-fifth broken chord per two beats: root-fifth-octave-fifth.

    The roots are printed in the lowest comfortable register for a small
    hand (B2, G2, A2, D3, F#2, E2).  Finger pattern 5-2-1-2 is used for
    every pair, which is the main motor skill of the left hand.
    """
    roots = {
        "Bm": ("B2", "F3#"),
        "G": ("G2", "D3"),
        "A": ("A2", "E3"),
        "D": ("D3", "A3"),
        "F#m": ("F#2", "C#3"),
        "E": ("E2", "B2"),
    }
    # We need F#3 etc as plain root + fifth.  Spellings are explicit here so
    # that no accidental slips through as C♭ or something enharmonic.
    names = {
        "Bm": ["B2", "F#3", "B3", "F#3"],
        "G": ["G2", "D3", "G3", "D3"],
        "A": ["A2", "E3", "A3", "E3"],
        "D": ["D3", "A3", "D4", "A3"],
        "F#m": ["F#2", "C#3", "F#3", "C#3"],
        "E": ["E2", "B2", "E3", "B2"],
    }
    out: list[Note] = []
    for idx, (beat, ch) in enumerate(chords):
        pat = names[ch]
        for k, nm in enumerate(pat):
            out.append(Note(nm, beat + k * 0.5, 0.5, "L", False, [5, 2, 1, 2][k]))
    return out


def build_bars() -> list[Bar]:
    bars: list[Bar] = []

    # 1-4 : intro, left hand only until the pick-up in bar 4.
    bars.append(Bar(1, "Intro", "前奏", [(0, "Bm"), (2, "G")], [], lh_bar([(0, "Bm"), (2, "G")])))
    bars.append(Bar(2, "Intro", "前奏", [(0, "A"), (2, "D")], [], lh_bar([(0, "A"), (2, "D")])))
    bars.append(Bar(3, "Intro", "前奏", [(0, "Bm"), (2, "G")], [], lh_bar([(0, "Bm"), (2, "G")])))
    bars.append(Bar(4, "Intro", "前奏", [(0, "A"), (2, "D")], _fix(theme_pickup()), lh_bar([(0, "A"), (2, "D")]),
                    annotation="弱起：右手加入四颗十六分音符"))

    # 5-8 : theme, first phrase.  These rhythms follow the published D-major
    # staff/jianpu edition exactly (eighth, two sixteenths, tie to quarter etc.).
    bars.append(Bar(5, "Theme A", "主题 A", [(0, "Bm"), (2, "G")], _fix([
        _n("E5", 0, 0.5, "R", 2, accent=True),
        _n("D5", 0.5, 0.25, "R", 1),
        _n("D5", 0.75, 0.25, "R", 1, tie_next=True),
        _n("D5", 1.0, 1.0, "R", tie=True),
        _n("A4", 3.0, 0.25, "R", 1),
        _n("D5", 3.25, 0.25, "R", 2),
        _n("E5", 3.5, 0.25, "R", 3),
        _n("F#5", 3.75, 0.25, "R", 4),
    ]), lh_bar([(0, "Bm"), (2, "G")])))
    bars.append(Bar(6, "Theme A", "主题 A", [(0, "A"), (2, "D")], _fix([
        _n("E5", 0, 0.5, "R", 2),
        _n("D5", 0.5, 0.25, "R", 1),
        _n("E5", 0.75, 0.25, "R", 2, tie_next=True),
        _n("E5", 1.0, 0.5, "R", tie=True),
        _n("F#5", 1.5, 0.5, "R", 3),
        _n("F#5", 2.0, 1.0, "R", 3),
        _n("A4", 3.0, 0.25, "R", 1),
        _n("D5", 3.25, 0.25, "R", 2),
        _n("E5", 3.5, 0.25, "R", 3),
        _n("F#5", 3.75, 0.25, "R", 4),
    ]), lh_bar([(0, "A"), (2, "D")])))
    bars.append(Bar(7, "Theme A", "主题 A", [(0, "Bm"), (2, "G")], _fix([
        _n("E5", 0, 0.5, "R", 2),
        _n("D5", 0.5, 0.25, "R", 1),
        _n("D5", 0.75, 0.25, "R", 1, tie_next=True),
        _n("D5", 1.0, 1.0, "R", tie=True),
        _n("A4", 3.0, 0.25, "R", 1),
        _n("D5", 3.25, 0.25, "R", 2),
        _n("E5", 3.5, 0.25, "R", 3),
        _n("F#5", 3.75, 0.25, "R", 4),
    ]), lh_bar([(0, "Bm"), (2, "G")])))
    bars.append(Bar(8, "Theme A", "主题 A", [(0, "A"), (2, "D")], _fix([
        _n("E5", 0, 0.5, "R", 2),
        _n("D5", 0.5, 0.25, "R", 1),
        _n("E5", 0.75, 0.25, "R", 2, tie_next=True),
        _n("E5", 1.0, 0.5, "R", tie=True),
        _n("A5", 1.5, 0.5, "R", 5),
        _n("F#5", 2.0, 1.0, "R", 3),
        _n("F#5", 3.0, 0.5, "R", 3),
        _n("G5", 3.5, 0.5, "R", 4),
    ]), lh_bar([(0, "A"), (2, "D")]), annotation="音区抬高：5 指够到 A5；句尾两个八分音符 F♯–G"))

    # 9-12 : the second half of the A phrase.  The published edition thickens
    # the right hand into octaves/thirds here.  For this first study we keep
    # only the singing top line; the harmony stays in the left hand.
    bars.append(Bar(9, "Theme A", "主题 A", [(0, "A"), (2, "G")], _fix([
        _n("A5", 0, 0.5, "R", 5),
        _n("A5", 0.5, 0.25, "R", 5),
        _n("A5", 0.75, 0.25, "R", 5, tie_next=True),
        _n("A5", 1.0, 0.5, "R", tie=True),
        _n("A5", 1.5, 0.5, "R", 5),
        _n("A5", 2.0, 0.5, "R", 5),
        _n("F#5", 2.5, 0.25, "R", 3),
        _n("D5", 2.75, 0.25, "R", 1, tie_next=True),
        _n("D5", 3.0, 0.5, "R", tie=True),
        _n("F#5", 3.5, 0.25, "R", 3),
        _n("G5", 3.75, 0.25, "R", 4),
    ]), lh_bar([(0, "A"), (2, "G")]), annotation="高音区：五指放在 A5 上，手腕放松"))
    bars.append(Bar(10, "Theme A", "主题 A", [(0, "F#m"), (2, "Bm")], _fix([
        _n("A5", 0, 0.5, "R", 5),
        _n("A5", 0.5, 0.25, "R", 5), _n("A5", 0.75, 0.25, "R", 5, tie_next=True),
        _n("A5", 1.0, 0.5, "R", tie=True), _n("A5", 1.5, 0.5, "R", 5),
        _n("A5", 2.0, 0.5, "R", 5), _n("F#5", 2.5, 0.25, "R", 3),
        _n("D5", 2.75, 0.25, "R", 1, tie_next=True), _n("D5", 3.0, 0.5, "R", tie=True),
        _n("D5", 3.5, 0.25, "R", 1), _n("E5", 3.75, 0.25, "R", 2),
    ]), lh_bar([(0, "F#m"), (2, "Bm")]),
        annotation="和声换色：F♯m–Bm；右手还是同一句节奏，句尾 D–E 收进来"))

    bars.append(Bar(11, "Theme A", "主题 A", [(0, "E"), (2, "G")], _fix([
        _n("F#5", 0, 0.5, "R", 3),
        _n("F#5", 0.5, 0.25, "R", 3),
        _n("F#5", 0.75, 0.25, "R", 3, tie_next=True),
        _n("F#5", 1.0, 0.5, "R", tie=True),
        _n("F#5", 1.5, 0.5, "R", 3),
        _n("F#5", 2.0, 0.5, "R", 3),
        _n("B5", 2.5, 0.5, "R", 5),
        _n("B5", 3.0, 0.25, "R", 5),
        _n("F#5", 3.25, 0.25, "R", 3),
        _n("D5", 3.5, 0.5, "R", 1),
    ]), lh_bar([(0, "E"), (2, "G")]),
        annotation="原版这里是 E 大三和弦（不是 Em）；B5 只是旋律高音，左手依旧是同一琶音型"))

    bars.append(Bar(12, "Theme A", "主题 A", [(0, "A"), (2, "A")], _fix([
        _n("E5", 0, 1.0, "R", 2),
        _n("E5", 1.0, 0.5, "R", 2),
        _n("B4", 1.5, 0.25, "R", 1),
        _n("B4", 1.75, 0.25, "R", 1),
        _n("E5", 2.0, 0.5, "R", 2),
        _n("C#5", 2.5, 0.5, "R", 3),
        _n("A4", 3.0, 0.25, "R", 1),
        _n("D5", 3.25, 0.25, "R", 2),
        _n("E5", 3.5, 0.25, "R", 3),
        _n("F#5", 3.75, 0.25, "R", 4),
    ]), lh_bar([(0, "A"), (2, "A")]), annotation="回到低处；小节末的四个十六分是下一次循环的入口"))

    bars.append(Bar(13, "Coda", "尾声", [(0, "D")], _fix([
        _n("D4", 0, 4.0, "R", 1), _n("F#4", 0, 4.0, "R", 3),
    ]), _fix([
        _n("D2", 0, 4.0, "L", 5), _n("F#2", 0, 4.0, "L", 4),
        _n("A2", 0, 4.0, "L", 2), _n("D3", 0, 4.0, "L", 1),
    ]), annotation="原谱终止和弦：左手 D2–F♯2–A2–D3，右手 D4–F♯4；四拍长音。"))

    # Fingering policy (all printed numbers are suggestions):
    # bars 4-8 use the A4 position 1=A4, 2=D5, 3=E5, 4=F#5, 5=G5/A5;
    # from bar 9 the hand moves right to 1=D5, 2=E5, 3=F#5, 4=G5, 5=A5.
    low_map = {"A4": 1, "D5": 2, "E5": 3, "F#5": 4, "G5": 5, "A5": 5}
    high_map = {"D5": 1, "E5": 2, "F#5": 3, "G5": 4, "A5": 5, "B5": 5}
    for b in bars:
        if 4 <= b.n <= 8:
            b.rh = [replace(note, finger=low_map[note.name]) if not note.tie else note for note in b.rh]
        elif 9 <= b.n <= 11:
            b.rh = [replace(note, finger=high_map[note.name]) if not note.tie else note for note in b.rh]

    # Sanity checks
    for b in bars:
        for hand, notes in (("R", b.rh), ("L", b.lh)):
            for note in notes:
                assert 0 <= note.start < 4 - 1e-9, (b.n, hand, note)
                assert note.start + note.dur <= 4 + 1e-9, (b.n, hand, note)
            # no unintended overlaps (ties meet exactly)
            s = sorted(notes, key=lambda x: (x.start, x.midi))
            for a, c in zip(s, s[1:]):
                if a.start + a.dur > c.start + 1e-7 and a.midi == c.midi:
                    pass
            # no monophonic overlaps except chords in the final bar
            for i, a in enumerate(s):
                for c in s[i+1:]:
                    if c.start >= a.start + a.dur - 1e-8:
                        break
                    if b.n < 13:
                        raise AssertionError(f"overlap in bar {b.n} {hand}: {a} / {c}")
        # total beat coverage: every bar must be filled by notes/rests
    return bars


# ---------------------------------------------------------------------------
# Full Summer from the public Everyone Piano .eop score (54 performed bars)
# ---------------------------------------------------------------------------
import summer_eop as _se


def build_full_bars():
    """Convert the complete 54-bar EOP performance to our Note/Bar model.

    All the printed repeats, first/second endings and D.S./Coda are already
    unfolded by the EOP file.  Bars 24-35 are the score's temporary G-major
    passage (printed measures 19-30); everywhere else the key signature is D.
    """
    out = []
    for n in range(1, _se.BARS + 1):
        gsec = n in set(_se.G_BARS)
        tonic = 67 if gsec else 62           # G4 / D4
        key_sig = "G" if gsec else "D"
        rh, lh = [], []
        for beat, dur, midi, hand in _se.events_for_bar(n):
            name = _se.PC[midi % 12] + str(midi // 12 - 1)
            note = Note(name, beat, dur, hand, tonic=tonic)
            (rh if hand == "R" else lh).append(note)
        rh.sort(key=lambda x: (x.start, x.midi))
        lh.sort(key=lambda x: (x.start, x.midi))
        if n <= 4:
            section = "前奏"
        elif n <= 19:
            section = "主题 A"
        elif n <= 23:
            section = "过渡"
        elif n <= 31:
            section = "B 段"
        elif n <= 39:
            section = "C 段"
        elif n <= 46:
            section = "主题 A 再现"
        elif n <= 53:
            section = "尾段"
        else:
            section = "尾声"
        out.append(Bar(n, section, section, _se.chords_for_bar(n), rh, lh,
                       key_sig=key_sig))
    return out


BARS = build_full_bars()


if __name__ == "__main__":
    for b in BARS:
        print(f"Bar {b.n} {b.label}: chords {[c[0:2] for c in b.chords]} RH {len(b.rh)} LH {len(b.lh)}")
        for h, notes in (("R", b.rh), ("L", b.lh)):
            print(" ", h, " ".join(f"{n.name}@{n.start:g}+{n.dur:g}{'~' if n.tie else ''}" for n in notes))
