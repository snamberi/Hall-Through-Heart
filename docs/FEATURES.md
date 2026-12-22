# Hall Through Heart: what the game has

A list of every system in the game as it stands, grouped by area. When a
feature opens at a level (see `docs/PROGRESSION_PLAN.md`), the level is given.

## Character
- **Character creation:**
  - 9 classes: Adventurer, Warrior, Guardian, Ranger, Assassin, Mage, Spellblade, Necromancer, Spellcaster. Each has a starter kit, a class tree, class XP and class abilities.
  - 14 races: Human, Elf, Dwarf, Orc, Goblin, Slime, Undead, Demonkin, Beastkin, Lizardfolk, Fairy, Stoneborn, Vampire, Merfolk. Each has strong buffs, drawbacks and a unique mechanic.
  - 10 designs per race, plus clothes, hair, wear, body, face and real skin tones.
  - You also pick your professions here.
- **Levels 1 to 1200:**
  - 5 attribute points per level (Strength, Vitality, Agility, Luck, Intelligence, Endurance).
  - A talent point every 2 levels; points can be reset at the Sanctuary for gold.
  - Death costs a share of your XP.
- **Progression:** five Acts with features opening at milestones from level 10 to 1200 (mostly two per milestone). The Progression page shows every unlock, and an "unlock card" pops up when you reach one.
- **Passive talent tree:** a large web around the Awakened Heart (opens at 50).
- **Second class:** opens at 425. Half its strengths and its weapons; its first 3 abilities on your Class set, a 4th at 600 and a 5th at 800; and its passive tree at half strength, with a point when taken up and one every 45 levels after.
- **Race evolution:** opens when your first boss falls (a crypt's master or a world boss), with a card to say so; old saves with a boss beaten have it open. Stages per race path, each with new looks, powers and passives (stage 1 at once, then 725, 850 and 975).
- **Weapon mastery:** every weapon item has its own mastery track up to 600, with milestone passives. Weapon awakening opens at 1025.
- **Power rating:** one number built from level, attributes, talents, gear, combat stats, mastery, class rank and evolution. It has a breakdown and a grade (Fledgling to Mythic).
- **Titles:** 69 titles from achievements, levels, power, professions, clans and parties.
  - Each title has a tier (common to mythic) and a small bonus while worn.
  - It has its own Titles screen, and the worn title shows on the hub and HUD.
- **Ego:** the gauge, the crown, the aura and its dread (375). Unbound (a full bar) is a 20-second burst, counted down on the Ego bar, after which Ego falls back to Bold.
- **Echoes:** devour what you defeat, name it, wear its echo (775).
- **The Pact:** the chapel, the System window, Trials of the Pact, Gates with hunter ranks E to S (725).
- **Shadows:** the Vigil, Shade Sovereigns raising shadows (825).
- **Flight Awakening:** Puzzlementson's 10 puzzles, the Trial of Panic, wings and flight (925).

## Combat
- **Real-time action combat:**
  - 8-direction movement, dash, sprint, parry, finishers.
  - Shield blocking, combos, hit squash.
  - Damage numbers, crits, status effects (burn, poison, bleed, chill).
  - Visible injuries: every blow that takes health leaves a pixel wound where it landed, by what struck (cuts, claw marks, bites, arrow holes, bruises, burns, frostbite, acid, shadow hexes, lightning scars; a venomous bite is rimmed in green) and as big as the share of health it took. Small biters go for the legs, fliers for the head, the attacker's side takes it; deep wounds and bleeding drip. Regeneration and every heal knit them (open, scabbed or fading, a pink scar) with motes of light rising off them, and full health clears them. Dev test panel (F9) > Actions > Injuries tries each kind.
- **Weapons:** swords, katana, greatswords, axes, daggers, spears, halberds, bows, staves (which shoot magic) and many legendary uniques. Each weapon type has its own animations and its own ability set.
- **Abilities:**
  - Per-weapon ability sets; Tab switches to universal abilities unlocked by level.
  - A third tab for class abilities.
  - The Tab order is yours (Settings, Comfort, or "Tab order" in the Abilities screen): move each set up or down, take a set out of the cycle, skip empty sets, and bind a key to switch backwards.
  - 52 kinds of ability (the 12 first: swing, flurry, spin, slam, shot, chain, boon, dash, leap, blink, veil, summon; and 40 newer ones in AbilityPatterns), each with its own tiers: movement (Grapple, Rebound, Rewind, Slide, Vault, Tether), zones (burning Trail, Gravity Well, Mirror, Quicksand, Time Bubble, Rune Loop, Totem), shots (Boomerang, Ricochet, Charged Shot, Seed and Bloom, Beam, Orbit), summons (Decoy, Shadow Clone, Turret, Possess, Hunt Pack), combos (Rhythm on the heartbeat, Charge Bank, Reaper, Element Mix, Three-Step, Launch), defense (Riposte, Soak Shield, Thorns, Last Stand, Catch) and tricks (Magnet, Mark and Detonate, Steal, Weak Point, Twincast). Every weapon, combat style, class and school was reworked onto them; ids are unchanged, so saves and bars keep their abilities.
  - Each of the 40 newer kinds has its own look in whole pixels (PatternArt: its own palette of four shades and a coloured outline): a cast flourish, its own shot in flight (spinning boomerang, bouncing orb, charged star-arrow, seed pod, orbit blade, crossbow bolt, thrown-back shard), its own hit, ropes, chains, zaps and a steered beam, and pixel sprites for what it leaves (burning ground, gravity well, mirror of shards, quicksand, time-bubble clock, rune path, totem, straw decoy, crossbow turret, spirit wolves, orbiting blades, clone and rewind silhouettes). Each also has its own cast pose: a body row (thrust, smash, shoot, cast, dodge, attack, heavy) with a whole-pixel motion over it (lunge, crouch, hop, spin, lean, stomp, kneel, brace, throw, rise, beat, reap, uppercut). Marks over foes, the six reactions, the ten rune glyphs (also in the Abilities screen) and the Unbound crown of fire are drawn the same way.
  - Reactions: two ailments on one foe react (burn+chill Steam blinds and stuns, burn+poison Combust explodes, chill+bleed Shatter, poison+bleed Fester, chill+poison Brittle, burn+bleed Cauterize).
  - Pairs: Sets up moves leave foes Primed (gold ring); Pays off moves hit Primed foes 50% harder.
  - Tier III ways (Ruin or Command; Endure or Swift; Many or Long), a rune slot from tier II (10 runes opening from level 20 to 420), Unbound forms while the Ego bar is full, and charges on some moves (Flash Step, Blink, Rift Step, slides and vaults). A move's slot shows how many uses it has ready (with the next one filling in under the number), and the Charge Bank's stored hits, a Shadow Clone's answers left and a Three-Step's next step show there too. A green key can be cast again for free.
  - Relic powers and belts.
- **Combat styles:** 6 styles taught by rare teachers, fists by default (25).
- **Magic:** 5 schools (Pyromancy, Stormcalling, Shadowcraft, Radiance, Cryomancy) with 4 spells each, taken up at the Altar of Magic (250).
- **Enemies:**
  - 75 kinds of monsters and animals.
  - Ranks: normal, elite, champion, miniboss, boss.
  - Modifiers, factions that learn how you fight and adapt, wolf packs with alphas, named marks.
- **Bosses:**
  - 22 bosses with two-phase fights and world boss arenas (575).
  - The Sword Keeper and the mythic sword (975).
  - The Eight Echoes (1175): stronger, paler echoes of the eight great bosses rise in their own lands, starting with their harder moves; each leaves its key, and all eight open the Heart's chamber.
  - The Heart (1200), the last fight and the end of the story, in the Heart Chamber far out. Three phases: echoes of the world bosses two at a time, then your own echoes and named monsters turned against you, then the last beat, where blows and parries land only in time with its heartbeat. Then a choice, restart the Heart or take its place, each with its own ending scene, title and a credits roll. Nothing is reset afterwards.
- **Cinematic moments:** letterbox bars, a camera push and a name card when a boss steps in; slow motion and a camera lean on every boss's killing blow; a title card and a line of story when a new act begins; the camera lingering on the first sight of a new land or landmark. Settings > Comfort > Cinematic moments: full, short (cards only) or off.
  - Wave bosses, minibosses, the Corpse of Roots.
- **PvP:** server option; never against your own party.
- **Hardcore mode** and difficulty levels.

## Items and gear
- **523 items,** each with its own drawn icon.
- **Rarity:** common to mythic gear, with rarity drops opening by level. Every material has one fixed rarity: stone and wood are common, iron uncommon, up to mythic heartstone.
- **Equipment:** armour that shows on the character by tier and rarity, and item sets with set bonuses.
- **Improving gear:** gems and sockets (275), runes and infusions (675), enchanting, gold upgrades, salvaging.
- **Trinkets and artifacts:** accessory slots, and artifacts that grow through 3 levels (675).
- **Relics:** the relic bag (425). Legendary drops open at 475; mythic gear drops and can be crafted from 1025.
- **Inventory:**
  - 100+ slots, backpacks, and the material satchel.
  - Junk marking, locking, bulk sell and delete, sorting, loadouts.
  - Chests with 250 slots.
- **Crafting and cooking:**
  - A crafting table with its own screen: recipes by trade, a bench showing each ingredient held and needed, and batches.
  - A furnace with coal, smelting, and crafted gear made at your level.
  - Cooking with food buffs and potions.

## Professions and skills
- **10 skills to level 250:** mining, woodcutting, herbalism, fishing, building, blacksmithing, alchemy, cooking, enchanting, salvaging.
- **Fishing Journal** (in the Codex): 21 fish on 5 pages. 12 rare fish bite only in their own weather (rain, snow, storm, ash), at their own hour (dawn, midday, night, blood moon) or in their own water (rivers, bogs, caves, deep lakes and sea). A full page pays gold, fishing experience, a better rod or a title; all five make you a Master Angler. When the weather or hour turns right for a rare fish you have the skill for and have not caught, and you carry a rod, a banner says it is biting; while you fish, a line under the float names the rare fish that could bite there, new ones marked (Settings > Interface).
- **Museum of the Wilds**: a gilded pedestal on every village square is a hall of one shared museum. Give the first of a find to fill four wings: the Aquarium (all 21 journal fish), the Gem Gallery (one gem of each of the 7 kinds), the Reliquary (all 12 relics) and the Hall of the Fallen (a cast of each of the 16 boss trophies; yours stay at home). A full wing pays gold, some a title, and a small lasting bonus; all four make you the Curator. Every gift and wing adds Heartline points. The Museum screen (Collection) shows what is missing from anywhere.
- **Hearth Dice**: grown-up villagers play five-dice Hearth Dice at dusk and night, or any hour once their village has an inn. Three small stakes that grow with the village, one re-roll, best hand takes the pot. Easygoing players near the start, then Regulars (150), Sharp players (450) and Old Hands who roll twice (800). Three games a villager a day; three wins in a row earn a small prize from that table.
- **12 professions:** Miner, Woodcutter, Herbalist, Fisher, Cook, Smith, Craftsman, Alchemist, Guard, Hunter, Merchant, Farmer.
  - One main profession (to level 75) and two side professions (to level 50; sides wake at 175).
  - Each levels by doing its work and gives bonuses every level.
  - **Perks:** named perks at levels 10, 20, 30, 40 and 50, and two more for the main profession at 60 and 75.
  - **Daily work orders:** one order a day per profession, for its goods, paying profession XP and gold.

## World
- **Endless world:**
  - Generated land with biomes, rolling hills and valleys (up to four steps of hills, foothills rising toward the mountains, rivers in valleys of their own), rivers, lakes and islands.
  - Most rises are slopes you walk up and down (a little slower uphill, a little quicker down); roads always climb by a slope. Mountains, high drops and stretches of crag stand as cliffs you can only drop down. No ladders on the hillsides.
  - Caves come in four layouts: chambers joined by winding tunnels, one long winding passage with side pockets, a great cavern with pillars and alcoves, and dug mine galleries. Daylight falls in at the mouth.
  - Weather fronts: rain, thunder, snow, blizzards, sandstorms, ash.
  - Each day has an outlook (Fair, Changeable, Wet, Stormy) fixed by the world, and a weather board beside every village's bounty board tells today's and tomorrow's, and which rare fish of the Fishing Journal tomorrow's weather may bring up.
  - A day and night cycle (twelve real minutes of daylight, twelve of night, twenty-four for a blood moon) with smooth dawns and dusks, and seasons that turn the leaves.
  - Blood moon hunts: a while after the red moon rises, the Crimson Host comes in three waves of Moon-Mad Elites (the last led by a Champion), dropping Moonblood Shards; once world bosses open, the Red Herald follows, a boss found nowhere else, whose first fall always leaves the Red Eclipse ring. Fifteen shards set the ring too.
- **Land level:** monsters get stronger the further out you go (distance by level).
- **Places:**
  - Villages: human, elf and dwarf, with 15 house types each, plus castles with kings, guards and capitals.
  - Goblin camps, ruins, shrines, caves, lairs, void portals, sealed crypts and dungeons (225), boss arenas.
  - Watchtowers, graveyards, standing stones, farmsteads, libraries, dojos, shipwrecks.
  - Fallen colossi, broken arches, the Altar of Magic, the Sky Shrine, and Saint Lull's House (625).
  - Hidden shrines (15): a moss-grown slab in a ruin, off the map until found, over a shrine-keepers' puzzle hall. Push stone blocks onto pressure plates, turn bronze mirrors to bring a sun lens's beam to the crystals and keep violet ward-stones dark. Six halls by level band (15, 120, 300, 550, 800, 1000), each with a relic, a chest and a lore tablet in its vault; a lever resets the hall.
- **Travel:** roads with signposts, waystones (125), boats and islands (325), mounts (275: whistles, or wild ponies, horses, sand striders and frost elk tamed with treats).
- **Living world:**
  - Treasure maps (125), bounties and named marks (175), festivals and the blood-moon bazaar (375).
  - Caravans to escort (775), Heartroots to wake and bind (875), oaths at village stones (875).
  - The Heartdeep (1125), entered from the Sanctuary's waystone: an endless run of floors that grow harder, with a guardian every fifth floor, a world boss every tenth, hoards and a deepest-floor record.
  - Heartdeep records board on its page: the deepest floors of every hero who has played on this computer, and of friends met in shared games (each brings their deepest floor when they join). There is no online server, so the board is kept on this computer.
- **Story:** written lore for every monster and place, a quest book of about 400 quests in chapters, and lesson quests that teach each feature as it opens.

## Building and home
- **Build mode (10):** walls, floors and furniture, beds and a home to recall to, chests, enterable houses and manors.
  - Home comfort: furniture within seven tiles of your bed (each kind once, chairs twice) raises comfort from Bare (0) to Hearthful (5), shown under a piece while you place it. Sleeping there wakes you Well Rested for longer (10 minutes plus 4 a level) and adds a Comfort buff for 30 minutes (up to +15% experience, +10% health, faster healing).
- **Farming (75):** plots, seeds and scarecrows. Ripe crops glint with small gold sparkles. Animal farming (325): lures, pens, breeding and young.
- **Settlements:**
  - Settlers recruited to your base, with raids against it (400). Each lives in a house you built (with a bed inside); newcomers move into empty houses by themselves each morning. Trades: blacksmith, alchemist, trader, farmer, guard, trainer (a daily drill) and elder (a quest line for growing a village).
  - Village projects (525) and root-tech machines (525).
- **Pets** that level and fight beside you (225); a monster town for named monsters (825).

## Playing together
- **LAN and online play:** host or join, discovery, a shared world and clock, chat, and shared loot, chests, monsters and bosses.
- **Dedicated servers:** a server manager with backups, auto-restart, a tray manager, logs and passwords.
- **Clans:**
  - Every clan on the server in power rankings. Found one for 500 gold or join one.
  - You stay a member until you leave or the founder casts you out, even while offline.
  - 5% of your kill XP goes to the clan. Clans level to 50 and buy 8 kinds of upgrades for all members (damage, HP, gold, XP, armour, magic find, speed, magic).
  - Members list with power and XP given. You can browse other clans.
- **Parties:**
  - Quick-invite anyone on the server, up to 5 per party.
  - Each member fighting near you gives +10% XP (up to +40%), and members share more of each other's kills.
  - Ping a spot (middle mouse by default, rebindable): your party sees a mark there for a few seconds and a chat line saying how far and which way.
  - Party members cannot hurt each other. Clan tags and green party names show on name plates.

## Interface
- **Lock-on:** Alt (rebindable), or hold the right stick in on a gamepad (a tap still switches ability set), locks your aim on the nearest boss or elite foe to the pointer (Alt acts when let go alone, so Alt-Tab leaves it be); blinks and shadow swaps go to the locked foe; a gold reticle marks it. Flick the right stick to move the lock; it lets go when the foe dies or gets far away.
- **Save list:** each world shows a small picture of where you were, taken now and then while you play (never with a menu open).
- **What's new:** a card when a world loads lists what was added to the game since that world was last played.
- **Hardcore memorial:** the title screen remembers every hardcore hero who fell on this computer: level, race, class, the day and world they fell in, and what killed them (point at a name for the last blows).
- **Next unlocks:** point at the level tag beside the health bar to see the next three things your level opens.
- **Heartwood style:** a dark carved-wood and gold look used on every screen. The six older styles can still be picked in Settings.
- **Menu hub:**
  - Portrait, name, title, class, race, level, XP and power.
  - The six attributes with + buttons.
  - Ten big buttons for the main screens, and a strip for every other screen.
- **Quest book:** four categories that fold open to their chapters (the Main Story in its nine parts), each chapter a tree of quests joined by their paths, to drag and zoom, with completed, in-progress, available and locked quests each marked their own way; click a quest to read its tasks, progress, rewards and what it needs. Also lessons and a tracker. Also a map with waypoints and pins, the codex, bestiary and achievements, a log, and the wardrobe.
- **First steps:**
  - A screen tour in a new world: the game pauses and each part of the screen is framed in gold with a card beside it (health, mana and stamina, experience, the Menu button, the minimap, the quest tracker, the abilities with Tab switching sets, the hotbar), then the Menu opens and its main screens are shown one by one (inventory, crafting, abilities, class and character, quests, map, evolution, the Handbook, settings). Next, Back and Skip tour on every card, or Enter, the arrows and Esc. Worlds already under way never get it.
  - Then the guided tutorial: ten cards above the hotbar (moving, the dash, attacking, the parry, gathering, crafting torches, the bag, the hotbar, the Quest Book, the Handbook), each moving on once you have done it.
  - Settings > Interface plays either again, and the Handbook's Your Screen page has a button for the tour.
- **Small comforts:**
  - Map search: type a kind of place ("cave", "shrine") or a name (a village, a waystone, a pin) and press Enter for the nearest one you have found; Enter again for the next (Ctrl+F).
  - Your grave shows on the minimap (on its rim when far off) and on the compass, with the minutes left to walk back to it.
  - When a torch burns out at night, the next one in your bag lights from it at once; you are told when you light your last.
  - Waystones: star your favourites to keep them at the top, with the stones you used last under them.
  - A small Saved tick in the bottom-right corner each time the game saves.
  - Your bed by day: rest until dusk, or sleep through to dawn. By night it sleeps you to dawn, unless monsters are near.
  - Point at Peckish or Hungry to see how full you are, how long until empty, and the food waiting in hotbar slot 0.
  - When monsters keep you from sleeping (bed or bedroll), each is outlined in red for a few seconds.
  - One rest system: a bed, a bedroll and a campfire share the same rules. Monsters near keep you up at all three; by night you sleep to dawn and wake healed by the spot's share (bed 100%, bedroll 75%, fire 50%) and Well Rested (bed 10 minutes and +10% XP, bedroll 7 and +7%, fire 5 and +5%); by day a bedroll or fire gives a short rest (half of that, no healing) and the bed offers to rest until dusk or dawn. A village inn rests you for 20 minutes at any hour by the same rules. Only monsters that could come for you keep you up (not bosses asleep behind sealed doors, or a Peaceful world's monsters you have not hurt). A better rest is never cut short by a worse one. Timed buffs (Well Rested, Comfort, Sated, meals, potions) are kept in the save.
  - Meal quality: raw food fills a little, simple cooking a third, a plain meal about half, hearty and fine meals more and keep you Sated (hunger empties at half speed) for a few hours, and a feast fills you right up and keeps you Sated for most of a day. Every food's tooltip says which it is.
- **Controls and access:**
  - Phone and touch controls, gamepad support and rebindable keys.
  - Accessibility: text scale, high contrast, reduced flashes.
- **Settings:** graphics presets, performance options and photo mode.
- **Dev mode:** "/" opens a command console with tp, locate, summon, boss, give, gold, xp, level, heal, god, speed, kill, time, weather, unlock and pos. Tab completes and Up/Down recalls earlier commands.
- **Dev test mode:** F9 (while Dev mode is on) opens a test panel beside the game, which keeps running. Skills: cast one move of each of the 52 kinds of ability at any tier, way and rune; weak, frozen, elite, boss or archer foes to try them on; burn, chill, poison and bleed on the nearest foe and each of the six reactions; Prime foes, fill Ego (Unbound), refill charges, fill the charge bank. Mobs: spawn any monster, animal, named foe or boss at any level and rank, frozen or not, and a gallery of every monster in rows. Areas: go to the nearest of every kind of place and every land, to any level of the world, and set the time and weather. Animate: play every player animation and every animation of a monster. Actions: strike, dash, parry, flinch, eat, fly, boat, ride each mount, put any weapon in hand, cast any ability for free; god mode, endless stamina and mana, no cooldowns. Perf: an fps overlay with a graph, a 10-second benchmark (avg, 1% low, worst frame), how long the last chunk (its ground, then what stands on it) and the last save took with the worst of each, how much is asleep far off, crowds of 25 to 200 monsters, game speed, frame cap and v-sync. States: save your level, worn gear and spot as a test state and load it again in one click (or just its level, gear or place); kept on this computer. Balance: damage per second dealt and taken, a time-to-kill test, an endless target, and the nearest monster's numbers against yours.

## Art and feel
- **Pixel art:** hand-drawn monsters, animals, items, props, trees and buildings at whole-pixel scale.
- **Effects:**
  - Animated fire props and water with reflections, waves and shore foam.
  - Wind and tree sway, falling leaves, weather particles.
  - Light and shadows, fight marks, loot beams.
- **Sound:** creature sounds and footsteps.
- **Platforms:** Windows and Android export presets.
