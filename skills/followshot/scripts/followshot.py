"""followshot: product films for a README, as one self-playing SVG.

    from followshot import Film

    f = Film("Halfpast", "Meeting times that suit everyone.", accent="#2F7D5B")
    win = f.browser(0, 0, 760, 440, "halfpast.app")      # draw: things exist from the start
    book = win.button(600, 380, "Book 4:30")
    f.page("One click. Booked.")                         # direct: things happen now
    f.click(book)                                        # the mouse travels, the camera follows
    win.notice(500, 60, "Booked", "Four people invited").show("slide")
    f.wait(1.5)
    f.save("docs/demo")                                  # docs/demo-light.svg, docs/demo-dark.svg

Run it, from any folder and with nothing to set up (on Windows: python instead of python3):

    python3 path/to/followshot.py docs/film.py

Three rules explain everything:
  1. Every drawing method starts with x, y, inside the thing you call it on, and returns that new thing.
  2. show(), hide(), to() and look() start NOW and take no time. Only the hand, typing and wait() move the clock.
  3. A thing whose first order is show() is hidden until then. At the end everything returns to the start by itself.

Python 3.9+, standard library only. MIT licence.
"""
import sys

if sys.version_info < (3, 9): sys.exit('followshot needs Python 3.9 or newer, and this is %d.%d. Try python3.12 or another newer one, or ask the user.' % sys.version_info[:2])

import math
import re
from collections import Counter
from pathlib import Path

__version__ = '0.2.2'

SAVED, DRY, RUNNER = [], False, False  # what the script saved; only listen, write nothing; followshot.py runs the script


class Mistake(ValueError):
    """The script asks for something that does not exist. The message says what does."""


class NoSuchName(Mistake, AttributeError):
    def __init__(self, thing, name): super().__init__(name); self.thing, self.name = thing, name
    def __str__(self): return f'There is no "{self.name}".{guess(self.name, names(self.thing))}'


# What people call things elsewhere
ALSO = dict(sleep='wait', pause='wait', delay='wait', scene='page', step='page', title='page', caption='page', move_to='point', hover='point', move='to', press='click', mouse='point', write='type', fill='type',
            type_text='type', input='field', textbox='field', search='field', zoom='look', pan='look', camera='look', focus='look', switch='toggle', checkbox='toggle', dropdown='menu', modal='card', panel='card', box='rect',
            rectangle='rect', toast='notice', notification='notice', badge='tag', pill='tag', chip='tag', label='text', message='bubble', chat='bubble', appear='show', fade_in='show', disappear='hide', fade_out='hide', remove='hide',
            animate='to', set='say', set_text='say', change='say', group='add', svg_path='path', export='save', render='save', write_svg='save', graph='chart', loader='spinner', loading='spinner', image='icon', house='home', cog='gear',
            settings='gear', delete='trash', email='mail', person='user', tick='check', close='x', add='plus', magnifier='search', picture='image', document='file', magic='sparkle')


def names(thing):
    """Everything people may call on it."""
    return sorted(n for n in set(dir(type(thing))) | set(vars(thing)) if n[0] != '_' and callable(getattr(thing, n, None)))


def guess(word, choices, form='{}'):
    """' Did you mean click?' or nothing."""
    from difflib import get_close_matches
    word, choices = str(word), [str(c) for c in choices]
    near = [ALSO[word.lower()]] if ALSO.get(word.lower()) in choices else get_close_matches(word.lower(), choices, 2, .6)
    return f' Did you mean {" or ".join(form.format(n) for n in near)}?' if near else ''


def pick(what, word, choices):
    """The message for a word that is not on the list. A long list is only shown when there is no good guess."""
    near = guess(word, choices)
    return Mistake(f'{what}.{near}' if near and len(choices) > 12 else f'{what}.{near} Choose from: {", ".join(choices)}')


def part(name):
    """hints.py or project.py, from this folder and under a name of its own. Many projects have a hints.py too: neither may get the other's."""
    own = f'followshot_{name}'
    if own not in sys.modules:
        import importlib.util
        spec = importlib.util.spec_from_file_location(own, Path(__file__).resolve().with_name(f'{name}.py'))
        sys.modules[own] = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(sys.modules[own])
    return sys.modules[own]


def script_line():
    """Where in the film script we are: (file, line)."""
    at = sys._getframe(1)
    while at and at.f_code.co_filename == script_line.__code__.co_filename: at = at.f_back
    return (at.f_code.co_filename, at.f_lineno) if at else ('', 0)

FONT = "-apple-system,BlinkMacSystemFont,'SF Pro Text','Segoe UI','PingFang SC','Microsoft YaHei','Noto Sans',Helvetica,Arial,sans-serif"
MONO = "'SF Mono',SFMono-Regular,ui-monospace,Menlo,Consolas,'DejaVu Sans Mono',monospace"

# ---------------------------------------------------------------- colours

LIGHT = dict(bg='#F5F5F7', panel='#FFFFFF', side='#FAFAFC', line='#E2E2E7', ink='#1D1D1F', sub='#6E6E73', faint='#DBDBE1', hover='#EFEFF3',
             green='#1F9D57', red='#E5484D', amber='#D9820A', white='#FFFFFF', black='#111113', shadow='.13')
DARK = dict(bg='#161618', panel='#252528', side='#1E1E21', line='#38383D', ink='#F5F5F7', sub='#A1A1A8', faint='#47474E', hover='#333338',
            green='#43C97F', red='#FF6B6B', amber='#F5B041', white='#FFFFFF', black='#111113', shadow='.5')
TERM = {'term': ('#1C1D21', '#0E0F12'), 'term-line': ('#2C2D33', '#34353B'), 'term-ink': '#ECECEE', 'term-dim': '#8D8F97', 'term-green': '#62D594',
        'term-red': '#FF8078', 'term-amber': '#F3C65A', 'term-blue': '#7FB6FF'}


def mix(a, b, p):
    """The colour p of the way from a to b."""
    a, b = (tuple(int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)) for c in (a, b))
    return '#' + ''.join(f'{round(x + (y - x) * p):02X}' for x, y in zip(a, b))


def brightness(c):
    r, g, b = (int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4))
    return (.299 * r + .587 * g + .114 * b) / 255


# ---------------------------------------------------------------- icons, on a 16 by 16 grid

def _o(x, y, r): return f'M{x + r} {y}A{r} {r} 0 1 1 {x - r} {y}A{r} {r} 0 0 1 {x + r} {y}z'


ICONS = {
    'check': 'M3 8.6l3.4 3.4L13 4.8', 'x': 'M4 4l8 8M12 4l-8 8', 'plus': 'M8 3v10M3 8h10', 'minus': 'M3 8h10',
    'left': 'M10 3L5 8l5 5', 'right': 'M6 3l5 5-5 5', 'up': 'M3 10.5l5-5 5 5', 'down': 'M3 5.5l5 5 5-5',
    'arrow': 'M3 8h10M9 4l4 4-4 4', 'send': 'M8 13V3.4M4 7.2l4-4 4 4',
    'undo': 'M2.8 6.2h6.4a3.9 3.9 0 1 1 0 7.8H6.4M5.6 3.2l-3 3 3 3', 'redo': 'M13.2 6.2H6.8a3.9 3.9 0 1 0 0 7.8h2.8M10.4 3.2l3 3-3 3',
    'search': _o(7, 7, 4.3) + 'M10.3 10.3L14 14', 'menu': 'M2.5 4.5h11M2.5 8h11M2.5 11.5h11', 'dots': 'M3.5 8h.01M8 8h.01M12.5 8h.01',
    'bell': 'M8 1.9a4.1 4.1 0 0 0-4.1 4.1c0 3.7-1.5 4.9-1.5 4.9h11.2s-1.5-1.2-1.5-4.9A4.1 4.1 0 0 0 8 1.9zM6.7 13.4a1.5 1.5 0 0 0 2.6 0',
    'message': 'M2.3 4.2a1.7 1.7 0 0 1 1.7-1.7h8a1.7 1.7 0 0 1 1.7 1.7v5.2a1.7 1.7 0 0 1-1.7 1.7H7.2l-3 2.6v-2.6H4a1.7 1.7 0 0 1-1.7-1.7z',
    'mail': 'M3.3 3.5h9.4a1.2 1.2 0 0 1 1.2 1.2v6.6a1.2 1.2 0 0 1-1.2 1.2H3.3a1.2 1.2 0 0 1-1.2-1.2V4.7a1.2 1.2 0 0 1 1.2-1.2zM2.5 4.5L8 8.7l5.5-4.2',
    'copy': 'M5.2 5.2V3.6a1.2 1.2 0 0 1 1.2-1.2h6a1.2 1.2 0 0 1 1.2 1.2v6a1.2 1.2 0 0 1-1.2 1.2h-1.6M3.6 5.2h6a1.2 1.2 0 0 1 1.2 1.2v6a1.2 1.2 0 0 1-1.2 1.2h-6a1.2 1.2 0 0 1-1.2-1.2v-6a1.2 1.2 0 0 1 1.2-1.2z',
    'file': 'M9.3 1.9H4.6a1.3 1.3 0 0 0-1.3 1.3v9.6a1.3 1.3 0 0 0 1.3 1.3h6.8a1.3 1.3 0 0 0 1.3-1.3V5.3zM9.2 2v3.4h3.4',
    'folder': 'M2 4.5a1.3 1.3 0 0 1 1.3-1.3h2.9L7.8 5h4.9A1.3 1.3 0 0 1 14 6.3v5.4a1.3 1.3 0 0 1-1.3 1.3H3.3A1.3 1.3 0 0 1 2 11.7z',
    'image': 'M3.3 2.7h9.4A1.3 1.3 0 0 1 14 4v8a1.3 1.3 0 0 1-1.3 1.3H3.3A1.3 1.3 0 0 1 2 12V4a1.3 1.3 0 0 1 1.3-1.3zM2.3 11.5l3.5-3.5 3 3 2-2 3 3',
    'film': 'M3.3 3h9.4A1.3 1.3 0 0 1 14 4.3v7.4a1.3 1.3 0 0 1-1.3 1.3H3.3A1.3 1.3 0 0 1 2 11.7V4.3A1.3 1.3 0 0 1 3.3 3zM5 3v10M11 3v10M2 6.3h3M2 9.7h3M11 6.3h3M11 9.7h3',
    'user': _o(8, 5.3, 2.9) + 'M2.8 14a5.2 5.2 0 0 1 10.4 0', 'home': 'M2.5 7.5L8 2.8l5.5 4.7M4 6.5v6.7h8V6.5',
    'heart': 'M8 13.6S2.2 10.2 2.2 6.3A3.1 3.1 0 0 1 8 4.7a3.1 3.1 0 0 1 5.8 1.6c0 3.9-5.8 7.3-5.8 7.3z',
    'star': 'M8 1.9l1.9 3.9 4.3.6-3.1 3 .7 4.3L8 11.7l-3.8 2 .7-4.3-3.1-3 4.3-.6z', 'sparkle': 'M8 2l1.5 4.5L14 8l-4.5 1.5L8 14l-1.5-4.5L2 8l4.5-1.5z',
    'play': 'M5 3l8 5-8 5z', 'pause': 'M5.5 3.5v9M10.5 3.5v9', 'mic': 'M8 1.9a2 2 0 0 1 2 2v3.8a2 2 0 0 1-4 0V3.9a2 2 0 0 1 2-2zM3.7 7.5a4.3 4.3 0 0 0 8.6 0M8 11.8v2.3',
    'wave': 'M2 7v2M5 5v6M8 2.5v11M11 5v6M14 7v2', 'camera': 'M2 5.2h2.8L6 3.3h4l1.2 1.9H14v7.5H2z' + _o(8, 8.8, 2.3), 'video': 'M2.2 4.2h7.6v7.6H2.2zM9.8 7l4-2.2v6.4l-4-2.2',
    'lock': 'M4 7.3h8a1 1 0 0 1 1 1v4.4a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V8.3a1 1 0 0 1 1-1zM5.2 7.3V5a2.8 2.8 0 0 1 5.6 0v2.3',
    'eye': 'M1.5 8S4 3.7 8 3.7 14.5 8 14.5 8 12 12.3 8 12.3 1.5 8 1.5 8z' + _o(8, 8, 1.9),
    'calendar': 'M3.3 3.3h9.4a1.2 1.2 0 0 1 1.2 1.2v8a1.2 1.2 0 0 1-1.2 1.2H3.3a1.2 1.2 0 0 1-1.2-1.2v-8a1.2 1.2 0 0 1 1.2-1.2zM2.1 6.6h11.8M5.3 2v2.4M10.7 2v2.4',
    'clock': _o(8, 8, 6) + 'M8 4.7V8l2.3 1.5', 'globe': _o(8, 8, 6) + 'M2 8h12M8 2c2 1.8 2.6 3.9 2.6 6S10 12.2 8 14c-2-1.8-2.6-3.9-2.6-6S6 3.8 8 2z',
    'pin': 'M8 14.2s4.6-4.3 4.6-7.7a4.6 4.6 0 0 0-9.2 0c0 3.4 4.6 7.7 4.6 7.7z' + _o(8, 6.5, 1.6),
    'trash': 'M2.8 4.3h10.4M6.3 4.3V2.6h3.4v1.7M4.2 4.3l.6 9.1h6.4l.6-9.1', 'download': 'M8 2.5v7.5M4.8 7L8 10.2 11.2 7M2.8 13.3h10.4',
    'upload': 'M8 10.2V2.7M4.8 5.8L8 2.6l3.2 3.2M2.8 13.3h10.4',
    'link': 'M6.8 9.2a2.6 2.6 0 0 0 3.7 0l2.3-2.3a2.6 2.6 0 0 0-3.7-3.7l-1 1M9.2 6.8a2.6 2.6 0 0 0-3.7 0L3.2 9.1a2.6 2.6 0 0 0 3.7 3.7l1-1',
    'sun': _o(8, 8, 2.8) + 'M8 1.5v1.4M8 13.1v1.4M1.5 8h1.4M13.1 8h1.4M3.4 3.4l1 1M11.6 11.6l1 1M3.4 12.6l1-1M11.6 4.4l1-1',
    'moon': 'M13.5 9.6A5.9 5.9 0 1 1 6.4 2.5a4.7 4.7 0 0 0 7.1 7.1z', 'cloud': 'M4.6 12.5a2.9 2.9 0 0 1-.3-5.8 3.9 3.9 0 0 1 7.5.9 2.5 2.5 0 0 1-.3 4.9z',
    'bolt': 'M8.8 1.8L3.5 9h4l-.5 5.2L12.5 7h-4z', 'drop': 'M8 1.9s4.4 4.6 4.4 7.7a4.4 4.4 0 0 1-8.8 0C3.6 6.5 8 1.9 8 1.9z',
    'leaf': 'M4 11.8C2 7 6 2.7 13.3 2.7 13.8 9.5 9 14 4 11.8zM2.7 13.7C4.2 10.5 6.3 8.2 9.3 6.6', 'chart': 'M2.5 13.5h11M4.5 11V7.5M8 11V3.5M11.5 11V6',
    'sliders': 'M2.5 5h6M11.5 5h2M2.5 11h2M7.5 11h6' + _o(10, 5, 1.5) + _o(6, 11, 1.5), 'terminal': 'M3 4.5L6.5 8 3 11.5M8 12h5', 'code': 'M5.5 4.5L2 8l3.5 3.5M10.5 4.5L14 8l-3.5 3.5',
    'branch': 'M4.5 5.5v5M11.5 6.5c0 3.5-7 1.5-7 4' + _o(4.5, 4, 1.5) + _o(4.5, 12, 1.5) + _o(11.5, 5, 1.5),
    'gear': _o(8, 8, 4.3) + _o(8, 8, 1.6) + 'M8 1.7v2M8 12.3v2M1.7 8h2M12.3 8h2M3.5 3.5L5 5M11 11l1.5 1.5M3.5 12.5L5 11M11 5l1.5-1.5',
}

# ---------------------------------------------------------------- text widths, in thousandths of the size (San Francisco, ASCII 32 to 126)

_REGULAR = [int(n) for n in '262 292 458 610 610 906 692 277 362 362 452 610 277 452 277 285 610 444 584 607 624 599 617 568 619 617 277 277 610 610 610 493 898 654 638 696 707 576 553 727 723 248 519 639 548 854 723 752 616 752 634 618 614 718 654 948 659 636 642 362 285 362 610 527 480 532 595 540 595 552 342 590 569 228 227 523 233 851 564 571 591 590 371 495 344 564 522 755 505 523 520 362 239 362 610'.split()]
_BOLD = [int(n) for n in '246 322 519 638 638 979 714 311 394 394 460 638 311 460 311 305 647 476 610 635 653 629 648 592 656 648 311 311 638 638 638 523 904 693 662 713 721 594 569 736 750 282 561 673 566 876 740 762 641 762 661 643 632 733 686 976 693 671 651 394 305 394 638 556 480 558 620 559 620 571 376 614 598 254 254 563 261 892 593 590 615 615 404 523 380 593 550 803 542 560 538 394 266 394 638'.split()]


def width(s, size=15, weight=400, mono=False):
    """How wide a piece of text is, near enough to lay things out."""
    table, w = _BOLD if weight >= 600 else _REGULAR, 0
    for ch in s:
        n = ord(ch)
        w += 1000 if n >= 0x2E80 else 602 if mono else table[n - 32] if 32 <= n < 127 else 1000 if ch in '…—→✓' else 600
    return w * size / 1000


def wrap(s, limit, size=15, weight=400):
    """Break text into lines no wider than limit. Chinese and Japanese may break anywhere."""
    out, line = [], ''
    for word in re.findall(r'\n|[\u2E80-\uFFEF][,.!?;:、。，！？；：」）]*|[^\s\u2E80-\uFFEF]+[ \t]*|[ \t]+', s):
        if word == '\n' or (line and width((line + word).rstrip(), size, weight) > limit):
            out.append(line.rstrip()); line = '' if word == '\n' else word
        else: line += word
    return out + [line.rstrip()]


# ---------------------------------------------------------------- small maths

EASE = {'smooth': (.4, 0, .2, 1), 'sine': (.37, 0, .63, 1), 'out': (.1, .7, .2, 1), 'pop': (.25, 1.35, .45, 1), 'linear': (0, 0, 1, 1)}


def ease(name, p):
    if p <= 0 or p >= 1 or name == 'linear': return min(1, max(0, p))
    x1, y1, x2, y2 = EASE[name]
    a, b = 0., 1.
    for _ in range(22):
        m = (a + b) / 2
        if 3 * m * (1 - m) ** 2 * x1 + 3 * m * m * (1 - m) * x2 + m ** 3 < p: a = m
        else: b = m
    return 3 * a * (1 - a) ** 2 * y1 + 3 * a * a * (1 - a) * y2 + a ** 3


def sine(p): return .5 - .5 * math.cos(math.pi * min(1, max(0, p)))
def num(v, digits=2):
    """A number as short as it can be written."""
    s = f'{v:.{digits}f}'
    if '.' in s: s = s.rstrip('0').rstrip('.')
    return '0' if s == '-0' else s


def esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


STARTS = dict(o=1, dx=0, dy=0, s=1, sx=1, sy=1, r=0, d=1)
NAMES = dict(opacity='o', dx='dx', dy='dy', scale='s', wide='sx', tall='sy', turn='r', draw='d')


# ---------------------------------------------------------------- things you can see

class Thing:
    """Something on the stage. x, y, w and h are inside its parent."""

    def __init__(self, film, parent, x=0, y=0, w=0, h=0):
        self.film, self.parent, self.x, self.y, self.w, self.h = film, parent, x, y, w, h
        self.parts, self.events, self.first, self.origin, self.clip, self.fits, self.idle = [], [], {}, (w / 2, h / 2), None, False, None
        self.drawn = script_line()

    def __getattr__(self, name):
        if name[:2] == '__': raise AttributeError(name)
        raise NoSuchName(self, name)

    def _label(self):
        """The first words on it, or ''."""
        for t in [self] + [p for p in reversed(self.parts) if isinstance(p, Thing)]:
            said = t.__dict__.get('plain') or (t is not self and t._label())
            if said: return said
        return ''

    # -- orders: they start now and take no time -------------------------------------

    def _go(self, prop, value, delay=0, time=.4, how='smooth'):
        start = round(self.film.now + max(0, delay), 3)
        self.events.append((start, round(start + max(.02, time), 3), prop, value, how))
        return self

    def _from(self, prop, value, delay=0):
        """Where a move starts, without anyone seeing the jump there."""
        if self.first.get('o') == 0 and not any(e[2] == prop for e in self.events): self.first[prop] = value
        else: self._go(prop, value, delay, .02, 'linear')

    def show(self, how='fade', delay=0, time=None):
        """Appear. how: fade, pop (menus, bubbles), rise (cards), slide (notifications, from the right), draw (lines), grow (bars), wipe (from the left)."""
        if not any(e[2] == 'o' for e in self.events): self.first['o'] = 0
        slow = dict(fade=.25, pop=.38, rise=.45, slide=.5, draw=.9, grow=.55, wipe=.5)
        if how not in slow: raise pick(f'show("{how}") is not one of the ways to appear', how, slow)
        time = time or slow[how]
        start = {'pop': ('s', .86), 'rise': ('dy', 18), 'slide': ('dx', 70), 'draw': ('d', 0), 'grow': ('sy', 0), 'wipe': ('sx', 0)}.get(how)
        if start:
            self._from(*start, delay=delay)
            self._go(start[0], STARTS[start[0]], delay + .02, time, 'pop' if how == 'pop' else 'sine' if how == 'draw' else 'out')
        if how in ('grow', 'wipe'): self.origin = (self.w / 2, self.h) if how == 'grow' else (0, self.h / 2)
        return self._go('o', 1, delay, .02 if how in ('draw', 'grow', 'wipe') else min(time, .25), 'linear')

    def hide(self, how='fade', delay=0, time=.2):
        """Disappear. how: fade, pop, slide."""
        if how == 'pop': self._go('s', .94, delay, time)
        if how == 'slide': self._go('dx', 50, delay, time + .15)
        return self._go('o', 0, delay, time, 'linear')

    def to(self, delay=0, time=.45, how='smooth', **props):
        """Change slowly to: dx, dy (offset from where it was drawn), scale, wide, tall (stretch), turn (degrees), opacity, draw (0 to 1)."""
        for name, value in props.items():
            if name not in NAMES: raise pick(f'to() cannot change "{name}"', name, NAMES)
            self._go(NAMES[name], value, delay, time, how)
        return self

    def start(self, **props):
        """How it looks when the film starts, if that is different from how it was drawn. Same names as to()."""
        for name, value in props.items():
            if name not in NAMES: raise pick(f'start() cannot set "{name}"', name, NAMES)
            self.first[NAMES[name]] = value
        return self

    def pivot(self, x, y):
        """The point that stays still when it grows or turns. The middle, if you say nothing."""
        self.origin = (x, y)
        return self

    def loop(self, how, period=1.2):
        """Keep moving all the time. how: spin, blink, breathe, sway, bob."""
        if how not in (ways := ('spin', 'blink', 'breathe', 'sway', 'bob')): raise pick(f'loop("{how}") is not one of the ways to keep moving', how, ways)
        self.idle = (how, period)
        return self

    def mask(self, r=0, w=None, h=None):
        """Hide everything outside this box."""
        self.clip = (w or self.w, h or self.h, r)
        return self

    # -- where it is ------------------------------------------------------------------

    def value(self, prop, t):
        v = self.first.get(prop, STARTS[prop])
        for a, b, p, goal, how in sorted(self.events, key=lambda e: e[0]):
            if p != prop or t < a: continue
            v = goal if t >= b else v + (goal - v) * ease(how, (t - a) / (b - a))
        return v

    def place(self, t=None):
        """Its box in the world at a moment: (x, y, w, h)."""
        t = self.film.now if t is None else t
        x, y, w, h, up = 0, 0, self.w, self.h, self
        while up is not None and up.parent is not None:
            if up is not self:  # a group that is drawn smaller or larger takes its contents with it
                s = up.value('s', t)
                a, b, (ox, oy) = s * up.value('sx', t), s * up.value('sy', t), up.origin
                x, y, w, h = ox + (x - ox) * a, oy + (y - oy) * b, w * a, h * b
            x += up.x + up.value('dx', t); y += up.y + up.value('dy', t); up = up.parent
        return x, y, w, h

    def _size(self):
        """How large one unit inside the parent of this thing is in the world."""
        s, up = 1, self.parent
        while up is not None: s *= up.value('s', self.film.now); up = up.parent
        return s

    # -- drawing: every method starts with x, y inside this thing ----------------------

    def add(self, x=0, y=0, w=0, h=0, svg=''):
        """An empty group, or your own SVG. Colours in your SVG: use film.color('ink')."""
        t = Thing(self.film, self, x, y, w, h)
        if svg: t.parts.append(svg)
        self.parts.append(t)
        return t

    def _paint(self, fill, stroke, thick, extra=''):
        c = self.film.color
        return f'fill="{c(fill)}"' + (f' stroke="{c(stroke)}"' if stroke else '') + (f' stroke-width="{num(thick)}"' if stroke and thick != 1 else '') + (f' {extra}' if extra else '')

    def rect(self, x, y, w, h, r=0, fill='panel', stroke=None, thick=1, extra=''):
        return self.add(x, y, w, h, f'<rect width="{num(w)}" height="{num(h)}"' + (f' rx="{num(r)}"' if r else '') + f' {self._paint(fill, stroke, thick, extra)}/>')

    def circle(self, x, y, r, fill='accent', stroke=None, thick=1, extra=''):
        """x and y are the middle."""
        return self.add(x - r, y - r, 2 * r, 2 * r, f'<circle cx="{num(r)}" cy="{num(r)}" r="{num(r)}" {self._paint(fill, stroke, thick, extra)}/>')

    def path(self, x, y, d, fill='none', stroke=None, thick=2, w=0, h=0, extra=''):
        """Any SVG path. Give it a stroke and it can be drawn with show("draw")."""
        return self.add(x, y, w, h, f'<path d="{d}" pathLength="1" stroke-linecap="round" stroke-linejoin="round" {self._paint(fill, stroke, thick, extra)}/>')

    def line(self, x, y, x2, y2, color='line', thick=1):
        t = self.path(x, y, f'M0 0L{num(x2 - x)} {num(y2 - y)}', 'none', color, thick, abs(x2 - x), abs(y2 - y))
        return t

    def icon(self, x, y, name, size=18, color='sub', fill='none', thick=1.4):
        if name not in ICONS: raise pick(f'There is no icon "{name}"', name, sorted(ICONS))
        c = self.film.color
        return self.add(x, y, size, size, f'<path transform="scale({num(size / 16, 3)})" d="{ICONS[name]}" fill="{c(fill)}" stroke="{c(color)}" stroke-width="{thick}" stroke-linecap="round" stroke-linejoin="round"/>')

    def text(self, x, y, s, size=15, color='ink', weight=400, align='left', mono=False, limit=None, leading=1.42, lock=False):
        """y is the line the letters stand on. s is text, or a list of (text, colour) pieces. limit wraps it to that width."""
        c = self.film.color
        pieces = [(p, color) if isinstance(p, str) else p for p in ([s] if isinstance(s, str) else s)]
        plain = ''.join(p[0] for p in pieces)
        lines = wrap(plain, limit, size, weight) if limit else [plain]
        w = max(width(l, size, weight, mono) for l in lines)
        x0 = x - w * dict(left=0, center=.5, right=1)[align]
        t = self.add(x0, y - size * .8, w, size * 1.02 + (len(lines) - 1) * size * leading)
        at = dict(left=0, center=w / 2, right=w)[align]
        look = f'font-size="{num(size)}"' + (f' font-weight="{weight}"' if weight != 400 else '') + (f' text-anchor="{dict(center="middle", right="end")[align]}"' if align != 'left' else '')
        look += (' class="m"' if mono else '') + (f' letter-spacing="{num(-size * .022)}"' if size >= 26 and not mono else '')
        hard = (lambda s: s.replace(' ', '\u00A0')) if lock or mono or '  ' in plain or plain[:1] == ' ' else str  # Safari drops ordinary spaces
        for n, l in enumerate(lines):
            y1, fixed = num(size * .8 + n * size * leading), lock or mono
            size_lock = lambda s: f' textLength="{num(width(s, size, weight, mono), 1)}"' if fixed and len(s) > 1 else ''
            if len(pieces) == 1 or len(lines) > 1:
                t.parts.append(f'<text x="{num(at)}" y="{y1}" fill="{c(pieces[0][1] if len(pieces) == 1 else color)}" {look}{size_lock(l)}>{hard(esc(l))}</text>')
            elif fixed and align == 'left':  # one element for each colour: Safari cannot fix the width of a line made of pieces
                x1 = 0
                for p, k in pieces:
                    if p.strip(): t.parts.append(f'<text x="{num(x1)}" y="{y1}" fill="{c(k)}" {look}{size_lock(p)}>{hard(esc(p))}</text>')
                    x1 += width(p, size, weight, mono)
            else:
                body = ''.join(hard(esc(p)) if k == color else f'<tspan fill="{c(k)}">{hard(esc(p))}</tspan>' for p, k in pieces)
                t.parts.append(f'<text x="{num(at)}" y="{y1}" fill="{c(color)}" {look}>{body}</text>')
        t.plain, t.size, t.again = plain, size, dict(x=at, y=size * .8, size=size, color=color, weight=weight, align=align, mono=mono, limit=limit, leading=leading)
        return t

    def say(self, s, delay=0, time=.14, color=None):
        """Change what a text says, from now on."""
        if not hasattr(self, 'said'):
            self.said = Thing(self.film, self, 0, 0, self.w, self.h)
            self.said.parts, self.parts = self.parts, [self.said]
        self.said.hide(delay=delay, time=time)
        self.said = self.text(s=s, **dict(self.again, color=color or self.again['color'])).show(delay=delay, time=time)
        return self

    # -- ready-made pieces -------------------------------------------------------------

    def card(self, x, y, w, h, r=14, fill='panel', stroke='line', lift=1):
        """A panel with a soft shadow. (Three plain rectangles, because a blurred shadow would make the camera stutter.)"""
        t = self.add(x, y, w, h)
        for g, o in ((10, .1), (5.5, .15), (2, .22)):
            t.parts.append(f'<rect x="{-g * lift}" y="{num(-g * lift + 3 + g * lift)}" width="{num(w + 2 * g * lift)}" height="{num(h + 2 * g * lift)}" rx="{num(r + g * lift)}" fill="#000" opacity="\x01s{o}\x02"/>')
        t.parts.append(f'<rect width="{num(w)}" height="{num(h)}" rx="{num(r)}" {self._paint(fill, stroke, 1)}/>')
        t.fits = True
        return t

    def lines(self, x, y, widths, gap=20, thick=8, color='faint'):
        """Grey bars that stand for text nobody needs to read."""
        t = self.add(x, y, max(widths), gap * (len(widths) - 1) + thick)
        for n, w in enumerate(widths): t.parts.append(f'<rect y="{num(n * gap)}" width="{num(w)}" height="{thick}" rx="{thick / 2:g}" fill="{self.film.color(color)}"/>')
        return t

    def button(self, x, y, label, icon=None, look='solid', size=15, w=None, h=None, color=None):
        """look: solid (the one that matters), dark, soft, plain. button.say("Saved", icon="check") changes the word."""
        h, side = h or round(size * 2.25), size * (.95 if look != 'plain' else .7)
        text_w, icon_w = width(label, size, 600), size * 1.5 if icon else 0
        w = w or round(text_w + icon_w + side * 2)
        fill, ink = dict(solid=(color or 'accent', 'on' if not color else 'white'), dark=('ink', 'panel'), soft=('hover', color or 'ink'), plain=('none', color or 'accent'))[look]
        t = self.add(x, y, w, h)
        t.parts.append(f'<rect width="{num(w)}" height="{num(h)}" rx="{num(h * .3)}" fill="{self.film.color(fill)}"/>')
        def write(label, icon):
            g, text_w, icon_w = t.add(0, 0, w, h), width(label, size, 600), size * 1.5 if icon else 0
            at = (w - text_w - icon_w) / 2
            if icon: g.icon(at - size * .06, h / 2 - size * .58, icon, size * 1.16, ink, thick=1.7)
            g.text(at + icon_w + text_w / 2, h / 2 + size * .355, label, size, ink, 600, 'center')
            return g
        t.shown, t.fits = write(label, icon), True
        def say(label, delay=0, time=.14, icon=None):
            t.shown.hide(delay=delay, time=time)
            t.shown = write(label, icon).show(delay=delay, time=time)
            return t
        t.say = say
        return t

    def tag(self, x, y, label, color='accent', size=12.5, icon=None):
        """A small coloured pill."""
        text_w, icon_w = width(label, size, 600), size * 1.35 if icon else 0
        w, h = round(text_w + icon_w + size * 1.5), round(size * 1.85)
        t = self.add(x, y, w, h)
        t.parts.append(f'<rect width="{w}" height="{h}" rx="{h / 2:g}" fill="{self.film.color(color)}" opacity=".16"/>')
        if icon: t.icon(size * .65, h / 2 - size * .55, icon, size * 1.1, color, thick=1.8)
        t.text((w + icon_w) / 2, h / 2 + size * .355, label, size, color, 600, 'center')
        return t

    def field(self, x, y, w, hint='', h=40, size=15, icon=None):
        """An input box. film.type(field, "words") writes in it."""
        t = self.add(x, y, w, h)
        t.parts.append(f'<rect width="{num(w)}" height="{num(h)}" rx="{num(min(12, h * .28))}" {self._paint("panel", "line", 1)}/>')
        t.ink_x, t.ink_y, t.size, t.mono = 14 + (size * 1.6 if icon else 0), h / 2 + size * .355, size, False
        if icon: t.icon(12, h / 2 - size * .58, icon, size * 1.16)
        t.hint = t.text(t.ink_x, t.ink_y, hint, size, 'sub') if hint else None
        t.fits = True
        return t

    def toggle(self, x, y, on=False, h=26, color='green'):
        """A switch. toggle.turn(True) flips it."""
        w = h * 1.68
        t = self.add(x, y, w, h)
        c = self.film.color
        t.parts.append(f'<rect width="{num(w)}" height="{h}" rx="{h / 2:g}" fill="{c("faint")}"/>')
        t.lit = t.add(0, 0, w, h, f'<rect width="{num(w)}" height="{h}" rx="{h / 2:g}" fill="{c(color)}"/>').start(opacity=1 if on else 0)
        t.knob = t.circle(h / 2, h / 2, h / 2 - 2.5, 'white').start(dx=(w - h) if on else 0)
        def turn(on=True, delay=0):
            t.lit.to(opacity=1 if on else 0, delay=delay, time=.22)
            t.knob.to(dx=(w - h) if on else 0, delay=delay, time=.26)
            return t
        t.turn = turn
        return t

    def slider(self, x, y, w, value=.5, color='accent'):
        """A slider. film.slide(slider, .8) drags it."""
        t = self.add(x, y - 11, w, 22)
        c = self.film.color
        t.parts.append(f'<rect y="8.5" width="{num(w)}" height="5" rx="2.5" fill="{c("faint")}"/>')
        t.fill = t.add(0, 8.5, w, 5, f'<rect width="{num(w)}" height="5" rx="2.5" fill="{c(color)}"/>').pivot(0, 0).start(wide=max(.001, value))
        t.knob = t.add(0, 0, 22, 22, f'<circle cx="11" cy="12" r="11.5" fill="#000" opacity=".1"/><circle cx="11" cy="11" r="10.5" fill="#fff" stroke="{c("line")}"/>').start(dx=(w - 22) * value)
        t.amount = value
        return t

    def progress(self, x, y, w, value=0, thick=6, color='accent'):
        """A bar. bar.fill.to(wide=1, time=2) fills it."""
        t = self.add(x, y, w, thick)
        c = self.film.color
        t.parts.append(f'<rect width="{num(w)}" height="{thick}" rx="{thick / 2:g}" fill="{c("faint")}"/>')
        t.fill = t.add(0, 0, w, thick, f'<rect width="{num(w)}" height="{thick}" rx="{thick / 2:g}" fill="{c(color)}"/>').pivot(0, 0).start(wide=max(.001, value))
        return t

    def spinner(self, x, y, r=8, color='accent'):
        t = self.circle(x, y, r, 'none', color, max(2, r * .28), f'stroke-dasharray="{num(r * 4.2)} {num(r * 2.1)}" stroke-linecap="round"')
        return t.loop('spin', .9)

    def bubble(self, x, y, s, mine=False, size=15, limit=260):
        """A chat bubble. mine: on the right, in your colour; then x is its right edge."""
        lines = wrap(s, limit, size)
        w, h = max(width(l, size) for l in lines) + size * 1.9, len(lines) * size * 1.42 + size * 1.02
        t = self.add(x - w if mine else x, y, w, h)
        t.parts.append(f'<rect width="{num(w)}" height="{num(h)}" rx="{num(min(18, h / 2))}" fill="{self.film.color("accent" if mine else "hover")}"/>')
        t.text(size * .95, size * 1.55, s, size, 'on' if mine else 'ink', limit=limit)
        t.origin, t.fits = (w if mine else 0, h), True
        return t

    def notice(self, x, y, title, body='', icon='check', w=None, color='accent'):
        """A notification. Usually .show("slide")."""
        w = w or round(max(width(title, 15, 600), width(body, 13.5)) + 84)
        t = self.card(x, y, w, 62 if body else 50, 14)
        t.app(12, 13 if body else 10, icon, 36 if body else 30, color)
        t.text(60 if body else 54, 27 if body else 31, title, 15, weight=600)
        if body: t.text(60, 46, body, 13.5, 'sub')
        return t

    def app(self, x, y, icon, size=44, color='accent', ink=None):
        """An app icon: a rounded square with a line icon in it."""
        t = self.add(x, y, size, size)
        t.parts.append(f'<rect width="{num(size)}" height="{num(size)}" rx="{num(size * .235)}" fill="{self.film.color(color)}"/>')
        t.icon(size * .22, size * .22, icon, size * .56, ink or ('on' if color == 'accent' else 'white'), thick=1.6)
        return t

    def avatar(self, x, y, r, name, color='accent'):
        """A round portrait with a letter of the name. x and y are the middle."""
        t = self.circle(x, y, r, color)
        letter = name[-1] if name and ord(name[-1]) >= 0x2E80 else name[:1].upper()  # Chinese family names repeat, so take the last character
        t.text(r, r + r * .36, letter, r * .98, 'white', 600, 'center')
        return t

    def menu(self, x, y, items, w=None, row=36, size=15):
        """A pop-up list. items: text, or (icon, text). menu.rows[n] is what the mouse clicks; menu.pick(n) moves the highlight."""
        items = [(None, i) if isinstance(i, str) else i for i in items]
        w = w or round(max(width(s, size) for _, s in items) + 40 + (26 if any(i for i, _ in items) else 0))
        t = self.card(x, y, w, len(items) * row + 12, 12)
        t.bar = t.rect(6, 6, w - 12, row, 8, 'hover').start(opacity=0)
        t.rows = []
        for n, (icon, s) in enumerate(items):
            k = t.add(6, 6 + n * row, w - 12, row)
            if icon: k.icon(10, row / 2 - 9, icon, 18)
            k.text(38 if icon else 12, row / 2 + size * .355, s, size)
            t.rows.append(k)
        def pick(n, delay=0):
            t.bar.to(opacity=1, delay=delay, time=.12); t.bar.to(dy=n * row, delay=delay, time=.2)
            return t
        t.pick = pick
        return t

    def count(self, x, y, start, size=30, color='ink', weight=700, align='left', form='{:,.0f}'):
        """A number. number.run(1204, time=1) counts to a new value. form is how to write it, such as "{:.0f}%"."""
        t = self.add(x, y)
        t.now_value, t.now_text = start, t.text(0, 0, form.format(start), size, color, weight, align, lock=True)
        t.w, t.h = t.now_text.w, t.now_text.h
        def run(goal, time=1., delay=0, how='out'):
            steps, last, old = max(2, min(14, round(time / .07))), t.now_value, t.now_text
            for n in range(1, steps + 1):
                word = form.format(last + (goal - last) * ease(how, n / steps))
                if word == old.plain: continue
                at = delay + time * n / steps
                new = t.text(0, 0, word, size, color, weight, align, lock=True)
                new._from('o', 0) if not new.events else None
                new.first['o'] = 0
                new._go('o', 1, at, .02, 'linear'); old._go('o', 0, at, .02, 'linear')
                old = new
            t.now_value, t.now_text = goal, old
            return t
        t.run = run
        return t

    def chart(self, x, y, w, h, values, color='accent', thick=2.5, area=True):
        """A smooth line. chart.show("draw") draws it; chart.area fades in behind."""
        low, high = min(values), max(values)
        pts = [(w * n / (len(values) - 1), h - (v - low) / ((high - low) or 1) * h) for n, v in enumerate(values)]
        d = f'M{num(pts[0][0], 1)} {num(pts[0][1], 1)}'
        for (a, b), (c, e) in zip(pts, pts[1:]): d += f'C{num((a + c) / 2, 1)} {num(b, 1)} {num((a + c) / 2, 1)} {num(e, 1)} {num(c, 1)} {num(e, 1)}'
        shade = self.path(x, y, d + f'V{num(h)}H0z', color, w=w, h=h, extra='opacity=".14"') if area else None
        t = self.path(x, y, d, 'none', color, thick, w, h)
        t.area = shade
        return t

    def bars(self, x, y, w, h, values, color='accent', gap=.35, r=3, top=None):
        """A bar chart. bars.items[n] is one bar; bars.show_all() makes them grow one after another."""
        top, step = top or max(values), w / len(values)
        t = self.add(x, y, w, h)
        t.items = [t.rect(n * step + step * gap / 2, h - h * v / top, step * (1 - gap), max(1, h * v / top), min(r, step * .3), color) for n, v in enumerate(values)]
        def show_all(delay=0, apart=.05):
            for n, b in enumerate(t.items): b.show('grow', delay + n * apart)
            return t
        t.show_all = show_all
        return t

    # -- windows -------------------------------------------------------------------------

    def _lights(self, y=21, x=20):
        return ''.join(f'<circle cx="{x + i * 17}" cy="{y}" r="5.5" fill="{f}"/>' for i, f in enumerate(('#FF5F57', '#FEBC2E', '#28C840')))

    def window(self, x, y, w, h, title='', side=0, bar=42):
        """A desktop window. side: width of a side bar. Content starts below y=42."""
        t = self.card(x, y, w, h, 14, lift=1.5)
        c = self.film.color
        if side: t.parts.append(f'<path d="M0 14A14 14 0 0 1 14 0H{side}V{h}H14A14 14 0 0 1 0 {h - 14}Z" fill="{c("side")}"/><path d="M{side} 0V{h}M{side} {bar}H{w}" stroke="{c("line")}"/>')
        else: t.parts.append(f'<path d="M0 {bar}H{w}" stroke="{c("line")}"/>')
        t.parts.append(self._lights())
        if title: t.text(side + 18 if side else w / 2, 26.5, title, 14, 'ink' if side else 'sub', 600, 'left' if side else 'center')
        return t

    def browser(self, x, y, w, h, url='example.app'):
        """A browser window. Content starts below y=48."""
        t = self.card(x, y, w, h, 14, lift=1.5)
        c = self.film.color
        t.parts.append(f'<path d="M0 48V14A14 14 0 0 1 14 0H{w - 14}A14 14 0 0 1 {w} 14V48Z" fill="{c("side")}"/><path d="M0 48H{w}" stroke="{c("line")}"/>' + self._lights(24))
        bw = min(360, w * .46)
        t.rect(w / 2 - bw / 2, 10, bw, 28, 9, 'hover')
        tw = width(url, 13)
        t.icon(w / 2 - tw / 2 - 16, 17.5, 'lock', 12.5, 'sub')
        t.text(w / 2 + 3, 28.7, url, 13, 'sub', align='center')
        return t

    def terminal(self, x, y, w, h, title='', size=15, prompt='❯'):
        """A terminal. film.run(term, "command") types; term.print("text") answers on the next line."""
        t = self.card(x, y, w, h, 14, 'term', 'term-line', lift=1.5)
        t.parts.append(self._lights())
        if title: t.text(w / 2, 26, title, 13, 'term-dim', align='center')
        t.size, t.mono, t.row, t.step, t.left = size, True, 0, round(size * 1.65), 22
        t.line_y = lambda n: 68 + n * t.step
        t.prompt = prompt
        t.ready = t.add(t.left, t.line_y(0) - size, size * 2, size * 1.2)  # waiting for the first command
        t.ready.text(0, size, prompt, size, 'term-green', 600, mono=True)
        t.ready.rect(width(prompt + ' ', size, mono=True) + 1, size * .12, size * .56, size * 1.16, 1, 'term-dim').loop('blink', 1.1)
        def start(delay=0):  # something else stands in the first line now
            if not any(e[2] == 'o' for e in t.ready.events): t.ready.hide(delay=delay, time=.05)
        t.start_work = start
        def out(s, delay=0, how='fade', skip=0):
            """s: text, or a list of (text, colour): green, red, amber, blue, dim, ink. Before the first page it is a part of the opening picture."""
            opening = not self.film.pages and not delay
            if opening: t.ready.y += (1 + skip) * t.step
            else: start(delay)
            t.row += skip
            pieces = [(p, 'term-ink') if isinstance(p, str) else (p[0], 'term-' + p[1]) for p in ([s] if isinstance(s, str) else s)]
            if t.line_y(t.row) > h - 10: self.film.warn(f'terminal line "{"".join(p[0] for p in pieces)[:30]}" is below the window: make the terminal {t.line_y(t.row) - h + 24:.0f} higher')
            line = t.text(t.left, t.line_y(t.row), pieces, size, 'term-ink', mono=True)
            t.row += 1
            return line if opening else line.show(how, delay, .12 if how == 'fade' else None)
        t.print = out
        return t

    def phone(self, x, y, w=270, h=560, clock='9:41'):
        """A phone. You get the screen; draw on it, below y=48. Everything outside the screen is cut off."""
        body = self.add(x, y, w, h)
        for g, o in ((14, .09), (7, .14), (2, .2)): body.parts.append(f'<rect x="{-g}" y="4" width="{w + 2 * g}" height="{h + g}" rx="{48 + g}" fill="#000" opacity="\x01s{o}\x02"/>')
        body.parts.append(f'<rect width="{w}" height="{h}" rx="46" fill="#0B0B0D"/><rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="45.5" fill="none" stroke="#6A6A70" stroke-width="1.5"/>')
        s = body.add(9, 9, w - 18, h - 18).mask(37)
        c = self.film.color
        s.parts.append(f'<rect width="{w - 18}" height="{h - 18}" fill="{c("bg")}"/>')
        s.top = body.add(9, 9, w - 18, h - 18)  # stays above whatever you draw on the screen
        s.top.text(44, 27, clock, 13, weight=600, align='center')
        s.top.parts.append(f'<rect x="{(w - 18) / 2 - 36}" y="10" width="72" height="21" rx="10.5" fill="#0B0B0D"/>')
        s.top.parts.append(f'<g fill="{c("ink")}"><rect x="{w - 62}" y="17" width="19" height="9.5" rx="2.8"/><rect x="{w - 42}" y="20" width="1.7" height="3.5" rx=".8"/><path d="M{w - 82} 26.5h2.5v-3h-2.5zM{w - 78} 26.5h2.5v-5.5h-2.5zM{w - 74} 26.5h2.5v-8.5h-2.5z"/></g>')
        s.top.parts.append(f'<rect x="{(w - 18) / 2 - 46}" y="{h - 27}" width="92" height="4" rx="2" fill="{c("ink")}" opacity=".8"/>')
        s.body = body
        return s

    # -- turning it into SVG -----------------------------------------------------------------

    def _css(self, t, used):
        v = {p: self.value(p, t) for p in used}
        out = []
        if used & set(('dx', 'dy', 's', 'sx', 'sy', 'r')):
            go = f'translate({num(self.x + v.get("dx", 0))}px,{num(self.y + v.get("dy", 0))}px)'
            if 'r' in used: go += f' rotate({num(v["r"])}deg)'
            if used & set(('s', 'sx', 'sy')):
                s = v.get('s', 1)
                a, b = s * v.get('sx', 1), s * v.get('sy', 1)
                go += f' scale({num(a, 4)})' if a == b and not used & set(('sx', 'sy')) else f' scale({num(a, 4)},{num(b, 4)})'
            out.append('transform:' + go)
        if 'o' in used: out.append(f'opacity:{num(max(0, v["o"]))}')
        if 'd' in used: out.append(f'stroke-dashoffset:{num(1 - v["d"], 3)}')
        return ';'.join(out)

    def render(self):
        f = self.film
        inside = ''.join(p if isinstance(p, str) else p.render() for p in self.parts)
        if self.clip: inside = f'<g clip-path="url(#{f._clip(self.clip)})">{inside}</g>'
        if self.idle:
            how, period = self.idle
            inside = f'<g class="{how}" style="animation-duration:{period}s;transform-origin:{num(self.origin[0])}px {num(self.origin[1])}px">{inside}</g>'
            f.idles.add(how)
        used = {e[2] for e in self.events} | {p for p, v in self.first.items() if v != STARTS[p]}
        data = f' data-w="{num(self.w)}"' if self.fits else ''
        moves = used & set(('dx', 'dy', 's', 'sx', 'sy', 'r'))
        place = f' transform="translate({num(self.x)} {num(self.y)})"' if (self.x or self.y) and not moves else ''
        if not used: return f'<g{place}{data}>{inside}</g>' if place or data else inside
        fixed = (f'transform-origin:{num(self.origin[0])}px {num(self.origin[1])}px;' if moves & set(('s', 'sx', 'sy', 'r')) else '') + ('stroke-dasharray:1;' if 'd' in used else '')
        if not self.events: return f'<g style="{fixed}{self._css(0, used)}"{place}{data}>{inside}</g>'
        return f'<g class="{f._animate(self, used, fixed)}"{place}{data}>{inside}</g>'


# ---------------------------------------------------------------- the camera and the hand

CREEP = 1.03  # while the camera rests, it still moves in, by this much


class Camera:
    """Shots: (start, end, x, y, zoom). x and y are the point of the world in the middle of the stage."""

    def __init__(self, first): self.first, self.shots = first, []

    def base(self, t):
        now = self.first
        for n, (a, b, x, y, z) in enumerate(self.shots):
            if t < a: break
            last = n + 1 == len(self.shots)
            until = self.shots[n + 1][0] if not last else b
            goal = (x, y, z)
            if t < b:
                p, e = now, sine((t - a) / (b - a))
                zoom = p[2] * (z / p[2]) ** e
                # Zooming towards a point that stays put looks like a push. Moving x, y and zoom separately looks like a slide.
                w = e if abs(z / p[2] - 1) < .02 else (1 - p[2] / zoom) / (1 - p[2] / z)
                far = math.hypot(x - p[0], y - p[1])
                lift = 1 - min(.12, far / 2600) * math.sin(math.pi * e) if abs(z / p[2] - 1) < .3 else 1
                return p[0] + (x - p[0]) * w, p[1] + (y - p[1]) * w, zoom * lift
            creep = 1 if last or z <= self.first[2] * 1.02 else 1 + (CREEP - 1) * sine((t - b) / max(.01, until - b))
            now = (x, y, z * creep)
        return now


class Hand:
    """Moves: (start, end, x, y, straight), in the world. It travels in slight arcs, like a real one."""

    def __init__(self, first): self.first, self.moves = first, []

    def at(self, t):
        x, y = self.first
        for n, (a, b, tx, ty, straight) in enumerate(self.moves):
            if t < a: break
            e = (sine if straight != 'even' else lambda p: min(1, max(0, p)))((t - a) / (b - a))
            bow = 0 if straight else .08 * math.sin(math.pi * e) * (1 if n % 2 else -1)
            x, y = x + (tx - x) * e - (ty - y) * bow, y + (ty - y) * e + (tx - x) * bow
        return x, y


# ---------------------------------------------------------------- the film

class Film(Thing):
    """The world, the camera and the clock.

    name, tagline: the first and the last thing people read.
    accent: one colour, or (light, dark). layout: 'top' (words above, for wide things) or 'side' (words on the left, for phones).
    pointer: 'mouse' or 'touch'. logo: an icon name, or your own SVG on a 64 by 64 grid.
    """

    def __init__(self, name, tagline='', accent='#3F6FF6', layout='top', pointer='mouse', logo=None, size=None, lang='en', bg=None):
        super().__init__(self, None)
        self.name, self.tagline, self.layout, self.pointer, self.logo, self.lang = name, tagline, layout, pointer, logo, lang
        self.W, self.H = size or ((880, 580) if layout == 'top' else (880, 540))
        light, dark = accent if isinstance(accent, tuple) else (accent, mix(accent, '#FFFFFF', .22 if brightness(accent) < .62 else 0))
        self.palettes = {}
        for key, base, a in (('light', LIGHT, light), ('dark', DARK, dark)):
            on = '#FFFFFF' if brightness(a) < .68 else '#17171A'
            self.palettes[key] = dict(base, accent=a, on=on, soft=mix(base['panel'], a, .13 if key == 'light' else .24))
            for k, v in TERM.items(): self.palettes[key][k] = v if isinstance(v, str) else v[key == 'dark']
            if bg: self.palettes[key]['bg'] = bg if isinstance(bg, str) else bg[key == 'dark']
        self.now = 0.
        self.stage = (0, 116, self.W, self.H - 116 - 42) if layout == 'top' else (int(self.W * .4), 0, self.W - int(self.W * .4), self.H)
        self.pages, self.beats, self.clicks, self.rings, self.away = [], [], [], [], []
        self.acts = []  # what happens, for the checker: (second, what, words on it, line in the script)
        self.camera = self.hand = self.eyes = None
        self.keep, self.clear = {}, (8, 12) if layout == 'top' else (24, 8)  # what each shot has to show; the edge of the stage that is not clear
        self.css, self.count_css, self.clips, self.idles, self.warnings, self.done = [], 0, {}, set(), [], None

    def color(self, name):
        """The code for a named colour, for use in your own SVG: ink, sub, faint, line, hover, panel, side, bg, accent, soft, on, green, red, amber, white, black."""
        if isinstance(name, tuple): return f'\x01{name[0]}|{name[1]}\x02'
        if name is None: return 'none'
        if name in ('none', 'currentColor') or name[:1] == '#' or name.startswith('url('): return name
        if name not in self.palettes['light']: raise pick(f'There is no colour "{name}". Use "#RRGGBB", (light, dark), or a name', name, [k for k in self.palettes['light'] if k != 'shadow'])
        return f'\x01{name}\x02'

    def warn(self, s, line=None):
        line = (line or script_line())[1]
        s += f' (line {line})' if line else ''
        if s not in self.warnings: self.warnings.append(s)

    def _act(self, what, target=None, said=None):
        self.acts.append((self.now, what, said or (target._label() if isinstance(target, Thing) else ''), script_line()))

    # -- the clock -----------------------------------------------------------------------

    def wait(self, seconds=1.):
        """Let people look."""
        self.now = round(self.now + seconds, 3)
        if seconds >= 1: self.beats.append(round(self.now - .2, 2))  # what the page leaves behind: worth a look in the contact sheet
        return self

    def page(self, words):
        """The next sentence. Short: one idea, five words or so. Everything after it belongs to it, until the next page.
        In the side layout, \\n says where the line breaks."""
        self._begin()
        if self.layout == 'top': words = words.replace('\n', ' ')
        self.pages.append((self.now, words, script_line()))
        return self

    # -- the camera -----------------------------------------------------------------------

    def _begin(self):
        """The world is drawn: find its size and set the first shot."""
        if self.camera: return
        boxes = [p.place(0) for p in self.parts if isinstance(p, Thing) and p.w]
        if not boxes: raise Mistake('Nothing is drawn yet. Draw the opening picture before the first page: win = f.browser(0, 0, 760, 420, "example.app")')
        x, y = min(b[0] for b in boxes), min(b[1] for b in boxes)
        self.world = (x, y, max(b[0] + b[2] for b in boxes) - x, max(b[1] + b[3] for b in boxes) - y)
        sx, sy, sw, sh = self.stage
        pad = 22
        z = min((sw - 2 * pad) / self.world[2], (sh - 2 * pad) / self.world[3], 1.25)
        self.wide = (x + self.world[2] / 2, y + self.world[3] / 2, z)
        self.camera = Camera(self.wide)
        rest = (x + self.world[2] * .62, y + self.world[3] * .72)
        self.hand, self.eyes = Hand(rest), Hand(rest)
        if self.now == 0: self.now = 1.5  # the title page

    def _box(self, target):
        if isinstance(target, Thing):
            box = target.place()
            if not target.w: raise Mistake('That thing has no size, so the mouse and the camera cannot find it. Give it w and h: add(x, y, w, h)')
            return box
        if not isinstance(target, (tuple, list)) or len(target) not in (2, 4) or not all(isinstance(n, (int, float)) for n in target):
            raise Mistake(f'{target!r} is not something on the stage. Keep what the drawing method returns, save = win.button(20, 60, "Save"), and use that: f.click(save). A box (x, y, w, h) works too')
        return target if len(target) == 4 else (target[0], target[1], 0, 0)

    def look(self, target, zoom=None, time=None):
        """Move the camera to a thing, or a box (x, y, w, h). It starts now and takes about a second."""
        self._begin()
        before = len(self.camera.shots)
        self._shoot(target, zoom, time)
        if len(self.camera.shots) > before:
            a, b, x, y, _ = self.camera.shots[-1]
            self.eyes.moves.append((a, b, x, y, True))
        self._act('look', target)
        return self

    def _shoot(self, target, zoom=None, time=None):
        x, y, w, h = self._box(target)
        sx, sy, sw, sh = self.stage
        mx, my = self.clear
        room = (sw * .82, sh * .8) if isinstance(target, Thing) else ((sw - 2 * mx - 16) / CREEP, (sh - 2 * my - 8) / CREEP)  # a thing gets some air, a box just stays whole
        fit = min(room[0] / max(w, 1), room[1] / max(h, 1))
        z = max(self.wide[2], zoom or min(fit, (1.8 if self.layout == 'top' else 1.55) if isinstance(target, Thing) else 9))
        at = [x + w / 2, y + h / 2]
        for i in (0, 1):  # Stay close to the world, so the frame is never half empty.
            view, a, b = (sw, sh)[i] / z, self.world[i] - 26, self.world[i] + self.world[i + 2] + 26
            at[i] = (a + b) / 2 if view >= b - a else min(b - view / 2, max(a + view / 2, at[i]))
        now = self.camera.base(self.now)
        far = math.hypot(at[0] - now[0], at[1] - now[1]) * z
        if far < 6 and abs(z / now[2] - 1) < .04: return self
        time = time or min(1.45, max(.95, .85 + far / 1900 + abs(math.log(z / now[2])) * .22))
        if self.camera.shots and self.camera.shots[-1][1] > self.now: self.now = self.camera.shots[-1][1]
        self.keep[len(self.camera.shots)] = x, y, w, h
        self.camera.shots.append((self.now, self.now + time, *at, z))
        return self

    def home(self):
        """Back to the whole picture."""
        self._begin()
        if self.camera.base(self.now)[2] <= self.wide[2] * 1.01: return self
        start = max(self.now, self.camera.shots[-1][1] if self.camera.shots else 0)
        far = math.log(self.camera.base(start)[2] / self.wide[2])
        self.camera.shots.append((start, start + 1.2 + .4 * max(0, far - .8), *self.wide))
        self.now = start
        return self

    def _screen(self, t, x, y):
        cx, cy, z = self._cam(t)
        sx, sy, sw, sh = self.stage
        return sx + sw / 2 + (x - cx) * z, sy + sh / 2 + (y - cy) * z

    def _cam(self, t):
        """The shot, plus a little drift towards the mouse or the words being typed."""
        x, y, z = self.camera.base(t)
        close = sine((z / self.wide[2] - 1.05) / .45)
        if close <= 0: return x, y, z
        eyes = [self.eyes.at(t - n * .09) for n in range(7)]
        ex, ey = sum(e[0] for e in eyes) / 7, sum(e[1] for e in eyes) / 7
        left, right, up, down = self._lean(t)
        soft = lambda d, back, on: math.copysign(r * math.tanh(abs(d) * .16 / r), d) if (r := on if d > 0 else back) > .01 else 0
        return x + soft(ex - x, left, right) * close, y + soft(ey - y, up, down) * close, z

    def _lean(self, t):
        """How far the camera may drift at this moment to the left, right, up and down, so that nothing it was asked to show is cut off."""
        def free(n):
            if n < 0: return (90 / self.wide[2],) * 4
            _, _, cx, cy, z = self.camera.shots[n]
            most, z = 90 / z, z * CREEP
            if n not in self.keep: return (most,) * 4
            x, y, w, h = self.keep[n]
            vw, vh = (self.stage[2] / 2 - self.clear[0]) / z, (self.stage[3] / 2 - self.clear[1]) / z
            room = (cx + vw - x - w, x - cx + vw) if w <= 2 * vw else (most, most)
            room += (cy + vh - y - h, y - cy + vh) if h <= 2 * vh else (most, most)
            return tuple(min(most, max(0, r)) for r in room)
        n = sum(s[0] <= t for s in self.camera.shots) - 1
        if n < 0: return free(-1)
        a, b = self.camera.shots[n][:2]
        e = sine((t - a) / (b - a))
        return tuple(p + (q - p) * e for p, q in zip(free(n - 1), free(n)))

    def _framed(self, x, y):
        cx, cy, z = self.camera.base(self.now + 9)
        if z < self.wide[2] * 1.2: return False
        return abs(x - cx) * z < self.stage[2] * .33 and abs(y - cy) * z < self.stage[3] * .33

    # -- the hand ------------------------------------------------------------------------

    def point(self, target, at=None, see=None, zoom=None, still=False):
        """Move the mouse to a thing. The camera comes along, unless still=True or it is already in the picture."""
        self._begin()
        x, y, w, h = self._box(target)
        at = at or ((.75, .8) if self.pointer == 'mouse' and h <= 60 and isinstance(target, Thing) and target._label() else (.5, .55))  # not on top of the words
        x, y = x + w * at[0], y + h * at[1]
        start = self.now
        if not still and (see is not None or zoom or not self._framed(x, y)): self._shoot(see if see is not None else target, zoom)
        begin = self.now
        landed = self.camera.shots[-1][1] - .2 if self.camera.shots and self.camera.shots[-1][0] == begin else begin
        a, b = self._screen(begin, *self.hand.at(begin)), self._screen(max(landed, begin), x, y)
        time = min(1.15, max(.45, .42 + math.hypot(b[0] - a[0], b[1] - a[1]) / 1000))
        self.now = round(max(begin + time, landed), 3)
        for who in (self.hand, self.eyes): who.moves.append((self.now - time, self.now, x, y, False))
        self.now += .1
        return self

    def click(self, target, at=None, see=None, zoom=None, still=False, press=True):
        """Go there and click. see: what the camera should frame, such as the card around a button."""
        self.point(target, at, see, zoom, still)
        self.now = round(self.now + .06, 3)
        self._act('click', target)
        self.clicks.append((self.now, .06)); self.rings.append(self.now)
        if press and isinstance(target, Thing):
            target.to(scale=.955, time=.07); target.to(scale=1, delay=.08, time=.2)
        self.beats.append(round(self.now + .75, 2))
        self.now = round(self.now + .1, 3)
        return self

    tap = click

    def slide(self, slider, value, time=.9, see=None, zoom=None):
        """Drag a slider. To move other things together with it:  with film.slide(volume, .2) as together: together(wave, tall=.3)"""
        self._begin()
        if 'knob' not in vars(slider): raise Mistake('f.slide() needs a slider: volume = win.slider(20, 80, 200, .5), then f.slide(volume, .8)')
        run = slider.w - 22
        self.point(slider, ((11 + run * slider.amount) / slider.w, .5), see, zoom)
        self._act('slide', slider)
        return self._pull(run * (value - slider.amount) * slider._size(), 0, time, lambda: (slider.knob.to(dx=run * value, time=time, how='sine'), slider.fill.to(wide=max(.001, value), time=time, how='sine'), setattr(slider, 'amount', value)))

    def drag(self, thing, dx, dy, time=.9, see=None, zoom=None, at=(.5, .5), lift=True):
        """Pick a thing up and move it by dx, dy. Works in a with block too, like slide()."""
        self.point(thing, at, see, zoom)
        was = thing.value('dx', self.now), thing.value('dy', self.now)
        def go():
            if lift: thing.to(scale=1.04, time=.16); thing.to(scale=1, delay=time - .02, time=.18)
            thing.to(dx=was[0] + dx, dy=was[1] + dy, time=time, how='sine')
        size = thing._size()
        self._act('drag', thing)
        return self._pull(dx * size, dy * size, time, go)

    def _pull(self, dx, dy, time, go):
        self.now = round(self.now + .08, 3)
        self.clicks.append((self.now, time + .1)); self.rings.append(self.now)
        self.now = round(self.now + .12, 3)
        start, (x, y) = self.now, self.hand.at(self.now)
        go()
        for who in (self.hand, self.eyes): who.moves.append((start, start + time, x + dx, y + dy, True))
        self.beats.append(round(start + time * .6, 2))
        self.now = round(start + time, 3)
        return Span(self, start, start + time)

    # -- the keyboard --------------------------------------------------------------------

    def type(self, where, words, speed=.055, see=None, zoom=None, look=True, color=None, prompt=None):
        """Type into a field or a terminal, letter by letter. The mouse steps aside. Returns the text."""
        self._begin()
        if not {'ink_x', 'line_y'} & set(vars(where)): raise Mistake('f.type() needs a field: box = win.field(20, 60, 300, "Search"), then f.type(box, "words"). For a terminal use f.run(term, "command")')
        self._act('run' if prompt else 'type', said=words)
        size, mono, term = where.size, where.mono, prompt is not None
        x, y = (where.left, where.line_y(where.row)) if term else (where.ink_x, where.ink_y)
        ink = color or ('term-ink' if term else 'ink')
        if term:
            mark = where.text(x, y, prompt, size, 'term-green', 600, mono=True).show(time=.1)
            x += width(prompt + ' ', size, mono=True)
        w = width(words, size, mono=mono)
        limit = where.w - x - 10
        if w > limit: self.warn(f'"{words[:34]}" is {w - limit:.0f}px too long for its box: make the box {w - limit:.0f} wider or type less')
        if look:
            px, py, *_ = where.place()
            self._shoot(see if see is not None else (px + (0 if term else x) , py + y - size * 3, min(where.w, max(w + 60, 300)), size * 6), zoom)
            begins = self.now + .35
        else: begins = self.now + .1
        self.away.append((self.now + .05, None))
        if getattr(where, 'hint', None): where.hint.hide(delay=begins - self.now, time=.05)
        line = where.add(x, y - size * .8, w, size * 1.02)
        caret = where.rect(x + 1, y - size * .88, max(1.6, size * .12) if not mono else size * .56, size * 1.16, 1 if mono else .8, 'accent' if not term else 'term-dim')
        caret.show(time=.05, delay=begins - self.now - .2)
        letters, at, clock = '', 0., begins
        spots = [(begins, 0)]
        for n, ch in enumerate(words):
            pace = speed * (1.9 if ch in ' ,.' else .75 + .5 * ((n * 7919) % 10) / 10)
            clock += pace; at += width(ch, size, mono=mono)
            if ch == ' ': letters += '\u00A0'
            else: letters += f'<tspan class="{self._letter(clock)}">{esc(ch)}</tspan>'
            spots.append((clock, at))
        c = self.color
        line.parts.append(f'<text x="{" ".join(num(d, 1) for _, d in spots[:-1])}" y="{num(size * .8)}" font-size="{num(size)}" fill="{c(ink)}"' + (' class="m"' if mono else '') + f'>{letters}</text>')
        for t, d in spots[1:]: caret.events.append((round(t - .01, 3), round(t + .01, 3), 'dx', round(d, 1), 'linear'))
        px, py, *_ = where.place()
        self.eyes.moves += [(self.now, begins, px + x, py + y, False), (begins, clock, px + x + w, py + y, 'even')]
        self.now = round(clock, 3)
        self.beats.append(round(clock + .05, 2))
        self.now = round(self.now + .25, 3)
        line.caret, line.plain = caret, words
        return line

    def run(self, term, command, **how):
        """Type a command in a terminal and press return."""
        self._begin()
        if 'line_y' not in vars(term): raise Mistake('f.run() needs a terminal: term = f.terminal(0, 0, 620, 360), then f.run(term, "command")')
        term.start_work()
        line = self.type(term, command, prompt=term.prompt, **how)
        line.caret.hide(time=.05)
        term.row += 1
        self.wait(.2)
        return line

    # -- the end --------------------------------------------------------------------------

    def end(self, hold=1.5):
        """Pull back, show the name, and get ready to start again. save() does it for you."""
        if self.done: return
        last = max([e[1] for t in self._all() for e in t.events] + [self.now])
        self.now = round(max(self.now, last if last - self.now < 1.5 else self.now), 3)
        self.finale = self.now
        self.home()
        if self.hand.moves: self.hand.moves.append((self.now + .1, self.now + 1.3, *self.hand.first, False)); self.eyes.moves.append(self.hand.moves[-1])
        self.now = round(max(self.now + 1.2, self.camera.shots[-1][1] if self.camera.shots else 0) + hold, 3)
        self.dip = self.now, round(self.now + .34, 3)
        self.done = round(self.now + .95, 3)
        self.beats.append(round(self.finale + 1.9, 2))

    def _all(self):
        stack, out = [self], []
        while stack:
            t = stack.pop(); out.append(t); stack += [p for p in t.parts if isinstance(p, Thing)]
        return out

    # -- writing ---------------------------------------------------------------------------

    def _letter(self, t):
        self.count_css += 1
        name = f'l{self.count_css}'
        self.css.append(('letter', name, t))
        return name

    def _clip(self, box):
        return self.clips.setdefault(box, f'c{len(self.clips)}')

    def _pct(self, t): return num(t / self.done * 100, 2) + '%'

    def _keys(self, frames, fixed='', rhythm=None):
        """frames: [(second, css, easing of the piece that follows)] -> a class name."""
        self.count_css += 1
        name, T = f'k{self.count_css}', self.done
        rhythm = rhythm or (Counter(f[2] for f in frames if f[2]).most_common(1) or [('linear', 1)])[0][0]
        code = lambda e: 'linear' if e == 'linear' else 'cubic-bezier(' + ','.join(num(v).replace('0.', '.') for v in EASE[e]) + ')'
        steps, seen = {}, None
        for n, (t, css, how) in enumerate(frames):
            if css == seen and n + 1 < len(frames) and frames[n + 1][1] == css: continue
            seen = css
            steps[self._pct(t)] = css + (f';animation-timing-function:{code(how)}' if how and how != rhythm else '')
        same = {}
        for k, v in steps.items(): same.setdefault(v, []).append(k)
        still = [f for f in frames if f[0] <= self.still][-1][1]
        self.css.append(f'.{name}{{{fixed}{still};animation:{name} {num(T)}s {code(rhythm)} infinite}}@keyframes {name}{{' + ''.join(f'{",".join(k)}{{{v}}}' for v, k in same.items()) + '}')
        return name

    def _animate(self, thing, used, fixed):
        T, back = self.done, self.dip[1]
        for p in used:
            goal = thing.first.get(p, STARTS[p])
            if thing.value(p, back) != goal: thing.events.append((back, round(back + .02, 3), p, goal, 'linear'))
        cuts = sorted({0, T} | {min(T, t) for e in thing.events for t in e[:2]})
        frames = []
        for a, b in zip(cuts, cuts[1:] + [T]):
            busy = [e for e in thing.events if e[0] < b and e[1] > a]
            clean = all(e[0] == a and e[1] == b for e in busy) and len({e[4] for e in busy}) <= 1
            frames.append((a, thing._css(a, used), busy[0][4] if busy and clean else 'linear' if busy else None))
            if busy and not clean and b - a > .06:
                n = max(2, min(8, round((b - a) / .08)))
                frames += [(a + (b - a) * i / n, thing._css(a + (b - a) * i / n, used), 'linear') for i in range(1, n)]
        return self._keys(frames, fixed)

    def _track(self, fn, tolerance=.3, step=.04):
        """Keyframes for something that follows fn(second) -> [(css function, unit, digits, weight, value), ...], as few as possible."""
        n = round(self.done / step)
        rows = [fn(i * step) for i in range(n)]
        rows.append(rows[0])
        keep, stack = {0, n}, [(0, n)]
        while stack:
            a, b = stack.pop()
            worst, where = 0, None
            for i in range(a + 1, b):
                p = (i - a) / (b - a)
                off = max(abs(v[4] - (u[4] + (w[4] - u[4]) * p)) * v[3] for u, v, w in zip(rows[a], rows[i], rows[b]))
                if off > worst: worst, where = off, i
            if worst > tolerance: keep.add(where); stack += [(a, where), (where, b)]
        def css(row):
            out, i = [], 0
            while i < len(row):
                name, unit, digits, _, v = row[i]
                if name == 'translate': out.append(f'translate({num(v, 1)}px,{num(row[i + 1][4], 1)}px)'); i += 2
                else: out.append(f'{name}({num(v, digits)}{unit})'); i += 1
            return 'transform:' + ' '.join(out)
        self.count_css += 1
        name = f'k{self.count_css}'
        self.css.append(f'.{name}{{{css(fn(self.still))};animation:{name} {num(self.done)}s linear infinite}}@keyframes {name}{{' + ''.join(f'{num(i / n * 100)}%{{{css(rows[i])}}}' for i in sorted(keep)) + '}')
        return name

    def _words(self):
        """The title page, one sentence per page, and the dots."""
        T, end, W, H, top = self.done, self.finale, self.W, self.H, self.layout == 'top'
        turns = [0] + [p[0] for p in self.pages] + [end + .35]
        out = ''
        ink = Thing(self, None)
        for n in range(len(self.pages) + 1):
            a, b = turns[n], turns[n + 1] if n < len(self.pages) else end
            g = ink.add()
            if n == 0: self._title(g)
            else:
                words = self.pages[n - 1][1]
                if top:
                    size = min(40, 40 * (W - 100) / max(1, width(words, 40, 700)))
                    if size < 30: self.warn(f'page {n}, "{words}", is too long: say it in five words or so', self.pages[n - 1][2])
                    g.text(W / 2, 76, words, size, weight=700, align='center')
                else:
                    lines, room = wrap(words, self.stage[0] - 74, 44, 700), self.stage[0] - 74
                    while room > 60 and len(wrap(words, room - 6, 44, 700)) == len(lines) and max(width(l, 44, 700) for l in wrap(words, room - 6, 44, 700)) <= room: room -= 6
                    lines = wrap(words, room, 44, 700)  # lines of about the same length, no lonely last word
                    if len(lines) > 4: self.warn(f'page {n}, "{words}", is too long: say it in five words or so', self.pages[n - 1][2])
                    g.text(56, H / 2 - (len(lines) - 1) * 25.5 + 10, '\n'.join(lines), 44, weight=700, limit=999, leading=1.16)
                stay = b - a
                if stay < 1.5: self.warn(f'page {n}, "{words}", is only up for {stay:.1f} s: end it with f.wait({max(1, 2.5 - stay):.1f})', self.pages[n - 1][2])
                elif stay > 7: self.warn(f'page {n}, "{words}", is up for {stay:.1f} s: cut something, or make it two pages', self.pages[n - 1][2])
            up, down, flat = 'transform:translateY(-20px);opacity:0', 'transform:translateY(20px);opacity:0', 'transform:none;opacity:1'
            if n == 0: frames = [(0, flat, None), (b - .3, flat, 'smooth'), (b, up, None), (end + .3, up, 'linear'), (end + .32, down, 'out'), (end + .85, flat, None), (T, flat, None)]
            else: frames = [(0, down, None), (a, down, 'out'), (a + .5, flat, None), (b - .3, flat, 'smooth'), (b, up, None), (T, up, None)]
            out += f'<g class="{self._keys(frames, rhythm="smooth")}" data-words="{8} {W - 8 if top else self.stage[0]}">{g.render()}</g>'
        x, y = (W / 2 - (len(self.pages) - 1) * 15, H - 21) if top else (60, H - 44)
        c = self.color
        for n in range(1, len(self.pages) + 1):
            a, b, px = turns[n], turns[n + 1] if n < len(self.pages) else end, x + (n - 1) * 30
            on, off = 'opacity:1', 'opacity:0'
            lit = self._keys([(0, off, None), (a, off, 'linear'), (a + .25, on, None), (b, on, 'linear'), (b + .25, off, None), (T, off, None)])
            dot = self._keys([(0, on, None), (a, on, 'linear'), (a + .25, off, None), (b, off, 'linear'), (b + .25, on, None), (T, on, None)])
            fill = self._keys([(0, 'transform:translateX(-22px)', None), (a, 'transform:translateX(-22px)', 'linear'), (b, 'transform:none', None), (b + .3, 'transform:none', 'linear'), (b + .32, 'transform:translateX(-22px)', None), (T, 'transform:translateX(-22px)', None)])
            clip = self._clip((22, 6, 3))
            out += f'<circle class="{dot}" cx="{num(px)}" cy="{num(y)}" r="3" fill="{c("faint")}"/><g class="{lit}"><g transform="translate({num(px - 11)} {num(y - 3)})"><rect width="22" height="6" rx="3" fill="{c("faint")}"/><g clip-path="url(#{clip})"><rect class="{fill}" width="22" height="6" rx="3" fill="{c("sub")}"/></g></g></g>'
        return out

    def _title(self, g):
        W, H = self.W, self.H
        def mark(x, y, s):
            if self.logo in ICONS: g.app(x, y, self.logo, s)
            elif self.logo: g.add(x, y, s, s, f'<g transform="scale({num(s / 64, 3)})">{self.logo}</g>')
        if self.layout == 'top':
            w, s = width(self.name, 42, 700) * .97, 44 if self.logo else 0
            left = W / 2 - (w + (s + 14 if s else 0)) / 2
            if s: mark(left, 24, s)
            g.text(left + (s + 14 if s else 0) + w / 2, 61, self.name, 42, weight=700, align='center')
            if width(self.tagline, 18) > W - 60: self.warn('the tagline is too long for one line: shorten it', self.drawn)
            g.text(W / 2, 97, self.tagline, 18, 'sub', align='center')
        else:
            lines = wrap(self.tagline, self.stage[0] - 90, 19)
            y = H / 2 - (len(lines) * 27 + (82 if self.logo else 0)) / 2 + 22
            if self.logo: mark(56, y - 34, 58); y += 82
            g.text(54, y, self.name, 46, weight=700)
            g.text(56, y + 38, self.tagline, 19, 'sub', limit=self.stage[0] - 90)

    def svg(self, theme='light', still=None):
        """The finished film as text."""
        self._begin(); self.end()
        if not hasattr(self, 'body'):
            self.still = self.dip[0] - .1 if still is None else still  # the last moment: the name and the finished picture
            self._draw()
        colors = self.palettes[theme]
        def paint(m):
            k = m[1]
            if k[:1] == '#': return k.split('|')[theme == 'dark']
            if k in colors: return colors[k]
            return num(float(colors['shadow']) * float(k[1:]), 3)
        return re.sub('\x01(.*?)\x02', paint, self.body)

    def _draw(self):
        T, W, H, (sx, sy, sw, sh) = self.done, self.W, self.H, self.stage
        middle = sx + sw / 2, sy + sh / 2
        def cam(t):
            x, y, z = self._cam(t)
            return [('translate', 'px', 1, 1, middle[0] - x * z), ('', '', 1, 1, middle[1] - y * z), ('scale', '', 4, 420, z)]
        inside = ''.join(p.render() if isinstance(p, Thing) else p for p in self.parts)
        a, b = self.dip
        dip = self._keys([(0, 'opacity:1;transform:none', None), (a, 'opacity:1;transform:none', 'smooth'), (b, 'opacity:0;transform:translateY(6px)', None), (b + .06, 'opacity:0;transform:translateY(14px)', 'out'), (T, 'opacity:1;transform:none', None)])
        body = f'<g clip-path="url(#stage)"><g class="{dip}"><g class="{self._track(cam)}" data-world="1">{inside}</g></g></g>'
        c = self.color
        # The soft edges start early, are solid at first and lie on top, so no hairline shows when the picture is scaled.
        if self.layout == 'top': body += ''.join(f'<rect y="{sy - 6}" width="{W}" height="22" fill="url(#fade)"{turn}/>' for turn in ('', f' transform="rotate(180 {W / 2:g} {sy + sh / 2:g})"'))
        else: body += f'<rect x="{sx - 6}" width="36" height="{H}" fill="url(#fade)"/>'
        if self.clicks: body += f'<g clip-path="url(#stage)">{self._pointer()}</g>'
        body += self._words()
        grow = dict(spin='to{transform:rotate(360deg)}', blink='50%{opacity:.15}', breathe='50%{transform:scale(1.06)}', sway='0%,to{transform:rotate(-3deg)}50%{transform:rotate(3deg)}', bob='50%{transform:translateY(-4px)}')
        css = ''
        for k in sorted(self.idles): css += f'.{k}{{animation:{k} 1s {"linear" if k == "spin" else "ease-in-out"} infinite}}@keyframes {k}{{{grow[k]}}}'
        back = self._pct(self.dip[1])
        for item in self.css:
            if isinstance(item, str): css += item
            else: css += f'.{item[1]}{{{"fill-opacity:0;" if item[2] > self.still else ""}animation:{item[1]} {num(T)}s steps(1) infinite}}@keyframes {item[1]}{{0%,{back}{{fill-opacity:0}}{self._pct(item[2])}{{fill-opacity:1}}}}'
        said = '. '.join(p[1].replace('\n', ' ').rstrip('.。') for p in self.pages)
        label = esc(f'{self.name}: {self.tagline.rstrip(".。")}. {said}.')
        beats = []
        def opened(at):  # the camera has arrived, and nobody has clicked yet
            lands = max([s[1] for s in self.camera.shots if at <= s[0] < at + .7], default=0)
            return round(max(at + .7, min([lands] + [c[0] - .05 for c in self.clicks if c[0] > at])), 2)
        for b in sorted({*self.beats, *(opened(p[0]) for p in self.pages)}):
            if b < T and (not beats or b - beats[-1] > .4): beats.append(b)
        clips = ''.join(f'<clipPath id="{k}"><rect width="{num(w)}" height="{num(h)}" rx="{num(r)}"/></clipPath>' for (w, h, r), k in self.clips.items())
        self.body = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label}" lang="{self.lang}" data-seconds="{num(T)}" data-beats="{" ".join(num(b) for b in beats)}">'
                     f'<style>text{{font-family:{FONT}}}.m{{font-family:{MONO};font-variant-ligatures:none}}{css}'
                     f'@media (prefers-reduced-motion:reduce){{*{{animation-play-state:paused!important;animation-delay:-{num(self.still)}s!important}}}}</style>'
                     f'<defs><clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath><clipPath id="stage"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}"/></clipPath>{clips}'
                     f'<linearGradient id="fade" {"x2" if self.layout == "top" else "y2"}="0" {"y2" if self.layout == "top" else "x2"}="1"><stop offset=".28" stop-color="{c("bg")}"/><stop offset="1" stop-color="{c("bg")}" stop-opacity="0"/></linearGradient></defs>'
                     f'<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="{c("bg")}"/>{body}</g></svg>')

    def _pointer(self):
        T, touch, out = self.done, self.pointer == 'touch', ''
        c = self.color
        press = [(0, 'transform:scale(1)', None)]
        for t, hold in self.clicks:
            press += [(t - .1, 'transform:scale(1)', 'smooth'), (t, 'transform:scale(.8)', None), (t + hold, 'transform:scale(.8)', 'smooth'), (t + hold + .16, 'transform:scale(1)', None)]
        for t in self.rings:
            x, y = self._screen(t, *self.hand.at(t))
            small, big = 'transform:scale(.2);opacity:0', 'transform:scale(1.3);opacity:0'
            ring = self._keys([(0, small, None), (t - .02, small, 'linear'), (t, 'transform:scale(.3);opacity:.45', 'out'), (t + .55, big, None), (T - .05, big, 'linear'), (T, small, None)])
            out += f'<g transform="translate({num(x)} {num(y)})"><circle class="{ring}" r="{30 if touch else 26}" fill="{c("accent")}"/></g>'
        press.append((T, 'transform:scale(1)', None))
        def mouse(t):
            x, y = self._screen(t, *self.hand.at(t))
            later = self._screen(t + .05, *self.hand.at(t + .05))[0]
            return [('translate', 'px', 1, 1, x), ('', '', 1, 1, y), ('rotate', 'deg', 1, .35, 0 if touch else max(-9, min(9, (later - x) * .5)))]
        # The mouse steps aside while someone types. A finger is only there when it touches.
        on, off, seen = 'opacity:1', 'opacity:0', []
        if touch:
            seen = [(0, off, None)]
            for t, hold in self.clicks:
                if t - .3 <= seen[-1][0]: seen = seen[:-2]; seen.append((t + hold + .1, on, 'linear')); seen.append((t + hold + .35, off, None)); continue
                seen += [(t - .28, off, 'linear'), (t - .08, on, None), (t + hold + .1, on, 'linear'), (t + hold + .35, off, None)]
            seen.append((T, off, None))
        elif self.away:
            seen, here = [(0, on, None)], True
            marks = sorted([(t, 0) for t, _ in self.away] + [(m[0], 1) for m in self.hand.moves])
            for t, k in marks:
                if bool(k) != here: seen += [(t, on if here else off, 'linear'), (t + .2, off if here else on, None)]; here = bool(k)
            seen.append((T, on if here else off, None))
        art = (f'<circle r="19" fill="{c(("#1D1D1F", "#FFFFFF"))}" opacity=".22"/><circle r="19" fill="none" stroke="#fff" stroke-width="2" opacity=".7"/>' if touch
               else '<path d="M0 0V21.5L5.3 16.7L8.7 24.6L12.4 23L9 15.3H16.2Z" fill="#111" stroke="#fff" stroke-width="1.7" stroke-linejoin="round" transform="scale(1.18)"/>')
        inner = f'<g class="{self._keys(press)}">{art}</g>'
        if seen: inner = f'<g class="{self._keys(sorted(seen, key=lambda s: s[0]))}">{inner}</g>'
        return out + f'<g class="{self._track(mouse)}">{inner}</g>'

    def save(self, path, still=None, alt=None):
        """Write path-light.svg and path-dark.svg."""
        path = Path(path)
        files = {theme: path.with_name(f'{path.name}-{theme}.svg') for theme in ('light', 'dark')}
        svgs = {theme: self.svg(theme, still) for theme in files}
        if self.done > 32: self.warn(f'{self.done:.0f} seconds is long for a README: aim for 15 to 28', self.drawn)
        if not 2 <= len(self.pages) <= 6: self.warn(f'{len(self.pages)} pages: 3 to 5 works best', self.drawn)
        SAVED.append(dict(film=self, files=files, svgs=svgs, alt=alt, kb=round(max(len(t.encode()) for t in svgs.values()) / 1024)))
        if DRY: return self
        path.parent.mkdir(parents=True, exist_ok=True)
        for theme, file in files.items(): file.write_text(svgs[theme], encoding='utf-8')
        if not RUNNER: part('hints').drawn(SAVED[-1:], sys.argv[0])
        return self


class Span(tuple):
    """The time a drag takes. Use it to move other things together with the hand, then go on after it.

        with film.slide(volume, .2) as together:
            together(wave, tall=.3)
    """

    def __new__(cls, film, start, end):
        s = super().__new__(cls, (start, end))
        s.film = film
        film.now = end
        return s

    def __enter__(self):
        self.film.now = self[0]
        return lambda thing, **props: thing.to(time=self[1] - self[0], how='sine', **props)

    def __exit__(self, *_): self.film.now = max(self[1], self.film.now)


def plain_output():
    """Letters that arrive whole. On Windows a program that reads this may expect UTF-8 while Python writes something
    else. Then only ASCII is written, and &#21608; for the rest: every reader gets it right, and so does a README."""
    if not hasattr(sys.stdout, 'reconfigure'): return
    sys.stdout.reconfigure(errors='xmlcharrefreplace')
    if not sys.stdout.isatty() and (sys.stdout.encoding or '').lower().replace('_', '-') not in ('utf-8', 'utf8', 'cp65001'): sys.stdout.reconfigure(encoding='ascii', errors='xmlcharrefreplace')


def play(script, dry=False):
    """Run a film script, wherever it is, and return what it saved. dry: write no files."""
    import runpy
    script, here = Path(script), str(Path(__file__).resolve().parent)
    before = sys.path[:], sys.argv[:]
    sys.path.insert(0, here)
    import followshot  # this file comes first, even if the script has the same name
    followshot.SAVED.clear()
    followshot.DRY, followshot.RUNNER = dry, True
    sys.path[:] = [str(script.resolve().parent)] + [p for p in before[0] if str(Path(p or '.').resolve()) != here]  # "import check" in a script means the check.py of its project
    sys.argv = [str(script)]
    try: runpy.run_path(str(script), run_name='__main__')
    except SystemExit as e:
        if e.code not in (None, 0): raise
    finally: (sys.path[:], sys.argv[:]), followshot.DRY, followshot.RUNNER = before, False, False
    return list(followshot.SAVED)


def main(argv):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import followshot  # noqa: F401  the one the script will get
    sys.path.pop(0)
    return part('hints').run(argv, play)


if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
