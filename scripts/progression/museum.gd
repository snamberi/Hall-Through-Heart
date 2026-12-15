class_name Museum
extends Node
## The Museum of the Wilds. Every village keeps a hall for it (a pedestal
## on the square), and all the halls share one collection. Bring the first
## of a find to any hall and donate it: one of each fish of the Fishing
## Journal, one of each kind of gem, one of each relic, and a cast of each
## beaten boss's trophy. Each kind fills a wing. A finished wing pays its
## achievement (Codex "museum_<wing>") and gives a small lasting bonus.
##
## What is donated is kept in the Codex's stats ("museum:<wing>:<id>"), so
## nothing is saved here. The counts feed the Heartline ("museum_exhibits",
## "museum_wings").

signal changed

## The wings, in the order they are walked: id, name, a line of words, and
## the bonus a finished wing gives (as Stats modifiers).
const WINGS: Array[Dictionary] = [
	{"id": "fish", "name": "The Aquarium", "text": "One of every fish in the Fishing Journal, in tanks of river water.",
		"bonus": "+3% maximum stamina", "mods": {"max_stamina": {"percent": 0.03}}},
	{"id": "gems", "name": "The Gem Gallery", "text": "One stone of every kind, any grade, under glass.",
		"bonus": "+3% magic find", "mods": {"magic_find": {"flat": 0.03}}},
	{"id": "relics", "name": "The Reliquary", "text": "Every relic the bosses guard, laid on velvet.",
		"bonus": "+5% critical damage", "mods": {"critical_damage": {"flat": 0.05}}},
	{"id": "trophies", "name": "The Hall of the Fallen", "text": "A cast of every beaten boss's trophy. Yours stay at home.",
		"bonus": "+3% maximum health", "mods": {"max_health": {"percent": 0.03}}},
]
## How near a hall's pedestal the player must stand to donate, in pixels.
const HALL_REACH := 140.0
const HALL_GROUP := "museum_hall"

var _player: Player
var _codex: Codex


func setup(player: Player, codex: Codex) -> void:
	_player = player
	_codex = codex
	codex.changed.connect(_apply)
	_apply()


static func wing(id: String) -> Dictionary:
	for entry: Dictionary in WINGS:
		if entry["id"] == id:
			return entry
	return {}


## The exhibits of a wing, in order: fish and relic item ids, gem kinds,
## boss ids.
static func exhibits(wing_id: String) -> Array[String]:
	var result: Array[String] = []
	match wing_id:
		"fish":
			result = FishJournal.all_fish()
		"gems":
			result.assign(Gems.KINDS)
		"relics":
			for relic: String in RelicDB.RELICS:
				if ItemDB.ITEMS.has("relic_" + relic):
					result.append("relic_" + relic)
		"trophies":
			result.assign(Trophies.TROPHIES.keys())
	return result


static func total_exhibits() -> int:
	var total := 0
	for entry: Dictionary in WINGS:
		total += exhibits(entry["id"]).size()
	return total


## The achievement a finished wing pays.
static func achievement_id(wing_id: String) -> String:
	return "museum_" + wing_id


static func stat_key(wing_id: String, exhibit: String) -> String:
	return "museum:%s:%s" % [wing_id, exhibit]


## The name an exhibit goes by on its plaque.
static func exhibit_name(wing_id: String, exhibit: String) -> String:
	match wing_id:
		"gems":
			return exhibit.capitalize()
		"trophies":
			return Trophies.TROPHIES.get(exhibit, {}).get("name", exhibit)
	return ItemDB.ITEMS.get(exhibit, {}).get("name", exhibit)


## Where an exhibit comes from, for an empty case.
static func exhibit_hint(wing_id: String, exhibit: String) -> String:
	match wing_id:
		"fish":
			return FishJournal.hint(exhibit)
		"gems":
			return "Any grade of %s will do." % exhibit
		"relics":
			return "Won from world bosses."
		"trophies":
			return "Beat %s." % BossDB.BOSSES.get(exhibit, {}).get("name", "this boss")
	return ""


## The item id that stands for an exhibit's picture (gems show their
## Perfect grade; trophies have none).
static func icon_item(wing_id: String, exhibit: String) -> String:
	match wing_id:
		"gems":
			return exhibit + "_5"
		"trophies":
			return ""
	return exhibit


func is_donated(wing_id: String, exhibit: String) -> bool:
	return _codex != null and int(_codex.stats.get(stat_key(wing_id, exhibit), 0)) > 0


func donated_in(wing_id: String) -> int:
	var count := 0
	for exhibit: String in exhibits(wing_id):
		if is_donated(wing_id, exhibit):
			count += 1
	return count


func is_full(wing_id: String) -> bool:
	return donated_in(wing_id) >= exhibits(wing_id).size()


func full_wings() -> int:
	var count := 0
	for entry: Dictionary in WINGS:
		if is_full(entry["id"]):
			count += 1
	return count


## Whether the player stands at a hall, where donations are taken.
func at_hall() -> bool:
	if _player == null:
		return false
	for hall: Node in _player.get_tree().get_nodes_in_group(HALL_GROUP):
		if hall is Node2D and (hall as Node2D).global_position.distance_to(_player.global_position) <= HALL_REACH:
			return true
	return false


## The gem the player would give for a kind: the plainest grade they carry.
func _gem_to_give(kind: String) -> String:
	for grade in range(1, 6):
		var id := "%s_%d" % [kind, grade]
		if _player.inventory.count_of(id) > 0:
			return id
	return ""


## A relic the player carries and is not wearing (bag first, then the relic bag).
func _relic_to_give(item_id: String) -> Item:
	for item: Item in _player.inventory.items:
		if item and item.id == item_id:
			return item
	for item: Item in _player.relics.bag:
		if item and item.id == item_id:
			return item
	return null


## "" if the player could donate this exhibit now, or why not.
func problem(wing_id: String, exhibit: String) -> String:
	if _player == null or _codex == null:
		return "The curator is away."
	if is_donated(wing_id, exhibit):
		return "Already on show."
	match wing_id:
		"fish":
			if _player.inventory.count_of(exhibit) <= 0:
				return "Bring one %s." % exhibit_name(wing_id, exhibit)
		"gems":
			if _gem_to_give(exhibit) == "":
				return "Bring any %s." % exhibit
		"relics":
			if _relic_to_give(exhibit) == null:
				for item: Item in _player.relics.worn:
					if item and item.id == exhibit:
						return "Take it off first: worn relics are not given away."
				return "Bring the %s." % exhibit_name(wing_id, exhibit)
		"trophies":
			if int(_codex.boss_kills.get(exhibit, 0)) <= 0:
				return exhibit_hint(wing_id, exhibit)
	if not at_hall():
		return "Donate at a museum hall, on any village square."
	return ""


## Gives an exhibit to the museum. Returns "" or why not.
func donate(wing_id: String, exhibit: String) -> String:
	var why := problem(wing_id, exhibit)
	if why != "":
		return why
	match wing_id:
		"fish":
			_player.inventory.take(exhibit, 1)
		"gems":
			_player.inventory.take(_gem_to_give(exhibit), 1)
		"relics":
			var item := _relic_to_give(exhibit)
			if item in _player.inventory.items:
				_player.inventory.remove(item)
			else:
				_player.relics.discard(item)
		# Trophies: the curator casts a copy; the player's own stays theirs.
	var was_full := is_full(wing_id)
	_codex.set_stat(stat_key(wing_id, exhibit), 1)
	_codex.set_stat("museum_" + wing_id, donated_in(wing_id))
	_codex.set_stat("museum_wings", full_wings())
	# Counting the exhibit also tells the Codex (and so the Heartline) it changed.
	_codex.count("museum_exhibits")
	Audio.play("pickup", -4.0, 0.1)
	if is_full(wing_id) and not was_full:
		var entry := wing(wing_id)
		Events.announcement.emit("%s IS FULL" % (entry["name"] as String).to_upper(), "The museum's thanks: %s, for good" % entry["bonus"])
	SaveGame.request_save()
	changed.emit()
	return ""


## The bonuses of every finished wing, on the hero.
func _apply() -> void:
	if _player == null:
		return
	var total := {}
	for entry: Dictionary in WINGS:
		if not is_full(entry["id"]):
			continue
		var mods: Dictionary = entry["mods"]
		for stat: String in mods:
			if not total.has(stat):
				total[stat] = {}
			for kind: String in mods[stat]:
				total[stat][kind] = float(total[stat].get(kind, 0.0)) + float(mods[stat][kind])
	if total.is_empty():
		_player.stats.clear_modifiers("museum")
	else:
		_player.stats.set_modifiers("museum", total)
