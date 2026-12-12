extends RefCounted
## Combat feel: weighted hit-stop, kill pops, the hit streak and boss stagger.


func test_combo_streak_and_bonus(t: TestContext) -> void:
	t.equal(ComboMeter.bonus(9), 0.0, "no bonus under 10 hits")
	t.equal(ComboMeter.bonus(25), 0.02, "2% at 25 hits")
	t.equal(ComboMeter.bonus(400), ComboMeter.BONUS_MAX, "capped")
	t.check(ComboMeter.tier_colour(55) != ComboMeter.tier_colour(5), "the number changes colour at milestones")
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var meter: ComboMeter = main.get_node("ComboMeter")
	var before := player.stats.get_stat("physical_damage")
	for i in 12:
		player.struck.emit(null, 5.0)
	t.equal(meter.hits, 12, "every landed blow counts")
	t.check(player.stats.get_stat("physical_damage") > before, "10+ hits give a little more damage")
	meter._process(ComboMeter.WINDOW + 0.1)
	t.equal(meter.hits, 0, "the streak lapses")
	t.check(is_equal_approx(player.stats.get_stat("physical_damage"), before), "and its bonus goes with it")


func test_boss_stagger_breaks(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var spawner: EnemySpawner = main.get_node("Enemies")
	var boss := spawner.spawn_at(player.global_position + Vector2(120, 0), 20, Enemy.Rank.BOSS, "husk")
	await main.get_tree().process_frame
	boss.health.set_max_health(1000000.0)
	boss.health.heal_full()
	# Isolate the stagger meter from random shields and evasion.
	boss.modifiers.clear()
	boss.shield = 0.0
	var hits := 0
	while boss.broken_left <= 0.0 and hits < 60:
		boss.take_damage(10.0, Vector2.ZERO, true, "greatswords")
		hits += 1
	t.check(boss.broken_left > 0.0, "a boss breaks under enough blows (%d)" % hits)
	t.equal(boss.state, Enemy.State.STAGGER, "and stands staggered")
	var before := boss.health.current
	boss.take_damage(100.0, Vector2.ZERO, false, "swords")
	t.check(before - boss.health.current > 100.0, "broken, it takes more damage")
	t.check(boss.stagger_need > 100.0, "the next break needs more")
	var normal := spawner.spawn_at(player.global_position + Vector2(-120, 0), 5, Enemy.Rank.NORMAL, "husk")
	await main.get_tree().process_frame
	normal.take_damage(1.0, Vector2.ZERO, true, "greatswords")
	t.equal(normal.stagger_meter, 0.0, "common foes have no stagger meter")
	# (Gone again, so they do not fight on into the next test.)
	boss.queue_free()
	normal.queue_free()
	await main.get_tree().process_frame


func test_feel_effects(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	FeelFX.kill_pop(player.global_position, "boss", Vector2.RIGHT)
	FeelFX.glint(player.global_position)
	t.equal(FeelFX.instance._pops.size(), 1, "a kill pop is drawn")
	t.equal(FeelFX.instance._glints.size(), 1, "a wind-up glint is drawn")
	t.check(Player.WEAPON_WEIGHT["greatswords"] > Player.WEAPON_WEIGHT["daggers"], "heavy weapons land heavier")
	player.health.heal_full()
	Engine.time_scale = 1.0
	player.shake_camera_toward(Vector2.RIGHT, 3.0)
	player.hit_stop(0.05, true)
	t.check(Engine.time_scale < 1.0, "a hit-stop slows the world for a blink")
	await main.get_tree().create_timer(0.3, true, false, true).timeout
	t.equal(Engine.time_scale, 1.0, "and lets it go")


func test_level_up_beam(t: TestContext) -> void:
	var main := await t.game()
	var fx := FeelFX.instance
	fx._beams.clear()
	fx.level_up()
	t.equal(fx._beams.size(), 1, "a level up strikes a beam of light")
	t.check(is_instance_valid(fx._beam_light), "and the beam lights the ground round it")
	fx.level_up()
	t.equal(fx._beams.size(), 1, "two levels at once share one beam")
	for i in 8:
		fx._process(FeelFX.BEAM_SECONDS / 7.0)
		fx.queue_redraw()
		await main.get_tree().process_frame
	t.equal(fx._beams.size(), 0, "and it is gone once it has drawn back up")
