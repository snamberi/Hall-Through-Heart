class_name PathMark
extends Node2D
## An evolution path's mark on the player, drawn in whole pixels in the
## path's colour: one part at the first stage, another at each stage after,
## and all of them brighter at the fourth (see EvolutionPowers for which
## parts each path wears). Parts that belong in front of the figure (eyes,
## halo, crown, horns, orbiting lights, motes, sparks, a trail) are drawn
## here; those behind it (wings, a glow and runes on the ground, low mist)
## on a child set under the figure. Redrawn some 20 times a second.

var _player: Player
var _back: Node2D
var _time := 0.0
var _redraw_left := 0.0
## Specks left behind while walking: [world position, life]
var _trail: Array = []
## Rising motes and sparks: [offset, life, speed]
var _motes: Array = []
var _last := Vector2.INF


func setup(player: Player) -> void:
	_player = player
	z_index = 5
	_back = Node2D.new()
	# Behind the figure (which stands at 0), above the ground.
	_back.z_as_relative = false
	_back.z_index = -1
	_back.draw.connect(_draw_back)
	add_child(_back)


func _parts() -> Array:
	if _player.evolution_path < 0 or _player.evolution_stage <= 0:
		return []
	var powers := EvolutionPowers.of(_player.race(), _player.evolution_path)
	if powers.is_empty():
		return []
	return (powers["mark"][0] as Array).slice(0, _player.evolution_stage)


func _colour() -> Color:
	var powers := EvolutionPowers.of(_player.race(), _player.evolution_path)
	return powers["mark"][1] if not powers.is_empty() else Color.WHITE


func _process(delta: float) -> void:
	if _player == null:
		return
	_time += delta
	var parts := _parts()
	visible = not parts.is_empty() and not _player.is_dead()
	if not visible:
		return
	var strength := 1.0 if _player.evolution_stage >= 4 else 0.7
	if "trail" in parts and _last != Vector2.INF and _player.global_position.distance_to(_last) > 6.0:
		_trail.append([_player.global_position + Vector2(randf_range(-5, 5), randf_range(-2, 2)), 0.8])
		_last = _player.global_position
	elif _last == Vector2.INF:
		_last = _player.global_position
	for speck: Array in _trail:
		speck[1] = float(speck[1]) - delta
	_trail = _trail.filter(func(s: Array) -> bool: return float(s[1]) > 0.0)
	var rate := (4.0 if "motes" in parts else 0.0) + (3.0 if "sparks" in parts else 0.0)
	if randf() < rate * strength * delta * GameSettings.particles and _motes.size() < 24:
		_motes.append([Vector2(randf_range(-10, 10), randf_range(-30, -6)), 1.0, randf_range(14.0, 26.0)])
	for mote: Array in _motes:
		mote[0] = (mote[0] as Vector2) + Vector2(0, -float(mote[2]) * delta)
		mote[1] = float(mote[1]) - delta
	_motes = _motes.filter(func(m: Array) -> bool: return float(m[1]) > 0.0)
	_redraw_left -= delta
	if _redraw_left <= 0.0:
		_redraw_left = 0.05
		queue_redraw()
		_back.queue_redraw()


func _draw() -> void:
	var parts := _parts()
	if parts.is_empty():
		return
	var colour := _colour()
	var bright := colour.lightened(0.45)
	var full: bool = _player.evolution_stage >= 4
	var alpha := 1.0 if full else 0.8
	var facing := -1.0 if _player.facing.x < 0.0 else 1.0
	var pulse := 0.65 + 0.35 * sin(_time * 3.0)
	for part: String in parts:
		match part:
			"eyes":
				for k in [-1.0, 1.0]:
					draw_rect(Rect2(Vector2(roundf(facing * 2.0 + k * 2.5) - 0.5, -27), Vector2(2, 1)), Color(bright, alpha * pulse))
			"halo":
				var y := -41.0 + roundf(sin(_time * 1.6))
				for k in 14:
					var angle := TAU * k / 14.0
					draw_rect(Rect2(Vector2(roundf(cos(angle) * 8.0), roundf(y + sin(angle) * 2.5)), Vector2(1, 1)), Color(bright, alpha))
			"crown":
				var y := -42.0
				draw_rect(Rect2(-6, y, 13, 2), Color(colour.darkened(0.2), alpha))
				for x in [-6, -1, 4]:
					draw_rect(Rect2(x, y - 3 - (1 if x == -1 else 0), 3, 3), Color(colour, alpha))
					draw_rect(Rect2(x + 1, y - 3 - (1 if x == -1 else 0), 1, 1), Color(bright, alpha))
			"horns":
				for k: float in [-1.0, 1.0]:
					var base := Vector2(k * 5.0, -36.0)
					draw_rect(Rect2(base + Vector2(k * 0.0 - 1, 0), Vector2(2, 2)), Color(colour.darkened(0.3), alpha))
					draw_rect(Rect2(base + Vector2(k * 1.0 - 1, -2), Vector2(2, 2)), Color(colour, alpha))
					draw_rect(Rect2(base + Vector2(k * 2.0 - (1 if k < 0 else 0), -4), Vector2(1, 2)), Color(bright, alpha))
			"orbit":
				var count := 3 if full else 2
				for k in count:
					var angle := _time * 2.2 + TAU * k / count
					var spot := Vector2(roundf(cos(angle) * 16.0), roundf(-14.0 + sin(angle) * 5.0))
					if sin(angle) > 0.0:
						draw_rect(Rect2(spot - Vector2(1, 1), Vector2(3, 3)), Color(colour, alpha))
						draw_rect(Rect2(spot - Vector2(1, 1), Vector2(1, 1)), Color(bright, alpha))
	# Motes and sparks rising off the body.
	for mote: Array in _motes:
		var at: Vector2 = (mote[0] as Vector2).round()
		var fade := float(mote[1])
		draw_rect(Rect2(at, Vector2(1, 2 if "motes" in parts else 1)), Color(bright, 0.85 * fade * alpha))
		if "sparks" in parts and fade > 0.7:
			draw_rect(Rect2(at + Vector2(-1, 0), Vector2(3, 1)), Color(1, 1, 1, 0.5 * fade))
	# The trail, in the world behind you.
	for speck: Array in _trail:
		var at := ((speck[0] as Vector2) - global_position).round()
		draw_rect(Rect2(at, Vector2(2, 1)), Color(colour, 0.6 * float(speck[1])))


func _draw_back() -> void:
	var parts := _parts()
	if parts.is_empty():
		return
	var colour := _colour()
	var bright := colour.lightened(0.4)
	var full: bool = _player.evolution_stage >= 4
	var alpha := 1.0 if full else 0.75
	for part: String in parts:
		match part:
			"wings":
				# A feathered wing from each shoulder: rows that reach out and
				# up, longest near the top, each ending in a bright feather tip,
				# lifting and falling with the beat.
				var flap := roundf(sin(_time * 5.0) * 2.0)
				for k: float in [-1.0, 1.0]:
					for row in 8:
						var reaches: Array[int] = [7, 11, 14, 15, 14, 12, 9, 5]
						var reach: int = reaches[row]
						var y := -26.0 + row * 2.0 - (flap if row < 4 else flap * 0.5)
						var x0 := 3.0
						var lift := roundf((reach - 4) * 0.25)
						for step in reach:
							var x: float = x0 + step
							@warning_ignore("integer_division")
							var yy := y - (lift if step > reach / 2 else 0.0)
							var tip: bool = step >= reach - 2
							_back.draw_rect(Rect2(Vector2(k * x - (1.0 if k < 0.0 else 0.0), yy), Vector2(1, 2)), Color(bright if tip else colour, (0.95 if tip else 0.75) * alpha))
					# The wing's leading edge, darker.
					_back.draw_rect(Rect2(Vector2(k * 3.0 - (1.0 if k < 0.0 else 0.0), -27.0 - flap), Vector2(1, 6)), Color(colour.darkened(0.35), alpha))
			"aura":
				var wide := 16.0 + (4.0 if full else 0.0)
				var deep := 6.0
				var beat := 0.5 + 0.5 * sin(_time * 2.4)
				for dy in range(-int(deep), int(deep) + 1):
					var half := floorf(wide * sqrt(maxf(1.0 - pow(dy / deep, 2.0), 0.0)))
					_back.draw_rect(Rect2(-half, dy + 1, half * 2.0 + 1.0, 1), Color(colour, (0.08 + 0.08 * beat) * alpha))
			"runes":
				for k in 6:
					var angle := TAU * k / 6.0 - _time * 0.5
					var at := Vector2(cos(angle) * 20.0, 1.0 + sin(angle) * 7.0).round()
					_back.draw_rect(Rect2(at + Vector2(-1, 0), Vector2(3, 1)), Color(bright, 0.75 * alpha))
					_back.draw_rect(Rect2(at + Vector2(0, -1), Vector2(1, 3)), Color(bright, 0.75 * alpha))
			"mist":
				for k in 10:
					var angle := TAU * k / 10.0 + _time * 0.8
					var at := Vector2(cos(angle) * (12.0 + 3.0 * sin(_time + k)), 1.0 + sin(angle) * 4.0).round()
					_back.draw_rect(Rect2(at, Vector2(3, 1)), Color(colour, 0.35 * alpha))
