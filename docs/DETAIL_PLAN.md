# The detail pass: every part of the game, deeper and more satisfying

The goal is for everything to feel hand-made, readable and rewarding. Each
phase takes one area of the game, adds detail and adds "juice" (feedback that
makes actions feel good). Each phase ends with tests, in-game captures and a
commit.

## Phase 1: Clans and banners (done)
- **Pixel banners** (32 x 44, drawn at whole-pixel scale):
  - 6 shapes, 16 cloth colours, 12 divisions (per pale, chevron, quartered, checky, ...) with a second colour.
  - 28 hand-drawn emblems in any colour, 4 trims, 5 pole tops.
  - Shaded cloth with folds, and a wave animation in whole-pixel steps.
- **Banner editor:** live preview while founding a clan; the founder can change it later. A random-banner button.
- **Banners everywhere:** clan lists, the clan page, rankings, the hub, and a placeable clan banner in the world (craftable).
- **Clan moments:** a level-up fanfare with the banner, and a member joining announced to the clan.

## Phase 2: Combat feel (done)
- Hit stop on heavy blows, impact frames and white flashes, directional knockback dust, screen shake tuned per weapon.
- Weapon trails per weapon type and rarity. Crit and kill sounds stacked with pitch variety.
- Combo counter with escalating feedback, finisher slow-motion, boss stagger bars.
- Better enemy telegraphs: wind-up poses, ground warnings that read at a glance.

## Phase 3: Loot and items (done)
- Loot bursts with rarity-coloured beams, spin and bounce, and a rarity sting sound.
- Item tooltips with compare arrows, stat bars and the item's story line.
- Inventory feel: hover lift, drag shadows, satisfying stack merges, sort animation.
- Upgrades, enchants and gem sockets get forge animations and sparks.

## Texture pass (Phases 4 to 12)

Every texture redrawn to the standard of the reference packs (Assets,
WorldDesign and UI zips): richer hue-shifted ramps, clear light from the
top left, readable silhouettes, deliberate dithering only where tones meet,
and more hand-placed detail. The references guide the look; every pixel is
our own (drawn by the generators in tools/). Each phase uses the 2D-art
skills (pixel-art fundamentals, palettes, seamless textures, tile design,
environment design, character design, VFX) and ends with captures side by
side with the old art, tests and a commit.

## Phase 4: Ground, grass and paths (done)
- Grass, dirt, sand, snow and the other ground tiles: 5-tone hue-shifted ramps, tufts and pebbles placed by hand, no visible repeat.
- Roads and paths like the road-tile references: cobble, flagstone, packed dirt and gravel, with worn edges that blend into the grass.
- Transitions between grounds: blob/Wang edges with dithered seams.

## Phase 5: Rocks, cliffs and stone (done)
- Boulder and rock sets in grey and earthy stone: rounded light, cracks, moss caps.
- Cliff faces and raised-ground edges with strata, overhangs and roots.
- Gravestones, standing stones and rubble.

## Phase 6: Trees, bushes and plants (done)
- Round, leafy bushes in many sizes and greens; flowering shrubs.
- Trees with layered crowns and clear light, per biome (oak, pine, birch, palm, dead, autumn).
- Ferns, grasses, flowers and crops redrawn to match.

## Phase 7: Buildings (roofs, footings and eaves done; interiors still to do)
- Cottages with stone bases, timber frames and tiled or thatched roofs; towers, wells and market stalls, like the WorldDesign references.
- Roofs with shingles and moss, chimneys, window light at night, ivy.
- Interiors: wooden and stone floors, walls with trim, rugs.

## Phase 8: Props and furniture (done: treasure-chest grades)
- Barrels, crates and chests (several treasure-chest grades), carts, signposts, fences, tables and benches.
- Dungeon doors, portals, banners, fire and braziers.

## Phase 9: Dungeons and caves
- Dungeon wall and floor sets (brick, carved stone), doorways, stairs, torches, cobwebs, bones.
- Cave walls with stalactites and crystals.

## Phase 10: Items and weapons
- Weapon icons redrawn with clearer shapes and metal ramps (swords, axes, spears, bows, staves).
- Potions, food, materials, books and gems with more detail.

## Phase 11: Creatures and characters
- Monsters and animals redrawn with fuller animation sets (idle, walk, attack, hurt, death), like the creature-sheet references.
- Villagers and the player's races refined.

## Phase 12: Interface art
- Book-style panels, tabs, rulers and progress bars, round icon frames and skill-tree nodes in the Heartwood look, after the UI references.

## Phase 13: Gathering, crafting, professions
- Gathering with hit stages, chips and debris per material, and a "perfect strike" timing bonus.
- Crafting quality rolls (crude to masterwork) shown with a small forge minigame.
- Profession level-ups with their own badge art. Work-order board props in villages.

## Phase 14: World life
- Denser and more varied props per biome, ambient creatures, and villagers with daily routines (work, eat, sleep).
- Village markets with stalls, chimney smoke, lit windows at night.
- Weather that changes the world: puddles, mud tracks, snow drifts, wind on grass.

## Phase 15: Characters and monsters
- More animation frames (idle fidgets, hurt, victory poses).
- Gear that changes the silhouette more at higher tiers.
- Monster variety per biome: palette variants, elites with visible auras, boss intros.

## Phase 16: Interface everywhere
- Finish the Heartwood style on every screen: no leftover dark-only colours.
- Screen transitions, button press depth, hover sounds, number roll-ups.
- A notification feed that groups and animates what you earn.

## Phase 17: Quests and story
- Voice in the text: dialogue portraits, a choice for every important quest.
- Quest rewards shown as they are earned, chapter-end cutscenes in pixel art.

## Phase 18: Multiplayer
- Party HUD (members' health), pings on the map, emotes.
- Clan halls (a building for the clan's base) and clan quests.

## Phase 19: Polish and performance
- Audio pass (mixing, more variations), performance profiling, phone layout check.
