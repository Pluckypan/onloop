# ON LOOP 工程格式 `slow-practice-song` v1

一个 `.song.json` = 一首曲子的全部内容。页面只读这个格式；不需要为每首曲子另写 HTML。
`slow-practice-song` 是保持导入兼容的格式 ID，产品名是 **ON LOOP · 单曲循环**。
内置样例：`projects/summer.song.json`、`projects/faded.song.json`、`projects/moon.song.json`、`projects/autumn.song.json`、`projects/canon.song.json`、`projects/wedding.song.json`。
**快速做新曲**：复制一份样例 → 改 `id/title` → 替换 `bars`、`keys`、`nowscore`、长图和文字 → 在页面顶部「导入」。

## 顶层

```json
{
  "format": "slow-practice-song",
  "version": 1,
  "id": "summer",
  "title": "Summer",
  "docTitle": "Summer 练琴台 · 久石让《菊次郎的夏天》",
  "eyebrow": "SUMMER  /  ON LOOP",
  "heroTitleHtml": "把夏天，<em>弹给自己听。</em>",
  "heroLede": "一句话介绍……",
  "heroMetaHtml": "<b>Summer</b> · Joe Hisaishi……<br>教学节选，不是原出版社乐谱。",
  "tempoBadge": 90,
  "meter": "4 / 4",
  "heroSummary": "4 + 8 + 1 小节",
  "defaultKey": "C",
  "defaultBpm": 60,
  "keys": [],
  "bars": [],
  "rangePresets": [],
  "mantra": [],
  "plan": [],
  "nowscore": {},
  "posterSub": "练习台上面的谱面说明……",
  "sources": [],
  "footNote": "来源说明和版权提示。"
}
```

必填：`format`、`version`、`id`、`title`、`keys`、`bars`、`nowscore`。
`docTitle`、`eyebrow`、`heroTitleHtml`、`heroLede`、`heroMetaHtml`、`tempoBadge`、`meter`、`heroSummary`、
`defaultKey`、`defaultBpm`、`rangePresets`、`mantra`、`plan`、`posterSub`、`sources`、`footNote` 若不填会使用安全默认值（但建议都填）。

## `keys`：可切换的练习调

```json
{
  "id": "C",
  "label": "C 调 · 白键入门",
  "short": "1 = C",
  "shift": -2,
  "hero": "C 调 · 白键入门",
  "noteHtml": "<b>1 = C</b>　全套示范整体下移 2 个半音，指法不变。",
  "progText": "Am–F ｜ G–C ｜ Am–F ｜ G–C",
  "posterTag": "C 调 · 练习版",
  "posterMeta": "2,550 × 4,107 px · PNG；也可以当 PDF 打印。",
  "posterFile": "summer-score-C.png",
  "posterAlt": "Summer C 调练习版长图",
  "posterSrc": "data:image/png;base64,……"
}
```

- `id` 是调性的稳定 id（例如 `C`、`D`、`F#`），也是 `bars[].chords`、`bars[].tips`、`nowscore` 的第二层键。
- `shift`：这个调实际发声的 MIDI 音高 = `notes[].m + shift`。`bars[].notes[].m` 按工程的一个基准调保存；
  Summer 以 D 原调保存（C 调 shift=-2），Faded 以 D♯ 小调 / F♯ 大调保存（A 小调白键 shift=-6，F♯ shift=0）；月亮代表我的心、秋日私语、卡农、梦中的婚礼都只保存 C 调（shift=0）。
- `label` 是按钮文字；`short` 是当前小节谱右上角的 `1 = ?`；`hero` 是黄色太阳卡里的字；`noteHtml` 是调性说明。
- `poster*` 都可以省略。没有任何 `posterSrc` 时整块长图区会隐藏；只有部分调有图也能切换。
- 调性按钮数量不限；`defaultKey` 要匹配其中一个 `id`。

## `bars`：音符、和弦、提示

```json
{
  "n": 5,
  "section": "主题 A",
  "label": "Theme A",
  "chords": {"C": ["Am"], "D": ["Bm"]},
  "tips": {"C": "主题 A：右手……", "D": "主题 A：右手……"},
  "notes": [
    {"name": "B2", "m": 47, "b": 0.0, "d": 0.5, "h": "L", "f": 5},
    {"name": "E5", "m": 76, "b": 0.0, "d": 0.5, "h": "R", "f": 3}
  ]
}
```

- **每小节固定 4 拍**；`notes[].b` 是这一小节内 0–4 拍的起点（可小数，如 0.25 = 十六分），`d` 是拍数。
- `m` = 基准调的实际 MIDI 音高；`h` = `"R"` 右手 / `"L"` 左手；`f` = 建议指法（1–5，可省略）。
  `name` 只给显示和调试用（可带 `♯`）。
- `section` 是显示名（前奏 / 主歌 / 预副歌 / 副歌……），`label` 是内部短标签，可省略。
- `chords[调id]` 是这一小节的和弦显示数组，按一个或多个字符串给（通常一个）；`tips[调id]` 是这一小节的教学提示。
  所有 `keys[].id` 都应在 `chords` 和 `tips` 里各有一项。`chords` 里 **每个元素是一个和弦标签**，不是字符。
- 和弦/音高按当前 `state.key` 取，如 `chords["C"]`。页面里显示的和弦标签来自这一项。
- `chords[调id]` 可以是空数组：秋日私语 / 卡农 / 梦中的婚礼没有可靠的自动和弦标记，因此留空；这不影响逐音谱面、左右手和播放。
- 小节数不限（Summer 54 小节；Faded 29 小节；月亮代表我的心 40 小节；秋日私语 27 小节；卡农 17 小节；梦中的婚礼 43 小节）。`make_nowscore.render_bar` 有一个尾和弦特例：当前 `notes.BARS` 的最后一小节且所有音都从 0 拍起时会画全音符和弦。Summer 第 54 小节使用该画法；Faded 和 Moon 全部按普通音符谱面。
- 秋日私语和梦中的婚礼有尾音延续格：最后一小节没有新的起音，承接上一小节长音；对应的 `nowscore` 是一张明确写着「尾音延续」的图，不是普通休止符。
  学习环和评分按实际数组走，`rangePresets` 的 `e` 最多等于 `bars.length`。

## `nowscore`：每小节一张当前小节谱

`nowscore[调id]` 是与 `bars` 等长的数组，每项是一个 SVG data URI：
`"data:image/svg+xml;base64,……"`。这就是键盘正上方显示的那张图。

- 当前版本里**必须每个调、每个小节都有**（导入校验会检查数量）。
- Faded 的图由 `src/make_nowscore_faded.py` 生成（会调用 `make_nowscore.render_bar`）。
- 这是一张一张的谱图；不是音频，也不需要外部文件。

## `rangePresets`

```json
[
  {"label": "全曲 1–54", "s": 0, "e": 54},
  {"label": "主题 A 5–19", "s": 4, "e": 19}
]
```

`s` 含、`e` 不含，都是 **0 开始的小节索引**。`0–54` 表示第 1–54 小节。
不填会生成一个 `全段 1–N`。

## `mantra`：ON LOOP 顶部三条口诀

```json
{"no": "01", "title": "左手 · 四个和弦一圈", "bodyHtml": "<p>每小节一圈：<span id=\"progText\"></span></p>"}
```

`bodyHtml` 可放简单 HTML；如果页面里出现元素 `#progText`，切换调性时会把 `keys[].progText` 写进去。

## `plan`：7 天待办（每个曲目独立记勾）

```json
{
  "title": "左手四和弦",
  "target": "60 BPM",
  "items": ["只弹左手：第 1–4 小节，四个和弦一小节一个。", "每拍两颗八分：根音—五音—三音—五音。"]
}
```

`plan` 是数组；每个元素是一天，`items` 建议 2 条。勾选状态存在
`localStorage["slowpractice-plan-v1:<id>"]`，换曲不会互相覆盖。没有 `plan` 时「7 天表」区会隐藏。

## `sources` / `footNote`

```json
"sources": [{"label": "Musicnotes：Faded in F♯ Major", "url": "https://www.musicnotes.com/…"}],
"footNote": "资料来源和版权说明……"
```

页脚会按数组生成可点击链接；没有 `sources` 也可以。

## 导入时的校验

- `format === "slow-practice-song"`，`version === 1`
- 有 `id`、`title`、`keys`（至少一个 id + 数字 shift）、`bars`（至少一节，每节有 `notes` 与所有 key 的 `chords` 数组）
- 每颗音符有数字的 `m/b/d`，`h` 是 `R` 或 `L`
- 每个 key 的 `nowscore` 数组长度等于 `bars`
- `rangePresets` 的 `s/e` 是整数、`0 <= s < e <= bars.length`

导入成功后存入浏览器 IndexedDB（`slowpractice-imports-v1`），下次打开还在；导出会把当前曲目（含图片 data URI）
重新写成同样格式的 `.song.json`。同 `id` 再次导入会替换已导入的版本。

> 安全提示：`heroTitleHtml`、`heroMetaHtml`、`mantra[].bodyHtml`、`keys[].noteHtml` 会作为 HTML 插入页面，`sources[].url` 会变成链接。请只导入自己信任的工程文件（照前确认来源）。

## 从哪里生成

- `src/make_projects.py`：把内置六首曲目打包为 `projects/*.song.json`
- `src/make_nowscore.py` / `src/make_nowscore_faded.py` / `src/make_nowscore_moon.py` / `src/make_nowscore_extra.py`：生成 `nowscore` 的 SVG data URI
- `src/canon_tan8.py` + `src/data/canon-tan8.json`：Tan8《卡农（成人易学难度版）》17 小节的逐音转写（当前卡农的唯一数据源）
- `src/extra_notes.py`：秋日私语与梦中的婚礼的 Everyone Piano EOP 解析（卡农不在其中）
- `src/make_faded_poster.py`：用同样的当前小节谱拼接 Faded 教学长图
- `src/make_summer_full_posters.py`：把 Summer 的 54 张当前小节谱拼成两张完整长图
- `src/make_nowscore_moon.py` / `src/make_moon_poster.py`：生成 Moon 的 40 张当前小节谱与完整长图
- `src/make_extra_posters.py`：生成秋日私语 / 卡农 / 梦中的婚礼的完整长图
- `src/make_webbook.py`：读 `projects/*.song.json` 与 `piano-samples.json`，生成自包含的 `index.html`（并写 `summer-practice.html` 兼容跳转）

复制一首已有工程最快：改 `id`、`title`、`bars`、`keys`、`nowscore`、图片，再在顶部点「导入」。
