class_name BossRewards
extends RefCounted
## Character history for boss drops and unclaimed first-clear weapons.

const WEAPONS := ["sword", "bow", "staff"]

var collected: Dictionary = {}
var duplicates: Dictionary = {}
var first_clears: Dictionary = {}
var pending: Dictionary = {}


func remember_piece(item: Item) -> void:
	if item.set_id == "":
		return
	var pieces: Dictionary = collected.get_or_add(item.set_id, {})
	pieces[item.id] = true


func roll_set_piece(player: Player, boss_id: String, level: int, set_id: String) -> Item:
	# Seed old characters' collections with what they already wear and carry.
	for item: Item in player.equipment.counted() + player.inventory.items:
		if item:
			remember_piece(item)
	var known: Dictionary = collected.get(set_id, {})
	var streak := int(duplicates.get(boss_id, 0))
	var unseen: Array = (ItemDB.ITEM_SETS[set_id]["pieces"] as Array).filter(func(id: String) -> bool: return not known.has(id))
	var preferred := str(unseen.pick_random()) if streak >= 3 and not unseen.is_empty() else ""
	var piece := LootGenerator.make_set_piece(level, set_id, preferred)
	duplicates[boss_id] = mini(streak + 1, 3) if known.has(piece.id) else 0
	SaveGame.request_save()
	return piece


func reserve_first_weapon(boss_id: String, level: int, rarity: int) -> bool:
	if not BossDB.BOSSES.has(boss_id) or first_clears.has(boss_id):
		return false
	var options: Array = []
	for base: String in WEAPONS:
		options.append(LootGenerator.make_equipment(level, rarity, base).to_dict())
	pending[boss_id] = options
	first_clears[boss_id] = true
	SaveGame.request_save()
	Events.pickup_noted.emit("First-clear weapon choice (Inventory)", 1, UITheme.GOLD)
	return true


func claim_weapon(inventory: Inventory, boss_id: String, index: int) -> bool:
	var choices: Array = pending.get(boss_id, [])
	if index < 0 or index >= choices.size():
		return false
	var item := Item.from_dict(choices[index])
	if item == null or not inventory.add(item):
		return false
	pending.erase(boss_id)
	SaveGame.request_save()
	return true


func save_data() -> Dictionary:
	return {"sets": collected.duplicate(true), "duplicates": duplicates.duplicate(),
		"first_clears": first_clears.duplicate(), "pending": pending.duplicate(true)}


func load_data(data: Dictionary) -> void:
	collected = data.get("sets", {}).duplicate(true)
	duplicates = data.get("duplicates", {}).duplicate()
	first_clears = data.get("first_clears", {}).duplicate()
	pending = data.get("pending", {}).duplicate(true)
