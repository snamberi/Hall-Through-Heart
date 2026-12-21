class_name Leveling
extends Node
## Character level and experience.

signal xp_changed(xp: int, required: int)
signal leveled_up(level: int)
## Experience moves three ways, and each has its own signal so nothing
## mistakes one for another: earned (Events.xp_gained), paid into reaching
## a new level (the bar starts again from empty, but nothing is lost), and
## truly taken away, which only the death penalty does.
signal xp_spent(amount: int, new_level: int)
signal xp_lost(amount: int, reason: String)

const MAX_LEVEL := 1200
const STAT_POINTS_PER_LEVEL := 5
const LEVELS_PER_TALENT_POINT := 2
const MILESTONE_INTERVAL := 10

var level := 1:
	set(value):
		level = value
		# What may drop and open is read from the player's level (Unlocks).
		if is_inside_tree() and get_parent() is Player:
			Unlocks.current_level = value
var xp := 0
## Unspent talent points. The skill tree will spend these.
var talent_points := 0
## Running totals of the three kinds, for this character.
var total_gained := 0
var total_spent := 0
var total_lost := 0


func _ready() -> void:
	if get_parent() is Player:
		Unlocks.current_level = level
	Events.enemy_killed.connect(func(info: Dictionary) -> void: add_xp(info["xp"], "combat"))
	SaveGame.register("leveling", self)


## Experience needed to go from `from_level` to the next: the base curve
## (9L^2 + 24L - 8) x 1.15, times PACE, times the band's share (BANDS), so
## levels 1, 2 and 3 take 49, 147 and 281.
const PACE := 1.25

## How each stretch of the climb should feel (docs/PROGRESSION_PLAN.md,
## section 6). A band: [first level, then [start, end] for each Pace column].
## A value moves in a straight line across its band, and the first
## BAND_BLEND levels of a band ease in from the band before, so no single
## level is a wall. Foe health and damage are read at the foe's own level,
## materials at the gear's level.
enum Pace { XP = 1, FOE_HEALTH, FOE_DAMAGE, MATERIALS }
const BANDS: Array[Array] = [
	# 1-40: hard. Tougher foes and more experience a level.
	[1, [1.35, 1.35], [1.25, 1.25], [1.15, 1.15], [1.0, 1.0]],
	# 41-100: easy, fast and fun.
	[41, [0.55, 0.55], [0.85, 0.85], [0.85, 0.85], [1.0, 1.0]],
	# 101-300: easing off as you go.
	[101, [0.6, 0.45], [0.85, 0.75], [0.85, 0.75], [1.0, 0.8]],
	# 301-600: the grind. Slow levels, hard foes, three times the materials,
	# and raising gear a level also takes an ingot (Crafting.level_up_ingots).
	[301, [1.7, 2.2], [1.3, 1.45], [1.25, 1.35], [3.0, 3.0]],
	# 601-900: normal.
	[601, [1.0, 1.0], [1.0, 1.0], [1.0, 1.0], [1.0, 1.0]],
	# 901-1200: hard again.
	[901, [1.15, 1.3], [1.1, 1.2], [1.1, 1.2], [1.5, 1.5]],
]
const BAND_BLEND := 8
## The 301-600 band, where raising gear also takes metal.
const GRIND_BAND := 3


## The band's share at `level` for one Pace column.
static func pace(level: int, column: int) -> float:
	var index := BANDS.size() - 1
	while index > 0 and level < int(BANDS[index][0]):
		index -= 1
	var first := int(BANDS[index][0])
	var last: int = int(BANDS[index + 1][0]) - 1 if index + 1 < BANDS.size() else MAX_LEVEL
	var span: Array = BANDS[index][column]
	var value := lerpf(float(span[0]), float(span[1]), clampf(float(level - first) / maxf(float(last - first), 1.0), 0.0, 1.0))
	if index > 0 and level - first < BAND_BLEND:
		var before := float(BANDS[index - 1][column][1])
		value = lerpf(before, value, float(level - first + 1) / float(BAND_BLEND + 1))
	return value


## The band at `level`, counted from 0 (0 is 1-40, 3 is the 301-600 grind).
static func band_of(level: int) -> int:
	var index := BANDS.size() - 1
	while index > 0 and level < int(BANDS[index][0]):
		index -= 1
	return index


static func xp_required(from_level: int) -> int:
	return maxi(roundi((9 * from_level * from_level + 24 * from_level - 8) * 1.15 * PACE * pace(from_level, Pace.XP)), 1)


func xp_to_next() -> int:
	return xp_required(level)


func is_max_level() -> bool:
	return level >= MAX_LEVEL


## Adds experience and processes every level it pays for.
func add_xp(amount: int, source: String = "") -> void:
	if amount <= 0 or is_max_level():
		return
	# Being well rested (an inn) adds a share on top.
	var holder := get_parent()
	if holder is Player and (holder as Player).stats:
		amount = roundi(amount * (1.0 + maxf((holder as Player).stats.get_stat("xp_gain"), 0.0)))
	xp += amount
	total_gained += amount
	Events.xp_gained.emit(amount, source)
	while not is_max_level() and xp >= xp_to_next():
		# Paying for the level is not a loss: the bar empties and fills again.
		var cost: int = xp_to_next()
		xp -= cost
		total_spent += cost
		level += 1
		xp_spent.emit(cost, level)
		if level % LEVELS_PER_TALENT_POINT == 0:
			talent_points += 1
		leveled_up.emit(level)
		Events.level_up.emit(level)
		if level % MILESTONE_INTERVAL == 0:
			Events.milestone_reached.emit(level)
	if is_max_level():
		xp = 0
	xp_changed.emit(xp, xp_to_next())
	SaveGame.request_save()


## Removes part of the progress toward the next level (the share is the
## difficulty's "death_loss"). Returns the XP lost.
## This is the one real loss of experience, so it alone sends xp_lost.
func apply_death_penalty() -> int:
	var lost: int = clampi(roundi(xp * float(Difficulty.value("death_loss"))), 0, xp)
	xp -= lost
	if lost > 0:
		total_lost += lost
		xp_lost.emit(lost, "death")
		Events.xp_lost.emit(lost, "death")
	xp_changed.emit(xp, xp_to_next())
	SaveGame.request_save()
	return lost


func save_data() -> Dictionary:
	return {"level": level, "xp": xp, "talent_points": talent_points,
		"total_gained": total_gained, "total_spent": total_spent, "total_lost": total_lost}


func load_data(data: Dictionary) -> void:
	level = clampi(int(data.get("level", 1)), 1, MAX_LEVEL)
	xp = maxi(int(data.get("xp", 0)), 0)
	talent_points = maxi(int(data.get("talent_points", 0)), 0)
	total_gained = maxi(int(data.get("total_gained", 0)), 0)
	total_spent = maxi(int(data.get("total_spent", 0)), 0)
	total_lost = maxi(int(data.get("total_lost", 0)), 0)
