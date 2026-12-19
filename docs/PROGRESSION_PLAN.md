# Hall Through Heart: the progression plan

What a player goes through from level 1 to level 1200, and the level at
which every feature opens. Rules: **every feature has a level
requirement; features open in pairs at milestones; milestones are 50
levels apart** (25, 75, 125 ... 1025), so each milestone brings two new
things to learn and there is room to learn them before the next. A few
exceptions stand alone: Magic at 250 (25 levels from the milestones
either side), the Heartdeep at 1125 and the Eight Echoes at 1175. The
Heart Chamber, the finale, opens with the last beat at 1200. Building and Talents were
later moved earlier, each on its own: Building at 10, Talents at 50.

This is the plan only; nothing here is built yet.

---

## 1. How it works

- One table (`scripts/progression/unlocks.gd`) holds every feature: its
  id, name, unlock level, one line on what it gives, and the quest that
  teaches it. Every system asks `Unlocks.open(id)` before it lets the
  player in.
- **Locked in menus:** the entry shows greyed with a lock and "Level N".
  The menu wheel, the build key (B), the Pact, the map legend and the
  rest all follow the same rule.
- **Locked in the world:** the place still stands (the Altar of Magic,
  a gate, an oath stone, a caravan), but using it says "Come back at
  level N", with one line of why (lore, not a wall).
- **On unlock:** a big card ("NEW AT LEVEL 50: FARMING"), a short Quest
  Book quest that teaches it in 2-4 steps, and a small reward for doing
  it.
- **Always visible:** the XP bar's tooltip shows the next unlock ("Next:
  Waystone travel at level 75"), and the Codex has a Progression page
  listing every step, opened ones ticked and later ones shown as
  silhouettes.

## 2. Level 1: what you start with

Everything needed to play the core loop; none of it is locked:

- Moving, sprinting, dodging, fighting with your class's starter weapon
  and fists, and the first class abilities.
- Gathering (wood, stone, ore, herbs, fishing) and the crafting table,
  furnace and cooking.
- Inventory, hotbar, equipment, upgrading weapons for gold.
- Villages, merchants, villagers' errands, the Quest Book (Main Story),
  the Codex and achievements, the map and minimap.
- Your race, your class (chosen at creation) and your main profession.

## 3. The ladder

Five acts. Each act is a band of the world too: a feature's places stand
where the land's level matches its unlock level, so the world leads you
outward. The land is cut into areas, each 200 tiles deep and each a range
of enemy levels: 1-5, 6-10, ... in fives to 100, then tens to 300,
twenties to 700 and 25 at a time after (1176-1200). So the early levels
still come one per 40 tiles, and level 1200 land is about 16,000 tiles out
(it was 48,000). Monsters roll a level anywhere in their area's range.
Foes below you give less experience: x0.85 at five levels below, x0.55 at
25 below, never under x0.4 (Enemy.level_gap_factor).
Each milestone pairs two features that fit together.

### Act I: Wanderer (levels 1-175). Learn the land.

| Level | Features | What opens |
|---:|---|---|
| 10 | Building and a home | Build mode (B), walls, furniture, beds, chests, recall home. |
| 25 | Combat styles | The style teachers and styles in the first hotbar slot. |
| 50 | Talents | The passive talent tree (points banked from level 1 are kept). |
| 75 | Farming | Farm plots, seeds, watering, scarecrows. |
| 125 | Waystone travel; Treasure maps | Attune waystones and travel between them. Maps from chests lead to buried treasure. |
| 175 | Side professions; Bounties | Your two side trades (up to level 10). Village bounty boards and named marks with traits. |

### Act II: Settler (levels 225-425). Put down roots.

| Level | Features | What opens |
|---:|---|---|
| 225 | Pets; Crypts and dungeons | Taming with treats, pet levels and points. Sealed crypts, dungeon runs, great boss doors. |
| 250 | Magic | The Altar of Magic, the magic slot, schools and spells. A milestone of its own, 25 levels from those either side. |
| 275 | Gems and sockets; Mounts | Socketing gems; gem drops. Horse whistles and riding. |
| 325 | Boats and islands; Animal farming | Building boats; islands and their richer land. Lures, pens, farmhouse, breeding. |
| 375 | Ego; Festivals | The ego gauge, crown and dread aura. Festival games, the blood-moon bazaar. |
| 400 | Settlers | Villagers move into the houses you build (shops, a trainer, an elder's quest line); base raids begin. A milestone of its own, 25 levels from those either side. |
| 425 | Second class; Relics and belts | A second class and its tree. The relic bag and belt slots. |

### Act III: Warden (levels 475-675). Hold what you built.

| Level | Features | What opens |
|---:|---|---|
| 475 | Legendary hunts | Legendary items and full sets drop. |
| 525 | Village projects; Root tech | Helping villages build. Root machines and automation. |
| 575 | World bosses; The graveyard rite | World boss arenas appear; minibosses roam. Rotten corpses, the Corpse of Roots, ghosts. |
| 625 | Saint Lull's House | The orphanage story arc. (Race evolution now opens when the first boss falls, not at a level.) |
| 675 | Trinkets and artifacts; Runes and infusions | Accessory slots, artifacts levels 1-3. Rune carving and infusing gear. |

### Act IV: Awakened (levels 725-925). The heart notices you.

| Level | Features | What opens |
|---:|---|---|
| 725 | The Pact; Gates | The chapel, the System, Trials of the Pact. Gates open; hunter rank E. |
| 775 | Caravans; Echoes | Sponsoring and escorting caravans, Road Standing. Devouring, naming and wearing echoes. |
| 825 | Shadows; Monster town | The Vigil; Necromancers become Shade Sovereigns. Your named monsters settle a town. |
| 875 | Oaths; Heartroots | Oath stones, oath ranks, the Oathbreaker brand. Waking roots, veins and the held land. |
| 925 | Flight Awakening | Puzzlementson, the Trial of Panic, wings and flight. |

### Act V: Heartbound (levels 975-1200). Reach the heart.

| Level | Features | What opens |
|---:|---|---|
| 975 | The Sword Keeper; Trade House | The eight bosses' marks and the mythic sword. Your own caravans, drivers and routes (to be built). |
| 1025 | Weapon awakening; Mythic gear | The mastery-400 awakening quest (needs both). Mythic drops and crafting. |
| 1075 | (kept free) | Was the Heart Chamber, which moved to 1200 with the finale. |
| 1125 | The Heartdeep | An endless shaft at the Sanctuary: floors that grow harder, a guardian every 5th, a world boss every 10th, hoards and a deepest-floor record. |
| 1175 | The Eight Echoes | Stronger echoes of the eight great bosses rise in their own lands (stand there a while). Each falls once and leaves its key; all eight open the Heart's chamber for the final fight at 1200. Nothing resets. |
| 1200 | The Heart Chamber and the last beat | Max level: a title and a crown look. The Heart Chamber opens far out once all eight echo keys are won: the three-phase fight with the Heart, then the choice of ending (restart it or take its place), its scene, title and the end credits. Nothing is reset. |

## 4. Ladders inside a feature

Steps inside one feature keep at least 25 levels apart:

| Feature | Steps |
|---|---|
| Gate ranks | E 725, D 775, C 825, B 900, A 1000, S 1100 (and the clears to rise, as now). |
| Race evolution | Stage 1 once the first boss falls, stage 2 725, stage 3 850, stage 4 975 (with the bosses and items each already needs). |
| Item rarity in drops | Common/uncommon 1, rare 50, epic 225, legendary 475, mythic 1025. |
| Gem tiers | Chipped 275, flawed 325, flawless 375, perfect 450. |
| Oath rank | Rank 2 offers from 925, rank 3 from 975 (as well as the oaths kept). |
| Universal abilities (Tab) | One every 25 levels or more, from 25. |
| Class trees, weapon mastery, professions, pets | Keep their own scales (class levels, mastery 1-600, trades 1-100, pets 1-50); not tied to player level. |

## 5. What changes from today

| Now | Planned |
|---|---|
| Side professions at 10 | 125 |
| Second class at 75 | 425 |
| Combat style teachers anywhere | 25 |
| Talent tree from level 1 | 50 |
| The Pact chapel at 6, the Vigil at 30 | 725 and 825 |
| Gate ranks from 1, 8, 18, 30, 50, 80 | 725 to 1100 |
| Evolution stages from 8 to 160 | 625 to 975 |
| Echoes at 3, dread aura at 10 | 775 and 375 (with Ego) |
| Gems from 15, 35, 60 | 275 to 450 |
| Boss arenas at area 12-30 | Opened at 575; their arenas by land level as now |
| Altar of Magic ~500 tiles out | Out where the land is about level 250 |
| Everything else | Open from level 1 (no gate) |

## 6. Pace (agreed: 90-100 hours to level 1200)

XP needed per level grows with the square of the level, so 50 levels at
1000 take far longer than 50 levels at 50. Target time between
milestones, growing gently:

| Band | Time from one milestone to the next | Hours in the band |
|---|---|---:|
| 1-25 | 30 minutes to the first milestone | 0.5 |
| 25-225 | about 1 hour | 4 |
| 225-475 | about 2 hours | 10 |
| 475-725 | about 3.5 hours | 17.5 |
| 725-975 | about 5 hours | 25 |
| 975-1200 | about 8 hours | 36 |
| **Total** | | **about 93** |

Step one is to measure the real time per level now (kills per level at
each band, bosses, quests), then retune the curve (and kill XP) to meet
the table, then measure again.

### Feel by band (built, Leveling.BANDS)

On top of the curve, each band has its own feel. The shares multiply the
experience a level needs, the health and damage of foes of that level, and
the materials and gold gear work of that level takes (upgrades, raising a
level, enchanting, infusions, runes). The first 8 levels of a band ease in
from the one before. Bosses, ancients and quests pay a share of a level, so
they follow the band too; ordinary kills do not, which is what makes a band
slow or fast.

| Levels | Feel | Experience a level | Foe health / damage | Gear materials |
|---|---|---:|---:|---:|
| 1-40 | Hard | x1.35 | x1.25 / x1.15 | x1 |
| 41-100 | Easy and fast | x0.55 | x0.85 / x0.85 | x1 |
| 101-300 | Getting easier | x0.6 down to x0.45 | x0.85 down to x0.75 | x1 down to x0.8 |
| 301-600 | The grind | x1.7 up to x2.2 | x1.3-1.45 / x1.25-1.35 | x3, and an ingot per gear level |
| 601-900 | Normal | x1 | x1 | x1 |
| 901-1200 | Hard | x1.15 up to x1.3 | x1.1-1.2 | x1.5 |

## 7. Saves

The game is not released, so there is nothing to carry over: every
character, old or new, follows the new levels.

## 8. Built so far

- The unlock table (`scripts/progression/unlocks.gd`) with every feature,
  its level, picture and text; `Unlocks.allow()` / `is_open()`.
- Every feature's way in is locked to it: menu screens (they show the
  Progression page at that feature instead), build mode and building
  kinds, item uses (mounts, boats, treats, seeds, treasure maps, gate keys,
  trinket orbs), belts, trinkets, relics, gems, side professions, ego and
  the dread aura, crypts and portal arenas, world boss arenas and the
  Sword Keeper, the graveyard rite, Saint Lull's House, flight, the Heart
  Rift, settlers' raids, the Pact, gates (ranks E-S at 725-1100), the
  Vigil, echoes, the second class, oaths, heartroots and caravans.
- Inner ladders: drop rarity by level, evolution stages after the first boss, then 725/850/975.
- The Progression page (menu, first in the Character list): the five acts
  as tabs, a milestone track with level medallions, a card per feature
  (open, next, or locked).
- Locked screens greyed with their level on the menu wheel and list.
- "NEW AT LEVEL N" card when a milestone is reached; the XP bar names the
  next unlock.

- Pace: every level needs 1.25 times the experience it did (Leveling.PACE);
  bosses and ancients give a third of what they did.
- World placement: the Altar of Magic stands where the land is about level
  250, Saint Lull's House about 625, Puzzlementson about 925; crypts and
  void portals only from land level 225, world boss arenas from 575, the
  Sword Keeper's from 975, dojos from 25, heartroots from about 745.
- Quests: every quest has a level, from the features its goals need, never
  below the quests it follows; quests wait ("Opens at level N") until then,
  and pay by their level. A Lessons chapter: one quest per feature, opening
  with it, tracked by itself, with a hint and "Show on map". The Main Story
  is nine chapters across the five acts (to level 1200). The tracker lights
  a step as it moves and notes it in the feed.

Still to do: measure the real pace in play and tune it to the table.

## 8. Building it, in order

1. The unlock table, `Unlocks.open()`, the locked UI pieces (menus,
   wheel, world prompts), the unlock card and the Codex Progression page.
   Tests over the table: every feature listed, at most two to a
   milestone, milestones at least 25 apart, inner steps at least 25 apart.
2. Wire every feature's way in, one by one, to the table.
3. The teaching quest for each unlock in the Quest Book.
4. The inner ladders (gate ranks, evolutions, rarity, gems, oath rank,
   universal abilities).
5. Move the places in the world to their land levels (Altar, Flight
   structure, Sword Keeper, Pact chapel and the rest).
6. Measure the pace, retune XP to the table, measure again.
7. Tests, captures, commit.

## 9. Decided

- Two features per milestone, milestones 50 levels apart; Magic alone at 250.
- Combat styles at 25, talents at 75, ego at 375, legendary drops at 475.
- Not released yet: no old saves to keep.
- 90-100 hours to level 1200.
- The 301-600 grind pays a milestone reward every 50 levels, between the
  feature milestones (MilestoneRewards): titles at 300 (the Grindstone),
  450 (the Undaunted) and 600 (the Unyielding); Wardrobe looks at 350
  (Ironbound), 550 (Grave Warden) and 600 (Heartforged); recipes at 400
  (Grinder's Feast) and 500 (Warden's Draught). They change nothing about
  the band's pace. Each is earned by level alone, so nothing new is saved.
