import json,re
plan=json.load(open("plan.json"))
def ab(s):
    parts=[];board=[]
    for op in s["ops"]:
        if op["target"]=="BOARD": board.append(op["html"])
        elif op.get("name")=="BOARD": parts.append(("BOARD",op["html"]))
        else: parts.append((None,op["html"]))
    out=""
    for k,h in parts:
        out+=h.replace("></div>",">"+"".join(board)+"</div>",1) if k=="BOARD" else h
    return f'<div class="ab"><div class="nm">{s["name"]}</div><div class="frame" style="background:{s["bg"]}">{out}</div></div>'
css="""@font-face{font-family:Sacramento;src:url(../fonts/Sacramento.ttf)}@font-face{font-family:'Gochi Hand';src:url(../fonts/GochiHand.ttf)}@font-face{font-family:'Patrick Hand';src:url(../fonts/PatrickHand.ttf)}
body{margin:0;padding:40px;background:#e8e6e1;font-family:system-ui}*{box-sizing:border-box}.row{display:flex;gap:80px;margin-bottom:60px}
.nm{font-size:13px;color:#555;margin-bottom:8px}.frame{width:390px;height:844px;position:relative;overflow:hidden;display:flex;flex-direction:column;align-items:center}"""
rows="".join('<div class="row">'+"".join(ab(s) for s in plan[i:i+8])+'</div>' for i in (0,8))
open("board.html","w").write(f"<!doctype html><meta charset=utf-8><style>{css}</style>{rows}")
