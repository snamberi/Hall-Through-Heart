class_name Crafting
extends RefCounted
## Making things: recipes, and the three things done to existing equipment
## (upgrading, enchanting, salvaging). Every function returns "" on success
## or the reason it could not be done.

## Upgrading and enchanting ask for the skill level of the gear's tier, but
## never more than this, so the old gates stay where they were when skills
## went past 100.
const GATE_CAP := Professions.MASTERY_START

const ENCHANT_SLOTS: Array[String] = ["main_hand", "off_hand", "helmet", "chest", "legs", "boots", "necklace", "ring", "artifact"]


## What a recipe takes from this player: a third less wood with the
## Woodwright's Apron grown into Thrift of Wood.
static func inputs_for(player: Player, recipe: Dictionary) -> Dictionary:
	var inputs: Dictionary = recipe["inputs"]
	if player == null or player.trinkets == null or not player.trinkets.has_power("thrift_of_wood"):
		return inputs
	var out := {}
	for item_id: String in inputs:
		var amount: int = inputs[item_id]
		out[item_id] = maxi(ceili(amount * 2.0 / 3.0), 1) if item_id.ends_with("_wood") else amount
	return out


## Why a recipe cannot be made right now, or "".
static func blocked_reason(player: Player, recipe: Dictionary) -> String:
	if not MilestoneRewards.recipe_open(player, recipe):
		return "A milestone reward: opens at level %d." % int(recipe["milestone"])
	if recipe.has("power") and (player.trinkets == null or not player.trinkets.has_power(str(recipe["power"]))):
		return "Only a trinket's %s teaches this." % ("Deep Lore" if recipe["power"] == "deep_lore" else "Masterwork")
	var gate := trade_gate(player, recipe)
	if gate != "":
		return gate
	if not recipe["id"] in RecipeDB.NO_TABLE and not player.near_crafting_table() and not _needs_no_table(player, recipe):
		return "Stand next to a crafting table."
	if player.professions.level(recipe["profession"]) < recipe["level"]:
		return "Requires %s %d." % [Professions.NAMES[recipe["profession"]], recipe["level"]]
	# A legendary cannot be made before legendaries are found at all.
	if ItemDB.ITEMS.get(str(recipe.get("equipment", "")), {}).has("unique") and not Unlocks.is_open(player, "legendaries"):
		return "Opens with Legendary hunts (level %d)." % Unlocks.level_of("legendaries")
	# The bag, the satchel and the player's own chests nearby all count.
	var inputs := inputs_for(player, recipe)
	for item_id: String in inputs:
		var missing := int(inputs[item_id]) - Stash.available(player, item_id)
		if missing > 0:
			return "Need %d more %s." % [missing, ItemDB.ITEMS[item_id]["name"]]
	if player.inventory.free_slots() <= 0:
		return "Inventory is full."
	return ""


## A master's craft is for those who follow that profession that far; a
## joint craft asks a second skill too ("also"); some crafts need a
## workshop at home ("workshop", see Workshops). Why this player can't
## make it, or "".
static func trade_gate(player: Player, recipe: Dictionary) -> String:
	if recipe.has("trade"):
		var trade_id := str(recipe["trade"])
		var trade_level := int(recipe.get("trade_level", 50))
		if player.trades == null or not trade_id in player.trades.chosen() or player.trades.level(trade_id) < trade_level:
			var trade_name: String = str(player.trades.LIST[trade_id]["name"]) if player.trades else trade_id.capitalize()
			return "A master craft: only a %s of level %d can make this." % [trade_name, trade_level]
	var also: Dictionary = recipe.get("also", {})
	for skill: String in also:
		if player.professions.level(skill) < int(also[skill]):
			return "A joint craft: it also needs %s %d." % [Professions.NAMES[skill], int(also[skill])]
	return Workshops.recipe_gate(player, recipe)


## The skills a joint craft asks, in words ("" for none): "Enchanting 160".
static func also_text(recipe: Dictionary) -> String:
	var parts: Array[String] = []
	var also: Dictionary = recipe.get("also", {})
	for skill: String in also:
		parts.append("%s %d" % [Professions.NAMES[skill], int(also[skill])])
	return " + ".join(parts)


## Everything past the skill level a recipe asks, in words, for the crafting
## screens: a second skill, a workshop. "" for none.
static func extra_needs(recipe: Dictionary) -> String:
	var parts: Array[String] = []
	if recipe.has("also"):
		parts.append("also " + also_text(recipe))
	if recipe.has("workshop"):
		parts.append(Workshops.name_of(str(recipe["workshop"]), int(recipe.get("workshop_level", 1))))
	return ", ".join(parts)


## A joint craft comes out finer for someone who follows the trades behind
## its skills: 5% for each chosen profession that works one of them.
const JOINT_TRADE_BONUS := 0.05


static func joint_bonus(player: Player, recipe: Dictionary) -> float:
	if not recipe.has("also") or player.trades == null:
		return 0.0
	var skills: Array = [recipe["profession"]]
	skills.append_array((recipe["also"] as Dictionary).keys())
	var bonus := 0.0
	for trade_id: String in player.trades.chosen():
		for skill: Variant in player.trades.LIST.get(trade_id, {}).get("skills", []):
			if skill in skills:
				bonus += JOINT_TRADE_BONUS
				break
	return bonus


## Field Workshop crafts anything away from a table; Camp Cook cooks.
static func _needs_no_table(player: Player, recipe: Dictionary) -> bool:
	if player.trades == null:
		return false
	if player.trades.has_power("field_workshop"):
		return true
	return recipe["profession"] == "cooking" and player.trades.has_power("camp_cook")


## How likely a cook of this level makes a spare serving: 0.6% a level to
## 100, less for each level past it.
static func extra_serving_chance(cooking_level: int) -> float:
	return clampf(Professions.effective(cooking_level) * 0.006, 0.0, 0.75)


## The recipe made last, for the craft-again key.
static var last_recipe := ""


static func craft(player: Player, recipe: Dictionary) -> String:
	var reason := blocked_reason(player, recipe)
	if reason != "":
		return reason
	last_recipe = str(recipe.get("id", ""))
	# Gear takes the finest materials in the bag; everything else the plainest.
	var forging := recipe.has("equipment")
	var rarity_sum := 0.0
	var units := 0
	var inputs := inputs_for(player, recipe)
	for item_id: String in inputs:
		var amount: int = inputs[item_id]
		rarity_sum += Stash.take_anywhere(player, item_id, amount, forging) * amount
		units += amount
	var material_rarity := rarity_sum / maxf(units, 1.0)
	var skill := player.professions.level(recipe["profession"])
	var made: Item
	if forging:
		# Gear comes out at the smith's own level. The metal sets how strong
		# it is (copper is weak, heartstone mighty) and finer materials make
		# it stronger still and likelier to be rare.
		# Past level 100 each level of the skill counts for less.
		var craft_skill := Professions.effective(skill)
		var sure: bool = player.trades != null and player.trades.has_power("sure_hammer")
		var rarity := LootGenerator.roll_rarity(player.stats.get_stat("magic_find"), craft_skill / 20.0 + material_rarity * 1.5 + (1.0 if sure else 0.0))
		made = LootGenerator.make_equipment(player.leveling.level, rarity, recipe["equipment"], craft_skill / 100.0)
		if ItemDB.ITEMS[recipe["equipment"]].get("tiered", false):
			made.forged_tier = recipe["item_level"]
		var def: Dictionary = ItemDB.ITEMS[recipe["equipment"]]
		made.quality = metal_quality(recipe["item_level"], def.get("tiered", false), def.get("mythic", false))
		if not def.get("mythic", false):
			made.quality *= 1.0 + MATERIAL_RARITY_BONUS * material_rarity
		else:
			Events.announcement.emit("THE %s IS FORGED" % str(def["name"]).to_upper(), "Nine bosses' worth of power in one blade")
		# A Masterwork recipe makes finer gear than the common one.
		made.quality *= 1.0 + float(recipe.get("quality_bonus", 0.0))
		# A forge at home, and the trades behind a joint craft, make it finer.
		made.quality *= 1.0 + Workshops.level(player, "forge") * Workshops.FORGE_STRENGTH + joint_bonus(player, recipe)
		if sure:
			made.quality *= 1.1
		# A master smith's own work carries their name.
		if recipe.get("signed", false):
			made.maker = player.hero_name if player.hero_name != "" else "a master smith"
			Events.announcement.emit("SIGNED BY YOUR HAND", made.display_name())
	else:
		made = Item.create(recipe["item"], recipe["count"])
		# A practised cook stretches a pot further: a chance of a spare serving.
		if recipe["profession"] == "cooking" and randf() < extra_serving_chance(skill):
			made.count += recipe["count"]
			DamageNumber.spawn_text(player.get_parent(), player.global_position + Vector2(0, -56), "An extra serving!", UITheme.GOOD, 13)
		elif recipe["profession"] == "building" and player.trades and player.trades.has_power("measure_twice") and randf() < 1.0 / 6.0:
			made.count += recipe["count"]
			DamageNumber.spawn_text(player.get_parent(), player.global_position + Vector2(0, -56), "Measure twice: twice as much!", UITheme.GOOD, 13)
		elif recipe["profession"] == "alchemy" and randf() < Workshops.level(player, "lab") * Workshops.LAB_EXTRA:
			made.count += recipe["count"]
			DamageNumber.spawn_text(player.get_parent(), player.global_position + Vector2(0, -56), "The laboratory brews a little extra!", UITheme.GOOD, 13)
	player.inventory.add(made)
	player.remember_recipe_source(made.id, "Recipe · " + RecipeDB.display_name(recipe))
	player.professions.add_xp(recipe["profession"], recipe["xp"])
	# A joint craft teaches its second skill too, half as much.
	var also: Dictionary = recipe.get("also", {})
	for second_skill: String in also:
		player.professions.add_xp(second_skill, recipe["xp"] * 0.5)
	Events.item_crafted.emit(recipe["id"])
	return ""


## How strong forged gear is by its metal's tier (by the tier's first level).
const METAL_QUALITY := {1: 0.7, 10: 0.8, 20: 0.9, 30: 1.0, 40: 1.1, 50: 1.2, 65: 1.35, 80: 1.5, 100: 1.7}
## Extra strength for each step of rarity in the materials used.
const MATERIAL_RARITY_BONUS := 0.06


static func metal_quality(item_level: int, tiered: bool, mythic: bool = false) -> float:
	if mythic:
		# Above the finest heartstone, without running away with the game.
		return 1.25
	if not tiered:
		# Special gear (heart arms and the like) is a fine metal of its own.
		return 1.15
	return float(METAL_QUALITY.get(ItemDB.tier_start(item_level), 1.0))


## How fine a recipe's materials are: their average rarity (0 = common).
static func material_quality(recipe: Dictionary) -> float:
	var total := 0.0
	var count := 0
	for item_id: String in recipe["inputs"]:
		var amount: int = recipe["inputs"][item_id]
		total += float(ItemDB.ITEMS[item_id].get("material_rarity", 0)) * amount
		count += amount
	return total / maxf(count, 1.0)


# --- how much gear work takes at each level

## How many times the usual materials and gold work on gear of this level
## takes (Leveling.BANDS: three times as much in the 301-600 grind).
static func materials_scale(item_level: int) -> float:
	return Leveling.pace(item_level, Leveling.Pace.MATERIALS)


## A material count for gear of this level, never less than one.
static func scaled_count(amount: int, item_level: int) -> int:
	return maxi(ceili(amount * materials_scale(item_level) - 0.001), 1)


## A gold price for gear of this level.
static func scaled_gold(amount: int, item_level: int) -> int:
	return roundi(amount * materials_scale(item_level))


# --- upgrading (blacksmithing)

## {"ingot": id, "ingots": n, "gold": n, "level": smithing level needed}.
static func upgrade_cost(item: Item) -> Dictionary:
	var tier := ItemDB.tier_start(item.tier_level())
	return {
		"ingot": ItemDB.tier_ingot(item.level),
		"ingots": scaled_count(item.upgrade + 1, item.level),
		"gold": scaled_gold(20 * item.level * (item.upgrade + 1), item.level),
		"level": mini(tier, GATE_CAP),
	}


static func upgrade(player: Player, item: Item) -> String:
	if not item.is_equipment() or not item.is_upgradable():
		return "This cannot be upgraded."
	if item.upgrade >= ItemDB.MAX_UPGRADE:
		return "Already fully upgraded."
	var cost := upgrade_cost(item)
	if player.professions.level("blacksmithing") < cost["level"]:
		return "Requires Blacksmithing %d." % cost["level"]
	if player.inventory.gold < cost["gold"]:
		return "Costs %d gold." % cost["gold"]
	if not player.inventory.take(cost["ingot"], cost["ingots"]):
		return "Needs %d %s." % [cost["ingots"], ItemDB.ITEMS[cost["ingot"]]["name"]]
	player.inventory.add_gold(-cost["gold"])
	item.upgrade_metals = _upgrade_metals(item)
	# Thrifty Forge: now and then the ingots come back.
	if player.trades and player.trades.has_power("thrifty_forge") and randf() < 0.25:
		player.inventory.add(Item.create(cost["ingot"], cost["ingots"]))
		DamageNumber.spawn_text(player.get_parent(), player.global_position + Vector2(0, -56), "Thrifty forge: ingots kept", UITheme.GOOD, 13)
	else:
		item.upgrade_metals[cost["ingot"]] = int(item.upgrade_metals.get(cost["ingot"], 0)) + int(cost["ingots"])
	item.upgrade += 1
	player.professions.add_xp("blacksmithing", 15.0 + item.level * 2.0)
	_item_changed(player)
	return ""


# --- levelling gear with gold

## Gold to raise an item one level: about two fifths of what it is worth
## (more in the bands that ask for more materials).
static func level_up_cost(item: Item) -> int:
	return maxi(10, scaled_gold(roundi(item.value() * 0.4), item.level + 1))


## Ingots raising an item one level also takes: one of its metal for every
## level inside the 301-600 grind, none elsewhere.
static func level_up_ingots(item: Item) -> int:
	return 1 if Leveling.band_of(item.level + 1) == Leveling.GRIND_BAND else 0


## Why the item can't be raised a level, or "".
static func level_up_problem(player: Player, item: Item) -> String:
	if not item.is_equipment() or not item.is_upgradable():
		return "Only weapons and armour can be raised a level."
	if item.is_unique() or item.set_id != "":
		return "Uniques and set pieces keep the level they were found at."
	if item.level >= player.leveling.level:
		return "It can't be raised above your own level (%d)." % player.leveling.level
	if player.inventory.gold < level_up_cost(item):
		return "Costs %d gold." % level_up_cost(item)
	var ingots := level_up_ingots(item)
	if ingots > 0 and player.inventory.count_of(ItemDB.tier_ingot(item.level)) < ingots:
		return "Needs %d %s." % [ingots, ItemDB.ITEMS[ItemDB.tier_ingot(item.level)]["name"]]
	return ""


## Raises an item one level for gold: its damage or armour, its own bonuses
## and its random bonuses all grow as if it had been found a level higher.
static func level_up(player: Player, item: Item) -> String:
	var problem := level_up_problem(player, item)
	if problem != "":
		return problem
	var cost := level_up_cost(item)
	var ingots := level_up_ingots(item)
	var ingot := ItemDB.tier_ingot(item.level)
	item.level += 1
	# Don't leave the player wearing something they can no longer use.
	if player.equipment.slot_of(item) != "":
		var refused := player.equipment.cannot_equip_reason(item)
		if refused != "":
			item.level -= 1
			return "A level higher it would need more: " + refused.to_lower()
	player.inventory.add_gold(-cost)
	if ingots > 0:
		player.inventory.take(ingot, ingots)
	for mod: Dictionary in item.mods:
		var affix := _affix_for(mod)
		if affix.is_empty():
			continue
		var before: float = affix["base"] + affix["per_level"] * (item.level - 1)
		var after: float = affix["base"] + affix["per_level"] * item.level
		if before > 0.0:
			var value: float = mod["value"] * after / before
			mod["value"] = maxf(roundf(value), mod["value"]) if mod["kind"] == "flat" and affix["base"] >= 1.0 else snappedf(value, 0.001)
	Audio.play("level_up", -10.0, 0.1)
	_item_changed(player)
	return ""


static func _affix_for(mod: Dictionary) -> Dictionary:
	for affix: Dictionary in ItemDB.AFFIXES:
		if affix["stat"] == mod["stat"] and affix["kind"] == mod["kind"]:
			return affix
	return {}


# --- enchanting

## {"dust": n, "essence": n, "level": enchanting level needed}.
static func enchant_cost(item: Item) -> Dictionary:
	return {"dust": scaled_count(2 + item.rarity, item.level), "essence": scaled_count(1, item.level), "level": mini(ItemDB.tier_start(item.level), GATE_CAP)}


## Puts a random enchantment on an item, replacing any it already has.
static func enchant(player: Player, item: Item) -> String:
	if not item.is_equipment():
		return "This cannot be enchanted."
	var cost := enchant_cost(item)
	if player.professions.level("enchanting") < cost["level"]:
		return "Requires Enchanting %d." % cost["level"]
	if player.inventory.count_of("enchanted_dust") < cost["dust"] or player.inventory.count_of("essence") < cost["essence"]:
		return "Needs %d Enchanted Dust and %d Essence." % [cost["dust"], cost["essence"]]
	player.inventory.take("enchanted_dust", cost["dust"])
	player.inventory.take("essence", cost["essence"])
	var pool: Array[Dictionary] = []
	for affix in ItemDB.AFFIXES:
		if not affix.has("slots") or item.slot() in affix["slots"]:
			pool.append(affix)
	var affix: Dictionary = pool.pick_random()
	# Skill narrows the roll toward the top of the range.
	# 1.0 at level 100; a grandmaster's rolls bunch near the top.
	var skill := Professions.mastery_scale(player.professions.level("enchanting"))
	var value: float = (affix["base"] + affix["per_level"] * item.level) * randf_range(minf(0.7 + 0.3 * skill, 1.15), 1.2)
	value = maxf(roundf(value), 1.0) if affix["kind"] == "flat" and affix["base"] >= 1.0 else snappedf(value, 0.001)
	item.enchant = {"stat": affix["stat"], "kind": affix["kind"], "value": value}
	player.professions.add_xp("enchanting", 20.0 + item.level * 2.0)
	_item_changed(player)
	Events.codex_event.emit("enchants", 1)
	return ""


# --- salvaging

static func _upgrade_metals(item: Item) -> Dictionary:
	if not item.upgrade_metals.is_empty() or item.upgrade <= 0:
		return item.upgrade_metals.duplicate()
	# Old pieces have a rank but no receipt. Use the metal of their saved level.
	var rank_count := mini(item.upgrade, ItemDB.MAX_UPGRADE)
	@warning_ignore("integer_division")
	return {ItemDB.tier_ingot(item.level): rank_count * (rank_count + 1) / 2}


static func next_tier_comparison(item: Item) -> String:
	if not item.definition().get("tiered", false):
		return ""
	var next_level := 0
	var current_tier := ItemDB.tier_start(item.tier_level())
	for tier: Array in ItemDB.TIERS:
		if int(tier[0]) > current_tier:
			next_level = int(tier[0])
	if next_level == 0:
		return ""
	var upgrade_preview := Item.from_dict(item.to_dict())
	upgrade_preview.upgrade += 1
	var replacement := Item.create(item.id)
	replacement.level = maxi(item.level, next_level) if item.forged_tier > 0 else next_level
	replacement.rarity = item.rarity
	if item.forged_tier > 0:
		replacement.forged_tier = next_level
		replacement.quality = metal_quality(next_level, true)
	var stat := "damage" if item.definition().has("damage") else "armor"
	return "After upgrade: %d %s · %s Lv %d: %d" % [int(upgrade_preview.base_power(stat)), stat,
		ItemDB.tier_name(next_level), replacement.level, int(replacement.base_power(stat))]


## What breaking an item down gives: {item id: count}.
static func salvage_yield(player: Player, item: Item) -> Dictionary:
	var result := {}
	if item.definition().get("tiered", false):
		var ingots := 2 if item.definition().get("two_handed", false) or item.slot() == "chest" else 1
		# Skilled salvagers recover more metal.
		if player.professions.level("salvaging") >= 50:
			ingots += 1
		# A Scrapper now and then saves one more.
		if player.trades and player.trades.has_power("scrapper") and randf() < 0.25:
			ingots += 1
		result[ItemDB.tier_ingot(item.level)] = ingots
	var invested := _upgrade_metals(item)
	for ingot: String in invested:
		@warning_ignore("integer_division")
		var recovered := int(invested[ingot]) / 3
		if recovered > 0:
			result[ingot] = int(result.get(ingot, 0)) + recovered
	if item.rarity > 0 or not item.definition().get("tiered", false):
		result["enchanted_dust"] = maxi(item.rarity, 1)
		# Masters of salvaging get more dust from every piece.
		var salvaging := player.professions.level("salvaging")
		result["enchanted_dust"] += (1 if salvaging >= 150 else 0) + (1 if salvaging >= 250 else 0)
		if player.trades and player.trades.has_power("scrapper"):
			result["enchanted_dust"] += 1
	# A grandmaster of salvaging finds a little Essence in rare gear.
	if item.rarity >= 3 and player.professions.level("salvaging") >= 200:
		result["essence"] = 1
	return result


static func salvage(player: Player, item: Item) -> String:
	if not item.is_equipment() or not item in player.inventory.items:
		return "Only equipment in your bag can be salvaged."
	if item.locked:
		return "Unlock the item before salvaging."
	var gains := salvage_yield(player, item)
	player.inventory.remove(item)
	for item_id: String in gains:
		var material := Item.create(item_id, gains[item_id])
		if not player.inventory.add(material):
			player.get_parent().get_node("Loot").drop_item(material, player.global_position)
	player.professions.add_xp("salvaging", 8.0 + item.level * 1.5 + item.rarity * 6.0)
	Events.codex_event.emit("salvages", 1)
	return ""


static func _item_changed(player: Player) -> void:
	player.inventory.changed.emit()
	player.equipment.changed.emit()
	SaveGame.request_save()
