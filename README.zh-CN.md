<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/hero-zh-dark.svg"><img src="docs/hero-zh-light.svg" width="880" alt="followshot：跟 AI 助手说一句话，它挑好镜头，镜头跟着鼠标走过产品，放大看画面还是清楚"></picture></p>

<p align="center"><b>我解决了 README 动图又糊又大的问题。</b>一个 SVG 文件，在 GitHub 上自己播，镜头跟着鼠标走。<br><a href="README.md">English</a> · 中文</p>

跟你的 AI 编程助手说一句话就行：Claude Code、Codex、Cursor、Gemini CLI、DeepSeek Harness，或者别的支持 [Agent Skills](https://agentskills.io) 的工具。它会读你的项目，挑出最值得演的三个功能，把界面画出来，再拍成短片。上面这部就是这么做的。

## 和其他用代码拍片的项目有什么不同？

它们大多做的是**视频**，配乐、配音、剪素材，发到视频网站或发布页。followshot 只做一件事：**能在 README 里自己播放的短片**。放多大都清楚，分深浅色，而且很小：本页这几部是 36～133 KB。

| | 做出来的是 | 需要装 | 最适合 |
|---|---|---|---|
| **followshot** | 会自己播的 SVG | Python | README 最上面 |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | MP4、WebM、MOV、GIF | Node.js 和 FFmpeg，或用它的网页版 | 剪辑、加字幕、用实拍素材 |
| [Remotion](https://github.com/remotion-dev/remotion) | MP4、WebM、GIF 等 | Node.js 和 React | 批量出视频、做视频类应用 |
| [Cinetic](https://github.com/Leonxlnx/cinetic) | 带配乐和音效的 MP4 | 几个 Python 库和 FFmpeg | 产品发布片 |
| [VHS](https://github.com/charmbracelet/vhs) | GIF、MP4、WebM | FFmpeg | 录真实的终端 |

<sub>2026 年 12 月查自各项目自己的页面。</sub>

重点在镜头：它跟着鼠标走，要点的地方自己推近，最后拉远收尾，不用写关键帧。要声音、配音，或者要发抖音、B 站，用上面那几个更合适。

## 安装

```bash
npx skills add chen256843-arch/followshot
```

然后在你的项目里说：

> 给我的 README 做个演示短片。

| 你用的工具 | 怎么装 | 试过 |
|---|---|:---:|
| Claude Code、Codex、Gemini CLI、OpenCode、Qwen Code、Kimi Code、DeepSeek Harness | 上面那一行 | ✓ |
| Cursor、GitHub Copilot、Windsurf、Cline、Roo Code、Zed 和[更多](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) | 上面那一行 | – |
| Trae、CodeBuddy、通义灵码、Continue | 上面那一行，后面加上它的名字，比如 `-a trae` | – |

<sub>✓：在 Mac 上装好后，工具能找到 followshot。–：在 <code>skills</code> 的支持名单里，但还没在这里试过。</sub>

**没装 Node，或者工具不支持技能？** 改成说这句：

> 下载 https://github.com/chen256843-arch/followshot ，把里面的 `skills/followshot` 文件夹复制到这里的 `.agents/skills/followshot`，然后照里面的 `SKILL.md` 给我的 README 做个演示短片。

只需要 Python 3.9 或更新的版本，别的都不用装。电脑上有 Chrome、Chromium 或 Edge 的话，助手还能自己看片、自己改。

<details><summary>别的装法</summary>

**Claude Code 插件**

```
/plugin marketplace add chen256843-arch/followshot
/plugin install followshot@followshot
```

**Gemini CLI，不用 `npx skills`**

```bash
gemini skills install https://github.com/chen256843-arch/followshot.git --path skills/followshot
```

**所有项目都能用**：在第一行后面加 `-g`。

**手动**：把 [`skills/followshot`](skills/followshot) 这个文件夹复制到助手放技能的地方。Claude Code 是 `.claude/skills/`，其他大多是 `.agents/skills/`。工具不支持技能的话，在 `AGENTS.md`（或它会读的说明文件）里加一行：

```
要做或修改 README 里的演示短片，照 .agents/skills/followshot/SKILL.md 做。
```

</details>

## 样片

网页、桌面软件、命令行、手机 App 各一部，产品都是虚构的。点一下就能看脚本。

<p align="center"><a href="films/halfpast.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/halfpast-zh-dark.svg"><img src="docs/films/halfpast-zh-light.svg" width="410" alt="Halfpast，网页应用：把线拖过四个时区，拖到大家都醒着，会就订好了"></picture></a> <a href="films/quietly.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/quietly-zh-dark.svg"><img src="docs/films/quietly-zh-light.svg" width="410" alt="Quietly，桌面软件：把录音拖进窗口，一拉滑块，杂音就没了"></picture></a></p>
<p align="center"><a href="films/deadwood.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/deadwood-zh-dark.svg"><img src="docs/films/deadwood-zh-light.svg" width="410" alt="Deadwood，命令行工具：一条命令找出四个没人用的文件，按一个键就删掉"></picture></a> <a href="films/sprig.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/sprig-zh-dark.svg"><img src="docs/films/sprig-zh-light.svg" width="410" alt="Sprig，手机 App：点一下，渴了的植物就喝饱水站起来了"></picture></a></p>

## 它会告诉 AI 下一步做什么

不管你用哪家工具，每条命令跑完都会说下一步该做什么，AI 不用猜。

| 什么时候 | 告诉 AI 什么 |
|---|---|
| 刚开始 | 你项目的名字、简介、截图和颜色，各是在哪个文件里找到的 |
| 画完了 | 检查用的命令，复制就能跑 |
| 检查出问题 | 第几页、第几秒、脚本第几行，怎么改 |
| 检查没问题 | 打开哪张图，每一页要看什么 |
| AI 看不了图片 | 用文字写出同样的画面，并让它告诉你「没有看过片子」 |
| 名字写错了 | 正确的写法：`Did you mean click?`（你是不是想写 click？） |
| 全部做好 | 放进 README 的那一行，还有该向你说明什么 |

一段真实的输出，这部片子里有两处错（程序说的是英文）：

```
PROBLEM  demo-light  34 KB, 12.22 s, 31 animations
  x page 3, 8.37 s, line 41: "2 eggs, 300 g flour, 500 ml milk, a pin…" is 126 px too wide for its box
    fix: make the box 616 wide instead of 482 (w), the letters smaller (size), or say less
  x page 3, 8.37 s, line 40: "Pancakes" and "Recipes" (line 42) are on top of each other
    fix: move one of them 20 px up or down, or hide() the old one when the new one comes

Suggested next step: change docs/film.py, draw again, check again
  python3 .agents/skills/followshot/scripts/followshot.py docs/film.py
  python3 .agents/skills/followshot/scripts/check.py docs/demo-light.svg --script docs/film.py
```

提示很短，只说和短片有关的事。不想看就加 `--quiet`。

## 为什么不用 GIF 或视频？

同样四部片子，实际测出来的大小：

| | SVG | GIF | MP4 |
|---|---:|---:|---:|
| Halfpast，17 秒 | **58 KB** | 5.2 MB | 1.7 MB |
| Quietly，20 秒 | **51 KB** | 10.3 MB | 2.4 MB |
| Deadwood，18 秒 | **36 KB** | 6.2 MB | 2.0 MB |
| Sprig，18 秒 | **57 KB** | 8.0 MB | 2.0 MB |
| 在 README 里自己播 | 会 | 会 | 不会 |
| 什么屏幕都清楚 | 是 | 不是 | 不是 |
| 分深浅色 | 能 | 要放两个这么大的文件 | 不能 |
| 改一个字 | 改一行 | 重新录 | 重新录 |

<sub>GIF：880 像素宽，每秒 15 帧，256 色。MP4：1760 像素宽，每秒 30 帧，H.264，crf 20。想自己测：<a href="tools/compare.py"><code>tools/compare.py</code></a>。</sub>

## 脚本长什么样

助手会替你写。它很短，手动改也不难：

```python
from followshot import Film

f = Film("Halfpast", "找一个大家都醒着的时间开会。", accent="#0F8A6A", logo="clock", lang="zh")

win = f.browser(0, 0, 780, 404, "halfpast.app")       # 先画好开场的画面
book = win.button(596, 72, "订 13:30", size=16)

f.page("点一下，订好了。")                               # 一句话
f.click(book)                                         # 鼠标过去点，镜头跟着
book.say("订好了", icon="check")
win.notice(500, 130, "订好了", "四个人都收到邀请了").show("slide")
f.wait(1.5)

f.save("docs/demo")                                   # 生成 demo-light.svg 和 demo-dark.svg
```

浏览器、桌面窗口、手机、终端都是现成的，按钮、滑块、开关、菜单、聊天气泡、通知、图表和 56 个图标也是。节奏、结尾和循环都会自动处理。全部用法写在[一页纸](skills/followshot/references/api.md)里（英文）。

改了字，再跑一遍就行。Windows 上把 `python3` 换成 `python`：

```bash
python3 .agents/skills/followshot/scripts/followshot.py docs/film.py
```

## 要知道的几件事

- 短片是画出来的，不是录屏。你让它演什么它就演什么，所以别演没有的功能。
- 系统里开了「减少动态效果」的人，看到的是一张静止的图。
- 文字用的是每台电脑自己的字体，Windows 和 Mac 上看着会有一点点不同。

## 许可

[MIT](LICENSE)。你做出来的短片归你自己。
