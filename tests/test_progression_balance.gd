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
