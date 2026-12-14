---
name: hth-style
description: SUPERSEDED for style by hth-dusk-forest-style (use that first). Apply and enforce Hall Through Heart's style guide (the cute restyle: chibi bright world, threatening monsters, plum outline on characters and items, flat 2-3 tone shading, scale, viewpoint, light, palette ramps) when drawing, redrawing, reviewing or judging any game art. Use before touching any sprite, tile, icon or UI piece, and whenever art "looks off" or "doesn't match".
---

> **Superseded (December 2026).** The cute restyle below was replaced by the dusk forest look of `docs/style/target.png`. Its style rules (cute/chibi, plum outline, 2-3 tone shading, bright palette) no longer apply; follow `.claude/skills/hth-dusk-forest-style/SKILL.md`. Only the general craft rules here still hold.

# Hall Through Heart style

The rules live in `docs/STYLE_GUIDE.md`. Read it before any art work, and
look at the user's references in `docs/style/references/` (the cute restyle
of December 2026). The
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
3. **Draw with the palette.** `from style.palette import OUTLINE, ramp` (add
   `tools/` to `sys.path`). Pick one ramp per material, 3 tones (shade, base,
   light) for small things and characters, up to 5 for large ones. Never
   hand-type a hex that is a near-duplicate of a ramp tone. If a material
   truly lacks a ramp, add one to `tools/style/palette.py` (five tones,
   hue-shifted) and run it to refresh `docs/style/palette.png`.
4. **Outline by kind.** Characters, creatures, items and pickups: one
   OUTLINE colour (`2a2140`, plum-navy), round the silhouette and for eyes and
   the few interior part lines. World art (ground, trees, houses, props): no
   shared outline, each part edged in its own ramp's deep tone.
   **Proportions:** people and animals are chibi (2-2.5 heads); monsters keep
   their menace (guide section 3).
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
