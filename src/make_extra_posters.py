#!/usr/bin/env python3
"""Build the full score posters for 秋日私语 / 卡农 / 梦中的婚礼."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

from make_nowscore import render_bar, svg_height
from make_nowscore_extra import tail_svg
from render_notation import PAPER, SvgDoc

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
W = 1120


CONFIG = {
    "autumn": {
        "no": "04",
        "title": "秋日私语",
        "en": "A COMME AMOUR",
        "performer": "理查德·克莱德曼（钢琴）",
        "meta": "C 调 · 4/4 练习网格 · ♩=60",
        "summary": "C 调简单版 · 27 个练习小节｜原谱有一处 2/4，已按 4 拍等长重新分格。",
        "lh": "青 = 左手分解伴奏",
        "source": "来源：Everyone Piano《秋日私语-C调简单版》（Music-10298，2 页）的完整双手 EOP；eop2midi 转 MIDI。",
        "note": "原谱第 22 小节是 2/4；本页按绝对时间重新分格，音高、时值、顺序不变，小节号与原谱不再一一对应。",
        "browser": "此 EOP 不是 Tan8 的成人易学难度版；原曲版权归原作者及相关权利人所有。",
    },
    "canon": {
        "no": "05",
        "title": "卡农",
        "en": "CANON",
        "performer": "约翰·帕赫贝尔（作曲）· 画眉丸（编配）",
        "meta": "C 调 · 4/4 · ♩=76",
        "summary": "Tan8 成人易学难度版 · 完整 1/1 页 · 17 小节｜右手旋律 + 左手八分分解。",
        "lh": "青 = 左手八分分解",
        "source": "来源：Tan8《卡农（成人易学难度版）》（曲谱编号 121629，画眉丸编配）1/1 页；按原图逐音转写。",
        "note": "前 8 小节由第 1–4 小节重复一次；第 13–16 小节右手改为二分音符，第 17 小节以 E4+C5 / C3+G3 和弦收束。",
        "browser": "本页按 Tan8 谱面逐音转写，不是 Everyone Piano 的三声部版；原曲版权归原作者及相关权利人所有。",
    },
    "wedding": {
        "no": "06",
        "title": "梦中的婚礼",
        "en": "MARIAGE D'AMOUR",
        "performer": "理查德·克莱德曼（钢琴）",
        "meta": "C 调 · 4/4 · ♩=120",
        "summary": "C 调简版 · 43 小节（含尾音延续）｜右手旋律 + 左手分解伴奏。",
        "lh": "青 = 左手分解伴奏",
        "source": "来源：Everyone Piano《梦中的婚礼-C调简版》（EOPM-316）的 EOP 文件；eop2midi 转 MIDI。",
        "note": "你给的 Tan8 页是 B♭ 调成人易学难度版；本底稿是 C 调简版，调性与编配都不同，不是同一版本。",
        "browser": "此 EOP 不是 Tan8 的成人易学难度版；原曲版权归原作者及相关权利人所有。",
    },
}


def inner(svg: str) -> str:
    return re.sub(r"^<svg[^>]*>", "", svg, count=1).rsplit("</svg>", 1)[0]


def build(key: str, bar_list) -> None:
    cfg = CONFIG[key]
    d = SvgDoc()
    d.width = W
    d.height = 0
    d.rect(0, 0, W, 354, "#F4EFDF")
    d.text(48, 64, "PIANO FIELD NOTES  /  No. " + cfg["no"], size=17, fill="#1A594C",
           family="Hiragino Sans GB", weight=700, spacing=2.0)
    d.circle(992, 148, 94, "#E9D7A8")
    d.text(992, 179, cfg["no"], size=92, fill="#C8AF76", family="Baskerville",
           weight=700, anchor="middle")
    d.text(48, 168, cfg["title"], size=76, fill="#15352C", family="Songti SC", weight=900)
    d.text(51, 212, cfg["en"], size=18, fill="#B64635", family="Baskerville",
           weight=600, spacing=1.5)
    d.text(51, 253, cfg["performer"], size=20, fill="#15352C",
           family="Hiragino Sans GB", weight=500)
    d.text(W - 54, 249, cfg["meta"], size=21, fill="#15352C",
           family="Hiragino Sans GB", weight=700, anchor="end")
    d.text(48, 301, cfg["summary"], size=18.5, fill="#15352C",
           family="Hiragino Sans GB")
    d.rect(48, 324, 20, 20, "#C4523F", rx=4)
    d.text(76, 340, "红 = 右手旋律", size=17, fill="#15352C",
           family="Hiragino Sans GB", weight=600)
    d.rect(210, 324, 20, 20, "#1D7A69", rx=4)
    d.text(238, 340, cfg["lh"], size=17, fill="#15352C",
           family="Hiragino Sans GB", weight=600)
    d.text(590, 340, "音符旁数字是简谱音级；本页 1 = C。", size=17,
           fill="#15352C", family="Hiragino Sans GB")
    d.line(48, 351, W - 48, 351, "#15352C", 1.0, 0.35)

    y = 374.0
    prev = None
    for bar in bar_list:
        if bar.section != prev:
            if prev is not None:
                y += 10
            d.rect(48, y + 7, 6, 31, "#C4523F", rx=3)
            d.text(64, y + 34, bar.section, size=25, fill="#15352C",
                   family="Songti SC", weight=900)
            d.text(W - 48, y + 32, f"第 {bar.n} 小节起", size=15, fill="#5C655C",
                   family="Hiragino Sans GB", anchor="end")
            y += 44
            prev = bar.section
        d.text(24, y + 34, f"{bar.n:02d}", size=14, fill="#8B8170",
               family="Baskerville", weight=700)
        if not bar.rh and not bar.lh:
            raw = tail_svg()
            bh = svg_height(raw)
        else:
            raw = render_bar(bar, "C")
            bh = svg_height(raw)
        d.add(f'<svg x="58" y="{y:.1f}" width="1000" height="{bh:.0f}" '
              f'viewBox="0 0 1000 {bh:.0f}">{inner(raw)}</svg>')
        y += bh + 8
        d.line(58, y - 6, W - 48, y - 6, "#D8CFB9", 0.6, 0.55)

    y += 20
    d.line(48, y, W - 48, y, "#15352C", 1.0, 0.35)
    d.text(48, y + 37, cfg["source"], size=14, fill="#5C655C",
           family="Hiragino Sans GB")
    d.text(48, y + 59, cfg["note"], size=14, fill="#5C655C",
           family="Hiragino Sans GB")
    d.text(48, y + 81, "浏览器练习版：ON LOOP（单曲循环）→ 曲库选「" + cfg["title"] +
           "」。" + cfg["browser"],
           size=14, fill="#5C655C", family="Hiragino Sans GB")
    d.height = int(y + 98)
    d.parts.insert(0, f'<rect x="0" y="0" width="{W}" height="{d.height}" fill="{PAPER}"/>')

    svg_path = OUT / f"{key}-score.svg"
    svg_path.write_text(d.render(), encoding="utf-8")
    png = OUT / f"{key}-score.png"
    env = dict(os.environ)
    env["FONTCONFIG_FILE"] = str(ROOT / "fonts.conf")
    rsvg = shutil.which("rsvg-convert") or "/opt/homebrew/bin/rsvg-convert"
    subprocess.run([rsvg, "-w", "1800", str(svg_path), "-o", str(png)], check=True, env=env)
    subprocess.run([rsvg, "-f", "pdf", str(svg_path),
                    "-o", str(OUT / f"{key}-score.pdf")], check=True, env=env)
    print("wrote", png.name, d.width, "x", d.height)


def main():
    import extra_notes as ex
    build("autumn", ex.AUTUMN_BARS)
    build("canon", ex.CANON_BARS)
    build("wedding", ex.WEDDING_BARS)


if __name__ == "__main__":
    main()
