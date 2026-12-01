# Hall Through Heart: the progression plan

What a player goes through from level 1 to level 1200, and the level at
which every feature opens. Rule: **every feature has a level requirement,
and no two features open less than 25 levels apart.** One feature per
step, so each new level band brings exactly one new thing to learn.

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
where the land's level matches its unlock level (the land's level rises
by 1 every 40 tiles from the Sanctuary), so the world leads you outward.

### Act I: Wanderer (levels 1-200). Learn the land.

| Level | Feature | What opens |
|---:|---|---|
| 25 | Building and a home | Build mode (B), walls, floors, furniture, beds, chests, recall home. |
| 50 | Farming | Farm plots, seeds, watering, scarecrows; crops in your base. |
| 75 | Waystone travel | Attune waystones and travel between them. |
| 100 | Treasure maps | Maps found in chests lead to buried treasure. |
| 125 | Side professions | Pick your two side trades (up to level 10 each). |
| 150 | Bounties | Village bounty boards and named bounty marks with traits. |
| 175 | Combat styles | The rare style teachers; styles in the first hotbar slot. |
| 200 | Pets | Taming with treats, pet levels and pet points. |

### Act II: Settler (levels 225-450). Put down roots.

| Level | Feature | What opens |
|---:|---|---|
| 225 | Crypts and dungeons | Sealed crypts, dungeon runs, great boss doors. |
| 250 | Gems and sockets | Socketing gems; gem drops (tiers below). |
| 275 | Mounts | Horse whistles and other mounts; riding. |
| 300 | Magic | The Altar of Magic, the magic slot, schools and spells. |
| 325 | Talents | The passive talent tree (points banked from level 1 are kept). |
| 350 | Animal farming | Lures, pens, farmhouse, breeding and babies. |
| 375 | Second class | Pick a second class and its tree. |
| 400 | Boats and islands | Building boats; islands and their richer land. |
| 425 | Festivals | Festival games, the blood-moon bazaar, festival rewards. |
| 450 | Settlers | Recruiting villagers to your base; base raids begin. |

### Act III: Warden (levels 475-700). Hold what you built.

| Level | Feature | What opens |
|---:|---|---|
| 475 | Village projects | Helping villages build, their boards and rewards. |
| 500 | Relics and belts | The relic bag and belt slots. |
| 525 | Root tech | Root machines and automation blocks. |
| 550 | The graveyard rite | Rotten corpses, the Corpse of Roots, ghosts. |
| 575 | World bosses | World boss arenas appear; minibosses roam. |
| 600 | Race evolution | Evolution paths and their first stage. |
| 625 | Saint Lull's House | The orphanage story arc. |
| 650 | Runes and infusions | Rune carving and infusing gear. |
| 675 | Trinkets and artifacts | Accessory slots, artifacts levels 1-3. |
| 700 | Caravans | Sponsoring and escorting caravans; Road Standing. |

### Act IV: Awakened (levels 725-950). The heart notices you.

| Level | Feature | What opens |
|---:|---|---|
| 725 | The Pact | The chapel, the System, Trials of the Pact. |
| 750 | Gates | Gates open in the world; hunter rank E (ranks below). |
| 775 | Echoes | Devouring, naming and wearing echoes. |
| 800 | Shadows | The Vigil; Necromancers become Shade Sovereigns. |
| 825 | Monster town | Your named monsters settle a town. |
| 850 | Oaths | Oath stones, oath ranks, the Oathbreaker brand. |
| 875 | Heartroots | Waking roots, root threads, veins and the held land. |
| 900 | Ego | The ego gauge, the crown and the dread aura. |
| 925 | The Heart Rift | Depth runs into the rift. |
| 950 | Flight Awakening | Puzzlementson, the Trial of Panic, wings and flight. |

### Act V: Heartbound (levels 975-1200). Reach the heart.

| Level | Feature | What opens |
|---:|---|---|
| 975 | Legendary hunts | Legendary items and full item sets start to drop. |
| 1000 | Trade House | Your own caravans, drivers and routes (to be built). |
| 1025 | The Sword Keeper | The eight bosses' marks and the mythic sword. |
| 1050 | Weapon awakening | The mastery-400 awakening quest (needs both). |
| 1075 | Mythic gear | Mythic rarity drops and crafting. |
| 1100 | The Heart Chamber | The finale (to be built). |
| 1125 | (kept free) | For a future system. |
| 1150 | (kept free) | For a future system. |
| 1175 | (kept free) | For a future system. |
| 1200 | The last beat | Max level: a title, a crown look, the end credits. |

## 4. Ladders inside a feature

Steps inside one feature also keep at least 25 levels apart:

| Feature | Steps |
|---|---|
| Gate ranks | E 750, D 800, C 850, B 900, A 1000, S 1100 (and the clears to rise, as now). |
| Race evolution | Stage 1 600, stage 2 700, stage 3 800, stage 4 950 (with the bosses and items each already needs). |
| Item rarity in drops | Common/uncommon 1, rare 50, epic 250, legendary 975, mythic 1075. |
| Gem tiers | Chipped 250, flawed 275, flawless 325, perfect 400. |
| Oath rank | Rank 2 offers from 875, rank 3 from 925 (as well as the oaths kept). |
| Universal abilities (Tab) | One every 25 levels or more, from 25. |
| Class trees, weapon mastery, professions, pets | Keep their own scales (class levels, mastery 1-600, trades 1-100, pets 1-50); not tied to player level. |

## 5. What changes from today

| Now | Planned |
|---|---|
| Side professions at 10 | 125 |
| Second class at 75 | 375 |
| The Pact chapel at 6, the Vigil at 30 | 725 and 800 |
| Gate ranks from 1, 8, 18, 30, 50, 80 | 750 to 1100 |
| Evolution stages from 8 to 160 | 600 to 950 |
| Echoes at 3, dread aura at 10 | 775 and 900 |
| Gems from 15, 35, 60 | 250 to 400 |
| Boss arenas at area 12-30 | Opened at 575; their arenas by land level as now |
| Altar of Magic ~500 tiles out | Out where the land is about level 300 |
| Everything else | Open from level 1 (no gate) |

## 6. Pace

XP needed per level grows with the square of the level, so 25 levels at
1000 take far longer than 25 levels at 25. The target is for each step
to feel the same size, growing gently:

| Band | Time for one 25-level step (target) |
|---|---|
| 1-200 | 30-45 minutes |
| 200-450 | about 1 hour |
| 450-700 | 1.5 hours |
| 700-950 | 2 hours |
| 950-1200 | 2.5-3 hours |

That puts level 1200 near 90-100 hours. Step one is to measure the real
time per level now (kills per level at each band, bosses, quests), then
retune the curve (and kill XP) to meet the table.

## 7. Saves already played

Recommended: anything a character has already used stays open
(remembered per save as "opened early"); everything else follows the
new levels. Nobody loses a pet, a gate rank or a second class they
already have.

## 8. Building it, in order

1. The unlock table, `Unlocks.open()`, the locked UI pieces (menus,
   wheel, world prompts), the unlock card and the Codex Progression page.
   Tests over the table: every feature listed, all steps 25 apart.
2. Wire every feature's way in, one by one, to the table.
3. The teaching quest for each unlock in the Quest Book.
4. The inner ladders (gate ranks, evolutions, rarity, gems, oath rank,
   universal abilities).
5. Move the places in the world to their land levels (Altar, Flight
   structure, Sword Keeper, Pact chapel and the rest).
6. Measure the pace, retune XP to the table, measure again.
7. Old-save handling, tests, captures, commit.

## 9. Decisions for you

- Is one feature per 25-level step right, or should some steps hold two
  small ones (so more is open earlier)?
- Is level 1-24 with only the basics too long before building? (Option:
  building at 25 stays, but levels 1-25 are retuned to take about 30
  minutes.)
- Should old saves keep what they have opened (recommended) or be
  locked like a new character?
- Is the target pace (about 90-100 hours to 1200) right?
