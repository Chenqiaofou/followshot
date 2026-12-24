"""python3 -m unittest discover tests        The picture tests need Chrome, Chromium or Edge and are skipped without it."""
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills/followshot'
sys.path.insert(0, str(SKILL / 'scripts'))
import check
import followshot
from followshot import EASE, ICONS, Film, ease, num, width, wrap


def small(**how):
    f = Film('Test', 'A film for the tests.', **how)
    win = f.window(0, 0, 700, 380, 'Window')
    return f, win


class Clock(unittest.TestCase):
    def test_orders_take_no_time_and_the_hand_does(self):
        f, win = small()
        b = win.button(400, 200, 'Go')
        f.page('One.')
        start = f.now
        b.show(); f.look(b); win.card(10, 60, 90, 90).show('rise', delay=2)
        self.assertEqual(f.now, start)
        f.click(b)
        self.assertGreater(f.now, start + .5)

    def test_the_first_page_waits_for_the_title(self):
        f, win = small()
        f.page('One.')
        self.assertEqual(f.now, 1.5)

    def test_the_end_comes_after_everything(self):
        f, win = small()
        f.page('One.'); f.wait(2)
        win.rect(10, 60, 90, 90).show(delay=.9)
        f.end()
        self.assertGreater(f.dip[0], f.now - 3)
        self.assertGreaterEqual(f.finale, 1.5 + 2 + .9)

    def test_a_drag_with_company(self):
        f, win = small()
        s, other = win.slider(100, 200, 300, .5), win.rect(10, 60, 90, 90)
        f.page('One.')
        with f.slide(s, 1, 1.2) as together: together(other, dx=40)
        a, b, *_ = other.events[-1]
        knob = [e for e in s.knob.events if e[2] == 'dx'][-1]
        self.assertEqual((a, b), knob[:2])
        self.assertAlmostEqual(f.now, b, 2)


class Things(unittest.TestCase):
    def test_hidden_until_the_first_show(self):
        f, win = small()
        r = win.rect(10, 60, 90, 90)
        f.page('One.'); f.wait(1); r.show()
        self.assertEqual(r.value('o', 0), 0)
        self.assertEqual(r.value('o', f.now + 1), 1)

    def test_places_add_up_also_in_smaller_groups(self):
        f, win = small()
        g = win.add(100, 50, 200, 100).pivot(0, 0).start(scale=.5)
        r = g.rect(40, 20, 60, 30)
        self.assertEqual(r.place(0), (120, 60, 30, 15))

    def test_the_hand_carries_what_it_drags(self):
        f, win = small()
        g = win.add(0, 0, 700, 380).pivot(0, 0).start(scale=.5)
        r = g.rect(100, 200, 60, 60)
        f.page('One.'); f.drag(r, 200, 40)
        a, b, x, y, _ = f.hand.moves[-1]
        px, py, w, h = r.place(b)
        self.assertAlmostEqual(px + w / 2, x, 0)
        self.assertAlmostEqual(py + h / 2, y, 0)

    def test_text_can_change(self):
        f, win = small()
        t = win.text(20, 90, 'Before')
        f.page('One.'); f.wait(1); t.say('After'); f.wait(1)
        svg = f.svg()
        self.assertIn('>Before<', svg); self.assertIn('>After<', svg)

    def test_every_icon_and_every_piece_is_valid_svg(self):
        f, win = small()
        for n, name in enumerate(ICONS): win.icon(10 + n % 20 * 30, 60 + n // 20 * 30, name)
        win.menu(10, 200, ['One', ('trash', 'Two')]); win.notice(200, 200, 'Title', 'body'); win.bubble(600, 200, 'Hello there', mine=True)
        win.chart(10, 300, 200, 60, [1, 3, 2, 5]).show('draw'); win.bars(240, 300, 200, 60, [1, 3, 2, 5]).show_all(); win.progress(460, 300, 90, .4); win.spinner(600, 300)
        win.toggle(460, 320).turn(True); win.avatar(620, 330, 14, '小林'); win.app(640, 320, 'leaf', 30); win.tag(460, 350, 'Ready', icon='check'); win.count(560, 350, 0).run(9)
        f.page('One.'); f.wait(2)
        ET.fromstring(f.svg())

    def test_mistakes_are_named(self):
        f, win = small()
        for wrong in (lambda: win.icon(0, 0, 'unicorn'), lambda: win.rect(0, 0, 9, 9, fill='mauve'), lambda: win.show('explode'), lambda: win.to(width=3), lambda: Film('Empty').page('One.')):
            with self.assertRaises(ValueError) as e: wrong()
            self.assertGreater(len(str(e.exception)), 20)

    def test_words_with_signs_are_safe(self):
        f, win = small()
        win.text(20, 90, 'a < b && "c" > d'); f.page('Tom & Jerry <3'); f.wait(2)
        root = ET.fromstring(f.svg())
        self.assertIn('a < b && "c" > d', [t.text for t in root.iter('{http://www.w3.org/2000/svg}text')])


    def test_safari_can_set_coloured_and_typed_lines(self):
        """Safari spreads the letters when textLength meets tspans, and drops ordinary spaces at the start of a line."""
        f, win = small()
        term = win.terminal(20, 60, 500, 280)
        f.page('One.'); f.run(term, 'go now'); term.print([('  file', 'ink'), ('  12', 'amber')]); f.wait(2)
        for t in ET.fromstring(f.svg()).iter('{http://www.w3.org/2000/svg}text'):
            words = ''.join(t.itertext())
            self.assertFalse('textLength' in t.attrib and len(t), words)
            self.assertNotEqual(words[:1], ' ', words)


class Words(unittest.TestCase):
    def test_wrap_keeps_every_letter(self):
        for s in ('Then it leaves you alone.', '下雨？它就等等，明天再浇。', 'Mixed 中文 and English words'):
            lines = wrap(s, 120, 20)
            self.assertGreater(len(lines), 1)
            self.assertEqual(''.join(lines).replace(' ', ''), s.replace(' ', ''))
        self.assertEqual(wrap('one\ntwo', 999), ['one', 'two'])

    def test_width(self):
        self.assertEqual(width('中文', 20), 40)
        self.assertLess(width('iii'), width('WWW'))
        self.assertAlmostEqual(width('abc', 10, mono=True), 18.06, 1)

    def test_long_pages_are_reported(self):
        f, win = small()
        f.page('This sentence is far too long to be read while something else is moving'); f.wait(2)
        f.svg()
        self.assertTrue(any('fewer words' in w for w in f.warnings))


class Numbers(unittest.TestCase):
    def test_num(self):
        self.assertEqual([num(v) for v in (1, 1.5, -.001, .126, 100)], ['1', '1.5', '0', '0.13', '100'])

    def test_ease_starts_and_ends(self):
        for name in EASE:
            self.assertEqual((ease(name, 0), ease(name, 1)), (0, 1))
            self.assertAlmostEqual(ease(name, 1e-6), 0, 2)


class File(unittest.TestCase):
    def test_both_themes(self):
        f, win = small(accent=('#112233', '#AABBCC'))
        win.button(20, 80, 'Go'); f.page('One.'); f.wait(2)
        light, dark = f.svg('light'), f.svg('dark')
        self.assertIn('#112233', light); self.assertIn('#AABBCC', dark)
        self.assertNotIn('\x01', light + dark)
        self.assertEqual(re.sub('#[0-9A-Fa-f]{6}|opacity="[^"]*"', '', light), re.sub('#[0-9A-Fa-f]{6}|opacity="[^"]*"', '', dark))

    def test_nothing_github_would_block(self):
        for svg in sorted((ROOT / 'docs').rglob('*.svg')):
            with self.subTest(svg.name): self.assertEqual(check.check_source(svg.read_text(encoding='utf-8'))[0], [])

    def test_the_checker_sees_what_is_wrong(self):
        bad = '<svg xmlns="http://www.w3.org/2000/svg" onload="x()"><style>@import "a.css";@keyframes a{}</style><script/><image href="https://example.com/a.png"/><foreignObject/></svg>'
        found = ' '.join(check.check_source(bad)[0])
        for word in ('script', 'onload', '@import', 'href', 'foreignObject', 'viewBox', 'aria-label', 'prefers-reduced-motion'): self.assertIn(word, found)
        self.assertIn('not valid', check.check_source('<svg>')[0][0])

    def test_the_example_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / 'film.py').write_text((SKILL / 'assets/example.py').read_text(encoding='utf-8'), encoding='utf-8')
            out = subprocess.run([sys.executable, 'film.py'], cwd=tmp, env=dict(PYTHONPATH=str(SKILL / 'scripts'), PYTHONIOENCODING='utf-8'), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertEqual(out.returncode, 0, out.stdout.decode())
            self.assertTrue((Path(tmp) / 'demo-dark.svg').exists())
            self.assertNotIn(b'  ! ', out.stdout)


class Skill(unittest.TestCase):
    def test_the_skill_follows_the_rules(self):
        text = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        head = text.split('---')[1]
        self.assertEqual(re.search(r'^name: (.*)$', head, re.M)[1], SKILL.name)
        self.assertLess(len(re.search(r'^description: (.*)$', head, re.M)[1]), 1024)
        for path in re.findall(r'SKILL/([\w./]+\.\w+)', text): self.assertTrue((SKILL / path).exists(), path)

    def test_the_plugin_files(self):
        plugin, market = (json.loads((ROOT / '.claude-plugin' / n).read_text()) for n in ('plugin.json', 'marketplace.json'))
        self.assertEqual(plugin['name'], market['plugins'][0]['name'])
        self.assertEqual(plugin['version'], followshot.__version__)

    def test_the_guide_knows_every_method_and_icon(self):
        guide = (SKILL / 'references/api.md').read_text(encoding='utf-8')
        for owner in (Film, followshot.Thing):
            for name in vars(owner):
                if name[0] == '_' or name in ('value', 'place', 'render', 'svg', 'end', 'warn', 'color', 'tap'): continue
                self.assertRegex(guide, r'\b' + name + r'\b', name)
        for name in ICONS: self.assertRegex(guide, r'\b' + name + r'\b', name)


@unittest.skipUnless(check.find_browser(), 'no browser')
class Picture(unittest.TestCase):
    def look(self, f):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, 'a.svg').write_text(f.svg(), encoding='utf-8')
            said = io.StringIO()
            with redirect_stdout(said): code = check.main([str(Path(tmp, 'a.svg')), '--no-sheet'])
            return code, said.getvalue()

    def test_a_good_film_passes(self):
        f, win = small()
        b = win.button(300, 180, 'Go'); f.page('One.'); f.click(b); win.notice(420, 60, 'Done', 'It works').show('slide'); f.wait(1.5)
        self.assertEqual(self.look(f)[0], 0, self.look(f)[1])

    def test_words_that_do_not_fit(self):
        f, win = small()
        win.card(20, 60, 100, 60).text(10, 30, 'much too long for this card'); f.page('One.'); f.wait(2)
        self.assertIn('too wide for its box', self.look(f)[1])

    def test_words_on_top_of_each_other(self):
        f, win = small()
        win.text(100, 200, 'first words', 20); win.text(110, 204, 'second words', 20); f.page('One.'); f.wait(2)
        self.assertIn('on top of each other', self.look(f)[1])

    def test_words_under_a_card_are_fine(self):
        f, win = small()
        win.text(100, 200, 'first words', 20); win.card(60, 150, 300, 90).text(50, 52, 'second words', 20); f.page('One.'); f.wait(2)
        self.assertEqual(self.look(f)[0], 0, self.look(f)[1])

    def test_a_loop_that_jumps(self):
        f, win = small()
        f.page('One.'); f.wait(2)
        svg = re.sub(r'(data-seconds=")[\d.]+', r'\g<1>3', f.svg())  # as if it ended in the middle
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, 'a.svg').write_text(svg, encoding='utf-8')
            said = io.StringIO()
            with redirect_stdout(said): check.main([str(Path(tmp, 'a.svg')), '--no-sheet'])
        self.assertIn('the loop jumps', said.getvalue())


if __name__ == '__main__': unittest.main()
