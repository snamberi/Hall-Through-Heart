class_name BossBrain
extends RefCounted
const PX := preload("res://scripts/effects/pixel_draw.gd")
const SharedWorld := preload("res://scripts/net/net_world.gd")
## How a world boss fights: it walks at the player and picks a move from its
## list, each with a clear warning drawn on the ground first. At two thirds
## and one third of its health it gains new moves and grows faster.

var boss_id := ""
var data: Dictionary
var phase := 1
var moves: Array = []

var _enemy: Enemy
var _move := ""
## "telegraph" (warning drawn), "act" (the move plays out), "rest", "walk".
var _stage := "walk"
var _time := 0.0
var _rest := 1.5
var _aim := Vector2.ZERO
var _target_point := Vector2.ZERO
var _meteors: Array = []
var _ground_hazards: Array[HazardZone] = []
var _spiral_angle := 0.0
var _shots_left := 0
var _shot_timer := 0.0
var _hit_done := false
## A boss with its own pattern (BossDB "pattern") fights through it in order,
## its later phases adding to it; a move marked "+" follows the last at once.
var _pattern: Array = []
var _step := 0
var _chase_left := 2.5
## The fissure: the ground splitting in a line ahead of the boss.
var _fissure := {}
## The animation the boss's own sheet plays (BossDB "art"): its name, how
## long it should take, a number that changes whenever it starts again, and
## how long it has left.
var _anim := ""
var _anim_seconds := 0.0
var _anim_serial := 0
var _anim_left := 0.0


func _init(enemy: Enemy, id: String) -> void:
	_enemy = enemy
	boss_id = id
	data = BossDB.BOSSES[id]
	moves = (data["attacks"] as Array).duplicate()
	_pattern = (data.get("pattern", []) as Array).duplicate()


## What the boss's own sheet should show now: [name, seconds, serial], or
## [] to let it walk and stand as any monster does.
func animation() -> Array:
	return [] if _anim == "" else [_anim, _anim_seconds, _anim_serial]


func _show(row: String, seconds: float) -> void:
	if not data.has("art"):
		return
	_anim = row
	_anim_seconds = seconds
	_anim_left = seconds
	_anim_serial += 1


## Holds the first frame of a row (the boss asleep before its entrance).
func hold(row: String) -> void:
	_show(row, 99999.0)


## Its entrance, played over this many seconds (the intro cinematic).
func play_intro(seconds: float) -> void:
	_show("intro", seconds)
	_anim_left = seconds + 0.4


func has_own_art() -> bool:
	return data.has("art")


func speed_scale() -> float:
	return 1.0 + 0.2 * (phase - 1) + (0.1 if revived else 0.0)


func physics(delta: float) -> void:
	var e := _enemy
	var target := e.target
	var has_target: bool = target != null and not target.is_dead()
	if has_target and e.global_position.distance_squared_to(target.global_position) <= 900.0 * 900.0:
		e.lock_boss_health()
	_check_phase()
	if _anim != "":
		_anim_left -= delta
		if _anim_left <= 0.0 and _stage in ["walk", "rest"]:
			_anim = ""
	if not has_target or e.global_position.distance_to(target.global_position) > 900.0:
		e.velocity = e.velocity.move_toward(Vector2.ZERO, 800.0 * delta)
		return
	var to_target := target.global_position - e.global_position
	_time -= delta * speed_scale()
	match _stage:
		"walk":
			e.velocity = to_target.normalized() * e._speed * 0.75 * speed_scale() if to_target.length() > 70.0 else Vector2.ZERO
			_rest -= delta * speed_scale()
			if _rest <= 0.0:
				if _pattern.is_empty():
					_begin(moves.pick_random(), to_target)
				else:
					var next := _peek()
					# A close blow waits until it is close enough, a while.
					if next in CLOSE and to_target.length() > 175.0 and _chase_left > 0.0:
						_chase_left -= delta
						e.velocity = to_target.normalized() * e._speed * 1.15 * speed_scale()
					else:
						_step += 1
						_begin(next, to_target)
		"telegraph":
			e.velocity = Vector2.ZERO
			if _time <= 0.0:
				_act(to_target)
		"act":
			_play(delta, to_target)
		"rest":
			e.velocity = e.velocity.move_toward(Vector2.ZERO, 1200.0 * delta)
			if _time <= 0.0:
				_stage = "walk"
				_rest = 0.0 if _chained() else randf_range(0.6, 1.4) / speed_scale()
	_update_meteors(delta)
	e.queue_redraw()


## Whether this boss gets its second life, and has not used it yet.
var revived := false


func can_revive() -> bool:
	return not revived and not echo and not _enemy.no_revive and BossDB.REVIVES.has(boss_id)


## An echo of this boss (EightEchoes): it starts with its second phase's
## moves and its faster pace, and when desperate it also takes up the moves
## its second life would have had. It has no second life of its own.
var echo := false


func make_echo() -> void:
	echo = true
	phase = 2
	moves.append_array(data.get("phase2", []))
	_pattern.append_array(data.get("pattern2", []))


## The boss falls, and rises again: full health, a new name and colour, a
## burst of light, and harder moves for the second fight.
func revive() -> void:
	revived = true
	var info: Dictionary = BossDB.REVIVES[boss_id]
	var e := _enemy
	e.health.current = e.health.max_health
	e.health.changed.emit(e.health.current, e.health.max_health)
	e.revive_shield = 2.8
	moves.append_array(info["moves"])
	if not _pattern.is_empty():
		for move: String in info["moves"]:
			_pattern.append(move)
			_pattern.append("+cleave" if "cleave" in moves else "+" + move)
	phase = 3
	_clear_ground_hazards()
	e.display_name = info["name"]
	e.rise_again(info["tint"])
	RingBurst.spawn(e.get_parent(), e.global_position + Vector2(0, -20), data["color"], 220.0)
	LightPillar.spawn(e.get_parent(), e.global_position, data["color"])
	if e.target:
		e.target.shake_camera(10.0)
	Events.announcement.emit("%s RISES AGAIN" % str(data["name"]).to_upper(), info["name"])
	_finish(2.5)


## Moves that must be near to land.
const CLOSE := ["cleave", "slam"]
const CLEAVE_REACH := 185.0
const CLEAVE_HALF := deg_to_rad(75.0)
const FISSURE_STEPS := 11
const FISSURE_GAP := 40.0


func _peek() -> String:
	return str(_pattern[_step % _pattern.size()]).trim_prefix("+")


func _chained() -> bool:
	return not _pattern.is_empty() and str(_pattern[_step % _pattern.size()]).begins_with("+")


func _check_phase() -> void:
	var share := _enemy.health.current / _enemy.health.max_health
	var wanted := 3 if share < 0.34 else 2 if share < 0.67 else 1
	if wanted > phase:
		for unlocked in range(phase + 1, wanted + 1):
			moves.append_array(data.get("phase%d" % unlocked, []))
			_pattern.append_array(data.get("pattern%d" % unlocked, []))
		phase = wanted
		if echo and phase == 3 and BossDB.REVIVES.has(boss_id):
			for move: String in BossDB.REVIVES[boss_id]["moves"]:
				if not move in moves:
					moves.append(move)
					if not _pattern.is_empty():
						_pattern.append(move)
		_clear_ground_hazards()
		_enemy.velocity = Vector2.ZERO
		_enemy._visual.modulate = _enemy._tint
		_finish(0.65 * speed_scale())
		# The Heart's chamber tells its own phases.
		if not data.get("finale", false):
			Events.announcement.emit(_enemy.display_name.to_upper(), "grows furious" if phase == 2 else "is desperate")
		RingBurst.spawn(_enemy.get_parent(), _enemy.global_position + Vector2(0, -20), data["color"], 160.0)
		if is_instance_valid(_enemy.target):
			_enemy.target.shake_camera(8.0)


func _clear_ground_hazards() -> void:
	for zone in _ground_hazards:
		if is_instance_valid(zone):
			zone.retire()
	_ground_hazards.clear()
	_meteors.clear()
	if SharedWorld.current:
		SharedWorld.current.share_strike(_enemy, {"k": "retire_clouds"})


func track_hazard(zone: HazardZone) -> void:
	_ground_hazards = _ground_hazards.filter(is_instance_valid)
	_ground_hazards.append(zone)


func charge_left() -> float:
	return maxf(_time / speed_scale(), 0.0) if _stage == "act" and _move == "charge" and not _hit_done else 0.0


func _begin(move: String, to_target: Vector2) -> void:
	_move = move
	_stage = "telegraph"
	_aim = to_target.normalized()
	_target_point = _enemy.target.global_position
	_hit_done = false
	_time = {"slam": 0.9, "charge": 0.75, "summon": 0.8, "volley": 0.6, "spiral": 0.6, "meteor": 0.5, "pools": 0.6, "nova": 1.2, "teleport": 0.5,
		"cleave": 0.75, "fissure": 0.95}.get(move, 0.7)
	_chase_left = 2.5
	_enemy._visual.modulate = Color(1.6, 0.7, 0.7) if not has_own_art() else Color(1.25, 0.95, 1.0)
	# It turns to face what it means to hit.
	if absf(_aim.x) > 0.05:
		_enemy._visual.scale.x = absf(_enemy._visual.scale.x) * signf(_aim.x)
	var row := str(data.get("rows", {}).get(move, ""))
	_show(row + "_windup" if row != "" else "windup", _time / speed_scale())


func _act(to_target: Vector2) -> void:
	var e := _enemy
	e._visual.modulate = e._tint
	_stage = "act"
	var row := str(data.get("rows", {}).get(_move, ""))
	_show(row if row != "" else "lunge", {"cleave": 0.5, "fissure": 0.6, "slam": 0.6, "nova": 0.6, "charge": 0.55}.get(_move, 0.8))
	match _move:
		"cleave":
			# A wide sweep in front: everything in the arc is struck.
			# Measured on the ground as the warning was drawn (flattened).
			var to := e.target.global_position - e.global_position
			to.y /= 0.7
			var aim := Vector2(_aim.x, _aim.y / 0.7)
			if to.length() <= CLEAVE_REACH and absf(to.angle_to(aim)) <= CLEAVE_HALF:
				e._hit_target(e._current_damage() * 1.5)
				HitSpark.spawn(e.get_parent(), e.target.global_position + Vector2(0, -16), data["color"], true)
			e.target.shake_camera(5.0)
			_finish(0.25 if _chained() else 0.75)
		"fissure":
			_fissure = {"origin": e.global_position + _aim * 30.0, "dir": _aim, "step": 0, "timer": 0.0}
			e.target.shake_camera(9.0)
			RingBurst.spawn(e.get_parent(), e.global_position + _aim * 40.0, data["color"], 90.0)
		"slam":
			_ring_damage(e.global_position, 0.0, 140.0, 1.4)
			e.target.shake_camera(7.0)
			_finish(0.8)
		"charge":
			_time = 0.55
			e.velocity = _aim * 760.0
		"summon":
			for i in 2 + phase:
				e.call_minion()
			RingBurst.spawn(e.get_parent(), e.global_position, data["color"], 120.0)
			_finish(1.0)
		"volley":
			var count := 10 + 4 * phase
			for i in count:
				_shoot(Vector2.from_angle(TAU * i / count + randf() * 0.2))
			_finish(0.9)
		"spiral":
			_shots_left = 18 + 6 * phase
			_shot_timer = 0.0
		"meteor":
			for i in 2 + 2 * phase:
				var spot := e.target.global_position + (Vector2.from_angle(randf() * TAU) * randf_range(0.0, 120.0) if i > 0 else Vector2.ZERO)
				_meteors.append({"at": spot, "time": 1.1})
			_finish(0.6)
		"pools":
			for i in 3:
				var spot := e.target.global_position + Vector2.from_angle(randf() * TAU) * randf_range(0.0, 90.0)
				e._spawn_ground_hazard(spot, 60.0, 6.0, data["color"], {"status": "poison", "duration": 3.0, "power": 0.3}, e._damage * 0.6)
			_finish(0.8)
		"nova":
			# Everything outside a small ring round the boss is struck: get close.
			_ring_damage(e.global_position, 90.0, 300.0, 1.2)
			RingBurst.spawn(e.get_parent(), e.global_position, data["color"], 300.0)
			_finish(1.0)
		"teleport":
			RingBurst.spawn(e.get_parent(), e.global_position + Vector2(0, -20), data["color"], 60.0)
			e.global_position = e.target.global_position - to_target.normalized() * 110.0
			RingBurst.spawn(e.get_parent(), e.global_position + Vector2(0, -20), data["color"], 60.0)
			_move = "slam"
			_stage = "telegraph"
			_time = 0.45
			_target_point = e.target.global_position


func _play(delta: float, _to_target: Vector2) -> void:
	var e := _enemy
	match _move:
		"fissure":
			e.velocity = Vector2.ZERO
			_fissure["timer"] = float(_fissure["timer"]) - delta
			while float(_fissure["timer"]) <= 0.0 and int(_fissure["step"]) < FISSURE_STEPS:
				_fissure["timer"] = float(_fissure["timer"]) + 0.05
				_fissure["step"] = int(_fissure["step"]) + 1
				var at: Vector2 = _fissure["origin"] + _fissure["dir"] * FISSURE_GAP * float(_fissure["step"])
				RingBurst.spawn(e.get_parent(), at, data["color"], 34.0)
				if int(_fissure["step"]) % 2 == 0:
					HitSpark.spawn(e.get_parent(), at + Vector2(0, -6), data["color"], false)
				if not _hit_done and e.target.global_position.distance_to(at) < 38.0:
					_hit_done = true
					e._hit_target(e._current_damage() * 1.35)
			if int(_fissure["step"]) >= FISSURE_STEPS:
				_finish(0.3 if _chained() else 1.0)
		"charge":
			e.velocity = _aim * 760.0
			if not _hit_done and e.global_position.distance_to(e.target.global_position) < e.body_radius + 20.0:
				_hit_done = true
				e._hit_target(e._current_damage() * 1.3)
			if _time <= 0.0:
				_finish(1.35 * speed_scale())
		"spiral":
			e.velocity = Vector2.ZERO
			_shot_timer -= delta
			while _shot_timer <= 0.0 and _shots_left > 0:
				_shot_timer += 0.06
				_shots_left -= 1
				_spiral_angle += 0.45
				_shoot(Vector2.from_angle(_spiral_angle))
				_shoot(Vector2.from_angle(_spiral_angle + PI))
			if _shots_left <= 0:
				_finish(1.55 * speed_scale())
		_:
			_finish(0.6)


func _finish(rest: float) -> void:
	_stage = "rest"
	_time = rest
	# The next in its pattern, when it follows at once.
	if _chained():
		_rest = 0.0
	if _move == "charge":
		_anim = ""


func _shoot(direction: Vector2) -> void:
	var attack := {"speed": 300.0, "sprite": 2, "color": data["color"]}
	EnemyProjectile.fire(_enemy, _enemy.target, attack, _enemy._current_damage() * 0.6, direction)


## Hurts the player if they stand between two radii of a point.
func _ring_damage(center: Vector2, inner: float, outer: float, multiplier: float) -> void:
	var distance := _enemy.target.global_position.distance_to(center)
	if distance >= inner and distance <= outer:
		_enemy._hit_target(_enemy._current_damage() * multiplier)


func _update_meteors(delta: float) -> void:
	for meteor: Dictionary in _meteors:
		meteor["time"] -= delta
		if meteor["time"] <= 0.0:
			RingBurst.spawn(_enemy.get_parent(), meteor["at"], data["color"], 70.0)
			HitSpark.spawn(_enemy.get_parent(), meteor["at"] + Vector2(0, -8), data["color"], true)
			if _enemy.target.global_position.distance_to(meteor["at"]) < 64.0:
				_enemy._hit_target(_enemy._current_damage() * 1.1)
	_meteors = _meteors.filter(func(m: Dictionary) -> bool: return m["time"] > 0.0)


## Warnings on the ground, in the enemy's own space.
func draw() -> void:
	var e := _enemy
	var color: Color = data["color"]
	# With a colour-blind setting, warnings use a colour that stands out.
	if GameSettings.colorblind != "off":
		color = Enemy.telegraph_color()
	# A smouldering aura under the boss, brighter as it grows desperate.
	var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 220.0)
	e.draw_set_transform(Vector2(0, 2), 0.0, Vector2(1.0, 0.42))
	PX.disc(e, Vector2.ZERO, e.body_radius + 26.0, Color(color, 0.08 + 0.05 * phase + 0.05 * pulse))
	PX.arc(e, Vector2.ZERO, e.body_radius + 26.0 + 4.0 * pulse, 0.0, TAU, 40, Color(color, 0.55), 2.0)
	for k in 6:
		var angle := Time.get_ticks_msec() / 900.0 + TAU * k / 6.0
		PX.disc(e, Vector2.from_angle(angle) * (e.body_radius + 26.0), 3.0, Color(color, 0.8))
	e.draw_set_transform(Vector2.ZERO)
	for meteor: Dictionary in _meteors:
		var at: Vector2 = e.to_local(meteor["at"])
		var fill: float = 1.0 - meteor["time"] / 1.1
		e.draw_set_transform(at, 0.0, Vector2(1.0, 0.7))
		PX.disc(e, Vector2.ZERO, 64.0 * fill, Color(color, 0.25))
		PX.arc(e, Vector2.ZERO, 64.0, 0.0, TAU, 32, Color(color, 0.9), 2.0)
		e.draw_set_transform(Vector2.ZERO)
	if _stage == "act" and _move == "fissure" and not _fissure.is_empty():
		# The split in the ground, as far as it has run.
		var origin: Vector2 = e.to_local(_fissure["origin"])
		var dir: Vector2 = _fissure["dir"]
		var reach := FISSURE_GAP * float(_fissure["step"])
		var side := dir.orthogonal()
		var last := origin
		for k in int(reach / 10.0):
			var next := origin + dir * (k + 1) * 10.0 + side * (3.0 if k % 2 == 0 else -3.0)
			PX.line(e, last, next, Color(color.darkened(0.5), 0.9), 3.0)
			PX.line(e, last, next, Color(color.lightened(0.3), 0.95), 1.0)
			last = next
	if _stage != "telegraph":
		return
	match _move:
		"cleave":
			e.draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.7))
			var aim := Vector2(_aim.x, _aim.y / 0.7).normalized()
			var points := PackedVector2Array([Vector2.ZERO])
			for k in 17:
				points.append(Vector2.from_angle(aim.angle() - CLEAVE_HALF + CLEAVE_HALF * 2.0 * k / 16.0) * CLEAVE_REACH)
			var fill := 1.0 - clampf(_time / 0.75, 0.0, 1.0)
			PX.poly(e, points, Color(color, 0.12 + 0.14 * fill))
			PX.arc(e, Vector2.ZERO, CLEAVE_REACH, aim.angle() - CLEAVE_HALF, aim.angle() + CLEAVE_HALF, 24, Color(color, 0.9), 2.5)
			PX.arc(e, Vector2.ZERO, CLEAVE_REACH * fill, aim.angle() - CLEAVE_HALF, aim.angle() + CLEAVE_HALF, 24, Color(color, 0.6), 2.0)
			e.draw_set_transform(Vector2.ZERO)
		"fissure":
			var length := FISSURE_GAP * FISSURE_STEPS + 30.0
			var end := _aim * length
			var side := _aim.orthogonal() * 34.0
			PX.poly(e, PackedVector2Array([side, end + side, end - side, -side]), Color(color, 0.18))
			PX.line(e, side, end + side, Color(color, 0.85), 2.0)
			PX.line(e, -side, end - side, Color(color, 0.85), 2.0)
			var fill := 1.0 - clampf(_time / 0.95, 0.0, 1.0)
			PX.line(e, Vector2.ZERO, end * fill, Color(color.lightened(0.3), 0.9), 3.0)
		"slam":
			e.draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.7))
			PX.disc(e, Vector2.ZERO, 140.0, Color(color, 0.18))
			PX.arc(e, Vector2.ZERO, 140.0, 0.0, TAU, 40, Color(color, 0.9), 2.5)
			e.draw_set_transform(Vector2.ZERO)
		"charge":
			var end := _aim * 420.0
			var side := _aim.orthogonal() * 22.0
			PX.poly(e, PackedVector2Array([side, end + side, end - side, -side]), Color(color, 0.22))
			PX.line(e, Vector2.ZERO, end, Color(color, 0.9), 2.0)
		"nova":
			e.draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.7))
			PX.arc(e, Vector2.ZERO, 300.0, 0.0, TAU, 64, Color(color, 0.9), 3.0)
			PX.arc(e, Vector2.ZERO, 90.0, 0.0, TAU, 32, Color(Enemy.safe_color(), 0.9), 2.5)
			PX.disc(e, Vector2.ZERO, 90.0, Color(Enemy.safe_color(), 0.12))
			e.draw_set_transform(Vector2.ZERO)
		_:
			e.draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.7))
			PX.arc(e, Vector2.ZERO, e.body_radius + 20.0, 0.0, TAU * (1.0 - _time), 32, Color(color, 0.9), 3.0)
			e.draw_set_transform(Vector2.ZERO)
