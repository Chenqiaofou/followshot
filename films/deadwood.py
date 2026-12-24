"""Deadwood, a command line tool that does not exist: it finds the code nobody calls."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/followshot/scripts'))
from followshot import Film, width


def film(lang='en'):
    t = (lambda en, zh: zh) if lang == 'zh' else (lambda en, zh: en)
    f = Film('Deadwood', t('Find the code nobody calls.', '找出没人用的代码。'), accent=('#C2571A', '#FF9A5C'), logo='leaf', lang=lang)
    term = f.terminal(0, 0, 620, 404, '~/shop', size=17)
    # What was there before the film starts: the first picture should not be an empty window.
    term.text(22, term.line_y(0), '❯', 17, 'term-green', 600, mono=True)
    term.text(22 + width('❯ ', 17, mono=True), term.line_y(0), 'npm test', 17, 'term-ink', mono=True)
    term.text(22, term.line_y(1), [('✓ ', 'term-green'), (t('148 passed', '148 项通过'), 'term-ink')], 17, 'term-ink', mono=True)
    term.row = 2
    term.ready.y += 2 * term.step

    f.page(t('One command.', '一条命令。'))
    term.ready.hide(time=.05)
    f.run(term, 'deadwood scan', see=(0, 28, 440, 210))
    line = term.line_y(term.row)
    ring = term.spinner(31, line - 6, 7, 'term-amber').show(time=.1)
    word = term.text(52, line, t('Reading 1,842 files', '正在读 1,842 个文件'), 17, 'term-ink', mono=True).show(time=.1)
    bar = term.progress(22, line + 20, 330, 0, 8, 'term-amber')
    bar.show(time=.1)
    bar.fill.to(wide=1, time=1.3, how='sine')
    f.wait(1.35)
    for k in (ring, word, bar): k.hide(time=.1)
    term.print([('✓ ', 'green'), t('Read 1,842 files in 1.3 s', '1.3 秒读完 1,842 个文件')], delay=.1)
    f.wait(.9)

    f.page(t('It tells you why.', '还告诉你为什么。'))
    f.look((0, 150, 560, 250))
    term.print([(t('  FILE                 LINES   LAST CALLED', '  文件                 行数    上次被调用'), 'dim')], skip=1)
    rows = (('utils/oldCart.js', '412', t('2 years ago', '2 年前')), ('api/coupons.js', '388', t('never', '从来没有')), ('ui/Popup2.jsx', '257', t('14 months ago', '14 个月前')), ('lib/date-fix.js', '147', t('never', '从来没有')))
    first = term.row
    glow = term.rect(12, term.line_y(first) - 20, 596, 28, 7, 'term-line').start(opacity=0)
    marks = []
    for n, (name, lines, last) in enumerate(rows):
        y = term.line_y(term.row)
        term.print([('  ' + name.ljust(21), 'ink'), (lines.rjust(5), 'amber'), ('   ' + last, 'red' if last == rows[1][2] else 'dim')], delay=.3 + n * .14)
        marks.append(term.path(23, y - 6, 'M0 0L4 4.5 11 -5', 'none', 'term-green', 2.4, 11, 9))
    f.wait(1.2)
    glow.to(opacity=1, time=.15)
    f.wait(.5)
    for n in range(1, 4):
        glow.to(dy=n * term.step, time=.16)
        f.wait(.42)
    f.wait(.4)

    f.page(t('Press D. Gone.', '按一下 D，没了。'))
    key = f.add(432, 304, 80, 80)
    key.card(0, 0, 80, 80, 17)
    key.text(40, 54, 'D', 38, weight=700, align='center')
    key.show('pop')
    f.wait(.75)
    key.to(scale=.88, time=.09); key.to(scale=1, delay=.1, time=.22)
    glow.to(opacity=0, time=.15)
    for n, m in enumerate(marks):
        m.show('draw', delay=.12 + n * .13, time=.22)
        term.path(44, term.line_y(first + n) - 6, 'M0 0H250', 'none', 'term-dim', 1.8, 250, 1).show('draw', delay=.16 + n * .13, time=.3)
    f.wait(1.6)

    f.page(t('Your project, lighter.', '项目一下就轻了。'))
    key.hide('pop')
    term.rect(0, 0, 620, 404, 14, 'black').show(time=.4).to(opacity=.55, time=.4)
    board = f.card(110, 90, 400, 224, 24)
    board.show('rise', delay=.15)
    f.look((80, 64, 460, 276))
    n = board.count(200, 108, 0, 80, 'accent', 700, 'center', '−{:,.0f}')
    n.run(1204, 1.1, delay=.4)
    board.text(200, 148, t('lines, and every test still passes', '行代码，测试照样全过'), 18, 'sub', align='center')
    board.tag(143, 172, t('148 passed', '148 项通过'), 'green', 15, 'check').show('pop', delay=1.5)
    f.wait(2.9)
    return f


if __name__ == '__main__':
    here = Path(__file__).resolve().parents[1] / 'docs/films'
    film('en').save(here / 'deadwood')
    film('zh').save(here / 'deadwood-zh')
