"""Helper – compute the standard crop for a figure so all figures match.

Usage (from tools/figures/):
  python3 recrop.py NAME          # uses work/NAME_t.svg (or tagged/) + ../../figures/NAME_eyes.webp
Measures the two eye blobs in the CURRENT eyes layer, converts them to source
coordinates with the CURRENT viewBox and prints the viewBox that gives
  eye distance  = 60 px of 480
  eye midpoint  = (282, 152) in the 480×562 image
Then you rewrite the viewBox in work/NAME_t.svg (or re-run prep.py with it)
and run render.py → layers.py → extend.py.

Manual rules that were applied on top of the formula (see crops.json):
  * y0 is never positive when the source has hair/ears close to its top
    (a positive y0 cuts hair/ears) → y0 = 0 for all nine figures.
  * x0 is not allowed far below about -30 (otherwise an empty strip shows at
    the left edge of the tile) → auburn and purple use x0 = -30.
  * foxy: the face is large in the source; IOD 60 would need W ≈ 1130, so it
    uses W = 1024 (eye distance ≈ 66 px) to keep the sides inside the source.
"""
import re, sys, cv2, numpy as np
T_IOD, T_X, T_Y = 60, 282, 152
n = sys.argv[1]
try: svg = open(f'work/{n}_t.svg').read()
except FileNotFoundError: svg = open(f'tagged/{n}_t.svg').read()
x0, y0, w, h = map(float, re.search(r'viewBox="([^"]*)"', svg).group(1).split())
a = cv2.imread(f'../../figures/{n}_eyes.webp', cv2.IMREAD_UNCHANGED)[:, :, 3] > 100
k, lab, st, cen = cv2.connectedComponentsWithStats(a.astype(np.uint8))
c = cen[np.argsort(-st[1:, 4])[:2] + 1]; iod = np.hypot(*(c[1] - c[0])); ex, ey = c.mean(0)
sx = x0 + ex * w / 480; sy = y0 + ey * h / 562
w2 = w * iod / T_IOD; h2 = w2 * 1124 / 960
print(n, 'current eye distance %.0f px' % iod)
print('suggested viewBox: "%.1f %.1f %.1f %.1f"' % (sx - T_X / 480 * w2, max(0, sy - T_Y / 562 * h2), w2, h2))
