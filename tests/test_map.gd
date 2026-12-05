extends RefCounted


func test_sparse_exploration_matches_fog(t: TestContext) -> void:
	var exploration := Exploration.new()
	for cell: Vector2i in [Vector2i(-65, -1), Vector2i(-1, -65), Vector2i.ZERO, Vector2i(63, 63), Vector2i(64, 64)]:
		exploration._mark(cell)
	var revision := exploration.revision
	exploration._mark(Vector2i.ZERO)
	t.equal(exploration.revision, revision, "revisiting a cell keeps the terrain cache valid")
	var bounds := Rect2i(-66, -66, 132, 132)
	var cells := exploration.seen_cells_in(bounds)
	t.equal(cells.size(), 5, "sparse query finds all revealed cells across block boundaries")
	var expected: Array[Vector2i] = []
	for y in range(-66, 66):
		for x in range(-66, 66):
			var cell := Vector2i(x, y)
			if exploration.is_seen(cell):
				expected.append(cell)
	cells.sort()
	expected.sort()
	t.equal(cells, expected, "sparse visibility matches fog")
	var regions := Exploration.seen_regions(32, exploration.seen_cells_in(Rect2i(-2, -2, 4, 4)))
	t.equal(regions, [Vector2i.ZERO], "only regions with revealed cells are generated")
	var saved := exploration.save_data()
	exploration.load_data(saved)
	t.check(exploration.revision > revision, "loading exploration invalidates cached maps")
	t.equal(exploration.seen_cells_in(bounds).size(), 5, "save roundtrip preserves seen cells")
	exploration.free()


func test_map_reuses_terrain_and_reveals_new_land(t: TestContext) -> void:
	if DisplayServer.get_name() == "headless":
		print("SKIP map draw test: requires a renderer")
		return
	var main := await t.game()
	var menus := main.get_node("Menus")
	var map: MapMenu = menus.get_menu("map")
	menus.open("map")
	for frame in 8:
		await RenderingServer.frame_post_draw
	var image := map._image
	t.check(map._icons.any(func(icon: Array) -> bool: return icon[1] == "temple"), "discovered landmarks still have markers")
	t.check(image != null, "opening renders terrain")
	menus.close()
	menus.open("map")
	for frame in 4:
		await RenderingServer.frame_post_draw
	t.equal(map._image, image, "reopening without exploration reuses the terrain image")
	var exploration: Exploration = main.get_node("Exploration")
	exploration.reveal(Vector2i(80, 0), 16)
	map.refresh()
	for frame in 60:
		await RenderingServer.frame_post_draw
		if not map._rendering:
			break
	t.check(map._image != image, "new exploration rebuilds terrain")
	t.equal(map._rendered_revision, exploration.revision, "render includes the latest exploration")
	menus.close()


func test_map_pin_navigation_and_coordinates(t: TestContext) -> void:
	var main := await t.game()
	var menus := main.get_node("Menus")
	var map: MapMenu = menus.get_menu("map")
	var stones: Waystones = main.get_node("Waystones")
	var old_waypoint: Variant = MapMenu.waypoint
	MapMenu.waypoint = null
	MapMenu.pins.clear()
	menus.open("map")
	t.check(map._pin_previous.disabled and map._copy_coords.disabled, "pin navigation and copying require a target")
	var ruin := Vector2i(-8, 15)
	var point := Vector2(180, 100)
	map._icons = [[point, "ruin", ruin]]
	map._select_at(point)
	t.equal(map._pin_name.text, "Ruin", "a marker supplies the editable pin name")
	map._pin_button.pressed.emit()
	t.equal(MapMenu.pins[0]["name"], "Ruin", "the suggested name is saved")
	var key := "waystone:test"
	var coast := Vector2i(9, -26)
	stones.known[key] = {"name": "Salt Coast", "cell": [coast.x, coast.y]}
	map._icons = [[point, "waystone", coast]]
	map._select_at(point)
	t.equal(map._pin_name.text, "Salt Coast", "a named waystone supplies its destination name")
	t.equal(map._travel_button.text, "Salt Coast · %d gold" % stones.fee(key), "the map travel button names the destination and fare")
	map._pin_name.text = "Fishing shore"
	map._pin_note.text = "Good for trout"
	map._style_buttons[2].pressed.emit()
	map._pin_button.pressed.emit()
	t.equal(MapMenu.pins[1]["name"], "Fishing shore", "custom names override the suggestion")
	t.equal(MapMenu.pins[1]["note"], "Good for trout", "changing the marker style keeps a draft note")
	map._pin_next.pressed.emit()
	t.equal(map._picked["tile"], ruin, "next wraps to the first pin")
	t.equal(map._center, Vector2(ruin) / Exploration.CELL, "the map centers on the pin")
	map._pin_previous.pressed.emit()
	t.equal(map._picked["tile"], coast, "previous wraps to the last pin")
	t.equal(map._pin_note.text, "Good for trout", "the selected pin's note follows the selection")
	if DisplayServer.get_name() != "headless":
		var before := DisplayServer.clipboard_get()
		map._copy_coords.pressed.emit()
		t.equal(DisplayServer.clipboard_get(), "9, -26", "the selected tile is copied in signed x, y order")
		DisplayServer.clipboard_set(before)
	stones.known.erase(key)
	MapMenu.pins.clear()
	MapMenu.waypoint = old_waypoint
	menus.close()
