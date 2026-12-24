"""python3 -m unittest discover tests        The picture tests need Chrome, Chromium or Edge and are skipped without it."""
import html
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills/followshot'
sys.path.insert(0, str(SKILL / 'scripts'))
import check
import followshot
from followshot import EASE, ICONS, Film, ease, num, width, wrap

hints, project = followshot.part('hints'), followshot.part('project')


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


class Camera(unittest.TestCase):
    def test_a_box_stays_whole(self):
        for layout, boxes in (('top', [(20, 40, 300, 150), (300, 200, 400, 180), (0, 0, 120, 200)]), ('side', [(10, 60, 260, 200), (100, 300, 180, 60)])):
            f = Film('Test', 'A film for the tests.', layout=layout)
            win = f.window(0, 0, 700, 380) if layout == 'top' else f.phone(0, 0)
            f.page('One.')
            for x, y, w, h in boxes:
                f.click(win.rect(x + w - 12, y + h - 12, 10, 10), see=(x, y, w, h))  # the hand pulls the camera into a corner
                f.wait(2)
                arrived = f.camera.shots[-1][1]
                for t in (arrived, (arrived + f.now) / 2, f.now):
                    (left, top), (right, bottom) = f._screen(t, x, y), f._screen(t, x + w, y + h)
                    sx, sy, sw, sh = f.stage
                    self.assertGreater(left, sx - 3); self.assertGreater(top, sy + 5)  # the soft edge is 16 high, and hardly there in its last third
                    self.assertLess(right, sx + sw + 3); self.assertLess(bottom, sy + sh - 5 if layout == 'top' else sy + sh + 3)

    def test_the_mouse_does_not_cover_the_words(self):
        f, win = small()
        b = win.button(300, 180, 'Save'); f.page('One.'); f.click(b)
        x, y, w, h = b.place()
        self.assertGreater(f.hand.at(f.now)[1], y + h * .7)
        f.click(b, at=(.5, .5))
        self.assertAlmostEqual(f.hand.at(f.now)[1], y + h / 2, 3)


class Things(unittest.TestCase):
    def test_no_colour(self):
        f, win = small()
        win.path(10, 60, 'M0 0h9', None, 'ink')
        self.assertIn('fill="none"', f.svg())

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

    def test_a_terminal_can_open_with_words_in_it(self):
        f = Film('Test', 'A film for the tests.')
        term = f.terminal(0, 0, 620, 360)
        old = term.print('npm test'); term.print('148 passed', skip=1)
        self.assertEqual((old.value('o', 0), term.row, term.ready.y + term.size), (1, 3, term.line_y(3)))  # the prompt waits below
        f.page('One.')
        f.run(term, 'pico scan')
        new = term.print('done')
        self.assertEqual((term.ready.value('o', f.now), new.value('o', 0), new.value('o', f.now + 1)), (0, 0, 1))

    def test_a_terminal_that_answers_without_a_command(self):
        f = Film('Test', 'A film for the tests.')
        term = f.terminal(0, 0, 620, 360)
        f.page('One.'); term.print('build started', delay=.5)
        self.assertEqual((term.ready.value('o', f.now + .4), term.ready.value('o', f.now + .7)), (1, 0))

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
        self.assertTrue(any('page 1' in w and 'is too long' in w and '(line ' in w for w in f.warnings))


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
        found = ' '.join(p['what'] for p in check.check_source(bad)[0])
        for word in ('script', 'onload', '@import', 'href', 'foreignObject', 'viewBox', 'aria-label', 'prefers-reduced-motion'): self.assertIn(word, found)
        self.assertIn('not valid', check.check_source('<svg>')[0][0]['what'])

    def test_the_example_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / 'film.py').write_text((SKILL / 'assets/example.py').read_text(encoding='utf-8'), encoding='utf-8')
            out = subprocess.run([sys.executable, 'film.py'], cwd=tmp, env=dict(os.environ, PYTHONPATH=str(SKILL / 'scripts'), PYTHONIOENCODING='utf-8'), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertEqual(out.returncode, 0, out.stdout.decode())
            self.assertTrue((Path(tmp) / 'demo-dark.svg').exists())
            self.assertNotIn(b'  ! ', out.stdout)


class AnyAgent(unittest.TestCase):
    """What an agent runs, in a fresh project, with nothing set up."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve() / 'my project'
        self.skill = self.home / '.agents/skills/followshot'
        shutil.copytree(SKILL, self.skill, ignore=shutil.ignore_patterns('__pycache__'))
        (self.home / 'docs').mkdir()
        shutil.copy(SKILL / 'assets/example.py', self.home / 'docs/film.py')
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('PYTHON')}
        if self.speaks:  # Python reads this file when it starts: lines end as they do on Windows
            (Path(tmp.name) / 'windows').mkdir()
            (Path(tmp.name) / 'windows/sitecustomize.py').write_text("import sys\nsys.stdout.reconfigure(newline='\\r\\n')\n", encoding='utf-8')
            self.env.update(self.speaks, PYTHONPATH=str(Path(tmp.name) / 'windows'))

    speaks = {}  # what the system writes to a pipe; the classes below stand for other systems

    def run_it(self, script, *words, **env):
        return self.run_command([sys.executable, str(self.skill / 'scripts' / script), *words], **env)

    def run_command(self, command, **env):
        out = subprocess.run(command, shell=isinstance(command, str), cwd=self.home, env=dict(self.env, **env), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if self.speaks and out.stdout: self.assertIn(b'\r\n', out.stdout)
        out.stdout = out.stdout.replace(b'\r\n', b'\n')  # the end of a line is not a part of its last word
        self.assertNotIn(b'\r', out.stdout)
        return out

    def test_a_script_finds_the_engine_by_itself(self):
        out = self.run_it('followshot.py', 'docs/film.py')
        self.assertEqual(out.returncode, 0, out.stdout.decode())
        self.assertTrue((self.home / 'docs/demo-dark.svg').exists())
        lines = out.stdout.decode().splitlines()
        self.assertEqual(lines[2], 'Suggested next step: check it')
        self.assertTrue(lines[3].endswith('.agents/skills/followshot/scripts/check.py docs/demo-light.svg --script docs/film.py'), lines[3])
        self.assertEqual(len(self.run_it('followshot.py', 'docs/film.py', '--quiet').stdout.splitlines()), 1)

    def test_the_name_of_the_script_does_not_matter(self):
        for name in ('followshot.py', 'check.py'):
            shutil.copy(SKILL / 'assets/example.py', self.home / 'docs' / name)
            self.assertEqual(self.run_it('followshot.py', f'docs/{name}').returncode, 0, name)

    def test_a_script_can_use_its_neighbours(self):
        (self.home / 'docs/check.py').write_text("NAME = 'Neighbour'\n", encoding='utf-8')
        (self.home / 'docs/two.py').write_text("import sys, check\nfrom followshot import Film\nprint(check.NAME, __name__, len(sys.argv))\n", encoding='utf-8')
        self.assertEqual(self.run_it('followshot.py', 'docs/two.py', '--quiet').stdout.split(), [b'Neighbour', b'__main__', b'1'])

    def test_a_project_with_the_same_file_names(self):
        """hints.py, check.py and project.py are names that many projects use. Each side gets its own."""
        for name in ('hints', 'check', 'project'): (self.home / 'docs' / f'{name}.py').write_text(f"MINE = 'my {name}'\n", encoding='utf-8')
        film = (self.home / 'docs/film.py').read_text(encoding='utf-8')
        ours, own = 'from followshot import Film\n', 'import hints, check, project\nprint(hints.MINE, check.MINE, project.MINE)\n'
        self.assertIn(ours, film)
        for order in (own + ours, ours + own):
            (self.home / 'docs/film.py').write_text(film.replace(ours, order), encoding='utf-8')
            for old_way in (False, True):  # with PYTHONPATH the script runs by itself, and save() has to find our file
                for svg in (self.home / 'docs').glob('*.svg'): svg.unlink()
                out = self.run_command([sys.executable, 'docs/film.py'], PYTHONPATH=os.pathsep.join(filter(None, [self.env.get('PYTHONPATH'), str(self.skill / 'scripts')]))) if old_way else self.run_it('followshot.py', 'docs/film.py')
                self.assertEqual(out.returncode, 0, out.stdout)
                self.assertTrue(out.stdout.startswith(b'my hints my check my project\n'), out.stdout)
                self.assertIn(b'Suggested next step', out.stdout)
            said = self.run_it('check.py', 'docs/demo-light.svg', '--script', 'docs/film.py', '--quiet')
            self.assertNotIn(b'has changed since', said.stdout)
            if check.find_browser(): self.assertEqual(said.returncode, 0, said.stdout)

    def test_wrong_names_are_explained(self):
        out = self.run_it('followshot.py', 'docs/nothing.py')
        self.assertEqual((out.returncode, out.stdout.count(b'\n')), (2, 1))
        self.assertIn(b'There is no script', out.stdout)
        self.assertIn(b'Did you mean docs/film.py', self.run_it('followshot.py', 'docs/fim.py').stdout)
        self.assertEqual(self.run_it('followshot.py').returncode, 2)
        self.assertIn(b'There is no film', self.run_it('check.py', 'docs/*.svg').stdout)
        self.assertIn(b'Draw the film first', self.run_it('check.py', 'docs/film.py').stdout)
        self.assertIn(b'is a finished film', self.run_it('followshot.py', 'docs/demo-light.svg').stdout)

    def test_letters_arrive_whole(self):
        """Read as UTF-8, whatever the system writes, the way most agents do."""
        words = '\u7247\u5b50'
        (self.home / 'docs/zh.py').write_text(f"from followshot import Film\nf = Film('{words}', '\u4e00\u53e5\u8bdd', lang='zh')\nw = f.window(0, 0, 700, 380)\nf.page('\u4e00')\nf.click(w.button(9, 60, '\u597d'))\nf.wait(1.5)\nf.save('docs/zh')\n", encoding='utf-8')
        out = self.run_it('followshot.py', 'docs/zh.py')
        self.assertEqual(out.returncode, 0, out.stdout)
        said = self.run_it('check.py', 'docs/zh-light.svg', '--script', 'docs/zh.py', '--words').stdout.decode('utf-8')
        self.assertIn(f'alt="{words}: ', html.unescape(said))
        if self.speaks: self.assertTrue(said.isascii(), said)
        if self.speaks and check.find_browser():
            page = re.search(r'\(UTF-8\): (.*)', said)[1]
            self.assertIn('\u597d', Path(self.home, page).read_text(encoding='utf-8'))

    def test_the_command_works_under_a_name_that_is_not_ascii(self):
        """The skill in the home folder of somebody whose name the console cannot write."""
        home = self.home / '\u5f20\u4e09'
        shutil.copytree(self.skill, home / '.agents/skills/followshot')
        (home / 'app/docs').mkdir(parents=True)
        shutil.copy(SKILL / 'assets/example.py', home / 'app/docs/film.py')
        self.skill, self.home = home / '.agents/skills/followshot', home / 'app'
        command = self.run_it('followshot.py', 'docs/film.py').stdout.decode('utf-8').splitlines()[-1].strip()
        if self.speaks: self.assertIn('../.agents/skills/followshot/scripts/check.py', command)
        out = self.run_command(command, CHROME=sys.executable)
        self.assertEqual(out.returncode, 3, out.stdout)

    def test_a_browser_that_cannot_start_is_not_a_pass(self):
        self.run_it('followshot.py', 'docs/film.py')
        out = self.run_it('check.py', 'docs/demo-light.svg', CHROME=sys.executable).stdout.decode()
        self.assertTrue(out.startswith('NOT SEEN'), out)
        self.assertIn('sandbox', out)
        self.assertNotIn('open this picture', out)
        self.assertIn('Say that you have not seen the film yourself', out)
        self.assertEqual(self.run_it('check.py', 'docs/demo-light.svg', CHROME=sys.executable).returncode, 3)

    def wrong(self, old, new):
        """The example with one mistake in it: what followshot answers."""
        text = (self.home / 'docs/film.py').read_text(encoding='utf-8')
        self.assertIn(old, text)
        (self.home / 'docs/bad.py').write_text(text.replace(old, new, 1), encoding='utf-8')
        out = self.run_it('followshot.py', 'docs/bad.py')
        self.assertEqual(out.returncode, 1)
        return out.stdout.decode()

    def test_a_mistake_gets_one_sentence_and_the_right_name(self):
        for old, new, answer in (
                ('f.click(save', 'f.clik(save', 'Did you mean click?'),
                ('f.wait(', 'f.sleep(', 'Did you mean wait?'),
                ('f.click(save, see', 'save.click(see', 'belongs to the film'),
                ('see=(200', 'sea=(200', 'Did you mean see=?'),
                ('f.click(save,', 'f.click("File it",', 'is not something on the stage'),
                ('f.click(save,', 'f.click(sav,', 'Did you mean save?'),
                ("'sparkle', size", "'sparkel', size", 'Did you mean sparkle?'),
                ("show('rise')", "show('slidein')", 'Did you mean slide?'),
                ('import Film', 'import Flim', 'from followshot import Film'),
                ('f.type(field', 'f.type(win', 'f.type() needs a field')):
            said = self.wrong(old, new)
            self.assertIn(answer, said, new)
            self.assertRegex(said, r'^docs/bad\.py, line \d+: ', new)
            self.assertNotIn('Traceback', said, new)
            self.assertLessEqual(len(said.splitlines()), 7, new)
        self.assertIn('Python cannot read this line', self.wrong('f.wait(1.3)', 'f.wait(1.3'))

    def test_a_bug_in_the_engine_is_not_hidden(self):
        said = self.wrong('f.wait(1.3)', 'f.wait("a")')
        self.assertIn('Traceback', said)
        self.assertIn('TypeError', said)
        self.assertRegex(said, r'docs/bad\.py, line \d+: f\.wait\("a"\)')

    def test_a_film_that_is_older_than_its_script(self):
        self.run_it('followshot.py', 'docs/film.py')
        script = self.home / 'docs/film.py'
        script.write_text(script.read_text(encoding='utf-8').replace('Write. Click. Filed.', 'Write. Filed.'), encoding='utf-8')
        out = self.run_it('check.py', 'docs/demo-light.svg', '--script', 'docs/film.py', CHROME=sys.executable)
        self.assertEqual(out.returncode, 1)
        self.assertIn(b'has changed since this film was drawn', out.stdout)
        self.assertNotIn('Write. Filed.', (self.home / 'docs/demo-light.svg').read_text(encoding='utf-8'))  # checking writes nothing

    def test_the_answers_for_programs(self):
        drawn = json.loads(self.run_it('followshot.py', 'docs/film.py', '--json').stdout)
        self.assertEqual((drawn['status'], drawn['films'][0]['light']), ('drawn', 'docs/demo-light.svg'))
        seen = json.loads(self.run_it('check.py', 'docs/demo-light.svg', '--json', CHROME=sys.executable).stdout)
        self.assertEqual((seen['status'], len(seen['readme'])), ('NOT SEEN', 1))
        self.assertEqual(json.loads(self.run_it('followshot.py', '--project', '.', '--json').stdout)['status'], 'facts')

    @unittest.skipUnless(check.find_browser(), 'no browser')
    def test_the_printed_commands_work_as_they_are(self):
        said = self.run_it('followshot.py', 'docs/film.py').stdout.decode()
        out = self.run_command(said.splitlines()[-1].strip())
        self.assertEqual(out.returncode, 0, out.stdout)
        said = out.stdout.decode()
        self.assertLessEqual(len(said.splitlines()), 12)
        for part in ('the mouse clicks "File it"', '"eggs" is typed', 'srcset="docs/demo-dark.svg"', 'tell the user'): self.assertIn(part, said)


    @unittest.skipUnless(check.find_browser(), 'no browser')
    def test_the_answer_in_the_readme_is_a_real_one(self):
        script = self.home / 'docs/film.py'
        text = script.read_text(encoding='utf-8')
        for right, wrong in ((", 500 ml milk'", ", 500 ml milk, a pinch of salt and some more butter for the pan'"), ('hit.tag(394, 28,', 'hit.tag(70, 14,')):
            self.assertIn(right, text)
            text = text.replace(right, wrong)
        script.write_text(text, encoding='utf-8')
        self.run_it('followshot.py', 'docs/film.py')
        said = self.run_it('check.py', 'docs/demo-light.svg', '--script', 'docs/film.py').stdout.decode().strip()
        said = '\n'.join('  python3 .agents/' + line.split('.agents/')[1] if '.agents/' in line else line for line in said.splitlines())  # another machine calls Python by another name
        if os.environ.get('WRITE_README'):  # after a change to the output: WRITE_README=1 python3 -m unittest tests.test_followshot
            for name in ('README.md', 'README.zh-CN.md'):
                readme = (ROOT / name).read_text(encoding='utf-8')
                (ROOT / name).write_text(re.sub(r'```\n(SAMPLE|PROBLEM  .*?)\n```', lambda m: f'```\n{said}\n```', readme, flags=re.S), encoding='utf-8')
        for name in ('README.md', 'README.zh-CN.md'):
            sample = re.search(r'```\n(PROBLEM  .*?)\n```', (ROOT / name).read_text(encoding='utf-8'), re.S)[1]
            if sys.platform == 'darwin': self.assertEqual(sample, said)
            else: self.assertEqual(re.sub(r'\d+', '0', sample), re.sub(r'\d+', '0', said))  # other fonts, other widths


class WesternWindows(AnyAgent): speaks = dict(PYTHONIOENCODING='cp1252')
class ChineseWindows(AnyAgent): speaks = dict(PYTHONIOENCODING='gbk')


class Hints(unittest.TestCase):
    def test_commands_for_every_shell(self):
        self.assertEqual(hints.word('docs/film.py', False), 'docs/film.py')
        self.assertEqual(hints.word('my docs/it\'s.py', False), """'my docs/it'"'"'s.py'""")
        self.assertEqual(hints.word('C:/my docs/film.py', True), '"C:/my docs/film.py"')
        self.assertEqual(hints.word('C:\\docs\\film.py', True), 'C:\\docs\\film.py')

    def test_the_python_that_is_running(self):
        nothing, launcher = (lambda n: None), (lambda n: 'C:/Windows/py.exe' if n == 'py' else None)
        self.assertEqual(hints.python('C:/Program Files/Python/python.exe', True, nothing), '& "C:/Program Files/Python/python.exe"')
        self.assertEqual(hints.python('C:/Program Files/Python/python.exe', True, launcher), 'py -%d.%d' % sys.version_info[:2])
        self.assertEqual(hints.python('/opt/my python/python3', False, nothing), "'/opt/my python/python3'")
        self.assertEqual(hints.python(sys.executable, False, lambda n: sys.executable), 'python3')

    def test_what_the_scripts_say_themselves_is_ascii(self):
        for name in ('hints.py', 'project.py', 'check.py'): self.assertTrue((SKILL / 'scripts' / name).read_text(encoding='utf-8').isascii(), name)

    def test_words_from_a_project_are_a_quotation(self):
        self.assertEqual(hints.quote('one\n  "two"'), '"one \'two\'"')
        self.assertEqual(len(hints.quote('x' * 500)), 62)

    def test_only_what_the_action_changes_is_its_answer(self):
        f, win = small()
        b, far = win.button(300, 180, 'Go'), win.text(20, 340, 'always there')
        f.page('One.'); f.click(b); win.text(300, 280, 'It works').show(delay=.2); win.text(300, 320, '\u2713').show(delay=.2); f.wait(1)
        seen = {'always there': 40, 'It works': 20, '\u2713': 60}
        self.assertEqual(hints.answer(f, f.now - 1, f.now, seen), ('"It works" appears', 'It works'))
        self.assertEqual(hints.answer(f, f.now + 1, f.now + 2, seen), ('', None))

    def test_facts_and_where_they_stand(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertTrue(all(value is None for _, value, _ in project.facts(tmp)))
            Path(tmp, 'README.md').write_text('<h1 align="center">Pico</h1>\n\n![shot](docs/a.png)\n\n<p>A tiny timer for the <b>menu bar</b>.</p>\n\n## Install\n', encoding='utf-8')
            Path(tmp, 'README.zh-CN.md').write_text('# Pico\n\n\u83dc\u5355\u680f\u91cc\u7684\u5c0f\u8ba1\u65f6\u5668\n', encoding='utf-8')
            for folder in ('docs', 'node_modules'): Path(tmp, folder).mkdir()
            Path(tmp, 'docs/a.png').write_bytes(b'')
            Path(tmp, 'node_modules/x.css').write_text('--accent: #FF0000', encoding='utf-8')
            Path(tmp, 'a.css').write_text(':root{\n--grey: #888888;\n--accent: #E0703A}', encoding='utf-8')
            self.assertEqual(project.facts(tmp), [
                ('name', 'Pico', 'README.md:1'), ('in one line', 'A tiny timer for the menu bar.', 'README.md:5'),
                ('README', 'Latin letters', 'README.md'), ('README', 'Chinese characters', 'README.zh-CN.md'),
                ('screenshot?', 'docs/a.png', 'shown in the README'), ('colour', '#E0703A, called "--accent"', 'a.css:3')])

    def test_the_line_about_the_project_is_about_the_project(self):
        with tempfile.TemporaryDirectory() as tmp:
            line = lambda: dict((what, value) for what, value, _ in project.facts(tmp))['in one line']
            Path(tmp, 'pyproject.toml').write_text('name = "pico-scripts"\ndescription = "Draws charts from the numbers of pico"\n', encoding='utf-8')
            self.assertEqual(line(), 'Draws charts from the numbers of pico')
            Path(tmp, 'README.md').write_text('# Pico\n\nA tiny timer for the menu bar.\n', encoding='utf-8')
            self.assertEqual(line(), 'A tiny timer for the menu bar.')
            Path(tmp, 'package.json').write_text('{"name": "@some/pico", "description": "Tiny menu bar timer"}', encoding='utf-8')
            self.assertEqual(line(), 'Tiny menu bar timer')


class Skill(unittest.TestCase):
    def test_the_skill_follows_the_rules(self):
        text = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        head = text.split('---')[1]
        self.assertEqual(re.search(r'^name: (.*)$', head, re.M)[1], SKILL.name)
        self.assertLess(len(re.search(r'^description: (.*)$', head, re.M)[1]), 1024)
        for path in re.findall(r'SKILL/([\w./]+\.\w+)', text): self.assertTrue((SKILL / path).exists(), path)
        self.assertEqual(re.search(r'version: "(.*)"', head)[1], followshot.__version__)

    def test_the_skill_fits_every_agent(self):
        text = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        for name in ('Claude', 'Codex', 'Cursor', 'Gemini', 'PYTHONPATH', 'export '): self.assertNotIn(name, text)
        for line in re.findall(r'```bash\n(.*?)```', text, re.S): self.assertRegex(line, r'^python3 "SKILL/scripts/\w+\.py" [\w./ -]+\n$')  # the same in PowerShell and cmd

    def test_the_plugin_files(self):
        plugin, market = (json.loads((ROOT / '.claude-plugin' / n).read_text()) for n in ('plugin.json', 'marketplace.json'))
        self.assertEqual(plugin['name'], market['plugins'][0]['name'])
        self.assertEqual(plugin['version'], followshot.__version__)

    def test_the_sizes_in_the_readme_are_real(self):
        sizes = [round(p.stat().st_size / 1024) for p in (ROOT / 'docs').rglob('*.svg')]
        self.assertIn(f'{min(sizes)} to {max(sizes)} KB', (ROOT / 'README.md').read_text(encoding='utf-8'))
        self.assertIn(f'{min(sizes)}\uff5e{max(sizes)} KB', (ROOT / 'README.zh-CN.md').read_text(encoding='utf-8'))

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

    def test_a_computer_that_wants_less_motion(self):
        f, win = small()
        b = win.button(300, 180, 'Go'); f.page('One.'); f.click(b); win.card(420, 60, 90, 60).show('slide').text(10, 30, 'much too long for this card'); f.wait(1.5)
        found, run = lambda: self.look(f)[1].split('Suggested')[0], subprocess.run
        usual = found()
        self.assertIn('page 1, ', usual)
        with mock.patch.object(check.subprocess, 'run', lambda cmd, **how: run([cmd[0], '--force-prefers-reduced-motion', *cmd[1:]], **how)): self.assertEqual(found(), usual)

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

    def test_words_for_readers_who_cannot_see(self):
        f, win = small()
        win.text(300, 200, 'left', 20); win.text(400, 200, 'right', 20); win.text(100, 200, 'buried', 20); win.card(60, 150, 200, 90)
        f.page('One.'); f.wait(2)
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, 'a.svg').write_text(f.svg(), encoding='utf-8')
            said = io.StringIO()
            with redirect_stdout(said): check.main([str(Path(tmp, 'a.svg')), '--no-sheet', '--words', '--at', '0'])
        self.assertRegex(said.getvalue(), 'the opening, 0 s, "Test A film for the tests.": "Window / left right"; new: "Window", "left", "right"; largest: "left", \\d+ px on a phone; no mouse')  # each system has its own letters
        self.assertNotIn('buried', said.getvalue())
        self.assertIn('Say that you have not seen the film yourself', said.getvalue())

    def test_the_advice_to_go_closer_helps(self):
        for layout, spot in (('top', (640, 330)), ('side', (30, 520))):
            def film(box=None):
                f = Film('Test', 'A film for the tests.', layout=layout)
                (f.window(0, 0, 780, 400) if layout == 'top' else f.phone(0, 0)).text(*spot, 'small words', 12)
                f.page('One.')
                if box: f.look(box)
                f.wait(3)
                return f
            said = self.look(film())[1]
            box = re.search(r'go closer: f\.look\(\(([-\d, ]+)\)\)', said)
            self.assertTrue(box, said)
            said = self.look(film(tuple(map(int, box[1].split(',')))))[1]
            self.assertNotIn('go closer', said, layout)

    def test_a_loop_that_jumps(self):
        waves = '<svg width="90" height="90"><style>.wave{animation:wave 1.7s linear infinite}@keyframes wave{to{transform:translate(40px,9px)}}</style><g class="wave"><circle cx="20" cy="40" r="9" fill="#E5484D"/></g></svg>'
        for picture in ('', waves):  # a picture that moves by itself has no seam, and hides none
            f, win = small()
            win.add(500, 200, 90, 90, picture)
            box = win.card(40, 80, 90, 60)
            f.page('One.'); box.to(dx=60, dy=30); f.wait(2)
            good = f.svg()
            moves = re.search(rf'animation:(k\d+) {num(f.done)}s[^}}]*}}@keyframes \1{{0%[^}}]*translate', good)
            self.assertTrue(moves, 'the card has a movement of its own')
            for svg, jumps in ((good, False),
                               (re.sub(r'(data-seconds=")[\d.]+', r'\g<1>3', good), True),  # it ends in the middle
                               (good.replace(f'animation:{moves[1]} {num(f.done)}s', f'animation:{moves[1]} {num(f.done * 1.4)}s'), True)):  # one thing comes back too late
                with tempfile.TemporaryDirectory() as tmp:
                    Path(tmp, 'a.svg').write_text(svg, encoding='utf-8')
                    said = io.StringIO()
                    with redirect_stdout(said): check.main([str(Path(tmp, 'a.svg')), '--no-sheet'])
                (self.assertIn if jumps else self.assertNotIn)('the loop jumps', said.getvalue(), bool(picture))


if __name__ == '__main__': unittest.main()
