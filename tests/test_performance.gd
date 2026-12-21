extends RefCounted
## The game doing less work for the same result: lookups near the player,
## villages worked out once, the sleeping check and old chunks spread over
## frames.


func test_nearby_lists_only_what_is_close_and_keeps_up(t: TestContext) -> void:
	Nearby.clear()
	var near := Node2D.new()
	var far := Node2D.new()
	t.tree.root.add_child(near)
	t.tree.root.add_child(far)
	near.global_position = Vector2(40, 0)
	far.global_position = Vector2(5000, 0)
	near.add_to_group(&"test_nearby")
	far.add_to_group(&"test_nearby")
	var found := Nearby.around(t.tree, &"test_nearby", Vector2.ZERO, 60.0)
	t.check(near in found, "a thing in reach is listed")
	t.check(not far in found, "a thing far away is not")
	# Walking on past the spare distance gathers the list again.
	far.global_position = Vector2(1000, 0)
	found = Nearby.around(t.tree, &"test_nearby", Vector2(980, 0), 60.0)
	t.check(far in found and not near in found, "moving far gathers afresh round the new spot")
	# After a moment, something new nearby is listed too.
	var late := Node2D.new()
	t.tree.root.add_child(late)
	late.global_position = Vector2(990, 10)
	late.add_to_group(&"test_nearby")
	await t.tree.create_timer(float(Nearby.MAX_AGE_MS) / 1000.0 + 0.1).timeout
	found = Nearby.around(t.tree, &"test_nearby", Vector2(980, 0), 60.0)
	t.check(late in found, "a newcomer is listed once the list is renewed")
	for node: Node in [near, far, late]:
		node.queue_free()
	Nearby.clear()


func test_villages_are_worked_out_once_and_the_same(t: TestContext) -> void:
	var generator := WorldGenerator.new(12345)
	for ry in range(-4, 5):
		for rx in range(-4, 5):
			var region := Vector2i(rx, ry)
			var first: Variant = generator.village_center(region)
			t.equal(first, generator._find_village_center(region), "region %s keeps its village" % region)
			t.equal(generator.village_center(region), first, "asking again gives the same answer")
			if first != null:
				var center: Vector2i = first
				var radius := WorldGenerator.CAPITAL_RADIUS if generator.is_capital(center) or generator.has_castle(center) else WorldGenerator.VILLAGE_RADIUS
				t.equal(generator.village_radius(center), radius, "a village keeps its size")


func test_the_sleeping_check_goes_one_group_at_a_time(t: TestContext) -> void:
	var area := ActiveArea.new()
	var player := Node2D.new()
	var far_critter := Node2D.new()
	var far_prop := Node2D.new()
	for node: Node in [player, far_critter, far_prop, area]:
		t.tree.root.add_child(node)
	far_critter.add_to_group(&"critters")
	far_prop.add_to_group(&"props")
	far_critter.global_position = Vector2(99000, 0)
	far_prop.global_position = Vector2(99000, 0)
	area.setup(player)
	area.set_process(false)
	# One step looks at one group only.
	area._process(1.0)
	var asleep := int(far_critter.process_mode == Node.PROCESS_MODE_DISABLED) + int(far_prop.process_mode == Node.PROCESS_MODE_DISABLED)
	t.check(asleep <= 1, "one step does not go through every group")
	for k in ActiveArea.GROUPS.size():
		area._process(1.0)
	t.equal(far_critter.process_mode, Node.PROCESS_MODE_DISABLED, "every group is reached in turn: creatures")
	t.equal(far_prop.process_mode, Node.PROCESS_MODE_DISABLED, "every group is reached in turn: props")
	for node: Node in [area, player, far_critter, far_prop]:
		node.queue_free()


func test_chunks_left_behind_are_freed_a_few_at_a_time(t: TestContext) -> void:
	var main := await t.game()
	var world: World = main.get_node("World")
	var player: Player = main.get_node("Player")
	var home := player.global_position
	world.load_around_now(home)
	await t.frames(2)
	var before := world.loaded_chunk_count()
	# Walk (not teleport) a few chunks east: the ones behind wait their turn.
	var step := float(World.CHUNK_SIZE * TerrainTiles.TILE_SIZE)
	world._recenter(world.cell_to_chunk(world.world_to_cell(home + Vector2(step * (world.load_radius + 3), 0))))
	t.check(not world._to_free.is_empty(), "chunks left behind are queued, not all freed in one frame")
	t.equal(world.loaded_chunk_count(), before, "nothing is freed in the same frame")
	player.global_position = home + Vector2(step * (world.load_radius + 3), 0)
	await t.frames(world._to_free.size() + 4)
	t.check(world._to_free.is_empty(), "the queue empties a chunk a frame")
	player.global_position = home
	world.load_around_now(home)
	t.check(world._to_free.is_empty(), "a teleport frees what is behind at once")
	await t.frames(3)


func test_things_off_the_screen_are_told_apart(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	await t.frames(2)
	var here := Node2D.new()
	var away := Node2D.new()
	main.add_child(here)
	main.add_child(away)
	here.global_position = player.global_position
	away.global_position = player.global_position + Vector2(6000, 0)
	# Earlier tests leave the camera zoomed and shifted in ways of their
	# own, so "by the player" is taken as the middle of the screen itself.
	await t.frames(1)
	var view := main.get_viewport()
	here.global_position = view.canvas_transform.affine_inverse() * (view.get_visible_rect().size / 2.0)
	away.global_position = here.global_position + Vector2(6000, 0)
	var px := preload("res://scripts/effects/pixel_draw.gd")
	t.check(px.on_screen(here), "a thing by the player is on the screen")
	t.check(not px.on_screen(away), "one far off is not, so it need not redraw")
	t.check(px.on_screen(away, 7000.0), "a wide enough margin takes it in")
	here.queue_free()
	away.queue_free()
	t.close_game()


func test_pointing_at_a_building_finds_one_just_built(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var buildings: Buildings = main.get_node("Buildings")
	var at := player.global_position + Vector2(80, 0)
	# The nearby records are gathered once...
	buildings.record_at(at, player.global_position)
	buildings.place("waygate", at, "waygate")
	var record: Dictionary = buildings.records.back()
	# ...and gathered again as soon as something is built.
	t.check(is_same(buildings.record_at(at, player.global_position), record), "the waygate just built is found at once")
	buildings.take_down(record)
	t.check(not is_same(buildings.record_at(at, player.global_position), record), "and not once it is taken down")
	t.close_game()


func test_a_background_save_writes_the_same_world(t: TestContext) -> void:
	await t.game()
	if not SaveGame.enabled or SaveGame.path == "":
		t.check(true, "saving is off in this run")
		t.close_game()
		return
	SaveGame.save_now()
	var waited: Variant = JSON.parse_string(FileAccess.get_file_as_string(SaveGame.path))
	SaveGame._save_in_background()
	# Reading the file waits for the write on the worker thread.
	SaveGame._finish_write()
	var behind: Variant = JSON.parse_string(FileAccess.get_file_as_string(SaveGame.path))
	t.check(behind is Dictionary, "the background save reads back")
	t.equal((behind as Dictionary).keys().size(), (waited as Dictionary).keys().size(), "with every part of the world in it")
	t.equal(SaveGame._write_task, -1, "and nothing is left being written")
	t.close_game()


func test_new_land_is_filled_one_system_a_frame(t: TestContext) -> void:
	var main := await t.game()
	var world: World = main.get_node("World")
	var player: Player = main.get_node("Player")
	await t.frames(2)
	var told: Array[Vector2i] = []
	var listen := func(chunk: Vector2i) -> void: told.append(chunk)
	world.chunk_built.connect(listen)
	# A chunk laid while walking.
	var step := float(World.CHUNK_SIZE * TerrainTiles.TILE_SIZE)
	var far := world.cell_to_chunk(world.world_to_cell(player.global_position + Vector2(step * (world.load_radius + 4), 0)))
	world._streaming = true
	world._build_chunk(far)
	world._streaming = false
	t.check(far in world._to_announce, "its things wait for the frames after its ground")
	# Only this chunk waiting, so the steps below are its own.
	world._announce_left.clear()
	world._to_announce.assign([far])
	var systems := world.chunk_built.get_connections().size()
	world._process(0.0)
	t.check(world._announce_left.size() == systems - 1, "one system is told of it on the first frame, the rest wait")
	for i in systems:
		world._process(0.0)
	t.check(far in told, "and every system is told in the end")
	world.chunk_built.disconnect(listen)
	world._free_chunk(far)
	t.close_game()


func test_lighter_graphics_are_offered_one_step_down(t: TestContext) -> void:
	var was := GameSettings.graphics_preset
	GameSettings.graphics_preset = "high"
	t.equal(PerfHelper.lighter_preset(), "normal", "from High it offers Normal")
	GameSettings.graphics_preset = "low"
	t.equal(PerfHelper.lighter_preset(), "", "and nothing once on Low")
	GameSettings.graphics_preset = "custom"
	t.equal(PerfHelper.lighter_preset(), "", "a player's own settings are left alone")
	GameSettings.graphics_preset = was


func test_drops_landing_together_join_one_pile(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var at := player.global_position + Vector2(200, 0)
	var first := Pickup.create(player, null, 5)
	first.position = at
	main.add_child(first)
	var second := Pickup.create(player, null, 7)
	second.position = at + Vector2(6, 0)
	main.add_child(second)
	second._land()
	t.equal(first.gold, 12, "gold landing beside gold joins its pile")
	t.check(second.is_queued_for_deletion(), "and the second pile goes")
	var stone_a := Pickup.create(player, Item.create("stone", 3))
	stone_a.position = at + Vector2(0, 60)
	main.add_child(stone_a)
	var stone_b := Pickup.create(player, Item.create("stone", 4))
	stone_b.position = at + Vector2(4, 60)
	main.add_child(stone_b)
	stone_b._land()
	t.equal(stone_a.item.count, 7, "the same material joins as it would stack in the bag")
	stone_a.queue_free()
	first.queue_free()
	t.close_game()


func test_big_pictures_load_when_wanted(t: TestContext) -> void:
	Flora.warm_up()
	MenuWheel.warm_up()
	t.check(Flora.fell_texture() != null, "the felling sheet is there when a tree falls")
	t.check(MenuWheel.lit_texture() != null, "and the lit wheel when the wheel opens")
	t.check(Flora.fell_sprite(Flora.WOODEN[0], Flora.FELL_STUMP, false).texture == Flora.fell_texture(), "stumps use it")


func test_still_things_are_found_by_their_squares(t: TestContext) -> void:
	Nearby.clear()
	var near := Node2D.new()
	var far := Node2D.new()
	t.tree.root.add_child(near)
	t.tree.root.add_child(far)
	near.global_position = Vector2(30, 20)
	far.global_position = Vector2(9000, 0)
	near.add_to_group(&"test_still")
	far.add_to_group(&"test_still")
	var found := Nearby.still_around(t.tree, &"test_still", Vector2.ZERO, 100.0)
	t.check(near in found, "a still thing nearby is found")
	t.check(not far in found, "one far off is not looked at")
	var late := Node2D.new()
	t.tree.root.add_child(late)
	late.global_position = Vector2(-40, 0)
	late.add_to_group(&"test_still")
	t.check(late in Nearby.still_around(t.tree, &"test_still", Vector2.ZERO, 100.0), "one added is found at once")
	for node: Node in [near, far, late]:
		node.queue_free()
	Nearby.clear()


func test_trees_share_a_body_for_their_patch(t: TestContext) -> void:
	var main := await t.game()
	var spawner: ResourceSpawner = main.get_node("Resources")
	var trees: Array = []
	for node in main.get_tree().get_nodes_in_group("resource_nodes"):
		var tree := node as ResourceNode
		if tree and tree.get_parent() == spawner and tree._shape != null:
			trees.append(tree)
	if trees.is_empty():
		t.check(true, "no trees or rocks loaded here")
		t.close_game()
		return
	var first: ResourceNode = trees[0]
	var body := first._shape.get_parent() as StaticBody2D
	t.check(body != null and body.get_parent() == spawner, "a tree's shape sits in its patch's body")
	t.check(first._shape.global_position.distance_to(first.global_position) < 0.5, "right where the tree stands")
	var shapes := body.get_child_count()
	first.queue_free()
	await t.frames(1)
	t.check(not is_instance_valid(body) or body.get_child_count() == shapes - 1, "a tree that goes takes its shape with it")
	t.close_game()


func test_a_save_put_together_in_parts_reads_the_same(t: TestContext) -> void:
	var was: Dictionary = SaveGame._data
	SaveGame._data = {"version": 2, "meta": {"name": "Parts", "level": 3}, "inventory": {"gold": 10, "items": [{"id": "stone", "count": 4}]}}
	var whole := SaveGame._compose_text(true)
	t.equal(JSON.parse_string(whole), JSON.parse_string(JSON.stringify(SaveGame._data)), "written in parts, it reads as the world")
	SaveGame._data["inventory"]["gold"] = 11
	var again := SaveGame._compose_text(false)
	t.equal(int(JSON.parse_string(again)["inventory"]["gold"]), 11, "a part that changed is written afresh")
	t.equal(str(JSON.parse_string(again)["meta"]["name"]), "Parts", "and one that did not is kept as it was")
	SaveGame._data = was
	SaveGame._whole_next = true


func test_far_off_wanderers_think_every_other_frame(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var spawner: EnemySpawner = main.get_node("Enemies")
	var far := spawner.spawn_at(player.global_position + Vector2(1000, 0), 1, Enemy.Rank.NORMAL, "husk")
	var near := spawner.spawn_at(player.global_position + Vector2(60, 0), 1, Enemy.Rank.NORMAL, "husk")
	await t.frames(1)
	far.state = Enemy.State.WANDER
	far._since_hurt = 99.0
	near.state = Enemy.State.WANDER
	near._since_hurt = 99.0
	# Whether a physics frame came during the wait above is down to timing:
	# if one did, the far one already rested and carries that frame's time.
	# Start both from a frame with nothing carried over.
	for enemy: Enemy in [far, near]:
		enemy._rest_delta = 0.0
		enemy.fleeing = false
		enemy.cowed = 0.0
		enemy.raid_goal = Vector2.INF
	t.check(far._rests_this_frame(), "one wandering off the screen rests a frame")
	far._rest_delta = 0.016
	t.check(not far._rests_this_frame(), "and thinks on the next")
	t.check(not near._rests_this_frame(), "one on the screen thinks every frame")
	far.queue_free()
	near.queue_free()
	t.close_game()


func test_hit_sparks_are_lit_again(t: TestContext) -> void:
	var main := await t.game()
	HitSpark._pool.clear()
	HitSpark.spawn(main, Vector2(10, 10))
	var spark: HitSpark = main.get_child(main.get_child_count() - 1)
	spark._time = HitSpark.LIFE
	spark._process(0.0)
	await t.frames(1)
	t.check(spark in HitSpark._pool and not spark.is_inside_tree(), "a spark that goes out is kept")
	HitSpark.spawn(main, Vector2(20, 20))
	t.check(spark.is_inside_tree() and spark.visible and spark._time == 0.0, "and the next blow lights it again")
	t.close_game()


func test_ground_lookups_from_blocks_match_the_land(t: TestContext) -> void:
	var generator := WorldGenerator.new(424242)
	var fresh := WorldGenerator.new(424242)
	var cells: Array[Vector2i] = [Vector2i(0, 0), Vector2i(-1, -1), Vector2i(-17, 33), Vector2i(255, -256), Vector2i(15, 16)]
	for cell in cells:
		var first := generator.tile_type_at(cell)
		t.equal(generator.tile_type_at(cell), first, "a remembered tile reads the same (%s)" % str(cell))
		t.equal(fresh._compute(cell), first, "as the land itself (%s)" % str(cell))
	generator.forget(cells[2])
	t.equal(generator.tile_type_at(cells[2]), fresh._compute(cells[2]), "a forgotten tile is worked out afresh")
