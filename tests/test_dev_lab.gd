extends RefCounted
## Dev mode's test panel (F9): its tabs build, and its tools do what they say.


func test_dev_lab_tabs_and_tools(t: TestContext) -> void:
	var main := await t.game()
	var lab: DevLab = main.get_node("DevLab")
	var player: Player = main.get_node("Player")
	t.check(lab != null, "the test panel is in the game")
	lab.open()
	for index in DevLab.TABS.size():
		lab._show_tab(index)
		await t.frames(1)
		t.check(lab._content.get_child_count() > 0, "the %s tab has something on it" % DevLab.TABS[index])
	t.check(DevLab.open_now, "it opens")
	lab._close()
	t.check(not DevLab.open_now and not lab._panel.visible, "and closes")

	var before := main.get_tree().get_nodes_in_group("enemies").size()
	var made := lab.spawn_monsters("husk", 12, 1, 3, true)
	await t.frames(1)
	t.equal(made.size(), 3, "three monsters are spawned")
	t.check(main.get_tree().get_nodes_in_group("enemies").size() >= before + 3, "and are in the world")
	t.check(made[0].dormant and made[0].level == 12 and made[0].rank == Enemy.Rank.ELITE, "frozen, at the level and rank asked")
	t.check(not made[0].dev_animations().is_empty(), "a monster lists its animations")
	t.check(made[0].dev_preview("hurt") > 0.0, "and plays one")
	t.check(player.dev_preview_animation("heavy") > 0.0, "the player plays an animation")
	t.check(player.dev_preview_animation("not_a_row") == 0.0, "and refuses one the sheet lacks")

	lab.reset_meters()
	lab._track_damage(1.0)
	made[1].health.take_damage(25.0)
	t.check(lab._dealt_total >= 25.0, "a watched monster's blows reach the meter")
	t.check(lab.enemy_readout(made[1]).begins_with("Nearest: Husk"), "the readout sizes up a monster")
	lab._clear_spawned()
	await t.frames(2)

	var cast_id := "u_" + str(AbilityDB.UNIVERSAL.keys()[0])
	t.check(player.abilities.dev_cast(cast_id), "any ability casts for free")
	await t.frames(60)

	t.check(lab.find_land(TerrainTiles.Type.DEAD_GRASS) != null, "the land finder finds a common land")
	var summary := DevLab.benchmark_summary(PackedFloat32Array([1.0 / 60.0, 1.0 / 60.0, 1.0 / 20.0]))
	t.check(summary.contains("3 frames") and summary.contains("1 frames slower"), "the benchmark sums its frames")
	t.check(lab.perf_lines().size() >= 4, "the overlay has its lines")
