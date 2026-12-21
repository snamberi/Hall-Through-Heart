class_name AbilityField
extends Node2D
const PX := preload("res://scripts/effects/pixel_draw.gd")
## Something an ability leaves in the world for a while (see PatternRunner):
## burning ground, a gravity well, a mirror, quicksand, a time bubble, a rune
## loop, a totem, a decoy, a turret, a possessed foe, a hunting pack, orbiting
## blades, a clone or a rewind mark. One node, its kind picked by `kind`.

var kind := ""
var ability: Dictionary = {}
var damage := 0.0
var player: Player
var runner: PatternRunner
var color := Color(0.9, 0.9, 1.0)
var left := 1.0
var life := 1.0
## Extra numbers a kind keeps (where it aims, its target, its count...).
var data: Dictionary = {}

var _tick := 0.0
var _patches: Array = []
var _path: PackedVector2Array = PackedVector2Array()
var _hit_at: Dictionary = {}
var _done := false
## Its own palette (PatternArt), four shades and a coloured outline.
var pal: Array[Color] = []

const LOOK_OF := {"patches": "ember_trail", "sand": "quicksand", "loop": "rune_loop"}


static func spawn(p_runner: PatternRunner, p_kind: String, at: Vector2, p_ability: Dictionary, p_damage: float, seconds: float, extra: Dictionary = {}) -> AbilityField:
	var field := AbilityField.new()
	field.kind = p_kind
	field.runner = p_runner
	field.player = p_runner.player
	field.ability = p_ability
	field.damage = p_damage
	field.left = maxf(seconds, 0.1)
	field.life = field.left
	field.data = extra
	field.color = p_ability.get("color", p_runner.player.weapon_color())
	field.pal = PatternArt.palette(str(LOOK_OF.get(p_kind, p_kind)), field.color)
	field.z_index = 5 if p_kind in ["patches", "sand", "well", "loop", "bubble"] else 40
	p_runner.player.get_parent().add_child(field)
	field.global_position = at
	return field


func _physics_process(delta: float) -> void:
	if not is_instance_valid(player) or player.is_dead():
		queue_free()
		return
	left -= delta
	_tick -= delta
	match kind:
		"patches":
			_patches_step(delta)
		"well":
			_well_step(delta)
		"mirror":
			_mirror_step()
		"sand":
			_sand_step()
		"bubble":
			_bubble_step()
		"loop":
			_loop_step()
		"totem":
			_totem_step()
		"decoy":
			_decoy_step(delta)
		"turret":
			_turret_step()
		"possess":
			_possess_step()
		"pack":
			_pack_step(delta)
		"orbit":
			_orbit_step(delta)
		"clone", "rewind":
			pass
	if left <= 0.0 and not _done:
		_done = true
		_end()
		queue_free()
	queue_redraw()


func _end() -> void:
	match kind:
		"patches":
			if float(ability.get("flare", 0.0)) > 0.0:
				for patch: Array in _patches:
					var flare := {"radius": float(ability["radius"]) * 1.6, "knockback": 200.0, "color": color, "status": ability.get("status", {})}
					runner.blast(patch[0], flare, damage * float(ability["flare"]))
		"well":
			var pop: Dictionary = ability.duplicate()
			runner.blast(global_position, pop, damage)
		"mirror":
			if float(ability.get("wave", 0.0)) > 0.0:
				var forward: Vector2 = data.get("dir", Vector2.RIGHT)
				var wave := Projectile.fire(player, forward, {"sprite": 0, "speed": 620.0, "radius": float(ability["length"]) * 0.4, "range": 360.0, "pierce": true,
					"knockback": 380.0, "color": color}, damage * float(ability["wave"]))
				wave.global_position = global_position
		"sand":
			if float(ability.get("swallow", 0.0)) > 0.0:
				var swallow := {"radius": float(ability["radius"]), "knockback": 0.0, "color": color, "stun": 1.2}
				runner.blast(global_position, swallow, damage * float(ability["swallow"]))
		"bubble":
			if float(ability.get("end_stun", 0.0)) > 0.0:
				for enemy: Enemy in runner.enemies_near(global_position, float(ability["radius"])):
					enemy.stun(float(ability["end_stun"]))
			for node in get_tree().get_nodes_in_group("enemy_shots"):
				var shot := node as EnemyProjectile
				if shot:
					shot.slowed = 1.0
		"totem":
			if float(ability.get("end_blast", 0.0)) > 0.0:
				runner.blast(global_position, {"radius": 120.0, "knockback": 400.0, "color": color, "stun": 0.5}, damage * float(ability["end_blast"]))
		"decoy":
			var boom := {"radius": float(ability["radius"]), "knockback": float(ability["knockback"]), "color": color, "stun": float(ability.get("stun", 0.0)),
				"status": ability.get("status", {})}
			if (boom["status"] as Dictionary).is_empty():
				boom.erase("status")
			runner.blast(global_position, boom, damage)
		"possess":
			var held: Variant = data.get("enemy")
			if is_instance_valid(held):
				var enemy := held as Enemy
				enemy.possessed_left = 0.0
				enemy.possess_velocity = Vector2.ZERO
				enemy.stun(0.5)
				if float(ability.get("release_blast", 0.0)) > 0.0 and not enemy.health.is_dead():
					runner.blast(enemy.global_position, {"radius": 90.0, "knockback": 400.0, "color": color}, damage * float(ability["release_blast"]))
		"clone":
			if float(ability.get("fade_blast", 0.0)) > 0.0:
				runner.blast(global_position, {"radius": 100.0, "knockback": 350.0, "color": color}, damage * float(ability["fade_blast"]))
			runner.clone_gone(self)
		"orbit":
			runner.orbit_gone(self)
		"rewind":
			runner.rewind_gone(self)


# ---------------------------------------------------------------- kinds

## Burning ground: patches dropped where the player runs while it lasts
## (data "follow" seconds), each burning foes that stand on it.
func _patches_step(delta: float) -> void:
	var follow := float(data.get("follow", 0.0))
	if life - left < follow:
		data["drop"] = float(data.get("drop", 0.0)) - delta
		if float(data["drop"]) <= 0.0:
			data["drop"] = 0.12
			var at := player.global_position + Vector2(0, 6)
			if _patches.is_empty() or (_patches[-1][0] as Vector2).distance_to(at) > float(ability["radius"]) * 0.8:
				_patches.append([at, float(ability.get("patch_life", 3.0))])
	for patch: Array in _patches:
		patch[1] = float(patch[1]) - delta
	_patches = _patches.filter(func(p: Array) -> bool: return float(p[1]) > 0.0)
	if life - left >= follow and _patches.is_empty():
		left = minf(left, 0.0)
	if _tick > 0.0:
		return
	_tick = 0.5
	var r := float(ability["radius"])
	for patch: Array in _patches:
		var hit: Array = []
		for enemy: Enemy in runner.enemies_near(patch[0], r):
			if not enemy in hit:
				hit.append(enemy)
		for enemy: Enemy in hit:
			player.hit_enemy(enemy, damage * 0.35, Vector2.ZERO)
		runner.lay_status(ability, hit, damage * 0.35)


## A gravity well drags every foe in reach toward its heart.
func _well_step(delta: float) -> void:
	var r := float(ability["radius"])
	for enemy: Enemy in runner.enemies_near(global_position, r):
		runner.drag(enemy, enemy.global_position.direction_to(global_position) * float(ability["pull"]) * delta)
	if float(ability.get("crush", 0.0)) > 0.0 and _tick <= 0.0:
		_tick = 0.4
		for enemy: Enemy in runner.enemies_near(global_position, r * 0.5):
			player.hit_enemy(enemy, damage * float(ability["crush"]), Vector2.ZERO)


## A mirror: enemy shots that reach it are turned back as the player's own.
func _mirror_step() -> void:
	var side: Vector2 = data.get("side", Vector2.DOWN)
	var half := float(ability["length"]) * 0.5
	var a := global_position - side * half
	var b := global_position + side * half
	for node in get_tree().get_nodes_in_group("enemy_shots"):
		var shot := node as EnemyProjectile
		if shot == null or shot.is_queued_for_deletion():
			continue
		var nearest := Geometry2D.get_closest_point_to_segment(shot.global_position, a, b)
		if nearest.distance_to(shot.global_position) < 14.0:
			shot.turn_back(player, maxf(damage, 1.0), {"color": color, "art": "shard", "art_look": "mirror"})
	if float(ability.get("cuts", 0.0)) > 0.0:
		var forward: Vector2 = data.get("dir", Vector2.RIGHT)
		for enemy: Enemy in runner.enemies_near(global_position, half + 20.0):
			var nearest := Geometry2D.get_closest_point_to_segment(enemy.global_position, a, b)
			if nearest.distance_to(enemy.global_position) < 16.0 + enemy.body_radius and _ready_for(enemy, 0.6):
				player.hit_enemy(enemy, damage * float(ability["cuts"]), forward * 360.0)


## Quicksand: foes in it barely move and cannot dodge or blink.
func _sand_step() -> void:
	if _tick > 0.0:
		return
	_tick = 0.25
	var caught := runner.enemies_near(global_position, float(ability["radius"]))
	for enemy: Enemy in caught:
		enemy.apply_status("chill", 0.6, float(ability["slow"]), player.weapon_type)
		enemy.sink(0.6)
	if ability.has("status") and caught.size() > 0 and int(data.get("ticks", 0)) % 4 == 0:
		runner.lay_status(ability, caught, maxf(damage, 0.4))
	data["ticks"] = int(data.get("ticks", 0)) + 1


## A time bubble: foes and their shots crawl inside it; the player inside
## strikes faster.
func _bubble_step() -> void:
	var r := float(ability["radius"])
	for node in get_tree().get_nodes_in_group("enemy_shots"):
		var shot := node as EnemyProjectile
		if shot == null:
			continue
		var inside: bool = shot.global_position.distance_to(global_position) < r
		shot.slowed = (0.0 if ability.get("stop_shots", false) else 0.35) if inside else 1.0
		if inside and ability.get("stop_shots", false) and float(shot.get_meta("stopped_for", 0.0)) <= 0.0:
			shot.set_meta("stopped_for", 1.0)
			HitSpark.spawn(shot.get_parent(), shot.global_position, color)
	if _tick > 0.0:
		return
	_tick = 0.3
	for enemy: Enemy in runner.enemies_near(global_position, r):
		enemy.apply_status("chill", 0.5, float(ability["slow"]), player.weapon_type)
	if player.global_position.distance_to(global_position) < r:
		player.buffs.add("time_bubble", "Time Bubble", 0.5, {"attack_speed": {"percent": float(ability["haste"])}, "move_speed": {"percent": float(ability["haste"]) * 0.5}})


## A rune loop: the player's path is drawn as they run; closing it on itself
## around foes makes the ground inside erupt.
func _loop_step() -> void:
	var at := player.global_position + Vector2(0, 6)
	if _path.is_empty() or _path[_path.size() - 1].distance_to(at) > 10.0:
		_path.append(at)
	if _path.size() < 12:
		return
	var travelled := 0.0
	for i in range(1, _path.size()):
		travelled += _path[i].distance_to(_path[i - 1])
	if travelled < float(ability["min_path"]) or at.distance_to(_path[0]) > 44.0:
		return
	_erupt(_path)
	if ability.get("twice", false):
		var again := _path.duplicate()
		var timer := get_tree().create_timer(0.5, false)
		timer.timeout.connect(func() -> void:
			if is_instance_valid(runner):
				runner.erupt_loop(again, ability, damage * 0.7))
	# Closed: the loop is spent.
	_path = PackedVector2Array()
	left = 0.0


func _erupt(path: PackedVector2Array) -> void:
	runner.erupt_loop(path, ability, damage)


## A totem strikes the nearest foe (or two) every so often.
func _totem_step() -> void:
	if _tick > 0.0:
		return
	_tick = float(ability["interval"])
	var struck: Array = []
	var from := global_position + Vector2(0, -26)
	for i in int(ability["targets"]):
		var next := runner.nearest(global_position, float(ability["reach"]), struck)
		if next == null:
			break
		struck.append(next)
		runner.zap(from, next, damage, color)
		from = next.global_position + Vector2(0, -14)
	runner.lay_status(ability, struck, damage)


## A decoy: foes near it lose the player and are drawn to it. Three foes
## reaching it break it early.
func _decoy_step(delta: float) -> void:
	var touched := 0
	for enemy: Enemy in runner.enemies_near(global_position, 280.0):
		if enemy.rank >= Enemy.Rank.BOSS:
			continue
		if _ready_for(enemy, 1.0):
			enemy.lose_track()
		var gap := enemy.global_position.distance_to(global_position)
		if gap > 26.0:
			runner.drag(enemy, enemy.global_position.direction_to(global_position) * 90.0 * delta)
		else:
			touched += 1
		if ability.get("decoy_chill", false) and gap < 120.0:
			enemy.apply_status("chill", 0.5, 0.4, player.weapon_type)
	if touched >= 3:
		left = 0.0


## A turret shoots where the player aims.
func _turret_step() -> void:
	if _tick > 0.0:
		return
	_tick = float(ability["interval"])
	var aim := player.aim_point(500.0)
	var target := runner.nearest(aim, 140.0, [])
	if target:
		aim = target.global_position + Vector2(0, -14)
	var direction := global_position.direction_to(aim)
	var config: Dictionary = (ability["projectile"] as Dictionary).duplicate()
	config["color"] = color
	config["ability_id"] = str(data.get("id", ""))
	config["ability_ref"] = ability
	config["art"] = "bolt"
	config["art_look"] = "turret"
	if ability.has("status"):
		config["status"] = ability["status"]
	var count := maxi(int(ability.get("count", 1)), 1)
	for i in count:
		var offset := 0.0 if count == 1 else lerpf(-0.5, 0.5, i / float(count - 1)) * deg_to_rad(12.0)
		var shot := Projectile.fire(player, direction.rotated(offset), config, damage)
		shot.global_position = global_position + Vector2(0, -16)


## A possessed foe walks to the nearest of its friends and strikes them.
func _possess_step() -> void:
	var held: Variant = data.get("enemy")
	if not is_instance_valid(held) or (held as Enemy).health.is_dead():
		left = 0.0
		return
	var enemy := held as Enemy
	global_position = enemy.global_position
	enemy.possessed_left = maxf(enemy.possessed_left, 0.2)
	var victim := runner.nearest(enemy.global_position, 360.0, [enemy])
	if victim == null:
		enemy.possess_velocity = Vector2.ZERO
		return
	var gap := enemy.global_position.distance_to(victim.global_position)
	enemy.possess_velocity = enemy.global_position.direction_to(victim.global_position) * 150.0 if gap > 34.0 else Vector2.ZERO
	if gap <= 44.0 and _tick <= 0.0:
		_tick = float(ability["interval"])
		var power := damage * float(ability.get("fury", 1.0))
		player.hit_enemy(victim, power, enemy.global_position.direction_to(victim.global_position) * 240.0)
		ClawSwipe.spawn(get_parent(), victim.global_position + Vector2(0, -14), enemy.global_position.direction_to(victim.global_position), 30.0, 90.0, color)
		if float(ability.get("fury", 1.0)) > 1.0:
			victim.apply_status("bleed", 3.0, player.stats.get_stat("physical_damage") * power * 0.2, player.weapon_type)


## Spirit wolves dart to marked foes and bite.
func _pack_step(delta: float) -> void:
	var wolves: Array = data.get("wolves", [])
	if wolves.is_empty():
		for i in int(ability["wolves"]):
			wolves.append({"at": player.global_position + Vector2.from_angle(TAU * i / float(ability["wolves"])) * 30.0, "wait": 0.2 * i, "prey": null})
		data["wolves"] = wolves
	var marked := runner.marked("hunt")
	for wolf: Dictionary in wolves:
		var held: Variant = wolf.get("prey")
		var prey: Enemy = held as Enemy if is_instance_valid(held) else null
		if prey == null or prey.health.is_dead() or not prey in marked:
			prey = null
			for enemy: Enemy in marked:
				if is_instance_valid(enemy) and not enemy.health.is_dead():
					prey = enemy
					break
			wolf["prey"] = prey
		var home: Vector2 = player.global_position + Vector2(0, 10)
		var goal: Vector2 = prey.global_position if prey else home
		var at: Vector2 = wolf["at"]
		at = at.move_toward(goal, 420.0 * delta)
		wolf["at"] = at
		wolf["wait"] = float(wolf["wait"]) - delta
		if prey and at.distance_to(prey.global_position) < 24.0 and float(wolf["wait"]) <= 0.0:
			wolf["wait"] = float(ability["interval"])
			player.hit_enemy(prey, damage, at.direction_to(prey.global_position) * float(ability["knockback"]))
			ClawSwipe.spawn(get_parent(), prey.global_position + Vector2(0, -12), at.direction_to(prey.global_position), 26.0, 100.0, color, 3)
			runner.lay_status(ability, [prey], damage)
			if float(ability.get("howl", 0.0)) > 0.0 and not prey.has_meta("howled"):
				prey.set_meta("howled", true)
				prey.stun(float(ability["howl"]))


## Blades circle the player, cutting what they touch and stopping shots.
func _orbit_step(delta: float) -> void:
	global_position = player.global_position + Vector2(0, -12)
	data["spin"] = float(data.get("spin", 0.0)) + delta * 4.2
	var blades := int(data.get("blades", 0))
	if blades <= 0:
		left = 0.0
		return
	var r := float(ability["radius"])
	for i in blades:
		var at := global_position + Vector2.from_angle(float(data["spin"]) + TAU * i / float(blades)) * r
		for enemy: Enemy in runner.enemies_near(at, 14.0):
			if _ready_for(enemy, 0.45):
				player.hit_enemy(enemy, damage * 0.6, global_position.direction_to(enemy.global_position) * float(ability["knockback"]))
				runner.lay_status(ability, [enemy], damage * 0.6)
		for node in get_tree().get_nodes_in_group("enemy_shots"):
			var shot := node as EnemyProjectile
			if shot and not shot.is_queued_for_deletion() and shot.global_position.distance_to(at) < 16.0:
				HitSpark.spawn(get_parent(), at, color, true)
				shot.queue_free()
				data["blades"] = blades - 1
				return


## Whether a foe may be struck by this field again (once every `gap` seconds).
func _ready_for(enemy: Enemy, gap: float) -> bool:
	var now := Time.get_ticks_msec() / 1000.0
	if now - float(_hit_at.get(enemy, -99.0)) < gap:
		return false
	_hit_at[enemy] = now
	return true


# ---------------------------------------------------------------- look

func _c(i: int, alpha: float = 1.0) -> Color:
	return Color(pal[clampi(i, 0, pal.size() - 1)], alpha)


## A ring of whole pixels squashed for the ground, broken into dashes that
## turn (`gaps` share of each dash left out).
func _ground_ring(r: float, c: Color, gaps: float = 0.0, turn: float = 0.0) -> void:
	var steps := maxi(12, int(TAU * r * 0.9))
	for i in steps:
		var a := TAU * i / steps
		if gaps > 0.0 and fmod(a * 4.0 / PI + turn, 1.0) < gaps:
			continue
		draw_rect(Rect2((Vector2(cos(a), sin(a) * 0.55) * r).floor(), Vector2.ONE), c)


func _draw() -> void:
	if pal.is_empty():
		return
	var fade := clampf(left / 0.4, 0.0, 1.0)
	var now := Time.get_ticks_msec() / 1000.0
	match kind:
		"patches":
			# Scorched ground with flames licking up from each patch.
			for patch: Array in _patches:
				var at: Vector2 = ((patch[0] as Vector2) - global_position).floor()
				var glow := clampf(float(patch[1]), 0.0, 1.0)
				var r := float(ability["radius"])
				PX.disc(self, at, r * 0.7, _c(3, 0.35 * glow))
				for i in 5:
					var x := (i - 2) * r * 0.25 + roundf(sin(now * 7.0 + i + at.x))
					var tall := int((4.0 + 3.0 * sin(now * 11.0 + i * 1.7 + at.y)) * glow) + 1
					for k in tall:
						var shade := 0 if k >= tall - 1 else (1 if k > tall / 2.0 else 2)
						draw_rect(Rect2(at + Vector2(x, -k), Vector2.ONE), _c(shade, glow))
		"well":
			var r := float(ability["radius"])
			PX.disc(self, Vector2.ZERO, r * 0.55, _c(3, 0.18 * fade))
			for arm in 4:
				for k in 22:
					var share := float(k) / 22.0
					var a := TAU * arm / 4.0 + share * 5.0 - now * 3.0
					var at := Vector2(cos(a), sin(a) * 0.55) * r * (1.0 - share)
					draw_rect(Rect2(at.floor(), Vector2.ONE * (2 if share > 0.6 else 1)), _c(1 + int(share * 2.9), fade))
			_ground_ring(r, _c(4, 0.8 * fade), 0.35, now * 1.5)
			PX.disc(self, Vector2.ZERO, 5.0, _c(3, fade))
			PX.disc(self, Vector2.ZERO, 2.0, _c(0, fade))
		"mirror":
			var side: Vector2 = data.get("side", Vector2.DOWN)
			var half := float(ability["length"]) * 0.5
			var count := maxi(int(half * 2.0 / 7.0), 2)
			for i in count + 1:
				var at := -side * half + side * (half * 2.0 * i / count) + Vector2(0, -10)
				PatternArt.sprite(self, "mirror_shard", at, pal, fade)
			# A glint running along it.
			var run := fmod(now * 0.8, 1.0)
			var glint := (-side * half + side * half * 2.0 * run + Vector2(0, -12)).floor()
			draw_rect(Rect2(glint - Vector2(1, 1), Vector2(3, 3)), Color(1, 1, 1, 0.9 * fade))
		"sand":
			var r := float(ability["radius"])
			PX.disc(self, Vector2.ZERO, r * 0.95, _c(2, 0.35 * fade))
			for ring in 3:
				var share := fmod(now * 0.5 + ring / 3.0, 1.0)
				_ground_ring(r * (1.0 - share), _c(1 + ring % 3, fade * (0.4 + 0.6 * share)), 0.3, now + ring)
			for i in 14:
				var a := float(i) * 2.39 + now * (0.8 + float(i % 3) * 0.3)
				var d := r * fmod(float(i) * 0.37, 1.0)
				draw_rect(Rect2((Vector2(cos(a), sin(a) * 0.55) * d).floor(), Vector2.ONE), _c(i % 4, fade))
		"bubble":
			var r := float(ability["radius"])
			# The dome's rim and a clock face on the ground: ticks and a hand
			# crawling round.
			PX.arc(self, Vector2(0, -r * 0.25), r, PI, TAU, 0, _c(1, 0.5 * fade), 1.0)
			_ground_ring(r, _c(2, 0.8 * fade))
			for i in 12:
				var d := Vector2.from_angle(TAU * i / 12.0)
				var at := Vector2(d.x, d.y * 0.55) * (r - 6.0)
				draw_rect(Rect2(at.floor(), Vector2.ONE * (2 if i % 3 == 0 else 1)), _c(0 if i % 3 == 0 else 3, fade))
			var hand := Vector2.from_angle(now * 0.6 - PI / 2.0)
			PX.line(self, Vector2.ZERO, Vector2(hand.x, hand.y * 0.55) * r * 0.6, _c(3, fade), 1.0)
			for i in 6:
				var mote := Vector2(sin(i * 2.1) * r * 0.7, cos(i * 1.7) * r * 0.35 - fmod(now * 4.0 + i, 8.0))
				draw_rect(Rect2(mote.floor(), Vector2.ONE), _c(0, 0.7 * fade))
		"loop":
			if _path.size() >= 2:
				# The path burns in as runes: dots, and a glyph every so often.
				var glyphs := ["rune_spark", "rune_echo", "rune_frost", "rune_pull"]
				for i in _path.size():
					var at := (_path[i] - global_position).floor()
					draw_rect(Rect2(at, Vector2(2, 2)), _c(1 if i % 2 == 0 else 2, 0.9))
					if i % 8 == 0:
						PatternArt.sprite(self, glyphs[int(i / 8.0) % 4], at + Vector2(0, -5), pal, 0.85)
				var start := (_path[0] - global_position).floor()
				PX.arc(self, start, 6.0 + roundf(2.0 * sin(now * 8.0)), 0.0, TAU, 0, _c(0, 0.9), 1.0)
		"totem":
			PatternArt.sprite(self, "totem", Vector2.ZERO, pal, fade, false, true)
			# The crystal on top pulses as it gathers its next strike.
			var gather := 1.0 - clampf(_tick / maxf(float(ability["interval"]), 0.1), 0.0, 1.0)
			PX.arc(self, Vector2(0, -16), 3.0 + 4.0 * gather, 0.0, TAU, 0, _c(0, fade * gather), 1.0)
		"decoy":
			var sway := roundf(sin(now * 3.0))
			PatternArt.sprite(self, "decoy", Vector2(sway, 0), pal, fade, false, true)
			_ground_ring(22.0 + 3.0 * sin(now * 5.0), _c(2, 0.6 * fade), 0.4, now)
		"turret":
			var aim := global_position.direction_to(player.aim_point(500.0))
			PatternArt.sprite(self, "turret", Vector2.ZERO, pal, fade, aim.x < 0.0, true)
		"possess":
			# A ring of spirit chains round the held foe, and wisps.
			_ground_ring(14.0, _c(2, fade), 0.3, now * 2.0)
			for i in 4:
				var a := now * 3.0 + TAU * i / 4.0
				var at := Vector2(cos(a) * 12.0, sin(a) * 5.0 - 22.0 - 3.0 * sin(now * 5.0 + i))
				draw_rect(Rect2(at.floor(), Vector2(2, 2)), _c(i % 2, fade))
			PatternArt.sprite(self, "hand", Vector2(0, -44), pal, 0.7 * fade)
		"pack":
			var wolves: Array = data.get("wolves", [])
			var frame := "wolf_a" if int(now * 8.0) % 2 == 0 else "wolf_b"
			for wolf: Dictionary in wolves:
				var at: Vector2 = (wolf["at"] as Vector2) - global_position
				var going: Vector2 = wolf.get("was", at)
				wolf["was"] = at
				PatternArt.sprite(self, frame, at + Vector2(0, -2), pal, 0.85 * fade, at.x < going.x, true)
		"orbit":
			var blades := int(data.get("blades", 0))
			var r := float(ability["radius"])
			for i in blades:
				var angle := float(data.get("spin", 0.0)) + TAU * i / float(maxi(blades, 1))
				PatternArt.sprite_turned(self, "blade", Vector2.from_angle(angle) * r, pal, angle + PI / 2.0, fade)
		"clone", "rewind":
			var sprite: AnimatedSprite2D = player.get_node_or_null("Visual/Sprite")
			if sprite and sprite.sprite_frames:
				var tex := sprite.sprite_frames.get_frame_texture(sprite.animation, sprite.frame)
				if tex:
					var size := tex.get_size() * sprite.global_scale.abs()
					var rect := Rect2((Vector2(-size.x * 0.5, -size.y * 0.85)).floor(), size)
					# The silhouette in the kind's own shade, its outline in another.
					for offset: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
						draw_texture_rect(tex, Rect2(rect.position + offset, rect.size), false, _c(4, 0.6 * fade))
					draw_texture_rect(tex, rect, false, _c(1 if kind == "clone" else 2, (0.65 if kind == "clone" else 0.45) * fade))
			if kind == "rewind":
				PatternArt.sprite(self, "hourglass", Vector2(0, -60), pal, fade)
				PX.arc(self, Vector2(0, -60), 9.0, -PI / 2.0, -PI / 2.0 + TAU * clampf(left / life, 0.0, 1.0), 0, _c(1, fade), 1.0)
			else:
				for i in 3:
					var y := -fmod(now * 30.0 + i * 12.0, 36.0)
					draw_rect(Rect2(Vector2(roundf(sin(now * 5.0 + i) * 8.0), y), Vector2.ONE), _c(0, 0.8 * fade))
