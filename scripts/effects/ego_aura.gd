class_name EgoAura
extends Node2D
## Pride made visible, and impossible to miss. From Proud upward:
##   - a crown of flame over the head that grows with each tier, from a
##     small circlet of five tongues to a tall blazing spire of nine;
##   - a ring of pride burned on the ground round the feet, its runes
##     pulsing like a heartbeat, wider as ego swells;
##   - sparks of it rising off the body, more and faster when Vain;
##   - at Insufferable, the air round the player wavers with heat lines.
## The colour runs from cold violet (Proud) to angry red (Insufferable).
## The crown and the ring are frame animations drawn by hand, one row per
## tier (tools/generate_fx.py: ego_crown.png, ego_ring.png); the sparks and
## heat lines are whole pixels drawn some 20 times a second. The ground
## ring is set under the player; the crown and sparks over them.

var _player: Player
var _time := 0.0
var _ring: FxSheet
var _crown: FxSheet
var _redraw_left := 0.0
## Sparks: [x, height, speed, life]
var _sparks: Array = []


func setup(player: Player) -> void:
	_player = player
	z_index = 5
	position = Vector2(0, -36)
	_ring = FxSheet.make(FxSheet.EGO_RING, 4, 0, 8.0)
	_ring.z_index = -1
	_ring.z_as_relative = false
	_ring.position = Vector2(0, 36)
	add_child(_ring)
	# The crown's band sits 10 pixels under the frame's middle.
	_crown = FxSheet.make(FxSheet.EGO_CROWN, 4, 0, 10.0)
	_crown.position = Vector2(0, -10)
	add_child(_crown)


## 0 below Proud, then 1 (Proud) to 4 (Insufferable).
func _tier() -> int:
	if _player.ego == null:
		return 0
	var value := _player.ego.value
	for index in Ego.TIERS.size():
		if value < float(Ego.TIERS[index][0]):
			return index
	return Ego.TIERS.size() - 1


func _heat() -> float:
	return clampf((_player.ego.value - Ego.FREE) / (Ego.MAX - Ego.FREE), 0.0, 1.0)


func _colour() -> Color:
	return Color(0.62, 0.42, 1.0).lerp(Color(1.0, 0.28, 0.3), _heat())


func _process(delta: float) -> void:
	_time += delta
	var tier := _tier()
	var showing := tier >= 1 and not _player.is_dead()
	visible = showing
	if not showing:
		_sparks.clear()
		return
	_crown.set_row(tier - 1)
	_ring.set_row(tier - 1)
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
	if tier >= 4:
		for side: float in [-1.0, 1.0]:
			for k in 4:
				var y := -roundf(fmod(_time * 30.0 + k * 9.0, 36.0))
				var x := side * (16.0 + roundf(sin(_time * 5.0 + k) * 2.0))
				draw_rect(Rect2(x, y + 20.0, 1, 3), Color(colour, 0.45))
