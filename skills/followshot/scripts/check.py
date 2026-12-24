"""Look at a film before anybody else does.

    python3 check.py docs/demo-light.svg                    # checks, and a contact sheet in the temporary folder
    python3 check.py docs/demo-light.svg --at 3,4.5,6       # the frames you want to see
    python3 check.py docs/*.svg --no-sheet                  # checks only

The contact sheet shows every important moment as one picture. Open it and look at it: the checks find what is
broken, only eyes find what is ugly. Needs Chrome, Chromium or Edge (or set CHROME). Standard library only.
"""
import argparse
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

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
    bad, notes = [], []
    try: root = ET.fromstring(text)
    except ET.ParseError as e: return [f'this is not valid SVG: {e}'], []
    for el in root.iter():
        tag = el.tag.split('}')[-1]
        if tag == 'script': bad.append('<script>: GitHub never runs it')
        if tag == 'foreignObject': bad.append('<foreignObject>: HTML inside an SVG does not show everywhere')
        for k, v in el.attrib.items():
            k = k.split('}')[-1]
            if k.lower().startswith('on'): bad.append(f'{k}="...": GitHub never runs it')
            if k == 'href' and not v.startswith('#'): bad.append(f'<{tag} href="{v[:40]}">: nothing outside the file is loaded' if not v.startswith('data:') else f'<{tag}> with a picture inside: draw it instead, some pages block it')
    for rule, why in ((r'@import', '@import: nothing outside the file is loaded'), (r'@font-face', '@font-face: use the system fonts'), (r'url\(\s*["\']?(?!#)', 'url(...) to something outside the file')):
        if re.search(rule, text): bad.append(why)
    if 'viewBox' not in root.attrib: bad.append('no viewBox: it will not shrink on a phone')
    if not root.attrib.get('aria-label'): bad.append('no aria-label: people who cannot see it get nothing')
    if '@keyframes' in text and 'prefers-reduced-motion' not in text: bad.append('no prefers-reduced-motion: it moves for people who asked for no motion')
    kb = len(text.encode()) / 1024
    if kb > LIMIT_KB: bad.append(f'{kb:.0f} KB is more than {LIMIT_KB} KB: draw less, or fewer pages')
    if 'filter=' in text: notes.append('filter: blurred shadows are painted again for every frame and may stutter')
    return sorted(set(bad)), notes


PAGE = r'''<!doctype html><meta charset=utf8><style>body{margin:0;background:#fff}figcaption{font:600 13px -apple-system,'Segoe UI',sans-serif;color:#555}
#s{display:grid;grid-template-columns:repeat(COLS,WIDEpx);gap:8px;padding:8px}figure{margin:0}figcaption{padding:3px 2px}.h{display:block;width:WIDEpx}</style><div id=s></div><div id=l></div><script>
const FILMS=DATA,WIDE=WIDEN,report=[];
function mount(where,text,t){const h=document.createElement('div');h.className='h';where.append(h);const r=h.attachShadow({mode:'open'});
 const e=document.importNode(new DOMParser().parseFromString(text,'image/svg+xml').documentElement,true);e.style.cssText='display:block;width:100%;height:auto';r.append(e);seek(r,t);return r}
// Every animation keeps its own delay: currentTime counts from the moment the picture was opened.
function seek(r,t){for(const a of r.getAnimations()){a.pause();a.currentTime=t*1000}}
function seen(e,stop){let o=1;for(;e&&e!==stop&&e.nodeType===1;e=e.parentNode)o*=+getComputedStyle(e).opacity;return o}
function written(x){const c=[...x.querySelectorAll('tspan')].filter(s=>s.className.baseVal);return !c.length||c.some(s=>+getComputedStyle(s).fillOpacity>0)}
function look(r,t,out){
 const svg=r.querySelector('svg'),W=svg.viewBox.baseVal.width,H=svg.viewBox.baseVal.height,f=svg.getBoundingClientRect(),k=f.width/W;
 const all=[...r.querySelectorAll('text')].filter(x=>seen(x,svg)>.6&&written(x)).map(x=>({x,b:x.getBoundingClientRect(),s:x.textContent.trim()})).filter(o=>o.b.width&&o.s);
 let big=0;
 for(const o of all){const world=o.x.closest('[data-world]'),l=(o.b.left-f.left)/k,q=(o.b.right-f.left)/k,mid=(o.b.top+o.b.bottom)/2-f.top;
  if(!world){const w=o.x.closest('[data-words]'),[a,b]=w?w.dataset.words.split(' ').map(Number):[8,W-8];if(l<a||q>b)out.push(`${t}s: "${o.s}" is too long: it runs into the picture or off the edge`);continue}
  if(l>-5&&q<W+5&&mid>0&&mid<f.height)big=Math.max(big,o.b.height/k*343/W/1.18);
  const box=o.x.closest('[data-w]');if(box){const m=box.getScreenCTM(),x0=m.e,x1=m.e+m.a*box.dataset.w,over=Math.max(x0-o.b.left,o.b.right-x1)/m.a;if(over>1.5)out.push(`"${o.s}" is ${Math.round(over)}px too wide for its box`)}}
 for(let i=0;i<all.length;i++)for(let j=i+1;j<all.length;j++){const a=all[i].b,b=all[j].b,l=Math.max(a.left,b.left),q=Math.min(a.right,b.right),u=Math.max(a.top,b.top),d=Math.min(a.bottom,b.bottom);
  if(q-l<2||d-u<2||(q-l)*(d-u)<.12*Math.min(a.width*a.height,b.width*b.height))continue;
  let hit=new Set;for(const e of r.elementsFromPoint((l+q)/2,(u+d)/2)){const x=e.closest&&e.closest('text');if(x){hit.add(x);continue}
   const c=getComputedStyle(e);if(c.fill!=='none'&&seen(e,svg)*c.fillOpacity>.8)break}
  if(hit.has(all[i].x)&&hit.has(all[j].x))out.push(`${t}s: "${all[i].s}" and "${all[j].s}" are on top of each other`)}
 return big}
FILMS.forEach((f,n)=>{const out=[],small=[];
 for(const t of f.at){const g=document.createElement('figure');document.getElementById('s').append(g);const r=mount(g,f.text,t);g.insertAdjacentHTML('beforeend',`<figcaption>${FILMS.length>1?f.name+' ':''}${t}s</figcaption>`);f.shots=(f.shots||[]).concat([[r,t]])}
 report.push({out,small})});
FILMS.forEach((f,n)=>{const {out,small}=report[n];for(const [r,t] of f.shots){const b=look(r,t,out);if(b<8.5&&t>f.first&&t<f.last)small.push(t)}
 // The loop: the last moment must look like the first.
 const r=mount(document.getElementById('l'),f.text,0),svg=r.querySelector('svg'),els=[...r.querySelectorAll('g,rect,circle,path,text')];
 const snap=()=>els.map(e=>{const b=e.getBoundingClientRect(),o=seen(e,svg);return[b.left,b.top,b.right,b.bottom,o,e.closest('.spin,.blink,.breathe,.sway,.bob')]});
 const a=snap();seek(r,f.seconds-.001);const b=snap();let jump=0,fade=0;
 a.forEach((p,i)=>{const q=b[i];if(p[5]||p[4]<.02&&q[4]<.02||p[2]-p[0]===0)return;fade=Math.max(fade,Math.abs(p[4]-q[4]));jump=Math.max(jump,...[0,1,2,3].map(n=>Math.abs(p[n]-q[n])))});
 report[n].jump=jump;report[n].fade=fade;report[n].count=r.getAnimations().length});
document.getElementById('l').remove();
// Hold every frame still before the picture is taken. A moving part has a layer of its own, and when a browser runs out of memory for layers it leaves white holes.
for(const h of document.querySelectorAll('.h')){const all=h.shadowRoot.getAnimations();for(const a of all)try{a.commitStyles()}catch(e){}for(const a of all)a.cancel()}
const p=document.createElement('script');p.type='application/json';p.id='report';p.textContent=JSON.stringify(report.map(({out,small,jump,fade,count})=>({out:[...new Set(out)],small,jump,fade,count})));document.body.append(p)</script>'''


def look(films, sheet, cols, wide):
    """Open the films in a browser that nobody sees. Returns one report per film."""
    browser = find_browser()
    if not browser: return None
    rows = math.ceil(sum(len(f['at']) for f in films) / cols)
    tall = max(f['h'] / f['w'] for f in films) * wide + 26 + 8
    page = PAGE.replace('COLS', str(cols)).replace('WIDEN', str(wide)).replace('WIDEpx', f'{wide}px').replace('DATA', json.dumps(films).replace('</', '<\\/'))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / 'page.html').write_text(page, encoding='utf-8')
        cmd = [browser, '--headless=new', '--disable-gpu', '--no-first-run', '--hide-scrollbars', '--force-device-scale-factor=1', f'--user-data-dir={tmp}/profile',
               f'--window-size={cols * (wide + 8) + 8},{int(rows * tall + 16)}', '--virtual-time-budget=3000', '--dump-dom',
               '--run-all-compositor-stages-before-draw']  # wait until every part is painted
        if sheet: cmd.append(f'--screenshot={Path(sheet).resolve()}')
        done = subprocess.run(cmd + [(Path(tmp) / 'page.html').as_uri()], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        found = re.search(r'<script type="application/json" id="report">(.*?)</script>', done.stdout.decode('utf-8', 'replace'), re.S)
    if not found: raise SystemExit('The browser gave no answer:\n' + done.stderr.decode('utf-8', 'replace')[-600:])
    return json.loads(html.unescape(found[1]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--at', help='seconds to show, such as 2,4.5,9')
    ap.add_argument('--sheet', help='where to write the contact sheet (default: the temporary folder)')
    ap.add_argument('--no-sheet', action='store_true')
    ap.add_argument('--cols', type=int, default=3)
    ap.add_argument('--width', type=int, default=440, help='width of one frame')
    a = ap.parse_args(argv)
    films, bad = [], 0
    for name in a.files:
        text = Path(name).read_text(encoding='utf-8')
        problems, notes = check_source(text)
        size = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', text)
        seconds = re.search(r'data-seconds="([\d.]+)"', text)
        seconds = float(seconds[1]) if seconds else max([float(n) for n in re.findall(r'animation:[\w-]+ ([\d.]+)s', text)] or [1])
        beats = re.search(r'data-beats="([^"]*)"', text)
        at = [float(n) for n in a.at.split(',')] if a.at else [0] + ([float(n) for n in beats[1].split()] if beats else [round(seconds * n / 9, 1) for n in range(1, 9)])
        films.append(dict(name=Path(name).stem, text=text, at=at, seconds=seconds, first=at[0], last=at[-1], w=float(size[1]) if size else 880, h=float(size[2]) if size else 580, problems=problems, notes=notes))
    sheet = None if a.no_sheet else a.sheet or str(Path(tempfile.gettempdir()) / f'followshot-{Path(a.files[0]).stem}.png')
    good = [f for f in films if not any('not valid' in p for p in f['problems'])]
    reports = look([{k: f[k] for k in ('name', 'text', 'at', 'seconds', 'first', 'last', 'w', 'h')} for f in good], sheet, a.cols, a.width) if good else []
    for i, f in enumerate(good):
        if reports is None: f['notes'].append('no Chrome, Chromium or Edge found: only the file was checked, not the picture. Set CHROME to its path'); continue
        r = reports[i]
        f['problems'] += r['out']
        if r['jump'] > 1.5 or r['fade'] > .04: f['problems'].append(f'the loop jumps: the end is {r["jump"]:.0f}px and {r["fade"]:.0%} away from the start')
        if r['small']: f['notes'].append(f'nothing is big enough to read on a phone at {", ".join(str(t) for t in r["small"])}s: go closer')
        f['count'] = r['count']
    for f in films:
        print(f'{"PROBLEM" if f["problems"] else "OK"}  {f["name"]}  {len(f["text"].encode()) / 1024:.0f} KB, {f["seconds"]:g} s' + (f', {f["count"]} animations' if 'count' in f else ''))
        for p in f['problems']: print('  x ' + p)
        for p in f['notes']: print('  ! ' + p)
        bad += len(f['problems'])
    if sheet and reports: print(f'\nNow look at it: {sheet}')
    return 1 if bad else 0


if __name__ == '__main__': sys.exit(main())
