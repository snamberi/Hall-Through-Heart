---
name: hth-style
description: Apply and enforce Hall Through Heart's style guide (scale, viewpoint, light, single ink outline, palette ramps, the fantasy look with no colour cap) when drawing, redrawing, reviewing or judging any game art. Use before touching any sprite, tile, icon or UI piece, and whenever art "looks off" or "doesn't match".
---

# Hall Through Heart style

The rules live in `docs/STYLE_GUIDE.md`. Read it before any art work. The
numbers there win over memory and over what old sprites do. Pair this with
`hth-pixel-art` (craft) and `hth-art-pipeline` (which tool draws what).

## Every time

1. **Measure the old picture first.**
   `python3 tools/style/check_style.py SHEET --kind KIND` (kinds: item, item16,
   icon, decor, creature, big, critter, tree, grand, house, tile, effect).
   Note which rules it breaks; your change must not add new breaks.
2. **Size it against the player.** The player is 32 px tall; use the scale
   table in section 2 of the guide. Show the picture in context before and after:
   `python3 tools/style/preview.py context SHEET --frame WxH --at COL,ROW out.png`.
3. **Draw with the palette.** `from style.palette import INK, ramp` (add
   `tools/` to `sys.path`). Pick one ramp per material, 3-5 tones. Never
   hand-type a hex that is a near-duplicate of a ramp tone. If a material
   truly lacks a ramp, add one to `tools/style/palette.py` (five tones,
   hue-shifted) and run it to refresh `docs/style/palette.png`.
4. **Outline in INK (`0c0a10`) only.** Foliage is the one exception (its
   deepest green). Interior separations use the darker material's deep tone.
5. **Light from the upper left**, shadows explained by shape, contact
   shadow a flat black ellipse at alpha 70-90.
6. **Re-check:** `check_style.py` on the new sheet (no hard fails for the
   kinds you touched), then `preview.py compare PATH out.png` and look at it.
   For ground: `preview.py tiles ROW out.png` and look for stamps and seams.
7. **Report** which sheets changed, what the checker said before and after,
   and what could not be checked (in-game lighting, night, animation in motion).

## Do not

* Do not stretch or shrink art in the engine to fix its size; redraw it.
* Do not add per-pixel noise or soft gradients for "texture"; draw features.
* Do not use rarity, danger, gold or interface colours as decoration.
* Do not change a sheet's dimensions, frame order, pivots or ground line
  (row 72 in 96 frames, 88 in 128, 248 in houses, 122 in great trees).
* Do not ship a big shape drawn from a field shared at tile edges on ground
  tiles: it turns every tile into the same window.

## When the user's request conflicts with the guide

The user's words win. Follow them, and if the change contradicts the
guide, update `docs/STYLE_GUIDE.md` in the same commit so the guide stays
the truth.
