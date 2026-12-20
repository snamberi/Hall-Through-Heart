extends RefCounted
## The eight small comforts: map search, the grave on the minimap and
## compass, the next torch, waystone favourites, the saved tick, resting in
## bed until dusk or dawn, the hunger hover and the sleep warning.


func test_grave_countdown(t: TestContext) -> void:
	var main := await t.game()
	var grave: DeathGrave = main.get_node("DeathGrave")
	grave.load_data({"x": 100.0, "y": 50.0, "xp": 40, "left": 125.0})
	var now := DeathGrave.current()
	t.check(not now.is_empty(), "the grave is known to the minimap and compass")
	t.equal(now[0], Vector2(100, 50), "where it stands")
	t.equal(DeathGrave.countdown(125.0), "2:05", "minutes and seconds left")
	grave.load_data({})
	grave._grave = []
	t.check(DeathGrave.current().is_empty(), "no grave, nothing to show")


func test_clock_skips(t: TestContext) -> void:
	var main := await t.game()
	var day_night: DayNight = main.get_node("DayNight")
	day_night.time = 0.5
	var day := day_night.day
	day_night.skip_to(DayNight.NIGHT_START)
	t.equal(day_night.day, day, "resting until dusk keeps the day")
	t.check(day_night.is_night_outside(), "and it is night")
	day_night.skip_to(DayNight.WAKE_TIME)
	t.equal(day_night.day, day + 1, "sleeping to dawn starts a new day")
	t.check(not day_night.is_night_outside(), "and it is morning")


func test_next_torch_lights(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var day_night: DayNight = main.get_node("DayNight")
	day_night.time = 0.95
	player.inventory.take("torch", player.inventory.count_of("torch"))
	player.inventory.add(Item.create("torch", 2), false)
	day_night.torch_left = 0.05
	day_night._burn_torch(0.1)
	t.check(day_night.torch_left > 0.0, "a burnt-out torch is followed by the next at night")
	t.equal(player.inventory.count_of("torch"), 1, "one torch is taken from the bag")


func test_waystone_favourites(t: TestContext) -> void:
	var main := await t.game()
	var stones: Waystones = main.get_node("Waystones")
	stones.known["a"] = {"name": "Far Stone", "cell": [400, 0]}
	stones.known["b"] = {"name": "Near Stone", "cell": [10, 0]}
	stones.toggle_favourite("a")
	stones._note_recent("b")
	var copy := stones.save_data()
	stones.load_data(copy)
	t.check(stones.favourites.has("a"), "a starred stone stays starred")
	t.equal(stones.recent[0], "b", "the stone used last is remembered")
	var menus := main.get_node("Menus")
	menus.open("waystones")
	await t.frames(2)
	var menu: WaystoneMenu = menus.get_menu("waystones")
	var names: Array = []
	for label: Node in menu._list.find_children("*", "Label", true, false):
		names.append((label as Label).text)
	t.check(names.find("Far Stone") >= 0 and names.find("Far Stone") < names.find("Near Stone"), "the starred stone comes first, however far")
	menus.close()


func test_saved_tick(t: TestContext) -> void:
	var main := await t.game()
	var tick: CanvasLayer = main.get_node("SaveTick")
	SaveGame.saved.emit()
	t.equal(tick._mark.modulate.a, 1.0, "a save shows the tick")


func test_bed_and_sleep_warning(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var buildings: Buildings = main.get_node("Buildings")
	var day_night: DayNight = main.get_node("DayNight")
	var menus := main.get_node("Menus")
	player.leveling.level = 100
	buildings.place("bed", player.global_position + Vector2(50, 40), "bed")
	var bed: Dictionary = buildings.records.back()
	day_night.time = 0.5
	buildings._use(player, bed)
	t.equal(menus.open_id(), "bed", "by day the bed offers to rest until dusk or dawn")
	var rest: BedMenu = menus.get_menu("bed")
	var day := day_night.day
	rest._dusk.pressed.emit()
	t.check(day_night.is_night_outside() and day_night.day == day, "resting until dusk")
	# A monster near keeps you up, and is outlined.
	var husk := (main.get_node("Enemies") as EnemySpawner).spawn_at(player.global_position + Vector2(120, 0), 1, Enemy.Rank.NORMAL, "husk")
	await t.frames(1)
	var before := day_night.time
	buildings._use(player, bed)
	t.equal(day_night.time, before, "no sleep with a monster near")
	t.equal(int(husk._look.get_shader_parameter("pattern")), 2, "the monster is outlined")
	t.check(player.sleep_rough().contains("outlined in red"), "the bedroll says which monster")
	husk.queue_free()
	await t.frames(1)
	menus.close()


func test_hunger_hover(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	player.hunger.fullness = 0.1
	var lines := BuffBar.hunger_lines(player)
	t.check(lines.size() >= 3 and lines[0].begins_with("Fullness: 10"), "how full you are (%s)" % ", ".join(lines))
	t.check(lines[lines.size() - 1].begins_with("Slot 0"), "and the food in slot 0")


func test_map_search_finds_a_pin(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var menus := main.get_node("Menus")
	MapMenu.pins = [{"tile": [30, 12], "name": "Zyxq seam", "style": 0, "tracked": false}]
	menus.open("map")
	await t.frames(2)
	var map: MapMenu = menus.get_menu("map")
	await map._run_search("zyxq")
	t.equal(map._picked.get("name", ""), "Zyxq seam", "the search finds the pin by name")
	t.equal(map._picked.get("tile"), Vector2i(30, 12), "and selects it")
	MapMenu.pins = []
	menus.close()
	t.check(player != null, "the game is still running")
