extends Node
## Screenshots of a boss fight for checking by eye: the colosseum outside,
## its arena as you come in, the entrance, and a few of the boss's moves.
## BOSS_ID picks the boss (default hollow_king). Run under a display:
##   SHOTS_OUT=dir xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 res://tools/screens/boss.tscn

var main: Node
var out := ""


func _ready() -> void:
	out = OS.get_environment("SHOTS_OUT")
	if out == "":
		out = OS.get_user_data_dir()
	if not out.ends_with("/"):
		out += "/"
	_run.call_deferred()


func _wait(count: int) -> void:
	for i in count:
		await get_tree().process_frame


func _shot(name: String) -> void:
	await _wait(3)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out + name + ".png")
	print("saved ", name)


func _run() -> void:
	var save: Node = get_node("/root/SaveGame")
	save.path = "user://shots_save.json"
	save.delete_save()
	main = load("res://scenes/main.tscn").instantiate()
	main.world_seed = 12345
	get_tree().root.add_child(main)
	await _wait(60)
	main.get_node("Enemies").max_alive = 0
	var boss_id := OS.get_environment("BOSS_ID")
	if boss_id == "":
		boss_id = "hollow_king"
	var player: Player = main.get_node("Player")
	player.health.godmode = true
	# Pulled back, to see the whole fight.
	player.view_zoom = float(OS.get_environment("BOSS_ZOOM")) if OS.get_environment("BOSS_ZOOM") != "" else 0.5
	# Outside: the colosseum, its gate before the player (away from the
	# Sanctuary, on open ground).
	player.global_position += Vector2(0, 1100)
	player.camera.reset_smoothing()
	await get_tree().create_timer(1.5).timeout
	var building := Colosseum.create(player.global_position + Vector2(0, -110), "Enter the arena", Callable())
	main.get_node("Structures").add_child(building)
	main.get_node("Structures").add_child(building.gate)
	await get_tree().create_timer(1.0).timeout
	await _shot("boss_colosseum")
	building.gate.queue_free()
	building.queue_free()
	# Inside: at the gate, the master asleep at the far end.
	var instances: Instances = main.get_node("Instances")
	var arena := instances.enter_boss_arena(boss_id, 12, Callable())
	await get_tree().create_timer(1.5).timeout
	await _shot("boss_arena_gate")
	player.global_position = arena.room.cell_position(Vector2i(0, 7))
	player.camera.reset_smoothing()
	await get_tree().create_timer(0.5).timeout
	# Its entrance, under the name card.
	player.global_position = arena.room.cell_position(Vector2i(0, 2))
	await get_tree().create_timer(0.9).timeout
	await _shot("boss_intro_a")
	await get_tree().create_timer(1.4).timeout
	await _shot("boss_intro_b")
	await get_tree().create_timer(2.5).timeout
	var boss: Enemy = arena.boss
	await _shot("boss_fight")
	for move: String in ["cleave", "fissure", "summon", "charge"]:
		player.global_position = boss.global_position + Vector2(140, 60)
		await get_tree().create_timer(0.3).timeout
		boss.brain._begin(move, player.global_position - boss.global_position)
		await get_tree().create_timer(0.5).timeout
		await _shot("boss_%s_warn" % move)
		await get_tree().create_timer(0.55).timeout
		await _shot("boss_%s" % move)
		await get_tree().create_timer(1.5).timeout
	for e in get_tree().get_nodes_in_group("enemies"):
		if e != boss and e is Enemy:
			e.queue_free()
	boss.health.take_damage(boss.health.max_health * 3.0)
	await get_tree().create_timer(3.5).timeout
	# A boss that rises again is struck down a second time; one without a
	# second life is already gone.
	if is_instance_valid(boss) and not boss.health.is_dead():
		boss.global_position = arena.room.cell_position(Vector2i(0, -1))
		player.global_position = arena.room.cell_position(Vector2i(0, 3))
		boss.revive_shield = 0.0
		boss.health.take_damage(boss.health.max_health * 3.0)
	await get_tree().create_timer(0.7).timeout
	await _shot("boss_death")
	await get_tree().create_timer(3.0).timeout
	await _shot("boss_won")
	save.delete_save()
	get_tree().quit()
