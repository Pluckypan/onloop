#!/usr/bin/env python3
"""Build compact one-bar Faded staff + jianpu snippets for both keys."""
from __future__ import annotations

import base64
import json
from pathlib import Path

import faded_notes as fs
import make_nowscore as mn

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"


def main():
    out = {"C": [], "F#": []}
    for key, bars in (("C", fs.C_BARS), ("F#", fs.FS_BARS)):
        for i, bar in enumerate(bars):
            svg = mn.render_bar(bar, key)
            out[key].append("data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii"))
            if i in (0, 3, 4, 12, 16, 28):
                (Path("/tmp") / f"faded-nowscore-{key.replace('#','s')}-{bar.n:02d}.svg").write_text(svg, encoding="utf-8")
    (OUT / "faded-nowscore-snippets.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    for key, arr in out.items():
        print(key, "bars", len(arr), "sum", sum(len(x) for x in arr))


if __name__ == "__main__":
    main()
