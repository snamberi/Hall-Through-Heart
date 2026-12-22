class_name Unlocks
extends RefCounted
## What opens at which level: one table for the whole game (see
## docs/PROGRESSION_PLAN.md). Features open in pairs at milestones 50
## levels apart (25, 75 ... 1025); Building comes early on its own at 10,
## Talents on their own at 50, Magic alone at 250, Settlers alone at 400,
## the Heartdeep at 1125 and the Eight Echoes at 1175. The story ends at
## 1200, where the Heart Chamber opens with the last beat. Every system asks
## `allow(player, id)` (or `is_open`) before letting the player in.
##
## A feature with "after" opens with a deed instead of a level:
## "first_boss" when the player's first boss falls (a crypt's master, a
## world boss, any of them). Its "level" only says where it sits on the
## Progression page, in the Handbook and the Quest Book: the first level
## that deed can be done at. It is not one of the level milestones.
##
## "icon" is [kind, key]: "menu" a menu screen's icon, "map" a map icon,
## "item" an item's own icon.

const ACTS := [
	{"name": "Act I: Wanderer", "from": 1, "to": 175, "text": "Learn the land.",
		"story": "You wake under a sky you do not know, with nothing but your hands."},
	{"name": "Act II: Settler", "from": 225, "to": 425, "text": "Put down roots.",
		"story": "The land has stopped testing you. Now it asks what you will build on it."},
	{"name": "Act III: Warden", "from": 475, "to": 675, "text": "Hold what you built.",
		"story": "Others have come to live in your shadow. The dark has noticed them too."},
	{"name": "Act IV: Awakened", "from": 725, "to": 925, "text": "The heart notices you.",
		"story": "Deep below, something old turns toward you, and the ground beats in answer."},
	{"name": "Act V: Heartbound", "from": 975, "to": 1200, "text": "Reach the heart.",
		"story": "Every road now runs downward, to the place where the beating began."},
]

const FEATURES := [
	{"id": "building", "level": 10, "name": "Building and a home", "icon": ["menu", "build"],
		"text": "Build mode (B): walls, floors, furniture, beds, chests, and a home to recall to."},
	{"id": "combat_styles", "level": 25, "name": "Combat styles", "icon": ["menu", "abilities"],
		"text": "The rare style teachers open their doors. A style takes the first hotbar slot."},
	{"id": "talents", "level": 50, "name": "Talents", "icon": ["menu", "talents"],
		"text": "The passive talent tree. Points earned before now are kept for you.", "screen": "talents"},
	{"id": "farming", "level": 75, "name": "Farming", "icon": ["item", "wheat_seeds"],
		"text": "Farm plots, seeds, watering and scarecrows."},
	{"id": "waystones", "level": 125, "name": "Waystone travel", "icon": ["map", "waystone"],
		"text": "Attune waystones and travel between them."},
	{"id": "treasure_maps", "level": 125, "name": "Treasure maps", "icon": ["item", "treasure_map"],
		"text": "Read the maps found in chests and dig up what they lead to."},
	{"id": "side_professions", "level": 175, "name": "Side professions", "icon": ["menu", "professions"],
		"text": "Your two side trades wake: they gain experience and give their bonuses."},
	{"id": "bounties", "level": 175, "name": "Bounties", "icon": ["map", "bounty"],
		"text": "Village bounty boards, and named marks with traits of their own."},
	{"id": "pets", "level": 225, "name": "Pets", "icon": ["menu", "pets"],
		"text": "Tame creatures with treats; they level up and fight beside you.", "screen": "pets"},
	{"id": "dungeons", "level": 225, "name": "Crypts and dungeons", "icon": ["map", "dungeon"],
		"text": "Sealed crypts and dungeon runs, ending at a great boss door."},
	# Opens with your first boss, not a level (crypts, where the first bosses
	# wait, open at 225).
	{"id": "evolution", "level": 225, "after": "first_boss", "name": "Race evolution", "icon": ["menu", "evolution"],
		"text": "Your race's paths: stages with new looks, powers and passives. Opens when your first boss falls.", "screen": "evolution"},
	{"id": "magic", "level": 250, "name": "Magic", "icon": ["menu", "magic"],
		"text": "The Altar of Magic, the magic slot, its schools and spells.", "screen": "magic"},
	{"id": "gems", "level": 275, "name": "Gems and sockets", "icon": ["item", "ruby_2"],
		"text": "Set gems into socketed gear; gems start to drop."},
	{"id": "mounts", "level": 275, "name": "Mounts", "icon": ["item", "horse_whistle"],
		"text": "Whistles call ponies, horses and stranger steeds to ride. Tame wild ones with treats."},
	{"id": "boats", "level": 325, "name": "Boats and islands", "icon": ["item", "rowboat"],
		"text": "Row out to the islands and their richer land."},
	{"id": "animal_farming", "level": 325, "name": "Animal farming", "icon": ["item", "egg"],
		"text": "Lures, pens and a farmhouse; breed animals and raise their young."},
	{"id": "ego", "level": 375, "name": "Ego", "icon": ["item", "ember_crown"],
		"text": "The ego gauge fills as you fight well: more damage, speed and crits at every fifth of the bar, and a cost for each. A full bar is Unbound, a 20-second burst."},
	{"id": "festivals", "level": 375, "name": "Festivals", "icon": ["item", "festival_token"],
		"text": "Festival games and the blood-moon bazaar."},
	{"id": "settlers", "level": 400, "name": "Settlers", "icon": ["map", "village"],
		"text": "Villagers move into the houses you build, each bringing a shop, a trainer or a quest line. Raiders will come for it."},
	{"id": "second_class", "level": 425, "name": "Second class", "icon": ["menu", "class"],
		"text": "Choose a second class and climb its tree."},
	{"id": "relics", "level": 425, "name": "Relics and belts", "icon": ["menu", "relics"],
		"text": "The relic bag and its powers; belt slots.", "screen": "relics"},
	{"id": "legendaries", "level": 475, "name": "Legendary hunts", "icon": ["item", "phoenix_ring"],
		"text": "Legendary items and whole item sets start to drop."},
	{"id": "village_projects", "level": 525, "name": "Village projects", "icon": ["map", "building"],
		"text": "Help villages build: wells, walls, markets and more."},
	{"id": "root_tech", "level": 525, "name": "Root tech", "icon": ["item", "heartstone"],
		"text": "Root machines that cut, delve and tend for you."},
	{"id": "world_bosses", "level": 575, "name": "World bosses", "icon": ["map", "boss"],
		"text": "World boss arenas stir, named minibosses roam, and the Red Herald answers the blood moon."},
	{"id": "graveyard_rite", "level": 575, "name": "The graveyard rite", "icon": ["map", "graveyard"],
		"text": "Rotten corpses, the Corpse of Roots and the ghosts of old graves."},
	{"id": "saint_lull", "level": 625, "name": "Saint Lull's House", "icon": ["map", "orphanage"],
		"text": "The orphanage on the hill, and what it hides."},
	{"id": "trinkets", "level": 675, "name": "Trinkets and artifacts", "icon": ["item", "relic_moonlit_bell"],
		"text": "Accessory slots, and artifacts that grow through three levels."},
	{"id": "runes", "level": 675, "name": "Runes and infusions", "icon": ["menu", "runes"],
		"text": "Carve runes into gear and infuse it.", "screen": "runes"},
	{"id": "pact", "level": 725, "name": "The Pact", "icon": ["menu", "pact"],
		"text": "The chapel, the System and the Trials of the Pact.", "screen": "pact"},
	{"id": "gates", "level": 725, "name": "Gates", "icon": ["map", "gate"],
		"text": "Gates tear open in the world. You start at hunter rank E."},
	{"id": "caravans", "level": 775, "name": "Caravans", "icon": ["map", "caravan"],
		"text": "Sponsor and escort the wayfarers' caravans; earn Road Standing."},
	{"id": "echoes", "level": 775, "name": "Echoes", "icon": ["menu", "echoes"],
		"text": "Devour what you defeat, name it and wear its echo.", "screen": "echoes"},
	{"id": "shadows", "level": 825, "name": "Shadows", "icon": ["item", "void_shard"],
		"text": "The Vigil: Necromancers become Shade Sovereigns and raise shadows."},
	{"id": "monster_town", "level": 825, "name": "Monster town", "icon": ["menu", "town"],
		"text": "Your named monsters settle a town of their own.", "screen": "town"},
	{"id": "oaths", "level": 875, "name": "Oaths", "icon": ["map", "oath"],
		"text": "Swear oaths at village stones; keep them, or wear the brand."},
	{"id": "heartroots", "level": 875, "name": "Heartroots", "icon": ["map", "heartroot"],
		"text": "Wake the god's roots and bind them; the held land is kinder."},
	{"id": "flight", "level": 925, "name": "Flight Awakening", "icon": ["item", "harpy_feather"],
		"text": "Puzzlementson, the Trial of Panic, and wings."},
	{"id": "sword_keeper", "level": 975, "name": "The Sword Keeper", "icon": ["map", "castle"],
		"text": "The eight bosses' marks and the mythic sword."},
	{"id": "trade_house", "level": 975, "name": "Trade House", "icon": ["map", "caravan"],
		"text": "Your own caravans, drivers and routes.", "coming": true},
	{"id": "weapon_awakening", "level": 1025, "name": "Weapon awakening", "icon": ["menu", "mastery"],
		"text": "The awakening quest for a weapon mastered to 400."},
	{"id": "mythic", "level": 1025, "name": "Mythic gear", "icon": ["item", "orb_of_awakening"],
		"text": "Mythic items drop and can be crafted."},
	{"id": "heartdeep", "level": 1125, "name": "The Heartdeep", "icon": ["map", "dungeon"],
		"text": "An endless descent below the Sanctuary, from its waystone: floor after floor, harder each time, with hoards, bosses and a deepest-floor record."},
	{"id": "eight_echoes", "level": 1175, "name": "The Eight Echoes", "icon": ["map", "boss"],
		"text": "Stronger echoes of the eight great bosses wait in their own lands. Each leaves a key; all eight open the Heart's chamber."},
	{"id": "heart_chamber", "level": 1200, "name": "The Heart Chamber", "icon": ["item", "heart_shard"],
		"text": "Where the Heart still beats: the last fight, and the end of the story."},
	{"id": "last_beat", "level": 1200, "name": "The last beat", "icon": ["item", "heartstone_ingot"],
		"text": "The highest level: a title and a crown of your own."},
]

## Rarity that can drop, by level (inner steps of the ladder):
## [level, highest rarity]. Rarity: 0 common .. 5 mythic.
const RARITY_STEPS := [[1, 1], [50, 2], [225, 3], [475, 4], [1025, 5]]

## The local player's level, kept by Leveling: what loot may roll.
static var current_level := 1
## For tests and debugging: everything open regardless of level.
static var everything_open := false
static var _by_id: Dictionary = {}


static func feature(id: String) -> Dictionary:
	if _by_id.is_empty():
		for entry: Dictionary in FEATURES:
			_by_id[entry["id"]] = entry
	return _by_id.get(id, {})


static func level_of(id: String) -> int:
	return int(feature(id).get("level", 1))


## Whether a level alone opens a feature. One opened by a deed ("after")
## never opens by level; ask `is_open` with the player for it.
static func is_open_at(id: String, level: int) -> bool:
	if everything_open:
		return true
	if after_of(id) != "":
		return false
	return level >= level_of(id)


static func is_open(player: Node, id: String) -> bool:
	if everything_open:
		return true
	var after := after_of(id)
	if after != "":
		return player == null or deed_done(player, after) or _already_used(player, id)
	var leveling: Variant = player.get("leveling") if player else null
	return leveling == null or is_open_at(id, int(leveling.level))


## An old save that already took a stage of evolution keeps it open.
static func _already_used(player: Node, id: String) -> bool:
	if id == "evolution":
		var stage: Variant = player.get("evolution_stage")
		return stage != null and int(stage) > 0
	return false


## The deed a feature waits for ("first_boss"), or "" for one opened by level.
static func after_of(id: String) -> String:
	return str(feature(id).get("after", ""))


## Whether the player has done a deed a feature waits for.
static func deed_done(player: Node, deed: String) -> bool:
	match deed:
		"first_boss":
			return first_boss_beaten(player)
	return false


## Whether any boss has fallen to this player (the Codex keeps the count, so
## an old save with bosses beaten counts too).
static func first_boss_beaten(player: Node) -> bool:
	if player == null or player.get_parent() == null:
		return false
	var codex: Node = player.get_parent().get_node_or_null("Codex")
	if codex == null:
		return false
	var kills: Variant = codex.get("boss_kills")
	if kills is Dictionary and not (kills as Dictionary).is_empty():
		return true
	var counts: Variant = codex.get("stats")
	return counts is Dictionary and int((counts as Dictionary).get("bosses", 0)) > 0


## Whether a feature counts as open on the Progression page: by level, or
## by its deed.
static func reached(player: Node, entry: Dictionary, level: int) -> bool:
	var after := str(entry.get("after", ""))
	if after != "":
		return everything_open or deed_done(player, after)
	return int(entry["level"]) <= level


## The features opened by level: the milestone ladder.
static func ladder() -> Array:
	return FEATURES.filter(func(f: Dictionary) -> bool: return str(f.get("after", "")) == "")


## Features opened by a deed, waiting for this one ("first_boss").
static func after_deed(deed: String) -> Array:
	return FEATURES.filter(func(f: Dictionary) -> bool: return str(f.get("after", "")) == deed)


## How a locked feature says when it opens: "Opens at level 250", or
## "Opens when your first boss falls".
static func opens_text(id: String) -> String:
	match after_of(id):
		"first_boss":
			return "Opens when your first boss falls"
	return "Opens at level %d" % level_of(id)


## Whether the player may use a feature; if not, says so (a short card)
## and returns false.
static func allow(player: Node, id: String) -> bool:
	if is_open(player, id):
		return true
	var info := feature(id)
	var heading := "DEFEAT YOUR FIRST BOSS" if after_of(id) == "first_boss" else "OPENS AT LEVEL %d" % int(info.get("level", 1))
	Events.announcement.emit(heading, "%s: %s" % [info.get("name", id), locked_line(id)])
	return false


## One line for a locked feature's prompt.
static func locked_line(id: String) -> String:
	if after_of(id) == "first_boss":
		return "It opens when your first boss falls: a crypt's master or a world boss."
	return "Come back at level %d." % level_of(id)


## The prompt for something that is locked, or `prompt` when open.
static func prompt(player: Node, id: String, prompt_text: String) -> String:
	if is_open(player, id):
		return prompt_text
	if after_of(id) == "first_boss":
		return "%s (opens when your first boss falls)" % prompt_text
	return "%s (opens at level %d)" % [prompt_text, level_of(id)]


## The highest rarity that may drop at a level.
static func rarity_cap(level: int) -> int:
	if everything_open:
		return 5
	var cap := 1
	for step: Array in RARITY_STEPS:
		if level >= int(step[0]):
			cap = int(step[1])
	return cap


## Features opening at exactly this level (not those opened by a deed).
static func opening_at(level: int) -> Array:
	return ladder().filter(func(f: Dictionary) -> bool: return int(f["level"]) == level)


## Every feature shown at this level on the Progression page, those opened
## by a deed included.
static func shown_at(level: int) -> Array:
	return FEATURES.filter(func(f: Dictionary) -> bool: return int(f["level"]) == level)


## The milestone levels, in order.
static func milestones() -> Array:
	var levels: Array = []
	for entry: Dictionary in ladder():
		if not int(entry["level"]) in levels:
			levels.append(int(entry["level"]))
	levels.sort()
	return levels


## The next `count` features the level ladder opens above `level`, nearest
## first (for the level tag's tooltip).
static func next_unlocks(level: int, count: int = 3) -> Array:
	var ahead := ladder().filter(func(f: Dictionary) -> bool: return int(f["level"]) > level)
	ahead.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a["level"]) < int(b["level"]))
	return ahead.slice(0, count)


## A tooltip for the level tag: the next three unlocks, with when and what.
static func next_unlocks_text(level: int) -> String:
	var ahead := next_unlocks(level, 3)
	if ahead.is_empty():
		return "Level %d. Everything is open." % level
	var lines: Array[String] = ["Level %d. Next to open:" % level]
	for entry: Dictionary in ahead:
		lines.append("  Lv %d  %s: %s" % [int(entry["level"]), str(entry["name"]), str(entry.get("text", ""))])
	lines.append("(The Progression page shows them all.)")
	return "\n".join(lines)


## The next milestone above a level, or -1 past the last.
static func next_milestone(level: int) -> int:
	for milestone: int in milestones():
		if milestone > level:
			return milestone
	return -1


static func opened_count(level: int) -> int:
	return ladder().filter(func(f: Dictionary) -> bool: return int(f["level"]) <= level).size()


static func act_of(level: int) -> Dictionary:
	var found: Dictionary = ACTS[0]
	for act: Dictionary in ACTS:
		if level >= int(act["from"]):
			found = act
	return found


static func icon(id: String) -> Texture2D:
	var spec: Array = feature(id).get("icon", ["menu", "journal"])
	match spec[0]:
		"menu":
			return MenuIcons.icon(spec[1])
		"map":
			return MapIcons.texture(spec[1])
		"item":
			if ItemDB.ITEMS.has(spec[1]):
				return Item.create(spec[1]).icon()
	return MenuIcons.icon("journal")
