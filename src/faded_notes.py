"""Faded: 29-bar first-verse arrangement built from a public full transcription.

Right-hand note/rhythm source: MIDIPiano (cmxl/MIDIPiano) MusicSheets.cs,
`FadedByAlanWalker` (29 four-four bars, 90 BPM).  The source is in G major /
E minor; its F is read as F-sharp (G-major key signature).  We transpose it
to the recording's key, D-sharp minor / F-sharp major, and additionally
provide the C / A-minor white-key practice view (both by letter-aware
spelling so key signatures and jianpu degrees are correct).

For the left hand, the arrangement uses the Faded intro accompaniment pattern
documented by Méthode Tous à la musique: eighth notes, root-fifth-third-fifth
(root–5–3–5) with the four-chord cycle D#m–B–F#–C# (C view: Am–F–C–G).
This is the same bass-chord arpeggio pattern present in the transcription's
verse bars; the transcription's chord-spelling typos in its middle section are
not copied.  Four-bar intro + 8-bar verse + 4-bar pre-chorus + 13-bar chorus.
"""
from __future__ import annotations

import re
from pathlib import Path

from notes import Note, Bar

SRC = Path(__file__).resolve().parent / "data" / "faded_midipiano_MusicSheets.cs"
DUR = {1: 4.0, 2: 2.0, 4: 1.0, 8: 0.5, 16: 0.25, 32: 0.125}
CYCLE = ("Em", "C", "G", "D")
CYCLE_FS = ("D♯m", "B", "F♯", "C♯")
CHORD_C = {"Em": "Am", "C": "F", "G": "C", "D": "G"}
# G-major spelling -> F-sharp major spelling (original key)
FS_SPELL = {"G": ("F", 1), "A": ("G", 1), "B": ("A", 1), "C": ("B", 0),
            "D": ("C", 1), "E": ("D", 1), "F": ("E", 1)}
C_SPELL = {"G": ("C", 0), "A": ("D", 0), "B": ("E", 0), "C": ("F", 0),
           "D": ("G", 0), "E": ("A", 0), "F": ("B", 0)}
BASE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def _source_segments():
    text = SRC.read_text(encoding="utf-8-sig")
    start = text.find("public static readonly Song FadedByAlanWalker")
    if start < 0:
        raise ValueError("Faded transcription not found in MusicSheets source")
    part = text[start:]
    tops = re.findall(r'TopNotes = new NoteCollection\("([^"]+)"\)', part)
    if len(tops) != 29:
        raise ValueError(f"expected 29 Faded bars, got {len(tops)}")
    segments = []
    for val in tops:
        idx, pos = val.split("$")
        d = {int(k.split("#")[1]): k.split("#")[0] for k in idx.split(":")}
        notes = []
        for x in pos.split(":"):
            j, pi = map(int, x.split("#"))
            key = d[j]
            # octave digit, note letter, note-type integer (1/2/4/8/16/32)
            octv, letter, typ = int(key[0]), key[1], int(key[2:])
            if typ not in DUR:
                raise ValueError(key)
            # In the source's G major the written F is F-sharp.
            midi_g = 12 * (octv + 1) + BASE[letter] + (1 if letter == "F" else 0)
            notes.append({"midi_g": midi_g, "letter": letter, "beat": pi / 32.0, "dur": DUR[typ]})
        segments.append(notes)
    return segments


def _spell(midi: int, letter: str, sharp: int) -> str:
    base = BASE[letter] + sharp
    octv = (midi - base) // 12 - 1
    return letter + ("#" if sharp else "") + str(octv)


def _make_bars(segments, target):
    # target: "FS" (original F# major, transpose G-major down 1 semitone)
    #         "C"  (white-key, transpose G-major down 7 semitones)
    shift = -1 if target == "FS" else -7
    spelling = FS_SPELL if target == "FS" else C_SPELL
    tonic = 66 if target == "FS" else 60
    bars = []
    for i, events in enumerate(segments):
        rh = []
        seen = set()
        for e in events:
            key = (e["midi_g"], round(e["beat"], 4), e["dur"])
            if key in seen:
                continue
            seen.add(key)
            l, sh = spelling[e["letter"]]
            midi = e["midi_g"] + shift
            name = _spell(midi, l, sh)
            # right-hand fingering is intentionally not invented; the
            # tutorial source gives note choices and rhythm only.
            rh.append(Note(name, e["beat"], e["dur"], "R", tonic=tonic))
        rh.sort(key=lambda n: (n.start, n.midi))
        base = CYCLE[i % 4]
        chord = CHORD_C[base] if target == "C" else CYCLE_FS[i % 4]
        lh = _lh(chord, tonic) if target == "C" else _lh_fs(chord, tonic)
        n = i + 1
        section = "前奏" if n <= 4 else "主歌" if n <= 12 else "预副歌" if n <= 16 else "副歌"
        label = "Intro" if n <= 4 else "Verse" if n <= 12 else "Pre-Chorus" if n <= 16 else "Chorus"
        bars.append(Bar(n, label, section, [(0, chord)], rh, lh, annotation=""))
    return bars


def _lh(chord, tonic=60):
    orders = {
        "Am": [("A2", 5), ("E3", 1), ("C3", 3), ("E3", 1)],
        "F": [("F2", 5), ("C3", 1), ("A2", 2), ("C3", 1)],
        "C": [("C3", 5), ("G3", 1), ("E3", 3), ("G3", 1)],
        "G": [("G2", 5), ("D3", 1), ("B2", 3), ("D3", 1)],
    }
    return [Note(nm, i * 0.5, 0.5, "L", finger=f, tonic=tonic)
            for i in range(8) for nm, f in [orders[chord][i % 4]]]


def _lh_fs(chord, tonic=66):
    # chord names from the source progression, actual notes spelled in F# major
    orders = {
        "D♯m": [("D#3", 5), ("A#3", 1), ("F#3", 3), ("A#3", 1)],
        "B": [("B2", 5), ("F#3", 1), ("D#3", 2), ("F#3", 1)],
        "F♯": [("F#3", 5), ("C#4", 1), ("A#3", 3), ("C#4", 1)],
        "C♯": [("C#3", 5), ("G#3", 1), ("F3", 3), ("G#3", 1)],
    }
    return [Note(nm, i * 0.5, 0.5, "L", finger=f, tonic=tonic)
            for i in range(8) for nm, f in [orders[chord][i % 4]]]


_SEG = _source_segments()
C_BARS = _make_bars(_SEG, "C")
FS_BARS = _make_bars(_SEG, "FS")

TIPS_C = {
    1: "前奏第 1 小节：右手 C4 C4 C4 E4，一拍一个音；左手 Am 的八分分解 A–E｜C–E。",
    2: "前奏第 2 小节：右手 A4 A4 A4 G4；左手 F 的 F–C｜A–C 不变。",
    3: "前奏第 3 小节：右手 E4 ×4；左手 C 的 C–G｜E–G。",
    4: "前奏第 4 小节：右手 B3 B3 B3 A3，落到低一点；下一小节进主歌。",
    5: "主歌入口：右手进入高八度；左手仍是原版 1–5–3–5 八分分解。",
    6: "主歌：长音别拖住整只手；每小节一个和弦，按循环换。",
    7: "主歌：左手每拍两颗八分（根–五–三–五），不要把两颗并成一颗。",
    8: "主歌：右手如果停在长音，左手仍要继续走完八分音符。",
    9: "主歌第二句：旋律回到中音区，先唱一遍再弹。",
    10: "主歌：下一句的入口不要抢；先听清左手和弦的变化。",
    11: "主歌：右手短句和左手分解对齐，手腕放松。",
    12: "主歌收尾：准备进预副歌；最后一个和弦也要弹完整。",
    13: "预副歌：节奏开始推着走，左手仍是一拍两颗八分。",
    14: "预副歌：右手有连续短音，慢速再合。",
    15: "预副歌：不要让左手的移动盖过右手的句子。",
    16: "预副歌：收住，准备进副歌。",
    17: "副歌入口：右手旋律最高、最响；左手 1–5–3–5 分解别乱。",
    18: "副歌：每句唱完留出呼吸，再进下小节。",
    19: "副歌：十六分音符先拆成两半；不要越弹越快。",
    20: "副歌：左手跟着四个和弦一圈一圈走。",
    21: "副歌：重复句别当成复制——先听拍子一样不一样。",
    22: "副歌：右手低下来时，左手也要保持均匀的八分。",
    23: "副歌：跨和弦的地方提前看下一个低音。",
    24: "副歌：一句四小节，接缝处先停半拍再进。",
    25: "副歌：旋律回到高音，手腕不要僵。",
    26: "副歌：同音重复要一颗粒一颗粒。",
    27: "副歌：最后一段开始，速度不要冲。",
    28: "副歌：右手句子密起来，左手仍然是一拍两颗。",
    29: "副歌收束：本段到这里回到开头循环；下一段还能接着弹。",
}

__all__ = ["C_BARS", "FS_BARS", "TIPS_C"]
