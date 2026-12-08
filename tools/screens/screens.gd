extends Node
## Screenshots of the interface for checking it by eye: starts a fresh test
## world and saves the HUD, the pause menu, the death title and the
## inventory as PNGs into the folder named by SHOTS_OUT (default user://).
## Run under a display, e.g.:
##   xvfb-run -a godot --path . --resolution 1280x720 res://tools/screens/screens.tscn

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
	# Show the area banner as it looks on arrival.
	var banner: AreaBanner = main.get_node("HUD/AreaBanner")
	await _wait(60)
	banner.show_area("Withered Fields", 12)
	# The banner fades by the clock; software rendering is slow, so wait by
	# time rather than frames.
	await get_tree().create_timer(0.8).timeout
	await _shot("hud")
	main.get_node("Menus").open("pause")
	await _wait(30)
	await _shot("pause")
	main.get_node("Menus").close()
	await _wait(5)
	main.get_node("HUD").show_death(0, "")
	await _wait(5)
	await _shot("death")
	main.get_node("HUD").hide_death()
	var shots := OS.get_environment("SHOTS_ONLY")
	for id: String in ["inventory", "crafting", "wheel"]:
		if shots != "" and not shots.split(",").has(id):
			continue
		if id == "wheel":
			main.get_node("Menus").open_wheel()
		elif main.get_node("Menus")._menus.has(id):
			main.get_node("Menus").open(id)
		else:
			continue
		await _wait(30)
		await _shot("menu_" + id)
		main.get_node("Menus").close()
		await _wait(3)
	save.delete_save()
	get_tree().quit()
