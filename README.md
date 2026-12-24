<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg"><img src="docs/hero-light.svg" width="880" alt="followshot: you ask your agent for a film, it picks the shots, the camera follows the mouse through the product, and the picture stays sharp when you zoom in"></picture></p>

<p align="center"><b>I fixed blurry, oversized README GIFs.</b> One self-playing SVG where the camera follows the mouse.<br>English · <a href="README.zh-CN.md">中文</a></p>

Say one sentence to your coding agent: Claude Code, Codex, Cursor, Gemini CLI, DeepSeek Harness, or any other that reads [Agent Skills](https://agentskills.io). It reads your project, picks the three features worth showing, draws the screens and films them. The film above was made this way.

## How is this different from other video-from-code tools?

Most of them make **videos**, with music, voice or footage, for YouTube, X or a launch page. followshot makes one thing: **a film that plays inside your README**. It is sharp at any size, comes in light and dark, and is small: 36 to 133 KB for the ones on this page.

| | You get | You need | Best for |
|---|---|---|---|
| **followshot** | SVG that plays by itself | Python | the top of a README |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | MP4, WebM, MOV, GIF | Node.js and FFmpeg, or their browser app | edited videos, captions, footage |
| [Remotion](https://github.com/remotion-dev/remotion) | MP4, WebM, GIF and more | Node.js and React | videos made in bulk, video apps |
| [Cinetic](https://github.com/Leonxlnx/cinetic) | MP4 with music and sound | Python packages and FFmpeg | launch films |
| [VHS](https://github.com/charmbracelet/vhs) | GIF, MP4, WebM | FFmpeg | recording a real terminal |

<sub>From each project's own pages, December 2026.</sub>

And the camera is the point: it follows the mouse, moves in where it clicks and pulls back at the end. There are no keyframes to write. Need sound, a voice or a clip for social media? Use one of the others.

## Install

```bash
npx skills add chen256843-arch/followshot
```

Then, in your project:

> Make a demo film for my README.

| Your agent | How to install | Tried |
|---|---|:---:|
| Claude Code, Codex, Gemini CLI, OpenCode, Qwen Code, Kimi Code, DeepSeek Harness | the line above | ✓ |
| Cursor, GitHub Copilot, Windsurf, Cline, Roo Code, Zed and [more](https://github.com/vercel-labs/skills/blob/main/docs/agents.md) | the line above | – |
| Trae, CodeBuddy, Lingma, Continue | the line above, plus its name, such as `-a trae` | – |

<sub>✓: installed on a Mac, and the agent finds followshot. –: on the list of the <code>skills</code> tool, but not tried here.</sub>

**No Node, or an agent without skills?** Say this instead:

> Download https://github.com/chen256843-arch/followshot and copy its folder `skills/followshot` to `.agents/skills/followshot` here. Then follow the `SKILL.md` in it and make a demo film for my README.

You need Python 3.9 or newer, and nothing else. With Chrome, Chromium or Edge on the machine, the agent can also look at its own film and fix it.

<details><summary>Other ways to install</summary>

**Claude Code plugin**

```
/plugin marketplace add chen256843-arch/followshot
/plugin install followshot@followshot
```

**Gemini CLI, by itself**

```bash
gemini skills install https://github.com/chen256843-arch/followshot.git --path skills/followshot
```

**For all your projects**: add `-g` to the first line.

**By hand**: copy the folder [`skills/followshot`](skills/followshot) to where your agent keeps skills. That is `.claude/skills/` for Claude Code, and `.agents/skills/` for most others. If your agent has no skills, add this line to `AGENTS.md`, or to the file it reads instead:

```
To make or change the demo film in the README, follow .agents/skills/followshot/SKILL.md.
```

</details>

## Films

A web app, a desktop app, a command line tool and a phone app. None of them exists. Click a film to read its script.

<p align="center"><a href="films/halfpast.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/halfpast-dark.svg"><img src="docs/films/halfpast-light.svg" width="410" alt="Halfpast, a web app: a line is dragged across four time zones until everyone is awake, then the meeting is booked"></picture></a> <a href="films/quietly.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/quietly-dark.svg"><img src="docs/films/quietly-light.svg" width="410" alt="Quietly, a desktop app: a recording is dropped into a window and a slider takes the noise out"></picture></a></p>
<p align="center"><a href="films/deadwood.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/deadwood-dark.svg"><img src="docs/films/deadwood-light.svg" width="410" alt="Deadwood, a command line tool: one command finds four unused files, one key removes them"></picture></a> <a href="films/sprig.py"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/films/sprig-dark.svg"><img src="docs/films/sprig-light.svg" width="410" alt="Sprig, a phone app: a thirsty plant is watered with one tap and stands up again"></picture></a></p>

## It tells your agent what to do next

Whatever agent you use, every command ends with the next step. The agent does not have to guess.

| When | What the agent is told |
|---|---|
| It starts | the name, description, screenshots and colours in your project, and where each one was found |
| The film is drawn | the command that checks it, ready to copy |
| The check finds a problem | the page, the second, the line in the script, and how to fix it |
| The check finds nothing | which picture to open, and what to look for on each page |
| It cannot see pictures | the same moments in words, and to tell you that it has not seen the film |
| It writes a wrong name | the right one: `Did you mean click?` |
| All is well | the line for your README, and what to tell you |

A real answer, for a film with two mistakes in it:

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

The hints are short and only about the film. `--quiet` turns them off.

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

Browser, desktop, phone and terminal windows are ready to use, and so are buttons, sliders, switches, menus, chat bubbles, notifications, charts and 56 icons. The timing, the ending and the loop take care of themselves. Everything is in [one page](skills/followshot/references/api.md).

Changed a word? Run it again. On Windows, write `python` instead of `python3`:

```bash
python3 .agents/skills/followshot/scripts/followshot.py docs/film.py
```

## Good to know

- The film is a drawing of your product, not a recording. It shows what you tell it to show, so keep it true.
- People who ask their system for less motion see a still picture.
- Letters use the fonts of each computer, so they look slightly different on Windows and Mac.

## License

[MIT](LICENSE). The films you make are yours.
