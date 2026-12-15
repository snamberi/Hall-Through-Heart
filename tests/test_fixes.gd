extends RefCounted
## Bugs players hit, kept fixed: points planned for several attributes all
## land, only potions fit slots 8 and 9, deserts stay flat, the
## places of the world stand apart from one another, and the click that
## sets something down never breaks it again.


func test_planned_points_all_land(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var menu: CharacterMenu = main.get_node("Menus").get_menu("attributes")
	var attributes := player.attributes
	attributes.unspent = 4
	var ids: Array = Attributes.IDS.slice(0, 2)
	var before: Array = ids.map(func(id: String) -> int: return int(attributes.points[id]))
	menu._plan = {ids[0]: 2, ids[1]: 2}
	menu._apply_plan()
	t.equal(int(attributes.points[ids[0]]), int(before[0]) + 2, "the first attribute takes its points")
	t.equal(int(attributes.points[ids[1]]), int(before[1]) + 2, "and so does the second")
	t.equal(attributes.unspent, 0, "nothing is left over")


func test_only_potions_fit_slots_8_and_9(t: TestContext) -> void:
	for id: String in ["health_potion", "mana_potion", "stamina_tonic", "might_elixir", "aloe_salve", "bandage"]:
		t.check(Hotbar.is_supply(id), "%s goes in slot 8 or 9" % id)
	for id: String in ["crafting_table", "torch", "wooden_wall", "worn_hatchet", "sword", "leather_cap", "horse_whistle",
			"rowboat", "gate_key_e", "bedroll", "orb_of_awakening", "taming_treat", "pumpkin_bread"]:
		if ItemDB.ITEMS.has(id):
			t.check(not Hotbar.is_supply(id), "%s does not go in slot 8 or 9" % id)
	for id: String in ItemDB.ITEMS:
		var item := Item.create(id)
		if item.is_equipment() or item.is_tool() or item.is_placeable():
			t.check(not Hotbar.is_supply(id) and not Hotbar.is_food(id), "%s stays off slots 8 to 0" % id)


func test_hotbar_refuses_gear_and_lets_go_of_old_saves(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var hotbar := player.hotbar
	var sword := Item.create("sword")
	var torch := Item.create("torch")
	var potion := Item.create("health_potion")
	var bread := Item.create("pumpkin_bread")
	for item: Item in [sword, torch, potion, bread]:
		player.inventory.add(item)
	for index: int in [7, 8, Hotbar.FOOD_SLOT]:
		t.check(hotbar.assign(index, sword) != "", "a sword does not go in slot %d" % ((index + 1) % 10))
		t.check(hotbar.assign(index, torch) != "", "a torch does not go in slot %d" % ((index + 1) % 10))
		t.check(hotbar.id_in(index) != "sword" and hotbar.id_in(index) != "torch", "slot %d holds neither" % ((index + 1) % 10))
	t.equal(hotbar.assign(7, potion), "", "a potion goes in slot 8")
	t.equal(hotbar.assign(Hotbar.FOOD_SLOT, bread), "", "bread goes in slot 0")
	# A save from before the fix with a torch and a sword on the bar.
	hotbar.load_data({"items": ["torch", "sword", "pumpkin_bread"], "quick": ""})
	t.equal(hotbar.id_in(7), "", "the saved torch is let go")
	t.equal(hotbar.id_in(8), "", "the saved sword is let go")
	t.equal(hotbar.id_in(Hotbar.FOOD_SLOT), "pumpkin_bread", "the saved food stays")
	t.check(player.inventory.count_of("torch") > 0, "the torch is still in the bag")
	# The old five-slot bar sorts each thing into the slot for its kind.
	hotbar.load_data({"slots": ["torch", "pumpkin_bread", "health_potion", "wooden_wall"]})
	t.equal(hotbar.id_in(7), "health_potion", "the potion lands in slot 8")
	t.equal(hotbar.id_in(8), "", "nothing else lands in slot 9")
	t.equal(hotbar.id_in(Hotbar.FOOD_SLOT), "pumpkin_bread", "the food lands in slot 0")
	# Something that slipped in another way is refused when used.
	hotbar.slots[1] = "torch"
	t.check(hotbar.activate(8) != "", "a stray torch in slot 9 is not used")
	t.equal(hotbar.id_in(8), "", "and is let go")
	for item: Item in [sword, torch, potion, bread]:
		player.inventory.take(item.id, 1)


func test_setting_down_the_last_one_keeps_it(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var builder: Builder = main.get_tree().get_first_node_in_group("builder")
	if player.inventory.count_of("torch") > 0:
		player.inventory.take("torch", player.inventory.count_of("torch"))
	var torch := Item.create("torch")
	player.inventory.add(torch)
	builder.begin(torch)
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	builder._unhandled_input(click)
	t.check(player._click_spent, "the click that sets it down is the builder's, so the hatchet does not take it back up")
	t.check(player._click_free(), "once the button is let go, clicks are the player's again")
	var another := Item.create("torch")
	player.inventory.add(another)
	builder.begin(another)
	var cancel := InputEventMouseButton.new()
	cancel.button_index = MOUSE_BUTTON_RIGHT
	cancel.pressed = true
	builder._unhandled_input(cancel)
	t.check(not builder.is_active() and player._click_spent, "a right-click puts it away without also parrying")
	player._click_free()
	t.close_game()


func test_flat_ground_stays_flat(t: TestContext) -> void:
	t.check(not TerrainTiles.Type.SAND in WorldGenerator.RAISABLE, "desert sand never stands in banks, only slopes")
	t.check(TerrainTiles.Type.DARK_GRASS in WorldGenerator.RAISABLE, "grassland can still hold a crag")


func test_places_stand_apart(t: TestContext) -> void:
	var main := await t.game()
	var structures: Structures = main.get_node("Structures")
	var holding: Array[Vector2i] = []
	for y in range(-10, 11):
		for x in range(-10, 11):
			var chunk := Vector2i(x, y)
			var site := structures.site_for(chunk)
			if not site.is_empty() and site["key"].contains(":"):
				holding.append(chunk)
	var crowded := 0
	for a in holding:
		for b in holding:
			if a != b and maxi(absi(a.x - b.x), absi(a.y - b.y)) <= 1:
				crowded += 1
	t.equal(crowded, 0, "no two places in neighbouring chunks")
	@warning_ignore("integer_division")
	t.check(holding.size() > 4 and holding.size() < 441 / 8, "places are rare but still found (%d in 441 chunks)" % holding.size())


func test_a_character_can_be_made_for_servers(t: TestContext) -> void:
	var menu: Node = load("res://scenes/menu.tscn").instantiate()
	t.tree.root.add_child(menu)
	await t.frames(2)
	var before := SaveGame.list_slots().size()
	menu.create_for_server("servers")
	t.check(menu._pages["new"].visible, "New character opens the creator")
	t.equal(menu._next_button.text if menu._step == "world" else "Create Character  >", "Create Character  >", "which makes a character, not a world")
	menu._name_field.text = "Server Hero"
	menu._create()
	await t.frames(2)
	var made: Array = SaveGame.list_slots().filter(func(s: Dictionary) -> bool: return (s["meta"] as Dictionary).get("server_character", false))
	t.equal(SaveGame.list_slots().size(), before + 1, "a character is made")
	t.check(not made.is_empty(), "marked as made for servers")
	t.check(menu._pages["servers"].visible, "and you are back on the servers page")
	var servers: ServersPage = menu._pages["servers"]
	t.equal((servers._chosen() as Dictionary).get("id", ""), (made[0] as Dictionary)["id"] if not made.is_empty() else "?", "with it chosen to play as")
	for slot: Dictionary in made:
		SaveGame.delete_slot(slot["id"])
	menu.queue_free()


func test_a_built_waygate_joins_the_waystones(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var buildings: Buildings = main.get_node("Buildings")
	var stones: Waystones = main.get_node("Waystones")
	t.check(RecipeDB.all().any(func(r: Dictionary) -> bool: return r.get("item", "") == "waygate"), "a waygate can be crafted")
	buildings.place("waygate", player.global_position + Vector2(80, 0), "waygate")
	var record: Dictionary = buildings.records.back()
	var key := "gate:%d" % int(record["id"])
	t.check(stones.known.has(key), "it is a stone you can travel to at once")
	t.equal(str(stones.known[key]["name"]), "Your Waygate", "named for you")
	t.equal(buildings.take_down(record), "", "it can be taken down")
	t.check(not stones.known.has(key), "and then it is no longer on the list")


func test_a_floor_can_be_laid_outdoors(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var buildings: Buildings = main.get_node("Buildings")
	var world: World = main.get_node("World")
	var at := player.global_position + Vector2(80, 0)
	var cell := world.world_to_cell(at)
	t.check(buildings.placement_problem("floor", at) != "Floors go inside a house", "floors are no longer kept indoors")
	buildings.place("floor", at, "floor_plank")
	var record: Dictionary = buildings.records.back()
	t.equal(str(record["kind"]), "ground", "outdoors a floor is laid ground, not a room")
	t.equal(str(record["item"]), "floor_plank", "and keeps the floor it came from")
	t.equal(world.generator.tile_type_at(cell), TerrainTiles.Type.PLANK, "the land there turns to planks")
	t.equal(buildings.take_down(record), "", "it can be taken up again")
	t.check(not buildings.records.has(record), "and is gone")
	t.check(player.inventory.count_of("floor_plank") > 0, "handing the floor back")


func test_quality_of_life_extras(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	# Craft again remembers the last recipe made.
	var recipe := RecipeDB.find("bandage")
	if not recipe.is_empty():
		for item_id: String in recipe["inputs"]:
			player.inventory.add(Item.create(item_id, int(recipe["inputs"][item_id]) * 2))
		t.equal(Crafting.craft(player, recipe), "", "a bandage can be made")
		t.equal(Crafting.last_recipe, "bandage", "and is remembered for craft-again")
	# Travel between your own waygates costs nothing.
	var stones: Waystones = main.get_node("Waystones")
	stones.known["gate:900"] = {"name": "A", "cell": [5, 5]}
	stones.known["gate:901"] = {"name": "B", "cell": [400, 400]}
	stones.current = "gate:900"
	t.equal(stones.fee("gate:901"), 0, "waygate to waygate is free")
	stones.current = "sanctuary"
	t.check(stones.fee("gate:901") > 0, "from a waystone it still costs")
	# The tooltip says what a merchant pays.
	t.check(ItemText.describe(Item.create("oak_wood", 5), player).contains("Sells for"), "tooltips show the sell price")
	# Auto-run stops when struck.
	player.auto_running = true
	player.take_damage(1.0, player.global_position + Vector2(20, 0))
	t.check(not player.auto_running, "a blow stops auto-run")


func test_eight_directions_and_walls(t: TestContext) -> void:
	# Every way it goes, a character is seen from the front, mirrored.
	for heading: Vector2 in [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(1, -1), Vector2(0, -1), Vector2(-1, -1), Vector2(-1, 0), Vector2(-1, 1)]:
		t.equal(PlayerAnimator.view_of(heading * 100.0), "front", "heading %s is seen from the front" % heading)
	var frames := SheetAnimations.build(PlayerAnimator.SHEET, PlayerAnimator.FRAME_SIZE, PlayerAnimator.ROWS)
	for name in ["walk_fq", "walk_bq", "attack_side", "shoot_back", "cast_bq", "thrust_fq"]:
		t.check(frames.has_animation(name), "the sheet has %s" % name)
	var main := await t.game()
	var spawner = main.get_node("Enemies")
	var bat: Enemy = spawner.spawn_at(main.get_node("Player").global_position + Vector2(200, 0), 1, Enemy.Rank.NORMAL, "carrion_bat")
	await main.get_tree().physics_frame
	t.check(EnemyDB.ENEMIES["carrion_bat"].get("flying", false), "the bat flies")
	t.check(bat.collision_mask & TerrainTiles.WALL_COLLISION != 0, "a flying monster is stopped by walls")


func test_peoples_villages_and_goblins(t: TestContext) -> void:
	var main := await t.game()
	var world: World = main.get_node("World")
	var gen := world.generator
	var kinds := {}
	var castles := 0
	var total := 0
	for ry in range(-9, 10):
		for rx in range(-9, 10):
			var c: Variant = gen.village_center(Vector2i(rx, ry))
			if c == null:
				continue
			total += 1
			kinds[gen.village_culture(c)] = true
			castles += 1 if gen.has_castle(c) else 0
			t.check(gen.village_name(c) != "", "every village has a name")
	t.check(kinds.has("human") and kinds.has("elf") and kinds.has("dwarf"), "humans, elves and dwarves all build villages")
	@warning_ignore("integer_division")
	t.check(castles > 0 and castles < total / 3, "a few villages have castles (%d of %d)" % [castles, total])
	t.equal(gen.village_culture(gen.first_village()), "human", "the first village is human")
	var house := Prop.create_building(Prop.People.ELF, 3, Vector2.ZERO)
	t.check(house.is_house(), "a new house counts as a house")
	house.free()
	var keepers: Array = VillagerLife.KEEPERS["elf"]
	t.equal(VillagerLife.make(Vector2i(5, 5), 0, 1, "elf")["job"], keepers[0], "an elf village is kept by bladewardens")
	t.equal(VillagerLife.make(Vector2i(5, 5), 2, 1, "dwarf")["job"], "thane", "a dwarf village is led by its thane")
	# Camp goblins leave you be until one is struck; then the camp fights.
	var spawner = main.get_node("Enemies")
	var player: Player = main.get_node("Player")
	var a: Enemy = spawner.spawn_at(player.global_position + Vector2(80, 0), 1, Enemy.Rank.NORMAL, "goblin")
	var b: Enemy = spawner.spawn_at(player.global_position + Vector2(-80, 0), 1, Enemy.Rank.NORMAL, "goblin")
	a.camp = "camp:test"
	b.camp = "camp:test"
	await main.get_tree().physics_frame
	t.check(a.is_wild() and not a.angered, "a camp goblin starts at peace")
	a.take_damage(1.0, player.global_position)
	for i in 3:
		await main.get_tree().physics_frame
	t.check(a.angered and b.angered, "strike one goblin and the camp takes up arms")
	t.check(not EnemyDB.ENEMIES["goblin_raider"].has("wild"), "raiders attack on sight")
	t.check(main.get_node_or_null("GoblinCamps") != null, "goblin camps are built")


func test_the_telling(t: TestContext) -> void:
	var lore := preload("res://scripts/progression/lore.gd")
	for id: String in EnemyDB.ENEMIES:
		t.check(Codex.LORE.has(id), "%s has lore" % id)
		t.check(lore.family_of(id) != "", "%s belongs to a family" % id)
	for kind: String in Structures.SITE_NAMES:
		t.check(lore.PLACES.has(kind), "%s has a story" % kind)
	t.equal(lore.open_chapters({}).size(), 1, "the first chapter is open from the start")
	t.equal(lore.open_chapters({"villages": 1, "talks": 10, "kills": 50}).size(), 4, "chapters open with deeds")


func test_bonds_connect_the_systems(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var bonds: Node = main.get_node("Bonds")
	player.buffs.add("well_rested", "Well Rested", 600.0, {"xp_gain": {"flat": 0.1}})
	player.buffs.add("food_meal", "Stew", 600.0, {"max_health": {"flat": 10.0}}, null, "meal")
	var before := player.stats.get_stat("health_regen")
	bonds._check()
	t.check(player.buffs.has("bond_hearth"), "a meal and a night's rest wake Hearth and Home")
	t.check(player.stats.get_stat("health_regen") > before, "the bond adds to the stats")
	var names := {"bond_hearth": "Hearth and Home"}
	var sources: Array = player.stats.sources_of("health_regen", names)
	t.check(sources.any(func(s: Array) -> bool: return str(s[0]).contains("Hearth")), "the ledger names the bond as a source")
	player.buffs.remove("well_rested")
	bonds._check()
	t.check(not player.buffs.has("bond_hearth"), "the bond goes when its reason does")
	for k in 3:
		bonds.note_kill()
	bonds._check()
	t.check(player.buffs.has("bond_momentum"), "three quick kills give Momentum")
	t.check(player.buffs.has("bond_telling"), "the opened chapters of the Telling give a bond")


func test_back_views_and_pixel_numbers(t: TestContext) -> void:
	# Monsters are seen from the front only now, drawn at their own size.
	var husk: Texture2D = load("res://assets/sprites/husk_sheet.png")
	t.check(husk.get_height() >= 6 * 96, "the husk's sheet has its rows")
	var frames := SheetAnimations.build(husk, 96, EnemyAnimator.ROWS)
	t.check(frames.has_animation("walk"), "monsters walk")
	t.check(Enemy.DRAWN_SIZES.DRAWN.has("husk"), "the husk is drawn at its own size")
	var main := await t.game()
	var before := main.get_child_count()
	DamageNumber.spawn(main, Vector2(100, 100), 42.0, Color.WHITE, true)
	t.check(main.get_child_count() == before + 1 or not GameSettings.damage_numbers, "a hit shows a pixel number")


func test_professions_main_and_side(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var trades: Node = player.trades
	t.check(trades != null, "the player follows professions")
	t.equal(trades.LIST.size(), 12, "twelve professions to choose from")
	t.check(not trades.choose("miner", ["miner", "cook"] as Array[String]), "the main can't also be a side")
	t.check(trades.choose("miner", ["guard", "merchant"] as Array[String]), "one main and two sides")
	t.equal(trades.max_level("miner"), 75, "the main goes to 75")
	t.equal(trades.max_level("guard"), 50, "a side goes to 50")
	t.equal(trades.level("cook"), 0, "a profession not taken has no level")
	var speed_before := player.professions.speed_multiplier("mining")
	for i in 20:
		player.professions.add_xp("mining", 100000.0)
	t.equal(trades.level("miner"), 75, "mining levels the Miner, to the main's cap")
	t.equal(trades.perks_of("miner").size(), 7, "and teaches it all seven perks")
	t.check(trades.has_power("gem_eye") and trades.has_power("stoneskin"), "the perks past 30 bring their powers")
	t.check(player.professions.speed_multiplier("mining") > speed_before + 0.3, "a Miner mines faster")
	for i in 5:
		trades._on_kill({"id": "husk", "xp": 100000})
	t.equal(trades.level("guard"), 50, "putting monsters down levels the Guard, to the side cap")
	trades.new_orders(77)
	t.equal(trades.orders.size(), 3, "a work order a day from each profession")
	var order: Dictionary = trades.orders[0]
	var given := Item.create(order["item"], int(order["count"])) if order["item"] != "gold" else null
	if given:
		player.inventory.add(given)
	else:
		player.inventory.add_gold(int(order["count"]))
	t.check(trades.fill(0) and trades.orders[0]["done"], "an order is handed in")
	t.check(player.stats.sources_of("armor").any(func(s: Array) -> bool: return s[0] == "Professions"), "a Guard is tougher, and the ledger says why")
	var item := Item.create("iron_ingot")
	var plain: int = maxi(roundi(item.value() * float(player.trade.tier_info()["share"])), 1)
	trades.practice("merchant", 100000.0)
	t.check(player.trade.sell_price(item) >= plain, "a Merchant sells dearer")


func test_interface_style(t: TestContext) -> void:
	for file: String in ["panel", "button", "button_primary", "button_danger", "slot", "card", "inset", "tooltip", "stud", "vine", "plaque_cap", "plaque_mid", "crest", "ribbon"]:
		t.check(UITheme.art(file) != null, "the %s art is drawn" % file)
	t.check(not DirAccess.dir_exists_absolute("res://assets/ui/themes"), "there is one interface style, with no others left over")
	t.check(UITheme.TEXT.get_luminance() > 0.6, "the dark wooden pages take light ink")
	t.check(UITheme.ON_WORLD.get_luminance() > 0.6, "text over the world stays light")
	var window := PanelContainer.new()
	UITheme.dress(window, "Paused")
	t.check(window.has_meta("ui_dressed") and window.get_meta("ui_title") == "Paused", "a window can wear the plaque with its title")
	window.free()


func test_player_keeps_what_other_scripts_ask_of_it(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	# The animator asks whether a line is out; the class menu and the menu
	# badge count second class points; summons read second class ranks.
	t.check(not player.is_fishing(), "standing about, no line is out")
	t.check(player.has_method("second_points_free") and player.has_method("learn_second_node"), "the second class tree can be read and learned")
	t.check(player.second_ranks is Dictionary, "second class ranks are kept")
	t.check(player.has_method("refresh_nameplate") and player.get_node_or_null("Titleplate") != null, "the worn title has its place over the head")
	t.close_game()


func test_one_shot_animations_never_loop(t: TestContext) -> void:
	# The body's frames are shared by the player and every figure in the
	# menus; a menu that marked "attack" as looping made swings endless.
	var frames := BodyFit.body(Appearance.DEFAULT)
	var preview := LookPreview.new()
	t.tree.root.add_child(preview)
	preview.play("attack")
	preview.play("hurt")
	for row: Dictionary in PlayerAnimator.ROWS:
		var animation: String = row["name"]
		t.equal(frames.get_animation_loop(animation), bool(row["loop"]), "%s loops only if it should" % animation)
	preview.queue_free()


func test_fishing_line_is_tied_to_the_rod_tip(t: TestContext) -> void:
	var tips: Dictionary = PlayerAnimator.ROD_TIPS.TIPS
	var image := (load("res://assets/sprites/weapons/rod.png") as Texture2D).get_image()
	var frames := BodyFit.frames("weapons/rod")
	for row: Dictionary in PlayerAnimator.ROWS:
		var animation: String = row["name"]
		t.check(tips.has(animation), "the rod's tip is known in %s" % animation)
		if not tips.has(animation):
			continue
		t.equal(tips[animation].size(), int(row["frames"]), "a tip for each frame of %s" % animation)
		for k: int in mini(tips[animation].size(), frames.get_frame_count(animation)):
			var region := (frames.get_frame_texture(animation, k) as AtlasTexture).region
			var at: Vector2i = Vector2i(region.position) + tips[animation][k]
			t.check(image.get_pixelv(at).a > 0.0, "the line starts on the rod in %s frame %d" % [animation, k])
