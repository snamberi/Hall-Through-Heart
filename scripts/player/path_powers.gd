class_name PathPowers
extends Node
## The trait (from the second stage of an evolution path, half again as
## strong from the third) and the signature (from the fourth) at work. See
## EvolutionPowers for the table; each power waits for what wakes it ("on")
## and then does what it says.

const PULSE_REACH := 220.0
const LOW_SHARE := 0.34

var _player: Player
var _check_left := 0.0
var _cooldowns: Dictionary = {}
var _last_position := Vector2.INF
var _still_for := 0.0


func setup(player: Player) -> void:
	_player = player
	Events.enemy_killed.connect(func(info: Dictionary) -> void: _fire("kill", info))
	Events.resource_gathered.connect(func(info: Dictionary) -> void: _fire("gather", info))
	player.struck.connect(func(enemy: Enemy, _damage: float) -> void: _fire("hit", {"enemy": enemy}))
	player.dodged_attack.connect(func() -> void: _fire("dodge", {}))
	player.health.changed.connect(func(current: float, most: float) -> void:
		if current > 0.0 and current < most * LOW_SHARE:
			_fire("low", {}))


## The powers held now: [[power, strength, key]].
func held() -> Array:
	var out: Array = []
	if _player == null or _player.evolution_path < 0:
		return out
	var powers := EvolutionPowers.of(_player.race(), _player.evolution_path)
	var stage := _player.evolution_stage
	if powers.is_empty():
		return out
	if stage >= 2:
		out.append([powers["trait"], 1.5 if stage >= 3 else 1.0, "trait"])
	if stage >= 4:
		out.append([powers["sign"], 1.0, "sign"])
	return out


func _process(delta: float) -> void:
	if _player == null:
		return
	for key: String in _cooldowns.keys():
		_cooldowns[key] = float(_cooldowns[key]) - delta
	var moved := _player.global_position.distance_to(_last_position) if _last_position != Vector2.INF else 0.0
	_last_position = _player.global_position
	_still_for = _still_for + delta if moved < 0.5 else 0.0
	_check_left -= delta
	if _check_left > 0.0:
		return
	_check_left = 0.25
	# Powers that hold while something is true.
	for entry: Array in held():
		var power: Dictionary = entry[0]
		var key := "path_" + str(entry[2])
		var on := str(power["on"])
		if on in ["night", "day", "road", "water", "still", "always"]:
			_player.stats.set_modifiers(key, _scaled(power.get("mods", {}), entry[1]) if _holds(on) else {})
		elif on == "pulse":
			_player.stats.set_modifiers(key, {})
			if _cool(key, float(power.get("cooldown", 9.0))) and _foe_near():
				_use(power, entry[1], key, {})
		else:
			_player.stats.set_modifiers(key, {})
	if held().is_empty():
		_player.stats.set_modifiers("path_trait", {})
		_player.stats.set_modifiers("path_sign", {})


func _holds(on: String) -> bool:
	var night: DayNight = _player.get_parent().get_node_or_null("DayNight")
	match on:
		"night":
			return night != null and night.is_night()
		"day":
			return night != null and not night.is_night()
		"road":
			return _tile() in [TerrainTiles.Type.PATH, TerrainTiles.Type.TRACK]
		"water":
			var tile := _tile()
			return TerrainTiles.is_water(tile) or _player.swimming
		"still":
			return _still_for > 0.6
		"always":
			return true
	return false


func _tile() -> int:
	if _player.indoors:
		return -1
	var world: World = _player.get_parent().get_node_or_null("World")
	return world.generator.tile_type_at(world.world_to_cell(_player.global_position)) if world else -1


func _foe_near() -> bool:
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy and enemy.state != Enemy.State.DEAD and not enemy.is_wild() and enemy.global_position.distance_to(_player.global_position) < PULSE_REACH:
			return true
	return false


func _cool(key: String, cooldown: float) -> bool:
	if float(_cooldowns.get(key, 0.0)) > 0.0:
		return false
	_cooldowns[key] = cooldown
	return true


func _fire(event: String, info: Dictionary) -> void:
	if _player == null or _player.is_dead():
		return
	for entry: Array in held():
		var power: Dictionary = entry[0]
		if str(power["on"]) != event:
			continue
		var key := "path_" + str(entry[2])
		if power.has("chance") and randf() > float(power["chance"]) * float(entry[1]):
			continue
		if power.has("cooldown") and not _cool(key, float(power["cooldown"])):
			continue
		_use(power, entry[1], key, info)


## Does what a power does, at `scale`.
func _use(power: Dictionary, scale: float, key: String, info: Dictionary) -> void:
	var colour: Color = power.get("color", Color(0.9, 0.85, 0.6))
	if power.has("heal"):
		_player.health.heal(_player.health.max_health * float(power["heal"]) * scale)
	if power.has("mana"):
		var pool := _player.mana
		pool.current = minf(pool.current + pool.max_value * float(power["mana"]) * scale, pool.max_value)
		pool.changed.emit(pool.current, pool.max_value)
	if power.has("secs") and power.has("mods"):
		_player.buffs.add(key + "_buff", str(power["name"]), float(power["secs"]), _scaled(power["mods"], scale))
	if power.has("status"):
		var enemy := info.get("enemy") as Enemy
		if is_instance_valid(enemy) and enemy.state != Enemy.State.DEAD:
			var spec: Array = power["status"]
			enemy.apply_status(str(spec[0]), float(spec[1]), float(spec[2]) * scale)
	if power.has("loot") and info.has("item"):
		if randf() < float(power["loot"]) * scale:
			_player.inventory.add(Item.create(str(info["item"]), maxi(int(info.get("count", 1)), 1)))
			DamageNumber.spawn_text(_player.get_parent(), _player.global_position + Vector2(0, -50), "x2", UITheme.GOLD, 13)
	if power.has("burst"):
		var spec: Array = power["burst"]
		var reach := float(spec[0])
		var damage := _player.stats.get_stat("physical_damage") * float(spec[1]) * scale
		RingBurst.spawn(_player.get_parent(), _player.global_position + Vector2(0, -10), colour, reach)
		for node in get_tree().get_nodes_in_group("enemies"):
			var enemy := node as Enemy
			if enemy and enemy.state != Enemy.State.DEAD and not enemy.is_wild() and enemy.global_position.distance_to(_player.global_position) < reach:
				enemy.take_damage(damage, (enemy.global_position - _player.global_position).normalized() * 160.0)
		_player.shake_camera(3.0)
	if not power.has("burst"):
		RingBurst.spawn(_player.get_parent(), _player.global_position + Vector2(0, -14), colour, 34.0)


static func _scaled(mods: Dictionary, scale: float) -> Dictionary:
	if is_equal_approx(scale, 1.0):
		return mods
	var out := {}
	for stat: String in mods:
		out[stat] = {}
		for kind: String in mods[stat]:
			out[stat][kind] = float(mods[stat][kind]) * scale
	return out
