"""Step 3 – build the four WebP files the app uses and print the ref colors.

Usage (from tools/figures/):  python3 layers.py NAME
Writes ../../figures/NAME_base.webp, NAME_skin.webp, NAME_hair.webp, NAME_eyes.webp
(480×562, RGBA, quality 92). Downsampling is done on premultiplied alpha with
INTER_AREA so edges stay clean.

It prints the median color of each layer (pixels where mask > 0.8 and alpha
> 250). Put those values into FIG_DEF[NAME].ref in memory.src.html – the
recolor math in figImg() needs the layer's original color as reference.
After this ALWAYS run extend.py NAME.
"""
import cv2, numpy as np, sys
from PIL import Image
name = sys.argv[1]; P = 'work/'; OUT = '../../figures/'
b = cv2.imread(f'{P}{name}_base2x.png', cv2.IMREAD_UNCHANGED).astype(np.float32)
ms = {k: cv2.imread(f'{P}{name}_m_{k}.png', 0).astype(np.float32) / 255 for k in ['skin', 'hair', 'eyes']}
def down(rgba):
    a = rgba[:, :, 3:] / 255; pm = np.concatenate([rgba[:, :, :3] * a, a * 255], 2)
    s = cv2.resize(pm, (480, 562), interpolation=cv2.INTER_AREA)
    al = s[:, :, 3:] / 255; rgb = np.where(al > 1e-4, s[:, :, :3] / np.maximum(al, 1e-4), 0)
    return np.clip(np.concatenate([rgb, s[:, :, 3:]], 2), 0, 255).astype(np.uint8)
def save(arr, n):
    Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGRA2RGBA)).save(f'{OUT}{name}_{n}.webp', quality=92, method=6)
save(down(b), 'base')
for k, m in ms.items():
    l = b.copy(); l[:, :, 3] *= m; save(down(l), k)
    px = b[(m > 0.8) & (b[:, :, 3] > 250)][:, :3]
    if len(px):
        med = np.median(px, 0)[::-1]; print(k, '#%02x%02x%02x' % tuple(int(round(v)) for v in med), len(px))
    else: print(k, 'NONE')
