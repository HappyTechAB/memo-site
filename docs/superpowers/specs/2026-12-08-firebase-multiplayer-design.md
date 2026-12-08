# Firebase Nätverksmultiplayer – Design

**Datum:** 2026-12-08  
**Projekt:** Memo iOS-app  
**Mål:** Ersätt pass-and-play med riktig nätverksmultiplayer via Firebase Realtime Database. Varje spelare spelar på sin egen telefon.

---

## Arkitektur

Firebase Realtime Database är enda källan till sanning under ett nätverksspel. Alla enheter lyssnar via `FB.listenRoom()` och renderar utifrån vad de ser — ingen lokal state-mutation sker under spelet. Solo-läget rörs inte.

**Teknikstack:**
- Firebase Realtime Database (projekt: `memo-d8bbf`, region: europe-west1)
- Firebase SDK v8 compat — laddas från CDN via `<script>`-taggar
- `firebase.js` — redan komplett, ligger i `web/`-bundeln
- Universal Links + custom URL-scheme för deep linking

---

## Del 1 — Deep linking

### Custom URL-scheme (QR-kod)
- Scheme: `memo://join/7KQ2`
- Registreras i `Info.plist` under `CFBundleURLTypes`
- Kameran öppnar Memo-appen direkt

### Universal Links (SMS / delning)
- URL-format: `https://happytechab.github.io/memo-site/join/7KQ2`
- Om appen är installerad → öppnas direkt
- Om inte → GitHub Pages-sidan redirectar till App Store
- Kräver Associated Domain `applinks:happytechab.github.io` i Xcode entitlements
- Kräver `apple-app-site-association`-fil på GitHub Pages under `/.well-known/`

### iOS-hantering
- `application(_:open:options:)` hanterar `memo://`-scheme
- `application(_:continue:restorationHandler:)` hanterar Universal Links
- Båda extraherar koden och skickar den till WKWebView via `postMessage({joinCode:"7KQ2"})`

### GitHub Pages
- `/.well-known/apple-app-site-association` — AASA-fil som pekar på app bundle ID
- `/memo-site/join/[code]` — enkel HTML-sida med Smart App Banner + App Store-redirect

---

## Del 2 — Firebase SDK

Läggs till i `memory.src.html` före `</body>`:

```html
<script src="https://www.gstatic.com/firebasejs/8.10.1/firebase-app.js"></script>
<script src="https://www.gstatic.com/firebasejs/8.10.1/firebase-database.js"></script>
<script src="firebase.js"></script>
```

`firebase.js` är redan bundlad i `web/`-mappen i iOS-appen. CDN-skripten laddas vid behov (kräver internet, vilket Firebase ändå kräver).

---

## Del 3 — Lobby-flödet

### Host
1. Trycker "Multiplayer" → väljer antal spelare + svårighet
2. App anropar `await FB.createRoom(profile, n, mode)` → returnerar 4-teckens kod
3. Lobby visas: QR-kod (Universal Link), text `MEMO-{kod}`, delningsknapp (SMS via `navigator.share` / `sms:`)
4. `FB.listenRoom(code, cb)` startar — spelarslots uppdateras live
5. "Start game"-knapp aktiveras när `players.length >= n`
6. Host anropar `FB.startGame(code, shuffledIconOrder)` → spelet startar för alla

### Gäst
1. Skannar QR eller trycker SMS-länk → appen öppnas
2. Tar emot `joinCode` via `postMessage` från Swift
3. Om ingen profil → onboarding (join-läge) → sedan join
4. `await FB.joinRoom(code, profile)` → lagd till i Firebase-rummet
5. Lobby visas med "Waiting for host to start…"
6. `FB.listenRoom` → `status === "playing"` → spelet startar automatiskt

### Felhantering i lobby
- Rum ej hittat → toast "Room not found. Check the code."
- Spelet redan startat → toast "This game has already started."
- Rummet fullt → toast "This room is full."

---

## Del 4 — Spelloopen

### `deal(lv, iconOrder?)`
- Ny optional parameter `iconOrder` (array av icon-keys, längd = 2 × pairs)
- Om given: använd den ordningen istället för att slumpa
- Host slumpar ordningen lokalt och skickar den via `FB.startGame()`
- Gäster tar emot ordningen via `listenRoom` → `room.cards`

### `flip(card)` i nätverksläge
```
Spelare klickar kort
  → kontrollera: är det min tur? (fbRoom.turn === myPlayerIndex)
  → FB.writeFlip(code, cardIndex)
  → vänta på listenRoom-callback (inget lokalt)

listenRoom-callback:
  → renderFromFirebase(room)
  → om room.flipped.length === 2 OCH fbRoom.turn === myPlayerIndex:
      → vänta 700ms (visa korten)
      → match? → FB.writeMatch(...)
      → miss?  → FB.writeMiss(...)
```

### `renderFromFirebase(room)`
Ny funktion som:
1. Mappar `room` → lokalt `mp`-objekt (players, cur, mode, max)
2. Synkar korts visuella state (flipped, matched) mot `room.cards` + `room.flipped`
3. Anropar befintliga `renderPlayers()`, `showTurn()` vid relevanta ändringar
4. Triggar `finishMp()` när `room.status === "done"`

### Disconnect
- `FB.registerDisconnect(code, playerIndex)` anropas vid spelstart — Firebase sätter automatiskt `online: false` om anslutningen bryts
- Om en spelare tappar anslutning visas ett `offline`-märke på deras spelarslot
- V1-beteende: om den *aktuella* spelarens `online === false` i >5s kan *host* trycka en "Skip turn"-knapp som anropar `FB.writeMiss(...)` och avancerar turen — spelet blockeras inte automatiskt

---

## Filer som ändras

| Fil | Vad |
|-----|-----|
| `memory.src.html` | Firebase SDK-tags, lobby-logik, `deal()`, `flip()`, `renderFromFirebase()`, `postMessage`-lyssnare |
| `firebase.js` | Redan klar — rörs ej |
| `MEMO/MEMO/MEMOApp.swift` eller ny `AppDelegate.swift` | URL-scheme + Universal Link-hantering, `postMessage` till WKWebView |
| `MEMO/MEMO/Info.plist` | `CFBundleURLTypes` för `memo://` |
| `MEMO/MEMO/MEMO.entitlements` | Associated Domains |
| `docs/` (GitHub Pages) | AASA-fil, `/join/`-redirect-sida |

---

## Sekvens

1. GitHub Pages: AASA-fil + redirect-sida
2. Xcode: URL-scheme + Associated Domains + länk-hantering i Swift
3. HTML: Firebase SDK, `deal()`, lobby-flöde
4. HTML: `flip()` + `renderFromFirebase()` + spelloopen
