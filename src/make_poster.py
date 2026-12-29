#!/usr/bin/env python3
"""Build the one-sheet Summer learning poster (SVG -> PNG/PDF via rsvg)."""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

import notes
import render_notation as rn
from render_notation import (
    SvgDoc, INK, INK_SOFT, PAPER, CARD, MELODY, ACCOMP, GOLD, LINE,
)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

W = 1700
SERIF_CN = "Songti SC"
SANS_CN = "Hiragino Sans GB"
LATIN = "Baskerville"
DIDOT = "Didot"


# ---------------------------------------------------------------------------
# small layout helpers
# ---------------------------------------------------------------------------
def section_heading(doc: SvgDoc, y: float, no: str, kicker: str, title: str, sub: str = "",
                    color: str = INK, kicker_color: str = MELODY):
    """A masthead-like section intro.  Returns the y just below the block."""
    doc.text(92, y + 18, f"{no}  /  {kicker}", size=16.5, fill=kicker_color,
             family=SANS_CN, weight=600, spacing=1.6)
    doc.text(92, y + 69, title, size=43, fill=color, family=SERIF_CN, weight=900)
    if sub:
        doc.text(93, y + 104, sub, size=18.5, fill=INK_SOFT if color == INK else "#C7D7CE",
                 family=SANS_CN, weight=400)
        return y + 122
    return y + 84


def rule(doc: SvgDoc, x1, x2, y, color=INK, opacity=0.22, sw=1.15):
    doc.line(x1, y, x2, y, color, sw, opacity, cap="butt")


def chip(doc: SvgDoc, x, y, text, size=17, fill=INK, fg=CARD, weight=600,
         padx=16, pady=12, radius=17, family=SANS_CN, stroke="none"):
    # width estimate: Chinese characters roughly size wide; Latin about .56 size
    w = 0.0
    for ch in text:
        if ord(ch) > 0x2E80:
            w += size * 1.03
        elif ch in " ·/|—":
            w += size * 0.45
        else:
            w += size * 0.58
    w += 2 * padx
    h = size + 2 * pady
    doc.rect(x, y, w, h, fill, rx=radius, stroke=stroke, sw=1.2)
    doc.text(x + w / 2, y + pady + size * 0.86, text, size=size, fill=fg,
             family=family, weight=weight, anchor="middle")
    return w, h


def paragraph(doc: SvgDoc, x, y, lines, size=18, fill=INK, family=SANS_CN,
              weight=400, lh=27):
    for i, line in enumerate(lines):
        doc.text(x, y + i * lh, line, size=size, fill=fill, family=family, weight=weight)


def gold_number(doc: SvgDoc, cx, cy, number, r=16, size=19, fill=GOLD, fg=INK):
    doc.circle(cx, cy, r, fill)
    doc.text(cx, cy + size * 0.35, str(number), size=size, fill=fg,
             family=LATIN, weight=700, anchor="middle")


# ---------------------------------------------------------------------------
# HEADER
# ---------------------------------------------------------------------------
def header(doc: SvgDoc) -> float:
    # a sun that is also the tempo marking
    scx, scy, sr = 1416.0, 293.0, 196.0
    # dashed rays
    for k in range(24):
        a = 2 * math.pi * k / 24 - math.pi / 2
        r1 = sr + 39
        r2 = sr + (66 if k % 2 == 0 else 55)
        doc.line(scx + r1 * math.cos(a), scy + r1 * math.sin(a),
                 scx + r2 * math.cos(a), scy + r2 * math.sin(a),
                 GOLD, 3.1, 0.95, cap="round")
    doc.circle(scx, scy, sr, GOLD)
    doc.circle(scx, scy, sr - 13, "none", "#F9E3A8", 1.5, 0.75)
    doc.text(scx, scy + 22, "90", size=112, fill=INK, family=LATIN, weight=700,
             anchor="middle")
    doc.text(scx, scy + 60, "BPM  ·  4 / 4", size=20, fill=INK, family=SANS_CN,
             weight=600, anchor="middle", spacing=2.2)
    doc.text(scx, scy - 68, "原调  D  MAJOR", size=18, fill=INK, family=SANS_CN,
             weight=600, anchor="middle", spacing=1.8)

    # eyebrow
    doc.text(90, 92, "PIANO FIELD NOTES  /  No. 01", size=18, fill=MELODY,
             family=SANS_CN, weight=600, spacing=3.0)
    doc.line(90, 111, 322, 111, MELODY, 2.2, 0.95, cap="butt")

    # the big word
    doc.text(78, 305, "Summer", size=250, fill=INK, family=LATIN, weight=700, italic=True)
    doc.text(92, 368, "久石让 / JOE HISAISHI", size=19, fill=MELODY, family=SANS_CN,
             weight=600, spacing=1.4)
    doc.text(92, 422, "菊次郎的夏天", size=55, fill=INK, family=SERIF_CN,
             weight=900, spacing=1.5)
    doc.text(444, 421, "电影主题曲 · 1999", size=19, fill=INK_SOFT, family=SANS_CN,
             weight=400, spacing=0.8)

    paragraph(doc, 93, 485, [
        "今天不贪多：4 小节前奏、8 小节主题、1 个收束和弦。",
        "把两只手分开练，再缝成同一条旋律。",
    ], size=22.5, fill=INK, lh=33)

    # stat band (three items left of the sun; composition stats on a rule)
    y0 = 570
    rule(doc, 90, 1060, y0, INK, 0.55, 1.5)
    stats = [
        ("D 大调", "原调 KEY"),
        ("4 / 4", "拍号 METER"),
        ("13 小节", "入门 LOOP"),
    ]
    for i, (v, l) in enumerate(stats):
        x = 92 + i * 323
        doc.text(x, y0 + 46, v, size=43, fill=INK, family=SERIF_CN, weight=900)
        doc.text(x + 2, y0 + 75, l, size=14.5, fill=INK_SOFT, family=SANS_CN,
                 weight=600, spacing=1.4)
    rule(doc, 90, 1060, y0 + 92, INK, 0.2, 1.0)

    # wide-purpose note near top right below sun
    doc.text(1072, 546, "五线谱 × 简谱 × 指法 × 练习路线", size=19, fill=INK,
             family=SANS_CN, weight=600, anchor="middle", spacing=0.8)
    doc.rect(980, 575, 520, 42, INK, rx=21)
    doc.text(1240, 603, "非官方教学版 · 取材原版", size=17.5, fill=CARD,
             family=SANS_CN, weight=600, anchor="middle", spacing=1.2)

    return 700.0


# ---------------------------------------------------------------------------
# 00 — HOW TO READ
# ---------------------------------------------------------------------------
def read_cards(doc: SvgDoc, y: float) -> float:
    y = section_heading(
        doc, y, "00", "HOW TO READ",
        "读谱，只需要先懂四件事",
        "别急着两只手一起上。先把这一张图当成一张地图：颜色、数字、弧线、黄圈，各管一件事。",
    )
    cy = y + 16
    ch = 182
    gap = 16
    cw = (1520 - 3 * gap) / 4

    cards = []
    for i in range(4):
        x = 90 + i * (cw + gap)
        doc.rect(x, cy, cw, ch, CARD, rx=18, stroke="#E8DDC5", sw=1.3)
        doc.text(x + 24, cy + 30, ["读数字", "看颜色", "认弧线", "用指法"][i],
                 size=15.5, fill=MELODY if i != 3 else ACCOMP, family=SANS_CN,
                 weight=600, spacing=1.4)
        cards.append((x, cy, cw, ch))

    # 1. digits
    x = cards[0][0]
    doc.text(x + 24, cy + 92, "1 = D", size=49, fill=INK, family=LATIN, weight=700, italic=True)
    doc.text(x + 24, cy + 119, "1 2 3 4 5 6 7", size=20, fill=INK, family=LATIN, weight=700,
             spacing=2.0)
    doc.text(x + 24, cy + 142, "D E F♯ G A B C♯", size=17.5, fill=INK_SOFT, family=LATIN,
             weight=700, spacing=1.3)
    doc.text(x + 24, cy + 166, "无点 1 = D4；上下加点换八度。", size=14.5, fill=INK_SOFT,
             family=SANS_CN)

    # 2. colours
    x = cards[1][0]
    doc.circle(x + 40, cy + 70, 10.5, MELODY)
    doc.text(x + 63, cy + 78, "右手 · 旋律", size=24, fill=MELODY, family=SANS_CN, weight=600)
    doc.circle(x + 40, cy + 110, 10.5, ACCOMP)
    doc.text(x + 63, cy + 118, "左手 · 伴奏", size=24, fill=ACCOMP, family=SANS_CN, weight=600)
    doc.text(x + 24, cy + 151, "五线谱在上，简谱在下；", size=14.5, fill=INK_SOFT)
    doc.text(x + 24, cy + 170, "同一小节对齐，是同一条音乐。", size=14.5, fill=INK_SOFT)

    # 3. tie
    x = cards[2][0]
    doc.text(x + 26, cy + 100, "2", size=52, fill=INK, family=LATIN, weight=700)
    doc.path(f"M {x+80} {cy+78} Q {x+117} {cy+45}, {x+155} {cy+78}",
             stroke=INK, sw=2.8, opacity=0.95)
    doc.text(x + 164, cy + 100, "2", size=52, fill="#B8B2A6", family=LATIN, weight=700)
    doc.text(x + 24, cy + 138, "弧线 = 延音", size=21, fill=INK, family=SANS_CN, weight=600)
    doc.text(x + 24, cy + 162, "只弹一次，把声音拖住；", size=14.5, fill=INK_SOFT)
    doc.text(x + 24, cy + 180, "灰色数字不要重弹。", size=14.5, fill=INK_SOFT)

    # 4. fingering
    x = cards[3][0]
    for k in range(5):
        gold_number(doc, x + 42 + k * 44, cy + 82, k + 1, r=17.5, size=20)
    doc.text(x + 24, cy + 129, "1 拇指  →  5 小指", size=20, fill=INK, family=SANS_CN, weight=600)
    doc.text(x + 24, cy + 154, "黄圈里的数字是指法，不是音高。", size=14.5, fill=INK_SOFT)
    doc.text(x + 24, cy + 172, "别扭就换指，手疼就停。", size=14.5, fill=INK_SOFT)

    # the scale ribbon
    ry = cy + ch + 24
    doc.rect(90, ry, 1520, 51, "#E9E4D5", rx=25.5)
    doc.text(120, ry + 33, "1 = D      2 = E      3 = F♯      4 = G      5 = A      6 = B      7 = C♯",
             size=22, fill=INK, family=LATIN, weight=700, spacing=1.0)
    doc.text(1260, ry + 32, "无点 1 = D4 · 点是八度 · 0 = 休止",
             size=17.5, fill=INK_SOFT, family=SANS_CN, weight=600, anchor="start")
    return ry + 51 + 20


# ---------------------------------------------------------------------------
# 01 — SCORE
# ---------------------------------------------------------------------------
def phrase_header(doc: SvgDoc, y: float, span: str, title: str, sub: str):
    rule(doc, 90, 1610, y, INK, 0.28, 1.1)
    doc.rect(90, y + 13, 78, 30, INK, rx=15)
    doc.text(129, y + 33.5, span, size=17, fill=CARD, family=LATIN, weight=700,
             anchor="middle")
    doc.text(184, y + 40, title, size=29, fill=INK, family=SERIF_CN, weight=900)
    doc.text(1606, y + 37, sub, size=15.8, fill=INK_SOFT, family=SANS_CN, weight=400,
             anchor="end")


def score_section(doc: SvgDoc, y: float) -> float:
    y = section_heading(
        doc, y, "01", "THE SCORE",
        "先分开两只手，再让它们相遇",
        "每一行都是同一小节的两种写法——上面五线谱，下面简谱。请横着读一行，再往下走。",
    )
    y += 4
    # -- intro --
    phrase_header(doc, y, "1–4", "前奏｜先让左手一个人走",
                  "INTRO  ·  第 4 小节最后四颗十六分，右手才加入")
    y += 55
    rn.draw_system(doc, notes.BARS[0:4], y, first=True)
    y += 360 + 10

    # -- theme 1 --
    phrase_header(doc, y, "5–8", "主题第一句｜右手开始唱",
                  "THEME A1  ·  长音拖住，句尾轻轻起跑")
    y += 55
    rn.draw_system(doc, notes.BARS[4:8], y)
    y += 360 + 10

    # -- theme 2 --
    phrase_header(doc, y, "9–12", "主题第二句｜把旋律抬高一层",
                  "THEME A2  ·  手位右移，和声换成 A–G ｜ F♯m–Bm ｜ E–G ｜ A")
    y += 55
    rn.draw_system(doc, notes.BARS[8:12], y)
    y += 360 + 16

    # -- coda --
    coda_top = y
    rn.draw_coda(doc, notes.BARS[12], coda_top)
    y = coda_top + 306

    # closing recipe strip
    doc.rect(90, y, 1520, 56, "#E8EEE5", rx=20)
    doc.text(116, y + 36, "弹法", size=18, fill=ACCOMP, family=SANS_CN, weight=700)
    doc.text(174, y + 36,
             "1–4 → 5–8 → 9–12 → 尾声。想循环，就从第 12 小节末的四颗十六分接回第 5 小节；第二遍再加结尾。",
             size=18.3, fill=INK, family=SANS_CN, weight=400)
    y += 56 + 45
    return y


# ---------------------------------------------------------------------------
# 02 — LEFT HAND & HAND POSITIONS
# ---------------------------------------------------------------------------
def left_hand_section(doc: SvgDoc, y: float) -> float:
    y = section_heading(
        doc, y, "02", "LEFT HAND & HAND POSITIONS",
        "左手：一条公式，六种颜色",
        "左手只背一条动作：根音 → 五音 → 高八度 → 五音。每个音半拍；指法从头到尾都是 5–2–1–2。",
    )
    # formula panel
    py = y + 10
    ph = 151
    doc.rect(90, py, 1520, ph, INK, rx=28)
    doc.text(122, py + 32, "万能四拍  /  每两拍一个和弦", size=16, fill=GOLD, family=SANS_CN,
             weight=600, spacing=1.5)
    steps = [("5", "根音", "B2"), ("2", "五音", "F♯3"), ("1", "高八度", "B3"), ("2", "五音", "F♯3")]
    center_xs = [270, 640, 1010, 1380]
    for i, (fing, desc, nm) in enumerate(zip([s[0] for s in steps], [s[1] for s in steps], [s[2] for s in steps])):
        cx = center_xs[i]
        doc.circle(cx - 106, py + 89, 27, GOLD)
        doc.text(cx - 106, py + 100, fing, size=33, fill=INK, family=LATIN, weight=700, anchor="middle")
        doc.text(cx - 64, py + 84, desc, size=17.5, fill="#D9E6DF", family=SANS_CN, weight=400)
        doc.text(cx - 64, py + 114, nm, size=32, fill=CARD, family=LATIN, weight=700)
        if i < 3:
            doc.text(cx + 113, py + 102, "→", size=32, fill=GOLD, family=LATIN, weight=700, anchor="middle")
    # little example tag
    doc.rect(1395, py + 21, 190, 30, "none", rx=15, stroke=GOLD, sw=1.2)
    doc.text(1490, py + 42, "例：Bm 一小节", size=15, fill=GOLD, family=SANS_CN, weight=600,
             anchor="middle")

    # six chord cards
    cy = py + ph + 22
    cw = 242
    gap = 12
    ch = 131
    chord_data = [
        ("Bm", "B · D · F♯", "B2  F♯3  B3  F♯3", "Ⅵ ／ 小调色彩"),
        ("G", "G · B · D", "G2  D3  G3  D3", "Ⅳ ／ 明亮"),
        ("A", "A · C♯ · E", "A2  E3  A3  E3", "Ⅴ ／ 向前"),
        ("D", "D · F♯ · A", "D3  A3  D4  A3", "Ⅰ ／ 回家"),
        ("F♯m", "F♯ · A · C♯", "F♯2  C♯3  F♯3  C♯3", "Ⅲ ／ 变软"),
        ("E", "E · G♯ · B", "E2  B2  E3  B2", "原版的大三和弦"),
    ]
    note_map = {"F♯m": "F♯m"}
    for i, (name, tones, arp, flavor) in enumerate(chord_data):
        x = 90 + i * (cw + gap)
        doc.rect(x, cy, cw, ch, CARD, rx=16, stroke="#E0D8C4", sw=1.2)
        doc.rect(x, cy + 16, 5, ch - 32, ACCOMP, rx=2.5)
        doc.text(x + 20, cy + 38, name, size=33, fill=INK, family=LATIN, weight=700, italic=True)
        doc.text(x + cw - 18, cy + 36, flavor, size=12.2, fill=INK_SOFT, family=SANS_CN,
                 weight=600, anchor="end")
        doc.text(x + 20, cy + 68, tones, size=19.5, fill=INK, family=LATIN, weight=700)
        doc.text(x + 20, cy + 103, arp, size=16.5, fill=ACCOMP, family=LATIN, weight=700)
        doc.text(x + cw - 18, cy + 121, "5–2–1–2", size=12.5, fill=INK_SOFT, family=LATIN,
                 weight=700, anchor="end")

    # note about E vs Em and chord map
    ty = cy + ch + 20
    doc.text(92, ty + 17, "第 9–12 小节的原版和声：", size=16.5, fill=INK_SOFT, family=SANS_CN, weight=600)
    doc.text(308, ty + 18, "A–G  ｜  F♯m–Bm  ｜  E–G  ｜  A–A", size=19, fill=INK,
             family=LATIN, weight=700, italic=True)
    doc.text(1608, ty + 17, "E 是大三和弦：E–G♯–B，不要弹成 Em。",
             size=15.5, fill=INK_SOFT, family=SANS_CN, anchor="end")
    ty += 38

    # right-hand positions
    doc.text(92, ty + 30, "右手：只在第 9 小节前换一次手位", size=30, fill=INK,
             family=SERIF_CN, weight=900)
    doc.text(1608, ty + 29, "所有指法都可以按你的手调整；目标是舒服、连贯。",
             size=15.5, fill=INK_SOFT, family=SANS_CN, anchor="end")
    hy = ty + 48
    # two hand-position cards
    hcards = [
        ("第 4–8 小节 ｜ A4 起句",
         [("1", "A4"), ("2", "D5"), ("3", "E5"), ("4", "F♯5"), ("5", "G5→A5")],
         "拇指先落在 A4。到第 8 小节的 A5，用 5 指往右探一步，不要耸肩。"),
        ("第 9–12 小节 ｜ D5 起句",
         [("1", "D5"), ("2", "E5"), ("3", "F♯5"), ("4", "G5"), ("5", "A5→B5")],
         "第 9 小节前把 1 指移回 D5；第 11 小节 B5 也交给 5 指。"),
    ]
    for i, (title_, fingers, caption) in enumerate(hcards):
        hx = 90 + i * 768
        hw = 752
        hh = 139
        doc.rect(hx, hy, hw, hh, CARD, rx=20, stroke="#DDD6C6", sw=1.2)
        doc.text(hx + 24, hy + 32, title_, size=21, fill=MELODY if i == 0 else INK,
                 family=SANS_CN, weight=600)
        for k, (fing, note) in enumerate(fingers):
            cx = hx + 55 + k * 135
            gold_number(doc, cx, hy + 67, fing, r=15, size=16)
            doc.text(cx + 22, hy + 74, note, size=20, fill=INK, family=LATIN, weight=700)
        doc.text(hx + 24, hy + 111, caption, size=15.2, fill=INK_SOFT, family=SANS_CN)
    y = hy + hh + 42
    return y


# ---------------------------------------------------------------------------
# 03 — RHYTHM
# ---------------------------------------------------------------------------
def rhythm_panel(doc: SvgDoc, x0, y0, w, h, label, subtitle, blocks, beats_label="1        2        3        4"):
    """Draw a ruler-strip whose horizontal geometry is literal beats."""

    doc.rect(x0, y0, w, h, CARD, rx=20, stroke="#E2D9C5", sw=1.2)
    doc.text(x0 + 22, y0 + 34, label, size=22, fill=INK, family=SANS_CN, weight=600)
    doc.text(x0 + 22, y0 + 59, subtitle, size=15.5, fill=INK_SOFT, family=SANS_CN)
    gx = x0 + 22
    gy = y0 + 98
    gw = w - 44
    gh = 48
    # grid
    for b in range(5):
        xx = gx + b * gw / 4
        doc.line(xx, gy - 5, xx, gy + gh + 5, INK, 0.8, 0.17, cap="butt")
    # ruler numbers
    for b in range(4):
        doc.text(gx + (b + 0.06) * gw / 4, gy - 12, str(b + 1), size=16, fill=INK_SOFT,
                 family=LATIN, weight=700)
    for b in range(4):
        doc.text(gx + (b + 0.38) * gw / 4, gy - 12, "&", size=14, fill=INK_SOFT,
                 family=LATIN, weight=700, anchor="middle")

    # background track
    doc.rect(gx, gy, gw, gh, "#F1E9D8", rx=11, opacity=0.95)

    def fx(beat):
        return gx + beat / 4 * gw

    for (a, b, txt, kind) in blocks:
        if kind == "rest":
            doc.rect(fx(a) + 1, gy + 1, fx(b) - fx(a) - 2, gh - 2, "none", rx=8,
                     stroke="#BEB5A4", sw=1.2)
            # hatch-looking dashes
            for t in range(0, 3):
                doc.line(fx(a) + 8, gy + gh / 2 + t * 0 - 7 + t * 7,
                         fx(b) - 8, gy + gh / 2 - 7 + t * 7, "#C7BDAC", 0.9, 0.55)
            doc.text((fx(a) + fx(b)) / 2, gy + 31, txt, size=18, fill=INK_SOFT,
                     family=SANS_CN, anchor="middle")
        elif kind == "pickup":
            doc.rect(fx(a) + 1, gy + 1, fx(b) - fx(a) - 2, gh - 2, MELODY, rx=8, opacity=0.86)
            doc.text((fx(a) + fx(b)) / 2, gy + 31, txt, size=15.5, fill=CARD,
                     family=SANS_CN, weight=600, anchor="middle")
        else:
            fill = MELODY if kind == "main" else "#EFA58E"
            doc.rect(fx(a) + 1, gy + 1, fx(b) - fx(a) - 2, gh - 2, fill, rx=8)
            doc.text((fx(a) + fx(b)) / 2, gy + 32, txt, size=20, fill=CARD,
                     family=SANS_CN, weight=600, anchor="middle")
    doc.text(x0 + 22, y0 + h - 12, beats_label.replace("        ", "     "), size=1, fill=PAPER, opacity=0)


def rhythm_section(doc: SvgDoc, y: float) -> float:
    y = section_heading(
        doc, y, "03", "RHYTHM",
        "右手只反复两种句型",
        "先不用看音高，只用手拍桌子把节奏念出来。念顺了，再把它交给琴键。",
    )
    py = y + 5
    pw = 746
    ph = 196
    # A: bar 5/7
    blocks_a = [
        (0, .5, "E", "main"), (.5, .75, "D", "main"), (.75, 2.0, "D — 拖住", "tie"),
        (2.0, 3.0, "空", "rest"), (3.0, 4.0, "A D E F♯ ×4", "pickup"),
    ]
    blocks_b = [
        (0, .5, "E", "main"), (.5, .75, "D", "main"), (.75, 1.5, "E — 拖住", "tie"),
        (1.5, 2.0, "F♯", "main"), (2.0, 3.0, "F♯ —", "tie"),
        (3.0, 4.0, "A D E F♯ ×4", "pickup"),
    ]
    rhythm_panel(doc, 90, py, pw, ph, "句型 A ｜ 第 5、7 小节", "长 — 短 — 短（拖）— 空 — 四颗小豆", blocks_a)
    rhythm_panel(doc, 90 + pw + 28, py, pw, ph, "句型 B ｜ 第 6 小节",
                 "长 — 短 — 短（拖）— 短 — 长 — 四颗小豆", blocks_b)
    # sentence under panels
    sy = py + ph + 29
    doc.text(94, sy, "口诀：", size=18, fill=MELODY, family=SANS_CN, weight=700)
    doc.text(154, sy,
             "长音拖满、空拍留住；每句最后四个十六分，是下一句的起跑，不是加速。",
             size=18, fill=INK, family=SANS_CN)
    # mini rhythm tap box
    doc.rect(1260, sy - 26, 348, 42, "#F0E4C6", rx=21)
    doc.text(1434, sy + 3, "拍手：1 & 2 & 3 & 4 &", size=16.5, fill=INK, family=LATIN, weight=700,
             anchor="middle")
    return sy + 44


# ---------------------------------------------------------------------------
# 04 — 7-DAY PLAN
# ---------------------------------------------------------------------------
def plan_section(doc: SvgDoc, y: float) -> float:
    y = section_heading(
        doc, y, "04", "A SMALL PRACTICE PLAN",
        "7 天，每天 15 分钟",
        "不要从头拼命重复。每天只解决一个接缝；慢到不犯错，再快一点。",
    )
    top = y + 8
    gap = 16
    cw = (1520 - 3 * gap) / 4
    ch = 183
    cards = [
        ("1", "摸右手", ["只弹右手：第 4–8 小节。", "先边弹边唱数字，再到 50 BPM。"], "50 BPM"),
        ("2", "左手散步", ["只弹左手：第 1–4 小节。", "5–2–1–2 的手型，闭眼连两遍。"], "自由速度"),
        ("3", "合前奏", ["双手第 1–4 小节。先数四拍；", "左手先走，右手最后一拍进。"], "50 BPM"),
        ("4", "补接缝", ["只接第 4 小节后半 → 第 5 小节。", "连续 4 次不碰壁，再放回整段。"], "不追速度"),
        ("5", "推主题", ["第 5–8 与 9–12 小节分段。", "每段：右手 → 左手 → 合。"], "60 BPM"),
        ("6", "连整段", ["第 1–12 小节连续两遍。", "错了从上一小节重启，不从头。"], "60 → 76"),
        ("7", "收束与录音", ["加尾声，50 → 70 → 90 BPM。", "录一遍，听右手有没有更响。"], "→ 90"),
    ]
    for i, (num, title_, body, time_) in enumerate(cards):
        col = i % 4
        row = i // 4
        x = 90 + col * (cw + gap)
        cy = top + row * (ch + gap)
        doc.rect(x, cy, cw, ch, CARD, rx=18, stroke="#E4DAC4", sw=1.2)
        gold_number(doc, x + 36, cy + 36, num, r=17, size=19)
        doc.text(x + 64, cy + 43, title_, size=23, fill=INK, family=SANS_CN, weight=600)
        doc.text(x + cw - 18, cy + 42, time_, size=13.5, fill=INK_SOFT, family=SANS_CN,
                 weight=600, anchor="end")
        for li, line in enumerate(body):
            doc.text(x + 22, cy + 85 + li * 28, line, size=16.2, fill=INK if li == 0 else INK_SOFT,
                     family=SANS_CN)
        doc.text(x + 22, cy + ch - 18, ["先会一只手", "先会左边", "看左手，不想右手", "来回十次", "分段再合", "稳定优先", "听到音乐"][i],
                 size=13.2, fill=MELODY if i in (2, 4, 6) else INK_SOFT, family=SANS_CN, weight=600)

    # eighth cell: daily recipe (bottom right)
    x = 90 + 3 * (cw + gap)
    cy = top + (ch + gap)
    doc.rect(x, cy, cw, ch, INK, rx=18)
    doc.text(x + 24, cy + 34, "每天 15 分钟怎么分？", size=20, fill=GOLD, family=SANS_CN, weight=600)
    para = [("3′", "复习昨天"), ("7′", "练今天的新接缝"), ("5′", "从头慢连一次")]
    for k, (n, t) in enumerate(para):
        doc.text(x + 24, cy + 78 + k * 31, n, size=22, fill=GOLD, family=LATIN, weight=700)
        doc.text(x + 67, cy + 78 + k * 31, t, size=17.5, fill=CARD, family=SANS_CN)
    doc.text(x + 24, cy + ch - 14, "慢练不是慢，是在给大脑修路。", size=13.2, fill="#BFD3C7", family=SANS_CN)

    return top + 2 * ch + gap + 38


# ---------------------------------------------------------------------------
# 05 — FINISHING TOUCHES
# ---------------------------------------------------------------------------
def finishing_section(doc: SvgDoc, y: float) -> float:
    ph = 326
    doc.rect(90, y, 1520, ph, INK, rx=32)
    doc.text(128, y + 38, "05  /  FINISHING TOUCHES", size=16.5, fill=GOLD,
             family=SANS_CN, weight=600, spacing=1.6)
    doc.text(128, y + 87, "同样的音，怎样弹得更像夏天？", size=40, fill=CARD,
             family=SERIF_CN, weight=900)
    doc.text(1272, y + 83, "音对了，只是开始。", size=21, fill="#B9D1C5",
             family=SERIF_CN, weight=900)
    rule(doc, 128, 1572, y + 107, CARD, 0.22, 1.0)
    tips = [
        ("01", "右手唱出来", "右手比左手多唱一点；左手退半步，把音色铺平。"),
        ("02", "踏板两拍一换", "先弹新和弦，再抬脚、马上踩下；别让两团和声糊在一起。"),
        ("03", "结尾松一点", "90 是目标，不是起点。最后两拍略慢，长音让给余响。"),
        ("04", "下一步加花", "原版第 9–12 小节有八度、双音和十六分加花；先单线，熟了再一层层加。"),
    ]
    for i, (num, head, body) in enumerate(tips):
        x = 128 + i * 366
        doc.text(x, y + 150, num, size=34, fill=GOLD, family=LATIN, weight=700, italic=True)
        doc.text(x + 57, y + 147, head, size=21.5, fill=CARD, family=SANS_CN, weight=600)
        # wrap body to two lines, 18 chars-ish
        lines = []
        buf = ""
        for chx in body:
            units = 1.0 if ord(chx) > 0x2E80 else 0.56
            if sum(1.0 if ord(c) > 0x2E80 else 0.56 for c in buf) + units > 17.8:
                lines.append(buf); buf = chx
            else:
                buf += chx
        if buf:
            lines.append(buf)
        for li, line in enumerate(lines[:3]):
            doc.text(x, y + 182 + li * 27, line, size=15.8, fill="#D5E3DA", family=SANS_CN)

    # footer quote within panel
    rule(doc, 128, 1572, y + 276, CARD, 0.15, 1.0)
    doc.text(850, y + 309, "先让左手出发，右手再开口。  ·  最后，把声音留给夏天。",
             size=20, fill=GOLD, family=SERIF_CN, weight=900, anchor="middle", spacing=0.5)
    return y + ph + 34


def footer(doc: SvgDoc, y: float):
    rule(doc, 90, 1610, y, INK, 0.35, 1.2)
    doc.text(92, y + 40, "Summer  ·  Joe Hisaishi (1999)  ·  非官方入门教学节选", size=16.5,
             fill=INK, family=SANS_CN, weight=600)
    doc.text(1608, y + 40, "原调 D 大调  ·  4/4  ·  90 BPM  ·  13 小节学习环", size=15.5,
             fill=INK_SOFT, family=SANS_CN, anchor="end")
    doc.text(92, y + 72,
             "旋律、和声骨架与调性据公开谱面资料核对；本页的五线谱、简谱、指法与练习路线为本教学版重新编写，不是原出版社乐谱。",
             size=14.5, fill=INK_SOFT, family=SANS_CN)
    doc.text(92, y + 97,
             "核对来源：Everyone Piano《Summer》D 大调五线谱/简谱对照页；Musicnotes D Major 曲目页；Ultimate Guitar “Summer” chords。 指法为建议。",
             size=13.5, fill=INK_SOFT, family=SANS_CN)
    doc.text(92, y + 122,
             "原曲版权归原作者及相关权利人所有；本页仅供个人学习交流，非出版乐谱。",
             size=13.5, fill=INK_SOFT, family=SANS_CN)
    return y + 148


# ---------------------------------------------------------------------------
def main():
    rn.USED_GLYPHS.clear()
    doc = SvgDoc()
    y = header(doc)
    y = read_cards(doc, y + 4)
    y = score_section(doc, y + 40)
    y = left_hand_section(doc, y + 44)
    y = rhythm_section(doc, y + 18)
    y = plan_section(doc, y + 34)
    y = finishing_section(doc, y + 34)
    y = footer(doc, y + 28)
    doc.height = int(y + 8)

    doc.parts.insert(0, f'<rect x="0" y="0" width="{W}" height="{doc.height}" fill="{PAPER}"/>')
    # faint registration marks in the margins
    for yy in (48, doc.height - 48):
        for xx in (40, W - 40):
            doc.line(xx - 8, yy, xx + 8, yy, INK, 0.8, 0.28, cap="butt")
            doc.line(xx, yy - 8, xx, yy + 8, INK, 0.8, 0.28, cap="butt")

    out_svg = OUT / "summer-score.svg"
    out_svg.write_text(doc.render(), encoding="utf-8")
    print("wrote", out_svg, "height", doc.height)

    env = dict(**__import__("os").environ)
    env["FONTCONFIG_FILE"] = str(ROOT / "fonts.conf")
    subprocess.run(["rsvg-convert", "-w", "2550", str(out_svg), "-o", str(OUT / "summer-score.png")],
                   check=True, env=env)
    print("rendered PNG")


if __name__ == "__main__":
    main()
