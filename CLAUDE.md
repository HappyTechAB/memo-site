# Memo – hand-drawn memory card game (clickable prototype)

> **Read this whole file before changing anything.** It describes every screen,
> every number and every design decision of the current, approved version.
> `CLAUDE.md` is an exact copy of this file (keep the two identical).
> More detail: `docs/HISTORY.md` (what was tried, what the owner approved or
> rejected, and how they like to work) and `docs/FIGURES.md` (the character
> illustration pipeline). Reference screenshots of every screen in both themes:
> `screenshots/current/`.

Memo is a mobile memory (pairs) game with a hand-drawn, storybook look. It is a
single-file HTML/CSS/JS prototype – no framework, no npm, no backend. UI language
is **English**; the project owner writes in Swedish.

---

## 1. Files

| Path | What it is |
|---|---|
| `memory.src.html` | **The app source.** All CSS, markup and JS in one file. Edit this. |
| `overview.src.html` | "All screens" board: phone mockups that embed the built app in iframes with demo states (`SCREENS` list). |
| `build.py` | `python3 build.py` – inlines fonts, the QR library and every `figures/*.webp`, writes the built files below. |
| `memory.html`, `overview.html`, `site/index.html`, `site/memory.html` | **Generated. Never edit by hand.** `site/index.html` = overview, `site/memory.html` = app (for hosting). |
| `fonts/` | `HennyPenny.woff2` (+ `HennyPenny-OFL.txt` licence), `GochiHand.ttf`, `PatrickHand.ttf`. `Sacramento.ttf` is unused (left from an old design). |
| `lib/qrcode.js` | QR generator (Kazuhiko Arase, MIT), inlined at `__QRLIB__`. |
| `figures/*.webp` | The 9 character illustrations, 4 files each (`NAME_base/skin/hair/eyes.webp`, 480×562 RGBA). |
| `figures/src/` | Original SVG sources of all illustrations ever used (current and retired). |
| `figures/retired/` | WebP layers of replaced figures. **Not built in** (build.py only globs `figures/*.webp`). Kept for history. |
| `tools/figures/` | The illustration pipeline (prep → render → layers → extend) + `tagged/` SVGs that reproduce every current figure byte-for-byte. See `docs/FIGURES.md`. |
| `icons/` | App Store icon: `memo-ikon-moon.png` (main choice) + star/heart alternatives, 1024×1024 RGB PNG without transparency or rounded corners (Apple rounds them). Light-blue background with doodle stars, a card back (`#651a41`) and a face-up card, same card art as the game. `make_icon.py MOTIF OUT.png` regenerates it from the built `memory.html` (any motif id from ICONS/MORE_ICONS). |
| `screenshots/current/` | Up-to-date screenshots of all 14 overview states, light and dark. |
| `screenshots/dev/`, other `screenshots/*.png` | Older work screenshots (history only). |
| `paper/` | Legacy scripts that pushed the very first (pre-"Memo") design into Paper via MCP. Not used. |
| (online preview) | The last approved build was published as a private page: https://claude.ai/artifact/JJktjWHCT3uWAcCbLnxJFS (`index.html` = overview, `memory.html` = app). |
| `.git/` | Git history (4 commits). The current state is **uncommitted** working-tree changes on top of `ed2a577` – commit it first thing. `.gitignore` ignores `*.png` and `__pycache__/` (so screenshots are not tracked – remove that line or force-add if you want them in git). |

Placeholders replaced by `build.py`: `__PATRICK__`, `__GOCHI__` (TTF base64), `__HENNY__`
(WOFF2 base64), `__FIG_<NAME>_<LAYER>__` (WebP base64, NAME upper-case, LAYER =
BASE/SKIN/HAIR/EYES), `__QRLIB__` (JS), and in the overview `__GAME__` (the whole
built app as a JSON string, used as iframe `srcdoc`).

## 2. Run / build

```
python3 build.py
python3 -m http.server 8000     # open http://localhost:8000/overview.html or /memory.html
```
Build needs only Python 3 (stdlib). The figure pipeline additionally needs
`pip install playwright opencv-python numpy pillow` and `playwright install chromium`.

---

## 3. Design system

### Colors (CSS variables on `:root` / `body.dark`)
| var | light | dark | used for |
|---|---|---|---|
| `--bg` | `#bcd1e3` light blue | `#651a41` purple-red | page background |
| `--ink` | `#651a41` | `#c3d6e7` | text, lines, frames |
| `--btn` | `#eef3f8` | `#bcd1e3` | filled buttons (`data-box="blue"`) |
| `--btn-ink` | `#651a41` | `#651a41` | text on filled buttons |
| `--back` | `#651a41` | `#a9c1d8` | card backs |
| `--back-ink` | `#bcd1e3` | `#651a41` | card-back decoration (`.bdeco`) |
| `--sel` | `#d6a9b0` | `#d6a9b0` | fill of the selected character tile |
| `--cur` | `#c0588e` | `#f4e3a0` | current player's name, "out!" text |
| `--note` | `#f5f7fb` | `#74284f` | paper notes/fields (`data-box="note"`) |
| `--veil` | `rgba(188,209,227,.82)` | `rgba(101,26,65,.84)` | win/lose overlay |
| `--grain` | `.45` | `.3` | paper-grain opacity |
| `--warn` | `#a8323c` | `#f2a493` | "few tries left" counter |

JS constants: `INK="#651a41"` (stroke color baked into card art), palette
`C={card:"#fbf8ee",blue:"#bccbef",peri:"#8f96e3",yellow:"#f4e3a0",rose:"#e9b2a8",sage:"#b4bca3",cherry:"#d98480"}`.
Stars that light up / theme icons use butter `#f4e3a0`.
In dark mode the card frame stroke is the back color (`body.dark .cframe:not(.fill-back){stroke:var(--back)}`).
The palette came from two reference images the owner supplied ("TROPEZ" then
"CHURN": light blue `#bcd1e3` + purple-red `#651a41`); dark theme is the inverse.

### Fonts
- **Henny Penny** – all titles/headings: "Memo" (4.2rem, 5.2rem ≥700px), level title in the game top bar, multiplayer title, win/lose title, turn popup text.
- **Gochi Hand** – all UI text (body font).
- **Patrick Hand** – small caps labels (`.sub`, `.ghead .lv`, the join code letters).

### Hand-drawn look
- `.grain`: fixed full-screen SVG fractal-noise overlay, `mix-blend-mode:multiply`, opacity `--grain`.
- `#doodles`: fixed background SVG. 22 random items (45% outline stars, 35% dots, 20% squiggles, opacity .28–.35) **plus** 5 extra outline stars in `<g class="more">`: one per random cell of a 3×4 grid, at least 70 px from every other doodle, opacity .25–.37. The `.more` stars are hidden during games (`.app.sologame`/`.app.mpgame`).
- SVG filters in the hidden `<svg>`: `#wobble` (turbulence .022, displacement 2.4 – every frame), `#boil` (animated seed, displacement 3.5 – headers and matched cards), `#figClip` (character tile clip, see §5.1).
- `box(el,kind)` puts a sketchy frame `<svg class="bx">` (viewBox 100×40, `preserveAspectRatio=none`, non-scaling stroke 2) behind any `[data-box]` element. Kinds: `""` outline only, `"blue"` filled `--btn`, `"note"` filled `--note`, `"c"` filled with `data-fill`. Character tiles (`.fig`) use a straighter path `M4 4.5 Q50 3.2 96 4 Q96.8 20 96 36 Q50 37 4 36 Q3.2 20 4 4.5Z`; everything else `M4 5 Q50 1 96 4 Q99 20 96 36 Q50 39 4 36 Q1 20 4 5Z`.
- The box's second, thin "sketch" path is **hidden everywhere** (`svg.bx path+path,svg.bxTop path+path{display:none}`) – owner asked to remove those thin lines on all boxes. **Cards are different:** card frames (`frame()`, `BORDER` + `BORDER2` at opacity .55) keep their thin second line – the owner explicitly wanted that kept.
- Buttons tilt on hover (`rotate(-2deg) scale(1.04)`).

---

## 4. App structure (`memory.src.html`)

Layout: `.app` = `.topbar` (3-column grid `#tbL | #tbC | #tbR`) + `.screens` (one
`section.screen.on` at a time, `show(name,left,right)` switches, fills `#tbL/#tbR`).

### 4.1 Top bar
- `#tbC` holds `#tbMenu` (only in multiplayer games), `#tbTitle` (only in solo games) and the theme toggle `#theme` (46×38, `data-box="blue"`, moon icon in light mode / sun in dark mode).
- **Solo game** (`.app.sologame`): the level name ("Easy"/"Medium"/"Hard"/"Advanced", Henny Penny 1.75rem) is shown in `#tbTitle` centered in the top bar; the theme toggle becomes small (36×28, icon 19px) and absolutely positioned `right:15px; top:10px`; `#tbL` holds "‹ menu". The in-screen `.ghead` is hidden.
- **Multiplayer game** (`.app.mpgame`): `#tbMenu` gets a "‹ menu" button (nowrap) placed left of the normal-size theme toggle; `#tbL`/`#tbR` hold player badges 1 and 2; top bar padding `8px 14px 0`. There is no "leave game" link (removed on request).
- Other screens: back button ("‹ menu" or "‹ back") in `#tbL`, theme toggle centered.

### 4.2 Screens
1. **`s-onboard`** – see §5.
2. **`s-home`** – "Memo" header; profile button "Hi, NAME! / tap to edit" (58px avatar, opens onboarding in edit mode; in dark theme its inside is the same lighter purple `#96446d` as the Multiplayer button); "Choose a level"; four tilted level buttons (alternating ±0.8°, ink text):
   Easy `#f1f4f9` "20 cards" · Medium `#c6bcd8` "30 cards" · Hard `#d6a9b0` "40 cards" · Advanced `#bd8390` "48 cards · 46 tries";
   then the Multiplayer button ("Multiplayer / play with 2–4 friends", three overlapping demo heads; note-colored in light theme, in dark theme the inside is a **lighter purple `#96446d`** (instead of the note color `#74284f`, which was barely visible), text and frame stay light).
3. **`s-mp`** – title "Multiplayer" (2.5rem), two step dots, then:
   - **Setup page (one combined page)**: "How many players?" with three choice buttons 2/3/4 (`data-fill` `#f1f4f9` / `#c6bcd8` / `#d6a9b0`, big number + "players"; text always `#651a41` like the level/mode buttons – in dark theme it used to be the light ink and was hard to see; their frames stay light in dark theme via `body.dark .choice>svg.bx path{stroke:var(--ink)}`), then "Pick a mode", the rule line *"use all your tries and you're out!"* (italic, .8 opacity), and two mode buttons **Medium** (`#c6bcd8`, "40 cards · N tries each") and **Hard** (`#d6a9b0`, "60 cards · N tries each"); before a player count is picked the text says "limited tries each". Selected choice/mode (in dark theme the mode frames – thin when unselected, thick when selected – are drawn in the light ink, like in light theme): tilt (`rotate(-3deg) scale(1.05)` / `rotate(-1.5deg) scale(1.03)`) and a thick frame (stroke 3.4px). Count and mode can be picked **in any order**; as soon as both are set the lobby opens after 350 ms. Spacing: `#mpCount.on{margin:50px 0 52px}`, `#mpDots{margin-top:17px}`.
   - **Lobby**: "Scan to join" (host) / "You're in!" (guest), hand-drawn QR in a tilted note, "code: MEMO-XXXX", buttons "share code" (Web Share API, falls back to an `sms:` link) and "copy link" (clipboard + toast "link copied!"), "Players n/N · mode", player slots (avatar + name, host gets "(you)", empty slots show a dashed circle "waiting for player k…"), link **"+ sharing one device? add a player"** (opens onboarding in guest mode, only while not full), "Start game" (disabled until full). Vertical nudges: `p.code` −31px, `.row` −26px, `#lobbyQ` and QR −24px, players title/slots/add link **+6px** and "Start game" `translate:0 18px` (CSS translate property so the hover tilt still works; moved down 18px on request – there was spare room on a real iPhone).
4. **`s-game`** – solo and multiplayer board, see §6–7.

Overlays: `#turn` (turn popup), `#win` (result note), `#toast`.

### 4.3 Join links & storage
- Join URL: `?join=CODE&n=PLAYERS&m=MODE` (base = current page, or `https://memo.app/` when opened from file). Code = 4 chars from `ABCDEFGHJKLMNPQRSTUVWXYZ23456789`, shown as `MEMO-XXXX`.
- Opening a join link without a profile → onboarding in "join" mode ("you're invited to", button "Join game") → `openJoined()` shows the lobby as a guest with a placeholder host. Multiplayer is **local pass-and-play only**; nothing is actually networked.
- localStorage: `memoProfile` (`{name,fig,hair,skin,eyes}`), `memoTheme` (`"dark"|"light"`). Nothing is stored when `window.MEM_INIT` is set (overview/demo mode).
- `qrSVG(text)`: QR (level M) drawn with jittered rounded blobs (seeded PRNG, seed 7) and hand-drawn finder squares; verified scannable with OpenCV.

---

## 5. Onboarding (`s-onboard`) and characters

Texts by mode (`openOnboard(mode)`):
| mode | greeting above "Memo" | main button | back button |
|---|---|---|---|
| `first` | "welcome to" | "Let's play!" | – |
| `join` | "you're invited to" | "Join game" | – |
| `guest` (add player on one device) | "new player" | "Join game" | "‹ back" (to lobby) |
| `edit` (from home) | "welcome to" | "Save" | "‹ menu" |

Order on the page: greeting, "Memo" header (two arcs + big butter star + small star, `#boil`),
**preview of the chosen character** (`.preview` 110×117, overflow hidden, gentle bob
animation; the avatar svg inside is **132px wide with margin-left −11px**, i.e. ~20%
bigger than the box, so the figure is not small), "What should we call you?", name
field (note box, max 14 chars, placeholder "your name"), "Pick your character", the
3×3 grid of character tiles, "Make it yours (optional)" toggle (the color section is 0px high when closed – no padding – so nothing peeks out under the button), the color rows, the
main button. Pressing the main button without a name → toast "type a name first!".

### 5.1 Character tiles (the 3×3 grid) – approved exact values
- Grid: 3 columns, gap 8px, max-width 252px. Tile `.fig`: `aspect-ratio:1/1.06`, `padding:4px`, `overflow:hidden`, frame kind `""` (selected: `"blue"`).
- Picture: `.figIn` is `position:absolute; inset:0; padding:0` and is clipped by `#figClip`
  (`clipPathUnits=objectBoundingBox`, path `M.03 .1 Q.5 .068 .97 .088 Q.98 .5 .97 .912 Q.5 .937 .03 .912 Q.02 .5 .03 .1Z`) – this follows the frame line, so **the picture fills the whole tile right out to the frame** (no gap between picture and frame).
- The avatar svg inside: **`width:106%; max-width:none; margin-top:10%; margin-left:-3%`**. These numbers were tuned with the owner: figures sit low in the tile, the hair reaches up under the frame's top line (no empty strip and no visible straight cut of the hair above the heads), zoom only slightly (+6%).
- A copy of the frame outline (`svg.bxTop`, fill none) is drawn **on top** of the picture so the frame line is never covered.
- Selected tile: `transform:rotate(-3deg) scale(1.06)` and frame filled with `--sel` (`#d6a9b0`).
- Tiles show each figure in its own default colors, except the selected one which shows the player's current colors.

### 5.2 "Make it yours"
Rows **hair / skin / eyes**, each with fixed swatches + a custom color picker (conic gradient swatch with a hidden `<input type=color>`):
- `HAIR = #2f2530 #6b4a2f #a8743f #e0b35a #c8643c #cfc6c0 #b9a8e8`
- `SKIN = #f6dcc8 #efc4a0 #d9a27a #b07850 #8a5a3c #5e3c2c`
- `EYES = #4a3c4f #6b4a2f #4f7fb5 #5d8a5a #8f96e3`
The selected swatch is enlarged/tilted with a double ring. **Picking a figure always resets hair, skin and eyes to that figure's own default colors** (`FIG_DEF[f].hair` / `ref.skin` / `ref.eyes`); earlier custom choices are never carried over to another figure (explicit owner request). The player can then recolor under "Make it yours".

### 5.3 The nine characters (order = grid order, row by row)
`FIGS = ["auburn","circlet","noir","blond","foxy","violet","braidbun","elfman","purple"]`

| # | id | description | default hair / skin / eyes (= `ref`) | `k` |
|---|---|---|---|---|
| 1 | `auburn` | woman, short auburn hair, round glasses, teal jacket | `#783f29` / `#e2a776` / `#646c48` | eyes .7 |
| 2 | `circlet` | long curly brown hair, gold circlet on the forehead, round glasses, teal sweater | `#372a20` / `#845537` / `#474d4b` | hair .6, eyes .6 |
| 3 | `noir` | long straight black hair, small dark sunglasses, black outfit | `#191a1d` / `#e0af86` / `#5b5144` | hair .6, eyes .5 |
| 4 | `blond` | young man, blond hair, round glasses, navy jacket | `#bfa988` / `#cda375` / `#68706e` | – |
| 5 | `foxy` | anthropomorphic **fox** with round glasses and a teal sweater | `#b86532` / `#e8c090` / `#8c643b` | eyes .7 |
| 6 | `violet` | purple hair in a bun, glasses, gold hoop earring, purple coat | `#3a2a4c` / `#8d5a3a` / `#5a4838` | hair .6, eyes .6 |
| 7 | `braidbun` | box braids with a bun and gold cuffs, gold earrings | `#30251d` / `#93552c` / `#382c23` | hair .6, eyes .5 |
| 8 | `elfman` | elf man, pointed ears, freckles, wavy brown hair, green cloak + brooch | `#613b21` / `#c28852` / `#6c6a4a` | hair .7, eyes .7 |
| 9 | `purple` | purple shag with undercut, leather jacket | `#2e2129` / `#c79c7a` / `#6d6b56` | hair .6, eyes .7 |

What each recolor layer contains (everything else – glasses, jewellery, circlet, lips,
brows, freckles, whiskers, nose, clothes – always keeps its own color):
- hair = the hair (for **foxy**: all orange fur including the *outside* of both ears),
- skin = face, neck, ears, visible skin (for **foxy**: the light muzzle/chest fur **and the light fur inside the ears** – owner wants the inner ears to change together with the muzzle; dark inner-ear shadows stay),
- eyes = the irises.
`cloth` in `FIG_DEF` is only used by the old drawn fallback avatars.

### 5.4 How a figure is drawn – `figImg(fig,p)`
`<svg class="av" viewBox="0 0 100 100">` with `<image>`s at `x=5 y=FIG_DEF.y(=0) width=91 height=106.5 preserveAspectRatio="xMidYMin slice"` (overflow visible when `p.tall`, hidden otherwise – small round avatars crop at the bottom).
First the `base` image, then for each of skin/hair/eyes whose chosen color differs from `ref`, that layer again with an `feColorMatrix` filter: each output channel = `target_channel × a × luminance(pixel) / luminance(ref)` plus `target_channel × (1−a)`, where `a = FIG_DEF.k[layer] || 1`. This keeps the original shading; `k<1` adds a flat part so very dark refs (black hair, dark eyes) can still turn light colors.
`avatar(p)` resolves unknown/old figure ids through `LEGACY` and falls back to `auburn`; the old drawn-in-code avatars (`bob, bun, curly, quiff, long, glasses, beanie, braids, afro`) still exist in `avatar()` but are never reached for real figures.

### 5.5 Old saves – `LEGACY`
Maps every retired figure id to a current one so old profiles keep working (`bigcurls→braidbun`: a figure that was tried as no. 7 on Dec 7 and reverted):
`catman→elfman, ranger→foxy, curlelf→circlet, elf→circlet, silverelf→noir, lilac→violet, fox→elfman, redhead→foxy, feather→elfman, shades→violet, lynx→circlet, deer→noir, victorian→circlet, curls→noir, silver→violet, quiff→blond, long→purple, afro→noir, braids→braidbun, bob→auburn, freckles→auburn, buns→circlet, bun→circlet, curly→foxy, spiky→blond, bunny→elfman, beanie→elfman, glasses→violet`.
`openOnboard` also normalizes a stored fig that is not in `FIGS`.
`DEMO_PLAYERS` (overview/demo only): Matilda `long`(→purple), Leo `quiff`(→blond), Kiki `braids`(→braidbun), Sam `glasses`(→violet), each with own colors.

### 5.6 Illustration files – summary (full detail in `docs/FIGURES.md`)
All nine are cropped to the **same zoom**: eye distance ≈ 60 px of 480 and eye midpoint ≈ (282,152) in the 480×562 image (foxy ≈ 66 px to stay inside its source), `y0 = 0` (never crop hair/ears off the top). Where the crop goes past the source picture, `tools/figures/extend.py` repeats the edge row/column so clothes reach the image edge (faint vertical streaks at the very bottom are expected). Backgrounds, texture patterns and noise filters are always removed (no grain on figures). Because the image files themselves were re-cropped, figures are smaller than before everywhere they appear (home, badges, turn popup, ranking) – the owner saw this and chose to **leave it as it is**; only the onboarding preview was enlarged (§5).

---

## 6. Solo game

**Whole game screen shifted down:** in solo and multiplayer games the top bar and the board area are moved down 12px (`.app.sologame/.app.mpgame > .topbar, > .screens {transform:translateY(12px)}`) because on a real iPhone there was spare room at the bottom. Only game screens – no other page moves. (In a 390×844 mockup the bottom row/badges then sit very close to the bottom edge; that is intended.)

`LEVELS`: easy 10 pairs (pad 4), medium 15 (pad 26), hard 20 (pad 26), advanced 24 pairs + **`maxMoves:46`** tries (pad 14). (`pad` = extra bottom padding of the board area.)
- 50 card motifs: `ICONS` (star, moon, mushroom, hat, butterfly, flower, bee, snail, heart, cloud, rainbow, cherry, crown, wand, teacup) + `MORE_ICONS` (strawberry, pear, lemon, watermelon, donut, lollipop, gift, kite, planet, rocket, owl, frog, turtle, whale, bird, tulip, feather, acorn, icecream, balloon, cat, fish, cupcake, umbrella, key, letter, house, boat, snowflake, carrot, ladybug, cactus, sun, leaf, apple). Each game picks random motifs; ≥30 needed for multiplayer hard.
- Card: `frame()` (`BORDER`/`BORDER2`, viewBox 100×134, `#wobble`), back = `--back` fill + dashed inner frame + three arcs + butter star + small stars/dots in `--back-ink`; front = `#fbf8ee` + motif. Each card has a random tilt −2…2°, cards fade in with 30ms stagger.
- HUD (`.hud`): tags "moves: N" (advanced: "tries left: N", pulses in `--warn` when ≤5), "time: m:ss", button "new game", and one outline star per pair that turns butter when found. Star size `--ss`: easy 22px, medium 16px, hard 16px, advanced 14px (gap 1px). Hard/advanced (`.lv-hard`) use a smaller HUD font (1.03rem) and tighter tags.
- `fit()` (ResizeObserver): tries every column count 2–10 that divides the card count, card width ≤170, height ≤1.7×width and ≥ `rmin`×width (`rmin` 1.25 solo (**solo hard: 1.36** → 61×83px at 390×844, a little narrower on request; a later try with 4px gaps/+10px height was reverted; solo hard has a wider **column** gap of up to 11px – row gap stays 8px – so the five columns spread out more over the width), so the hard cards are a little narrower – owner request), 1.12 multiplayer), gap 8px (<520px wide) or 14px; picks the largest card area. Leftover vertical space `dy` is split: header/HUD move down by `dy−0.45dy` (header 4px less), board moves up `0.45dy−6`; stars get +5px when `dy>0`; medium/hard/advanced HUD is lifted 6px more (`hudUp`).
- Play: timer starts at the first flip. Match → after 350ms cards get `matched` (boil filter, motif hop), 7 star bursts, a floating word ("a pair!", "nice!", "yay!", "great job!", "wow!"). Miss → wiggle at 700ms, flip back at 1250ms. Advanced: reaching 46 tries ends the game.
- Result note (`#win`, veil + dropping paper note, padding 38/34/26): win "Hooray!" – "you found all pairs in N moves and S seconds" / "M min S sec", button "play again" + 70-piece star confetti; lose "Oh no!" – "out of tries – you found X of Y pairs", button "try again". Second button "menu".

## 7. Multiplayer game (pass-and-play)

- Pairs: `MP_PAIRS = {medium:20, hard:30}` → **40 / 60 cards**.
- Tries per player: hard `MP_TRIES = {2:28, 3:19, 4:14}`, medium `MP_TRIES_MED = {2:23, 3:15, 4:12}`. (Analysis behind it: perfect memory needs ≈1.6 tries per pair, typical players 2–2.5.) A player who has used all tries is **out**; their turns are skipped. A found pair lets the same player continue; a miss passes the turn.
- Board area uses `rmin 1.12`; no solo HUD/header. Player badges: P1 `#tbL`, P2 `#tbR` (top), P3 `#mpBL`, P4 `#mpBR` (bottom bar). Badge = 30px avatar with the name beside it (mirrored on the right side), "pairs: N", a grid of try pips (butter dot = left, hollow = used; `per row = ceil(max / ceil(max/14))`, i.e. max 14 per row, rows balanced; right-side badges run right-to-left), then "L left · U used" or, when out, a separate "out!" line in `--cur`. Current player: name in `--cur` and bold. Names ellipsize at 78px (top) / 130px (bottom).
- Turn popup: note bubble with 88px avatar and "NAME's turn!" (Henny Penny 1.35rem), shown 1.8s at game start and on every turn change.
- End: when all pairs are found or everybody is out. Ranking by pairs (desc) then tries used (asc); title "NAME wins!" or "It's a tie!"; list "1. avatar NAME – N pairs (out)"; confetti; "play again" restarts with the same players.

## 8. Overview board (`overview.src.html`)
Cream page with "Memo / all screens", light/dark/both switch, size slider (45–100%, default 72%), rows of tilted phone mockups (390×844 iframes). `SCREENS` (17): Welcome (filled), Home, Easy, Easy in progress, Medium, Hard, Advanced, Advanced few tries left, Win, Lose, Multiplayer setup, Multiplayer invite, Multiplayer Medium (40 cards, 3 players), Multiplayer Hard (60 cards), next turn, player out, winner (4 players). Each iframe gets `window.MEM_INIT={theme,screen,level,demo,mode,n}`; demo helpers `demo()`/`demoMp()` fake progress. The app also listens for `postMessage({dark:true|false})`.

## 9. Known limitations / next steps
- Multiplayer is local pass-and-play on one device. Real cross-device play needs a backend (WebSocket/Firebase/Supabase) for lobbies and game state; the QR/code/link UI is already there.
- No sound, no accessibility pass, no tests.
- Figures appear smaller than originally in home/badges/popups since the uniform re-crop (accepted by the owner).

## 10. Working rules (owner preferences – follow them)
See `docs/HISTORY.md` §1. Short version: change **only** what is asked; one thing at a time; answer questions without changing code when asked for an opinion; describe side effects honestly; never edit generated files; keep README.md and CLAUDE.md identical; after visual changes check with a real browser screenshot.
