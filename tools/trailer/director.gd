extends Node
## Trailer director. Boots the real game (main.tscn), hides the interface,
## dresses the hero and stages one shot, chosen with "-- --shot=<name>".
## tools/trailer/render.sh copies this into the project, records the shot
## with Godot's movie maker and takes it back out again.

const MAIN := preload("res://scenes/main.tscn")
const SEED := 424242
## Seconds of game time given to the world to settle before a shot's
## action starts. The recording keeps them; the editor cuts them off.
const WARMUP := 3.0

var main: Node
var player: Player
var console: DevConsole
var cam: Camera2D
var shot := "scout"
var seed_value := SEED
## Camera: follows `cam_target` (a node or a fixed point) plus `cam_offset`.
var cam_follow: Node2D
var cam_point := Vector2.ZERO
var cam_offset := Vector2.ZERO
var cam_zoom := 2.0
var cam_smooth := 6.0
var _shake := 0.0
var _cam_pos := Vector2.ZERO
var _clock := 0.0
## Movement the director holds the hero to: a direction, or ZERO.
var walk := Vector2.ZERO
var walk_speed := 0.55
## While set, every monster that wanders in is sent away (quiet shots).
var calm := false


func _ready() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--shot="):
			shot = arg.substr(7)
		elif arg.begins_with("--seed="):
			seed_value = int(arg.substr(7))
	GameSettings.using_pad = true
	main = MAIN.instantiate()
	main.world_seed = seed_value
	add_child(main)
	await _frames(3)
	player = main.get_node("Player")
	console = main.get_node_or_null("DevConsole")
	if console == null:
		for child in main.get_children():
			if child is DevConsole:
				console = child
	cam = Camera2D.new()
	cam.name = "TrailerCam"
	cam.process_callback = Camera2D.CAMERA2D_PROCESS_IDLE
	main.add_child(cam)
	cam.make_current()
	cam_follow = player
	_cam_pos = player.global_position
	_hide_interface()
	# The interface neither draws nor speaks: no "Discovered" labels or
	# tips floating up over the world.
	for layer_name in ["HUD", "Voices", "OverlayHUD"]:
		var layer := main.get_node_or_null(layer_name)
		if layer:
			layer.process_mode = Node.PROCESS_MODE_DISABLED
	DevConsole.god = true
	cmd("unlock all")
	await call("shot_" + shot)
	get_tree().quit()


# --- helpers -----------------------------------------------------------------

func cmd(text: String) -> void:
	console.run(text)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout


func _hide_interface() -> void:
	# Only the world's own picture layers stay: weather, the heartbeat
	# vignette, the cinematic bars and ambient life. Every interface goes.
	for child in main.get_children():
		if child is CanvasLayer and not child.name in ["Atmosphere", "Heartbeat", "Cinematic"]:
			(child as CanvasLayer).visible = false
	var party := main.get_node_or_null("Party/Chat")
	if party is CanvasLayer:
		(party as CanvasLayer).visible = false
	# Villagers' and animals' name labels.
	for group in ["Npcs", "Villages"]:
		var holder := main.get_node_or_null(group)
		if holder:
			_hide_labels(holder)
	var plate: Variant = player.get("_nameplate")
	if plate is Label:
		(plate as Label).visible = false


func _hide_labels(node: Node) -> void:
	for child in node.get_children():
		if child is Label:
			(child as Label).visible = false
		elif child.get_child_count() > 0:
			_hide_labels(child)


func _process(delta: float) -> void:
	if main == null or player == null:
		return
	_clock += delta
	get_tree().paused = false
	_hide_interface()
	# Keep every popup and menu shut.
	var menus: Node = main.get_node_or_null("Menus")
	if menus and menus.has_method("is_open") and menus.is_open() and menus.has_method("close"):
		menus.close()
	if calm:
		clear_enemies()
	if walk != Vector2.ZERO:
		var w := walk.normalized() * walk_speed
		_press("move_right", maxf(w.x, 0.0))
		_press("move_left", maxf(-w.x, 0.0))
		_press("move_down", maxf(w.y, 0.0))
		_press("move_up", maxf(-w.y, 0.0))
	else:
		for a in ["move_right", "move_left", "move_down", "move_up"]:
			Input.action_release(a)
	if cam == null:
		return
	if not cam.is_current():
		cam.make_current()
	var goal := (cam_follow.global_position if is_instance_valid(cam_follow) else cam_point) + cam_offset
	_cam_pos = _cam_pos.lerp(goal, 1.0 - exp(-cam_smooth * delta)) if cam_smooth > 0.0 else goal
	_shake = maxf(_shake - delta * 18.0, 0.0)
	var jolt := Vector2(randf_range(-1, 1), randf_range(-1, 1)) * _shake
	cam.global_position = (_cam_pos + jolt).round()
	cam.zoom = Vector2(cam_zoom, cam_zoom)


func _press(action: String, strength: float) -> void:
	if strength > 0.01:
		Input.action_press(action, strength)
	else:
		Input.action_release(action)


func shake(amount: float) -> void:
	_shake = maxf(_shake, amount)


func snap_camera() -> void:
	_cam_pos = (cam_follow.global_position if is_instance_valid(cam_follow) else cam_point) + cam_offset


func teleport(at: Vector2) -> void:
	player.global_position = at
	main.get_node("World").load_around_now(at)
	player.reset_physics_interpolation()
	snap_camera()


func goto(place: String, step := Vector2.ZERO) -> bool:
	var found: Dictionary = console.find_place(place)
	if found.is_empty():
		print("TRAILER: no ", place)
		return false
	var world: World = main.get_node("World")
	print("TRAILER: ", place, " at ", found["cell"])
	teleport(world.cell_to_world(found["cell"]) + step)
	return true


func tp_cell(cell: Vector2i) -> void:
	teleport(main.get_node("World").cell_to_world(cell))


func dress(weapon := "pulsebrand", armour := "plate") -> void:
	cmd("level 800")
	player.attributes.spend("strength", 1200)
	player.attributes.spend("vitality", 400)
	var gear := ["helmet", "chestplate", "greaves", "boots", weapon]
	if armour == "heartsworn":
		gear = ["heartsworn_helm", "heartsworn_cuirass", "heartsworn_greaves", "heartsworn_sabatons", weapon]
	Unlocks.everything_open = true
	for id: String in gear:
		# Celestial plate (item level 400-599): silver-white, crested, with
		# legendary gold trim and a cape.
		var item := LootGenerator.make_equipment(460, 4, id)
		if item == null:
			print("TRAILER: no item ", id)
			continue
		player.inventory.add(item)
		var why := player.equipment.equip(item)
		if why != "":
			print("TRAILER: cannot equip ", id, ": ", why)
	player.set_appearance({"hair_style": 3, "hair": 1, "clothes": 1})
	player.health.current = player.health.max_value if "max_value" in player.health else player.health.current


func face(direction: Vector2) -> void:
	player.face(direction.normalized())


func swing(direction: Vector2) -> void:
	face(direction)
	player.attack(direction.normalized())
	shake(2.0)


func summon(monster: String, at: Vector2, level := 700, rank := Enemy.Rank.NORMAL) -> Enemy:
	var spawner: EnemySpawner = main.get_node("Enemies")
	var before := spawner.get_child_count()
	spawner.spawn_at(at, level, rank, monster)
	if spawner.get_child_count() > before:
		return spawner.get_child(spawner.get_child_count() - 1) as Enemy
	return null


func boss(id: String, at: Vector2, level := 700) -> Enemy:
	var data: Dictionary = BossDB.BOSSES[id]
	var spawner: EnemySpawner = main.get_node("Enemies")
	var b: Enemy = spawner.enemy_scene.instantiate()
	b.boss_id = id
	b.position = at
	b.target = player
	b.configure(level, Enemy.Rank.BOSS, data["monster"])
	b.lair_home = at
	spawner.add_child(b)
	return b


func clear_enemies() -> void:
	for e in main.get_node("Enemies").get_children():
		if e is Enemy:
			e.queue_free()


# --- shots -------------------------------------------------------------------

## Visits candidate places so the editor can pick locations.
func shot_scout() -> void:
	dress()
	cmd("time 9")
	cam_zoom = 1.3333
	cam_smooth = 0.0
	await wait(WARMUP)
	var places := ["village", "ruin", "shrine", "graveyard", "henge", "colossus", "arches", "watchtower", "farmstead", "boss", "lair", "portal", "altar", "shipwreck"]
	for p: String in places:
		if goto(p, Vector2(0, 40)):
			await wait(1.0)
			print("TRAILER: frame ", Engine.get_frames_drawn(), " = ", p)
	for c: Vector2i in [Vector2i(60, 0), Vector2i(-80, 40), Vector2i(0, 120), Vector2i(150, -150), Vector2i(-200, -60), Vector2i(300, 200)]:
		tp_cell(c)
		await wait(1.0)
		print("TRAILER: frame ", Engine.get_frames_drawn(), " = cell ", c, " tile ", main.get_node("World").tile_type_at_position(player.global_position))


func shot_dump() -> void:
	await wait(2.0)
	_dump(get_tree().root, 0)


func _dump(n: Node, depth: int) -> void:
	if n is CanvasLayer:
		print("TRAILER: layer ", (n as CanvasLayer).layer, " ", n.get_path(), " ", n.get_class(), " ", (n.get_script().resource_path if n.get_script() else ""))
	for c in n.get_children():
		_dump(c, depth + 1)



## Uses one of the held weapon's four moves for show (0-3), whatever the
## hero's mastery, stamina and cooldowns.
func ability(move: int, direction: Vector2) -> void:
	face(direction)
	var held := player.equipment.weapon()
	if held == null:
		return
	var moves := AbilityDB.moves_for(held.id)
	if move >= moves.size():
		return
	var id: String = moves[move]
	player.mastery.levels[held.id] = 600
	var user: AbilityUser = player.abilities
	user.cooldowns.erase(id)
	player.stamina.current = player.stamina.max_value
	player.mana.current = player.mana.max_value
	if not user.use(id):
		print("TRAILER: ability ", id, " blocked: ", user.blocked_reason(id))
	shake(4.0)


## Moves the camera's fixed point from a to b over `seconds`, eased.
func dolly(a: Vector2, b: Vector2, seconds: float, zoom_from := -1.0, zoom_to := -1.0) -> void:
	cam_follow = null
	cam_smooth = 0.0
	var t := 0.0
	while t < seconds:
		var k := t / seconds
		k = k * k * (3.0 - 2.0 * k)
		cam_point = a.lerp(b, k)
		if zoom_from > 0.0:
			cam_zoom = lerpf(zoom_from, zoom_to, k)
		await get_tree().process_frame
		t += get_process_delta_time()


func blood_moon(on: bool) -> void:
	DayNight.blood_moon = on


# 2. Morning at the Sanctuary: the hero walks out between the braziers.
func shot_sanctuary() -> void:
	dress()
	cmd("time 7.2")
	cmd("weather clear")
	teleport(Vector2(0, -90))
	cam_zoom = 2.6667
	cam_offset = Vector2(0, 10)
	cam_smooth = 3.0
	await wait(WARMUP)
	walk = Vector2(0, 1)
	walk_speed = 0.3
	await wait(4.0)


# 3. Forest in autumn colours: the hero runs through the trees.
func shot_forest() -> void:
	dress()
	cmd("time 15.5")
	cmd("weather clear")
	tp_cell(Vector2i(-92, 40))
	cam_zoom = 2.0
	cam_offset = Vector2(40, 0)
	cam_smooth = 3.0
	await wait(WARMUP)
	walk = Vector2(1, -0.15)
	await wait(4.0)


# 4. A village at dusk, windows lit.
func shot_village() -> void:
	dress()
	cmd("time 19.4")
	cmd("weather clear")
	goto("village", Vector2(-160, 10))
	cam_zoom = 2.0
	cam_smooth = 2.0
	await wait(WARMUP)
	walk = Vector2(1, 0)
	await wait(4.5)


# 5. Golden hour at the broken arches: a slow drift.
func shot_golden() -> void:
	dress()
	cmd("time 17.8")
	cmd("weather clear")
	goto("arches", Vector2(0, 60))
	cam_zoom = 2.0
	await wait(WARMUP)
	var at := player.global_position
	face(Vector2(-1, 0))
	await dolly(at + Vector2(-150, -40), at + Vector2(60, -20), 4.5)


# 6. The storm rolls in.
func shot_storm() -> void:
	dress()
	cmd("time 16")
	cmd("weather Thunderstorm")
	tp_cell(Vector2i(-80, 52))
	cam_zoom = 2.0
	cam_smooth = 2.0
	await wait(WARMUP + 2.0)
	walk = Vector2(-1, 0.2)
	walk_speed = 0.5
	await wait(4.0)


# 7. The pack: wolves close in at night; the hero cuts through them.
func shot_wolves() -> void:
	dress()
	cmd("time 22.5")
	cmd("weather clear")
	tp_cell(Vector2i(-92, 44))
	cam_zoom = 2.6667
	cam_smooth = 5.0
	await wait(WARMUP)
	var at := player.global_position
	var wolves: Array[Enemy] = []
	for i in 5:
		var e := summon("grey_wolf" if i != 2 else "alpha_wolf", at + Vector2.from_angle(TAU * i / 5.0 + 0.3) * 170.0, 120)
		if e:
			wolves.append(e)
	await wait(1.4)
	for i in 8:
		var near: Enemy = null
		for w in wolves:
			if is_instance_valid(w) and (near == null or w.global_position.distance_to(at) < near.global_position.distance_to(at)):
				near = w
		var dir := (near.global_position - player.global_position) if near else Vector2.from_angle(i)
		if i == 4:
			ability(1, dir)
		else:
			swing(dir)
		await wait(0.42)
	await wait(1.0)


# 8. Goblin raiders at their camp; fire and steel.
func shot_goblins() -> void:
	dress("flame_sword")
	cmd("time 19.8")
	cmd("weather clear")
	goto("lair", Vector2(0, 90))
	cam_zoom = 2.0
	cam_smooth = 4.0
	await wait(WARMUP)
	var at := player.global_position
	for i in 4:
		summon("goblin_raider", at + Vector2(-120 + 80 * i, -110), 60)
	await wait(1.0)
	ability(1, Vector2(0, -1))
	await wait(0.6)
	for i in 4:
		swing(Vector2(randf_range(-0.6, 0.6), -1))
		await wait(0.38)
	ability(3, Vector2(0, -1))
	await wait(1.5)


# 9. Blizzard: a frost troll in the white.
func shot_blizzard() -> void:
	dress()
	cmd("time 13")
	cmd("weather Blizzard")
	# The snowbound Fallen Colossus scouted for seed 424242.
	tp_cell(Vector2i(-622, -133))
	cam_zoom = 2.0
	cam_smooth = 2.0
	cam_offset = Vector2(60, -20)
	await wait(WARMUP + 1.5)
	var troll := summon("frost_troll", player.global_position + Vector2(130, -40), 700, Enemy.Rank.CHAMPION)
	face(Vector2(1, -0.3))
	await wait(1.2)
	for i in 3:
		swing(Vector2(1, -0.3))
		await wait(0.5)
	await wait(1.0)


# 10. The blood moon: the hero waits among the graves.
func shot_bloodmoon() -> void:
	dress()
	cmd("time 23.5")
	cmd("weather clear")
	blood_moon(true)
	calm = true
	# The amethyst graveyard scouted for seed 424242.
	tp_cell(Vector2i(117, -326))
	face(Vector2(0, -1))
	cam_zoom = 2.0
	await wait(WARMUP + 1.0)
	var at := player.global_position
	await dolly(at + Vector2(0, -10), at + Vector2(0, -26), 4.5, 1.6, 2.6667)


# 11 and 13. The Sword Keeper, and the clash.
func shot_keeper() -> void:
	dress()
	cmd("time 0.5")
	cmd("weather clear")
	blood_moon(true)
	goto("altar", Vector2(0, 100))
	cam_zoom = 2.0
	await wait(WARMUP)
	var at := player.global_position
	face(Vector2(0, -1))
	var keeper := boss("sword_keeper", at + Vector2(0, -170), 900)
	keeper.set_physics_process(false)
	await dolly(at + Vector2(0, -150), at + Vector2(0, -120), 3.0, 2.6667, 2.0)
	# The clash.
	# The clash is its own cut: the hero comes in from the side, clear of
	# the altar.
	keeper.set_physics_process(true)
	teleport(keeper.global_position + Vector2(120, 90))
	cam_follow = player
	cam_offset = Vector2(-50, -50)
	cam_zoom = 2.6667
	cam_smooth = 5.0
	snap_camera()
	var toward := (keeper.global_position - player.global_position).normalized()
	walk = toward
	walk_speed = 1.0
	await wait(0.45)
	walk = Vector2.ZERO
	ability(2, toward)
	await wait(0.55)
	for i in 4:
		swing((keeper.global_position - player.global_position).normalized())
		shake(6.0)
		await wait(0.32)
	ability(1, toward)
	await wait(1.0)


# 12. Ego: the aura of pride erupts.
func shot_ego() -> void:
	dress()
	cmd("time 0.5")
	cmd("weather clear")
	blood_moon(true)
	goto("altar", Vector2(0, 100))
	cam_zoom = 3.3333
	cam_offset = Vector2(0, -16)
	face(Vector2(0, 1))
	await wait(WARMUP)
	await wait(0.6)
	player.ego.add(99.0)
	shake(5.0)
	await wait(3.0)


# The montage: four bosses, a second or two each.
func shot_montage() -> void:
	dress()
	cam_zoom = 2.0
	cam_offset = Vector2(0, -70)
	var plan := [
		["graveyard", "corpse_of_roots", 23.0, "clear"],
		["lair", "cinderlord", 20.5, "Ash storm"],
		["shrine", "unblinking_eye", 1.0, "clear"],
		["arches", "elder_grove", 16.0, "clear"],
	]
	await wait(1.0)
	for step: Array in plan:
		clear_enemies()
		cmd("time %s" % step[2])
		cmd("weather " + step[3])
		blood_moon(step[0] == "graveyard")
		goto(step[0], Vector2(0, 110))
		snap_camera()
		face(Vector2(0, -1))
		var b := boss(step[1], player.global_position + Vector2(0, -150), 900)
		print("TRAILER: montage ", step[1], " from frame ", Engine.get_frames_drawn())
		await wait(1.6)
		swing(Vector2(0, -1))
		await wait(0.5)
		swing(Vector2(0, -1))
		await wait(0.7)
