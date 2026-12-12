extends RefCounted


func test_opening_rewards_and_peaceful_gathering(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var opening := QuestBookDB.find("main_first_step")
	t.check(opening["rewards"]["xp"] > 30 and opening["rewards"]["gold"] > 12, "the first story reward gives more XP and gold")
	t.equal(opening["rewards"]["items"][1], ["bandage", 3], "the supplies are fixed")
	t.check(opening["rewards"]["items"].any(func(reward: Array) -> bool: return reward[0] == QuestBookDB.GEAR), "the opening milestone still adds its gear reward")
	t.equal(QuestBookDB.find("main_elite")["rewards"]["items"][0], ["torch", 8], "the quest before a cave supplies torches")
	var old := Difficulty.current
	var paid: Array[int] = []
	var note := func(amount: int, source: String) -> void:
		if source == "gathering":
			paid.append(amount)
	Events.xp_gained.connect(note)
	for mode: String in ["normal", "peaceful"]:
		Difficulty.current = mode
		var resource := ResourceNode.create("oak", Vector2i(4, 4), player.global_position + Vector2(150, 0))
		main.add_child(resource)
		resource.harvest(player)
		resource.queue_free()
	t.equal(paid.size(), 2, "successful gathers pay character XP")
	if paid.size() == 2:
		t.equal(paid[0], paid[1], "Peaceful gets normal gathering XP")
	t.check(Difficulty.monsters_passive(), "Peaceful keeps passive enemies")
	Events.xp_gained.disconnect(note)
	Difficulty.current = old
	t.close_game()


func test_early_respec_and_weapon_familiarity(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	player.global_position = Vector2.ZERO
	player.leveling.level = 10
	player.inventory.add_gold(2000)
	player.attributes.grant_points(2)
	player.attributes.spend("strength", 2)
	player.leveling.talent_points = 1
	t.check(player.talents.learn("awakened_heart"), "a spent talent is available to reset")
	var menus: Node = main.get_node("Menus")
	menus.open("attributes")
	var screen: CharacterMenu = menus.get_menu("attributes")
	var gold := player.inventory.gold
	var low := screen.respec_cost()
	screen._respec.pressed.emit()
	t.equal(player.inventory.gold, gold - low, "the first reset pays the advertised discount")
	t.equal(player.attributes.points["strength"], 0, "the reset refunds attributes")
	t.equal(player.leveling.talent_points, 1, "the reset refunds the spent talent")
	t.check(screen.respec_cost() > low and player.save_data()["early_respec_used"], "the discount is used and saved")
	menus.close()

	player.mastery.levels["sword"] = 200
	var katana := Item.create("katana")
	player.equipment.equip_directly(katana)
	player.equipment.active_slot = player.equipment.slot_of(katana)
	player.equipment.changed.emit()
	t.equal(player.mastery.level_of("katana"), WeaponMastery.FAMILIARITY_CAP, "a new sword receives the capped head start when equipped")
	t.equal(player.mastery.level_of("bow"), 1, "other weapon kinds keep their own mastery")
	player.mastery.levels["katana"] = 19
	player.mastery.seed_weapon("katana")
	t.equal(player.mastery.level_of("katana"), 19, "another equip cannot overwrite earned mastery")
	t.close_game()


func test_first_trade_order_has_a_one_time_bonus(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var trades: Node = player.trades
	var sides: Array[String] = ["miner", "fisher"]
	t.check(trades.choose("woodcutter", sides), "choose the trade before delivering")
	var order := {"trade": "woodcutter", "item": "oak_wood", "count": 1, "xp": 15.0, "gold": 10, "done": false}
	trades.orders = [order]
	player.inventory.add(Item.create("oak_wood", 2))
	t.check(trades.order_xp(order) > 15.0, "the board quotes bonus XP before the first delivery")
	t.check(trades.fill(0), "the first delivery succeeds")
	t.check(trades.level("woodcutter") >= 4, "the first delivery demonstrates several levels of profession bonuses")
	var saved: Dictionary = trades.save_data()
	t.check(saved["first_orders"].has("woodcutter"), "the first delivery is saved for this profession")
	t.equal(trades.order_xp(order), 15.0, "the next order has regular XP")
	t.close_game()


func test_buckler_salvage_preview_and_waystone_fares(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	player.inventory.add(Item.create("oak_wood", 5))
	t.equal(Crafting.craft(player, RecipeDB.find("wooden_buckler")), "", "a beginner can make the buckler using only wood")
	t.equal(player.inventory.count_of("wooden_buckler"), 1, "crafting produces off-hand equipment")
	var sword := Item.create("sword")
	sword.level = 9
	sword.upgrade = 2
	var text := Crafting.next_tier_comparison(sword)
	t.check("After upgrade" in text and "Iron Lv 10" in text, "the upgrade compares against the next tier")
	player.inventory.add(sword)
	var gold := player.inventory.gold
	var metal := player.inventory.count_of("copper_ingot")
	t.equal(Crafting.salvage(player, sword), "", "old upgraded gear can be salvaged")
	t.equal(player.inventory.count_of("copper_ingot"), metal + 2, "one of three invested ingots joins the standard yield")
	t.equal(player.inventory.gold, gold, "salvaging never returns upgrade gold")
	var tracked := Item.from_dict({"id": "sword", "level": 10, "upgrade": 3, "upgrade_metals": {"copper_ingot": 3, "iron_ingot": 3}})
	t.equal(Crafting.salvage_yield(player, tracked).get("copper_ingot"), 1, "salvage pays the saved original metal even after a tier change")
	t.equal(Waystones.fare_for_distance(50.0), 7, "short journeys keep the old price")
	t.check(Waystones.fare_for_distance(1200.0) < 53, "long journeys are cheaper")
	t.close_game()


func test_general_merchant_rotates_finite_staples(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var npc := Npc.create("merchant", player.global_position + Vector2(100, 0))
	main.add_child(npc)
	npc.restock_if_due(player)
	var offer: Dictionary = npc.stock[0]
	var staple := npc.staple_at(npc._period())
	t.equal(offer["item"].id, staple, "a staple always has a shelf slot")
	t.equal(offer["item"].count, 3, "the merchant has three of the staple")
	t.check(not offer["endless"], "a bundle is finite")
	npc.sold(offer)
	npc._stock_period = -1
	npc.restock_if_due(player)
	t.check(not npc.stock.any(func(line: Dictionary) -> bool: return line["slot"] == Npc.STAPLE_SLOT), "reopening the shop keeps the bundle sold")
	t.check(npc.staple_at(npc._period() + 1) != staple, "the next restock rotates the staple")
	t.close_game()


func test_areas_span_level_ranges(t: TestContext) -> void:
	t.equal(WorldGenerator.area_range_of_level(1), Vector2i(1, 5), "the first area is levels 1-5")
	t.equal(WorldGenerator.area_range_of_level(5), Vector2i(1, 5), "level 5 is still the first area")
	t.equal(WorldGenerator.area_range_of_level(6), Vector2i(6, 10), "the next area starts at 6")
	t.equal(WorldGenerator.area_range_of_level(112), Vector2i(111, 120), "past 100 areas are ten levels")
	t.equal(WorldGenerator.area_range_of_level(305), Vector2i(301, 320), "past 300 they are twenty")
	t.equal(WorldGenerator.area_range_of_level(1200), Vector2i(1176, 1200), "past 700 they are 25, ending on 1200")
	# The distance to each level reads back as that level.
	for level: int in [1, 5, 6, 100, 101, 300, 301, 700, 701, 1200]:
		var distance := WorldGenerator.distance_for_level(level)
		var back := floori(WorldGenerator.level_at_area_position((distance - WorldGenerator.SANCTUARY_OUTER) / WorldGenerator.AREA_TILES) + 0.0001)
		t.equal(back, level, "the distance to level %d reads back" % level)
	t.check(WorldGenerator.distance_for_level(1200) < 16500.0, "level 1200 land is about 16,000 tiles out, not 48,000")
	t.check(absf(WorldGenerator.distance_for_level(50) - 1974.0) < 1.0, "the early levels keep their old pace")
	var random := RandomNumberGenerator.new()
	random.seed = 7
	var seen := {}
	for k in 400:
		var level := EnemySpawner.roll_level(3, random)
		t.check(level >= 1 and level <= 5, "a level-3 spot spawns levels 1-5 (%d)" % level)
		seen[level] = true
	t.equal(seen.size(), 5, "the whole range turns up")


func test_lower_level_foes_give_less_experience(t: TestContext) -> void:
	t.equal(Enemy.level_gap_factor(20, 20), 1.0, "an even fight is full experience")
	t.check(is_equal_approx(Enemy.level_gap_factor(15, 20), 0.85), "five below is x0.85")
	t.check(is_equal_approx(Enemy.level_gap_factor(995, 1020), 0.55), "25 below is x0.55")
	t.check(is_equal_approx(Enemy.level_gap_factor(1, 1200), 0.4), "it never drops below x0.4")
	t.check(is_equal_approx(Enemy.level_gap_factor(65, 100), 0.4), "the floor is reached 35 below")
	t.check(Enemy.level_gap_factor(99, 100) < 1.0 and Enemy.level_gap_factor(99, 100) > Enemy.level_gap_factor(98, 100), "each level below is worth a little less")
	t.check(is_equal_approx(Enemy.level_gap_factor(25, 20), 1.25), "foes above you still give a little more")


func test_class_levels_take_real_effort(t: TestContext) -> void:
	t.equal(HeroClasses.xp_to_next(1), 70, "class level 1 to 2 takes 70 class experience")
	t.equal(HeroClasses.xp_to_next(10), 988, "10 to 11 takes 988")
	t.equal(HeroClasses.xp_to_next(24), 3567, "the last class level takes 3,567")
	var total := 0
	for level in range(1, HeroClasses.MAX_CLASS_LEVEL):
		if level > 1:
			t.check(HeroClasses.xp_to_next(level) > HeroClasses.xp_to_next(level - 1), "class level %d asks more than the one before" % level)
		total += HeroClasses.xp_to_next(level)
	t.check(total > 35000 and total < 38000, "about 36,600 class experience to the top (%d)" % total)


func test_luck_adds_crit_slowly(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var stats := player.stats
	var had: int = player.attributes.points["luck"]
	var crit_at := func(luck: int) -> float:
		player.attributes.points["luck"] = luck
		return stats._base("critical_chance")
	var base: float = crit_at.call(0)
	t.check(is_equal_approx(base, CharacterStats.BASE_CRITICAL_CHANCE), "no luck leaves the base 5% crit")
	t.check(is_equal_approx(crit_at.call(1) - base, 0.0005), "one luck point adds 0.05% crit")
	t.check(is_equal_approx(crit_at.call(100) - base, 0.05), "100 luck adds 5% crit")
	t.check(is_equal_approx(crit_at.call(500) - base, CharacterStats.LUCK_CRIT_MOST), "500 luck reaches luck's 25% ceiling")
	t.check(is_equal_approx(crit_at.call(1200) - base, CharacterStats.LUCK_CRIT_MOST), "more luck past 500 adds no more crit")
	player.attributes.points["luck"] = had
	t.close_game()


func test_level_bands_set_the_pace(t: TestContext) -> void:
	var xp := Leveling.Pace.XP
	t.check(Leveling.pace(20, xp) > 1.3, "1-40 asks more experience than the plain curve")
	t.check(Leveling.pace(20, Leveling.Pace.FOE_HEALTH) > 1.2, "and its foes are tougher")
	t.check(Leveling.pace(60, xp) < 0.6 and Leveling.pace(60, Leveling.Pace.FOE_HEALTH) < 1.0, "41-100 is quick and its foes softer")
	t.check(Leveling.pace(290, xp) < Leveling.pace(110, xp), "101-300 keeps getting easier")
	t.check(Leveling.pace(450, xp) > 1.9 and Leveling.pace(450, Leveling.Pace.FOE_HEALTH) > 1.3, "301-600 is a slow, hard grind")
	t.equal(Leveling.pace(450, Leveling.Pace.MATERIALS), 3.0, "and gear work there takes three times the materials")
	t.equal(Leveling.pace(750, xp), 1.0, "601-900 is the plain curve")
	t.check(Leveling.pace(1100, xp) > 1.1 and Leveling.pace(1100, Leveling.Pace.FOE_HEALTH) > 1.1, "901-1200 is hard again")
	t.check(Leveling.xp_required(50) < Leveling.xp_required(40), "a level in the fast band asks less than the last hard one")
	# Bands ease into each other: no single level is a wall or a gift.
	for level in range(10, Leveling.MAX_LEVEL):
		var step := float(Leveling.xp_required(level)) / float(Leveling.xp_required(level - 1))
		t.check(step > 0.8 and step < 1.4, "level %d asks %.2fx the one before" % [level, step])
	# In the grind, raising gear a level takes an ingot and costs more.
	var low := LootGenerator.make_equipment(200, 0, "sword")
	var grind := LootGenerator.make_equipment(450, 0, "sword")
	t.equal(Crafting.level_up_ingots(low), 0, "raising level 200 gear takes no metal")
	t.equal(Crafting.level_up_ingots(grind), 1, "raising level 450 gear takes an ingot")
	t.equal(Crafting.upgrade_cost(grind)["ingots"], 3, "an upgrade there takes three times the ingots")
