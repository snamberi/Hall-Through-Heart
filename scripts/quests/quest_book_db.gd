class_name QuestBookDB
extends RefCounted
## Every quest in the Quest Book, grouped into chapters. Quests form trees:
## a quest opens once all it "requires" are done, and completes itself the
## moment its objectives are met (see QuestBook for how they are checked).
##
## A quest: {"id", "chapter", "title", "text", "icon", "requires": [ids],
##   "objectives": [{"type", ...}], "rewards": {"xp", "gold", "items"},
##   "big": true for milestones}. Icons are {"atlas": n}, {"item": id} or
##   {"monster": id}.

const CHAPTERS: Array[Dictionary] = [
	{"id": "main", "color": Color("e0b860"), "name": "Main Story", "icon": {"atlas": 41}},
	{"id": "lessons", "color": Color("f0d890"), "name": "Lessons", "icon": {"atlas": 101}},
	{"id": "combat", "color": Color("e06a5a"), "name": "Combat", "icon": {"atlas": 0}},
	{"id": "magic", "color": Color("6aa8f0"), "name": "Magic", "icon": {"atlas": 34}},
	{"id": "classes", "color": Color("d89a5a"), "name": "Classes", "icon": {"atlas": 6}},
	{"id": "equipment", "color": Color("a8b4c8"), "name": "Equipment", "icon": {"atlas": 7}},
	{"id": "crafting", "color": Color("c89a6a"), "name": "Crafting", "icon": {"atlas": 54}},
	{"id": "mining", "color": Color("9aa0b0"), "name": "Mining", "icon": {"atlas": 49}},
	{"id": "farming", "color": Color("8ac860"), "name": "Farming", "icon": {"atlas": 44}},
	{"id": "fishing", "color": Color("5ac0c8"), "name": "Fishing", "icon": {"atlas": 45}},
	{"id": "hunting", "color": Color("b88a5a"), "name": "Hunting & Cooking", "icon": {"monster": "deer"}},
	{"id": "exploration", "color": Color("6ad0a0"), "name": "Exploration", "icon": {"atlas": 9}},
	{"id": "raids", "color": Color("e05a7a"), "name": "Raids & Bosses", "icon": {"monster": "crimson_fiend"}},
	{"id": "legends", "color": Color("f0c850"), "name": "Legends", "icon": {"item": "ninefold_blade"}},
	{"id": "dead", "color": Color("a0a8c0"), "name": "The Restless Dead", "icon": {"monster": "rotten_corpse"}},
	{"id": "side", "color": Color("c8b88a"), "name": "Side Quests", "icon": {"atlas": 53}},
]

## The book's categories, as the Quest Book's side column groups them:
## each holds chapters, and the Main Story's chapter is split into its story
## parts (see STORY). A chapter left out of every category falls into the
## last one.
const CATEGORIES: Array[Dictionary] = [
	{"id": "story", "name": "Main Story", "icon": {"atlas": 41}, "color": Color("e0b860"), "chapters": ["main"]},
	{"id": "skills", "name": "Lessons & Skills", "icon": {"atlas": 101}, "color": Color("f0d890"), "chapters": ["lessons", "combat", "magic", "classes", "equipment"]},
	{"id": "trades", "name": "Trades", "icon": {"atlas": 54}, "color": Color("c89a6a"), "chapters": ["crafting", "mining", "farming", "fishing", "hunting"]},
	{"id": "world", "name": "The Wide World", "icon": {"atlas": 9}, "color": Color("6ad0a0"), "chapters": ["exploration", "raids", "legends", "dead", "side"]},
]

## The Main Story told in chapters, each opening when the one before it
## is finished: [title, quest ids].
const STORY: Array[Array] = [
	["Waking", ["main_first_step", "main_torchlight", "main_old_blade", "main_awakening", "main_tools", "main_first_forge", "main_wild"]],
	["Faces in the Fog", ["main_village", "main_merchant", "main_warden", "main_elite", "main_cave", "main_class"]],
	["A Roof Overhead", ["main_roof", "main_level25", "main_fields", "main_level75"]],
	["Standing Stones", ["main_waystone", "main_level125", "main_bounty", "main_level175"]],
	["Old Things Below", ["main_ancient", "main_crypt", "main_portal", "main_spark"]],
	["Beyond the Black Water", ["main_voidscar", "main_islands", "main_level425"]],
	["The Six Thrones", ["main_settled", "main_kingslayer", "main_six", "main_level675"]],
	["The Heart Stirs", ["main_pact", "main_gate", "main_level875", "main_wings"]],
	["Heartbound", ["main_keeper", "main_level1100", "main_echoes", "main_last_beat", "main_heart"]],
]
const OPENING_REWARDS := {
	"main_first_step": [65, 25, [["health_potion", 3], ["bandage", 3]]],
	"main_torchlight": [50, 20, [["torch", 4]]],
	"main_old_blade": [85, 35, [["bandage", 4], ["oak_wood", 5]]],
	"main_awakening": [100, 40, [["health_potion", 3], ["jerky", 2]]],
	"main_tools": [125, 55, [["copper_ore", 3], ["coal", 3]]],
	"main_first_forge": [160, 65, [["copper_ingot", 2], ["coal", 3]]],
	"main_wild": [205, 85, [["torch", 6], ["bread", 3]]],
	"main_village": [265, 115, [["bandage", 4], ["health_potion", 3]]],
	"main_merchant": [210, 90, [["health_potion", 2], ["mana_potion", 2]]],
	"main_warden": [260, 115, [["stamina_tonic", 2], ["jerky", 3]]],
	"main_elite": [410, 160, [["torch", 8], ["health_potion", 4]]],
	"main_cave": [490, 200, [["copper_ingot", 3], ["bandage", 4]]],
}
## The elder settler's quest line, in order (see Settlers.elder_advice).
const VILLAGE_LINE: Array[String] = ["village_street", "village_full_houses", "village_square", "village_manor", "village_own"]
const ROMAN: Array[String] = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]


static func chapter_color(id: String) -> Color:
	for chapter in CHAPTERS:
		if chapter["id"] == id:
			return chapter["color"]
	return Color("c8b88a")


## Which part of the story a main quest belongs to (-1 for none).
static func story_part(quest_id: String) -> int:
	for index in STORY.size():
		if quest_id in (STORY[index][1] as Array):
			return index
	return -1


## What a quest pays in goods when it names none itself, by chapter:
## [item, count, from tier]. Gems climb a grade every four tiers.
const GOODS := {
	"main": [["health_potion", 2, 0], ["torch", 4, 0], ["bandage", 3, 0], ["stamina_tonic", 2, 3], ["heart_shard", 1, 8]],
	"combat": [["health_potion", 2, 0], ["bandage", 3, 0], ["might_elixir", 1, 4], ["jerky", 3, 0], ["heart_shard", 1, 9], ["ruby", 1, 5]],
	"magic": [["mana_potion", 2, 0], ["enchanted_dust", 2, 0], ["sages_infusion", 1, 4], ["amethyst", 1, 3], ["sapphire", 1, 6]],
	"classes": [["might_elixir", 1, 0], ["stamina_tonic", 2, 0], ["essence", 3, 0], ["topaz", 1, 4]],
	"equipment": [["copper_ingot", 3, 0], ["iron_ingot", 2, 4], ["silver_ingot", 2, 7], ["enchanted_dust", 3, 0], ["diamond", 1, 6], ["mithril_ingot", 1, 10]],
	"crafting": [["oak_wood", 6, 0], ["coal", 5, 0], ["iron_ingot", 2, 4], ["enchanted_dust", 2, 2], ["gold_ingot", 1, 8]],
	"mining": [["coal", 6, 0], ["copper_ingot", 3, 0], ["iron_ingot", 2, 3], ["silver_ingot", 2, 5], ["gold_ingot", 1, 7], ["mithril_ingot", 1, 10], ["emerald", 1, 4]],
	"farming": [["wheat_seeds", 4, 0], ["carrot_seeds", 4, 0], ["potato_seeds", 3, 0], ["bread", 3, 0], ["pumpkin_seeds", 2, 3], ["sunroot_seeds", 2, 6], ["taming_treat", 2, 2]],
	"fishing": [["grilled_minnow", 3, 0], ["trout_stew", 2, 2], ["salmon_steak", 2, 4], ["glowfin_soup", 1, 6], ["golden_platter", 1, 9]],
	"hunting": [["jerky", 4, 0], ["leather", 3, 0], ["roast_venison", 2, 2], ["hunters_feast", 1, 6], ["bear_pelt", 1, 5]],
	"exploration": [["torch", 5, 0], ["stamina_tonic", 2, 0], ["treasure_map", 1, 5], ["dungeon_key", 1, 7], ["swiftfoot_tea", 1, 3]],
	"raids": [["health_potion", 3, 0], ["heart_shard", 1, 6], ["dungeon_key", 1, 5], ["might_elixir", 2, 3], ["garnet", 1, 5]],
	"legends": [["heart_shard", 2, 0], ["diamond", 1, 0], ["might_elixir", 2, 0], ["void_tonic", 1, 8]],
	"dead": [["bandage", 4, 0], ["bone", 6, 0], ["candles", 2, 0], ["health_potion", 2, 0], ["wraith_cloth", 2, 4], ["heart_shard", 1, 8]],
	"side": [["sweet_roll", 3, 0], ["berry_tart", 2, 0], ["health_potion", 2, 0], ["treasure_map", 1, 6], ["topaz", 1, 4]],
}
## Gear paid for milestones is rolled at the player's level when it is won.
const GEAR := "@gear"

static var _quests: Array[Dictionary] = []
static var _by_id: Dictionary = {}
static var _chapter: String = ""
static var _pages: Array[Dictionary] = []
static var _page_of: Dictionary = {}


static func all() -> Array[Dictionary]:
	if _quests.is_empty():
		_build()
	return _quests


static func find(id: String) -> Dictionary:
	if _quests.is_empty():
		_build()
	return _by_id.get(id, {})


## The pages of the Quest Book's tree, in order: one per chapter, and one
## per part of the Main Story. A page: {"id", "chapter", "category", "name",
## "icon", "color", "quests": [ids in book order]}.
static func pages() -> Array[Dictionary]:
	if _pages.is_empty():
		_build_pages()
	return _pages


static func page(id: String) -> Dictionary:
	for entry in pages():
		if entry["id"] == id:
			return entry
	return {}


## The page a quest is drawn on ("" for none).
static func page_of(quest_id: String) -> String:
	if _pages.is_empty():
		_build_pages()
	return str(_page_of.get(quest_id, ""))


static func category_name(id: String) -> String:
	for category in CATEGORIES:
		if category["id"] == id:
			return category["name"]
	return id


static func _build_pages() -> void:
	_pages.clear()
	_page_of.clear()
	var placed := {}
	var order: Array[Array] = []
	for category in CATEGORIES:
		for chapter: String in category["chapters"]:
			order.append([category["id"], chapter])
			placed[chapter] = true
	var last_category: String = CATEGORIES[CATEGORIES.size() - 1]["id"]
	for chapter in CHAPTERS:
		if not placed.has(chapter["id"]):
			order.append([last_category, chapter["id"]])
	for entry: Array in order:
		var category: String = entry[0]
		var chapter: String = entry[1]
		var ids: Array[String] = []
		for quest in all():
			if quest["chapter"] == chapter:
				ids.append(quest["id"])
		if ids.is_empty():
			continue
		if chapter != "main":
			_add_page({"id": chapter, "chapter": chapter, "category": category, "name": chapter_name(chapter),
				"icon": _chapter_icon(chapter), "color": chapter_color(chapter), "quests": ids})
			continue
		# The Main Story: a page for each of its parts.
		var parts: Array[Array] = []
		var in_story := {}
		for index in STORY.size():
			var part_ids: Array[String] = []
			for id: String in STORY[index][1]:
				if _by_id.has(id):
					part_ids.append(id)
					in_story[id] = true
			parts.append(part_ids)
		# A main quest that no part names goes with the last part.
		for id in ids:
			if not in_story.has(id):
				(parts[parts.size() - 1] as Array).append(id)
		for index in parts.size():
			var part_ids: Array[String] = []
			part_ids.assign(parts[index])
			if part_ids.is_empty():
				continue
			_add_page({"id": "main_part_%d" % index, "chapter": "main", "category": category,
				"name": "%s. %s" % [ROMAN[index], STORY[index][0]], "icon": find(part_ids[0])["icon"],
				"color": chapter_color("main"), "quests": part_ids, "part": index})


static func _add_page(entry: Dictionary) -> void:
	_pages.append(entry)
	for id: String in entry["quests"]:
		_page_of[id] = entry["id"]


static func _chapter_icon(id: String) -> Dictionary:
	for chapter in CHAPTERS:
		if chapter["id"] == id:
			return chapter["icon"]
	return {"atlas": 53}


static func chapter_name(id: String) -> String:
	for chapter in CHAPTERS:
		if chapter["id"] == id:
			return chapter["name"]
	return id


## A texture for an icon spec.
static func icon_texture(spec: Dictionary) -> Texture2D:
	if spec.has("ability"):
		return AbilityDB.icon(spec["ability"])
	if spec.has("atlas"):
		return ItemDB.icon(spec["atlas"])
	if spec.has("item"):
		return Item.create(spec["item"]).icon() if ItemDB.ITEMS.has(spec["item"]) else ItemDB.icon(53)
	if spec.has("monster"):
		var atlas := AtlasTexture.new()
		atlas.atlas = EnemyDB.sheet(spec["monster"])
		atlas.region = Rect2(22, 18, 54, 54)
		return atlas
	return ItemDB.icon(53)


static func icon_tint(spec: Dictionary) -> Color:
	if spec.has("item") and ItemDB.ITEMS.has(spec["item"]):
		return Item.create(spec["item"]).icon_tint()
	return Color.WHITE


# --- building the book

static func _rw(tier: float, items: Array = []) -> Dictionary:
	return {"xp": roundi(30.0 * pow(tier, 1.7)), "gold": roundi(12.0 * pow(tier, 1.5)), "items": items}


static func _q(id: String, title: String, text: String, icon: Dictionary, requires: Array, objectives: Array, tier: float, items: Array = [], big: bool = false) -> String:
	if items.is_empty():
		items = _goods(id, tier)
	var rewards := _rw(tier, items)
	if OPENING_REWARDS.has(id):
		var opening: Array = OPENING_REWARDS[id]
		rewards = {"xp": opening[0], "gold": opening[1], "items": (opening[2] as Array).duplicate(true)}
	var quest := {"id": id, "chapter": _chapter, "title": title, "text": text, "icon": icon, "requires": requires,
		"objectives": objectives, "rewards": rewards, "big": big}
	_quests.append(quest)
	_by_id[id] = quest
	return id


## Goods for a quest that names none: one or two things from its
## chapter's list, the same every time for the same quest.
static func _goods(id: String, tier: float) -> Array:
	var pool: Array = (GOODS.get(_chapter, GOODS["side"]) as Array).filter(func(entry: Array) -> bool: return tier >= float(entry[2]))
	var picks := 1 if tier < 6.0 else 2
	var result: Array = []
	var index := absi(hash(id))
	for i in mini(picks, pool.size()):
		var entry: Array = pool[(index + i * 7) % pool.size()]
		var item: String = entry[0]
		if not ItemDB.ITEMS.has(item):
			# A gem family: its grade climbs with the quest.
			item = "%s_%d" % [item, clampi(1 + int(tier / 4.0), 1, 5)]
		if not ItemDB.ITEMS.has(item) or result.any(func(r: Array) -> bool: return r[0] == item):
			continue
		result.append([item, maxi(roundi(float(entry[1]) * (1.0 + tier / 8.0)), 1)])
	return result


## Marks milestones: they also pay a piece of gear, finer the later they come.
static func _mark_milestones() -> void:
	for quest in _quests:
		if quest["big"] and not (quest["rewards"]["items"] as Array).any(func(r: Array) -> bool: return r[0] == GEAR):
			var tier := pow(float(quest["rewards"]["xp"]) / 30.0, 1.0 / 1.7)
			(quest["rewards"]["items"] as Array).append([GEAR, clampi(1 + int(tier / 4.0), 1, 4)])


## A chain of quests, each needing the one before; the first needs `parent`.
## steps: [[id, title, text, icon, objectives, tier, items]]
static func _chain(parent: String, steps: Array) -> String:
	var last := parent
	for step: Array in steps:
		last = _q(step[0], step[1], step[2], step[3], [last] if last != "" else [], step[4], step[5], step[6] if step.size() > 6 else [])
	return last


static func _o(type: String, extra: Dictionary = {}) -> Dictionary:
	var objective := {"type": type}
	objective.merge(extra)
	return objective


static func _stat(stat: String, count: int, label: String) -> Dictionary:
	return {"type": "stat", "stat": stat, "count": count, "label": label}


static func _build() -> void:
	_quests.clear()
	_by_id.clear()
	_pages.clear()
	_page_of.clear()
	_main()
	_lessons()
	_combat()
	_magic()
	_classes()
	_equipment()
	_crafting()
	_mining()
	_farming()
	_fishing()
	_hunting()
	_exploration()
	_raids()
	_legends()
	_dead()
	_side()
	_mark_milestones()
	_assign_levels()


## The lessons: one short quest for each feature as it opens (Unlocks),
## teaching it by doing. [feature, title, text, hint, objectives, tier,
## place (a map kind "Show on map" looks for, or "")].
static func _lessons() -> void:
	_chapter = "lessons"
	var lessons := [
		["combat_styles", "The Old Ways", "Masters of the fighting styles live in dojos in the wilds. Find one and learn a style beside your fists.", "Dojos stand in the wild a little way from villages. A style takes the first hotbar slot.", [_o("styles", {"count": 2})], 4.0, "dojo"],
		["building", "Four Walls", "Build mode is open. Put down a bed and a chest, and sleep to make it home.", "Press B for build mode. Beds and chests are made at the crafting table.", [_o("place", {"kind": "bed", "count": 1}), _o("place", {"kind": "chest", "count": 1}), _o("home")], 4.0, ""],
		["talents", "Gifts of the Road", "The talent tree is open. Spend your first talent point.", "Open the menu (M), then Talents. Points you earned before are waiting.", [_o("talents", {"count": 1})], 5.0, ""],
		["farming", "Seed and Soil", "Place a farm plot, sow it and bring in the harvest.", "Plots are in build mode; seeds come from merchants and the wild. Rain waters them.", [_o("place", {"kind": "plot", "count": 1}), _stat("harvests", 1, "Harvest a crop")], 5.0, ""],
		["waystones", "The Humming Stones", "Wake two waystones and travel between them.", "Lay a hand on a waystone to wake it; a woken one lists the others to travel to.", [_stat("waystones", 2, "Wake waystones")], 6.0, "waystone"],
		["treasure_maps", "X Marks It", "Read a treasure map and dig up what it leads to.", "Maps turn up in chests and with merchants. Use one from the bag to read it.", [_stat("treasure", 1, "Dig up a treasure")], 6.0, ""],
		["side_professions", "More Than One Trade", "Your side professions wake. Practise one to level 2.", "Side trades grow by doing their work, as your main one does.", [_o("side_trade", {"level": 2})], 7.0, ""],
		["bounties", "Wanted", "Take a bounty from a village board and bring the mark down.", "Bounty boards stand in every village square.", [_stat("bounties", 1, "Collect a bounty")], 7.0, "village"],
		["pets", "A Friend in the Wild", "Tame a creature with a taming treat.", "Treats are cooked or bought. Use one standing by a wild animal.", [_stat("pets", 1, "Tame a pet")], 8.0, ""],
		["dungeons", "Below the Seal", "Find a sealed crypt and clear it to its boss door.", "Crypts stand out where the land is around level 225.", [_stat("dungeons", 1, "Clear a crypt")], 8.0, "dungeon"],
		["magic", "The Violet Fire", "Find the Altar of Magic, take up a school and cast its spells.", "The altar burns violet far out, where the land is around level 250. Its light shows from afar.", [_o("mastery", {"weapon": "staves", "level": 1}), _stat("spells_cast", 5, "Cast spells")], 9.0, "altar"],
		["gems", "Set in Stone", "Set a gem into a socket.", "Socketed gear shows its empty sockets in the item card.", [_stat("gems_socketed", 1, "Socket a gem")], 9.0, ""],
		["mounts", "Hooves on the Road", "Call a mount with its whistle and ride.", "Whistles are sold by merchants now and then, or tame a wild pony with treats. Use the whistle, then press H.", [_stat("mounts", 1, "Ride a mount")], 9.5, ""],
		["boats", "Black Water", "Launch a boat and set foot on an island.", "Rowboats are crafted or bought. Use one by deep water.", [_stat("boats", 1, "Launch a boat"), _stat("islands", 1, "Reach an island")], 10.0, ""],
		["animal_farming", "The Herd", "Pen animals by your farmhouse and raise a young one.", "Lure animals with their food; build a farmhouse and pens.", [_stat("animals_bred", 1, "Breed animals")], 10.0, ""],
		["ego", "Pride", "Fight well until your ego swells to Proud.", "Ego grows from kills (stronger foes count more), kill streaks and perfect dodges; heavy blows, dying and long rests lower it.", [_o("ego", {"value": 25})], 11.0, ""],
		["festivals", "Lanterns and Games", "Join a festival and win a token.", "Festivals come with the seasons and the blood moon.", [_stat("festival_tokens", 1, "Win a festival token")], 11.0, "village"],
		["second_class", "A Second Path", "Take up a second class.", "Open Class in the menu; the second path is for life.", [_o("second_class")], 12.0, ""],
		["relics", "Old Powers", "Wear a relic and use its power.", "Relics drop from bosses; the relic bag holds them.", [_stat("relic_powers", 1, "Use a relic's power")], 12.0, ""],
		["legendaries", "A Thing of Legend", "Wear a legendary item.", "Legendaries drop from now on, most from bosses.", [_o("equip_rarity", {"rarity": 4})], 13.0, ""],
		["settlers", "Company", "Bring a settler home from a village.", "Villagers who like you can be asked to settle at your home.", [_stat("settlers", 1, "Bring a settler home")], 13.0, "village"],
		["village_projects", "Raise a Village", "Help a village with one of its projects.", "The project board stands in each village square.", [_stat("projects", 1, "Help a project")], 14.0, "village"],
		["root_tech", "Roots That Work", "Build a root machine.", "Root machines are in build mode once root tech opens.", [_o("place", {"kind": "root_cutter", "count": 1})], 14.0, ""],
		["world_bosses", "A Throne in the Wild", "Defeat a world boss in its arena.", "Arenas of basalt and braziers stand where the land is around level 575.", [_stat("bosses", 1, "Defeat a world boss")], 15.0, "boss"],
		["graveyard_rite", "Rest Them", "Put down the risen of a graveyard and the Corpse of Roots.", "Graveyards wake at night now.", [_stat("graveyards_cleansed", 1, "Cleanse a graveyard")], 15.0, "graveyard"],
		["saint_lull", "The House on the Hill", "Find Saint Lull's House.", "It stands far out, where the land is around level 625.", [_stat("lull_found", 1, "Find the house")], 16.0, "orphanage"],
		["evolution", "Becoming", "Take your race's first evolution.", "Open Evolution in the menu to see what each stage asks.", [_stat("evolutions", 1, "Evolve")], 16.0, ""],
		["trinkets", "Small Treasures", "Wear a trinket.", "Trinkets grow through three levels as you do their work.", [_o("trinket")], 17.0, ""],
		["runes", "Words in Steel", "Bind runes into a runeword.", "The rune screen is in the menu's Character list.", [_stat("runewords", 1, "Bind a runeword")], 17.0, ""],
		["pact", "The Pact", "A crimson gate opens near you. Survive the Drowned Chapel.", "The chapel's gate opens close by once the Pact opens.", [_o("pact")], 18.0, ""],
		["gates", "The Torn Sky", "Clear a gate.", "Gates tear open in the world; the Pact lists them.", [_stat("gates", 1, "Clear a gate")], 18.0, ""],
		["caravans", "On the Road", "Escort a caravan safely to the next village.", "Caravans roll the roads between villages by day.", [_stat("escorts", 1, "Escort a caravan")], 19.0, "village"],
		["echoes", "What Is Devoured", "Devour a fallen foe and keep its echo.", "Echoes wake now; the Echoes screen shows what you hold.", [_stat("devoured", 1, "Devour a foe")], 19.0, ""],
		["shadows", "The Vigil", "Win the Vigil of Ashes and raise a shadow (Necromancers only).", "The Pact offers the Vigil to a Necromancer.", [_stat("shadows", 1, "Raise a shadow")], 20.0, ""],
		["monster_town", "A Town of Monsters", "Give a monster a name and let it settle.", "Named monsters settle your town.", [_stat("names_given", 1, "Name a monster")], 20.0, ""],
		["oaths", "On My Word", "Swear an oath at a village stone and keep it.", "Oath stones stand in every village square.", [_stat("oaths_kept", 1, "Keep an oath")], 21.0, "village"],
		["heartroots", "The God's Veins", "Wake two heartroots and bind them.", "Heartroots break the ground far out, where the land is around level 875.", [_stat("heartroots", 2, "Wake heartroots")], 21.0, ""],
		["heart_rift", "Down the Rift", "Make a run into the Heart Rift.", "The rift screen opens from its stone.", [_stat("rifts", 1, "Run the rift")], 22.0, ""],
		["flight", "Wings", "Find Puzzlementson, pass the Trial of Panic and win your wings.", "It stands very far out, where the land is around level 925.", [_o("flight")], 22.0, "sky_shrine"],
		["sword_keeper", "The Keeper", "Defeat the Sword Keeper.", "Its arena stands where the land is around level 975.", [_o("boss", {"boss": "sword_keeper", "count": 1})], 23.0, "boss"],
		["weapon_awakening", "Awakened Steel", "Train one weapon to mastery 400.", "Every weapon has its own mastery track.", [_o("mastery_any", {"level": 400})], 24.0, ""],
		["mythic", "Beyond Legend", "Wear a mythic item.", "Mythic gear drops and can be crafted now.", [_o("equip_rarity", {"rarity": 5})], 25.0, ""],
		["heartdeep", "Into the Heartdeep", "Reach floor 10 of the Heartdeep and beat its boss.", "The shaft opens beside the Heart Rift at the Sanctuary.", [_stat("heartdeep", 10, "Deepest floor")], 26.0, ""],
	]
	for lesson: Array in lessons:
		var feature: String = lesson[0]
		var id := _q("lesson_" + feature, lesson[1], lesson[2], {"atlas": 101}, [], lesson[4], lesson[5])
		_by_id[id]["feature"] = feature
		_by_id[id]["hint"] = lesson[3]
		_by_id[id]["place"] = lesson[6]
		_by_id[id]["lesson"] = true


## Which feature (Unlocks) each Codex count needs before it can grow.
const STAT_FEATURES := {
	"houses": "building", "waystones": "waystones", "treasure": "treasure_maps", "bounties": "bounties",
	"pets": "pets", "dungeons": "dungeons", "portals": "dungeons", "magic": "magic", "spells_cast": "magic", "enchants": "magic",
	"gems_socketed": "gems", "gems_found": "gems", "mounts": "mounts", "boats": "boats", "islands": "boats",
	"animals_bred": "animal_farming", "livestock": "animal_farming", "festival_tokens": "festivals", "festivals": "festivals",
	"relic_powers": "relics", "uniques": "legendaries", "set_pieces": "dungeons", "settlers": "settlers", "raids": "settlers",
	"projects": "village_projects", "project_goods": "village_projects", "bosses": "world_bosses", "boss_kinds": "world_bosses",
	"risen_slain": "world_bosses", "graveyards_cleansed": "graveyard_rite", "graveyards_woken": "graveyard_rite",
	"lull_found": "saint_lull", "evolutions": "evolution", "runewords": "runes", "infusions": "runes", "gates": "gates",
	"red_gates": "gates", "gate_breaks": "gates", "escorts": "caravans", "devoured": "echoes", "echoes": "echoes",
	"names_given": "monster_town", "citizens": "monster_town", "shadows": "shadows", "oaths_kept": "oaths",
	"heartroots": "heartroots", "rifts": "heart_rift", "heartdeep": "heartdeep", "heartdeep_floors": "heartdeep", "heartdeep_runs": "heartdeep", "flight": "flight", "harvests": "farming",
}
## Objective types that need a feature.
const TYPE_FEATURES := {
	"home": "building", "house_tier": "building", "styles": "combat_styles", "style": "combat_styles", "pet_level": "pets",
	"settler": "settlers", "settlers_housed": "settlers", "talents": "talents", "own_set": "dungeons", "set_worn": "dungeons", "second_class": "second_class",
	"ego": "ego", "pact": "pact", "flight": "flight", "trinket": "trinkets", "side_trade": "side_professions",
	"mastery_any": "weapon_awakening", "echo_keys": "eight_echoes",
}
## Whole chapters that belong to a feature.
const CHAPTER_FEATURES := {"magic": "magic", "farming": "farming", "dead": "graveyard_rite"}


## The level a quest opens at: the highest the features its objectives
## need (Unlocks), and never below the quests it follows. Rewards are then
## set from that level, so a quest is worth the same share of a level
## whenever it comes.
static func _assign_levels() -> void:
	for quest in _quests:
		var level := 1
		if quest.has("feature"):
			level = Unlocks.level_of(quest["feature"])
		var chapter_feature: String = CHAPTER_FEATURES.get(quest["chapter"], "")
		if chapter_feature != "":
			level = maxi(level, Unlocks.level_of(chapter_feature))
		for objective: Dictionary in quest["objectives"]:
			level = maxi(level, _objective_level(objective))
		quest["level"] = level
	# Follow the trees: a quest is never open before the quests it needs.
	for pass_index in 12:
		var moved := false
		for quest in _quests:
			for need: String in quest["requires"]:
				var parent: Dictionary = _by_id.get(need, {})
				if not parent.is_empty() and int(parent["level"]) > int(quest["level"]):
					quest["level"] = parent["level"]
					moved = true
		if not moved:
			break
	for quest in _quests:
		var rewards: Dictionary = quest["rewards"]
		var tier := pow(maxf(float(rewards["xp"]), 1.0) / 30.0, 1.0 / 1.7)
		var share := 0.05 + 0.006 * tier
		if quest["big"]:
			share *= 1.6
		var level := int(quest["level"])
		rewards["xp"] = maxi(int(rewards["xp"]), roundi(Leveling.xp_required(level) * share))
		rewards["gold"] = maxi(int(rewards["gold"]), roundi(5.0 * pow(level, 0.95) * (1.0 + tier / 6.0)))


static func _objective_level(objective: Dictionary) -> int:
	var level := 1
	match objective["type"]:
		"stat":
			var stat: String = objective["stat"]
			if STAT_FEATURES.has(stat):
				level = Unlocks.level_of(STAT_FEATURES[stat])
			elif stat.begins_with("harvest_"):
				level = Unlocks.level_of("farming")
		"place":
			var feature := Buildings.feature_of(str(objective["kind"]))
			if feature != "":
				level = Unlocks.level_of(feature)
		"mastery":
			if objective["weapon"] == "staves":
				level = Unlocks.level_of("magic")
		"boss":
			var boss: String = objective["boss"]
			level = Unlocks.level_of("sword_keeper" if boss == "sword_keeper" else "graveyard_rite" if boss == "corpse_of_roots" else "world_bosses")
		"equip_rarity":
			for step: Array in Unlocks.RARITY_STEPS:
				if int(step[1]) >= int(objective["rarity"]):
					level = int(step[0])
					break
		"styles":
			if int(objective.get("count", 1)) > 1:
				level = Unlocks.level_of("combat_styles")
		_:
			if TYPE_FEATURES.has(objective["type"]):
				level = Unlocks.level_of(TYPE_FEATURES[objective["type"]])
	return level


static func _main() -> void:
	_chapter = "main"
	# Act I: waking with nothing, finding people, a roof, the roads.
	var root := _q("main_first_step", "The First Step", "You woke in the Sanctuary with nothing. Gather wood, build a table, and make something to swing.",
		{"atlas": 41}, [], [_o("have", {"item": "oak_wood", "count": 8}), _o("craft", {"item": "crafting_table", "count": 1}), _o("craft", {"item": "wooden_club", "count": 1})], 1.0, [["health_potion", 2]], true)
	_q("main_torchlight", "Torchlight", "The nights are long. Make torches to keep them back.", {"item": "torch"}, [root], [_o("craft", {"item": "torch", "count": 1})], 1.0)
	var blade := _q("main_old_blade", "The Old Blade", "A chest in the Sanctuary holds a sword left for whoever woke there. Take it.", {"atlas": 0}, [root], [_o("own", {"item": "sword"})], 1.2)
	var husks := _chain(blade, [
		["main_awakening", "Awakening", "The husks beyond the stones will not leave you be. Put three down.", {"monster": "husk"}, [_o("kill", {"monster": "husk", "count": 3})], 1.5],
		["main_tools", "Tools of the Trade", "There is copper in the grey rocks. Mine some.", {"atlas": 49}, [_o("gather", {"resource": "copper", "count": 3})], 1.8],
		["main_first_forge", "First Forge", "Smelt ore at a furnace, or forge something at the crafting table.", {"atlas": 46}, [_stat("crafted_blacksmithing", 1, "Craft at the forge")], 2.0],
		["main_wild", "Into the Wild", "The land changes as you walk. See three kinds of country.", {"atlas": 9}, [_stat("biomes", 3, "Discover lands")], 2.4],
	])
	var fog := _chain(husks, [
		["main_village", "Faces in the Fog", "There are still people out here. Find a village.", {"atlas": 56}, [_stat("villages", 1, "Visit a village")], 3.0],
		["main_elite", "The Hunt", "Some of the dead are stronger, and carry more. Bring down an Elite.", {"monster": "rot_hound"}, [_stat("elites", 1, "Defeat an Elite")], 4.0],
		["main_cave", "Into the Deep", "Find a cave and go down.", {"atlas": 42}, [_stat("caves", 1, "Enter a cave")], 4.5],
		["main_class", "A Path Walked", "Grow into the class you chose: reach level 10 and spend a point in its tree.", {"atlas": 6}, [_o("level", {"level": 10}), _o("class_nodes", {"count": 1})], 5.0],
	])
	_q("main_merchant", "Coin and Trade", "Talk to a village merchant and buy something.", {"atlas": 17}, ["main_village"], [_stat("purchases", 1, "Buy from a merchant")], 2.5)
	_q("main_warden", "Work for the Warden", "The warden posts jobs. Finish one.", {"atlas": 53}, ["main_village"], [_o("wardens", {"count": 1})], 3.0)
	var roof := _chain(fog, [
		["main_roof", "A Roof Overhead", "At level 10 the land lets you stay. Build a house and sleep in a bed: make a home.", {"atlas": 56}, [_stat("houses", 1, "Build a house"), _o("home")], 6.0, [["torch", 5]]],
		["main_level25", "Seasoned", "Reach level 25.", {"atlas": 35}, [_o("level", {"level": 25})], 6.0],
		["main_fields", "Fields of Your Own", "Sow a plot by your home and bring in a harvest.", {"item": "wheat_seeds"}, [_stat("harvests", 1, "Harvest a crop")], 7.0],
		["main_level75", "Rooted", "Reach level 75.", {"atlas": 35}, [_o("level", {"level": 75})], 8.0],
	])
	var stones := _chain(roof, [
		["main_waystone", "Standing Stones", "The old stones still hum. Wake two and travel between them.", {"item": "boss_trophy"}, [_stat("waystones", 2, "Wake waystones")], 9.0],
		["main_level125", "Far Walker", "Reach level 125.", {"atlas": 35}, [_o("level", {"level": 125})], 9.5],
		["main_bounty", "A Name and a Price", "Take a bounty from a village board and collect it.", {"atlas": 53}, [_stat("bounties", 1, "Collect a bounty")], 10.0],
		["main_level175", "The Road Behind", "Reach level 175. Act I is done.", {"atlas": 35}, [_o("level", {"level": 175})], 11.0],
	])
	# Act II: the old places below, magic, the islands.
	var below := _chain(stones, [
		["main_ancient", "The Ancient Ones", "Lairs hold mini-bosses older than the husks. Defeat one.", {"monster": "crag_golem"}, [_stat("minibosses", 1, "Defeat an Ancient")], 11.0],
		["main_crypt", "The Sealed Crypt", "Far out, where the land is old, crypts lie sealed. Descend into one and clear it to the last room.", {"item": "dungeon_key"}, [_stat("dungeons", 1, "Clear a crypt")], 12.0, [["heart_shard", 2]]],
		["main_portal", "Through the Void", "Step into a void portal and survive its waves.", {"atlas": 16}, [_stat("portals", 1, "Clear a void portal")], 12.5],
		["main_spark", "The Altar of Magic", "Somewhere far out an altar burns violet. Find it and take up a school of magic.", {"atlas": 33}, [_o("mastery", {"weapon": "staves", "level": 1})], 13.0],
	])
	var water := _chain(below, [
		["main_voidscar", "The Scar in the World", "Walk the Voidscar, where the world has worn through.", {"atlas": 16}, [_o("biome", {"name": "Voidscar"})], 13.0],
		["main_islands", "Beyond the Black Water", "Build or buy a boat and set foot on an island.", {"atlas": 43}, [_stat("boats", 1, "Launch a boat"), _stat("islands", 1, "Reach an island")], 14.0],
		["main_level425", "A Second Path", "Reach level 425. Act II is done.", {"atlas": 35}, [_o("level", {"level": 425})], 15.0],
	])
	# Act III: holding what you built, the world's bosses.
	var thrones := _chain(water, [
		["main_settled", "Not Alone", "Bring settlers to live at your home, and hold it when raiders come.", {"atlas": 56}, [_stat("settlers", 1, "Bring a settler home")], 15.0],
		["main_kingslayer", "Kingslayer", "Out where the land is fierce, a world boss waits in its arena. Defeat one.", {"monster": "husk"}, [_stat("bosses", 1, "Defeat a world boss")], 16.0, [["heart_shard", 3]]],
		["main_six", "The Six Thrones", "Defeat all six world bosses.", {"monster": "ash_wraith"}, [_stat("boss_kinds", 6, "World bosses defeated")], 18.0, [["heart_shard", 6]]],
		["main_level675", "Warden of the Land", "Reach level 675. Act III is done.", {"atlas": 35}, [_o("level", {"level": 675})], 18.0],
	])
	# Act IV: the heart notices you.
	var stirs := _chain(thrones, [
		["main_pact", "The Drowned Chapel", "A crimson gate opens near you. Survive the chapel and take the Pact.", {"atlas": 41}, [_o("pact")], 19.0],
		["main_gate", "Hunter", "Clear a gate that tears open in the world.", {"atlas": 16}, [_stat("gates", 1, "Clear a gate")], 19.5],
		["main_level875", "Rooted in the Heart", "Reach level 875.", {"atlas": 35}, [_o("level", {"level": 875})], 20.0],
		["main_wings", "Wings", "Far out, where the land is wild, Puzzlementson waits. Win your wings.", {"item": "harpy_feather"}, [_o("flight")], 21.0],
	])
	# Act V: reaching the heart.
	_chain(stirs, [
		["main_keeper", "The Keeper's Blade", "Defeat the Sword Keeper in its high arena.", {"monster": "heartsworn_knight"}, [_o("boss", {"boss": "sword_keeper", "count": 1})], 22.0, [["heart_shard", 8]]],
		["main_level1100", "Heartbound", "Reach level 1100.", {"atlas": 35}, [_o("level", {"level": 1100})], 23.0],
		["main_echoes", "The Eight Echoes", "The eight great bosses left echoes of themselves, each in its own land. Stand there a while and the echo rises. Beat all eight and take their keys to the Heart's chamber.", {"item": "echo_key_hollow"}, [_o("echo_keys", {"count": 8})], 24.0, [["heart_shard", 10]]],
		["main_last_beat", "The Last Beat", "Reach level 1200, the end of the road.", {"atlas": 35}, [_o("level", {"level": 1200})], 25.0],
		["main_heart", "The Heart", "Far out, where the land is around level 1200, the way down to the Heart opens. Go down, and end it.", {"monster": "veinheart"}, [_o("boss", {"boss": "the_heart", "count": 1})], 26.0, [["heart_shard", 12]]],
	])
	_by_id["main_heart"]["place"] = "heart_chamber"
	for id: String in ["main_first_step", "main_class", "main_roof", "main_level175", "main_crypt", "main_level425", "main_six", "main_level675", "main_wings", "main_echoes", "main_last_beat", "main_heart"]:
		_by_id[id]["big"] = true


static func _combat() -> void:
	_chapter = "combat"
	var root := _q("combat_root", "First Blood", "Defeat any monster.", {"atlas": 0}, ["main_awakening"], [_stat("kills", 1, "Defeat monsters")], 1.0, [], true)
	_chain(root, [
		["combat_kills_50", "Monster Slayer", "Defeat 50 monsters.", {"atlas": 0}, [_stat("kills", 50, "Defeat monsters")], 3.0],
		["combat_kills_250", "Butcher's Work", "Defeat 250 monsters.", {"atlas": 1}, [_stat("kills", 250, "Defeat monsters")], 5.0],
		["combat_kills_1000", "A Thousand Dead", "Defeat 1000 monsters.", {"atlas": 22}, [_stat("kills", 1000, "Defeat monsters")], 8.0],
		["combat_kills_5000", "Endless War", "Defeat 5000 monsters.", {"atlas": 23}, [_stat("kills", 5000, "Defeat monsters")], 12.0],
	])
	_chain(root, [
		["combat_elite_10", "Elite Hunter", "Defeat 10 Elites.", {"monster": "rot_hound"}, [_stat("elites", 10, "Defeat Elites")], 4.0],
		["combat_elite_50", "Elite Bane", "Defeat 50 Elites.", {"monster": "rot_hound"}, [_stat("elites", 50, "Defeat Elites")], 7.0],
		["combat_champ_10", "Champion Slayer", "Defeat 10 Champions.", {"monster": "crimson_fiend"}, [_stat("champions", 10, "Defeat Champions")], 8.0],
		["combat_ancient_10", "Ancient Ender", "Defeat 10 Ancient mini-bosses.", {"monster": "crag_golem"}, [_stat("minibosses", 10, "Defeat Ancients")], 10.0],
	])
	_chain(root, [
		["combat_parry_1", "Turn the Blade", "Parry a blow with right mouse.", {"atlas": 5}, [_stat("parries", 1, "Parry")], 2.0],
		["combat_finisher_1", "Coup de Grace", "Land a finisher on a reeling foe.", {"atlas": 26}, [_stat("finishers", 1, "Finisher")], 2.5],
		["combat_parry_50", "The Unbroken", "Parry 50 blows.", {"atlas": 5}, [_stat("parries", 50, "Parry")], 6.0],
		["combat_finisher_50", "Executioner", "Land 50 finishers.", {"atlas": 22}, [_stat("finishers", 50, "Finisher")], 7.0],
	])
	# Weapon mastery, one line per weapon.
	var weapons := {"swords": 0, "greatswords": 1, "axes": 2, "daggers": 3, "spears": 4, "bows": 32}
	for weapon: String in weapons:
		var name: String = WeaponMastery.NAMES[weapon]
		_chain(root, [
			["combat_%s_10" % weapon, "%s Adept" % name, "Train any one of your %s to mastery 10." % name.to_lower(), {"atlas": weapons[weapon]}, [_o("mastery", {"weapon": weapon, "level": 10})], 3.0],
			["combat_%s_25" % weapon, "%s Expert" % name, "Train any one of your %s to mastery 25." % name.to_lower(), {"atlas": weapons[weapon]}, [_o("mastery", {"weapon": weapon, "level": 25})], 6.0],
			["combat_%s_50" % weapon, "%s Master" % name, "Train any one of your %s to mastery 50." % name.to_lower(), {"atlas": weapons[weapon]}, [_o("mastery", {"weapon": weapon, "level": 50})], 10.0],
		])
	# Fighting styles: fists first, then the masters in their dojos.
	_chain(root, [
		["combat_fists", "Bare Knuckles", "Empty both weapon slots and fight with your fists.", {"ability": "st_fist_0"}, [_stat("kills", 3, "Defeat monsters")], 1.0],
		["combat_style_1", "Seek a Master", "Masters of the old fighting styles live in dojos far out in the wilds. Find one and learn from them.", {"atlas": 6}, [_o("styles", {"count": 2})], 5.0],
		["combat_style_3", "Three Ways to Fight", "Learn three fighting styles.", {"atlas": 6}, [_o("styles", {"count": 3})], 8.0],
		["combat_style_all", "Grandmaster", "Learn every fighting style there is.", {"atlas": 26}, [_o("styles", {"count": CombatStyles.STYLES.size()})], 14.0],
	])
	for style: String in CombatStyles.STYLES:
		if style == "fist":
			continue
		var data: Dictionary = CombatStyles.STYLES[style]
		_q("combat_learn_" + style, data["name"], "%s. Learn it from a master." % data["text"], {"ability": "st_%s_0" % style}, ["combat_style_1"], [_o("style", {"style": style})], 6.0)
	_chain(root, [
		["combat_universal_1", "Tab to Switch", "Abilities that need no weapon come with your levels. Press Tab to switch to them.", {"ability": "u_flash_step"}, [_o("universal", {"count": 1})], 1.5],
		["combat_universal_4", "Tricks of the Road", "Know four universal abilities.", {"ability": "u_blink"}, [_o("universal", {"count": 4})], 6.0],
		["combat_universal_all", "Nothing in Hand", "Know every universal ability.", {"ability": "u_war_cry"}, [_o("universal", {"count": AbilityDB.UNIVERSAL.size()})], 11.0],
	])
	# Monster hunts by land.
	var lands := {
		"Fields and Forests": ["husk", "rot_hound", "carrion_bat", "thorn_stalker", "dire_boar", "treant"],
		"Bogs and Fungus": ["bog_slime", "spore_shambler", "bog_lurker", "rot_cultist"],
		"Ash and Cinder": ["ember_wisp", "ash_wraith", "crag_golem", "magma_slime", "cinder_imp", "bone_archer"],
		"Snow and Peaks": ["frost_wolf", "frost_troll", "storm_harpy"],
		"Sand and Salt": ["sand_scorpion", "dune_mummy"],
		"Crimson and Void": ["crimson_fiend", "void_stalker", "void_eye"],
	}
	for land: String in lands:
		var hub := _q("combat_land_" + land.to_snake_case(), "Hunter of " + land, "Learn the monsters of the %s." % land.to_lower(), {"monster": lands[land][0]}, [root],
			[_stat("kills", 20, "Defeat monsters")], 2.0)
		for monster: String in lands[land]:
			var name: String = EnemyDB.ENEMIES[monster]["name"]
			_chain(hub, [
				["combat_%s_10" % monster, name + " Hunter", "Defeat 10 of the %s." % name, {"monster": monster}, [_o("kill", {"monster": monster, "count": 10})], 2.5],
				["combat_%s_50" % monster, name + " Bane", "Defeat 50 of the %s and earn the Hunter's Mark against them." % name, {"monster": monster}, [_o("kill", {"monster": monster, "count": 50})], 5.5],
			])


static func _magic() -> void:
	_chapter = "magic"
	var root := _q("magic_root", "The Spark", "Take up a school of magic, hold it in your hand, and cast a bolt.", {"atlas": 33}, ["main_tools"], [_o("mastery", {"weapon": "staves", "level": 1})], 1.0, [["mana_potion", 3]], true)
	_chain(root, [
		["magic_staves_10", "Apprentice", "Train staves to mastery 10.", {"atlas": 33}, [_o("mastery", {"weapon": "staves", "level": 10})], 3.0],
		["magic_staves_25", "Adept", "Train staves to mastery 25.", {"atlas": 34}, [_o("mastery", {"weapon": "staves", "level": 25})], 6.0],
		["magic_staves_50", "Archmage", "Train staves to mastery 50.", {"atlas": 62}, [_o("mastery", {"weapon": "staves", "level": 50})], 10.0],
	])
	_chain(root, [
		["magic_ability_1", "Words of Power", "Use an ability.", {"atlas": 37}, [_stat("abilities_used", 1, "Use abilities")], 1.5],
		["magic_ability_100", "Practised Caster", "Use abilities 100 times.", {"atlas": 37}, [_stat("abilities_used", 100, "Use abilities")], 4.0],
		["magic_ability_1000", "Spellstorm", "Use abilities 1000 times.", {"atlas": 37}, [_stat("abilities_used", 1000, "Use abilities")], 8.0],
	])
	_chain(root, [
		["magic_mana_potion", "Blue Draught", "Brew a mana potion.", {"item": "mana_potion"}, [_o("craft", {"item": "mana_potion", "count": 1})], 2.0],
		["magic_alchemy_10", "Alchemist", "Reach alchemy 10.", {"atlas": 47}, [_o("profession", {"profession": "alchemy", "level": 10})], 3.5],
		["magic_bloodcap", "Bloodcap Draught", "Brew a bloodcap draught.", {"item": "bloodcap_draught"}, [_o("craft", {"item": "bloodcap_draught", "count": 1})], 5.0],
		["magic_sunroot", "Liquid Sunlight", "Brew a sunroot elixir.", {"item": "sunroot_elixir"}, [_o("craft", {"item": "sunroot_elixir", "count": 1})], 6.5],
		["magic_void_tonic", "Void Tonic", "Brew a void tonic.", {"item": "void_tonic"}, [_o("craft", {"item": "void_tonic", "count": 1})], 8.0],
	])
	var enchant := _chain(root, [
		["magic_dust", "Glittering Dust", "Make enchanted dust.", {"atlas": 52}, [_o("craft", {"item": "enchanted_dust", "count": 1})], 2.0],
		["magic_enchant_1", "First Enchantment", "Enchant a piece of gear.", {"atlas": 52}, [_stat("enchants", 1, "Enchant gear")], 3.0],
		["magic_enchanting_25", "Enchanter", "Reach enchanting 25.", {"atlas": 52}, [_o("profession", {"profession": "enchanting", "level": 25})], 6.0],
		["magic_enchant_25", "Runecarver", "Enchant gear 25 times.", {"atlas": 52}, [_stat("enchants", 25, "Enchant gear")], 8.0],
	])
	_chain(root, [
		["magic_altar", "The Altar of Magic", "Find the Altar of Magic, about 500 tiles from the temple (it is on your map), and take up a school of magic.", {"atlas": 33}, [_stat("magic", 1, "Take up magic at the altar")], 6.0],
		["magic_spells_100", "Spellweaver", "Cast spells of your school 100 times.", {"atlas": 37}, [_stat("spells_cast", 100, "Cast spells")], 8.0],
		["magic_spells_1000", "Master of the Art", "Cast spells of your school 1000 times.", {"atlas": 37}, [_stat("spells_cast", 1000, "Cast spells")], 12.0],
	])
	var elements := {"flame_sword": "fire", "frost_sword": "frost", "dark_sword": "shadow", "fang": "poison", "ember_staff": "fire"}
	var hub := _q("magic_elements", "The Five Elements", "Find a weapon steeped in an element.", {"atlas": 18}, [root], [_o("own_any", {"items": elements.keys(), "label": "Own an elemental weapon"})], 3.0)
	for item: String in elements:
		_q("magic_own_" + item, ItemDB.ITEMS[item]["name"], "Own %s." % ItemDB.ITEMS[item]["name"], {"item": item}, [hub], [_o("own", {"item": item})], 4.0)
	var gems := _chain(hub, [
		["magic_gem_1", "Cut and Set", "Set a gem into a socket.", {"atlas": 59}, [_stat("gems_socketed", 1, "Socket gems")], 3.0],
		["magic_gem_10", "Jeweller", "Socket 10 gems.", {"atlas": 59}, [_stat("gems_socketed", 10, "Socket gems")], 6.0],
	])
	for grade in range(2, 6):
		var ids: Array = Gems.KINDS.map(func(kind: String) -> String: return "%s_%d" % [kind, grade])
		_q("magic_gem_grade_%d" % grade, "%s Gems" % ["", "", "Flawed", "Fine", "Flawless", "Perfect"][grade], "Combine gems into a grade %d gem." % grade, {"item": "ruby_%d" % grade}, [gems if grade == 2 else "magic_gem_grade_%d" % (grade - 1)],
			[_o("craft_any", {"items": ids, "count": 1, "label": "Combine a grade %d gem" % grade})], 3.0 + grade * 1.5)
	_chain(enchant, [
		["magic_unique_1", "One of a Kind", "Find a unique item.", {"atlas": 60}, [_stat("uniques", 1, "Find unique items")], 8.0],
		["magic_unique_5", "Legend Collector", "Find 5 unique items.", {"atlas": 62}, [_stat("uniques", 5, "Find unique items")], 12.0],
	])


static func _classes() -> void:
	_chapter = "classes"
	var root := _q("classes_root", "Who Will You Be?", "Reach level 5.", {"atlas": 6}, ["main_awakening"], [_o("level", {"level": 5})], 2.0, [], true)
	var chosen := _chain(root, [
		["classes_level10", "Crossroads", "Reach level 10.", {"atlas": 35}, [_o("level", {"level": 10})], 3.0],
		["classes_choose", "The Path Chosen", "Choose a class.", {"atlas": 6}, [_o("class")], 4.0],
	])
	_chain(chosen, [
		["classes_nodes_1", "First Lesson", "Learn something in your class tree.", {"atlas": 28}, [_o("class_nodes", {"count": 1})], 4.0],
		["classes_nodes_4", "Journeyman", "Learn 4 class ranks.", {"atlas": 28}, [_o("class_nodes", {"count": 4})], 6.0],
		["classes_nodes_8", "Veteran", "Learn 8 class ranks.", {"atlas": 28}, [_o("class_nodes", {"count": 8})], 9.0],
		["classes_nodes_14", "Master of the Path", "Learn 14 class ranks.", {"atlas": 28}, [_o("class_nodes", {"count": 14})], 13.0],
	])
	_chain(chosen, [
		["classes_abilities_2", "Two Hands, Two Tricks", "Know 2 abilities.", {"atlas": 27}, [_o("abilities_known", {"count": 2})], 3.0],
		["classes_abilities_4", "A Full Bar", "Know 4 abilities.", {"atlas": 27}, [_o("abilities_known", {"count": 4})], 5.0],
		["classes_abilities_8", "Two Full Sets", "Know 8 abilities and fill both sets.", {"atlas": 27}, [_o("abilities_known", {"count": 8})], 9.0],
	])
	_chain(root, [
		["classes_talent_1", "Awakened Heart", "Learn your first talent.", {"atlas": 35}, [_o("talents", {"count": 1})], 2.0],
		["classes_talent_10", "Opening the Web", "Spend 10 talent points.", {"atlas": 35}, [_o("talents", {"count": 10})], 4.0],
		["classes_talent_20", "Deeper Roots", "Spend 20 talent points.", {"atlas": 35}, [_o("talents", {"count": 20})], 6.0],
		["classes_talent_30", "Keystone", "Spend 30 talent points.", {"atlas": 35}, [_o("talents", {"count": 30})], 9.0],
		["classes_talent_40", "Heartsong", "Spend 40 talent points.", {"atlas": 35}, [_o("talents", {"count": 40})], 12.0],
	])
	for attribute: String in Attributes.NAMES:
		var name: String = Attributes.NAMES[attribute]
		_chain(root, [
			["classes_%s_20" % attribute, "%s 20" % name, "Raise %s to 20." % name.to_lower(), {"atlas": 38}, [_o("attribute", {"attribute": attribute, "count": 20})], 3.0],
			["classes_%s_50" % attribute, "%s 50" % name, "Raise %s to 50." % name.to_lower(), {"atlas": 38}, [_o("attribute", {"attribute": attribute, "count": 50})], 7.0],
			["classes_%s_100" % attribute, "%s 100" % name, "Raise %s to 100." % name.to_lower(), {"atlas": 38}, [_o("attribute", {"attribute": attribute, "count": 100})], 12.0],
		])


static func _equipment() -> void:
	_chapter = "equipment"
	var root := _q("equipment_root", "Dressed for Danger", "Wear something on your head, body, legs and feet.", {"atlas": 7}, ["main_old_blade"],
		[_o("equip_slot", {"slot": "helmet"}), _o("equip_slot", {"slot": "chest"}), _o("equip_slot", {"slot": "legs"}), _o("equip_slot", {"slot": "boots"})], 2.0, [], true)
	var names := ["Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic"]
	var last := root
	for rarity in range(1, 6):
		last = _q("equipment_rarity_%d" % rarity, "%s Gear" % names[rarity], "Wear a %s item." % names[rarity].to_lower(), {"atlas": [11, 10, 12, 60, 65][rarity - 1]}, [last],
			[_o("equip_rarity", {"rarity": rarity})], 2.0 + rarity * 2.0)
	_q("equipment_shield", "Shield Wall", "Carry something in your off hand.", {"atlas": 5}, [root], [_o("equip_slot", {"slot": "off_hand"})], 2.0)
	_q("equipment_jewels", "Rings and Things", "Wear a necklace and a ring.", {"atlas": 10}, [root], [_o("equip_slot", {"slot": "necklace"}), _o("equip_slot", {"slot": "ring_1"})], 3.0)
	_chain(root, [
		["equipment_upgrade_1", "Sharpened", "Upgrade a piece of gear to +1.", {"atlas": 46}, [_o("upgrade", {"level": 1})], 2.5],
		["equipment_upgrade_5", "Honed", "Upgrade a piece of gear to +5.", {"atlas": 46}, [_o("upgrade", {"level": 5})], 6.0],
		["equipment_upgrade_10", "Masterwork", "Upgrade a piece of gear to +10.", {"atlas": 46}, [_o("upgrade", {"level": 10})], 11.0],
	])
	_chain(root, [
		["equipment_salvage_1", "Breaking Down", "Salvage a piece of gear.", {"atlas": 2}, [_stat("salvages", 1, "Salvage gear")], 2.0],
		["equipment_salvage_25", "Scrapper", "Salvage 25 pieces of gear.", {"atlas": 2}, [_stat("salvages", 25, "Salvage gear")], 5.0],
		["equipment_salvage_100", "Reclaimer", "Salvage 100 pieces of gear.", {"atlas": 2}, [_stat("salvages", 100, "Salvage gear")], 9.0],
	])
	_chain(root, [
		["equipment_set_found", "Part of a Whole", "Find a piece of a named set.", {"atlas": 7}, [_stat("set_pieces", 1, "Find set pieces")], 5.0],
		["equipment_set_2", "Matched Pair", "Wear 2 pieces of one set.", {"atlas": 7}, [_o("set_worn", {"count": 2})], 7.0],
		["equipment_set_3", "Kit", "Wear 3 pieces of one set.", {"atlas": 7}, [_o("set_worn", {"count": 3})], 9.0],
		["equipment_set_5", "Full Regalia", "Wear all 5 pieces of one set.", {"atlas": 7}, [_o("set_worn", {"count": 5})], 14.0],
	])
	for set_id: String in ItemDB.ITEM_SETS:
		_q("equipment_set_" + set_id, ItemDB.ITEM_SETS[set_id]["name"], "Find a piece of the %s set." % ItemDB.ITEM_SETS[set_id]["name"], {"item": ItemDB.ITEM_SETS[set_id]["pieces"][0]}, ["equipment_set_found"],
			[_o("own_set", {"set": set_id})], 6.0)
	var levels := [10, 20, 30, 50, 65, 80, 100, 150, 250, 400, 600, 850]
	last = root
	for level: int in levels:
		last = _q("equipment_level_%d" % level, "%s Gear" % ItemDB.tier_name(level), "Wear gear of item level %d or more." % level, {"atlas": 46}, [last], [_o("gear_level", {"level": level})], 3.0 + level / 8.0)
	for item: String in ["leather_cap", "leather_vest", "leather_leggings", "leather_boots"]:
		_q("equipment_" + item, ItemDB.ITEMS[item]["name"], "Stitch a %s from leather." % ItemDB.ITEMS[item]["name"].to_lower(), {"item": item}, [root], [_o("craft", {"item": item, "count": 1})], 2.5)


static func _crafting() -> void:
	_chapter = "crafting"
	var root := _q("crafting_root", "Workbench", "Craft a crafting table.", {"atlas": 54}, ["main_first_step"], [_o("craft", {"item": "crafting_table", "count": 1})], 1.0, [], true)
	_chain(root, [
		["crafting_chest", "Somewhere to Put Things", "Craft a storage chest.", {"atlas": 55}, [_o("craft", {"item": "storage_chest", "count": 1})], 2.0],
		["crafting_bed", "A Place to Sleep", "Craft a bed.", {"atlas": 57}, [_o("craft", {"item": "bed", "count": 1})], 2.5],
		["crafting_house", "House Kit", "Craft a house kit.", {"atlas": 56}, [_o("craft", {"item": "house_kit", "count": 1})], 4.0],
		["crafting_house_2", "Room to Grow", "Enlarge a house to the second tier.", {"atlas": 56}, [_o("house_tier", {"count": 2})], 7.0],
		["crafting_house_3", "Lord of the Manor", "Enlarge a house into a manor.", {"atlas": 56}, [_o("house_tier", {"count": 3})], 11.0],
	])
	_by_id["crafting_house_3"]["big"] = true
	var furniture := ["rug", "bookshelf", "potted_plant", "dining_table", "chair", "candles", "wall_banner", "barrel", "crate", "stone_statue", "brazier", "fence", "lantern_post"]
	var hub := _q("crafting_furnish", "Making It Home", "Craft any piece of furniture.", {"item": "rug"}, ["crafting_house"], [_o("craft_any", {"items": furniture, "count": 1, "label": "Craft furniture"})], 3.0)
	for item: String in furniture:
		_q("crafting_" + item, ItemDB.ITEMS[item]["name"], "Craft a %s." % ItemDB.ITEMS[item]["name"].to_lower(), {"item": item}, [hub], [_o("craft", {"item": item, "count": 1})], 2.5)
	var floors := ["floor_plank", "floor_stone", "floor_cobble", "floor_moss", "floor_sand", "floor_snow"]
	var floor_hub := _q("crafting_floors", "Underfoot", "Craft floor tiles.", {"item": "floor_stone"}, ["crafting_house"], [_o("craft_any", {"items": floors, "count": 1, "label": "Craft floor tiles"})], 2.5)
	for item: String in floors:
		_q("crafting_" + item, ItemDB.ITEMS[item]["name"], "Craft %s." % ItemDB.ITEMS[item]["name"].to_lower(), {"item": item}, [floor_hub], [_o("craft", {"item": item, "count": 1})], 2.0)
	_chain(root, [
		["crafting_10", "Handy", "Craft 10 things.", {"atlas": 54}, [_stat("crafted", 10, "Craft things")], 2.0],
		["crafting_100", "Artisan", "Craft 100 things.", {"atlas": 54}, [_stat("crafted", 100, "Craft things")], 5.0],
		["crafting_500", "Master Artisan", "Craft 500 things.", {"atlas": 54}, [_stat("crafted", 500, "Craft things")], 10.0],
	])
	for profession: String in ["building", "blacksmithing"]:
		var name: String = Professions.NAMES[profession]
		_chain(root, [
			["crafting_%s_10" % profession, "%s 10" % name, "Reach %s 10." % name.to_lower(), {"atlas": Professions.ICONS[profession]}, [_o("profession", {"profession": profession, "level": 10})], 4.0],
			["crafting_%s_25" % profession, "%s 25" % name, "Reach %s 25." % name.to_lower(), {"atlas": Professions.ICONS[profession]}, [_o("profession", {"profession": profession, "level": 25})], 7.0],
			["crafting_%s_50" % profession, "%s 50" % name, "Reach %s 50." % name.to_lower(), {"atlas": Professions.ICONS[profession]}, [_o("profession", {"profession": profession, "level": 50})], 11.0],
		])
	_chain(root, [
		["crafting_torches", "Light the Way", "Craft torches.", {"item": "torch"}, [_o("craft", {"item": "torch", "count": 5})], 1.5],
		["crafting_bronze", "Bronze Age", "Smelt bronze.", {"atlas": 46}, [_o("craft", {"item": "bronze_ingot", "count": 1})], 3.0],
		["crafting_boat", "Shipwright", "Build a rowboat.", {"item": "rowboat"}, [_o("craft", {"item": "rowboat", "count": 1})], 5.0],
	])


static func _mining() -> void:
	_chapter = "mining"
	var root := _q("mining_root", "Break Stone", "Mine stone.", {"atlas": 42}, ["main_tools"], [_o("gather", {"resource": "stone", "count": 5})], 1.0, [], true)
	var last := root
	for ore: String in ["copper", "tin", "iron", "silver", "gold", "mithril", "obsidian", "adamantite", "void_crystal", "heartstone"]:
		var item: String = GatherDB.RESOURCES[ore]["item"]
		var name: String = ItemDB.ITEMS[item]["name"]
		last = _q("mining_%s_10" % ore, name, "Mine 10 %s." % name.to_lower(), {"item": item}, [last], [_o("gather", {"resource": ore, "count": 10})], 1.5 + GatherDB.RESOURCES[ore]["level"] / 10.0)
		_q("mining_%s_100" % ore, name + " Seam", "Mine 100 %s." % name.to_lower(), {"item": item}, [last], [_o("gather", {"resource": ore, "count": 100})], 3.0 + GatherDB.RESOURCES[ore]["level"] / 7.0)
	var wood := _q("mining_wood_root", "Timber", "Fell a tree.", {"atlas": 43}, [root], [_o("gather", {"resource": "oak", "count": 5})], 1.0)
	last = wood
	for tree: String in ["pine", "ancient_tree", "spirit_tree"]:
		var item: String = GatherDB.RESOURCES[tree]["item"]
		last = _q("mining_%s" % tree, ItemDB.ITEMS[item]["name"], "Gather 10 %s." % ItemDB.ITEMS[item]["name"].to_lower(), {"item": item}, [last], [_o("gather", {"resource": tree, "count": 10})], 2.0 + GatherDB.RESOURCES[tree]["level"] / 10.0)
	_q("mining_oak_200", "Lumberjack", "Fell 200 oaks.", {"atlas": 50}, [wood], [_o("gather", {"resource": "oak", "count": 200})], 6.0)
	for profession: String in ["mining", "woodcutting"]:
		var name: String = Professions.NAMES[profession]
		_chain(root if profession == "mining" else wood, [
			["mining_prof_%s_10" % profession, "%s 10" % name, "Reach %s 10." % name.to_lower(), {"atlas": Professions.ICONS[profession]}, [_o("profession", {"profession": profession, "level": 10})], 3.5],
			["mining_prof_%s_25" % profession, "%s 25" % name, "Reach %s 25." % name.to_lower(), {"atlas": Professions.ICONS[profession]}, [_o("profession", {"profession": profession, "level": 25})], 6.5],
			["mining_prof_%s_50" % profession, "%s 50" % name, "Reach %s 50." % name.to_lower(), {"atlas": Professions.ICONS[profession]}, [_o("profession", {"profession": profession, "level": 50})], 10.0],
			["mining_prof_%s_75" % profession, "%s 75" % name, "Reach %s 75." % name.to_lower(), {"atlas": Professions.ICONS[profession]}, [_o("profession", {"profession": profession, "level": 75})], 14.0],
		])
	_chain(root, [
		["mining_coal", "Black Rock", "Mine coal from the dark seams in rocky ground.", {"item": "coal"}, [_o("gather", {"resource": "coal", "count": 5})], 1.5],
		["mining_furnace", "Fire and Ore", "Build a furnace and set it down.", {"item": "furnace"}, [_o("place", {"kind": "furnace", "count": 1})], 2.0],
		["mining_smelt_10", "Smelter", "Smelt 10 ingots in a furnace. Each ore makes one ingot; coal keeps the fire going.", {"item": "copper_ingot"}, [_stat("smelted", 10, "Smelt ingots")], 3.0],
		["mining_smelt_100", "Foundry", "Smelt 100 ingots.", {"item": "iron_ingot"}, [_stat("smelted", 100, "Smelt ingots")], 7.0],
		["mining_smelt_500", "Furnace Heart", "Smelt 500 ingots.", {"item": "gold_ingot"}, [_stat("smelted", 500, "Smelt ingots")], 12.0],
	])
	_chain(root, [
		["mining_gem_1", "Something Glints", "Find a gem in an ore vein.", {"atlas": 59}, [_stat("gems_found", 1, "Find gems")], 3.0],
		["mining_gem_25", "Prospector", "Find 25 gems in ore veins.", {"atlas": 59}, [_stat("gems_found", 25, "Find gems")], 8.0],
	])
	_chain(root, [
		["mining_gather_100", "Busy Hands", "Gather 100 times.", {"atlas": 49}, [_stat("gathered", 100, "Gather")], 3.0],
		["mining_gather_1000", "Tireless", "Gather 1000 times.", {"atlas": 49}, [_stat("gathered", 1000, "Gather")], 9.0],
	])


static func _farming() -> void:
	_chapter = "farming"
	var root := _q("farming_root", "Seeds of Hope", "Place a farm plot outdoors.", {"item": "farm_plot"}, ["main_roof"], [_o("place", {"kind": "plot", "count": 1})], 1.5, [["wheat_seeds", 5], ["carrot_seeds", 3]], true)
	for crop: String in Crops.CROPS:
		var data: Dictionary = Crops.CROPS[crop]
		_chain(root, [
			["farming_%s_1" % crop, data["name"], "Harvest %s." % data["name"].to_lower(), {"item": data["item"]}, [_stat("harvest_" + crop, 1, "Harvest " + data["name"].to_lower())], 2.0 + data["days"]],
			["farming_%s_25" % crop, data["name"] + " Harvest", "Harvest 25 crops of %s." % data["name"].to_lower(), {"item": data["item"]}, [_stat("harvest_" + crop, 25, "Harvest " + data["name"].to_lower())], 4.0 + data["days"] * 2.0],
		])
	_chain(root, [
		["farming_scarecrow", "Keeping Watch", "Place a scarecrow.", {"item": "scarecrow"}, [_o("place", {"kind": "scarecrow", "count": 1})], 2.0],
		["farming_plots_6", "A Proper Farm", "Have 6 farm plots.", {"item": "farm_plot"}, [_o("place", {"kind": "plot", "count": 6})], 3.5],
		["farming_harvest_50", "Green Thumb", "Harvest 50 crops.", {"atlas": 44}, [_stat("harvests", 50, "Harvest crops")], 6.0],
		["farming_harvest_250", "Breadbasket", "Harvest 250 crops.", {"atlas": 44}, [_stat("harvests", 250, "Harvest crops")], 10.0],
		["farming_farmer", "Hired Hands", "Have a farmer settle at your home.", {"atlas": 44}, [_o("settler", {"role": "farmer"})], 7.0],
	])
	for dish: String in ["bread", "baked_potato", "carrot_stew", "frostberry_tart", "pumpkin_pie"]:
		_q("farming_cook_" + dish, ItemDB.ITEMS[dish]["name"], "Cook %s." % ItemDB.ITEMS[dish]["name"].to_lower(), {"item": dish}, [root], [_o("craft", {"item": dish, "count": 1})], 2.5)
	var herbs := _q("farming_herbs", "Herbalist", "Gather herbs.", {"atlas": 44}, [root], [_stat("gathered", 10, "Gather")], 1.5)
	for herb: String in ["healing_herb", "poison_mushroom", "mana_flower", "saltweed", "desert_aloe", "frost_lily", "glowshroom", "bloodcap", "emberbloom", "rare_root", "void_bloom", "berry_bush", "thornberry_bush"]:
		var item: String = GatherDB.RESOURCES[herb]["item"]
		_q("farming_herb_" + herb, ItemDB.ITEMS[item]["name"], "Gather %s." % ItemDB.ITEMS[item]["name"].to_lower(), {"item": item}, [herbs], [_o("gather", {"resource": herb, "count": 5})], 1.5 + GatherDB.RESOURCES[herb]["level"] / 10.0)
	_chain(herbs, [
		["farming_herbalism_25", "Herbalism 25", "Reach herbalism 25.", {"atlas": 44}, [_o("profession", {"profession": "herbalism", "level": 25})], 6.0],
		["farming_herbalism_50", "Herbalism 50", "Reach herbalism 50.", {"atlas": 44}, [_o("profession", {"profession": "herbalism", "level": 50})], 10.0],
	])


static func _fishing() -> void:
	_chapter = "fishing"
	var root := _q("fishing_root", "Gone Fishing", "Catch a fish from a fishing spot in the shallows.", {"atlas": 51}, ["main_wild"], [_stat("fish", 1, "Catch fish")], 1.5, [], true)
	var last := root
	for fish: Array in GatherDB.FISH:
		var item: String = fish[0]
		var name: String = ItemDB.ITEMS[item]["name"]
		last = _q("fishing_%s_1" % item, name, "Catch a %s." % name.to_lower(), {"item": item}, [last], [_o("caught", {"item": item, "count": 1})], 1.5 + fish[1] / 8.0)
		_q("fishing_%s_20" % item, name + " Run", "Catch 20 %s." % name.to_lower(), {"item": item}, [last], [_o("caught", {"item": item, "count": 20})], 3.0 + fish[1] / 6.0)
	_by_id["fishing_golden_carp_1"]["big"] = true
	_chain(root, [
		["fishing_25", "Patient", "Catch 25 fish.", {"atlas": 45}, [_stat("fish", 25, "Catch fish")], 3.0],
		["fishing_200", "Angler", "Catch 200 fish.", {"atlas": 45}, [_stat("fish", 200, "Catch fish")], 7.0],
		["fishing_1000", "Lord of the Lakes", "Catch 1000 fish.", {"atlas": 45}, [_stat("fish", 1000, "Catch fish")], 12.0],
	])
	_chain(root, [
		["fishing_prof_10", "Fishing 10", "Reach fishing 10.", {"atlas": 51}, [_o("profession", {"profession": "fishing", "level": 10})], 3.0],
		["fishing_prof_25", "Fishing 25", "Reach fishing 25.", {"atlas": 51}, [_o("profession", {"profession": "fishing", "level": 25})], 6.0],
		["fishing_prof_50", "Fishing 50", "Reach fishing 50.", {"atlas": 51}, [_o("profession", {"profession": "fishing", "level": 50})], 10.0],
		["fishing_prof_75", "Fishing 75", "Reach fishing 75.", {"atlas": 51}, [_o("profession", {"profession": "fishing", "level": 75})], 14.0],
	])
	for dish: String in ["grilled_minnow", "trout_stew", "pike_chowder", "salmon_steak", "eel_pie", "glowfin_soup", "golden_platter"]:
		_q("fishing_cook_" + dish, ItemDB.ITEMS[dish]["name"], "Cook %s." % ItemDB.ITEMS[dish]["name"].to_lower(), {"item": dish}, [root], [_o("craft", {"item": dish, "count": 1})], 2.0 + ItemDB.ITEMS[dish]["material_rarity"] * 2.0)
	_chain(root, [
		["fishing_boat", "Set Sail", "Launch a rowboat.", {"item": "rowboat"}, [_stat("boats", 1, "Launch a boat")], 4.0],
		["fishing_island", "Landfall", "Set foot on an island.", {"atlas": 43}, [_stat("islands", 1, "Reach an island")], 6.0],
	])


static func _hunting() -> void:
	_chapter = "hunting"
	var root := _q("hunting_root", "The Hunter's Way", "Hunt a wild animal: deer, hares, pigs and more roam by day.", {"monster": "deer"}, ["main_awakening"],
		[_o("kill_wild", {"count": 1})], 1.0, [], true)
	var animals := {"deer": ["roast_venison", "jerky"], "wild_hare": ["hare_stew"], "wild_pig": ["grilled_pork", "pork_pie"], "mountain_goat": ["goat_skewer"],
		"pheasant": ["roast_pheasant"], "desert_lizard": ["spiced_lizard"], "snow_fox": [], "shore_crab": ["crab_cakes"], "marsh_toad": ["fried_toad_legs"],
		"sheep": ["roast_mutton"], "cow": ["beef_steak"], "chicken": ["roast_chicken", "omelette"], "bear": ["bear_stew"]}
	for animal: String in animals:
		var name: String = EnemyDB.ENEMIES[animal]["name"]
		var first := _q("hunting_%s_5" % animal, name, "Hunt 5 %s." % name.to_lower(), {"monster": animal}, [root], [_o("kill", {"monster": animal, "count": 5})], 1.5)
		_q("hunting_%s_40" % animal, name + " Stalker", "Hunt 40 %s." % name.to_lower(), {"monster": animal}, [first], [_o("kill", {"monster": animal, "count": 40})], 4.0)
		for dish: String in animals[animal]:
			_q("hunting_cook_" + dish, ItemDB.ITEMS[dish]["name"], "Cook %s." % ItemDB.ITEMS[dish]["name"].to_lower(), {"item": dish}, [first], [_o("craft", {"item": dish, "count": 1})], 2.5)
	_q("hunting_feast", "Hunter's Feast", "Cook a hunter's feast.", {"item": "hunters_feast"}, ["hunting_cook_roast_venison", "hunting_cook_grilled_pork", "hunting_cook_roast_pheasant"],
		[_o("craft", {"item": "hunters_feast", "count": 1})], 9.0, [], true)
	_chain(root, [
		["hunting_leather", "Tanner", "Tan hides into leather.", {"item": "leather"}, [_o("craft_any", {"items": ["leather", "leather_from_pig", "leather_from_hare"], "count": 1, "label": "Tan leather"})], 2.0],
		["hunting_fur", "Fur Mantle", "Make a fur mantle from snow fox pelts.", {"item": "fur_cloak"}, [_o("craft", {"item": "fur_cloak", "count": 1})], 6.0],
	])
	_chain(root, [
		["hunting_cooking_10", "Cook", "Reach cooking 10.", {"atlas": 48}, [_o("profession", {"profession": "cooking", "level": 10})], 3.0],
		["hunting_cooking_25", "Chef", "Reach cooking 25.", {"atlas": 48}, [_o("profession", {"profession": "cooking", "level": 25})], 6.0],
		["hunting_cooking_50", "Master Chef", "Reach cooking 50.", {"atlas": 48}, [_o("profession", {"profession": "cooking", "level": 50})], 10.0],
	])
	_chain(root, [
		["hunting_meals_10", "Hearty Appetite", "Eat 10 meals.", {"atlas": 48}, [_stat("meals", 10, "Eat meals")], 2.0],
		["hunting_meals_100", "Gourmand", "Eat 100 meals.", {"atlas": 48}, [_stat("meals", 100, "Eat meals")], 6.0],
	])
	_chain(root, [
		["hunting_treat", "A Tasty Treat", "Cook a taming treat.", {"item": "taming_treat"}, [_o("craft", {"item": "taming_treat", "count": 1})], 2.0],
		["hunting_pet", "A Friend", "Tame a pet.", {"atlas": 39}, [_stat("pets", 1, "Tame pets")], 3.0],
		["hunting_pet_10", "Growing Up", "Raise a pet to level 10.", {"atlas": 39}, [_o("pet_level", {"count": 10})], 5.0],
		["hunting_pet_25", "Loyal Companion", "Raise a pet to level 25.", {"atlas": 39}, [_o("pet_level", {"count": 25})], 8.0],
		["hunting_pets_4", "Menagerie", "Tame 4 pets.", {"atlas": 39}, [_stat("pets", 4, "Tame pets")], 7.0],
	])
	var ride := _q("hunting_ride", "In the Saddle", "Ride a mount. Whistles are sold by village merchants, or tame a wild one with treats.", {"item": "horse_whistle"}, [root], [_stat("mounts", 1, "Ride a mount")], 4.0)
	for mount: String in Mount.MOUNTS:
		var item := mount + "_whistle"
		_q("hunting_mount_" + mount, Mount.MOUNTS[mount]["name"], "Own a %s whistle." % Mount.MOUNTS[mount]["name"].to_lower(), {"item": item}, [ride], [_o("own", {"item": item})], 3.0 + Mount.MOUNTS[mount]["speed"] * 2.0)


static func _exploration() -> void:
	_chapter = "exploration"
	var root := _q("exploration_root", "Wanderlust", "Discover two kinds of land.", {"atlas": 9}, ["main_wild"], [_stat("biomes", 2, "Discover lands")], 1.5, [], true)
	var natural := ["Withered Fields", "Gloomwood", "Mudflats", "Ashen Waste", "Rotmire", "Mountains", "High Peaks", "Frostfields", "Frostpine", "Pale Flats",
		"Thornheath", "Crimson Moor", "Sporewood", "Tar Mire", "Bone Desert", "Cinderlands", "Voidscar"]
	var last := root
	for index in natural.size():
		var biome: String = natural[index]
		var parent := root if index % 3 == 0 else last
		last = _q("exploration_" + biome.to_snake_case(), biome, "Set foot in the %s." % biome, {"atlas": 9}, [parent], [_o("biome", {"name": biome})], 2.0 + index * 0.3)
	_chain(root, [
		["exploration_lands_8", "Wayfarer", "Discover 8 lands.", {"atlas": 9}, [_stat("biomes", 8, "Discover lands")], 5.0],
		["exploration_lands_14", "Cartographer", "Discover 14 lands.", {"atlas": 9}, [_stat("biomes", 14, "Discover lands")], 9.0],
	])
	for tier: Array in [["waystones", [1, 5, 15, 30], "Waystone", "Wake %d waystones."], ["obelisks", [1, 5, 10], "Obelisk", "Read %d obelisks."],
			["villages", [1, 5, 15], "Village", "Visit %d villages."], ["caves", [1, 10, 30], "Caves", "Enter %d caves."],
			["dungeons", [1, 5, 15], "Crypts", "Clear %d crypts."], ["portals", [1, 5, 15], "Void Portals", "Clear %d void portals."],
			["treasure", [1, 5, 15], "Buried Treasure", "Dig up %d buried caches."], ["notes", [1, 10], "Lost Words", "Read %d notes in abandoned camps."]]:
		var parent := root
		for goal: int in tier[1]:
			parent = _q("exploration_%s_%d" % [tier[0], goal], "%s %d" % [tier[2], goal], tier[3] % goal, {"atlas": {"waystones": 12, "obelisks": 12, "villages": 56, "caves": 42, "dungeons": 55, "portals": 16, "treasure": 53, "notes": 53}[tier[0]]},
				[parent], [_stat(tier[0], goal, tier[3].replace("%d ", "").capitalize())], 2.0 + goal * 0.25 + (2.0 if goal > 1 else 0.0))
	var caves := _q("exploration_cave_themes", "Under the World", "Explore the different kinds of cave.", {"atlas": 42}, ["exploration_caves_1"], [_stat("caves", 3, "Enter caves")], 3.0)
	for theme: String in Instances.CAVE_THEMES:
		_q("exploration_cave_" + theme, Instances.CAVE_THEMES[theme]["title"], "Explore a %s." % (Instances.CAVE_THEMES[theme]["title"] as String).to_lower(), {"atlas": 42}, [caves], [_stat("cave_" + theme, 1, "Explore one")], 3.5)


static func _raids() -> void:
	_chapter = "raids"
	var root := _q("raids_root", "Hold the Line", "Build a palisade to defend your home.", {"item": "palisade_wall"}, ["main_roof"], [_o("place", {"kind": "palisade", "count": 1})], 2.0, [], true)
	_chain(root, [
		["raids_spikes", "Sharp Welcome", "Place 3 spike traps.", {"item": "spike_trap"}, [_o("place", {"kind": "spikes", "count": 3})], 3.0],
		["raids_ballista", "Bolt Thrower", "Place a ballista.", {"item": "ballista"}, [_o("place", {"kind": "ballista", "count": 1})], 5.0],
		["raids_walls", "Fortified", "Place 20 palisades.", {"item": "palisade_wall"}, [_o("place", {"kind": "palisade", "count": 20})], 6.0],
	])
	_chain(root, [
		["raids_1", "Defender", "Repel a raid on your home.", {"monster": "husk"}, [_stat("raids", 1, "Repel raids")], 6.0],
		["raids_5", "Bulwark", "Repel 5 raids.", {"monster": "crimson_fiend"}, [_stat("raids", 5, "Repel raids")], 9.0],
		["raids_15", "Unassailable", "Repel 15 raids.", {"monster": "void_stalker"}, [_stat("raids", 15, "Repel raids")], 13.0],
	])
	_chain(root, [
		["raids_blood_1", "Red Night", "Live through a blood moon.", {"atlas": 36}, [_stat("blood_moons", 1, "Survive blood moons")], 5.0],
		["raids_blood_5", "Moon-Hardened", "Live through 5 blood moons.", {"atlas": 36}, [_stat("blood_moons", 5, "Survive blood moons")], 9.0],
	])
	var settlers := _q("raids_settlers", "Neighbours", "Have a settler move to your home.", {"atlas": 56}, [root], [_stat("settlers", 1, "Settlers")], 4.0)
	for role: String in Settlers.ROLES:
		_q("raids_settler_" + role, Settlers.ROLES[role]["title"], "Have a %s settle at your home." % Settlers.ROLES[role]["title"].to_lower(), {"atlas": 56}, [settlers], [_o("settler", {"role": role})], 5.0)
	# The elder's quest line: growing your home into a village.
	_chain("raids_settler_elder", [
		[VILLAGE_LINE[0], "A Proper Street", "Build three houses.", {"item": "house_kit"}, [_o("place", {"kind": "house", "count": 3})], 6.0],
		[VILLAGE_LINE[1], "Full Houses", "Have four settlers, each in a house of their own.", {"atlas": 56}, [_o("settlers_housed", {"count": 4})], 7.0],
		[VILLAGE_LINE[2], "The Square", "Build a fountain and light the lanes with four lantern posts.", {"item": "fountain"},
			[_o("place", {"kind": "fountain", "count": 1}), _o("place", {"kind": "lantern_post", "count": 4})], 8.0],
		[VILLAGE_LINE[3], "The Big House", "Raise a house to a manor.", {"item": "house_kit"}, [_o("house_tier", {"count": 3})], 9.0],
		[VILLAGE_LINE[4], "A Village of Your Own", "Have eight settlers, each in a house of their own.", {"atlas": 56}, [_o("settlers_housed", {"count": 8})], 12.0],
	])
	_chain(root, [
		["raids_bounty_1", "Wanted", "Collect a bounty.", {"atlas": 53}, [_stat("bounties", 1, "Collect bounties")], 4.0],
		["raids_bounty_10", "Bounty Hunter", "Collect 10 bounties.", {"atlas": 53}, [_stat("bounties", 10, "Collect bounties")], 8.0],
		["raids_bounty_30", "Headsman", "Collect 30 bounties.", {"atlas": 53}, [_stat("bounties", 30, "Collect bounties")], 12.0],
	])
	var bosses := _q("raids_boss_root", "Thrones of the World", "Defeat a world boss.", {"monster": "ash_wraith"}, [root], [_stat("bosses", 1, "Defeat world bosses")], 9.0, [], true)
	for boss: String in BossDB.world_bosses():
		var data: Dictionary = BossDB.BOSSES[boss]
		var first := _q("raids_boss_" + boss, data["name"], "Defeat %s." % data["name"], {"monster": data["monster"]}, [bosses], [_o("boss", {"boss": boss, "count": 1})], 10.0)
		_q("raids_boss_%s_5" % boss, data["name"] + ", Again", "Defeat %s five times." % data["name"], {"monster": data["monster"]}, [first], [_o("boss", {"boss": boss, "count": 5})], 13.0)


static func _legends() -> void:
	_chapter = "legends"
	var root := _q("legends_root", "Twice-Fallen", "Some bosses do not stay down: beaten once, they rise again stronger. Put one down for good.",
		{"atlas": 36}, ["main_kingslayer"], [_stat("risen_slain", 1, "Defeat a boss that rose again")], 10.0, [], true)
	_chain(root, [
		["legends_risen_5", "They Stay Down", "Defeat five bosses in their second form.", {"atlas": 36}, [_stat("risen_slain", 5, "Defeat risen bosses")], 12.0],
		["legends_risen_25", "Breaker of Oaths", "Defeat twenty-five bosses in their second form.", {"atlas": 22}, [_stat("risen_slain", 25, "Defeat risen bosses")], 16.0],
	])
	_chain(root, [
		["legends_keeper", "The Keeper's Vigil", "High in the mountains the Sword Keeper guards the heart of a blade. Defeat it.", {"monster": "heartsworn_knight"}, [_o("boss", {"boss": "sword_keeper", "count": 1})], 13.0],
		["legends_keeper_5", "Keeper of Nothing", "Defeat the Sword Keeper five times.", {"monster": "heartsworn_knight"}, [_o("boss", {"boss": "sword_keeper", "count": 5})], 15.0],
	])
	# Nine pieces, one from each of nine bosses, forged into one blade.
	var pieces: Array = []
	for boss: String in BossDB.PIECES:
		var piece: String = BossDB.PIECES[boss]
		pieces.append(_q("legends_piece_" + piece, ItemDB.ITEMS[piece]["name"], "%s leaves this piece of the Ninefold Blade when it falls." % BossDB.BOSSES[boss]["name"],
			{"item": piece}, [root], [_o("own", {"item": piece})], 11.0))
	var forged := _q("legends_ninefold", "The Ninefold Blade", "Bring all nine pieces and five gold ingots to a crafting table and forge the Ninefold Blade. No other sword is like it.",
		{"item": "ninefold_blade"}, pieces, [_o("craft", {"item": "ninefold_blade", "count": 1})], 18.0, [["heart_shard", 5]], true)
	_q("legends_kingsfall", "Kingsfall", "Wield the Ninefold Blade and bring down a boss that rose again.", {"item": "ninefold_blade"}, [forged],
		[_o("own", {"item": "ninefold_blade"}), _stat("risen_slain", 1, "Defeat a risen boss")], 18.0)


static func _dead() -> void:
	_chapter = "dead"
	var root := _q("dead_root", "The Dead Stir", "Walk among the stones of a graveyard and wake what sleeps there.", {"atlas": 36},
		["main_village"], [_stat("graveyards_woken", 1, "Wake a graveyard")], 3.0, [["bandage", 4], ["torch", 4]], true)
	_chain(root, [
		["dead_corpses_10", "Rot and Ruin", "Put down 10 rotten corpses.", {"monster": "rotten_corpse"}, [_o("kill", {"monster": "rotten_corpse", "count": 10})], 3.5],
		["dead_corpses_50", "Gravedigger", "Put down 50 rotten corpses.", {"monster": "rotten_corpse"}, [_o("kill", {"monster": "rotten_corpse", "count": 50})], 6.0],
		["dead_corpses_250", "Nothing Stays Buried", "Put down 250 rotten corpses.", {"monster": "rotten_corpse"}, [_o("kill", {"monster": "rotten_corpse", "count": 250})], 10.0],
	])
	_chain(root, [
		["dead_roots", "The Corpse of Roots", "When the last corpse falls, the ground splits. Defeat what rises, and what rises after that.", {"monster": "rotten_corpse"}, [_o("boss", {"boss": "corpse_of_roots", "count": 1})], 6.0, [["heartwood", 3]]],
		["dead_cleansed_3", "Rerooted", "Lay three graveyards to rest.", {"atlas": 43}, [_stat("graveyards_cleansed", 3, "Graveyards laid to rest")], 8.0],
		["dead_cleansed_10", "Groundskeeper", "Lay ten graveyards to rest.", {"atlas": 43}, [_stat("graveyards_cleansed", 10, "Graveyards laid to rest")], 12.0],
	])
	_q("dead_wisp", "The Wispkeeper", "The Corpse of Roots guards a staff that keeps the wisps of the dead. Take it.", {"item": "wispkeeper"}, ["dead_roots"], [_o("own", {"item": "wispkeeper"})], 8.0)
	_chain(root, [
		["dead_ghost_1", "Lights Among the Stones", "At night ghosts drift through graveyards. Lay one to rest.", {"monster": "ghost"}, [_o("kill", {"monster": "ghost", "count": 1})], 3.0],
		["dead_ghost_20", "Ghost Hunter", "Lay 20 ghosts to rest.", {"monster": "ghost"}, [_o("kill", {"monster": "ghost", "count": 20})], 6.0],
		["dead_shade", "The Weeping Shade", "In ashen and snowy country a great ghost weeps over its arena. Defeat it.", {"monster": "ghost"}, [_o("boss", {"boss": "weeping_shade", "count": 1})], 10.0],
		["dead_shade_3", "Dry Eyes", "Defeat the Weeping Shade three times.", {"monster": "ghost"}, [_o("boss", {"boss": "weeping_shade", "count": 3})], 12.0],
	])
	_q("dead_bones", "Bone Collector", "Carry 40 bones.", {"item": "bone"}, [root], [_o("have", {"item": "bone", "count": 40})], 4.0)


static func _side() -> void:
	_chapter = "side"
	var root := _q("side_root", "Small Talk", "Talk to someone in a village.", {"atlas": 53}, ["main_village"], [_stat("talks", 1, "Talk to people")], 1.0, [], true)
	_chain(root, [
		["side_buy_10", "Good Customer", "Buy 10 things from merchants.", {"atlas": 17}, [_stat("purchases", 10, "Buy")], 2.5],
		["side_sell_25", "Trader", "Sell 25 times to merchants.", {"atlas": 17}, [_stat("sales", 25, "Sell")], 3.5],
		["side_gold_1000", "Coin Purse", "Hold 1000 gold.", {"atlas": 17}, [_o("gold", {"count": 1000})], 4.0],
		["side_gold_10000", "Strongbox", "Hold 10,000 gold.", {"atlas": 17}, [_o("gold", {"count": 10000})], 8.0],
		["side_gold_100000", "Dragon's Hoard", "Hold 100,000 gold.", {"atlas": 17}, [_o("gold", {"count": 100000})], 13.0],
	])
	_chain(root, [
		["side_warden_5", "Odd Jobs", "Finish 5 warden jobs.", {"atlas": 53}, [_o("wardens", {"count": 5})], 3.5],
		["side_warden_25", "Reliable", "Finish 25 warden jobs.", {"atlas": 53}, [_o("wardens", {"count": 25})], 7.0],
		["side_warden_100", "The Warden's Right Hand", "Finish 100 warden jobs.", {"atlas": 53}, [_o("wardens", {"count": 100})], 12.0],
	])
	_chain(root, [
		["side_achieve_5", "Noteworthy", "Earn 5 achievements.", {"atlas": 41}, [_o("achievements", {"count": 5})], 3.0],
		["side_achieve_15", "Renowned", "Earn 15 achievements.", {"atlas": 41}, [_o("achievements", {"count": 15})], 7.0],
		["side_achieve_30", "Legendary", "Earn 30 achievements.", {"atlas": 41}, [_o("achievements", {"count": 30})], 12.0],
	])
	_chain(root, [
		["side_potions_10", "Bottoms Up", "Drink 10 potions.", {"atlas": 47}, [_stat("potions", 10, "Drink potions")], 2.0],
		["side_notes_3", "Reader", "Read 3 notes in abandoned camps.", {"atlas": 53}, [_stat("notes", 3, "Read notes")], 3.0],
		["side_merchant", "The Wanderer's Wares", "Talk to a wandering merchant out in the wilds.", {"atlas": 17}, [_stat("talk_merchant", 3, "Visit merchants")], 3.0],
	])
