# Character illustrations – how they are made

Everything needed to rebuild or add a figure is in `tools/figures/`.

## Files the app uses
`figures/NAME_base.webp`, `NAME_skin.webp`, `NAME_hair.webp`, `NAME_eyes.webp` –
480×562 RGBA WebP (quality 92). `base` is the whole picture; each layer is the
same picture with alpha = that layer's mask. `build.py` inlines them as
`__FIG_NAME_BASE__` etc. Then add an entry to `FIG_DEF` in `memory.src.html`:
```
name:{hair:"#…",cloth:"#…",img:{base:"__FIG_NAME_BASE__",skin:"__FIG_NAME_SKIN__",hair:"__FIG_NAME_HAIR__",eyes:"__FIG_NAME_EYES__"},ref:{skin:"#…",hair:"#…",eyes:"#…"},k:{hair:.6,eyes:.7},y:0},
```
- `ref` = median colors printed by `layers.py` (MUST match the files, recolor math depends on it). `hair` = same as `ref.hair` (default hair color).
- `k` (optional, 0–1) = contrast factor per layer; use ≈.6 for very dark hair, .5–.7 for eyes; omit for light colors.
- `y:0` always (image placed at the top of the avatar viewBox).
- Add the id to `FIGS` (order = grid order). When replacing a figure: move its four WebPs to `figures/retired/`, add `old:"new"` to `LEGACY` and rewrite every LEGACY value that pointed to the old id; copy the source SVG to `figures/src/`.

## Pipeline (run inside `tools/figures/`)
1. **Inspect the source SVG** (safety: it must not contain `<script>`, `<foreignObject>`, `<image>`, event handlers or external URLs). Render it once to see it.
2. **prep.py** `NAME SOURCE.svg "X0 Y0 W H" '{"drop":[…],"skin":[…],"hair":[…],"eyes":[…]}'` – tags lines (see docstring). Typical structure of the supplied sources: line 2 = `<defs>`, line 3 = `<g transform="scale(.9765625)">`, then groups for background (drop it, including its closing `</g>`), hair back, neck, clothes, face (`<use>` of the face path + a `clip-path` group with shading), eyelids/eyes (iris ellipses with a radial gradient – tag only the iris), brows, nose, lips, front hair, glasses, jewellery, and often a texture overlay (`fill="url(#pattern)"`) or a noise filter (`filter="url(#…)"` on the root or on groups) – remove those (drop the line or strip the attribute).
3. **render.py** NAME → base + three masks at 960×1124.
4. **mont.py** NAME → look at `work/NAME_mont.png` (base | skin | hair | eyes). Fix the tag lists if something is missing/extra (freckles, glasses, earrings, whiskers must NOT be in a layer).
5. **layers.py** NAME → writes the four WebPs to `figures/` and prints `skin/hair/eyes` ref colors.
6. **extend.py** NAME → fills the area outside the source picture (left/right/bottom) by repeating the edge so clothes reach the image edge.
7. Update `FIG_DEF`/`FIGS`/`LEGACY`, `python3 build.py`, check the tile grid, the onboarding preview and a recolor (pick very different hair/skin/eye swatches) in a browser.

Reproducing a current figure exactly: `mkdir -p work && cp tagged/NAME_t.svg work/ && python3 render.py NAME && python3 layers.py NAME && python3 extend.py NAME` (verified to give byte-identical pixels for foxy).

## Crop standard (all nine figures)
- Output 480×562 (crop aspect 960:1124 → H = W × 1.17083).
- Eye distance ≈ 60 px, eye midpoint ≈ (282, 152). `recrop.py NAME` suggests the viewBox.
- y0 = 0 (never cut hair/ears at the top; most sources already end exactly at the top of the hair).
- x0 not much below −30 (else an empty strip shows at the tile's left edge) → auburn/purple x0 = −30; foxy uses W 1024 (eye distance ≈ 66) for the same reason.
- Final viewBoxes: `crops.json`. Per-figure sources, tag lists and notes: `specs.json`.

## Recolor math (in the app)
`figImg()` draws `base`, then each changed layer with
`feColorMatrix`: out_c = target_c · (a·(0.299R+0.587G+0.114B)/lum(ref) ) + target_c·(1−a), alpha unchanged,
`a = k[layer] || 1`. Shading is preserved; `k` lifts very dark refs.

## Where figures appear
Character tiles (onboarding grid), onboarding preview (`.preview`, svg 132px, −11px left), home profile button (58px), multiplayer button heads (40px), lobby slots (40px), game badges (30px), turn popup (88px), win ranking (34px).

## Source index (`figures/src/`)
| file | figure id | status |
|---|---|---|
| kopparbob-glasogon.svg | auburn | current |
| lockar-diadem.svg | circlet | current |
| svart-solglasogon.svg | noir | current |
| blond-glasogon.svg | blond | current |
| rav-glasogon.svg | foxy | current (strip the noise filter attribute first) |
| lila-knut.svg | violet | current |
| flatar-knut.svg | braidbun | current |
| stora-lockar.svg | bigcurls | retired (tried Dec 7, reverted; tagged file in tools/figures/tagged/retired/) |
| alv-fraknar.svg | elfman | current |
| lila-undercut.svg | purple | current |
| fraknar-kopparbob.svg | freckles | retired |
| rodharig-fargredigerbar.svg | redhead | retired |
| elegant-fargredigerbar.svg | victorian | retired |
| lockar-uppsatt.svg | curls | retired |
| silver-glasogon.svg, silver-glasogon-plommon-redigerad.svg | silver | retired |
| hatt-originaltrogen.svg | feather | retired |
| lodjur.svg | lynx | retired |
| hjort.svg | deer | retired |
| solglasogon.svg | shades | retired |
| alv-blond.svg | elf | retired |
| alv-silver.svg | silverelf | retired |
| lila-alv.svg | lilac | retired |
| rav-oron.svg | fox | retired |
| roda-lockar-alv.svg | curlelf | retired |
| katt-blond.svg | catman | retired |
| katt-pannband.svg | ranger | retired |
