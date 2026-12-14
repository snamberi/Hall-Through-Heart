---
name: hth-pixel-art-style
description: SUPERSEDED for style by hth-dusk-forest-style (use that first). Hall Through Heart's pixel-art rules - true pixel grid, the cute restyle (chibi bright world, threatening monsters, flat 2-3 tone shading), the plum outline on characters and items (never pure black), hue-shifted ramps - plus a standard-library checker script. Load first before designing, specifying, reviewing or checking any Hall Through Heart sprite, tile, building, prop, boss or effect, and whenever an asset looks off-style.
---

> **Superseded (December 2026).** The cute restyle below was replaced by the dusk forest look of `docs/style/target.png`. Its style rules (cute/chibi, plum outline, 2-3 tone shading, bright palette) no longer apply; follow `.claude/skills/hth-dusk-forest-style/SKILL.md`. Only the general craft rules here still hold.

# Hall Through Heart: pixel-art style foundation

Every other `hth-*` skill builds on this one. It holds the rules that never change and the steps for checking an asset against them. The game's own files are the source of truth for every number (tile size, character height, light direction, palette); this skill tells you where to look and what to protect.

## Ground rules for every hth skill

- **Do not change the game unless the user asks in this conversation.** Default output is a design note, a spec, a checklist or a review. Editing scenes, scripts, `project.godot`, import settings or art in the project needs an explicit request.
- **Stay on the existing stack.** Godot, top-down 2D, GDScript or whatever language the project already uses. No engine migration, no new addons, no package installs, no paid generators or services.
- **Read before inventing.** Every size, colour and timing comes from the project. If a value is missing, say so and ask; don't fill it from these skills' examples.
- **Match the existing visual identity.** New art should look like it was drawn by the same hand as the art already in the game. When a rule here and the game's established art disagree, stop and ask which wins.

## Read first (every time)

Look in the project, in this order, and note what you found and what was missing:

1. `project.godot`: Godot version, viewport size and stretch mode, default texture filter (should be nearest), 2D pixel snapping settings. Report them; don't change them.
2. Art docs: any style guide, art bible, GDD art section, `docs/`, `design/`, README notes about art.
3. Palette files: `*.hex`, `*.gpl`, `*.pal`, `*.ase`/`*.aseprite` palettes, or a palette image. If there is no master palette, collect the colours of 3-5 approved assets with the checker and present them as the de-facto palette.
4. Approved reference assets: the player character, one tileset, one building or prop, one enemy. These set scale, outline treatment, light direction, shading depth and detail level.
5. Folder and naming conventions for art and scenes, so new specs use the same paths.

## The rules

### 1. True pixel grid
- One art pixel = one image pixel in source files, unless the project already stores art at a fixed integer multiple; then match that multiple everywhere.
- No sub-pixel or mixed scales: no fractional scaling, no free rotation, no smooth filtering of sprites. Rotate only in 90° steps; flip only where the art still reads correctly (light direction!).
- Movement, camera shake and VFX offsets land on whole pixels in the game's logical resolution.
- No anti-aliased edges into transparency, no soft brushes, no partial alpha. Alpha is fully on or fully off. (Translucency for things like glass, ghosts, shadows is done with an opaque palette colour or dithering, or a separate overlay asset the project already uses.)
- New assets match the established pixel density: a building, a chair and a boss share the same pixel size as the player. Never draw an asset at higher resolution and downscale it into the game.

### 2. The cute restyle (December 2026)
- The user's current target is `docs/STYLE_GUIDE.md` and the reference images in `docs/style/references/`: a bright, soft, chibi world and cast; flat shading in 2-3 tones per material (up to 4-5 on large things and monsters) with one glossy highlight; middle detail; no near-duplicates, no soft gradients, no noise. There is no hard colour cap, but few tones is the look.
- **Monsters stay threatening** and keep the richer kit of `references/fantasy-look.md`, now with the plum OUTLINE and flatter shading: every creature tells a story with its kit (capes, fur, straps, charms, mushrooms, runes), has rich materials (mottled skin, clumped fur, glossy slime, worn leather), glowing accents (eyes, runes, spirit flames) and a jagged, interesting silhouette that fills its tile.
- Plan ramps before drawing (`references/palette-budget.md`).
- Effects, telegraphs and UI are still separate assets, not baked into an actor's sheet.

### 3. Outlines by kind, never pure black
- `#000000` is not used anywhere, outline or fill.
- Characters, creatures, items and pickups: one shared OUTLINE colour, `#2a2140` (plum-navy, `OUTLINE` in `tools/style/palette.py`), 1 px round the silhouette; it also draws eyes and the few interior lines between overlapping parts.
- World art (ground, trees, bushes, rocks, houses, props): no shared outline; each part is edged in the deep tone of its own ramp.
- Outlines are 1 art pixel thick.

### 4. Light, shading and ramps
- Use the light direction of the reference assets for everything, including buildings and bosses. Write it down at the top of every spec.
- Ramps shift hue: shadows lean cooler (toward blue/purple), highlights lean warmer (toward yellow), unless the references show otherwise.
- Keep the turning edge: the darkest value often sits where lit face turns into shadow, which is what makes small forms read as volume.
- Dithering only if the references use it, and in the same patterns.

### 5. Hierarchy and readability
- The player and active threats are the clearest, highest-contrast things on screen. Floors, walls and decoration sit lower in contrast and saturation.
- Grayscale test: in grayscale at game size, player, enemies, interactables and walkable floor must still separate.
- Colour carrying meaning (danger, interactable, locked) is always backed by a second cue: shape, animation or symbol.
- Detail coherence: no asset noticeably more detailed than the player, none noticeably cruder.

## Checking an asset

```bash
python3 .claude/skills/hth-pixel-art-style/scripts/check_pixel_asset.py path/to/asset.png \
    [--palette path/to/palette.hex] [--tile <tile px>] [--frame <W>x<H>] [--max-colors N]
```

Standard library only; it reads PNGs and writes nothing. It fails on: pure black, more colours than `--max-colors` only when you pass it, partial alpha, colours outside `--palette`, sizes that aren't multiples of the tile or frame. It reports the outline colours, near-black outlines, and art that looks upscaled.

It can't judge light direction, hue shift, detail coherence, readability or whether it matches the identity: do those by eye at game size next to the reference assets, and say so in the review.

## Review checklist (paste into every art review)

- [ ] Checker passes (no black, no partial alpha, palette, tile/frame size)
- [ ] Same pixel density as the player; no mixed resolutions, no fractional scale or free rotation
- [ ] Outline colour matches the reference treatment; interior lines use ramp colours
- [ ] Light direction matches; ramps hue-shift like the references
- [ ] Grayscale test at game size passes
- [ ] Placed next to the player and one approved asset, it looks like the same hand drew it
- [ ] Anything the checker can't verify is listed as "checked by eye" or "not checked"

## References

- `references/fantasy-look.md`: the fantasy look from the user's reference (what makes a creature rich instead of basic).
- `references/palette-budget.md`: how to plan ramps per material.
- `NOTICE.md`: sources this skill was adapted from.
