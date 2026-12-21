class_name Projectile
extends Node2D
## An arrow or bolt in flight. Damages the first enemy it touches (or every
## enemy, if it pierces) and stops at walls.
##
## Config keys (all optional except "sprite"):
##   sprite     row in assets/effects/projectiles.png (0 arrow, 1 arcane, 2 fire, 3 frost)
##   speed      pixels/second            range    pixels before it fades
##   radius     how close counts as a hit
##   pierce     keep going through enemies
##   explode    blast radius on impact (0 for none)
##   knockback  shove on hit
##   status     {"status", "duration", "power"} applied to enemies hit
##   color      tint for the impact effects
##   returns    a boomerang: turns back at half its range and can be caught
##   bounces    how often it bounces off walls and foes (speedup: faster each time;
##              bounce_burst: a small blast on each bounce)
##   ability_ref  the ability that threw it (seeds, runes, pairs: AbilityUser)

## Loaded by path, so a game whose script cache predates these still runs.
const SharedWorld := preload("res://scripts/net/net_world.gd")

const BOLT_ART := preload("res://scripts/effects/bolt_art.gd")

var _player: Player
var _direction := Vector2.RIGHT
var _config: Dictionary = {}
var _multiplier := 1.0
var _travelled := 0.0
var _hit: Array = []
var _art: Node2D
var _returning := false
var _bounces := 0
## Only a picture of another player's shot: it flies and bursts but harms
## nothing here (their game deals the damage).
var cosmetic := false


static func fire(player: Player, direction: Vector2, config: Dictionary, multiplier: float) -> Projectile:
	var projectile := Projectile.new()
	projectile._player = player
	projectile._direction = direction
	# Keen-eyed races send their shots faster and further.
	var aim := float(RaceTraits.value(player.race(), "aim", 1.0)) if player else 1.0
	if aim != 1.0:
		config = config.duplicate()
		config["speed"] = float(config.get("speed", 600.0)) * aim
		config["range"] = float(config.get("range", 520.0)) * aim
	projectile._config = config.duplicate()
	projectile._config["weapon_type"] = player.weapon_type
	projectile._multiplier = multiplier
	projectile.position = player.global_position + Vector2(0, -14) + direction * 18.0
	projectile.z_index = 30
	player.get_parent().add_child(projectile)
	if SharedWorld.current:
		SharedWorld.current.share_bolt(projectile.position, direction, config)
	return projectile


## Another player's shot, shown here.
static func fire_copy(parent: Node, at: Vector2, direction: Vector2, config: Dictionary) -> void:
	var projectile := Projectile.new()
	projectile.cosmetic = true
	projectile._direction = direction
	projectile._config = config
	projectile.position = at
	projectile.z_index = 30
	parent.add_child(projectile)


func _ready() -> void:
	if _config.has("art"):
		# One of the newer kinds' own shots (PatternArt), in its own colours.
		var shot := PatternArt.Shot.new()
		shot.art = str(_config["art"])
		shot.pal = PatternArt.palette(str(_config.get("art_look", _config["art"])), _config.get("color", Color.TRANSPARENT))
		shot.direction = _direction
		add_child(shot)
		_art = shot
		_bounces = int(_config.get("bounces", 0))
		return
	# Drawn by hand for the way it flies, never a turned picture.
	var art: Node2D = BOLT_ART.new()
	art.kind = int(_config.get("sprite", 0))
	art.direction = _direction
	add_child(art)
	_art = art
	_bounces = int(_config.get("bounces", 0))


func _turn_to(direction: Vector2) -> void:
	_direction = direction.normalized()
	if _art and _art.has_method("point"):
		_art.call("point", _direction)


func _physics_process(delta: float) -> void:
	var step: float = _config.get("speed", 600.0) * delta
	position += _direction * step
	_travelled += step
	if _config.get("returns", false) and not cosmetic and is_instance_valid(_player):
		# A boomerang: out to half its range (or a wall), then home again.
		if not _returning and (_travelled > float(_config.get("range", 520.0)) * 0.5 or _touches_wall()):
			_returning = true
			_hit.clear()
		if _returning:
			var home := _player.global_position + Vector2(0, -14)
			_turn_to(global_position.direction_to(home))
			if global_position.distance_to(home) < 26.0:
				if _player.abilities:
					_player.abilities.caught_shot(_config)
				HitSpark.spawn(get_parent(), global_position, _config.get("color", Color(1.0, 0.95, 0.8)))
				queue_free()
				return
			if _travelled > float(_config.get("range", 520.0)) * 3.0:
				_finish()
				return
	elif _bounces > 0 and _touches_wall():
		_bounce_off_wall()
	elif _travelled > _config.get("range", 520.0) or _touches_wall():
		_finish()
		return
	if cosmetic:
		return
	var radius: float = _config.get("radius", 10.0)
	# In a world with fighting between players, rivals can be shot too.
	for node in get_tree().get_nodes_in_group("rivals"):
		var rival := node as RemotePlayer
		if rival and rival.visible and not rival.dead and not rival in _hit and (rival.global_position + Vector2(0, -14)).distance_to(global_position) < radius + 10.0:
			_hit.append(rival)
			_player.hit_rival(rival, _multiplier)
			if not _config.get("pierce", false):
				_finish()
				return
	for node in get_tree().get_nodes_in_group("combat_targets"):
		var enemy := node as Enemy
		if enemy == null or enemy in _hit:
			continue
		# Aim for the body, not the feet.
		var body := enemy.global_position + Vector2(0, -14)
		if body.distance_to(global_position) > radius + enemy.body_radius:
			continue
		_strike(enemy)
		if _bounces > 0 and not _config.get("pierce", false):
			_bounce_on(enemy)
			return
		if not _config.get("pierce", false):
			_finish()
			return
	# Pots and crates stand still: only the ones near the arrow are looked at.
	for node: Variant in Nearby.around(get_tree(), &"breakables", global_position, radius + 24.0):
		if not is_instance_valid(node):
			continue
		var prop := node as Prop
		if prop and prop.is_in_group(&"breakables") and (prop.global_position + Vector2(0, -12)).distance_to(global_position) < radius + 12.0:
			prop.take_hit(_player)
			_finish()
			return


func _strike(enemy: Enemy) -> void:
	_hit.append(enemy)
	_player.hit_enemy(enemy, _multiplier, _direction * _config.get("knockback", 200.0), _config)
	_apply_status(enemy)
	if _config.has("art_look") and is_instance_valid(enemy):
		PatternArt.hit(get_parent(), enemy.global_position + Vector2(0, -14), str(_config["art_look"]), _config.get("color", Color.TRANSPARENT), _direction)
	if _config.has("ability_ref") and _player.abilities and is_instance_valid(enemy):
		_player.abilities.projectile_hit(enemy, _config, _multiplier)


## A bouncing shot leaps from the foe it struck to the next one near.
func _bounce_on(enemy: Enemy) -> void:
	_bounces -= 1
	_speed_up()
	_burst_here()
	var best: Enemy = null
	var best_distance := 320.0
	for node in get_tree().get_nodes_in_group("combat_targets"):
		var other := node as Enemy
		if other == null or other == enemy or other.health.is_dead():
			continue
		var distance := other.global_position.distance_to(global_position)
		if distance < best_distance:
			best_distance = distance
			best = other
	_hit = [enemy]
	if best:
		_turn_to(global_position.direction_to(best.global_position + Vector2(0, -14)))
	else:
		_turn_to(-_direction.rotated(randf_range(-0.6, 0.6)))
	_travelled = 0.0


## Off a wall: back the way it came on whichever side is blocked.
func _bounce_off_wall() -> void:
	_bounces -= 1
	_speed_up()
	position -= _direction * 6.0
	var flat := _direction
	var space := get_world_2d().direct_space_state
	var query := PhysicsPointQueryParameters2D.new()
	query.collision_mask = 1
	query.position = global_position + Vector2(0, 14) + Vector2(signf(_direction.x) * 10.0, 0.0)
	var blocked_x: bool = not space.intersect_point(query, 1).is_empty()
	if blocked_x:
		flat.x = -flat.x
	else:
		flat.y = -flat.y
	_turn_to(flat)
	_burst_here()
	_hit.clear()


func _speed_up() -> void:
	_config["speed"] = minf(float(_config.get("speed", 600.0)) * float(_config.get("speedup", 1.0)), 1600.0)


func _burst_here() -> void:
	var burst := float(_config.get("bounce_burst", 0.0))
	if burst <= 0.0 or cosmetic:
		return
	var color: Color = _config.get("color", Color(1.0, 0.95, 0.8))
	RingBurst.spawn(get_parent(), global_position, color, burst)
	var caught: Array = _hit.duplicate()
	_player.strike_circle(global_position, burst, _multiplier * 0.5, 160.0, caught)


func _apply_status(enemy: Enemy) -> void:
	if not _config.has("status") or not is_instance_valid(enemy):
		return
	var effect: Dictionary = _config["status"]
	var power: float = effect["power"]
	if effect["status"] != "chill":
		power *= _player.stats.get_stat("physical_damage") * _multiplier
	enemy.apply_status(effect["status"], effect["duration"], power, _config["weapon_type"])


func _finish() -> void:
	var color: Color = _config.get("color", Color(1.0, 0.95, 0.8))
	var blast: float = _config.get("explode", 0.0)
	if blast > 0.0 and cosmetic:
		RingBurst.spawn(get_parent(), global_position, color, blast)
	elif blast > 0.0:
		RingBurst.spawn(get_parent(), global_position, color, blast)
		var status: String = str((_config.get("status", {}) as Dictionary).get("status", "")) if _config.get("status") is Dictionary else ""
		FightMarks.leave(get_tree(), FightMarks.for_blast(status, color), global_position + Vector2(0, 12))
		_player.shake_camera(6.0)
		var caught: Array = _hit.duplicate()
		_player.strike_circle(global_position, blast, _multiplier, _config.get("knockback", 200.0), caught)
		for enemy: Variant in caught:
			if not enemy in _hit:
				_apply_status(enemy)
	HitSpark.spawn(get_parent(), global_position, color, blast > 0.0)
	queue_free()


func _touches_wall() -> bool:
	var query := PhysicsPointQueryParameters2D.new()
	query.position = global_position + Vector2(0, 14)
	query.collision_mask = 1
	return not get_world_2d().direct_space_state.intersect_point(query, 1).is_empty()
