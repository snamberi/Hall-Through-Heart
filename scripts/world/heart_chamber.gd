class_name HeartChamber
extends Node2D
## The last fight: the Heart, under the world, at level 1200. It is fought
## in a BossArena built for it (Instances.enter_heart_chamber); this node
## runs its three phases over that arena.
##
##   echoes   the Heart sleeps, sealed, while echoes of the world bosses you
##            felled fight for it two at a time (the Sword Keeper last, on
##            his own). Each pair put down opens it for a while. Down to two
##            thirds, the echoes are done.
##   turned   your own echoes and named monsters are turned against you.
##            While any of them stands, the Heart takes only a share of each
##            blow; it is safe from the last third until it breaks them all.
##   beat     the Heart stands in the middle and beats. Every beat, a strike
##            falls where it marked a beat before; every fourth beat the whole
##            floor shakes. Blows land on it only on the beat, and a strike
##            parried on the beat leaves it open.
##   fallen   the Heart is still. You choose: restart it, or take its place.
##            Each ending has its own scene, title and a credits roll.
##
## Getting in: `door_problem(player)` says why the way down is shut (or ""
## when it is open). It asks the Unlocks table (level 1200), then the eight
## echo keys (EightEchoes.all_keys(), level 1175), then every Callable in
## `door_checks`: each takes the player and returns "" or the reason the
## door stays shut, so another system can add a condition of its own.

## The level the chamber opens at (Unlocks "heart_chamber").
const LEVEL := 1200
## The echoes of phase one: pairs drawn from the six world bosses, then the
## Sword Keeper alone.
const WORLD_ECHOES := ["hollow_king", "pale_matron", "sunless_prophet", "cinderlord", "frostwarden", "unblinking_eye"]
const LAST_ECHO := "sword_keeper"
## Phase gates, as shares of the Heart's health.
const ECHOES_FLOOR := 0.67
const TURNED_FLOOR := 0.34
## Seconds the Heart stays open after a pair of echoes falls.
const OPEN_SECONDS := 11.0
## The share of each blow the Heart takes while turned foes stand.
const TURNED_SHARE := 0.35
## How many turned foes at once, and the wait between their waves.
const TURNED_AT_ONCE := 4
const TURNED_EVERY := 14.0
## The beat: seconds between beats, from slow to fast as the Heart weakens,
## and how close to a beat a blow or a parry must be to count.
const BEAT_SLOW := 1.05
const BEAT_FAST := 0.72
const ON_BEAT := 0.22
## A strike's reach, and what it and the quake take of the player's health.
const STRIKE_RADIUS := 44.0
const STRIKE_SHARE := 0.22
const QUAKE_SHARE := 0.14
## Seconds the Heart stays open after a strike is parried on the beat.
const PARRY_OPEN := 1.6
const COLOUR := Color(1.0, 0.2, 0.3)

## The endings: [id, choice, title, lines].
const ENDINGS := {
	"restart": ["Restart the Heart", "The Heart Restarted", [
		"You lay your hands on it, and you push.",
		"Slowly, then all at once, it beats again: steady, as it beat before the long night.",
		"Up above, the grass comes back in winter. Rivers run warm. The villages leave their doors open after dark.",
		"No one up there knows your name for it. They only know the ground is kind again.",
		"You climb back into the light. The world goes on, and so do you.",
	]],
	"take": ["Take its place", "The New Heart", [
		"You step into the hollow where it beat, and you let it take you.",
		"Your heartbeat becomes the world's: every root, every river, every fire keeps your time.",
		"The monsters still walk, but softer now. They are only the land, dreaming in your rhythm.",
		"Somewhere above, a child presses an ear to the ground and hears you, and is not afraid.",
		"You are not gone. You are under everything, and everything is warm.",
	]],
}

## Every extra check on the way down (see the comment at the top): Callables
## taking the player and returning "" or the reason it stays shut.
static var door_checks: Array[Callable] = []

var heart: Enemy
var arena: BossArena
var instances: Instances
var level := LEVEL
var phase := "waiting"

var _player: Player
var _waves: Array = []
var _wave: Array = []
var _open_left := 0.0
var _turned: Array = []
var _turned_left := 0.0
var _turned_pool: Array[String] = []
var _beat_time := 0.0
var _beats := 0
var _parry_open_left := 0.0
## Strikes waiting for the next beat: [{"at": Vector2, "quake": bool}].
var _marks: Array = []
var _time := 0.0
var _ending := false


## Why the way down to the Heart is shut, or "" when the player may go.
static func door_problem(player: Player) -> String:
	if not Unlocks.is_open(player, "heart_chamber"):
		return Unlocks.locked_line("heart_chamber")
	var echoes: EightEchoes = player.get_parent().get_node_or_null("EightEchoes") if player and player.get_parent() else null
	if echoes and not echoes.all_keys():
		return "The door wants eight keys; the echoes still hold %d of them." % (EightEchoes.ECHOES.size() - echoes.key_count())
	for check in door_checks:
		if not check.is_valid():
			continue
		var problem := str(check.call(player))
		if problem != "":
			return problem
	return ""


func setup(p_instances: Instances, p_arena: BossArena, p_heart: Enemy, player: Player, p_level: int) -> void:
	instances = p_instances
	arena = p_arena
	heart = p_heart
	_player = player
	level = p_level
	# Drawn in world positions, over the floor and under the fighters' tops.
	top_level = true
	z_index = 2
	var pairs := WORLD_ECHOES.duplicate()
	pairs.shuffle()
	for k in range(0, pairs.size(), 2):
		_waves.append(pairs.slice(k, k + 2))
	_waves.append([LAST_ECHO])
	heart.no_revive = true
	heart.died.connect(func(_e: Enemy) -> void: _on_fallen())
	_turned_pool = _turned_species()


func _process(delta: float) -> void:
	_time += delta
	if not is_instance_valid(heart) or heart.health.is_dead():
		queue_redraw()
		return
	match phase:
		"waiting":
			if arena._state == "fight":
				_begin_echoes()
		"echoes":
			_run_echoes(delta)
		"turned":
			_run_turned(delta)
		"beat":
			_run_beat(delta)
	queue_redraw()


# --- phase one: the echoes

func _begin_echoes() -> void:
	phase = "echoes"
	heart.health.floor_health = heart.health.max_health * ECHOES_FLOOR
	Events.announcement.emit("THE HEART", "Echoes of the bosses you felled rise to guard it")
	_next_wave()


func _next_wave() -> void:
	_seal(true)
	var ids: Array = _waves.pop_front()
	var centre := _centre()
	for k in ids.size():
		var side := 0.0 if ids.size() == 1 else (-1.0 if k == 0 else 1.0)
		_wave.append(_spawn_echo(str(ids[k]), centre + Vector2(side * 150.0, 40.0)))
	RingBurst.spawn(heart.get_parent(), centre, COLOUR, 220.0)
	_player.shake_camera(6.0)


func _run_echoes(delta: float) -> void:
	_wave = _wave.filter(func(e: Variant) -> bool: return is_instance_valid(e) and not e.health.is_dead())
	if heart.health.current <= heart.health.floor_health + 0.5:
		_begin_turned()
		return
	if not _wave.is_empty():
		_seal(true)
		return
	if _open_left <= 0.0 and heart.dormant:
		# The pair is down: the Heart opens.
		_open_left = OPEN_SECONDS
		_seal(false)
		Events.announcement.emit("THE HEART IS OPEN", "Strike it before the next echoes rise")
		return
	_open_left -= delta
	if _open_left <= 0.0:
		if _waves.is_empty():
			_open_left = OPEN_SECONDS  # No echoes left: it stays open.
		else:
			_next_wave()


func _spawn_echo(boss_id: String, at: Vector2) -> Enemy:
	var echo := instances.make_enemy()
	echo.boss_id = boss_id
	echo.is_fragment = true
	echo.no_revive = true
	echo.custom_name = "Echo of %s" % str(BossDB.BOSSES[boss_id]["name"])
	echo.target = _player
	echo.configure(level - 5, Enemy.Rank.BOSS, BossDB.BOSSES[boss_id]["monster"])
	echo.position = at
	instances.add_room_enemy(echo)
	echo.modulate = Color(1.0, 0.7, 0.8, 0.82)
	LightPillar.spawn(heart.get_parent(), at, COLOUR)
	return echo


# --- phase two: turned against you

func _begin_turned() -> void:
	phase = "turned"
	for echo: Variant in _wave:
		if is_instance_valid(echo):
			echo.health.take_damage(echo.health.max_health * 10.0)
	_wave.clear()
	_seal(false)
	heart.health.floor_health = heart.health.max_health * TURNED_FLOOR
	heart.health.damage_taken_scale = TURNED_SHARE
	Events.announcement.emit("THE HEART REMEMBERS", "What you carry is turned against you")
	_player.shake_camera(10.0)
	_turned_left = 0.0


func _run_turned(delta: float) -> void:
	_turned = _turned.filter(func(e: Variant) -> bool: return is_instance_valid(e) and not e.health.is_dead())
	heart.health.damage_taken_scale = TURNED_SHARE if not _turned.is_empty() else 1.0
	if heart.health.current <= heart.health.floor_health + 0.5 and _turned.is_empty():
		_begin_beat()
		return
	_turned_left -= delta
	# At its floor it calls no more: break the ones left to go on.
	if _turned_left <= 0.0 and heart.health.current > heart.health.floor_health + 0.5:
		_turned_left = TURNED_EVERY
		var centre := _centre()
		for k in maxi(TURNED_AT_ONCE - _turned.size(), 0):
			var species: String = _turned_pool[randi() % _turned_pool.size()]
			var at := centre + Vector2.from_angle(randf() * TAU) * randf_range(120.0, 220.0)
			var foe := instances.spawn_in_room(at, level - 8, Enemy.Rank.CHAMPION, species, true, "Turned %s" % str(EnemyDB.ENEMIES[species]["name"]))
			if foe:
				foe.modulate = Color(1.15, 0.65, 0.7)
				_turned.append(foe)
		RingBurst.spawn(heart.get_parent(), centre, COLOUR, 260.0)


## The kinds the player has made their own: the monsters behind the echoes
## they wear and know, and their named pets and townsfolk. Veinhearts when
## there are none.
func _turned_species() -> Array[String]:
	var found: Array[String] = []
	var main := _player.get_parent()
	var echoes: Echoes = main.get_node_or_null("Echoes")
	if echoes:
		for id in echoes.worn + echoes.learned:
			var from: Array = Echoes.LIST.get(id, {}).get("from", [])
			if not from.is_empty() and EnemyDB.ENEMIES.has(from[0]) and not str(from[0]) in found:
				found.append(str(from[0]))
	var named: Array = []
	if _player.pets:
		named.append_array(_player.pets.pets)
	var town: MonsterTown = main.get_node_or_null("MonsterTown")
	if town:
		named.append_array(town.citizens)
	for record: Dictionary in named:
		var species := str(record.get("species", ""))
		if record.get("kind", "monster") == "monster" and EnemyDB.ENEMIES.has(species) and not species in found:
			found.append(species)
	if found.is_empty():
		found.append("veinheart")
	return found


# --- phase three: the beat

func _begin_beat() -> void:
	phase = "beat"
	heart.health.floor_health = 0.0
	heart.health.damage_taken_scale = 1.0
	heart.dormant = true
	heart.global_position = _centre()
	heart.reset_physics_interpolation()
	LightPillar.spawn(heart.get_parent(), heart.global_position, COLOUR)
	Events.announcement.emit("THE LAST BEAT", "Strike and parry on the beat. Nothing else reaches it")
	_player.shake_camera(12.0)
	_beat_time = 0.0
	_beats = 0
	_mark_next()


func _beat_seconds() -> float:
	return lerpf(BEAT_FAST, BEAT_SLOW, clampf(heart.health.current / (heart.health.max_health * TURNED_FLOOR), 0.0, 1.0))


func _run_beat(delta: float) -> void:
	_beat_time += delta
	_parry_open_left = maxf(_parry_open_left - delta, 0.0)
	var period := _beat_seconds()
	if _beat_time >= period:
		_beat_time -= period
		_on_beat()
	# Blows land only near a beat (or while a parry has it open).
	var near: bool = minf(_beat_time, period - _beat_time) <= ON_BEAT
	_seal(not (near or _parry_open_left > 0.0), false)


func _on_beat() -> void:
	_beats += 1
	Audio.play("heartbeat", 2.0, 0.0)
	RingBurst.spawn(heart.get_parent(), heart.global_position + Vector2(0, -20), COLOUR, 120.0)
	_player.shake_camera(3.0)
	var parry_was_up: bool = _player.parry_left > 0.0
	for mark: Dictionary in _marks:
		if mark["quake"]:
			Audio.play("rumble", 0.0, 0.0)
			_player.shake_camera(12.0)
			RingBurst.spawn(heart.get_parent(), heart.global_position, COLOUR, 520.0)
			_strike(heart.global_position, QUAKE_SHARE, parry_was_up)
		elif _player.global_position.distance_to(mark["at"]) <= STRIKE_RADIUS:
			_strike(mark["at"], STRIKE_SHARE, parry_was_up)
		else:
			RingBurst.spawn(heart.get_parent(), mark["at"], COLOUR, STRIKE_RADIUS)
	_marks.clear()
	_mark_next()


## Marks where the next beat falls: on the player, and every fourth beat
## the whole floor.
func _mark_next() -> void:
	_marks.append({"at": _player.global_position, "quake": false})
	if (_beats + 1) % 4 == 0:
		_marks.append({"at": heart.global_position, "quake": true})


func _strike(from: Vector2, share: float, parry_was_up: bool) -> void:
	var landed := _player.take_damage(_player.health.max_health * share, from, level, "")
	if not landed and parry_was_up:
		# Parried on the beat: the Heart falters and lies open.
		_parry_open_left = PARRY_OPEN
		heart.exposed_left = PARRY_OPEN
		DamageNumber.spawn_text(heart.get_parent(), heart.global_position + Vector2(0, -40), "On the beat!", Color(1.0, 0.85, 0.5), 16, true)


# --- the end

func _on_fallen() -> void:
	if _ending:
		return
	_ending = true
	phase = "fallen"
	_marks.clear()
	for foe: Variant in _turned:
		if is_instance_valid(foe) and not foe.health.is_dead():
			foe.health.take_damage(foe.health.max_health * 10.0)
	var at := heart.global_position
	var main := _player.get_parent()
	Events.boss_defeated.emit("the_heart")
	Events.codex_event.emit("heart_fallen", 1)
	SaveGame.request_save()
	var cinematic: Node = main.get_node_or_null("Cinematic")
	if cinematic:
		await cinematic.play_boss_fall("The Heart", _player, at)
	var choice := await FinaleScreens.choose(main, ENDINGS["restart"][0], ENDINGS["take"][0])
	var ending: Array = ENDINGS[choice]
	Events.codex_event.emit("ending_" + choice, 1)
	SaveGame.request_save()
	if cinematic:
		await cinematic.play_ending(ending[2], ending[1])
	await FinaleScreens.roll_credits(main, ending[1])
	if cinematic:
		await cinematic.lift_dark()
	Events.announcement.emit(str(ending[1]).to_upper(), "The story is told. The world goes on, and so can you")
	_leave_hoard(at)


## The Heart's hoard, and the way back up.
func _leave_hoard(at: Vector2) -> void:
	var room := arena.room
	if not is_instance_valid(room):
		return
	var items := BossDB.drops("the_heart", level, _player)
	items.append(Item.create("heart_shard").to_dict())
	var chest := Prop.create(Prop.Art.CHEST, at + Vector2(0, -30), 12.0, "Open the Heart's hoard")
	chest.set_chest_grade(3)
	var opened := [false]
	chest.on_interact = func(_p: Player) -> void:
		chest.set_art(Prop.Art.CHEST_OPEN)
		if not opened[0]:
			opened[0] = true
			Events.loot_opened.emit({"items": items, "title": "The Heart's hoard", "take_only": true})
	room.add_prop(chest)
	LightPillar.spawn(room, at + Vector2(0, -30), COLOUR)


# --- helpers

func _centre() -> Vector2:
	return arena.room.cell_position(Vector2i(0, -1))


## Seals the Heart (no blow lands) or opens it; `sleep` also stills it
## while sealed (in phase one it watches its echoes fight).
func _seal(sealed: bool, sleep := true) -> void:
	heart.revive_shield = 0.3 if sealed else 0.0
	if sleep:
		heart.dormant = sealed


## The marks of the next beat: a ring closing in on each strike's spot as
## the beat nears, and on a quake a wide ring round the Heart.
func _draw() -> void:
	if phase != "beat":
		return
	var period := _beat_seconds()
	var closing := clampf(_beat_time / period, 0.0, 1.0)
	for mark: Dictionary in _marks:
		var reach := 520.0 if mark["quake"] else STRIKE_RADIUS
		var at: Vector2 = mark["at"]
		draw_circle(at, reach, Color(COLOUR, 0.1 + 0.15 * closing))
		draw_arc(at, reach, 0.0, TAU, 48, Color(COLOUR, 0.8), 2.0)
		draw_arc(at, reach * (1.0 - closing) + 4.0, 0.0, TAU, 48, Color(1.0, 0.85, 0.6, 0.9), 2.0)
	# The Heart glows when blows can land.
	if heart and is_instance_valid(heart) and heart.revive_shield <= 0.0:
		draw_arc(heart.global_position + Vector2(0, -20), 40.0 + 6.0 * sin(_time * 12.0), 0.0, TAU, 40, Color(1.0, 0.9, 0.6, 0.85), 3.0)
