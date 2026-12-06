# Multiplayer Backend – Design Spec
_2026-12-06_

## Overview

Replace the current pass-and-play multiplayer with real cross-device play using **Firebase Realtime Database** as the single source of truth. No backend server is needed — all game logic stays in `memory.src.html`. The Firebase SDK (~200 KB) is loaded from CDN at runtime and is not inlined by `build.py`.

Target: hobby-to-public scale, free Firebase Spark tier, up to 4 players per room.

---

## Architecture

- Firebase Realtime Database holds all room and game state
- The host's client generates card order and writes it to Firebase at game start
- All clients (host + guests) listen to Firebase via `onValue` listeners and react to state changes
- Guest joins by scanning the QR code or typing the room code → reads the room from Firebase → enters the lobby
- Pass-and-play on one device continues to work unchanged (Firebase is only used for network rooms)

---

## Data Structure

Rooms live under `rooms/<CODE>/` (4-char code, same format as today: chars from `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`, displayed as `MEMO-XXXX`). Rooms are deleted automatically after 2 hours via Firebase TTL or a cleanup rule.

```
rooms/
  ABCD/
    status:   "lobby" | "playing" | "done"
    mode:     "medium" | "hard"
    n:        2–4
    turn:     0                        ← index of active player
    flipped:  [4, 17]                  ← card indices currently face-up (0, 1 or 2 items)
    players: [
      {
        name:   string,
        fig:    string,
        hair:   string,
        skin:   string,
        eyes:   string,
        pairs:  number,
        tries:  number,
        out:    boolean,
        online: boolean
      }
    ]
    cards: [
      { icon: string, matched: boolean }   ← one per card, written once at game start
    ]
```

`flipped` changes on every card flip (highest write frequency).  
`players` updates on match, miss, or disconnect.  
`cards` is written once at game start; `matched` flips to true when a pair is found.

---

## Disconnect Handling

- Each player writes `online: true` on join and registers `onDisconnect` to set `online: false`.
- A disconnected player's turn is skipped immediately.
- If they reconnect within **30 seconds** they re-enter the rotation.
- After 30 seconds they are marked `out: true` (same as exhausting tries).
- If the **host** disconnects and does not return within 30 seconds, `status` is set to `"done"` and all clients show "Host disconnected – game over."

---

## Changes to `memory.src.html`

Three targeted changes, all other code untouched:

1. **Lobby "Start game" button** – writes shuffled card order + sets `status: "playing"` in Firebase instead of calling `startGame()` directly. All clients' Firebase listener triggers `startGame()` when they see `status` change to `"playing"`.

2. **Card flip** – writes the flipped card index to `flipped` in Firebase instead of updating local state. The Firebase listener receives the update and runs the existing flip/match/miss logic on all clients.

3. **`show()` / `showTurn()`** – turn changes are now driven by the Firebase `turn` listener instead of being called directly after a miss.

### New file: `firebase.js`

A single helper module (~150 lines) that isolates all Firebase interaction:

| Function | Description |
|---|---|
| `createRoom(profile, n, mode)` | Writes a new room, returns the room code |
| `joinRoom(code, profile)` | Adds a player to an existing room, returns room data |
| `listenRoom(code, cb)` | Subscribes to all room changes, calls `cb(snapshot)` |
| `writeFlip(code, cardIndex)` | Appends a card index to `flipped` |
| `writeMatchResult(code, turn, players, cards)` | Atomically updates match outcome |
| `writeTurn(code, nextTurn)` | Advances `turn` to the next active player |
| `writeGameOver(code, players)` | Sets `status: "done"` |
| `registerDisconnect(code, playerIndex)` | Sets up `onDisconnect` handler |
| `reconnect(code, playerIndex)` | Clears disconnect, sets `online: true` |

---

## What Does Not Change

- All game logic: match detection, miss handling, scoring, pip calculation
- All design: CSS, colors, fonts, hand-drawn look, card art
- All existing screens: onboarding, home, solo game, win/lose overlay
- Pass-and-play mode (local multiplayer on one device)
- `build.py`, `overview.src.html`, figures, fonts

---

## Out of Scope (not in this spec)

- Authentication / user accounts
- Persistent leaderboards or stats
- Spectator mode
- More than 4 players
- Upgrading host if original host leaves
