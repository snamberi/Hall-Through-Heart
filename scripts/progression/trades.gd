extends Node
## Professions: the trade a character lives by. Twelve to choose from; a
## character follows three, chosen when they are made: one main profession
## (up to level 15) and two side ones (up to level 10). Each levels up by
## doing its work (mining for a Miner, felling trees for a Woodcutter,
## keeping monsters down for a Guard...) and gives bonuses to that work and
## to the one who does it, growing with every level.
##
## These sit on top of the skills (Professions, levels 1-100), which every
## character has: a profession makes its skills faster to learn and
## better at what they do. (Loaded by path; the player holds it as `trades`.)

signal changed

const MAIN_MAX := 30
const SIDE_MAX := 20
const SIDES := 2
## Each level gives this share of a profession's per-level bonuses (the
## caps were doubled, so a mastered profession gives what it did before,
## plus its perks).
const PER_LEVEL := 0.5

## Perks: at levels 10, 20 and 30 each profession learns something. A perk
## may add stat modifiers ("mods") and work bonuses (the same keys as a
## profession's per-level ones, added once).
const PERKS := {
	"miner": [
		{"level": 10, "name": "Vein Sense", "text": "+15% chance of a double haul from ore and stone.", "double": 0.15},
		{"level": 20, "name": "Iron Lungs", "text": "+20 stamina; mining is 15% faster.", "speed": 0.15, "mods": {"max_stamina": {"flat": 20.0}}},
		{"level": 30, "name": "Heart of the Mountain", "text": "+10% armour, and ore breaks 25% faster.", "speed": 0.25, "mods": {"armor": {"percent": 0.1}}}],
	"woodcutter": [
		{"level": 10, "name": "Clean Cuts", "text": "+15% chance of double timber.", "double": 0.15},
		{"level": 20, "name": "Heavy Swing", "text": "+5% damage; felling is 15% faster.", "speed": 0.15, "mods": {"physical_damage": {"percent": 0.05}}},
		{"level": 30, "name": "Old Growth", "text": "+25% felling speed and +10% maximum HP.", "speed": 0.25, "mods": {"max_health": {"percent": 0.1}}}],
	"herbalist": [
		{"level": 10, "name": "Keen Nose", "text": "+20% chance of double herbs.", "double": 0.2},
		{"level": 20, "name": "Green Blood", "text": "+1.5 health regained each second.", "mods": {"health_regen": {"flat": 1.5}}},
		{"level": 30, "name": "Root and Remedy", "text": "Potions last 30% longer; +8% maximum HP.", "potion": 0.3, "mods": {"max_health": {"percent": 0.08}}}],
	"fisher": [
		{"level": 10, "name": "Patient Line", "text": "Fish bite 20% sooner.", "speed": 0.2},
		{"level": 20, "name": "Lucky Catch", "text": "+20% chance of a double catch; +5% magic find.", "double": 0.2, "mods": {"magic_find": {"flat": 0.05}}},
		{"level": 30, "name": "Tide-Reader", "text": "+12% magic find and +8% gold found.", "mods": {"magic_find": {"flat": 0.12}, "gold_find": {"flat": 0.08}}}],
	"cook": [
		{"level": 10, "name": "Seasoned", "text": "Meals do 15% more.", "potency": 0.15},
		{"level": 20, "name": "Hearty Fare", "text": "Meals do 15% more again; +6% maximum HP.", "potency": 0.15, "mods": {"max_health": {"percent": 0.06}}},
		{"level": 30, "name": "Feast-Maker", "text": "Meals do 25% more; +1 health regained each second.", "potency": 0.25, "mods": {"health_regen": {"flat": 1.0}}}],
	"smith": [
		{"level": 10, "name": "Tempered", "text": "+8% armour.", "mods": {"armor": {"percent": 0.08}}},
		{"level": 20, "name": "Edge-Keeper", "text": "+6% damage and +3% critical chance.", "mods": {"physical_damage": {"percent": 0.06}, "critical_chance": {"flat": 0.03}}},
		{"level": 30, "name": "Master of the Forge", "text": "+15% armour and +8% damage.", "mods": {"armor": {"percent": 0.15}, "physical_damage": {"percent": 0.08}}}],
	"craftsman": [
		{"level": 10, "name": "Spare Parts", "text": "+15% chance of double when building and salvaging.", "double": 0.15},
		{"level": 20, "name": "Sure Footing", "text": "+5% dodge efficiency and +15 stamina.", "mods": {"dodge_efficiency": {"flat": 0.05}, "max_stamina": {"flat": 15.0}}},
		{"level": 30, "name": "Builder's Eye", "text": "+20% double chance and +10% gold found.", "double": 0.2, "mods": {"gold_find": {"flat": 0.1}}}],
	"alchemist": [
		{"level": 10, "name": "Steady Hands", "text": "Potions last 20% longer.", "potion": 0.2},
		{"level": 20, "name": "Wellspring", "text": "+15% maximum mana and +6% magic power.", "mods": {"max_mana": {"percent": 0.15}, "magic_power": {"percent": 0.06}}},
		{"level": 30, "name": "Philosopher's Fire", "text": "+12% magic power; potions last 30% longer.", "potion": 0.3, "mods": {"magic_power": {"percent": 0.12}}}],
	"guard": [
		{"level": 10, "name": "Shield Wall", "text": "+8% armour.", "mods": {"armor": {"percent": 0.08}}},
		{"level": 20, "name": "Unyielding", "text": "Take 5% less damage; +8% maximum HP.", "mods": {"damage_taken": {"percent": -0.05}, "max_health": {"percent": 0.08}}},
		{"level": 30, "name": "Warden's Oath", "text": "+15% armour and take 5% less damage again.", "mods": {"armor": {"percent": 0.15}, "damage_taken": {"percent": -0.05}}}],
	"hunter": [
		{"level": 10, "name": "Tracker", "text": "+15% chance of extra drops from beasts.", "loot": 0.15},
		{"level": 20, "name": "Predator", "text": "+4% critical chance and +5% movement speed.", "mods": {"critical_chance": {"flat": 0.04}, "move_speed": {"percent": 0.05}}},
		{"level": 30, "name": "Apex", "text": "+25% extra beast drops and +15% critical damage.", "loot": 0.25, "mods": {"critical_damage": {"flat": 0.15}}}],
	"merchant": [
		{"level": 10, "name": "Silver Tongue", "text": "Sell for 10% more.", "sell": 0.1},
		{"level": 20, "name": "Friend of Guilds", "text": "Buy for 10% less; +10% gold found.", "buy": 0.1, "mods": {"gold_find": {"flat": 0.1}}},
		{"level": 30, "name": "Merchant Prince", "text": "Sell for 15% more; +20% gold found.", "sell": 0.15, "mods": {"gold_find": {"flat": 0.2}}}],
	"farmer": [
		{"level": 10, "name": "Good Soil", "text": "+20% bigger harvests.", "harvest": 0.2},
		{"level": 20, "name": "Sun-Hardened", "text": "+10% maximum HP and +1 health regained each second.", "mods": {"max_health": {"percent": 0.1}, "health_regen": {"flat": 1.0}}},
		{"level": 30, "name": "Bountiful", "text": "+30% bigger harvests and +10% gold found.", "harvest": 0.3, "mods": {"gold_find": {"flat": 0.1}}}],
}

## Work orders: what each profession may be asked to bring in, [item, least, most].
## "gold" asks for a payment instead (the Merchant's investments).
const ORDERS := {
	"miner": [["stone", 20, 40], ["copper_ore", 10, 20], ["iron_ore", 8, 16], ["coal", 10, 20]],
	"woodcutter": [["oak_wood", 20, 40], ["pine_wood", 15, 30]],
	"herbalist": [["healing_herb", 6, 12], ["mana_flower", 4, 8], ["wild_berries", 8, 16]],
	"fisher": [["minnow", 4, 8], ["trout", 3, 6], ["perch", 3, 6]],
	"cook": [["bread", 3, 6], ["grilled_minnow", 3, 6], ["roast_chicken", 2, 4]],
	"smith": [["copper_ingot", 5, 10], ["bronze_ingot", 4, 8], ["iron_ingot", 3, 6]],
	"craftsman": [["floor_plank", 6, 12], ["wooden_wall", 6, 12], ["crate", 2, 4]],
	"alchemist": [["health_potion", 3, 6], ["mana_potion", 2, 4], ["enchanted_dust", 2, 5]],
	"guard": [["bone", 6, 12], ["claw", 4, 8], ["husk_fragment", 6, 12]],
	"hunter": [["leather", 3, 6], ["deer_hide", 2, 4], ["venison", 3, 6]],
	"merchant": [["gold", 150, 400]],
	"farmer": [["wheat", 10, 20], ["carrot", 8, 16], ["potato", 8, 16]],
}

## id -> name, what it is, the item whose picture it shows, what earns it experience
## ("skills": the skills it practises; "earns": other deeds), and what each
## level gives: "mods" (stat modifiers per level), and work bonuses per
## level: "speed" and "double" (gathering its skills faster, and doubled),
## "potency" (food), "potion" (potion length), "sell"/"buy" (prices),
## "harvest" (extra crops), "loot" (extra drops from beasts).
const LIST := {
	"miner": {"name": "Miner", "icon": "worn_pickaxe", "text": "Breaks rock and ore faster, and digs up more of it.", "skills": ["mining"],
		"speed": 0.03, "double": 0.015, "mods": {"max_stamina": {"flat": 2.0}}},
	"woodcutter": {"name": "Woodcutter", "icon": "worn_hatchet", "text": "Fells trees faster for more timber; a strong swing.", "skills": ["woodcutting"],
		"speed": 0.03, "double": 0.015, "mods": {"physical_damage": {"percent": 0.005}}},
	"herbalist": {"name": "Herbalist", "icon": "healing_herb", "text": "Finds more herbs and heals faster.", "skills": ["herbalism"],
		"speed": 0.03, "double": 0.02, "mods": {"health_regen": {"flat": 0.12}}},
	"fisher": {"name": "Fisher", "icon": "fishing_rod", "text": "Patient: fish bite sooner, and luck follows.", "skills": ["fishing"],
		"speed": 0.03, "double": 0.015, "mods": {"magic_find": {"flat": 0.01}}},
	"cook": {"name": "Cook", "icon": "bread", "text": "Meals made and eaten do more and last longer.", "skills": ["cooking"],
		"potency": 0.03, "mods": {"max_health": {"percent": 0.004}}},
	"smith": {"name": "Smith", "icon": "iron_ingot", "text": "Learns the forge fast; tougher in armour.", "skills": ["blacksmithing"],
		"mods": {"armor": {"percent": 0.01}, "physical_damage": {"percent": 0.004}}},
	"craftsman": {"name": "Craftsman", "icon": "crafting_table", "text": "Builds and breaks down with skill; steady hands.", "skills": ["building", "salvaging"],
		"double": 0.015, "mods": {"max_stamina": {"flat": 1.5}, "dodge_efficiency": {"flat": 0.003}}},
	"alchemist": {"name": "Alchemist", "icon": "health_potion", "text": "Potions last longer; magic flows easier.", "skills": ["alchemy", "enchanting"],
		"potion": 0.04, "mods": {"max_mana": {"percent": 0.01}, "magic_power": {"percent": 0.004}}},
	"guard": {"name": "Guard", "icon": "shield", "text": "Keeps monsters down: harder to hurt, harder to kill.", "earns": "monsters",
		"mods": {"armor": {"percent": 0.015}, "max_health": {"percent": 0.008}, "damage_taken": {"percent": -0.004}}},
	"hunter": {"name": "Hunter", "icon": "bow", "text": "Tracks and takes beasts: quicker, keener, and more from each kill.", "earns": "beasts",
		"loot": 0.03, "mods": {"critical_chance": {"flat": 0.003}, "move_speed": {"percent": 0.004}}},
	"merchant": {"name": "Merchant", "icon": "gold_coins", "text": "Sells dearer, buys cheaper, and finds coin everywhere.", "earns": "trade",
		"sell": 0.02, "buy": 0.01, "mods": {"gold_find": {"flat": 0.02}}},
	"farmer": {"name": "Farmer", "icon": "wheat", "text": "Bigger harvests from every field; hardy as the soil.", "earns": "harvest",
		"harvest": 0.04, "mods": {"health_regen": {"flat": 0.1}, "max_health": {"flat": 2.0}}},
}

## The chosen professions: one main, two side.
var main := ""
var sides: Array[String] = []
var levels: Dictionary = {}
var xp: Dictionary = {}
## Today's work orders: [{"trade", "item", "count", "xp", "gold", "done"}], and the day they came.
var orders: Array = []
var orders_day := -1
var first_orders: Dictionary = {}
var _player: Player


func setup(player: Player) -> void:
	Events.level_up.connect(func(_l: int) -> void: _apply())
	_player = player
	var day_night: Node = player.get_parent().get_node_or_null("DayNight") if player.get_parent() else null
	if day_night and day_night.has_signal("day_changed"):
		day_night.day_changed.connect(func(day: int) -> void: new_orders(day))
	Events.enemy_killed.connect(_on_kill)
	Events.codex_event.connect(func(stat: String, amount: int) -> void:
		if stat == "harvests":
			practice("farmer", 20.0 * amount)
	)
	if player.professions:
		player.professions.practised.connect(func(skill: String, amount: float) -> void:
			for id: String in chosen():
				if skill in LIST[id].get("skills", []):
					practice(id, amount)
		)
	if not has_chosen():
		var picked: Variant = SaveGame.get_section("meta").get("trades")
		if picked is Dictionary:
			choose(str(picked.get("main", "")), Array(picked.get("sides", []), TYPE_STRING, "", null))
	_apply()


func has_chosen() -> bool:
	return main != ""


func chosen() -> Array[String]:
	var all: Array[String] = []
	if main != "":
		all.append(main)
	all.append_array(sides)
	return all


## Picks the three professions (once; a new character's choice).
func choose(p_main: String, p_sides: Array[String]) -> bool:
	if not LIST.has(p_main) or p_sides.size() != SIDES or p_main in p_sides or p_sides[0] == p_sides[1]:
		return false
	for id in p_sides:
		if not LIST.has(id):
			return false
	main = p_main
	sides = p_sides.duplicate()
	for id: String in chosen():
		levels[id] = maxi(int(levels.get(id, 1)), 1)
		xp[id] = float(xp.get(id, 0.0))
	_apply()
	changed.emit()
	SaveGame.request_save()
	return true


func max_level(id: String) -> int:
	return MAIN_MAX if id == main else SIDE_MAX if id in sides else 0


## A profession's level (0 if not followed).
func level(id: String) -> int:
	if id in sides and not sides_open():
		return 0
	return int(levels.get(id, 0)) if id in chosen() else 0


## The side professions sleep until their level (Unlocks).
func sides_open() -> bool:
	return _player == null or Unlocks.is_open(_player, "side_professions")


static func xp_required(from_level: int) -> float:
	return roundf(30.0 * pow(from_level, 1.5))


## Experience for doing a profession's work.
func practice(id: String, amount: float) -> void:
	if not id in chosen() or amount <= 0.0 or level(id) >= max_level(id):
		return
	if id in sides and not sides_open():
		return
	xp[id] = float(xp.get(id, 0.0)) + amount
	var gained := false
	while level(id) < max_level(id) and float(xp[id]) >= xp_required(level(id)):
		xp[id] = float(xp[id]) - xp_required(level(id))
		levels[id] = level(id) + 1
		gained = true
	if level(id) >= max_level(id):
		xp[id] = 0.0
	if gained:
		_apply()
		var learned := ""
		for perk: Dictionary in PERKS.get(id, []):
			if int(perk["level"]) == level(id):
				learned = "New perk: %s. %s" % [perk["name"], perk["text"]]
		Events.announcement.emit("%s %d" % [str(LIST[id]["name"]).to_upper(), level(id)], learned if learned != "" else "Your profession grows" if level(id) < max_level(id) else "Mastered")
		Audio.play("level_up", -6.0)
	changed.emit()


## How much the chosen professions add to one kind of bonus ("potency",
## "sell", "loot"...): each one's per-level value times its level.
func bonus(key: String) -> float:
	var total := 0.0
	for id: String in chosen():
		total += float(LIST[id].get(key, 0.0)) * level(id) * PER_LEVEL
		for perk: Dictionary in perks_of(id):
			total += float(perk.get(key, 0.0))
	return total


## The perks a profession has learned (by its level).
func perks_of(id: String) -> Array:
	return (PERKS.get(id, []) as Array).filter(func(perk: Dictionary) -> bool: return level(id) >= int(perk["level"]))


## Gathering or crafting a skill: how much faster, and the extra chance of
## a double, from the professions that practise it.
func skill_bonus(skill: String, key: String) -> float:
	var total := 0.0
	for id: String in chosen():
		if skill in LIST[id].get("skills", []):
			total += float(LIST[id].get(key, 0.0)) * level(id) * PER_LEVEL
			for perk: Dictionary in perks_of(id):
				total += float(perk.get(key, 0.0))
	return total


## Skills a profession practises are learned faster: 4% a level.
func skill_learning(skill: String) -> float:
	var total := 0.0
	for id: String in chosen():
		if skill in LIST[id].get("skills", []):
			total += 0.02 * level(id)
	return total


## Every level's stat modifiers, added together, into the character's stats.
func _apply() -> void:
	if _player == null or _player.stats == null:
		return
	var mods := {}
	for id: String in chosen():
		var per: Dictionary = LIST[id].get("mods", {})
		for stat: String in per:
			if not mods.has(stat):
				mods[stat] = {}
			for kind: String in per[stat]:
				mods[stat][kind] = float(mods[stat].get(kind, 0.0)) + float(per[stat][kind]) * level(id) * PER_LEVEL
		for perk: Dictionary in perks_of(id):
			var adds: Dictionary = perk.get("mods", {})
			for stat: String in adds:
				if not mods.has(stat):
					mods[stat] = {}
				for kind: String in adds[stat]:
					mods[stat][kind] = float(mods[stat].get(kind, 0.0)) + float(adds[stat][kind])
	_player.stats.set_modifiers("professions", mods)


func _on_kill(info: Dictionary) -> void:
	var data: Dictionary = EnemyDB.ENEMIES.get(str(info.get("id", "")), {})
	var amount := float(info.get("xp", 5)) * 1.5
	if data.has("wild"):
		practice("hunter", amount)
	else:
		practice("guard", amount)


# --- work orders

## A new day: each profession followed offers one work order.
func new_orders(day: int) -> void:
	if day == orders_day or not has_chosen():
		return
	orders_day = day
	orders.clear()
	var random := RandomNumberGenerator.new()
	random.seed = hash([day, main])
	for id: String in chosen():
		if id in sides and not sides_open():
			continue
		var pool: Array = ORDERS.get(id, [])
		if pool.is_empty():
			continue
		var pick: Array = pool[random.randi() % pool.size()]
		var grow := 1.0 + level(id) / 30.0
		var count := roundi(random.randi_range(int(pick[1]), int(pick[2])) * grow)
		orders.append({"trade": id, "item": pick[0], "count": count,
			"xp": roundf(xp_required(maxi(level(id), 1)) * 0.5), "gold": 40 + 15 * level(id), "done": false})
	changed.emit()
	SaveGame.request_save()


## Whether this player could hand an order in now.
func can_fill(index: int) -> bool:
	if index < 0 or index >= orders.size() or bool(orders[index]["done"]) or _player == null:
		return false
	var order: Dictionary = orders[index]
	if order["item"] == "gold":
		return _player.inventory.gold >= int(order["count"])
	return _player.inventory.count_of(order["item"]) >= int(order["count"])


func first_order(id: String) -> bool:
	return not first_orders.has(id)


func order_xp(order: Dictionary) -> float:
	var ordinary := float(order["xp"])
	var id: String = order["trade"]
	if not first_order(id):
		return ordinary
	var early_levels := -float(xp.get(id, 0.0))
	for from_level in range(maxi(level(id), 1), 4):
		early_levels += xp_required(from_level)
	return maxf(ordinary * 2.0, early_levels)


## Hands an order in: the goods go, experience and gold come.
func fill(index: int) -> bool:
	if not can_fill(index):
		return false
	var order: Dictionary = orders[index]
	if order["item"] == "gold":
		_player.inventory.add_gold(-int(order["count"]))
	elif not _player.inventory.take(order["item"], int(order["count"])):
		return false
	var first := first_order(order["trade"])
	var paid_xp := order_xp(order)
	first_orders[order["trade"]] = true
	order["done"] = true
	if order["item"] != "gold":
		_player.inventory.add_gold(int(order["gold"]))
	practice(order["trade"], paid_xp)
	_player.inventory.changed.emit()
	Events.codex_event.emit("work_orders", 1)
	Events.announcement.emit("FIRST WORK ORDER DONE" if first else "WORK ORDER DONE", "+%d %s XP%s" % [int(paid_xp), LIST[order["trade"]]["name"], ("  ·  +%d gold" % int(order["gold"])) if order["item"] != "gold" else ""])
	changed.emit()
	SaveGame.request_save()
	return true


func save_data() -> Dictionary:
	return {"main": main, "sides": sides.duplicate(), "levels": levels.duplicate(), "xp": xp.duplicate(), "orders": orders.duplicate(true), "orders_day": orders_day, "first_orders": first_orders.duplicate()}


func load_data(data: Dictionary) -> void:
	main = str(data.get("main", ""))
	sides.clear()
	for id: Variant in data.get("sides", []):
		sides.append(str(id))
	levels = (data.get("levels", {}) as Dictionary).duplicate()
	xp = (data.get("xp", {}) as Dictionary).duplicate()
	orders = (data.get("orders", []) as Array).duplicate(true) if data.get("orders") is Array else []
	orders_day = int(data.get("orders_day", -1))
	first_orders = data.get("first_orders", {}).duplicate()
	if not data.has("first_orders"):
		for order: Dictionary in orders:
			if order.get("done", false):
				first_orders[order["trade"]] = true
	_apply()
	changed.emit()


## A profession's picture (an item of its work).
static func icon(id: String) -> Texture2D:
	return Item.create(str(LIST[id]["icon"])).icon()
