# Hall Through Heart: the style guide

> **Superseded (December 2026).** The cute restyle below was replaced by the dusk forest look of `docs/style/target.png`. Its style rules (cute/chibi, plum outline, 2-3 tone shading, bright palette) no longer apply; follow `.claude/skills/hth-dusk-forest-style/SKILL.md`. Only the general craft rules here still hold.

The one definition of how the game looks. Every new or redrawn picture
follows it; when it and an old picture disagree, the picture is wrong.
The pixel-art craft rules are in `.claude/skills/hth-pixel-art/SKILL.md`;
this guide fixes the numbers. The palette is `tools/style/palette.py`
(swatches in `docs/style/palette.png`); `tools/style/check_style.py`
measures a sheet against these rules and `tools/style/preview.py` shows art
the way it is seen in play.

**The cute restyle (December 2026).** The user chose a new look from twelve
reference images, kept in `docs/style/references/` (look at them before
drawing). Their decisions: a cute, bright, chibi world and cast; **monsters
stay threatening**; world art at a middle level of detail (like
`01_forest_log.jpg`); the strong dark outline on characters and items only.
We take the references' traits (proportions, outline, shading, mood), never
their characters or designs.

## 1. The look in one paragraph

A cosy, bright, cute fantasy world in clean, chunky pixel art, seen from a
three-quarter top-down camera. Ground is light and soft (mint grass,
scattered tufts and tiny flowers); trees are puffy, scalloped crowns;
houses and props are rounded and friendly. People and animals are chibi:
big heads, big simple eyes, small bodies, each wrapped in one plum-navy
outline so they pop off the ground. Shading is flat, two or three tones a
material, with a single glossy highlight. Monsters are the exception the
eye is drawn to: deeper, more saturated colours, glowing eyes, teeth and
spikes, so danger reads at a glance against the soft world. Colour carries
place (each biome has its own hue family) and meaning (rarity, danger,
magic); it is never noise.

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

## 3. Viewpoint and proportions

* **Three-quarter top-down** for the world: ground is seen from above;
  buildings, props, furniture, trees and rocks show their front face and
  their top (a roof's slopes, a table's top, a crate's lid).
* **Actors** (player, people, monsters, animals, mounts) are drawn facing
  right with a three-quarter turn toward the camera, so both eyes show (the
  far limbs a shade darker); the game mirrors them to face left. Spiders,
  crabs and other flat crawlers are drawn from above.
* **Chibi people and animals**: about 2 to 2.5 heads tall. On the 32 px
  player the head is 13-15 px tall and as wide as the body or wider; the
  body is a soft rounded block; arms and legs are short and simple (hands
  are 2-3 px mitts, feet 3-4 px nubs). Animals are round: a head and a
  bean body, ears and tails carry the species.
* **Faces**: eyes are the face. 2 px wide by 2-3 px tall in OUTLINE plum,
  with one 1 px white glint on the lit (upper-left) side for open eyes; arcs
  (^ ^) for happy or asleep; a 1-2 px mouth; a 1-2 px blush on the cheeks
  (`blush` ramp) for people and friendly animals.
* **Monsters** keep their own anatomy and may be lean, hunched, spiky or
  huge. They can borrow the big head, but never the friendly face: brows
  slant inward, eyes glow (`menace` ramp, yellow to red), mouths show teeth.
  Bosses follow `tools/bosses/` and the boss skills.
* Items and icons are drawn flat-on, at a slight angle, centred, chunky and
  slightly rounded.

## 4. Light and shadow

* One sun, from the **upper left**. Lit planes face up and left; shade is
  on the right and underneath. No rim lights from other directions except
  a thing's own glow (fire, magic, fireflies).
* Shadows are explained by shape: under a roof's eave, under a canopy,
  under a ledge, at the foot of a wall. No airbrushed fades, no
  corner-to-corner gradients.
* Ground contact: a flat, soft ellipse of black at about 30 % (alpha 70-90),
  under the thing's foot, wider than tall. The game adds the long sun
  shadow itself; do not paint one.
* Glow is a soft round halo: a pixel or two of the brightest tone, one ring
  of the next, then (for wisps, fireflies, lanterns) a separate
  translucent disc drawn by the effect, not baked into the sprite.

## 5. Outline

* **Characters, creatures, items and pickups: one OUTLINE colour**,
  `#2a2140` (deep plum-navy, `OUTLINE` in the palette), 1 px, all the way
  round the silhouette. Never pure black. The same colour draws the eyes
  and the few interior lines that separate parts (an arm over the body, a
  hat brim over the face); keep interior lines few.
* **World art (ground, trees, bushes, rocks, houses, props, decor): no
  shared outline.** Each part is edged in the deep tone of **its own
  ramp**: leaves in their darkest green, bark in deep bark, stone in deep
  stone, a roof in its deep clay. This keeps the world soft and lets the
  cast stand out (references 01, 02, 11).
* One pixel, once: never an old outline plus a new one.
* Ground tiles, ground cover, effects, glows and the UI's inner fills have
  no outline. `INK` (`#0c0a10`) is only for materials that are themselves
  near-black (tar, void, an open maw).
* `check_style.py` checks both rules by kind (`creature`, `big`, `boss`,
  `critter`, `item`, `item16`, `icon` need OUTLINE; the rest their own deep
  tone).

## 6. Colour

* Take colours from the palette's ramps (`tools/style/palette.py`): each
  material has five tones, deep / shade / base / light / shine,
  hue-shifted (cool shadows toward teal or plum, warm lights toward
  yellow). Do not invent a near-duplicate of a palette colour.
* **Flat and few tones.** Use 3 tones per material (shade, base, light) in
  small things and characters, at most 4-5 in large things (trees, houses,
  bosses). The shine tone is a glossy highlight of a few pixels (a slime's
  wet spot, an eye glint, a metal edge), never a band.
* The world is bright and soft; saturation is moderate and values are
  light. **The strongest saturation and darkest values are reserved** for
  monsters, pickups and gameplay cues, so they read against the world.
* **Protected colours** (`SEMANTIC` in the palette): rarity (grey, green,
  blue, purple, orange, red), interface text, gold, good green, danger red,
  info blue. Decoration does not use them at full strength.

## 7. Shading and texture

* Shade in **clusters**: big flat areas of one tone, at least 2 x 2 px,
  shaped by the form. Round things get a crescent of shade on the lower
  right and one highlight on the upper left. No pillow shading (darkening
  all edges evenly), no banding, no gradients.
* Texture is drawn as **features**, sparingly: a grass tuft (a 3-5 px "v"),
  a tiny four-petal flower, a shingle course, a moss patch, a knot. Middle
  detail: enough that a log has moss and flowers on it, never so much that
  the surface turns busy. A lone pixel unlike all its neighbours is noise
  and is removed unless it is a glint or a seed.
* Dither only in an ordered 2x2 pattern, only where two large areas meet,
  at most 2 px wide. Most edges between areas are hard and scalloped.
* Hard rule for ground tiles: seamless against every variant of their own
  terrain; big shapes (pools, patches) stay inside a tile; no motif that
  stamps the same in every tile of a 4 x 4 patch.

## 8. Per kind

| Kind | Rules beyond the above | Owning tool |
| --- | --- | --- |
| Ground | Light, low-contrast base of 2-3 tones; 12 variants per terrain (6 plain, 6 with one feature: a few tufts, a flower or two, a pebble); patches (pink grass, sand) have soft scalloped edges; 3-6 colours. | `tools/generate_ground.py`, `tools/ground_v2.py` |
| Trees, bushes | Puffy crowns built of stacked round scallops (broadleaf: a cloud of 4-7 lobes; pines: 3-4 tiers of scalloped skirts), each lobe lit on its upper left with a light rim, the underside in shade; short thick warm-brown trunks with a root flare; edged in their own deep tones; 4 sway frames moving the whole crown. | `tools/trees_own.py` (last step of `generate_flora.write_flora_sheets()` and `generate_trees.main()`) |
| Houses, structures | Rounded, friendly shapes: soft roof edges, chunky tiles or thatch, a big readable door, warm-lit windows; front wall square to the camera, roof seen from above, eave shadow on the wall; edged in their own deep tones. | `tools/houses_topdown.py`, `tools/generate_structures.py` |
| People, animals | Chibi (section 3), OUTLINE edge, 3 tones per part, faces as in section 3; ground line on the frame's row 72 (row 88 in 128 frames). | `tools/generate_people.py`, `tools/generate_animals.py`, `tools/mounts_own.py` |
| Monsters | OUTLINE edge, deeper and more saturated ramps (`hide_*`, `menace`), glowing eyes, teeth, spikes, a jagged silhouette; up to 4-5 tones for the main body. | `tools/monsters/`, `tools/bosses/` |
| Items | Centred, filling 26-30 of 32 px, chunky and slightly rounded, OUTLINE edge, 3 tones per part, one glint. One item, no background. | `tools/generate_item_icons.py`, `tools/item_icons/` |
| Props, decor | Sized by the scale table, rounded and friendly, front and top visible, standing on the frame's bottom, edged in their own deep tones. | `tools/props_topdown.py`, `tools/generate_props*.py` |
| Effects | Frame animations, no outline, transparency kept, soft round glows, brightest at the source. | `tools/generate_fx.py`, `tools/generate_fire*.py` |
| Interface | One style; to be restyled after the world (section 12). Normal / hover / pressed / disabled checked side by side. | `tools/ui_own.py`, `tools/generate_ui.py` and `assets/ui/` |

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
props (one local hue at least). See `BIOMES` in the palette for each
biome's ground base:

| Biome | Family |
| --- | --- |
| Withered Fields | warm olive and straw |
| Gloomwood | teal forest, mint clearings |
| Rotmire | moss and murky green water |
| Mudflats | wet umber, puddles |
| Ashen Waste | warm ash grey, ember orange |
| Cinderlands | burnt brown, glowing orange |
| Mountains | lilac-grey stone, lichen yellow-green |
| High Peaks | cool grey, snow white |
| Frostfields | snow white, ice-blue shadow |
| Frostpine | teal pine, rust needles |
| Pale Flats | salt white, cream |
| Thornheath | brown heath, berry red |
| Crimson Moor | heather pink, peat |
| Sporewood | plum and lilac, pastel caps |
| Tar Mire | black pitch, oily sheen |
| Bone Desert | sand ochre, bleached bone |
| Voidscar | black violet, void glow |

The dark biomes stay darker than the rest but are never black, and still
get visible shapes inside them.

## 11. References

`docs/style/references/` (not imported by Godot):

| File | What to take from it |
| --- | --- |
| `01_forest_log.jpg` | The target detail level; teal pines in scalloped tiers, mint ground, moss and flowers on wood, firefly glows |
| `02_village_farm.jpg` | Houses: chunky roof tiles and thatch, warm windows, fences, crops in rows (we stay a little simpler) |
| `03_blossom_pastel.jpg` | Cloud-shaped crowns, scalloped ground patches, a soft pastel palette |
| `04_slimes.jpg` | Glossy flat shading, the plum outline, minimal faces |
| `05_creature_sheet.jpg`, `07_cute_meadow_monsters.jpg` | Faces and expressions; chunky readable silhouettes |
| `06_animal_turnarounds.jpg`, `08_costume_animals.jpg` | Chibi animal proportions and turnarounds |
| `09_mushrooms.jpg` | Round cute bodies; how a cute shape is made menacing with brows, spikes and colour |
| `10_handheld_town.jpg` | Bright ground with flowers and clean paths; flat shadows under actors |
| `11_witch_meadow.jpg` | Light ground, tufts and flowers, a small chibi player in the world |
| `12_goblin.jpg` | A chibi goblin that is still mean: proportions, outline, 3-tone shading |

## 12. The restyle: order of work

The restyle replaces the older "slightly dark fantasy" look. Work goes by
how much of the screen each group covers, so the game looks consistent as
early as possible. Each group: draw one, show it, then the rest the same
way.

1. **Test screen** (one Gloomwood or Withered Fields view): one terrain's
   ground tiles, the player, a tree and a bush, one house, a few props and
   a goblin. The look is settled here before anything else.
2. Ground tiles and terrain edges, all biomes.
3. Trees, bushes and flora.
4. The player and people (all layers and looks).
5. Houses and structures.
6. Props and decoration.
7. Animals and mounts.
8. Monsters, then bosses (they keep their menace; mainly outline, ramps
   and shading).
9. Item and ability icons.
10. Interface themes.
11. Effects.

Art from before the restyle is still in the game until its group is done;
`check_style.py` reports its outlines as off.

## 13. How to check a picture

1. `python3 tools/style/preview.py context SHEET --frame WxH out.png`: it
   beside the ground, the player and a crate, at 1x and 3x.
2. `python3 tools/style/check_style.py SHEET --kind KIND`: outline,
   colours, noise, clipping, ground line.
3. For ground: `python3 tools/style/preview.py tiles ROW out.png`.
4. Before committing: `python3 tools/style/preview.py compare PATH out.png`.
