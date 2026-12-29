"""A small, hand-built practice arrangement of Alan Walker's *Faded*.

This is a deliberately reduced study version for the practice app:
- 4/4, original key F-sharp major / D-sharp minor, 90 BPM.
- 13-bar study loop: 4-bar intro, 8-bar theme/chorus excerpt, one-bar coda.
- Original chord loop D#m - B - F# - C# (transposed to C for the white-key
  study view: Am - F - C - G).
- The right-hand material follows the familiar main theme and chorus line
  as circulated in public beginner tutorials.  For bars 1–12 the left hand
  uses the Faded intro accompaniment pattern as taught by Méthode Tous à la
  musique: eighth notes, root-fifth-third-fifth in every beat group
  (1–5–3–5), two notes per beat.  The last bar is a deliberately written
  study ending, not a transcription of the recording.
"""
from __future__ import annotations

from dataclasses import replace

from notes import Note, Bar

# ---- white-key study version (C / A-minor-relative) -----------------------

CH_NAMES_C = {"Am": "Am", "F": "F", "C": "C", "G": "G"}
CH_NAMES_FS = {"Am": "D♯m", "F": "B", "C": "F♯", "G": "C♯"}


def _n(name, start, dur, hand="R", finger=None, tonic=60):
    return Note(name, start, dur, hand=hand, finger=finger, tonic=tonic)


def _lh_pattern(chord, tonic=60):
    """Faded's intro left-hand pattern: 8 eighth notes per bar, root–5th–3rd–5th.

    Source: Méthode Tous à la musique, “Piano – Niv.1 : Apprendre à jouer
    l’introduction de Faded – Alan Walker” (https://methode.tousalamusique.com/
    piano-niv-1-apprendre-a-jouer-lintroduction-de-faded-alan-walker/).
    It gives two notes per beat (eighth notes), alternating the root/fifth
    pair with the third/fifth pair.  In F# major the chords are D#m B F# C#;
    here they are spelled in the C white-key key as Am F C G using the same
    finger shapes: 5–1–3–1 (F uses 5–1–2–1, because its third is A).
    """
    seqs = {
        "Am": [("A2", 5), ("E3", 1), ("C3", 3), ("E3", 1)],
        "F": [("F2", 5), ("C3", 1), ("A2", 2), ("C3", 1)],
        "C": [("C3", 5), ("G3", 1), ("E3", 3), ("G3", 1)],
        "G": [("G2", 5), ("D3", 1), ("B2", 3), ("D3", 1)],
    }
    seq = seqs[chord]
    return [_n(nm, i * 0.5, 0.5, "L", f, tonic) for i in range(8) for nm, f in [seq[i % 4]]]


# Each entry: list of (note name, beat, duration, right-hand finger)
# Duration is in beats.  All of this is the white-key C version.
_rh = {
    5: [("C4", 0, .5, 1), ("C4", .5, .5, 1), ("C4", 1, .5, 1), ("E4", 1.5, .5, 2),
        ("A4", 2, .5, 5), ("A4", 2.5, .5, 5), ("A4", 3, .5, 5), ("G4", 3.5, .5, 4)],
    6: [("E4", 0, .5, 2), ("E4", .5, .5, 2), ("E4", 1, .5, 2), ("E4", 1.5, .5, 2),
        ("B4", 2, .5, 5), ("B4", 2.5, .5, 5), ("B4", 3, .5, 5), ("A4", 3.5, .5, 5)],
    7: [("C4", 0, .5, 1), ("C4", .5, .5, 1), ("A3", 1, .5, 5), ("C4", 1.5, .5, 1),
        ("A3", 2, .5, 5), ("C4", 2.5, .5, 1), ("D4", 3, .5, 2), ("E4", 3.5, .5, 3)],
    8: [("C4", 0, .5, 1), ("C4", .5, .5, 1), ("G4", 1, .5, 5), ("E4", 1.5, .5, 3),
        ("C4", 2, .5, 1), ("C4", 2.5, .5, 1), ("C4", 3, .5, 1), ("B4", 3.5, .5, 5)],
    9: [("E5", 0, .5, 5), ("E5", .5, .5, 5), ("E5", 1, .5, 5), ("E5", 1.5, .5, 5),
        ("C5", 2, .5, 3), ("A4", 2.5, .5, 2), ("G4", 3, 1.0, 1)],
    10: [("C5", 0, .5, 3), ("G4", .5, .5, 1), ("G4", 1, .5, 1), ("E4", 1.5, .5, 2),
         ("C5", 2, .5, 3), ("G4", 2.5, .5, 1), ("G4", 3, .5, 1), ("E4", 3.5, .25, 2),
         ("D4", 3.75, .25, 1)],
    11: [("E5", 0, .5, 5), ("E5", .5, .5, 5), ("E5", 1, .5, 5), ("E5", 1.5, .5, 5),
         ("C5", 2, .5, 3), ("C5", 2.5, .5, 3), ("A4", 3, .5, 2), ("F4", 3.5, .5, 1)],
    12: [("G4", 0, .5, 1), ("E4", .5, .5, 1), ("G4", 1, .5, 1),
         ("E4", 1.5, .25, 1), ("G4", 1.75, .25, 1), ("E4", 2, .25, 1), ("G4", 2.25, .25, 1),
         ("E4", 2.5, .25, 1), ("D4", 2.75, .25, 1), ("F4", 3, .25, 1),
         ("A4", 3.25, .25, 1), ("F4", 3.5, .25, 1), ("E4", 3.75, .25, 1)],
}

_chords = ["Am", "F", "C", "G", "Am", "F", "C", "G", "Am", "F", "C", "G", "C"]

_tips_c = {
    1: "前奏：左手先走，原版八分分解 Am：A–E｜C–E，每拍两颗，一小节 8 颗。",
    2: "F 和弦：同样的 8 分节奏，F–C｜A–C 连四次。手腕放松，不要越弹越快。",
    3: "C 和弦：C–G｜E–G 连四次。手位右移一格，听清低音 C。",
    4: "G 和弦：G–D｜B–D 连四次，收完这一圈；右手第 5 小节才进。",
    5: "主题 A：右手 C C C E ｜ A A A G，全是八分音符；左手是 Am 的 1–5–3–5 八分分解。",
    6: "高位 E 再重复四次，跳到 B 再回 A；同音重复也要一颗粒一颗粒。",
    7: "短句下移：C C A C ｜ A C D E。A3 是本小节最低的音，不要弹成高八度。",
    8: "这一句先落到 B：C C G E ｜ C C C B；左手是 G 的 8 分分解（G–D｜B–D）。",
    9: "副歌：四个 E5 八分，再落 C5 → A4 → G4。G4 拖满一拍——拖住的音只弹一次。",
    10: "九颗音的短句：前七颗八分，最后 E4–D4 两颗十六分；不要赶拍。",
    11: "E5 四次，再接 C5 C5 A4 F4，全部八分。左手 C 和弦，和右手一起数拍。",
    12: "副歌跑句：G4–E4–G4 三颗八分，后面十颗十六分；慢速先分成两半练。",
    13: "教学收束：C 和弦慢慢铺开 4 拍：右手 C4–E4–G4–C5，左手 C3–G3–C4–E4，一拍一颗。",
}

# F-sharp major / D-sharp minor (same key signature: six sharps)
_LETTER_TO_FS = {
    "C": ("F", 1), "D": ("G", 1), "E": ("A", 1), "F": ("B", 0),
    "G": ("C", 1), "A": ("D", 1), "B": ("E", 1),
}
_BASE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def _to_fs_name(name: str) -> str:
    """Spell a C-key note name correctly after transposing up six semitones.

    C major -> F-sharp major: C F#, D G#, E A#, F B, G C#, A D#, E# for B.
    We preserve the diatonic letter so the six-sharp key signature renders
    correctly (B becomes E#, not F).
    """
    letter = name[0]
    alter = name.count("#") - name.count("b")
    octave = int(name[-1])
    src = 12 * (octave + 1) + _BASE[letter] + alter
    target = src + 6
    tl, tsharp = _LETTER_TO_FS[letter]
    # solve 12*(o+1) + BASE[letter] + adjust = target
    for o in range(-1, 9):
        acc = target - (12 * (o + 1) + _BASE[tl])
        if acc in (0, 1, 2):
            return tl + ("#" * acc) + str(o)
    raise ValueError((name, target))


def _fs_note(n: Note) -> Note:
    return Note(_to_fs_name(n.name), n.start, n.dur, n.hand, n.tie,
                n.finger, n.tie_next, n.vel, n.accent, tonic=66)


def to_fs_bars(bars: list[Bar]) -> list[Bar]:
    out = []
    for b in bars:
        out.append(Bar(b.n, b.label, b.section, [(t, CH_NAMES_FS.get(c, c)) for t, c in b.chords],
                       [_fs_note(n) for n in b.rh], [_fs_note(n) for n in b.lh],
                       annotation=b.annotation))
    return out


def _build_c_bars() -> list[Bar]:
    bars = []
    for i, ch in enumerate(_chords, 1):
        if i == 13:
            # A slow ascending C-major arpeggio in both hands (one note per beat).
            lh = [Note(nm, i, 1, hand="L", finger=f, tonic=60)
                  for i, (nm, f) in enumerate([("C3", 5), ("G3", 3), ("C4", 1), ("E4", 2)])]
            rh = [Note(nm, i, 1, hand="R", finger=f, tonic=60)
                  for i, (nm, f) in enumerate([("C4", 1), ("E4", 2), ("G4", 3), ("C5", 5)])]
            bars.append(Bar(13, "Coda", "尾声", [(0, "C")], rh, lh,
                            annotation="C major cadence (study ending)"))
            continue
        rh = [Note(nm, st, du, hand="R", finger=f, tonic=60)
              for (nm, st, du, f) in _rh.get(i, [])]
        lh = _lh_pattern(ch)
        bars.append(Bar(i, ("Intro" if i <= 4 else "Theme A" if i <= 8 else "Chorus"),
                        ("前奏" if i <= 4 else "主题 A" if i <= 8 else "副歌"),
                        [(0, ch)], rh, lh))
    return bars


C_BARS = _build_c_bars()
FS_BARS = to_fs_bars(C_BARS)

# Human-readable F# tips are generated by swapping note spellings in the tips
# in make_projects.py (keeps the rhythm instructions identical).


def bars_for(key: str):
    return C_BARS if key == "C" else FS_BARS if key == "F#" else None


if __name__ == "__main__":
    for key in ("C", "F#"):
        bars = bars_for(key)
        print(key, len(bars), sum(len(b.rh) + len(b.lh) for b in bars))
        for b in bars[:2] + bars[8:9] + bars[12:]:
            print(b.n, b.section, b.chords, [n.name for n in b.rh], [n.name for n in b.lh])
