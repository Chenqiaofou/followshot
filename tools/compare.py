"""Measure the same film as SVG, GIF and MP4, so the README never has to guess.

    python3 tools/compare.py docs/films/halfpast-light.svg [more.svg]     # needs Chrome and ffmpeg

Every frame is drawn by Chrome at twice the size, then:
  GIF  880 wide, 15 frames a second, its own palette of 256 colours (what most READMEs use)
  MP4  1760 wide, 30 frames a second, H.264, crf 20
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/followshot/scripts'))
from check import always_moving, find_browser

COLS, ROWS, FPS = 3, 4, 30
FFMPEG = os.environ.get('FFMPEG') or shutil.which('ffmpeg')
PAGE = '''<!doctype html><meta charset=utf8><style>body{margin:0;display:grid;grid-template-columns:repeat(%d,%dpx)}div{height:%dpx}</style><body><script>
for(const t of %s){const h=document.createElement('div');document.body.append(h);const r=h.attachShadow({mode:'open'});
const e=document.importNode(new DOMParser().parseFromString(%s,'image/svg+xml').documentElement,true);e.style.display='block';r.append(e);
for(const a of r.getAnimations()){a.pause();a.currentTime=t*1000}}</script>'''


def frames(svg, out, scale=2):
    """Draw every frame into out/00001.png and so on."""
    text = always_moving(svg.read_text(encoding='utf-8'))
    w, h = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', text).groups())
    seconds = float(re.search(r'data-seconds="([\d.]+)"', text)[1])
    total, per = round(seconds * FPS), COLS * ROWS
    def sheet(n):
        times = [i / FPS for i in range(n * per, min(total, n * per + per))]
        page, png = out / f'p{n}.html', out / f's{n}.png'
        page.write_text(PAGE % (COLS, w, h, json.dumps(times), json.dumps(text).replace('</', '<\\/')), encoding='utf-8')
        subprocess.run([find_browser(), '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--force-device-scale-factor={scale}', f'--user-data-dir={out}/c{n}', f'--window-size={COLS * w},{ROWS * h}', '--virtual-time-budget=1500', f'--screenshot={png}', page.as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
        W, H = w * scale, h * scale
        cut = ';'.join(f'[a{i}]crop={W}:{H}:{i % COLS * W}:{i // COLS * H}[o{i}]' for i in range(len(times)))
        cmd = [FFMPEG, '-loglevel', 'error', '-y', '-i', str(png), '-filter_complex', f'[0]split={len(times)}' + ''.join(f'[a{i}]' for i in range(len(times))) + ';' + cut]
        for i in range(len(times)): cmd += ['-map', f'[o{i}]', str(out / f'{n * per + i + 1:05d}.png')]
        subprocess.run(cmd, check=True)
        png.unlink(); shutil.rmtree(out / f'c{n}', ignore_errors=True)
    with ThreadPoolExecutor(4) as pool: list(pool.map(sheet, range((total + per - 1) // per)))
    return seconds


def compare(svg, keep=None):
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        seconds = frames(svg, tmp)
        gif, mp4 = tmp / 'a.gif', tmp / 'a.mp4'
        run = lambda *a: subprocess.run([FFMPEG, '-loglevel', 'error', '-y', '-framerate', str(FPS), '-i', str(tmp / '%05d.png'), *a], check=True)
        run('-vf', 'fps=15,scale=880:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4', '-loop', '0', str(gif))
        run('-c:v', 'libx264', '-crf', '20', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(mp4))
        row = dict(film=svg.stem, seconds=seconds, svg=svg.stat().st_size, gif=gif.stat().st_size, mp4=mp4.stat().st_size)
        if keep:
            Path(keep).mkdir(parents=True, exist_ok=True)
            shutil.copy(gif, Path(keep) / f'{svg.stem}.gif'); shutil.copy(mp4, Path(keep) / f'{svg.stem}.mp4')
    return row


if __name__ == '__main__':
    print(f'{"film":24}{"seconds":>8}{"SVG":>10}{"GIF":>10}{"MP4":>10}')
    for name in sys.argv[1:]:
        r = compare(Path(name).resolve(), os.environ.get('KEEP'))
        print(f'{r["film"]:24}{r["seconds"]:8.1f}' + ''.join(f'{r[k] / 1024:7.0f} KB' for k in ('svg', 'gif', 'mp4')), flush=True)
