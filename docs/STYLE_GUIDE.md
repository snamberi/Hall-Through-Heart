# Hall Through Heart: the style guide

The one definition of how the game looks. Every new or redrawn picture
follows it; when it and an old picture disagree, the picture is wrong.
The pixel-art craft rules are in `.claude/skills/hth-pixel-art/SKILL.md`;
this guide fixes the numbers. The palette is `tools/style/palette.py`
(swatches in `docs/style/palette.png`); `tools/style/check_style.py`
measures a sheet against these rules and `tools/style/preview.py` shows art
the way it is seen in play.

## 1. The look in one paragraph

A cosy, slightly dark fantasy world in clean, chunky pixel art, seen from a
three-quarter top-down camera. Shapes are read first, detail second: every
object has a clear silhouette in one ink outline, is shaded in a few flat
clusters lit from the upper left, and sits on calm, low-contrast ground
that lets characters, pickups and danger stand out. Colour carries place
(each biome has its own hue family) and meaning (rarity, danger, magic);
it is never noise.

## 2. Pixels and scale

* One art pixel is one world pixel. The camera shows the world at a whole
  2x (more on large screens, always whole). Nothing is stretched in the
  engine; a bigger thing is drawn bigger.
* The tile is 44 x 44 px.
* **One tile wide at most.** Every decoration, piece of furniture, prop,
  fence, chest, banner and farm plot is at most 44 px wide, centred on its
  tile. Height is free: standing things keep their foot near the tile's
  bottom and rise as tall as they are. Flat things (soil, rugs, rubble,
  traps, floors) cover their own tile and no more, and farm plots and
  floors fill it exactly so neighbours join.
  Only trees, houses and structures are larger (the manor, farmhouse,
  market stall, tents, ruined tower, carriage, ballista, waygate, iron
  gate, caves and portals). `tools/fit_one_tile.py` enforces this after
  every art run.
* **The player is the measuring stick: 32 px tall** (the body sheet is 19 x 31
  now). Everything else is sized against the player standing next to it:

| Thing | Height on screen | Frame |
| --- | --- | --- |
| Player, villagers, goblins, humanoid monsters | 30-40 px | 96 x 96 |
| Big monsters (troll, golem, treant, knight) | 50-80 px | 128 x 128 |
| Bosses drawn at their own size (`tools/bosses/`) | 160-260 px, 5-8 x the player | 384 x 384, feet on row 356 |
| Small wildlife (rabbit, bird, frog) | 8-14 px | 32 x 32 |
| Animals and mounts | 20-40 px tall, up to 60 long | 96 x 96 |
| Door of a house | 34-38 px | in the house |
| House wall, one storey | 46-56 px, roof above | 256 x 256 |
| Crate, barrel, chest, chair, pot | 14-22 px (44 wide at most) | 64 x 64 |
| Table, bed, anvil, cart | 16-28 px (44 wide at most) | 64 x 64 |
| Statue, banner, signpost, lamp post | 32-56 px (44 wide at most) | 64 x 64 |
| Fence piece | one tile wide (44 px), posts at both ends | 64 x 64 |
| Farm plot, floor | exactly 44 x 44 | 64 x 64 |
| Bush | 20-30 px | 64 x 96 |
| Tree | 55-75 px | 64 x 96 |
| Great tree | 85-120 px | 96 x 128 |
| Flower, ground plant | 14-26 px | 32 x 32 |
| Item icon (inventory) | fills 26-30 of 32 px | 32 x 32 |
| Item in the world / held | 12-16 px | 16 x 16 |
| Ability and status icons | fills 20-22 of 24 px | 24 x 24 |

## 3. Viewpoint

* **Three-quarter top-down** for the world: ground is seen from above;
  buildings, props, furniture, trees and rocks show their front face and
  their top (a roof's slopes, a table's top, a crate's lid).
* **Actors** (player, people, monsters, animals, mounts) are drawn in
  profile facing right with a slight three-quarter turn (the far limbs a
  shade darker); the game mirrors them to face left. Spiders, crabs and
  other flat crawlers are drawn from above, since in profile they read as
  ants.
* Items and icons are drawn flat-on, at a slight angle, centred.

## 4. Light and shadow

* One sun, from the **upper left**. Lit planes face up and left; shade is
  on the right and underneath. No rim lights from other directions except
  a thing's own glow (fire, magic).
* Shadows are explained by shape: under a roof's eave, under a canopy,
  under a ledge, at the foot of a wall. No airbrushed fades, no
  corner-to-corner gradients.
* Ground contact: a soft ellipse of black at about 30 % (alpha 70-90),
  flat, under the thing's foot, wider than tall. The game adds the long
  sun shadow itself; do not paint one.
* Buildings and walls stand in a shadow that grows out of their foot along
  the sun's lean (GroundShade), the same way as the sprites' sun shadows,
  plus a 1-2 px dark line where the walls meet the ground. Never an offset
  drop shadow or a blob wider than the footprint: those make a thing look
  as if it hovers.
* Glow is concentrated round its source: a pixel or two of the brightest
  tone, then one ring of the next. The engine adds the light.

## 5. Outline

* **Coloured, 1 px, never black** (the reference pack,
  `.claude/skills/hth-dimraeth-reference`). Each part's silhouette is edged
  in a darkened deep tone of **its own material**: leaves in their darkest
  green, bark and wood in dark brown, stone in dark grey-violet, skin in
  dark umber, cloth in its own darkest shade. Near-black (`#0c0a10`, the
  palette's INK) only edges materials that are themselves near-black.
* One pixel, once: never an old outline plus a new one.
* Inside the silhouette, overlapping parts are separated by the darker
  material's deep tone (a sleeve over a body, a roof over a wall); group the
  outline around overlapping parts instead of outlining each.
* Ground tiles, ground cover, effects, glows and the UI's inner fills have
  no outline.
* Lit edges against open air may fall back to the material's deep tone; the
  shadow side keeps its darkest edge.
* Older sprites edged in black are migrated to this rule family by family
  (the checker reports them as `black-edge`).

## 6. Colour

* Take colours from the palette's ramps (`tools/style/palette.py`): each
  material has five tones, deep / shade / base / light / shine,
  hue-shifted (cool shadows, warm lights). Do not invent a near-duplicate
  of a palette colour.
* Use 3 tones per material in small things and up to 5 in large ones. The
  shine tone is a few pixels, never a band.
* **No colour cap.** The user removed the colour budgets in December 2026
  for a richer fantasy look (`.claude/skills/hth-pixel-art-style/references/fantasy-look.md`):
  5-6 tones for a body, 3-4 per part, glowing accents for magic. Still no
  near-duplicates, no soft gradients, no per-pixel noise.

* **Protected colours** (`SEMANTIC` in the palette): rarity (grey, green,
  blue, purple, orange, red), interface text, gold, good green, danger red,
  info blue. Decoration does not use them at full strength.
* **Strongest contrast is reserved** for characters, pickups and gameplay
  cues. Ground and big buildings stay quieter than the things on them.

## 7. Shading and texture

* Shade in **clusters**: flat areas of one tone, at least 2 x 2 px, shaped by
  the form. No pillow shading (darkening all edges evenly), no banding
  (stripes following the outline), no gradients.
* Texture is drawn as **features**, not noise: a crack, a knot, a tuft, a
  shingle course, a leaf scale. A lone pixel unlike all its neighbours is
  noise and is removed unless it is a deliberate glint or a seed.
* Dither only in an ordered 2x2 or 4x4 pattern, only where two large areas
  meet (snow fading to rock, foam on water), at most 2-3 px wide.
* Hard rule for ground tiles: seamless against every variant of their own
  terrain; big shapes (pools, plates, drifts) stay inside a tile; no motif
  that stamps the same in every tile of a 4 x 4 patch.

## 8. Per kind

| Kind | Rules beyond the above | Owning tool |
| --- | --- | --- |
| Ground | 12 variants per terrain (6 plain, 6 with one feature); quiet midtone; 4-7 colours; features rare. | `tools/generate_ground.py`, `tools/ground_v2.py` |
| Trees, bushes | Crowns of overlapping leaf clusters lit on their upper left, thin blue-green hollows, the crown's underside in shade, earthy greens, coloured outlines, thick trunks with roots; 4 sway frames moving the whole crown (`hth-dimraeth-reference`). | `tools/trees_own.py` (last step of `generate_flora.write_flora_sheets()` and `generate_trees.main()`) |
| Houses, structures | Front wall square to the camera, roof slopes seen from above, eave shadow on the wall, door and windows readable over a quiet roof. | `tools/houses_topdown.py`, `tools/generate_structures.py` |
| Actors | Silhouette first; eyes 1-2 px, hands and held items legible; ground line on the frame's row 72 (row 88 in 128 frames). | `tools/monsters/`, `tools/generate_animals.py`, `tools/generate_people.py`, `tools/mounts_own.py` |
| Items | Centred, filling 26-30 of 32 px; the brightest pixels on a blade's working edge; one item, no background. | `tools/generate_item_icons.py`, `tools/item_icons/` |
| Props, decor | Sized by the scale table, front and top visible, standing on the frame's bottom. | `tools/props_topdown.py`, `tools/generate_props*.py` |
| Effects | Frame animations, no outline, transparency kept, brightest at the source. | `tools/generate_fx.py`, `tools/generate_fire*.py` |
| Interface | One style, after the player's own design (dark carved-wood pages, gold frame and studs, vines, title plaque under a gold crest, red ribbon); normal / hover / pressed / disabled checked side by side. | `tools/ui_own.py`, `tools/generate_ui.py` and `assets/ui/` |

## 9. Animation

* Sheets are 8 frames wide, one animation per row, in the order the game
  expects (idle, walk, windup, lunge, hurt, death, then the kind's own
  rows). Never change a sheet's size, frame order or ground line.
* Frame counts: idle 4, walk 8, windup 6, attack 6, hurt 3, death 8,
  rest 4, fidgets 4. Trees sway in 4 drawn frames.
* Motion is whole pixels; nothing slides by half a pixel. Anticipation
  before a strike, a held impact frame, recovery after.

## 10. Biomes

Each biome has one hue family, carried into its ground, its trees and its
props (one local hue at least). See `BIOMES` in the palette:

| Biome | Family |
| --- | --- |
| Withered Fields | olive and straw |
| Gloomwood | forest green, blue-green hollows |
| Rotmire | moss and black water |
| Mudflats | wet umber |
| Ashen Waste | warm ash grey, ember orange |
| Cinderlands | burnt brown, glowing orange |
| Mountains | violet-grey stone, lichen yellow-green |
| High Peaks | cold grey, snow white |
| Frostfields | snow white, ice-blue shadow |
| Frostpine | teal pine, rust needles |
| Pale Flats | salt white, cream |
| Thornheath | brown heath, berry red |
| Crimson Moor | heather magenta, peat |
| Sporewood | plum, small lilac accent |
| Tar Mire | black pitch, oily sheen |
| Bone Desert | sand ochre, bleached bone |
| Voidscar | black violet, void glow |

Snow stays light and tar stays dark, but both get visible internal shapes.

## 11. What is wrong today (measured)

Measured with `check_style.py` on 2 December 2026; fix in this order.

1. **Scale.** The player is 31 px tall. Since 2 December every prop is at
   most one tile wide, but many are still large next to the player (a
   crate 41 x 43): redraw props and furniture toward the scale table.
2. **Outline.** Nine different near-blacks are used as outlines
   (`0c0a10`, `1a1420`, `140406`, `16120e`, `1d120b`, `08080c`, `1e1a20`,
   `120e18`, `0c0805`); items, icons, monsters and the UI each have their
   own. Recolour every silhouette outline to ink (a mechanical pass).
3. **Colour budget.** Houses use 306-362 colours, mounts and procedurally
   drawn animals over 120: per-pixel noise and soft gradients. Cluster
   them down to the budget.
4. **Two generations of animals.** Rig-drawn animals (`tools/generate_animals.py`)
   and hand-drawn monsters (`tools/monsters/`) differ in outline, colour
   count and ground line (row 71 against 72). Bring the rig animals to the
   hand-drawn standard.
5. **Item outline**: done. Item icons (32 and 16) are edged in a dark tone of
   each part's own material by `tools/icon_kit.py` and kept to their colour
   budget. Ability icons still use `120e18` and wait for the interface pass.
6. Interface themes: seven themes of 43 pieces each; only Heartwood is the
   reference. The others follow it in shape and differ only in colour.

## 12. How to check a picture

1. `python3 tools/style/preview.py context SHEET --frame WxH out.png`: it
   beside the ground, the player and a crate, at 1x and 3x.
2. `python3 tools/style/check_style.py SHEET --kind KIND`: outline,
   colours, noise, clipping, ground line.
3. For ground: `python3 tools/style/preview.py tiles ROW out.png`.
4. Before committing: `python3 tools/style/preview.py compare PATH out.png`.
