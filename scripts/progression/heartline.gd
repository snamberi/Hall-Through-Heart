class_name Heartline
extends Node
## One track that everything feeds: quests, Fishing Journal pages, blood
## moons, village growth and workshops, bosses, master and joint crafts,
## pets and mounts, and the museum's wings all add Heart points. Each rank
## gives small bonuses to all of it (a little more damage, armour, magic
## and health), and some ranks give a perk that reaches back into the
## systems that fed it.
##
## Points are counted from the Codex, so nothing is saved here and an old
## save gets credit for everything it already did.

signal changed

const MAX_RANK := 25
## Points for each deed: Codex stat -> points each.
const SOURCES := {
	"quests": {"points": 3, "name": "Quests finished"},
	"journal_pages": {"points": 40, "name": "Fishing Journal pages filled"},
	"blood_moons": {"points": 15, "name": "Blood moons lived through"},
	"blood_heralds": {"points": 40, "name": "Blood moon heralds slain"},
	"settlers": {"points": 20, "name": "Settlers moved in"},
	"workshops": {"points": 30, "name": "Workshop levels built"},
	"projects": {"points": 15, "name": "Village projects finished"},
	"boss_kinds": {"points": 40, "name": "Kinds of boss defeated"},
	"pets": {"points": 10, "name": "Pets tamed"},
	"mounts_tamed": {"points": 10, "name": "Mounts tamed"},
	"museum_exhibits": {"points": 2, "name": "Finds given to the museum"},
	"museum_wings": {"points": 40, "name": "Museum wings filled"},
}
## Each different master or joint craft made counts once.
const MASTER_CRAFT_POINTS := 25
## What every rank gives, as a share.
const PER_RANK := 0.005
## Perks: rank -> [id, name, what it does].
const PERKS := {
	5: ["moonblood", "Moonblood", "Every blood moon hunt you win gives one more Moonblood Shard."],
	10: ["cheaper_workshops", "Village Heart", "Workshop upgrades cost a fifth less gold."],
	15: ["deep_luck", "Deep Luck", "A better chance at the rare fish of the Fishing Journal."],
	20: ["bonded", "Bonded", "Pets hit 15% harder and mounts run 5% faster."],
	25: ["heartbeat", "Second Heartbeat", "+5% experience from everything."],
}
const CHEAPER_WORKSHOPS := 0.2
const DEEP_LUCK_ROLL := 0.25
const BONDED_PET_DAMAGE := 0.15
const BONDED_MOUNT_SPEED := 0.05
const HEARTBEAT_XP := 0.05

var points := 0
var rank := 0
var _player: Player
var _codex: Codex
## Different master and joint crafts made, counted again after each craft.
var _masters := 0


## Points needed to reach a rank: 40, 120, 240, ... (40 more each step).
static func points_for(at: int) -> int:
	return 40 * at * (at + 1) / 2


func setup(player: Player, codex: Codex) -> void:
	_player = player
	_codex = codex
	_masters = _count_masters()
	Events.item_crafted.connect(func(id: String) -> void:
		var recipe := RecipeDB.find(id)
		if recipe.has("trade") or recipe.has("also"):
			_masters = _count_masters()
			_recount(true)
	)
	codex.changed.connect(_recount.bind(true))
	_recount(false)


## Points from each source, for the Progression page: [[name, count, points]].
func breakdown() -> Array[Array]:
	var rows: Array[Array] = []
	if _codex == null:
		return rows
	for stat: String in SOURCES:
		var amount := int(_codex.stats.get(stat, 0))
		rows.append([SOURCES[stat]["name"], amount, amount * int(SOURCES[stat]["points"])])
	rows.append(["Different master and joint crafts made", _masters, _masters * MASTER_CRAFT_POINTS])
	return rows


## How many different master (profession-only) and joint crafts were made.
func _count_masters() -> int:
	var count := 0
	if _codex == null:
		return 0
	for id: String in _codex.crafted:
		var recipe := RecipeDB.find(id)
		if recipe.has("trade") or recipe.has("also"):
			count += 1
	return count


func _recount(announce: bool) -> void:
	var total := 0
	for row: Array in breakdown():
		total += int(row[2])
	points = total
	var before := rank
	rank = 0
	while rank < MAX_RANK and points >= points_for(rank + 1):
		rank += 1
	if rank != before or not announce:
		_apply()
	if announce and rank > before:
		var perk: Array = PERKS.get(rank, [])
		Events.announcement.emit("HEARTLINE RANK %d" % rank,
			("%s: %s" % [perk[1], perk[2]]) if not perk.is_empty() else "Everything you do grows a little stronger")
		SaveGame.request_save()
	changed.emit()


func has_perk(id: String) -> bool:
	for at: int in PERKS:
		if PERKS[at][0] == id:
			return rank >= at
	return false


## The ranks' bonuses, on the hero.
func _apply() -> void:
	if _player == null:
		return
	if rank <= 0:
		_player.stats.clear_modifiers("heartline")
		return
	var share := PER_RANK * rank
	var mods := {"physical_damage": {"percent": share}, "magic_power": {"percent": share},
		"armor": {"percent": share}, "max_health": {"percent": share}}
	if has_perk("heartbeat"):
		mods["xp_gain"] = {"flat": HEARTBEAT_XP}
	_player.stats.set_modifiers("heartline", mods)
