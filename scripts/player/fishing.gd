class_name Fishing
extends Node2D
const PX := preload("res://scripts/effects/pixel_draw.gd")
## One cast at a fishing spot, from the flick of the rod to the fish in the
## bag. Made by the player and hung on the spot while it is fished.
##
## Cast: one flick of the rod sends the float out (the rod is swung once,
## then held still). Wait: the float bobs, with a nibble or two to tempt an
## early pull; pulling too soon scares the fish and the wait grows. Bite:
## the float goes under and a "!" shows; pull (attack or interact) within
## the window or it gets away. Reel: hold to reel in. Holding raises the
## line's tension, letting go eases it, and the catch bar fills while the
## tension sits in the green band. Now and then the fish runs and pulls the
## tension up: ease off or the line snaps. Left slack too long, it slips
## the hook. Finer fish run harder and take longer. A reel that never went
## into the red is a clean catch: a finer fish and more experience.

## Says how the cast ended: "caught", "got_away", "snapped" or "slipped".
signal finished(result: String)

enum Phase { CAST, WAIT, BITE, REEL, DONE }

const CAST_SECONDS := 0.45
## Seconds to pull once it bites, for the easiest fish (finer ones less).
const BITE_WINDOW := 0.85
## Seconds added to the wait by pulling before a bite.
const TOO_SOON := 1.5
## The green band of the tension bar, and where the red starts.
const ZONE_LOW := 0.3
const ZONE_HIGH := 0.75
const RED := 0.88
## Tension gained a second while holding, and lost while letting go.
const RISE := 0.95
const FALL := 0.8
## Tension a running fish adds a second, for the easiest fish.
const RUN_PULL := 0.3
## Catch gained a second in the green band, for the easiest fish.
const FILL := 0.32
## Catch lost a second with the line too slack.
const DRAIN := 0.08
## Below this tension the line is slack; this long slack, it gets free.
const SLACK_LOW := 0.12
const SLACK_SECONDS := 2.2

const LINE_COLOUR := Color(0.88, 0.9, 0.86, 0.75)
const FLOAT_TOP := Color("e0555a")
const FLOAT_BASE := Color("ece0c6")
const FLOAT_EDGE := Color("6a2228")
const RIPPLE := Color(0.85, 0.95, 1.0, 0.7)

var phase := Phase.CAST
## What has bitten: an item id, or "treasure".
var catch := ""
## How hard it fights, 0 (minnow) to 1 (golden carp).
var difficulty := 0.0
var tension := 0.4
## The catch bar, 0 to 1: full and it is landed.
var progress := 0.15
## Whether the tension stayed out of the red the whole reel.
var clean := true
var player: Player
var spot: ResourceNode

var _time_left := CAST_SECONDS
var _wait := 2.0
## Seconds of wait left at which the float nibbles.
var _nibbles: Array[float] = []
var _nibble_left := 0.0
var _slack := 0.0
var _run_left := 0.0
var _calm_left := 1.2
var _splash_left := 0.0
## The first press that started fishing is not a pull: one only counts
## after both buttons have been let go.
var _armed := false
## Where the float lands, relative to the spot.
var _target := Vector2.ZERO
var _rng := RandomNumberGenerator.new()


## How hard a catch fights, 0 to 1, by the fishing level it needs.
static func difficulty_of(item_id: String) -> float:
	if item_id == "treasure":
		return 0.5
	return clampf(GatherDB.fish_level(item_id) / 55.0, 0.0, 1.0)


## Starts a cast that bites after about `wait` seconds.
func start(wait: float) -> void:
	_rng.randomize()
	phase = Phase.CAST
	_time_left = CAST_SECONDS
	_wait = maxf(wait, 0.6)
	_target = Vector2(_rng.randf_range(-10.0, 10.0), _rng.randf_range(-5.0, 5.0))


func _ready() -> void:
	z_as_relative = false
	z_index = 55


func _process(delta: float) -> void:
	if not is_instance_valid(player) or player.state != Player.State.GATHER:
		queue_free()
		return
	var holding := Input.is_action_pressed("attack") or Input.is_action_pressed("interact")
	var pressed := _armed and (Input.is_action_just_pressed("attack") or Input.is_action_just_pressed("interact"))
	if not _armed:
		_armed = not holding
		holding = false
	var result := step(delta, holding, pressed)
	queue_redraw()
	if result != "":
		finished.emit(result)


## Moves the cast on by `delta` seconds, with the pull button held or just
## pressed. Returns how it ended, or "" while it goes on.
func step(delta: float, holding: bool, pressed: bool) -> String:
	_nibble_left = maxf(_nibble_left - delta, 0.0)
	match phase:
		Phase.CAST:
			_time_left -= delta
			if _time_left <= 0.0:
				phase = Phase.WAIT
				_time_left = _wait
				_nibbles.clear()
				for k in _rng.randi_range(0, 2):
					_nibbles.append(_rng.randf_range(0.5, _wait))
				_sound("step_water", -8.0)
		Phase.WAIT:
			if pressed:
				_time_left += TOO_SOON
				_say("Too soon", UITheme.DIM, 11)
				return ""
			var before := _time_left
			_time_left -= delta
			for at: float in _nibbles:
				if before > at and _time_left <= at:
					_nibble_left = 0.25
					_sound("drip", -14.0)
			if _time_left <= 0.0:
				_bite()
		Phase.BITE:
			if pressed:
				_hook()
				return ""
			_time_left -= delta
			if _time_left <= 0.0:
				phase = Phase.DONE
				return "got_away"
		Phase.REEL:
			return _reel(delta, holding)
	return ""


func _bite() -> void:
	if is_instance_valid(spot) and is_instance_valid(player):
		catch = spot.roll_catch(player)
	difficulty = difficulty_of(catch)
	phase = Phase.BITE
	_time_left = BITE_WINDOW - 0.3 * difficulty
	_sound("step_water", -2.0)
	_say("Bite!", UITheme.GOLD, 13)
	if is_instance_valid(player):
		player.shake_camera(1.5)


func _hook() -> void:
	phase = Phase.REEL
	tension = 0.4
	progress = 0.15
	_calm_left = _rng.randf_range(0.8, 1.6)
	_sound("pickup", -10.0)
	_say("Hooked! Hold to reel", UITheme.TEXT, 11)


func _reel(delta: float, holding: bool) -> String:
	# The fish runs now and then, harder and more often the finer it is.
	if _run_left > 0.0:
		_run_left -= delta
	else:
		_calm_left -= delta
		if _calm_left <= 0.0:
			_run_left = _rng.randf_range(0.5, 0.9 + difficulty * 0.8)
			_calm_left = _rng.randf_range(1.6 - difficulty, 2.8 - difficulty * 1.2)
	var running := _run_left > 0.0
	tension += (RISE if holding else -FALL) * delta
	if running:
		tension += RUN_PULL * (1.0 + 1.7 * difficulty) * delta
		_splash_left -= delta
		if _splash_left <= 0.0:
			_splash_left = 0.45
			_sound("step_water", -9.0)
	tension = clampf(tension, 0.0, 1.0)
	if tension > RED:
		clean = false
	if tension >= 1.0:
		phase = Phase.DONE
		return "snapped"
	if tension >= ZONE_LOW and tension <= ZONE_HIGH:
		progress += FILL * (1.0 - 0.45 * difficulty) * (0.5 if running else 1.0) * delta
	elif tension < ZONE_LOW:
		progress = maxf(progress - DRAIN * delta, 0.0)
	_slack = _slack + delta if tension < SLACK_LOW else maxf(_slack - delta * 2.0, 0.0)
	if _slack >= SLACK_SECONDS:
		phase = Phase.DONE
		return "slipped"
	if progress >= 1.0:
		phase = Phase.DONE
		return "caught"
	return ""


## Whether the fish is running just now (pulling the tension up).
func running() -> bool:
	return phase == Phase.REEL and _run_left > 0.0


func _sound(sound: String, volume_db: float) -> void:
	if is_inside_tree():
		Audio.play(sound, volume_db, 0.15)


func _say(words: String, colour: Color, size: int) -> void:
	if is_inside_tree() and is_instance_valid(player):
		DamageNumber.spawn_text(player.get_parent(), player.global_position + Vector2(0, -78), words, colour, size)


## The rod's tip, in world space: up and out on the side of the water.
func _tip_global() -> Vector2:
	var side := 1.0 if global_position.x >= player.global_position.x else -1.0
	return player.global_position + Vector2(16.0 * side, -30.0)


## Where the float is now, relative to the spot.
func _float_point(tip: Vector2) -> Vector2:
	if phase == Phase.CAST:
		var share := 1.0 - clampf(_time_left / CAST_SECONDS, 0.0, 1.0)
		return tip.lerp(_target, share) + Vector2(0, -sin(share * PI) * 28.0)
	var t := Time.get_ticks_msec() / 1000.0
	var at := _target
	if phase == Phase.REEL:
		# Drawn in toward the bank as the catch bar fills; thrashing on a run.
		at = _target.lerp(_target.lerp(tip, 0.5), progress)
		at += Vector2(sin(t * (30.0 if running() else 9.0)) * (2.0 if running() else 1.0), 0)
	elif phase == Phase.WAIT:
		at.y += sin(t * 3.0) + (2.0 if _nibble_left > 0.0 else 0.0)
	return at.round()


func _draw() -> void:
	if not is_instance_valid(player):
		return
	var tip := to_local(_tip_global())
	var bob := _float_point(tip)
	# The line sags when slack and draws tight under tension.
	var sag := 10.0
	if phase == Phase.REEL:
		sag = 12.0 * (1.0 - tension)
	elif phase == Phase.BITE:
		sag = 3.0
	var mid := (tip + bob) / 2.0 + Vector2(0, sag)
	var points := PackedVector2Array()
	for k in 9:
		var share := k / 8.0
		points.append(tip.lerp(mid, share).lerp(mid.lerp(bob, share), share))
	PX.polyline(self, points, LINE_COLOUR, 1.0)
	var t := Time.get_ticks_msec() / 1000.0
	if phase in [Phase.WAIT, Phase.BITE, Phase.REEL]:
		var ring := fposmod(t * (2.5 if phase != Phase.WAIT else 0.8), 1.0)
		draw_set_transform(bob + Vector2(0, 2), 0.0, Vector2(1.0, 0.5))
		PX.arc(self, Vector2.ZERO, 3.0 + ring * 8.0, 0.0, TAU, 16, Color(RIPPLE, RIPPLE.a * (1.0 - ring)), 1.0)
		draw_set_transform(Vector2.ZERO)
	if phase in [Phase.CAST, Phase.WAIT]:
		# The float: red cap, pale base, a dark red rim.
		draw_rect(Rect2(bob.x - 2.0, bob.y - 4.0, 5.0, 6.0), FLOAT_EDGE)
		draw_rect(Rect2(bob.x - 1.0, bob.y - 3.0, 3.0, 2.0), FLOAT_TOP)
		draw_rect(Rect2(bob.x - 1.0, bob.y - 1.0, 3.0, 2.0), FLOAT_BASE)
	if phase == Phase.BITE:
		# Under: a "!" over where it went down.
		var top := bob + Vector2(0, -16.0 - roundf(sin(t * 12.0)))
		draw_rect(Rect2(top.x - 2.0, top.y - 1.0, 4.0, 10.0), FLOAT_EDGE)
		draw_rect(Rect2(top.x - 1.0, top.y, 2.0, 5.0), UITheme.GOLD)
		draw_rect(Rect2(top.x - 1.0, top.y + 6.0, 2.0, 2.0), UITheme.GOLD)
	if phase == Phase.REEL:
		_draw_meter(t)


## The tension bar over the player's head, with the catch bar under it.
func _draw_meter(t: float) -> void:
	var width := 56.0
	var height := 7.0
	var at := to_local(player.global_position + Vector2(0, -66)).round()
	if running():
		at.x += roundf(sin(t * 50.0))
	var left := at.x - width / 2.0
	var top := at.y - height / 2.0
	var frame := Rect2(left - 2.0, top - 2.0, width + 4.0, height + 8.0)
	draw_rect(frame, Color(0.03, 0.04, 0.07, 0.9))
	draw_rect(frame, Color("8a683a"), false, 1.0)
	draw_rect(Rect2(left + ZONE_LOW * width, top, (ZONE_HIGH - ZONE_LOW) * width, height), Color(UITheme.GOOD, 0.85))
	draw_rect(Rect2(left + RED * width, top, (1.0 - RED) * width, height), Color(UITheme.BAD, 0.9))
	var x := roundf(left + tension * width)
	draw_rect(Rect2(x - 1.0, top - 2.0, 2.0, height + 4.0), UITheme.BAD if running() else Color.WHITE)
	# The catch bar: full and it is landed.
	draw_rect(Rect2(left, top + height + 2.0, width, 3.0), Color(0.3, 0.3, 0.34))
	draw_rect(Rect2(left, top + height + 2.0, roundf(width * clampf(progress, 0.0, 1.0)), 3.0), UITheme.GOLD)
