#!/usr/bin/env python3
"""Build the complete 54-bar Summer score posters from the live nowscore SVGs."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import notes
import render_notation as rn
from make_nowscore import render_bar, svg_height
from render_notation import INK, INK_SOFT, PAPER
from transpose import to_c_bars

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
W = 1120

ACCENTS = {
    "D": {"tag": "D 调 · 原调", "sig": "原谱 2 个升号；第 24–35 小节临时写成 1=G",
          "chord": "1=D", "file": "summer-score.png", "svg": "summer-score.svg"},
    "C": {"tag": "C 调 · 移调练习", "sig": "整体移低 2 个半音；原 1=G 段在此写成 1=F",
          "chord": "1=C", "file": "summer-score-C.png", "svg": "summer-score-C.svg"},
}
SECTIONS = ["前奏", "主题 A", "过渡", "B 段", "C 段", "主题 A 再现", "尾段", "尾声"]


def inner(svg: str) -> str:
    return re.sub(r"^<svg[^>]*>", "", svg, count=1).rsplit("</svg>", 1)[0]


def build(key, bars):
    a = ACCENTS[key]
    d = rn.SvgDoc()
    d.width = W
    d.height = 0
    d.rect(0, 0, W, 360, "#F4EFDF", 0)
    d.text(48, 66, "PIANO FIELD NOTES  /  SUMMER", size=17, fill="#1A594C",
           family="Hiragino Sans GB", weight=700, spacing=2.0)
    d.text(46, 170, "Summer", size=119, fill="#15352C", family="Baskerville",
           weight=700, italic=True)
    d.text(50, 218, "久石让  /  JOE HISAISHI", size=21, fill="#B64635",
           family="Hiragino Sans GB", weight=600, spacing=1.2)
    d.text(680, 113, a["tag"], size=38, fill="#15352C", family="Songti SC", weight=900)
    d.text(682, 152, "54 小节 · 反复已展开", size=22, fill="#15352C", family="Hiragino Sans GB", weight=500)
    d.text(682, 180, a["sig"], size=16, fill="#5C655C", family="Hiragino Sans GB")
    d.text(48, 273, "按 Everyone Piano 3 页完整双手 EOP 谱转写；反复、第二结尾与 D.S./Coda 都按演奏顺序展开。", size=18.5,
           fill="#15352C", family="Hiragino Sans GB")
    d.rect(48, 300, 22, 22, "#C4523F", rx=5)
    d.text(78, 318, "红 = 右手", size=17, fill="#15352C", family="Hiragino Sans GB", weight=600)
    d.rect(188, 300, 22, 22, "#1D7A69", rx=5)
    d.text(218, 318, "青 = 左手", size=17, fill="#15352C", family="Hiragino Sans GB", weight=600)
    d.text(352, 318, "每个音旁的数字是简谱音级；同拍叠着的数字是和弦。", size=17,
           fill="#15352C", family="Hiragino Sans GB")
    d.line(48, 348, W - 48, 348, "#15352C", 1.0, 0.35)
    y = 372.0
    prev = None
    for bar in bars:
        if bar.section != prev:
            if prev is not None:
                y += 10
            d.rect(48, y + 7, 6, 31, "#C4523F", rx=3)
            d.text(64, y + 34, bar.section, size=25, fill="#15352C", family="Songti SC", weight=900)
            d.text(W - 48, y + 32, f"第 {bar.n} 小节起", size=15, fill="#5C655C",
                   family="Hiragino Sans GB", anchor="end")
            y += 44
            prev = bar.section
        d.text(24, y + 34, f"{bar.n:02d}", size=14, fill="#8B8170", family="Baskerville", weight=700)
        raw = render_bar(bar, key)
        bh = svg_height(raw)
        svg = inner(raw)
        d.add(f'<svg x="58" y="{y:.1f}" width="1000" height="{bh:.0f}" '
              f'viewBox="0 0 1000 {bh:.0f}" overflow="visible">{svg}</svg>')
        y += bh + 8
        # Keep the chord readout and the note row readable at full-page scale.
        d.line(58, y - 6, W - 48, y - 6, "#D8CFB9", 0.6, 0.55)
    y += 20
    d.line(48, y, W - 48, y, "#15352C", 1.0, 0.35)
    d.text(48, y + 37, "来源：Everyone Piano《菊次郎的夏天-Summer》3 页完整双手谱（网友 Crystal 上传）；EOP→MIDI 用 eop2midi。", size=14,
           fill="#5C655C", family="Hiragino Sans GB")
    d.text(48, y + 59, "浏览器练习版：ON LOOP（单曲循环）。调性切换后所有谱面对应移到 C 调；原曲版权归原作者及相关权利人所有。", size=14,
           fill="#5C655C", family="Hiragino Sans GB")
    d.height = int(y + 76)
    d.parts.insert(0, f'<rect x="0" y="0" width="{W}" height="{d.height}" fill="{PAPER}"/>')

    svg_path = OUT / a["svg"]
    svg_path.write_text(d.render(), encoding="utf-8")
    png = OUT / a["file"]
    env = dict(os.environ); env["FONTCONFIG_FILE"] = str(ROOT / "fonts.conf")
    rsvg = shutil.which("rsvg-convert") or "/opt/homebrew/bin/rsvg-convert"
    subprocess.run([rsvg, "-w", "1800", str(svg_path), "-o", str(png)], check=True, env=env)
    # PDF for printing, from the same vector source (optional).
    try:
        subprocess.run([rsvg, "-f", "pdf", str(svg_path), "-o", str(OUT / (a["file"][:-4] + ".pdf"))],
                       check=True, env=env)
    except Exception as exc:  # noqa: BLE001
        print("pdf skipped:", exc)
    print("wrote", png.name, d.width, "x", d.height)


def main():
    cbars = to_c_bars()
    build("D", notes.BARS)
    build("C", cbars)


if __name__ == "__main__":
    main()
