#!/usr/bin/env python3
"""The companion one-sheet score in C major (whole tone below the original)."""
from __future__ import annotations

import math
import os
import subprocess
from pathlib import Path

import notes
import render_notation as rn
from render_notation import SvgDoc, INK, INK_SOFT, PAPER, CARD, MELODY, ACCOMP, GOLD
from transpose import to_c_bars
from make_poster import section_heading, rule

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
SERIF_CN = "Songti SC"
SANS_CN = "Hiragino Sans GB"
LATIN = "Baskerville"

C_BARS = to_c_bars()


def phrase_header(doc, y, span, title, sub):
    rule(doc, 90, 1610, y, INK, 0.28, 1.1)
    doc.rect(90, y + 13, 78, 30, INK, rx=15)
    doc.text(129, y + 33.5, span, size=17, fill=CARD, family=LATIN, weight=700, anchor="middle")
    doc.text(184, y + 40, title, size=29, fill=INK, family=SERIF_CN, weight=900)
    doc.text(1606, y + 37, sub, size=15.8, fill=INK_SOFT, family=SANS_CN, anchor="end")


def main():
    rn.USED_GLYPHS.clear()
    doc = SvgDoc(); doc.height = 3000

    # ---- masthead ----
    doc.rect(0, 0, 1700, 3000, PAPER)
    # sun
    scx, scy, sr = 1410.0, 256.0, 150.0
    for k in range(20):
        a = 2 * math.pi * k / 20 - math.pi / 2
        r1 = sr + 31; r2 = sr + (55 if k % 2 == 0 else 45)
        doc.line(scx + r1 * math.cos(a), scy + r1 * math.sin(a),
                 scx + r2 * math.cos(a), scy + r2 * math.sin(a), GOLD, 2.8, 0.95)
    doc.circle(scx, scy, sr, GOLD)
    doc.circle(scx, scy, sr - 11, "none", "#F9E3A8", 1.3, 0.8)
    doc.text(scx, scy + 16, "1 = C", size=83, fill=INK, family=LATIN, weight=700, anchor="middle", italic=True)
    doc.text(scx, scy + 51, "C MAJOR  ·  4 / 4", size=17.5, fill=INK, family=SANS_CN, weight=600,
             anchor="middle", spacing=1.6)
    doc.text(scx, scy - 78, "C 调练习版", size=18, fill=INK, family=SERIF_CN, weight=900,
             anchor="middle", spacing=2)

    doc.text(90, 88, "PIANO FIELD NOTES  /  No. 01-C  /  C EDITION", size=16.5, fill=MELODY,
             family=SANS_CN, weight=600, spacing=2.8)
    doc.line(90, 106, 322, 106, MELODY, 2.0, 0.95, cap="butt")
    doc.text(78, 260, "Summer", size=176, fill=INK, family=LATIN, weight=700, italic=True)
    doc.text(92, 335, "C 调练习版", size=58, fill=INK, family=SERIF_CN, weight=900, spacing=1.4)
    doc.text(498, 331, "1 = C  ·  4 / 4  ·  ♩ ≈ 90", size=23, fill=INK_SOFT, family=LATIN,
             weight=700)
    doc.text(92, 393, "先从白键开始，再回到原调 D。", size=28, fill=INK, family=SERIF_CN, weight=900)
    doc.text(92, 438, "同一套指法，整体下移 2 个半音；音名、和弦、手位和五线谱全部重新排好。", size=19,
             fill=INK_SOFT, family=SANS_CN)

    # ---- transposition key ----
    by, bh = 476, 117
    doc.rect(90, by, 1520, bh, INK, rx=26)
    doc.text(120, by + 35, "换的是调，不是指法。", size=26, fill=GOLD, family=SERIF_CN, weight=900)
    for i, tok in enumerate(["D → C", "E → D", "F♯ → E", "G → F", "A → G", "B → A", "C♯ → B"]):
        doc.text(120 + i * 202, by + 75, tok, size=24, fill=CARD, family=LATIN, weight=700)
    doc.text(120, by + 101, "和弦：Bm→Am · G→F · A→G · D→C · F♯m→Em · E→D　｜　左手 5–2–1–2、右手 1–2–3–4 都不变",
             size=15.5, fill="#D4E2DA", family=SANS_CN)

    y = section_heading(
        doc, 625, "01", "THE C-MAJOR STUDY SCORE",
        "同样的手指，换一片白键",
        "这一版所有实际音符都在白键上。五线谱与简谱仍逐小节对齐；红＝右手，青＝左手，灰色数字＝延音。",
    )
    y += 4

    phrase_header(doc, y, "1–4", "前奏｜左手先走", "INTRO  ·  第 4 小节最后一拍右手加入 G4 C5 D5 E5")
    y += 55
    rn.draw_system(doc, C_BARS[0:4], y, first=True, key="C"); y += 370

    phrase_header(doc, y, "5–8", "主题第一句｜右手开始唱", "THEME A1  ·  C 调；长音照样拖住，句尾四颗十六分")
    y += 55
    rn.draw_system(doc, C_BARS[4:8], y, key="C"); y += 370

    phrase_header(doc, y, "9–12", "主题第二句｜把旋律抬高一层",
                  "THEME A2  ·  和声 G–F ｜ Em–Am ｜ D–F ｜ G")
    y += 55
    rn.draw_system(doc, C_BARS[8:12], y, key="C"); y += 374

    coda_top = y
    rn.draw_coda(doc, C_BARS[12], coda_top, key="C")
    y = coda_top + 300

    # ---- quick C-major facts / hand positions ----
    doc.rect(90, y, 1520, 250, CARD, rx=24, stroke="#E3D8C1", sw=1.3)
    doc.rect(90, y, 7, 250, GOLD, rx=3.5)
    doc.text(122, y + 40, "C 调速查", size=27, fill=INK, family=SERIF_CN, weight=900)
    rows = [
        ("右手 · 第 4–8 小节", "1=G4   2=C5   3=D5   4=E5   5=F5 → G5", MELODY),
        ("右手 · 第 9–12 小节", "1=C5   2=D5   3=E5   4=F5   5=G5 → A5", MELODY),
        ("左手 · 每两拍", "Am → F ｜ G → C ｜ Am → F ｜ G → C ｜ G → F ｜ Em → Am ｜ D → F ｜ G → G", ACCOMP),
    ]
    for k, (lbl, val, col) in enumerate(rows):
        yy = y + 78 + k * 43
        doc.text(122, yy, lbl, size=17, fill=col, family=SANS_CN, weight=600)
        doc.text(346, yy + 1, val, size=20.5, fill=INK, family=LATIN if k < 2 else SANS_CN, weight=700)
    doc.text(122, y + 219, "第 11 小节的 D 大三和弦：简化左手只弹 D–A 空五度，所以不会出现 F♯ 这个黑键。C 调谱里实际弹出的音全是白键。",
             size=15.5, fill=INK_SOFT, family=SANS_CN)

    # footer
    fy = y + 282
    rule(doc, 90, 1610, fy, INK, 0.35, 1.2)
    doc.text(92, fy + 38, "C 调练习版  ·  原调 D 大调的整体下移 2 个半音版本", size=16.5,
             fill=INK, family=SANS_CN, weight=600)
    doc.text(1608, fy + 38, "同一条 7 天练习路线，详见主教学长图", size=15.5, fill=INK_SOFT,
             family=SANS_CN, anchor="end")
    doc.text(92, fy + 69,
             "先用这一版熟悉音型与指法；顺了之后，把 ON LOOP 的调性切回 D 调（原调），音名、和弦与键盘位置都会跟着上去 2 个半音。",
             size=14, fill=INK_SOFT, family=SANS_CN)
    doc.text(92, fy + 95,
             "非官方入门教学节选；原曲版权归原作者及相关权利人所有。指法只是建议，按你的手调整。",
             size=13.5, fill=INK_SOFT, family=SANS_CN)
    doc.height = int(fy + 126)

    out_svg = OUT / "summer-score-C.svg"
    out_svg.write_text(doc.render(), encoding="utf-8")
    env = dict(os.environ); env["FONTCONFIG_FILE"] = str(ROOT / "fonts.conf")
    subprocess.run(["rsvg-convert", "-w", "2550", str(out_svg), "-o", str(OUT / "summer-score-C.png")], check=True, env=env)
    subprocess.run(["rsvg-convert", "-f", "pdf", "-w", "2550", str(out_svg), "-o", str(OUT / "summer-score-C.pdf")], check=True, env=env)
    print("C poster height", doc.height)


if __name__ == "__main__":
    main()
