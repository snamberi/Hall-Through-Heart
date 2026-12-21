extends RefCounted
## Upgrades that tie the game together: settlers' workshops, joint crafts
## that need two skills, the brews and tack made from shards and rare fish,
## and the Heartline every system feeds.


func _house(buildings: Buildings, id: int, at: Vector2) -> void:
	buildings.records.append({"id": id, "kind": "house", "where": "world", "x": at.x, "y": at.y, "items": [], "tier": 1})
	buildings.records.append({"id": id + 500, "kind": "bed", "where": "house:%d" % id, "x": 2, "y": 2, "items": []})


func test_connected_recipes_are_whole(t: TestContext) -> void:
	for id: String in ["tempering_oil", "moonblood_elixir", "deepwater_draught", "stormfin_tonic",
			"moonblood_collar", "tidecaller_charm", "eclipse_saddle", "heartforged_barding", "runeforged_sword"]:
		var recipe := RecipeDB.find(id)
		t.check(not recipe.is_empty(), "%s can be crafted" % id)
		t.check(Workshops.KINDS.has(str(recipe.get("workshop", ""))), "%s needs a workshop" % id)
	for recipe in RecipeDB.all():
		for skill: String in recipe.get("also", {}):
			t.check(Professions.NAMES.has(skill), "%s asks a real second skill" % recipe["id"])
	var runeforged := RecipeDB.find("runeforged_sword")
	t.check(runeforged["inputs"].has("tempering_oil") and runeforged["inputs"].has("rune_blood") and runeforged["inputs"].has("boss_trophy"),
		"Runeforged gear takes an alchemist's oil, an enchanter's rune and a boss's trophy")
	t.check(float(runeforged["quality_bonus"]) > float(RecipeDB.find("signed_sword")["quality_bonus"]), "and comes out finer than signed gear")
	for kind: String in Workshops.KINDS:
		t.equal((Workshops.COSTS[kind] as Array).size(), Workshops.MAX_LEVEL, "%s has a cost for each level" % kind)
		for cost: Dictionary in Workshops.COSTS[kind]:
			for item_id: String in cost["items"]:
				t.check(ItemDB.ITEMS.has(item_id), "%s costs a real item (%s)" % [kind, item_id])
<<<<<<< HEAD
		# The forge's early levels pay in its perk (stronger forged gear);
		# its recipes, Runeforged gear, wait for the Heart Forge.
		if kind == "forge":
			t.check(not Workshops.unlocks(kind, Workshops.MAX_LEVEL).is_empty(), "the last forge opens something")
			t.check(Workshops.perk_text(kind, 1) != "", "and the first forge makes forged gear stronger")
		else:
			t.check(not Workshops.unlocks(kind, 1).is_empty(), "the first %s opens something" % kind)
=======
		# The forge's first levels give only its perk; Runeforged gear opens
		# at the Great Forge.
		var opened := 0
		for level in range(1, Workshops.MAX_LEVEL + 1):
			opened += Workshops.unlocks(kind, level).size()
		t.check(opened > 0, "the %s opens something on its way up" % kind)
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d


func test_workshops_gate_and_grow(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var buildings: Buildings = main.get_node("Buildings")
	var settlers: Settlers = main.get_node("Settlers")
	var saved_records := buildings.records.duplicate(true)
	var saved_settlers := settlers.save_data()
	var saved_levels := player.professions.levels.duplicate()
	settlers.load_data({})
	var base := player.global_position + Vector2(5000, 0)
	_house(buildings, 992001, base)
	settlers.reindex()
	player.inventory.add_gold(100000)
	t.equal(settlers.recruit({"id": "7,7", "role": "alchemist", "name": "Senna"}), "", "an alchemist moves in")
	var info := settlers.settler("7,7")
	t.equal(Workshops.level(player, "lab"), 0, "a plain house is no laboratory")
	player.professions.levels["alchemy"] = 200
	var oil := RecipeDB.find("tempering_oil")
	t.check(Crafting.trade_gate(player, oil).contains("Still Room"), "tempering oil waits for a lab (%s)" % Crafting.trade_gate(player, oil))
	t.check(Workshops.upgrade_problem(player, info).begins_with("Need"), "the lab needs its materials")
	for item_id: String in Workshops.COSTS["lab"][0]["items"]:
		player.inventory.add(Item.create(item_id, int(Workshops.COSTS["lab"][0]["items"][item_id])))
	t.equal(Workshops.upgrade(player, info), "", "the house becomes a still room")
	t.equal(Workshops.level(player, "lab"), 1, "the lab is level 1")
	t.equal(Crafting.trade_gate(player, oil), "", "so tempering oil can be made")
	t.check(settlers.title_of(info).ends_with("Still Room"), "the settler's title says so")
	var saved := settlers.save_data()
	settlers.load_data(saved)
	t.equal(Workshops.level_of(settlers.settler("7,7")), 1, "the workshop is saved with the settler")
	# A joint craft asks both skills.
	var collar := RecipeDB.find("moonblood_collar")
	player.professions.levels["blacksmithing"] = 200
	player.professions.levels["enchanting"] = 10
	t.check(Crafting.trade_gate(player, collar).contains("Enchanting"), "a moonblood collar needs an enchanter too")

	for skill: String in saved_levels:
		player.professions.levels[skill] = saved_levels[skill]
	settlers.load_data(saved_settlers)
	buildings.records = saved_records
	settlers.reindex()


func test_heartline_counts_everything(t: TestContext) -> void:
	var main := await t.game()
	var line: Heartline = main.get_node("Heartline")
	var codex: Codex = main.get_node("Codex")
	t.equal(Heartline.points_for(1), 40, "rank 1 at 40 points")
	t.equal(Heartline.points_for(5), 600, "rank 5 at 600")
	var saved_stats := codex.stats.duplicate()
	codex.stats["boss_kinds"] = 0
	codex.stats["quests"] = 0
	codex.count("boss_kinds", 13)
	var with_bosses := line.points
	codex.count("quests", 10)
	t.equal(line.points, with_bosses + 30, "ten quests add thirty points")
	t.check(line.rank >= 3, "thirteen kinds of boss alone reach rank 3")
	codex.stats = saved_stats
	codex.count("quests", 0)
