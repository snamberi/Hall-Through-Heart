class_name OcclusionFader
extends Node
## Trees, houses and tall props see-through while the player stands
## behind them, so the player is never lost from sight.

const REACH := 220.0
const FADED := 0.4

var _player: Player
var _faded: Array = []
var _check_left := 0.0
const NEAR_REACH := 700.0
var _near: Array = []
var _near_from := Vector2.INF
var _near_left := 0.0


func setup(player: Player) -> void:
	_player = player


func _process(delta: float) -> void:
	for sprite: Variant in _faded:
		if is_instance_valid(sprite):
			var target: float = sprite.get_meta("fade_to", 1.0)
			sprite.self_modulate.a = move_toward(sprite.self_modulate.a, target, delta * 4.0)
	_check_left -= delta
	if _check_left > 0.0 or _player == null:
		return
	_check_left = 0.08
	var body := _player.global_position + Vector2(0, -18)
	for sprite: Variant in _faded:
		if is_instance_valid(sprite):
			sprite.set_meta("fade_to", 1.0)
	# The occluders near the player are gathered a few times a second; the
	# check itself then looks only at those (there are thousands in all).
	_near_left -= 0.08
	if _near_left <= 0.0 or _player.global_position.distance_to(_near_from) > NEAR_REACH * 0.5:
		_near_left = 0.6
		_near_from = _player.global_position
		_near.clear()
		# From the squares round the player only (Nearby), not every picture loaded.
		for node: Variant in Nearby.still_around(get_tree(), &"occluders", _near_from, NEAR_REACH):
			if not is_instance_valid(node):
				continue
			var candidate := node as Node2D
			if candidate and candidate.global_position.distance_squared_to(_near_from) < NEAR_REACH * NEAR_REACH:
				_near.append(candidate)
	for node: Variant in _near:
		if not is_instance_valid(node):
			continue
		var sprite := node as Sprite2D
		if sprite == null or not sprite.is_visible_in_tree():
			continue
		var base: float = sprite.get_parent().global_position.y
		if absf(sprite.global_position.x - body.x) > REACH or base <= _player.global_position.y or base - _player.global_position.y > REACH:
			continue
		var rect := sprite.get_rect()
		var local := sprite.to_local(body)
		if rect.grow(-4.0).has_point(local):
			sprite.set_meta("fade_to", FADED)
			if not sprite in _faded:
				_faded.append(sprite)
	_faded = _faded.filter(func(s: Variant) -> bool: return is_instance_valid(s) and (s.get_meta("fade_to", 1.0) < 1.0 or s.self_modulate.a < 0.99))
