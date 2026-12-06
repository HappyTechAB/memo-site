"""Step 4 – fill the parts of the crop that lie outside the source artwork.

Usage (from tools/figures/):  python3 extend.py NAME [NAME ...]
Because every figure is cropped to the same zoom (recrop.py), the crop often
reaches past the left/right/bottom edge of the source picture. Those areas
would be transparent, so clothes would end in a straight cut. This script
repeats the last opaque column/row of the source (2 px inside the edge) out to
the image edge, in all four WebP files of the figure, so the layers stay
aligned. Run it once after every layers.py (running it twice is harmless).
The top is never extended – hair that is cut off in the source stays cut;
the tile placement in memory.src.html hides the top edge under the frame.
Source width per figure is in SW (default 963.867), source height is 1000.
"""
from PIL import Image
import re, math, cv2, numpy as np, sys
F = '../../figures/'
SW = {'auburn': 963.867, 'purple': 958.008, 'blond': 958.008, 'braidbun': 1000}
for n in sys.argv[1:]:
    try: svg = open(f'work/{n}_t.svg').read()
    except FileNotFoundError: svg = open(f'tagged/{n}_t.svg').read()
    x0, y0, w, h = map(float, re.search(r'viewBox="([^"]*)"', svg).group(1).split())
    sw = SW.get(n, 963.867)
    xl = math.ceil((0 - x0) / w * 480); xr = math.floor((sw - x0) / w * 480); yb = math.floor((1000 - y0) / h * 562)
    for k in ['base', 'skin', 'hair', 'eyes']:
        p = F + f'{n}_{k}.webp'; a = cv2.imread(p, cv2.IMREAD_UNCHANGED)
        if xl > 0: a[:, :xl + 2] = a[:, xl + 2:xl + 3]
        if xr < 480: a[:, xr - 2:] = a[:, xr - 3:xr - 2]
        if yb < 562: a[yb - 2:] = a[yb - 3:yb - 2]
        Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA)).save(p, quality=92, method=6)
    print(n, 'xl', xl, 'xr', xr, 'yb', yb)
