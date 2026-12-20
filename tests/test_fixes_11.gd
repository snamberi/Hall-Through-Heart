extends RefCounted
## The fixes of December 20 (evening), kept fixed: buffs kept in the save,
## the inn and harmless monsters under the one rest system, Sated ending
## with its mark, and a lower test level taking its points back.


func test_buffs_come_back_after_a_load(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	player.buffs.clear_all()
	player.buffs.add("well_rested", "Well Rested", 500.0, {"xp_gain": {"flat": 0.1}})
	player.buffs.add("hungry", "Hungry", 99999.0, {})
	var saved := player.buffs.save_data()
	player.buffs.clear_all()
	player.buffs.load_data(saved)
	t.check(player.buffs.has("well_rested"), "Well Rested comes back after a load")
	t.check(absf(float(player.buffs.active["well_rested"]["time"]) - 500.0) < 1.0, "with the time it had left")
	t.check(not player.buffs.has("hungry"), "hunger's own marks are left to hunger")
	t.check("buffs" in SaveGame.CARRIED, "and buffs come home from a friend's world")
	player.buffs.clear_all()
	t.close_game()


func test_inn_never_cuts_a_home_rest_short(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	for node in main.get_tree().get_nodes_in_group("enemies"):
		node.queue_free()
	await t.frames(2)
	player.buffs.remove("well_rested")
	Rest.well_rested(player, "bed", 1.0, 1200.0)
	t.equal(Rest.rest_at_inn(player), "", "the inn rests you with no monster near")
	t.check(float(player.buffs.active["well_rested"]["time"]) > 1500.0, "and keeps the longer home rest")
	player.buffs.remove("well_rested")
	t.close_game()


func test_sleeping_bosses_do_not_keep_you_awake(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	for node in main.get_tree().get_nodes_in_group("enemies"):
		node.queue_free()
	await t.frames(2)
	var spawner: EnemySpawner = main.get_node("Enemies")
	var foe := spawner.spawn_at(player.global_position + Vector2(120, 0), 5, Enemy.Rank.NORMAL, "husk")
	await t.frames(1)
	t.equal(player.sleep_blockers().size(), 1, "a monster near keeps you awake")
	foe.dormant = true
	t.equal(player.sleep_blockers().size(), 0, "one asleep behind a sealed door does not")
	foe.queue_free()
	await t.frames(1)
	t.close_game()


func test_sated_ends_with_its_mark(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	player.hunger.eat_meal("feast")
	t.check(player.hunger.sated_left > 0.0 and player.buffs.has("sated"), "a feast keeps you Sated")
	player.buffs.clear_all()
	player.hunger._process(0.1)
	t.equal(player.hunger.sated_left, 0.0, "losing the mark (a death) ends the slower hunger too")
	t.close_game()


func test_lower_test_level_takes_points_back(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var console: DevConsole = main.get_node("DevConsole")
	console.set_level(100)
	var stats_at_100 := player.attributes.unspent
	var talents_at_100 := player.leveling.talent_points
	console.set_level(50)
	t.equal(player.attributes.unspent, stats_at_100 - 50 * Leveling.STAT_POINTS_PER_LEVEL, "going down takes the gap's stat points back")
	t.equal(player.leveling.talent_points, talents_at_100 - 25, "and its talent points")
	console.set_level(1)
	t.close_game()

