"""A film for a made-up notes app. Copy this into your project, change the words, the window and the clicks.

    python3 path/to/followshot/scripts/followshot.py docs/film.py        (Windows: python instead of python3)
"""
from pathlib import Path

from followshot import Film

f = Film('Jotter', 'Notes that file themselves.', accent='#E0703A', logo='sparkle')

# 1. The opening picture. Everything drawn here is there from the first second.
win = f.window(0, 0, 720, 392, 'Jotter', side=190)
notes = win.menu(12, 56, [('folder', 'Work'), ('folder', 'Home'), ('folder', 'Recipes')], w=166)
note = win.card(214, 64, 482, 190, 14)
note.text(20, 40, 'Pancakes', 22, weight=700)
note.lines(20, 62, [400, 360, 420, 250], gap=24)
save = win.button(596, 334, 'File it', 'sparkle', size=16)

# 2. The first page: one sentence, one action, one answer.
f.page('Write. Click. Filed.')
f.click(save, see=(200, 150, 520, 242))
note.to(scale=.3, dx=-330, dy=-20, time=.7)
note.hide(delay=.55)
f.look((0, 40, 520, 250))                                # the camera goes where the note goes
f.wait(1.3)

# 3. The second page shows where it went.
f.page('It knows where it goes.')
f.look((0, 40, 420, 200))
notes.pick(2)
found = notes.rows[2].tag(96, 7, '+1', 'accent').show('pop', delay=.5)
f.wait(1.8)

# 4. The payoff.
f.page('Find it in a second.')
field = win.field(214, 64, 482, 'Search your notes', h=44, size=17, icon='search')
field.show('rise')
f.type(field, 'eggs', see=(196, 44, 524, 250))
hit = win.card(214, 122, 482, 84, 14)
hit.text(20, 34, 'Pancakes', 19, weight=600)
hit.text(20, 60, ['2 ', ('eggs', 'accent'), ', 300 g flour, 500 ml milk'], 16, 'sub')
hit.tag(394, 28, 'Recipes', 'accent', 14)
hit.show('rise', delay=.1)
f.wait(2)

f.save(Path(__file__).resolve().parent / 'demo')
