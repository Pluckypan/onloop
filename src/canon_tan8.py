"""Tan8 《卡农（成人易学难度版）》 — the 17-bar score the user asked for.

Source: https://www.tan8.com/yuepu-121629.html
  · title  卡农（成人易学难度版）
  · 编配   画眉丸
  · 作曲   约翰·帕赫贝尔 (Johann Pachelbel)
  · key    C major, 4/4, quarter = 76
  · page   1/1 (the public preview is the complete score)

``data/canon-tan8.json`` is a literal transcription of that page.  Every note
and rest value below was read from the Tan8 numbered/staff notation; this is
NOT the old 49-bar Everyone Piano “three-voice” arrangement.
"""
from __future__ import annotations

import json
from pathlib import Path

from notes import Bar, Note

ROOT = Path(__file__).resolve().parent
RAW = json.loads((ROOT / "data" / "canon-tan8.json").read_text(encoding="utf-8"))

# (first bar, last bar, label) — these are the Tan8 page's structural units.
SECTIONS = [(1, 4, "前段"), (5, 8, "重复"), (9, 12, "变化"), (13, 17, "收束")]


def section_for(n: int) -> str:
    return next(label for lo, hi, label in SECTIONS if lo <= n <= hi)


BARS: list[Bar] = []
for raw in RAW:
    section = section_for(raw["n"])
    rh = [Note(n["name"], n["b"], n["d"], "R", tonic=60) for n in raw["R"]]
    lh = [Note(n["name"], n["b"], n["d"], "L", tonic=60) for n in raw["L"]]
    # Each hand must cover exactly the four beats of this 4/4 arrangement.
    assert abs(max(n.start + n.dur for n in rh) - 4.0) < 1e-6, raw["n"]
    assert abs(max(n.start + n.dur for n in lh) - 4.0) < 1e-6, raw["n"]
    BARS.append(Bar(raw["n"], section, section, [], rh, lh, key_sig="C"))

TOTAL_NOTES = sum(len(b.rh) + len(b.lh) for b in BARS)

META = {
    "title": "卡农",
    "docTitle": "卡农 练琴台 · 帕赫贝尔",
    "version": "成人易学难度版",
    "arranger": "画眉丸",
    "composer": "约翰·帕赫贝尔",
    "source_url": "https://www.tan8.com/yuepu-121629.html",
    "source_id": "121629",
    "tempo": 76,
    "key": "C",
    "meter": "4 / 4",
    "bars": len(BARS),
    "rh": sum(len(b.rh) for b in BARS),
    "lh": sum(len(b.lh) for b in BARS),
    "notes": TOTAL_NOTES,
}
