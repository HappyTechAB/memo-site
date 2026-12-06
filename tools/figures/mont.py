"""Optional check – contact sheet: base | skin mask | hair mask | eye mask.

Usage (from tools/figures/):  python3 mont.py NAME   → work/NAME_mont.png
Look at it before running layers.py: white = part of that recolor layer.
"""
import cv2, numpy as np, sys
n = sys.argv[1]; P = 'work/'
b = cv2.imread(f'{P}{n}_base2x.png', cv2.IMREAD_UNCHANGED); a = b[:, :, 3:] / 255.
rgb = (b[:, :, :3] * a + 200 * (1 - a)).astype(np.uint8)
ms = [cv2.cvtColor(cv2.imread(f'{P}{n}_m_{k}.png', 0), cv2.COLOR_GRAY2BGR) for k in ['skin', 'hair', 'eyes']]
cv2.imwrite(f'{P}{n}_mont.png', cv2.resize(np.hstack([rgb] + ms), None, fx=.3, fy=.3, interpolation=cv2.INTER_AREA))
print('wrote', f'{P}{n}_mont.png')
