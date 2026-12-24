---
name: followshot
description: Make a short product film for a README as one self-playing SVG. The mouse clicks through the real features, the camera follows it, and the file plays on GitHub by itself in light and dark. Use when someone wants a demo film, demo video, animated demo, product tour, hero animation or GIF for a README, a landing page or a repository, or says "show what my project does".
license: MIT
compatibility: Python 3.9 or newer, standard library only. Chrome, Chromium or Edge for looking at the result.
metadata:
  version: "0.1.0"
---

# followshot

You are the director. You read the project, choose what to show, write a small Python script, look at the frames, and put the film into the README.

`SKILL` below means the folder this file is in.

## 1. Read the project

Read the README, the entry point, and the code behind the interface: button labels, command names, output text, colours. The film must look like the real thing. Use its real words and its real accent colour. If a screenshot exists, look at it.

Never show a feature that does not exist, and never invent results ("10x faster", star counts, logos of real companies). People and data in the film are made up: first names only, no real addresses or keys.

## 2. Choose 3 features, 4 at most

Take the ones where **something visibly changes** when the user does something. "Press undo, the text comes back" is a shot. "Fast and reliable" is not. Drop everything that needs explaining.

## 3. Write the storyboard

Show it to the user as a short table, then go on without waiting, unless they asked to approve it first.

| Page | What people read | What the hand does | What changes |
|---|---|---|---|
| 1 | Drop it in. | drags a file onto the window | the file opens |

- **One page, one idea.** A page is one sentence plus one action.
- **Five words or fewer** if you can. Say what the user gets, not what the feature is called. "Undo anything.", not "Powerful undo system".
- Use the language of the README.
- 3 to 4 pages, 15 to 25 seconds in total.
- The last page is the payoff: the finished thing, the number, the message that says done.

## 4. Draw it

Read `SKILL/references/api.md` (the whole interface, 5 minutes). Start from `SKILL/assets/example.py`: copy it into the project, for example to `docs/film.py`, and change it. Do not call your script `followshot.py`.

```bash
PYTHONPATH="SKILL/scripts" python3 docs/film.py
```

It writes `docs/demo-light.svg` and `docs/demo-dark.svg`, and prints warnings and the lines for the README.

What makes it good:

- **Start with a picture that already says something.** The first frame is what people see while scrolling. No empty windows.
- **Whole picture first, then closer.** The film opens wide on the title. The first click brings the camera in. Go closer only where the hand is.
- **Keep the camera still when the next click is in the same place.** Pass the same `see=` box again.
- **Draw less.** Grey bars (`lines`) for text nobody needs. Real words only where the camera looks. Letters of 15 or more in close-ups.
- **One accent colour**, one solid button on screen. Everything else is grey.
- **Every action has an answer** within half a second: something appears, moves, turns green.
- **Give people time.** `wait(1)` to `wait(1.5)` after the thing that matters. If you have to read it twice, wait longer.
- Real shapes beat boxes: draw the plant, the waveform, the map. That is what people remember.

## 5. Look at it. Then fix it. Then look again

```bash
python3 "SKILL/scripts/check.py" docs/demo-light.svg
```

It finds words that do not fit, words on top of each other, a loop that jumps, things GitHub blocks, and files that are too large. It also writes a contact sheet, every important moment in one picture, and prints where it is. **Open that picture and look at it.** Ask yourself:

- Can I tell what happens on each page from its frame alone?
- Is the thing that changes in the middle, and large?
- Is anything cut off, too empty, or too full? Is the mouse on what it clicks?
- Does the last frame before the title show the payoff?

Fix and check until it says OK and you would put it on your own project. Usually two or three rounds. See single moments with `--at 4.2,5.1 --width 800 --cols 1`. Check the dark one too, once. If no browser is found, say so to the user instead of claiming you looked.

## 6. Put it into the README

Right under the title, before the first paragraph. GitHub picks light or dark:

```html
<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/demo-dark.svg"><img src="docs/demo-light.svg" width="880" alt="What the film shows, in one sentence"></picture></p>
```

Keep it on one line, or GitHub may take it apart. Keep the script in the project, so the film can be changed later. If a README exists in a second language, make the film once more with those words.

## 7. Tell the user

Three things: what each page shows, where the files are, and how to change a sentence (edit the script, run it again). To see it move, open the SVG in a browser.
