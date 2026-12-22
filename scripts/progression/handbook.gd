class_name Handbook
extends Node
## The Handbook: a page for every system in the game, in plain words. The
## basics are open from the start; every other page opens with its feature
## (Unlocks) or at a level of its own, so the book fills in as the player
## climbs. A locked page shows nothing but the level it opens at.
##
## A page: {"id", "title", "section", "icon": [kind, key] (as Unlocks),
##   "text": [paragraphs], "keys": [[action, what it does]], "tips": [lines],
##   "screen": a menu screen the page can open, "codex_tab": the Codex tab
##   that screen opens on, "tour": true for a button that plays the screen
##   tour (ScreenTour)}, and either "feature" (an Unlocks id: the page
##   opens with it and takes its level, name, icon and one-line text from
##   there) or "level" (1 for the basics).
## Words may name a key as {action} (e.g. {attack}): the page shows the key
## bound to it now. A feature's page also shows its lesson from the Quest
## Book (QuestBookDB "lesson_<feature>"). Which pages have been read is
## saved, so the new ones are marked.

const BASICS := "The Basics"
const SKILLS := "Skills and Trades"
const VILLAGE_LIFE := "Village Life"

## Pages open from the first step, in reading order.
const START_PAGES: Array[Dictionary] = [
	{"id": "welcome", "section": BASICS, "title": "How the World Works", "icon": ["menu", "progression"], "screen": "progression",
		"text": ["You woke in the Sanctuary with nothing. From here the climb runs from level 1 to 1200, told in five acts.",
			"New parts of the game open at milestone levels (the first, Building, at level 10). A card rises at the top of the screen when something opens, and this Handbook gains a page for it.",
			"Experience comes from nearly everything: monsters, gathering, crafting, quests and finding new places. The land grows harder the further you go from the Sanctuary."],
		"tips": ["The Progression page lists what opens at every level.", "The Main Story in the Quest Book always shows the next step."]},
	{"id": "screen", "section": BASICS, "title": "Your Screen", "icon": ["menu", "inventory"], "tour": true,
		"keys": [["toggle_menu", "Menu"], ["open_inventory", "Bag"], ["open_quests", "Quest Book"], ["open_map", "Map"], ["open_handbook", "Handbook"]],
		"text": ["Top left: your face, with health (red), mana (blue) and stamina (gold) beside it and your level at their end. The thin gold line under them is your experience.",
			"Under those, the Menu button opens every screen, with the bag, the Quest Book and the map beside it. A number on it means something waits for you. Buffs and effects show below it.",
			"Top right: the minimap, and under it the quests you track. Along the bottom: the hotbar, with your four abilities beside it (or in a column on the left).",
			"The Menu's big tiles open the main screens, and the number keys 1 to 0 open them too. The rest are listed below them in three groups."],
		"tips": ["The button below plays the look round the screen again.", "Settings > Interface moves the abilities, hides the minimap and sets how much the quest tracker shows."]},
	{"id": "moving", "section": BASICS, "title": "Moving", "icon": ["menu", "map"],
		"keys": [["move_up", "Up"], ["move_left", "Left"], ["move_down", "Down"], ["move_right", "Right"], ["sprint", "Sprint"], ["dodge", "Dash"], ["auto_run", "Auto-run"], ["interact", "Talk, open, use"]],
		"text": ["Sprinting uses stamina, which comes back while you walk. A dash throws you a few steps, and nothing can hurt you while it lasts.",
			"Deep water slows you down, and you cannot fight or gather while you swim in it."],
		"tips": ["Settings > Comfort sets whether the sprint key toggles or must be held."]},
	{"id": "fighting", "section": BASICS, "title": "Fighting", "icon": ["atlas", 0],
		"keys": [["attack", "Attack"], ["ability_1", "Ability 1"], ["ability_2", "Ability 2"], ["ability_3", "Ability 3"], ["ability_4", "Ability 4"], ["ability_swap", "Switch ability set"], ["lock_on", "Lock on to a boss or elite"]],
		"text": ["{attack} swings what is in your hand toward the pointer. Land blow after blow to build a combo that ends in a finisher.",
			"Every kind of weapon has its own Mastery. Use a weapon and its mastery grows: more damage, and new moves at its milestones.",
			"Abilities sit on four keys and come from your class, your weapon and your combat style."],
		"tips": ["Hover a monster to see what it is, its resistances and its faction.", "The level over a monster's head tells you how dangerous it is."],
		"screen": "abilities"},
	{"id": "parry", "section": BASICS, "title": "Parrying and Guarding", "icon": ["item", "wooden_buckler"],
		"keys": [["parry", "Parry"], ["dodge", "Dash"]],
		"text": ["Press {parry} just as a blow is about to land, facing it. The blow is turned aside and its attacker reels, open to a finisher.",
			"Blows from the side or behind go through a parry. A parry that catches nothing leaves you off balance for a moment: slowed, and hurt harder.",
			"With a shield in hand, hold {parry} to keep it raised. Blows from the way it faces are stopped, at the cost of stamina.",
			"A dash is the other answer to a big blow: nothing touches you while it lasts."]},
	{"id": "ability_kinds", "section": BASICS, "title": "Kinds of Ability", "icon": ["menu", "abilities"], "screen": "abilities",
		"text": ["Abilities play in many ways, and the Abilities screen names each one's kind. Movement throws you about the field: a grappling line, a dash that bounces off walls, a vault over a foe, a rewind mark to snap back to.",
			"Zones and summons stay behind: burning ground, a gravity well, quicksand, a time bubble, a mirror that throws shots back, a totem, a turret, a decoy, a shadow clone, hunting wolves, a foe you possess.",
			"Some keep time or count: strike on the heartbeat for Rhythm, hold to charge a shot and let go on the beat, store plain hits for a Charge Bank, press again quickly for each step of a Three-Step. A ring at your feet beats while you carry them.",
			"Some guard you: a riposte stance, a shield that stores harm and lets it out, thorns, a Last Stand, catching shots out of the air. Others are tricks: marks you set off, a glowing weak point, stealing a foe's strength, twincasting your next ability.",
			"A green-rimmed key can be pressed again for free: a Rewind's return, a Seed's bloom, a mark set off, the next step of a form."],
		"tips": ["Moves marked Sets up leave foes Primed (a gold ring over them); a Pays off move hits them 50% harder.", "Two ailments on one foe react: burn and frost make blinding steam, burn and poison explode, frost and bleeding shatter."]},
	{"id": "gathering", "section": BASICS, "title": "Gathering", "icon": ["item", "oak_wood"],
		"keys": [["attack", "Gather what you point at"], ["interact", "Gather what is nearest"]],
		"text": ["Click a tree, rock, ore vein or plant to gather from it, and a meter fills while you work. The right tool comes to hand by itself: a hatchet for trees, a pickaxe for stone and ore.",
			"Wood and stone come first: they make a crafting table, torches and your first tools.",
			"Each gathering skill grows as you use it. Every level gathers a little faster and more often gives a double haul.",
			"Keep {attack} held as a tree falls or a vein runs out and you move straight on to the next one of the same kind within reach."],
		"tips": ["Settings > Comfort turns Keep gathering off."],
		"screen": "professions"},
	{"id": "crafting", "section": BASICS, "title": "Crafting", "icon": ["item", "crafting_table"],
		"keys": [["toggle_menu", "Menu (then Crafting)"], ["open_crafting", "Crafting"], ["craft_again", "Craft the last recipe again"]],
		"text": ["A few things can be made by hand anywhere: a crafting table, torches, bandages, a wooden club and buckler, a bindle, a rope belt and a bedroll.",
			"Everything else wants a crafting table close by. Ore is smelted into ingots at a furnace before a smith can work it.",
			"Recipes ask for a level in a crafting skill (Building, Blacksmithing, Alchemy, Cooking, Enchanting or Salvaging), and each of those grows by crafting."],
		"tips": ["Pin a recipe and its needs show in the tracker; a Ready to Craft banner tells you the moment you have it all.", "Materials in your chests nearby count, as if they were in the bag."],
		"screen": "crafting"},
	{"id": "bag", "section": BASICS, "title": "Your Bag and Gear", "icon": ["menu", "inventory"],
		"keys": [["open_inventory", "Open the bag"], ["mark_junk", "Mark hovered item as junk"], ["lock_item", "Lock hovered item"]],
		"text": ["The bag holds 200 things. The character beside it shows what you wear: armour, weapons, rings, a necklace, charms and more.",
			"A backpack, worn in its own slot, adds pockets: a Bindle adds 50 (made by hand), a Satchel 120, a Backpack 220 and an Explorer's Pack 320.",
			"Mark gear you will never wear as junk and sell it all at once to a merchant. A locked item is never sold or salvaged by mistake."],
		"tips": ["Hover an item to compare it with what you wear.", "Searching the bag also tells you how many of that thing wait in your chests, and which ones.", "A banner warns you when only 10 spaces are left (Settings > Interface)."],
		"screen": "inventory"},
	{"id": "hotbar", "section": BASICS, "title": "The Hotbar", "icon": ["menu", "abilities"],
		"keys": [["hotbar_1", "Combat style"], ["hotbar_2", "Magic"], ["hotbar_3", "Weapon"], ["hotbar_4", "Weapon"], ["hotbar_5", "Pickaxe"], ["hotbar_6", "Hatchet"], ["hotbar_7", "Fishing rod"],
			["hotbar_8", "Potion"], ["hotbar_9", "Potion"], ["hotbar_10", "Food"], ["quick_use", "Quick drink"], ["hotbar_back", "Back to the slot before"]],
		"text": ["Slots 1 to 7 are your belt: pressing one takes that style, magic, weapon or tool in hand.",
			"Slots 8 and 9 hold potions only (healing, mana and stamina potions, elixirs, tonics, salves and bandages). Slot 0 holds food only.",
			"{quick_use} drinks your quick item. Hover something in the bag and press {quick_use} to make it the quick item; with none chosen it drinks your best healing potion."]},
	{"id": "food", "section": BASICS, "title": "Food, Potions and Rest", "icon": ["item", "bread"],
		"text": ["You grow hungry over about a day. When you are low, a Peckish mark shows among your buffs; empty, you are Hungry, with a little less stamina and strength until you eat. Peaceful worlds never go hungry.",
			"What you eat matters. Raw food fills a little, a plain cooked meal about half, and hearty and fine meals more, keeping you Sated (hunger slows to half speed) for a few hours. A feast fills you right up and keeps you Sated for most of a day. Each food's tooltip says which it is.",
			"Potions work at once but need a short wait before the next.",
			"Stand still by any lit fire out of doors, with nothing hostile near, and you rest: a ring of embers fills, then you are Warmed (health returns faster, the cold bites less) and Well Rested. At night you doze until first light and wake with half your health.",
			"A bed, a bedroll and a fire share one set of rules. By night you sleep to dawn, wake healed (bed 100%, bedroll 75%, fire 50%) and Well Rested (bed 10 minutes and 10% more experience, bedroll 7 and 7%, fire 5 and 5%). By day a bedroll or a fire only rests you a while (half as long, with no healing); your bed heals you and offers to rest until dusk or dawn. A monster near keeps you up, outlined in red. A village inn rests you for 20 minutes at any hour."],
		"tips": ["Put food in hotbar slot 0 and you eat it by yourself when peckish, never in a fight (Settings > Comfort)."]},
	{"id": "night", "section": BASICS, "title": "Day and Night", "icon": ["item", "torch"],
		"text": ["A day lasts about 24 minutes: twelve of daylight and twelve of night. Night falls at half past seven in the evening and lifts at half past five.",
			"Nights are dark. Carry torches (one log makes three, by hand) and keep a bed or a bedroll to rest in.",
			"The weather and the hour matter: some fish only bite in rain, snow or at night."]},
	{"id": "dying", "section": BASICS, "title": "Dying", "icon": ["item", "bone"],
		"text": ["Dying costs part of the experience toward your next level. You wake where you last rested: your home bed, a bedroll, a village fire or the Sanctuary.",
			"A small grave marks where you fell. Walk back to it within ten minutes and some of the lost experience comes back.",
			"Before a boss fight the game saves, so dying in it never costs the walk there. A Hardcore world has one life only."]},
	{"id": "quests", "section": BASICS, "title": "The Quest Book", "icon": ["menu", "journal"], "screen": "journal",
		"keys": [["open_quests", "Open the Quest Book"]],
		"text": ["The Main Story leads you through the game, one chapter at a time. Side chapters follow combat, crafting, mining, fishing, exploring and more.",
			"Lessons are short quests that teach each feature as it opens. A new lesson is tracked for you straight away.",
			"Tracked quests show on the side of the screen. Show on map points the way where a quest names a place."]},
	{"id": "map", "section": BASICS, "title": "The Map", "icon": ["menu", "map"], "screen": "map",
		"keys": [["open_map", "Open the map"]],
		"text": ["The map shows the land as far as you have walked, with the villages, caves and places you have found.",
			"Each new region pays experience the first time you enter it."]},
	{"id": "character", "section": BASICS, "title": "Levels, Attributes and Class", "icon": ["menu", "class"], "screen": "attributes",
		"text": ["Each level gives 5 attribute points to spend on the Character screen.",
			"At level 10 you choose a class. Its tree gives abilities and passive gifts as your class level grows.",
			"Talents open at level 50, and a second class at level 425."]},
	{"id": "codex", "section": BASICS, "title": "The Codex", "icon": ["menu", "codex"], "screen": "codex",
		"text": ["The Codex keeps everything you have met and done: the bestiary of monsters (dark until first slain), the factions, the world's history, the Fishing Journal, achievements and a count of what you have gathered and caught.",
			"Achievements pay gold and some give titles to wear. Slay 50 of one kind of monster and your blows on that kind land harder."]},
	{"id": "heartline", "section": BASICS, "title": "The Heartline", "icon": ["menu", "progression"], "screen": "progression",
		"text": ["One track that everything feeds: quests, Fishing Journal pages, blood moons, village workshops, bosses, master and joint crafts, pets and mounts, and the museum all add Heart points.",
			"Each of its 25 ranks gives a little more damage, armour, magic and health, and some ranks give a perk that reaches back into the things that fed it. The Progression screen has its own Heartline tab."]},
	{"id": "museum", "section": BASICS, "title": "The Museum", "icon": ["item", "trophy_stand"], "screen": "museum",
		"keys": [["interact", "Visit the museum at its pedestal"]],
		"text": ["Every village square has a gilded pedestal: the hall of the Museum of the Wilds. All the halls share one collection, so give at whichever is nearest.",
			"The museum has four wings: the Aquarium (one of every Fishing Journal fish), the Gem Gallery (one gem of each kind, any grade), the Reliquary (every relic) and the Hall of the Fallen (a cast of every beaten boss's trophy; your own stays at home).",
			"A gift is given up for good, apart from trophies. Each finished wing pays gold, some a title, and a small bonus that lasts. Every gift and every wing also adds Heartline points."],
		"tips": ["The Museum screen, under Collection, shows what is still missing, even away from a hall.", "A worn relic is never taken: take it off first."]},
	{"id": "skills", "section": SKILLS, "title": "Skills", "icon": ["menu", "professions"], "screen": "professions",
		"text": ["Every character has ten skills, from level 1 to 250. Four gather (Mining, Woodcutting, Herbalism, Fishing) and six craft (Building, Blacksmithing, Alchemy, Cooking, Enchanting, Salvaging).",
			"A skill grows by doing its work. Past level 100 come the mastery levels: slower to earn, each adding a little less.",
			"Master and Grandmaster titles wait at the top of each skill."]},
	{"id": "professions", "section": SKILLS, "title": "Professions", "icon": ["menu", "professions"], "screen": "professions",
		"text": ["A profession is the trade a character lives by. There are twelve, and a character follows three, chosen when they are made: one main profession (up to level 75) and two side ones (up to level 50).",
			"A profession levels by doing its work (mining for a Miner, felling trees for a Woodcutter, keeping monsters down for a Guard). It makes its skills faster to learn and better at what they do.",
			"Every profession learns a perk at levels 10, 20, 30, 40 and 50, and a main profession two more at 60 and 75.",
			"Your side professions sleep until level 175."]},
	{"id": "fishing", "section": SKILLS, "title": "Fishing", "icon": ["item", "fishing_rod"],
		"keys": [["attack", "Cast where you point"], ["interact", "Cast at the nearest water"], ["hotbar_7", "Fishing rod"]],
		"text": ["Cast into any water. The float bobs, a fish may nibble, then it is dragged under. Pull straight away to hook it: the \"!\" is gold while a hook would be perfect.",
			"Then reel. Hold to reel in, which raises the line's tension, and let go to ease it. The catch comes in while the tension sits in the green band.",
			"Now and then the fish runs and pulls the tension up: ease off or the line snaps. Left slack too long, it slips the hook. A reel that never went into the red is a clean catch, worth more."]},
	{"id": "fishing_journal", "section": SKILLS, "title": "The Fishing Journal", "icon": ["item", "golden_carp"], "screen": "codex", "codex_tab": "journal",
		"text": ["The Fishing Journal, in the Codex, keeps every fish there is: 21 fish on 5 pages.",
			"The rare ones keep their own conditions: some bite only in rain, snow, storms or falling ash, some only at dawn, midday or night, some only in rivers, deep water, caves or beside bogs, and one only under a blood moon.",
			"Catch every fish on a page to earn that page's reward."]},
	{"id": "tavern_dice", "section": VILLAGE_LIFE, "title": "Hearth Dice", "icon": ["item", "ember_ale"],
		"text": ["Grown-up villagers play Hearth Dice after work, at dusk and at night. Once a village has built its inn, they play at any hour. Talk to one and choose Play dice.",
			"Pick a stake and you both put it in the pot. You roll five dice, click the ones to keep, then roll the rest once or stand. The villager then takes their turn, and the better hand takes the pot. A draw gives both stakes back. Leaving mid-game stands on what you rolled.",
			"Hands, best first: five of a kind, four of a kind, a full house (three and a pair), a straight (five in a row), three of a kind, two pairs, a pair. Equal hands go to the higher dice.",
			"Players get tougher further out. Near villages play for fun (from level 1), Regulars keep good hands (150), Sharp players watch your dice and sneak one more (450), and Old Hands roll twice (800). Stakes grow with the village, and each villager plays three games a day.",
			"Win three in a row (at any tables) and the villager hands you a small prize from their table. Better tables give better prizes."],
		"tips": ["Keep both pairs of two pairs, and four dice in a row to chase a straight.", "A loss ends your run of wins. A draw doesn't."]},
]

## Pages that open at a level of their own (not a feature).
const LEVEL_PAGES: Array[Dictionary] = [
	{"id": "home_comfort", "level": 10, "title": "Home Comfort", "icon": ["item", "rug"], "screen": "build",
		"text": ["A bed you sleep in is your home, and what stands round it makes it comfortable. Furniture within seven tiles of the bed counts, each kind once (chairs twice): rugs, bookshelves, plants, tables, candles, banners, statues, braziers, cupboards, benches, flower beds, planters, trophy stands and lantern posts. A fireplace or a fountain counts double, and a torch, a chest or a crafting table counts half.",
			"Every two pieces raise comfort one level: Bare (0), Plain, Snug, Cosy, Homely and Hearthful (5). In build mode, the gold line under a piece shows what it would do for the nearest bed.",
			"Sleep in your bed and you wake Well Rested: 10% more experience and faster healing, for 10 minutes and 4 more for each comfort level (half an hour in a Hearthful home). Any comfort also gives a Comfort buff for 30 minutes, which at level 5 adds 15% experience, 10% health and faster healing."],
		"tips": ["An inn's rest lasts 20 minutes, so a home at comfort 3 or more rests you longer.", "Furniture in another house does not count: comfort is counted in the room the bed stands in."]},
	{"id": "ability_ways", "level": 10, "title": "Ways, Runes and Unbound", "icon": ["menu", "abilities"], "screen": "abilities",
		"text": ["At tier III every ability takes one of two ways, chosen in the Abilities screen. A move that hits picks Ruin (harder, and burning) or Command (stuns and throws further). A guard or boon picks Endure (longer, stronger) or Swift (half the cost, a little healing). A zone or summon picks Many (wider, one more) or Long (lasts longer).",
			"From tier II each ability has a rune slot. Runes open as you level, from 20 to 420: Pulling, Embers, Frost, Venom, Thunder, Sparks, Leeching, Trails, Haste and Echoes. Swap them freely.",
			"While your Ego bar is full (Unbound), every ability plays as a bigger form: 40% harder, wider, and one more of whatever it throws or calls.",
			"Some moves hold charges: a number in the key's corner shows how many uses are stored, one coming back each cooldown."],
		"tips": ["A way can be changed at any time, for free."]},
	{"id": "blood_moon", "level": 10, "title": "The Blood Moon", "icon": ["item", "moonblood_shard"],
		"text": ["After the third day, one night in five may rise as a blood moon: twice as long, and red.",
			"A while after it rises, the Crimson Host comes for you wherever you are out under it: three waves of Moon-Mad Elites, the last led by a Champion. They leave Moonblood Shards.",
			"Once world bosses open (level 575), the Red Herald follows the Host: a boss that walks nowhere else, with a hoard of its own. At dawn whatever is left of the hunt melts away."],
		"tips": ["The Host waits out a raid on your home.", "One rare fish rises only under a blood moon."]},
	{"id": "hidden_shrines", "level": 15, "title": "Hidden Shrines", "icon": ["item", "heart_shard"],
		"keys": [["interact", "Push a block, turn a mirror, pull the reset lever"]],
		"text": ["Some ruins hide a moss-grown slab. Brush it clean and stairs lead down into a shrine-keepers' puzzle hall. Hidden shrines stay off the map until you find one.",
			"Push a stone block and it slides one tile away from you. Every pressure plate must be held at once, by a block or by you standing on it. A sun lens throws a beam; a bronze mirror turns it, and using the mirror flips it the other way.",
			"Light every clear crystal and keep every violet ward-stone dark. When all of that is true at once, the vault gate opens for good: a relic, a chest and one of the keepers' tablets wait inside.",
			"There are six kinds of hall, harder the further from the Sanctuary: from level 15, 120, 300, 550, 800 and 1000. Their relics are rarer as they get harder."],
		"tips": ["Stuck? The lever by the stairs sets every block and mirror back.", "A block pushed against a wall can't be pulled back out, so look before you push.", "A relic found before level 425 waits in your bag until relics open."], "screen": "codex", "codex_tab": "lore"},
	{"id": "milestones", "level": 300, "title": "Milestone Rewards", "icon": ["menu", "titles"],
		"text": ["From level 300 to 600 the climb is slow, so every 50 levels pays out: a title to wear, a whole look for the Wardrobe, or a recipe nobody else can teach.",
			"Titles: the Grindstone (300), the Undaunted (450), the Unyielding (600). Looks: Ironbound (350), Grave Warden (550), Heartforged (600). Recipes: Grinder's Feast (400), Warden's Draught (500)."],
		"screen": "titles"},
]

## More about a feature than its one line in Unlocks: feature id -> page
## fields (text paragraphs, keys, tips, screen).
const MORE := {
	"building": {"screen": "build", "keys": [["build_mode", "Build mode"], ["recall_home", "Recall home"]],
		"text": ["Build mode lays walls, floors, doors, furniture and decorations. A bed you sleep in makes that place home: you wake there after dying, and {recall_home} takes you back."]},
	"combat_styles": {"text": ["Style masters teach in dojos out in the wild, a little way from villages. Your chosen style sits in hotbar slot 1."]},
	"talents": {"screen": "talents", "text": ["A talent point comes every second level. The points earned before level 50 are waiting for you."]},
	"farming": {"text": ["Lay farm plots in build mode and sow seeds. Crops grow watered or not, faster in the rain and faster near a scarecrow, and each keeps its own season."]},
	"waystones": {"screen": "map", "text": ["Lay a hand on a waystone to wake it. A woken stone lists the others you can travel to."]},
	"side_professions": {"screen": "professions", "text": ["Your two side professions start to gain experience and give their bonuses, up to level 50."]},
	"pets": {"screen": "pets", "text": ["Critters (rabbits, birds, butterflies, frogs) bring a gift that grows as they do: speed, magic find, mana or health.",
		"A monster worn down below a third of its health can be tamed, and then fights at your side.",
		"Up to 8 pets, each to level 50, with a talent point every 5 levels and a collar and charm to wear."]},
	"magic": {"screen": "magic", "text": ["The Altar of Magic burns violet far out. Take up a school there; its spells go in hotbar slot 2."]},
	"mounts": {"screen": "pets", "keys": [["mount", "Mount and dismount"]],
		"text": ["Wild herds graze the land: ponies and horses on the meadows, sand striders on the dunes, frost elk in the snow. They shy from anyone who comes at them fast, so walk up slowly.",
			"Hold out a taming treat ({interact} with one in the bag). Each treat builds trust; when it trusts you fully it is yours, with a whistle to call it. Striking it, or riding up to it, undoes the work."]},
	"ego": {"text": ["Ego grows from kills (stronger foes count more), kill streaks and perfect dodges. Heavy blows, dying and long rests lower it.",
		"It has a bar of its own above the hotbar. Fill it and you are Unbound: a 20-second burst, counted down on the bar, after which Ego falls back to Bold."]},
	"settlers": {"text": ["Each settler lives in a house you built, with a bed inside, and brings a trade: a blacksmith or an alchemist sells wares, a trader buys and sells, a farmer waters your plots and gathers what is ripe, a guard shoots at monsters near your home, a trainer drills you once a day, and an elder sets you tasks for growing your home into a village.",
		"Invite one from a village for gold, or leave an empty house with a bed: each morning a newcomer may move in.",
		"Talk to a blacksmith, alchemist or farmer at home to grow their house into a workshop: a forge, a laboratory or a stable, three levels each. Each level costs gold and rare finds (blood moon shards, journal fish, boss trophies, heart shards), opens new gear, brews or tack, and makes forged gear stronger, brews richer or pets and mounts better."]},
	"heartdeep": {"text": ["The Heartdeep drops below the Sanctuary, floor after floor: touch the Sanctuary's waystone and choose Go down. Clear a floor and the stairs down open with the way out beside them. There is no clock and no way back up, so leave with what you carry or go deeper.",
		"Every floor is harder than the last. A guardian waits every fifth floor and a world boss every tenth, and every fifth floor leaves a hoard, richer the deeper you go. Your deepest floor is kept as a record."]},
	"relics": {"screen": "relics", "keys": [["relic_ability", "Relic power"]]},
	"evolution": {"screen": "evolution"},
	"runes": {"screen": "runes"},
	"pact": {"screen": "pact", "keys": [["open_system", "Open the System window"]]},
	"echoes": {"screen": "echoes"},
	"monster_town": {"screen": "town"},
	"flight": {"keys": [["toggle_flight", "Fly and land"]]},
	"shadows": {"keys": [["raise_shadow", "Raise a fallen foe"], ["shadow_swap", "Swap places with a shadow"]]},
}

static var _pages: Array[Dictionary] = []
static var _by_id: Dictionary = {}

## Page ids read at least once.
var read: Dictionary = {}
var _player: Player


func setup(player: Player) -> void:
	_player = player
	SaveGame.register("handbook", self)


## Every page, in reading order: the basics, then skills, then each act's
## features by level.
static func pages() -> Array[Dictionary]:
	if _pages.is_empty():
		_build()
	return _pages


static func page(id: String) -> Dictionary:
	if _pages.is_empty():
		_build()
	return _by_id.get(id, {})


static func _build() -> void:
	_pages.clear()
	_by_id.clear()
	for entry: Dictionary in START_PAGES:
		var start := entry.duplicate(true)
		start["level"] = 1
		_add(start)
	var later: Array[Dictionary] = []
	for feature: Dictionary in Unlocks.FEATURES:
		var entry := {"id": feature["id"], "feature": feature["id"], "level": int(feature["level"]), "title": feature["name"],
			"icon": feature.get("icon", ["menu", "journal"]), "text": [feature["text"]], "coming": feature.get("coming", false)}
		if feature.has("screen"):
			entry["screen"] = feature["screen"]
		var more: Dictionary = MORE.get(feature["id"], {})
		for key: String in more:
			if key == "text":
				(entry["text"] as Array).append_array(more["text"])
			else:
				entry[key] = more[key]
		later.append(entry)
	for entry: Dictionary in LEVEL_PAGES:
		later.append(entry.duplicate(true))
	# Stable by level: features keep their Unlocks order within a level.
	var ordered: Array[Dictionary] = []
	for level: int in _levels_of(later):
		for entry: Dictionary in later:
			if int(entry["level"]) == level:
				ordered.append(entry)
	for entry: Dictionary in ordered:
		entry["section"] = Unlocks.act_of(int(entry["level"]))["name"]
		_add(entry)


static func _levels_of(entries: Array[Dictionary]) -> Array:
	var levels: Array = []
	for entry: Dictionary in entries:
		if not int(entry["level"]) in levels:
			levels.append(int(entry["level"]))
	levels.sort()
	return levels


static func _add(entry: Dictionary) -> void:
	for key: String in ["text", "keys", "tips"]:
		if not entry.has(key):
			entry[key] = []
	_pages.append(entry)
	_by_id[entry["id"]] = entry


## The sections in reading order.
static func sections() -> Array[String]:
	var names: Array[String] = []
	for entry: Dictionary in pages():
		if not entry["section"] in names:
			names.append(entry["section"])
	return names


## A page's picture: [kind, key] as in Unlocks, or ["atlas", index] for
## an item icon by its place in the sheet.
static func icon(entry: Dictionary) -> Texture2D:
	var spec: Array = entry.get("icon", ["menu", "journal"])
	match spec[0]:
		"menu":
			return MenuIcons.icon(spec[1])
		"map":
			return MapIcons.texture(spec[1])
		"atlas":
			return ItemDB.icon(int(spec[1]))
		"item":
			if ItemDB.ITEMS.has(spec[1]):
				return Item.create(spec[1]).icon()
	return MenuIcons.icon("journal")


static func level_of(id: String) -> int:
	return int(page(id).get("level", 1))


## Whether a page can be read by this player now.
static func is_open(player: Node, id: String) -> bool:
	var entry := page(id)
	if entry.is_empty():
		return false
	if entry.has("feature"):
		return Unlocks.is_open(player, entry["feature"])
	if Unlocks.everything_open:
		return true
	var leveling: Variant = player.get("leveling") if player else null
	return leveling == null or int(leveling.level) >= int(entry["level"])


static func open_count(player: Node) -> int:
	return pages().filter(func(entry: Dictionary) -> bool: return is_open(player, entry["id"])).size()


## Text with each {action} written as the key bound to it now, in gold.
## Unbound keys read as the action's name.
static func words(text: String) -> String:
	var result := text
	var from := result.find("{")
	while from >= 0:
		var to := result.find("}", from)
		if to < 0:
			break
		var action := result.substr(from + 1, to - from - 1)
		if InputMap.has_action(action):
			var key := key_name(action)
			var shown := "[color=#%s]%s[/color]" % [UITheme.GOLD.to_html(false), key]
			result = result.substr(0, from) + shown + result.substr(to + 1)
			from = result.find("{", from + shown.length())
		else:
			from = result.find("{", to)
	return result


## The key bound to an action, its first one only ("W", "Left mouse").
static func key_name(action: String) -> String:
	var bound := GameSettings.describe(action)
	if bound == "unbound" or bound == "-":
		return GameSettings.action_name(action)
	return bound.split(" / ")[0]


## Pages open but not yet read, past the basics (the basics are all new at
## the start, and the menu would shout about them).
func unread_count() -> int:
	if _player == null:
		return 0
	var count := 0
	for entry: Dictionary in pages():
		if int(entry["level"]) > 1 and not read.has(entry["id"]) and is_open(_player, entry["id"]):
			count += 1
	return count


func mark_read(id: String) -> void:
	if not read.has(id):
		read[id] = true
		SaveGame.request_save()


func save_data() -> Dictionary:
	return {"read": read.keys()}


func load_data(data: Dictionary) -> void:
	read.clear()
	for id: Variant in data.get("read", []):
		read[str(id)] = true
