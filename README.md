# ON LOOP · 单曲循环

一个自包含、可离线运行的多曲目钢琴慢练工具：曲库切换、左右手分练、循环选段、当前小节五线谱/简谱、MIDI 键盘直弹、录制回放评分和 7 天练习计划。

> 把一小节，循环到好听。

**在线版：** <https://echo.engineer/onloop/>

![ON LOOP 界面](assets/onloop-screenshot.png)

## 功能

- 六首内置曲目：Summer、Faded、月亮代表我的心、秋日私语、卡农、梦中的婚礼。
- 选段慢练：按小节或范围循环，支持双手、只弹右手、只弹左手。
- 当前小节谱：每小节一张五线谱 + 简谱图，按本小节实际最高音动态留白；标题、说明和 `1 = C` 收在同一行左侧，谱面宽度上限 620px。
- 声音与节拍器：内置钢琴采样、预备拍、节拍器和可调 BPM 40–160。
- MIDI 键盘直接弹奏，支持录制、回放和错误位置评分。
- 曲库工程导入/导出：一个 `*.song.json` 就是一个完整曲目。
- 界面完全前端，单文件 `index.html` 可离线打开。

## 仓库结构

```text
assets/                 字体和界面截图
output/                 已构建的静态网站与六首曲目的谱图、工程
src/                    Python 生成脚本、曲谱数据和转写
.github/workflows/      GitHub Pages 自动部署
LICENSE                 MIT License
```

`output/index.html` 就是应用入口，所以 GitHub Pages 地址可以直接打开；旧文件名 `summer-practice.html` 会跳到它。

## 快速开始

直接打开 [在线版](https://echo.engineer/onloop/)，或在本机运行：

```bash
cd output
python3 -m http.server 8765 --bind 127.0.0.1
# 然后打开 http://127.0.0.1:8765/
```

使用 MIDI 键盘需要 Chrome / Edge 的 Web MIDI 支持，建议通过本地 HTTP 或 GitHub Pages 访问。

## 数据与谱面

曲谱是学习用整理与转写，不是出版社官方谱；原曲著作权归各权利人所有。各曲的来源、编配差异和“不是 Tan8 版本”的说明写在 [详细曲目说明](output/README.md) 中，工程字段格式见 [PROJECT_FORMAT.md](output/PROJECT_FORMAT.md)。

六首曲目、当前小节谱和长图都已内嵌进 [index.html](output/index.html)，运行时不需要联网。

## 重新构建

构建脚本在 `src/`。需要 Python、`mido`、Pillow、`rsvg-convert`，以及 macOS 自带中文字体（海报生成会用到）。完整顺序见 [output/README.md](output/README.md) 的“继续做下一首曲子 / 构建”部分。

## License

代码和原创文档采用 [MIT License](LICENSE)。曲谱、第三方素材和原曲分别归其权利人所有；本仓库不提供官方出版谱。
