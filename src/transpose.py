"""Transpose the D-major teaching arrangement down a whole tone to C major."""
from __future__ import annotations
from dataclasses import replace
import notes

SHARP_NAMES = ["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"]
FLAT_NAMES = ["C","Db","D","Eb","E","F","Gb","G","Ab","A","Bb","B"]
CHORD_TO_C = {"Am":"Gm", "Bm":"Am", "G":"F", "A":"G", "D":"C",
              "F#m":"Em", "E":"D", "Em":"Dm"}

def midi_name(m):
    return SHARP_NAMES[m % 12] + str(m // 12 - 1)

def _c_name(midi, src_key_sig):
    # The temporary G-major passage becomes F major in the C study view,
    # where the B-flat is easier to read than an A-sharp.
    names = FLAT_NAMES if src_key_sig == "G" else SHARP_NAMES
    return names[midi % 12] + str(midi // 12 - 1)

def to_c_bars():
    out = []
    for b in notes.BARS:
        c_tonic = 65 if b.key_sig == "G" else 60   # F4 / C4
        rh = [replace(n, name=_c_name(n.midi - 2, b.key_sig), tonic=c_tonic) for n in b.rh]
        lh = [replace(n, name=_c_name(n.midi - 2, b.key_sig), tonic=c_tonic) for n in b.lh]
        chords = [(beat, CHORD_TO_C.get(ch, ch)) for beat, ch in b.chords]
        c_sig = "F" if b.key_sig == "G" else "C"
        out.append(notes.Bar(b.n, b.label, b.section, chords, rh, lh, b.annotation,
                             key_sig=c_sig))
    return out

if __name__ == "__main__":
    bars = to_c_bars()
    blacks = set()
    for b in bars:
        for hand, ev in (("R", b.rh), ("L", b.lh)):
            for n in ev:
                if n.midi % 12 in (1,3,6,8,10):
                    blacks.add((b.n, n.name))
    print("black-key notes:", blacks or "none")
    for b in bars[:1] + bars[4:5] + bars[10:12]:
        print(b.n, b.chords)
        print("  R", " ".join(f"{n.name}/{n.degree}{'+'*n.dot_shift if n.dot_shift>0 else '-'*(-n.dot_shift)}" for n in b.rh[:8]))
        print("  L", " ".join(n.name for n in b.lh[:8]))
