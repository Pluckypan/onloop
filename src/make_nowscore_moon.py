#!/usr/bin/env python3
"""Generate the 40 Moon Represents My Heart one-bar staff+jianpu SVGs."""
from __future__ import annotations
import base64, json
from pathlib import Path
import moon_notes as mn
import make_nowscore as score

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"


def main():
    out = {"C": []}
    for i, bar in enumerate(mn.BARS):
        svg = score.render_bar(bar, "C")
        out["C"].append("data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode())
        if i in (0, 3, 4, 10, 20, 39):
            Path("/tmp").joinpath(f"moon-nowscore-{bar.n:02d}.svg").write_text(svg, encoding="utf-8")
    (OUT / "moon-nowscore-snippets.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print("Moon bars", len(out["C"]), "sum", sum(len(x) for x in out["C"]))


if __name__ == "__main__":
    main()
