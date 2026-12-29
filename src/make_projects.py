#!/usr/bin/env python3
"""Pack built-in songs into the common ``slow-practice-song`` v1 format.

Outputs:
  output/projects/summer.song.json
  output/projects/faded.song.json
Both files are self-contained projects (including score images) and can be
imported through the practice app's 工程导入 button.
"""
from __future__ import annotations

import base64
import json
import re
from pathlib import Path

from PIL import Image

import make_webbook as wb
import faded_notes as fs
import moon_notes as mn
import extra_notes as ex
from transpose import CHORD_TO_C as SUMMER_CHORD_TO_C

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
PROJ_DIR = OUT / "projects"
PROJ_DIR.mkdir(parents=True, exist_ok=True)

FORMAT = "slow-practice-song"
VERSION = 1


def data_uri(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def poster_info(path: Path, tag: str, alt: str) -> dict:
    w, h = Image.open(path).size
    return {
        "tag": tag,
        "meta": f"{w:,} × {h:,} px · PNG；也可以当 PDF 打印。",
        "file": path.name,
        "alt": alt,
        "src": data_uri(path, "image/png"),
    }


def notes_for_project(evs):
    # notes from the existing payload are already merged attack events
    out = []
    for n in evs:
        out.append({"name": n["name"], "m": int(n["m"]), "b": float(n["b"]),
                    "d": float(n["d"]), "h": n["h"], "f": int(n["f"])})
    return out


def summer_project():
    payload = wb.build_payload()
    bars = []
    for i, b in enumerate(payload["bars"]):
        ch_orig = b["chords"]
        ch_c = [SUMMER_CHORD_TO_C.get(c, c) for c in ch_orig]
        bars.append({
            "n": b["n"], "section": b["section"], "label": b["label"],
            "chords": {"C": ch_c, "D": ch_orig},
            "tips": {"C": wb.TIPS_C[i + 1], "D": b["tip"]},
            "notes": notes_for_project(b["notes"]),
        })

    now = json.loads((OUT / "nowscore-snippets.json").read_text(encoding="utf-8"))
    cpost = poster_info(OUT / "summer-score-C.png", "C 调 · 移调练习",
                        "Summer C 调移调练习完整谱：五线谱与简谱对照，54 小节含反复展开")
    dpost = poster_info(OUT / "summer-score.png", "D 调 · 原调完整版",
                        "Summer D 原调完整谱：五线谱与简谱对照，54 小节含反复展开")
    keys = [
        {
            "id": "C", "label": "C 调 · 移调练习", "short": "1 = C", "shift": -2,
            "hero": "C 调 · 移调练习",
            "noteHtml": "<b>1 = C</b>　整体移低 2 个半音；1=G 段在此变成 1=F。",
            "progText": "Am–F ｜ G–C ｜ …",
            "posterTag": cpost["tag"], "posterMeta": cpost["meta"],
            "posterFile": cpost["file"], "posterAlt": cpost["alt"], "posterSrc": cpost["src"],
        },
        {
            "id": "D", "label": "D 调 · 原调", "short": "1 = D", "shift": 0,
            "hero": "D 调 · 原调",
            "noteHtml": "<b>1 = D</b>　原调；第 24–35 小节临时写成 1=G。",
            "progText": "Bm–G ｜ A–D ｜ …",
            "posterTag": dpost["tag"], "posterMeta": dpost["meta"],
            "posterFile": dpost["file"], "posterAlt": dpost["alt"], "posterSrc": dpost["src"],
        },
    ]

    assert now["C"][0].startswith("data:image/svg") and len(now["C"]) == 54
    assert len(now["D"]) == 54 and len(bars) == 54

    project = {
        "format": FORMAT, "version": VERSION, "id": "summer", "title": "Summer",
        "docTitle": "Summer · ON LOOP · 久石让《菊次郎的夏天》",
        "eyebrow": "SUMMER  /  ON LOOP",
        "heroTitleHtml": "把夏天，<em>弹给自己听。</em>",
        "heroLede": "完整 54 小节（反复、第二结尾和 D.S./Coda 已展开）：从原版前奏到全曲收束。右手在第 5 小节进入，左手前段是 5–2–1–2 的分解型；接上 MIDI 键盘就能直接弹响。",
        "heroMetaHtml": "<b>Summer</b> · Joe Hisaishi（久石让）· 1999《菊次郎的夏天》主题曲<br>按 Everyone Piano 的 3 页完整双手 EOP 谱转写为 54 小节演奏版；不是原出版社乐谱。",
        "tempoBadge": 90, "meter": "4 / 4", "heroSummary": "54 小节 · 反复已展开",
        "defaultKey": "D", "defaultBpm": 60,
        "keys": keys,
        "bars": bars,
        "rangePresets": [
            {"label": "全曲 1–54", "s": 0, "e": 54},
            {"label": "前奏 1–4", "s": 0, "e": 4},
            {"label": "主题 A 5–19", "s": 4, "e": 19},
            {"label": "B–C 段 20–39", "s": 19, "e": 39},
            {"label": "再现与尾 40–54", "s": 39, "e": 54},
        ],
        "mantra": [
            {"no": "01", "title": "左手 · 从公式到展开",
             "bodyHtml": "<p>前段：根音 → 五音 → 高八度 → 五音 · 5–2–1–2。第 24 小节后原谱加厚，手指跟着谱面走，不再只有一条公式。</p>"},
            {"no": "02", "title": "右手 · 旋律在最上面",
             "bodyHtml": "<p>同拍下面叠着的是和弦，别把它们当成节奏去打。第 11 小节末是 B–F♯–E–D 的三连音（6–3–2–1），不是 6–3–1。</p>"},
            {"no": "03", "title": "合手 · 分四段再接",
             "bodyHtml": "<p>前奏 1–4｜主题 A 5–19｜B–C 段 20–39｜再现与尾 40–54。先分段练，再接 19→20、39→40 的接缝。</p>"},
        ],
        "plan": [
            {"title": "前奏四小节", "target": "60 BPM",
             "items": ["只弹左手第 1–4 小节；第 4 拍右手弱起。", "先数四拍，再让 A4 D5 E5 F♯5 四颗十六分进来。"]},
            {"title": "主题 A 第一句", "target": "60 BPM",
             "items": ["第 5–12 小节先弹右手的最高音旋律。", "第 11 小节末三连音拆成 E–D–C 三颗慢练，再放回 6–3–2–1。"]},
            {"title": "主题 A 全部", "target": "60 BPM",
             "items": ["第 13–19 小节是主题 A 的反复。", "把第 19 小节的过门接回第 20 小节；先分别弹。"]},
            {"title": "B 段与转调", "target": "60 BPM",
             "items": ["第 20–39 小节：先右手，再合左手。", "第 24 小节起十六分每拍四颗；第 24–35 小节原谱写 1=G。"]},
            {"title": "C 段", "target": "60 BPM",
             "items": ["第 32–39 小节左手的音区掉下来，右手跳上去。", "第 39 小节过门单独慢练，再接第 40 小节。"]},
            {"title": "主题 A 再现与尾段", "target": "60 → 76 BPM",
             "items": ["第 40–46 小节主题 A 再现；第 47–53 小节尾段。", "先分手，再接第 54 小节的最后的 D 和弦。"]},
            {"title": "全曲与录音", "target": "→ 90 BPM",
             "items": ["第 1–54 小节慢速连两遍，记住反复已在展开版里。", "录一遍，听第 11 小节三连音、28 小节转调和段落接缝。"]},
        ],
        "nowscore": now,
        "posterSub": "上面的练习台只放声音和亮点；真正的谱面在这里。调性跟着上方「练习调」走。红=右手，青=左手，灰色数字=延音。",
        "sources": [
            {"label": "Everyone Piano：Summer 3 页完整双手 EOP 谱", "url": "https://www.everyonepiano.cn/Music-6.html"},
            {"label": "emizuki/eop2midi：EOP 转 MIDI 工具", "url": "https://github.com/emizuki/eop2midi"},
            {"label": "Ultimate Guitar：Summer 和弦表", "url": "https://tabs.ultimate-guitar.com/tab/joe-hisaishi/summer-chords-1677819"},
            {"label": "Musicnotes：Summer D Major", "url": "https://www.musicnotes.com/sheetmusic/sangeo-of-music/summer/MN0218360"},
        ],
        "footNote": "完整 54 小节按 Everyone Piano 的 3 页 EOP 谱转写，反复和第二结尾已展开；原谱第 24–35 小节 1=G。《Summer》原曲版权归原作者及相关权利人所有。",
    }
    return project

def moon_tip(n, chords):
    """Short per-bar tip for the Moon project (all in C)."""
    c = " / ".join(chords)
    if n == 1:
        return "前奏：右手从高音 5 开始，左手 C 和弦的 1–5–1–3–5 分解；先让右手旋律唱起来。"
    if n == 4:
        return "前奏最后一小节 G；右手把高音 7 拖满，最后一拍接出 5 的弱起，进主题。"
    if n == 5:
        return "主歌进入：左手 C 分解，右手 1–3–5–1 的附点节奏；先右手、再合。"
    if n in (11, 27):
        return "这一小节是 D 大三和弦：左手写着 F♯（简谱 ♯4），不是 Dm。右手旋律不要跟着左手弹重。"
    if n in (19, 35, 39):
        return "第 2 拍从 D 换到 G：左手这里是两套琶音，右手只有旋律，不要把换和弦弹成抢拍。"
    if n == 20:
        return "主歌收束：左手回到 C，右手 1 的旋律落下来；这里是进入 B 段前的接缝。"
    if n == 21:
        return "副歌开始：左手回到 C 的 1–5–1–3–5，右手旋律换新句。"
    if n == 29:
        return "副歌后段：左手 C 分解重新出现，右手的前支旋律接回主题。"
    if n == 33:
        return "尾声开始：右手回到熟悉的 1–1–1–3–2，双手放轻。"
    if n == 40:
        return "最后一小节 C：右手长音 1，左手 C 分解收住；按在原调和弦上，让声音散完。"
    return f"第 {n} 小节：{c}。右手弹主旋律，左手按谱弹分解和弦；先分手，再用慢速合。"


def moon_project():
    _ = json.loads((OUT / "moon-nowscore-snippets.json").read_text(encoding="utf-8"))
    assert len(_["C"]) == 40 and len(mn.BARS) == 40

    bars = []
    for b in mn.BARS:
        ns = []
        for n in b.rh + b.lh:
            ns.append({"name": n.name.replace("#", "♯"), "m": n.midi, "b": float(n.start),
                       "d": float(n.dur), "h": n.hand})
        ns.sort(key=lambda x: (x["b"], 0 if x["h"] == "R" else 1, x["m"]))
        ch = [c for _, c in b.chords]
        bars.append({
            "n": b.n, "section": b.section, "label": b.label,
            "chords": {"C": ch},
            "tips": {"C": moon_tip(b.n, ch)},
            "notes": ns,
        })

    poster_path = OUT / "moon-score.png"
    if poster_path.exists():
        info = poster_info(poster_path, "C 调 · 原调完整谱",
                           "月亮代表我的心 C 调原调完整双手谱：右手主旋律、左手分解伴奏，40 小节")
        pmeta = {"posterTag": info["tag"], "posterMeta": info["meta"],
                 "posterFile": info["file"], "posterAlt": info["alt"], "posterSrc": info["src"]}
    else:
        pmeta = {"posterTag": "", "posterMeta": "", "posterFile": "", "posterAlt": "", "posterSrc": ""}

    keys = [{
        "id": "C", "label": "C 调 · 原调", "short": "1 = C", "shift": 0,
        "hero": "C 调 · 原调",
        "noteHtml": "<b>1 = C</b>　原调；右手旋律＋左手分解伴奏。",
        "progText": "C – Am – D – G",
        "posterTag": pmeta["posterTag"], "posterMeta": pmeta["posterMeta"],
        "posterFile": pmeta["posterFile"], "posterAlt": pmeta["posterAlt"],
        "posterSrc": pmeta["posterSrc"],
    }]

    return {
        "format": FORMAT, "version": VERSION, "id": "moon", "title": "月亮代表我的心",
        "docTitle": "月亮代表我的心 · ON LOOP · 邓丽君",
        "eyebrow": "THE MOON REPRESENTS MY HEART  /  ON LOOP",
        "heroTitleHtml": "月亮代表我的心，<em>慢慢弹。</em>",
        "heroLede": "完整 40 小节，C 调原调：右手主旋律、左手分解和弦伴奏，两只手都有。前奏 4 小节，4/4，♩≈70。",
        "heroMetaHtml": "<b>月亮代表我的心</b> · 邓丽君 · 翁清溪（汤尼）作曲 · 孙仪作词<br>按 Everyone Piano《月亮代表我的心-鄧麗君》两页完整双手 EOP 谱转写；不是出版社原谱。",
        "tempoBadge": 70, "meter": "4 / 4", "heroSummary": "40 小节 · 旋律＋伴奏",
        "defaultKey": "C", "defaultBpm": 60, "keys": keys, "bars": bars,
        "rangePresets": [
            {"label": "全曲 1–40", "s": 0, "e": 40},
            {"label": "前奏 1–4", "s": 0, "e": 4},
            {"label": "主歌 5–20", "s": 4, "e": 20},
            {"label": "副歌 21–32", "s": 20, "e": 32},
            {"label": "尾声 33–40", "s": 32, "e": 40},
        ],
        "mantra": [
            {"no": "01", "title": "左手 · 分解和弦",
             "bodyHtml": "<p>主型是 <b>1–5–1–3–5</b>：前四颗八分音符，最后一颗长音。和声：<span id='progText'></span></p>"},
            {"no": "02", "title": "右手 · 主旋律",
             "bodyHtml": "<p>前奏 5–3–2–1，主题进来是附点节奏 <b>1.–3 5.–1</b>；左手伴奏一直走，右手旋律要唱得比左手更清楚。</p>"},
            {"no": "03", "title": "合手 · 先慢到 60",
             "bodyHtml": "<p>前奏第 4 小节最后一拍接主题第 5 小节；第 19 → 20、第 32 → 33 两处也要单独接。目标 70 BPM。</p>"},
        ],
        "plan": [
            {"title": "前奏 1–4", "target": "56–60 BPM",
             "items": ["右手单旋律，左手 C–C–F–G 分解；先分再合。", "第 4 小节的 7 拖满，最后一拍接 5。"]},
            {"title": "主歌前半 5–12", "target": "56–60 BPM",
             "items": ["右手 `1.–3 5.–1` 的附点别抢。", "第 11 小节 D 大三和弦（♯4），手指不要按成 Dm。"]},
            {"title": "主歌后半 13–20", "target": "60 BPM",
             "items": ["第 14、18 小节左手换成 Em、Am。", "第 19 小节 D → G，左手两套琶音。"]},
            {"title": "副歌前半 21–28", "target": "60 BPM",
             "items": ["第 21–24 和 25–28 的前两小节相同，接法不一样。", "先右手，再双手慢合。"]},
            {"title": "副歌后半 29–32", "target": "60 BPM",
             "items": ["第 30 小节 Em，第 31 小节 F，第 32 小节 G。", "左手分解一直走，右手旋律别停。"]},
            {"title": "尾声 33–40", "target": "60 BPM",
             "items": ["第 35、39 小节仍是 D → G。", "第 40 小节右手长音，左手 C 分解落到根音。"]},
            {"title": "全曲与录音", "target": "60 → 70 BPM",
             "items": ["1–40 小节慢速连两遍，再一段一段接。", "录一遍，听右手旋律是否盖过左手。"]},
        ],
        "nowscore": _,
        "posterSub": "上面的练习台只放声音和亮点；真正的谱面在这里。红=右手，青=左手，灰色数字=延音。",
        "sources": [
            {"label": "Everyone Piano：月亮代表我的心-鄧麗君（完整双手 EOP）", "url": "https://tw.everyonepiano.com/Music-5446.html"},
            {"label": "emizuki/eop2midi：EOP 转 MIDI", "url": "https://github.com/emizuki/eop2midi"},
            {"label": "TypePiano：月亮代表我的心（40 小节 C 大调）", "url": "https://typepiano.org/melodies/the-moon-represents-my-heart"},
        ],
        "footNote": "按 Everyone Piano《月亮代表我的心-鄧麗君》完整双手谱（EOP 0005446）转写：C 大调，4/4，♩≈70，40 小节；右手主旋律、左手分解和弦都保留。原曲版权归原作者及相关权利人所有。",
    }


_EXTRA_FOCUS = {
    "autumn": {
        "前奏": "左手八分音符分解要每拍两颗数均匀。",
        "前段": "右手旋律进入后，别抢在左手八分音符网格前面；长音要弹满。",
        "中段": "右手旋律和左手分解同时走，先分手再合，拍子以左手为网格。",
        "尾声": "留住长音，不要因为换指而松开；末尾有尾音延续格。",
    },
    "canon": {
        "前段": "右手前两组是「八分+两个十六分」，后两组各四颗十六分；左手连续八分分解。",
        "重复": "第 5–8 小节与第 1–4 小节音符相同；试着不看右手，只跟左手八分分解。",
        "变化": "右手继续十六分短句；第 10 小节左手第三个音是四分音符，别一直弹八分。",
        "收束": "右手改为长音，左手仍是八分分解；最后第 17 小节同时按下一个和弦。",
    },
    "wedding": {
        "前段": "右手旋律先起，左手稍后进入；左手休止处要停，分解音要轻。",
        "中段": "右手旋律更密；左手仍以分解伴奏为主，先数清休止再合。",
        "后段": "左右手音区拉开，突出右手最高音，左手不要盖过旋律。",
        "尾声": "尾音要留住，最后一格是尾音延续。",
    },
}


def _extra_tip(key: str, bar) -> str:
    r, l = len(bar.rh), len(bar.lh)
    if not r and not l:
        return "尾音延续：上一小节的长音自然延续到这里，没有新的起音；可停在这里收尾。"
    lead = ""
    if not r:
        lead = "本小节右手没有新的起音，只有左手。"
    elif not l:
        lead = "本小节只有右手，左手没有新的起音。"
    return lead + _EXTRA_FOCUS[key][bar.section]


def _extra_poster_fields(key: str, tag: str, alt: str):
    path = OUT / f"{key}-score.png"
    if not path.exists():
        return {"posterTag": "", "posterMeta": "", "posterFile": "",
                "posterAlt": "", "posterSrc": ""}
    info = poster_info(path, tag, alt)
    return {"posterTag": info["tag"], "posterMeta": info["meta"],
            "posterFile": info["file"], "posterAlt": info["alt"],
            "posterSrc": info["src"]}


_EXTRA_META = {
    "autumn": {
        "id": "autumn", "title": "秋日私语",
        "docTitle": "秋日私语 · ON LOOP · 理查德·克莱德曼",
        "eyebrow": "A COMME AMOUR  /  ON LOOP",
        "heroTitleHtml": "秋日私语，<em>把八分音符放慢。</em>",
        "heroLede": "C 调简单版，27 个练习小节。右手旋律、左手连续八分分解伴奏都保留；前两小节由左手先走，第 2 小节最后一拍右手以 E4 加入，第 3 小节旋律正式展开。原谱有一处 2/4，本页按 4 拍练习网格重新分格。",
        "heroMetaHtml": "<b>秋日私语（A Comme Amour）</b> · 理查德·克莱德曼（钢琴）<br>按 Everyone Piano《秋日私语-C调简单版》（Music-10298）完整双手 EOP 转写；并非 Tan8 的成人易学难度版，编配可能不同。",
        "tempoBadge": 60, "meter": "4 / 4", "heroSummary": "27 小节 · 右手 200 / 左手 224 音",
        "keyLabel": "C 调 · 简单版", "heroKey": "C 调 · 简单版",
        "noteHtml": "<b>1 = C</b>　C 调简单版；为了配合练琴台每小节 4 拍，原谱一处 2/4 按绝对时间重新分格。",
        "progText": "1 = C · 4/4 练习网格",
        "posterTag": "C 调 · 简单版完整谱",
        "posterAlt": "秋日私语 C 调简单版完整双手谱：右手旋律、左手八分分解伴奏，27 个练习小节",
        "ranges": [("全曲 1–27", 0, 27), ("前奏 1–2", 0, 2), ("前段 3–14", 2, 14),
                   ("中段 15–21", 14, 21), ("尾声 22–27", 21, 27)],
        "mantra": [
            ("01", "左手 · 八分分解",
             "前两小节由左手伴奏先走。左手连续八分音符，每拍两颗，先数成 1-and / 2-and / 3-and / 4-and。"),
            ("02", "右手 · 第 2 小节末拍进入",
             "第 2 小节最后一拍右手先落一个 E4，第 3 小节旋律正式进入。长音要弹满，短音别抢在左手网格前面；第 27 小节没有新的起音。"),
            ("03", "合手 · 4 拍练习网格",
             "原谱有一处 2/4；本页按绝对时间重新分成 4 拍小节。本页小节号用于循环，不对应印刷小节号。"),
        ],
        "plan": [
            ("前奏 1–2", "50–56 BPM",
             ["第 1 小节右手不进；先只弹左手，把八分音符数成 1-and / 2-and / 3-and / 4-and。",
              "第 2 小节最后一拍右手 E4 才加入；别把 E4 当成第 3 小节开头。"]),
            ("前段 3–8", "56–60 BPM",
             ["右手旋律在第 3 小节正式进入（上一小节末拍已有 E4）；左手继续八分分解，先分手再合。",
              "右手长音后面的短音不要提前。"]),
            ("前段 9–14", "60 BPM",
             ["注意右手音区变化与左手分解的衔接。",
              "每两小节录一遍，听哪只手抢拍。"]),
            ("中段 15–21", "60 BPM",
             ["右手旋律保持连续，左手八分网格不要因为换和声而卡住。",
              "遇到跨拍长音，数满时值再换指。"]),
            ("尾声 22–25", "60 BPM",
             ["这里已按 4 拍练习网格重排；别凭原谱小节线找拍。",
              "左手伴奏继续时，右手不要停。"]),
            ("收尾 26–27", "54–60 BPM",
             ["第 26 小节最后一组音从第 3 拍起；把尾音留住。",
              "第 27 小节没有新的起音，是长音延续；可以在这里结束。"]),
            ("全曲 1–27", "60 BPM",
             ["慢速连起来，再把 22→23、26→27 的格子单独接十次。",
              "录一遍，确认第 27 小节没有额外的按键。"]),
        ],
        "sources": [
            {"label": "Everyone Piano：秋日私语-C调简单版（Music-10298）",
             "url": "https://www.everyonepiano.cn/Music-10298.html"},
            {"label": "emizuki/eop2midi：EOP 转 MIDI",
             "url": "https://github.com/emizuki/eop2midi"},
            {"label": "你提供的 Tan8 参考页：秋日私语（成人易学难度版，仅首屏预览）",
             "url": "https://www.tan8.com/yuepu-121518.html"},
        ],
        "footNote": "按 Everyone Piano《秋日私语-C调简单版》2 页 EOP（Music-10298）转写：C 大调，♩≈60，424 音。原谱第 22 小节为 2/4；本页为了 4 拍练习网格按绝对时间重新分格成 27 小节，音高、时值、顺序不变，小节号不再与原谱一一对应。这是替代来源，不是 Tan8 的成人易学难度版，也不是出版社谱。原曲版权归原作者及相关权利人所有。",
    },
    "canon": {
        "id": "canon", "title": "卡农",
        "docTitle": "卡农 · ON LOOP · 帕赫贝尔",
        "eyebrow": "CANON  /  ON LOOP",
        "heroTitleHtml": "卡农，<em>按 Tan8 这一版慢慢弹。</em>",
        "heroLede": "Tan8《卡农（成人易学难度版）》完整 1/1 页，17 小节，C 调 4/4，♩=76。右手旋律、左手八分分解都按 Tan8 转写；第 13 小节起右手改为二分音符，第 17 小节以和弦收束。",
        "heroMetaHtml": "<b>卡农（Canon）</b> · 帕赫贝尔作曲 · 画眉丸编配<br>按你提供的 Tan8《卡农（成人易学难度版）》（曲谱编号 121629）完整 1/1 页逐音转写。",
        "tempoBadge": 76, "meter": "4 / 4", "heroSummary": "17 小节 · 右手 178 / 左手 129 音",
        "keyLabel": "C 调 · Tan8 成人易学版", "heroKey": "C 调 · Tan8 成人易学版",
        "noteHtml": "<b>1 = C</b>　按 Tan8 成人易学难度版；画眉丸编配，原谱 ♩=76。",
        "progText": "1 = C · 4/4 · Tan8",
        "posterTag": "C 调 · Tan8 成人易学版完整谱",
        "posterAlt": "卡农 Tan8 成人易学难度版完整双手谱：17 小节，右手旋律、左手八分分解",
        "ranges": [("全曲 1–17", 0, 17), ("前段 1–4", 0, 4), ("重复 5–8", 4, 8),
                   ("变化 9–12", 8, 12), ("收束 13–17", 12, 17)],
        "mantra": [
            ("01", "右手 · 两组短句",
             "第 1–4 小节右手：前两组是「八分 + 两个十六分」，后两组各四颗十六分。第 5–8 小节把这四小节重复一次。"),
            ("02", "左手 · 八分分解",
             "左手主要是连续八分音符，一小节两组分解；第 10 小节第三个左手音是四分音符，别多弹一颗。"),
            ("03", "收束 · 第 13 小节起",
             "第 13–16 小节右手每小节两个二分音符；第 17 小节右手 E4+C5、左手 C3+G3，同时按下后停住。"),
        ],
        "plan": [
            ("前段 1–4", "60–76 BPM",
             ["先右手：把「八分 + 两个十六分、两组、四个十六分、四个十六分」数清楚。",
              "左手只弹八分分解，每个音和小节线对齐。"]),
            ("重复 5–8", "60–76 BPM",
             ["第 5–8 小节的音符与第 1–4 小节相同；试着不看右手谱，只盯左手。",
              "录两遍，检查重复时有没有越弹越快。"]),
            ("变化 9–12", "66–76 BPM",
             ["右手仍以十六分短句为主，逐小节看当前谱。",
              "第 10 小节左手第三个音是四分音符，别一直弹八分。"]),
            ("收束 13–16", "60–76 BPM",
             ["右手每小节两个二分音符：C5–D5｜C5–B4｜A4–G4｜A4–B4。",
              "左手仍有八分分解；右手长音要弹满，左手继续走。"]),
            ("结尾 17", "54–60 BPM",
             ["右手 E4+C5 与左手 C3+G3 同时按下，保持四拍再松手。",
              "Tan8 原谱 1/1 页到这一个和弦结束。"]),
            ("左手单独", "60–76 BPM",
             ["每小节八个八分音符；先不看右手，检查根音、五音和最高音的落点。",
              "第 10 小节第三个左手音保持四分音符的时值。"]),
            ("全曲 1–17", "60 → 76 BPM",
             ["从 60 慢练到 Tan8 标出的 ♩=76；右手十六分音符与左手八分音符每一拍对齐。",
              "录一遍，确认第 9 小节的 p（弱）只改变力度，不改节奏。"]),
        ],
        "sources": [
            {"label": "你提供的 Tan8：卡农（成人易学难度版），画眉丸编配（1/1 页）",
             "url": "https://www.tan8.com/yuepu-121629.html"},
        ],
        "footNote": "按 Tan8《卡农（成人易学难度版）》（曲谱编号 121629，画眉丸编配）完整 1/1 页逐音转写：C 调，4/4，♩=76，17 小节；右手 178 音、左手 129 音，共 307 音。前 8 小节由第 1–4 小节重复一次；第 13–16 小节为二分音符，第 17 小节以和弦收束。原曲版权归原作者及相关权利人所有。",
    },
    "wedding": {
        "id": "wedding", "title": "梦中的婚礼",
        "docTitle": "梦中的婚礼 · ON LOOP · 理查德·克莱德曼",
        "eyebrow": "MARIAGE D'AMOUR  /  ON LOOP",
        "heroTitleHtml": "梦中的婚礼，<em>从 C 调简版慢下来。</em>",
        "heroLede": "C 调简版，43 个练习小节（含最后的尾音延续）。右手旋律与左手分解伴奏都保留。你给的 Tan8 页是 B♭ 调成人易学难度版；本页用的是 Everyone Piano 的 C 调简版，调性和编配都不同。",
        "heroMetaHtml": "<b>梦中的婚礼（Mariage d'Amour）</b> · 理查德·克莱德曼（钢琴）<br>按 Everyone Piano《梦中的婚礼-C调简版》（EOPM-316）EOP 转写；不是你链接的 B♭ 调成人易学难度版。",
        "tempoBadge": 120, "meter": "4 / 4", "heroSummary": "43 小节 · 右手 218 / 左手 163 音",
        "keyLabel": "C 调 · 简版", "heroKey": "C 调 · 简版",
        "noteHtml": "<b>1 = C</b>　C 调简版；不是你链接的 B♭ 调成人易学难度版。",
        "progText": "1 = C · 4/4",
        "posterTag": "C 调 · 简版完整谱",
        "posterAlt": "梦中的婚礼 C 调简版完整双手谱：右手旋律、左手分解伴奏，43 个练习小节",
        "ranges": [("全曲 1–43", 0, 43), ("前段 1–8", 0, 8), ("中段 9–24", 8, 24),
                   ("后段 25–36", 24, 36), ("尾声 37–43", 36, 43)],
        "mantra": [
            ("01", "右手 · 旋律先走",
             "开头右手先起，左手在稍后进入；旋律的长音和短音要照谱面弹满。"),
            ("02", "左手 · 分解与休止",
             "左手常按拍分解，遇到休止就停。低音与中间音要轻，别盖过右手。"),
            ("03", "尾音延续",
             "最后两个练习格：第 42 小节只有右手收尾，第 43 小节承接长音，没有新起音。"),
        ],
        "plan": [
            ("前段 1–8", "60–66 BPM",
             ["右手先起，左手从第 2 拍进入；第 1 小节左手先休止一拍。",
              "先把右手旋律单独唱熟。"]),
            ("中段 9–16", "72 BPM",
             ["右手旋律更密；左手分解要轻。",
              "每小节先数左手休止，再合右手。"]),
            ("中段 17–24", "72 BPM",
             ["左右手接缝处慢下来；不要用踏板盖住换音。",
              "每四小节录一遍。"]),
            ("后段 25–32", "72 BPM",
             ["右手音区拉开；突出最高音，左手不要抢。",
              "交替手时，双手同时落稳。"]),
            ("后段 33–36", "72 BPM",
             ["这一段右手音型相似但每次接法不同；看当前小节谱。",
              "左手伴奏轻一点，右手旋律连贯。"]),
            ("尾声 37–42", "60–72 BPM",
             ["第 42 小节只有右手，没有左手伴奏；不要等左手。",
              "长音占满，尾音留住。"]),
            ("全曲 1–43 / 尾音", "60 → 84 BPM",
             ["第 43 小节没有新起音，是尾音延续；不要当成多弹一个休止小节。",
              "原谱速度标 120；慢练稳了再逐步提速。"]),
        ],
        "sources": [
            {"label": "Everyone Piano：梦中的婚礼-C调简版（EOPM-316）",
             "url": "https://www.everyonepiano.cn/Eopm-316.html"},
            {"label": "emizuki/eop2midi：EOP 转 MIDI",
             "url": "https://github.com/emizuki/eop2midi"},
            {"label": "你提供的 Tan8 参考页：梦中的婚礼（成人易学难度版，仅首屏预览）",
             "url": "https://www.tan8.com/yuepu-121682.html"},
        ],
        "footNote": "按 Everyone Piano《梦中的婚礼-C调简版》（EOPM-316）的 EOP 转写：C 大调，4/4，♩≈120，43 个练习小节（第 43 小节只是尾音延续）。右手旋律 218 音、左手伴奏 163 音，共 381 音。你给的 Tan8 页面是 B♭ 调成人易学难度版；本页不是同一版本，调性和编配都不同。原曲版权归原作者及相关权利人所有。",
    },
}


def extra_project(key: str):
    """Build 秋日私语 / 卡农 / 梦中的婚礼 from the rebarred EOP data."""
    cfg = _EXTRA_META[key]
    payload = ex.SONG_DATA[key]
    bars_src = payload["bars"]
    score = json.loads((OUT / f"{key}-nowscore-snippets.json").read_text(encoding="utf-8"))
    assert len(score["C"]) == len(bars_src)

    bars = []
    for b in bars_src:
        ns = []
        for n in b.rh + b.lh:
            ns.append({"name": n.name.replace("#", "♯"), "m": n.midi,
                       "b": float(n.start), "d": float(n.dur), "h": n.hand})
        ns.sort(key=lambda x: (x["b"], 0 if x["h"] == "R" else 1, x["m"]))
        bars.append({
            "n": b.n, "section": b.section, "label": b.label,
            "chords": {"C": []},
            "tips": {"C": _extra_tip(key, b)},
            "notes": ns,
        })

    pmeta = _extra_poster_fields(key, cfg["posterTag"], cfg["posterAlt"])
    key_def = {
        "id": "C", "label": cfg["keyLabel"], "short": "1 = C", "shift": 0,
        "hero": cfg["heroKey"], "noteHtml": cfg["noteHtml"],
        "progText": cfg["progText"], **pmeta,
    }
    return {
        "format": FORMAT, "version": VERSION,
        "id": cfg["id"], "title": cfg["title"], "docTitle": cfg["docTitle"],
        "eyebrow": cfg["eyebrow"], "heroTitleHtml": cfg["heroTitleHtml"],
        "heroLede": cfg["heroLede"], "heroMetaHtml": cfg["heroMetaHtml"],
        "tempoBadge": cfg["tempoBadge"], "meter": cfg["meter"],
        "heroSummary": cfg["heroSummary"],
        "defaultKey": "C", "defaultBpm": 60, "keys": [key_def], "bars": bars,
        "rangePresets": [{"label": lab, "s": s, "e": e} for lab, s, e in cfg["ranges"]],
        "mantra": [{"no": no, "title": title, "bodyHtml": "<p>" + body + "</p>"}
                   for no, title, body in cfg["mantra"]],
        "plan": [{"title": title, "target": target, "items": items}
                 for title, target, items in cfg["plan"]],
        "nowscore": score,
        "posterSub": "上面的练习台只放声音和亮点；真正的谱面在这里。红=右手，青=左手，灰色数字=延音。",
        "sources": cfg["sources"], "footNote": cfg["footNote"],
    }


def _fs_tip(text: str) -> str:
    """Convert the C/A-minor teaching copy to the F-sharp/D-sharp-minor view."""
    import faded_study as old_fs
    def repl(m):
        return old_fs._to_fs_name(m.group(0)).replace("#", "♯")
    text = re.sub(r"(?<![A-Za-z])[A-G](?:#)?\d+(?!\d)", repl, text)
    text = text.replace("Am 的八分分解 A–E｜C–E", "D♯m 的八分分解 D♯–A♯｜F♯–A♯")
    text = text.replace("F 的 F–C｜A–C", "B 的 B–F♯｜D♯–F♯")
    text = text.replace("C 的 C–G｜E–G", "F♯ 的 F♯–C♯｜A♯–C♯")
    return text


def faded_project():
    now = json.loads((OUT / "faded-nowscore-snippets.json").read_text(encoding="utf-8"))
    assert len(now["C"]) == 29 and len(now["F#"]) == 29
    assert len(fs.C_BARS) == 29 and len(fs.FS_BARS) == 29

    bars = []
    for c_bar, f_bar in zip(fs.C_BARS, fs.FS_BARS):
        def bar_notes(b):
            out = []
            for n in b.rh + b.lh:
                d = {"name": n.name.replace("#", "♯"), "m": n.midi, "b": float(n.start),
                     "d": float(n.dur), "h": n.hand}
                if n.finger:
                    d["f"] = int(n.finger)
                out.append(d)
            out.sort(key=lambda x: (x["b"], 0 if x["h"] == "R" else 1, x["m"]))
            return out
        ct = fs.TIPS_C[c_bar.n]
        bars.append({
            "n": c_bar.n, "section": c_bar.section, "label": c_bar.label,
            "chords": {"C": [c for _, c in c_bar.chords], "F#": [c for _, c in f_bar.chords]},
            "tips": {"C": ct, "F#": _fs_tip(ct)},
            "notes": bar_notes(f_bar),
        })

    poster_candidates = {"C": OUT / "faded-score-C.png", "F#": OUT / "faded-score.png"}
    keys = []
    for kid, label, short, shift, hero, note in [
        ("C", "A 小调 · 白键入门", "1 = C", -6, "A 小调 · 白键入门",
         "<b>1 = C</b>　A 小调白键版：比原调低 6 个半音。"),
        ("F#", "D♯ 小调 · 原调", "1 = F♯", 0, "D♯ 小调 · 原调",
         "<b>1 = F♯</b>　原调（D♯ 小调）：6 个升号，指法不变。"),
    ]:
        k = {"id": kid, "label": label, "short": short, "shift": shift, "hero": hero,
             "noteHtml": note,
             "progText": "Am → F → C → G" if kid == "C" else "D♯m → B → F♯ → C♯",
             "posterTag": "", "posterMeta": "", "posterFile": "", "posterAlt": "", "posterSrc": ""}
        p = poster_candidates[kid]
        if p.exists():
            tag = "A 小调 · 白键版" if kid == "C" else "D♯ 小调 · 原调版"
            alt = ("Faded A 小调白键教学谱：五线谱、简谱与指法" if kid == "C"
                   else "Faded D♯ 小调原调教学谱：五线谱、简谱与指法")
            info = poster_info(p, tag, alt)
            k.update({"posterTag": info["tag"], "posterMeta": info["meta"],
                      "posterFile": info["file"], "posterAlt": info["alt"], "posterSrc": info["src"]})
        keys.append(k)

    return {
        "format": FORMAT, "version": VERSION, "id": "faded", "title": "Faded",
        "docTitle": "Faded · ON LOOP · Alan Walker",
        "eyebrow": "FADED  /  ON LOOP",
        "heroTitleHtml": "把 Faded，<em>弹给自己听。</em>",
        "heroLede": "先听原版四小节前奏，再跟着亮键慢慢弹。右手前奏一拍一个音，左手是 Faded 的 1–5–3–5 八分分解；接上 MIDI 键盘就能直接弹响。",
        "heroMetaHtml": "<b>Faded</b> · Alan Walker · 2015 · 电子舞曲（Iselin Solheim 人声版）<br>个人学习用的入门教学节选与互动练习，不是原出版社乐谱，也不是完整原曲。",
        "tempoBadge": 90, "meter": "4 / 4", "heroSummary": "4 + 8 + 4 + 13 小节",
        "defaultKey": "F#", "defaultBpm": 60,
        "keys": keys,
        "bars": bars,
        "rangePresets": [
            {"label": "全段 1–29", "s": 0, "e": 29},
            {"label": "前奏 1–4", "s": 0, "e": 4},
            {"label": "主歌 5–12", "s": 4, "e": 12},
            {"label": "预副歌 13–16", "s": 12, "e": 16},
            {"label": "副歌 17–29", "s": 16, "e": 29},
        ],
        "mantra": [
            {"no": "01", "title": "左手 · 原版八分分解",
             "bodyHtml": "<p>根音 → 五音 → 三音 → 五音 · 每拍两颗（八分）<br>每小节一圈：<span id='progText'></span></p>"},
            {"no": "02", "title": "右手 · 前奏一拍一个音",
             "bodyHtml": "<p>前奏 4 小节：右手一拍一个音，左手走八分；进主歌后再把右手句子唱顺。<b>先慢，再合。</b></p>"},
            {"no": "03", "title": "合手 · 只慢接缝",
             "bodyHtml": "<p>第 4 → 5、第 12 → 13、第 16 → 17 小节先单独接；目标 90 BPM，先别追原速。</p>"},
        ],
        "plan": [
            {"title": "原版四小节前奏", "target": "60 BPM",
             "items": ["只弹右手：第 1–4 小节，一拍一个音。", "双手：左手 1–5–3–5 八分，右手四分；60 BPM 连两遍。"]},
            {"title": "主歌前半", "target": "60 BPM",
             "items": ["第 5–8 小节：先右手，再双手。", "左手每拍两颗八分：根音—五音—三音—五音。"]},
            {"title": "主歌后半", "target": "60 BPM",
             "items": ["第 9–12 小节：把右手长音和短音分开。", "注意第 12 → 13 的预副歌入口。"]},
            {"title": "预副歌", "target": "60 BPM",
             "items": ["第 13–16 小节：先右手，再合。", "预副歌的短音多了，左手仍保持均匀的八分。"]},
            {"title": "副歌入口", "target": "60 BPM",
             "items": ["第 17–20 小节：先练右手句子。", "右手句子 + 左手一圈四和弦；每拍两颗。"]},
            {"title": "副歌全段", "target": "60 → 76 BPM",
             "items": ["第 17–29 小节分成两半练，再接起来。", "第 21–29 小节的重复句先听拍子是否一样。"]},
            {"title": "整段与录音", "target": "→ 90 BPM",
             "items": ["第 1–29 小节慢速连两遍，再接回第 1 小节。", "录一遍，听哪里掉拍、漏音或越弹越快。"]},
        ],
        "nowscore": now,
        "posterSub": "上面的练习台只放声音和亮点；真正的谱面在这里。调性跟着上方「练习调」走。红=右手，青=左手，灰色数字=延音。",
        "sources": [
            {"label": "Piano Keyboard Notes：Faded 钢琴谱/和弦", "url": "https://www.pianokeyboardnotes.com/faded-piano.html"},
            {"label": "MIDIPiano：Faded 完整双手谱（29 小节）", "url": "https://github.com/cmxl/MIDIPiano/blob/main/src/MIDIPiano/MusicSheets.cs"},
            {"label": "Music With Patrina：Faded 4 和弦 5 伴奏型", "url": "https://www.musicwithpatrina.com/blog/faded-alan-walker-piano-tutorial"},
            {"label": "Méthode Tous à la musique：Faded 左手伴奏", "url": "https://methode.tousalamusique.com/piano-niv-1-apprendre-a-jouer-lintroduction-de-faded-alan-walker/"},
            {"label": "Musicnotes：Faded in F♯ Major", "url": "https://www.musicnotes.com/sheetmusic/mtd.asp?ppn=MN0160271_D2"},
            {"label": "Cifra Club：Faded (D♯m–B–F♯–C♯)", "url": "https://www.cifraclub.com/alan-walker/faded/"},
        ],
        "footNote": "音高、节奏和和弦分别与公开的 Faded 钢琴谱、完整双手谱和入门教程核对；本页仍是教学节选，不是原出版社乐谱。原曲版权归原作者及相关权利人所有。",
    }


def main():
    projects = [summer_project(), faded_project(), moon_project(),
                extra_project("autumn"), extra_project("canon"), extra_project("wedding")]
    for p in projects:
        path = PROJ_DIR / f"{p['id']}.song.json"
        path.write_text(json.dumps(p, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print("wrote", path.name, round(path.stat().st_size / 1024 / 1024, 2), "MB",
              "bars", len(p["bars"]), "keys", [k["id"] for k in p["keys"]])


if __name__ == "__main__":
    main()
