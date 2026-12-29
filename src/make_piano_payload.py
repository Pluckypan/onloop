#!/usr/bin/env python3
"""Extract a compact piano sample payload for the web practice deck.

Source: FluidR3_GM acoustic_grand_piano, as distributed by the MIT-licensed
MIDI.js soundfonts project (github.com/gleitz/midi-js-soundfonts).
Only the 49 chromatic notes C2–C6 are embedded (the on-screen keyboard range);
other MIDI notes use the nearest sample with a pitch shift in the browser.
"""
from __future__ import annotations

import base64
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "ref" / "fluidr3-gm-acoustic-grand-piano.js"
OUT = ROOT / "output" / "piano-samples.json"

NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]


def note_name(midi: int) -> str:
    return f"{NAMES[midi % 12]}{midi // 12 - 1}"


def main():
    text = SRC.read_text(encoding="utf-8")
    samples = {m.group(1): m.group(2) for m in re.finditer(
        r'"([A-G][b#]?[0-9]+)":\s*"data:audio/mp3;base64,([^"]+)"', text)}
    out = {}
    missing = []
    for midi in range(36, 85):  # C2–C6, exactly the on-screen keyboard
        n = note_name(midi)
        b64 = samples.get(n)
        if not b64:
            missing.append(n)
            continue
        # The browser only needs the base64 payload, not the data-URI prefix.
        out[str(midi)] = b64
    if missing:
        raise SystemExit("missing samples: " + ", ".join(missing))
    OUT.write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print("piano payload", len(out), "notes", round(OUT.stat().st_size / 1024), "KiB")


if __name__ == "__main__":
    main()
