---
name: followshot
description: Make a short product film for a README as one self-playing SVG. The mouse clicks through the real features, the camera follows it, and the file plays on GitHub by itself in light and dark. Use when someone wants a demo film, demo video, animated demo, product tour, hero animation or GIF for a README, a landing page or a repository, or says "show what my project does".
license: MIT
compatibility: Python 3.9 or newer, standard library only. Chrome, Chromium or Edge for looking at the result.
metadata:
  version: "0.2.2"
---

# followshot

You are the director. You read the project, choose what to show, write a small Python script, look at the frames, and put the film into the README.

`SKILL` below means the folder this file is in. Write its full path instead. Run the commands from the project folder, in any shell. **On Windows write `python` instead of `python3`** (or `py -3`). Nothing needs to be installed. If there is no Python 3.9 or newer, tell the user and stop: do not install it without asking.

**Every command ends with a suggested next step**, with the paths filled in for this machine. Follow it. What the user says comes first.

## 1. Read the project

```bash
python3 "SKILL/scripts/followshot.py" --project .
```

This lists the facts it finds. Then read the README, the entry point, and the code behind the interface: button labels, command names, output text, colours. The film must look like the real thing. Use its real words and its real accent colour. If a screenshot exists, look at it.

Never show a feature that does not exist, and never invent results ("10x faster", star counts, logos of real companies). People and data in the film are made up: first names only, no real addresses or keys.

## 2. Choose 3 features, 4 at most

Take the ones where **something visibly changes**. "Press undo, the text comes back" is a shot. "Fast and reliable" is not. Drop everything that needs explaining. A feature that works by itself needs no click: let the thing happen.

## 3. Write the storyboard

Show it to the user as a short table, then go on without waiting, unless they asked to approve it first.

| Page | What people read | What the hand does | What changes |
|---|---|---|---|
| 1 | Drop it in. | drags a file onto the window | the file opens |

- **One page, one idea**: one sentence plus one action. 3 to 4 pages, 15 to 25 seconds in total.
- **Five words or fewer** if you can, in the language of the README. Say what the user gets, not what the feature is called. "Undo anything.", not "Powerful undo system".
- The last page is the payoff: the finished thing, the number, the message that says done.

## 4. Draw it

Read `SKILL/references/api.md`, the whole interface. Copy `SKILL/assets/example.py` into the project, for example to `docs/film.py`, and change it.

```bash
python3 "SKILL/scripts/followshot.py" docs/film.py
```

What makes it good:

- **Start with a picture that already says something.** The first frame is what people see while scrolling. No empty windows.
- **Whole picture first, then closer.** The film opens wide on the title. The first click brings the camera in.
- **Begin each page where it happens**: `f.look(box)` right after `f.page(...)`, or `see=box` in its first click.
- **Frame whole things.** A box goes around the button *and* what it changes, with no word or card cut in half.
- **Keep the camera still when the next click is in the same place.** Pass the same `see=` box again.
- **Draw less.** Grey bars (`lines`) for text nobody needs. Real words only where the camera looks. Letters of 15 or more in close-ups.
- **One accent colour**, one solid button on screen. Everything else is grey.
- **Every action has an answer** within half a second: something appears, moves, turns green.
- **Give people time.** `wait(1)` to `wait(1.5)` after the thing that matters.
- Real shapes beat boxes: draw the plant, the waveform, the map. That is what people remember.

## 5. Look at it. Then fix it. Then look again

```bash
python3 "SKILL/scripts/check.py" docs/demo-light.svg --script docs/film.py
```

It finds what a program can find, and names the line to change. Whether the film is good, only you can see: **open the contact sheet it names and look at every page.** If you can only open files inside the project, add `--sheet docs/sheet.png`, and delete that picture when you are done. See single moments with `--at 4.2,5.1 --width 800 --cols 1`. Check the dark one too, once.

Go on until you would put the film on your own project. Usually two or three rounds. Never say you looked when you did not.

## 6. Put it into the README, and tell the user

The check prints the line for the README, and what to tell the user. Copy that line exactly as it is printed, in one piece, or GitHub may take it apart. Keep the script in the project, so the film can be changed later. If there is a README in a second language, make the film once more with those words.
