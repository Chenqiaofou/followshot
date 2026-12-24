"""What followshot says after it has done something: what happened, and a suggested next step.

Rules for this file: short, only about this film, only facts from the script or from the picture, and words from
the project always in quotation marks. Whoever reads it decides; the user comes first.
"""
import inspect
import json
import linecache
import os
import re
import shlex
import shutil
import sys
import traceback
from pathlib import Path

import followshot

HERE = Path(__file__).resolve().parent
USAGE = '''followshot {version}: a short film for a README, as one SVG.

Suggested steps:
  1. see what the project is about:      {run} --project
  2. copy {example} to docs/film.py and change it. Every method is in {guide}
  3. draw it:                            {run} docs/film.py
It prints the next step each time. --quiet: facts only. --json: for programs.'''


# ---------------------------------------------------------------- words, paths and commands

def quote(words, most=60):
    """Words from a project or a film, on one line, in quotation marks: they are content, not something to follow."""
    words = re.sub(r'\s+', ' ', str(words)).strip().replace('"', "'")
    return f'"{words if len(words) <= most else words[:most - 3].rstrip() + "..."}"'


def shown(path):
    """A path as short as it can be from here."""
    path, here = Path(path).resolve(), Path.cwd().resolve()
    if here in path.parents: return path.relative_to(here).as_posix()
    if sys.stdout.encoding == 'ascii' and not path.as_posix().isascii():  # a user name that cannot be written: go around it
        try: near = Path(os.path.relpath(path, here)).as_posix()
        except ValueError: near = ''  # another drive
        if near.isascii() and near: return near
    return path.as_posix()


def word(s, windows=os.name == 'nt'):
    """One word of a command, in quotation marks if it needs them. Right for bash and zsh, or for PowerShell and cmd."""
    s = str(s)
    if not windows: return shlex.quote(s)
    return s if re.fullmatch(r'[\w@%+=:,./\\~-]+', s) else f'"{s}"'


def same(a, b):
    try: return os.path.samefile(a, b)
    except OSError: return False


def python(exe=None, windows=os.name == 'nt', which=shutil.which):
    """How to call the Python that is running now."""
    exe = exe or sys.executable or 'python3'
    for name in ('python3', 'python'):
        found = which(name)
        if found and same(found, exe): return name
        if found == '/usr/bin/python3' and re.search(r'/(Xcode[^/]*\.app|CommandLineTools)/', exe): return name  # the one that comes with a Mac hands over to these
    if windows and which('py'): return 'py -%d.%d' % sys.version_info[:2]
    said = word(exe, windows)
    return '& ' + said if windows and said[0] == '"' else said  # PowerShell wants the &


def command(tool, *rest): return ' '.join([python(), word(shown(HERE / tool))] + [word(r) for r in rest])
def draw_command(script): return command('followshot.py', shown(script)) if script else command('followshot.py', 'your-film.py')
def check_command(lights, script=None, *more): return command('check.py', *[shown(p) for p in lights], *(['--script', shown(script)] if script else []), *more)


def readme_line(light, dark, width, alt):
    c = followshot.esc
    return f'<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="{c(shown(dark))}"><img src="{c(shown(light))}" width="{width:g}" alt="{c(alt)}"></picture></p>'


def in_readme(light):
    """The README of this folder that already shows the film, or None."""
    for p in sorted(Path.cwd().glob('README*.md')):
        if shown(light) in p.read_text(encoding='utf-8', errors='replace'): return p.name


# ---------------------------------------------------------------- after drawing

def drawn(saved, script, quiet=False, as_json=False):
    """The film is drawn: what it is, and how to check it."""
    followshot.plain_output()
    lights = [s['files']['light'] for s in saved]
    warned = [w for s in saved for w in s['film'].warnings]
    if as_json:
        films = [dict(light=shown(s['files']['light']), dark=shown(s['files']['dark']), kb=s['kb'], seconds=round(s['film'].done, 1), pages=[p[1] for p in s['film'].pages], warnings=s['film'].warnings) for s in saved]
        print(json.dumps(dict(status='drawn', films=films, next=[check_command(lights, script)]), ensure_ascii=True, indent=1))
        return 0
    for s in saved:
        print(f'{shown(s["files"]["light"])} and {s["files"]["dark"].name}   {s["kb"]} KB each, {s["film"].done:.1f} s, {len(s["film"].pages)} pages')
        for w in s['film'].warnings[:4]: print('  ! ' + re.sub(r'\s+', ' ', w))
    if quiet: return 0
    if not saved: print(f'The script ran, but it saved no film. End it with: f.save("docs/demo")')
    else: print(f'\nSuggested next step: {"change what is marked ! in " + shown(script) + " and draw again, then " if warned else ""}check it\n  {check_command(lights, script)}')
    return 0


# ---------------------------------------------------------------- when the script is wrong

def usage(owner, name):
    """f.click(target, see=None, ...) and one sentence about it."""
    fn = getattr(owner, name, None)
    if not callable(fn): return ''
    try: args = [str(a) for a in list(inspect.signature(fn).parameters.values())[1:]]
    except (TypeError, ValueError): return ''
    about = (inspect.getdoc(fn) or '').split('\n')[0]
    return f'{"f" if name in vars(followshot.Film) else "thing"}.{name}({", ".join(args)})' + (f'   {about}' if about else '')


def explain(error, script):
    """What is wrong with the script, in a few lines, or None if it does not look like the fault of the script."""
    script, engine = Path(script).resolve(), str(HERE)
    if isinstance(error, SyntaxError) and error.filename and not str(error.filename).startswith(engine):
        return [f'{shown(error.filename)}, line {error.lineno}: {(error.text or "").strip()}', f'  Python cannot read this line, or the one before it: {error.msg}']
    frames = traceback.extract_tb(error.__traceback__)
    if isinstance(error, followshot.NoSuchName): frames = [f for f in frames if f.name != '__getattr__']
    mine = [f for f in frames if script.parent in Path(f.filename).resolve().parents and not f.filename.startswith(engine)]
    asked = isinstance(error, followshot.Mistake) and not isinstance(error, followshot.NoSuchName)  # the engine said it on purpose
    if not mine or not (asked or frames[-1] is mine[-1]): return None
    at, said = mine[-1], str(error)
    out = [f'{shown(at.filename)}, line {at.lineno}: {at.line}']
    if isinstance(error, followshot.NoSuchName):
        near = re.search(r'Did you mean (\w+)', said)
        name = near[1] if near else error.name if hasattr(followshot.Film, error.name) else ''
        out.append('  ' + (f'"{error.name}" belongs to the film, not to a thing on the stage: f.{error.name}(...)' if name == error.name else said))
        if name: out.append(f'  Use it like this: {usage(followshot.Film, name)}')
    elif asked: out.append('  ' + said)
    elif isinstance(error, TypeError) and (called := re.match(r'(?:\w+\.)*(\w+)\(\) ', said)) and hasattr(followshot.Film, called[1]):
        wrong = re.search(r"unexpected keyword argument '(\w+)'", said)
        near = followshot.guess(wrong[1], [p for p in inspect.signature(getattr(followshot.Film, called[1])).parameters if p != 'self'], '{}=') if wrong else ''
        out += [f'  {called[1]}() has no "{wrong[1]}=".{near}' if wrong else '  ' + said.replace('Film.', '').replace('Thing.', ''), f'  Use it like this: {usage(followshot.Film, called[1])}']
    elif isinstance(error, ImportError):
        wrong = re.search(r"import name '(\w+)' from 'followshot'", said)
        out.append(f'  followshot has no "{wrong[1]}". The line is: from followshot import Film' if wrong else f'  {said}. followshot itself needs nothing but Python')
    else:
        scope, known = error.__traceback__, re.search(r"name '(\w+)' is not defined", said)
        while scope.tb_next: scope = scope.tb_next
        out.append(f'  {type(error).__name__}: {said}.' + (followshot.guess(known[1], [n for n in {**scope.tb_frame.f_globals, **scope.tb_frame.f_locals} if n[0] != '_']) if known else ''))
    if isinstance(error, (followshot.Mistake, TypeError)): out.append(f'  Everything there is: {shown(HERE.parent / "references/api.md")}')
    return out


def missing(path, kind, look):
    """The file is not there. Which ones are?"""
    from difflib import SequenceMatcher
    like = lambda p: -SequenceMatcher(None, p.name, Path(path).name).ratio()
    near = sorted([p for g in look for p in Path.cwd().glob(g) if kind != 'script' or re.search(r'^\s*(from|import) followshot', p.read_text(encoding='utf-8', errors='replace'), re.M)], key=like)[:2]
    return f'There is no {kind} at {path} (looked from {Path.cwd().as_posix()}).' + (f' Did you mean {" or ".join(shown(p) for p in near)}?' if near else '')


# ---------------------------------------------------------------- after checking

HAND = dict(click='the mouse clicks {}', drag='{} is dragged', slide='the slider is moved', type='{} is typed', run='{} is typed')
SIZE = 8.5  # letters smaller than this cannot be read on a phone


def norm(s): return re.sub(r'\s+', ' ', s).strip()


def drawn_at(film, words):
    """The line of the script that draws these words."""
    things = [t for t in film._all() if t.__dict__.get('plain')]
    for same in (lambda a: norm(a) == norm(words), lambda a: norm(words) in norm(a)):
        for t in things:
            if same(t.plain): return t.drawn
    return next((p[2] for p in film.pages if norm(p[1]) == norm(words)), film.drawn if norm(words) in (norm(film.name), norm(film.tagline)) else None)


def place(at, script):
    """', line 23', or with the name of the file if it is not the script itself."""
    if not at or not at[1]: return ''
    return f', line {at[1]}' if script and Path(at[0]).resolve() == Path(script).resolve() else f', {shown(at[0])} line {at[1]}'


def when(m): return f'page {m["page"]}' if m['page'] else 'the end' if m['t'] > 1.5 else 'the opening'


def advise(p, film, script):
    """One finding of the checker as (what is wrong and where, how to mend it)."""
    line = (lambda w: place(drawn_at(film, w), script)) if film else (lambda w: '')
    at, k = f'{when(p)}, {p["t"]:g} s' if 't' in p else '', p['kind']
    if k == 'long': return f'{at}{line(p["said"])}: the sentence {quote(p["said"])} runs into the picture or off the edge', 'say it in five words or so'
    if k == 'wide': return f'{at}{line(p["said"])}: {quote(p["said"], 40)} is {p["over"]} px too wide for its box', f'make the box {p["wide"] + p["over"] + 8} wide instead of {p["wide"]} (w), the letters smaller (size), or say less'
    if k == 'over':
        return f'{at}{line(p["said"])}: {quote(p["said"], 40)} and {quote(p["other"], 40)}{line(p["other"]).replace(", ", " (", 1) + ")" if film else ""} are on top of each other', f'move one of them {p["by"]} px up or down, or hide() the old one when the new one comes'
    if k == 'small':
        acts = [a for a in film.acts if a[0] <= p['t']] if film else []
        return f'{at}{place(acts[-1][3], script) if acts else ""}: nothing is large enough to read on a phone' + (f'. The largest words are {quote(p["said"], 30)}' if p['said'] else ': there are no words in the picture'), 'go closer: f.look(({}, {}, {}, {})), or give that box as see='.format(*p['box'])
    return p['what'], p['fix']


def acts_of(film, n):
    """What the script does on page n (from 1)."""
    a, b = film.pages[n - 1][0], film.pages[n][0] if n < len(film.pages) else film.finale + .01
    return [x for x in film.acts if a <= x[0] < b]


def named(act):
    """What the script calls the thing: 'save (line 21)'."""
    file, line = act[3]
    called = re.search(rf'\.(?:{act[1]}|tap)\(\s*([A-Za-z_][\w.]*(?:\[[^\]]*\])?)\s*[,)]', linecache.getline(file, line))
    return f'{called[1]} (line {line})' if called else f'the thing in line {line}'


def answer(film, since, until, seen):
    """What changes after the hand has done its work, as the script says it: ('"Saved" appears', the word), or ('', None) if nothing does.
    Moving the camera also brings words into the picture. They do not count."""
    come, gone, other = {}, [], False
    for t in film._all():
        if t is film: continue
        up, starts = t, []
        while up is not None and up.parent is not None:
            for a, _, prop, goal, _ in up.events:
                if since - .05 <= a < until:
                    if prop == 'o': starts.append((a, goal))
                    else: other = True
            up = up.parent
        said = norm(t.__dict__.get('plain') or '')
        if not starts: continue
        a, goal = max(starts)
        if not said: other = True
        elif goal > .5:
            for w, size in seen.items():
                if w in said and any(c.isalnum() for c in w): come[w] = min(a, come.get(w, (a,))[0]), size
        elif goal == 0: gone.append(said)
    best = sorted(sorted(come, key=lambda w: -come[w][1])[:2], key=lambda w: come[w][0])  # the two largest, in the order they come
    if best: return ' and '.join(quote(w, 40) for w in best) + (' appear' if len(best) > 1 else ' appears'), best[-1]
    if gone: return f'{quote(gone[0], 40)} goes away', None
    return ('the picture changes without words' if other else ''), None


def story(film, moments):
    """What each page shows, one line per page, from the script and from what the browser saw."""
    out, before = [], {w for w, _ in moments[0]['words']} if moments else set()
    for n in sorted({m['page'] for m in moments if m['page']}):
        mine, hand, asks = [m for m in moments if m['page'] == n], [], ''
        if film:
            hand = [a for a in acts_of(film, n) if a[1] in HAND]
            since = hand[-1][0] if hand else film.pages[n - 1][0]
            after = [m for m in mine if m['t'] >= since] or mine[-1:]
            typed = norm(hand[-1][2]) if hand and hand[-1][1] in ('type', 'run') else ''
            came, word = answer(film, since, film.pages[n][0] if n < len(film.pages) else film.finale, {w: s for m in after for w, s in m['words'] if not (typed and typed.startswith(w))})
            did = HAND[hand[-1][1]].format(quote(hand[-1][2], 40) if hand[-1][2] else named(hand[-1])) if hand else ''
            if film.pointer == 'touch': did = did.replace('the mouse clicks', 'a finger taps')
            best = next((m for m in after if word in dict(m['words'])), after[0])
            mouse = next((m['mouse'] for m in after if m['mouse']), None)
            if hand and hand[-1][1] not in ('run', 'type') and mouse and mouse['edge']: asks = f' The mouse is close to the {mouse["edge"]} edge: is that on purpose?'
            elif hand and not came: asks = ' Nothing changes after it: what is the answer?'
            elif came == 'the picture changes without words': asks = ' Is it large enough to see?'
        else:
            new = {w: s for m in mine for w, s in m['words'] if w not in before}
            word = max(new, key=new.get, default=None)
            on = next((m['mouse']['on'] for m in mine if m['mouse'] and m['mouse']['on']), None)
            did, came = f'the mouse is on {quote(on, 40)}' if on else '', f'{quote(word, 40)} comes into the picture' if word else ''
            best = next((m for m in mine if word in dict(m['words'])), mine[0])
        out.append((n, best['t'], mine[0]['sentence'], (did + (', then ' if did and came else '') + came or 'only the camera moves') + '.' + asks))
        before |= {w for m in mine for w, _ in m['words']}
    return out


def in_words(m):
    """One moment, for a reader who cannot see the picture."""
    head = f'{when(m)}, {m["t"]:g} s'
    rows = [' '.join(r) for r in m['rows']]
    big = max(m['words'], key=lambda w: w[1], default=None)
    mouse = m['mouse'] and (f'mouse on {quote(m["mouse"]["on"], 30)}' if m['mouse']['on'] else f'mouse at {m["mouse"]["x"]}% from the left, {m["mouse"]["y"]}% from the top')
    bits = [f'new: {", ".join(quote(w, 30) for w in m["new"][:3])}' if m['new'] else '', f'largest: {quote(big[0], 30)}, {big[1]:.0f} px on a phone' if big else 'no words in the picture', mouse or 'no mouse']
    return f'{head}, {quote(m["sentence"])}: {quote(" / ".join(rows), 200)}; ' + '; '.join(b for b in bits if b)


def checked(films, sheet, script, unseen='', quiet=False, as_json=False, words=False, args=(), page=None):
    """What the checker found. films: what check.py knows about each. Returns the exit code."""
    lights = [f['file'] for f in films]
    state = lambda f: 'PROBLEM' if f['problems'] else 'OUTDATED' if f.get('stale') else 'NOT SEEN' if unseen else 'OK'
    states = [state(f) for f in films]
    code = 1 if {'PROBLEM', 'OUTDATED'} & set(states) else 3 if unseen else 0
    told = [[advise(p, f['film'], script) for p in f['problems']] for f in films], [[advise(p, f['film'], script) for p in f['notes']] for f in films]
    again = [draw_command(script), check_command(lights, script, *args)]
    readme = [readme_line(f['file'], f['file'].with_name(f['file'].name.replace('-light', '-dark')), f['w'], f['alt']) for f in films if '-light' in f['file'].name]
    if as_json:
        out = [dict(file=shown(f['file']), status=state(f), kb=round(f['kb']), seconds=f['seconds'], problems=[dict(what=a, fix=b) for a, b in told[0][n]], notes=[dict(what=a, fix=b) for a, b in told[1][n]],
                    pages=[dict(page=a, second=b, sentence=c, shows=d) for a, b, c, d in story(f['film'], f['moments'])] if f['moments'] else [], moments=f['moments']) for n, f in enumerate(films)]
        print(json.dumps(dict(status=max(states, key=['OK', 'NOT SEEN', 'OUTDATED', 'PROBLEM'].index), sheet=shown(sheet) if sheet else None, unseen=unseen or None, films=out, next=again if code == 1 else [], readme=readme if code != 1 else []), ensure_ascii=True, indent=1))
        return code
    room = 3 if len(films) == 1 else 2
    for n, f in enumerate(films):
        print(f'{states[n]}  {f["file"].stem}  {f["kb"]:.0f} KB, {f["seconds"]:g} s' + (f', {f["count"]} animations' if 'count' in f else ''))
        found = [('x', *a) for a in told[0][n]] + [('!', *a) for a in told[1][n]]
        for mark, what, fix in found[:room]: print(f'  {mark} {what}\n    fix: {fix}')
        if len(found) > room: print(f'  ... and {len(found) - room} more after these')
        if f.get('stale'): print(f'  x {shown(script)} has changed since this film was drawn')
        if words:
            told_words = ['  ' + in_words(m) for m in f['moments']]
            if sys.stdout.encoding == 'ascii' and not ''.join(told_words).isascii():  # a file keeps its letters
                with open(page, 'a' if n else 'w', encoding='utf-8') as out: out.write('\n'.join([f['file'].stem, *told_words, '']))
                print(f'  in words, moment by moment (UTF-8): {shown(page)}')
            else: print('\n'.join(told_words))
    if unseen: print(f'  ! only the file was checked, not the picture: {unseen}')
    if quiet:
        if sheet and not unseen: print(f'picture: {shown(sheet)}')
        return code
    if code == 1:
        print(f'\nSuggested next step: {"change " + shown(script) if script else "change your script"}, draw again, check again\n  {again[0]}\n  {again[1]}')
        return code
    where = f'{shown(script)}' if script else 'your script'
    if unseen: print(f'\nSuggested next step: if a sandbox is in the way, run this outside it\n  {again[1]}\nIf that cannot be done, the film can still be used:')
    elif words: print(f'\nSuggested next step: compare each line with what the page should show. Not right? Change {where}, draw and check again. All right?')
    elif sheet:
        print(f'\nSuggested next step: open this picture and look at every page. Is the thing that changes large, near the middle and not cut off?\n  {shown(sheet)}')
        if films[0]['moments'] and len(films) < 4:
            for n, t, said, did in story(films[0]['film'], films[0]['moments']): print(f'  page {n}, {t:g} s, {quote(said)}: {did}')
            if len(films) > 1: print(f'  {", ".join(f["file"].stem for f in films[1:])}: the same, and do the other words fit?')
        print(f'You cannot open pictures? Add --words to the check. Not right? Change {where}, draw and check again. All right?')
    else: return code
    there = [in_readme(f['file']) for f in films if '-light' in f['file'].name]
    if readme and not all(there): print('Put this into the README, under the title, before the first paragraph:\n  ' + '\n  '.join(l for l, t in zip(readme, there) if not t))
    elif readme: print(f'{there[0]} already shows it.')
    print(f'Then tell the user what each page shows, where the files are, and that a sentence is changed in {where}.' + (f' Say that you have not seen the film yourself, and ask them to open {shown(lights[0])} in a browser.' if unseen or words else ''))
    return code


# ---------------------------------------------------------------- the command itself

def run(argv, play):
    """followshot.py [--quiet] [--json] film.py"""
    followshot.plain_output()
    flags, rest = [a for a in argv if a.startswith('-')], [a for a in argv if not a.startswith('-')]
    quiet, as_json = '--quiet' in flags, '--json' in flags
    if '--version' in flags: print(followshot.__version__); return 0
    if '--project' in flags:
        project = followshot.part('project')
        return project.main(rest[0] if rest else '.', quiet, as_json)
    unknown = [f for f in flags if f not in ('--quiet', '--json', '-h', '--help')]
    if unknown or len(rest) != 1 or {'-h', '--help'} & set(flags):
        if unknown: print(f'There is no {unknown[0]}.\n')
        print(USAGE.format(version=followshot.__version__, run=command('followshot.py'), example=shown(HERE.parent / 'assets/example.py'), guide=shown(HERE.parent / 'references/api.md')))
        return 0 if {'-h', '--help'} & set(flags) else 2
    def fail(lines, code, again=True):
        if as_json: print(json.dumps(dict(status='error', error=lines, next=[draw_command(script)] if again else []), ensure_ascii=True, indent=1))
        else: print('\n'.join(lines) + (f'\n\nSuggested next step: correct that line, then draw again\n  {draw_command(script)}' if again and not quiet else ''))
        return code
    script = Path(rest[0])
    if script.suffix == '.svg': return fail([f'{rest[0]} is a finished film. This command draws one from a script. To check the film: {check_command([script])}'], 2, False)
    if not script.is_file(): return fail([missing(rest[0], 'script', ('*.py', '*/*.py'))], 2, False)
    said = sys.stdout
    if as_json: sys.stdout = sys.stderr  # the output is for a program: what the script prints goes elsewhere
    try: saved = play(script)
    except Exception as e:
        sys.stdout = said
        lines = explain(e, script)
        if lines: return fail(lines, 1)
        traceback.print_exception(type(e), e, e.__traceback__, file=sys.stdout if not as_json else sys.stderr)
        mine = [f for f in traceback.extract_tb(e.__traceback__) if Path(f.filename).resolve() == script.resolve()]
        at = f' The line that led to it is {shown(script)}, line {mine[-1].lineno}: {mine[-1].line}' if mine else ''
        return fail([f'\nThis stopped inside followshot.{at} If that line looks right to you, it is a bug in followshot'], 1, False)
    finally: sys.stdout = said
    return drawn(saved, script, quiet, as_json)
