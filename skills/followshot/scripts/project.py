"""What a project is about, as far as its files say: facts and where they stand, no guesses.

    python3 followshot.py --project [folder]
"""
import colorsys
import json
import os
import re
import unicodedata
from collections import Counter
from pathlib import Path

import followshot

hints = followshot.part('hints')

SKIP = {'node_modules', 'dist', 'build', 'out', 'target', 'vendor', 'venv', 'env', '__pycache__', 'coverage', 'Pods', 'DerivedData', 'site-packages', 'followshot'}
CODE = {'.css', '.scss', '.sass', '.less', '.html', '.vue', '.svelte', '.jsx', '.tsx', '.js', '.ts', '.swift', '.kt', '.dart', '.py', '.rb', '.go', '.rs', '.xml', '.toml', '.json', '.qml', '.xaml'}
SHOTS = {'.png', '.jpg', '.jpeg', '.webp', '.gif'}
NAMED = re.compile(r'([\w-]*(?:accent|primary|brand|tint|theme)[\w-]*)["\']?\s*[:=]\s*["\']?\s*(#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3})\b(?![\w-])', re.I)
HEX = re.compile(r'(?<![\w&])#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b(?![\w-])')


def files(root, most=4000):
    """Every file worth a look, the nearest ones first."""
    found = []
    for here, folders, names in os.walk(root):
        folders[:] = sorted(d for d in folders if d not in SKIP and d[0] != '.')
        found += [Path(here, n) for n in sorted(names) if n[0] != '.']
        if len(found) >= most: break
    return sorted(found[:most], key=lambda p: (len(p.parts), str(p)))


def read(p): return p.read_text(encoding='utf-8', errors='replace') if p.stat().st_size < 400_000 else ''


def letters(text):
    """Which letters it is written in. That is a fact; which language it is, the reader sees."""
    n = Counter(unicodedata.name(c, '?').split()[0] for c in text if c.isalpha())
    if not n: return 'no words'
    if n['HIRAGANA'] + n['KATAKANA'] > 20: return 'Japanese'
    return {'CJK': 'Chinese characters', 'LATIN': 'Latin letters', 'HANGUL': 'Korean', 'CYRILLIC': 'Cyrillic letters', 'ARABIC': 'Arabic letters'}.get(max(n, key=lambda k: n[k] * (3 if k == 'CJK' else 1)), 'other letters')


def vivid(code):
    """Not grey, not almost black or white."""
    h = code.lstrip('#')
    r, g, b = (int((h[n] * 2 if len(h) == 3 else h[2 * n:2 * n + 2]), 16) / 255 for n in range(3))
    _, light, colour = colorsys.rgb_to_hls(r, g, b)
    return .15 < light < .85 and colour > .25


def facts(root):
    """[(what, value, where)]; value None: not found."""
    root, out = Path(root).resolve(), []
    at = lambda p, line=0: p.relative_to(root).as_posix() + (f':{line}' if line else '')
    all_files = files(root)
    readmes = [p for p in all_files if p.parent == root and re.match(r'readme([._-][\w-]+)?\.(md|markdown|rst|txt)$', p.name, re.I)]
    main = min(readmes, key=lambda p: len(p.name), default=None)
    names, said = [], []
    for f in ('package.json', 'pyproject.toml', 'Cargo.toml', 'pubspec.yaml', 'composer.json'):
        p = root / f
        if not p.is_file(): continue
        text = read(p)
        if f.endswith('.json'):
            try: data = json.loads(text)
            except ValueError: continue
            got = {k: data.get(k) for k in ('name', 'description')} if isinstance(data, dict) else {}
        else: got = {k: (m[1].strip().strip('"\'') if (m := re.search(rf'^{k}\s*[:=]\s*(.+)$', text, re.M)) else None) for k in ('name', 'description')}
        if isinstance(got.get('name'), str) and got['name']: names.append((got['name'], at(p)))
        if isinstance(got.get('description'), str) and got['description']: said.append((got['description'], at(p), str(got.get('name')).split('/')[-1].lower()))
    if main:
        lines = re.sub(r'```.*?```|<!--.*?-->', lambda m: '\n' * m[0].count('\n'), read(main), flags=re.S).splitlines()
        plain = [re.sub(r'\s+', ' ', re.sub(r'<h1[^>]*>', '# ', re.sub(r'<(?!h1)[^>]+>|!\[[^\]]*\]\([^)]*\)|\[!\[.*?\]\(.*?\)|[*_`]', '', re.sub(r'\[([^\]!]*)\]\([^)]*\)', r'\1', l)))).strip() for l in lines]
        head = next(((n, l.lstrip('# ')) for n, l in enumerate(plain) if re.match(r'#\s+\S', l)), None)
        if head: names.insert(0, (head[1], at(main, head[0] + 1)))
        first = next(((n, l) for n, l in enumerate(plain) if n > (head[0] if head else -1) and len(l) > (8 if letters(l) != 'Latin letters' else 20) and l[0] not in '#|-+>=' and not re.match(r'(npx|npm|pip|git|brew|curl) ', l)), None)
        title = head[1].lower() if head else ''
        said.sort(key=lambda s: s[2] != title)  # a second tool in the same folder may describe only itself
        if first: said.insert(sum(s[2] == title for s in said), (first[1], at(main, first[0] + 1)))
    out.append(('name', *(names[0] if names else (None, ''))))
    out.append(('in one line', *(said[0][:2] if said else (None, ''))))
    for p in readmes[:4]: out.append(('README', letters(read(p)), at(p)))
    if not readmes: out.append(('README', None, ''))
    linked = read(main) if main else ''
    shots = [p for p in all_files if p.suffix.lower() in SHOTS and (p.name in linked or re.search(r'screen|shot|demo|preview|capture', at(p), re.I))]
    for p in shots[:4]: out.append(('screenshot?', at(p), 'shown in the README' if p.name in linked else 'by its name'))
    if not shots: out.append(('screenshot', None, ''))
    named, used, seen_in = [], Counter(), {}
    for p in all_files:
        if p.suffix.lower() not in CODE or p.name in ('package-lock.json', 'composer.lock'): continue
        for n, line in enumerate(read(p).splitlines(), 1):
            if len(line) > 2000: continue
            named += [(m[2].upper(), m[1], at(p, n)) for m in NAMED.finditer(line) if vivid(m[2])]
            for c in HEX.findall(line):
                if vivid(c): used[c.upper()] += 1; seen_in.setdefault(c.upper(), at(p, n))
    for c, name, where in list({n[0]: n for n in reversed(named)}.values())[::-1][:2]: out.append(('colour', f'{c}, called {hints.quote(name, 30)}', where))
    if not named: out += [('colour', f'{c}, used {n} times', f'first in {seen_in[c]}') for c, n in used.most_common(2)]
    if not named and not used: out.append(('colour', None, ''))
    return out


def main(folder, quiet=False, as_json=False):
    root = Path(folder)
    if not root.is_dir(): print(f'There is no folder at {folder} (looked from {Path.cwd().as_posix()}).'); return 2
    found = facts(root)
    script = hints.HERE.parent / 'assets/example.py'
    if as_json: print(json.dumps(dict(status='facts', facts=[dict(what=a, value=b, where=c or None) for a, b, c in found], next=[hints.draw_command('docs/film.py')]), ensure_ascii=True, indent=1)); return 0
    for what, value, where in found:
        free = what in ('name', 'in one line')  # words from the project: a quotation
        print(f'{what}: ' + ('not found' if value is None else f'{hints.quote(value, 140) if free else value}   ({where})'))
    if not quiet:
        print(f'\nSuggested next step: read the code behind the interface, choose 3 things that visibly change, and write docs/film.py. Start from a copy of {hints.shown(script)}; every method is in {hints.shown(hints.HERE.parent / "references/api.md")}. Then draw it\n  {hints.draw_command("docs/film.py")}')
    return 0
