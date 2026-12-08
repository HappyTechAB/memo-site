# Firebase Nätverksmultiplayer – Implementationsplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ersätt pass-and-play med riktig nätverksmultiplayer via Firebase Realtime Database, med deep linking via Universal Links och custom URL scheme.

**Architecture:** Firebase är enda källan till sanning under ett nätverksspel. Alla enheter lyssnar via `FB.listenRoom()` och renderar utifrån vad de ser — ingen lokal state-mutation sker under spelet. Solo-läget rörs inte. Deep linking via `memo://join/CODE` (QR) och `https://memo-d8bbf.web.app/join/CODE` (SMS/Universal Link).

**Tech Stack:** Firebase Realtime Database (SDK v8 compat), Firebase Hosting, SwiftUI `.onOpenURL` + `.onContinueUserActivity`, WKWebView `evaluateJavaScript`, NotificationCenter.

---

## Filer som skapas / ändras

| Fil | Vad |
|-----|-----|
| `memory-demo/hosting/firebase.json` | Firebase Hosting-konfiguration |
| `memory-demo/hosting/.firebaserc` | Firebase projekt-alias |
| `memory-demo/hosting/public/.well-known/apple-app-site-association` | AASA-fil för Universal Links |
| `memory-demo/hosting/public/join/index.html` | Redirect-sida om appen saknas |
| `MEMO/MEMO/MEMO.entitlements` | Associated Domains för Universal Links |
| `MEMO/MEMO/MEMOApp.swift` | URL-scheme + Universal Link-hantering |
| `MEMO/MEMO/WebView.swift` | NotificationCenter-observer + `evaluateJavaScript` |
| `memory-demo/memory.src.html` | Firebase SDK-laddning, lobby, deal(), flip(), renderFromFirebase() |

---

# PLAN A: Deep Linking

---

### Task 1: Firebase Hosting — AASA-fil + redirect-sida

**Files:**
- Create: `memory-demo/hosting/firebase.json`
- Create: `memory-demo/hosting/.firebaserc`
- Create: `memory-demo/hosting/public/.well-known/apple-app-site-association`
- Create: `memory-demo/hosting/public/join/index.html`

- [ ] **Step 1: Installera Firebase CLI om det saknas**

```bash
npm install -g firebase-tools
firebase --version  # förväntat: 13.x.x eller senare
```

- [ ] **Step 2: Logga in på Firebase**

```bash
firebase login
# Öppnar webbläsare — logga in med det Google-konto som äger memo-d8bbf
```

- [ ] **Step 3: Skapa hosting/-katalogen och firebase.json**

```bash
mkdir -p /Users/Matilda_1/memo-projekt48/memory-demo/hosting/public/.well-known
mkdir -p /Users/Matilda_1/memo-projekt48/memory-demo/hosting/public/join
```

Skapa `memory-demo/hosting/firebase.json`:
```json
{
  "hosting": {
    "public": "public",
    "ignore": ["firebase.json", "**/.*"],
    "headers": [
      {
        "source": "/.well-known/apple-app-site-association",
        "headers": [
          { "key": "Content-Type", "value": "application/json" }
        ]
      }
    ],
    "rewrites": [
      { "source": "/join/**", "destination": "/join/index.html" }
    ]
  }
}
```

- [ ] **Step 4: Skapa .firebaserc**

Skapa `memory-demo/hosting/.firebaserc`:
```json
{
  "projects": {
    "default": "memo-d8bbf"
  }
}
```

- [ ] **Step 5: Skapa AASA-filen**

Skapa `memory-demo/hosting/public/.well-known/apple-app-site-association`:
```json
{
  "applinks": {
    "apps": [],
    "details": [
      {
        "appID": "49TVLF9F7Z.HappyTechAB.MEMO",
        "paths": ["/join/*"]
      }
    ]
  }
}
```

- [ ] **Step 6: Skapa redirect-sidan**

Skapa `memory-demo/hosting/public/join/index.html`:
```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Join Memo</title>
  <style>
    body { font-family: -apple-system, sans-serif; text-align: center;
           padding: 60px 24px; background: #bcd1e3; color: #651a41; }
    h2 { font-size: 1.6rem; margin-bottom: 12px; }
    a { color: #651a41; font-weight: bold; }
  </style>
  <script>
    const parts = location.pathname.split('/');
    const code = parts[parts.length - 1];
    if (code && code.length === 4) {
      window.location = 'memo://join/' + code;
    }
    setTimeout(function() {
      // Replace APPSTORE_ID when app is live on App Store
      window.location = 'https://apps.apple.com/app/idAPPSTORE_ID';
    }, 1500);
  </script>
</head>
<body>
  <h2>Opening Memo…</h2>
  <p>If Memo doesn't open automatically,<br>
  <a href="https://apps.apple.com/app/idAPPSTORE_ID">download it on the App Store</a>.</p>
</body>
</html>
```

- [ ] **Step 7: Deploya till Firebase Hosting**

```bash
cd /Users/Matilda_1/memo-projekt48/memory-demo/hosting
firebase deploy --only hosting
```

Förväntat output:
```
✔  Deploy complete!
Hosting URL: https://memo-d8bbf.web.app
```

- [ ] **Step 8: Verifiera AASA-filen**

```bash
curl -s https://memo-d8bbf.web.app/.well-known/apple-app-site-association
```

Förväntat: JSON med `49TVLF9F7Z.HappyTechAB.MEMO`.

- [ ] **Step 9: Commit**

```bash
cd /Users/Matilda_1/memo-projekt48/memory-demo
git add hosting/
git commit -m "feat: Firebase Hosting AASA + join redirect page"
```

---

### Task 2: iOS — URL-scheme (memo://)

**Files:**
- Modify: `MEMO/MEMO.xcodeproj` (via Xcode GUI)

> OBS: detta görs i Xcode, inte genom att editera filer direkt.

- [ ] **Step 1: Öppna MEMO.xcodeproj i Xcode**

```
open /Users/Matilda_1/memo-projekt48/MEMO/MEMO.xcodeproj
```

- [ ] **Step 2: Lägg till URL-scheme i target-inställningarna**

1. Klicka på `MEMO`-projektet i Project Navigator (vänster panel)
2. Välj `MEMO`-target under **TARGETS**
3. Klicka på fliken **Info**
4. Scrolla ner till **URL Types**
5. Klicka **+**
6. Fyll i:
   - **Identifier:** `HappyTechAB.MEMO`
   - **URL Schemes:** `memo`
   - **Role:** Editor

- [ ] **Step 3: Verifiera**

Bygg appen (⌘B). Öppna Terminal och kör:
```bash
xcrun simctl openurl booted "memo://join/TEST"
```
Förväntat: Simulatorn öppnar Memo-appen (inget händer i JS ännu — det kommer i Task 4).

---

### Task 3: iOS — Universal Links (Associated Domains)

**Files:**
- Create: `MEMO/MEMO/MEMO.entitlements` (via Xcode GUI)
- Modify: `MEMO/MEMO.xcodeproj` (via Xcode GUI)

- [ ] **Step 1: Aktivera Associated Domains i Xcode**

1. Välj `MEMO`-target → fliken **Signing & Capabilities**
2. Klicka **+ Capability**
3. Sök efter och lägg till **Associated Domains**
4. Under Associated Domains, klicka **+** och lägg till:
   ```
   applinks:memo-d8bbf.web.app
   ```

Xcode skapar automatiskt `MEMO.entitlements` med rätt innehåll:
```xml
<key>com.apple.developer.associated-domains</key>
<array>
    <string>applinks:memo-d8bbf.web.app</string>
</array>
```

- [ ] **Step 2: Verifiera entitlements-filen**

```bash
cat /Users/Matilda_1/memo-projekt48/MEMO/MEMO/MEMO.entitlements
```

Förväntat: innehåller `applinks:memo-d8bbf.web.app`.

- [ ] **Step 3: Commit**

```bash
cd /Users/Matilda_1/memo-projekt48
git add MEMO/MEMO/MEMO.entitlements MEMO/MEMO.xcodeproj/
git commit -m "feat: iOS Associated Domains + URL scheme for deep linking"
```

---

### Task 4: Swift länkhantering + JS-handler

**Files:**
- Modify: `MEMO/MEMO/MEMOApp.swift`
- Modify: `MEMO/MEMO/WebView.swift`
- Modify: `memory-demo/memory.src.html`

- [ ] **Step 1: Uppdatera MEMOApp.swift**

Ersätt hela innehållet i `MEMO/MEMO/MEMOApp.swift`:

```swift
//
//  MEMOApp.swift
//  MEMO
//
import SwiftUI
import CoreGraphics
#if canImport(UIKit)
import UIKit
#endif

extension Notification.Name {
    static let memoJoinRoom = Notification.Name("MemoJoinRoom")
}

@main
struct MEMOApp: App {
    init() {
        #if canImport(UIKit)
        let space = CGColorSpace(name: CGColorSpace.sRGB)!
        let bgCG = CGColor(colorSpace: space,
                           components: [0x9e/255.0, 0xa7/255.0, 0xb2/255.0, 1.0])!
        UIWindow.appearance().backgroundColor = UIColor(cgColor: bgCG)
        #endif
    }

    var body: some Scene {
        WindowGroup {
            ContentView()
                .background(Color(.sRGB,
                    red: 0x9e/255.0, green: 0xa7/255.0,
                    blue: 0xb2/255.0, opacity: 1.0))
                .onOpenURL { url in
                    // Handles memo://join/7KQ2
                    guard url.scheme == "memo",
                          url.host == "join",
                          !url.lastPathComponent.isEmpty,
                          url.lastPathComponent != "/"
                    else { return }
                    NotificationCenter.default.post(
                        name: .memoJoinRoom,
                        object: url.lastPathComponent
                    )
                }
                .onContinueUserActivity(NSUserActivityTypeBrowsingWeb) { activity in
                    // Handles Universal Link https://memo-d8bbf.web.app/join/7KQ2
                    guard let url = activity.webpageURL,
                          url.host == "memo-d8bbf.web.app",
                          url.pathComponents.count == 3,
                          url.pathComponents[1] == "join"
                    else { return }
                    NotificationCenter.default.post(
                        name: .memoJoinRoom,
                        object: url.pathComponents[2]
                    )
                }
        }
    }
}
```

- [ ] **Step 2: Uppdatera NavDelegate i WebView.swift — lägg till NotificationCenter-observer**

Hitta `class NavDelegate: NSObject, WKNavigationDelegate {` i `MEMO/MEMO/WebView.swift` (rad 27).

Ersätt hela `NavDelegate`-klassen (rad 27–44) med:

```swift
class NavDelegate: NSObject, WKNavigationDelegate {
    weak var webView: WKWebView?
    private var joinObserver: NSObjectProtocol?

    override init() {
        super.init()
        joinObserver = NotificationCenter.default.addObserver(
            forName: .memoJoinRoom, object: nil, queue: .main
        ) { [weak self] note in
            guard let code = note.object as? String,
                  let wv = self?.webView else { return }
            // Sanitera koden — bara bokstäver och siffror tillåts
            let safe = String(code.unicodeScalars.filter {
                CharacterSet.alphanumerics.contains($0)
            })
            wv.evaluateJavaScript(
                "window.handleJoinCode && window.handleJoinCode('\(safe)')"
            ) { _, _ in }
        }
    }

    deinit {
        if let o = joinObserver { NotificationCenter.default.removeObserver(o) }
    }

    func webView(_ webView: WKWebView,
                 didFailProvisionalNavigation navigation: WKNavigation!,
                 withError error: Error) {
        print("[WebView] provisional navigation failed: \(error)")
    }
    func webView(_ webView: WKWebView,
                 didFail navigation: WKNavigation!,
                 withError error: Error) {
        print("[WebView] navigation failed: \(error)")
    }
    func webView(_ webView: WKWebView, didFinish navigation: WKNavigation!) {
        print("[WebView] finished loading: \(webView.url?.absoluteString ?? "nil")")
        #if canImport(UIKit)
        webView.scrollView.minimumZoomScale = 1.0
        webView.scrollView.maximumZoomScale = 1.0
        webView.scrollView.zoomScale = 1.0
        webView.scrollView.showsHorizontalScrollIndicator = false
        webView.scrollView.showsVerticalScrollIndicator = false
        #endif
    }
}
```

- [ ] **Step 3: Koppla webView-referensen i buildWebView**

I `buildWebView` i `WebView.swift`, efter raden `webView.navigationDelegate = delegate` (rad ~176), lägg till:

```swift
    delegate.webView = webView
```

Så att det ser ut:
```swift
    let webView = WKWebView(frame: .zero, configuration: config)
    webView.navigationDelegate = delegate
    delegate.webView = webView  // ← ny rad
```

- [ ] **Step 4: Lägg till handleJoinCode i memory.src.html**

Hitta raden `let pendingJoinCode = null;` — om den inte finns, lägg till följande precis efter `let lobby={...}` (runt rad 770 i `memory.src.html`):

```javascript
let pendingJoinCode = null;

window.handleJoinCode = function(code) {
  pendingJoinCode = code;
  if (!profile) {
    openOnboard('join');           // onboarding first, then join
  } else {
    fbJoinWithCode(code);          // skip onboarding, join directly
  }
};
```

`fbJoinWithCode` implementeras i Task 8 (Plan B). För nu räcker det att `handleJoinCode` lagrar koden.

- [ ] **Step 5: Bygg och testa URL-scheme**

```bash
cd /Users/Matilda_1/memo-projekt48/memory-demo
python3 build.py && cp memory.html ../MEMO/MEMO/web/memory.html
```

Bygg appen i Xcode (⌘B → ⌘R på simulator). Öppna Terminal:
```bash
xcrun simctl openurl booted "memo://join/AB12"
```

Förväntat: appen öppnas, konsolen i Xcode visar ingen JS-error (handleJoinCode är definierad).

- [ ] **Step 6: Commit**

```bash
cd /Users/Matilda_1/memo-projekt48
git add MEMO/MEMO/MEMOApp.swift MEMO/MEMO/WebView.swift memory-demo/memory.src.html memory-demo/memory.html
git commit -m "feat: deep link handling — URL scheme + Universal Links → postMessage to WebView"
```

---

# PLAN B: Firebase Multiplayer (HTML)

---

### Task 5: Lazy Firebase SDK-laddning

**Files:**
- Modify: `memory-demo/memory.src.html`

Firebase SDK laddas dynamiskt när spelaren väljer Multiplayer — inte vid sidladdning. Solo-läget påverkas inte alls om internet saknas.

- [ ] **Step 1: Lägg till loadFirebase()-funktionen**

Precis efter `let pendingJoinCode = null;` i `memory.src.html`, lägg till:

```javascript
let fbSdkLoaded = false;
function loadFirebase() {
  return new Promise((resolve, reject) => {
    if (fbSdkLoaded) { resolve(); return; }
    function loadScript(src, cb) {
      const s = document.createElement('script');
      s.src = src; s.onload = cb; s.onerror = () => reject(new Error('SDK load failed'));
      document.head.appendChild(s);
    }
    loadScript('https://www.gstatic.com/firebasejs/8.10.1/firebase-app.js', () => {
      loadScript('https://www.gstatic.com/firebasejs/8.10.1/firebase-database.js', () => {
        loadScript('firebase.js', () => { fbSdkLoaded = true; resolve(); });
      });
    });
  });
}
```

- [ ] **Step 2: Gör Multiplayer-knappen async**

Hitta rad ~767:
```javascript
$("homeMp").onclick=()=>{lobby={n:0,mode:null,players:[profile],code:newCode(),host:true};openMp(1)};
```

Ersätt med:
```javascript
$("homeMp").onclick=async()=>{
  try { await loadFirebase(); }
  catch(e){ toast("Multiplayer requires internet."); return; }
  lobby={n:0,mode:null,players:[profile],host:true};
  openMp(1);
};
```

- [ ] **Step 3: Bygg och verifiera att solo fortfarande funkar utan internet**

```bash
python3 build.py && cp memory.html ../MEMO/MEMO/web/memory.html
```

Testa i Xcode-simulatorn: stäng av WiFi/3G → spela solo → fungerar. Klicka Multiplayer → ser "Multiplayer requires internet."

- [ ] **Step 4: Commit**

```bash
git add memory-demo/memory.src.html memory-demo/memory.html
git commit -m "feat: lazy-load Firebase SDK on multiplayer entry"
```

---

### Task 6: fbMode-variabler + deal() med iconOrder

**Files:**
- Modify: `memory-demo/memory.src.html`

- [ ] **Step 1: Lägg till Firebase-state-variabler**

Precis efter `let fbSdkLoaded = false;`, lägg till:

```javascript
let fbMode = false;          // true when playing networked multiplayer
let fbCode = null;           // current room code
let myPlayerIndex = -1;      // which player slot am I?
let fbRoom = null;           // last received room snapshot
let unsubscribeRoom = null;  // call to stop listenRoom
```

- [ ] **Step 2: Uppdatera deal() med optional iconOrder-parameter**

Hitta `function deal(lv){` (rad ~869). Ersätt hela funktionens första del:

```javascript
function deal(lv, iconOrder){
  level=lv;cfg=mp?{...LEVELS[lv],pairs:MP_PAIRS[lv]}:LEVELS[lv];
  board.innerHTML="";first=null;lock=false;moves=pairs=seconds=0;clearInterval(timer);timer=null;
  $("win").classList.remove("show");$("gLevel").textContent=cfg.name;$("tbTitle").textContent=cfg.name;wrap.style.paddingBottom=(mp?4:cfg.pad)+"px";
  const ordered = iconOrder || (()=>{
    const keys=shuffle(Object.keys(ICONS)).slice(0,cfg.pairs);
    return shuffle([...keys,...keys]);
  })();
  ordered.forEach((k,i)=>{
    const c=document.createElement("div");c.className="card";c.dataset.k=k;c.dataset.idx=i;
    c.style.setProperty("--tilt",(Math.random()*4-2).toFixed(1)+"deg");
    c.innerHTML=`<div class="inner"><div class="face back">${backSVG()}</div><div class="face front">${frontSVG(k)}</div></div>`;
    if(!INIT){c.style.opacity=0;setTimeout(()=>{c.style.transition="opacity .4s, transform .3s";c.style.opacity=1},i*30)}
    c.addEventListener("click",()=>flip(c));board.appendChild(c);
  });
}
```

Ändringen vs original: parametern `iconOrder`, variabeln `ordered` istället för inline shuffle, `c.dataset.idx=i`.

- [ ] **Step 3: Verifiera att solo och lokal MP fortfarande funkar**

```bash
python3 build.py && cp memory.html ../MEMO/MEMO/web/memory.html
```

Spela solo easy i simulatorn — korten ska fortfarande shufflas korrekt.

- [ ] **Step 4: Commit**

```bash
git add memory-demo/memory.src.html memory-demo/memory.html
git commit -m "feat: fbMode variables + deal(lv, iconOrder?) for Firebase sync"
```

---

### Task 7: Host lobby — createRoom + joinUrl + listenRoom

**Files:**
- Modify: `memory-demo/memory.src.html`

- [ ] **Step 1: Ersätt newCode() med FB.createRoom() i setupNext**

Hitta `const setupNext=()=>{...}` (rad ~791). Ändra så att steget till lobby skapar rummet i Firebase:

```javascript
const setupNext=async()=>{
  renderSetup();
  if(!lobby.n||!lobby.mode)return;
  if(lobby.fbCreating)return;        // prevent double-tap
  lobby.fbCreating=true;
  try{
    const code=await FB.createRoom(profile,lobby.n,lobby.mode);
    lobby.code=code;
    fbCode=code;myPlayerIndex=0;fbMode=true;
    if(unsubscribeRoom)unsubscribeRoom();
    unsubscribeRoom=FB.listenRoom(code,renderLobbyFromFirebase);
    FB.registerDisconnect(code,0);
    setTimeout(()=>openMp(3),350);
  }catch(e){toast("Could not create room. Check your connection.");lobby.fbCreating=false;}
};
```

- [ ] **Step 2: Uppdatera joinUrl() för att använda Firebase Hosting**

Hitta `function joinUrl(){` (rad ~772). Ersätt:

```javascript
function joinUrl(){
  return `https://memo-d8bbf.web.app/join/${lobby.code}`;
}
```

- [ ] **Step 3: Lägg till renderLobbyFromFirebase()**

Precis efter `function renderLobby(){...}`, lägg till:

```javascript
function renderLobbyFromFirebase(room){
  if(!room)return;
  fbRoom=room;
  lobby.players=room.players;
  lobby.n=room.n;
  lobby.mode=room.mode;
  renderLobby();
  if(room.status==='playing'){
    // Host started — this fires for guests after startGame
    const iconOrder=room.cards.map(c=>c.icon);
    startMpFromFirebase(room.players,room.mode,iconOrder);
  }
}
```

- [ ] **Step 4: Rensa rum när host lämnar lobby**

Hitta back-knappens callback i `openMp` (runt rad 780):
```javascript
const back=setup?backBtn("menu",goHome):backBtn("back",()=>openMp(1));
```

Ersätt med:
```javascript
const back=setup?backBtn("menu",goHome):backBtn("back",()=>{
  if(fbMode&&fbCode&&myPlayerIndex===0){
    FB.writeGameOver(fbCode,[]).catch(()=>{});
  }
  stopFbRoom();
  openMp(1);
});
```

Lägg till `stopFbRoom()`-hjälpfunktion precis efter `fbRoom`-variablerna:
```javascript
function stopFbRoom(){
  if(unsubscribeRoom){unsubscribeRoom();unsubscribeRoom=null;}
  fbMode=false;fbCode=null;myPlayerIndex=-1;fbRoom=null;
}
```

- [ ] **Step 5: Bygg och testa host-flödet**

```bash
python3 build.py && cp memory.html ../MEMO/MEMO/web/memory.html
```

I Xcode-simulatorn: tryck Multiplayer → välj 2 spelare + medium → lobby visas med QR-kod som pekar på `https://memo-d8bbf.web.app/join/XXXX`. Öppna länken i datorns webbläsare — Firebase-konsolen (`console.firebase.google.com` → Realtime Database) ska visa ett nytt rum.

- [ ] **Step 6: Commit**

```bash
git add memory-demo/memory.src.html memory-demo/memory.html
git commit -m "feat: host creates Firebase room + listenRoom in lobby"
```

---

### Task 8: Gäst join — handleJoinCode + fbJoinWithCode

**Files:**
- Modify: `memory-demo/memory.src.html`

- [ ] **Step 1: Implementera fbJoinWithCode()**

Precis efter `window.handleJoinCode = function(code){...}`, lägg till:

```javascript
async function fbJoinWithCode(code){
  try{ await loadFirebase(); }
  catch(e){ toast("Multiplayer requires internet."); return; }
  try{
    const {playerIndex,room}=await FB.joinRoom(code,profile);
    fbCode=code;myPlayerIndex=playerIndex;fbMode=true;
    lobby={n:room.n,mode:room.mode,players:room.players,code,host:false};
    if(unsubscribeRoom)unsubscribeRoom();
    unsubscribeRoom=FB.listenRoom(code,renderLobbyFromFirebase);
    FB.registerDisconnect(code,playerIndex);
    openMp(3);
  }catch(e){
    toast(e.message||"Could not join room.");
  }
}
```

- [ ] **Step 2: Koppla fbJoinWithCode till handleJoinCode**

`handleJoinCode` kallar redan `fbJoinWithCode(code)` (implementerades i Task 4, Step 4). Verifiera att koden ser ut så här:

```javascript
window.handleJoinCode = function(code) {
  pendingJoinCode = code;
  if (!profile) {
    openOnboard('join');
  } else {
    fbJoinWithCode(code);
  }
};
```

- [ ] **Step 3: Koppla fbJoinWithCode efter onboarding i join-läge**

Hitta `if(obMode==="join")openJoined();` (rad ~754). Ersätt med:

```javascript
if(obMode==="join"){
  if(pendingJoinCode){ fbJoinWithCode(pendingJoinCode); pendingJoinCode=null; }
  else openJoined();  // fallback for URL-param join (web version)
}
```

- [ ] **Step 4: Bygg och testa gäst-flödet**

```bash
python3 build.py && cp memory.html ../MEMO/MEMO/web/memory.html
```

Testa med två simulatorer (eller simulator + enhet):
1. Enhet A startar rum → ser lobby med kod t.ex. `AB12`
2. Öppna Terminal: `xcrun simctl openurl booted "memo://join/AB12"` på enhet B
3. Enhet B ser lobby med "Waiting for host to start…"
4. Firebase-konsolen ska visa 2 spelare i rummet.

- [ ] **Step 5: Commit**

```bash
git add memory-demo/memory.src.html memory-demo/memory.html
git commit -m "feat: guest joins Firebase room via deep link or manual code"
```

---

### Task 9: Host startar spelet — FB.startGame()

**Files:**
- Modify: `memory-demo/memory.src.html`

- [ ] **Step 1: Lägg till startMpFromFirebase()**

Precis efter `function startMp(players,mode){...}`, lägg till:

```javascript
function startMpFromFirebase(players,mode,iconOrder){
  mp={mode,cur:0,max:(mode==="hard"?MP_TRIES:MP_TRIES_MED)[players.length],
      players:players.map(p=>({...p,pairs:0,used:0,out:false}))};
  show("game");$("s-game").classList.add("mp");$("s-game").classList.toggle("mp-hard",mode==="hard");
  deal(mode,iconOrder);renderPlayers();requestAnimationFrame(fit);
  if(!INIT)setTimeout(()=>showTurn(0),400);
  // Switch listener from lobby to game
  if(unsubscribeRoom)unsubscribeRoom();
  unsubscribeRoom=FB.listenRoom(fbCode,renderFromFirebase);
}
```

- [ ] **Step 2: Ersätt mpStart-onclick med async version**

Hitta `$("mpStart").onclick=()=>startMp(lobby.players,lobby.mode);` (rad ~827). Ersätt med:

```javascript
$("mpStart").onclick=async()=>{
  if(!fbMode){startMp(lobby.players,lobby.mode);return;}  // local fallback
  const pairs=MP_PAIRS[lobby.mode];
  const keys=shuffle(Object.keys(ICONS)).slice(0,pairs);
  const iconOrder=shuffle([...keys,...keys]);
  try{
    await FB.startGame(fbCode,iconOrder);
    // renderLobbyFromFirebase will fire with status=playing and trigger startMpFromFirebase
  }catch(e){ toast("Could not start game."); }
};
```

- [ ] **Step 3: Bygg och testa spelstart**

```bash
python3 build.py && cp memory.html ../MEMO/MEMO/web/memory.html
```

Host trycker Start → spelet startar på host-enhet. Gäst ska OCKSÅ se spelet starta (via `renderLobbyFromFirebase` → `startMpFromFirebase`). Kortsordningen ska vara identisk på båda enheterna.

- [ ] **Step 4: Commit**

```bash
git add memory-demo/memory.src.html memory-demo/memory.html
git commit -m "feat: host starts Firebase game — synced card order to all players"
```

---

### Task 10: renderFromFirebase() — synka speltillstånd

**Files:**
- Modify: `memory-demo/memory.src.html`

- [ ] **Step 1: Implementera renderFromFirebase()**

Precis efter `function stopFbRoom(){...}`, lägg till hela funktionen:

```javascript
function renderFromFirebase(room){
  if(!room||!mp)return;
  const prevTurn=fbRoom?fbRoom.turn:-1;
  fbRoom=room;

  // Sync mp players from Firebase
  mp.players=room.players;
  mp.cur=room.turn;

  // Sync card visual state
  const cards=[...board.querySelectorAll(".card")];
  cards.forEach((card,i)=>{
    const fc=room.cards[i];
    if(!fc)return;
    if(fc.matched&&!card.classList.contains("matched")){
      card.classList.add("flipped","matched");
    } else if(room.flipped.includes(i)&&!card.classList.contains("flipped")&&!fc.matched){
      card.classList.add("flipped");
    } else if(!room.flipped.includes(i)&&!fc.matched&&card.classList.contains("flipped")&&card.classList.contains("wrong")){
      card.classList.remove("flipped","wrong");
    }
  });

  // Update players HUD
  renderPlayers();

  // Show turn popup when turn changes
  if(prevTurn!==-1&&prevTurn!==room.turn){
    showTurn(room.turn);
  }

  // Handle game over
  if(room.status==="done"){
    setTimeout(finishMp,900);
    return;
  }

  // Update HUD from Firebase state
  pairs=room.cards.filter(c=>c.matched).length/2;
  updateHud();

  // Trigger match/miss logic when it's MY turn and 2 cards are flipped
  if(room.flipped.length===2&&room.turn===myPlayerIndex&&!lock){
    lock=true;
    const [i1,i2]=room.flipped;
    const c1=cards[i1],c2=cards[i2];
    const isMatch=room.cards[i1].icon===room.cards[i2].icon;
    if(isMatch){
      setTimeout(async()=>{
        // P.used++ BEFORE writeMatch (writeMatch reads P.used to store it)
        // P.pairs++ NOT here — writeMatch does it internally
        const P=mp.players[mp.cur];P.used++;
        [c1,c2].forEach(c=>{c.classList.add("matched");burst(c)});
        yay(c2);
        await FB.writeMatch(fbCode,[i1,i2],mp);
        lock=false;
      },350);
    }else{
      setTimeout(()=>{[c1,c2].forEach(c=>c.classList.add("wrong"))},700);
      setTimeout(async()=>{
        // Remove visual state BEFORE write so listener re-render finds clean state
        [c1,c2].forEach(c=>c.classList.remove("flipped","wrong"));
        const P=mp.players[mp.cur];P.used++;
        const outNow=!!(mp.max&&P.used>=mp.max);
        if(outNow)P.out=true;
        await FB.writeMiss(fbCode,[i1,i2],mp,outNow);
        lock=false;
      },1250);
    }
  }
}
```

- [ ] **Step 2: Bygg och testa rendering**

```bash
python3 build.py && cp memory.html ../MEMO/MEMO/web/memory.html
```

Starta ett spel med två enheter. Enhet A vänder ett kort → enhet B ska se kortet vändas (via Firebase). Enhet B vänder ett kort → enhet A ska se det.

- [ ] **Step 3: Commit**

```bash
git add memory-demo/memory.src.html memory-demo/memory.html
git commit -m "feat: renderFromFirebase — syncs card flips, players, turn and game-over"
```

---

### Task 11: flip() i Firebase-läge

**Files:**
- Modify: `memory-demo/memory.src.html`

- [ ] **Step 1: Uppdatera flip() med fbMode-check**

Hitta `function flip(card){` (rad ~919). Lägg till fbMode-grenen precis efter den inledande guard:

```javascript
function flip(card){
  if(lock||card===first||card.classList.contains("matched")||card.classList.contains("flipped"))return;

  // Firebase multiplayer: only current player can flip, writes to Firebase
  if(fbMode){
    if(mp.cur!==myPlayerIndex)return;  // not my turn
    const idx=parseInt(card.dataset.idx);
    FB.writeFlip(fbCode,idx).catch(()=>toast("Connection error."));
    return;  // renderFromFirebase handles the visual update
  }

  // Local (solo or pass-and-play) — unchanged below this line
  if(!timer)timer=setInterval(()=>{seconds++;updateHud()},1000);
  card.classList.add("flipped");
  if(!first){first=card;return}
  moves++;const a=first,b=card;first=null;
  // ... (rest of existing flip code unchanged)
```

- [ ] **Step 2: Bygg och testa tur-hantering**

```bash
python3 build.py && cp memory.html ../MEMO/MEMO/web/memory.html
```

Testa med två enheter:
- Det är enhet A:s tur → enhet B trycker på ett kort → ingenting händer (rätt beteende)
- Enhet A trycker kort 1 → båda enheter ser kortet vändas
- Enhet A trycker kort 2 → matchar → båda ser match-animering; enhet A:s tur fortsätter
- Enhet A trycker fel kort 2 → miss → korten vänds tillbaka → enhet B:s tur

- [ ] **Step 3: Commit**

```bash
git add memory-demo/memory.src.html memory-demo/memory.html
git commit -m "feat: flip() routes to Firebase in fbMode — only current player can flip"
```

---

### Task 12: Spelslut + städning

**Files:**
- Modify: `memory-demo/memory.src.html`

- [ ] **Step 1: Rensa upp Firebase-state när spelet slutar**

Hitta `function finishMp(){` (rad ~993). Lägg till cleanup i slutet av funktionen:

```javascript
function finishMp(){
  const ranked=[...mp.players].sort((a,b)=>b.pairs-a.pairs||a.used-b.used);
  // ... (befintlig kod oförändrad) ...

  // Städa upp Firebase-lyssnaren
  if(unsubscribeRoom){unsubscribeRoom();unsubscribeRoom=null;}
  // fbMode, fbCode, myPlayerIndex behålls tills spelarens lämnar resultatskärmen
}
```

- [ ] **Step 2: Rensa när man går tillbaka till menyn**

Hitta `function goHome(){` eller var menyn öppnas. Lägg till `stopFbRoom()` i befintlig `goHome` eller den funktion som navigerar till hemskärmen:

```javascript
function goHome(){
  stopFbRoom();
  show("home");
}
```

> Om `goHome` inte är en separat funktion — hitta `show("home")` och lägg till `stopFbRoom()` precis före.

- [ ] **Step 3: "Again"-knappen i fbMode**

Hitta `$("again").onclick=()=>mp?startMp(mp.players,mp.mode):startSolo();` (rad ~1002). Ersätt:

```javascript
$("again").onclick=async()=>{
  if(fbMode){
    // Host skapar nytt rum, gäster behöver ny inbjudan
    toast("Start a new game from the menu.");
    stopFbRoom();goHome();return;
  }
  mp?startMp(mp.players,mp.mode):startSolo();
};
```

- [ ] **Step 4: Bygg och testa hela flödet end-to-end**

```bash
python3 build.py && cp memory.html ../MEMO/MEMO/web/memory.html
```

Fullständigt testscenario:
1. Enhet A: Multiplayer → 2 spelare → medium → lobby skapas
2. Enhet B: skannar QR (eller `xcrun simctl openurl booted "memo://join/XXXX"`) → joinnar
3. Enhet A: Start game → båda ser spelet starta med identiska kort
4. Spela hela spelet till slut → resultatskärmen visas på båda enheter
5. Enhet A: trycker Again → toast "Start a new game from the menu"
6. Enhet A: går tillbaka till menyn → Firebase-lyssnaren rensas

- [ ] **Step 5: Pusha allt till GitHub**

```bash
cd /Users/Matilda_1/memo-projekt48
git add memory-demo/ MEMO/
git status  # verifiera att rätt filer är staged
git commit -m "feat: Firebase multiplayer complete — full game loop, cleanup"
git push
```

---

## Kvarstående efter dessa tasks

- Ersätt `idAPPSTORE_ID` i `hosting/public/join/index.html` när appen är publicerad
- Disconnect / "Skip turn"-knapp för host (spec avsnitt Disconnect, V1)
- Offline-indikator (`.online`-status) på spelarslots
