"""Look at a film before anybody else does.

    python3 check.py docs/demo-light.svg                    # checks, and a contact sheet in the temporary folder
    python3 check.py docs/demo-light.svg --at 3,4.5,6       # the frames you want to see
    python3 check.py docs/*.svg --no-sheet                  # checks only
    python3 check.py docs/demo-light.svg --words            # the same in words, for a reader who cannot see pictures
    python3 check.py docs/demo-light.svg --script docs/film.py     # says which line of the script to change

On Windows write python instead of python3. It ends with 0 (good), 1 (problems), 2 (wrong use) or 3 (no browser: not seen).

The contact sheet shows every important moment as one picture. Open it and look at it: the checks find what is
broken, only eyes find what is ugly. Needs Chrome, Chromium or Edge (or set CHROME). Standard library only.
"""
import argparse
import glob
import hashlib
import html
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from contextlib import redirect_stdout
from pathlib import Path

import followshot

hints = followshot.part('hints')

LIMIT_KB = 500


def find_browser():
    names = ('google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', 'microsoft-edge', 'msedge')
    places = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']
    for root in filter(None, (os.environ.get(k) for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA'))):
        places += [root + r'\Google\Chrome\Application\chrome.exe', root + r'\Microsoft\Edge\Application\msedge.exe']
    for p in [os.environ.get('CHROME')] + [shutil.which(n) for n in names] + places:
        if p and Path(p).exists(): return p


def check_source(text):
    """What GitHub removes or blocks, and what makes a film slow. Returns (problems, notes)."""
    bad, notes = {}, {}
    draw = 'draw it with path(), rect(), circle() and text()'
    try: root = ET.fromstring(text)
    except ET.ParseError as e: return [dict(kind='file', what=f'this is not valid SVG: {e}', fix='draw it again; if you gave your own SVG to add() or logo=, look for the mistake there')], []
    for el in root.iter():
        tag = el.tag.split('}')[-1]
        if tag == 'script': bad['<script>: GitHub never runs it'] = 'take it out of your own SVG, and move things with to()'
        if tag == 'foreignObject': bad['<foreignObject>: HTML inside an SVG does not show everywhere'] = draw
        for k, v in el.attrib.items():
            k = k.split('}')[-1]
            if k.lower().startswith('on'): bad[f'{k}="...": GitHub never runs it'] = 'take it out of your own SVG'
            if k == 'href' and not v.startswith('#'): bad[f'<{tag} href="{v[:40]}">: nothing outside the file is loaded' if not v.startswith('data:') else f'<{tag}> with a picture inside: some pages block it'] = draw
    for rule, why in ((r'@import', '@import: nothing outside the file is loaded'), (r'@font-face', '@font-face: the font is not loaded'), (r'url\(\s*["\']?(?!#)', 'url(...) to something outside the file')):
        if re.search(rule, text): bad[why] = 'take it out of your own SVG; the system fonts are used anyway'
    by_hand = 'save the film with f.save(); do not change the SVG by hand'
    if 'viewBox' not in root.attrib: bad['no viewBox: it will not shrink on a phone'] = by_hand
    if not root.attrib.get('aria-label'): bad['no aria-label: people who cannot see it get nothing'] = by_hand
    if '@keyframes' in text and 'prefers-reduced-motion' not in text: bad['no prefers-reduced-motion: it moves for people who asked for no motion'] = by_hand
    kb = len(text.encode()) / 1024
    if kb > LIMIT_KB: bad[f'{kb:.0f} KB is more than {LIMIT_KB} KB'] = 'draw less: grey bars with lines() instead of text, fewer pages'
    if 'filter=' in text: notes['filter: blurred shadows are painted again for every frame and may stutter'] = 'use card(), which has a shadow without a filter'
    return tuple([dict(kind='file', what=w, fix=f) for w, f in sorted(d.items())] for d in (bad, notes))


PAGE = r'''<!doctype html><meta charset=utf8><style>body{margin:0;background:#fff}figcaption{font:600 13px -apple-system,'Segoe UI',sans-serif;color:#555}
#s{display:grid;grid-template-columns:repeat(COLS,WIDEpx);gap:8px;padding:8px}figure{margin:0}figcaption{padding:3px 2px}.h{display:block;width:WIDEpx}</style><div id=s></div><div id=l></div><script>
const FILMS=DATA,LEAST=8.5,WIDE=WIDEN,report=[];
function mount(where,text,t){const h=document.createElement('div');h.className='h';where.append(h);const r=h.attachShadow({mode:'open'});
 const e=document.importNode(new DOMParser().parseFromString(text,'image/svg+xml').documentElement,true);e.style.cssText='display:block;width:100%;height:auto';r.append(e);seek(r,t);return r}
// Every animation keeps its own delay: currentTime counts from the moment the picture was opened.
function seek(r,t){for(const a of r.getAnimations()){a.pause();a.currentTime=t*1000}}
function seen(e,stop){let o=1;for(;e&&e!==stop&&e.nodeType===1;e=e.parentNode)o*=+getComputedStyle(e).opacity;return o}
function written(x){const c=[...x.querySelectorAll('tspan')].filter(s=>s.className.baseVal);return !c.length||c.some(s=>+getComputedStyle(s).fillOpacity>0)}
// Which page is it? 0 is the title. The sentence that is fading still counts.
function page(r,svg){const g=[...svg.querySelectorAll('[data-words]')],o=g.map(e=>+getComputedStyle(e).opacity),n=o.indexOf(Math.max(...o));return n<0||o[n]<.02?[0,'']:[n,[...g[n].querySelectorAll('text')].map(x=>x.textContent.trim()).join(' ')]}
// Is the camera on its way? Then it is too early to judge.
function moving(r,t,globe){const at=()=>{const m=globe.getScreenCTM();return[m.a*400,m.e,m.f]},a=at();seek(r,t+.2);const b=at();seek(r,t);return a.some((v,n)=>Math.abs(v-b[n])>3)}
// What it says now: while something is typed, only the letters that are there.
function says(x){const c=[...x.querySelectorAll('tspan')].filter(s=>s.className.baseVal);return(c.length?c.filter(s=>+getComputedStyle(s).fillOpacity>0).map(s=>(s.previousSibling&&s.previousSibling.nodeType===3?s.previousSibling.data:'')+s.textContent).join(''):x.textContent).replace(/\s+/g,' ').trim()}
function look(r,t,out){
 const svg=r.querySelector('svg'),[no,sentence]=page(r,svg),W=svg.viewBox.baseVal.width,H=svg.viewBox.baseVal.height,f=svg.getBoundingClientRect(),k=f.width/W,phone=b=>b.height/k*343/W/1.18;
 const globe=svg.querySelector('[data-world]'),cam=globe&&globe.getScreenCTM(),zoom=cam?cam.a/k:1,cut=svg.querySelector('#stage rect'),stage=cut?['x','y','width','height'].map(n=>+cut.getAttribute(n)):[0,0,W,H];
 const all=[...r.querySelectorAll('text')].filter(x=>seen(x,svg)>.6&&written(x)).map(x=>({x,b:x.getBoundingClientRect(),s:says(x)})).filter(o=>o.b.width&&o.s);
 let big=null;
 const inside=[];
 for(const o of all){const world=o.x.closest('[data-world]'),l=(o.b.left-f.left)/k,q=(o.b.right-f.left)/k,mid=(o.b.top+o.b.bottom)/2-f.top;
  if(!world){const w=o.x.closest('[data-words]'),[a,b]=w?w.dataset.words.split(' ').map(Number):[8,W-8];if(l<a||q>b)out.push({kind:'long',page:no,t,said:o.s});continue}
  if(q>stage[0]&&l<stage[0]+stage[2]&&mid>stage[1]*k&&mid<(stage[1]+stage[3])*k&&onTop(o,r,svg)){inside.push(o);if(l>-5&&q<W+5&&(!big||phone(o.b)>phone(big.b)))big=o}
  const box=o.x.closest('[data-w]');if(box){const m=box.getScreenCTM(),x0=m.e,x1=m.e+m.a*box.dataset.w,left=Math.max(0,x0-o.b.left)/m.a,right=Math.max(0,o.b.right-x1)/m.a;if(left>1.5||right>1.5)out.push({kind:'wide',page:no,t,said:o.s,over:Math.ceil(left+right),wide:Math.round(box.dataset.w)})}}
 for(let i=0;i<all.length;i++)for(let j=i+1;j<all.length;j++){const a=all[i].b,b=all[j].b,l=Math.max(a.left,b.left),q=Math.min(a.right,b.right),u=Math.max(a.top,b.top),d=Math.min(a.bottom,b.bottom);
  if(q-l<2||d-u<2||(q-l)*(d-u)<.12*Math.min(a.width*a.height,b.width*b.height))continue;
  let hit=new Set;for(const e of r.elementsFromPoint((l+q)/2,(u+d)/2)){const x=e.closest&&e.closest('text');if(x){hit.add(x);continue}
   const c=getComputedStyle(e);if(c.fill!=='none'&&seen(e,svg)*c.fillOpacity>.8)break}
  if(hit.has(all[i].x)&&hit.has(all[j].x))out.push({kind:'over',page:no,t,said:all[i].s,other:all[j].s,by:Math.ceil((d-u)/k/zoom)+4})}
 // Where the mouse is, and which words are under it.
 let mouse=null;const tip=svg.querySelector('path[d^="M0 0V21.5L5.3"],circle[r="19"][stroke]');
 if(tip&&seen(tip,svg)>.3){const m=tip.getScreenCTM(),x=m.e,y=m.f,px=((x-f.left)/k-stage[0])/stage[2],py=((y-f.top)/k-stage[1])/stage[3];
  if(px>0&&px<1&&py>0&&py<1){const far=o=>Math.hypot((o.b.left+o.b.right)/2-x,(o.b.top+o.b.bottom)/2-y),near=inside.filter(o=>x>o.b.left-o.b.height*1.8&&x<o.b.right+o.b.height*.9&&y>o.b.top-o.b.height*.7&&y<o.b.bottom+o.b.height*.7).sort((a,b)=>far(a)-far(b))[0];
   mouse={x:Math.round(px*100),y:Math.round(py*100),on:near?near.s:'',edge:px<.1?'left':px>.9?'right':py<.1?'top':py>.9?'bottom':''}}}
 // A closer look at the largest words, in the numbers that f.look() takes. The camera leaves some room around a box: that is taken off here.
 let closer=null;const px=big?phone(big.b):0;
 if(cam&&px<LEAST&&!moving(r,t,globe)){const w=Math.max(160,stage[2]/zoom*(big?Math.max(.4,px/(LEAST+1)):.6)*(stage[0]?.84:.88)),h=w*stage[3]/stage[2],X=v=>(v-cam.e)/cam.a,Y=v=>(v-cam.f)/cam.a;
  let x=X(f.left+(stage[0]+stage[2]/2)*k)-w/2,y=Y(f.top+(stage[1]+stage[3]/2)*k)-h/2;
  if(big){const b=big.b;x=Math.min(X(b.left)-8,Math.max(X(b.right)+8-w,x));y=Math.min(Y(b.top)-8,Math.max(Y(b.bottom)+8-h,y))}
  closer={kind:'small',page:no,t,said:big?big.s:'',box:[x,y,w,h].map(Math.round)}}
 return{t,page:no,sentence,rows:lines(inside),words:inside.map(o=>[o.s,+phone(o.b).toFixed(1)]),mouse,closer}}
// Is anything solid drawn over the middle of these words?
function onTop(o,r,svg){const x=Math.min(Math.max((o.b.left+o.b.right)/2,svg.getBoundingClientRect().left+2),svg.getBoundingClientRect().right-2);
 for(const e of r.elementsFromPoint(x,(o.b.top+o.b.bottom)/2)){if(e.closest&&e.closest('text')===o.x)return true;const c=getComputedStyle(e);if(e.localName!=='svg'&&!e.closest('text')&&c.fill!=='none'&&seen(e,svg)*c.fillOpacity>.8)return false}return true}
// Words as people read them: line by line, from the left.
function lines(all){const rows=[];for(const o of all.sort((a,b)=>a.b.top+a.b.bottom-b.b.top-b.b.bottom)){const m=(o.b.top+o.b.bottom)/2,last=rows[rows.length-1];if(last&&m-last.m<o.b.height*.4)last.l.push(o);else rows.push({m,l:[o]})}
 return rows.map(w=>w.l.sort((a,b)=>a.b.left-b.b.left).map(o=>o.s))}
FILMS.forEach((f,n)=>{const out=[],small=[],moments=[];
 for(const t of f.at){const g=document.createElement('figure');document.getElementById('s').append(g);const r=mount(g,f.text,t);g.insertAdjacentHTML('beforeend',`<figcaption>${FILMS.length>1?f.name+' ':''}${t}s</figcaption>`);f.shots=(f.shots||[]).concat([[r,t]])}
 report.push({out,small,moments})});
FILMS.forEach((f,n)=>{const {out,small,moments}=report[n];for(const [r,t] of f.shots){const {closer,...m}=look(r,t,out);moments.push(m);if(closer&&t>f.first&&t<f.last)small.push(closer)}
 // The loop: the last moment must look like the first. A picture that was put into the film may have loops of its own (its <style> is further inside).
 // They never stop, so they have no seam: hold them still and look at the camera and the things.
 const r=mount(document.getElementById('l'),f.text,0),svg=r.querySelector('svg'),els=[...r.querySelectorAll('g,rect,circle,path,text')];
 const snap=()=>els.map(e=>{const b=e.getBoundingClientRect(),o=seen(e,svg);return[b.left,b.top,b.right,b.bottom,o,e.closest('.spin,.blink,.breathe,.sway,.bob')]});
 const own=[...svg.querySelectorAll(':scope>style')].flatMap(s=>[...s.textContent.matchAll(/@keyframes\s+([\w-]+)/g)].map(m=>m[1]));
 const a=snap();for(const m of r.getAnimations())if(!own.length||own.includes(m.animationName))m.currentTime=f.seconds*1000-1;const b=snap();let jump=0,fade=0;
 a.forEach((p,i)=>{const q=b[i];if(p[5]||p[4]<.02&&q[4]<.02||p[2]-p[0]===0)return;fade=Math.max(fade,Math.abs(p[4]-q[4]));jump=Math.max(jump,...[0,1,2,3].map(n=>Math.abs(p[n]-q[n])))});
 report[n].jump=jump;report[n].fade=fade;report[n].count=r.getAnimations().length});
document.getElementById('l').remove();
// Hold every frame still before the picture is taken. A moving part has a layer of its own, and when a browser runs out of memory for layers it leaves white holes.
for(const h of document.querySelectorAll('.h')){const all=h.shadowRoot.getAnimations();for(const a of all)try{a.commitStyles()}catch(e){}for(const a of all)a.cancel()}
const p=document.createElement('script');p.type='application/json';p.id='report';p.textContent=JSON.stringify(report);document.body.append(p)</script>'''


class NotSeen(Exception):
    """The browser is missing or did not answer, so nobody has seen the film."""


def always_moving(text):
    """If this computer asks for less motion, the film shows one still picture. Whoever checks it wants every moment."""
    return re.sub(r'\(\s*prefers-reduced-motion\s*(?::\s*(?:reduce|(no-preference))\s*)?\)', lambda m: '(min-width:0)' if m[1] else '(max-width:0)', text)


def look(films, sheet, cols, wide):
    """Open the films in a browser that nobody sees. Returns one report per film."""
    browser = find_browser()
    if not browser: raise NotSeen('no Chrome, Chromium or Edge found. Set CHROME to its path')
    films = [dict(f, text=always_moving(f['text'])) for f in films]
    rows = math.ceil(sum(len(f['at']) for f in films) / cols)
    tall = max(f['h'] / f['w'] for f in films) * wide + 26 + 8
    page = PAGE.replace('COLS', str(cols)).replace('WIDEN', str(wide)).replace('WIDEpx', f'{wide}px').replace('DATA', json.dumps(films).replace('</', '<\\/'))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / 'page.html').write_text(page, encoding='utf-8')
        cmd = [browser, '--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars', '--force-device-scale-factor=1', f'--user-data-dir={tmp}/profile',
               f'--window-size={cols * (wide + 8) + 8},{int(rows * tall + 16)}', '--virtual-time-budget=3000', '--dump-dom',
               '--run-all-compositor-stages-before-draw']  # wait until every part is painted
        if sheet: cmd.append(f'--screenshot={Path(sheet).resolve()}')
        try: done = subprocess.run(cmd + [(Path(tmp) / 'page.html').as_uri()], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        except (OSError, subprocess.TimeoutExpired) as e: raise NotSeen(f'the browser could not start ({type(e).__name__}). In a sandbox, run this command outside it') from None
        found = re.search(r'<script type="application/json" id="report">(.*?)</script>', done.stdout.decode('utf-8', 'replace'), re.S)
    if not found: raise NotSeen('the browser could not start. In a sandbox, run this command outside it.' + ''.join(f' It said: {s[-160:]}' for s in done.stderr.decode('utf-8', 'replace').strip().splitlines()[-1:]))
    return json.loads(html.unescape(found[1]))


def aside(first, end):
    """A file in the temporary folder. Two projects may both have a demo-light, so the path is part of the name."""
    first = Path(first)
    return str(Path(tempfile.gettempdir()) / f'followshot-{first.stem}-{hashlib.sha1(str(first.resolve()).encode()).hexdigest()[:6]}{end}')


def once(found):
    """The same thing, seen at several moments, is one finding."""
    seen, out = set(), []
    for p in found:
        key = ('small', p['page']) if p['kind'] == 'small' else (p['kind'], p['said'], p.get('other'))
        if key not in seen: seen.add(key); out.append(p)
    return out


def behind(script, texts):
    """Run the script again without writing anything. Returns the film behind each SVG, or None where it draws something else."""
    try:
        with redirect_stdout(io.StringIO()): saved = followshot.play(script, dry=True)
    except (Exception, SystemExit): return None
    return [next((s for s in saved if t in s['svgs'].values()), None) for t in texts]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--script', help='the script that drew it: findings then name the line to change')
    ap.add_argument('--at', help='seconds to show, such as 2,4.5,9')
    ap.add_argument('--sheet', help='where to write the contact sheet (default: the temporary folder)')
    ap.add_argument('--no-sheet', action='store_true')
    ap.add_argument('--cols', type=int, default=3)
    ap.add_argument('--width', type=int, default=440, help='width of one frame')
    ap.add_argument('--words', action='store_true', help='say in words what each moment shows')
    ap.add_argument('--quiet', action='store_true', help='only what was found, no next step')
    ap.add_argument('--json', action='store_true', help='for programs')
    a = ap.parse_args(argv)
    followshot.plain_output()
    names = [n for f in a.files for n in (sorted(glob.glob(f)) if '*' in f else [f])]  # Windows leaves the * to us
    for wrong in [n for n in names if not Path(n).is_file()] or ([] if names else [' '.join(a.files)]):
        print(hints.missing(wrong, 'film', ('*-light.svg', '*/*-light.svg'))); return 2
    for n in names:
        if n.endswith('.py'): print(f'{n} is a script. Draw the film first:\n  {hints.draw_command(n)}'); return 2
    if a.script and not Path(a.script).is_file(): print(hints.missing(a.script, 'script', ('*.py', '*/*.py'))); return 2
    films = []
    for name in names:
        text = Path(name).read_text(encoding='utf-8')
        problems, notes = check_source(text)
        size = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', text)
        seconds = re.search(r'data-seconds="([\d.]+)"', text)
        seconds = float(seconds[1]) if seconds else max([float(n) for n in re.findall(r'animation:[\w-]+ ([\d.]+)s', text)] or [1])
        beats, label = re.search(r'data-beats="([^"]*)"', text), re.search(r'aria-label="([^"]*)"', text)
        at = [float(n) for n in a.at.split(',')] if a.at else [0] + ([float(n) for n in beats[1].split()] if beats else [round(seconds * n / 9, 1) for n in range(1, 9)])
        films.append(dict(file=Path(name), name=Path(name).stem, text=text, at=at, seconds=seconds, first=at[0], last=at[-1], w=float(size[1]) if size else 880, h=float(size[2]) if size else 580,
                          kb=len(text.encode()) / 1024, alt=html.unescape(label[1]) if label else Path(name).stem, problems=problems, notes=notes, film=None, moments=[]))
    if a.script:
        for f, s in zip(films, behind(a.script, [f['text'] for f in films]) or [None] * len(films)):
            f['film'], f['stale'] = s and s['film'], not s
            if s and s['alt']: f['alt'] = s['alt']
    sheet = None if a.no_sheet else a.sheet or aside(names[0], '.png')
    good, unseen = [f for f in films if not any('not valid' in p['what'] for p in f['problems'])], ''
    try: reports = look([{k: f[k] for k in ('name', 'text', 'at', 'seconds', 'first', 'last', 'w', 'h')} for f in good], sheet, a.cols, a.width) if good else []
    except NotSeen as e: reports, unseen = [], str(e)
    for f, r in zip(good, reports):
        f['problems'] += once(r['out'])
        if r['jump'] > 1.5 or r['fade'] > .04: f['problems'].append(dict(kind='file', what=f'the loop jumps: the end is {r["jump"]:.0f}px and {r["fade"]:.0%} away from the start', fix='this is a fault in followshot, not in your script: tell the user' if f['film'] else 'f.save() closes the loop, so this file was changed afterwards: draw it again, and do not change the SVG by hand'))
        f['notes'] += once(r['small'])
        before = set()
        for m in r['moments']:
            m['new'] = [w for w, _ in m['words'] if w not in before]
            before = {w for w, _ in m['words']}
        f['count'], f['moments'] = r['count'], r['moments']
    extra = ['--words'] if a.words else []
    return hints.checked(films, sheet if reports else None, a.script, unseen, a.quiet, a.json, a.words, extra, aside(names[0], '.txt'))


if __name__ == '__main__': sys.exit(main())
