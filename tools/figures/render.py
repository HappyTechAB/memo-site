"""Step 2 – render the tagged SVG to a 960×1124 base picture and three masks.

Usage (from tools/figures/):  python3 render.py NAME
Input : work/NAME_t.svg   (from prep.py, or copy tagged/NAME_t.svg to work/)
Output: work/NAME_base2x.png (transparent background)
        work/NAME_m_skin.png, work/NAME_m_hair.png, work/NAME_m_eyes.png

Mask method: everything is painted black with CSS filter:brightness(0) and the
target layer white with brightness(0) invert(1), on top of a black rect.
Using CSS filters (instead of changing fill attributes) also covers <use>
clones and gradient fills, and shapes drawn on top of a layer correctly
occlude it (so a mask only contains what is actually visible).
Needs: pip install playwright && playwright install chromium
"""
import sys, os
from playwright.sync_api import sync_playwright
name = sys.argv[1]
P = os.path.abspath('work') + '/'
CSS = "path,use,ellipse,circle{filter:brightness(0)!important}"
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 960, 'height': 1124})
    pg.goto(f'file://{P}{name}_t.svg'); pg.wait_for_timeout(500)
    pg.screenshot(path=f'{P}{name}_base2x.png', omit_background=True)
    for k in ['skin', 'hair', 'eyes']:
        pg.goto(f'file://{P}{name}_t.svg')
        css = CSS + "[data-l=%s]{filter:brightness(0) invert(1)!important}" % k
        pg.evaluate("""c=>{const s=document.createElementNS('http://www.w3.org/2000/svg','style');s.textContent=c;document.documentElement.prepend(s);
          const r=document.createElementNS('http://www.w3.org/2000/svg','rect');r.setAttribute('x','-3000');r.setAttribute('y','-3000');r.setAttribute('width','9000');r.setAttribute('height','9000');r.setAttribute('style','fill:#000');document.documentElement.insertBefore(r,s.nextSibling)}""", css)
        pg.wait_for_timeout(300); pg.screenshot(path=f'{P}{name}_m_{k}.png')
    b.close()
print('rendered', name)
