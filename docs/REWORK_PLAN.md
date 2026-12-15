# Hall Through Heart: the great rework plan

Everything asked for in the last request, plus the work already agreed
(the rest of the 10 small changes, the 4 medium systems and the 3 big
ones). Each phase is committed and pushed on its own, with tests passing
and in-game captures checked before it is called done.

How art is made from here on: no shared "one function draws forty
things" generators. Every texture gets its own drawing routine, written
for that one thing, pixel by pixel, and checked at 4x zoom before the
next one starts. Shared code is only allowed for the palette, the
outline pass and the lighting direction, so the style stays one style.

---

## Phase 1: bugs and quick fixes (first, they hurt every session) — done

| # | Problem | Cause found | Fix |
|---|---|---|---|
| 1.1 | Attacks sometimes do nothing for a while | `HudMenuButton.hovered` is only cleared by `mouse_exited`; if the hotbar is hidden or re-laid out under the mouse it stays true and blocks attacks. Clicks near your own builds are also eaten by "take it down" even when that fails. | Re-check the hover each frame against the real rects; a failed take-down no longer swallows the swing; only take things down with an explicit hold, not a plain click. |
| 1.2 | Two things placed on one spot in structures | `structures.gd` `_decor()` has no occupancy check; random rubble, crates and bones land on chests, statues, walls; village lanterns land on house doors. | One cell register per structure/village; every prop asks it first and picks the next free cell. |
| 1.3 | Players can place a block where one already is | `placement_problem` skips flat kinds and never looks at the `my_buildings` group or wall cells. | Check every placed record (flat and walls included) per cell. |
| 1.4 | Walking "behind" farmland, rugs, floors | Flat things go through the y-sorted decor path and are added to the occlusion fader, so they go see-through. | Flat decor always on the ground layer (z below actors) and never an occluder. |
| 1.5 | Fire looks doubled/glitched on lanterns, braziers, torches, candles, fireplaces, altars | The art already has painted flames and an animated flame is drawn over it, misaligned. | Redraw those props without painted flames; place the animated flames exactly on the wicks/bowls. |
| 1.6 | Guard/hunter bow faces the wrong way | The bow art is drawn backwards and gripped by the wrong limb. | Redraw the held bow (string toward the body, belly outward), grip on the wrap; enemy archers face their target while winding up. |
| 1.7 | Bosses summon without limit | No cap on boss "summon" or its handlers. | At most 6 living adds per boss (8 for world bosses), adds count down when they die, adds never inherit "summoner". |
| 1.8 | Combat style and magic slots look empty in the inventory | They are not items; the inventory never asks for the style/school icon. | Show the style's and the school's icon and name there (as the hotbar does). |
| 1.9 | Evolution looks never show | The race "design" overwrites the evolution's look. | Apply evolution looks after the design (and see Phase 6 for real evolution art). |
| 1.10 | Abilities badge never shows, Class ignores its points | `abilities.unspent_points()` does not exist; class badge only checks level 10. | Real badges for: class points, second class at 75, abilities, evolution ready, mastery milestones, pets points, Pact attribute points, talents. |
| 1.11 | Bond buffs all show one picture and say "bond" | Hard-coded "blessing" icon; buff bar prints "bond" for any lasting buff. | Every bond gets its own icon (drawn one by one) and shows its own short name. |
| 1.12 | Map follows badly, minimap terrain jumps and lags behind its icons | Minimap image is rebuilt on tile change every 0.3s and drawn fixed; the big map rebuilds the whole image on every drag. | Minimap scrolls smoothly with the player; the map renders once into tiles and drags by moving them; follows the player while open. |
| 1.13 | Movement feels jittery, pixel by pixel | 60 Hz physics with no interpolation, smoothed camera rounded separately, 3.33 px steps. | Turn on physics interpolation, move the camera in the physics step and snap the whole view once, whole-pixel speeds; check at 60/120/144 Hz. |

## Phase 2: balance — done

- **Attributes**: 5 points per level (was 3); older characters get the 2 extra per level they already reached. Each attribute caps at 1200, gear bonuses included; points over the cap in old saves come back to spend.
- **Critical chance**: hard cap 50%. Luck gives 0.05% per point (+5% at 100 luck, at most 25% from luck at 500; it was 1% per 2 points, and before that reached 50% at 33 points). Hunter's Mark 20% -> 8%, Shadow Dance and Perfect Dodge 30% -> 10%, Eclipse 25% -> 10%; the crit gear roll grows a quarter as fast with level.
- **Boss XP**: a boss is worth half a level at its own level, an ancient 15% (before: 6 levels at level 5, a third of one at 400). Champions 9 -> 6 kills' worth, elites 3.75 -> 3. Every kill is scaled by the level gap: from 4 levels below you it drops 12% a level (to a tenth); above you +5% a level (to +50%). A boss's adds give a quarter.
- **Boss fights**: boss health halved. A player with no talents and a rare sword of their level now needs about 130 s at any level (it was 260 s); with abilities, talents and buffs that lands near 45-90 s.
- **Gates**: at most 2 open, about one every 3 days, red gates half as common. A hunter rank: gates never open above it, and they are more often one or two ranks below it; clear 3 gates of your rank (and be of the level) to rise. Gold about a third less, fewer items, keys half as often.
- **Player power**: instead of multiplying groups (which would have made it stronger), every summed percent bonus to damage, magic, health and armour softens past +100% (it can climb to +250% at most). Rarity power 4.0 -> 2.6 at mythic (1.2 / 1.45 / 1.75 / 2.15 between). Foes past level 40 gain a little extra health (x1.7 at 400).
- **Inventory**: base 200 slots; packs 12 / 20 / 35 / 50; belts 8 / 15 / 20.
- Also: archers and spitters face what they shoot at; The Pact menu shows a badge for open gates; the build palette and preview show lanterns, braziers, torches, candles and hearths lit.

## Phase 3: systems reworks — done

- **The Pact**: the Status tab is removed (it duplicates the Character menu). The Tenday Road is removed. In its place: **Trials of the Pact**, optional sworn tasks you pick when you want them (no clock running while you do other things); failing a trial you swore to costs a real price (a Pit of Atonement, a weakened heart for a day), so the punishment stays but only for what you chose. Gates and Shadows tabs stay.
- **Shadows**: only Necromancers can become a Shade Sovereign and raise shadows; other classes keep the Pact without shadows. Shadow soldiers and summons optimised: shared target search, no per-frame redraws, cached animations, idle animation only when idle.
- **Gates and dungeons**: more room shapes (pillar halls, flooded rooms, bridges, trap corridors), mini events inside, rank rewards that matter but do not break the game.
- **Boss rooms**: the last room of a dungeon, rift or gate has a great sealed door; when you step to it the door grinds open, the camera pans in on the boss, its name card shows, the door shuts behind you. The boss is held in its room (cannot chase you out).
- **Quest Book**: one page per chapter (Main Story, Combat, Magic, Classes, Crafting...) with tabs, instead of one huge dragged canvas; the Main Story is split into numbered chapters that open one after another. New colours per chapter (no more gold and purple everywhere).
- **Notifications**: every screen that can have something waiting shows a badge (see 1.10).
- **Character name**: asked for at creation; saved with the character; shown over the player like villagers' names (can be hidden in settings).
- **Evolutions** (big upgrade): every path gets, per stage, its own look (drawn), one new ability or a big unique effect (e.g. Knight stage 3: a shield wall ability; Wanderer stage 2: no stamina cost to sprint on roads), and a passive only that path has. A full table is written before the code.
- **Ego**: a big, impossible-to-miss presence: a large crown/aura effect around the player that grows with ego, a heartbeat-like screen edge pulse, a proper ego gauge next to health.
- **Building rotation**: fences, palisades, walls, benches, beds, tables, banners and more get four facings (drawn for each facing, not flipped); R rotates while placing; fences and palisades join their neighbours by themselves: rails (or stakes and rope) run only between pieces side by side, through straights, corners, T-junctions and crossings, and update when one is placed or taken away. Structure generators use the right facing (graveyard and farm fences go round properly).
- **Houses and builds look 3D when placed**: every placed house uses three-quarter art with a side wall and a roof going back (the same depth the build preview shows).

## Phase 4: art, redrawn one by one

Order chosen so the most seen things improve first.

1. **Enemies (all 34 that are not hand-built yet)** — done, each its own drawing and animation set: idle, walk, windup, attack, hurt, death, rest, plus back views. Bosses get their own larger art instead of scaled-up normal monsters.
2. **Item icons (432)** — done, one routine per item; no more 40 furniture or 35 gems from one function. Each must be recognisable at 32 and at 16.
3. **Structures and houses** — done (three-quarter top-down, like the reference house): human, elf, dwarf houses, shops, castle, tents, graveyards, shrines, towers, ruins, farmsteads, dungeon walls and doors; all three-quarter view with depth.
4. **Props and decor (94)** — done (top-down like the houses; banners animated): each redrawn with depth and a clear purpose; flags and banners get frame-by-frame cloth animation (no shearing).
5. **Trees** — done (lobed crowns in the top-down light, like the houses): each grand species drawn by its own routine with its 4 sway frames drawn anew (no shearing); the smaller trees share the same lobed crowns.
6. **Effects** — done (frame animations drawn per effect in tools/generate_fx.py): hand glows per school and style, the dark and dread auras, burn/poison/bleed/chill particles with ground crusts and drawn badges, portal swirls, gates per rank and the ego crown and ring. Spell bursts already draw shapes (flames, shards, sigils) in scripts/effects/ability_fx.gd.
7. **Terrain meeting water** — done (tools/generate_shores.py): every land has its own shore, drawn per set of sides the land lies on (one drawing per set, so corners never overlap) and per lone corner: a bank face in the land's own stuff where land lies north of the water (earth under grass, wet sand, peat, ice under a snow lip, stone, piles), a rim to the sides, a wet band to the south, a wet line and a shallow shelf; the moving foam meets it. Still to do: the straight seam where shallow water meets deep.

## Phase 5: world variety

- Done: village squares that differ (ring, market square, fountain plaza, green; picked per village); roadside life (milestones, wayside shrines, abandoned carts, travellers' camps between the signs); structures settle by roads (roadside kinds) or away from them (wild kinds).
- Done: the map shows castles, gates, goblin camps, hermits' huts, waystones of all kinds, errands (at the asker's village) and your buildings, with a Quests group in the legend.
- Done: every kind can stand mirrored, and shrines, camps, lairs, waystones, merchant camps, watchtowers, graveyards and farmsteads each have three layouts (six with mirroring); new kinds: old battlefield, hunter's lodge, witch's hut, old mine; a landmark for each country (frozen sentinel, sun dial, drowned bell, ember forge, witch ring, void spire, old king's barrow), each with a blessing for the first hand on it.

## Phase 5: done

## Phase 6: the agreed systems

- Small changes — done: trees fall away from whoever cuts them; prints in snow, sand, mud and ash last 45 s and hunters (wolves, hounds, stalkers, lynxes, bears, jackals) follow a fresh trail; rain rings on open water, and fish bite faster and better in the rain; Shift over loot on the ground names it and compares gear with what is worn (chests already compared); a flickering torchlit wash on wall faces near flames; critters already bolt from the player.
- Medium — done: named bounty marks carry one or two traits (Swift, Armored, Vampiric...) and may flee once when brought low, moving their mark on the map and keeping their wounds; weather you can use (rain and storms feed lightning and starve fire, snow feeds frost, ash feeds fire; storms, blizzards and sandstorms hide you from distant eyes; each weather says what it changes when it turns); home comfort (furnishings round your bed, each kind counted, give comfort 0-5: a longer Well Rested and a Comfort buff); seasonal world (winter freezes lakes and rivers into walkable ice, spring's snowmelt slows the fords).
- Big: Heartroots, Oaths, Caravans.

## Phase 7: performance

- Done. Shadows/summons, occlusion fader, minimap and map rendering, crop views, the player animator's redraw loop, wall rebuilds; measured before and after.
  - Wall rebuilds: walls are looked up in an index made in one pass (it was five passes for each of five cells). Loading a base of 184 walls among 1,684 records: 492 ms -> 9 ms.
  - Crop views redraw a few times a second and only on screen (every plot redrew every frame).
  - Occlusion fader: the occluders near the player are gathered a few times a second; the check runs over those, not the thousands in the world.
  - Minimap: redrawn when the player moves a screen pixel or ten times a second (was every frame); resource dots come from a list gathered twice a second.
  - Player animator: worn layers follow the body only when its frame changes; the aura ring redraws only while its spark runs.
  - Sun shadows skip their update while the source shows the same frame in the same place.
  - HUD: action bar, ego bar, stat bars at 30 Hz (a change of value still redraws at once); buff bar, compass and menu button only when something changed.
  - Chunks drop empty tile layers once built.
  - Whole-frame timings in the test container are bound by its software renderer and stay within noise (script work is 10-15 ms a frame either way); the real cost left is drawing (about 1,300 draw calls, full-screen fog and grading passes), which the graphics presets already scale.

---

## Order of work

1. Phase 1 (bugs) and Phase 2 (balance): fast, felt at once.
2. Phase 3 reworks, Pact/shadows/quests/notifications/name/ego first, then boss rooms, evolutions, building rotation and 3D houses.
3. Phase 4 art, enemies first, then items, structures, props, trees, effects.
4. Phases 5 and 6 interleaved with the art.
5. Phase 7 checks after every big piece.

Each step: code, tests (149+), captures at desktop and phone size,
commit, push.
