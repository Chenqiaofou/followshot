<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/hero-zh-dark.svg"><img src="docs/hero-zh-light.svg" width="880" alt="followshot：跟 AI 助手说一句话，它挑好镜头，镜头跟着鼠标走过产品，放大看画面还是清楚"></picture></p>

<p align="center"><b>我解决了 README 动图又糊又大的问题。</b>一个 SVG 文件，在 GitHub 上自己播，镜头跟着鼠标走。<br><a href="README.md">English</a> · 中文</p>

跟 Claude Code、Codex、Cursor 或别的 AI 编程助手说一句话就行。它会读你的项目，挑出最值得演的三个功能，把界面画出来，再拍成短片：鼠标去点，镜头跟着走。上面这部就是这么做的。

## 安装

```bash
npx skills add chen256843-arch/followshot
```

然后在你的项目里说：

> 给我的 README 做个演示短片。

<details><summary>别的装法</summary>

**Claude Code 插件**

```
/plugin marketplace add chen256843-arch/followshot
/plugin install followshot@followshot
```

**手动**：把 [`skills/followshot`](skills/followshot) 这个文件夹复制到助手放技能的地方，比如 Claude Code 是 `~/.claude/skills/`。

只需要 Python 3.9 或更新的版本，别的都不用装。电脑上有 Chrome、Chromium 或 Edge 的话，助手还能自己看片、自己改。

</details>

## 样片

网页、桌面软件、命令行、手机 App 各一部，产品都是虚构的。点一下就能看脚本。

<p align="center"><a href="films/halfpast.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/halfpast-zh-dark.svg"><img src="docs/films/halfpast-zh-light.svg" width="410" alt="Halfpast，网页应用：把线拖过四个时区，拖到大家都醒着，会就订好了"></picture></a> <a href="films/quietly.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/quietly-zh-dark.svg"><img src="docs/films/quietly-zh-light.svg" width="410" alt="Quietly，桌面软件：把录音拖进窗口，一拉滑块，杂音就没了"></picture></a></p>
<p align="center"><a href="films/deadwood.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/deadwood-zh-dark.svg"><img src="docs/films/deadwood-zh-light.svg" width="410" alt="Deadwood，命令行工具：一条命令找出四个没人用的文件，按一个键就删掉"></picture></a> <a href="films/sprig.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/sprig-zh-dark.svg"><img src="docs/films/sprig-zh-light.svg" width="410" alt="Sprig，手机 App：点一下，渴了的植物就喝饱水站起来了"></picture></a></p>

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

浏览器、桌面窗口、手机、终端都是现成的，按钮、滑块、开关、菜单、聊天气泡、通知、图表和 56 个图标也是。镜头、节奏、结尾和循环都会自动处理。全部用法写在[一页纸](skills/followshot/references/api.md)里（英文）。

还有个小工具会替你先看一遍片子：把每个重要的瞬间拼成一张图，查出放不下的字、接不上的循环，还有会被 GitHub 拦掉的东西：

```bash
python3 skills/followshot/scripts/check.py docs/demo-light.svg
```

## 要知道的几件事

- 短片是画出来的，不是录屏。你让它演什么它就演什么，所以别演没有的功能。
- 系统里开了「减少动态效果」的人，看到的是一张静止的图。
- 文字用的是每台电脑自己的字体，Windows 和 Mac 上看着会有一点点不同。
- 社交网站不收 SVG。要发到那里，就录个屏。

## 许可

[MIT](LICENSE)。你做出来的短片归你自己。
