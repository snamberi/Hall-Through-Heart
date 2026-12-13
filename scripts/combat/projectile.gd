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

## Loaded by path, so a game whose script cache predates these still runs.
const SharedWorld := preload("res://scripts/net/net_world.gd")

const BOLT_ART := preload("res://scripts/effects/bolt_art.gd")

var _player: Player
var _direction := Vector2.RIGHT
var _config: Dictionary = {}
var _multiplier := 1.0
var _travelled := 0.0
var _hit: Array = []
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
	# Drawn by hand for the way it flies, never a turned picture.
	var art: Node2D = BOLT_ART.new()
	art.kind = int(_config.get("sprite", 0))
	art.direction = _direction
	add_child(art)


func _physics_process(delta: float) -> void:
	var step: float = _config.get("speed", 600.0) * delta
	position += _direction * step
	_travelled += step
	if _travelled > _config.get("range", 520.0) or _touches_wall():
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
