extends RefCounted


func test_starter_cave_keeps_its_opened_chest(t: TestContext) -> void:
	var main := await t.game()
	var world: World = main.get_node("World")
	var structures: Structures = main.get_node("Structures")
	var instances: Instances = main.get_node("Instances")
	var player: Player = main.get_node("Player")
	var cave := structures.starter_cave_cell()
	var chunk := world.cell_to_chunk(cave)
	var site := structures.site_for(chunk)
	t.equal(site.get("key"), "roadside_cave", "every world has a starter cave site")
	t.equal(site.get("level"), 2, "the starter cave is low level")
	t.check(Vector2(cave).length() < 70.0 and world.generator.is_dry_land(cave), "the starter cave is close and on dry ground")
	world.load_around_now(world.cell_to_world(cave))
	var entrance: Prop
	for node: Node in structures._by_chunk.get(chunk, []):
		if node is Prop and node.prompt_text == "Enter the cave":
			entrance = node
			break
	t.check(entrance != null, "the entrance was placed in the world")
	if entrance == null:
		t.close_game()
		return
	entrance.on_interact.call(player)
	var chest: Prop
	for node: Node in instances.room.get_children():
		if node is Prop and node.prompt_text == "Open the chest":
			chest = node
			break
	t.check(chest != null, "the cave has a main chest")
	if chest:
		chest.on_interact.call(player)
		t.check(entrance.has_node("ClaimedChest"), "opening the chest marks the entrance")
		t.check(structures.chests.has("roadside_cave:chest"), "the remaining hoard is saved")
		main.get_node("Menus").close()
		var original: Array = structures.chests["roadside_cave:chest"].duplicate(true)
		instances.leave()
		entrance.on_interact.call(player)
		t.equal(structures.chests["roadside_cave:chest"], original, "returning keeps the saved hoard")
	instances.leave()
	t.close_game()


func test_road_sprint_and_area_warning(t: TestContext) -> void:
	var main := await t.game()
	var world: World = main.get_node("World")
	var player: Player = main.get_node("Player")
	var road := world.world_to_cell(player.global_position)
	var old_mode := GameSettings.sprint_mode
	GameSettings.sprint_mode = "toggle"
	Input.action_press("move_right")
	var spent: Array[float] = []
	for tile: int in [TerrainTiles.Type.DEAD_GRASS, TerrainTiles.Type.TRACK]:
		world.generator.overrides[road] = tile
		player._read_ground()
		player.stamina.fill()
		player.sprinting = true
		player._process_move(0.5, false)
		spent.append(player.stamina.max_value - player.stamina.current)
	Input.action_release("move_right")
	GameSettings.sprint_mode = old_mode
	t.check(spent[0] > 0.0 and is_equal_approx(spent[1], spent[0] * 0.8), "sprinting on a track spends 20% less stamina")

	var old_position := player.global_position
	var cell := Vector2i(2000, 0)
	player.global_position = world.cell_to_world(cell)
	player.velocity = Vector2.RIGHT * 150.0
	world.generator.overrides[cell] = TerrainTiles.Type.DEAD_GRASS
	world.generator.overrides[cell + Vector2i(3, 0)] = TerrainTiles.Type.VOIDSCAR
	var messages: Array[String] = []
	var note := func(title: String, description: String) -> void:
		if title == "DANGEROUS AREA AHEAD":
			messages.append(description)
	Events.announcement.connect(note)
	var overlay: OverlayHUD = main.get_node("OverlayHUD")
	overlay._check_area_ahead(1.0)
	t.check(messages.size() == 1 and "Enemy level" in messages[0], "a sharp difficulty rise warns with the next area level")
	Events.announcement.disconnect(note)
	player.global_position = old_position
	t.close_game()


func test_move_named_chest_and_undo_unused_placement(t: TestContext) -> void:
	var main := await t.game()
	var builds: Buildings = main.get_node("Buildings")
	var instances: Instances = main.get_node("Instances")
	var player: Player = main.get_node("Player")
	player.leveling.level = 100
	builds.place("house", player.global_position + Vector2(240, 0))
	builds.enter_house(builds.records.back())
	var entry := instances.room.entry
	var from := instances.room.cell_position(entry + Vector2i(-1, -2))
	var destination := instances.room.cell_position(entry + Vector2i(2, -2))
	builds.place("chest", from, "storage_chest")
	var record: Dictionary = builds.records.back()
	t.equal(builds.undo_problem(), "", "an unused new chest may be undone")
	record["name"] = "Harvest"
	record["items"] = [{"id": "wheat", "count": 9}]
	builds._use(player, record)
	t.check(builds.undo_problem() != "", "an interacted-with chest cannot be undone")
	var menus: Node = main.get_node("Menus")
	var storage: StorageMenu = menus.get_menu("storage")
	t.check(storage._move.visible, "the storage screen offers chest relocation")
	storage._move.pressed.emit()
	var builder: Builder = main.get_tree().get_first_node_in_group("builder")
	t.check(builder.is_active() and builder.confirm(destination), "the player can place the filled chest somewhere nearby")
	t.equal(record["name"], "Harvest", "the chest keeps its name")
	t.equal(record["items"][0]["count"], 9, "the chest keeps its contents")
	t.equal(builds.record_position(record), destination, "the chest keeps the new position")
	builds.place("chest", from, "storage_chest")
	var before := player.inventory.count_of("storage_chest")
	t.equal(builds.undo_placement(), "", "undo succeeds for the new untouched chest")
	t.equal(player.inventory.count_of("storage_chest"), before + 1, "undo refunds the placed item")
	t.close_game()


func test_sowing_skips_out_of_season_seeds(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var buildings: Buildings = main.get_node("Buildings")
	var sky: DayNight = main.get_node("DayNight")
	sky.day = 19 # The first day of winter.
	player.inventory.items.clear()
	player.inventory.materials.clear()
	player.inventory.satchel = false
	player.inventory.add(Item.create("pumpkin_seeds"))
	player.inventory.add(Item.create("wheat_seeds"))
	var plot := {"id": 990001, "crop": "", "growth": 0.0}
	t.check("out of season" in buildings.tend_plot(player, plot, "pumpkin_seeds"), "choosing pumpkin seeds still reports the season restriction")
	t.equal(buildings.tend_plot(player, plot), "", "default sowing skips an out-of-season seed")
	t.equal(plot["crop"], "wheat", "the in-season crop is planted")
	t.equal(player.inventory.count_of("pumpkin_seeds"), 1, "the pumpkins remain in the bag")
	plot["crop"] = ""
	player.inventory.satchel = true
	player.inventory.store_material(Item.create("wheat_seeds"))
	t.equal(buildings.tend_plot(player, plot), "", "default sowing also finds an eligible seed in the satchel")
	t.equal(plot["crop"], "wheat", "the satchel seed grows the matching crop")
	t.close_game()


func test_hoe_uses_the_slot_freed_by_the_last_seed(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var buildings: Buildings = main.get_node("Buildings")
	var sky: DayNight = main.get_node("DayNight")
	sky.day = 1
	var inventory := player.inventory
	inventory.items.clear()
	inventory.materials.clear()
	inventory.satchel = false
	var tool := Item.create("garden_hoe")
	player.leveling.level = 100
	inventory.items.append(tool)
	for i in inventory.capacity() - 2:
		inventory.items.append(Item.create("sword"))
	var seeds := Item.create("wheat_seeds", 2)
	inventory.items.append(seeds)
	var at := player.global_position
	var plot := {"id": 990002, "kind": "plot", "where": "world", "x": at.x + 55.0, "y": at.y, "crop": "wheat", "growth": 1.0, "items": []}
	buildings.records.append(plot)
	t.equal(inventory.free_slots(), 0, "the bag is full")
	t.equal(player.use_item(tool), "Make room in your bag for the harvest.", "spending from a larger seed stack does not make a slot")
	t.equal(seeds.count, 2, "a refused harvest spends no seeds")
	t.equal(plot["growth"], 1.0, "a refused harvest leaves the crop ripe")
	seeds.count = 1
	t.equal(player.use_item(tool), "", "spending the last seed frees a slot for the harvest")
	t.equal(inventory.count_of("wheat_seeds"), 0, "the last seed was replanted")
	t.check(inventory.count_of("wheat") >= 3, "the harvest went into the freed slot")
	t.equal(plot["growth"], 0.0, "the crop was replanted")
	t.close_game()


func test_hoe_grace_breeding_and_raid_direction(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var buildings: Buildings = main.get_node("Buildings")
	player.leveling.level = 100
	var at := player.global_position
	var hoe := Item.create("garden_hoe")
	var plot := {"id": 990001, "kind": "plot", "where": "world", "x": at.x + 55.0, "y": at.y, "growth": 1.0, "crop": "wheat", "items": []}
	buildings.records.append(plot)
	player.inventory.add(hoe)
	player.inventory.add(Item.create("wheat_seeds", 1))
	var wheat := player.inventory.count_of("wheat")
	t.equal(player.use_item(hoe), "", "using the hoe harvests and replants the ripe plot")
	t.check(player.inventory.count_of("wheat") > wheat and plot["crop"] == "wheat" and plot["growth"] == 0.0, "the crop is harvested and replanted")
	t.check(hoe in player.inventory.items, "the hoe remains in the bag")
	plot["crop"] = "pumpkin"
	plot["growth"] = 1.0
	buildings.dry_plots(19)
	t.check(plot["crop"] == "pumpkin" and plot.has("harvest_until"), "a ripe pumpkin survives the first winter morning")
	buildings.dry_plots(20)
	t.equal(plot["crop"], "", "the grace period ends the following morning")

	var pen := {"x": at.x, "y": at.y, "items": [], "animals": []}
	var first := Livestock.new().setup("cow", {}, pen)
	var second := Livestock.new().setup("cow", {}, pen)
	first.position = at + Vector2(150, 50)
	second.position = first.position + Vector2(60, 0)
	main.add_child(first)
	main.add_child(second)
	t.check(first.can_breed() and first._nearby_partner() == second, "eligible adult mates can get an overhead indicator")
	second.state["bred"] = 100.0
	t.check(first._nearby_partner() == null, "breeding cooldown removes eligibility")

	buildings.records.append({"id": 990002, "kind": "palisade", "where": "world", "x": at.x + 200.0, "y": at.y, "items": []})
	var raids: Raids = main.get_node("Raids")
	raids._choose_target(at, Vector2.RIGHT)
	t.equal(raids.target_name, "East palisade", "the raid warning names a relevant defensive position")
	t.equal(raids.target_position, at + Vector2(200, 0), "the raid marker points to the selected structure")
	t.close_game()
