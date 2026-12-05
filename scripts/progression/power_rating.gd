class_name PowerRating
extends RefCounted
## How strong a character is, as one number: their level, the attribute
## points and talents they have placed, what they wear (its level, rarity,
## upgrades, sockets and enchantments), what that adds up to in a fight
## (damage, health, armour, critical hits), their weapon mastery, class
## rank and race evolution. Shown on the menu hub, in the clan pages and
## the power rankings, with a breakdown of where it comes from.


## {"total": int, "parts": [[name, points], ...]} for a player.
static func of(player: Node) -> Dictionary:
	var parts: Array = []
	if player == null:
		return {"total": 0, "parts": parts}
	var leveling: Leveling = player.get("leveling")
	parts.append(["Level", (leveling.level if leveling else 1) * 12])
	var attributes: Attributes = player.get("attributes")
	var placed := 0
	if attributes:
		for id: String in attributes.points:
			placed += int(attributes.points[id])
	parts.append(["Attributes", placed * 4])
	var talents: Node = player.get_node_or_null("Talents")
	parts.append(["Talents", (int(talents.spent_points()) if talents and talents.has_method("spent_points") else 0) * 10])
	parts.append(["Equipment", gear_points(player)])
	parts.append(["Combat", combat_points(player)])
	var mastery: WeaponMastery = player.get("mastery")
	var mastered := 0
	if mastery:
		var best: Array = mastery.levels.values()
		best.sort()
		best.reverse()
		for level: int in best.slice(0, 5):
			mastered += level
	parts.append(["Mastery", roundi(mastered * 0.6)])
	var ranks := int(player.get("class_level")) if player.get("class_level") != null else 0
	var evolution := int(player.get("evolution_stage")) if player.get("evolution_stage") != null else 0
	parts.append(["Class and race", ranks * 20 + evolution * 150])
	var points := 0
	for part: Array in parts:
		points += int(part[1])
	return {"total": points, "parts": parts}


static func total(player: Node) -> int:
	return int(of(player)["total"])


## Worn gear: each piece by its level and rarity, more for upgrades,
## sockets, set pieces and enchantments.
static func gear_points(player: Node) -> int:
	var equipment: Equipment = player.get("equipment")
	if equipment == null:
		return 0
	var points := 0.0
	for slot: String in equipment.equipped:
		var item: Item = equipment.equipped[slot]
		if item == null or not item.is_equipment():
			continue
		points += piece_points(item)
	return roundi(points)


## One piece of gear's share of a power rating.
static func piece_points(item: Item) -> float:
	if item == null or not item.is_equipment():
		return 0.0
	var piece := item.level * (1.0 + 0.35 * item.rarity) * (1.0 + 0.08 * item.upgrade)
	piece += item.sockets.size() * 15.0 + item.mods.size() * 10.0
	if item.set_id != "":
		piece += 25.0
	if not item.enchant.is_empty():
		piece += 30.0
	return piece


## What the character's numbers come to in a fight.
static func combat_points(player: Node) -> int:
	var stats: CharacterStats = player.get("stats")
	if stats == null:
		return 0
	var points := stats.get_stat("physical_damage") * 2.0 + stats.get_stat("max_health") * 0.4 + stats.get_stat("armor") * 1.5
	points += stats.get_stat("critical_chance") * 400.0
	return roundi(maxf(points, 0.0))


## A word for a rating, for the rankings: Fledgling .. Mythic.
static func grade(rating: int) -> String:
	for step: Array in [[50000, "Mythic"], [20000, "Legendary"], [8000, "Heroic"], [3000, "Veteran"], [1000, "Seasoned"], [300, "Blooded"]]:
		if rating >= int(step[0]):
			return step[1]
	return "Fledgling"
