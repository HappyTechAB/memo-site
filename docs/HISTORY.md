# Memo – design history, decisions and how the owner works

This file records what was changed, tried, approved and rejected while the
prototype was designed together with the owner (in Swedish, in a chat with
Claude). Use it so that nothing approved gets undone and nothing rejected gets
re-introduced.

## 1. How the owner likes to work (follow this)
- The owner writes in **Swedish**; reply in Swedish. The app UI stays **English**.
- **Change only what is asked.** Do not touch other screens/elements ("rör ej korten" = don't touch the cards; "en sida i taget" = one page at a time). If a change has side effects elsewhere, say so clearly and up front.
- When the owner asks a question or for an opinion ("vad tror du", "gör ingen förändring utan svara bara") → **answer only, change nothing**.
- When unsure which of several visual options is meant, show a small comparison (screenshots) and ask.
- Do not send a preview image after every change unless useful; do not send a zip until asked.
- Every change was published to the shared preview page after it was made (the "artifact"); with Claude Code, rebuild (`python3 build.py`) after every change so `memory.html`/`overview.html`/`site/` are current.
- Verify visual changes with a real browser screenshot (Playwright at 390×844) before reporting.
- The owner says "snygg"/"bra"/"toppen" when happy; "låt det vara såhär" = leave it.

## 2. Timeline of the design (oldest → newest)
1. Built first as a generic memory game (pastel green/lilac palette, Swedish UI) – see `paper/` and `screenshots/paper-v1.png`. Renamed to **Memo**, English UI, onboarding with avatars, home level select, multiplayer flow, full-screen board (git commits `bf0d75c`, `ed2a577`).
2. Drawn-in-code avatars were replaced one by one by finished illustrations (SVG sources supplied by the owner), with recolorable skin/hair/eye layers.
3. Theme: first from a reference image "TROPEZ" (blue + burgundy, dark = inverse), then the final colors from "CHURN": light blue `#bcd1e3`, purple-red `#651a41`. Background lightness was iterated many times ("ljusare", "mer", "lite för ljus", "mindre grå-aktig") → final `#bcd1e3`.
4. Dark mode: card frame was invisible → frame stroke = back color.
5. Character tiles: frames made straighter; a preview frame was added and **removed again**; figures at 108% were "too big" → reverted; selected tile gets its own color `--sel #d6a9b0`.
6. Card counts: easy raised to **20 cards**; medium 30, hard 40, advanced 48 with tries. Advanced must be "very hard" → **46 tries** chosen.
7. Card motifs: 50 total (owner supplied `memo-update.zip` with more motifs, merged as `MORE_ICONS`).
8. Solo game layout: header closer, cards a tiny bit down ("PYTTELITE"), "Easy Mode" → "Easy"; the level title moved into the top bar and the theme toggle became small at the right (option 2 of several); HUD lifted on medium/hard/advanced, smaller counters and bigger stars on hard, stars slightly bigger overall.
9. Win popup: more top spacing, title lower, time written in words ("1 min 5 sec"), thin sketch lines removed from popup → then from **all** boxes. Card lines were changed by mistake and **changed back** (cards keep their thin line).
10. Multiplayer setup became one combined page (count + mode in any order), colored count buttons, rule line, QR page spacing tweaks, add-player text "+ sharing one device? add a player", background stars (5 extra, evenly spread).
11. Multiplayer game: badges with avatar + name side by side, current player highlighted, title removed, menu button next to the theme toggle, "leave game" removed, turn popup smaller/higher/1.8s, pips in balanced rows (max 14 per row, mirrored on the right), long names ellipsized, "out!" in pink (`--cur`).
12. Multiplayer made harder: medium 40 cards, hard 60 cards, limited tries for both modes (numbers in README §7). Rematch kept.
13. Figures replaced in several rounds (see §3). Picking a figure now always resets colors to that figure's defaults.
14. Character tiles finally: picture fills the whole frame; all figures re-cropped to the **same zoom** (owner chose the zoomed-out "D" variant from a 4-way comparison, then "alla ska vara samma"); faces lowered; hair must not show a straight cut and no empty strip above heads → final CSS `width:106%; margin-top:10%; margin-left:-3%` (12% zoom was "too much").
15. The onboarding preview under "Memo" had become smaller after the re-crop → enlarged ~20% (svg 132px, margin-left −11px). Other places (home avatar, badges, popups) also became smaller; owner decided: **leave them**.
16. Fox colors: inner-ear light fur moved into the skin layer.
17. Order: auburn, circlet, noir / blond, foxy, violet / braidbun, elfman, purple.
18. After the first hand-off zip: Multiplayer button and "Hi, NAME" box got a lighter inside in dark theme (`#96446d`); game screens moved down 12px; wider cards tried and **reverted**; hard cards made narrower (`rmin` 1.36 → 61px); lobby players section + Start moved down 18px; figure 7 briefly replaced by bigcurls, then reverted to braidbun. App Store icon added (`icons/`).
19. Update b (Dec 7): dark-theme player-count buttons get dark text + light frames; mode buttons get light frames in dark theme; solo Hard column gap up to 11px. Hard stays 40 cards / 5 columns.
20. Update c (Dec 7): closed "Make it yours" section no longer shows a sliver of the swatch ring.

## 3. Figure history (ids)
Drawn originals (code): bob, bun, curly, quiff, long, glasses, beanie, braids, afro.
Illustration rounds (old → new):
- Round 1 (drawn → illustrated): bob → freckles, quiff → blond, long → purple, braids → braidbun, afro → curls, glasses → silver, beanie → feather, curly → redhead, bun/buns → victorian.
- freckles → auburn.
- victorian, curls, silver → lynx, deer, shades.
- lynx, deer → elf, silverelf.  shades → lilac.  feather → fox.
- elf, silverelf, lilac, fox, redhead → curlelf, noir, violet, catman, ranger.
- curlelf → circlet.  catman → elfman.  ranger → foxy.
- braidbun → bigcurls was tried on Dec 7 and **reverted** (owner preferred braidbun). bigcurls files are in `figures/retired/`, source `figures/src/stora-lockar.svg`, tagged SVG in `tools/figures/tagged/retired/`.
All retired WebP layers are in `figures/retired/`, all sources in `figures/src/`; `LEGACY` maps every old id.

## 4. Things that were explicitly rejected / must not come back
- Preview frame around the onboarding preview (removed on request).
- Changing card-back sketch-line colors (reverted).
- Figures enlarged to 108% in tiles; tile zoom of 12% ("not that much").
- Hair visibly cut by a straight line inside the tile, or an empty strip above the heads.
- Carrying custom colors over from one figure to another.
- "leave game" link in multiplayer; game title above the multiplayer board.
- Grain/noise/texture on the figure images (always strip background + texture overlays).

## 5. Open ideas the owner has NOT asked for (don't do without asking)
- Enlarging figures again in home/badges/popups (offered, declined).
- Real online multiplayer backend.
