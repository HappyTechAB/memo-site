"""Step 1 – tag an illustration SVG line by line and set the crop.

Usage (run from tools/figures/):
  python3 prep.py NAME SOURCE.svg "X0 Y0 W H" '{"drop":[...],"skin":[...],"hair":[...],"eyes":[...]}'

* Line numbers are 1-based line numbers of SOURCE.svg (open it in an editor
  that shows line numbers). A list item is either a single line number or an
  inclusive range [first,last].
* "drop"  – lines removed completely (background, texture patterns, noise
  overlays). If you drop the opening line of a <g>, drop its closing </g> too,
  otherwise the XML breaks.
* "skin"/"hair"/"eyes" – every <path>, <use>, <ellipse>, <circle> that starts
  on one of these lines gets data-l="skin|hair|eyes". These become the
  recolor layers. Anything not tagged stays in the base picture only
  (glasses, jewellery, clothes, lips, brows, whiskers, freckles ...).
* "X0 Y0 W H" is the crop in the SOURCE's OUTER coordinate system (the root
  viewBox, usually 0 0 963.867 1000). Many sources wrap everything in
  <g transform="scale(.9765625)">: inner coordinates × 0.9765625 = outer.
  The aspect ratio must be 960:1124 (H = W × 1.17083).
  Standard used for all nine figures: eye distance = 60 px of 480 and the eye
  midpoint at (282, 152) of 480×562 → see recrop.py.

Writes work/NAME_t.svg (960×1124 px root).
"""
import re, sys, json, os
os.makedirs('work', exist_ok=True)
name, src, vb, cfg = sys.argv[1], sys.argv[2], sys.argv[3], json.loads(sys.argv[4])
def S(lst):
    s = set()
    for x in lst:
        if isinstance(x, list): s |= set(range(x[0], x[1] + 1))
        else: s.add(x)
    return s
skin, hair, eyes, drop = [S(cfg.get(k, [])) for k in ('skin', 'hair', 'eyes', 'drop')]
out = []
for i, l in enumerate(open(src).read().split('\n'), 1):
    if i in drop: continue
    tag = 'skin' if i in skin else 'hair' if i in hair else 'eyes' if i in eyes else None
    if tag: l = re.sub(r'<(path|use|ellipse|circle)\b', r'<\1 data-l="%s"' % tag, l)
    out.append(l)
s = '\n'.join(out)
s = re.sub(r'<svg [^>]*>', '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s" width="960" height="1124">' % vb, s, count=1)
open(f'work/{name}_t.svg', 'w').write(s)
print('wrote work/%s_t.svg' % name)
