# Memo – hand-drawn memory card game (prototype)

Clickable HTML/CSS/JS prototype of the "Memo" mobile game. No framework, no npm.

## Files
- `memory.src.html` – **the app source** (CSS, markup, JS in one file). Edit this.
- `overview.src.html` – "all screens" board: phone mockups that embed the app in iframes with demo states (`SCREENS` list).
- `build.py` – run `python3 build.py`. Inlines fonts (`fonts/*.ttf`) and the QR library (`lib/qrcode.js`, MIT) and writes:
  - `memory.html` (standalone app), `overview.html` (all screens), and `site/index.html` + `site/memory.html` (for hosting).
- Generated files must never be edited by hand – edit the `*.src.html` files and rebuild.
- `paper/` – scripts used to push the first (older) design into Paper via MCP. Legacy; `plan.json` reflects the pre-"Memo" design.
- `screenshots/` – reference screenshots.

## Run locally
```
python3 build.py
python3 -m http.server 8000      # then open http://localhost:8000/overview.html or /memory.html
```

## Design system
- Light theme: sage `--bg:#dce3cf`, ink `#4a3c4f`, periwinkle buttons/card backs `#bccbef`, paper `#fbf8ee`.
- Dark theme (`body.dark`): plum `#2e2140`, cream ink `#efe4d2`, lavender `#b9a8e8` / backs `#ad9ce3`.
- Accents: butter `#f4e3a0`, rose `#e9b2a8`, sage `#b4bca3`, warn `#c0584a` (dark `#f2a493`).
- Fonts: Sacramento (titles), Gochi Hand (UI), Patrick Hand (small caps labels).
- Hand-drawn look: SVG borders with `#wobble`/`#boil` turbulence filters, `box()` draws sketchy frames for any `[data-box]` element (`blue`, `note`, `c` + `data-fill`).
- UI language: English. App name: Memo.

## App structure (memory.src.html)
- Screens (`section.screen`): `s-onboard` (username, 9 illustrated avatar figures in `avatar()` / `FIG_DEF`, optional hair/skin/eye colors), `s-home` (level select + Multiplayer), `s-mp` (players 2–4 → Medium/Hard → lobby with QR + share code), `s-game`.
- Theme toggle is a single button top-center in `.topbar`; left/right slots `#tbL/#tbR` are filled per screen (back button, or player badges in multiplayer).
- Levels: `LEVELS` (easy 8 pairs, medium 12, hard 15, advanced 18 + 32 tries; `pad` = extra bottom space). Multiplayer hard tries per player: `MP_TRIES` {2:12, 3:9, 4:8}; a player who uses all tries is out. A match lets the same player continue.
- `fit()` picks the column count and card size that fills the available board area.
- Profile + theme stored in localStorage (`memoProfile`, `memoTheme`). Join links: `?join=CODE&n=3&m=hard`. QR code is drawn hand-made style by `qrSVG()` (verified scannable with OpenCV).
- `window.MEM_INIT` (set by the overview) forces a screen/demo state; never persists to localStorage.

## Known limitations / next steps
- Multiplayer is local "pass-and-play" on one device. Real cross-device play needs a backend (e.g. WebSocket/Firebase/Supabase) for lobbies and game state.
- No sound, no accessibility pass yet.
