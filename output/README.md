# ON LOOP · 单曲循环 · 六首曲目练习包

一个自包含的互动练琴软件：**曲库切换 + 本地工程导入/导出 + 单手/双手 + 循环选段 + 当前小节谱 + MIDI 直弹 + 录制回放评分**。
内置六首曲子：**Summer（久石让）**、**Faded（Alan Walker）**、**月亮代表我的心（邓丽君）**、**秋日私语（理查德·克莱德曼）**、**卡农（帕赫贝尔）**、**梦中的婚礼（理查德·克莱德曼）**。

> 把一小节，循环到好听。

**在线版：** <https://echo.engineer/onloop/>　·　代码仓库：[Pluckypan/onloop](https://github.com/Pluckypan/onloop)（MIT）

## 怎么切换曲子

打开 `index.html`，看顶部 **曲名下拉框**：

- 选 **Summer**：D 调原调（默认）/ C 调移调练习，54 小节完整版（反复已展开）。
- 选 **Faded**：D♯ 小调原调（默认）/ A 小调白键入门，29 小节学习段（原版前奏→主歌→预副歌→副歌）。
- 选 **月亮代表我的心**：C 调原调，40 小节完整双手谱（**右手主旋律 + 左手分解和弦伴奏**）。
- 选 **秋日私语**：C 调简单版，27 个练习小节（含最后 1 个尾音延续格；原谱一处 2/4 已按 4 拍网格重排）。
- 选 **卡农**：**Tan8 成人易学难度版（画眉丸编配）**，C 调，17 小节，♩=76（右手旋律 + 左手八分分解）。
- 选 **梦中的婚礼**：C 调简版，43 个练习小节（含最后 1 个尾音延续格）。
- 切换曲目时，音名、和弦、示例、当前小节谱、长图、7 天待办和练习调都会跟着换。

> 来源：Tan8 的《卡农（成人易学难度版）》和《梦中的婚礼（成人易学难度版）》预览本身是完整 **1/1 页**；《卡农》现在已经按你给的 Tan8 谱面逐音重做（17 小节），不再使用 Everyone Piano 的三声部版本。《秋日私语》在 Tan8 是 1/2 页，第二页没有公开返回，目前仍是 Everyone Piano 的 C 调简单版；《梦中的婚礼》目前也仍是 Everyone Piano 的 C 调简版（不是 Tan8 的 B♭ 调版）。详见下方各曲说明。

## 本地导入 / 导出工程

顶部有 **「导入」** 和 **「导出」**：

- **导出**：把当前曲目整包下载成一个 `*.song.json` 工程（含音符、调性、当前小节谱图、长图和支持文字）。
- **导入**：选择本地 `*.song.json`。导入后会立刻加入曲库并选中；同时存入这台电脑的浏览器里（IndexedDB），刷新后仍在。
- **同 id 导入会替换旧版本**。内置的六首曲子也在 `projects/` 里，直接拿它们当模板修改即可。
- 工程格式与字段说明见 [`PROJECT_FORMAT.md`](PROJECT_FORMAT.md)。一个工程就是一个 JSON，不需要再写一份网页。

## 曲目

### Summer · 久石让

原调 **D 大调**，4/4，♩≈90，**54 小节完整演奏版**（Everyone Piano 的 3 页完整双手 EOP 谱，网友 Crystal 上传；反复、第二结尾和 D.S./Coda 已展开）：

**前奏 1–4 → 主题 A 5–19 → 过渡 20–23 → B 段 24–31 → C 段 32–39 → 主题 A 再现 40–46 → 尾段 47–53 → 尾声 54**。

- 第 24–35 小节原谱临时写成 **1=G**，之后回到 1=D。原调 D 是默认；C 调移调练习把全曲统一下移 2 个半音，那个临时 1=G 段在 C 版写成 **1=F**（有一个 B♭）。
- 右手现在按完整双手谱写：同拍会叠 2–4 个音（和弦以不同高低的数字叠写）。旧版第 11 小节最后的 `6–3–1` 已删掉，原谱是 **B–F♯–E–D（6–3–2–1）三连音**；这是用户指出的那个错音。
- 不再把右手简化成一条单旋律、也不再用统一四和弦/固定琶音硬套全曲。右手前段仍有原谱的 5–2–1–2 左手分解型；第 24 小节起按原谱加厚，应该跟着当前小节谱走。
- 配套指法：这次直接转写完整原谱，原谱没有逐音指法，所以不再虚构右手 1–5 指法；左手原有指法建议仅在旧 13 小节版有，现已不再全曲适用。
- 这是按公开完整 EOP 谱转写的教学整理，不是原出版社乐谱。

### Faded · Alan Walker

原调 **D♯ 小调 / F♯ 大调**，4/4，♩≈90，29 小节第一段：
**前奏 1–4 → 主歌 5–12 → 预副歌 13–16 → 副歌 17–29**。

- 和声循环：原调 **D♯m → B → F♯ → C♯**；A 小调白键版 **Am → F → C → G**（一小节一个和弦，循环到全段结束）。
- 左手：Faded 的 **1–5–3–5 八分分解**，每拍两颗，一小节 8 颗（D♯m: D♯–A♯｜F♯–A♯；B: B–F♯｜D♯–F♯；F♯: F♯–C♯｜A♯–C♯；C♯: C♯–G♯｜E♯–G♯）。没有用 Summer 的 1–5–8–5 四分琶音。
- 右手：按公开完整双手谱转写的 4/4 节奏；**前奏 1–4 就是一拍一个音的 F♯ F♯ F♯ A♯ | D♯ D♯ D♯ C♯ | A♯ ×4 | E♯ E♯ E♯ D♯**，不再是双手把前奏压成八分音符，也不是左手空走 4 小节。主歌 5–12 才进入较密的句子，预副歌 13–16，副歌 17–29。
- 调性：**D♯ 小调 / F♯ 大调（六个升号）**；之前把 Faded 标成「C 调」或「F♯ 调」也是不准确的，现在改为 **D♯ 小调 · 原调** 和 **A 小调 · 白键入门**。
- 默认打开 Faded 就是 **D♯ 小调 · 原调**（不是白键版）。要练白键再切 A 小调。
- 这是**教学节选/整理**，不是完整原曲，也不是出版社乐谱；右手转写未附原谱指法，左手沿用入门教程的 5–1–3–1 型指法。
- 两套 Faded 长图：`faded-score-C.png`（A 小调白键版）和 `faded-score.png`（D♯ 小调原调），均为 2100 × 14832 px。

### 月亮代表我的心 · 邓丽君

原调 **C 大调**，4/4，♩≈70，**40 小节完整双手谱**（Everyone Piano《月亮代表我的心-鄧麗君》两页 EOP，编号 0005446）：

**前奏 1–4 → 主歌 5–20 → 副歌 21–32 → 尾声 33–40**。

- **不是伴奏谱**：右手是主旋律，左手是分解和弦伴奏；前奏 4 小节也保留。左手的主型是 `1–5–1–3–5`（前四颗八分、最后一颗长音）。
- 第 11、27 小节的 D 大三和弦有 **F♯（简谱 ♯4）**，不是 Dm；第 19、35、39 小节在第 2 拍从 D 换到 G 时左手是两套琶音。
- 第 11 小节左手 `2 6 2 ♯4 6 –` 的尾音按原谱补成两拍（EOP 播放原本只按了一拍）；右手同音反复处照原谱。
- 只有 **C 调 · 原调** 一个练习调（比之前两首少一个移调按钮）；要移调需自己重生成 `moon-nowscore-snippets.json`。
- 原谱未标逐音指法，本曲不附指法数字；以音符、节奏和左右手旋律/伴奏为主。

### 秋日私语 · 理查德·克莱德曼

Everyone Piano **《秋日私语-C调简单版》**（Music-10298，2 页完整双手 EOP），C 大调，♩≈60，**424 音**（右手 200 / 左手 224）：

**前奏 1–2 → 前段 3–14 → 中段 15–21 → 尾声 22–27**（以上是本页的练习小节号）。

- **不是伴奏谱**：右手旋律、左手连续八分分解伴奏（每拍两颗）都保留。第 1 小节只有左手；第 2 小节最后一拍右手 E4 进入；第 3 小节旋律正式展开。
- 原谱有一处 **2/4（印刷第 22 小节）**。练琴台每小节固定 4 拍，所以这份按绝对时间重新分格成 27 个 4 拍练习小节；**音高、时值、顺序不变**，但本页小节号和印刷小节号不再一一对应。
- 第 27 小节已经是尾音延续格，没有新的起音；不是多写了一个空白小节。
- 底稿是 Everyone Piano 的 C 调简单版，不是你链接的 Tan8 成人易学难度版；编配可能不同，也不是出版社乐谱。

### 卡农 · 帕赫贝尔

**Tan8《卡农（成人易学难度版）》**（曲谱编号 121629，**画眉丸编配**，完整 **1/1 页**）：C 调，4/4，♩=76，**17 小节、307 音**（右手 178 / 左手 129）。

**前段 1–4 → 重复 5–8 → 变化 9–12 → 收束 13–17**。

- **已按你给的 Tan8 谱面逐音转写**，不是 Everyone Piano 的 49 小节三声部版本。右手是八分/十六分短句，左手是连续八分分解，不是三声部双音伴奏。
- 第 1–4 小节与第 5–8 小节音符相同，是原页的结构重复。第 10 小节左手第三个音是四分音符（其余为八分）。第 13–16 小节右手改成每小节两个二分音符；第 17 小节以右手 E4+C5、左手 C3+G3 的和弦结束。
- 17 小节每小节都是 4 拍，总时值与 Tan8 的 ♩=76、1/1 页预览一致；最终和弦的 C3/G3/E4/C5 也与 Tan8 音频的尾音一致。
- **没有把指法数字抄进来**：Tan8 原页的绿色数字是书上的指法，当前界面不显示逐音指法；音符、节奏和左右手按原页保留。

### 梦中的婚礼 · 理查德·克莱德曼

Everyone Piano **《梦中的婚礼-C调简版》**（EOPM-316）的 EOP 文件，C 大调，4/4，♩≈120，**43 个练习小节、381 音**（右手 218 / 左手 163）：

**前段 1–8 → 中段 9–24 → 后段 25–36 → 尾声 37–43**。

- **不是伴奏谱**：右手旋律、左手分解伴奏都保留。开头右手先起，左手在第 1 小节第 2 拍才进入。
- 第 42 小节只有右手；第 43 小节是尾音延续格，没有新的起音，可以在这里收尾。
- **来源与版本不同**：你给的 Tan8 页面是 **B♭ 调成人易学难度版**；本页底稿是 Everyone Piano 的 **C 调简版**，调性和编配都不同。请按当前小节谱和长图练，不要把它当成你链接的 B♭ 编配。
- 底稿不是出版社乐谱。

> 新增三首的自动和弦标记不够可靠，所以练习台的和弦栏留空、不猜和弦；逐音谱面、左右手和低音都完整保留。原有 Summer / Faded / Moon 的和弦显示未受影响。


## 文件

- **index.html** — 主程序（约 30.5 MB，含六首曲目、所有谱图、长图和钢琴采样；无需联网、无需安装）。用 Chrome / Edge 打开最好。
- **summer-practice.html** — 旧入口兼容文件，自动跳到 `index.html`。
- **projects/summer.song.json**、**projects/faded.song.json**、**projects/moon.song.json**、**projects/autumn.song.json**、**projects/canon.song.json**、**projects/wedding.song.json** — 六个内置曲目的标准工程文件。导出/导入用的就是这一格式。
- **PROJECT_FORMAT.md** — 工程格式说明，照着可以继续做下一首。
- **summer-score.png / summer-score-C.png** — Summer 的 54 小节完整长图（D 原调 1800 × 17573；C 移调练习 1800 × 17578）。
- **faded-score.png / faded-score-C.png** — Faded 的长图（D♯ 小调原调 / A 小调白键版，均为 2100 × 14832）。
- **moon-score.png** — 月亮代表我的心 C 调原调 40 小节完整长图（1800 × 13044）；**moon-score.svg / moon-score.pdf** 为可编辑/打印版。
- **autumn-score.png / canon-score.png / wedding-score.png** — 新增三首的完整长图（1800 × 9238 / 1800 × 6204 / 1800 × 14171）。
- **autumn-score.svg / canon-score.svg / wedding-score.svg** — 新增三首的可编辑矢量源文件。
- **summer-score.svg / summer-score-C.svg / faded-score.svg / faded-score-C.svg / moon-score.svg** — 原有曲目的可编辑矢量源文件。
- **summer-score.pdf / summer-score-C.pdf** — Summer 两张完整长图的矢量 PDF。
- **moon-score.pdf** — 月亮代表我的心完整长图的矢量 PDF。
- **autumn-score.pdf / canon-score.pdf / wedding-score.pdf** — 新增三首完整长图的矢量 PDF，可直接打印。
- **onloop-data.json** — Summer 的完整工程副本，方便调试或再导入。
- **nowscore-snippets.json / faded-nowscore-snippets.json / moon-nowscore-snippets.json / autumn-nowscore-snippets.json / canon-nowscore-snippets.json / wedding-nowscore-snippets.json** — 六首曲目的当前小节谱（SVG data URI）数据。
- **piano-samples.json** — 钢琴采样音色（FluidR3_GM、C2–C6 共 49 个音；其他音高用最近采样移调）。
- **start-onloop.command** — macOS 本地服务入口，双击后打开 `http://127.0.0.1:8765/`。
- **summer-demo-90bpm.mp3 / summer-demo-60bpm-count-in.mp3** — Summer 旧版示范音频（Faded 以互动页示范为准）。
- **design-philosophy.md** — 原 Summer 长图的视觉设计说明（备查）。

## 5 分钟开始

1. 打开主页面，在顶部选曲库里选六首中的任一首。
2. 选一段（每首都有「全曲」和分段预设，例如秋日私语：前奏 1–2 / 前段 3–14 / 中段 15–21 / 尾声 22–27；卡农：前段 1–4 / 重复 5–8 / 变化 9–12 / 收束 13–17；梦中的婚礼：前段 / 中段 / 后段 / 尾声），也可以点某小节只循环它；先点第 5 小节，再 **按住 Shift 点第 8 小节**，就连第 5–8 小节一起循环。
3. 用「双手 / 我弹左手 / 我弹右手」选分工；速度滑到 50–60 BPM 先慢练。BPM 滑块范围是 **40–160**，原谱标 120 或 160 的速度可以直接调。
4. 点 **▶ 播放**：有预备拍、节拍器和亮键；键盘上方的 **当前小节谱** 会跟着播放头走。每张小节谱会按本小节的实际最高音自动加高画布，高音区的音符和加线不会顶出画面；当前小节说明、标题和调号都在左侧同一行，谱面显示宽度上限为 **620px**，在 1280×800 窗口下整套练习区也能完整显示。
5. 接上 MIDI 键盘后可以直接弹响，不需要先按播放。录一遍后会自动打开评分弹窗。
6. 右侧 **7 天待办** 两件事都勾掉才算完成一天；换曲目各自保存进度。

## 录制、回放与评分

1. 选好小节范围和你弹的手：`双手` = 录双手、无伴奏；`我弹左手` / `我弹右手` = 程序弹另一只手陪你。
2. 点 **「● 录一遍」**：有预备拍时先数 4 拍；录制时自动用节拍器计时，弹完选好的范围会自动停（也可以点「■ 结束录制」提前停）。
3. 评分弹窗会显示：总分、音符对/应弹数、节奏分、多弹或错音数，并列出漏音、过早/过晚、多弹的具体位置。
   计分 = 音准 65% + 节奏 35% − 多弹/错音每个 5 分（最多扣 20 分）。
4. **「回放我的录音」** 会按录音时的节奏、时值和力度重放钢琴音色；关掉弹窗后还有「▶ 回放录音」和「上次 XX 分」。
5. **评分读取 MIDI 键盘输入**（屏幕键盘点键只是试音，不会被录入）；录到一半停止时，只评已经弹到的部分。录音只保存在当前页面内存里，刷新会清空；切换曲目也会清空上一次录音。

## 音色、节拍器与合奏

- 示范、点键试音、MIDI 直弹与回放都使用 FluidR3_GM 钢琴采样。
- 「音量」控制总音量；「节拍器音量」只控制节拍器和预备拍（0–300%，默认 160%，记忆在浏览器里）。
- **我弹左手** = 程序只弹右手，左手留给你；**我弹右手** = 程序只弹左手；**双手** = 程序两只都弹，适合听示范。
- 合奏时，当前小节谱、亮键和「此刻的键」仍同时提示两只手，实际声音只有程序负责的那只手。
- **循环** 打开后会按选段反复；录制时只录一遍，不会循环。

## Summer 的练法提示

- 默认打开是 **D 调 · 原调**，54 小节，反复已经展开；不需要再手动跳 D.S.。要用移调练习再切 C 调（原 24–35 小节的 1=G 会变成 1=F）。
- 前奏 1–4：左手独奏到第 4 拍，右手才用四颗十六分音符弱起。先把第 4 拍后半和主题第 5 小节接起来。
- 第 11 小节最后是三连音 **B–F♯–E–D（6–3–2–1）**，不是旧版的 6–3–1。先慢弹 F♯–E–D 三颗，再放回原速。
- 分段：主题 A 5–19、过渡 20–23、B 段 24–31、C 段 32–39、主题 A 再现 40–46、尾段 47–53、尾声 54。
- 第 24 小节起右手是连续十六分，原谱也加了和弦；不要再只弹最上面的一颗。第 24–35 小节看谱左边的 1=G 提示。

## Faded 的练法提示

- 先弹原版前奏第 1–4 小节。以 A 小调白键版为例：右手 `C4 C4 C4 E4 | A4 A4 A4 G4 | E4 E4 E4 E4 | B3 B3 B3 A3`，**每一颗都是四分音符（一拍一个）**；原调（D♯ 小调）是 `F♯4 F♯4 F♯4 A♯4 | D♯5 D♯5 D♯5 C♯5 | A♯4 A♯4 A♯4 A♯4 | E♯4 E♯4 E♯4 D♯4`。
- 左手一直按四和弦循环走：原调 `D♯m → B → F♯ → C♯`，A 小调 `Am → F → C → G`，每小节一圈。每拍两颗八分（根–五–三–五），目标是均匀，不要把两颗并成一颗。
- 主歌从第 5 小节开始，预副歌第 13 小节，副歌第 17 小节；第 4 → 5、第 12 → 13、第 16 → 17 小节是三个接缝，先单独接四次，再用 60 BPM 把整段 1–29 小节连起来。
- 默认调是 **D♯ 小调 · 原调**；切 **A 小调 · 白键入门** 后所有音符、和弦、当前小节谱和长图一起移到白键版。

## 接 MIDI 键盘

1. 键盘 USB 接好、开机。双击 `start-onloop.command`（或终端进入本目录运行 `python3 -m http.server 8765` 后打开 `http://127.0.0.1:8765/`）。Chrome / Edge 最佳。不要用 `file://` 直接打开来试 Web MIDI。
2. 在 **ON LOOP** 里点 **连接 MIDI 键盘** → 浏览器询问时允许 → 在下拉框选你的键盘。
3. 不用先点播放：直接弹就会即时发声，屏幕琴键以金色亮起并显示音名和力度。连接后会记住设备，下次打开自动重连。
4. 支持力度、延音踏板（CC64）；松开琴键停音。若同时开着循环示范区，两者都会响；想只听自己就按空格把示范停掉。
5. 权限被拒绝：点地址栏左侧站点图标 → 把 MIDI 设备改为允许。

## 继续做下一首曲子

不必复制整页 HTML：

1. 复制 `projects/faded.song.json` 或看 `PROJECT_FORMAT.md` 的字段表；
2. 换掉 `id`、`title`、`bars`（音符/和弦/提示）、`keys`、`nowscore`、`poster`、`plan` 等；
3. 顶部「导入」选中 JSON 即可在页面里使用；不需要的谱图或长图也可以先不填。

生成内置曲目的开发顺序（在本目录 `src/` 下）：

```bash
python3 make_nowscore.py            # Summer 54 小节当前小节谱（D 调 + C 移调）
python3 make_nowscore_faded.py      # Faded 当前小节片段（C 与 F♯ 调）
python3 make_nowscore_moon.py       # 月亮代表我的心 40 小节当前小节谱（C 调）
python3 make_nowscore_extra.py      # 秋日私语 / 卡农 / 梦中的婚礼当前小节谱
python3 make_projects.py            # 第一遍：组装 projects/*.song.json
python3 make_faded_poster.py        # Faded 两张长图（读取刚生成的工程）
python3 make_summer_full_posters.py # Summer 两张 54 小节完整长图
python3 make_moon_poster.py          # 月亮代表我的心完整长图
python3 make_extra_posters.py        # 新增三首完整长图
python3 make_projects.py            # 第二遍：把长图嵌进全部六首工程
python3 make_webbook.py             # 生成 index.html（并写 summer-practice.html 兼容跳转）
```

## 资料来源

**Summer**：Everyone Piano《Summer》3 页完整双手 EOP 谱（网友 Crystal 上传） <https://www.everyonepiano.cn/Music-6.html> · emizuki/eop2midi（EOP→MIDI） <https://github.com/emizuki/eop2midi> · Ultimate Guitar “Summer” chords <https://tabs.ultimate-guitar.com/tab/joe-hisaishi/summer-chords-1677819> · Musicnotes “Summer” D Major <https://www.musicnotes.com/sheetmusic/sangeo-of-music/summer/MN0218360>。

**月亮代表我的心**：Everyone Piano《月亮代表我的心-鄧麗君》2 页完整双手 EOP 谱（0005446） <https://tw.everyonepiano.com/Music-5446.html> · emizuki/eop2midi <https://github.com/emizuki/eop2midi> · TypePiano 40 小节 C 大调资料页 <https://typepiano.org/melodies/the-moon-represents-my-heart>。

**秋日私语**：Everyone Piano《秋日私语-C调简单版》2 页完整双手 EOP 谱（Music-10298） <https://www.everyonepiano.cn/Music-10298.html> · emizuki/eop2midi <https://github.com/emizuki/eop2midi> · 你提供的 Tan8 参考页（成人易学难度版；仅首屏预览，未用作底稿） <https://www.tan8.com/yuepu-121518.html>。

**卡农**：你提供的 Tan8《卡农（成人易学难度版）》（曲谱编号 121629，画眉丸编配，完整 1/1 页） <https://www.tan8.com/yuepu-121629.html>；按该页五线谱与简谱对照逐音转写（数据在 `src/data/canon-tan8.json`）。

**梦中的婚礼**：Everyone Piano《梦中的婚礼-C调简版》EOP 文件（EOPM-316） <https://www.everyonepiano.cn/Eopm-316.html> · emizuki/eop2midi <https://github.com/emizuki/eop2midi> · 你提供的 Tan8 参考页（B♭ 调成人易学难度版；仅首屏预览，未用作底稿） <https://www.tan8.com/yuepu-121682.html>。

**Faded**：Piano Keyboard Notes《Faded – Piano Notes and Chords》 <https://www.pianokeyboardnotes.com/faded-piano.html> · MIDIPiano《Faded》完整双手谱（29 小节） <https://github.com/cmxl/MIDIPiano/blob/main/src/MIDIPiano/MusicSheets.cs> · Music With Patrina《Faded – 4 Chords, 5 Patterns》 <https://www.musicwithpatrina.com/blog/faded-alan-walker-piano-tutorial> · Méthode Tous à la musique《Apprendre à jouer l’introduction de Faded》 <https://methode.tousalamusique.com/piano-niv-1-apprendre-a-jouer-lintroduction-de-faded-alan-walker/> · Musicnotes“Faded”F♯ Major 曲目页 <https://www.musicnotes.com/sheetmusic/mtd.asp?ppn=MN0160271_D2> · Cifra Club 和弦页 <https://www.cifraclub.com/alan-walker/faded/>。

原曲版权归原作者及相关权利人所有；本包仅供个人学习交流，不是出版乐谱。指法只是建议：按自己的手调整，疼就停。

本仓库的代码与原创文档采用 [MIT License](../LICENSE)；曲谱、第三方素材和原曲分别归其权利人所有。
