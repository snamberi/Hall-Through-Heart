class_name PatternRunner
extends Node
## Plays out the forty newer ability shapes (AbilityPatterns) for the
## player's AbilityUser, and keeps what they leave behind between casts:
## marks on foes (seeds, detonation marks, the hunt, weak points, Primed),
## stances (riposte, soak, thorns, last stand, catch), the charge bank, the
## heartbeat rhythm, the clone, a waiting twincast and the reactions between
## ailments.
##
## Reactions (two ailments meeting on one foe, from any ability):
##   burn + chill    Steam: the foe is blinded and stunned, a small blast
##   burn + poison   Combust: an explosion
##   chill + bleed   Shatter: one heavy blow
##   poison + bleed  Fester: the foe takes more from everything for a while
##   chill + poison  Brittle: a long stun
##   burn + bleed    Cauterize: the bleeding left lands all at once

const FX := preload("res://scripts/effects/ability_fx.gd")
## The heartbeat that Rhythm and Charged Shot keep time with.
const BEAT := 0.8
const BEAT_WINDOW := 0.13
const PRIMED_SECONDS := 6.0
const PRIMED_POWER := 1.5
const BANK_MOST := 12
## Each kind's own cast: a row of the body sheet and a motion of the
## figure over it (PlayerAnimator.play_cast).
const POSES := {
	"grapple": ["thrust", "lunge"], "rebound": ["dodge", "spin"], "rewind": ["cast", "rise"], "slide": ["dodge", "crouch"],
	"vault": ["dodge", "hop"], "tether": ["attack", "lean"], "ember_trail": ["cast", "stomp"], "well": ["cast", "kneel"],
	"mirror": ["cast", "brace"], "quicksand": ["smash", "kneel"], "bubble": ["cast", "rise"], "rune_loop": ["cast", "stomp"],
	"totem": ["smash", "kneel"], "boomerang": ["attack", "throw"], "ricochet": ["attack", "throw"], "charged": ["shoot", "brace"],
	"seeds": ["cast", "throw"], "beam": ["cast", "brace"], "orbit": ["cast", "rise"], "decoy": ["cast", "throw"],
	"clone": ["cast", "rise"], "turret": ["smash", "kneel"], "possess": ["cast", "lunge"], "pack": ["cast", "beat"],
	"rhythm": ["attack", "beat"], "charge_bank": ["smash", "stomp"], "reaper": ["heavy", "reap"], "mix": ["cast", "lunge"],
	"three_step": ["thrust", "lunge"], "launch": ["heavy", "uppercut"], "riposte": ["attack", "brace"], "soak": ["cast", "brace"],
	"thorns": ["cast", "brace"], "last_stand": ["heavy", "stomp"], "catch": ["cast", "brace"], "magnet": ["cast", "stomp"],
	"detonate": ["cast", "lunge"], "steal": ["thrust", "lunge"], "weak_point": ["shoot", "lean"], "twincast": ["cast", "rise"],
}
## The shot each kind throws (PatternArt.Shot).
const SHOT_ART := {"boomerang": "boomerang", "ricochet": "ricochet", "charged": "charged", "seeds": "seeds", "orbit": "blade", "turret": "bolt"}
const REACTIONS := {
	"burn+chill": "Steam", "burn+poison": "Combust", "bleed+chill": "Shatter",
	"bleed+poison": "Fester", "chill+poison": "Brittle", "bleed+burn": "Cauterize",
}

var user: AbilityUser
var player: Player
## Enemy -> {mark kind: seconds left}
var marks: Dictionary = {}
## Enemy -> seeds planted in it
var seeds: Dictionary = {}
## Enemy -> strikes left on its weak point
var weak_hits: Dictionary = {}
var weak_crit: Dictionary = {}
## ability id -> beats in a row
var rhythm: Dictionary = {}
## ability id -> the next step of a Three-Step
var steps: Dictionary = {}
## ability id -> damage factor of a Reaper's free cast
var reaped: Dictionary = {}
## Plain hits stored for a Charge Bank.
var bank := 0
## kind -> {"left", "a", "damage", ...}
var stance: Dictionary = {}
var soaked := 0.0
var _clone: AbilityField
var _clone_left := 0
var _clone_share := 0.6
var _twin: Dictionary = {}
var _orbit: AbilityField
var _orbit_id := ""
## ability id -> {"field", "at", "health"}
var _rewinds: Dictionary = {}
var _backstab := false
var _depth := 0
var _layer: Node2D
## The kind being cast now, for its body row and motion (POSES).
var _shape_now := ""
var _last_beat := -1
var _beat_cue := false


func setup(p_user: AbilityUser, p_player: Player) -> void:
	user = p_user
	player = p_player


func _ready() -> void:
	if player == null:
		return
	var layer := MarkLayer.new()
	layer._runner = self
	_layer = layer
	player.get_parent().add_child.call_deferred(layer)


func _exit_tree() -> void:
	if is_instance_valid(_layer):
		_layer.queue_free()


func _physics_process(delta: float) -> void:
	for enemy: Variant in marks.keys():
		if not is_instance_valid(enemy) or (enemy as Enemy).health.is_dead():
			marks.erase(enemy)
			seeds.erase(enemy)
			weak_hits.erase(enemy)
			continue
		var kinds: Dictionary = marks[enemy]
		for kind: String in kinds.keys():
			kinds[kind] = float(kinds[kind]) - delta
			if float(kinds[kind]) <= 0.0:
				kinds.erase(kind)
				if kind == "seed":
					seeds.erase(enemy)
				elif kind == "weak":
					weak_hits.erase(enemy)
		if kinds.is_empty():
			marks.erase(enemy)
	for kind: String in stance.keys():
		var held: Dictionary = stance[kind]
		held["left"] = float(held["left"]) - delta
		if kind == "catch":
			_catch_step(held)
		if float(held["left"]) <= 0.0:
			stance.erase(kind)
			_stance_over(kind, held)
	if not _twin.is_empty():
		_twin["left"] = float(_twin["left"]) - delta
		if float(_twin["left"]) <= 0.0:
			_twin.clear()
	_beat_step()


# ------------------------------------------------------------- helpers

func _wait(seconds: float) -> bool:
	return await user._wait(seconds)


## The cast's own body row and motion, fitted into `seconds`.
func _anim(seconds: float) -> void:
	var pose: Array = POSES.get(_shape_now, ["attack", "lunge"])
	player.play_cast_animation(str(pose[0]), str(pose[1]), seconds)


## A rope, chain, zap or beam in the kind's own colours (PatternArt.Line).
func _line(style: String, from: Vector2, to: Vector2, look: String, tint: Color, seconds: float = 0.3) -> PatternArt.Line:
	return PatternArt.Line.make(player.get_parent(), style, from, to, PatternArt.palette(look, tint), seconds)


## Whether the key that cast the ability is still held down.
func held() -> bool:
	return user.held_action != "" and InputMap.has_action(user.held_action) and Input.is_action_pressed(user.held_action)


## Whether now is on the heartbeat (within BEAT_WINDOW of a beat).
static func on_beat() -> bool:
	var phase := fmod(Time.get_ticks_msec() / 1000.0, BEAT)
	return phase < BEAT_WINDOW or phase > BEAT - BEAT_WINDOW


func enemies_near(point: Vector2, radius: float) -> Array[Enemy]:
	var out: Array[Enemy] = []
	for node in get_tree().get_nodes_in_group("combat_targets"):
		var enemy := node as Enemy
		if enemy and not enemy.health.is_dead() and enemy.global_position.distance_to(point) < radius + enemy.body_radius:
			out.append(enemy)
	return out


func nearest(point: Vector2, reach: float, excluding: Array) -> Enemy:
	return user._nearest_enemy(point, reach, excluding)


## The foe an aimed move goes for: the locked foe if near enough, else the
## one closest to the line of aim within reach.
func pick(direction: Vector2, reach: float, allow_behind: bool = false) -> Enemy:
	if player.lock_on and player.lock_on.is_locked():
		var locked := player.lock_on.target as Enemy
		if locked and not locked.health.is_dead() and locked.global_position.distance_to(player.global_position) < reach * 1.2:
			return locked
	var best: Enemy = null
	var best_score := INF
	for node in get_tree().get_nodes_in_group("combat_targets"):
		var enemy := node as Enemy
		if enemy == null or enemy.health.is_dead():
			continue
		var offset := enemy.global_position - player.global_position
		var distance := offset.length()
		if distance > reach or distance < 1.0:
			continue
		var facing := offset.normalized().dot(direction)
		if facing < 0.35 and not allow_behind:
			continue
		var score := distance * (2.0 - facing)
		if score < best_score:
			best_score = score
			best = enemy
	return best


## Moves a foe by `offset` (stopping at walls). Bosses barely shift.
func drag(enemy: Enemy, offset: Vector2) -> void:
	if not is_instance_valid(enemy) or enemy.net_puppet or enemy.health.is_dead():
		return
	if enemy.rank >= Enemy.Rank.MINIBOSS:
		offset *= 0.2
	elif enemy.rank >= Enemy.Rank.ELITE:
		offset *= 0.6
	enemy.move_and_collide(offset)


func blast(center: Vector2, a: Dictionary, damage: float) -> void:
	var b := a.duplicate()
	if not b.has("knockback"):
		b["knockback"] = 300.0
	if not b.has("radius"):
		b["radius"] = 80.0
	user._blast(center, b, damage)


func lay_status(a: Dictionary, enemies: Array, damage: float) -> void:
	user._apply_status(a, enemies, damage)


func zap(from: Vector2, enemy: Enemy, damage: float, color: Color, look: String = "totem") -> void:
	_line("zap", from, enemy.global_position + Vector2(0, -14), look, color, 0.22)
	player.hit_enemy(enemy, damage, Vector2.ZERO)
	HitSpark.spawn(player.get_parent(), enemy.global_position + Vector2(0, -14), color)


func mark(enemy: Enemy, kind: String, seconds: float) -> void:
	if not is_instance_valid(enemy):
		return
	var kinds: Dictionary = marks.get(enemy, {})
	kinds[kind] = maxf(float(kinds.get(kind, 0.0)), seconds)
	marks[enemy] = kinds


func has_mark(enemy: Enemy, kind: String) -> bool:
	return marks.has(enemy) and (marks[enemy] as Dictionary).has(kind)


func clear_mark(enemy: Enemy, kind: String) -> void:
	if marks.has(enemy):
		(marks[enemy] as Dictionary).erase(kind)


func marked(kind: String) -> Array[Enemy]:
	var out: Array[Enemy] = []
	for enemy: Variant in marks:
		if is_instance_valid(enemy) and (marks[enemy] as Dictionary).has(kind):
			out.append(enemy as Enemy)
	return out


func _words(text: String, color: Color = UITheme.ON_WORLD_INFO, at: Vector2 = Vector2.INF) -> void:
	var where := player.global_position + Vector2(0, -58) if at == Vector2.INF else at
	DamageNumber.spawn_text(player.get_parent(), where, text, color, 13)


## The move found nothing to work on: most of its cooldown comes back.
func _fizzle(id: String, text: String) -> void:
	_words(text)
	if user.cooldowns.has(id):
		user.cooldowns[id] = minf(float(user.cooldowns[id]), 0.6)


func _color(a: Dictionary) -> Color:
	return user._color(a)


func _travel(to: Vector2, seconds: float, invulnerable: bool = true) -> bool:
	player.begin_ability(seconds + 0.05 if invulnerable else 0.0, true)
	var from := player.global_position
	var velocity := (to - from) / maxf(seconds, 0.05)
	var elapsed := 0.0
	while elapsed < seconds:
		player.velocity = velocity
		user._spawn_trail()
		if not await _wait(0.03):
			return false
		elapsed += 0.03
	player.end_ability_motion()
	return true


func _shot_config(a: Dictionary, id: String) -> Dictionary:
	var config: Dictionary = (a.get("projectile", {}) as Dictionary).duplicate()
	if a.has("status") and not config.has("status"):
		config["status"] = a["status"]
	config["color"] = _color(a)
	config["ability_id"] = id
	config["ability_ref"] = a
	var shape := str(a.get("shape", ""))
	if SHOT_ART.has(shape):
		config["art"] = SHOT_ART[shape]
		config["art_look"] = shape
	return config


func _fire(a: Dictionary, id: String, direction: Vector2, damage: float, config: Dictionary = {}) -> void:
	var shot := _shot_config(a, id)
	shot.merge(config, true)
	var count := maxi(int(a.get("count", 1)), 1)
	for i in count:
		var offset := 0.0 if count == 1 else lerpf(-0.5, 0.5, i / float(count - 1)) * deg_to_rad(float(a.get("spread", 0.0)))
		Projectile.fire(player, direction.rotated(offset), shot, damage)


func _cone(a: Dictionary, direction: Vector2, damage: float, reach_scale: float = 1.0, arc_override: float = -1.0) -> Array:
	var weapon := player.equipment.weapon_profile()
	var reach: float = float(weapon["range"]) * float(a.get("reach", 1.2)) * reach_scale
	var arc := float(a.get("arc", 90.0)) if arc_override < 0.0 else arc_override
	player.show_slash(direction, reach, arc, 0.28, _color(a))
	var hit: Array = []
	if player.strike_arc(direction, reach, arc, damage, float(a.get("knockback", 200.0)), hit) > 0:
		player.shake_camera(5.0)
	return hit


func _stun_all(enemies: Array, seconds: float) -> void:
	if seconds <= 0.0:
		return
	for enemy: Variant in enemies:
		if is_instance_valid(enemy):
			(enemy as Enemy).stun(seconds)


# --------------------------------------------------------------- casts

func run(id: String, a: Dictionary, direction: Vector2, damage: float) -> void:
	_shape_now = str(a["shape"])
	# Each kind's own flourish as it goes off (PatternArt), and its own pose
	# for the kinds that play out in a moment.
	# A sword's own twist (SwordTwists) has a flourish of its own instead.
	if TwistArt.has_cast(SwordTwists.of(a)):
		TwistArt.cast(player.get_parent(), player, SwordTwists.of(a), _color(a), direction, float(a.get("radius", 40.0)))
	else:
		PatternArt.cast(player.get_parent(), player.global_position, _shape_now, _color(a), direction, player, float(a.get("radius", 40.0)))
	if _shape_now in ["ember_trail", "well", "mirror", "quicksand", "bubble", "rune_loop", "totem", "orbit", "decoy", "clone", "turret",
			"possess", "pack", "riposte", "soak", "thorns", "last_stand", "catch", "detonate", "steal", "weak_point", "twincast"]:
		_anim(0.4)
	match _shape_now:
		"grapple":
			await _grapple(a, direction, damage)
		"rebound":
			await _rebound(a, direction, damage)
		"rewind":
			await _rewind(id, a, damage)
		"slide":
			await _slide(a, direction, damage)
		"vault":
			await _vault(a, direction, damage)
		"tether":
			await _tether(id, a, direction, damage)
		"ember_trail":
			AbilityField.spawn(self, "patches", player.global_position, a, damage, float(a["duration"]) + float(a["patch_life"]), {"follow": float(a["duration"])})
			player.buffs.add("ember_trail", str(a["name"]), float(a["duration"]), {"move_speed": {"percent": 0.15}})
		"well":
			_place(a, direction, "well", damage, float(a["duration"]))
		"mirror":
			var at := player.global_position + direction * float(a["distance"])
			AbilityField.spawn(self, "mirror", at, a, damage, float(a["duration"]), {"side": direction.orthogonal(), "dir": direction})
			RingBurst.spawn(player.get_parent(), at, _color(a), 40.0)
		"quicksand":
			_place(a, direction, "sand", damage, float(a["duration"]))
		"bubble":
			AbilityField.spawn(self, "bubble", player.global_position, a, damage, float(a["duration"]))
			RingBurst.spawn(player.get_parent(), player.global_position, _color(a), float(a["radius"]))
		"rune_loop":
			AbilityField.spawn(self, "loop", player.global_position, a, damage, float(a["window"]))
			player.buffs.add("rune_loop", str(a["name"]), float(a["window"]), {"move_speed": {"percent": 0.25}})
			_words("Run a circle round them!", _color(a))
		"totem":
			_place(a, direction, "totem", damage, float(a["duration"]))
		"boomerang", "ricochet":
			player.begin_ability()
			_anim(0.3)
			if await _wait(0.1):
				_fire(a, id, direction, damage)
				await _wait(0.12)
		"charged":
			await _charged(id, a, direction, damage)
		"seeds":
			await _seeds(id, a, direction, damage)
		"beam":
			await _beam(a, damage)
		"orbit":
			_orbit_cast(id, a, direction, damage)
		"decoy":
			_place(a, direction, "decoy", damage, float(a["duration"]))
		"clone":
			if is_instance_valid(_clone):
				_clone.queue_free()
			_clone = AbilityField.spawn(self, "clone", player.global_position + direction * 30.0, a, damage, float(a["duration"]))
			_clone_left = int(a["echoes"])
			_clone_share = float(a["share"])
			_words("Your clone waits for your next %d" % _clone_left, _color(a))
		"turret":
			var at := player.global_position + direction.orthogonal() * 28.0
			AbilityField.spawn(self, "turret", at, a, damage, float(a["duration"]), {"id": id})
		"possess":
			_possess(id, a, direction, damage)
		"pack":
			_pack(a, direction, damage)
		"rhythm":
			await _rhythm(id, a, direction, damage)
		"charge_bank":
			await _charge_bank(id, a, damage)
		"reaper":
			await _reaper(id, a, direction, damage)
		"mix":
			await _mix(a, direction, damage)
		"three_step":
			await _three_step(id, a, direction, damage)
		"launch":
			await _launch(a, direction, damage)
		"riposte", "soak", "thorns", "last_stand", "catch":
			_stance(a["shape"], a, damage)
		"magnet":
			await _magnet(a, damage)
		"detonate":
			_detonate(id, a, direction, damage)
		"steal":
			_steal(a, direction)
		"weak_point":
			_weak_point(a, direction)
		"twincast":
			_twin = {"left": float(a["window"]), "a": a}
			_words("Your next ability fires twice", _color(a))


func _place(a: Dictionary, direction: Vector2, kind: String, damage: float, seconds: float) -> void:
	var at := player.global_position + direction * float(a.get("distance", 0.0))
	if not player.has_line_to(at):
		at = player.global_position + direction * float(a.get("distance", 0.0)) * 0.4
	AbilityField.spawn(self, kind, at, a, damage, seconds)
	RingBurst.spawn(player.get_parent(), at, _color(a), minf(float(a.get("radius", 60.0)), 120.0))


# --- movement

func _grapple(a: Dictionary, direction: Vector2, damage: float) -> void:
	player.begin_ability()
	_anim(0.25)
	var reach := float(a["reach"])
	var target := pick(direction, reach)
	var from := player.global_position + Vector2(0, -14)
	if not await _wait(0.18):
		return
	var dragging := held()
	if target == null:
		var space := player.get_world_2d().direct_space_state
		var query := PhysicsRayQueryParameters2D.create(player.global_position, player.global_position + direction * reach, TerrainTiles.WALL_COLLISION)
		var hit := space.intersect_ray(query)
		if hit.is_empty():
			_line("rope", from, from + direction * reach, "grapple", _color(a))
			return
		var point: Vector2 = hit["position"]
		_line("rope", from, point, "grapple", _color(a))
		PatternArt.hit(player.get_parent(), point, "grapple", _color(a), direction)
		await _travel(point - direction * 22.0, 0.22)
		return
	_line("rope", from, target.global_position + Vector2(0, -14), "grapple", _color(a), 0.45)
	if dragging and target.rank < Enemy.Rank.MINIBOSS:
		var elapsed := 0.0
		while elapsed < 0.24 and is_instance_valid(target):
			var gap := target.global_position - player.global_position
			if gap.length() > 34.0:
				drag(target, -gap.normalized() * minf(gap.length() - 30.0, 34.0))
			if not await _wait(0.03):
				return
			elapsed += 0.03
		if is_instance_valid(target):
			player.hit_enemy(target, damage, direction * 80.0)
			target.stun(float(a.get("stun", 0.5)))
			lay_status(a, [target], damage)
		return
	var toward := player.global_position.direction_to(target.global_position)
	if not await _travel(target.global_position - toward * 30.0, 0.22):
		return
	if is_instance_valid(target):
		player.hit_enemy(target, damage, toward * float(a["knockback"]))
		target.stun(float(a.get("stun", 0.5)) * 0.6)
		lay_status(a, [target], damage)
	if float(a.get("arrive_blast", 0.0)) > 0.0:
		blast(player.global_position, {"radius": 80.0, "knockback": 360.0, "color": _color(a)}, damage * float(a["arrive_blast"]))


func _rebound(a: Dictionary, direction: Vector2, damage: float) -> void:
	var legs := int(a["bounces"]) + 1
	var leg_time := 0.2
	var speed := float(a["distance"]) / leg_time
	player.begin_ability(leg_time * legs + 0.1, true)
	_anim(leg_time * legs)
	var heading := direction
	var power := damage
	var bounced := 0
	var hit: Array = []
	var elapsed := 0.0
	# Where it began, bounced and stopped, for a sword's twist (SwordTwists).
	var points: Array[Vector2] = [player.global_position]
	while elapsed < leg_time * legs:
		player.velocity = heading * speed
		player.strike_circle(player.global_position, float(a["radius"]), power, float(a["knockback"]), hit)
		user._spawn_trail()
		if not await _wait(0.03):
			return
		elapsed += 0.03
		if player.get_slide_collision_count() > 0 and bounced < int(a["bounces"]):
			var normal := player.get_last_slide_collision().get_normal()
			heading = heading.bounce(normal).normalized()
			bounced += 1
			points.append(player.global_position)
			power *= 1.0 + float(a["growth"])
			if bounced > 0 and not hit.is_empty():
				if float(a.get("bounce_stun", 0.0)) > 0.0:
					_stun_all(hit, float(a["bounce_stun"]))
				lay_status(a, hit, power)
			hit = []
			player.shake_camera(6.0)
			RingBurst.spawn(player.get_parent(), player.global_position, _color(a), 50.0)
			if float(a.get("bounce_blast", 0.0)) > 0.0:
				blast(player.global_position, {"radius": 70.0, "knockback": 300.0, "color": _color(a)}, power * float(a["bounce_blast"]))
	player.end_ability_motion()
	lay_status(a, hit, power)
	points.append(player.global_position)
	if SwordTwists.of(a) != "":
		SwordTwists.after_rebound(self, a, points, power)


func _rewind(id: String, a: Dictionary, damage: float) -> void:
	if _rewinds.has(id):
		var held_mark: Dictionary = _rewinds[id]
		_rewinds.erase(id)
		user.close_recast(id)
		var field: Variant = held_mark.get("field")
		var back: Vector2 = held_mark["at"]
		PatternArt.hit(player.get_parent(), player.global_position, "rewind", _color(a), Vector2.UP, 30.0)
		player.global_position = back
		if is_instance_valid(field):
			(field as AbilityField).queue_free()
		var was := float(held_mark["health"])
		if player.health.current < was:
			player.health.heal(was - player.health.current)
		if a.get("cleanse", false):
			player.cleanse()
			player.grant_invulnerability(1.0)
		RingBurst.spawn(player.get_parent(), back, _color(a), float(a["radius"]))
		if a.get("return_blast", false) or damage > 0.0:
			blast(back, a, maxf(damage, 0.8))
		return
	var marker := AbilityField.spawn(self, "rewind", player.global_position, a, damage, float(a["window"]))
	_rewinds[id] = {"field": marker, "at": player.global_position, "health": player.health.current}
	user.open_recast(id, float(a["window"]))
	_words("Cast again to snap back", _color(a))


func rewind_gone(field: AbilityField) -> void:
	for id: String in _rewinds.keys():
		if _rewinds[id].get("field") == field:
			_rewinds.erase(id)
			user.close_recast(id)


func _slide(a: Dictionary, direction: Vector2, damage: float) -> void:
	var duration := 0.28
	player.begin_ability(duration + 0.1, true)
	_anim(duration)
	var hit: Array = []
	var elapsed := 0.0
	while elapsed < duration:
		player.velocity = direction * float(a["distance"]) / duration
		var before := hit.size()
		player.strike_circle(player.global_position, float(a["radius"]), damage, float(a["knockback"]), hit)
		for i in range(before, hit.size()):
			(hit[i] as Enemy).stun(float(a.get("stun", 0.9)))
		user._spawn_trail()
		if not await _wait(0.03):
			return
		elapsed += 0.03
	player.end_ability_motion()
	lay_status(a, hit, damage)
	if float(a.get("kick_up", 0.0)) > 0.0 and not hit.is_empty():
		var up := hit[-1] as Enemy
		if is_instance_valid(up):
			up.launch(float(a["kick_up"]))
	if float(a.get("haste", 0.0)) > 0.0:
		player.buffs.add("slide_haste", "Quickened", float(a["haste"]), {"move_speed": {"percent": 0.3}})


func _vault(a: Dictionary, direction: Vector2, damage: float) -> void:
	var distance := float(a["distance"])
	var target := pick(direction, distance)
	var landing := player.global_position + direction * distance
	if target:
		var over := player.global_position.direction_to(target.global_position)
		landing = target.global_position + over * 52.0
	if not player.has_line_to(landing):
		landing = player.global_position + (landing - player.global_position) * 0.5
	_anim(0.4)
	if not await _travel(landing, 0.3):
		return
	if is_instance_valid(target):
		player.hit_enemy(target, damage, Vector2.ZERO)
		lay_status(a, [target], damage)
	var near := player.strike_circle(player.global_position, float(a["radius"]), damage * 0.4, float(a["knockback"]))
	if near > 0:
		player.shake_camera(4.0)
	if a.get("vanish", false):
		for enemy: Enemy in enemies_near(player.global_position, 220.0):
			if enemy.rank < Enemy.Rank.BOSS:
				enemy.lose_track()
	var power := 0.4 + float(a.get("backstab_power", 0.0))
	player.buffs.add("vault_backstab", "Backstab ready", float(a["backstab"]), {"critical_chance": {"flat": 1.0}, "critical_damage": {"flat": power}})
	_backstab = true
	RingBurst.spawn(player.get_parent(), player.global_position, _color(a), 40.0)


func _tether(id: String, a: Dictionary, direction: Vector2, damage: float) -> void:
	var target := pick(direction, float(a["reach"]))
	if target == null:
		_fizzle(id, "No foe in reach")
		return
	var duration := float(a["duration"])
	var radius := float(a["radius"])
	player.begin_ability(0.2, true)
	var angle := target.global_position.direction_to(player.global_position).angle()
	var gap := duration / maxf(float(a["hits"]), 1.0)
	var next_hit := 0.0
	var elapsed := 0.0
	var chain := _line("chain", player.global_position + Vector2(0, -14), target.global_position + Vector2(0, -14), "tether", _color(a))
	chain.held = true
	_anim(duration)
	var swept: Array = [target]
	while elapsed < duration and is_instance_valid(target) and not target.health.is_dead():
		angle += 5.5 * 0.03
		var goal := target.global_position + Vector2.from_angle(angle) * radius
		player.velocity = ((goal - player.global_position) / 0.06).limit_length(1100.0)
		user._spawn_trail()
		if elapsed >= next_hit:
			next_hit += gap
			player.show_slash(player.global_position.direction_to(target.global_position), 40.0, 90.0, 0.12, _color(a))
			player.hit_enemy(target, damage, Vector2.ZERO)
			if a.get("sweep", false):
				player.strike_circle(player.global_position, 40.0, damage * 0.5, 160.0, swept)
				swept = [target]
		if is_instance_valid(target):
			chain.set_ends(player.global_position + Vector2(0, -14), target.global_position + Vector2(0, -14))
		if not await _wait(0.03):
			chain.queue_free()
			return
		elapsed += 0.03
	chain.queue_free()
	player.end_ability_motion()
	if is_instance_valid(target):
		lay_status(a, [target], damage)
		if float(a.get("finish_blast", 0.0)) > 0.0:
			blast(target.global_position, {"radius": 90.0, "knockback": 450.0, "color": _color(a)}, damage * float(a["finish_blast"]))


# --- zones

func erupt_loop(path: PackedVector2Array, a: Dictionary, damage: float) -> void:
	if path.size() < 3:
		return
	var center := Vector2.ZERO
	for point in path:
		center += point
	center /= path.size()
	var far := 0.0
	for point in path:
		far = maxf(far, point.distance_to(center))
	var hit: Array = []
	for enemy: Enemy in enemies_near(center, far + 20.0):
		if Geometry2D.is_point_in_polygon(enemy.global_position, path):
			player.hit_enemy(enemy, damage, center.direction_to(enemy.global_position) * float(a.get("knockback", 400.0)))
			hit.append(enemy)
	lay_status(a, hit, damage)
	RingBurst.spawn(player.get_parent(), center, _color(a), far)
	PatternArt.hit(player.get_parent(), center, "rune_loop", _color(a), Vector2.UP, far)
	PatternArt.cast(player.get_parent(), center, "rune_loop", _color(a), Vector2.UP, null, far)
	player.shake_camera(9.0)
	_words("The loop erupts!" if not hit.is_empty() else "The loop closes", _color(a), center + Vector2(0, -30))


# --- shots

func caught_shot(config: Dictionary) -> void:
	var a: Dictionary = config.get("ability_ref", {})
	var id := str(config.get("ability_id", ""))
	if user.cooldowns.has(id):
		user.cooldowns[id] = float(user.cooldowns[id]) * (1.0 - float(a.get("catch_refund", 0.5)))
		_words("Caught!", UITheme.GOLD)


func _charged(id: String, a: Dictionary, direction: Vector2, damage: float) -> void:
	player.begin_ability(0.0, true)
	_anim(0.3)
	var charge := float(a["charge"])
	var elapsed := 0.0
	var rung := 0
	while elapsed < charge and held():
		if not await _wait(0.05):
			return
		elapsed += 0.05
		if int(elapsed / 0.3) > rung:
			rung = int(elapsed / 0.3)
			RingBurst.spawn(player.get_parent(), player.global_position + Vector2(0, -14), _color(a), 18.0 + rung * 8.0)
	var share := clampf(elapsed / charge, 0.0, 1.0)
	var power := lerpf(1.0, float(a["most"]), share)
	var config := {}
	var shot: Dictionary = a["projectile"]
	config["radius"] = float(shot["radius"]) * (1.0 + share * 0.6)
	if share >= 1.0 and a.get("full_pierce", false):
		config["pierce"] = true
		config["explode"] = 60.0
	var beat := on_beat()
	if beat:
		config["sure_crit"] = true
		_words("On the beat!", UITheme.GOLD)
		if float(a.get("beat_refund", 0.0)) > 0.0 and user.cooldowns.has(id):
			user.cooldowns[id] = float(user.cooldowns[id]) * (1.0 - float(a["beat_refund"]))
	_anim(0.2)
	_fire(a, id, player.aim_direction() if elapsed > 0.0 else direction, damage * power, config)
	player.shake_camera(3.0 + 5.0 * share)
	await _wait(0.12)


func _seeds(id: String, a: Dictionary, direction: Vector2, damage: float) -> void:
	if user.recasting:
		user.close_recast(id)
		var bloomed := 0
		for enemy: Variant in seeds.keys():
			if not is_instance_valid(enemy):
				continue
			var foe := enemy as Enemy
			var stacks := int(seeds[enemy])
			var bloom := {"radius": float(a["bloom"]) * (1.0 + 0.15 * (stacks - 1)), "knockback": float(a["knockback"]), "color": _color(a),
				"stun": float(a.get("stun", 0.0))}
			if a.get("bloom_poison", false):
				bloom["status"] = {"status": "poison", "duration": 4.0, "power": 0.3}
			blast(foe.global_position, bloom, damage * (0.8 + 0.4 * stacks))
			clear_mark(foe, "seed")
			bloomed += 1
		seeds.clear()
		if bloomed == 0:
			_words("No seeds to bloom")
		return
	player.begin_ability()
	_anim(0.3)
	if not await _wait(0.1):
		return
	_fire(a, id, direction, damage * 0.6)
	user.open_recast(id, float(a["window"]))
	await _wait(0.12)


func _beam(a: Dictionary, damage: float) -> void:
	player.begin_ability(0.0, true)
	_anim(0.4)
	var line := _line("beam", player.global_position + Vector2(0, -14), player.global_position + Vector2(0, -14), "beam", _color(a))
	line.held = true
	line.width = float(a["half"]) * 0.8
	var heat: Dictionary = {}
	var elapsed := 0.0
	var end := player.global_position
	var duration := float(a["duration"])
	var space := player.get_world_2d().direct_space_state
	while elapsed < duration and (held() or elapsed < 0.6):
		var aim := player.aim_direction()
		player.face(aim)
		var from := player.global_position + Vector2(0, -14)
		end = from + aim * float(a["length"])
		var query := PhysicsRayQueryParameters2D.create(player.global_position, player.global_position + aim * float(a["length"]), TerrainTiles.WALL_COLLISION)
		var hit := space.intersect_ray(query)
		if not hit.is_empty():
			end = (hit["position"] as Vector2) + Vector2(0, -14)
		line.set_ends(from, end)
		var struck: Array = []
		for enemy: Enemy in enemies_near((from + end) * 0.5, from.distance_to(end) * 0.5 + 20.0):
			var body := enemy.global_position + Vector2(0, -14)
			if Geometry2D.get_closest_point_to_segment(body, from, end).distance_to(body) < float(a["half"]) + enemy.body_radius:
				var ticks := int(heat.get(enemy, 0)) + 1
				heat[enemy] = ticks
				player.hit_enemy(enemy, damage * 0.18 * (1.0 + float(a["heat"]) * ticks), aim * 30.0)
				struck.append(enemy)
		if int(elapsed / 0.1) % 5 == 0:
			lay_status(a, struck, damage * 0.3)
		if not await _wait(0.1):
			break
		elapsed += 0.1
	line.queue_free()
	player.end_ability_motion()
	if float(a.get("end_blast", 0.0)) > 0.0:
		blast(end + Vector2(0, 14), {"radius": 80.0, "knockback": 400.0, "color": _color(a)}, damage * float(a["end_blast"]))


func _orbit_cast(id: String, a: Dictionary, direction: Vector2, damage: float) -> void:
	if user.recasting and is_instance_valid(_orbit) and int(_orbit.data.get("blades", 0)) > 0:
		_orbit.data["blades"] = int(_orbit.data["blades"]) - 1
		var config := {"sprite": 0, "speed": 820.0, "radius": 14.0, "range": 440.0, "knockback": 260.0, "returns": a.get("blades_return", false),
			"pierce": a.get("blades_return", false), "explode": float(a.get("blade_burst", 0.0))}
		var shot := _shot_config(a, id)
		shot.merge(config, true)
		Projectile.fire(player, direction, shot, damage * 1.2)
		if int(_orbit.data["blades"]) > 0:
			user.open_recast(id, maxf(_orbit.left, 0.2))
		else:
			user.close_recast(id)
		return
	if is_instance_valid(_orbit):
		_orbit.queue_free()
	_orbit = AbilityField.spawn(self, "orbit", player.global_position, a, damage, float(a["duration"]), {"blades": int(a["blades"])})
	_orbit_id = id
	user.open_recast(id, float(a["duration"]))


func orbit_gone(field: AbilityField) -> void:
	if field == _orbit:
		user.close_recast(_orbit_id)
		_orbit = null


# --- summons

func clone_gone(field: AbilityField) -> void:
	if field == _clone:
		_clone = null
		_clone_left = 0


func _possess(id: String, a: Dictionary, direction: Vector2, damage: float) -> void:
	var target := pick(direction, float(a["reach"]))
	var weak: bool = target != null and target.rank < Enemy.Rank.MINIBOSS and not target.net_puppet \
		and (target.rank == Enemy.Rank.NORMAL or target.health.current < target.health.max_health * 0.5)
	if not weak:
		_fizzle(id, "No weak foe in reach" if target == null else "Too strong to take over")
		return
	target.lose_track()
	target.possessed_left = float(a["duration"])
	AbilityField.spawn(self, "possess", target.global_position, a, damage, float(a["duration"]), {"enemy": target})
	PatternArt.hit(player.get_parent(), target.global_position + Vector2(0, -14), "possess", _color(a), Vector2.UP, 30.0)
	_words("Possessed!", _color(a), target.global_position + Vector2(0, -50))


func _pack(a: Dictionary, direction: Vector2, damage: float) -> void:
	var aim := player.aim_point(float(a["reach"]))
	var chosen: Array = []
	var first := pick(direction, float(a["reach"]))
	if first:
		chosen.append(first)
	while chosen.size() < int(a["marks"]):
		var next := nearest(aim, float(a["reach"]), chosen)
		if next == null:
			break
		chosen.append(next)
	for enemy: Enemy in chosen:
		mark(enemy, "hunt", float(a["duration"]) + 2.0)
	AbilityField.spawn(self, "pack", player.global_position, a, damage, float(a["duration"]))
	if chosen.is_empty():
		_words("The pack waits for a mark", _color(a))


# --- combos

func _rhythm(id: String, a: Dictionary, direction: Vector2, damage: float) -> void:
	player.begin_ability()
	_anim(0.25)
	var stacks := int(rhythm.get(id, 0))
	var most := int(a["stacks"])
	var in_time := on_beat()
	if in_time:
		stacks = mini(stacks + 1, most)
		_words("Beat x%d" % stacks, UITheme.GOLD)
		RingBurst.spawn(player.get_parent(), player.global_position + Vector2(0, -14), Color(1.0, 0.45, 0.5), 30.0 + stacks * 6.0)
	else:
		stacks = maxi(stacks - 1, 0) if a.get("forgiving", false) else 0
		_words("Off the beat")
	rhythm[id] = stacks
	if not await _wait(0.12):
		return
	var power := damage * (1.0 + float(a["per_stack"]) * stacks)
	var hit := SwordTwists.rhythm_swing(self, a, direction, power, stacks)
	lay_status(a, hit, power)
	if SwordTwists.of(a) != "":
		SwordTwists.after_rhythm(self, a, direction, power, stacks, in_time)
	if stacks >= most and float(a.get("shockwave", 0.0)) > 0.0:
		blast(player.global_position, {"radius": 130.0, "knockback": 500.0, "color": Color(1.0, 0.45, 0.5)}, power * float(a["shockwave"]))
	await _wait(0.12)


func _charge_bank(id: String, a: Dictionary, damage: float) -> void:
	var stored := mini(bank, int(a["most"]))
	if stored <= 0:
		_fizzle(id, "No charges stored: strike first")
		return
	player.begin_ability()
	_anim(0.45)
	if not await _wait(0.2):
		return
	var spend := {"radius": float(a["radius"]) + float(a.get("grow", 0.0)) * stored, "knockback": float(a["knockback"]), "color": _color(a)}
	for key: String in ["status", "stun"]:
		if a.has(key):
			spend[key] = a[key]
	blast(player.global_position, spend, damage * (0.6 + float(a["per_charge"]) * stored))
	_words("%d charges spent" % stored, UITheme.GOLD)
	bank = maxi(bank - stored, 0)
	if int(a.get("bank_refund", 0)) > 0 and stored >= int(a["bank_refund"]):
		user.open_recast(id, 3.0)
	await _wait(0.2)


func _reaper(id: String, a: Dictionary, direction: Vector2, damage: float) -> void:
	var free := user.recasting
	var power := damage * (float(reaped.get(id, 1.0)) if free else 1.0)
	reaped.erase(id)
	user.close_recast(id)
	player.begin_ability()
	_anim(0.35)
	if not await _wait(0.15):
		return
	var hit := _cone(a, direction, power)
	lay_status(a, hit, power)
	var kills := 0
	var kill_at := player.global_position
	for enemy: Variant in hit:
		if is_instance_valid(enemy) and (enemy as Enemy).health.is_dead():
			kills += 1
			kill_at = (enemy as Enemy).global_position
	if kills > 0 and SwordTwists.of(a) == "sentence":
		# The sentence is carried on to the next foe at once (SwordTwists).
		if float(a.get("kill_heal", 0.0)) > 0.0:
			player.health.heal(player.health.max_health * float(a["kill_heal"]) * kills)
		await SwordTwists.carry_sentence(self, a, kill_at, power)
	elif kills > 0:
		if float(a.get("kill_heal", 0.0)) > 0.0:
			player.health.heal(player.health.max_health * float(a["kill_heal"]) * kills)
		if not free:
			reaped[id] = float(a.get("free_power", 1.0))
			user.open_recast(id, float(a["window"]))
			_words("Reap again!", Color(0.9, 0.3, 0.35))
	await _wait(0.15)


func _mix(a: Dictionary, direction: Vector2, damage: float) -> void:
	if SwordTwists.of(a) != "":
		await SwordTwists.mix(self, a, direction, damage)
		return
	player.begin_ability()
	_anim(0.3)
	if not await _wait(0.12):
		return
	var hit := _cone(a, direction, damage)
	var both: Array = a.get("mix", ["burn", "chill"])
	var strength := player.stats.get_stat("physical_damage") * damage
	for enemy: Variant in hit:
		if not is_instance_valid(enemy):
			continue
		var foe := enemy as Enemy
		for status: Variant in both:
			var power := 0.4 if str(status) == "chill" else strength * 0.3
			foe.apply_status(str(status), 3.0, power, player.weapon_type)
		react(foe, float(a.get("combo_power", 1.0)), float(a.get("spread_combo", 0.0)))
	lay_status(a, hit, damage)
	await _wait(0.12)


func _three_step(id: String, a: Dictionary, direction: Vector2, damage: float) -> void:
	var step := int(steps.get(id, 0)) if user.recasting else 0
	var last := 3 if float(a.get("fourth", 0.0)) > 0.0 else 2
	player.begin_ability()
	_anim(0.25)
	if not await _wait(0.1):
		return
	var hit: Array = []
	match step:
		0:
			hit = _cone(a, direction, damage, 1.3, 30.0)
			_words("Thrust")
		1:
			hit = _cone(a, direction, damage * 1.1, 1.0, 200.0)
			_words("Sweep")
		2:
			hit = _cone(a, direction, damage * 1.3, 1.0, 90.0)
			for enemy: Variant in hit:
				if is_instance_valid(enemy):
					(enemy as Enemy).launch(float(a["air"]))
			_words("Launch!")
		_:
			var ahead := player.global_position + direction * 50.0
			blast(ahead, {"radius": 100.0, "knockback": 700.0, "color": _color(a), "stun": 0.6}, damage * float(a["fourth"]))
			_words("Crush!")
	lay_status(a, hit, damage)
	if SwordTwists.of(a) != "":
		SwordTwists.after_step(self, a, direction, damage, step, last, hit)
	if step < last:
		steps[id] = step + 1
		user.open_recast(id, float(a["window"]))
	else:
		steps.erase(id)
		user.close_recast(id)
	await _wait(0.1)


func _launch(a: Dictionary, direction: Vector2, damage: float) -> void:
	player.begin_ability()
	_anim(0.35)
	if not await _wait(0.14):
		return
	var hit := _cone(a, direction, damage)
	var air := float(a["air"])
	for enemy: Variant in hit:
		if is_instance_valid(enemy):
			(enemy as Enemy).launch(air)
			if a.get("aloft_power", false):
				mark(enemy as Enemy, "aloft", air)
	lay_status(a, hit, damage)
	if float(a.get("crash", 0.0)) > 0.0 and not hit.is_empty():
		var timer := get_tree().create_timer(air * 0.85, false)
		var power := damage * float(a["crash"])
		var color := _color(a)
		timer.timeout.connect(func() -> void:
			for enemy: Variant in hit:
				if is_instance_valid(enemy) and not (enemy as Enemy).health.is_dead():
					blast((enemy as Enemy).global_position, {"radius": 60.0, "knockback": 200.0, "color": color}, power))
	await _wait(0.15)


# --- defense

func _stance(kind: String, a: Dictionary, damage: float) -> void:
	var held := {"left": float(a["duration"]), "a": a, "damage": damage}
	if kind == "soak":
		held["room"] = player.health.max_health * float(a["most"])
		soaked = 0.0
	stance[kind] = held
	if kind == "riposte":
		player.buffs.add("riposte_stance", str(a["name"]), float(a["duration"]), {"move_speed": {"percent": -0.4}})
	elif kind == "last_stand" and a.has("mods"):
		player.buffs.add("last_stand", str(a["name"]), float(a["duration"]), a["mods"])
	elif kind == "thorns":
		player.buffs.add("thorns", str(a["name"]), float(a["duration"]), {})


## A blow is about to land on the player: a stance may take it.
func guard_blow(amount: float, source: Vector2) -> float:
	if stance.has("riposte"):
		var held: Dictionary = stance["riposte"]
		stance.erase("riposte")
		player.buffs.remove("riposte_stance")
		_answer(held, source)
		return 0.0
	if stance.has("soak"):
		var held: Dictionary = stance["soak"]
		var room := float(held["room"]) - soaked
		var taken := minf(amount, maxf(room, 0.0))
		soaked += taken
		amount -= taken
		HitSpark.spawn(player.get_parent(), player.global_position + Vector2(0, -16), _color(held["a"]))
		if soaked >= float(held["room"]) - 0.5:
			stance.erase("soak")
			_stance_over("soak", held)
	if stance.has("thorns") and amount > 0.0:
		var held: Dictionary = stance["thorns"]
		var attacker := nearest(source, 90.0, [])
		if attacker:
			var a: Dictionary = held["a"]
			var back := float(held["damage"]) + float(a["share"]) * amount / maxf(player.stats.get_stat("physical_damage"), 1.0)
			player.hit_enemy(attacker, back, source.direction_to(attacker.global_position) * float(a["knockback"]))
			lay_status(a, [attacker], back)
		amount *= 0.85
	if stance.has("last_stand") and amount >= player.health.current:
		amount = maxf(player.health.current - 1.0, 0.0)
		_words("You will not fall", Color(1.0, 0.45, 0.4))
	return amount


func _answer(held: Dictionary, source: Vector2) -> void:
	var a: Dictionary = held["a"]
	var damage := float(held["damage"])
	var direction := player.global_position.direction_to(source)
	if direction == Vector2.ZERO:
		direction = player.facing
	player.face(direction)
	player.grant_invulnerability(0.4)
	var hit: Array = []
	var weapon := player.equipment.weapon_profile()
	var reach: float = float(weapon["range"]) * float(a["reach"])
	if a.get("all_round", false):
		player.show_slash(direction, reach, 340.0, 0.3, _color(a))
		player.strike_circle(player.global_position, reach, damage, float(a["knockback"]), hit)
	else:
		player.show_slash(direction, reach, float(a["arc"]), 0.3, _color(a))
		player.strike_arc(direction, reach, float(a["arc"]), damage, float(a["knockback"]), hit)
	player.play_cast_animation("attack", "lunge", 0.25)
	player.hit_stop(0.08, true)
	lay_status(a, hit, damage)
	_words("Riposte!", UITheme.GOLD)


func _stance_over(kind: String, held: Dictionary) -> void:
	var a: Dictionary = held["a"]
	match kind:
		"soak":
			if soaked > 0.0:
				var power := maxf(soaked * 1.5 / maxf(player.stats.get_stat("physical_damage"), 1.0), 0.5)
				var burst := {"radius": float(a["radius"]), "knockback": float(a["knockback"]), "color": _color(a), "stun": float(a.get("stun", 0.0))}
				blast(player.global_position, burst, power)
				if float(a.get("soak_heal", 0.0)) > 0.0:
					player.health.heal(soaked * float(a["soak_heal"]))
				_words("Released %d" % roundi(soaked), _color(a))
			soaked = 0.0
		"thorns":
			if float(a.get("end_blast", 0.0)) > 0.0:
				blast(player.global_position, {"radius": float(a["radius"]), "knockback": float(a["knockback"]), "color": _color(a)}, float(held["damage"]) * float(a["end_blast"]))
		"last_stand":
			if float(a.get("end_heal", 0.0)) > 0.0:
				player.health.heal(player.health.max_health * float(a["end_heal"]))


func _catch_step(held: Dictionary) -> void:
	var a: Dictionary = held["a"]
	var extra := {"pierce": a.get("throw_pierce", false), "explode": float(a.get("throw_burst", 0.0)), "color": _color(a), "art": "shard", "art_look": "catch"}
	for node in get_tree().get_nodes_in_group("enemy_shots"):
		var shot := node as EnemyProjectile
		if shot and not shot.is_queued_for_deletion() and shot.global_position.distance_to(player.global_position + Vector2(0, -14)) < float(a["radius"]):
			shot.turn_back(player, maxf(float(held["damage"]), 1.0), extra)


# --- tricks

func _magnet(a: Dictionary, damage: float) -> void:
	var pull_time := float(a["pull_time"])
	player.begin_ability(0.0)
	_anim(pull_time + 0.2)
	var radius := float(a["radius"])
	for node in get_tree().get_nodes_in_group("pickups"):
		var pickup := node as Node2D
		if pickup and pickup.global_position.distance_to(player.global_position) < radius:
			var tween := pickup.create_tween()
			tween.tween_property(pickup, "global_position", player.global_position, pull_time)
	for node in get_tree().get_nodes_in_group("enemy_shots"):
		var shot := node as EnemyProjectile
		if shot and shot.global_position.distance_to(player.global_position) < radius:
			HitSpark.spawn(shot.get_parent(), shot.global_position, _color(a))
			shot.queue_free()
	var pulled := enemies_near(player.global_position, radius).filter(func(e: Enemy) -> bool: return e.rank < Enemy.Rank.MINIBOSS)
	var elapsed := 0.0
	while elapsed < pull_time:
		for enemy: Enemy in pulled:
			if is_instance_valid(enemy):
				var gap := enemy.global_position - player.global_position
				if gap.length() > 40.0:
					drag(enemy, -gap.normalized() * minf(gap.length() - 36.0, radius / pull_time * 0.03))
		if not await _wait(0.03):
			return
		elapsed += 0.03
	_stun_all(pulled, float(a.get("stun", 0.0)))
	var shove := {"radius": 90.0, "knockback": float(a["knockback"]), "color": _color(a)}
	if a.has("status"):
		shove["status"] = a["status"]
	blast(player.global_position, shove, damage)


func _detonate(id: String, a: Dictionary, direction: Vector2, damage: float) -> void:
	if user.recasting:
		user.close_recast(id)
		var set_off := 0
		for enemy: Enemy in marked("detonate"):
			clear_mark(enemy, "detonate")
			blast(enemy.global_position, {"radius": float(a["radius"]), "knockback": float(a["knockback"]), "color": _color(a), "stun": float(a.get("stun", 0.0))}, damage)
			set_off += 1
		if set_off == 0:
			_words("No marks left")
		return
	var aim := player.aim_point(float(a["reach"]))
	var chosen: Array = []
	var first := pick(direction, float(a["reach"]))
	if first:
		chosen.append(first)
	while chosen.size() < int(a["targets"]):
		var next := nearest(aim, float(a["reach"]), chosen)
		if next == null:
			break
		chosen.append(next)
	if chosen.is_empty():
		_fizzle(id, "Nothing to mark")
		return
	for enemy: Enemy in chosen:
		mark(enemy, "detonate", float(a["window"]))
		if a.get("exposed", false):
			mark(enemy, "exposed", float(a["window"]))
		HitSpark.spawn(player.get_parent(), enemy.global_position + Vector2(0, -20), _color(a))
	user.open_recast(id, float(a["window"]))
	_words("%d marked: cast again to set them off" % chosen.size(), _color(a))


func _steal(a: Dictionary, direction: Vector2) -> void:
	var victims: Array = []
	if a.get("steal_all", false):
		victims.assign(enemies_near(player.global_position, float(a["reach"])))
	else:
		var one := pick(direction, float(a["reach"]), true)
		if one:
			victims.append(one)
	if victims.is_empty():
		_words("Nothing to steal from")
		return
	var shield_taken := 0.0
	var might := 0.0
	for enemy: Variant in victims:
		var foe := enemy as Enemy
		_line("zap", foe.global_position + Vector2(0, -14), player.global_position + Vector2(0, -14), "steal", _color(a), 0.4)
		if foe.shield > 0.0:
			shield_taken += foe.shield
			foe.shield = 0.0
			foe.queue_redraw()
		might += 0.08 + 0.04 * int(foe.rank)
		foe.apply_status("chill", 3.0, 0.3, player.weapon_type)
	var seconds := float(a["duration"])
	player.buffs.add("stolen_strength", "Stolen Strength", seconds, {"physical_damage": {"percent": minf(might, 0.5)}, "magic_power": {"percent": minf(might, 0.5)}})
	if shield_taken > 0.0:
		player.buffs.add("stolen_ward", "Stolen Ward", seconds, {"damage_taken": {"percent": -0.3}})
	_words("Stolen!", UITheme.GOLD)


func _weak_point(a: Dictionary, direction: Vector2) -> void:
	var target := pick(direction, float(a["reach"]), true)
	if target == null:
		_words("No foe in reach")
		return
	mark(target, "weak", float(a["duration"]))
	weak_hits[target] = int(a["hits"])
	weak_crit[target] = a.get("sure_crit", false)
	if a.get("opens", false):
		target.set_meta("weak_opens", true)
	target.set_meta("weak_stun", float(a["stun"]))
	_words("Weak point!", UITheme.GOLD, target.global_position + Vector2(0, -50))


# ------------------------------------------------------- after a cast

## Every ability, once cast: the clone answers it and a waiting twincast
## fires it again.
func after_cast(id: String, a: Dictionary, direction: Vector2, damage: float) -> void:
	var shape := str(a.get("shape", ""))
	if shape in ["clone", "twincast"] or a.get("replay", false):
		return
	if is_instance_valid(_clone) and _clone_left > 0 and damage > 0.0:
		_clone_left -= 1
		_echo(a, id, direction, damage * _clone_share)
		if _clone_left <= 0:
			_clone.left = minf(_clone.left, 0.6)
	if not _twin.is_empty():
		var twin_a: Dictionary = _twin["a"]
		_twin.clear()
		var price := player.health.max_health * float(twin_a["health_cost"])
		if player.health.current > price + 1.0:
			player.health.take_damage(price)
			DamageNumber.spawn(player.get_parent(), player.global_position, price, Color(0.95, 0.3, 0.3), false, player.health.max_health)
			if twin_a.get("mana_back", false) and a.get("magic", false):
				var pool := player.mana
				pool.current = minf(pool.max_value, pool.current + user.mana_cost(id))
				pool.changed.emit(pool.current, pool.max_value)
			if not await _wait_free(0.2):
				return
			var copy: Dictionary = a.duplicate(true)
			copy["replay"] = true
			copy["damage"] = float(a.get("damage", 0.0)) * float(twin_a["share"])
			_words("Twincast!", _color(twin_a))
			user.replay(id, copy)


func _wait_free(seconds: float) -> bool:
	await get_tree().create_timer(seconds, false).timeout
	return is_instance_valid(player) and not player.is_dead()


## The clone's answer: the same kind of blow from where it stands.
func _echo(a: Dictionary, id: String, direction: Vector2, damage: float) -> void:
	var field := _clone
	await get_tree().create_timer(0.3, false).timeout
	if not is_instance_valid(field) or not is_instance_valid(player):
		return
	var from := field.global_position
	var aim := from.direction_to(player.aim_point(300.0))
	if aim == Vector2.ZERO:
		aim = direction
	PatternArt.cast(player.get_parent(), from, "clone", _color(a), aim, null, 30.0)
	if a.has("projectile"):
		var config := _shot_config(a, id)
		var shot := Projectile.fire(player, aim, config, damage)
		shot.global_position = from + Vector2(0, -14)
	else:
		var reach := clampf(float(a.get("radius", 70.0)), 50.0, 140.0)
		var at := from + aim * minf(float(a.get("distance", 30.0)), 120.0)
		var answer := {"radius": reach, "knockback": float(a.get("knockback", 200.0)), "color": _color(a)}
		if a.has("status"):
			answer["status"] = a["status"]
		blast(at, answer, damage)


# ------------------------------------------------------- blows and ailments

## How much harder a blow lands on this foe: Primed for a payoff, marked
## exposed, aloft after a launch.
func blow_bonus(enemy: Enemy, from: Dictionary) -> float:
	var bonus := 1.0
	if not marks.has(enemy):
		return bonus
	if has_mark(enemy, "primed") and not from.is_empty() and AbilityPatterns.pair_of(from) == "payoff":
		clear_mark(enemy, "primed")
		bonus *= PRIMED_POWER
		_words("Primed!", UITheme.GOLD, enemy.global_position + Vector2(0, -46))
	if has_mark(enemy, "exposed"):
		bonus *= 1.15
	if has_mark(enemy, "aloft"):
		bonus *= 1.25
	return bonus


func forces_crit(enemy: Enemy, projectile: Dictionary) -> bool:
	if bool(projectile.get("sure_crit", false)):
		return true
	return weak_hits.has(enemy) and bool(weak_crit.get(enemy, false))


## After any blow of the player's: plain hits charge the bank, a weak point
## takes the hit, a backstab is spent and Last Stand heals.
func after_blow(enemy: Enemy, killed: bool, from: Dictionary) -> void:
	if from.is_empty() and player.state == Player.State.ATTACK and bank < BANK_MOST and _knows_shape("charge_bank"):
		bank += 1
	if _backstab:
		_backstab = false
		player.buffs.remove("vault_backstab")
	if weak_hits.has(enemy) and not killed:
		var left_hits := int(weak_hits[enemy]) - 1
		enemy.stun(float(enemy.get_meta("weak_stun", 1.0)))
		if enemy.has_meta("weak_opens"):
			enemy.expose(1.2)
		HitSpark.spawn(player.get_parent(), enemy.global_position + Vector2(0, -16), UITheme.GOLD, true)
		if left_hits <= 0:
			weak_hits.erase(enemy)
			weak_crit.erase(enemy)
			clear_mark(enemy, "weak")
		else:
			weak_hits[enemy] = left_hits
	if stance.has("last_stand"):
		var a: Dictionary = stance["last_stand"]["a"]
		player.health.heal(player.health.max_health * float(a["leech"]))


## A count to show on an ability's slot for the uses it holds right now,
## beyond its own stored charges: the Charge Bank's stored hits, the Shadow
## Clone's answers left, and which step of a Three-Step comes next.
## "" when there is nothing to show.
func slot_count(id: String) -> String:
	if not AbilityDB.ABILITIES.has(id):
		return ""
	match str(AbilityDB.ABILITIES[id].get("shape", "")):
		"charge_bank":
			return str(mini(bank, int(user.shaped(id).get("most", BANK_MOST))))
		"clone":
			if is_instance_valid(_clone) and _clone_left > 0:
				return str(_clone_left)
		"three_step":
			if steps.has(id) and user.recast.has(id):
				var last := 3 if float(user.shaped(id).get("fourth", 0.0)) > 0.0 else 2
				return "%d/%d" % [int(steps[id]) + 1, last + 1]
	return ""


func _knows_shape(shape: String) -> bool:
	for id: String in user.slots():
		if id != "" and AbilityDB.ABILITIES.has(id) and str(AbilityDB.ABILITIES[id]["shape"]) == shape:
			return true
	return false


## A shot from an ability struck a foe: seeds take root, and the ability's
## runes and pairing work as for any blow.
func projectile_hit(enemy: Enemy, config: Dictionary, multiplier: float) -> void:
	var a: Dictionary = config.get("ability_ref", {})
	if config.get("seed", false):
		seeds[enemy] = int(seeds.get(enemy, 0)) + 1
		mark(enemy, "seed", float(a.get("window", 6.0)) + 1.0)
	after_statuses(a, [enemy], multiplier)


## After an ability laid its ailments on what it struck: Primed marks, the
## ability's runes, and reactions between ailments.
func after_statuses(a: Dictionary, enemies: Array, damage: float) -> void:
	if a.is_empty() or enemies.is_empty():
		return
	_depth += 1
	if _depth == 1:
		var shape := str(a.get("shape", ""))
		if AbilityPatterns.is_pattern(shape):
			# Where a newer kind strikes, its own mark.
			for i in mini(enemies.size(), 6):
				if is_instance_valid(enemies[i]):
					PatternArt.hit(player.get_parent(), (enemies[i] as Enemy).global_position + Vector2(0, -14), shape, _color(a),
						player.global_position.direction_to((enemies[i] as Enemy).global_position))
		if AbilityPatterns.pair_of(a) == "setup":
			for enemy: Variant in enemies:
				if is_instance_valid(enemy):
					mark(enemy as Enemy, "primed", PRIMED_SECONDS)
		_runes(a, enemies, damage)
	for enemy: Variant in enemies:
		if is_instance_valid(enemy) and not (enemy as Enemy).health.is_dead():
			react(enemy as Enemy, float(a.get("combo_power", 1.0)), float(a.get("spread_combo", 0.0)))
	_depth -= 1


func _runes(a: Dictionary, enemies: Array, damage: float) -> void:
	if a.has("rune_status"):
		var effect: Dictionary = a["rune_status"]
		for enemy: Variant in enemies:
			if is_instance_valid(enemy):
				var power: float = float(effect["power"]) if effect["status"] == "chill" else float(effect["power"]) * player.stats.get_stat("physical_damage") * damage
				(enemy as Enemy).apply_status(str(effect["status"]), float(effect["duration"]), power, player.weapon_type)
	if a.get("rune_pull", false):
		for enemy: Variant in enemies:
			if is_instance_valid(enemy):
				var foe := enemy as Enemy
				var gap := foe.global_position - player.global_position
				if gap.length() > 40.0:
					drag(foe, -gap.normalized() * minf(gap.length() - 36.0, 60.0))
	if float(a.get("rune_spark", 0.0)) > 0.0:
		var first: Variant = enemies[0]
		if is_instance_valid(first):
			var next := nearest((first as Enemy).global_position, 200.0, enemies)
			if next:
				zap((first as Enemy).global_position + Vector2(0, -14), next, damage * float(a["rune_spark"]), Color(0.75, 0.9, 1.0))
	if float(a.get("rune_leech", 0.0)) > 0.0:
		player.health.heal(player.health.max_health * float(a["rune_leech"]) * mini(enemies.size(), 5))
	if float(a.get("rune_echo", 0.0)) > 0.0:
		var center := Vector2.ZERO
		var count := 0
		for enemy: Variant in enemies:
			if is_instance_valid(enemy):
				center += (enemy as Enemy).global_position
				count += 1
		if count > 0:
			center /= count
			var power := damage * float(a["rune_echo"])
			var color := _color(a)
			var timer := get_tree().create_timer(0.35, false)
			timer.timeout.connect(func() -> void:
				if is_instance_valid(player):
					_depth += 1
					blast(center, {"radius": 60.0, "knockback": 150.0, "color": color}, power)
					_depth -= 1)


## Two ailments on one foe react (see the list at the top).
func react(enemy: Enemy, power: float = 1.0, spread: float = 0.0) -> void:
	if enemy.net_puppet:
		return
	var now := Time.get_ticks_msec() / 1000.0
	if now - float(enemy.get_meta("reacted_at", -9.0)) < 1.0:
		return
	var found := ""
	for pair: String in REACTIONS:
		var parts := pair.split("+")
		if enemy.has_status(parts[0]) and enemy.has_status(parts[1]):
			found = pair
			break
	if found == "":
		return
	enemy.set_meta("reacted_at", now)
	var name := str(REACTIONS[found])
	var at := enemy.global_position
	var damage := maxf(1.0, 1.2 * power)
	match name:
		"Steam":
			enemy.consume_status("burn")
			enemy.consume_status("chill")
			enemy.lose_track()
			enemy.stun(0.7 * power)
			blast(at, {"radius": 60.0, "knockback": 150.0, "color": Color(0.9, 0.95, 1.0)}, damage * 0.6)
		"Combust":
			enemy.consume_status("poison")
			blast(at, {"radius": 90.0, "knockback": 450.0, "color": Color(1.0, 0.6, 0.2)}, damage * 1.4)
		"Shatter":
			enemy.consume_status("chill")
			player.hit_enemy(enemy, damage * 1.8, Vector2.ZERO)
			HitSpark.spawn(player.get_parent(), at + Vector2(0, -16), Color(0.7, 0.9, 1.0), true)
		"Fester":
			enemy.consume_status("bleed")
			enemy.broken_left = maxf(enemy.broken_left, 4.0 * power)
		"Brittle":
			enemy.consume_status("chill")
			enemy.stun(1.4 * power)
		"Cauterize":
			var bleed := enemy.consume_status("bleed")
			var left_time := float(bleed.get("time", 0.0))
			var tick := float(bleed.get("power", 0.0)) * 0.5
			if tick > 0.0:
				var whole := tick * left_time * 2.0 * 1.5 * power
				enemy.take_damage(whole, Vector2.ZERO, true, player.weapon_type, "fire")
	PatternArt.reaction(player.get_parent(), at, name)
	_words(name + "!", Color(1.0, 0.8, 0.45), at + Vector2(0, -54))
	if spread > 0.0:
		for other: Enemy in enemies_near(at, spread):
			if other != enemy:
				for status: String in found.split("+"):
					var strength := 0.4 if status == "chill" else player.stats.get_stat("physical_damage") * 0.3
					other.apply_status(status, 2.0, strength, player.weapon_type)


# ------------------------------------------------------------- the beat

func _beat_step() -> void:
	var beat := int(Time.get_ticks_msec() / (BEAT * 1000.0))
	if beat == _last_beat:
		return
	_last_beat = beat
	if beat % 4 == 0:
		_beat_cue = _knows_shape("rhythm") or _knows_shape("charged")
	if not _beat_cue or player.is_dead():
		return
	var fighting := false
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy and enemy.global_position.distance_to(player.global_position) < 420.0:
			fighting = true
			break
	if fighting:
		RingBurst.spawn(player.get_parent(), player.global_position + Vector2(0, 4), Color(1.0, 0.45, 0.5, 0.5), 22.0)


## Draws the marks abilities leave on foes, and the charge bank's pips, as
## small pixel sprites over each foe (PatternArt): a gold ring for Primed,
## a red rune for a mark to set off, claw marks for the hunt, sprouts for
## seeds, a glowing eye for a weak point, a crack for exposed, an arrow for
## aloft.
class MarkLayer extends Node2D:
	var _runner: PatternRunner
	const PX := preload("res://scripts/effects/pixel_draw.gd")
	const MARK_LOOK := {"primed": "rune_loop", "detonate": "detonate", "hunt": "pack", "seed": "seeds", "exposed": "detonate", "aloft": "launch", "crown": "kingsfall"}

	func _ready() -> void:
		z_index = 70
		top_level = true
		global_position = Vector2.ZERO

	func _process(_delta: float) -> void:
		queue_redraw()

	func _draw() -> void:
		if _runner == null or not is_instance_valid(_runner.player):
			return
		var now := Time.get_ticks_msec() / 1000.0
		for enemy: Variant in _runner.marks:
			if not is_instance_valid(enemy):
				continue
			var foe := enemy as Enemy
			var kinds: Dictionary = _runner.marks[enemy]
			var head := (foe.global_position + Vector2(0, -46)).floor()
			var x := -float(kinds.size() - 1) * 5.0
			for kind: String in kinds:
				var at := head + Vector2(x, roundf(sin(now * 4.0 + x) * 1.0))
				x += 10.0
				if kind == "weak":
					# A glowing eye on the body itself, opening and closing.
					var body := (foe.global_position + Vector2(0, -16)).floor()
					var pal := PatternArt.palette("weak_point")
					PatternArt.sprite(self, "eye", body, pal, 0.75 + 0.25 * sin(now * 8.0))
					PX.arc(self, body, 9.0 + roundf(sin(now * 8.0)), 0.0, TAU, 0, Color(pal[1], 0.7), 1.0)
					continue
				PatternArt.sprite(self, "mark_" + kind, at, PatternArt.palette(str(MARK_LOOK.get(kind, "detonate"))))
				if kind == "seed":
					var count := int(_runner.seeds.get(enemy, 1))
					for i in mini(count, 5):
						draw_rect(Rect2(at + Vector2(-4 + i * 2, 5), Vector2.ONE), PatternArt.palette("seeds")[1])
		if _runner.bank > 0 and _runner._knows_shape("charge_bank"):
			var over := (_runner.player.global_position + Vector2(0, -62)).floor()
			var pal := PatternArt.palette("charge_bank")
			var count := _runner.bank
			for i in count:
				PatternArt.sprite(self, "pip", over + Vector2((i - (count - 1) * 0.5) * 4.0, 0).floor(), pal)
