# Hall Through Heart (HTH) — art style sheet

Every hth-* skill reads this file and it overrides their defaults. Values come
from the project (`project.godot`, `tools/monster_kit.py`, `scripts/enemies/`)
and from the user's standing rules.

## Camera and scale
- World: top-down. Actors (player, people, animals, enemies) are drawn in side
  view, facing **right**; the game mirrors them for left.
- Base tile: 44×44 px. Everything except trees, houses and structures fits in
  one tile (44 px); bosses are exempt.
- Player: 96×96 frame, figure about 26 px tall, feet on the frame's ground row.
- Enemies: 96×96 frames (128×128 for the giants: crag golem, frost troll,
  treant), ground row 72 (96 frames). Figure roughly 14–44 px tall by role:
  minion 14–20, standard 24–34, big 36–44.
- Enemy sheet rows (tools/monster_kit.py `ROWS`): idle 4, walk 8, windup 6,
  lunge 6, hurt 3, death 8, rest 4, scratch 4, stretch 4; 8 columns.
- Bosses: 384×384 frames, feet on row 356 (`tools/bosses/`).
- Display: Godot 4.7, nearest filter, 2D transforms snapped to pixels, canvas
  stretch at 1280×720.

## Palette
- The master palette is `tools/style/palette.py` (swatches in
  `docs/style/palette.png`); `docs/STYLE_GUIDE.md` is the truth.
- The cute restyle (December 2026, references in `docs/style/references/`):
  flat shading, 3 tones per material (shade, base, light), up to 4–5 on large
  things and monsters, one glossy highlight. Shadows cooler (toward teal or
  plum), lights warmer. Effects and telegraphs are separate assets.

## Proportions
- People and animals are chibi: 2–2.5 heads tall, big simple eyes (2 px wide,
  2–3 tall, a 1 px glint), a tiny mouth, blush (guide section 3).
- Monsters stay threatening and follow
  `hth-pixel-art-style/references/fantasy-look.md`: kit that tells a story (capes, fur, straps, charms, mushrooms,
  runes), rich materials (mottled skin, clumped fur, glossy slime), glowing
  accents (eyes, runes, spirit flames), a jagged silhouette filling the tile.
- Never `#000000`; pure white only for a 1 px glint.

## Light
- Key light: top-left. Same for every asset and every frame.
- Emissive parts (eyes, magic, embers) may light their surroundings locally.

## Line and finish
- Outline: 1 px, never black. Characters, creatures and items: the one
  OUTLINE colour `#2a2140` (plum-navy). World art: the deep tone of each
  part's own ramp.
- No partial alpha anywhere; contact shadows under actors are drawn by the
  game, not baked into sheets.
- No dithering on actors; texture is drawn as clusters (spots, fur clumps).
- Shapes are authored as text-grid rows (silhouette first); never a circle,
  ellipse or rectangle as a final shape.

## Animation
- Parts are text grids moved in whole pixels; turns over 15° get their own
  drawn grid instead of a rotation.
- Hold contact and key poses; anticipation before every attack.

## Export
- Enemy sheets: `assets/sprites/enemies/<name>.png`, written by code in
  `tools/`; never hand-edited. Engine: Godot 4.7.
