---
name: hth-art-pipeline
description: Regenerate or change Hall Through Heart's art safely. Knows which Python tool writes which sheet, the order they overwrite each other, which runs are slow or random, and how to verify a regenerated sheet before committing. Use whenever editing anything in tools/ that draws art or any file in assets/.
---

# Hall Through Heart art pipeline

All art is drawn by Python tools in `tools/` (PIL, numpy) into `assets/`.
Change the tool, run only the part you need, check the result, and commit the
tool and the sheet together. Never hand-edit a generated PNG without also
changing its tool, or the next run undoes it.

## Who writes what

| Sheet | Tool (run from repo root) |
| --- | --- |
| `assets/tiles/terrain.png`, `fringes.png` | `python3 tools/generate_art.py tiles` (painters in `tools/generate_ground.py`, second pass `tools/ground_v2.py`, third pass `tools/ground_own.py` which now draws every land row and the water rows in the calm style: flat tile edges, soft patches inside, few chunky details; preview with `python3 tools/ground_own.py --preview OUT [names] [zoom]`) |
| `assets/tiles/shores.png` | `python3 tools/generate_shores.py`, always **after** terrain (it copies terrain pixels) |
| `assets/tiles/floors.png`, `cliffs.png` | `tools/generate_floors.py`, `tools/generate_cliffs.py` (calm style: no per-pixel grain, few chunky cracks and stones) |
| Hand-drawn monsters `assets/sprites/enemies/<name>.png` | `python3 tools/monsters/__init__.py NAME` (preview: `--preview DIR NAME`) |
| Rig monsters, wildlife | `tools/generate_animals.py` (`monsters()`, `main()`); it skips every name in `monsters.NAMES` (`HAND_DRAWN`), the shore crab and marsh toad included. `monsters()` also writes `scripts/enemies/drawn_sizes.gd`: every hand-drawn monster is listed there at its table size, so the game shows it unstretched |
| Beasts, birds, predators | `tools/generate_beasts.py`, `generate_birds.py`, `generate_predators.py` |
| Mounts | `python3 tools/generate_mounts.py` |
| People, layers, looks | `tools/generate_people.py` (**very slow**, over 25 min) |
| Goblins, minions (`goblin`, `goblin_raider`, `goblin_chief`, `bound_archer`, `familiar`, `risen_dead`), spiders, humanoids and undead (`rotten_corpse`, `dune_mummy`, `heartsworn_knight`, `bone_archer`, `masked_noble`, `matron`, `rot_cultist`, `crimson_fiend`, `cinder_imp`, `void_stalker`), slimes, spirits and flyers (`bog_slime`, `magma_slime`, `ember_wisp`, `ghost`, `ash_wraith`, `void_eye`, `carrion_bat`, `storm_harpy`, `spore_shambler`; the slimes share `slime_body.py`; the bat and harpy are three-quarters from the front so the wings read, span kept within 44 px), beasts and big monsters (`frost_wolf`, `rot_hound`, `dire_boar`, `thorn_stalker`, `bog_lurker` on `beast_body.py`, which paints them with the approved wildlife painter `animals_own.py` from a `generate_beasts.beast()` spec and lays each monster's own parts over it, so they are wildlife-sized; `sand_scorpion`, `shore_crab` (three-quarters from the front), `marsh_toad`, `veinheart` on their own Pic; `crag_golem`, `frost_troll`, `treant` on `biped.py` at SIZE 128, drawn in 96 and padded with `P.pad`) | Drawn in `tools/monsters/` like the other hand-drawn monsters, on shared skeletons: `biped.py` (walkers), `goblin_body.py`, `spider_body.py` (`biped` spec `digi=True` gives toe-walking legs with a raised hock), painted with `tools/monster_paint.py` (the beasts' look: lit forms, coloured outlines). `generate_goblins.py`, `generate_minions.py` and `generate_predators.py` skip names in `monsters.NAMES`. Preview: `python3 tools/monsters/__init__.py --preview DIR NAME` |
| House style of every monster sheet (`MONSTERS` in `tools/monster_restyle.py`) | `python3 tools/monster_restyle.py [name ...]`: crops to the 9 rows the game plays, turns black outlines and seams into dark tones of the colour they edge, darkens unlined rims, and merges colours to 22 per frame sheet-wide. `monster_kit.save`, `generate_goblins`, `generate_minions`, `generate_predators` and `generate_animals.monsters()` call it themselves; `generate_back_views.py` skips these sheets. Clipped frames are fixed in the poses, not here |
| Trees, bushes, all small flora (flowers, grass, mushrooms, stones, ground decals 42-51, ferns) | `python3 tools/trees_own.py` (it ends by running `tools/small_own.py` for small-sheet indices 5-58; decals there have no outline on purpose): drawn by code in the reference pack's look (`hth-dimraeth-reference`); runs last inside `generate_trees.main()` and `write_flora_sheets()`. Then run `tools/generate_felling.py` (it reads the sheets). Season data for autumn oak, cherry and red maple in `scripts/effects/seasons.gd` is measured from the pictures. Never convert a reference image into the sheets |
| Tall and small flora, bushes | `generate_flora.write_flora_sheets()` (import with `tools/` on `sys.path`) |
| Houses, castle | `python3 tools/generate_houses.py`: every house, goblin tent and the castle are drawn by `tools/buildings_own.py` (own code, reference-pack look: tiled roofs seen from above, coloured 1 px outlines). It records each house's door, chimney smoke and footprint and writes `scripts/world/house_art.gd`: check it did not change unexpectedly. Preview: `python3 tools/buildings_own.py --preview OUT human\|elf\|dwarf\|goblin\|structures [indices] --zoom N` |
| Structures | `python3 tools/generate_structures.py` (drawn by `tools/buildings_own.py`; doors and footprints come from its fixed `STRUCTURE_GROUND` table; writes `scripts/world/structure_art.gd`) |
| Ruins of the dead god, Saint Lull's manor | `python3 tools/generate_ruins.py` (`ruins.png`, 160x144 cells, foot row 136) and `buildings_own.manor_art()` (`manor.png`, 128x128, also saved at the end of `generate_flora.py`): both drawn by `tools/buildings_own.py` |
| Decor | `generate_flora.write_decor_sheet()`: the buildings (manor, farmhouse, ruined_tower, waygate) are drawn small by `tools/buildings_own.py` (`SMALL_DECOR`), every other decoration by `tools/decor_own.py`, whose drawings for most pieces are now replaced by `tools/decor_redraw.py` (decor #0..93, painted with `tools/props_kit.py`; preview `python3 tools/decor_redraw.py --preview OUT [names]`) and `tools/props_own.py` (own code, reference-pack look: chunky wood, coloured 1 px outlines, wider drawings narrowed by dropping repeated columns, never resampled); the rest still from `generate_props*.py`, `props_topdown.py`. Then run `tools/generate_fire_props.py` (it lights the decor art where its flames sit, so keep wicks and bowls in place) and `tools/fit_one_tile.py`. Preview: `python3 tools/decor_own.py --preview OUT [names] --zoom N` |
| Turned pieces, chests, banners, and pillar/wall/chests/altar/ladder/table/bed/door/campfire/totem in `props.png` (its cave, portal and house come from `buildings_own.SMALL_ART`) | `tools/decor_own.py` (`write_others()` rewrites all four sheets at once; `generate_turned.py`, `generate_chests.py`, `generate_banners.py` and `generate_art.py` call it too). The drawings themselves (chests, turned pieces, fence, palisade, bench, chair, banner, elf_hanging, brazier, lantern, candles, torch, wall_torch, fireplace and the props.png pieces) are in `tools/props_own.py`, painted with `tools/props_kit.py` (blocks with a lit top, front and side plane; bevelled planks, stone courses, straps with rivets, cloth folds); it patches `decor_own` when imported. Preview: `python3 tools/props_own.py --preview OUT chests turned art fire` |
| Item icons | `python3 tools/generate_item_icons.py` (one routine per item in `tools/item_icons/`, painted with `tools/icon_kit.py`: each part lit as a rounded form from the upper left in a few clean tone areas (`_volume`: light, base, shade, one small highlight spot, the deep tone only on the edge turned away; lone pixels take their neighbours' tone), hue-shifted ramps (warm yellow lights, cool violet shadows, shadow tones never near-black), one coloured 1 px outline all round (a dark tone of each part's own colour; `LIT_OUTLINE` lightens the upper-left side but the user found it too rough), seams in the darker part's deep tone, colours merged to 16 per icon, the picture moved or one repeated line dropped so its outline fits the frame; small versions by `tools/icon_small.py`, 10 colours). Groups being redrawn by hand (the user's chosen look) use `tools/item_icons/hand.py` instead of the kit's automatic shading: every tone placed per pixel or per row (`rows`, `part` with a tone function, `run`/`across` for blades on the diagonal x = 31 - y, `_axe_head(side=-1)`, `guard`, `blob`, colour sets such as `STEEL`, `GOLDC`, `WOODC`); the kit still adds outline, seams and the colour limit. Done so far: weapons, tools, armour (`cyl`, `dome`, `bezier` for upright and round bodies), gems (`gems.py` facet maps: a function per cut giving each facet a tone by the way it faces), materials (`materials.py`: rocks cut into planes, `_bar` ingots, `_log` logs; `crystal` in hand.py), drops (`_pelt` hides with scattered fur tufts — use a scrambled hash, a linear one draws stripes; `tube` for bones, horns, tongues; `lumps` for fleece), raw food (`food_raw.py`: `_fish` side view with fins behind the body, meats with marbling and fat rims), cooked food (`food_cooked.py`: `_plate`, `_bowl`, `_tart`, `_board`, `_drumstick`, `_steam`), drinks (`drinks.py`: `_glass` vessels, liquid lit as a round form with a bright surface line), plants (`plants.py`: `_leaf` lit on the half facing the light with a pale midrib, `_cap` and `_stalk` for mushrooms, `_ear` for wheat, `_seed` for flat seeds), furniture (`furniture.py`: `_box` for things seen a little from above with a bright top, lit front and shaded side, `_post`, `_rail`, `_stones`, `_flame`; `leaf` now lives in `hand.py`), blocks (`blocks.py`: `_cube` lays one texture across top, front and side with the top a tone lighter and the side darker; `_slab` for corner-on ground blocks, `_floor` for floor tiles, `_courses` and `_stones_cells` for laid and round stones), relics (`relics.py`: `_stone` bevelled rune stones, `_carve` glowing carved signs, `_glow_line` cracks of light; `flame`, `feather` and `halo` now live in `hand.py`; keep glows two pixels inside the frame so they stay clear of the edge at 16 px), and gear (`gear.py`: every icon passes through `_fit`, which slides a finished picture back inside the frame; `_saddle` side-view saddles, `_roll` cloth rolls, `_band` tilted rings, `_key`, `_coin`, `_glove`; the old hand-drawn 16 px whistles and rowboat were dropped from `small16.py` because the halved new drawings read better). Preview a group: `python3 tools/item_icons/__init__.py --preview OUT GROUP`. `tools/generate_touch_icons.py` shares the kit but calls `image(legacy=True)`, sets `icon.volume = False` and uses `legacy_ramp` until the interface is redone: check `touch.png` keeps its pixels (compare pixel arrays; `ImageChops.difference(...).getbbox()` only sees alpha on RGBA) |
| One-tile-wide fitting of `decor.png`, `decor_lit.png`, `props.png`, `chests.png`, `decor_turned.png`, `banners.png`, `fire_props.png` | `python3 tools/fit_one_tile.py`, called at the end of every tool that writes one of them. A fitted sheet carries a PNG text mark (`hth_fitted`) and is never fitted twice; the change made to each prop is kept in `tools/style/fit_plans.json` so its lit and burning frames match. To change which things may be bigger than a tile, edit `BIG_DECOR` / `BIG_ART` there |
| `nodes.png` | Owned by the newer rock kit; the full `generate_art.py` run writes older art over it. Restore it if a full run touches it. |

`python3 tools/generate_art.py` with no argument runs nearly everything and
takes over 30 minutes; do not use it to change one thing.

## Known traps

* **Randomness.** Some tools seeded with Python `hash()` of text give different
  art on every run. Seed with integers or `zlib.crc32`. After any run,
  `git status` and look at every changed sheet: a sheet you did not mean to
  touch has either random noise (restore it with `git checkout`) or was out
  of date with its tool (look at old and new and decide).
* **Order.** Shores depend on terrain; trees_topdown overwrites
  generate_trees; generate_animals overwrites the hand-drawn creatures it
  shares names with.
* **Frame clipping.** After drawing a creature, check that no frame touches the
  frame's sides or top: `python3 tools/style/check_style.py SHEET --kind creature`.
* **Sizes.** The game reads sheets by fixed frame sizes and row counts
  (`scripts/enemies/enemy_db.gd`, `scripts/world/flora.gd`, `prop.gd`,
  `house_art.gd`, `structure_art.gd`, `drawn_sizes.gd`). A sheet that
  changes size breaks the game.
* **In-place pixel passes** (outline greening, recolours) must collect the
  pixels first and change them after, or the change floods from pixel to pixel.

## Verify before committing

1. `git status`: only the sheets you meant to change, plus their tools.
2. `python3 tools/style/preview.py compare PATH out.png --frame WxH` and look at it.
3. `python3 tools/style/check_style.py PATH --kind KIND`.
4. Every GDScript you touched parses: `gdparse FILE` (`pip install "gdtoolkit==4.*"`).
5. Commit the tool change and the regenerated sheet together, with a
   message saying what was wrong and what it looks like now.
