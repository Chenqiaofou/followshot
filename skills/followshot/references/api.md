# The whole interface

## Three rules

1. **Drawing** methods start with `x, y`, measured inside the thing you call them on, and return the new thing. Later things lie on top.
2. **Orders** (`show`, `hide`, `to`, `say`, `look`) start *now* and take no time. Only the hand, typing and `wait` move the clock. Use `delay=` to start later than now.
3. A thing whose first order is `show()` is **hidden until then**. After the last page everything goes back to the start by itself, so never write a reset.

## The film

```python
from followshot import Film

f = Film(name, tagline, accent='#3F6FF6', layout='top', pointer='mouse', logo='leaf', lang='en')
```

- `accent`: `'#RRGGBB'`, or `(light, dark)`. `logo`: an icon name, or your own SVG on a 64 by 64 grid.
- `layout='top'`: the sentence above, the picture below. For windows. Draw a world about 780 wide and 400 high.
- `layout='side'`: the sentence on the left. For phones. Draw one `phone(0, 0)`. `\n` in a sentence breaks the line.
- `pointer='touch'`: a finger instead of a mouse.

Draw the opening picture first. Then `f.page(...)` starts the first page (the title stays up for 1.5 s before it).

| Direct | |
|---|---|
| `f.page('Drop it in.')` | the next sentence; what follows belongs to it |
| `f.click(thing, see=, zoom=, at=None, still=False)` | go there and click. A small thing with words is clicked at its lower right, so they stay readable; `at=(.5, .5)` is the middle. `f.tap` is the same. `see`: what the camera frames, a thing or a box `(x, y, w, h)` in the world. Without it the camera goes to the thing, or stays if the thing is already well in the picture |
| `f.point(thing, ...)` | go there, do not click |
| `f.drag(thing, dx, dy, time=.9, see=)` | pick up and move, counted from where it is now |
| `f.slide(slider, .8, time=.9, see=)` | drag a slider to a value from 0 to 1 |
| `f.type(field, 'words', speed=.055, see=)` | type into a `field`. Returns the text (`.hide()`, `.caret.hide()`) |
| `f.run(term, 'command', see=)` | type into a `terminal` and press return |
| `f.look(thing or box, zoom=, time=)` | move only the camera. All of a box stays in the picture; about 2:1 fills it best |
| `f.home()` | back to the whole picture |
| `f.wait(1.2)` | let people look |
| `f.save('docs/demo')` | write both files. The ending (pull back, title) is added for you |

Move other things together with a drag:

```python
with f.slide(volume, .1, 1.4, see=box) as together:
    together(wave, tall=.1, opacity=.5)
    number.run(10, 1.4, how='sine')
```

## Orders, for everything you draw

| | |
|---|---|
| `.show(how='fade', delay=0, time=None)` | `fade`, `pop` (menus, bubbles, tags), `rise` (cards), `slide` (notifications), `draw` (lines with a stroke), `grow` (bars), `wipe` |
| `.hide(how='fade', delay=0)` | `fade`, `pop`, `slide` |
| `.to(delay=0, time=.45, how='smooth', dx=, dy=, scale=, wide=, tall=, turn=, opacity=, draw=)` | change to. `dx`, `dy` count from where it was drawn. `how`: `smooth`, `sine`, `out`, `pop`, `linear` |
| `.start(dx=, opacity=, turn=, ...)` | how it looks at the beginning, if not as drawn |
| `.say('new words', delay=0, color=None)` | change what a text says |
| `.pivot(x, y)` | the point that stays still when it turns or grows (the middle, otherwise) |
| `.loop('spin' or 'blink', 'breathe', 'sway', 'bob', period)` | never stops |
| `.mask(r)` | cut off what lies outside its box |

## Drawing, on the film or on any thing

Shapes: `rect(x, y, w, h, r, fill, stroke, thick)` · `circle(x, y, r, fill)` (x, y is the middle) · `line(x, y, x2, y2, color, thick)` · `path(x, y, d, fill, stroke, thick, w, h)` · `icon(x, y, name, size, color)` · `add(x, y, w, h, svg)` a group, or your own SVG (colours: `f.color('ink')`)

Words: `text(x, y, words, size=15, color='ink', weight=400, align='left', mono=False, limit=None)`. `y` is the line the letters stand on, `limit` wraps, words can be `[('ok ', 'green'), ('done', 'sub')]` · `lines(x, y, [200, 160, 180])` grey bars

Windows: `browser(x, y, w, h, 'url')` content below y=48 · `window(x, y, w, h, 'title', side=0)` content below y=42 · `phone(x, y, w=270, h=560)` returns the screen, content below y=48 · `terminal(x, y, w, h, 'title', size=15)`, then `f.run(term, 'cmd')` and `term.print('text')` or `term.print([('ok ', 'green'), 'done'], delay=.2, skip=1)`; colours: green, red, amber, blue, dim, ink. What you print before the first page is already there when the film opens: `term.print([('❯ ', 'green'), 'npm test'])`. `term.line_y(term.row)` is where the next line stands, x starts at 22

| Pieces | |
|---|---|
| `card(x, y, w, h, r=14)` | a panel with a shadow |
| `button(x, y, 'Save', icon=None, look='solid', size=15)` | `solid`, `dark`, `soft`, `plain`. `.say('Saved', icon='check')` changes the word, not the width: give `w=` if the new one is longer |
| `field(x, y, w, 'hint', h=40, icon=None)` | an input, for `f.type` |
| `toggle(x, y, on=False, color='green')` | `.turn(True)` |
| `slider(x, y, w, value)` | for `f.slide` |
| `progress(x, y, w, value=0)` | `.fill.to(wide=1, time=2)` |
| `spinner(x, y, r)` | turns by itself |
| `bubble(x, y, 'words', mine=False)` | chat. With `mine=True`, x is the right edge |
| `notice(x, y, 'Title', 'body', icon='check')` | a notification, `.show('slide')` |
| `menu(x, y, ['Copy', ('trash', 'Delete')])` | `.rows[1]` to click, `.pick(1)` moves the highlight |
| `tag(x, y, 'Ready', color='green', icon=None)` | a small pill |
| `app(x, y, 'leaf', size=44)` · `avatar(x, y, r, 'Mei', color)` | an app icon · a round portrait with a letter |
| `count(x, y, 0, size=30, form='{:,.0f}')` | `.run(1204, time=1)` counts |
| `chart(x, y, w, h, values)` | a line, `.show('draw')` |
| `bars(x, y, w, h, values)` | `.show_all()` |

Every thing knows `.x .y .w .h`. Compose: `row = win.add(20, 100, 300, 40)`, then `row.text(0, 26, ...)`.

Colours, right in light and dark: `ink sub faint line hover panel side bg accent soft on green red amber white black`. Or `'#RRGGBB'`, or `(light, dark)`.

Icons: arrow bell bolt branch calendar camera chart check clock cloud code copy dots down download drop eye file film folder gear globe heart home image leaf left link lock mail menu message mic minus moon pause pin play plus redo right search send sliders sparkle star sun terminal trash undo up upload user video wave x

## When something looks wrong

- **A click lands beside the thing**: the thing has no size. Give `add()` its `w` and `h`.
- **The camera does not go close**: the `see` box is too tall. The picture is about 880 by 422 (`top`) or 528 by 540 (`side`).
- **Something is there too early**: its first order is not `show()`.
- **Something should be gone**: `hide()` it; a later `show()` brings it back.
- **A thing covers another**: it was drawn later. Draw the one below first, and `show()` it when you need it.
- **The film stutters**: no blur filters, no pictures, fewer than 200 moving things.
