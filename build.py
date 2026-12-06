import base64, json, struct, zlib, math, os, shutil
from datetime import date

# ── fonts & figures ──────────────────────────────────────────────────────────
fonts = {k: base64.b64encode(open(f"fonts/{f}.ttf","rb").read()).decode()
         for k, f in [("__PATRICK__","PatrickHand"),("__GOCHI__","GochiHand")]}
fonts["__HENNY__"] = base64.b64encode(open("fonts/HennyPenny.woff2","rb").read()).decode()
import glob
for f in glob.glob("figures/*.webp"):
    n = os.path.basename(f)[:-5]
    fonts["__FIG_" + n.upper() + "__"] = base64.b64encode(open(f,"rb").read()).decode()

def fill(s):
    for k, v in fonts.items(): s = s.replace(k, v)
    return s

# ── build HTML ───────────────────────────────────────────────────────────────
game = fill(open("memory.src.html").read()).replace("__QRLIB__", open("lib/qrcode.js").read())
open("memory.html","w").write(game)
ov = fill(open("overview.src.html").read()).replace("__GAME__", json.dumps(game).replace("</","<\\/"))
open("overview.html","w").write(ov)
os.makedirs("docs", exist_ok=True)
open("docs/index.html","w").write(ov)
open("docs/memory.html","w").write(game)

# ── PWA icons (pure stdlib PNG) ───────────────────────────────────────────────
def make_icon(size):
    bg  = (188, 209, 227)   # #bcd1e3  light blue
    fc  = (244, 227, 160)   # #f4e3a0  butter star
    ink = (101,  26,  65)   # #651a41  outline

    cx = cy = size / 2
    def star(r1, r2):
        return [(cx + (r1 if i%2==0 else r2) * math.cos(math.pi/5*i - math.pi/2),
                 cy + (r1 if i%2==0 else r2) * math.sin(math.pi/5*i - math.pi/2))
                for i in range(10)]

    outer = star(size * .42, size * .17)
    inner = star(size * .36, size * .145)

    def inside(pts, x, y):
        c, px, py = False, pts[-1][0], pts[-1][1]
        for nx, ny in pts:
            if ((ny > y) != (py > y)) and x < (px-nx)*(y-ny)/(py-ny)+nx:
                c = not c
            px, py = nx, ny
        return c

    rows = b''
    for y in range(size):
        rows += b'\x00'
        for x in range(size):
            px = x + .5; py = y + .5
            if inside(inner, px, py):
                rows += bytes(fc)
            elif inside(outer, px, py):
                rows += bytes(ink)
            else:
                rows += bytes(bg)

    def ck(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t+d) & 0xffffffff)

    return (b'\x89PNG\r\n\x1a\n' +
            ck(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0)) +
            ck(b'IDAT', zlib.compress(rows, 6)) +
            ck(b'IEND', b''))

for sz, name in [(180, "icon-180.png"), (192, "icon-192.png"), (512, "icon-512.png")]:
    data = make_icon(sz)
    open(f"docs/{name}", "wb").write(data)

# ── manifest.json ─────────────────────────────────────────────────────────────
manifest = {
    "name": "Memo",
    "short_name": "Memo",
    "description": "Hand-drawn memory card game",
    "start_url": "memory.html",
    "display": "standalone",
    "background_color": "#bcd1e3",
    "theme_color": "#bcd1e3",
    "orientation": "portrait",
    "icons": [
        {"src": "icon-192.png", "sizes": "192x192", "type": "image/png"},
        {"src": "icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"}
    ]
}
open("docs/manifest.json","w").write(json.dumps(manifest, indent=2))

# ── service worker ─────────────────────────────────────────────────────────────
from datetime import datetime
build_date = datetime.now().strftime("%Y%m%d%H%M%S")
sw = open("sw.js").read().replace("__BUILD_DATE__", build_date)
open("docs/sw.js","w").write(sw)
shutil.copy("firebase.js", "docs/firebase.js")

# Copy web assets into Xcode bundle
xcode_web = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../MEMO/MEMO/web")
os.makedirs(xcode_web, exist_ok=True)
shutil.copy("memory.html", os.path.join(xcode_web, "memory.html"))
shutil.copy("firebase.js", os.path.join(xcode_web, "firebase.js"))
