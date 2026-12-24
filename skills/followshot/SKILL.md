---
name: followshot
description: Make a short product film for a README as one self-playing SVG. The mouse clicks through the real features, the camera follows it, and the file plays on GitHub by itself in light and dark. Use when someone wants a demo film, demo video, animated demo, product tour, hero animation or GIF for a README, a landing page or a repository, or says "show what my project does".
license: MIT
compatibility: Python 3.9 or newer, standard library only. Chrome, Chromium or Edge for looking at the result.
metadata:
  version: "0.2.0"
---

# followshot

You are the director. You read the project, choose what to show, write a small Python script, look at the frames, and put the film into the README.

`SKILL` below means the folder this file is in. Write its full path instead.

The commands are the same in bash, zsh, PowerShell and cmd. Run them from the project folder. **On Windows write `python` instead of `python3`** (or `py -3`, if that is what the machine has). Nothing needs to be installed, no variable needs to be set. On Windows, letters may be printed as `&#29255;`: copy them into the README as they are. If there is no Python 3.9 or newer, tell the user and stop: do not install it without asking.

**Every command ends with a suggested next step**, with the paths filled in for this machine. Follow it. What the user says comes first.

## 1. Read the project

```bash
python3 "SKILL/scripts/followshot.py" --project .
```

This lists the facts it finds: name, one line about it, languages, screenshots, accent colour, and where each one stands. Then read the README, the entry point, and the code behind the interface: button labels, command names, output text, colours. The film must look like the real thing. Use its real words and its real accent colour. If a screenshot exists, look at it.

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

Read `SKILL/references/api.md` (the whole interface, 5 minutes). Start from `SKILL/assets/example.py`: copy it into the project, for example to `docs/film.py`, and change it.

```bash
python3 "SKILL/scripts/followshot.py" docs/film.py
```

`followshot.py` runs your script, and `from followshot import Film` works in it. It writes `docs/demo-light.svg` and `docs/demo-dark.svg`. A wrong name is answered with the right one.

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
python3 "SKILL/scripts/check.py" docs/demo-light.svg --script docs/film.py
```

It finds words that do not fit, words on top of each other, a loop that jumps, things GitHub blocks, and files that are too large. It names the page, the second and the line to change. When nothing is wrong, it prints where the contact sheet is, every important moment in one picture, and what to look for on each page. **Open that picture and look at it.** If you can only open files inside the project, add `--sheet docs/sheet.png`, and delete that picture when you are done.

Go on until you would put the film on your own project. Usually two or three rounds. See single moments with `--at 4.2,5.1 --width 800 --cols 1`. Check the dark one too, once.

- **If you cannot see pictures**, add `--words`: it says what is in the picture at each moment.
- **If it says `NOT SEEN`**, the browser is missing or could not start. In a sandbox that is normal: drawing works there, a browser does not. Ask to run this one command outside the sandbox.

Never say you looked when you did not.

## 6. Put it into the README, and tell the user

The check prints the line for the README. Keep it on one line, or GitHub may take it apart. Keep the script in the project, so the film can be changed later. If a README exists in a second language, make the film once more with those words.

Then tell the user what each page shows, where the files are, and how to change a sentence: edit the script and run it again.
