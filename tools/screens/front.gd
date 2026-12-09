extends Node
## Screenshots of the front end (title, worlds, new character steps,
## multiplayer, servers, settings) into SHOTS_OUT, for checking by eye:
##   xvfb-run -a godot --path . --resolution 1280x720 res://tools/screens/front.tscn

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


## Two made-up worlds for the Your Worlds page, removed again at the end.
const SAMPLES := ["shots_sample_a", "shots_sample_b"]


func _run() -> void:
	DirAccess.make_dir_recursive_absolute("user://saves")
	var now := Time.get_unix_time_from_system()
	for index in SAMPLES.size():
		var meta := {"name": "Emberfall" if index == 0 else "Greenhollow", "difficulty": "normal" if index == 0 else "hard", "played_at": now - index * 3600.0,
			"level": 42 if index == 0 else 7, "day": 18 if index == 0 else 3, "class_id": "mage" if index == 0 else "warrior", "appearance": {"race": "elf" if index == 0 else "human"}}
		var file := FileAccess.open("user://saves/%s.json" % SAMPLES[index], FileAccess.WRITE)
		file.store_string(JSON.stringify({"meta": meta}))
		file.close()
	var last_slot: String = GameSettings.last_slot
	GameSettings.last_slot = SAMPLES[0]
	var menu: Control = load("res://scenes/menu.tscn").instantiate()
	get_tree().root.add_child(menu)
	await _wait(30)
	for page: String in ["home", "load", "new", "together", "servers", "settings"]:
		menu.show_page(page)
		if page == "new":
			for step: Array in menu.STEPS:
				menu._show_step(step[0])
				await _wait(10)
				_print_size(menu, page)
				await _shot("front_new_" + step[0])
			continue
		await _wait(10)
		_print_size(menu, page)
		await _shot("front_" + page)
	GameSettings.last_slot = last_slot
	for sample: String in SAMPLES:
		DirAccess.remove_absolute("user://saves/%s.json" % sample)
	get_tree().quit()


func _print_size(menu: Control, page: String) -> void:
	var shown: Control = menu._pages[page]
	print("size ", page, " ", shown.get_combined_minimum_size())
