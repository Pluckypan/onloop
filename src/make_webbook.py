#!/usr/bin/env python3
"""Build the self-contained ON LOOP multi-song piano practice web app.

The page synthesises its examples in the browser (WebAudio), lights up the
piano keys, lets the learner slow the tempo down, play one hand alone, loop a
range, and tick off the 7-day plan.  No server and no network needed.
"""
from __future__ import annotations

import base64
import json
from pathlib import Path

import notes
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"


def pretty(s: str) -> str:
    return s.replace("#", "♯")


def merged_attacks(events):
    """Attack events only, with tie durations folded into the attack."""
    ev = sorted(events, key=lambda n: (n.start, n.midi))
    # map continuation -> attack by matching offset + pitch
    used = [False] * len(ev)
    out = []
    for i, n in enumerate(ev):
        if n.tie:
            continue
        total = n.dur
        end = n.start + n.dur
        if n.tie_next:
            for j, m in enumerate(ev):
                if (not used[j] and m.tie and m.midi == n.midi and abs(m.start - end) < 1e-6):
                    used[j] = True
                    total += m.dur
                    end += m.dur
                    break
        out.append({
            "name": pretty(n.name), "m": n.midi, "b": round(n.start, 3),
            "d": round(total, 3), "h": n.hand, "f": n.finger or 0,
        })
    return sorted(out, key=lambda x: (x["b"], x["m"]))


TIPS = {
    1: "前奏：左手独奏。每两拍换一次和弦 Bm → G，5–2–1–2 的手型不要急。",
    2: "左手继续：A → D。右手还在休息，先把手腕放松。",
    3: "前奏第三小节：Bm → G 又回来了，和第一小节一样。",
    4: "左手 A → D；最后一拍右手加入 A4 D5 E5 F♯5，这是弱起。",
    5: "主句型 A：E5 八分、D5 十六分，D5 拖住到第 2 拍；空一拍，再弹四颗十六分。",
    6: "主句型 B：E5 D5 E5（拖住）F♯5 F♯5；空拍之后，用 A4 D5 E5 F♯5 接回下一句。",
    7: "这一小节与第 5 小节相同：左手 Bm → G，右手的节奏一模一样。",
    8: "音区抬高：5 指弹 A5，再到 F♯5；最后两个八分音符是 F♯5–G5。",
    9: "高音句子：A5 演奏五次（其中一次是延音），再落回 F♯5；左手和声变成 A → G。",
    10: "同一句的延续：A5 之后 F♯5 D5 拖住，最后 D5 E5 收进来；左手 F♯m → Bm。",
    11: "原版这里有明亮的一下：和声 E → G。右手是叠着的和弦（最高音 G♯，♯4）；最后不是 6–3–1，而是 B–F♯–E–D 的三连音（6–3–2–1）。",
    12: "回到低处：E5 长音，两次 B4，再到 C♯5；句尾四颗十六分是下一次循环的入口。",
    13: "原谱终止和弦：左手 D2–F♯2–A2–D3，右手 D4–F♯4 一起落下，按住四拍。",
}

TIPS_C = {
    1: "前奏：左手独奏。每两拍换一次和弦 Am → F，5–2–1–2 的手型不要急。",
    2: "左手继续：G → C。右手还在休息，先把手腕放松。",
    3: "前奏第三小节：Am → F 又回来了，和第一小节一样。",
    4: "左手 G → C；最后一拍右手加入 G4 C5 D5 E5，这是弱起。",
    5: "主句型 A：D5 八分、C5 十六分，C5 拖住到第 2 拍；空一拍，再弹四颗十六分。",
    6: "主句型 B：D5 C5 D5（拖住）E5 E5；空拍之后，用 G4 C5 D5 E5 接回下一句。",
    7: "这一小节与第 5 小节相同：左手 Am → F，右手的节奏一模一样。",
    8: "音区抬高：5 指弹 G5，再到 E5；最后两个八分音符是 E5–F5。",
    9: "高音句子：G5 演奏五次（其中一次是延音），再落回 E5；左手和声变成 G → F。",
    10: "同一句的延续：G5 之后 E5 C5 拖住，最后 C5 D5 收进来；左手 Em → Am。",
    11: "原版第 11 小节的 C 移调版：和声 D → F；最高音 F♯（♯4），最后不是 6–3–1，而是 A–E–D–C 的三连音（6–3–2–1）。",
    12: "回到低处：D5 长音，两次 A4，再到 B4；句尾四颗十六分是下一次循环的入口。",
    13: "原谱终止和弦（移低 2 个半音）：左手 C2–E2–G2–C3，右手 C4–E4 一起落下，按住四拍。",
}

# The complete EOP score is 54 bars.  Bars 1-12 keep the detailed tips above;
# the following section-level tips use no key-specific note names.
for _i in range(13, 55):
    if _i <= 19:
        _t = "主题 A 反复：最高音仍是主旋律，下面叠上同步和弦；先听清旋律，别被和弦弄散拍子。"
    elif _i <= 23:
        _t = "过渡：右手出现装饰性的短音，左手是整齐的八分音型；先把拍子数清楚。"
    elif _i <= 31:
        _t = "B 段：右手连续十六分音符，每拍四颗；左手同时加厚。先拆成四颗一组。"
    elif _i <= 39:
        _t = "C 段：左手音区明显降低，右手旋律又回到高音；跨度先分开练。"
    elif _i <= 46:
        _t = "主题 A 再现：右手和弦比第一遍更厚，高音旋律仍要突出。"
    elif _i <= 53:
        _t = "尾段：右手跑动变多，左手是大跨度伴奏；先慢速拆拍。"
    else:
        _t = "最后的 D 大调和弦：双手同时落下，按住四拍，让声音散掉。"
    if 24 <= _i <= 35:
        _t += " 本段原谱写 1=G，C 移调版是 1=F。"
    TIPS[_i] = _t
    TIPS_C[_i] = _t

# The 3-2-1 cluster is a rolled chord (arpeggio sign), not three equal beats.
_roll22 = "第 22 小节右手：3–2–1 是波浪线琶音（滚奏，三颗在同一拍上快速接着弹）→ 接着 5 和 3 同时落 → 2 → 1；这一组做两遍。左手：1 5 1 5｜6 3 6 3。"
TIPS[22] = TIPS_C[22] = _roll22


CHORD_MAP_C = {
    "Bm": "Am", "G": "F", "A": "G", "D": "C", "F♯m": "Em", "E": "D",
}

SECTION_DISPLAY = {"Intro": "前奏", "Theme A": "主题 A", "Coda": "尾声"}


def build_payload():
    bars = []
    for b in notes.BARS:
        notes_out = []
        for n in merged_attacks(b.rh) + merged_attacks(b.lh):
            notes_out.append(n)
        notes_out.sort(key=lambda x: (x["b"], x["h"], x["m"]))
        # chord display
        chords = []
        prev = None
        for beat, ch in b.chords:
            label = pretty(ch.replace("#m", "♯m").replace("#", "♯"))
            if label == prev:
                continue
            prev = label
            chords.append(label)
        bars.append({
            "n": b.n, "section": SECTION_DISPLAY.get(b.label, b.label),
            "label": b.label, "chords": chords,
            "tip": TIPS.get(b.n, b.annotation),
            "notes": notes_out,
        })
    return {"bpm": 60, "bars": bars, "tipsC": [TIPS_C[i] for i in range(1, 55)],
            "chordMapC": CHORD_MAP_C}


PLAN = [
    ("摸右手", "只弹右手：第 4–8 小节。", "先边弹边唱数字，再到 50 BPM。"),
    ("左手散步", "只弹左手：第 1–4 小节。", "5–2–1–2 的手型，闭眼连两遍。"),
    ("合前奏", "双手第 1–4 小节。先数四拍；", "左手先走，右手最后一拍进。"),
    ("补接缝", "只接第 4 小节后半 → 第 5 小节。", "连续 4 次不碰壁，再放回整段。"),
    ("推主题", "第 5–8 与 9–12 小节分段。", "每段：右手 → 左手 → 合。"),
    ("连整段", "第 1–12 小节连续两遍。", "错了从上一小节重启，不从头。"),
    ("收束与录音", "加尾声，50 → 70 → 90 BPM。", "录一遍，听右手有没有更响。"),
]

PLAN_TARGET = ["50 BPM", "自由速度", "50 BPM", "不追速度", "60 BPM", "60 → 76", "→ 90"]


def plan_html():
    tabs = []
    panels = []
    for i, (title, l1, l2) in enumerate(PLAN):
        sel = "true" if i == 0 else "false"
        ti = 0 if i == 0 else -1
        tabs.append('<button class="day-tab" type="button" role="tab" id="dayTab%d" aria-controls="dayPanel%d" aria-selected="%s" tabindex="%d" data-day="%d"><span class="dt-no">%02d</span><span class="dt-title">%s</span></button>' % (i, i, sel, ti, i, i+1, title))
        panels.append('''<article class="day-panel" id="dayPanel%d" role="tabpanel" aria-labelledby="dayTab%d" data-day="%d"%s>
        <div class="dp-head"><span class="dp-kicker">DAY %02d</span><h3>%s</h3><span class="dp-target">%s</span></div>
        <div class="todo-list">
          <label class="todo-item"><input class="todo-check" type="checkbox" data-day="%d" data-task="0"><span class="todo-text">%s</span></label>
          <label class="todo-item"><input class="todo-check" type="checkbox" data-day="%d" data-task="1"><span class="todo-text">%s</span></label>
        </div>
      </article>''' % (i, i, i, (' hidden' if i else ''), i+1, title, PLAN_TARGET[i], i, l1, i, l2))
    return ('<div class="plan-tabs" role="tablist" aria-label="选择第几天">\n'
            + '\n'.join(tabs) + '\n</div>\n<div class="plan-panels">\n'
            + '\n'.join(panels) + '\n</div>')


HTML = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ON LOOP · 单曲循环</title>
<meta name="description" content="ON LOOP · 单曲循环——把一小节，循环到好听的交互式钢琴慢练工具。">
<meta property="og:title" content="ON LOOP · 单曲循环">
<meta property="og:description" content="把一小节，循环到好听。交互式钢琴慢练、明亮键、MIDI 直弹与录制回放。">
<meta property="og:type" content="website">
<meta property="og:url" content="https://echo.engineer/onloop/">
<style>
:root{
  --paper:#F7F1E2; --paper2:#EFE6D2; --ink:#15352C; --soft:#5C7168;
  --red:#D7583B; --red-soft:#EFA58E; --teal:#0E716B; --gold:#F2C14E; --card:#FFFDF6;
  --line:rgba(21,53,44,.16); --line2:rgba(21,53,44,.08);
  --serif:"Baskerville","Iowan Old Style","Songti SC","STSong",serif;
  --cn-serif:"Songti SC","Source Han Serif SC","STSong",serif;
  --sans:"Hiragino Sans GB","PingFang SC","Noto Sans SC",system-ui,sans-serif;
  --shadow:0 22px 55px rgba(21,53,44,.10);
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--sans);line-height:1.72;-webkit-font-smoothing:antialiased}
::selection{background:var(--gold);color:var(--ink)}
a{color:inherit}
button{font:inherit;color:inherit}
button:focus-visible,input:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid var(--red);outline-offset:3px}
.wrap{width:min(1160px,calc(100% - 44px));margin:0 auto}
.topbar{position:sticky;top:0;z-index:80;background:rgba(247,241,226,.88);backdrop-filter:blur(16px);border-bottom:1px solid var(--line)}
.topbar .wrap{height:62px;display:flex;align-items:center;justify-content:space-between;gap:20px}
.brand{font-family:var(--sans);font-style:normal;font-weight:800;font-size:21px;white-space:nowrap;text-decoration:none;letter-spacing:1.5px}
.brand small{font-family:var(--sans);font-size:12px;font-weight:600;letter-spacing:1.5px;color:var(--red);font-style:normal;margin-left:10px;vertical-align:middle}
.nav{display:flex;gap:24px;font-size:14px;font-weight:600;white-space:nowrap}
.nav a{text-decoration:none;color:var(--soft)}
.nav a:hover{color:var(--red)}
@media(max-width:680px){.nav{display:none}.brand small{display:none}}

.hero{padding:58px 0 24px}
.hero-grid{display:grid;grid-template-columns:minmax(0,1.17fr) minmax(310px,.83fr);gap:52px;align-items:center}
.eyebrow{color:var(--red);font-size:13px;letter-spacing:2.7px;font-weight:600;margin:0 0 18px}
h1,h2,h3,p{margin-top:0}
h1{font-family:var(--cn-serif);font-weight:900;font-size:clamp(42px,6vw,82px);line-height:1.14;letter-spacing:-.035em;margin:0 0 23px}
h1 em{font-family:var(--serif);font-style:italic;font-weight:600;font-size:1.08em;letter-spacing:-.03em}
.lede{font-size:19px;line-height:1.85;color:var(--soft);max-width:620px;margin-bottom:28px}
.hero-actions{display:flex;gap:16px;flex-wrap:wrap;align-items:center}
.btn{border:0;cursor:pointer;text-decoration:none;display:inline-flex;align-items:center;gap:9px;background:var(--ink);color:var(--card);padding:13px 23px;border-radius:99px;font-weight:600;font-size:16px;transition:transform .15s ease,background .15s ease}
.btn:hover{transform:translateY(-2px);background:#204c3e}
.btn.alt{background:transparent;color:var(--ink);border:1px solid var(--line);font-weight:600}
.btn.alt:hover{background:var(--card)}
.btn.red{background:var(--red)}
.btn.small{padding:8px 16px;font-size:14px}
.hero-visual{position:relative}
.sun-card{background:var(--gold);border-radius:50%;aspect-ratio:1;max-width:390px;margin-left:auto;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;position:relative;border:1px solid rgba(21,53,44,.08);box-shadow:0 0 0 14px rgba(242,193,78,.15),0 0 0 30px rgba(242,193,78,.07)}
.sun-card .big{font-family:var(--serif);font-size:98px;font-weight:700;line-height:1;letter-spacing:-.03em}
.sun-card .small{font-size:13px;letter-spacing:1.7px;font-weight:600;margin-top:6px}
.sun-card .caption{font-family:var(--cn-serif);font-weight:700;font-size:20px;margin-top:16px}
.sun-card .tempo{font-size:12px;letter-spacing:1.8px;margin-bottom:4px}
.sun-card:after{content:"";position:absolute;inset:12px;border:1px solid rgba(21,53,44,.22);border-radius:50%;pointer-events:none}
@media(max-width:920px){.hero-grid{grid-template-columns:1fr}.hero-visual{display:none}.hero{padding-top:36px}}

.rule{height:1px;background:var(--line);margin:48px 0 0}
section{scroll-margin-top:80px}
.sec-top{padding:56px 0 18px}
.kicker{font-size:12.5px;letter-spacing:2.5px;font-weight:600;color:var(--red);margin:0 0 10px}
.sec-title{font-family:var(--cn-serif);font-weight:900;font-size:clamp(30px,4.1vw,48px);line-height:1.28;margin:0 0 12px;letter-spacing:-.02em}
.sec-sub{color:var(--soft);font-size:17px;max-width:810px;margin:0}

/* ---------- practice deck ---------- */
.deck{background:var(--card);border:1px solid rgba(21,53,44,.12);border-radius:32px;padding:31px 33px 27px;box-shadow:var(--shadow)}
.deck-head{display:flex;gap:20px;justify-content:space-between;align-items:flex-start;margin-bottom:20px}
.deck-head h2{font-family:var(--cn-serif);font-size:33px;font-weight:900;margin:0 0 6px;line-height:1.2}
.deck-head p{margin:0;color:var(--soft);font-size:15px;max-width:600px}
.now{display:flex;align-items:baseline;gap:12px;justify-content:flex-end;min-width:260px}
.now .now-no{font-family:var(--serif);font-size:71px;line-height:1;font-weight:700;letter-spacing:-3px;color:var(--red)}
.now .now-meta{display:flex;flex-direction:column;line-height:1.35}
.now .now-label{font-weight:600;font-size:16px}
.now .now-chords{font-size:14px;color:var(--soft)}
.keyrow{display:flex;flex-wrap:wrap;align-items:center;gap:10px 13px;margin:0 0 15px;padding:12px 15px;border-radius:16px;background:#F0E8D6}
.keyrow .key-title{font-size:14px;font-weight:700;white-space:nowrap}
.keyrow .segmented{background:#E3D8C1}
.keyrow .key-note{font-size:13px;color:var(--soft);margin-left:auto;line-height:1.5}
.keyrow .key-note b{color:var(--red);font-family:var(--serif);font-size:17px}
@media(max-width:680px){.keyrow .key-note{margin-left:0;flex-basis:100%}}
.transport{display:flex;flex-wrap:wrap;align-items:center;gap:12px 16px;padding:14px 0 18px;border-top:1px solid var(--line);border-bottom:1px solid var(--line)}
.transport-main{display:flex;align-items:center;gap:16px;flex-wrap:wrap}
#playBtn{min-width:122px;justify-content:center}
.segmented{display:flex;background:#F1E8D7;border-radius:99px;padding:4px;gap:2px}
.segmented button{border:0;background:transparent;cursor:pointer;border-radius:99px;padding:6px 15px;font-size:14px;font-weight:600;color:var(--soft)}
.segmented button[aria-pressed="true"]{background:var(--ink);color:var(--card)}
.segmented button:hover:not([aria-pressed="true"]){color:var(--ink)}
.tempo-box{display:flex;align-items:center;gap:10px;font-size:14px;font-weight:600}
.tempo-box input[type=range]{width:128px;accent-color:var(--red)}
.tempo-box output{font-family:var(--serif);font-size:25px;font-weight:700;min-width:38px;text-align:right;line-height:1}
.switch{display:inline-flex;align-items:center;gap:6px;font-size:13.5px;color:var(--soft);white-space:nowrap;cursor:pointer}
.switch input{accent-color:var(--red);width:16px;height:16px}
@media(max-width:820px){.deck{padding:23px 20px}.deck-head{flex-direction:column}.now{justify-content:flex-start;min-width:0}.now .now-no{font-size:56px}.transport-main{gap:10px 14px}.tempo-box input[type=range]{width:110px}}

.midi-strip{display:flex;flex-wrap:wrap;align-items:center;gap:10px 12px;margin:14px 0 0;padding:13px 16px;border:1px dashed #CBBD9D;border-radius:18px;background:#FAF5E8}
.midi-title{display:flex;align-items:center;gap:8px;font-size:14px;font-weight:700;white-space:nowrap}
.midi-dot{width:10px;height:10px;border-radius:50%;background:#C5BAA3;transition:background .2s,box-shadow .2s;flex:0 0 10px}
.midi-dot.on{background:#44A476;box-shadow:0 0 0 4px rgba(68,164,118,.15)}
.midi-dot.live{background:var(--red);box-shadow:0 0 0 6px rgba(215,88,59,.16)}
.midi-status{flex:1 1 290px;min-width:220px;font-size:13px;color:var(--soft);line-height:1.6}
.midi-status b{color:var(--ink)}
.midi-strip select{max-width:196px;border:1px solid var(--line);border-radius:99px;padding:6px 10px;font-size:13.5px;background:var(--card);color:var(--ink)}
.midi-strip select:disabled{opacity:.45}
#midiConnect{white-space:nowrap}
.midi-live{font-family:var(--serif);font-weight:700;font-size:18px;color:var(--red);min-width:96px;text-align:right}
.midi-live.idle{color:var(--soft);font-family:var(--sans);font-weight:600;font-size:12px}
.midi-pedal{font-size:12px;border:1px solid var(--line);border-radius:99px;padding:2px 9px;color:var(--soft);white-space:nowrap;opacity:.42}
.midi-pedal.on{background:var(--gold);border-color:var(--gold);color:var(--ink);font-weight:600;opacity:1}
@media(max-width:700px){.midi-status{flex-basis:100%}.midi-live{display:none}.midi-strip{gap:8px}}

.presets{display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding:16px 0 7px}
.presets .hint{font-size:12.5px;color:var(--soft);margin-right:4px}
.range-btn{border:1px solid var(--line);background:transparent;border-radius:99px;padding:5px 13px;cursor:pointer;font-size:13.5px;font-weight:600;color:var(--soft)}
.range-btn:hover,.range-btn.active{border-color:var(--ink);background:var(--ink);color:var(--card)}
.bar-rail{display:flex;gap:5px;margin:8px 0 5px}
.bar-btn{position:relative;flex:1 1 0;min-width:0;border:1px solid var(--line);background:#F7F0DF;border-radius:10px;padding:6px 2px 5px;cursor:pointer;font-family:var(--serif);font-size:16px;font-weight:700;line-height:1.15}
.bar-btn:hover{border-color:var(--ink)}
.bar-btn.current{background:var(--gold);border-color:var(--gold)}
.bar-btn .sect{display:block;height:3px;width:16px;border-radius:2px;margin:4px auto 0;background:var(--red);opacity:.55}
.bar-btn[data-sec="Theme A"] .sect{background:var(--red)}
.bar-btn[data-sec="Intro"] .sect{background:var(--teal)}
.bar-btn[data-sec="Coda"] .sect{background:var(--ink)}
.bar-btn[data-sec="前奏"] .sect{background:var(--teal)}
.bar-btn[data-sec="副歌"] .sect{background:var(--gold)}
.bar-btn[data-sec="尾声"] .sect{background:var(--ink)}
.bar-btn.current .sect{opacity:1}
.bar-help{font-size:12.5px;color:var(--soft);margin:0 0 13px}
.now-line{display:flex;flex-wrap:wrap;align-items:baseline;gap:6px 15px;padding:2px 0 10px}
.now-line .beat{display:flex;gap:5px;align-items:center}
.beat i{display:block;width:10px;height:10px;border-radius:50%;background:#DCD2BD;transition:background .08s}
.beat i.on{background:var(--red)}
.now-line .label{font-weight:600;font-size:14.5px}
.now-line .sound{font-family:var(--serif);font-size:21px;font-weight:700;letter-spacing:.3px}
.now-line .sound.lh{color:var(--teal)} .now-line .sound.rh{color:var(--red)}
.now-tip{min-height:34px;background:#F1EBDD;border-radius:12px;padding:9px 14px;color:var(--soft);font-size:13.5px;margin:0 0 18px}
@media(max-width:620px){.bar-rail{gap:4px;overflow-x:auto;padding-bottom:4px;-webkit-overflow-scrolling:touch}.bar-btn{flex:0 0 34px;min-width:34px;font-size:13px;padding:5px 1px;border-radius:7px}.bar-btn .sect{margin-top:2px}}

.now-score{background:#F2EBD9;border:1px solid #E0D4BA;border-radius:22px;padding:15px 18px 12px;margin:0 0 8px;scroll-margin-top:76px}
.now-score-head{display:flex;justify-content:flex-start;align-items:center;gap:3px 12px;flex-wrap:wrap;margin:0 2px 6px;padding:0 4px}
.now-score-kicker{display:inline;font-size:11.5px;letter-spacing:1.5px;color:var(--red);font-weight:600;margin:0;white-space:nowrap}
#nowScoreTitle{display:inline;font-family:var(--cn-serif);font-weight:900;font-size:20px;line-height:1.35;white-space:nowrap}
.now-score-key{font-family:var(--serif);font-size:25px;font-weight:700;background:var(--gold);color:var(--ink);border-radius:99px;padding:3px 15px;line-height:1.4;white-space:nowrap}
.now-score-stage{display:flex;justify-content:center}
.now-score-canvas{position:relative;width:min(100%,620px);border-radius:16px;overflow:hidden;background:var(--card);border:1px solid #E8DDC5}
.now-score-canvas img{display:block;width:100%;height:auto;user-select:none}
.now-score-playhead{position:absolute;top:0;bottom:0;left:46%;width:2px;background:var(--red);opacity:0;pointer-events:none;transition:left .055s linear,opacity .12s;box-shadow:0 0 0 1px rgba(215,88,59,.10),0 0 18px 4px rgba(215,88,59,.15)}
.now-score-playhead:before{content:"";position:absolute;left:50%;top:4px;width:9px;height:9px;border-radius:50%;background:var(--red);transform:translateX(-50%)}
.now-score-playhead.on{opacity:0.86}
@media(max-width:620px){.now-score{padding:12px 10px 9px;border-radius:18px}.now-score-head{padding:0 4px}.now-score-key{font-size:21px;padding:2px 12px}#nowScoreTitle{font-size:21px}}

.keyboard-scroll{overflow-x:auto;padding:33px 0 22px;scrollbar-width:thin}
.keyboard{position:relative;height:190px;min-width:860px;display:flex;user-select:none;border-radius:0 0 12px 12px}
.key{position:absolute;bottom:0;border:1px solid #B8B09E;cursor:pointer;transition:background .06s,transform .06s;overflow:hidden}
.key.white{position:relative;flex:1 1 0;height:100%;background:linear-gradient(#fffdf7,#F2E9D8);border-radius:0 0 11px 11px;z-index:1;border-top-color:#DDD3BD}
.key.black{height:62%;background:linear-gradient(#21493D,#0C2B23);border-color:#0C2B23;z-index:3;border-radius:0 0 7px 7px;box-shadow:2px 3px 0 rgba(21,53,44,.14)}
.key .name{position:absolute;left:50%;bottom:11px;transform:translateX(-50%);font-family:var(--serif);font-size:12px;color:#8A8A79;pointer-events:none;letter-spacing:.2px}
.key.black .name{color:rgba(247,241,226,.55);bottom:7px;font-size:10px;display:none}
.key .finger{position:absolute;left:50%;top:6px;transform:translateX(-50%);width:22px;height:22px;border-radius:50%;background:var(--gold);color:var(--ink);font-family:var(--serif);font-weight:700;font-size:14px;display:none;align-items:center;justify-content:center;pointer-events:none;z-index:5}
.key.black .finger{top:5px}
.key.active-r .finger,.key.active-l .finger{display:flex}
.key.white.active-r{background:linear-gradient(#E58D70,var(--red));border-color:var(--red)}
.key.white.active-l{background:linear-gradient(#51A9A2,var(--teal));border-color:var(--teal)}
.key.black.active-r{background:linear-gradient(#E07A5F,#A63C25);border-color:#A63C25}
.key.black.active-l{background:linear-gradient(#3C948C,#06534D);border-color:#06534D}
.key.white.active-r .name,.key.white.active-l .name{color:rgba(255,253,246,.9)}
.key.pressed{transform:translateY(2px)}
/* live input from an external MIDI keyboard: gold */
.key.white.live{background:linear-gradient(#FFE08A,var(--gold));border-color:#C9A234}
.key.black.live{background:linear-gradient(#D6A32D,#8D6B11);border-color:#8D6B11}
.key.white.live .name{color:var(--ink)}
.legend{display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap;color:var(--soft);font-size:13px;border-top:1px solid var(--line);padding-top:13px}
.legend .dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px;vertical-align:middle}
.tipbox{display:flex;gap:10px;align-items:flex-start;margin-top:18px;padding-top:16px;border-top:1px solid var(--line);font-size:13.5px;color:var(--soft)}
.tipbox b{color:var(--red);white-space:nowrap}
.vol{display:flex;align-items:center;gap:5px;font-size:12.5px;color:var(--soft)}
.vol input{width:90px;accent-color:var(--ink)}

/* ---------- how it's built ---------- */
.band{background:#E9EFE4;border-radius:28px;padding:29px 31px;display:grid;grid-template-columns:repeat(3,1fr);gap:25px;margin-top:22px}
.band h3{font-family:var(--cn-serif);font-weight:900;font-size:24px;margin:0 0 7px;line-height:1.3}
.band p{margin:0;color:var(--soft);font-size:14.5px}
.band .num{display:block;font-family:var(--serif);font-style:italic;font-size:38px;line-height:1;color:var(--red);margin-bottom:8px}
@media(max-width:760px){.band{grid-template-columns:1fr;gap:20px}}

/* ---------- plan ---------- */
.plan-wrap{display:grid;grid-template-columns:1fr 250px;gap:24px;align-items:start;margin-top:26px}
.plan-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.day-card{position:relative;display:flex;gap:13px;background:var(--card);border:1px solid var(--line);border-radius:17px;padding:15px 16px 14px;cursor:pointer;transition:border-color .15s,background .15s}
.day-card:hover{border-color:var(--ink)}
.day-card:has(input:checked){background:#ECF3E9;border-color:#AFC5B5}
.day-check{position:absolute;opacity:0;width:1px;height:1px}
.day-no{flex:0 0 33px;width:33px;height:33px;border-radius:50%;background:var(--gold);display:flex;align-items:center;justify-content:center;font-family:var(--serif);font-weight:700;font-size:18px;margin-top:2px}
.day-main{flex:1;min-width:0}
.day-head{display:flex;justify-content:space-between;gap:8px;align-items:baseline}
.day-head strong{font-size:18px}
.day-head em{font-style:normal;font-size:11.5px;color:var(--soft);white-space:nowrap}
.day-body{display:block;font-size:13px;line-height:1.7;color:var(--soft);margin-top:4px}
.day-mark{position:absolute;right:15px;bottom:14px;width:18px;height:18px;border:1.5px solid #C8BEAA;border-radius:50%;background:transparent}
.day-card:has(input:checked) .day-mark{background:var(--ink);border-color:var(--ink)}
.day-card:has(input:checked) .day-mark:after{content:"✓";position:absolute;inset:0;color:var(--gold);font-size:12px;line-height:18px;text-align:center;font-weight:700}
.day-card:has(input:checked) .day-body{color:#5C7567}
.plan-side{position:sticky;top:86px;background:var(--ink);color:var(--card);border-radius:22px;padding:23px 22px 21px}
.plan-side h3{font-family:var(--cn-serif);font-weight:900;font-size:23px;color:var(--gold);line-height:1.35;margin-bottom:12px}
.progressline{height:9px;border-radius:99px;background:rgba(255,253,246,.17);margin:14px 0 9px;overflow:hidden}
.progressline i{display:block;width:0;height:100%;border-radius:inherit;background:var(--gold);transition:width .25s ease}
.plan-count{font-family:var(--serif);font-size:27px;font-weight:700;line-height:1.1}
.plan-count small{font-family:var(--sans);font-size:12px;font-weight:400;opacity:.62;margin-left:3px}
.plan-side p{font-size:13px;color:#C7D8CE;line-height:1.75;margin:8px 0 16px}
.plan-side .tiny{font-size:11.5px;color:#A7BEB3;margin:11px 0 0}
.resetbtn{border:1px solid rgba(255,253,246,.31);background:transparent;color:var(--card);border-radius:99px;padding:5px 13px;font-size:12px;cursor:pointer}
.resetbtn:hover{background:rgba(255,253,246,.1)}
@media(max-width:900px){.plan-wrap{grid-template-columns:1fr}.plan-side{position:static}}
@media(max-width:620px){.plan-grid{grid-template-columns:1fr}}

/* ---------- poster ---------- */
.poster-block{margin-top:58px}
.poster-controls{display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap;margin-bottom:14px}
.poster-controls p{font-size:13px;color:var(--soft);margin:0}
.poster-tag{display:inline-block;background:var(--gold);color:var(--ink);font-weight:700;border-radius:99px;padding:3px 12px;font-size:12.5px;margin-right:9px}
.contains-poster{background:var(--card);border:1px solid var(--line);border-radius:26px;padding:13px;box-shadow:var(--shadow)}
.poster{width:100%;height:auto;display:block;border-radius:17px}
details.posterfold{margin-top:28px}
details.posterfold summary{cursor:pointer;list-style:none;display:inline-flex;align-items:center;gap:8px;color:var(--ink);font-weight:600;font-size:16px;background:var(--card);border:1px solid var(--line);border-radius:99px;padding:10px 19px}
details.posterfold summary::-webkit-details-marker{display:none}
details.posterfold summary:after{content:"↓";color:var(--red);margin-left:6px}
details.posterfold[open] summary:after{content:"↑"}
.posterfull{margin-top:18px}

/* ---------- footer ---------- */
footer{margin-top:62px;border-top:1px solid var(--line);padding:24px 0 48px;color:var(--soft);font-size:12.5px}
footer .footgrid{display:flex;justify-content:space-between;gap:22px;flex-wrap:wrap}
footer a{text-decoration:none;border-bottom:1px solid rgba(92,113,104,.45)}
footer a:hover{color:var(--red);border-color:var(--red)}
footer b{color:var(--ink)}
.footnote{margin-top:8px;max-width:820px}

.toast{position:fixed;left:50%;bottom:28px;transform:translate(-50%,20px);background:var(--ink);color:var(--card);border-radius:99px;padding:10px 18px;font-size:14px;opacity:0;pointer-events:none;transition:.2s ease;z-index:100;box-shadow:0 12px 30px rgba(0,0,0,.15);max-width:90vw;text-align:center}
.toast.show{opacity:1;transform:translate(-50%,0)}
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap}

/* ================= compact cockpit pass ================= */
header.topbar .wrap{height:54px}
.topbar .brand{font-size:21px}
.hero{padding:26px 0 8px}
.hero-grid{gap:30px}
.eyebrow{font-size:11.5px;margin-bottom:10px;letter-spacing:2px}
h1{font-size:clamp(32px,4.0vw,56px);line-height:1.12;letter-spacing:-.03em;margin-bottom:14px}
.lede{font-size:15px;line-height:1.68;margin-bottom:17px;max-width:580px}
.hero-actions{gap:10px}
.btn{padding:11px 20px;font-size:15px}
.btn.small{padding:6px 13px;font-size:13px}
.sun-card{max-width:210px}
.sun-card .big{font-size:62px}
.sun-card .small{font-size:10px;margin-top:4px}
.sun-card .caption{font-size:12px;margin-top:8px;max-width:170px;line-height:1.4}
.sun-card .tempo{font-size:9px;margin-bottom:4px}
.sun-card:after{inset:7px}
.rule{margin-top:26px}
.sec-top{padding:30px 0 12px}
.kicker{font-size:11.5px;letter-spacing:2px;margin-bottom:6px}
.sec-title{font-size:clamp(27px,3.4vw,38px);margin-bottom:8px}
.sec-sub{font-size:15px;line-height:1.6}
#studio{padding-top:0;scroll-margin-top:60px}
#studio > .sec-top{display:none}
.deck{padding:12px 20px 10px;border-radius:26px;box-shadow:0 14px 36px rgba(21,53,44,.08)}
.deck-head{margin-bottom:6px;align-items:center}
.deck-head h2{font-size:22px;margin-bottom:0}
.deck-head p{font-size:12.5px;line-height:1.45;max-width:650px}
.now{gap:8px;min-width:200px}
.now .now-no{font-size:46px;letter-spacing:-2px}
.now .now-label{font-size:14px}
.now .now-chords{font-size:12px}
.console-grid{display:grid;grid-template-columns:minmax(0,1fr) 302px;grid-template-areas:"midi midi" "main side";gap:7px 16px;align-items:start}
.practice-main{grid-area:main;min-width:0}
.practice-side{grid-area:side;min-width:0}
.midi-strip{grid-area:midi;margin:0;padding:4px 11px;gap:4px 8px;border-radius:13px;font-size:12px}
.midi-title{font-size:12.5px;gap:6px}
.midi-status{flex:1 1 200px;font-size:12px;line-height:1.45;min-width:160px}
.midi-strip select{max-width:153px;padding:4px 8px;font-size:12px}
#midiConnect{padding:4px 11px;font-size:12.5px}
.midi-live{font-size:15px;min-width:74px}
.midi-pedal{font-size:10.5px;padding:1px 7px}
.midi-strip .switch{font-size:12px}
.practice-side .keyrow{margin:0 0 6px;padding:6px 9px 7px;gap:5px 7px;border-radius:13px;align-items:center}
.practice-side .keyrow .key-title{font-size:12px;width:100%}
.practice-side .keyrow .segmented{flex:1 1 100%;width:100%;gap:1px;padding:3px}
.practice-side .keyrow .segmented button{flex:1;font-size:12.5px;padding:4px 6px;white-space:nowrap}
.practice-side .keyrow .key-note{font-size:11.25px;margin-left:0;flex-basis:100%;line-height:1.4}
.practice-side .keyrow .key-note b{font-size:14.5px}
.practice-side .transport{display:flex;flex-wrap:wrap;gap:6px 9px;padding:8px 9px 9px;margin:0 0 6px;border:1px solid var(--line);border-radius:14px;background:#FBF7EC}
.practice-side .transport-main{width:100%;gap:8px}
#playBtn{min-width:104px;padding:8px 15px;font-size:15px}
.segmented{padding:3px}
.segmented button{padding:4px 10px;font-size:12.5px}
.practice-side .tempo-box{font-size:12.5px;gap:5px;width:100%}
.practice-side .tempo-box input{flex:1;width:auto;min-width:60px}
.practice-side .tempo-box output{font-size:21px;min-width:28px}
.practice-side .switch{font-size:11.5px;gap:4px}
.practice-side .switch.vol input{width:70px}
.practice-side .presets{padding:0 0 2px;gap:5px}
.practice-side .presets .hint{font-size:11px;width:100%;margin-right:0}
.range-btn{font-size:11.5px;padding:3px 8px}
.practice-side .bar-rail{display:grid;grid-template-columns:repeat(7,1fr);gap:4px;margin:2px 0 0;overflow:visible;padding-bottom:0}
.practice-side .bar-btn{flex:none;width:auto;min-width:0;font-size:14px;padding:3px 1px 2px;border-radius:7px}
.practice-side .bar-btn .sect{width:12px;margin-top:2px}
.practice-side .bar-help{font-size:11px;line-height:1.45;margin:4px 0 5px}
.tipbox{display:block;margin:0;padding:7px 10px;border:1px solid var(--line);border-radius:12px;font-size:12px;line-height:1.6;color:var(--soft);background:#FBF8F0}
.tipbox summary{cursor:pointer;list-style:none;font-size:12px;font-weight:700;color:var(--red);display:flex;justify-content:space-between;align-items:center}
.tipbox summary::-webkit-details-marker{display:none}
.tipbox summary:after{content:"＋";margin-left:8px}
.tipbox[open] summary{margin-bottom:5px}
.tipbox[open] summary:after{content:"－"}
.tipbox span{display:block}
.tipbox b{color:var(--red)}
.practice-main .now-line{padding:0 0 2px;gap:3px 9px}
.practice-main .now-line .label{font-size:12.5px}
.practice-main .now-line .sound{font-size:18px}
.now-tip{font-size:12px;line-height:1.5;padding:5px 10px;margin:0 0 6px;min-height:0;border-radius:10px}
.now-score{padding:8px 11px 5px;margin:0 0 2px;border-radius:16px}
.now-score-head{margin:0 2px 4px;align-items:center}
.now-score-kicker{font-size:10px;letter-spacing:1px;margin:0}
#nowScoreTitle{font-size:18.5px}
.now-score-key{font-size:18px;padding:1px 11px}
.now-score-canvas{width:min(100%,620px);border-radius:12px}
.keyboard-scroll{padding:5px 0 5px}
.keyboard{height:145px;min-width:0;width:100%}
@media(max-width:620px){#studio .keyboard{min-width:860px}}
.key .finger{width:20px;height:20px;font-size:12px;top:4px}
.key .name{font-size:10.5px;bottom:8px}
.legend{font-size:11.5px;padding-top:4px;gap:4px 12px}
.band{padding:20px 24px;gap:20px;margin-top:12px}
.plan-wrap{margin-top:14px}
.poster-block{margin-top:36px}
footer{margin-top:40px;padding-top:18px}
@media(max-width:1120px){.console-grid{grid-template-columns:minmax(0,1fr) 280px}.practice-side .keyrow .segmented button{font-size:11.5px}}
@media(max-width:900px){.console-grid{grid-template-columns:minmax(0,1fr);grid-template-areas:"midi" "side" "main"}}
@media(max-width:620px){.hero{padding-top:22px}.deck{padding:12px 10px}.practice-side .bar-rail{grid-template-columns:repeat(7,1fr)}}

/* ================= tidy top + tabbed to-do plan ================= */
.hero{padding:26px 0 8px}
.hero-grid{grid-template-columns:minmax(0,1fr) 218px;gap:38px}
.eyebrow{font-size:11.5px;letter-spacing:2.2px;margin-bottom:8px}
.hero h1{font-size:clamp(32px,3.9vw,52px);line-height:1.16;letter-spacing:-.025em;margin-bottom:10px}
@media(min-width:921px){.hero h1{white-space:nowrap}}
.lede{font-size:14.5px;line-height:1.6;margin-bottom:14px;max-width:580px}
.hero-actions{gap:10px}
.sun-card{width:208px;height:208px;max-width:100%;padding:27px 25px;overflow:hidden;box-shadow:0 0 0 9px rgba(242,193,78,.15),0 0 0 19px rgba(242,193,78,.07)}
.sun-card .tempo{font-size:11px;letter-spacing:.6px;white-space:nowrap;margin-bottom:2px}
.sun-card .big{font-size:60px;line-height:.96}
.sun-card .small{font-size:10px;letter-spacing:1.1px;margin-top:3px}
.sun-card .caption{font-size:11.5px;margin-top:6px;line-height:1.35;max-width:100%}
.sun-card:after{inset:8px}
.rule{margin-top:22px}
@media(max-width:920px){.hero-grid{grid-template-columns:1fr}.hero-visual{display:none}.hero h1{white-space:normal}.sun-card{width:208px}}

.mantra{display:grid;grid-template-columns:1.15fr 1.2fr 1fr;gap:0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);padding:9px 0;margin:10px 0 12px;scroll-margin-top:62px}
.mantra-item{display:flex;gap:8px;padding:0 13px;border-left:1px solid var(--line);min-width:0}
.mantra-item:first-child{padding-left:0;border-left:0}
.mantra-item:last-child{padding-right:0}
.mantra-no{font-family:var(--serif);font-style:italic;font-size:20px;line-height:1.15;color:var(--red);min-width:22px}
.mantra h3{font-family:var(--cn-serif);font-size:15px;font-weight:900;line-height:1.25;margin:0 0 1px}
.mantra p{font-size:11.5px;line-height:1.55;color:var(--soft);margin:0}
.mantra #progText{color:var(--ink);font-weight:600}
@media(max-width:760px){.mantra{grid-template-columns:1fr;padding:4px 0}.mantra-item{padding:7px 0;border-left:0;border-top:1px solid var(--line)}.mantra-item:first-child{border-top:0}}

.plan-wrap{grid-template-columns:minmax(0,1fr) 232px;gap:10px 18px;margin-top:10px;align-items:start}
.plan-main{min-width:0}
.plan-wrap .plan-side{position:static;padding:14px 15px 13px;border-radius:16px}
.plan-side h3{font-size:18px;line-height:1.25;margin-bottom:5px}
.plan-count{font-size:23px}
.plan-side p{font-size:11.5px;line-height:1.55;margin:5px 0 7px}
.plan-side .tiny{font-size:10.5px;margin:8px 0 0}
.progressline{margin:6px 0 6px}
.resetbtn{padding:3px 10px;font-size:11px}
.plan-tabs{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:4px;margin:0 0 5px}
.day-tab{position:relative;display:flex;flex-direction:column;align-items:flex-start;gap:1px;border:1px solid var(--line);border-radius:9px;padding:5px 8px;background:#FAF6EC;cursor:pointer;text-align:left;min-width:0}
.day-tab .dt-no{font-family:var(--serif);font-weight:700;font-size:15px;line-height:1.1;color:var(--red)}
.day-tab .dt-title{font-size:11.5px;font-weight:600;color:var(--ink);line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%}
.day-tab[aria-selected="true"]{background:var(--ink);border-color:var(--ink)}
.day-tab[aria-selected="true"] .dt-no{color:var(--gold)}
.day-tab[aria-selected="true"] .dt-title{color:var(--card)}
.day-tab.done{background:#E6F0E6;border-color:#B9CDBB}
.day-tab.done[aria-selected="true"]{background:var(--ink);border-color:var(--ink)}
.day-tab.done::after{content:"✓";position:absolute;right:6px;top:4px;font-size:11px;font-weight:700;color:var(--teal)}
.day-tab.done[aria-selected="true"]::after{color:var(--gold)}
.day-panel{display:block;border:1px solid var(--line);border-radius:14px;padding:10px 13px 11px;background:#FBF8F0}
.day-panel[hidden]{display:none}
.dp-head{display:flex;align-items:baseline;gap:8px;margin-bottom:6px}
.dp-kicker{font-family:var(--serif);font-size:12.5px;letter-spacing:.8px;color:var(--red);font-weight:700}
.dp-head h3{font-family:var(--cn-serif);font-size:21px;font-weight:900;margin:0;line-height:1.25}
.dp-target{margin-left:auto;font-size:11px;font-weight:600;background:var(--gold);border-radius:99px;padding:1px 9px;color:var(--ink);white-space:nowrap}
.todo-list{display:grid;grid-template-columns:1fr 1fr;gap:6px 12px}
.todo-item{display:flex;align-items:flex-start;gap:7px;background:var(--card);border:1px solid var(--line2);border-radius:9px;padding:7px 10px;font-size:13px;line-height:1.5;cursor:pointer}
.todo-item:hover{border-color:var(--line)}
.todo-check{accent-color:var(--red);width:16px;height:16px;margin:2px 0 0;flex:0 0 auto}
.todo-item:has(.todo-check:checked){background:#EEF4EA;color:#52665A}
.todo-item:has(.todo-check:checked) .todo-text{text-decoration:line-through;text-decoration-color:rgba(21,53,44,.3)}
@media(max-width:900px){.plan-wrap{grid-template-columns:1fr}.plan-side{position:static}}
@media(max-width:620px){.plan-wrap{grid-template-columns:1fr}.plan-tabs{display:flex;overflow-x:auto;padding-bottom:2px}.day-tab{flex:0 0 88px}.todo-list{grid-template-columns:1fr}}

/* ================= round 3: staff-integrated jianpu + tidy hero/plan ================= */
.hero-meta{color:var(--soft);font-size:12px;line-height:1.55;margin:0;max-width:590px}
.hero-meta b{color:var(--ink);font-family:var(--serif);font-size:14px}
.hero{padding-bottom:6px}
.mantra{margin-top:16px}
.midi-live:empty{display:none}
#plan{margin-top:26px}
#plan .plan-wrap{margin-top:0}
#plan .plan-main > .sec-top{padding:0 0 10px}
#plan .plan-main > .sec-top .sec-title{margin-bottom:4px}
#plan .plan-main > .sec-top .sec-sub{margin-bottom:0;max-width:none}

#handGroup button{padding:4px 6px;font-size:12px}

.bar-btn.in-range:not(.current){background:#E6EEE3;border-color:#AFC5B3}
.bar-btn.in-range.range-start:not(.current){box-shadow:inset 2px 0 0 var(--teal)}
.bar-btn.in-range.range-end:not(.current){box-shadow:inset -2px 0 0 var(--teal)}
.bar-btn.in-range.range-start.range-end:not(.current){box-shadow:inset 0 0 0 1px var(--teal)}

.practice-side .click-vol input{width:58px;accent-color:#C28A14}
.click-vol output{font-family:var(--sans);font-size:10.5px;min-width:30px;text-align:right;color:var(--soft)}

/* ================= recording, replay & score ================= */
.rec-bar{display:flex;flex-wrap:wrap;align-items:center;gap:6px 6px;margin:0 0 6px;padding:5px 8px;border:1px solid var(--line);border-radius:14px;background:#FBF7EC}
.rec-bar .btn.small{padding:4px 10px;font-size:12px;line-height:1.25}
.rec-state{flex:1 1 100%;font-size:11.5px;color:var(--soft);line-height:1.45}
.rec-score-link{border:0;background:transparent;color:var(--red);font-size:11.5px;font-weight:600;text-decoration:underline;cursor:pointer;padding:2px 0}
.rec-score-link[hidden]{display:none}
body.recording-take #recordBtn{animation:recpulse 1.2s ease-in-out infinite}
@keyframes recpulse{50%{box-shadow:0 0 0 4px rgba(215,88,59,.16)}}
.score-dialog{width:min(640px,calc(100vw - 28px));max-height:88vh;overflow:auto;border:1px solid var(--line);border-radius:22px;padding:22px 25px 18px;background:var(--card);color:var(--ink);box-shadow:0 28px 80px rgba(21,53,44,.34);position:relative}
.score-dialog::backdrop{background:rgba(21,53,44,.48);backdrop-filter:blur(3px)}
.score-close-x{position:absolute;right:13px;top:8px;border:0;background:transparent;font-size:25px;line-height:1;color:var(--soft);cursor:pointer;padding:4px 7px}
.score-kicker{font-size:11.5px;letter-spacing:.8px;color:var(--red);font-weight:600;margin:0 0 3px;padding-right:28px}
.score-head{display:flex;align-items:center;justify-content:space-between;gap:14px}
.score-head h2{font-family:var(--cn-serif);font-size:29px;line-height:1.2;margin:0}
.score-big{font-family:var(--serif);font-size:58px;line-height:.9;font-weight:700;letter-spacing:-1px;white-space:nowrap}
.score-big small{font-family:var(--sans);font-size:15px;letter-spacing:0;font-weight:400;color:var(--soft);margin-left:2px}
.score-grade{font-size:15px;line-height:1.5;margin:8px 0 12px}
.score-stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:0 0 11px}
.score-stats>div{border:1px solid var(--line);border-radius:12px;padding:7px 10px;background:#F9F4E7;min-width:0}
.score-stats b{display:block;font-family:var(--serif);font-size:19px;line-height:1.25}
.score-stats span{display:block;font-size:10.5px;color:var(--soft);line-height:1.4}
.score-list{list-style:none;margin:0;padding:0;display:grid;gap:4px}
.score-issue{font-size:12.5px;line-height:1.45;padding:5px 9px;border-left:3px solid var(--line);background:#FAF6EA;border-radius:0 7px 7px 0}
.score-issue.miss{border-color:var(--red)}
.score-issue.extra{border-color:var(--gold)}
.score-issue.time{border-color:var(--teal)}
.score-issue.good{border-color:#76A88B}
.score-issue.more{color:var(--soft)}
.score-rule{font-size:11px;color:var(--soft);margin:8px 0 0}
.score-actions{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
@media(max-width:620px){.score-dialog{padding:18px 16px 14px}.score-head h2{font-size:24px}.score-big{font-size:48px}.score-stats b{font-size:16px}.score-actions .btn{flex:1 1 auto;justify-content:center}}

/* ================= song library bar ================= */
.songbar{display:flex;align-items:center;gap:6px;margin-left:auto;flex:0 0 auto}
.songbar select{appearance:none;-webkit-appearance:none;border:1px solid var(--line);background:var(--card);border-radius:10px;padding:4px 24px 4px 9px;font:600 13px var(--sans);color:var(--ink);max-width:190px;line-height:1.4;cursor:pointer;background-image:linear-gradient(45deg,transparent 50%,var(--soft) 50%),linear-gradient(135deg,var(--soft) 50%,transparent 50%);background-position:calc(100% - 12px) 50%,calc(100% - 8px) 50%;background-size:4px 4px,4px 4px;background-repeat:no-repeat}
.songbar .btn.small{padding:4px 9px;font-size:12px;line-height:1.4}
@media(max-width:1000px){.songbar select{max-width:130px}}
@media(max-width:680px){.topbar .wrap{height:56px;gap:10px}.songbar select{max-width:110px}.songbar #exportProjectBtn{display:none}.brand{font-size:22px}}

/* long song rail: two rows, horizontal scroll; keeps the console height */
@media(min-width:621px){
  .practice-side .bar-rail.many{display:flex;flex-wrap:nowrap;gap:4px;overflow-x:auto;overflow-y:hidden;padding-bottom:4px;justify-content:flex-start;scroll-snap-type:x proximity}
  .practice-side .bar-rail.many .bar-btn{flex:0 0 30px;width:30px;font-size:14px;padding:3px 1px 2px;line-height:1.05;scroll-snap-align:start}
  .practice-side .bar-rail.many .bar-btn .sect{margin-top:1px;height:2px}
  .practice-side .bar-rail.many::-webkit-scrollbar{height:5px}
  .practice-side .bar-rail.many::-webkit-scrollbar-thumb{background:rgba(21,53,44,.25);border-radius:3px}
  .practice-side .bar-help #barMoreHint{color:var(--red);white-space:nowrap}
}
</style>
</head>
<body>

<header class="topbar">
  <div class="wrap">
    <a class="brand" href="#top" aria-label="ON LOOP · 单曲循环">ON LOOP <small>单曲循环</small></a>
    <div class="songbar" aria-label="曲库">
      <label class="sr" for="songSelect">切换曲目</label>
      <select id="songSelect" aria-label="切换曲目"></select>
      <button class="btn small alt" id="importProjectBtn" type="button" title="从本地导入一个慢练工程 JSON">导入</button>
      <button class="btn small alt" id="exportProjectBtn" type="button" title="把当前工程导出为 JSON 文件">导出</button>
      <input id="importProjectFile" type="file" accept=".json,application/json" hidden>
    </div>
    <nav class="nav" aria-label="页面导航">
      <a href="#studio">开始练</a>
      <a href="#map">怎么练</a>
      <a href="#plan">7 天表</a>
      <a href="#poster">整张谱</a>
    </nav>
  </div>
</header>

<main id="top">
  <section class="hero wrap" aria-label="开场">
    <div class="hero-grid">
      <div>
        <p class="eyebrow" id="heroEyebrow">SUMMER  /  ON LOOP</p>
        <h1 id="heroTitle">把夏天，<em>弹给自己听。</em></h1>
        <p class="lede" id="heroLede">先听一遍，再跟着亮键慢慢弹。右手两种节奏，左手一条 5–2–1–2；接上 MIDI 键盘就能直接弹响。</p>
        <p class="hero-meta" id="heroMeta"><b>Summer</b> · Joe Hisaishi（久石让）· 1999《菊次郎的夏天》主题曲<br>个人学习用的入门教学节选与互动练习，不是原出版社乐谱，也不是完整原曲。</p>
      </div>
      <div class="hero-visual" aria-hidden="true">
        <div class="sun-card">
          <div class="tempo" id="heroKey">C 调 · 白键入门</div>
          <div class="big" id="heroTempo">90</div>
          <div class="small" id="heroMeter">BPM  ·  4 / 4</div>
          <div class="caption" id="heroSummary">4 + 8 + 1 小节</div>
        </div>
      </div>
    </div>
  </section>

  <section class="wrap" id="studio" aria-label="开始练">
    <div class="sec-top">
      <p class="kicker">01  /  THE LOOP DECK</p>
      <h2 class="sec-title">让亮点带你把手放下去</h2>
      <p class="sec-sub">先选调，再慢慢练；示范、音名、和弦和亮键都会跟着换。点任意小节只循环那一小节。</p>
    </div>

    <div class="mantra" id="map" aria-label="怎么练：三条口诀">
      <div class="mantra-item">
        <span class="mantra-no">01</span>
        <div><h3>左手 · 一条公式</h3><p>根音 → 五音 → 高八度 → 五音 · 5–2–1–2<br>每两拍：<span id="progText">Am–F ｜ G–C ｜ Am–F ｜ G–C</span></p></div>
      </div>
      <div class="mantra-item">
        <span class="mantra-no">02</span>
        <div><h3>右手 · 两种句型</h3><p>长—短—短（拖）—空—四颗小豆 / 长—短—短（拖）—短—长—四颗小豆。<b>「拖」只弹一次。</b></p></div>
      </div>
      <div class="mantra-item">
        <span class="mantra-no">03</span>
        <div><h3>合手 · 只在接缝慢</h3><p>第 4 小节后半 → 第 5 小节先接十次；错就退一小节。90 BPM 是目标，不是起点。</p></div>
      </div>
    </div>

    <div class="deck">
      <div class="deck-head">
        <div>
          <h2>开始练</h2>
          <p>红 = 右手，青 = 左手 · 空格播放 / 停止 · 点琴键试音</p>
        </div>
        <div class="now" aria-live="polite">
          <span class="now-no" id="nowNo">01</span>
          <span class="now-meta">
            <span class="now-label" id="nowLabel">前奏</span>
            <span class="now-chords" id="nowChords">Am → F</span>
          </span>
        </div>
      </div>

      <div class="keyrow">
        <span class="key-title">练习调</span>
        <div class="segmented" id="keyGroup" role="group" aria-label="选择练习调性">
          <button type="button" data-key="C" aria-pressed="true">C 调 · 白键入门</button>
        </div>
        <span class="key-note" id="keyNote"><b>1 = D</b>　原调；第 24–35 小节临时写成 1=G。</span>
      </div>

      <div class="transport">
        <div class="transport-main">
          <button class="btn" id="playBtn" type="button" aria-pressed="false">▶ 播放</button>
          <div class="segmented" id="handGroup" role="group" aria-label="合奏分工：选择你要弹的手，另一只由程序弹">
            <button type="button" data-hand="both" aria-pressed="true" title="程序弹双手">双手</button>
            <button type="button" data-hand="R" aria-pressed="false" title="程序弹右手，你弹左手">我弹左手</button>
            <button type="button" data-hand="L" aria-pressed="false" title="程序弹左手，你弹右手">我弹右手</button>
          </div>
        </div>
        <label class="tempo-box" for="tempo">速度
          <input id="tempo" type="range" min="40" max="160" step="1" value="60">
          <output id="tempoOut" for="tempo">60</output><span>BPM</span>
        </label>
        <label class="switch"><input type="checkbox" id="loopCheck" checked> 循环</label>
        <label class="switch"><input type="checkbox" id="metroCheck"> 节拍器</label>
        <label class="switch"><input type="checkbox" id="countCheck" checked> 预备拍</label>
        <label class="switch vol" title="总音量">音量 <input type="range" id="vol" min="0" max="100" value="82"></label>
        <label class="switch vol click-vol" title="节拍器单独音量（不影响示范音量）">节拍器音量 <input type="range" id="clickVol" min="0" max="300" step="10" value="160"><output id="clickVolOut" for="clickVol">160%</output></label>
      </div>

      <div class="rec-bar" id="recBar" aria-label="录制与评分">
        <button class="btn small red" id="recordBtn" type="button" aria-pressed="false" title="录一段 MIDI 演奏，弹完自动评分">● 录一遍</button>
        <button class="btn small alt" id="replayBtn" type="button" disabled>▶ 回放录音</button>
        <button class="rec-score-link" id="scoreOpen" type="button" hidden>上次评分</button>
        <span class="rec-state sr" id="recState" role="status" aria-live="polite">按「录一遍」，弹完这一遍就自动打分（请用 MIDI 键盘弹）</span>
      </div>

      <div class="midi-strip" id="midiStrip" aria-label="连接 MIDI 键盘">
        <span class="midi-title"><i class="midi-dot" id="midiDot"></i>MIDI 键盘</span>
        <span class="midi-status" id="midiStatus">键盘已经插着？点「连接 MIDI 键盘」并允许浏览器访问；之后直接弹就会响。</span>
        <select id="midiSelect" aria-label="选择 MIDI 输入设备" disabled><option>连接后选择设备…</option></select>
        <button class="btn small red" id="midiConnect" type="button">连接 MIDI 键盘</button>
        <span class="midi-live idle" id="midiLive" aria-live="polite"></span>
        <span class="midi-pedal" id="midiPedal">延音踏板</span>
        <label class="switch"><input type="checkbox" id="liveSound" checked> 直接发声</label>
      </div>

      <div class="presets" id="presets" aria-label="练习范围">
        <span class="hint">先选一段：</span>
        <button class="range-btn active" type="button" data-s="0" data-e="13">全段 1–13</button>
        <button class="range-btn" type="button" data-s="0" data-e="4">前奏 1–4</button>
        <button class="range-btn" type="button" data-s="4" data-e="8">主题 A1 5–8</button>
        <button class="range-btn" type="button" data-s="8" data-e="12">主题 A2 9–12</button>
        <button class="range-btn" type="button" data-s="12" data-e="13">尾声</button>
      </div>
      <div class="bar-rail" id="barRail" aria-label="小节，点击单小节循环，按住 Shift 点另一个可扩展范围"></div>
      <p class="bar-help">点一小节只循环它；按住 <b>Shift</b> 再点另一小节，就能把这两个小节之间一起循环（例如 5 → 8 选 5–8）。<span id="barMoreHint" hidden>　<b>← 小节条可左右滑动 →</b></span></p>

      <div class="now-line" aria-live="off">
        <span class="label">拍子</span>
        <span class="beat" id="beatDots"><i></i><i></i><i></i><i></i></span>
        <span class="label">此刻的键</span>
        <span class="sound" id="soundNow">—</span>
      </div>
      <p class="now-tip" id="nowTip"></p>

      <div class="now-score" id="nowScorePanel">
        <div class="now-score-head">
          <span class="now-score-kicker">当前小节 · 数字为简谱音级，八度看五线谱</span>
          <strong id="nowScoreTitle">第 01 小节 · 前奏</strong>
          <span class="now-score-key" id="nowScoreKey">1 = C</span>
        </div>
        <div class="now-score-stage">
          <div class="now-score-canvas">
            <img id="nowScoreImg" alt="当前小节的五线谱与简谱">
            <span class="now-score-playhead" id="nowScorePlayhead" aria-hidden="true"></span>
          </div>
        </div>
      </div>

      <div class="keyboard-scroll">
        <div class="keyboard" id="keyboard" aria-label="虚拟钢琴键盘，C2 到 C6"></div>
      </div>
      <div class="legend">
        <span><i class="dot" style="background:var(--red)"></i>右手 · 旋律<span style="margin-left:18px"><i class="dot" style="background:var(--teal)"></i>左手 · 伴奏</span></span>
        <span><i class="dot" style="background:var(--gold)"></i>你的 MIDI 输入（实时） · 点键试音</span>
      </div>

      <details class="tipbox">
        <summary>第一次用？看操作说明</summary>
        <span>鼠标点点：选一段 → 点「▶ 播放」，先听再跟着亮键弹。<br><b>有 MIDI 键盘？</b>点上面的「连接 MIDI 键盘」→ 浏览器里选允许 → 直接弹。它会即时发声并点亮屏幕琴键，不用先按播放。</span>
      </details>
    </div>
  </section>

  <section class="wrap" id="plan" aria-label="7 天练习表">
    <div class="plan-wrap">
      <div class="plan-main">
        <div class="sec-top">
          <p class="kicker">02  /  A SMALL PRACTICE PLAN</p>
          <h2 class="sec-title">7 天待办：每天 15 分钟</h2>
          <p class="sec-sub">点日期切换当天待办，做完一件勾一件；进度会留在这个浏览器里。</p>
        </div>
        <div class="plan-tabs" id="planTabs" role="tablist" aria-label="选择第几天"></div>
        <div class="plan-panels" id="planPanels"></div>
      </div>
      <aside class="plan-side">
        <h3>今天练到哪儿？</h3>
        <div class="plan-count"><span id="planCount">0</span><small id="planTotal">/ 7 天</small></div>
        <div class="progressline"><i id="planBar"></i></div>
        <p>每天的分法：<br><b>3′</b> 复习昨天<br><b>7′</b> 今天的接缝<br><b>5′</b> 从头慢连一次</p>
        <button class="resetbtn" id="planReset" type="button">清空打勾</button>
        <p class="tiny">慢练不是慢，是在给大脑修路。</p>
      </aside>
    </div>
  </section>

  <section class="wrap poster-block" id="poster" aria-label="完整教学长图">
    <div class="sec-top">
      <p class="kicker">03  /  THE ONE-SHEET SCORE</p>
      <h2 class="sec-title">一张图：五线谱 × 简谱 × 完整段落</h2>
      <p class="sec-sub" id="posterSub">上面的练习台只放声音和亮点；真正的谱面在这里。调性跟着上方「练习调」走。红=右手，青=左手，灰色数字=延音。</p>
    </div>
    <div class="poster-controls">
      <p><span class="poster-tag" id="posterTag">C 调 · 练习版</span><span id="posterMeta">2,550 × 4,107 px · PNG</span></p>
      <button class="btn small alt" type="button" id="downloadPoster">↓ 保存这张长图</button>
    </div>
    <details class="posterfold" id="posterFold">
      <summary>展开当前调性的教学长图</summary>
      <div class="posterfull">
        <div class="contains-poster">
          <img class="poster" id="posterImg" alt="当前曲目的教学长图" src="">
        </div>
      </div>
    </details>
  </section>

  <footer>
    <div class="wrap">
      <div class="footgrid">
        <div id="footSources">核对来源：<br></div>
      </div>
      <p class="footnote" id="footNote">音高、节奏和和声按公开资料核对；五线谱、简谱与练习路线为教学版重新编写。原曲版权归原作者及相关权利人所有。</p>
    </div>
  </footer>
</main>

<dialog class="score-dialog" id="scoreDialog" aria-labelledby="scoreTitle">
  <button class="score-close-x" id="scoreCloseX" type="button" aria-label="关闭评分">×</button>
  <p class="score-kicker" id="scoreScope">这一遍</p>
  <div class="score-head">
    <h2 id="scoreTitle">这一遍的评分</h2>
    <div class="score-big"><span id="scoreNum">0</span><small>分</small></div>
  </div>
  <p class="score-grade" id="scoreGrade"></p>
  <div class="score-stats">
    <div><b id="scoreHit">0 / 0</b><span>音符弹对</span></div>
    <div><b id="scoreRhythm">0</b><span>节奏分</span></div>
    <div><b id="scoreExtra">0</b><span>多弹 / 错音</span></div>
  </div>
  <ul class="score-list" id="scoreList"></ul>
  <p class="score-rule">计分：音准 65% + 节奏 35% − 多弹扣分（每个 5 分，最多扣 20）。</p>
  <div class="score-actions">
    <button class="btn small red" id="scoreReplay" type="button">▶ 回放我的录音</button>
    <button class="btn small alt" id="scoreAgain" type="button">再录一遍</button>
    <button class="btn small alt" id="scoreClose" type="button">关闭</button>
  </div>
</dialog>

<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script type="application/json" id="song-library">__SONG_LIBRARY__</script>
<script type="application/json" id="piano-samples">__PIANO__</script>
<script>
(() => {
  "use strict";
  const PIANO_SAMPLES = JSON.parse(document.getElementById("piano-samples").textContent);
  const SONG_LIBRARY = JSON.parse(document.getElementById("song-library").textContent);
  let songLibrary = SONG_LIBRARY.slice();
  const NOWSCORE_W = 1000, NOWSCORE_X0 = 302, NOWSCORE_X1 = 958;
  let project = null, DATA = null, BARS = [], NOWSCORE = {}, ALL = [];
  let KEY_INFO = {}, POSTERS = {}, POSTER_META = {};

  const $ = s => document.querySelector(s);
  const $$ = s => Array.from(document.querySelectorAll(s));

  // ---------- state ----------
  const state = {hand:"both", bpm:60, loop:true, metro:false, count:true, start:0, end:13, playing:false, key:"C"};
  state.clickVol = 1.6;
  try { const savedClick = parseFloat(localStorage.getItem("summer-click-vol-v1")); if (Number.isFinite(savedClick)) state.clickVol = Math.max(0, Math.min(3, savedClick / 100)); } catch (err) {}
  let takeActive = false, currentTake = null, lastTake = null, lastScore = null, replayState = null;
  function keyShift(){ return KEY_INFO[state.key].shift; }
  function pitched(m){ return m + keyShift(); }
  function chordsFor(i){
    const c = BARS[i].chords;
    if (Array.isArray(c)) return c;
    return (c && c[state.key]) || [];
  }
  function tipFor(i){
    const t = BARS[i].tips;
    if (t && typeof t === "object") return t[state.key] || "";
    return BARS[i].tip || "";
  }
  let nowScoreSig = "";
  function updateNowScore(i){
    const sig = state.key + ":" + i;
    if (sig === nowScoreSig) return;
    nowScoreSig = sig;
    const img = $("#nowScoreImg");
    const rows = NOWSCORE[state.key] || [];
    img.src = rows[i] || "";
    img.alt = `第 ${i + 1} 小节（${BARS[i].section}）的五线谱与简谱，${KEY_INFO[state.key].label}`;
    $("#nowScoreTitle").textContent = `第 ${String(i + 1).padStart(2, "0")} 小节 · ${BARS[i].section}`;
    $("#nowScoreKey").textContent = KEY_INFO[state.key].short || KEY_INFO[state.key].label;
  }
  function hideNowScorePlayhead(){ $("#nowScorePlayhead").classList.remove("on"); }
  function moveNowScorePlayhead(beat){
    const safe = Math.max(0, Math.min(4, beat));
    const x = NOWSCORE_X0 + (safe / 4) * (NOWSCORE_X1 - NOWSCORE_X0);
    $("#nowScorePlayhead").style.left = (x / NOWSCORE_W * 100) + "%";
    $("#nowScorePlayhead").classList.add("on");
  }
  let ctx = null, master = null, reverb = null, clickBus = null;
  let pianoBuffers = null, pianoLoadPromise = null, pianoLoadDone = false;
  let waitingForPiano = false;
  let token = 0, isPlaying = false;
  let passT0 = 0, passSpb = .5, passStart = 0, passEnd = 0, passBeats = 0, passDur = 0;
  let passTimers = [], passGains = [], passWets = [], passRevs = [];
  let rafId = 0, lastVisualBar = -1, lastActiveKey = "";
  let tempoCommit = null;

  // ---------- notices ----------
  let toastTimer = 0;
  function toast(msg) {
    const el = $("#toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("show"), 2400);
  }

  // ---------- build the bar rail ----------
  const rail = $("#barRail");
  let rangeAnchor = 0;
  function buildBarRail(){
    rail.innerHTML = "";
    rail.classList.toggle("many", BARS.length > 18);
    const more = $("#barMoreHint"); if (more) more.hidden = BARS.length <= 18;
    rail.scrollLeft = 0;
    rangeAnchor = state.start;
    BARS.forEach((bar, i) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "bar-btn";
      b.dataset.i = String(i);
      b.dataset.sec = bar.section;
      b.title = `第 ${bar.n} 小节 · ${bar.section} · Shift+点击可扩展循环范围`;
      b.setAttribute("aria-label", `第 ${bar.n} 小节，${bar.section}；点击单小节循环，按住 Shift 点另一个可扩展范围`);
      b.innerHTML = `<span>${String(bar.n).padStart(2,"0")}</span><span class="sect"></span>`;
      b.addEventListener("click", e => {
        const extend = e.shiftKey || e.metaKey || e.ctrlKey;
        let lo = i, hi = i + 1;
        if (extend) {
          lo = Math.min(rangeAnchor, i); hi = Math.max(rangeAnchor, i) + 1;
        } else {
          rangeAnchor = i;
        }
        state.start = lo; state.end = hi;
        clearPresetUI();
        markBarRange();
        if (isPlaying) startPlayback(); else { stopEverythingSilently(); showIdle(lo); }
        toast(extend
          ? `循环第 ${lo + 1}–${hi} 小节 · 共 ${hi - lo} 小节`
          : `只循环第 ${bar.n} 小节 · 按住 Shift 再点一节可连成多小节`);
      });
      rail.appendChild(b);
    });
    markBarRange();
  }
  function clearPresetUI(){ $$(".range-btn").forEach(x => x.classList.remove("active")); }
  function markBarRange(){
    $$(".bar-btn").forEach((b, i) => {
      const on = i >= state.start && i < state.end;
      b.classList.toggle("in-range", on);
      b.classList.toggle("range-start", i === state.start);
      b.classList.toggle("range-end", i === state.end - 1);
      b.setAttribute("aria-label", `第 ${i + 1} 小节，${BARS[i].section}${on ? '，在循环范围' : ''}；点击单小节循环，按住 Shift 点另一个可扩展范围`);
    });
  }

  // ---------- key / transposition ----------
  function applyKeyUI(){
    $$("#keyGroup button").forEach(b => b.setAttribute("aria-pressed", b.dataset.key === state.key ? "true" : "false"));
    const ki = KEY_INFO[state.key];
    $("#keyNote").innerHTML = ki.noteHtml || ki.note || "";
    $("#heroKey").textContent = ki.hero || ki.label;
    const pt = $("#progText"); if (pt) pt.textContent = ki.progText || "";
    applyPosterKey();
  }
  function applyPosterKey(){
    const ki = KEY_INFO[state.key];
    const img = $("#posterImg");
    if (ki.posterSrc) { img.src = ki.posterSrc; img.style.display = ""; }
    else { img.removeAttribute("src"); img.style.display = "none"; }
    img.alt = ki.posterAlt || "当前曲目的教学长图";
    $("#posterTag").textContent = ki.posterTag || "当前调暂无长图";
    $("#posterMeta").textContent = ki.posterMeta || "这个工程没有带当前调性的长图。";
  }
  function buildKeyButtons(){
    const group = $("#keyGroup");
    group.innerHTML = "";
    project.keys.forEach(k => {
      const b = document.createElement("button");
      b.type = "button"; b.dataset.key = k.id; b.textContent = k.label;
      b.setAttribute("aria-pressed", "false");
      group.appendChild(b);
    });
  }
  function setKey(k){
    if (!KEY_INFO[k] || state.key === k) return;
    state.key = k;
    try { localStorage.setItem("slowpractice-key-v3:" + project.id, k); } catch (err) {}
    applyKeyUI();
    const cur = lastVisualBar >= 0 ? lastVisualBar : state.start;
    lastVisualBar = -1; lastActiveKey = "";
    showIdle(cur);
    if (isPlaying) startPlayback();
    toast(`已切到「${KEY_INFO[k].label}」：音名、和弦、示范与亮谱一起换。`);
  }
  $("#keyGroup").addEventListener("click", e => {
    const btn = e.target.closest("button[data-key]"); if (btn) setKey(btn.dataset.key);
  });

  // ---------- ranges ----------
  function markRangePreset(){
    $$(".range-btn").forEach(x => x.classList.toggle("active", +x.dataset.s === state.start && +x.dataset.e === state.end));
  }
  function buildRangeButtons(){
    const box = $("#presets");
    box.querySelectorAll(".range-btn").forEach(x => x.remove());
    project.rangePresets.forEach((r, i) => {
      const b = document.createElement("button");
      b.type = "button"; b.className = "range-btn";
      b.dataset.s = String(r.s); b.dataset.e = String(r.e);
      b.textContent = r.label;
      box.appendChild(b);
    });
  }
  $("#presets").addEventListener("click", e => {
    const btn = e.target.closest(".range-btn"); if (!btn) return;
    state.start = +btn.dataset.s; state.end = +btn.dataset.e;
    rangeAnchor = state.start;
    markRangePreset();
    markBarRange();
    if (rail.classList.contains("many")) {
      const eb = rail.querySelector('.bar-btn[data-i="' + state.start + '"]');
      if (eb) rail.scrollLeft = Math.max(0, eb.offsetLeft - rail.offsetLeft - 2);
    }
    if (isPlaying) startPlayback(); else showIdle(state.start);
  });

  // ---------- hand buttons ----------
  $$("#handGroup button").forEach(btn => {
    btn.addEventListener("click", () => {
      state.hand = btn.dataset.hand;
      $$("#handGroup button").forEach(x => x.setAttribute("aria-pressed", "false"));
      btn.setAttribute("aria-pressed", "true");
      if (isPlaying) startPlayback(); else showIdle(currentIdleBar());
      if (state.hand === "R" && state.start < 4) toast("程序弹右手，你弹左手 · 前奏 1–3 小节右手没音，可切「主题 A1」或等第 4 小节。");
      else if (state.hand === "R") toast("合奏模式：程序弹右手，你弹左手。");
      else if (state.hand === "L") toast("合奏模式：程序弹左手，你弹右手。");
      else toast("程序弹双手，跟听示范。");
    });
  });

  // ---------- tempo / options ----------
  const tempoInput = $("#tempo"), tempoOut = $("#tempoOut");
  const clickVolInput = $("#clickVol"), clickVolOut = $("#clickVolOut");
  if (clickVolInput) {
    clickVolInput.value = String(Math.round(state.clickVol * 100));
    clickVolOut.textContent = clickVolInput.value + "%";
    clickVolInput.addEventListener("input", e => {
      const pct = +e.target.value;
      state.clickVol = pct / 100;
      clickVolOut.textContent = pct + "%";
      if (clickBus) clickBus.gain.value = state.clickVol;
      try { localStorage.setItem("summer-click-vol-v1", String(pct)); } catch (err) {}
    });
  }
  tempoInput.addEventListener("input", () => {
    state.bpm = +tempoInput.value;
    tempoOut.textContent = state.bpm;
    if (isPlaying) {
      clearTimeout(tempoCommit);
      tempoCommit = setTimeout(() => { if (isPlaying) startPlayback(); }, 160);
    }
  });
  tempoInput.addEventListener("change", () => {
    if (isPlaying) startPlayback();
  });
  $("#loopCheck").addEventListener("change", e => {
    state.loop = e.target.checked;
    if (isPlaying) startPlayback();
  });
  $("#metroCheck").addEventListener("change", e => {
    state.metro = e.target.checked;
    if (isPlaying) startPlayback();
  });
  $("#countCheck").addEventListener("change", e => { state.count = e.target.checked; });
  $("#vol").addEventListener("input", e => { if (master) master.gain.value = (+e.target.value / 100) * 0.86; });

  // ---------- keyboard ----------
  const piano = $("#keyboard");
  const WHITE_SEMI = [0,2,4,5,7,9,11];
  const WHITE_NAMES = ["C","D","E","F","G","A","B"];
  const sharpNames = ["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"];
  function midiNoteName(m){ return sharpNames[((m % 12) + 12) % 12] + (Math.floor(m / 12) - 1); }
  const keyByMidi = new Map();
  let whiteCount = 0;
  for (let o = 2; o <= 6; o++) {
    for (let k = 0; k < 7; k++) {
      if (o === 6 && k > 0) break;
      whiteCount++;
    }
  }
  // build whites first
  for (let o = 2; o <= 6; o++) {
    for (let k = 0; k < 7; k++) {
      if (o === 6 && k > 0) break;
      const midi = 12 * (o + 1) + WHITE_SEMI[k];
      const el = document.createElement("button");
      el.type = "button"; el.className = "key white"; el.dataset.midi = String(midi);
      el.dataset.name = WHITE_NAMES[k] + o;
      el.setAttribute("aria-label", `${WHITE_NAMES[k]}${o} 琴键`);
      el.innerHTML = `<span class="finger"></span><span class="name">${WHITE_NAMES[k]}${o}</span>`;
      piano.appendChild(el); keyByMidi.set(midi, el);
    }
  }
  // build blacks over the whites; for each octave 2..5
  const blackOffsets = [[0,0],[1,1],[3,3],[4,4],[5,5]]; // [whiteIndexWithinOctave, semitone offset]
  for (let o = 2; o <= 5; o++) {
    const octaveStartWhite = (o - 2) * 7;
    for (const [wi, off] of blackOffsets) {
      const whiteIndex = octaveStartWhite + wi;
      const midi = 12 * (o + 1) + WHITE_SEMI[wi] + 1;
      const el = document.createElement("button");
      el.type = "button"; el.className = "key black"; el.dataset.midi = String(midi);
      el.dataset.name = sharpNames[(WHITE_SEMI[wi] + 1) % 12] + o;
      el.setAttribute("aria-label", `${el.dataset.name} 琴键`);
      const unit = 100 / whiteCount;
      el.style.left = ((whiteIndex + 1) * unit - unit * 0.31) + "%";
      el.style.width = (unit * 0.62) + "%";
      el.innerHTML = `<span class="finger"></span>`;
      piano.appendChild(el); keyByMidi.set(midi, el);
    }
  }
  // click / touch to audition a key
  piano.addEventListener("pointerdown", e => {
    const el = e.target.closest(".key"); if (!el) return;
    ensureAudio();
    const midi = +el.dataset.midi;
    pressKey(midi);
    playTone(midi, ctx.currentTime + 0.01, 0.55, "R", master, 0.88);
    const nm = pretty(el.dataset.name || "");
    $("#soundNow").textContent = nm;
    setTimeout(() => { el.classList.remove("pressed"); }, 150);
  });

  function pressKey(midi){ const el = keyByMidi.get(midi); if (el) el.classList.add("pressed"); }
  function pretty(s){ return s.replaceAll("#", "♯"); }

  // ---------- audio synthesis ----------
  function ensureAudio(){
    if (!window.AudioContext && !window.webkitAudioContext) { toast("这个浏览器不支持 Web Audio；请换 Chrome / Safari / Edge。"); return null; }
    if (!ctx) {
      try {
        ctx = new (window.AudioContext || window.webkitAudioContext)({latencyHint: "interactive"});
      } catch (err) {
        ctx = new (window.AudioContext || window.webkitAudioContext)();
      }
      master = ctx.createGain();
      master.gain.value = (+$("#vol").value / 100) * 0.86;
      master.connect(ctx.destination);
      // a quiet, short plate-ish reverb made from decaying noise
      const sec = 1.7, len = Math.floor(ctx.sampleRate * sec);
      const impulse = ctx.createBuffer(2, len, ctx.sampleRate);
      for (let ch = 0; ch < 2; ch++) {
        const d = impulse.getChannelData(ch);
        let last = 0;
        for (let i = 0; i < len; i++) {
          const env = Math.pow(1 - i / len, 2.6);
          const v = (Math.random() * 2 - 1) * env;
          last = last * 0.62 + v * 0.38;
          d[i] = last * 0.35;
        }
      }
      reverb = ctx.createConvolver(); reverb.buffer = impulse;
      const wet = ctx.createGain(); wet.gain.value = 0.25;
      reverb.connect(wet); wet.connect(master);
      clickBus = ctx.createGain(); clickBus.gain.value = state.clickVol; clickBus.connect(master);
    }
    if (ctx.state === "suspended") {
      try { const resumed = ctx.resume(); if (resumed && resumed.catch) resumed.catch(() => {}); } catch (err) {}
    }
    return ctx;
  }

  function normalizePianoBuffer(buf, target = 0.75){
    let peak = 0;
    for (let c = 0; c < buf.numberOfChannels; c++) {
      const d = buf.getChannelData(c);
      for (let i = 0; i < d.length; i++) peak = Math.max(peak, Math.abs(d[i]));
    }
    if (peak > 0) {
      const g = target / peak;
      for (let c = 0; c < buf.numberOfChannels; c++) {
        const d = buf.getChannelData(c);
        for (let i = 0; i < d.length; i++) d[i] *= g;
      }
    }
  }

  function loadPianoSamples(){
    if (pianoLoadDone) return Promise.resolve(pianoBuffers);
    if (pianoLoadPromise) return pianoLoadPromise;
    const ac = ctx || ensureAudio();
    if (!ac) return Promise.resolve(null);
    pianoLoadPromise = Promise.all(Object.entries(PIANO_SAMPLES).map(async ([mid, b64]) => {
      try {
        const bin = atob(b64);
        const bytes = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
        const buf = await ac.decodeAudioData(bytes.buffer);
        normalizePianoBuffer(buf, 0.75);
        return [Number(mid), buf];
      } catch (err) {
        console.warn("piano sample decode failed", mid, err);
        return null;
      }
    })).then(rows => {
      const m = new Map(rows.filter(Boolean));
      pianoBuffers = m.size ? m : null;
      pianoLoadDone = true;
      return pianoBuffers;
    });
    return pianoLoadPromise;
  }

  function pianoSampleFor(midi){
    if (!pianoBuffers || !pianoBuffers.size) return null;
    let key = midi;
    if (!pianoBuffers.has(key)) {
      let best = 1e9;
      for (const k of pianoBuffers.keys()) {
        const dist = Math.abs(k - midi);
        if (dist < best) { best = dist; key = k; }
      }
    }
    const buffer = pianoBuffers.get(key);
    if (!buffer) return null;
    return {buffer, rate: Math.pow(2, (midi - key) / 12)};
  }

  function playTone(midi, when, durSec, hand, dest, volume = 1, withSend = true){
    if (!ctx) return;
    dest = dest || master;
    const f = 440 * Math.pow(2, (midi - 69) / 12);
    const t = Math.max(when, ctx.currentTime + 0.008);
    const isR = hand === "R";
    const peak = 0.105 * volume * (isR ? 1.0 : 0.72);
    const smp = pianoSampleFor(midi);
    if (smp) {
      const src = ctx.createBufferSource();
      src.buffer = smp.buffer;
      src.playbackRate.value = smp.rate;
      const senv = ctx.createGain();
      src.connect(senv); senv.connect(dest);
      if (withSend && reverb) {
        const send = ctx.createGain(); send.gain.value = 0.22;
        senv.connect(send); send.connect(reverb);
      }
      senv.gain.setValueAtTime(0.0001, t);
      senv.gain.linearRampToValueAtTime(peak, t + 0.006);
      const fullDur = smp.buffer.duration / smp.rate;
      const gate = Math.max(0.06, Math.min(durSec, fullDur));
      const offAt = t + gate;
      senv.gain.setValueAtTime(peak, offAt);
      senv.gain.setTargetAtTime(0.0001, offAt, 0.075);
      src.start(t);
      src.stop(Math.min(t + fullDur + 0.03, offAt + 0.65));
      return;
    }
    const env = ctx.createGain();
    env.connect(dest);
    // tiny room send
    if (reverb && withSend) {
      const send = ctx.createGain(); send.gain.value = 0.22;
      env.connect(send); send.connect(reverb);
    }
    const ring = Math.max(durSec + 0.55, 0.75);
    env.gain.setValueAtTime(0.0001, t);
    env.gain.exponentialRampToValueAtTime(Math.max(peak, 0.0002), t + 0.012);
    env.gain.exponentialRampToValueAtTime(Math.max(peak * 0.5, 0.0002), t + Math.min(0.22, durSec + 0.05));
    env.gain.exponentialRampToValueAtTime(0.0001, t + ring);

    const lowpass = ctx.createBiquadFilter();
    lowpass.type = "lowpass";
    lowpass.frequency.value = Math.min(5200, 2700 + f * 0.9);
    lowpass.Q.value = 0.55;
    lowpass.connect(env);

    const specs = [[1, "triangle", 1], [2, "sine", 0.21], [3, "sine", 0.045]];
    for (const [mult, type, level] of specs) {
      const o = ctx.createOscillator();
      o.type = type; o.frequency.setValueAtTime(f * mult, t);
      const g = ctx.createGain(); g.gain.value = level;
      o.connect(g); g.connect(lowpass);
      o.start(t); o.stop(t + ring + 0.05);
    }
  }

  // ---------- live MIDI keyboard input (Web MIDI) ----------
  const MIDI_DEVICE_KEY = "summer-midi-device-v1";
  const MIDI_ENABLED_KEY = "summer-midi-enabled-v1";
  const MIDI_NAMES = ["C","C♯","D","D♯","E","F","F♯","G","G♯","A","A♯","B"];
  let midiAccess = null, midiInputs = [], midiInput = null, midiKnownId = null;
  let midiLive = true, midiSustain = false;
  let liveKeyDown = new Set(), liveVoices = new Map(), sustainedVoices = new Set();
  let midiNoteTimer = 0;

  function midiName(m){ return MIDI_NAMES[((m % 12) + 12) % 12] + (Math.floor(m / 12) - 1); }
  function escHtml(s){ return String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }
  function midiDotSet(cls){ const d = $("#midiDot"); if (d) d.className = "midi-dot" + (cls ? " " + cls : ""); }
  function midiStatusSet(html){ const s = $("#midiStatus"); if (s) s.innerHTML = html; }
  function midiIdleLive(){
    const el = $("#midiLive"); if (!el) return;
    el.textContent = "";
    el.classList.add("idle");
  }

  function recordLiveOn(midi, velocity){
    if (!takeActive || !currentTake || !ctx || !currentTake.t0) return;
    if (ctx.currentTime < currentTake.t0 - 0.45) return;
    currentTake.notes.push({midi, velocity: velocity || 90, t: ctx.currentTime, end: null});
  }
  function recordLiveOff(midi){
    if (!takeActive || !currentTake || !ctx) return;
    for (let i = currentTake.notes.length - 1; i >= 0; i--) {
      const n = currentTake.notes[i];
      if (n.midi === midi && n.end == null) { n.end = ctx.currentTime; break; }
    }
  }

  function startLiveVoice(midi, velocity){
    if (!ctx) { ensureAudio(); if (!ctx) return null; }
    if (ctx.state === "suspended") ctx.resume();
    const f = 440 * Math.pow(2, (midi - 69) / 12);
    const t = ctx.currentTime + 0.003;
    const v = Math.max(1, Math.min(127, velocity || 90));
    const peak = 0.048 + 0.115 * Math.pow(v / 127, 1.55);
    const smp = pianoSampleFor(midi);
    if (smp) {
      const env = ctx.createGain();
      env.connect(master);
      if (reverb) {
        const send = ctx.createGain(); send.gain.value = 0.22;
        env.connect(send); send.connect(reverb);
      }
      env.gain.setValueAtTime(0.0001, t);
      env.gain.linearRampToValueAtTime(peak, t + 0.008);
      const src = ctx.createBufferSource();
      src.buffer = smp.buffer;
      src.playbackRate.value = smp.rate;
      src.connect(env);
      src.start(t);
      const voice = { released: false, midi, started: t, env, oscs: [src] };
      voice.release = function(at){
        if (voice.released) return;
        voice.released = true;
        const r = Math.max(at || ctx.currentTime, ctx.currentTime);
        if (env.gain.cancelAndHoldAtTime) env.gain.cancelAndHoldAtTime(r);
        else env.gain.cancelScheduledValues(r);
        env.gain.setTargetAtTime(0.0001, r, 0.085);
        try { src.stop(r + 0.65); } catch (err) {}
        setTimeout(() => { try { env.disconnect(); } catch (err) {} }, Math.max(0, (r - ctx.currentTime + 0.95)) * 1000);
      };
      return voice;
    }
    const env = ctx.createGain();
    env.connect(master);
    if (reverb) {
      const send = ctx.createGain(); send.gain.value = 0.22;
      env.connect(send); send.connect(reverb);
    }
    env.gain.setValueAtTime(0.0001, t);
    env.gain.exponentialRampToValueAtTime(peak, t + 0.01);
    env.gain.setTargetAtTime(peak * 0.58, t + 0.06, 0.4);
    env.gain.setTargetAtTime(peak * 0.22, t + 0.8, 1.6);

    const lowpass = ctx.createBiquadFilter();
    lowpass.type = "lowpass";
    lowpass.frequency.value = Math.min(5400, 2700 + f * 0.9);
    lowpass.Q.value = 0.55;
    lowpass.connect(env);
    const oscs = [];
    for (const [mult, type, level] of [[1, "triangle", 1], [2, "sine", 0.21], [3, "sine", 0.045]]) {
      const o = ctx.createOscillator();
      o.type = type; o.frequency.setValueAtTime(f * mult, t);
      const g = ctx.createGain(); g.gain.value = level;
      o.connect(g); g.connect(lowpass);
      o.start(t); oscs.push(o);
    }
    const voice = { released: false, midi, started: t, env, oscs };
    voice.release = function(at){
      if (voice.released) return;
      voice.released = true;
      const r = Math.max(at || ctx.currentTime, ctx.currentTime);
      if (env.gain.cancelAndHoldAtTime) env.gain.cancelAndHoldAtTime(r);
      else env.gain.cancelScheduledValues(r);
      env.gain.setTargetAtTime(0.0001, r, 0.085);
      for (const o of oscs) { try { o.stop(r + 0.9); } catch (err) {} }
      setTimeout(() => { try { env.disconnect(); } catch (err) {} }, Math.max(0, (r - ctx.currentTime + 1.3)) * 1000);
    };
    return voice;
  }

  function liveNoteOn(midi, velocity = 90){
    if (ctx && ctx.state === "suspended") ctx.resume();
    liveKeyDown.add(midi);
    recordLiveOn(midi, velocity);
    const el = keyByMidi.get(midi); if (el) el.classList.add("live");
    if (midiLive) {
      const old = liveVoices.get(midi);
      if (old) old.release();
      const voice = startLiveVoice(midi, velocity);
      if (voice) liveVoices.set(midi, voice);
    }
    if (ctx && ctx.state === "running" && midiInput) renderConnectedStatus();
    const ml = $("#midiLive");
    if (ml) {
      ml.textContent = midiName(midi) + " · 力度 " + Math.round(velocity);
      ml.classList.remove("idle");
    }
    midiDotSet("live");
    clearTimeout(midiNoteTimer);
    midiNoteTimer = setTimeout(() => {
      if (liveKeyDown.size === 0 && midiInput) {
        midiDotSet("on");
        midiIdleLive();
      }
    }, 1300);
  }

  function liveNoteOff(midi){
    liveKeyDown.delete(midi);
    recordLiveOff(midi);
    const el = keyByMidi.get(midi); if (el) el.classList.remove("live");
    const voice = liveVoices.get(midi);
    if (voice) {
      liveVoices.delete(midi);
      if (midiSustain) sustainedVoices.add(voice);
      else voice.release();
    }
    if (liveKeyDown.size === 0 && midiInput) {
      clearTimeout(midiNoteTimer);
      midiNoteTimer = setTimeout(() => { if (liveKeyDown.size === 0 && midiInput) { midiDotSet("on"); midiIdleLive(); } }, 500);
    }
  }

  function setMidiSustain(on){
    if (midiSustain === on) return;
    midiSustain = on;
    const p = $("#midiPedal"); if (p) p.classList.toggle("on", on);
    if (!on) {
      for (const v of sustainedVoices) v.release();
      sustainedVoices.clear();
    }
  }

  function liveAllOff(){
    if (takeActive && currentTake && ctx) {
      for (const n of currentTake.notes) if (n.end == null) n.end = ctx.currentTime;
    }
    for (const v of liveVoices.values()) v.release();
    for (const v of sustainedVoices) v.release();
    liveVoices.clear(); sustainedVoices.clear();
    liveKeyDown.forEach(m => { const el = keyByMidi.get(m); if (el) el.classList.remove("live"); });
    liveKeyDown.clear();
    midiSustain = false;
    const p = $("#midiPedal"); if (p) p.classList.remove("on");
  }

  function handleMidiMessage(e){
    const data = e.data; if (!data || data.length < 2) return;
    const status = data[0] & 0xF0, d1 = data[1], d2 = data.length > 2 ? data[2] : 0;
    if (status === 0x90 && d2 > 0) {
      liveNoteOn(d1, d2);
    } else if (status === 0x80 || (status === 0x90 && d2 === 0)) {
      liveNoteOff(d1);
    } else if (status === 0xB0) {
      if (d1 === 64) setMidiSustain(d2 >= 64);
      else if (d1 === 120 || d1 === 123) liveAllOff();
      else if (d1 === 121) { setMidiSustain(false); liveAllOff(); }
    }
  }

  function attachMidiInput(input){
    for (const x of midiInputs) if (x !== input) x.onmidimessage = null;
    if (midiInput && midiInput !== input) midiInput.onmidimessage = null;
    midiInput = input; midiKnownId = input.id;
    input.onmidimessage = handleMidiMessage;
    try { input.open(); } catch (err) {}
    try {
      localStorage.setItem(MIDI_DEVICE_KEY, input.id);
      localStorage.setItem(MIDI_ENABLED_KEY, "1");
    } catch (err) {}
    renderConnectedStatus();
    midiDotSet("on");
    midiIdleLive();
    setMidiSustain(false);
  }

  function renderConnectedStatus(){
    if (!midiInput) return;
    const name = escHtml(midiInput.name || "MIDI 键盘");
    if (ctx && ctx.state === "running") {
      midiStatusSet("<b>" + name + "</b> 已连接。现在直接弹键就会响，力度也会跟着变。");
    } else {
      midiStatusSet("<b>" + name + "</b> 已连接。点一下页面启用声音，再直接弹键就会响。");
    }
  }

  function refreshMidiInputs(announce){
    if (!midiAccess) return;
    const connected = [];
    midiAccess.inputs.forEach(input => { if (input.state === "connected") connected.push(input); });
    connected.sort((a, b) => (a.name || "").localeCompare(b.name || ""));
    midiInputs = connected;
    const sel = $("#midiSelect");
    if (!sel) return;
    sel.innerHTML = "";
    if (!midiInputs.length) {
      midiInput = null; midiKnownId = null; sel.disabled = true;
      const o = document.createElement("option"); o.textContent = "没有发现 MIDI 输入"; sel.appendChild(o);
      midiDotSet("");
      midiStatusSet("已获得 MIDI 权限，但没发现输入设备。确认键盘 USB 线插紧、键盘已经开机，再点「连接 MIDI 键盘」。");
      liveAllOff();
      return;
    }
    for (const input of midiInputs) {
      const o = document.createElement("option");
      o.value = input.id;
      o.textContent = (input.name || "MIDI 键盘") + (input.manufacturer ? " · " + input.manufacturer : "");
      sel.appendChild(o);
    }
    sel.disabled = false;
    let saved = null; try { saved = localStorage.getItem(MIDI_DEVICE_KEY); } catch (err) {}
    const target = midiInputs.find(x => x.id === midiKnownId)
                || midiInputs.find(x => x.id === saved)
                || midiInputs[0];
    sel.value = target.id;
    attachMidiInput(target);
    if (announce) toast("找到 MIDI 键盘：" + (target.name || "输入设备"));
  }

  async function connectMidi(auto){
    if (!navigator.requestMIDIAccess) {
      midiStatusSet("这个浏览器不支持 Web MIDI。请用 Chrome 或 Edge 打开本页（Safari 较新版本也可以）。");
      return;
    }
    if (!auto) ensureAudio();  // called directly inside the click gesture
    midiDotSet("");
    if (!midiAccess) midiStatusSet(auto ? "正在恢复 MIDI 键盘…" : "正在请求访问 MIDI 设备…");
    try {
      if (!midiAccess) {
        midiAccess = await navigator.requestMIDIAccess({sysex: false});
        midiAccess.onstatechange = () => { refreshMidiInputs(false); };
      }
      if (!auto) ensureAudio();
      try { localStorage.setItem(MIDI_ENABLED_KEY, "1"); } catch (err) {}
      refreshMidiInputs(!auto);
      if (!auto && ctx && ctx.state === "suspended") ctx.resume();
    } catch (err) {
      midiDotSet("");
      const denied = err && (err.name === "NotAllowedError" || /denied|permission/i.test(String(err)));
      midiStatusSet(denied
        ? "MIDI 权限被拒绝了。点地址栏左侧的锁 / 站点设置，把「MIDI 设备」改为允许，再点一次连接。"
        : "连接 MIDI 失败：" + escHtml(err && err.message ? err.message : String(err)));
    }
  }

  $("#midiConnect").addEventListener("click", () => connectMidi(false));
  $("#midiSelect").addEventListener("change", e => {
    const target = midiInputs.find(x => x.id === e.target.value);
    if (target) attachMidiInput(target);
  });
  $("#liveSound").addEventListener("change", e => {
    midiLive = e.target.checked;
    if (midiLive) ensureAudio(); else liveAllOff();
  });
  document.addEventListener("visibilitychange", () => { if (document.hidden) liveAllOff(); });
  document.addEventListener("pointerdown", () => {
    if (midiInput) { ensureAudio(); if (ctx && ctx.state === "running") renderConnectedStatus(); }
  }, {passive: true});

  // restore a previously-approved keyboard after a reload (if the browser still allows it)
  try {
    if (localStorage.getItem(MIDI_ENABLED_KEY) === "1" && navigator.requestMIDIAccess) {
      setTimeout(() => connectMidi(true), 250);
    }
  } catch (err) {}

  function playClick(when, accent = false, dest = null){
    if (!ctx) return;
    const t = Math.max(when, ctx.currentTime + 0.003);
    const o = ctx.createOscillator(); o.type = "sine";
    o.frequency.setValueAtTime(accent ? 1320 : 880, t);
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(accent ? 0.085 : 0.045, t + 0.004);
    g.gain.exponentialRampToValueAtTime(0.0001, t + 0.065);
    o.connect(g); g.connect(dest || master);
    o.start(t); o.stop(t + 0.09);
  }

  function scheduleClicks(startT, beats, spb, accentFirst = true, dest = null){
    for (let k = 0; k < beats; k++) playClick(startT + k * spb, accentFirst && k === 0, dest);
  }

  // ---------- transport ----------
  function schedulePass(t0, tok){
    if (tok !== token) return;
    const g = ctx.createGain(); g.gain.value = 1; g.connect(master); passGains.push(g);
    // per-pass reverb: muting the pass bus also kills the reverb tail
    if (reverb && reverb.buffer) {
      const rv = ctx.createConvolver(); rv.buffer = reverb.buffer;
      const rw = ctx.createGain(); rw.gain.value = 0.25 * 0.22;
      g.connect(rv); rv.connect(rw); rw.connect(master);
      passRevs.push(rv); passWets.push(rw);
    }
    const spb = passSpb;
    for (const ev of ALL) {
      if (ev.abs < passStart || ev.abs >= passEnd) continue;
      if (takeActive && state.hand === "both") continue;
      if (state.hand !== "both" && state.hand !== ev.h) continue;
      const when = t0 + (ev.abs - passStart) * spb;
      playTone(pitched(ev.m), when, ev.d * spb, ev.h, g, 1, false);
    }
    if (state.metro || takeActive) {
      const mg = ctx.createGain(); mg.gain.value = 1; mg.connect(clickBus || master); passGains.push(mg);
      for (let b = 0; b < passBeats; b++) playClick(t0 + b * spb, b % 4 === 0, mg);
    }
    if (state.loop && !takeActive) {
      const next = t0 + passDur;
      const wait = Math.max(0, (next - ctx.currentTime - 0.04) * 1000);
      passTimers.push(setTimeout(() => schedulePass(next, tok), wait));
    }
  }

  function startPlayback(){
    const ac = ensureAudio(); if (!ac) return;
    if (replayState) stopReplay();
    if (!pianoBuffers && !pianoLoadDone) {
      if (!waitingForPiano) {
        waitingForPiano = true;
        toast("正在载入钢琴音色…");
        (pianoLoadPromise || loadPianoSamples()).then(() => {
          waitingForPiano = false;
          if (!state.playing) startPlayback();
        });
      }
      return;
    }
    token += 1;
    const myToken = token;
    isPlaying = true; state.playing = true;
    passTimers.forEach(clearTimeout); passTimers = [];
    // fade & detach any previous passes
    graceMutePasses();
    passSpb = 60 / state.bpm;
    passStart = state.start * 4; passEnd = state.end * 4;
    passBeats = passEnd - passStart; passDur = passBeats * passSpb;
    if (takeActive && currentTake) {
      currentTake.notes = [];
      currentTake.hand = userHandForTake();
      currentTake.shift = keyShift();
      currentTake.bpm = state.bpm;
      currentTake.spb = passSpb;
      currentTake.start = state.start; currentTake.end = state.end;
      currentTake.totalBeats = passBeats;
    }
    const now = ac.currentTime;
    const lead = 0.16;
    if (state.count) {
      const cg = ctx.createGain(); cg.gain.value = 1; cg.connect(clickBus || master); passGains.push(cg);
      scheduleClicks(now + lead, 4, passSpb, true, cg);
      passT0 = now + lead + 4 * passSpb + 0.04;
    } else {
      passT0 = now + lead;
    }
    schedulePass(passT0, myToken);
    if (takeActive && currentTake) { currentTake.t0 = passT0; currentTake.t1 = passT0 + passDur; updateRecordUI(); }
    if (!state.loop || takeActive) {
      passTimers.push(setTimeout(() => { if (token === myToken) stopPlayback(true); }, (passT0 - now + passDur + 0.28) * 1000));
    }
    updatePlayButton(true);
    cancelAnimationFrame(rafId);
    rafId = requestAnimationFrame(tick);
  }

  function stopPlayback(auto){
    token += 1;
    isPlaying = false; state.playing = false;
    clearTimeout(tempoCommit);
    passTimers.forEach(clearTimeout); passTimers = [];
    graceMutePasses();
    updatePlayButton(false);
    cancelAnimationFrame(rafId);
    showIdle(state.start);
    if (takeActive && currentTake) completeTake(auto);
  }
  function stopEverythingSilently(){ if (isPlaying) { token++; isPlaying=false; state.playing=false; passTimers.forEach(clearTimeout); passTimers=[]; graceMutePasses(); updatePlayButton(false); cancelAnimationFrame(rafId); } }
  function graceMutePasses(){
    if (!ctx) { passGains = []; return; }
    const now = ctx.currentTime;
    for (const g of passGains) {
      try { g.gain.cancelScheduledValues(now); g.gain.setTargetAtTime(0.0001, now, 0.025); } catch (err) {}
      setTimeout(() => { try { g.disconnect(); } catch (err) {} }, 260);
    }
    passGains = [];
    for (const w of passWets) {
      try { w.gain.cancelScheduledValues(now); w.gain.setTargetAtTime(0.0001, now, 0.02); } catch (err) {}
      setTimeout(() => { try { w.disconnect(); } catch (err) {} }, 260);
    }
    passWets = [];
    passRevs.forEach(rv => setTimeout(() => { try { rv.disconnect(); } catch (err) {} }, 300));
    passRevs = [];
  }
  function updatePlayButton(on){
    const b = $("#playBtn");
    b.textContent = on ? "■ 停止" : "▶ 播放";
    b.setAttribute("aria-pressed", on ? "true" : "false");
  }
  $("#playBtn").addEventListener("click", () => { if (isPlaying) stopPlayback(); else startPlayback(); });

  // ---------- recording, replay and scoring ----------
  function takeHandName(h){ return h === "both" ? "双手" : h === "R" ? "右手" : "左手"; }
  function userHandForTake(){ return state.hand === "both" ? "both" : state.hand === "R" ? "L" : "R"; }
  function takeScopeLine(take){
    const a = take.start + 1, b = take.end;
    const range = a === b ? `第 ${a} 小节` : `第 ${a}–${b} 小节`;
    if (take.hand === "both") return `${range} · 你弹双手 · 无伴奏`;
    return `${range} · 你弹${takeHandName(take.hand)} · 程序弹${take.hand === "L" ? "右手" : "左手"}`;
  }
  function expectedForTake(take){
    const base = take.start * 4, end = take.end * 4;
    return ALL.filter(ev => ev.abs >= base && ev.abs < end && (take.hand === "both" || ev.h === take.hand))
      .sort((a, b) => a.abs - b.abs || a.m - b.m)
      .map(ev => ({
        midi: ev.m + take.shift, beat: ev.abs - base, hand: ev.h,
        bar: Math.floor(ev.abs / 4) + 1,
        name: pretty(midiNoteName(ev.m + take.shift))
      }));
  }
  function fmtBeatInBar(beat){
    const n = 1 + (((beat % 4) + 4) % 4);
    return Number.isInteger(+n.toFixed(2)) ? String(Math.round(n)) : n.toFixed(2).replace(/0+$/, "").replace(/\.$/, "");
  }
  function scoreTake(take){
    const coveredBeats = Math.max(0, Math.min(take.totalBeats, (take.endClock - take.t0) / take.spb));
    const full = coveredBeats >= take.totalBeats - 0.25;
    const expected = expectedForTake(take).filter(e => full || e.beat <= coveredBeats + 0.3);
    const recorded = take.notes.map((n, i) => ({...n, i, beat: (n.t - take.t0) / take.spb}))
      .filter(n => n.beat >= -0.75 && n.beat <= coveredBeats + 0.75);
    const pairs = [];
    for (let i = 0; i < expected.length; i++) {
      for (let j = 0; j < recorded.length; j++) {
        if (expected[i].midi !== recorded[j].midi) continue;
        const d = Math.abs(recorded[j].beat - expected[i].beat);
        if (d <= 0.55) pairs.push([d, i, j]);
      }
    }
    pairs.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const usedE = new Uint8Array(expected.length), usedR = new Uint8Array(recorded.length);
    for (const [, i, j] of pairs) {
      if (usedE[i] || usedR[j]) continue;
      usedE[i] = 1; usedR[j] = 1;
      expected[i].err = recorded[j].beat - expected[i].beat;
    }
    let matched = 0, errs = [];
    expected.forEach(e => { if (e.err !== undefined) { matched++; errs.push(Math.abs(e.err)); } });
    const extras = [];
    recorded.forEach((r, j) => { if (!usedR[j]) extras.push(r); });
    const meanAbs = errs.length ? errs.reduce((a, b) => a + b, 0) / errs.length : 0;
    const rhythmScore = errs.length ? Math.max(0, Math.round(100 * (1 - Math.min(1, meanAbs / 0.5)))) : 0;
    const accuracy = expected.length ? matched / expected.length : 0;
    const penalty = Math.min(20, extras.length * 5);
    let score = expected.length ? Math.round(0.65 * accuracy * 100 + 0.35 * rhythmScore - penalty) : 0;
    score = Math.max(0, Math.min(100, score));
    let grade;
    if (score >= 90) grade = "很稳，几乎就是原曲的呼吸了。";
    else if (score >= 80) grade = "不错，句子已经站住了。";
    else if (score >= 65) grade = "能听出旋律，接缝还可以再顺一点。";
    else if (score >= 45) grade = "先慢一点，把漏掉的音找回来。";
    else grade = "别急：选更短的两小节，先对音再对拍。";
    const misses = [], timeIssues = [], extraIssues = [];
    for (const e of expected) {
      const where = `第 ${e.bar} 小节 · 第 ${fmtBeatInBar(e.beat)} 拍`;
      if (e.err === undefined) misses.push({kind: "miss", text: `漏音 · ${where} · 应弹 ${e.name}`});
      else if (Math.abs(e.err) > 0.2) timeIssues.push({kind: "time", text: `${e.err > 0 ? "晚了" : "早了"} ${Math.abs(e.err).toFixed(2)} 拍 · ${where} · ${e.name}`});
    }
    for (const r of extras) {
      const absBeat = take.start * 4 + r.beat;
      const bar = Math.floor(absBeat / 4) + 1;
      const where = absBeat < take.start * 4 - 1e-6 ? "起拍前" : `第 ${bar} 小节 · 第 ${fmtBeatInBar(absBeat)} 拍`;
      extraIssues.push({kind: "extra", text: `多弹 / 错音 · ${where} · ${pretty(midiNoteName(r.midi))}`});
    }
    let issues = [...misses, ...timeIssues, ...extraIssues];
    const totalIssues = issues.length;
    if (issues.length > 7) issues = issues.slice(0, 7).concat([{kind: "more", text: `还有 ${totalIssues - 7} 处，先抓前几个就好。`}]);
    if (!totalIssues) issues = [{kind: "good", text: "这一遍没有漏音、错音或明显抢拍 / 拖拍。"}];
    const scope = takeScopeLine(take) + ` · ${take.bpm} BPM` + (full ? "" : ` · 提前结束，只评了已弹到的部分`);
    return {score, grade, scope, matched, total: expected.length, extras: extras.length, missed: expected.length - matched,
            rhythmScore, meanAbs, accuracy, full, extraCount: extras.length, issues};
  }

  function showScoreDialog(sc){
    if (!sc) return;
    $("#scoreScope").textContent = sc.scope;
    $("#scoreNum").textContent = String(sc.score);
    $("#scoreGrade").textContent = sc.grade + (sc.matched ? `（平均偏差 ${sc.meanAbs.toFixed(2)} 拍）` : "");
    $("#scoreHit").textContent = `${sc.matched} / ${sc.total}（${Math.round(sc.accuracy * 100)}%）`;
    $("#scoreRhythm").textContent = `${sc.rhythmScore} 分`;
    $("#scoreExtra").textContent = String(sc.extras);
    const ul = $("#scoreList");
    ul.innerHTML = "";
    sc.issues.forEach(it => {
      const li = document.createElement("li");
      li.className = "score-issue " + it.kind;
      li.textContent = it.text;
      ul.appendChild(li);
    });
    const dlg = $("#scoreDialog");
    if (!dlg.open) dlg.showModal();
  }

  function updateRecordUI(){
    const rb = $("#recordBtn"), rp = $("#replayBtn"), so = $("#scoreOpen");
    if (rb) { rb.textContent = takeActive ? "■ 结束录制" : "● 录一遍"; rb.setAttribute("aria-pressed", takeActive ? "true" : "false"); }
    if (rp) { rp.disabled = takeActive || !lastTake || !lastTake.notes.length; rp.textContent = replayState ? "■ 停止回放" : "▶ 回放录音"; }
    if (so) { so.hidden = takeActive || !lastScore; if (lastScore) so.textContent = `上次 ${lastScore.score} 分`; }
    document.body.classList.toggle("recording-take", takeActive);
    if (takeActive && currentTake) $("#recState").textContent = `● 录制中：${takeScopeLine(currentTake)} · 弹完这一遍自动停`;
    else if (replayState) $("#recState").textContent = "▶ 正在回放上一遍…";
    else if (lastScore) $("#recState").textContent = `上一遍 ${lastScore.score} 分 · 点「上次 ${lastScore.score} 分」看评语`;
    else $("#recState").textContent = "按「录一遍」，弹完这一遍就自动打分（请用 MIDI 键盘弹）";
  }

  function startRecording(){
    if (takeActive) return;
    if (!pianoLoadDone) {
      toast("钢琴音色还在载入，稍等一秒再录。");
      loadPianoSamples();
      return;
    }
    if (replayState) stopReplay();
    if (isPlaying) stopPlayback();
    currentTake = {notes: [], hand: userHandForTake(), shift: keyShift(), bpm: state.bpm,
                   start: state.start, end: state.end, totalBeats: (state.end - state.start) * 4, t0: 0, t1: 0};
    if (!expectedForTake(currentTake).length) {
      toast(currentTake.hand === "both" ? "这一段没有音符，先换一段吧。" : `这一段${takeHandName(currentTake.hand)}没有音符，换手或换段吧。`);
      currentTake = null; return;
    }
    takeActive = true;
    startPlayback();
    if (!isPlaying) { takeActive = false; currentTake = null; updateRecordUI(); return; }
    updateRecordUI();
    toast(`开始录制：${takeScopeLine(currentTake)}。${state.count ? "4 拍预备后" : ""}开始，弹完这一遍自动停。`);
  }

  function completeTake(auto){
    const t = currentTake;
    if (!t) { takeActive = false; updateRecordUI(); return; }
    takeActive = false; currentTake = null;
    const endClock = ctx ? ctx.currentTime : t.t1;
    t.endClock = endClock;
    for (const n of t.notes) if (n.end == null) n.end = Math.min(endClock, n.t + 0.35);
    lastTake = t;
    lastScore = scoreTake(t);
    updateRecordUI();
    showScoreDialog(lastScore);
  }

  function startReplay(){
    if (takeActive) { toast("正在录制，先点■结束录制。"); return; }
    if (!lastTake || !lastTake.notes.length) { toast("还没有可回放的录音。"); return; }
    if (isPlaying) stopPlayback();
    if (replayState) stopReplay();
    const ac = ensureAudio(); if (!ac) return;
    const g = ac.createGain(); g.gain.value = 1; g.connect(master); passGains.push(g);
    if (reverb && reverb.buffer) {
      const rv = ac.createConvolver(); rv.buffer = reverb.buffer;
      const rw = ac.createGain(); rw.gain.value = 0.25 * 0.22;
      g.connect(rv); rv.connect(rw); rw.connect(master);
      passRevs.push(rv); passWets.push(rw);
    }
    const startAt = ac.currentTime + 0.12;
    const base = lastTake.t0;
    let maxDur = 0;
    for (const n of lastTake.notes) {
      const rel = Math.max(0, n.t - base);
      const rawDur = (n.end == null ? n.t + 0.25 : n.end) - n.t;
      const dur = Math.max(0.06, Math.min(2.75, rawDur));
      const vel = Math.max(1, Math.min(127, n.velocity || 90));
      const vol = Math.max(0.35, Math.min(1.55, (0.048 + 0.115 * Math.pow(vel / 127, 1.55)) / 0.105));
      playTone(n.midi, startAt + rel, dur, "R", g, vol, false);
      maxDur = Math.max(maxDur, rel + dur);
    }
    replayState = {g, startAt, base, notes: lastTake.notes};
    replayState.timer = setTimeout(() => { stopReplay(); }, (maxDur + 0.45) * 1000 + 120);
    updateRecordUI();
  }

  function stopReplay(){
    if (!replayState) return;
    clearTimeout(replayState.timer);
    replayState = null;
    graceMutePasses();
    updateRecordUI();
  }

  $("#recordBtn").addEventListener("click", () => {
    if (takeActive) { stopPlayback(); return; }
    if (replayState) stopReplay();
    startRecording();
  });
  $("#replayBtn").addEventListener("click", () => {
    if (replayState) stopReplay(); else startReplay();
  });
  $("#scoreOpen").addEventListener("click", () => { if (lastScore) showScoreDialog(lastScore); });
  $("#scoreClose").addEventListener("click", () => $("#scoreDialog").close());
  $("#scoreCloseX").addEventListener("click", () => $("#scoreDialog").close());
  $("#scoreReplay").addEventListener("click", () => { $("#scoreDialog").close(); startReplay(); });
  $("#scoreAgain").addEventListener("click", () => { $("#scoreDialog").close(); startRecording(); });
  updateRecordUI();


  // ---------- UI tick ----------
  function tick(){
    if (!isPlaying) return;
    const now = ctx.currentTime;
    if (now < passT0) {
      const left = Math.ceil((passT0 - now) / passSpb);
      showCountIn(Math.max(1, left));
    } else {
      const rel = now - passT0;
      const looping = state.loop && !takeActive;
      if (!looping && rel > passDur + 0.06) { stopPlayback(true); return; }
      const inLoop = looping ? (rel % passDur) : Math.min(rel, passDur - 0.0001);
      const beat = passStart + inLoop / passSpb;
      displayBeat(beat);
    }
    rafId = requestAnimationFrame(tick);
  }

  function showCountIn(n){
    $("#soundNow").textContent = n >= 1 && n <= 4 ? "预备 " + n : "预备";
    $$("#beatDots i").forEach(i => i.classList.remove("on"));
    hideNowScorePlayhead();
    // idle range start is shown, no active keys
    highlightActive([]);
  }

  function activeAt(beat) {
    const out = [];
    for (const ev of ALL) {
      if (ev.abs < passStart || ev.abs >= passEnd) continue;
      if (beat + 0.016 >= ev.abs && beat < ev.abs + ev.d - 0.024) out.push(ev);
    }
    return out;
  }

  function displayBeat(beat){
    let bi = Math.floor(beat / 4 + 1e-6);
    if (bi < 0) bi = 0; if (bi >= BARS.length) bi = BARS.length - 1;
    if (bi !== lastVisualBar) {
      lastVisualBar = bi;
      $("#nowNo").textContent = String(bi + 1).padStart(2, "0");
      $("#nowLabel").textContent = BARS[bi].section;
      $("#nowChords").textContent = chordsFor(bi).join(" → ");
      $("#nowTip").textContent = tipFor(bi);
      updateNowScore(bi);
      $$(".bar-btn").forEach(x => x.classList.toggle("current", +x.dataset.i === bi));
    }
    const inBar = Math.max(0, Math.min(3, Math.floor(beat - bi * 4)));
    $$("#beatDots i").forEach((x, i) => x.classList.toggle("on", i === inBar));
    moveNowScorePlayhead(beat - bi * 4);
    const act = activeAt(beat);
    highlightActive(act);
    if (act.length) {
      const r = act.filter(e => e.h === "R").map(e => midiNoteName(pitched(e.m))).filter((v,i,a)=>a.indexOf(v)===i);
      const l = act.filter(e => e.h === "L").map(e => midiNoteName(pitched(e.m))).filter((v,i,a)=>a.indexOf(v)===i);
      const s = [r.length ? "右 " + r.join(" ") : "", l.length ? "左 " + l.join(" ") : ""].filter(Boolean).join("  ·  ");
      const el = $("#soundNow");
      el.textContent = s;
      el.className = "sound " + (r.length ? "rh" : "lh");
    } else {
      $("#soundNow").textContent = "—";
      $("#soundNow").className = "sound";
    }
  }

  let currentActiveMidis = [];
  function highlightActive(evs){
    const map = new Map();
    for (const e of evs) {
      const m = pitched(e.m);
      const prior = map.get(m);
      if (!prior || e.h === "R") map.set(m, e);
    }
    const keySig = Array.from(map.entries()).map(([m,e]) => m + e.h + (e.f||0)).sort().join("|");
    if (keySig === lastActiveKey) return;
    lastActiveKey = keySig;
    for (const el of keyByMidi.values()) {
      el.classList.remove("active-r", "active-l");
      const f = el.querySelector(".finger"); if (f) f.textContent = "";
    }
    for (const [m, e] of map) {
      const el = keyByMidi.get(m); if (!el) continue;
      el.classList.add(e.h === "R" ? "active-r" : "active-l");
      const f = el.querySelector(".finger"); if (f && e.f) f.textContent = String(e.f);
    }
    currentActiveMidis = Array.from(map.keys());
  }

  function currentIdleBar(){ return isPlaying && lastVisualBar >= 0 ? lastVisualBar : state.start; }
  function showIdle(i){
    i = Math.max(state.start, Math.min(state.end - 1, i));
    lastVisualBar = -1; lastActiveKey = null;
    displayIdle(i);
  }
  function displayIdle(i){
    lastVisualBar = i;
    $("#nowNo").textContent = String(i + 1).padStart(2, "0");
    $("#nowLabel").textContent = BARS[i].section;
    $("#nowChords").textContent = chordsFor(i).join(" → ");
    $("#nowTip").textContent = tipFor(i);
    updateNowScore(i);
    hideNowScorePlayhead();
    $$("#beatDots i").forEach(x => x.classList.remove("on"));
    $$(".bar-btn").forEach(x => x.classList.toggle("current", +x.dataset.i === i));
    highlightActive([]);
    $("#soundNow").textContent = "—"; $("#soundNow").className = "sound";
  }

  // Space bar toggles playback
  document.addEventListener("keydown", e => {
    if (e.code === "Space" && !e.repeat) {
      const t = e.target;
      if (t && (/^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
      if ($("#scoreDialog").open) return;
      e.preventDefault(); if (isPlaying) stopPlayback(); else startPlayback();
    }
  });

  // ---------- 7 day plan (tabbed to-do, per project) ----------
  function planStoreKey(){ return "slowpractice-plan-v1:" + project.id; }
  function emptyPlan(){ return project.plan.map(() => [false, false]); }
  function loadPlan(){
    const n = project.plan.length;
    function parse(raw){
      if (Array.isArray(raw) && raw.length === n) {
        if (raw.every(v => typeof v === "boolean")) return raw.map(v => [!!v, !!v]);
        if (raw.every(v => Array.isArray(v))) return raw.map(v => [!!v[0], !!v[1]]);
      }
      return null;
    }
    try {
      const raw = JSON.parse(localStorage.getItem(planStoreKey()) || "null");
      const got = parse(raw); if (got) return got;
      if (project.id === "summer") {
        const old = parse(JSON.parse(localStorage.getItem("summer-practice-plan-v1") || "null"));
        if (old) return old;
      }
    } catch (err) {}
    return emptyPlan();
  }
  let planData = [];
  function savePlan(){ try { localStorage.setItem(planStoreKey(), JSON.stringify(planData)); } catch (err) {} }
  function planDayDone(i){ return !!(planData[i] && planData[i][0] && planData[i][1]); }
  function refreshPlan(){
    $$(".todo-check").forEach(c => {
      const d = +c.dataset.day, t = +c.dataset.task;
      c.checked = !!(planData[d] && planData[d][t]);
    });
    $$(".day-tab").forEach((tab, i) => tab.classList.toggle("done", planDayDone(i)));
    const doneDays = planData.filter((_, i) => planDayDone(i)).length;
    $("#planCount").textContent = doneDays;
    $("#planBar").style.width = (doneDays / Math.max(1, planData.length) * 100) + "%";
    $("#planTotal").textContent = "/ " + project.plan.length + " 天";
  }
  function selectPlanDay(i){
    const tabs = $$(".day-tab");
    if (!tabs.length) return;
    i = Math.max(0, Math.min(tabs.length - 1, i));
    tabs.forEach((tab, k) => {
      const on = k === i;
      tab.setAttribute("aria-selected", on ? "true" : "false");
      tab.tabIndex = on ? 0 : -1;
    });
    $$(".day-panel").forEach((p, k) => { p.hidden = k !== i; });
  }
  function buildPlanDOM(){
    const tabsHost = $("#planTabs"), panelsHost = $("#planPanels");
    tabsHost.innerHTML = ""; panelsHost.innerHTML = "";
    project.plan.forEach((d, i) => {
      const tab = document.createElement("button");
      tab.className = "day-tab"; tab.type = "button"; tab.setAttribute("role", "tab");
      tab.id = "dayTab" + i; tab.setAttribute("aria-controls", "dayPanel" + i);
      tab.setAttribute("aria-selected", i === 0 ? "true" : "false");
      tab.tabIndex = i === 0 ? 0 : -1; tab.dataset.day = String(i);
      const no = document.createElement("span"); no.className = "dt-no"; no.textContent = String(i + 1).padStart(2, "0");
      const tt = document.createElement("span"); tt.className = "dt-title"; tt.textContent = d.title || "";
      tab.append(no, tt); tabsHost.appendChild(tab);

      const panel = document.createElement("article");
      panel.className = "day-panel"; panel.id = "dayPanel" + i; panel.setAttribute("role", "tabpanel");
      panel.setAttribute("aria-labelledby", "dayTab" + i); panel.dataset.day = String(i);
      panel.hidden = i !== 0;
      const head = document.createElement("div"); head.className = "dp-head";
      const kicker = document.createElement("span"); kicker.className = "dp-kicker";
      kicker.textContent = "DAY " + String(i + 1).padStart(2, "0");
      const h3 = document.createElement("h3"); h3.textContent = d.title || "";
      const target = document.createElement("span"); target.className = "dp-target"; target.textContent = d.target || "";
      head.append(kicker, h3, target); panel.appendChild(head);
      const list = document.createElement("div"); list.className = "todo-list";
      const items = Array.isArray(d.items) ? d.items : [];
      for (let t = 0; t < 2; t++) {
        const label = document.createElement("label"); label.className = "todo-item";
        const c = document.createElement("input"); c.className = "todo-check"; c.type = "checkbox";
        c.dataset.day = String(i); c.dataset.task = String(t);
        const sp = document.createElement("span"); sp.className = "todo-text"; sp.textContent = items[t] || "";
        label.append(c, sp); list.appendChild(label);
      }
      panel.appendChild(list); panelsHost.appendChild(panel);
    });
  }
  function renderPlanForProject(){
    buildPlanDOM();
    planData = loadPlan();
    refreshPlan();
    const firstOpen = planData.findIndex((a, i) => !planDayDone(i));
    selectPlanDay(firstOpen < 0 ? 0 : firstOpen);
  }
  $("#plan").addEventListener("click", e => {
    const tab = e.target.closest(".day-tab");
    if (tab) { selectPlanDay(+tab.dataset.day); return; }
    if (e.target.closest("#planReset")) {
      planData = emptyPlan(); savePlan(); refreshPlan(); selectPlanDay(0);
      toast("打勾已清空。");
    }
  });
  $("#plan").addEventListener("change", e => {
    const c = e.target.closest(".todo-check"); if (!c) return;
    const d = +c.dataset.day, t = +c.dataset.task;
    if (!planData[d]) return;
    planData[d][t] = c.checked;
    savePlan(); refreshPlan();
    if (c.checked && planDayDone(d)) toast(`第 ${d + 1} 天完成，记下了。`);
  });
  $("#plan").addEventListener("keydown", e => {
    const tab = e.target.closest(".day-tab"); if (!tab) return;
    if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) return;
    e.preventDefault();
    const tabs = $$(".day-tab"), i = tabs.indexOf(tab);
    let j = i;
    if (e.key === "ArrowRight") j = (i + 1) % tabs.length;
    else if (e.key === "ArrowLeft") j = (i + tabs.length - 1) % tabs.length;
    else if (e.key === "Home") j = 0;
    else if (e.key === "End") j = tabs.length - 1;
    selectPlanDay(j); tabs[j].focus();
  });

  // ---------- poster ----------
  const posterFold = $("#posterFold");
  function openPosterIfLinked(){ if (location.hash === "#poster") posterFold.open = true; }
  window.addEventListener("hashchange", openPosterIfLinked);
  $$('a[href="#poster"]').forEach(a => a.addEventListener("click", () => { posterFold.open = true; }));
  openPosterIfLinked();
  $("#downloadPoster").addEventListener("click", () => {
    const ki = KEY_INFO[state.key];
    if (!ki.posterSrc) { toast("这个工程没有带当前调性的长图。"); return; }
    const img = $("#posterImg");
    const a = document.createElement("a");
    a.href = img.src; a.download = ki.posterFile || (project.id + ".png");
    document.body.appendChild(a); a.click(); a.remove();
    toast("长图开始下载（" + a.download + "）");
  });

  // Compact cockpit layout: put playing controls beside the score + keyboard.
  function arrangeCompactConsole(){
    const deck = $(".deck");
    if (!deck || $("#consoleGrid")) return;
    const grid = document.createElement("div");
    grid.className = "console-grid";
    grid.id = "consoleGrid";
    const main = document.createElement("div");
    main.className = "practice-main";
    const side = document.createElement("aside");
    side.className = "practice-side";
    side.setAttribute("aria-label", "播放与练习设置");
    const midi = $("#midiStrip");
    if (midi) grid.appendChild(midi);
    grid.appendChild(side);
    grid.appendChild(main);
    [".now-line", ".now-tip", "#nowScorePanel", ".keyboard-scroll", ".legend"]
      .forEach(sel => { const el = $(sel); if (el) main.appendChild(el); });
    [".keyrow", ".transport", ".rec-bar", ".presets", ".bar-rail", ".bar-help", ".tipbox"]
      .forEach(sel => { const el = $(sel); if (el) side.appendChild(el); });
    deck.appendChild(grid);
  }

  // ---------- multi-song project runtime ----------
  function validateProject(p){
    if (!p || typeof p !== "object") throw new Error("文件不是 JSON 工程");
    if (p.format !== "slow-practice-song") throw new Error("format 必须是 slow-practice-song");
    if (p.version !== 1) throw new Error("只支持 version 1 的工程");
    if (typeof p.id !== "string" || !p.id.trim()) throw new Error("缺少工程 id");
    if (typeof p.title !== "string" || !p.title.trim()) throw new Error("缺少曲名 title");
    if (!Array.isArray(p.keys) || !p.keys.length) throw new Error("缺少 keys 调性定义");
    const ids = [];
    p.keys.forEach((k, i) => {
      if (!k || typeof k.id !== "string" || !k.id) throw new Error("keys[" + i + "] 缺少 id");
      if (!ids.includes(k.id)) ids.push(k.id);
      if (typeof k.shift !== "number") throw new Error("keys[" + k.id + "] 缺少数字 shift");
    });
    if (!Array.isArray(p.bars) || !p.bars.length) throw new Error("缺少 bars 小节数据");
    p.bars.forEach((b, i) => {
      if (!b || !Array.isArray(b.notes)) throw new Error("bars[" + i + "] 缺少 notes");
      if (!b.chords) throw new Error("bars[" + i + "] 缺少 chords");
      ids.forEach(id => { if (!Array.isArray(b.chords[id])) throw new Error("bars[" + i + "].chords." + id + " 必须是数组"); });
      b.notes.forEach((n, j) => {
        if (!n || !Number.isFinite(n.m) || !Number.isFinite(n.b) || !Number.isFinite(n.d) || (n.h !== "R" && n.h !== "L")) {
          throw new Error("bars[" + i + "].notes[" + j + "] 需要 m,b,d,h 字段");
        }
      });
    });
    if (!p.nowscore) throw new Error("缺少 nowscore 当前小节谱图");
    ids.forEach(id => {
      if (!Array.isArray(p.nowscore[id]) || p.nowscore[id].length !== p.bars.length) {
        throw new Error("nowscore." + id + " 的小节数量要和 bars 一致");
      }
    });
    if (!Array.isArray(p.plan)) p.plan = [];
    if (!Array.isArray(p.rangePresets) || !p.rangePresets.length) {
      p.rangePresets = [{label: "全段 1–" + p.bars.length, s: 0, e: p.bars.length}];
    }
    p.rangePresets.forEach(r => {
      if (!Number.isInteger(r.s) || !Number.isInteger(r.e) || r.s < 0 || r.e > p.bars.length || r.s >= r.e) {
        throw new Error("rangePresets 的范围不合法");
      }
    });
    if (!ids.includes(p.defaultKey)) p.defaultKey = ids[0];
    p.defaultBpm = Number(p.defaultBpm) || 60;
    p.heroSummary = p.heroSummary || (p.bars.length + " 小节");
    p.heroTitleHtml = p.heroTitleHtml || p.title;
    p.heroLede = p.heroLede || "";
    p.heroMetaHtml = p.heroMetaHtml || "";
    p.eyebrow = p.eyebrow || "ON LOOP";
    p.posterSub = p.posterSub || "上面的练习台只放声音和亮点；真正的谱面在这里。";
    p.footNote = p.footNote || "";
    p.sources = Array.isArray(p.sources) ? p.sources : [];
    p.mantra = Array.isArray(p.mantra) ? p.mantra : [];
    return p;
  }

  function applySongText(p){
    document.title = p.docTitle || (p.title + " · ON LOOP");
    $("#heroEyebrow").textContent = p.eyebrow || "";
    $("#heroTitle").innerHTML = p.heroTitleHtml || p.title;
    $("#heroLede").textContent = p.heroLede || "";
    $("#heroMeta").innerHTML = p.heroMetaHtml || "";
    $("#heroTempo").textContent = String(p.tempoBadge || "—");
    $("#heroMeter").textContent = "BPM  ·  " + (p.meter || "4 / 4");
    $("#heroSummary").textContent = p.heroSummary || "";
    $("#posterSub").textContent = p.posterSub || "";
    $("#footNote").textContent = p.footNote || "";
    const host = $("#footSources");
    host.textContent = "核对来源："; host.appendChild(document.createElement("br"));
    (p.sources || []).forEach((s, i) => {
      if (i) host.appendChild(document.createTextNode(" · "));
      const a = document.createElement("a");
      a.href = s.url; a.target = "_blank"; a.rel = "noreferrer"; a.textContent = s.label;
      host.appendChild(a);
    });
    const m = $("#map");
    m.innerHTML = "";
    (p.mantra || []).forEach(it => {
      const wrap = document.createElement("div"); wrap.className = "mantra-item";
      const no = document.createElement("span"); no.className = "mantra-no"; no.textContent = it.no || "";
      const inner = document.createElement("div");
      const h = document.createElement("h3"); h.textContent = it.title || "";
      const body = document.createElement("div"); body.innerHTML = it.bodyHtml || "";
      inner.append(h, body); wrap.append(no, inner); m.appendChild(wrap);
    });
    const hasPoster = p.keys.some(k => k.posterSrc);
    $("#poster").hidden = !hasPoster;
    const posterNav = $('.nav a[href="#poster"]'); if (posterNav) posterNav.hidden = !hasPoster;
    $("#plan").hidden = !p.plan.length;
    const planNav = $('.nav a[href="#plan"]'); if (planNav) planNav.hidden = !p.plan.length;
    if (!hasPoster && location.hash === "#poster") history.replaceState(null, "", location.pathname + location.search);
  }

  function buildSongOptions(){
    const sel = $("#songSelect"); if (!sel) return;
    sel.innerHTML = "";
    songLibrary.forEach(p => {
      const o = document.createElement("option");
      o.value = p.id;
      o.textContent = p.title + (p._imported ? " · 导入" : "");
      sel.appendChild(o);
    });
    if (project) sel.value = project.id;
  }

  function loadProject(p){
    if (!p) return;
    takeActive = false; currentTake = null;
    if (replayState) stopReplay();
    if (isPlaying) stopPlayback();
    lastTake = null; lastScore = null;
    const dlg = $("#scoreDialog"); if (dlg.open) dlg.close();
    project = p; DATA = p; BARS = p.bars; NOWSCORE = p.nowscore || {};
    ALL.length = 0;
    BARS.forEach((bar, bi) => bar.notes.forEach(n => ALL.push(Object.assign({}, n, {abs: bi * 4 + n.b, barIndex: bi}))));
    KEY_INFO = {}; POSTERS = {}; POSTER_META = {};
    p.keys.forEach(k => { KEY_INFO[k.id] = k; POSTERS[k.id] = k.posterSrc || ""; POSTER_META[k.id] = {tag:k.posterTag||"", meta:k.posterMeta||"", file:k.posterFile||""}; });
    state.hand = "both"; state.bpm = Number(p.defaultBpm) || 60;
    state.loop = true; state.metro = false; state.count = true;
    state.start = 0; state.end = BARS.length; state.playing = false;
    let savedKey = null;
    try { savedKey = localStorage.getItem("slowpractice-key-v3:" + p.id); } catch (err) {}
    state.key = (savedKey && KEY_INFO[savedKey]) ? savedKey : (KEY_INFO[p.defaultKey] ? p.defaultKey : p.keys[0].id);
    try { localStorage.setItem("slowpractice-last-song-v1", p.id); } catch (err) {}
    $("#tempo").value = String(state.bpm); $("#tempoOut").textContent = String(state.bpm);
    $("#loopCheck").checked = true; $("#metroCheck").checked = false; $("#countCheck").checked = true;
    $$("#handGroup button").forEach(b => b.setAttribute("aria-pressed", b.dataset.hand === "both" ? "true" : "false"));
    updateRecordUI();
    nowScoreSig = ""; lastVisualBar = -1; lastActiveKey = "";
    applySongText(p);
    buildKeyButtons(); buildRangeButtons(); buildBarRail(); markRangePreset();
    applyKeyUI();
    renderPlanForProject();
    buildSongOptions();
    displayIdle(0);
  }

  // imported song projects stay in this browser (IndexedDB); the built-ins stay embedded
  const IMPORT_DB_NAME = "slowpractice-imports-v1";
  function openImportDB(){
    return new Promise((resolve, reject) => {
      if (!("indexedDB" in window)) { resolve(null); return; }
      const req = indexedDB.open(IMPORT_DB_NAME, 1);
      req.onupgradeneeded = () => {
        if (!req.result.objectStoreNames.contains("songs")) req.result.createObjectStore("songs", {keyPath:"id"});
      };
      req.onerror = () => reject(req.error);
      req.onsuccess = () => resolve(req.result);
    });
  }
  async function getAllImported(){
    const db = await openImportDB(); if (!db) return [];
    return await new Promise((resolve, reject) => {
      const tx = db.transaction("songs", "readonly");
      const rq = tx.objectStore("songs").getAll();
      rq.onsuccess = () => resolve(rq.result || []);
      rq.onerror = () => reject(rq.error);
      tx.oncomplete = () => db.close();
    });
  }
  async function putImported(p){
    const db = await openImportDB(); if (!db) return;
    await new Promise((resolve, reject) => {
      const tx = db.transaction("songs", "readwrite");
      tx.objectStore("songs").put(p);
      tx.oncomplete = () => { db.close(); resolve(); };
      tx.onerror = () => reject(tx.error);
    });
  }

  async function importProjectFile(file){
    try {
      const p = validateProject(JSON.parse(await file.text()));
      p._imported = true;
      const i = songLibrary.findIndex(x => x.id === p.id);
      if (i >= 0) songLibrary[i] = p; else songLibrary.push(p);
      buildSongOptions();
      $("#songSelect").value = p.id;
      loadProject(p);
      try { await putImported(p); } catch (err) { console.warn("导入工程未能存入本地库", err); }
      toast("已导入「" + p.title + "」：已存到这台电脑的浏览器里。");
    } catch (err) {
      console.warn("工程导入失败", err);
      toast("工程导入失败：" + (err && err.message ? err.message : err));
    }
  }

  function exportProject(){
    const copy = Object.assign({}, project); delete copy._imported;
    const blob = new Blob([JSON.stringify(copy)], {type: "application/json"});
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = (project.id || "song") + ".song.json";
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
    toast("已导出当前工程（" + a.download + "）");
  }

  async function initSongLibraryUI(){
    try {
      const rows = await getAllImported();
      for (const raw of rows) {
        try {
          const p = validateProject(raw); p._imported = true;
          const i = songLibrary.findIndex(x => x.id === p.id);
          if (i >= 0) songLibrary[i] = p; else songLibrary.push(p);
        } catch (err) { console.warn("跳过无效的已存工程", err); }
      }
    } catch (err) { console.warn("读取导入曲库失败", err); }
    buildSongOptions();
    $("#songSelect").addEventListener("change", e => {
      const p = songLibrary.find(x => x.id === e.target.value);
      if (p) loadProject(p);
    });
    $("#importProjectBtn").addEventListener("click", () => $("#importProjectFile").click());
    $("#importProjectFile").addEventListener("change", e => {
      const f = e.target.files && e.target.files[0];
      e.target.value = "";
      if (f) importProjectFile(f);
    });
    $("#exportProjectBtn").addEventListener("click", exportProject);
    const requested = new URLSearchParams(location.search).get("song");
    let lastId = requested;
    if (!lastId) { try { lastId = localStorage.getItem("slowpractice-last-song-v1"); } catch (err) {} }
    loadProject(songLibrary.find(x => x.id === lastId) || songLibrary[0]);
  }

  // init
  arrangeCompactConsole();
  initSongLibraryUI();
  window.__summer = {
    state, get DATA(){ return DATA; }, get project(){ return project; }, get BARS(){ return BARS; },
    get songs(){ return songLibrary.map(p => ({id:p.id, title:p.title})); },
    loadProject, startPlayback, stopPlayback, startAudio: ensureAudio,
    liveOn: liveNoteOn, liveOff: liveNoteOff,
    pianoInfo: () => ({
      loaded: !!(pianoBuffers && pianoBuffers.size), count: pianoBuffers ? pianoBuffers.size : 0,
      loadingDone: pianoLoadDone, clickVol: state.clickVol
    }),
    recInfo: () => ({
      active: takeActive,
      t0: takeActive && currentTake ? currentTake.t0 : 0,
      hand: takeActive && currentTake ? currentTake.hand : (lastTake ? lastTake.hand : null),
      notes: takeActive && currentTake ? currentTake.notes.length : (lastTake ? lastTake.notes.length : 0),
      hasTake: !!lastTake,
      score: lastScore ? lastScore.score : null
    }),
    midiInfo: () => ({
      available: !!navigator.requestMIDIAccess,
      connected: !!midiAccess,
      inputs: midiInputs.map(x => ({name: x.name, manufacturer: x.manufacturer, id: x.id, state: x.state})),
      selected: midiInput ? midiInput.name : null,
      liveSound: midiLive, sustain: midiSustain,
      held: Array.from(liveKeyDown), sustained: sustainedVoices.size, voices: liveVoices.size,
      audioState: ctx ? ctx.state : "no-audio"
    }),
    midiMessage: handleMidiMessage
  };

  // Start decoding the piano samples immediately (the context stays suspended
  // until the first user gesture, so this does not make any sound by itself).
  ensureAudio();
  loadPianoSamples();
})();
</script>
</body>
</html>
'''


def main():
    projects = []
    for pid in ("summer", "faded", "moon", "autumn", "canon", "wedding"):
        pp = OUT / "projects" / f"{pid}.song.json"
        if not pp.exists():
            raise SystemExit(f"missing {pp}; run `python3 make_projects.py` first")
        projects.append(json.loads(pp.read_text(encoding="utf-8")))
    library_json = json.dumps(projects, ensure_ascii=False).replace("</", "<\\/")
    piano_json = (OUT / "piano-samples.json").read_text(encoding="utf-8").replace("</", "<\\/")
    html = HTML.replace("__SONG_LIBRARY__", library_json).replace("__PIANO__", piano_json)
    path = OUT / "index.html"
    path.write_text(html, encoding="utf-8")
    # The first local releases used summer-practice.html.  Keep those links
    # alive, but the canonical entry is now index.html (and the GitHub Pages
    # root URL is simply /onloop/).
    legacy = OUT / "summer-practice.html"
    legacy.write_text(
        '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
        '<title>ON LOOP · 单曲循环</title>'
        '<meta http-equiv="refresh" content="0; url=./index.html">'
        '<script>location.replace("./index.html"+location.search+location.hash);</script>'
        '</head><body><p>正在打开 <a href="./index.html">ON LOOP · 单曲循环</a>…</p></body></html>\n',
        encoding="utf-8",
    )
    print("wrote", path, "size", len(html) / 1024 / 1024, "MB", "songs", [p["id"] for p in projects])
    print("wrote", legacy, "(legacy redirect)")
    # keep a small inspection copy of the current Summer project (not used at runtime)
    path2 = OUT / "onloop-data.json"
    path2.write_text(json.dumps(projects[0], ensure_ascii=False, indent=2), encoding="utf-8")
    old_data = OUT / "summer-practice-data.json"
    if old_data.exists():
        old_data.unlink()


if __name__ == "__main__":
    main()
