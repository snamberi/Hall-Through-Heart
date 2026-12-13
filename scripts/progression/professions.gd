class_name Professions
extends Node
## Gathering and crafting skill levels, separate from character level.

signal changed
## Experience gained in a skill, for the professions that practise it.
signal practised(id: String, amount: float)

const MAX_LEVEL := 250
## The old cap. Levels past it are the mastery levels: slower to earn, and
## each one adds less to speed, doubles and the like (see effective()).
const MASTERY_START := 100
## Past MASTERY_START a level counts for this much of an ordinary one.
const MASTERY_WEIGHT := 0.4
const GATHERING: Array[String] = ["mining", "woodcutting", "herbalism", "fishing"]
const CRAFTING: Array[String] = ["building", "blacksmithing", "alchemy", "cooking", "enchanting", "salvaging"]
const NAMES := {
	"mining": "Mining", "woodcutting": "Woodcutting", "herbalism": "Herbalism", "fishing": "Fishing",
	"building": "Building", "blacksmithing": "Blacksmithing", "alchemy": "Alchemy", "cooking": "Cooking",
	"enchanting": "Enchanting", "salvaging": "Salvaging",
}
const ICONS := {
	"mining": 49, "woodcutting": 50, "herbalism": 44, "fishing": 51,
	"building": 54, "blacksmithing": 46, "alchemy": 47, "cooking": 48, "enchanting": 52, "salvaging": 2,
}
const TITLES := {
	"mining": "Master Miner", "woodcutting": "Master Woodcutter", "herbalism": "Master Herbalist",
	"fishing": "Master Angler", "blacksmithing": "Master Smith", "alchemy": "Master Alchemist",
	"cooking": "Master Cook", "building": "Master Builder", "enchanting": "Master Enchanter", "salvaging": "Master Salvager",
}
## The title for reaching MAX_LEVEL itself.
const GRAND_TITLES := {
	"mining": "Grandmaster Miner", "woodcutting": "Grandmaster Woodcutter", "herbalism": "Grandmaster Herbalist",
	"fishing": "Grandmaster Angler", "blacksmithing": "Grandmaster Smith", "alchemy": "Grandmaster Alchemist",
	"cooking": "Grandmaster Cook", "building": "Grandmaster Builder", "enchanting": "Grandmaster Enchanter", "salvaging": "Grandmaster Salvager",
}
## Gathering is this much faster per level, and this likely per level to yield double.
const SPEED_PER_LEVEL := 0.01
const DOUBLE_PER_LEVEL := 0.005

var levels: Dictionary[String, int] = {}
var xp: Dictionary[String, float] = {}


func _init() -> void:
	for id: String in NAMES:
		levels[id] = 1
		xp[id] = 0.0


func _ready() -> void:
	SaveGame.register("professions", self)


static func all_ids() -> Array[String]:
	return GATHERING + CRAFTING


## Experience from one level to the next. The early levels are much as
## they were and it steepens on the way to 100 (about 1.7 times the old road
## there). Past 100 each level asks a little more again than the one before:
## the road from 100 to 250 is about five times the road to 100.
static func xp_required(from_level: int) -> float:
	if from_level >= MASTERY_START:
		return roundf(xp_required(MASTERY_START - 1) * (1.0 + (from_level - MASTERY_START + 1) / 300.0))
	return roundf(40.0 * pow(from_level, 1.4) * (1.0 + from_level / 100.0))


## A level as the bonuses count it: in full up to MASTERY_START, then a
## share of each mastery level. Level 250 counts as 160.
static func effective(skill_level: int) -> float:
	var capped := mini(skill_level, MASTERY_START)
	return capped + maxi(skill_level - MASTERY_START, 0) * MASTERY_WEIGHT


## A level as a share of the old cap: 1.0 at 100, 1.6 at 250.
static func mastery_scale(skill_level: int) -> float:
	return effective(skill_level) / float(MASTERY_START)


func level(id: String) -> int:
	return levels.get(id, 1)


func add_xp(id: String, amount: float) -> void:
	if not levels.has(id) or amount <= 0.0 or levels[id] >= MAX_LEVEL:
		return
	# Some races learn a trade faster.
	var holder := get_parent() as Player
	if holder:
		amount *= float(RaceTraits.value(holder.race(), "learning", 1.0))
		# A profession that practises this skill learns it faster.
		if holder.trades:
			amount *= 1.0 + holder.trades.skill_learning(id)
	practised.emit(id, amount)
	xp[id] += amount
	while levels[id] < MAX_LEVEL and xp[id] >= xp_required(levels[id]):
		xp[id] -= xp_required(levels[id])
		levels[id] += 1
		Events.profession_level_up.emit(id, levels[id])
	if levels[id] >= MAX_LEVEL:
		xp[id] = 0.0
	changed.emit()
	SaveGame.request_save()


func speed_multiplier(id: String) -> float:
	return 1.0 + SPEED_PER_LEVEL * (effective(level(id)) - 1.0) + _trade(id, "speed")


func double_chance(id: String) -> float:
	return DOUBLE_PER_LEVEL * (effective(level(id)) - 1.0) + _trade(id, "double")


## What the character's professions add to a skill's work.
func _trade(id: String, key: String) -> float:
	var holder := get_parent() as Player
	return holder.trades.skill_bonus(id, key) if holder and holder.trades else 0.0


## "Grandmaster Miner" at the level cap, "Master Miner" from level 100
## (where the cap once was), otherwise "".
func title(id: String) -> String:
	if level(id) >= MAX_LEVEL:
		return GRAND_TITLES[id]
	return TITLES[id] if level(id) >= MASTERY_START else ""


func save_data() -> Dictionary:
	return {"levels": levels.duplicate(), "xp": xp.duplicate()}


func load_data(data: Dictionary) -> void:
	var saved_levels: Variant = data.get("levels", {})
	var saved_xp: Variant = data.get("xp", {})
	for id: String in NAMES:
		if saved_levels is Dictionary:
			levels[id] = clampi(int(saved_levels.get(id, 1)), 1, MAX_LEVEL)
		if saved_xp is Dictionary:
			xp[id] = maxf(float(saved_xp.get(id, 0.0)), 0.0)
