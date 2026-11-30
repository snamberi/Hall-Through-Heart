class_name Attributes
extends Node
## The six primary attributes and the points spent on them.

signal changed

const IDS: Array[String] = [
	"strength", "vitality", "agility", "luck", "intelligence", "endurance",
]
const NAMES := {
	"strength": "Strength",
	"vitality": "Vitality",
	"agility": "Agility",
	"luck": "Luck",
	"intelligence": "Intelligence",
	"endurance": "Endurance",
}

## What each attribute is for, in a line.
const TEXT := {
	"strength": "Hits harder with weapons and fists.",
	"vitality": "More health, and it comes back faster.",
	"agility": "Strikes and moves faster; dodges cost less.",
	"luck": "Critical hits, and finer loot and gold.",
	"intelligence": "Stronger magic and more mana.",
	"endurance": "More stamina, armour and staying power.",
}

## No attribute climbs past this, from points and gear together.
const CAP := 1200
## Points given per level before it rose to five, for topping up old saves.
const OLD_PER_LEVEL := 3

var unspent := 0
var points: Dictionary[String, int] = {}


func _init() -> void:
	for id in IDS:
		points[id] = 0


func _ready() -> void:
	SaveGame.register("attributes", self)


func grant_points(amount: int) -> void:
	unspent += amount
	changed.emit()


## Spends up to `amount` points on an attribute. Returns how many were spent.
func spend(id: String, amount: int = 1) -> int:
	if not points.has(id):
		return 0
	var spent := clampi(amount, 0, mini(unspent, CAP - points[id]))
	if spent <= 0:
		return 0
	unspent -= spent
	points[id] += spent
	changed.emit()
	SaveGame.request_save()
	return spent


## Returns every spent point to the unspent pool (for Attribute Reset items).
func reset() -> void:
	for id in IDS:
		unspent += points[id]
		points[id] = 0
	changed.emit()
	SaveGame.request_save()


func save_data() -> Dictionary:
	return {"unspent": unspent, "points": points.duplicate(), "per_level": Leveling.STAT_POINTS_PER_LEVEL}


func load_data(data: Dictionary) -> void:
	unspent = maxi(int(data.get("unspent", 0)), 0)
	var saved: Variant = data.get("points", {})
	if saved is Dictionary:
		for id in IDS:
			# Over the cap (an old save): the extra comes back to spend.
			var had := maxi(int(saved.get(id, 0)), 0)
			points[id] = mini(had, CAP)
			unspent += had - points[id]
	# Saved when each level gave three points: the two more per level
	# since given now, for every level already reached.
	var rate := int(data.get("per_level", OLD_PER_LEVEL))
	if rate < Leveling.STAT_POINTS_PER_LEVEL:
		var level := int(SaveGame.get_section("leveling").get("level", 1))
		unspent += maxi(level - 1, 0) * (Leveling.STAT_POINTS_PER_LEVEL - rate)
