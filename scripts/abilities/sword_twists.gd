class_name SwordTwists
extends RefCounted
## The swords' own twists. Many sword moves once played alike (a plain
## coloured cut, or two swords sharing one of the newer shapes), so each of
## those moves carries a "twist" that changes how it plays, on top of its
## shape (which keeps its tiers, ways, runes and Unbound form):
##
##   searing_wake   Searing Cut     leaves a crescent of fire burning on the ground
##   rime_freeze    Rime Slash      foes already chilled freeze solid in ice
##   night_cut      Night Cut       a shadow cuts behind you; each foe struck gives back a wisp of life
##   thunder_call   Thunder Cut     a bolt from the sky falls on each foe struck, leaping to one more
##   iaido          Iaido           hold to wait, let go to draw: flash forward, and a breath later all you passed is cut
##   nine_cuts      Nine Cuts       nine cuts from nine sides, each in a fallen king's colour
##   moon           Moon Form       crescents fly from the thrust and sweep; the rising cut rings you with a full moon
##   kingsfall      Kingsfall       every step crowns foes; the last drops a king's blade on each crown
##   petals         Petal Rhythm    cuts on the beat throw cutting petals; five beats raise a petal storm
##   kings_beat     Ninefold Beat   each beat in time, another king swings beside you from a new side
##   pulse          Pulse           each beat is a ring of blood all round you, and heals you
##   storm_nodes    Storm Rush      each bounce plants a storm node; lightning joins them when you stop
##   oath_echo      Oathstride      a beat later an echo of you runs every leg again
##   fuse           Combust Cut     lights a fuse in each foe; each bursts and lights the foes round it
##   shatter_dance  Shatter Dance   three turning cuts; the last shatters frozen foes into flying ice
##   sentence       Sentence Carried  a kill carries the blow: you leap on the next foe, up to three
##   pyre           Pyre            a pillar of flame stands where it lands, scorching, then falls in a burst
##
## Everything here works through the PatternRunner (`r`) that plays the move.

const FIRE := Color(1.0, 0.55, 0.2)
const FROST := Color(0.6, 0.9, 1.0)
const DARK := Color(0.7, 0.45, 1.0)
const STORM := Color(0.75, 0.9, 1.0)
const BLOOD := Color(1.0, 0.3, 0.4)

## Plain cuts whose twist plays the whole swing (AbilityUser._arc).
const TAKES_OVER := ["iaido", "nine_cuts"]


static func of(a: Dictionary) -> String:
	return str(a.get("twist", ""))


# ------------------------------------------------------------- helpers

static func _parent(r: PatternRunner) -> Node:
	return r.player.get_parent()


## Lays an ailment straight on (no runes or reactions), as AbilityUser does.
static func _ail(r: PatternRunner, enemy: Enemy, status: String, seconds: float, power: float, damage: float) -> void:
	if not is_instance_valid(enemy):
		return
	var strength := power if status == "chill" else power * r.player.stats.get_stat("physical_damage") * damage
	enemy.apply_status(status, seconds, strength, r.player.weapon_type)


static func _alive(enemy: Variant) -> bool:
	return is_instance_valid(enemy) and not (enemy as Enemy).health.is_dead()


## Every foe within `half` of the line from `a` to `b`.
static func _on_line(r: PatternRunner, a: Vector2, b: Vector2, half: float) -> Array[Enemy]:
	var out: Array[Enemy] = []
	for node in r.get_tree().get_nodes_in_group("combat_targets"):
		var enemy := node as Enemy
		if enemy == null or enemy.health.is_dead():
			continue
		var closest := Geometry2D.get_closest_point_to_segment(enemy.global_position, a, b)
		if closest.distance_to(enemy.global_position) < half + enemy.body_radius:
			out.append(enemy)
	return out


## The living foe nearest `at` within `reach`, leaving out `skip`.
static func _nearest_alive(r: PatternRunner, at: Vector2, reach: float, skip: Array) -> Enemy:
	var best: Enemy = null
	var best_distance := reach
	for enemy: Enemy in r.enemies_near(at, reach):
		if enemy in skip:
			continue
		var distance := enemy.global_position.distance_to(at)
		if distance < best_distance:
			best_distance = distance
			best = enemy
	return best


static func _hit_all(r: PatternRunner, enemies: Array, multiplier: float, push: Vector2 = Vector2.ZERO) -> void:
	for enemy: Variant in enemies:
		if _alive(enemy):
			r.player.hit_enemy(enemy as Enemy, multiplier, push)
			HitSpark.spawn(_parent(r), (enemy as Enemy).global_position + Vector2(0, -14), r._color({}))


# ------------------------------------------------------------- plain cuts

## Before a plain cut lands: what its twist needs to know first (for Rime
## Slash, which foes in reach were already chilled).
static func before_arc(r: PatternRunner, a: Dictionary, direction: Vector2, reach: float) -> Array:
	var out: Array = []
	if of(a) != "rime_freeze":
		return out
	for enemy: Enemy in r.enemies_near(r.player.global_position, reach + 20.0):
		if enemy.has_status("chill") and (enemy.global_position - r.player.global_position).normalized().dot(direction) > -0.2:
			out.append(enemy)
	return out


## A plain cut has landed on `hit`: its twist plays out.
static func after_arc(r: PatternRunner, a: Dictionary, direction: Vector2, reach: float, hit: Array, damage: float, before: Array) -> void:
	TwistArt.cast(_parent(r), r.player, of(a), r._color(a), direction, reach)
	match of(a):
		"searing_wake":
			_searing_wake(r, a, direction, reach, damage)
		"rime_freeze":
			_rime_freeze(r, a, hit, damage, before)
		"night_cut":
			_night_cut(r, a, direction, reach, hit, damage)
		"thunder_call":
			_thunder_call(r, a, hit, damage)


## Searing Cut: a crescent of fire stays burning where the cut's edge ran.
static func _searing_wake(r: PatternRunner, a: Dictionary, direction: Vector2, reach: float, damage: float) -> void:
	var centre := r.player.global_position
	var spread := deg_to_rad(float(a.get("arc", 120.0)))
	var points: Array = []
	var world: Array[Vector2] = []
	for i in 6:
		var way := Vector2.from_angle(direction.angle() + lerpf(-0.5, 0.5, i / 5.0) * spread)
		var at := centre + way * reach * 0.85
		points.append(at - centre)
		world.append(at)
	var seconds := float(a.get("wake", 3.0))
	TwistArt.fx(_parent(r), centre, "fire_crescent", "searing_wake", r._color(a), direction, seconds, {"points": points, "z": 6})
	var burn: Dictionary = a.get("status", {"status": "burn", "duration": 3.0, "power": 0.3})
	for _tick in int(seconds / 0.5):
		if not await r._wait_free(0.5):
			return
		var struck: Array = []
		for at: Vector2 in world:
			for enemy: Enemy in r.enemies_near(at, 20.0):
				if not enemy in struck:
					struck.append(enemy)
		for enemy: Variant in struck:
			if _alive(enemy):
				r.player.hit_enemy(enemy as Enemy, damage * 0.15, Vector2.ZERO)
				_ail(r, enemy as Enemy, str(burn.get("status", "burn")), 2.0, float(burn.get("power", 0.3)), damage)


## Rime Slash: what was already chilled freezes solid, is stunned and
## takes a cold blow on top.
static func _rime_freeze(r: PatternRunner, a: Dictionary, hit: Array, damage: float, before: Array) -> void:
	var seconds := float(a.get("freeze", 1.4))
	var frozen := 0
	for enemy: Variant in before:
		if not (enemy in hit) or not _alive(enemy):
			continue
		var foe := enemy as Enemy
		foe.stun(seconds)
		r.player.hit_enemy(foe, damage * 0.6, Vector2.ZERO)
		r.mark(foe, "frozen", seconds)
		TwistArt.fx(_parent(r), foe.global_position, "ice_block", "rime_freeze", FROST, Vector2.RIGHT, seconds, {"size": foe.body_radius}, foe)
		frozen += 1
	if frozen > 0:
		r._words("Frozen solid!" if frozen == 1 else "%d frozen solid!" % frozen, FROST)


## Night Cut: the shadow of the cut sweeps behind you, and every foe either
## side strikes gives up a wisp of life that flies back to you.
static func _night_cut(r: PatternRunner, a: Dictionary, direction: Vector2, reach: float, hit: Array, damage: float) -> void:
	var player := r.player
	var spread := float(a.get("arc", 100.0))
	TwistArt.fx(_parent(r), player.global_position, "slash", "night_cut", DARK, -direction, 0.32, {"reach": reach, "arc": deg_to_rad(spread), "tint": DARK})
	var behind: Array = hit.duplicate()
	player.strike_arc(-direction, reach * 0.9, spread, damage * 0.6, float(a.get("knockback", 300.0)) * 0.5, behind)
	var every: Array = []
	for enemy: Variant in behind:
		if is_instance_valid(enemy) and enemy is Enemy:
			every.append(enemy)
	var count := mini(every.size(), 5)
	for i in count:
		var foe := every[i] as Enemy
		TwistArt.fx(_parent(r), foe.global_position + Vector2(0, -16), "wisp", "night_cut", DARK, Vector2.UP, 0.5, {}, player)
	if count > 0 and await r._wait_free(0.42):
		var amount := player.health.max_health * float(a.get("drain", 0.015)) * count
		player.health.heal(amount)
		DamageNumber.spawn_heal(_parent(r), player.global_position, amount)


## Thunder Cut: a moment later the sky answers, a bolt on each foe struck
## (three at most), each leaping on to one more foe.
static func _thunder_call(r: PatternRunner, a: Dictionary, hit: Array, damage: float) -> void:
	var targets: Array = []
	for enemy: Variant in hit:
		if _alive(enemy) and targets.size() < int(a.get("bolts", 3)):
			targets.append(enemy)
	if targets.is_empty():
		return
	var delay := 0.38
	for enemy: Variant in targets:
		TwistArt.fx(_parent(r), (enemy as Enemy).global_position, "sky_bolt", "thunder_call", STORM, Vector2.RIGHT, delay * 2.0, {"strike": 0.5}, enemy as Enemy)
	if not await r._wait_free(delay):
		return
	var struck: Array = []
	for enemy: Variant in targets:
		if not _alive(enemy):
			continue
		var at := (enemy as Enemy).global_position
		r.player.strike_circle(at, 30.0, damage * 0.7, 140.0, struck)
		(enemy as Enemy).stun(0.3)
		var next := _nearest_alive(r, at, 150.0, struck)
		if next:
			r.zap(at + Vector2(0, -14), next, damage * 0.4, STORM, "thunder_call")
			struck.append(next)
	r.player.shake_camera(6.0)


## The plain cuts that play the whole swing their own way.
static func arc_swing(r: PatternRunner, a: Dictionary, direction: Vector2, damage: float, reach: float) -> void:
	TwistArt.cast(_parent(r), r.player, of(a), r._color(a), direction, reach)
	match of(a):
		"iaido":
			await _iaido(r, a, direction, damage, reach)
		"nine_cuts":
			await _nine_cuts(r, a, direction, damage, reach)


## Iaido: hold to keep the blade sheathed (longer reach and a harder cut the
## longer you wait), let go to draw: you flash forward, and a breath later
## everything along the path is cut at once.
static func _iaido(r: PatternRunner, a: Dictionary, direction: Vector2, damage: float, reach: float) -> void:
	var player := r.player
	player.begin_ability()
	var most := float(a.get("draw", 0.9))
	var waited := 0.0
	while r.held() and waited < most:
		if waited == 0.0:
			r._words("Sheathed...", Color(0.9, 0.92, 1.0))
		if not await r._wait(0.05):
			return
		waited += 0.05
	var charge := clampf(waited / most, 0.0, 1.0)
	var perfect := charge >= 0.95
	var start := player.global_position
	var length := reach * (1.6 + 1.4 * charge)
	player.play_attack_animation(0.3, true)
	if not await r._travel(start + direction * length, 0.12):
		return
	var end := player.global_position
	var power := damage * (1.0 + 0.6 * charge) * (1.4 if perfect else 1.0)
	TwistArt.fx(_parent(r), start, "iaido_line", "iaido", r._color(a), direction, 0.8, {"to": end - start, "split": 0.35})
	if perfect:
		r._words("Perfect draw!", UITheme.GOLD)
	_iaido_cut(r, a, start, end, direction, power)


static func _iaido_cut(r: PatternRunner, a: Dictionary, start: Vector2, end: Vector2, direction: Vector2, power: float) -> void:
	if not await r._wait_free(0.28):
		return
	var cut := _on_line(r, start, end, 26.0)
	for enemy: Enemy in r.enemies_near(end + direction * 20.0, 40.0):
		if not enemy in cut:
			cut.append(enemy)
	_hit_all(r, cut, power, direction * float(a.get("knockback", 250.0)))
	if not cut.is_empty():
		r.player.shake_camera(8.0)
	r.lay_status(a, cut, power)
	if a.has("echo") and await r._wait_free(0.16):
		# Tier III: the cut opens a second time.
		var again := _on_line(r, start, end, 26.0)
		_hit_all(r, again, power * float(a["echo"]))
	if a.has("wave") and is_instance_valid(r.player):
		var wave := Projectile.fire(r.player, direction, {"sprite": 0, "speed": 700.0, "radius": 22.0, "range": 240.0, "pierce": true,
			"knockback": 200.0, "color": r._color(a)}, power * float(a["wave"]))
		wave.global_position = end + Vector2(0, -14)


## Nine Cuts: nine quick cuts from nine sides, each in a fallen king's
## colour, the ninth the hardest; a star of their colours where it ends.
static func _nine_cuts(r: PatternRunner, a: Dictionary, direction: Vector2, damage: float, reach: float) -> void:
	var player := r.player
	player.begin_ability()
	var spread := float(a.get("arc", 160.0)) * 0.55
	var every: Array = []
	for i in 9:
		var last := i == 8
		var side := 1.0 if i % 2 == 0 else -1.0
		var angle := 0.0 if last else side * (0.2 + 0.16 * floorf(i / 2.0))
		var way := direction.rotated(angle)
		player.play_attack_animation(0.06, last)
		TwistArt.fx(_parent(r), player.global_position, "slash", "nine_cuts", TwistArt.king(i), way, 0.24,
			{"reach": reach * (1.15 if last else 1.0), "arc": deg_to_rad(spread * (1.6 if last else 1.0)), "tint": TwistArt.king(i)})
		var hit: Array = []
		player.strike_arc(way, reach * (1.15 if last else 1.0), spread * (1.6 if last else 1.0), damage * (0.9 if last else 0.18),
			float(a.get("knockback", 400.0)) * (1.0 if last else 0.15), hit)
		for enemy: Variant in hit:
			if not enemy in every:
				every.append(enemy)
		if not last and not await r._wait(0.045):
			return
	player.shake_camera(7.0)
	TwistArt.fx(_parent(r), player.global_position + direction * reach * 0.6, "nine_star", "nine_cuts", Color.TRANSPARENT, direction, 0.45, {"radius": 30.0})
	r.lay_status(a, every, damage)
	if a.has("wave"):
		Projectile.fire(player, direction, {"sprite": 0, "speed": 700.0, "radius": 22.0, "range": reach * 3.0, "pierce": true,
			"knockback": 200.0, "color": TwistArt.king(8)}, damage * float(a["wave"]))
	if a.has("echo") and await r._wait(0.14):
		var again: Array = []
		TwistArt.fx(_parent(r), player.global_position, "slash", "nine_cuts", TwistArt.king(4), direction.rotated(0.3), 0.24,
			{"reach": reach, "arc": deg_to_rad(spread * 1.6), "tint": TwistArt.king(4)})
		player.strike_arc(direction, reach, spread * 1.6, damage * float(a["echo"]), 100.0, again)
	await r._wait(0.15)


# ------------------------------------------------------------- Rhythm

## The swing of a Rhythm move; Pulse beats a ring all round you instead.
static func rhythm_swing(r: PatternRunner, a: Dictionary, direction: Vector2, power: float, stacks: int) -> Array:
	if of(a) != "pulse":
		return r._cone(a, direction, power)
	var reach := float(r.player.equipment.weapon_profile()["range"]) * float(a.get("reach", 1.0)) * (1.0 + 0.12 * stacks)
	TwistArt.fx(_parent(r), r.player.global_position, "blood_ring", "pulse", BLOOD, direction, 0.4, {"radius": reach}, r.player)
	var hit: Array = []
	if r.player.strike_circle(r.player.global_position, reach, power, float(a.get("knockback", 260.0)), hit) > 0:
		r.player.shake_camera(5.0)
	return hit


## After a Rhythm swing: what each twist adds, on the beat or not.
static func after_rhythm(r: PatternRunner, a: Dictionary, direction: Vector2, power: float, stacks: int, on_beat: bool) -> void:
	var player := r.player
	match of(a):
		"petals":
			if not on_beat:
				return
			var count := 2 + stacks
			for i in count:
				var way := direction.rotated(lerpf(-0.6, 0.6, i / float(maxi(count - 1, 1))))
				Projectile.fire(player, way, {"sprite": 0, "art": "petal", "art_look": "petals", "speed": 300.0, "radius": 10.0, "range": 170.0,
					"pierce": true, "knockback": 40.0, "color": r._color(a)}, power * 0.22)
			if stacks >= int(a.get("stacks", 5)):
				_petal_storm(r, a, power)
		"kings_beat":
			if stacks <= 0:
				return
			_kings_beat(r, a, direction, power, stacks)
		"pulse":
			if on_beat and stacks > 0:
				var amount := player.health.max_health * 0.01 * stacks
				player.health.heal(amount)


static func _petal_storm(r: PatternRunner, a: Dictionary, power: float) -> void:
	r._words("Petal storm!", Color(1.0, 0.7, 0.8))
	TwistArt.fx(_parent(r), r.player.global_position, "petal_storm", "petals", r._color(a), Vector2.RIGHT, 2.0, {"radius": 64.0}, r.player)
	for _tick in 4:
		if not await r._wait_free(0.5):
			return
		r.player.strike_circle(r.player.global_position, 64.0, power * 0.2, 60.0)


## Ninefold Beat: one more fallen king swings beside you for each beat in a
## row, each from its own side.
static func _kings_beat(r: PatternRunner, a: Dictionary, direction: Vector2, power: float, stacks: int) -> void:
	var player := r.player
	var reach := float(player.equipment.weapon_profile()["range"]) * float(a.get("reach", 1.2))
	var spread := float(a.get("arc", 110.0)) * 0.7
	for k in stacks:
		if not await r._wait_free(0.05):
			return
		var side := 1.0 if k % 2 == 0 else -1.0
		var way := direction.rotated(side * deg_to_rad(40.0) * (1 + k / 2))
		TwistArt.fx(_parent(r), player.global_position, "slash", "kings_beat", TwistArt.king(k), way, 0.24,
			{"reach": reach, "arc": deg_to_rad(spread), "tint": TwistArt.king(k)})
		player.strike_arc(way, reach, spread, power * 0.35, 80.0)
	if stacks >= 2:
		r._words("%d kings!" % (stacks + 1), UITheme.GOLD)


# ------------------------------------------------------------- Three-Step

## A Three-Step's step has landed on `hit`: what each twist adds.
static func after_step(r: PatternRunner, a: Dictionary, direction: Vector2, damage: float, step: int, last: int, hit: Array) -> void:
	match of(a):
		"moon":
			_moon_step(r, a, direction, damage, step)
		"kingsfall":
			for enemy: Variant in hit:
				if _alive(enemy):
					var foe := enemy as Enemy
					foe.set_meta("crowns", int(foe.get_meta("crowns", 0)) + 1 if r.has_mark(foe, "crown") else 1)
					r.mark(foe, "crown", 5.0)
			if step >= last:
				_kingsfall(r, a, damage)


static func _moon_step(r: PatternRunner, a: Dictionary, direction: Vector2, damage: float, step: int) -> void:
	var player := r.player
	var shot := {"sprite": 0, "art": "crescent", "art_look": "moon", "speed": 560.0, "radius": 16.0, "range": 300.0, "pierce": true,
		"knockback": 160.0, "color": r._color(a)}
	match step:
		0:
			Projectile.fire(player, direction, shot, damage * 0.6)
		1:
			for side: float in [-0.3, 0.3]:
				Projectile.fire(player, direction.rotated(side), shot, damage * 0.5)
		_:
			var radius := 92.0
			TwistArt.fx(_parent(r), player.global_position, "full_moon", "moon", r._color(a), direction, 0.55, {"radius": radius}, player)
			var hit: Array = []
			player.strike_circle(player.global_position, radius, damage * 0.8, 120.0, hit)
			for enemy: Variant in hit:
				if _alive(enemy):
					(enemy as Enemy).launch(float(a.get("air", 1.0)))
			r._words("Full moon!", Color(0.9, 0.92, 1.0))


## Kingsfall: a king's blade falls on every crowned foe, harder for each
## crown it wears.
static func _kingsfall(r: PatternRunner, a: Dictionary, damage: float) -> void:
	var crowned := r.marked("crown")
	if crowned.is_empty():
		return
	var land := 0.4
	for foe: Enemy in crowned:
		TwistArt.fx(_parent(r), foe.global_position, "king_blade", "kingsfall", r._color(a), Vector2.RIGHT, land * 2.0, {"land": 0.5}, foe)
	if not await r._wait_free(land):
		return
	for foe: Enemy in crowned:
		if not _alive(foe):
			continue
		var crowns := int(foe.get_meta("crowns", 1))
		r.clear_mark(foe, "crown")
		foe.remove_meta("crowns")
		r.blast(foe.global_position, {"radius": 54.0, "knockback": 300.0, "stun": 0.6, "color": r._color(a)}, damage * (0.8 + 0.35 * crowns))
	r._words("Kingsfall!", UITheme.GOLD)


# ------------------------------------------------------------- Rebound

## A Rebound has stopped: `points` are where it began, bounced and ended.
static func after_rebound(r: PatternRunner, a: Dictionary, points: Array[Vector2], power: float) -> void:
	match of(a):
		"storm_nodes":
			await _storm_nodes(r, a, points, power)
		"oath_echo":
			await _oath_echo(r, a, points, power)


## Storm Rush: a storm node where you began, bounced and stopped; then
## lightning joins them one to the next, striking all along the lines.
static func _storm_nodes(r: PatternRunner, a: Dictionary, points: Array[Vector2], power: float) -> void:
	for at: Vector2 in points:
		TwistArt.fx(_parent(r), at, "storm_node", "storm_nodes", STORM, Vector2.RIGHT, 0.9)
	if not await r._wait_free(0.3):
		return
	var struck: Array = []
	var links := points.size() - 1
	if points.size() >= 3:
		links += 1
	for i in links:
		var from := points[i]
		var to := points[(i + 1) % points.size()]
		r._line("zap", from + Vector2(0, -10), to + Vector2(0, -10), "storm_nodes", STORM, 0.4)
		for enemy: Enemy in _on_line(r, from, to, 22.0):
			if not enemy in struck:
				struck.append(enemy)
				r.player.hit_enemy(enemy, power * 0.6, Vector2.ZERO)
				enemy.stun(0.25)
				HitSpark.spawn(_parent(r), enemy.global_position + Vector2(0, -14), STORM)
	if not struck.is_empty():
		r._words("Storm joined!", STORM)
		r.player.shake_camera(5.0)


## Oathstride: a beat after you stop, an echo of you runs every leg again,
## each in a fallen king's colour and each harder.
static func _oath_echo(r: PatternRunner, a: Dictionary, points: Array[Vector2], power: float) -> void:
	if not await r._wait_free(0.4):
		return
	for i in points.size() - 1:
		var from := points[i]
		var to := points[i + 1]
		TwistArt.fx(_parent(r), from, "streak", "oath_echo", TwistArt.king(i), to - from, 0.45, {"to": to - from, "tint": TwistArt.king(i)})
		_hit_all(r, _on_line(r, from, to, 30.0), power * 0.5 * (1.0 + 0.25 * i), (to - from).normalized() * 120.0)
		if not await r._wait_free(0.09):
			return


# ------------------------------------------------------------- Element Mix

## Element Mix moves whose twist plays the whole move (PatternRunner._mix).
static func mix(r: PatternRunner, a: Dictionary, direction: Vector2, damage: float) -> void:
	match of(a):
		"fuse":
			await _fuse_cut(r, a, direction, damage)
		"shatter_dance":
			await _shatter_dance(r, a, direction, damage)


## Combust Cut: the cut sets foes alight and lights a fuse in each; a
## moment later each one bursts (fire meets venom), and the burst lights a
## fuse in the foes round it, once.
static func _fuse_cut(r: PatternRunner, a: Dictionary, direction: Vector2, damage: float) -> void:
	r.player.begin_ability()
	r._anim(0.3)
	if not await r._wait(0.12):
		return
	var hit := r._cone(a, direction, damage)
	for enemy: Variant in hit:
		if _alive(enemy):
			_ail(r, enemy as Enemy, "burn", 3.0, 0.3, damage)
	r.lay_status(a, hit, damage)
	_fuses(r, a, hit, damage, 0)
	await r._wait(0.12)


static func _fuses(r: PatternRunner, a: Dictionary, foes: Array, damage: float, generation: int) -> void:
	var lit: Array = []
	for enemy: Variant in foes:
		if _alive(enemy) and not (enemy as Enemy).has_meta("fused"):
			var foe := enemy as Enemy
			foe.set_meta("fused", true)
			lit.append(foe)
			TwistArt.fx(_parent(r), foe.global_position, "fuse", "fuse", FIRE, Vector2.RIGHT, 0.9 if generation == 0 else 0.6, {}, foe)
	if lit.is_empty():
		return
	if not await r._wait_free(0.9 if generation == 0 else 0.6):
		return
	var caught: Array = []
	for enemy: Variant in lit:
		if not is_instance_valid(enemy):
			continue
		var foe := enemy as Enemy
		foe.remove_meta("fused")
		if foe.health.is_dead():
			continue
		var at := foe.global_position
		_ail(r, foe, "poison", 3.0, 0.3, damage)
		r.react(foe, float(a.get("combo_power", 1.0)), float(a.get("spread_combo", 0.0)))
		var near: Array = []
		r.player.strike_circle(at, 70.0, damage * (0.8 if generation == 0 else 0.5), 320.0, near)
		RingBurst.spawn(_parent(r), at, FIRE, 70.0)
		for other: Variant in near:
			if other != foe and not other in caught:
				caught.append(other)
	r.player.shake_camera(7.0)
	if generation == 0 and not caught.is_empty():
		_fuses(r, a, caught, damage, 1)


## Shatter Dance: three turning cuts round you (front, then back to either
## side) that lay frost; the third adds bleeding, so every chilled foe
## shatters, and each shatters into ice that flies out at the foes nearby.
static func _shatter_dance(r: PatternRunner, a: Dictionary, direction: Vector2, damage: float) -> void:
	var player := r.player
	player.begin_ability()
	var every: Array = []
	var ways := [direction, direction.rotated(2.1), direction.rotated(-2.1)]
	for i in 3:
		r._anim(0.15)
		if not await r._wait(0.1):
			return
		var hit := r._cone(a, ways[i] as Vector2, damage * 0.55, 1.0, 120.0)
		for enemy: Variant in hit:
			if _alive(enemy):
				_ail(r, enemy as Enemy, "chill", 3.0, 0.5, damage)
				if not enemy in every:
					every.append(enemy)
	var shattered := 0
	for enemy: Variant in every:
		if not _alive(enemy):
			continue
		var foe := enemy as Enemy
		var frozen := r.has_mark(foe, "frozen")
		if not foe.has_status("chill") and not frozen:
			continue
		_ail(r, foe, "bleed", 4.0, 0.25, damage)
		if foe.has_meta("reacted_at"):
			foe.remove_meta("reacted_at")
		r.react(foe, float(a.get("combo_power", 1.0)) * (1.5 if frozen else 1.0), float(a.get("spread_combo", 0.0)))
		shattered += 1
		for k in 4:
			var way := Vector2.from_angle(TAU * k / 4.0 + randf() * 0.4)
			var shard := Projectile.fire(player, way, {"sprite": 3, "art": "shard", "art_look": "shatter_dance", "speed": 420.0, "radius": 10.0,
				"range": 150.0, "pierce": true, "knockback": 120.0, "color": FROST, "status": {"status": "chill", "duration": 2.0, "power": 0.4}}, damage * 0.3)
			shard.global_position = foe.global_position + Vector2(0, -14)
			shard._hit.append(foe)
	if shattered > 0:
		player.shake_camera(6.0)
	r.lay_status(a, every, damage)
	await r._wait(0.12)


# ------------------------------------------------------------- Reaper

## Sentence Carried: a kill carries the blow on. You leap onto the nearest
## foe and bring the blade down on it, harder each time, up to three times
## while each blow kills.
static func carry_sentence(r: PatternRunner, a: Dictionary, from: Vector2, power: float) -> void:
	var player := r.player
	var at := from
	var carried := 0
	var grow := 1.25 * float(a.get("free_power", 1.0))
	var done: Array = []
	while carried < int(a.get("carries", 3)):
		var next := _nearest_alive(r, at, float(a.get("carry_reach", 260.0)), done)
		if next == null:
			break
		done.append(next)
		carried += 1
		power *= grow
		var target := next.global_position
		TwistArt.fx(_parent(r), target, "guillotine", "sentence", BLOOD, target - player.global_position, 0.6, {"land": 0.45})
		r._words("Sentence carried!" if carried == 1 else "Carried x%d!" % carried, Color(0.9, 0.3, 0.35))
		var stop := target - player.global_position.direction_to(target) * 26.0
		if not await r._travel(stop, 0.2):
			return
		r.blast(target, {"radius": 60.0, "knockback": 380.0, "stun": 0.5, "color": BLOOD, "status": a.get("status", {})}, power)
		if float(a.get("kill_heal", 0.0)) > 0.0 and not _alive(next):
			player.health.heal(player.health.max_health * float(a["kill_heal"]))
		if _alive(next):
			break
		at = target


# ------------------------------------------------------------- Slam

## Pyre: a pillar of flame stands where the blade went in, scorching all
## round it every half second, then falls in a last burst.
static func pyre(r: PatternRunner, a: Dictionary, centre: Vector2, direction: Vector2, damage: float) -> void:
	TwistArt.cast(_parent(r), r.player, "pyre", FIRE, direction)
	var seconds := float(a.get("pillar", 2.5))
	TwistArt.fx(_parent(r), centre, "pyre_pillar", "pyre", FIRE, direction, seconds + 0.3, {"radius": 46.0, "z": 44})
	var burn: Dictionary = a.get("status", {"status": "burn", "duration": 3.0, "power": 0.5})
	for _tick in int(seconds / 0.5):
		if not await r._wait_free(0.5):
			return
		for enemy: Enemy in r.enemies_near(centre, 46.0):
			r.player.hit_enemy(enemy, damage * 0.15, Vector2.ZERO)
			_ail(r, enemy, str(burn.get("status", "burn")), 2.0, float(burn.get("power", 0.5)), damage)
	if await r._wait_free(0.2):
		r.blast(centre, {"radius": 84.0, "knockback": 420.0, "color": FIRE, "status": burn}, damage * 0.6)
