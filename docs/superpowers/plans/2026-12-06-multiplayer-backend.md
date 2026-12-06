# Multiplayer Backend Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace pass-and-play multiplayer with real cross-device play using Firebase Realtime Database.

**Architecture:** Firebase Realtime Database is the single source of truth. A helper script `firebase.js` isolates all Firebase interaction and exposes a `window.FB` object. `memory.src.html` is modified at three points: (1) lobby transition creates/joins a Firebase room, (2) card clicks in network mode write to Firebase instead of calling `flip()` directly, (3) a Firebase `onValue` listener drives all game state changes on every client.

**Tech Stack:** Firebase Realtime Database (compat SDK v10, CDN), vanilla JS, existing `memory.src.html` codebase.

---

## File Map

| Action | Path | Responsibility |
|---|---|---|
| Create | `firebase.js` | All Firebase interaction – create room, join, listen, write moves, disconnect |
| Modify | `memory.src.html` | Add SDK script tags + firebase.js script tag; wire 3 integration points |
| Modify | `build.py` | Copy `firebase.js` to `docs/firebase.js` |

---

## Task 1: Firebase project setup (manual steps)

**Files:** none – done in browser at console.firebase.google.com

- [ ] **Step 1: Create project**
  Go to https://console.firebase.google.com → "Add project" → name it `memo-game` → disable Google Analytics → "Create project".

- [ ] **Step 2: Create Realtime Database**
  In the left menu → "Build" → "Realtime Database" → "Create database" → choose region "Europe-west1" (or closest) → start in **test mode** (we'll add rules in Task 12).

- [ ] **Step 3: Get config**
  In the left menu → Project settings (gear icon) → "Your apps" → click `</>` (Web) → register app name "memo" → copy the `firebaseConfig` object. It looks like:
  ```javascript
  const firebaseConfig = {
    apiKey: "AIzaSy...",
    authDomain: "memo-game-xxxx.firebaseapp.com",
    databaseURL: "https://memo-game-xxxx-default-rtdb.europe-west1.firebasedatabase.app",
    projectId: "memo-game-xxxx",
    storageBucket: "memo-game-xxxx.appspot.com",
    messagingSenderId: "123456789",
    appId: "1:123456789:web:abc123"
  };
  ```
  Save this – you'll paste it into `firebase.js` in Task 2.

- [ ] **Step 4: Commit**
  ```bash
  git commit --allow-empty -m "Firebase project created (manual setup)"
  ```

---

## Task 2: Firebase SDK + firebase.js skeleton

**Files:**
- Create: `firebase.js`
- Modify: `memory.src.html` lines 1–6 (head)
- Modify: `build.py`

- [ ] **Step 1: Create `firebase.js` with your config**

  Replace the `firebaseConfig` values with the ones you copied in Task 1 Step 3.

  ```javascript
  // firebase.js – all Firebase interaction for Memo multiplayer
  // Exposes window.FB with async functions for the app to call.

  const FB_CONFIG = {
    apiKey: "PASTE_YOUR_API_KEY",
    authDomain: "PASTE_YOUR_AUTH_DOMAIN",
    databaseURL: "PASTE_YOUR_DATABASE_URL",
    projectId: "PASTE_YOUR_PROJECT_ID",
    storageBucket: "PASTE_YOUR_STORAGE_BUCKET",
    messagingSenderId: "PASTE_YOUR_MESSAGING_SENDER_ID",
    appId: "PASTE_YOUR_APP_ID"
  };

  firebase.initializeApp(FB_CONFIG);
  const db = firebase.database();

  const CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  function genCode() {
    return Array.from({length: 4}, () => CHARS[Math.random() * 32 | 0]).join('');
  }

  window.FB = {
    // Filled in by later tasks
  };
  ```

- [ ] **Step 2: Add Firebase SDK + firebase.js to `memory.src.html`**

  Add after the existing `<meta>` tags (around line 6, before `<title>`):
  ```html
  <script src="https://www.gstatic.com/firebasejs/10.7.0/firebase-app-compat.js"></script>
  <script src="https://www.gstatic.com/firebasejs/10.7.0/firebase-database-compat.js"></script>
  <script src="firebase.js"></script>
  ```

- [ ] **Step 3: Update `build.py` to copy firebase.js to docs/**

  Add this line at the end of `build.py`, after the existing `open("docs/sw.js","w").write(sw)` line:
  ```python
  shutil.copy("firebase.js", "docs/firebase.js")
  ```

- [ ] **Step 4: Build and verify no errors**
  ```bash
  python3 build.py && echo "OK"
  ```
  Open `http://localhost:8080/memory.html` in browser → open DevTools console → check no errors. `window.FB` should exist (empty object).

- [ ] **Step 5: Commit**
  ```bash
  git add firebase.js memory.src.html build.py
  git commit -m "feat: add Firebase SDK and firebase.js skeleton"
  ```

---

## Task 3: Implement createRoom and joinRoom

**Files:**
- Modify: `firebase.js`

- [ ] **Step 1: Add `createRoom` to `window.FB`**

  Replace `window.FB = { // Filled in by later tasks };` with:

  ```javascript
  window.FB = {

    async createRoom(profile, n, mode) {
      // Returns the 4-char room code (without "MEMO-" prefix)
      let code, snap;
      do {
        code = genCode();
        snap = await db.ref(`rooms/${code}`).once('value');
      } while (snap.exists()); // retry on collision

      await db.ref(`rooms/${code}`).set({
        status: 'lobby',
        mode,
        n,
        turn: 0,
        flipped: [],
        createdAt: firebase.database.ServerValue.TIMESTAMP,
        cards: [],
        players: [{ ...profile, pairs: 0, used: 0, out: false, online: true }]
      });
      return code;
    },

    async joinRoom(code, profile) {
      // Returns { playerIndex, room } or throws with a user-readable message
      const ref = db.ref(`rooms/${code}`);
      const snap = await ref.once('value');
      if (!snap.exists()) throw new Error('Room not found. Check the code and try again.');
      const room = snap.val();
      if (room.status !== 'lobby') throw new Error('This game has already started.');
      const players = room.players || [];
      if (players.length >= room.n) throw new Error('This room is full.');
      const playerIndex = players.length;
      await ref.child(`players/${playerIndex}`).set(
        { ...profile, pairs: 0, used: 0, out: false, online: true }
      );
      return { playerIndex, room: { ...room, players: [...players, profile] } };
    },

  }; // end window.FB
  ```

- [ ] **Step 2: Test createRoom in browser console**

  Open `http://localhost:8080/memory.html`, open DevTools console, run:
  ```javascript
  const fakeProfile = { name: 'Test', fig: 'auburn', hair: '#783f29', skin: '#e2a776', eyes: '#646c48' };
  FB.createRoom(fakeProfile, 2, 'medium').then(code => console.log('Created:', code));
  ```
  Expected: logs a 4-char code like `ABCD`.
  Verify in Firebase console → Realtime Database → you see `rooms/ABCD/`.

- [ ] **Step 3: Test joinRoom in browser console**

  Using the code from Step 2:
  ```javascript
  const fakeGuest = { name: 'Guest', fig: 'blond', hair: '#bfa988', skin: '#cda375', eyes: '#68706e' };
  FB.joinRoom('ABCD', fakeGuest).then(r => console.log('Joined as player', r.playerIndex));
  ```
  Expected: logs `Joined as player 1`.
  Verify in Firebase console: `rooms/ABCD/players` now has 2 entries.

- [ ] **Step 4: Commit**
  ```bash
  git add firebase.js
  git commit -m "feat: FB.createRoom and FB.joinRoom"
  ```

---

## Task 4: Implement listenRoom + lobby polling

**Files:**
- Modify: `firebase.js`

- [ ] **Step 1: Add `listenRoom` and `stopListening` to `window.FB`**

  Add these functions inside `window.FB = { ... }` (before the closing `}`):

  ```javascript
    listenRoom(code, cb) {
      // Subscribes to all room changes. cb(room) called on every change.
      // Returns an unsubscribe function.
      const ref = db.ref(`rooms/${code}`);
      const handler = snap => cb(snap.val());
      ref.on('value', handler);
      return () => ref.off('value', handler);
    },

    async setOnline(code, playerIndex, online) {
      await db.ref(`rooms/${code}/players/${playerIndex}/online`).set(online);
    },
  ```

- [ ] **Step 2: Test listenRoom in browser console**

  ```javascript
  const unsub = FB.listenRoom('ABCD', room => console.log('Room:', room.players.length, 'players'));
  ```
  Expected: immediately logs current state.
  Run `FB.setOnline('ABCD', 0, false)` → listener fires again.
  Run `unsub()` → no more fires.

- [ ] **Step 3: Commit**
  ```bash
  git add firebase.js
  git commit -m "feat: FB.listenRoom and setOnline"
  ```

---

## Task 5: Wire host – create Firebase room when lobby opens

**Files:**
- Modify: `memory.src.html` (around line 759–771)

The current code at line 759–771:
```javascript
let lobby={n:0,mode:null,players:[],code:"",host:true};
const newCode=()=>Array.from({length:4},()=>"ABCDEFGHJKLMNPQRSTUVWXYZ23456789"[Math.random()*32|0]).join("");
```
And at line 780:
```javascript
const setupNext=()=>{renderSetup();if(lobby.n&&lobby.mode)setTimeout(()=>openMp(3),350)};
```
And at line 765–772 `openMp(step)` calls `renderLobby()` when `step===3`.

- [ ] **Step 1: Add network state variables after line 759**

  Find this line:
  ```javascript
  let lobby={n:0,mode:null,players:[],code:"",host:true};
  ```
  Add after it:
  ```javascript
  let myPlayerIndex=0, fbUnsub=null, netMode=false;
  ```

- [ ] **Step 2: Replace `setupNext` to create Firebase room before opening lobby**

  Find (line 780):
  ```javascript
  const setupNext=()=>{renderSetup();if(lobby.n&&lobby.mode)setTimeout(()=>openMp(3),350)};
  ```
  Replace with:
  ```javascript
  const setupNext=()=>{
    renderSetup();
    if(!lobby.n||!lobby.mode)return;
    setTimeout(async()=>{
      if(lobby.host){
        lobby.code=await FB.createRoom(profile,lobby.n,lobby.mode);
        netMode=true;
        myPlayerIndex=0;
        if(fbUnsub)fbUnsub();
        fbUnsub=FB.listenRoom(lobby.code,onRoomUpdate);
      }
      openMp(3);
    },350);
  };
  ```

- [ ] **Step 3: Add stub `onRoomUpdate` before `openMp` function (before line 765)**

  Find:
  ```javascript
  function openMp(step){
  ```
  Add before it:
  ```javascript
  function onRoomUpdate(room){
    if(!room)return;
    // Update local lobby.players from Firebase
    if(room.players){
      lobby.players=room.players;
      if(document.getElementById('mpLobby').classList.contains('on'))renderLobby();
    }
  }
  ```

- [ ] **Step 4: Build and test**
  ```bash
  python3 build.py
  ```
  Open `http://localhost:8080/memory.html`. Go to Multiplayer → pick 2 players → pick Medium. After 350ms the lobby should open. Check Firebase console – room should appear with the code shown on screen.

- [ ] **Step 5: Commit**
  ```bash
  git add memory.src.html
  git commit -m "feat: host creates Firebase room on lobby open"
  ```

---

## Task 6: Wire guest – join Firebase room from URL

**Files:**
- Modify: `memory.src.html` (around line 822–827)

Current `openJoined()` at line 822–827:
```javascript
function openJoined(){
  const q=new URLSearchParams(location.search);
  lobby={n:+q.get("n")||2,mode:q.get("m")||"medium",code:q.get("join"),host:false,
    players:[{name:"Host",fig:"bob",hair:"#4a3c4f",skin:SKIN[1],eyes:EYES[0]},profile]};
  openMp(3);$("mpPlayersQ").textContent+=" · waiting for the host to start…";
}
```

- [ ] **Step 1: Replace `openJoined` to use Firebase**

  Replace the entire `openJoined` function with:
  ```javascript
  async function openJoined(){
    const q=new URLSearchParams(location.search);
    const code=q.get("join");
    if(!code){goHome();return;}
    try{
      const {playerIndex,room}=await FB.joinRoom(code,profile);
      myPlayerIndex=playerIndex;
      netMode=true;
      lobby={n:room.n,mode:room.mode,code,host:false,
        players:room.players};
      if(fbUnsub)fbUnsub();
      fbUnsub=FB.listenRoom(code,onRoomUpdate);
      openMp(3);
      $("mpPlayersQ").textContent=`Players ${lobby.players.length}/${lobby.n} · ${lobby.mode}`;
    }catch(e){
      toast(e.message||"Could not join game.");
      goHome();
    }
  }
  ```

- [ ] **Step 2: Build and test with two browser tabs**
  ```bash
  python3 build.py
  ```
  - Tab 1: open `http://localhost:8080/memory.html` → Multiplayer → 2 players → Medium → note the code (e.g. `ABCD`)
  - Tab 2: open `http://localhost:8080/memory.html?join=ABCD&n=2&m=medium`
  - Expected: Tab 2 shows the lobby with both players. Tab 1's lobby should update when Tab 2 joins (via `onRoomUpdate`).

- [ ] **Step 3: Commit**
  ```bash
  git add memory.src.html
  git commit -m "feat: guest joins Firebase room from URL"
  ```

---

## Task 7: Game start – host writes cards, all clients start

**Files:**
- Modify: `firebase.js` (add `startGame`)
- Modify: `memory.src.html` (wire mpStart button + onRoomUpdate game start)

- [ ] **Step 1: Add `startGame` to `window.FB`**

  Add inside `window.FB`:
  ```javascript
    async startGame(code, iconOrder) {
      // iconOrder: array of icon-key strings, length = 2 × pairs, pre-shuffled
      await db.ref(`rooms/${code}`).update({
        status: 'playing',
        cards: iconOrder.map(icon => ({ icon, matched: false })),
        turn: 0,
        flipped: []
      });
    },
  ```

- [ ] **Step 2: Modify `startMp` and `deal` to accept a pre-determined icon order**

  Find `function startMp(players,mode){` (line 877). Change to:
  ```javascript
  function startMp(players,mode,iconOrder=null){
    mp={mode,cur:0,max:(mode==="hard"?MP_TRIES:MP_TRIES_MED)[players.length],players:players.map(p=>({...p,pairs:0,used:0,out:false}))};
    show("game");$("s-game").classList.add("mp");$("s-game").classList.toggle("mp-hard",mode==="hard");
    deal(mode,iconOrder);renderPlayers();requestAnimationFrame(fit);
    if(!INIT)setTimeout(()=>showTurn(0),400);
  }
  ```

  Find `function deal(lv){` (line 855). Change the signature and icon-picking:
  ```javascript
  function deal(lv, iconOrder=null){
    level=lv;cfg=mp?{...LEVELS[lv],pairs:MP_PAIRS[lv]}:LEVELS[lv];
    board.innerHTML="";first=null;lock=false;moves=pairs=seconds=0;clearInterval(timer);timer=null;
    $("win").classList.remove("show");$("gLevel").textContent=cfg.name;$("tbTitle").textContent=cfg.name;wrap.style.paddingBottom=(mp?4:cfg.pad)+"px";
    const ordered=iconOrder||(()=>{const ks=shuffle(Object.keys(ICONS)).slice(0,cfg.pairs);return shuffle([...ks,...ks])})();
    ordered.forEach((k,i)=>{
      const c=document.createElement("div");c.className="card";c.dataset.k=k;c.dataset.idx=i;
      c.style.setProperty("--tilt",(Math.random()*4-2).toFixed(1)+"deg");
      c.innerHTML=`<div class="inner"><div class="face back">${backSVG()}</div><div class="face front">${frontSVG(k)}</div></div>`;
      if(!INIT){c.style.opacity=0;setTimeout(()=>{c.style.transition="opacity .4s, transform .3s";c.style.opacity=1},i*30)}
      c.addEventListener("click",()=>netMode?netFlip(c):flip(c));board.appendChild(c);
    });
  }
  ```
  Note: `c.dataset.idx=i` added; click handler routes to `netFlip` in network mode; `iconOrder` passed through from `startMp`.

- [ ] **Step 3: Replace mpStart onclick to write to Firebase**

  Find (line 815):
  ```javascript
  $("mpStart").onclick=()=>startMp(lobby.players,lobby.mode);
  ```
  Replace with:
  ```javascript
  $("mpStart").onclick=async()=>{
    if(!netMode){startMp(lobby.players,lobby.mode);return;}
    const mode=lobby.mode;
    const pairsCount=MP_PAIRS[mode];
    const keys=shuffle(Object.keys(ICONS)).slice(0,pairsCount);
    const iconOrder=shuffle([...keys,...keys]);
    await FB.startGame(lobby.code,iconOrder);
    // onRoomUpdate will trigger startMp on all clients
  };
  ```

- [ ] **Step 4: Handle game start in onRoomUpdate**

  Find the `onRoomUpdate` stub added in Task 5. Replace it with:
  ```javascript
  let fbGameStarted=false;
  function onRoomUpdate(room){
    if(!room)return;
    // Lobby: update player list
    if(room.status==='lobby'&&room.players){
      lobby.players=room.players;
      if($("mpLobby").classList.contains("on"))renderLobby();
      return;
    }
    // Game start
    if(room.status==='playing'&&!fbGameStarted){
      fbGameStarted=true;
      lobby.players=room.players;
      const iconOrder=room.cards.map(c=>c.icon);
      startMp(room.players,room.mode,iconOrder);
      // deal() is called inside startMp with iconOrder – no separate call needed
      return;
    }
    // Card flips and game events handled in Task 8+
    if(room.status==='playing'&&fbGameStarted){
      onNetworkState(room);
    }
  }
  ```
  Also reset `fbGameStarted` when leaving multiplayer. Find `function goHome()` and add `fbGameStarted=false;netMode=false;if(fbUnsub){fbUnsub();fbUnsub=null;}` at its start.

  `goHome` is called from backBtn/menu. Find it:
  ```javascript
  function goHome(){show("home");}
  ```
  Replace with:
  ```javascript
  function goHome(){
    fbGameStarted=false;netMode=false;
    if(fbUnsub){fbUnsub();fbUnsub=null;}
    show("home");
  }
  ```

- [ ] **Step 5: Add empty `onNetworkState` stub**

  Add after `onRoomUpdate`:
  ```javascript
  function onNetworkState(room){ /* Task 8 */ }
  ```

- [ ] **Step 6: Build and test**
  ```bash
  python3 build.py
  ```
  - Tab 1: host → 2 players → Medium → lobby opens
  - Tab 2: join via URL with the code
  - Tab 1: click "Start game"
  - Both tabs should show the game board with the same card layout.

- [ ] **Step 7: Commit**
  ```bash
  git add firebase.js memory.src.html
  git commit -m "feat: host writes card order, all clients start game"
  ```

---

## Task 8: Card flip sync

**Files:**
- Modify: `firebase.js` (add `writeFlip`)
- Modify: `memory.src.html` (add `netFlip`, fill `onNetworkState`)

- [ ] **Step 1: Add `writeFlip` to `window.FB`**

  ```javascript
    async writeFlip(code, cardIdx) {
      // Only the current player calls this.
      // Appends cardIdx to flipped (max 2).
      const ref = db.ref(`rooms/${code}/flipped`);
      const snap = await ref.once('value');
      const current = snap.val() || [];
      if (current.length < 2 && !current.includes(cardIdx)) {
        await ref.set([...current, cardIdx]);
      }
    },
  ```

- [ ] **Step 2: Add `netFlip` function to `memory.src.html`**

  Add after the `onNetworkState` stub:
  ```javascript
  function netFlip(card){
    if(!mp||card.classList.contains("matched")||card.classList.contains("flipped")||lock)return;
    if(mp.cur!==myPlayerIndex)return; // not my turn
    const idx=+card.dataset.idx;
    FB.writeFlip(lobby.code,idx);
    // Firebase echo will trigger the visual flip via onNetworkState
  }
  ```

- [ ] **Step 3: Fill `onNetworkState` to handle flips**

  Replace the empty `onNetworkState` stub:
  ```javascript
  let fbLastFlipped=[];
  function onNetworkState(room){
    if(!room||!mp)return;
    const flipped=room.flipped||[];

    // New first flip
    if(flipped.length===1&&fbLastFlipped.length===0){
      fbLastFlipped=flipped.slice();
      const card=board.querySelector(`[data-idx="${flipped[0]}"]`);
      if(card)card.classList.add("flipped");
    }

    // New second flip → resolve
    if(flipped.length===2&&fbLastFlipped.length<=1){
      fbLastFlipped=flipped.slice();
      const cardA=board.querySelector(`[data-idx="${flipped[0]}"]`);
      const cardB=board.querySelector(`[data-idx="${flipped[1]}"]`);
      if(cardA)cardA.classList.add("flipped");
      if(cardB)cardB.classList.add("flipped");
      // Only the current player writes the resolution
      if(mp.cur===myPlayerIndex){
        const P=mp.players[mp.cur];P.used++;
        const isMatch=cardA&&cardB&&cardA.dataset.k===cardB.dataset.k;
        const outNow=mp.max&&P.used>=mp.max;
        if(isMatch){
          setTimeout(()=>FB.writeMatch(lobby.code,flipped,mp),350);
        }else{
          setTimeout(()=>FB.writeMiss(lobby.code,flipped,mp,outNow),1250);
        }
      }
    }

    // Cards reset (new turn started)
    if(flipped.length===0&&fbLastFlipped.length===2){
      fbLastFlipped=[];
    }

    // Sync matched cards
    if(room.cards){
      room.cards.forEach((c,i)=>{
        const el=board.querySelector(`[data-idx="${i}"]`);
        if(el&&c.matched&&!el.classList.contains("matched")){
          el.classList.add("matched");burst(el);
        }
      });
    }

    // Sync players and turn
    if(room.players){
      mp.players=room.players;
      mp.cur=room.turn;
      renderPlayers();
    }

    // Game over
    if(room.status==='done'){
      finishMp();
    }
  }
  ```

- [ ] **Step 4: Add `writeMatch` and `writeMiss` to `window.FB`**

  ```javascript
    async writeMatch(code, flippedIdxs, mp) {
      const P = mp.players[mp.cur];
      P.pairs++;
      const updates = {};
      updates['flipped'] = [];
      flippedIdxs.forEach(i => { updates[`cards/${i}/matched`] = true; });
      updates[`players/${mp.cur}/pairs`] = P.pairs;
      updates[`players/${mp.cur}/used`] = P.used;
      // Turn stays the same on a match (same player continues)
      await db.ref(`rooms/${code}`).update(updates);
      // Check if all pairs found
      const snap = await db.ref(`rooms/${code}/cards`).once('value');
      const cards = snap.val() || [];
      if (cards.every(c => c.matched)) {
        await this.writeGameOver(code, mp.players);
      }
    },

    async writeMiss(code, flippedIdxs, mp, outNow) {
      const cur = mp.cur;
      const P = mp.players[cur];
      if (outNow) P.out = true;
      // Find next non-out player
      const n = mp.players.length;
      let next = cur;
      for (let k = 1; k <= n; k++) {
        const j = (cur + k) % n;
        if (!mp.players[j].out) { next = j; break; }
      }
      const allOut = mp.players.every(p => p.out);
      const updates = {};
      updates['flipped'] = [];
      updates[`players/${cur}/used`] = P.used;
      if (outNow) updates[`players/${cur}/out`] = true;
      updates['turn'] = next;
      await db.ref(`rooms/${code}`).update(updates);
      if (allOut) await this.writeGameOver(code, mp.players);
    },

    async writeGameOver(code, players) {
      await db.ref(`rooms/${code}`).update({ status: 'done', players });
      setTimeout(() => db.ref(`rooms/${code}`).remove(), 30000);
    },
  ```

- [ ] **Step 5: Build and test with two tabs**
  ```bash
  python3 build.py
  ```
  - Start a 2-player Medium game across two tabs.
  - Click cards in Tab 1 (player 1's turn) → both tabs should show the flip.
  - After a miss: turn should pass to Tab 2 (player 2).
  - After a match: same player continues.

- [ ] **Step 6: Commit**
  ```bash
  git add firebase.js memory.src.html
  git commit -m "feat: card flip sync, match/miss resolution over Firebase"
  ```

---

## Task 9: showTurn on network turn change

**Files:**
- Modify: `memory.src.html` (`onNetworkState`)

The `onNetworkState` already syncs `mp.cur = room.turn`. We need to show the turn popup when the turn changes.

- [ ] **Step 1: Track previous turn in `onNetworkState`**

  Add before `onNetworkState`:
  ```javascript
  let fbPrevTurn=-1;
  ```

  Inside `onNetworkState`, find `// Sync players and turn` and replace that block with:
  ```javascript
    // Sync players and turn
    if(room.players){
      mp.players=room.players;
      const prevTurn=mp.cur;
      mp.cur=room.turn;
      renderPlayers();
      if(room.turn!==prevTurn&&room.turn!==undefined&&fbPrevTurn>=0){
        showTurn(room.turn);
      }
      fbPrevTurn=room.turn;
    }
  ```

- [ ] **Step 2: Build and test**
  ```bash
  python3 build.py
  ```
  After a miss in a 2-player game: the turn popup should appear on BOTH devices showing the new player's name.

- [ ] **Step 3: Commit**
  ```bash
  git add memory.src.html
  git commit -m "feat: show turn popup on network turn change"
  ```

---

## Task 10: Disconnect handling

**Files:**
- Modify: `firebase.js` (add `registerDisconnect`, `reconnect`)
- Modify: `memory.src.html` (call registerDisconnect after joining/creating)

- [ ] **Step 1: Add disconnect functions to `window.FB`**

  ```javascript
    async registerDisconnect(code, playerIndex) {
      const ref = db.ref(`rooms/${code}/players/${playerIndex}/online`);
      await ref.onDisconnect().set(false);
      await ref.set(true);
    },

    async reconnect(code, playerIndex) {
      const ref = db.ref(`rooms/${code}/players/${playerIndex}/online`);
      ref.onDisconnect().cancel();
      await ref.set(true);
    },
  ```

- [ ] **Step 2: Call `registerDisconnect` in `memory.src.html` after room create/join**

  In `setupNext` (Task 5), after `fbUnsub=FB.listenRoom(lobby.code,onRoomUpdate);` add:
  ```javascript
  FB.registerDisconnect(lobby.code, 0);
  ```

  In `openJoined` (Task 6), after `fbUnsub=FB.listenRoom(code,onRoomUpdate);` add:
  ```javascript
  FB.registerDisconnect(code, playerIndex);
  ```

- [ ] **Step 3: Handle offline players in `onNetworkState`**

  Inside `onNetworkState`, after `// Sync players and turn`, add:
  ```javascript
    // Skip offline player's turn (after 30s grace handled by Firebase onDisconnect)
    if(room.players&&room.turn===myPlayerIndex&&room.players[myPlayerIndex]){
      // I'm back online – ensure online flag is set
      FB.reconnect(lobby.code,myPlayerIndex);
    }
    // If a player went offline, skip their turn (only current player writes this)
    if(mp&&mp.cur===myPlayerIndex&&room.players){
      const cur=room.players[mp.cur];
      if(cur&&!cur.online&&!cur.out){
        // Mark them out and advance turn after 30s
        setTimeout(async()=>{
          const snap=await db.ref(`rooms/${lobby.code}/players/${mp.cur}/online`).once('value');
          if(!snap.val()){
            const updates={};
            updates[`players/${mp.cur}/out`]=true;
            const n=mp.players.length;
            let next=mp.cur;
            for(let k=1;k<=n;k++){const j=(mp.cur+k)%n;if(!mp.players[j].out){next=j;break;}}
            updates['turn']=next;
            await db.ref(`rooms/${lobby.code}`).update(updates);
          }
        },30000);
      }
    }
  ```

- [ ] **Step 4: Build and test**
  ```bash
  python3 build.py
  ```
  - Start a 2-player game.
  - Close Tab 2 (simulate disconnect).
  - Firebase should set player 2's `online: false` within seconds.
  - After 30s, their turn should be skipped.

- [ ] **Step 5: Commit**
  ```bash
  git add firebase.js memory.src.html
  git commit -m "feat: disconnect detection and 30s grace period"
  ```

---

## Task 11: Multiplayer rematch

**Files:**
- Modify: `memory.src.html` ("play again" button)

Currently `$("again").onclick=()=>mp?startMp(mp.players,mp.mode):startSolo();` (line 988).
In network mode, rematch needs to reset Firebase state.

- [ ] **Step 1: Update "play again" for network mode**

  Find (line 988):
  ```javascript
  $("again").onclick=()=>mp?startMp(mp.players,mp.mode):startSolo();
  ```
  Replace with:
  ```javascript
  $("again").onclick=async()=>{
    if(!mp){startSolo();return;}
    if(netMode&&myPlayerIndex===0){
      // Host resets the room for a rematch
      fbGameStarted=false;fbLastFlipped=[];fbPrevTurn=-1;
      const mode=mp.mode;
      const pairsCount=MP_PAIRS[mode];
      const keys=shuffle(Object.keys(ICONS)).slice(0,pairsCount);
      const iconOrder=shuffle([...keys,...keys]);
      await FB.startGame(lobby.code,iconOrder);
    } else if(!netMode){
      startMp(mp.players,mp.mode);
    }
    // In network mode, onRoomUpdate handles the restart for all clients
  };
  ```

- [ ] **Step 2: Reset `fbGameStarted` in `onRoomUpdate` on status change back to 'playing'**

  At the top of `onRoomUpdate`, before the `if(room.status==='lobby')` block, add:
  ```javascript
  // Handle rematch: status reset to 'playing' with new cards
  if(room.status==='playing'&&fbGameStarted&&room.cards){
    const matched=room.cards.filter(c=>c.matched).length;
    if(matched===0){
      // Fresh game – reset and restart
      fbGameStarted=false;fbLastFlipped=[];fbPrevTurn=-1;
    }
  }
  ```

- [ ] **Step 3: Build and test**
  ```bash
  python3 build.py
  ```
  Complete a game, click "play again" as host. Both tabs should start a new game.

- [ ] **Step 4: Commit**
  ```bash
  git add memory.src.html
  git commit -m "feat: network rematch"
  ```

---

## Task 12: Firebase security rules

**Files:** none – done in Firebase console

- [ ] **Step 1: Set database rules**

  Go to Firebase console → Realtime Database → Rules tab. Replace with:
  ```json
  {
    "rules": {
      "rooms": {
        "$code": {
          ".read": true,
          ".write": true,
          ".validate": "newData.hasChildren(['status','mode','n','players'])",
          "players": {
            "$idx": {
              ".validate": "newData.hasChildren(['name','fig','pairs','used','out','online'])"
            }
          }
        }
      }
    }
  }
  ```
  Click "Publish".

  Note: These rules allow any client to read and write any room. This is intentional for a public game – the room code acts as the access token. More restrictive rules (e.g., limiting writes to known player indices) can be added later.

- [ ] **Step 2: Test rules work**

  Reopen `http://localhost:8080/memory.html` and start a new 2-player game. Verify it still works end-to-end.

- [ ] **Step 3: Commit note**
  ```bash
  git commit --allow-empty -m "Firebase security rules set (done in console)"
  ```

---

## Task 13: Push to GitHub and end-to-end test

**Files:** all built files

- [ ] **Step 1: Build final version**
  ```bash
  python3 build.py && echo "OK"
  ```

- [ ] **Step 2: Push to GitHub**
  ```bash
  git add docs/ firebase.js memory.src.html build.py
  git push origin master
  ```

- [ ] **Step 3: End-to-end test on two real devices**
  - Device 1: open `https://happytechab.github.io/memo-site/memory.html` → Multiplayer → 2 players → Medium → note the code
  - Device 2: open the same URL with `?join=CODE&n=2&m=medium` appended (or scan QR)
  - Both in lobby → Device 1 starts game
  - Play several turns: verify flips sync, turns advance, match/miss resolves correctly
  - Verify win screen appears on both devices

- [ ] **Step 4: Final commit**
  ```bash
  git commit --allow-empty -m "Steg 2 complete: real cross-device multiplayer via Firebase"
  ```
