extends RefCounted
## Skills to 250 and professions to 75: slower levelling, levels past the
## old caps counting for less, the new perks, and the master crafts.

const TRADES := preload("res://scripts/progression/trades.gd")


func test_levelling_is_slower_and_mastery_counts_for_less(t: TestContext) -> void:
	t.equal(Professions.MAX_LEVEL, 250, "skills go to 250")
	t.equal(TRADES.MAIN_MAX, 75, "a main profession goes to 75")
	t.equal(TRADES.SIDE_MAX, 50, "a side profession goes to 50")
	for level in range(2, Professions.MAX_LEVEL):
		t.check(Professions.xp_required(level) >= Professions.xp_required(level - 1), "skill level %d asks at least what the last did" % level)
	for level in range(2, TRADES.MAIN_MAX):
		t.check(TRADES.xp_required(level) >= TRADES.xp_required(level - 1), "profession level %d asks at least what the last did" % level)
	t.check(Professions.xp_required(99) > roundf(40.0 * pow(99, 1.4)), "a skill's late levels take longer than they used to")
	t.equal(Professions.effective(100), 100.0, "levels to 100 count in full")
	t.check(Professions.effective(250) < 200.0, "levels past 100 count for less")
	t.equal(TRADES.effective(30), 30.0, "profession levels to 30 count in full")
	t.check(TRADES.effective(75) < 50.0, "profession levels past 30 count for less")


func test_every_profession_has_its_perks_to_75(t: TestContext) -> void:
	for id: String in TRADES.LIST:
		var perks: Array = TRADES.PERKS.get(id, [])
		t.equal(perks.size(), 7, "%s learns seven perks" % id)
		var levels: Array = perks.map(func(perk: Dictionary) -> int: return int(perk["level"]))
		t.equal(levels, [10, 20, 30, 40, 50, 60, 75], "%s learns them at 10 to 75" % id)


func test_master_crafts_need_the_profession(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var recipe := RecipeDB.find("signed_sword")
	t.check(recipe.size() > 0 and recipe.get("signed", false), "a master smith can sign a sword")
	t.check(RecipeDB.display_name(recipe).begins_with("Signed"), "and the recipe says so")
	player.professions.levels["blacksmithing"] = 200
	t.check(Crafting.trade_gate(player, recipe) != "", "without the Smith profession it is locked")
	t.check(player.trades.choose("smith", ["miner", "cook"] as Array[String]), "follow the Smith")
	player.trades.levels["smith"] = 50
	t.equal(Crafting.trade_gate(player, recipe), "", "a level-50 Smith may make it")
	var sword := Item.create("sword")
	sword.maker = "Ash"
	var copy := Item.from_dict(sword.to_dict())
	t.equal(copy.maker, "Ash", "the signature is saved with the item")
	t.check(copy.display_name().begins_with("Signed"), "and shows in its name")
	t.close_game()
