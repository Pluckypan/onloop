#!/usr/bin/env python3
"""Generate current-bar staff+jianpu SVGs for 秋日私语 / 卡农 / 梦中的婚礼."""
from __future__ import annotations
import base64, json
from pathlib import Path
import extra_notes as ex
import make_nowscore as score
from transpose import to_c_bars  # noqa: F401  (only C is needed for these three)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
ITEMS = [("autumn", ex.AUTUMN_BARS), ("canon", ex.CANON_BARS), ("wedding", ex.WEDDING_BARS)]


def tail_svg() -> str:
    """A clear card for a study bar whose only content is the previous bar's tail.

    Autumn and Wedding re-bar by absolute time.  Their final note therefore
    starts in the penultimate bar and sustains through the grid barline.  A
    plain staff rest would look like an instruction to play silence; label
    the actual musical situation instead.
    """
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="178" '
        'viewBox="0 0 1000 178">'
        '<rect x="60" y="28" width="880" height="122" rx="18" fill="#F4EFDF" '
        'stroke="#D8CFB9" stroke-width="1.5"/>'
        '<circle cx="117" cy="89" r="15" fill="#0E716B"/>'
        '<text x="500" y="85" text-anchor="middle" font-family="Songti SC" '
        'font-size="34" font-weight="900" fill="#15352C">尾音延续</text>'
        '<text x="500" y="121" text-anchor="middle" font-family="Hiragino Sans GB" '
        'font-size="18" fill="#5C7168">上一小节的长音自然延续到这里，没有新的起音。</text>'
        '</svg>'
    )


def main():
    for key, bars in ITEMS:
        out = {"C": []}
        for i, bar in enumerate(bars):
            svg = tail_svg() if not bar.rh and not bar.lh else score.render_bar(bar, "C")
            out["C"].append("data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode())
            if i in (0, 1, 2, len(bars) - 1):
                (Path("/tmp") / f"{key}-nowscore-{bar.n:02d}.svg").write_text(svg, encoding="utf-8")
        (OUT / f"{key}-nowscore-snippets.json").write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
        print(key, "bars", len(bars), "sum", sum(len(x) for x in out["C"]))


if __name__ == "__main__":
    main()
