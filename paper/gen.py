import json,re,random
D=json.load(open("/tmp/svgs.json"))
TH={
 "light":dict(bg="#d3dbc3",ink="#4a3c4f",btn="#bccbef",btnInk="#4a3c4f",back="#bccbef",note="#fbf8ee",veil="rgba(211,219,195,.8)",warn="#c0584a",name="Ljust"),
 "dark":dict(bg="#2e2140",ink="#efe4d2",btn="#b9a8e8",btnInk="#2e2140",back="#ad9ce3",note="#3d2c54",veil="rgba(46,33,64,.82)",warn="#f2a493",name="Mörkt"),
}
LV={"easy":(8,4,78,104,12),"medium":(10,5,62,83,10),"hard":(12,6,51,68,8),"advanced":(15,6,51,68,8)}
def fixsw(s):
    def f(m):
        tag=m.group(0); sws=re.findall(r'stroke-width="[^"]*"',tag)
        if len(sws)>1:
            for x in sws[:-1]: tag=tag.replace(x,"",1)
        return re.sub(r'\s+',' ',tag)
    return re.sub(r'<[^>]+>',f,s)
def card(svg,w,h,rot,extra=""):
    svg=svg.replace('<svg viewBox="0 0 100 134">',f'<svg viewBox="0 0 100 134" width="{w}" height="{h}" style="flex-shrink:0;transform:rotate({rot}deg);{extra}">')
    return svg
BACK=fixsw(D["back"]); FR={k:fixsw(re.sub(r'<g class="icon"[^>]*>','<g>',v)) for k,v in D["fronts"].items()}
STAR=D["star"]
def sketch(color,bw=2): return f"border:{bw}px solid {color};border-radius:255px 15px 225px 15px / 15px 225px 15px 255px;"
SB=open("/home/ubuntu/repos/memory-demo/paper/statusbar.html").read()
def screen(theme,sc,idx):
    t=TH[theme]; lv=sc["level"]; pairs,cols,w,h,gap=LV[lv]; ink=t["ink"]
    rnd=random.Random(idx*7+(theme=="dark"))
    ops=[]
    # doodles
    for (x,y,k) in [(22,120,"s"),(352,96,"s"),(30,300,"d"),(368,262,"s"),(14,800,"s"),(350,700,"d"),(200,812,"s"),(90,770,"d")]:
        if k=="s": svg=f'<svg width="14" height="14" viewBox="0 0 26 26" style="position:absolute;left:{x}px;top:{y}px;opacity:.4"><path d="{STAR}" fill="none" stroke="{ink}" stroke-width="2" stroke-linejoin="round"/></svg>'
        else: svg=f'<svg width="6" height="6" viewBox="0 0 6 6" style="position:absolute;left:{x}px;top:{y}px;opacity:.35"><circle cx="3" cy="3" r="2.5" fill="{ink}"/></svg>'
        ops.append(dict(html=svg,target="AB"))
    ops.append(dict(html=SB.replace("white",ink),target="AB"))
    deco=D["deco"].replace('class="deco" ','').replace("currentColor",ink).replace('<svg viewBox','<svg width="250" height="88" style="position:absolute;left:58px;top:-6px" viewBox')
    deco=re.sub(r' id="\w+"','',deco)
    ops.append(dict(html=f'<div layer-name="Header" style="position:relative;display:flex;flex-direction:column;align-items:center;width:366px;padding-top:6px">{deco}<div style="font-family:Sacramento;font-size:62px;line-height:76px;color:{ink}">Memory</div><div style="font-family:\'Patrick Hand\';font-size:12px;letter-spacing:.32em;color:{ink};opacity:.8">HITTA ALLA PAR</div></div>',target="AB"))
    btns=""
    for L in ["easy","medium","hard","advanced"]:
        on=L==lv
        btns+=f'<div style="{sketch(ink)}padding:3px 11px;background:{t["btn"] if on else "transparent"};font-family:\'Gochi Hand\';font-size:16px;line-height:20px;color:{t["btnInk"] if on else ink}">{L.capitalize()}</div>'
    ico=(f'<svg width="22" height="22" viewBox="0 0 26 26"><path d="M16 3 A10 10 0 1 0 23 17 A8 8 0 0 1 16 3 Z" fill="#f4e3a0" stroke="{ink}" stroke-width="1.6" stroke-linejoin="round"/></svg>' if theme=="light" else
         f'<svg width="22" height="22" viewBox="0 0 26 26"><circle cx="13" cy="13" r="5.5" fill="#f4e3a0" stroke="{ink}" stroke-width="1.6"/>'+"".join(f'<path d="M13 4 v-2.5" transform="rotate({a} 13 13)" stroke="{ink}" stroke-width="1.6" stroke-linecap="round"/>' for a in range(0,360,45))+'</svg>')
    btns+=f'<div style="{sketch(ink)}width:38px;height:30px;display:flex;align-items:center;justify-content:center">{ico}</div>'
    ops.append(dict(html=f'<div layer-name="Nivåer" style="display:flex;gap:6px;align-items:center;padding-top:14px">{btns}</div>',target="AB"))
    mv=sc.get("moves","drag: 0"); warn=sc.get("warn",False); mc=t["warn"] if warn else ink
    tag=lambda txt,c: f'<div style="{sketch(c)}padding:2px 12px;font-family:\'Gochi Hand\';font-size:18px;line-height:22px;color:{c}">{txt}</div>'
    hud=tag(mv,mc)+tag("tid: "+sc.get("time","0:00"),ink)+f'<div style="{sketch(ink)}padding:2px 14px;background:{t["btn"]};font-family:\'Gochi Hand\';font-size:18px;line-height:22px;color:{t["btnInk"]}">nytt spel</div>'
    ops.append(dict(html=f'<div layer-name="HUD" style="display:flex;gap:8px;align-items:center;padding-top:12px">{hud}</div>',target="AB"))
    found=sc.get("found",0); ss=20 if pairs<=10 else 18
    stars="".join(f'<svg width="{ss}" height="{ss}" viewBox="0 0 26 26"><path d="{STAR}" fill="{"#f4e3a0" if i<found else "none"}" stroke="{ink}" stroke-width="1.8" stroke-linejoin="round"/></svg>' for i in range(pairs))
    ops.append(dict(html=f'<div layer-name="Stjärnor" style="display:flex;gap:3px;padding-top:10px;padding-bottom:16px">{stars}</div>',target="AB"))
    # deck
    keys=list(FR.keys()); rnd.shuffle(keys); keys=keys[:pairs]
    deck=keys+keys; rnd.shuffle(deck)
    openk=set(keys[:found]) if not sc.get("all") else set(keys)
    flipped=None
    if sc.get("flip"):
        flipped=next(i for i,k in enumerate(deck) if k not in openk)
    ops.append(dict(html=f'<div layer-name="Spelplan" style="display:flex;flex-direction:column;gap:{gap+2}px"></div>',target="AB",name="BOARD"))
    rows=len(deck)//cols
    for r in range(rows):
        cs=""
        for c in range(cols):
            i=r*cols+c; k=deck[i]; rot=round(rnd.uniform(-2,2),1)
            cs+=card(FR[k] if (k in openk or i==flipped) else BACK.replace('class="fill-back"',f'fill="{t["back"]}"'),w,h,rot)
        ops.append(dict(html=f'<div layer-name="Rad {r+1}" style="display:flex;gap:{gap}px">{cs}</div>',target="BOARD"))
    ov=sc.get("overlay")
    if ov:
        ops.append(dict(html=f'<div layer-name="Slöja" style="position:absolute;left:0;top:0;width:390px;height:844px;background:{t["veil"]}"></div>',target="AB"))
        if ov=="win":
            cols5=["#f4e3a0","#bccbef","#e9b2a8","#b4bca3","#8f96e3"]
            for j,(x,y,s,a) in enumerate([(40,250,18,-12),(318,232,22,15),(66,590,16,20),(300,610,20,-8),(180,200,14,0),(150,680,18,30),(342,520,14,10),(24,470,14,-20),(250,730,16,5),(110,150,12,12)]):
                ops.append(dict(html=f'<svg width="{s}" height="{s}" viewBox="0 0 26 26" style="position:absolute;left:{x}px;top:{y}px;transform:rotate({a}deg)"><path d="{STAR}" fill="{cols5[j%5]}" stroke="{"#4a3c4f"}" stroke-width="1.6" stroke-linejoin="round"/></svg>',target="AB"))
        title,txt,btn=("Hurra!",sc["wintxt"],"spela igen") if ov=="win" else ("Åh nej!",sc["losetxt"],"försök igen")
        ops.append(dict(html=f'<div layer-name="{"Vinstlapp" if ov=="win" else "Förlustlapp"}" style="position:absolute;left:36px;top:300px;width:318px;display:flex;flex-direction:column;align-items:center;gap:6px;padding:20px 24px 24px;background:{t["note"]};{sketch(ink)}transform:rotate(-1.5deg)"><div style="font-family:Sacramento;font-size:66px;line-height:80px;color:{ink}">{title}</div><div style="font-family:\'Gochi Hand\';font-size:19px;line-height:25px;color:{ink};text-align:center;width:250px">{txt}</div><div style="{sketch(ink)}padding:3px 16px;margin-top:0;background:{t["btn"]};font-family:\'Gochi Hand\';font-size:18px;line-height:22px;color:{t["btnInk"]}">{btn}</div></div>',target="AB"))
    return dict(name=f'{t["name"]} · {sc["label"]}',bg=t["bg"],left=idx*470,top=0 if theme=="light" else 1000,ops=ops)
SC=[
 dict(level="easy",label="Easy"),
 dict(level="easy",label="Easy – pågående",found=3,flip=True,moves="drag: 5",time="0:23"),
 dict(level="medium",label="Medium"),
 dict(level="hard",label="Hard"),
 dict(level="advanced",label="Advanced",moves="försök kvar: 26"),
 dict(level="advanced",label="Advanced – få försök kvar",found=4,moves="försök kvar: 3",warn=True,time="1:11"),
 dict(level="easy",label="Vinst",all=True,found=8,moves="drag: 14",time="0:48",overlay="win",wintxt="du hittade alla par på 14 drag och 0:48"),
 dict(level="advanced",label="Förlust",found=5,moves="försök kvar: 0",warn=True,time="1:35",overlay="lose",losetxt="försöken tog slut – du hittade 5 av 15 par"),
]
out=[screen(th,sc,i) for th in ["light","dark"] for i,sc in enumerate(SC)]
json.dump(out,open("/home/ubuntu/repos/memory-demo/paper/plan.json","w"))
print(len(out),[len(s["ops"]) for s in out],sum(len(json.dumps(s)) for s in out))
