"""Sprig, a phone app that does not exist: it remembers your plants."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/followshot/scripts'))
from followshot import Film

LEAF = 'M0 0C-15 -16 -15 -44 0 -62C15 -44 15 -16 0 0Z'


def plant(where, x, y, size, thirsty=False):
    """A plant in a pot, standing on x, y. Returns its leaves; thirsty ones hang down."""
    g = where.add(x, y)
    c, leaves = where.film.color, []
    grow = g.add()
    grow.parts.append(f'<g transform="scale({size})">')
    for angle, tone, long in ((-66, '#3C8F5A', .8), (66, '#3C8F5A', .8), (-36, '#4FAE70', .95), (36, '#4FAE70', .95), (0, '#63C586', 1.08)):
        k = grow.add(0, -46)
        k.parts.append(f'<g transform="scale({long})"><path d="{LEAF}" fill="{tone}"/><path d="M0 0V-46" stroke="#2C7547" stroke-width="1.6" stroke-linecap="round" opacity=".5"/></g>')
        k.start(turn=angle * (1.8 if thirsty else 1) + (26 if thirsty and not angle else 0), scale=.8 if thirsty else 1)
        k.rest = angle
        leaves.append(k)
    grow.parts.append(f'<path d="M-25 -48H25L20 0H-20Z" fill="{c(("#D9825B", "#C9734D"))}"/><rect x="-29" y="-54" width="58" height="13" rx="4" fill="{c(("#E8946C", "#D9825B"))}"/></g>')
    return leaves


def film(lang='en'):
    t = (lambda en, zh: zh) if lang == 'zh' else (lambda en, zh: en)
    f = Film('Sprig', t('Remembers your plants, so you don\'t have to.', '替你记着家里的植物。'), accent=('#2E9E5B', '#4CC97E'), layout='side', pointer='touch', logo='leaf', lang=lang, size=(880, 580))
    s = f.phone(0, 0, 290, 572)
    s.text(20, 82, t('Good morning', '早上好'), 27, weight=700)
    head = s.text(20, 107, t('One plant is thirsty', '有一盆渴了'), 16, 'sub')

    big = s.card(16, 124, 240, 256, 24)
    sky = big.add(8, 8, 224, 176).mask(18)
    sky.rect(0, 0, 224, 176, 0, ('#DDF3E4', '#1F3B2B'))
    sky.circle(176, 42, 20, ('#FFD166', '#F0C04F'))
    sky.parts.append(f'<path d="M0 150C60 138 150 160 224 144V176H0Z" fill="{f.color(("#C4E8D0", "#28503A"))}"/>')
    grey = sky.rect(0, 0, 224, 176, 0, ('#B9C9D6', '#1B2733'))
    leaves = plant(sky, 112, 162, 1.06, thirsty=True)
    big.text(18, 212, t('Monstera', '龟背竹'), 19, weight=700)
    dry = big.tag(18, 222, t('Thirsty', '渴了'), 'amber', 13)
    happy = big.tag(18, 222, t('Happy', '开心'), 'green', 13, 'check')
    water = big.add(176, 194, 50, 50)
    water.circle(25, 25, 25, 'accent')
    water.icon(12.5, 12, 'drop', 25, 'white', thick=1.5)

    rain = s.card(16, 392, 240, 66, 20)
    rain.app(13, 14, 'cloud', 38, 'soft', 'accent')
    rain.text(62, 30, t('Skip if it rains', '下雨就不浇'), 15.5, weight=600)
    wet = rain.text(62, 49, t('Rain at 3 PM', '下午 3 点有雨'), 13, 'sub')
    flip = rain.toggle(184, 20, False, 26)
    fern = s.card(16, 470, 240, 66, 20)
    plant(fern.add(32, 56), 0, 0, .42)
    fern.text(62, 30, t('Fern', '蕨'), 15.5, weight=600)
    fern.text(62, 49, t('Fine until Thursday', '周四之前都不用管'), 13, 'sub')

    f.page(t('See who is thirsty.', '谁渴了，\n一眼看到。'))
    f.look((10, 60, 270, 340))
    dry.to(scale=1.16, delay=1.1, time=.2); dry.to(scale=1, delay=1.35, time=.25)
    f.wait(2.4)

    f.page(t('Tap.\nWatered.', '点一下，\n浇好了。'))
    f.tap(water, see=(10, 120, 270, 290))
    for n in range(7):
        x = 88 + (n * 37) % 50
        d = sky.add(x, 26, 10, 14, '<path d="M5 0s5 6 5 9.500a5 5 0 0 1-10 0C0 6 5 0 5 0z" fill="#58A8F5"/>')
        d.show(delay=.1 + n * .12, time=.06); d.to(dy=78, delay=.1 + n * .12, time=.42, how='linear'); d.hide(delay=.46 + n * .12, time=.08)
    for n, k in enumerate(leaves): k.to(turn=k.rest, scale=1, delay=.55 + n * .1, time=.95, how='pop')
    dry.hide(delay=1); happy.show('pop', delay=1.1)
    head.say(t('Everyone is happy', '大家都很好'), delay=1.2)
    water.to(opacity=.35, delay=1.1)
    f.wait(2.7)

    f.page(t('Rain?\nIt waits.', '下雨？\n它就等等。'))
    f.tap(flip, see=(10, 210, 270, 270))
    flip.turn(True)
    wet.say(t('Skipping today', '今天不浇了'), delay=.3, color='accent')
    grey.show(delay=.35, time=.6)
    for x, y, k, late in ((30, 18, 1, 0), (118, 34, .8, .15)):
        w = sky.add(x, y, 80 * k, 40 * k, f'<path transform="scale({k})" d="M18 40a16 16 0 0 1-1-32 22 22 0 0 1 42 4 14 14 0 0 1-1 28z" fill="{f.color(("#FFFFFF", "#8FA3B5"))}"/>')
        w._from('dx', -60); w.show(delay=.4 + late, time=.4); w.to(dx=0, delay=.42 + late, time=.9, how='out')
    for n in range(9):
        q = sky.path(38 + n * 19 + (n % 2) * 3, 62 + (n * 13) % 12, 'M0 0l-3 12', 'none', '#58A8F5', 2.4, 4, 12)
        for k in range(4): q._from('dy', 0, .9 + n * .06 + k * .55); q.to(dy=80, delay=.92 + n * .06 + k * .55, time=.5, how='linear')
        q.show(delay=.9 + n * .06, time=.1); q.hide(delay=3.05 + n * .03, time=.1)
    f.wait(2.6)

    f.page(t('Then it leaves you alone.', '然后就\n不打扰你了。'))
    f.look((0, 0, 290, 300))
    note = s.top.card(8, 40, 256, 66, 20)
    note.app(12, 14, 'leaf', 38)
    note.text(60, 30, t('Nothing to do', '今天没事了'), 15.5, weight=600)
    note.text(60, 49, t('See you on Thursday.', '周四见。'), 13.5, 'sub')
    note._from('dy', -110); note.show(delay=.7, time=.1); note.to(dy=0, delay=.72, time=.55, how='out')
    f.wait(2.9)
    return f


if __name__ == '__main__':
    here = Path(__file__).resolve().parents[1] / 'docs/films'
    film('en').save(here / 'sprig')
    film('zh').save(here / 'sprig-zh')
