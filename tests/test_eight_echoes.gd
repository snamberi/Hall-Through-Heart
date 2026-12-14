extends RefCounted
## The Eight Echoes (level 1175): stronger echoes of the eight great bosses,
## each rising in its own land and leaving its key; all eight open the
## Heart's chamber.


func test_the_eight_are_the_blade_bosses_each_with_a_land_and_a_key(t: TestContext) -> void:
	t.equal(EightEchoes.ECHOES.size(), 8, "eight echoes")
	t.equal(Unlocks.level_of("eight_echoes"), 1175, "they open at 1175")
	for id: String in EightEchoes.ECHOES:
		t.check(BossDB.PIECES.has(id) and id != "sword_keeper", "%s left a piece of the Ninefold Blade" % id)
		t.check(not (BossDB.BOSSES[id]["tiles"] as Array).is_empty(), "%s has a land to rise in" % id)
		var key: String = EightEchoes.KEYS.get(id, "")
		t.check(ItemDB.ITEMS.has(key), "%s leaves a key" % id)
		t.equal(str(ItemDB.ITEMS.get(key, {}).get("echo_key", "")), id, "the key knows whose it is")
		t.check(ItemIcons.has(key), "%s has its own picture" % key)
		t.check(EightEchoes.echo_name(id).begins_with("Echo of "), "it has an echo's name (%s)" % EightEchoes.echo_name(id))
		var hoard := EightEchoes.hoard(id, 1175)
		t.check(hoard.any(func(item: Item) -> bool: return item.id == key), "%s's echo leaves its key" % id)
	t.equal(EightEchoes.echo_name("hollow_king"), "Echo of the Hollow King", "names read well")
	t.equal(QuestBookDB.find("main_echoes").get("level", 0), 1175, "the story step opens with them")


func test_keys_are_counted_kept_and_open_the_way(t: TestContext) -> void:
	var echoes := EightEchoes.new()
	t.check(not echoes.all_keys(), "no keys at first")
	for id: String in EightEchoes.ECHOES.slice(0, 7):
		echoes.keys[id] = true
	t.equal(echoes.key_count(), 7, "seven keys")
	t.check(not echoes.all_keys(), "seven are not enough")
	t.equal(echoes.waiting_in(TerrainTiles.Type.VOIDSCAR), "unblinking_eye", "the last echo still waits in its land")
	echoes.keys["unblinking_eye"] = true
	t.check(echoes.all_keys(), "all eight open the chamber")
	t.equal(echoes.waiting_in(TerrainTiles.Type.VOIDSCAR), "", "and no echo waits once its key is won")
	var saved := echoes.save_data()
	var again := EightEchoes.new()
	again.load_data(saved)
	t.check(again.all_keys(), "keys survive a save")
	echoes.free()
	again.free()


func test_an_echo_is_its_boss_made_stronger(t: TestContext) -> void:
	var main := await t.game()
	var echoes: EightEchoes = main.get_node("EightEchoes")
	var player: Player = main.get_node("Player")
	var spawner: EnemySpawner = main.get_node("Enemies")
	player.indoors = false
	var echo := echoes.rise("cinderlord")
	await t.frames(1)
	t.check(is_instance_valid(echo), "the echo rises")
	t.check(echo.echo and echo.boss_id == "cinderlord", "an echo of the Cinderlord")
	t.equal(echo.display_name, "Echo of the Cinderlord", "under its echo's name")
	t.equal(echo.brain.phase, 2, "it starts with its second phase's moves")
	t.check(not echo.brain.can_revive(), "and has no second life")
	var plain: Enemy = spawner.enemy_scene.instantiate()
	plain.boss_id = "cinderlord"
	plain.configure(echo.level, Enemy.Rank.BOSS, "ember_wisp")
	spawner.add_child(plain)
	await t.frames(1)
	t.check(echo.health.max_health > plain.health.max_health * 1.5, "it has far more health than the boss itself")
	plain.queue_free()
	echo.health.current = 0.0
	echo.health.died.emit()
	await t.frames(1)
	t.check(echoes.keys.has("cinderlord"), "beaten, its key is won")
	t.equal(echoes.key_count(), 1, "one of eight")
	t.close_game()
