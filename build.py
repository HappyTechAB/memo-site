import base64, json
fonts={k:base64.b64encode(open(f"fonts/{f}.ttf","rb").read()).decode() for k,f in [("__SACRAMENTO__","Sacramento"),("__PATRICK__","PatrickHand"),("__GOCHI__","GochiHand")]}
def fill(s):
    for k,v in fonts.items(): s=s.replace(k,v)
    return s
game=fill(open("memory.src.html").read()).replace("__QRLIB__",open("lib/qrcode.js").read())
open("memory.html","w").write(game)
ov=fill(open("overview.src.html").read()).replace("__GAME__",json.dumps(game).replace("</","<\\/"))
open("overview.html","w").write(ov)
import os
os.makedirs("site",exist_ok=True)
open("site/index.html","w").write(ov)
open("site/memory.html","w").write(game)
