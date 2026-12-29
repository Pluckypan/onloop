#!/usr/bin/env python3
"""A one-sheet Faded study map: how to practise + all 13 read-along bars.

The musical staves come from the same one-bar SVGs as the live practice
console, so what the learner hears/sees is exactly what is on the sheet.
"""
from __future__ import annotations

import base64
import json
import math
import os
import shutil
import subprocess
from pathlib import Path

from render_notation import (
    SvgDoc, INK, INK_SOFT, PAPER, CARD, MELODY, ACCOMP, GOLD, LINE,
)
from make_poster import rule, paragraph, gold_number, SERIF_CN, SANS_CN, LATIN
from make_nowscore import svg_height_from_uri

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
W = 1400
M = 78

KEYS = {
    "C": {
        "name": "A 小调 · 白键入门",
        "sub": "全白键练习版 · 相对原调下移 6 个半音",
        "prog": "Am → F → C → G",
        "chord_chip": "C / A minor",
        "file": "faded-score-C.png",
    },
    "F#": {
        "name": "D♯ 小调 · 原调",
        "sub": "原调 D♯ 小调 / F♯ 大调 · 6 个升号",
        "prog": "D♯m → B → F♯ → C♯",
        "chord_chip": "F♯ / D♯ minor",
        "file": "faded-score.png",
    },
}


def wrap_lines(text: str, max_w: float, size: float) -> list[str]:
    lines, cur, width = [], "", 0.0
    for ch in text:
        w = size * (1.02 if ord(ch) > 0x2E80 else 0.54)
        if cur and width + w > max_w:
            lines.append(cur); cur = ""; width = 0.0
        cur += ch; width += w
    if cur: lines.append(cur)
    return lines


def practice_label(doc, x, y, no, title, color=MELODY):
    doc.text(x, y, no, size=17, fill=color, family=SANS_CN, weight=700, spacing=1.2)
    doc.text(x, y + 35, title, size=27, fill=INK, family=SERIF_CN, weight=900)


def header(doc, key):
    k = KEYS[key]
    # top eyebrow
    doc.text(M, 86, "PIANO FIELD NOTES  /  No. 02", size=18, fill=MELODY,
             family=SANS_CN, weight=600, spacing=3.0)
    doc.line(M, 106, M + 266, 106, MELODY, 2.2, 0.95, cap="butt")

    # sun tempo disc on the right
    scx, scy, sr = 1200, 256, 166
    doc.circle(scx, scy, sr, GOLD)
    doc.circle(scx, scy, sr - 12, "none", "#F9E3A8", 1.5, 0.75)
    doc.text(scx, scy + 20, "90", size=98, fill=INK, family=LATIN, weight=700, anchor="middle")
    doc.text(scx, scy + 57, "BPM  ·  4 / 4", size=18, fill=INK, family=SANS_CN, weight=600,
             anchor="middle", spacing=2.0)
    doc.text(scx, scy - 74, "ALAN WALKER  /  2015", size=15, fill=INK, family=SANS_CN,
             weight=600, anchor="middle", spacing=1.2)

    # wordmark
    doc.text(64, 312, "Faded", size=224, fill=INK, family=LATIN, weight=700, italic=True)
    doc.text(M, 356, "ALAN WALKER  /  消逝", size=18, fill=MELODY, family=SANS_CN,
             weight=600, spacing=1.6)
    doc.text(M, 418, "入门慢练教学节选", size=50, fill=INK, family=SERIF_CN, weight=900)
    doc.text(M + 452, 417, "29 小节 · 主歌到副歌", size=19, fill=INK_SOFT,
             family=SANS_CN, weight=400)

    paragraph(doc, M + 2, 476, [
        "先让左手走稳，再让右手唱出来。",
        "同音重复别赶；能听见每一拍，比弹快更重要。",
    ], size=22, fill=INK, lh=32)

    y0 = 570
    rule(doc, M, W - M, y0, INK, 0.55, 1.5)
    stats = [("29 小节", "学习 LOOP"), ("4 / 4", "拍号 METER"), ("A 小调 / D♯ 小调", "练习调 KEY"), ("2 颗/拍", "左手八分")]
    for i, (v, l) in enumerate(stats):
        x = M + 8 + i * 303
        doc.text(x, y0 + 47, v, size=40, fill=INK, family=SERIF_CN, weight=900)
        doc.text(x + 2, y0 + 75, l, size=14, fill=INK_SOFT, family=SANS_CN,
                 weight=600, spacing=1.3)
    rule(doc, M, W - M, y0 + 92, INK, 0.2, 1.0)

    # current key line
    doc.text(M + 2, y0 + 133, k["name"], size=25, fill=INK, family=SERIF_CN, weight=900)
    doc.text(M + 286, y0 + 132, k["sub"], size=16, fill=INK_SOFT, family=SANS_CN, weight=400)
    return y0 + 164


def practice_cards(doc, y, key):
    k = KEYS[key]
    doc.text(M, y, "怎样练  /  THE SMALL MAP", size=17, fill=MELODY, family=SANS_CN,
             weight=600, spacing=2.1)
    doc.text(M, y + 44, "把一整首歌拆成三个动作", size=34, fill=INK,
             family=SERIF_CN, weight=900)
    y += 72
    cards = [
        ("01", "左手 · 一圈四个和弦", [k["prog"], "每拍两颗八分：根音—五音—三音—五音。", "原版 Faded 的八分分解；先闭眼走两圈。"], ACCOMP),
        ("02", "右手 · 先弹原版前奏", ["第 1–4 小节：一拍一个音。", "主歌 5–12、预副歌 13–16、副歌 17–29；", "短音先分开，再放回句子里。"], MELODY),
        ("03", "合手 · 只慢接缝", ["第 4 → 5、第 12 → 13、第 16 → 17 小节。", "先接四次，再把整段接起来。", "60 → 70 → 90 BPM，一次一档。"], "#9A7A1E"),
    ]
    cw, gap, ch = 397, 22, 236
    for i, (no, title, lines, accent) in enumerate(cards):
        x = M + i * (cw + gap)
        doc.rect(x, y, cw, ch, CARD, rx=20, stroke="#E4DAC3", sw=1.5)
        doc.rect(x, y + 20, 5, ch - 40, accent, rx=2.5)
        doc.text(x + 28, y + 38, no, size=18, fill=accent, family=SANS_CN, weight=700)
        doc.text(x + 28, y + 73, title, size=23, fill=INK, family=SERIF_CN, weight=900)
        line_y = y + 112
        for ln in lines:
            for wrapped in wrap_lines(ln, cw - 58, 17.5)or [ln]:
                doc.text(x + 28, line_y, wrapped, size=17.5, fill=INK_SOFT, family=SANS_CN, weight=400)
                line_y += 27
    return y + ch + 50


def embed_bar(doc, uri, x, y, w):
    h = w * svg_height_from_uri(uri) / 1000
    doc.add(f'<image x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'preserveAspectRatio="xMidYMid meet" xlink:href="{uri}"/>')
    return h


def score_section(doc, y, key, bars, now, tips):
    doc.text(M, y, "整段谱  /  THE STUDY LOOP", size=17, fill=MELODY,
             family=SANS_CN, weight=600, spacing=2.1)
    doc.text(W - M, y, "红 = 右手  ·  青 = 左手  ·  数字 = 简谱音级", size=15.5, fill=INK_SOFT,
             family=SANS_CN, weight=500, anchor="end")
    y += 42
    groups = [(1, 4, "01", "前奏 · 右手一拍一个音", ACCOMP),
              (5, 12, "02", "主歌 · 右手句子进来", MELODY),
              (13, 16, "03", "预副歌 · 把节奏推起来", MELODY),
              (17, 29, "04", "副歌 · 原版第一段", MELODY)]

    for a, b, no, title, accent in groups:
        doc.rect(M, y, 5, 42, accent, rx=2.5)
        doc.text(M + 20, y + 32, no, size=17, fill=accent, family=SANS_CN, weight=700)
        doc.text(M + 50, y + 34, title, size=27, fill=INK, family=SERIF_CN, weight=900)
        rule(doc, M + 340, W - M, y + 25, INK, 0.18, 1.0)
        y += 64
        w = W - 2 * M
        for n in range(a, b + 1):
            bar = bars[n - 1]
            # small header line above each snippet
            doc.text(M + 4, y + 1, f"第 {n:02d} 小节", size=15, fill=INK_SOFT,
                     family=SANS_CN, weight=600)
            doc.text(W - M - 4, y + 1, f"{bar['chords'][key][0] if bar['chords'] else ''}",
                     size=15, fill=INK_SOFT, family=SANS_CN, weight=600, anchor="end")
            y += 12
            h = embed_bar(doc, now[key][n - 1], M, y, w)
            y += h + 8
            # one small teaching line
            tip = tips[key][n - 1]
            lines = wrap_lines(tip, w - 6, 17.5)[:2]
            for li, line in enumerate(lines):
                doc.text(M + 5, y + 14 + li * 24, line, size=17.5, fill=INK_SOFT,
                         family=SANS_CN, weight=400)
                y += 24
            y += 19
        y += 8
    return y


def footer(doc, y):
    rule(doc, M, W - M, y, INK, 0.35, 1.2)
    doc.text(M, y + 42, "Faded  ·  Alan Walker  ·  2015  ·  非官方入门教学节选", size=16.5,
             fill=INK, family=SANS_CN, weight=600)
    doc.text(W - M, y + 42, "原调 D♯ 小调 / F♯ 大调  ·  4/4  ·  90 BPM  ·  29 小节学习段",
             size=15.5, fill=INK_SOFT, family=SANS_CN, anchor="end")
    doc.text(M, y + 76,
             "右手节奏据 MIDIPiano 的 Faded 完整双手谱（29 小节）转写；和声为四和弦循环 D♯m–B–F♯–C♯（A 小调白键版 Am–F–C–G）；",
             size=14.5, fill=INK_SOFT, family=SANS_CN)
    doc.text(M, y + 101,
             "左手八分分解据 Méthode Tous à la musique 的 Faded 入门教程；右手指法未标注，练习路线为教学版整理。原曲版权归原作者及相关权利人所有。",
             size=14.5, fill=INK_SOFT, family=SANS_CN)
    doc.text(M, y + 126,
             "核对来源：MIDIPiano Faded 完整双手谱；Piano Keyboard Notes Faded 字母谱；Music With Patrina（4 和弦 5 伴奏型）；Musicnotes F♯ Major；Cifra Club 和弦表。",
             size=13.2, fill=INK_SOFT, family=SANS_CN)
    doc.text(M, y + 151,
             "个人学习交流用，非出版社乐谱。指法为建议：按你的手调整，疼就停。",
             size=13.2, fill=INK_SOFT, family=SANS_CN)
    return y + 180


def build(key: str):
    now = json.loads((OUT / "faded-nowscore-snippets.json").read_text(encoding="utf-8"))
    # Lightweight helpers: same text as the app but generated here to keep the sheet standalone.
    # Pull the practice copy from the generated project file.
    proj = json.loads((OUT / "projects" / "faded.song.json").read_text(encoding="utf-8"))
    tips = {k: [b["tips"][k] for b in proj["bars"]] for k in ("C", "F#")}
    # chord values need to be lists for the little top-right label
    bars = json.loads(json.dumps(proj["bars"]))
    doc = SvgDoc()
    doc.width = W
    y = header(doc, key)
    y = practice_cards(doc, y + 18, key)
    y = score_section(doc, y, key, bars, now, tips)
    y = footer(doc, y + 12)
    doc.height = int(y + 8)
    doc.parts.insert(0, f'<rect x="0" y="0" width="{W}" height="{doc.height}" fill="{PAPER}"/>')
    for yy in (40, doc.height - 40):
        for xx in (36, W - 36):
            doc.line(xx - 8, yy, xx + 8, yy, INK, 0.8, 0.28, cap="butt")
            doc.line(xx, yy - 8, xx, yy + 8, INK, 0.8, 0.28, cap="butt")
    svg_path = OUT / ("faded-score-C.svg" if key == "C" else "faded-score.svg")
    svg_path.write_text(doc.render(), encoding="utf-8")
    png_path = OUT / KEYS[key]["file"]
    env = dict(os.environ); env["FONTCONFIG_FILE"] = str(ROOT / "fonts.conf")
    rsvg = shutil.which("rsvg-convert") or "/opt/homebrew/bin/rsvg-convert"
    subprocess.run([rsvg, "-w", "2100", str(svg_path), "-o", str(png_path)], check=True, env=env)
    print("wrote", png_path.name, "svg height", doc.height, "png pixels")


if __name__ == "__main__":
    # C beige/white-key study and F-sharp original
    for k in ("C", "F#"):
        build(k)
