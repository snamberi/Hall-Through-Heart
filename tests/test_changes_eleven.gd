extends RefCounted
## Eleven changes: Unbound as a burst, lock-on, one rest system, weather
## outlooks, Heartdeep records, meal quality, test states and the next
## unlocks on the level tag.


func test_unbound_burst(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var ego := player.ego
	ego.load_data({"value": Ego.MAX})
	t.check(ego.unbound_left > 0.0, "a full bar lights the Unbound burst")
	t.equal(ego.tier(), "Unbound", "and it is Unbound")
	ego.unbound_left = 0.01
	ego._process(0.05)
	t.equal(ego.value, Ego.UNBOUND_FALL, "when it runs out Ego falls back")
	t.equal(ego.tier(), "Bold", "to Bold")
	t.equal(ego.unbound_left, 0.0, "and the burst is over")
	ego.load_data({"value": 0.0})


func test_lock_on(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	for node in main.get_tree().get_nodes_in_group("enemies"):
		node.queue_free()
	await t.frames(2)
	var spawner: EnemySpawner = main.get_node("Enemies")
	var plain := spawner.spawn_at(player.global_position + Vector2(80, 0), 5, Enemy.Rank.NORMAL, "husk")
	var elite := spawner.spawn_at(player.global_position + Vector2(-120, 0), 5, Enemy.Rank.ELITE, "husk")
	await t.frames(1)
	t.check(not LockOn.can_lock(plain), "a plain foe cannot be locked")
	t.check(LockOn.can_lock(elite), "an elite can")
	player.lock_on.release()
	player.lock_on.toggle()
	t.equal(player.lock_on.target, elite, "the lock goes to the elite")
	t.check(player.aim_direction().dot(Vector2.LEFT) > 0.95, "and aim points at it")
	player.lock_on.toggle()
	t.check(not player.lock_on.is_locked(), "pressing again lets go")
	plain.queue_free()
	elite.queue_free()
	await t.frames(1)


func test_rest_rules(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	player.buffs.remove("well_rested")
	Rest.well_rested(player, "bed")
	var bed_xp := float(player.buffs.active["well_rested"]["mods"]["xp_gain"]["flat"])
	Rest.well_rested(player, "campfire")
	t.equal(float(player.buffs.active["well_rested"]["mods"]["xp_gain"]["flat"]), bed_xp, "a fire's rest never cuts a bed's short")
	t.check(float(Rest.SPOTS["bed"]["heal"]) > float(Rest.SPOTS["bedroll"]["heal"]) and float(Rest.SPOTS["bedroll"]["heal"]) > float(Rest.SPOTS["campfire"]["heal"]),
		"the bed rests best, then the bedroll, then a fire")
	player.buffs.remove("well_rested")


func test_weather_outlook(t: TestContext) -> void:
	var main := await t.game()
	t.equal(Atmosphere.outlook(7), Atmosphere.outlook(7), "a day's outlook is fixed")
	t.check(Atmosphere.OUTLOOKS.has(Atmosphere.outlook(8)), "and is one of the four")
	var text := Atmosphere.board_text(3)
	t.check(text.contains("Today") and text.contains("Tomorrow"), "the board tells today and tomorrow")
	main.get_node("Menus").open("weather_board")
	await t.frames(1)
	main.get_node("Menus").close()


func test_meal_quality(t: TestContext) -> void:
	await t.game()
	t.equal(Hunger.quality_of(Item.create("beef")), "raw", "raw beef is raw")
	t.equal(Hunger.quality_of(Item.create("hunters_feast")), "feast", "a hunter's feast is a feast")
	t.equal(Hunger.quality_of(Item.create("health_potion")), "", "a potion is not food")
	t.check(float(Hunger.QUALITY["feast"][1]) > float(Hunger.QUALITY["plain"][1]) and float(Hunger.QUALITY["plain"][1]) > float(Hunger.QUALITY["raw"][1]),
		"a feast fills more than a meal, a meal more than raw food")
	t.check(Hunger.quality_text(Item.create("hunters_feast")).contains("Sated"), "a feast's tooltip says it keeps you Sated")


func test_next_unlocks(t: TestContext) -> void:
	await t.game()
	var ahead := Unlocks.next_unlocks(1, 3)
	t.equal(ahead.size(), 3, "three unlocks ahead of level 1")
	t.check(int(ahead[0]["level"]) <= int(ahead[1]["level"]), "nearest first")
	t.check(Unlocks.next_unlocks_text(Leveling.MAX_LEVEL).contains("Everything is open"), "at the top nothing is left")


func test_dev_states(t: TestContext) -> void:
	var main := await t.game()
	var lab: DevLab = main.get_node("DevLab")
	var state := lab.capture_state()
	t.check(state.has("level") and state.has("gear") and state.has("x"), "a state holds level, gear and place")
	t.check(lab.apply_state(state, false, false, true).begins_with("Loaded"), "and loads again")
