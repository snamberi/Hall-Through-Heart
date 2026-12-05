class_name HazardZone
extends Node2D
const PX := preload("res://scripts/effects/pixel_draw.gd")
## A patch of ground that hurts the player while they stand in it (a spore
## cloud, burning ground). It fades after a few seconds.

var _target: Player
var _radius := 100.0
var _color := Color.WHITE
var _status: Dictionary = {}
var _damage := 1.0
var _time_left := 3.0
var _lifetime := 3.0
var _retired := false


static func spawn(parent: Node, at: Vector2, target: Player, radius: float, seconds: float, color: Color, status: Dictionary, damage: float) -> HazardZone:
	var zone := HazardZone.new()
	zone._target = target
	zone._radius = radius
	zone._color = color
	zone._status = status
	zone._damage = damage
	zone._time_left = seconds
	zone._lifetime = seconds
	zone.position = at
	zone.z_index = -1
	parent.add_child(zone)
	return zone


func retire() -> void:
	_retired = true
	_time_left = minf(_time_left, 0.4)
	_lifetime = 0.8


func _physics_process(delta: float) -> void:
	_time_left -= delta
	queue_redraw()
	if _time_left <= 0.0:
		queue_free()
		return
	# Sample all pools on the same half-second boundary so overlapping effects
	# can offer their strength before the next status damage tick.
	@warning_ignore("integer_division")
	if Engine.get_physics_frames() % maxi(Engine.physics_ticks_per_second / 2, 1) != 0:
		return
	if not _retired and is_instance_valid(_target) and not _target.is_dead() and not _status.is_empty():
		if _target.global_position.distance_squared_to(global_position) < _radius * _radius:
			var power: float = _status["power"] if _status["status"] == "chill" else _status["power"] * _damage
			_target.offer_hazard_status(_status["status"], _status["duration"], power)


func _draw() -> void:
	var fade := clampf(_time_left / _lifetime * 2.0, 0.0, 1.0)
	var pulse := 0.9 + 0.1 * sin(_time_left * 6.0)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.7))
	PX.disc(self, Vector2.ZERO, _radius * pulse, Color(_color, 0.16 * fade))
	PX.disc(self, Vector2.ZERO, _radius * 0.6 * pulse, Color(_color, 0.14 * fade))
	PX.arc(self, Vector2.ZERO, _radius * pulse, 0.0, TAU, 40, Color(_color, 0.5 * fade), 2.0)
	draw_set_transform(Vector2.ZERO)
