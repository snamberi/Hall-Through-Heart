class_name HandFX
extends Node2D
## What the hands show, as frame animations drawn by hand
## (tools/generate_fx.py, assets/effects/hands.png). With magic in hand the
## casting hand takes on the school: tongues of fire lick up from it, forked
## sparks jump off it, frost shards turn round it, a small sun shines on it,
## and dark magic curls off it and wraps the whole body in shadow
## (aura.png). Fighting bare with a combat style, both fists carry its
## element (flames, droplets, shadow, pebbles, sparks, wind crescents).

var _player: Player
var _hand_fx: Array[FxSheet] = []
var _aura: FxSheet


func setup(player: Player) -> void:
	_player = player
	z_index = 3
	for k in 2:
		var hand := FxSheet.make(FxSheet.HANDS, 8, 0, 12.0)
		hand.visible = false
		add_child(hand)
		_hand_fx.append(hand)
	_aura = FxSheet.make(FxSheet.AURA, 2, 0, 9.0)
	# Behind the body, its feet at the player's feet.
	_aura.z_index = -4
	_aura.position = Vector2(0, -29)
	_aura.modulate = Color(1, 1, 1, 0.85)
	_aura.visible = false
	add_child(_aura)


func _look() -> Dictionary:
	if _player.is_dead():
		return {}
	if _player.holding_magic():
		var school := _player.magic_school
		return {"kind": school, "color": MagicDB.SCHOOLS[school]["color"], "hands": 1, "aura": school == "dark"}
	if _player.fighting_bare() and _player.styles and _player.styles.equipped != "fist":
		var style := _player.styles.data()
		var kind: String = {"fire_fist": "fire", "water_karate": "water", "dark_step": "dark", "stone_palm": "stone", "storm_kick": "lightning", "wind_crane": "wind"}.get(_player.styles.equipped, "")
		return {"kind": kind, "color": style["color"], "hands": 2, "aura": _player.styles.equipped == "dark_step"}
	return {}


## Where the hands are, for the way the player faces: worked out from the
## body sprite's centre and size (the rig is 44 units across a 96px frame,
## hands at the ends of the arms, a little below the middle).
func _hands(count: int) -> Array[Vector2]:
	var sprite := _player.get_node_or_null("Visual/Sprite") as Node2D
	var unit := 1.6
	var center := Vector2(0, -23)
	if sprite:
		unit = 96.0 / 44.0 * absf(sprite.scale.x)
		center = sprite.global_position - _player.global_position
	var reach := _player.facing * 4.0 * unit if _player.state == Player.State.ATTACK else Vector2.ZERO
	if absf(_player.facing.y) > absf(_player.facing.x):
		# Facing toward or away from us: a hand at each side.
		var hands: Array[Vector2] = [center + Vector2(8.5 * unit, 9.5 * unit) + reach, center + Vector2(-8.5 * unit, 9.5 * unit) + reach]
		return hands.slice(0, count)
	var side := 1.0 if _player.facing.x >= 0.0 else -1.0
	var both: Array[Vector2] = [center + Vector2(9.0 * unit * side, 9.0 * unit) + reach, center + Vector2(-4.0 * unit * side, 8.0 * unit) + reach * 0.5]
	return both.slice(0, count)


func _process(_delta: float) -> void:
	var look := _look()
	visible = not look.is_empty()
	if not visible:
		return
	var row: int = FxSheet.HAND_ROWS.get(str(look["kind"]), 0)
	var hands := _hands(look["hands"])
	for k in _hand_fx.size():
		var fx := _hand_fx[k]
		fx.visible = k < hands.size()
		if fx.visible:
			fx.set_row(row)
			# The hand sits 3 pixels below the frame's middle.
			fx.position = (hands[k] + Vector2(0, -3)).round()
	_aura.visible = look.get("aura", false)
