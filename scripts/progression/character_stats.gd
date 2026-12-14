class_name CharacterStats
extends Node
## Works out every derived statistic from attributes, mastery, and modifiers.
##
## Equipment, talents, and buffs will feed in through set_modifiers(); each
## source adds flat amounts and percentages. Percentages from all sources are
## summed before multiplying, so bonuses never stack multiplicatively.

signal changed

## Statistics shown on the character screen, in order.
const DISPLAY: Array[Dictionary] = [
	{"id": "physical_damage", "name": "Physical damage", "format": "number"},
	{"id": "magic_power", "name": "Magic damage", "format": "percent"},
	{"id": "max_health", "name": "Maximum HP", "format": "number"},
	{"id": "health_regen", "name": "Health regeneration", "format": "per_second"},
	{"id": "max_stamina", "name": "Maximum stamina", "format": "number"},
	{"id": "max_mana", "name": "Maximum mana", "format": "number"},
	{"id": "critical_chance", "name": "Critical-hit chance", "format": "percent_fine"},
	{"id": "critical_damage", "name": "Critical damage", "format": "multiplier"},
	{"id": "attack_speed", "name": "Attack speed", "format": "percent_fine"},
	{"id": "move_speed", "name": "Movement speed", "format": "number"},
	{"id": "armor", "name": "Armor", "format": "number"},
	{"id": "elemental_resistance", "name": "Elemental resistance", "format": "percent"},
	{"id": "dodge_efficiency", "name": "Dodge efficiency", "format": "percent_fine"},
	{"id": "life_steal", "name": "Life steal", "format": "percent_fine"},
	{"id": "damage_taken", "name": "Damage taken", "format": "percent"},
	{"id": "magic_find", "name": "Magic find", "format": "bonus_percent"},
	{"id": "gold_find", "name": "Gold found", "format": "percent"},
	{"id": "mining_efficiency", "name": "Mining efficiency", "format": "percent"},
	{"id": "fire_damage", "name": "Fire damage", "format": "number", "hide_zero": true},
	{"id": "frost_damage", "name": "Frost damage", "format": "number", "hide_zero": true},
	{"id": "poison_damage", "name": "Poison damage", "format": "number", "hide_zero": true},
	{"id": "shadow_damage", "name": "Shadow damage", "format": "number", "hide_zero": true},
	{"id": "holy_damage", "name": "Holy damage", "format": "number", "hide_zero": true},
	{"id": "fire_resist", "name": "Fire resistance", "format": "percent", "hide_zero": true},
	{"id": "frost_resist", "name": "Frost resistance", "format": "percent", "hide_zero": true},
	{"id": "poison_resist", "name": "Poison resistance", "format": "percent", "hide_zero": true},
	{"id": "shadow_resist", "name": "Shadow resistance", "format": "percent", "hide_zero": true},
	{"id": "holy_resist", "name": "Holy resistance", "format": "percent", "hide_zero": true},
]

## Bare-handed damage; weapons add their own on top.
const BASE_PHYSICAL_DAMAGE := 6.0
const BASE_MAX_HEALTH := 100.0
const BASE_MAX_STAMINA := 100.0
const BASE_MAX_MANA := 50.0
const BASE_MOVE_SPEED := 200.0
const BASE_CRITICAL_CHANCE := 0.05
## No one crits more than half the time, whatever they stack.
const CRIT_CAP := 0.5
## From luck alone: a twentieth of a percent a point (+5% at 100 luck),
## up to a quarter, which takes 500 luck.
const LUCK_CRIT_PER_POINT := 0.0005
const LUCK_CRIT_MOST := 0.25
## Stats whose summed percent bonus softens past +100%: it can climb to
## +100% + SOFT_ROOM at most, half of that room used at SOFT_ROOM over.
const SOFT_CAPPED: Array[String] = ["physical_damage", "magic_power", "max_health", "armor", "fire_damage", "frost_damage",
	"poison_damage", "shadow_damage", "holy_damage", "lightning_damage"]
const SOFT_FROM := 1.0
const SOFT_ROOM := 1.5

## Weapon category whose mastery bonus applies to physical damage.
var weapon_type := "swords"
## The weapon whose own mastery adds damage now (see WeaponMastery).
var mastery_key := "unarmed"

var _attributes: Attributes
var _mastery: WeaponMastery
## source id -> stat id -> {"flat": float, "percent": float}
var _modifiers: Dictionary = {}
var _preview: Dictionary = {}


func setup(attributes: Attributes, mastery: WeaponMastery) -> void:
	_attributes = attributes
	_mastery = mastery
	attributes.changed.connect(changed.emit)
	mastery.changed.connect(changed.emit)


## Replaces everything one source (an item, a talent, a buff) contributes.
## `modifiers` maps stat id -> {"flat": float, "percent": float}.
func set_modifiers(source_id: String, modifiers: Dictionary) -> void:
	_modifiers[source_id] = modifiers
	changed.emit()


## Like set_modifiers, but without announcing a change (for use from inside
## handlers that will announce one themselves).
func set_modifiers_quietly(source_id: String, modifiers: Dictionary) -> void:
	_modifiers[source_id] = modifiers


## Names for where bonuses come from, by source id or its prefix.
const SOURCE_NAMES := {"equipment": "Gear", "talents": "Talents", "class": "Class", "class_tree": "Class path", "class_weapon": "Class weapon",
	"second_class": "Second class", "second_tree": "Second class path", "race": "Race", "race_hour": "Race (time of day)", "evolution": "Evolution", "relics": "Relics",
	"trinkets": "Trinkets", "pet": "Pet", "ego": "Ego", "echoes": "Echoes", "pact_job": "The Pact", "trophies": "Trophies",
	"monster_town": "Monster town", "rift": "Rift", "professions": "Professions", "saint_lull": "Saint Lull's house", "barding": "Mount's barding", "ability_crit": "Ability", "combo": "Hit streak", "clan": "Clan", "title": "Title", "heartline": "Heartline"}


## Everything that adds to one statistic: [[where it comes from, flat,
## percent], ...], biggest first. `names` gives buff ids their names.
func sources_of(id: String, names: Dictionary = {}) -> Array:
	var found: Array = []
	for source: String in _modifiers:
		var mods: Dictionary = _modifiers[source]
		if not mods.has(id):
			continue
		var flat := float(mods[id].get("flat", 0.0))
		var percent := float(mods[id].get("percent", 0.0))
		if absf(flat) < 0.0001 and absf(percent) < 0.0001:
			continue
		var source_name: String = SOURCE_NAMES.get(source, "")
		if source.begins_with("buff:"):
			var buff := source.substr(5)
			source_name = ("Bond: " if buff.begins_with("bond_") else "") + str(names.get(buff, buff.capitalize()))
		elif source_name == "":
			source_name = source.capitalize()
		found.append([source_name, flat, percent])
	found.sort_custom(func(a: Array, b: Array) -> bool: return absf(a[1]) + absf(a[2]) > absf(b[1]) + absf(b[2]))
	return found


func clear_modifiers(source_id: String) -> void:
	if _modifiers.erase(source_id):
		changed.emit()


func get_stat(id: String) -> float:
	var flat := 0.0
	var percent := 0.0
	for source: Dictionary in _modifiers.values():
		if source.has(id):
			flat += source[id].get("flat", 0.0)
			percent += source[id].get("percent", 0.0)
	if id == "physical_damage":
		percent += _mastery.damage_bonus(mastery_key)
	# Past double, more of the same counts for less: gear, talents, class,
	# buffs and bonds all pile into one sum, and it ran away with itself.
	if id in SOFT_CAPPED and percent > SOFT_FROM:
		var over := percent - SOFT_FROM
		percent = SOFT_FROM + SOFT_ROOM * over / (over + SOFT_ROOM)
	var value := (_base(id) + flat) * (1.0 + percent)
	if id == "critical_chance":
		return minf(value, CRIT_CAP)
	return value


## What spending `amount` more points on an attribute would change.
## Returns [{"name", "from", "to"}] with values already formatted.
func preview_changes(attribute_id: String, amount: int) -> Array[Dictionary]:
	var before: Dictionary = {}
	for entry in DISPLAY:
		before[entry["id"]] = get_stat(entry["id"])
	_preview = {attribute_id: amount}
	var changes: Array[Dictionary] = []
	for entry in DISPLAY:
		var after := get_stat(entry["id"])
		if not is_equal_approx(after, before[entry["id"]]):
			changes.append({
				"name": entry["name"],
				"from": format_value(entry["format"], before[entry["id"]]),
				"to": format_value(entry["format"], after),
			})
	_preview = {}
	return changes


## Every shown statistic, before and after some planned points: id ->
## [before, after], formatted.
func preview_plan(plan: Dictionary) -> Dictionary:
	var before: Dictionary = {}
	for entry in DISPLAY:
		before[entry["id"]] = get_stat(entry["id"])
	_preview = plan.duplicate()
	var result: Dictionary = {}
	for entry in DISPLAY:
		var after := get_stat(entry["id"])
		result[entry["id"]] = [format_value(entry["format"], before[entry["id"]]), format_value(entry["format"], after), not is_equal_approx(after, before[entry["id"]])]
	_preview = {}
	return result


static func format_value(format: String, value: float) -> String:
	match format:
		"per_second":
			return "%.1f/s" % value
		"percent":
			return "%d%%" % roundi(value * 100.0)
		"percent_fine":
			return "%.1f%%" % (value * 100.0)
		"bonus_percent":
			return "+%.1f%%" % (value * 100.0)
		"multiplier":
			return "x%.1f" % value
	return str(roundi(value))


## Attribute points including bonuses from equipment and other modifiers.
func _points(id: String) -> int:
	var bonus := 0.0
	for source: Dictionary in _modifiers.values():
		if source.has(id):
			bonus += source[id].get("flat", 0.0)
	return mini(_attributes.points[id] + int(_preview.get(id, 0)) + roundi(bonus), Attributes.CAP)


## Share of a hit that armor removes. Higher-level attackers cut through more.
func damage_reduction(attacker_level: int) -> float:
	var armor := get_stat("armor")
	return armor / (armor + 40.0 + 10.0 * attacker_level)


## A bonus that approaches `limit` as points grow, reaching half at `half_at`.
func _diminishing(points: int, limit: float, half_at: float) -> float:
	return limit * points / (points + half_at)


func _base(id: String) -> float:
	match id:
		"physical_damage":
			return BASE_PHYSICAL_DAMAGE + 2.0 * _points("strength")
		"magic_power":
			return 1.0 + 0.01 * _points("intelligence")
		"max_health":
			return BASE_MAX_HEALTH + 12.0 * _points("vitality")
		"health_regen":
			return 0.1 * floorf(_points("vitality") / 5.0)
		"max_stamina":
			return BASE_MAX_STAMINA + 5.0 * _points("endurance")
		"max_mana":
			return BASE_MAX_MANA + 5.0 * _points("intelligence")
		"critical_chance":
			return BASE_CRITICAL_CHANCE + minf(LUCK_CRIT_PER_POINT * _points("luck"), LUCK_CRIT_MOST)
		"critical_damage":
			return 2.0
		"attack_speed":
			return 1.0 + _diminishing(_points("agility"), 0.6, 120.0)
		"move_speed":
			return BASE_MOVE_SPEED + minf(2.0 * _points("agility"), 140.0)
		"dodge_efficiency":
			return 1.0 + _diminishing(_points("agility"), 0.5, 100.0)
		"magic_find":
			return 0.005 * _points("luck")
		"mining_efficiency":
			return 1.0
		"damage_taken", "gold_find", "dodge_distance", "gather_speed", "cooldown_multiplier", "healing_received", "dodge_cooldown", "ability_stamina_cost":
			return 1.0
		"stamina_regen":
			return 22.0
		"mana_regen":
			return 2.0 + 0.05 * _points("intelligence")
		# Not shown on the character screen:
		"stamina_cost_multiplier":
			return 1.0 - _diminishing(_points("endurance"), 0.35, 100.0)
		"knockback_resistance":
			return _diminishing(_points("endurance"), 0.6, 100.0)
	return 0.0
