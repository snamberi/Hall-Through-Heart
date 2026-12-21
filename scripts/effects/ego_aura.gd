class_name EgoAura
extends Node2D
## Pride made visible, and impossible to miss: the higher the Ego, the
## stronger the aura. From Proud upward:
##   - a flame of pride burning up behind the body to a point over the
##     head: torn night-blue spikes outside, red spikes stacked inside them,
##     a red glow splashed on the ground at the feet, thin embers rising;
##     taller, wider and redder with each tier;
##     its spikes flare out from the feet before shooting up, the left
##     side taller and wilder; a broken ring of energy runs round the feet
##     and threads of it wind up round the body, passing in front;
##   - the edges of the armour and helmet catch its red light;
##   - sparks of it rising off the body, more and faster when Vainglorious;
##   - at Unbound (a full bar), the air round the player wavers with heat lines.
## The flame is a frame animation drawn by hand, one row per tier
## (tools/fx_own.py ego_aura, assets/effects/ego_aura.png), and what of it
## passes before the body is a second sheet in step with it
## (ego_aura_front.png); the sparks and heat lines are whole pixels drawn
## some 20 times a second. The flame is set behind the player; the front
## sheet and the sparks over them.

var _player: Player
var _time := 0.0
var _flame: FxSheet
var _front: FxSheet
var _animator: PlayerAnimator
var _lit := false
var _redraw_left := 0.0
## Sparks: [x, height, speed, life]
var _sparks: Array = []


func setup(player: Player) -> void:
	_player = player
	z_index = 5
	position = Vector2(0, -36)
	# Behind the body (5 - 6: one step under the player), the frame's
	# ground row (88 of 96) at the player's feet, 36 pixels under here.
	_flame = FxSheet.make(FxSheet.EGO_AURA, 4, 0, 10.0)
	_flame.z_index = -6
	_flame.position = Vector2(0, -4)
	add_child(_flame)
	_front = FxSheet.make(FxSheet.EGO_AURA_FRONT, 4, 0, 10.0)
	_front._time = _flame._time
	_front.position = _flame.position
	add_child(_front)


## The flame's strength: 0 when Humble, 1 (Proud) to 4 (Vainglorious and
## Unbound share the tallest flame).
const FLAME_OF_TIER: Array[int] = [0, 1, 2, 3, 4, 4]


func _tier() -> int:
	if _player.ego == null:
		return 0
	return FLAME_OF_TIER[_player.ego.tier_index()]


func _heat() -> float:
	return _player.ego.heat() if _player.ego else 0.0


func _colour() -> Color:
	return Color(0.84, 0.07, 0.17).lerp(Color(1.0, 0.19, 0.24), _heat())


func _process(delta: float) -> void:
	_time += delta
	var tier := _tier()
	var showing: bool = tier >= 1 and not _player.is_dead()
	visible = showing
	if not showing:
		_sparks.clear()
		if _lit:
			_light_gear(Color(0, 0, 0, 0))
		return
	_flame.set_row(tier - 1)
	_front.set_row(tier - 1)
	# Sparks rise off the body, more of them the prouder.
	var rates: Array[float] = [0.0, 3.0, 7.0, 14.0, 24.0]
	var rate: float = rates[tier] * GameSettings.particles
	if randf() < rate * delta and _sparks.size() < 40:
		_sparks.append([randf_range(-11.0, 11.0), randf_range(20.0, 34.0), randf_range(22.0, 40.0) * (1.0 + tier * 0.2), 0.0])
	for spark: Array in _sparks:
		spark[1] = float(spark[1]) - float(spark[2]) * delta
		spark[3] = float(spark[3]) + delta
	_sparks = _sparks.filter(func(s: Array) -> bool: return float(s[3]) < 1.4)
	_redraw_left -= delta
	if _redraw_left <= 0.0:
		_redraw_left = 1.0 / 20.0
		queue_redraw()
		# The armour's edges flicker with the flame behind them.
		var strength := (0.2 + 0.1 * tier) * (0.85 if GameSettings.reduce_flashes else 0.85 + 0.15 * sin(_time * 9.0))
		_light_gear(Color(1.0, 0.22, 0.28, strength))


func _light_gear(light: Color) -> void:
	if _animator == null:
		_animator = _player.get_node_or_null("Visual/Sprite") as PlayerAnimator
	if _animator:
		_animator.set_rim_light(light)
		_lit = light.a > 0.0


func _draw() -> void:
	var tier := _tier()
	var colour := _colour()
	var light := colour.lightened(0.55)
	# Sparks rising off the body (positions relative to the head).
	for spark: Array in _sparks:
		var fade := 1.0 - float(spark[3]) / 1.4
		var at := Vector2(roundf(float(spark[0]) + sin(float(spark[3]) * 6.0 + float(spark[0])) * 2.0), roundf(float(spark[1]) - 20.0))
		draw_rect(Rect2(at, Vector2(1, 2)), Color(light, 0.85 * fade))
	# At the very top, the air wavers: heat lines either side of the head.
	if _player.ego.tier_index() >= 5:
		for side: float in [-1.0, 1.0]:
			for k in 4:
				var y := -roundf(fmod(_time * 30.0 + k * 9.0, 36.0))
				var x := side * (16.0 + roundf(sin(_time * 5.0 + k) * 2.0))
				draw_rect(Rect2(x, y + 20.0, 1, 3), Color(colour, 0.45))
