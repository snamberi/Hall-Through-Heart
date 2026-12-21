class_name EnemyProjectile
extends Node2D
## A shot fired at the player. It flies straight, so it can be sidestepped
## or dodged through.

## Loaded by path, so a game whose script cache predates these still runs.
const SharedWorld := preload("res://scripts/net/net_world.gd")

const BOLT_ART := preload("res://scripts/effects/bolt_art.gd")
const RANGE := 620.0

var _target: Player
var _direction := Vector2.RIGHT
var _speed := 400.0
var _damage := 5.0
var _level := 1
var _status: Dictionary = {}
var _owner_enemy: Enemy
var _element := ""
var _heavy := false
var _travelled := 0.0
## Slowed by a Time Bubble (1 is full speed, 0 stopped dead).
var slowed := 1.0


static func fire(from: Enemy, target: Player, attack: Dictionary, damage: float, direction: Vector2 = Vector2.ZERO) -> void:
	var shot := EnemyProjectile.new()
	shot._target = target
	shot._owner_enemy = from
	shot._heavy = from.rank >= Enemy.Rank.ELITE and (attack.get("count", 1) > 1 or from.rank >= Enemy.Rank.MINIBOSS or damage >= target.health.max_health * 0.12)
	shot._speed = attack["speed"]
	shot._damage = damage
	shot._level = from.level
	shot._status = attack.get("status", {})
	shot._element = Elements.attack_element(from.enemy_id)
	shot.position = from.global_position + Vector2(0, -16)
	shot._direction = direction.normalized() if direction != Vector2.ZERO else shot.position.direction_to(target.global_position + Vector2(0, -14))
	shot._dress(int(attack["sprite"]), attack.get("color", Color.WHITE))
	from.get_parent().add_child(shot)
	# Everyone near sees it fly, and it can hit them too.
	if SharedWorld.current:
		SharedWorld.current.share_shot(from, shot.position, shot._direction, shot._speed, damage, attack, shot._heavy)


## The same shot in another player's game, aimed at nobody in particular:
## it hurts this game's player if it reaches them.
static func fire_copy(parent: Node, at: Vector2, direction: Vector2, target: Player, speed: float, damage: float, level: int,
		status: Dictionary, sprite: int, color: Color, element: String, heavy: bool = false) -> void:
	var shot := EnemyProjectile.new()
	shot._target = target
	shot._speed = speed
	shot._damage = damage
	shot._level = level
	shot._status = status
	shot._element = element
	shot._heavy = heavy
	shot.position = at
	shot._direction = direction.normalized()
	shot._dress(sprite, color)
	parent.add_child(shot)


static func approach_time(offset: Vector2, motion: Vector2, reach: float, limit: float) -> float:
	if motion.length_squared() < 1.0:
		return INF
	var seconds := offset.dot(motion) / motion.length_squared()
	if seconds <= 0.0 or seconds > limit or (offset - motion * seconds).length_squared() >= reach * reach:
		return INF
	return seconds


func threat_seconds(player: Player) -> float:
	if not _heavy or _target != player or is_queued_for_deletion():
		return INF
	var at := player.global_position + Vector2(0, -14)
	return approach_time(at - global_position, _direction * _speed, 22.0, minf(1.4, (RANGE - _travelled) / _speed))


func _dress(frame: int, color: Color) -> void:
	add_to_group("enemy_shots")
	if _heavy:
		add_to_group("heavy_enemy_shots")
	z_index = 30
	# Drawn by hand for the way it flies, in the monster's own colour.
	var art: Node2D = BOLT_ART.new()
	art.kind = frame
	art.direction = _direction
	art.tint = color
	add_child(art)


func _physics_process(delta: float) -> void:
	position += _direction * _speed * delta * slowed
	_travelled += _speed * delta * slowed
	if _travelled > RANGE or _touches_wall():
		HitSpark.spawn(get_parent(), global_position, Color(0.8, 0.8, 0.8))
		queue_free()
		return
	if not is_instance_valid(_target) or _target.is_dead():
		return
	if global_position.distance_to(_target.global_position + Vector2(0, -14)) < 16.0:
		var blow := PlayerWounds.blow_from(_owner_enemy) if is_instance_valid(_owner_enemy) else {}
		blow["attack"] = "spit" if str(blow.get("attack", "")) in ["spit", "cloud"] else "shoot"
		_target.incoming_blow = blow
		var hurt := _target.take_damage(_damage, global_position - _direction * 10.0, _level, _element)
		if hurt:
			if not _status.is_empty():
				_target.apply_status(_status["status"], _status["duration"], _status["power"] * _damage if _status["status"] != "chill" else _status["power"])
			if is_instance_valid(_owner_enemy):
				_owner_enemy.on_dealt_damage(_damage)
		queue_free()


## Thrown back by the player (a Mirror, a Catch): it flies at whoever sent
## it, as the player's own shot.
func turn_back(player: Player, multiplier: float, extra: Dictionary = {}) -> void:
	if is_queued_for_deletion() or player == null:
		return
	var aim := -_direction
	if is_instance_valid(_owner_enemy) and not _owner_enemy.health.is_dead():
		aim = global_position.direction_to(_owner_enemy.global_position + Vector2(0, -14))
	var config := {"sprite": 0, "speed": maxf(_speed * 1.4, 620.0), "radius": 14.0, "range": 700.0, "knockback": 240.0, "color": Color(0.9, 0.95, 1.0)}
	config.merge(extra, true)
	var shot := Projectile.fire(player, aim, config, multiplier)
	shot.global_position = global_position
	HitSpark.spawn(get_parent(), global_position, Color(0.9, 0.95, 1.0))
	queue_free()


## Which way it flies.
func heading() -> Vector2:
	return _direction


func _touches_wall() -> bool:
	var query := PhysicsPointQueryParameters2D.new()
	query.position = global_position + Vector2(0, 14)
	query.collision_mask = 1
	return not get_world_2d().direct_space_state.intersect_point(query, 1).is_empty()
