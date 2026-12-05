extends RefCounted


func test_elite_attacks_and_boss_phase_recovery(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var spawner: EnemySpawner = main.get_node("Enemies")
	var at := player.global_position
	var first := spawner.spawn_at(at + Vector2(95, 0), 9, Enemy.Rank.ELITE, "spore_shambler")
	var second := spawner.spawn_at(at + Vector2(85, 35), 9, Enemy.Rank.CHAMPION, "spore_shambler")
	var regular := spawner.spawn_at(at + Vector2(75, -35), 9, Enemy.Rank.NORMAL, "spore_shambler")
	t.check(not first._wait_for_elite_attack(), "the first elite starts a heavy move")
	t.check(second._wait_for_elite_attack(), "a nearby champion waits its turn")
	t.check(not regular._wait_for_elite_attack(), "a normal enemy continues attacking")
	first._elite_heavy_left = 0.0
	second._elite_retry_left = 0.0
	t.check(not second._wait_for_elite_attack(), "the champion may attack after the gap")

	var boss: Enemy = spawner.enemy_scene.instantiate()
	boss.boss_id = "rot_mother"
	boss.target = player
	boss.position = at + Vector2(130, 85)
	boss.configure(15, Enemy.Rank.BOSS, BossDB.BOSSES[boss.boss_id]["monster"])
	spawner.add_child(boss)
	var brain := boss.brain
	brain._begin("pools", at - boss.position)
	brain._act(Vector2.LEFT)
	var pools := brain._ground_hazards.duplicate()
	t.equal(pools.size(), 3, "the boss owns its cast pools")
	brain._meteors.append({"at": at, "time": 0.2})
	boss.health.current = boss.health.max_health * 0.33
	brain.physics(1.0 / 60.0)
	t.equal(brain.phase, 3, "one big hit can advance two phases")
	t.check(brain._meteors.is_empty() and brain._ground_hazards.is_empty(), "phase change clears pending strikes and the old pools")
	for zone: HazardZone in pools:
		t.check(zone._retired and zone._time_left <= 0.4, "the old pool fades and cannot hurt")
	t.equal(brain._stage, "rest", "the next phase waits for the fade")
	brain._begin("spiral", at - boss.position)
	brain._act(Vector2.LEFT)
	brain._shots_left = 0
	brain._play(0.0, Vector2.LEFT)
	t.check(brain._time / brain.speed_scale() >= 1.5, "the longest barrage gives melee real recovery even in phase three")
	t.equal(EnemyProjectile.approach_time(Vector2(300, 0), Vector2(400, 0), 20.0, 1.4), 0.75, "an inbound heavy projectile is predicted")
	t.equal(EnemyProjectile.approach_time(Vector2(300, 120), Vector2(400, 0), 20.0, 1.4), INF, "a passing projectile does not warn")
	t.equal(EnemyProjectile.approach_time(Vector2(300, 0), Vector2(-400, 0), 20.0, 1.4), INF, "a departing projectile does not warn")
	t.close_game()


func test_overlapping_hazards_keep_only_the_strongest_identical_tick(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	player.health.heal_full()
	var before := player.health.current
	player.offer_hazard_status("poison", 8.0, 4.0)
	player.offer_hazard_status("poison", 2.0, 10.0)
	player.offer_hazard_status("burn", 2.0, 6.0)
	player._process_afflictions(0.5)
	t.equal(before - player.health.current, 8.0, "one strong poison tick combines with a fire tick")
	player.offer_hazard_status("poison", 8.0, 4.0)
	player._process_afflictions(0.5)
	t.equal(player._afflictions["poison"]["time"], 1.0, "weak poison does not keep strong poison alive")
	t.close_game()


func test_first_clear_weapon_and_set_protection(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var boss_id := "hollow_king"
	var set_id: String = BossDB.BOSSES[boss_id]["set"]
	var pieces: Array = ItemDB.ITEM_SETS[set_id]["pieces"]
	var collected := {}
	for i in pieces.size() - 1:
		collected[pieces[i]] = true
	player.boss_rewards.collected[set_id] = collected
	player.boss_rewards.duplicates[boss_id] = 3
	var hoard := BossDB.drops(boss_id, 8, player)
	t.equal(hoard[1]["id"], pieces.back(), "after three duplicates the set drop fills a gap")
	t.equal(player.boss_rewards.duplicates[boss_id], 0, "a missing piece resets the streak")

	var reloaded := BossRewards.new()
	reloaded.load_data(player.boss_rewards.save_data())
	t.equal(reloaded.pending[boss_id].size(), 3, "unclaimed weapons survive saving")
	t.check(not reloaded.reserve_first_weapon(boss_id, 8, 1), "another kill cannot add a first-clear choice")
	var menus: Node = main.get_node("Menus")
	menus.open("inventory")
	var inventory_menu: InventoryMenu = menus.get_menu("inventory")
	t.check(inventory_menu._boss_rewards.visible, "the inventory shows the unclaimed first-clear weapon")
	inventory_menu._boss_rewards.pressed.emit()
	var popup: PopupPanel = inventory_menu.get_child(inventory_menu.get_child_count() - 1)
	var bow_count := player.inventory.count_of("bow")
	for node: Node in popup.find_children("*", "Button", true, false):
		if node.text.begins_with("Ranged"):
			node.pressed.emit()
			break
	t.equal(player.inventory.count_of("bow"), bow_count + 1, "choosing ranged in the popup gives a bow")
	t.check(not player.boss_rewards.pending.has(boss_id), "the other two options are cleared")
	menus.close()
	t.close_game()


func test_clean_crypt_clear_adds_one_shard_to_the_hoard(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var instances: Instances = main.get_node("Instances")
	var shard_totals: Array[int] = []
	for clean: bool in [false, true]:
		var room := Room.new()
		main.add_child(room)
		var dungeon := Dungeon.new()
		room.add_child(dungeon)
		dungeon.setup(room, player, instances)
		dungeon.boss_id = "hollow_king"
		dungeon.rooms = [{"rect": Rect2i(0, 0, 8, 8), "enemies": [], "cleared": false}]
		if not clean:
			player.died.emit(0)
		dungeon._finish()
		dungeon._finish()
		var chests := 0
		var captured: Array = []
		var receive := func(payload: Dictionary) -> void: captured.assign(payload["items"])
		Events.loot_opened.connect(receive, CONNECT_ONE_SHOT)
		for node: Node in room.get_children():
			if node is Prop and node.prompt_text == "Open the boss's hoard":
				chests += 1
				node.on_interact.call(player)
		t.equal(chests, 1, "a clear produces only one hoard")
		var shards := 0
		for item: Dictionary in captured:
			if item["id"] == "heart_shard":
				shards += int(item.get("count", 1))
		shard_totals.append(shards)
		main.get_node("Menus").close()
		room.queue_free()
	t.equal(shard_totals, [3, 4], "a death removes only the clean-clear bonus")
	t.close_game()


func test_bounty_pay_and_rift_records_by_depth(t: TestContext) -> void:
	t.check(Bounties.trait_pay(["armored", "regenerating"]) > Bounties.trait_pay(["swift", "giant"]), "tougher traits pay more at the same level")
	var rifts := HeartRift.new()
	rifts.record(100.0, true)
	rifts.record(170.0, false)
	rifts.record(159.0, false)
	t.equal(rifts.best_at_depth(1), 100.0, "a timed clear is saved at the cleared depth")
	t.equal(rifts.best_at_depth(2), 159.0, "a faster retry replaces only that depth")
	var loaded := HeartRift.new()
	loaded.load_data(rifts.save_data())
	t.equal(loaded.best_at_depth(2), 159.0, "depth records round trip")
	rifts.free()
	loaded.free()
