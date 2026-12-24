"""The film at the top of the README, made with followshot, about followshot."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'skills/followshot/scripts')]
from followshot import Film, width
from halfpast import GOAL, X, Scene

GREEN = ('#0F8A6A', '#3CCFA4')  # the colour of Halfpast
LOGO = ('<rect width="64" height="64" rx="15" fill="#2F6BFF"/><path d="M13 24V17a4 4 0 0 1 4-4h7M40 13h7a4 4 0 0 1 4 4v7M51 40v7a4 4 0 0 1-4 4h-7M24 51h-7a4 4 0 0 1-4-4v-7" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".6"/>'
        '<path transform="translate(25 21) scale(1.22)" d="M0 0V21.5L5.3 16.7L8.7 24.6L12.4 23L9 15.3H16.2Z" fill="#fff"/>')


def thumb(where, x, y, n):
    """One frame of the storyboard."""
    c = where.film.color
    k = where.card(x, y, 92, 64, 10)
    bars = ''.join(f'<rect x="{a}" y="{b}" width="{w}" height="7" rx="3.5" fill="{c(GREEN)}" opacity="{o}"/>' for a, b, w, o in ((24, 14, 40, .3), (30, 27, 44, .3), (14, 40, 34, .3)))
    lit = bars.replace('".3"', '".75"')
    mouse = '<path transform="translate({} {}) scale(.62)" d="M0 0V21.5L5.3 16.7L8.7 24.6L12.4 23L9 15.3H16.2Z" fill="#111" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/>'
    if n == 0: k.parts.append(bars)
    if n == 1: k.parts.append(lit + f'<path d="M46 8V54" stroke="{c("ink")}" stroke-width="2.4" stroke-linecap="round"/>' + mouse.format(47, 34))
    if n == 2: k.parts.append(f'<rect x="17" y="21" width="58" height="22" rx="7" fill="{c(GREEN)}"/>' + mouse.format(54, 32))
    return k


def film(lang='en'):
    t = (lambda en, zh: zh) if lang == 'zh' else (lambda en, zh: en)
    f = Film('followshot', t('Say one sentence. Get a film that plays in your README.', '说一句话，README 里就多一部会自己播的短片。'), accent=('#2F6BFF', '#6C96FF'), logo=LOGO, lang=lang)

    agent = f.window(0, 0, 336, 412, t('Your agent', '你的 AI 助手'))
    ask = t('Make a film for my README', '给我的 README 做个短片')
    field = agent.field(16, 354, 304, t('Ask for anything', '想做什么？'), h=42, size=15.5)
    send = field.circle(281, 21, 14, 'accent')
    send.icon(6, 6, 'send', 16, 'on', thick=1.8)

    hello = agent.add(28, 150, 280, 110)
    hello.app(118, 0, 'sparkle', 44, 'soft', 'accent')
    hello.text(140, 80, t('What shall we make?', '今天做点什么？'), 19, weight=600, align='center')

    page = f.browser(356, 0, 476, 412, 'README.md')
    page.text(24, 88, 'Halfpast', 25, weight=700)
    page.lines(24, 102, [260], thick=8)
    empty = page.rect(24, 126, 428, 222, 9, 'none', 'faint', 1.6, 'stroke-dasharray="6 6"')
    page.lines(24, 368, [428, 330], gap=20)
    frame = page.add(24, 126, 780, 404).pivot(0, 0).start(scale=.549)
    s = Scene(frame.browser(0, 0, 780, 404, 'halfpast.app/new'), lang, GREEN)
    ox, oy, k = 380, 126, .549
    box = lambda x, y, w, h: (ox + x * k, oy + y * k, w * k, h * k)  # from the small window to the world

    f.page(t('Say one sentence.', '说一句话就行。'))
    said = f.type(field, ask, see=(0, 236, 336, 176))
    f.wait(.25)
    send.to(scale=.86, time=.08); send.to(scale=1, delay=.09, time=.2)
    said.hide(delay=.08, time=.08); said.caret.hide(delay=.08, time=.05)
    f.wait(.45)

    f.page(t('It picks the shots.', '镜头它来选。'))
    f.look((0, 40, 336, 300))
    hello.hide()
    agent.bubble(320, 58, ask, mine=True, size=15.5).show('pop', delay=.45)
    for n, (y, words) in enumerate(((128, t('Read your project', '读完你的项目')), (156, t('Picked 3 things to show', '挑了 3 个功能来演')), (292, t('Drew demo.svg, 58 KB', '画好 demo.svg，58 KB')))):
        line = agent.add(20, y, 296, 22)
        line.circle(8, 8, 8, 'green'); line.icon(3, 3, 'check', 10, 'white', thick=2.6)
        line.text(26, 13.5, words, 15.5, weight=500)
        line.show('rise', delay=(.75, 1.25, 2.9)[n])
    for n in range(3): thumb(agent, 20 + n * 102, 196, n).show('pop', delay=1.65 + n * .28)
    empty.hide(delay=3)
    frame.show(delay=3)
    f.wait(3.7)

    f.page(t('The camera follows the mouse.', '镜头跟着鼠标走。'))
    f.point(s.grip, at=(.6, .1), see=box(470, 90, 330, 160))
    s.drag(follow=box(330, 90, 330, 160))
    f.wait(.25)
    s.click(box(450, 54, 330, 158))
    f.wait(.9)

    # The same spot twice: the pixels of the real GIF (tools/pixels.py), and this SVG.
    f.page(t('Zoom in. Still sharp.', '放大看，还是清楚。'))
    gif = json.loads((HERE / 'gif-pixels.json').read_text())
    size = 1 / .93564
    old = s.grip.add((gif['x'] - 472.28) * size, (gif['y'] - 252.15) * size, gif['w'] * size, gif['h'] * size)
    step, strips = 7, []
    for a in range(0, gif['w'], step):
        shapes = {}
        for y, row in enumerate(gif['rows']):
            x, end = a, min(a + step, gif['w'])
            while x < end:
                run = x
                while run < end and row[run] == row[x]: run += 1
                shapes.setdefault(row[x], []).append(f'M{x} {y}h{run - x}v1h{x - run}z')
                x = run
        strip = old.add(0, 0, 0, 0, f'<g transform="scale({size:.4f})" shape-rendering="crispEdges">' + ''.join(f'<path fill="#{c}" d="{"".join(d)}"/>' for c, d in shapes.items()) + '</g>')
        strips.append(strip.show(time=.2))
    f.look(box(X(GOAL) - 52, 98, 104, 66), 8.4, time=1.7)
    def label(words, color, delay):
        g = s.grip.add(46, -8, 0, 0)
        w = width(words, 5.4, 700) + 7
        g.rect(-w / 2, -5.2, w, 9.6, 4.8, color).w = 0
        g.text(0, 1.45, words, 5.4, 'white', 700, 'center')
        return g.show(delay=delay)
    bad = label('GIF  5.2 MB', '#8A8A92', 1.3)
    f.wait(3)
    edge = s.grip.rect(-2, -1.5, .8, 35, .4, 'accent').show(time=.1)
    edge.to(dx=97, time=1.1, how='linear')
    for n, strip in enumerate(strips): strip.hide(delay=1.1 * (n + .9) / len(strips), time=.03)
    edge.hide(delay=1.1, time=.1)
    bad.hide(delay=.5); label('SVG  58 KB', 'accent', .6).hide(delay=2.6)
    f.wait(2.6)
    return f


if __name__ == '__main__':
    film('en').save(HERE.parent / 'docs/hero')
    film('zh').save(HERE.parent / 'docs/hero-zh')
