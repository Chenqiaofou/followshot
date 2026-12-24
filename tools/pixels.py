"""Take the real pixels of one spot in a GIF, for the close-up in the film of followshot itself.

    python3 tools/pixels.py halfpast.gif SECOND X Y W H films/gif-pixels.json     # needs ffmpeg
"""
import json
import os
import shutil
import subprocess
import sys

gif, t, x, y, w, h, out = sys.argv[1], *map(float, sys.argv[2:7]), sys.argv[7]
x, y, w, h = map(int, (x, y, w, h))
raw = subprocess.run([os.environ.get('FFMPEG') or shutil.which('ffmpeg'), '-loglevel', 'error', '-ss', str(t), '-i', gif, '-frames:v', '1', '-vf', f'crop={w}:{h}:{x}:{y}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, check=True).stdout
rows = [[raw[(r * w + c) * 3:(r * w + c) * 3 + 3].hex().upper() for c in range(w)] for r in range(h)]
json.dump(dict(x=x, y=y, w=w, h=h, rows=rows), open(out, 'w'))
print(w, 'x', h, 'pixels,', len({c for r in rows for c in r}), 'colours')
