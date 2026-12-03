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
