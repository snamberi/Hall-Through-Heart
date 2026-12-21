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
##
## Pulling on the bite hooks the fish, and then it is reeled in: hold to
## reel, which raises the line's tension, and let go to ease it. The catch
## fills while the tension sits in the green band. Now and then the fish
## runs and pulls the tension up: ease off or the line snaps. Left slack
## too long, it slips the hook. Finer fish run harder and take longer; a
## perfect hook gives a head start, and a reel that never went into the red
## is a clean catch: a better roll and more fishing experience.

const CAST_TIME := 0.45
const BITE_TIME := 1.65
const PERFECT_TIME := 0.45

## The reel: the green band of the tension bar, and where the red starts.
const ZONE_LOW := 0.3
const ZONE_HIGH := 0.75
const RED := 0.88
## Tension gained a second while holding, and lost while letting go.
const RISE := 0.95
const FALL := 0.8
## Tension a running fish adds a second, for the easiest fish.
const RUN_PULL := 0.3
## Catch gained a second in the green band, for the easiest fish, and lost
## a second with the line too slack.
const FILL := 0.32
const DRAIN := 0.08
## Below this tension the line is slack; this long slack, it gets free.
const SLACK_LOW := 0.12
const SLACK_SECONDS := 2.2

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
## Where the rod's tip is now, in world space (PlayerAnimator.rod_tip): the
## line is tied to it every frame, so it stays on the rod as the angler
## breathes, flicks and turns.
var rod: Callable
var _elapsed := 0.0
var _bite_at := 0.0
## When the float twitches before the bite, and for how long it still is.
var _nibbles: Array[float] = []
var _nibble_left := 0.0
## Spray in the air: [position, velocity, seconds left].
var _drops: Array = []

## What is on the line once hooked (an item id, or "treasure"), and how
## hard it fights, 0 (minnow) to 1 (the finest fish).
var catch := ""
var difficulty := 0.0
## Perfect blows the hook earned (see land_hooked), and whether the reel
## stayed out of the red.
var perfects := 0
var clean := true
var tension := 0.4
## The catch bar, 0 to 1: full and it is landed.
var progress := 0.15
var _hooked := false
var _slack := 0.0
var _run_left := 0.0
var _calm_left := 1.2
var _splash_left := 0.0


static func wait_seconds(player: Player, water: GatherDB.FishingWater) -> float:
	var rod := player.equipment.tool("rod")
	var speed := player.professions.speed_multiplier("fishing") * player.stats.get_stat("gather_speed")
	speed *= float(rod.definition()["tool"]["speed"]) * (1.0 + 0.1 * _rod_surplus(rod))
	if Atmosphere.weather in ["Rain", "Thunderstorm"]:
		speed *= 1.35
	var rich_work := ResourceNode.RICH_WORK if water == GatherDB.FishingWater.TEEMING else 1.0
	return (float(GatherDB.KINDS["fish"]["seconds"]) + 0.02) * rich_work / speed


## Rolls and lands a catch at once (no reel). A full bag leaves the water
## available and gives no experience for the attempt.
static func land_catch(player: Player, at: Vector2, water: GatherDB.FishingWater, perfects: int) -> bool:
	return land_hooked(player, at, water, roll_catch(player, water, perfects), perfects)


## What takes the hook: "treasure" now and then, a rare fish of the journal
## where its weather, hour or water is right, or a fish for the player's
## skill, finer for a perfect hook (more so on a teeming spot) and in rain.
static func roll_catch(player: Player, water: GatherDB.FishingWater, perfects: int) -> String:
	var trades: Node = player.trades
	var treasure := float(GatherDB.FISH_TREASURE_CHANCE[water]) * (2.0 if trades and trades.has_power("treasure_sense") else 1.0)
	if randf() < treasure:
		return "treasure"
	var teeming: bool = water == GatherDB.FishingWater.TEEMING
	# The rare fish of the journal keep to their own weather, hour and water.
	var at := player.fishing_cast.global_position if is_instance_valid(player.fishing_cast) else player.global_position
	var place := FishJournal.place_at(player, at)
	var rare := FishJournal.roll_rare(place, player.professions.level("fishing"), perfects, teeming)
	# A Tide-Caller gets a second chance at the rare ones.
	if rare == "" and trades and trades.has_power("tide_caller"):
		rare = FishJournal.roll_rare(place, player.professions.level("fishing"), perfects, teeming)
	# So does a Heartline of rank 15, now and then.
	var line: Heartline = player.get_parent().get_node_or_null("Heartline") if player.get_parent() else null
	if rare == "" and line and line.has_perk("deep_luck") and randf() < Heartline.DEEP_LUCK_ROLL:
		rare = FishJournal.roll_rare(place, player.professions.level("fishing"), perfects, teeming)
	if rare != "":
		return rare
	var rain: bool = Atmosphere.weather in ["Rain", "Thunderstorm"]
	var skill := player.professions.level("fishing") + perfects * (12 if teeming else 5) + (10 if rain else 0)
	return GatherDB.roll_fish(skill, water)


## How hard a catch fights, 0 to 1, by the fishing level it needs; the
## rare fish of the journal fight harder than their level.
static func difficulty_of(id: String) -> float:
	if id == "treasure":
		return 0.5
	return clampf(FishJournal.level_of(id) / 55.0 + (0.2 if FishJournal.is_rare(id) else 0.0), 0.0, 1.0)


## Lands what was hooked. A clean reel brings a better roll and half as
## much fishing experience again. Returns false if the bag was full.
static func land_hooked(player: Player, at: Vector2, water: GatherDB.FishingWater, catch_id: String, perfects: int, clean := false) -> bool:
	var teeming: bool = water == GatherDB.FishingWater.TEEMING
	if catch_id == "treasure":
		last_catch = "treasure"
		var gold := randi_range(15, 40) * player.leveling.level
		player.inventory.add_gold(gold)
		DamageNumber.spawn_text(player.get_parent(), player.global_position + Vector2(0, -30), "Sunken treasure: +%d gold" % gold, UITheme.GOLD, 13)
	else:
		var rain: bool = Atmosphere.weather in ["Rain", "Thunderstorm"]
		var id := catch_id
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
		var luck := 0.25 * surplus + (0.5 + 0.35 * perfects if teeming else 0.0) + (0.6 if clean else 0.0)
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
	player.professions.add_xp("fishing", (30.0 if teeming else 12.0) * (1.5 if clean else 1.0))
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
	if rod.is_valid():
		_rod_tip = to_local(rod.call())
	var previous := _elapsed
	_elapsed += delta
<<<<<<< HEAD
	# Spray already in the air moves on first: drops thrown up this step
	# start fresh, not aged by time from before they were thrown.
=======
	# Spray already in the air falls first, so a splash thrown up this
	# frame starts fresh however long the frame was.
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
	for drop: Array in _drops:
		drop[1].y += 260.0 * delta
		drop[0] += drop[1] * delta
		drop[2] -= delta
	_drops = _drops.filter(func(drop: Array) -> bool: return drop[2] > 0.0)
	if previous < CAST_TIME and _elapsed >= CAST_TIME:
		Audio.play("step_water", -12.0, 0.08)
		_splash(5, 40.0)
	for at: float in _nibbles:
		if previous < at and _elapsed >= at:
			_nibble_left = 0.22
			Audio.play("drip", -16.0, 0.2)
			_splash(1, 20.0)
	_nibble_left = maxf(_nibble_left - delta, 0.0)
	if not _hooked and previous < _bite_at and _elapsed >= _bite_at:
		Audio.play("step_water", -2.0, 0.05)
		_splash(9, 70.0)
	# The fish thrashes while it is on, throwing up a little more spray.
	if bite_left() > 0.0 and fposmod(_elapsed, 0.3) < fposmod(previous, 0.3):
		_splash(2, 45.0)
	queue_redraw()


func casting() -> bool:
	return _elapsed < CAST_TIME


## Hooks what bit: the reel begins. A perfect hook starts it further along.
func hook(catch_id: String, hook_perfects: int) -> void:
	_hooked = true
	catch = catch_id
	difficulty = difficulty_of(catch_id)
	perfects = hook_perfects
	clean = true
	tension = 0.4
	progress = 0.35 if hook_perfects > 0 else 0.15
	_slack = 0.0
	_run_left = 0.0
	_calm_left = randf_range(0.8, 1.6)
	_splash(6, 60.0)


func reeling() -> bool:
	return _hooked


## Whether the fish is running just now (pulling the tension up).
func running() -> bool:
	return _hooked and _run_left > 0.0


## Moves the reel on by `delta` seconds, with the reel button held or not.
## Returns "caught", "snapped" or "slipped" when it ends, or "".
func reel_step(delta: float, holding: bool) -> String:
	# The fish runs now and then, harder and more often the finer it is.
	if _run_left > 0.0:
		_run_left -= delta
	else:
		_calm_left -= delta
		if _calm_left <= 0.0:
			_run_left = randf_range(0.5, 0.9 + difficulty * 0.8)
			_calm_left = randf_range(1.6 - difficulty, 2.8 - difficulty * 1.2)
	var runs: bool = _run_left > 0.0
	tension += (RISE if holding else -FALL) * delta
	if runs:
		tension += RUN_PULL * (1.0 + 1.7 * difficulty) * delta
		_splash_left -= delta
		if _splash_left <= 0.0:
			_splash_left = 0.45
			_splash(3, 50.0)
			if is_inside_tree():
				Audio.play("step_water", -9.0, 0.15)
	tension = clampf(tension, 0.0, 1.0)
	if tension > RED:
		clean = false
	if tension >= 1.0:
		return "snapped"
	if tension >= ZONE_LOW and tension <= ZONE_HIGH:
		progress += FILL * (1.0 - 0.45 * difficulty) * (0.5 if runs else 1.0) * delta
	elif tension < ZONE_LOW:
		progress = maxf(progress - DRAIN * delta, 0.0)
	_slack = _slack + delta if tension < SLACK_LOW else maxf(_slack - delta * 2.0, 0.0)
	if _slack >= SLACK_SECONDS:
		return "slipped"
	if progress >= 1.0:
		return "caught"
	return ""


func bite_left() -> float:
	if _hooked:
		return 0.0
	return clampf(1.0 - (_elapsed - _bite_at) / BITE_TIME, 0.0, 1.0) if _elapsed >= _bite_at else 0.0


func perfect() -> bool:
	return not _hooked and _elapsed >= _bite_at and _elapsed - _bite_at <= PERFECT_TIME


func escaped() -> bool:
	return not _hooked and _elapsed >= _bite_at + BITE_TIME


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
	if _hooked:
		# Drawn in toward the bank as the catch fills; thrashing on a run.
		var toward := _rod_tip * 0.5 * progress
		return toward + Vector2(sin(_elapsed * (30.0 if running() else 9.0)) * (2.5 if running() else 1.0), 2.0)
	if bite_left() > 0.0:
		# Yanked under, then dragged about.
		var under := clampf((_elapsed - _bite_at) / 0.12, 0.0, 1.0)
		return Vector2(sin(_elapsed * 26.0) * 2.5, 3.0 * under + sin(_elapsed * 28.0) * 1.5)
	# Settling after the splash, then a slow bob; a nibble dips it.
	var settle := maxf(1.0 - since / 0.4, 0.0)
	return Vector2(0.0, sin(since * 4.0) + settle * sin(since * 30.0) * 2.0 + (2.0 if _nibble_left > 0.0 else 0.0))


func _draw() -> void:
	# A hooked fish pulls the float under and the line as tight as the reel.
	var biting: bool = bite_left() > 0.0 or _hooked
	var at := _float_at().round()
	# The line: slack and sagging while it waits, pulled tight on a bite,
	# and trailing behind the float while it flies.
	var sag := 2.0 if casting() else (1.0 if biting else 7.0)
	if _hooked:
		sag = roundf(8.0 * (1.0 - tension))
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
	if biting and not _hooked:
		# The "!": pops up, gold while a hook would be perfect, pale after.
		var pop := clampf((_elapsed - _bite_at) / 0.1, 0.0, 1.0)
		var mark := (at - Vector2(0, 12.0 + 4.0 * pop + roundf(sin(_elapsed * 12.0)))).round()
		var colour := MARK_GOLD if perfect() else MARK_PALE
		draw_rect(Rect2(mark - Vector2(2, 5), Vector2(5, 12)), MARK_EDGE)
		draw_rect(Rect2(mark - Vector2(1, 4), Vector2(3, 6)), colour)
		draw_rect(Rect2(mark + Vector2(-1, 4), Vector2(3, 2)), colour)
