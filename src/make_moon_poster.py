#!/usr/bin/env python3
"""Build the full 40-bar 月亮代表我的心 score poster from live nowscore SVGs."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import moon_notes as mn
import render_notation as rn
from make_nowscore import render_bar, svg_height
from render_notation import INK, INK_SOFT, PAPER

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
W = 1120


def inner(svg: str) -> str:
    return re.sub(r"^<svg[^>]*>", "", svg, count=1).rsplit("</svg>", 1)[0]


def build():
    d = rn.SvgDoc(); d.width = W; d.height = 0
    d.rect(0, 0, W, 354, "#F4EFDF")
    d.text(48, 64, "PIANO FIELD NOTES  /  No. 03", size=17, fill="#1A594C",
           family="Hiragino Sans GB", weight=700, spacing=2.0)
    # a small moon disc
    d.circle(995, 155, 92, "#E9D7A8")
    d.circle(956, 131, 86, "#F4EFDF")
    d.text(48, 168, "月亮代表我的心", size=76, fill="#15352C", family="Songti SC", weight=900)
    d.text(51, 212, "THE MOON REPRESENTS MY HEART", size=18, fill="#B64635",
           family="Baskerville", weight=600, spacing=1.5)
    d.text(51, 253, "邓丽君 · 翁清溪（汤尼）曲 · 孙仪词", size=20, fill="#15352C",
           family="Hiragino Sans GB", weight=500)
    d.text(700, 249, "C 大调  ·  4/4  ·  ♩=70", size=21, fill="#15352C",
           family="Hiragino Sans GB", weight=700)
    d.text(48, 301, "完整 40 小节｜右手主旋律 + 左手分解和弦伴奏（不是纯伴奏谱）。前奏 1–4 → 主歌 5–20 → 副歌 21–32 → 尾声 33–40。", size=18.5,
           fill="#15352C", family="Hiragino Sans GB")
    d.rect(48, 324, 20, 20, "#C4523F", rx=4)
    d.text(76, 340, "红 = 右手旋律", size=17, fill="#15352C", family="Hiragino Sans GB", weight=600)
    d.rect(210, 324, 20, 20, "#1D7A69", rx=4)
    d.text(238, 340, "青 = 左手分解伴奏", size=17, fill="#15352C", family="Hiragino Sans GB", weight=600)
    d.text(439, 340, "每个音旁的数字是简谱音级；调性 C 大调，♯4 = F♯。", size=17,
           fill="#15352C", family="Hiragino Sans GB")
    d.line(48, 351, W - 48, 351, "#15352C", 1.0, 0.35)
    y = 374.0
    prev = None
    for bar in mn.BARS:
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
        raw = render_bar(bar, "C")
        bh = svg_height(raw)
        svg = inner(raw)
        d.add(f'<svg x="58" y="{y:.1f}" width="1000" height="{bh:.0f}" '
              f'viewBox="0 0 1000 {bh:.0f}">{svg}</svg>')
        y += bh + 8
        d.line(58, y - 6, W - 48, y - 6, "#D8CFB9", 0.6, 0.55)
    y += 20
    d.line(48, y, W - 48, y, "#15352C", 1.0, 0.35)
    d.text(48, y + 37, "来源：Everyone Piano《月亮代表我的心-鄧麗君》2 页完整双手 EOP 谱（编号 0005446）；EOP→MIDI 使用 eop2midi。", size=14,
           fill="#5C655C", family="Hiragino Sans GB")
    d.text(48, y + 59, "浏览器练习版：ON LOOP（单曲循环）→ 曲库选「月亮代表我的心」。原曲版权归原作者及相关权利人所有。", size=14,
           fill="#5C655C", family="Hiragino Sans GB")
    d.height = int(y + 76)
    d.parts.insert(0, f'<rect x="0" y="0" width="{W}" height="{d.height}" fill="{PAPER}"/>')
    svg_path = OUT / "moon-score.svg"
    svg_path.write_text(d.render(), encoding="utf-8")
    png = OUT / "moon-score.png"
    env = dict(os.environ); env["FONTCONFIG_FILE"] = str(ROOT / "fonts.conf")
    rsvg = shutil.which("rsvg-convert") or "/opt/homebrew/bin/rsvg-convert"
    subprocess.run([rsvg, "-w", "1800", str(svg_path), "-o", str(png)], check=True, env=env)
    subprocess.run([rsvg, "-f", "pdf", str(svg_path), "-o", str(OUT / "moon-score.pdf")], check=True, env=env)
    print("wrote", png.name, d.width, "x", d.height)


if __name__ == "__main__":
    build()
