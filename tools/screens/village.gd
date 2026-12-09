extends Node
## Screenshots of a village for checking buildings by eye: the first
## village's middle and a few spots round it, with the HUD hidden.
## VILLAGE_ZOOM sets the view (default 1). Run under a display:
##   SHOTS_OUT=dir xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 res://tools/screens/village.tscn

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
	var player: Player = main.get_node("Player")
	player.health.godmode = true
	if OS.get_environment("VILLAGE_ZOOM") != "":
		player.view_zoom = float(OS.get_environment("VILLAGE_ZOOM"))
	main.get_node("HUD").visible = false
	var world: World = main.get_node("World")
	var center: Vector2i = world.generator.first_village()
	var tile := float(TerrainTiles.TILE_SIZE)
	for spot: Array in [["village_middle", Vector2(0, 3)], ["village_west", Vector2(-9, 2)], ["village_east", Vector2(9, 4)], ["village_south", Vector2(1, 11)]]:
		player.global_position = (Vector2(center) + spot[1]) * tile
		player.camera.reset_smoothing()
		await get_tree().create_timer(2.5).timeout
		await _shot(spot[0])
	save.delete_save()
	get_tree().quit()
