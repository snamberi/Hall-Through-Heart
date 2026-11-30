class_name EgoAura
extends Node2D
const PX := preload("res://scripts/effects/pixel_draw.gd")
## Pride made visible, and impossible to miss. From Proud upward:
##   - a crown of flame over the head that grows with each tier, from a
##     small circlet of five tongues to a tall blazing spire of nine;
##   - a ring of pride burned on the ground round the feet, its runes
##     pulsing like a heartbeat, wider as ego swells;
##   - sparks of it rising off the body, more and faster when Vain;
##   - at Insufferable, the air round the player wavers with heat lines.
## The colour runs from cold violet (Proud) to angry red (Insufferable).
## Drawn in whole pixels, some 20 times a second. The ground ring is a
## child node set under the player; the crown and sparks over them.

var _player: Player
var _time := 0.0
var _ring: Node2D
var _redraw_left := 0.0
## Sparks: [x, height, speed, life]
var _sparks: Array = []


func setup(player: Player) -> void:
	_player = player
	z_index = 5
	position = Vector2(0, -36)
	_ring = Node2D.new()
	_ring.z_index = -1
	_ring.z_as_relative = false
	_ring.position = Vector2(0, 36)
	_ring.draw.connect(_draw_ring)
	add_child(_ring)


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
		_ring.queue_redraw()


func _draw() -> void:
	var tier := _tier()
	var colour := _colour()
	var light := colour.lightened(0.55)
	# The crown: tongues of flame over a band, taller and more of them by tier.
	var counts: Array[int] = [0, 5, 5, 7, 9]
	var heights: Array[float] = [0.0, 6.0, 9.0, 13.0, 18.0]
	var tongues: int = counts[tier]
	var base_tall: float = heights[tier]
	var spread := 3.0
	var band := roundf(tongues * spread * 0.5) + 2.0
	for k in tongues:
		var x := roundf((k - (tongues - 1) / 2.0) * spread)
		var middle := 1.0 - absf(k - (tongues - 1) / 2.0) / maxf((tongues - 1) / 2.0, 1.0)
		var flicker := sin(_time * 9.0 + k * 1.7) * 0.5 + 0.5
		var tall := roundf(base_tall * (0.55 + 0.45 * middle) * (0.8 + 0.35 * flicker))
		var sway := roundf(sin(_time * 4.0 + k) * (1.0 + tier * 0.4))
		PX.poly(self, PackedVector2Array([Vector2(x - 2, 0), Vector2(x + sway, -tall), Vector2(x + 2, 0)]), Color(colour, 0.8))
		PX.poly(self, PackedVector2Array([Vector2(x - 1, 0), Vector2(x + sway * 0.5, -roundf(tall * 0.6)), Vector2(x + 1, 0)]), Color(light, 0.95))
	# The band the flames rise from: dark under, bright on top, with gems.
	draw_rect(Rect2(-band, 0, band * 2.0, 3), Color(colour.darkened(0.45), 0.95))
	draw_rect(Rect2(-band, 0, band * 2.0, 1), Color(light, 0.95))
	for k in range(-1, 2):
		draw_rect(Rect2(k * roundf(band * 0.6) - 1, 1, 2, 2), Color(1.0, 0.95, 0.7, 0.95))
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


## The ring on the ground: an ellipse of runes that pulses like a heartbeat.
func _draw_ring() -> void:
	var tier := _tier()
	if tier < 1:
		return
	var colour := _colour()
	var beat := pow(maxf(sin(_time * (3.0 + tier)), 0.0), 6.0)
	var radius := 16.0 + tier * 7.0 + beat * 2.0
	var count := 12 + tier * 4
	for k in count:
		var angle := TAU * k / count + _time * 0.4
		var at := Vector2(cos(angle) * radius, sin(angle) * radius * 0.42).round()
		var mark := Color(colour, 0.35 + 0.45 * beat if k % 2 == 0 else 0.25 + 0.3 * beat)
		if k % 3 == 0:
			# A rune: a small cross of light.
			_ring.draw_rect(Rect2(at + Vector2(-1, 0), Vector2(3, 1)), mark)
			_ring.draw_rect(Rect2(at + Vector2(0, -1), Vector2(1, 3)), mark)
		else:
			_ring.draw_rect(Rect2(at, Vector2(2, 1)), mark)
	# A faint glow on the ground inside it, stronger on the beat: an
	# ellipse laid row by row in whole pixels.
	var wide := radius * 0.8
	var deep := maxf(roundf(wide * 0.42), 1.0)
	for dy in range(-int(deep), int(deep) + 1):
		var half := floorf(wide * sqrt(maxf(1.0 - pow(dy / deep, 2.0), 0.0)))
		_ring.draw_rect(Rect2(-half, dy, half * 2.0 + 1.0, 1), Color(colour, 0.05 + 0.08 * beat))
