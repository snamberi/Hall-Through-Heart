class_name Buffs
extends Node
## Temporary effects on the player. Each buff feeds stat modifiers into
## CharacterStats for as long as it lasts.

signal changed

## buff id -> {"name": String, "time": seconds left, "total": seconds,
## "icon": Texture2D or null, "kind": "meal", "drink", "treat", "potion"...}
var active: Dictionary = {}

var _stats: CharacterStats


func setup(stats: CharacterStats) -> void:
	_stats = stats


## Round effect icons (tools/generate_ability_icons.py), in sheet order.
const EFFECT_SHEET: Texture2D = preload("res://assets/icons/effects.png")
const EFFECT_ICONS: Array[String] = ["buff", "torchlight", "heart_racing", "heart_steady", "bloodthirst", "blessing", "henge",
	"perfect_dodge", "chill", "burn", "poison", "bleed", "well_fed", "debuff",
	"tidestride", "bulwark", "fortune", "night_veil",
	"bond_hearth", "bond_full_table", "bond_pilgrim", "bond_kin", "bond_worthy_steel", "bond_torch_dark",
	"bond_telling", "bond_friend", "bond_goblin_wisdom", "bond_kit_complete", "bond_heart_in_tune",
	"bond_momentum", "bond_storm_sorcery"]
static var _effect_textures: Dictionary = {}


## The picture for a buff: its own effect icon, the ability's icon for an
## ability's buff, or a plain up (or down, if it only hurts) arrow.
static func icon_for(id: String, display_name: String = "", modifiers: Dictionary = {}) -> Texture2D:
	var key := id
	if id == "heart":
		key = "heart_racing" if display_name.contains("Racing") else "heart_steady"
	if not key in EFFECT_ICONS:
		if AbilityDB.ABILITIES.has(id):
			return AbilityDB.icon(id)
		key = "debuff" if _only_hurts(modifiers) else "buff"
	if not _effect_textures.has(key):
		var atlas := AtlasTexture.new()
		atlas.atlas = EFFECT_SHEET
		atlas.region = Rect2(EFFECT_ICONS.find(key) * 24, 0, 24, 24)
		_effect_textures[key] = atlas
	return _effect_textures[key]


static func _only_hurts(modifiers: Dictionary) -> bool:
	if modifiers.is_empty():
		return false
	for stat: String in modifiers:
		for kind: String in modifiers[stat]:
			if float(modifiers[stat][kind]) > 0.0:
				return false
	return true


## Starts a buff, or restarts its timer if it is already running.
## `modifiers` maps stat id -> {"flat": float, "percent": float}. With no
## icon given, one is found for it (see icon_for).
func add(id: String, display_name: String, duration: float, modifiers: Dictionary, icon: Texture2D = null, kind: String = "") -> void:
	if icon == null:
		icon = icon_for(id, display_name, modifiers)
	active[id] = {"name": display_name, "time": duration, "total": duration, "icon": icon, "kind": kind, "mods": modifiers}
	_stats.set_modifiers("buff:" + id, modifiers)
	changed.emit()


func has(id: String) -> bool:
	return active.has(id)


## A bond (see Bonds): lasts as long as what wakes it holds, says why.
func bind(id: String, display_name: String, modifiers: Dictionary, why: String, icon: Texture2D = null, short: String = "") -> void:
	if active.has(id) and active[id].get("mods", {}) == modifiers:
		return
	add(id, display_name, 1.0, modifiers, icon, "bond")
	active[id]["lasting"] = true
	active[id]["why"] = why
	active[id]["short"] = short if short != "" else display_name.get_slice(" ", 0)


func remove(id: String) -> void:
	if active.erase(id):
		_stats.clear_modifiers("buff:" + id)
		changed.emit()


func clear_all() -> void:
	for id: String in active.keys():
		_stats.clear_modifiers("buff:" + id)
	active.clear()
	changed.emit()


func _physics_process(delta: float) -> void:
	for id: String in active.keys():
		if active[id].get("lasting", false):
			continue
		active[id]["time"] -= delta
		if active[id]["time"] <= 0.0:
			active.erase(id)
			_stats.clear_modifiers("buff:" + id)
			changed.emit()


## Buffs that are not kept in the save: the ones their own system puts back
## (hunger's marks, a lit torch, the heartbeat) and the dev panel's.
const NOT_SAVED: Array[String] = ["hungry", "peckish", "torchlight", "heart", "dev_speed"]


## The timed buffs running now, to be put back when the game is loaded
## (Well Rested, Comfort, Sated, Warmed, food and potion buffs...). Bonds and
## other lasting marks are worked out again by what wakes them.
func save_data() -> Dictionary:
	var kept: Array = []
	for id: String in active:
		var buff: Dictionary = active[id]
		if buff.get("lasting", false) or id in NOT_SAVED or float(buff.get("time", 0.0)) <= 0.5:
			continue
		var entry := {"id": id, "name": str(buff.get("name", id)), "time": float(buff["time"]), "total": float(buff.get("total", buff["time"])),
			"kind": str(buff.get("kind", "")), "mods": buff.get("mods", {})}
		for extra: String in ["item", "item_name", "icon_item"]:
			if buff.has(extra):
				entry[extra] = buff[extra]
		kept.append(entry)
	return {"active": kept}


func load_data(data: Dictionary) -> void:
	var kept: Variant = data.get("active", [])
	if not kept is Array:
		return
	for entry: Variant in kept:
		if not entry is Dictionary:
			continue
		var id := str(entry.get("id", ""))
		var left := float(entry.get("time", 0.0))
		if id == "" or id in NOT_SAVED or left <= 0.0:
			continue
		var mods: Dictionary = entry.get("mods", {}) if entry.get("mods") is Dictionary else {}
		var icon: Texture2D = null
		var icon_item := str(entry.get("icon_item", entry.get("item", "")))
		if icon_item != "" and ItemDB.ITEMS.has(icon_item):
			icon = Item.create(icon_item).icon()
		add(id, str(entry.get("name", id)), left, mods, icon, str(entry.get("kind", "")))
		active[id]["total"] = maxf(float(entry.get("total", left)), left)
		for extra: String in ["item", "item_name", "icon_item"]:
			if entry.has(extra):
				active[id][extra] = entry[extra]

