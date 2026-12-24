<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg"><img src="docs/hero-light.svg" width="880" alt="followshot: you ask your agent for a film, it picks the shots, the camera follows the mouse through the product, and the picture stays sharp when you zoom in"></picture></p>

<p align="center"><b>I fixed blurry, oversized README GIFs.</b> One self-playing SVG where the camera follows the mouse.<br>English · <a href="README.zh-CN.md">中文</a></p>

Say one sentence to Claude Code, Codex, Cursor or another coding agent. It reads your project, picks the three features worth showing, draws the screens and films them. The mouse clicks, the camera follows. The film above was made this way.

## Install

```bash
npx skills add chen256843-arch/followshot
```

Then, in your project:

> Make a demo film for my README.

<details><summary>Other ways to install</summary>

**Claude Code plugin**

```
/plugin marketplace add chen256843-arch/followshot
/plugin install followshot@followshot
```

**By hand**: copy the folder [`skills/followshot`](skills/followshot) to where your agent keeps skills, such as `~/.claude/skills/` for Claude Code.

You need Python 3.9 or newer, and nothing else. With Chrome, Chromium or Edge on the machine, the agent can also look at its own film and fix it.

</details>

## Films

A web app, a desktop app, a command line tool and a phone app. None of them exists. Click a film to read its script.

<p align="center"><a href="films/halfpast.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/halfpast-dark.svg"><img src="docs/films/halfpast-light.svg" width="410" alt="Halfpast, a web app: a line is dragged across four time zones until everyone is awake, then the meeting is booked"></picture></a> <a href="films/quietly.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/quietly-dark.svg"><img src="docs/films/quietly-light.svg" width="410" alt="Quietly, a desktop app: a recording is dropped into a window and a slider takes the noise out"></picture></a></p>
<p align="center"><a href="films/deadwood.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/deadwood-dark.svg"><img src="docs/films/deadwood-light.svg" width="410" alt="Deadwood, a command line tool: one command finds four unused files, one key removes them"></picture></a> <a href="films/sprig.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/sprig-dark.svg"><img src="docs/films/sprig-light.svg" width="410" alt="Sprig, a phone app: a thirsty plant is watered with one tap and stands up again"></picture></a></p>

## Why not a GIF or a video?

The same four films, measured:

| | SVG | GIF | MP4 |
|---|---:|---:|---:|
| Halfpast, 17 s | **58 KB** | 5.2 MB | 1.7 MB |
| Quietly, 20 s | **51 KB** | 10.3 MB | 2.4 MB |
| Deadwood, 18 s | **36 KB** | 6.2 MB | 2.0 MB |
| Sprig, 18 s | **57 KB** | 8.0 MB | 2.0 MB |
| Plays by itself in a README | yes | yes | no |
| Sharp on every screen | yes | no | no |
| Light and dark | yes | two files of that size | no |
| Changing a word | edit one line | film it again | film it again |

<sub>GIF: 880 px wide, 15 frames a second, 256 colours. MP4: 1760 px wide, 30 frames a second, H.264 at crf 20. Measure it yourself with <a href="tools/compare.py"><code>tools/compare.py</code></a>.</sub>

## The script

Your agent writes it. It is short enough to change by hand:

```python
from followshot import Film

f = Film("Halfpast", "Meeting times that suit everyone.", accent="#0F8A6A", logo="clock")

win = f.browser(0, 0, 780, 404, "halfpast.app")       # draw the opening picture
book = win.button(596, 72, "Book 1:30 PM", size=16)

f.page("One click. Booked.")                          # one sentence
f.click(book)                                         # the mouse goes there, the camera follows
book.say("Booked", icon="check")
win.notice(500, 130, "Booked", "Four people invited").show("slide")
f.wait(1.5)

f.save("docs/demo")                                   # demo-light.svg and demo-dark.svg
```

Browser, desktop, phone and terminal windows are ready to use, and so are buttons, sliders, switches, menus, chat bubbles, notifications, charts and 56 icons. The camera, the timing, the ending and the loop take care of themselves. Everything is in [one page](skills/followshot/references/api.md).

A second small tool looks at the film before you do. It puts every important moment into one picture, and finds words that do not fit, a loop that jumps, and things GitHub would block:

```bash
python3 skills/followshot/scripts/check.py docs/demo-light.svg
```

## Good to know

- The film is a drawing of your product, not a recording. It shows what you tell it to show, so keep it true.
- People who ask their system for less motion see a still picture.
- Letters use the fonts of each computer, so they look slightly different on Windows and Mac.
- Social networks do not accept SVG. For those, record the screen.

## License

[MIT](LICENSE). The films you make are yours.
