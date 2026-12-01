# Hall Through Heart: the progression plan

What a player goes through from level 1 to level 1200, and the level at
which every feature opens. Rules: **every feature has a level
requirement; features open in pairs at milestones; milestones are 50
levels apart** (25, 75, 125 ... 1075), so each milestone brings two new
things to learn and there is room to learn them before the next.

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
Each milestone pairs two features that fit together.

### Act I: Wanderer (levels 1-175). Learn the land.

| Level | Features | What opens |
|---:|---|---|
| 25 | Building and a home; Farming | Build mode (B), walls, furniture, beds, chests, recall home. Farm plots, seeds, watering, scarecrows. |
| 75 | Waystone travel; Treasure maps | Attune waystones and travel between them. Maps from chests lead to buried treasure. |
| 125 | Side professions; Bounties | Your two side trades (up to level 10). Village bounty boards and named marks with traits. |
| 175 | Combat styles; Pets | The rare style teachers. Taming with treats, pet levels and points. |

### Act II: Settler (levels 225-425). Put down roots.

| Level | Features | What opens |
|---:|---|---|
| 225 | Crypts and dungeons; Gems and sockets | Sealed crypts, dungeon runs, great boss doors. Socketing gems; gem drops. |
| 275 | Mounts; Boats and islands | Horse whistles and riding. Building boats; islands and their richer land. |
| 325 | Magic; Talents | The Altar of Magic, the magic slot, schools and spells. The passive talent tree (points banked from level 1 are kept). |
| 375 | Animal farming; Festivals | Lures, pens, farmhouse, breeding. Festival games, the blood-moon bazaar. |
| 425 | Second class; Relics and belts | A second class and its tree. The relic bag and belt slots. |

### Act III: Warden (levels 475-675). Hold what you built.

| Level | Features | What opens |
|---:|---|---|
| 475 | Settlers; Village projects | Recruiting villagers to your base (base raids begin). Helping villages build. |
| 525 | Root tech; World bosses | Root machines and automation. World boss arenas appear; minibosses roam. |
| 575 | The graveyard rite; Saint Lull's House | Rotten corpses, the Corpse of Roots, ghosts. The orphanage story arc. |
| 625 | Race evolution; Trinkets and artifacts | Evolution paths, first stage. Accessory slots, artifacts levels 1-3. |
| 675 | Runes and infusions; Caravans | Rune carving and infusing gear. Sponsoring and escorting caravans, Road Standing. |

### Act IV: Awakened (levels 725-925). The heart notices you.

| Level | Features | What opens |
|---:|---|---|
| 725 | The Pact; Gates | The chapel, the System, Trials of the Pact. Gates open; hunter rank E. |
| 775 | Echoes; Monster town | Devouring, naming and wearing echoes. Your named monsters settle a town. |
| 825 | Shadows; Ego | The Vigil; Necromancers become Shade Sovereigns. The ego gauge, crown and dread aura. |
| 875 | Oaths; Heartroots | Oath stones, oath ranks, the Oathbreaker brand. Waking roots, veins and the held land. |
| 925 | The Heart Rift; Flight Awakening | Depth runs into the rift. Puzzlementson, the Trial of Panic, wings and flight. |

### Act V: Heartbound (levels 975-1200). Reach the heart.

| Level | Features | What opens |
|---:|---|---|
| 975 | Legendary hunts; The Sword Keeper | Legendary items and full sets drop. The eight bosses' marks and the mythic sword. |
| 1025 | Trade House; Weapon awakening | Your own caravans, drivers and routes (to be built). The mastery-400 awakening quest (needs both). |
| 1075 | Mythic gear; The Heart Chamber | Mythic drops and crafting. The finale (to be built). |
| 1125 | (kept free) | For future systems. |
| 1175 | (kept free) | For future systems. |
| 1200 | The last beat | Max level: a title, a crown look, the end credits. |

## 4. Ladders inside a feature

Steps inside one feature keep at least 25 levels apart:

| Feature | Steps |
|---|---|
| Gate ranks | E 725, D 775, C 825, B 900, A 1000, S 1100 (and the clears to rise, as now). |
| Race evolution | Stage 1 625, stage 2 725, stage 3 850, stage 4 975 (with the bosses and items each already needs). |
| Item rarity in drops | Common/uncommon 1, rare 50, epic 225, legendary 975, mythic 1075. |
| Gem tiers | Chipped 225, flawed 275, flawless 325, perfect 400. |
| Oath rank | Rank 2 offers from 925, rank 3 from 975 (as well as the oaths kept). |
| Universal abilities (Tab) | One every 25 levels or more, from 25. |
| Class trees, weapon mastery, professions, pets | Keep their own scales (class levels, mastery 1-600, trades 1-100, pets 1-50); not tied to player level. |

## 5. What changes from today

| Now | Planned |
|---|---|
| Side professions at 10 | 125 |
| Second class at 75 | 425 |
| The Pact chapel at 6, the Vigil at 30 | 725 and 825 |
| Gate ranks from 1, 8, 18, 30, 50, 80 | 725 to 1100 |
| Evolution stages from 8 to 160 | 625 to 975 |
| Echoes at 3, dread aura at 10 | 775 and 825 |
| Gems from 15, 35, 60 | 225 to 400 |
| Boss arenas at area 12-30 | Opened at 525; their arenas by land level as now |
| Altar of Magic ~500 tiles out | Out where the land is about level 325 |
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

## 7. Saves

The game is not released, so there is nothing to carry over: every
character, old or new, follows the new levels.

## 8. Building it, in order

1. The unlock table, `Unlocks.open()`, the locked UI pieces (menus,
   wheel, world prompts), the unlock card and the Codex Progression page.
   Tests over the table: every feature listed, two to a milestone,
   milestones 50 apart, inner steps at least 25 apart.
2. Wire every feature's way in, one by one, to the table.
3. The teaching quest for each unlock in the Quest Book.
4. The inner ladders (gate ranks, evolutions, rarity, gems, oath rank,
   universal abilities).
5. Move the places in the world to their land levels (Altar, Flight
   structure, Sword Keeper, Pact chapel and the rest).
6. Measure the pace, retune XP to the table, measure again.
7. Tests, captures, commit.

## 9. Decided

- Two features per milestone, milestones 50 levels apart.
- Not released yet: no old saves to keep.
- 90-100 hours to level 1200.
