import sys
from playwright.sync_api import sync_playwright
MOTIF=sys.argv[1] if len(sys.argv)>1 else 'star'
OUT=sys.argv[2] if len(sys.argv)>2 else 'icon.png'
JS=r'''
(motif)=>{
const BLUE="#bcd1e3", RED="#651a41", CARD="#fbf8ee";
const sw=(k)=>k; 
// card back art in card units (100x134)
const backDeco=`<path d="M14 14 Q50 11 86 14 Q89 67 86 120 Q50 123 14 120 Q11 67 14 14Z" fill="none" stroke="${BLUE}" stroke-width="1.3" stroke-dasharray="2 5" stroke-linecap="round"/>
 <g fill="none" stroke="${BLUE}" stroke-width="1.6" stroke-linecap="round"><path d="M22 82 Q50 52 82 60"/><path d="M24 90 Q52 62 84 70"/><path d="M28 98 Q56 72 84 80"/></g>
 <path d="${star(50,58,15,6.5,8)}" fill="${C.yellow}" stroke="${BLUE}" stroke-width="2.2" stroke-linejoin="round"/>
 <g>${sp(28,36,5).replaceAll(INK,BLUE)}${sp(76,104,4).replaceAll(INK,BLUE)}${dot(72,30,1.6).replaceAll(INK,BLUE)}${dot(30,108,1.6).replaceAll(INK,BLUE)}${dot(80,44,1.2).replaceAll(INK,BLUE)}</g>`;
const card=(fill,stroke,inner)=>`<path d="${BORDER}" fill="${fill}" stroke="${stroke}" stroke-width="2.4" stroke-linejoin="round"/>
 <path d="${BORDER2}" fill="none" stroke="${stroke}" stroke-width="1.1" opacity=".55" stroke-linecap="round"/>${inner}`;
const icon=(ICONS[motif]||MORE_ICONS[motif]);
const front=`<g transform="translate(0 17)">${icon}</g>`;
// background doodles
let d="";const pts=[[120,140,18],[880,120,14],[90,860,12],[900,880,20],[820,470,9],[180,520,8],[520,90,10],[500,940,9]];
for(const [x,y,s] of pts){d+=`<path d="${star(x,y,s,s*.42)}" fill="none" stroke="${RED}" stroke-width="5" stroke-linejoin="round" opacity=".32"/>`;}
for(const [x,y] of [[250,90],[760,930],[60,420],[950,330],[330,960],[960,640]]) d+=`<circle cx="${x}" cy="${y}" r="6" fill="${RED}" opacity=".3"/>`;
return `<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
<defs><filter id="wb" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".006" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="9"/></filter>
<radialGradient id="g" cx=".5" cy=".42" r=".75"><stop offset="0" stop-color="#d3e2ee"/><stop offset="1" stop-color="${BLUE}"/></radialGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="10" dy="16" stdDeviation="14" flood-color="#651a41" flood-opacity=".28"/></filter></defs>
<rect width="1024" height="1024" fill="url(#g)"/>${d}
<g filter="url(#sh)"><g filter="url(#wb)" transform="translate(105 180) rotate(-11 220 295) scale(4.4)">${card(RED,RED,backDeco)}</g></g>
<g filter="url(#sh)"><g filter="url(#wb)" transform="translate(475 160) rotate(9 220 295) scale(4.4)">${card(CARD,RED,front)}</g></g>
</svg>`;}
'''
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1024,'height':1024})
    pg.goto('file:///home/claude/memo-code/memory.html'); pg.wait_for_timeout(600)
    svg=pg.evaluate(JS,MOTIF); open(OUT.replace('.png','.svg'),'w').write(svg)
    pg.set_content('<html><body style="margin:0">'+svg+'</body></html>'); pg.wait_for_timeout(400)
    pg.screenshot(path=OUT,clip={'x':0,'y':0,'width':1024,'height':1024}); b.close()
print(OUT)
