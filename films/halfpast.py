"""Halfpast, a web app that does not exist: it finds a time when everyone is awake."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/followshot/scripts'))
from followshot import Film


def clock(h, lang):
    h %= 24
    if lang == 'zh': return f'{int(h)}:{int(h % 1 * 60):02d}'
    return f'{(int(h) + 11) % 12 + 1}:{int(h % 1 * 60):02d} {"AM" if h < 12 else "PM"}'


LEFT, HOUR, ZERO, BEGIN, GOAL = 214, 27, 4, 20.0, 13.5
X = lambda h: LEFT + (h - ZERO) * HOUR


class Scene:
    """The window and what happens in it. The film of followshot itself plays the same scene, smaller."""

    def __init__(self, win, lang, accent='accent'):
        self.accent = accent
        self.win, self.f, self.lang = win, win.film, lang
        t = self.t = (lambda en, zh: zh) if lang == 'zh' else (lambda en, zh: en)
        win.text(26, 88, t('Design review', '设计评审'), 24, weight=700)
        win.text(26, 112, t('45 minutes, 4 people', '45 分钟，4 个人'), 15, 'sub')
        # Each row is one person's day. The green part is when they are awake and working.
        self.people = (('Ana', t('Lisbon', '里斯本'), 0, 8, 19, '#E5735C'), ('Kofi', t('Accra', '阿克拉'), 0, 9, 19.5, '#4C7DF0'), ('Mei', t('Taipei', '台北'), 8, 4, 14.2, '#C05FC9'), ('Sam', t('New York', '纽约'), -5, 13, 24, '#D9922B'))
        self.rows, self.times, self.oks = [], [], []
        for n, (name, city, zone, a, b, color) in enumerate(self.people):
            r = win.add(0, 164 + n * 56, 780, 48)
            r.avatar(44, 24, 18, name, color)
            r.text(74, 21, name, 17, weight=600)
            self.times.append(r.text(74, 40, f'{city} {clock(BEGIN + zone, lang)}', 13.5, 'sub'))
            r.rect(LEFT, 6, 20 * HOUR, 36, 10, 'hover')
            r.rect(X(a), 6, (b - a) * HOUR, 36, 10, accent, extra='opacity=".22"')
            lit = r.rect(X(a), 6, (b - a) * HOUR, 36, 10, accent, extra='opacity=".5"')
            ok = r.add(50, 28, 17, 17)
            ok.circle(8.5, 8.5, 9.5, 'panel'); ok.circle(8.5, 8.5, 8, 'green'); ok.icon(3.5, 3.5, 'check', 10, 'white', thick=2.6)
            if not a <= BEGIN <= b: self.oks.append((ok.start(opacity=0), lit.start(opacity=0), b))
            self.rows.append(r)
        self.grip = win.add(X(BEGIN) - 46, 122, 92, 262)
        self.grip.parts.append(f'<path d="M46 30V262" stroke="{self.f.color("ink")}" stroke-width="2.5" stroke-linecap="round"/>')
        self.grip.rect(0, 0, 92, 32, 16, 'ink')
        self.label = self.grip.text(46, 21.5, clock(BEGIN, lang), 15.5, 'panel', 600, 'center')
        self.grey = win.button(596, 72, t('1 of 4 can come', '4 人里 1 人能来'), look='soft', color='sub', size=16, w=158, h=40)
        self.book = win.button(596, 72, t('Book ', '订 ') + clock(GOAL, lang), size=16, w=158, h=40, color=None if accent == 'accent' else accent)
        self.done = win.button(596, 72, t('Booked', '订好了'), 'check', 'soft', color='green', size=16, w=158, h=40)

    def drag(self, see=None, time=2.6, follow=None):
        """Drag the line to a time that works. Things change at the moment the hand passes them. follow: a box the camera moves to meanwhile."""
        f, t, lang, far = self.f, self.t, self.lang, BEGIN - GOAL
        f.drag(self.grip, -far * HOUR, 0, time, at=(.6, .1), see=see, lift=False)
        f.now -= time
        if follow: f.look(follow, time=time)
        when = lambda h: time * math.acos(1 - 2 * (BEGIN - h) / far) / math.pi  # when the hand gets to this hour
        for k in range(1, int(far * 2) + 1):
            h = BEGIN - k / 2
            self.label.say(clock(h, lang), when(h) - .02, .03)
            for p, tx in zip(self.people, self.times): tx.say(f'{p[1]} {clock(h + p[2], lang)}', when(h) - .02, .03)
        self.grey.say(t('3 of 4 can come', '4 人里 3 人能来'), when(19) - .02, .03)
        for ok, lit, b in self.oks: ok.show('pop', delay=when(b)); lit.show(delay=when(b), time=.2)
        self.grey.hide(delay=time, time=.15); self.book.show('pop', delay=time)
        f.now += time

    def click(self, see):
        self.f.click(self.book, see=see)
        self.book.hide(delay=.1, time=.1); self.done.show(delay=.15, time=.1)

    def invite(self, delay=0):
        for n, (r, p) in enumerate(zip(self.rows, self.people)):
            note = r.add(LEFT + 10, 10, 116, 28)
            note.rect(0, 0, 116, 28, 14, 'panel')
            note.icon(10, 6.5, 'mail', 15, self.accent, thick=1.7)
            note.text(32, 19, clock(GOAL + p[2], self.lang), 14.5, weight=600)
            note.show('pop', delay=delay + n * .16)


def film(lang='en'):
    t = (lambda en, zh: zh) if lang == 'zh' else (lambda en, zh: en)
    f = Film('Halfpast', t('Meeting times that suit everyone.', '找一个大家都醒着的时间开会。'), accent=('#0F8A6A', '#3CCFA4'), logo='clock', lang=lang)
    s = Scene(f.browser(0, 0, 780, 404, 'halfpast.app/new'), lang)

    f.page(t('Four people. Four time zones.', '四个人，四个时区。'))
    f.look((0, 130, 620, 270))
    for n, r in enumerate(s.rows): r.to(dx=6, delay=.5 + n * .12, time=.2); r.to(dx=0, delay=.7 + n * .12, time=.3)
    f.wait(2.1)

    f.page(t('Drag until it is all green.', '拖到全绿为止。'))
    f.point((X(BEGIN) - 30, 122, 60, 32), see=(170, 106, 600, 286))
    s.drag((170, 106, 600, 286))
    f.wait(1.1)

    f.page(t('Book it once.', '订一次就好。'))
    s.click((300, 56, 480, 252))
    f.wait(.7)
    f.look((0, 120, 440, 292))
    s.invite(.7)
    f.wait(2.6)
    return f


if __name__ == '__main__':
    here = Path(__file__).resolve().parents[1] / 'docs/films'
    film('en').save(here / 'halfpast')
    film('zh').save(here / 'halfpast-zh')
