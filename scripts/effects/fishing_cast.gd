class_name FishingCast
extends Node2D
const PX := preload("res://scripts/effects/pixel_draw.gd")
## The line in the water and the catch it brings back.
##
## Drawn in whole pixels: the float flies out on an arc and lands with a
## splash, bobs on rings while it waits (with a nibble or two to tempt an
## early pull), and is dragged under when a fish bites. The "!" over it is
## gold while a hook would be perfect and pales after. The line sags while
## slack and pulls tight on a bite, bending the rod's tip toward it.

const CAST_TIME := 0.45
const BITE_TIME := 1.65
const PERFECT_TIME := 0.45

## What the last landed catch was (an item id, or "treasure"), for the
## leap out of the water.
static var last_catch := ""

const LINE := Color(0.83, 0.92, 0.89, 0.85)
const ROD := Color("8a5a2b")
const FLOAT_EDGE := Color("5a1e1e")
const FLOAT_TOP := Color("f76a43")
const FLOAT_BASE := Color("f5e9d2")
const MARK_EDGE := Color("6a4a12")
const MARK_GOLD := Color("ffdb72")
const MARK_PALE := Color("ece6d8")
const RIPPLE := Color(0.76, 0.94, 1.0)
const SPRAY := Color(0.86, 0.96, 1.0)

var _rod_tip: Vector2
var _elapsed := 0.0
var _bite_at := 0.0
## When the float twitches before the bite, and for how long it still is.
var _nibbles: Array[float] = []
var _nibble_left := 0.0
## Spray in the air: [position, velocity, seconds left].
var _drops: Array = []


static func wait_seconds(player: Player, water: GatherDB.FishingWater) -> float:
	var rod := player.equipment.tool("rod")
	var speed := player.professions.speed_multiplier("fishing") * player.stats.get_stat("gather_speed")
	speed *= float(rod.definition()["tool"]["speed"]) * (1.0 + 0.1 * _rod_surplus(rod))
	if Atmosphere.weather in ["Rain", "Thunderstorm"]:
		speed *= 1.35
	var rich_work := ResourceNode.RICH_WORK if water == GatherDB.FishingWater.TEEMING else 1.0
	return (float(GatherDB.KINDS["fish"]["seconds"]) + 0.02) * rich_work / speed


## A full bag leaves the water available and gives no experience for the attempt.
static func land_catch(player: Player, at: Vector2, water: GatherDB.FishingWater, perfects: int) -> bool:
	var teeming := water == GatherDB.FishingWater.TEEMING
	if randf() < float(GatherDB.FISH_TREASURE_CHANCE[water]):
		last_catch = "treasure"
		var gold := randi_range(15, 40) * player.leveling.level
		player.inventory.add_gold(gold)
		DamageNumber.spawn_text(player.get_parent(), player.global_position + Vector2(0, -30), "Sunken treasure: +%d gold" % gold, UITheme.GOLD, 13)
	else:
		var rain := Atmosphere.weather in ["Rain", "Thunderstorm"]
		var skill := player.professions.level("fishing") + perfects * (12 if teeming else 5) + (10 if rain else 0)
		var id := GatherDB.roll_fish(skill, water)
		var surplus := _rod_surplus(player.equipment.tool("rod"))
		var count := 1
		for tier in surplus:
			if randf() < ResourceNode.SURPLUS_EXTRA:
				count += 1
		if teeming and perfects >= 2:
			count += 1
		if rain and randf() < 0.25:
			count += 1
		if randf() < player.professions.double_chance("fishing"):
			count *= 2
		var luck := 0.25 * surplus + (0.5 + 0.35 * perfects if teeming else 0.0)
		var item := Item.create_rolled(id, count, luck)
		if not player.inventory.add(item):
			player.pickup_full_feedback()
			return false
		Events.pickup_noted.emit(item.display_name(), count, item.tint().lightened(0.3))
		player.leveling.add_xp(3, "gathering")
		var terrain := player.fishing_terrain_at(at)
		if TerrainTiles.is_water(terrain):
			player.remember_recipe_source(id, "Fish in %s" % TerrainTiles.display_name(terrain))
		Events.resource_gathered.emit({"resource": "fishing_spot", "item": id, "count": count, "kind": "fish"})
		last_catch = id
	player.professions.add_xp("fishing", 30.0 if teeming else 12.0)
	return true


static func _rod_surplus(rod: Item) -> int:
	return maxi(int(rod.definition()["tool"]["tier"]) - 1, 0) if rod else 0


func setup(rod_tip: Vector2, wait: float) -> void:
	_rod_tip = to_local(rod_tip)
	_bite_at = CAST_TIME + wait
	z_as_relative = false
	z_index = 5
	# A nibble or two before the real bite, never right on top of it.
	for k in randi_range(0, 2):
		if wait > 0.9:
			_nibbles.append(randf_range(CAST_TIME + 0.4, _bite_at - 0.35))


func advance(delta: float) -> void:
	var previous := _elapsed
	_elapsed += delta
	if previous < CAST_TIME and _elapsed >= CAST_TIME:
		Audio.play("step_water", -12.0, 0.08)
		_splash(5, 40.0)
	for at: float in _nibbles:
		if previous < at and _elapsed >= at:
			_nibble_left = 0.22
			Audio.play("drip", -16.0, 0.2)
			_splash(1, 20.0)
	_nibble_left = maxf(_nibble_left - delta, 0.0)
	if previous < _bite_at and _elapsed >= _bite_at:
		Audio.play("step_water", -2.0, 0.05)
		_splash(9, 70.0)
	# The fish thrashes while it is on, throwing up a little more spray.
	if bite_left() > 0.0 and fposmod(_elapsed, 0.3) < fposmod(previous, 0.3):
		_splash(2, 45.0)
	for drop: Array in _drops:
		drop[1].y += 260.0 * delta
		drop[0] += drop[1] * delta
		drop[2] -= delta
	_drops = _drops.filter(func(drop: Array) -> bool: return drop[2] > 0.0)
	queue_redraw()


func casting() -> bool:
	return _elapsed < CAST_TIME


func bite_left() -> float:
	return clampf(1.0 - (_elapsed - _bite_at) / BITE_TIME, 0.0, 1.0) if _elapsed >= _bite_at else 0.0


func perfect() -> bool:
	return _elapsed >= _bite_at and _elapsed - _bite_at <= PERFECT_TIME


func escaped() -> bool:
	return _elapsed >= _bite_at + BITE_TIME


## Throws `count` drops up from the float.
func _splash(count: int, strength: float) -> void:
	for k in count:
		var velocity := Vector2(randf_range(-0.6, 0.6), -1.0).normalized() * randf_range(0.5, 1.0) * strength
		_drops.append([Vector2(randf_range(-2.0, 2.0), 0.0), velocity, randf_range(0.3, 0.5)])


## Where the float is now, relative to where it landed.
func _float_at() -> Vector2:
	if casting():
		var flight := _elapsed / CAST_TIME
		return _rod_tip.lerp(Vector2.ZERO, flight) + Vector2(0.0, -sin(flight * PI) * 22.0)
	var since := _elapsed - CAST_TIME
	if bite_left() > 0.0:
		# Yanked under, then dragged about.
		var under := clampf((_elapsed - _bite_at) / 0.12, 0.0, 1.0)
		return Vector2(sin(_elapsed * 26.0) * 2.5, 3.0 * under + sin(_elapsed * 28.0) * 1.5)
	# Settling after the splash, then a slow bob; a nibble dips it.
	var settle := maxf(1.0 - since / 0.4, 0.0)
	return Vector2(0.0, sin(since * 4.0) + settle * sin(since * 30.0) * 2.0 + (2.0 if _nibble_left > 0.0 else 0.0))


func _draw() -> void:
	var biting := bite_left() > 0.0
	var at := _float_at().round()
	# The line: slack and sagging while it waits, pulled tight on a bite,
	# and trailing behind the float while it flies.
	var sag := 2.0 if casting() else (1.0 if biting else 7.0)
	var tip := _rod_tip
	if biting:
		# The rod's tip bends toward the fish.
		var pull := tip.direction_to(at)
		var bent := tip + pull * 3.0 + Vector2(0, 2.0 + sin(_elapsed * 20.0))
		PX.line(self, tip, bent.round(), ROD, 1.0)
		tip = bent.round()
	var mid := (tip + at) * 0.5 + Vector2(0, sag)
	var points := PackedVector2Array()
	for k in 9:
		var share := k / 8.0
		points.append(tip.lerp(mid, share).lerp(mid.lerp(at, share), share))
	PX.polyline(self, points, LINE, 1.0)
	if not casting():
		# Rings spreading from the float: slow while waiting, quick on a bite.
		var since := _elapsed - CAST_TIME
		var rings := 2 if biting else 1
		for k in rings:
			var ripple := fposmod(since * (2.4 if biting else 0.9) + k * 0.5, 1.0)
			draw_set_transform(at + Vector2(0, 2), 0.0, Vector2(1.0, 0.45))
			PX.arc(self, Vector2.ZERO, 4.0 + ripple * (16.0 if biting else 9.0), 0.0, TAU, 20,
				Color(RIPPLE, (1.0 - ripple) * (0.95 if biting else 0.45)), 1.0)
			draw_set_transform(Vector2.ZERO)
	if biting:
		# Only the cap shows, pulled under the surface.
		draw_rect(Rect2(at - Vector2(3, 4), Vector2(6, 4)), FLOAT_EDGE)
		draw_rect(Rect2(at - Vector2(2, 3), Vector2(4, 2)), FLOAT_TOP)
	else:
		draw_rect(Rect2(at - Vector2(3, 6), Vector2(6, 8)), FLOAT_EDGE)
		draw_rect(Rect2(at - Vector2(2, 5), Vector2(4, 3)), FLOAT_TOP)
		draw_rect(Rect2(at - Vector2(2, 2), Vector2(4, 3)), FLOAT_BASE)
	for drop: Array in _drops:
		var spot: Vector2 = (drop[0] as Vector2).round()
		draw_rect(Rect2(spot + Vector2(0, -2), Vector2(1, 1)), Color(SPRAY, clampf(drop[2] * 3.0, 0.0, 1.0)))
	if biting:
		# The "!": pops up, gold while a hook would be perfect, pale after.
		var pop := clampf((_elapsed - _bite_at) / 0.1, 0.0, 1.0)
		var mark := (at - Vector2(0, 12.0 + 4.0 * pop + roundf(sin(_elapsed * 12.0)))).round()
		var colour := MARK_GOLD if perfect() else MARK_PALE
		draw_rect(Rect2(mark - Vector2(2, 5), Vector2(5, 12)), MARK_EDGE)
		draw_rect(Rect2(mark - Vector2(1, 4), Vector2(3, 6)), colour)
		draw_rect(Rect2(mark + Vector2(-1, 4), Vector2(3, 2)), colour)
