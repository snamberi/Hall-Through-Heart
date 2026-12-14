class_name Workshops
extends RefCounted
## Settlers' houses grow into workshops: a blacksmith's into a forge, an
## alchemist's into a laboratory, a farmer's into a stable. Each has three
## levels, paid for with gold and with what the rest of the game drops
## (blood moon shards, rare journal fish, boss trophies, heart shards), and
## each level opens the next gear, brews and tack (recipes with "workshop"
## and "workshop_level", see Crafting.trade_gate) and gives a small bonus:
##   forge:  forged gear comes out 4% stronger a level
##   lab:    an 8% chance a level of an extra brew
##   stable: mounts run 3% faster and pets hit 5% harder a level
## The level is kept on the settler ("workshop" in their saved record), so
## saves from before workshops simply start at 0. The best workshop of a
## kind counts, whoever runs it.

const MAX_LEVEL := 3
const KINDS := {
	"forge": {"role": "blacksmith", "names": ["House", "Forge", "Great Forge", "Heart Forge"],
		"perk": "Forged gear comes out %d%% stronger."},
	"lab": {"role": "alchemist", "names": ["House", "Still Room", "Laboratory", "Grand Laboratory"],
		"perk": "A %d%% chance of an extra brew."},
	"stable": {"role": "farmer", "names": ["House", "Stable", "Riding Stable", "Grand Stable"],
		"perk": "Mounts run %d%% faster and pets hit harder."},
}
## What each next level costs: gold, then materials.
const COSTS := {
	"forge": [
		{"gold": 3000, "items": {"stone": 120, "iron_ingot": 30, "coal": 40}},
		{"gold": 8000, "items": {"mithril_ingot": 20, "boss_trophy": 2, "moonblood_shard": 5}},
		{"gold": 20000, "items": {"heartstone_ingot": 12, "boss_trophy": 5, "moonblood_shard": 15, "heart_shard": 3}},
	],
	"lab": [
		{"gold": 3000, "items": {"stone": 80, "sand_sack": 20, "healing_herb": 30, "mana_flower": 20}},
		{"gold": 8000, "items": {"essence": 20, "void_bloom": 6, "moonfish": 3, "glowfin": 3}},
		{"gold": 20000, "items": {"void_crystal": 6, "blood_koi": 3, "abyssal_angler": 3, "heart_shard": 3}},
	],
	"stable": [
		{"gold": 3000, "items": {"oak_wood": 120, "wheat": 60, "leather": 20}},
		{"gold": 8000, "items": {"ancient_wood": 40, "leather": 40, "moonblood_shard": 5, "hay_bale": 10}},
		{"gold": 20000, "items": {"spiritwood": 30, "moonblood_shard": 15, "boss_trophy": 3, "heartwood": 4}},
	],
}
const FORGE_STRENGTH := 0.04
const LAB_EXTRA := 0.08
const STABLE_SPEED := 0.03
const STABLE_PET_DAMAGE := 0.05


## The workshop kind a settler's role runs, or "".
static func kind_of_role(role: String) -> String:
	for kind: String in KINDS:
		if KINDS[kind]["role"] == role:
			return kind
	return ""


## A settler's own workshop level.
static func level_of(info: Dictionary) -> int:
	return clampi(int(info.get("workshop", 0)), 0, MAX_LEVEL)


static func name_of(kind: String, level: int) -> String:
	return str(KINDS[kind]["names"][clampi(level, 0, MAX_LEVEL)])


static func _settlers(player: Node) -> Settlers:
	if player == null or not is_instance_valid(player) or player.get_parent() == null:
		return null
	return player.get_parent().get_node_or_null("Settlers") as Settlers


## The best workshop of a kind at the player's home: the highest level any
## housed settler of its trade has reached.
static func level(player: Node, kind: String) -> int:
	var settlers := _settlers(player)
	if settlers == null or not KINDS.has(kind):
		return 0
	var best := 0
	for info: Dictionary in settlers.settlers:
		if info["role"] == KINDS[kind]["role"] and not settlers.house_of(info).is_empty():
			best = maxi(best, level_of(info))
	return best


## What the next level of this settler's workshop costs, or {} at the top.
## A Heartline of rank 10 or more takes a fifth off the gold.
static func next_cost(player: Node, info: Dictionary) -> Dictionary:
	var kind := kind_of_role(str(info.get("role", "")))
	var at := level_of(info)
	if kind == "" or at >= MAX_LEVEL:
		return {}
	var cost: Dictionary = COSTS[kind][at].duplicate(true)
	var line: Heartline = player.get_parent().get_node_or_null("Heartline") if player and player.get_parent() else null
	if line and line.has_perk("cheaper_workshops"):
		cost["gold"] = roundi(cost["gold"] * (1.0 - Heartline.CHEAPER_WORKSHOPS))
	return cost


## Why this settler's workshop can't be raised now, or "".
static func upgrade_problem(player: Player, info: Dictionary) -> String:
	var settlers := _settlers(player)
	if settlers == null or settlers.house_of(info).is_empty():
		return "They need a house of their own first."
	var cost := next_cost(player, info)
	if cost.is_empty():
		return "Nothing left to build: this is the finest there is."
	if player.inventory.gold < int(cost["gold"]):
		return "Need %d more gold." % (int(cost["gold"]) - player.inventory.gold)
	for item_id: String in cost["items"]:
		var missing := int(cost["items"][item_id]) - Stash.available(player, item_id)
		if missing > 0:
			return "Need %d more %s." % [missing, ItemDB.ITEMS[item_id]["name"]]
	return ""


## Pays for and builds the next level. Returns "" or why not.
static func upgrade(player: Player, info: Dictionary) -> String:
	var problem := upgrade_problem(player, info)
	if problem != "":
		return problem
	var cost := next_cost(player, info)
	player.inventory.gold -= int(cost["gold"])
	for item_id: String in cost["items"]:
		Stash.take_anywhere(player, item_id, int(cost["items"][item_id]))
	player.inventory.changed.emit()
	info["workshop"] = level_of(info) + 1
	var kind := kind_of_role(str(info["role"]))
	var settlers := _settlers(player)
	if settlers:
		settlers.refresh_npc(info)
	Events.codex_event.emit("workshops", 1)
	Events.announcement.emit("%s BUILT" % name_of(kind, level_of(info)).to_upper(),
		"%s's house is now a %s" % [info["name"], name_of(kind, level_of(info)).to_lower()])
	SaveGame.request_save()
	return ""


## What a level gives, in words.
static func perk_text(kind: String, at: int) -> String:
	if at <= 0:
		return "No workshop yet."
	match kind:
		"forge":
			return str(KINDS[kind]["perk"]) % roundi(FORGE_STRENGTH * at * 100.0)
		"lab":
			return str(KINDS[kind]["perk"]) % roundi(LAB_EXTRA * at * 100.0)
		"stable":
			return "Mounts run %d%% faster and pets hit %d%% harder." % [roundi(STABLE_SPEED * at * 100.0), roundi(STABLE_PET_DAMAGE * at * 100.0)]
	return ""


## The recipes a workshop level opens, by name.
static func unlocks(kind: String, at: int) -> Array[String]:
	var names: Array[String] = []
	var runeforged := false
	for recipe in RecipeDB.all():
		if str(recipe.get("workshop", "")) != kind or int(recipe.get("workshop_level", 0)) != at:
			continue
		if str(recipe["id"]).begins_with("runeforged_"):
			runeforged = true
			continue
		names.append(RecipeDB.display_name(recipe))
	if runeforged:
		names.append("Runeforged weapons and armour")
	return names


## Why a recipe's workshop isn't ready, or "".
static func recipe_gate(player: Node, recipe: Dictionary) -> String:
	if not recipe.has("workshop"):
		return ""
	var kind := str(recipe["workshop"])
	var need := int(recipe.get("workshop_level", 1))
	if level(player, kind) >= need:
		return ""
	return "Needs a %s at home (a %s settler's house, upgraded)." % [name_of(kind, need), Settlers.ROLES[KINDS[kind]["role"]]["title"].to_lower()]
