extends RefCounted
## The grind's milestone rewards (MilestoneRewards): a title, a look or a
## recipe every 50 levels from 300 to 600.


func test_every_fifty_levels_of_the_grind_pays(t: TestContext) -> void:
	var levels := MilestoneRewards.levels()
	var expected: Array = []
	for level in range(MilestoneRewards.FIRST, MilestoneRewards.LAST + 1, MilestoneRewards.STEP):
		expected.append(level)
	t.equal(levels, expected, "a reward at 300, 350 ... 600")
	t.check(Leveling.band_of(MilestoneRewards.FIRST + 1) == Leveling.GRIND_BAND and Leveling.band_of(MilestoneRewards.LAST) == Leveling.GRIND_BAND, "they span the grind band")
	# Settlers open at 400 (moved there on purpose), beside that level's
	# recipe; every other reward level stands alone.
	for level: int in levels:
<<<<<<< HEAD
		# Settlers were moved to open at 400 on purpose, beside that level's
		# grind reward; every other reward has its level to itself.
		if level == Unlocks.level_of("settlers"):
			continue
		t.check(not level in Unlocks.milestones(), "level %d is not also a feature milestone" % level)
=======
		if level != Unlocks.level_of("settlers"):
			t.check(not level in Unlocks.milestones(), "level %d is not also a feature milestone" % level)
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
	var kinds := {}
	for reward: Dictionary in MilestoneRewards.LIST:
		kinds[reward["kind"]] = true
		t.check(str(reward["name"]) != "" and str(reward["text"]) != "", "%s has a name and words" % reward["key"])
		t.check(MilestoneRewards.icon(reward) != null, "%s has a picture" % reward["key"])
		match reward["kind"]:
			"title":
				var title := TitleBook.find(str(reward["key"]))
				t.check(not title.is_empty(), "the title %s is in the title book" % reward["key"])
				t.equal(title.get("check", []), ["level", int(reward["level"])], "and is earned at level %d" % int(reward["level"]))
				t.check(TitleBook.BONUS.has(str(reward["bonus"])), "%s gives a real bonus" % reward["key"])
			"look":
				t.check(Appearance.LOOKS.has(str(reward["key"])), "the look %s is in the Wardrobe" % reward["key"])
				t.equal(MilestoneRewards.look_level(str(reward["key"])), int(reward["level"]), "the look knows its level")
			"recipe":
				var recipe := RecipeDB.find(str(reward["key"]))
				t.check(not recipe.is_empty(), "the recipe %s exists" % reward["key"])
				t.equal(int(recipe.get("milestone", 0)), int(reward["level"]), "and waits for level %d" % int(reward["level"]))
				t.check(ItemDB.ITEMS.has(str(recipe.get("item", ""))) and ItemIcons.has(str(recipe.get("item", ""))), "and makes a real item with a picture")
	t.check(kinds.has("title") and kinds.has("look") and kinds.has("recipe"), "titles, looks and recipes all among them")
	t.equal(MilestoneRewards.next_after(299), 300, "the first reward is at 300")
	t.equal(MilestoneRewards.next_after(560), 600, "the last at 600")
	t.equal(MilestoneRewards.next_after(600), -1, "nothing after 600")
	t.check(MilestoneRewards.looks_at(349).is_empty(), "no look before 350")
	t.equal(MilestoneRewards.looks_at(600).size(), 3, "three looks by 600")


func test_milestone_rewards_open_with_the_level(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var codex: Codex = main.get_node("Codex")
	Unlocks.everything_open = false
	player.leveling.level = 399
	var feast := RecipeDB.find("grinders_feast")
	t.check(not MilestoneRewards.recipe_open(player, feast), "the feast is hidden at 399")
	t.check(Crafting.blocked_reason(player, feast).contains("level 400"), "and says it opens at 400")
	player.leveling.level = 400
	t.check(MilestoneRewards.recipe_open(player, feast), "and opens at 400")
	t.check(not Crafting.blocked_reason(player, feast).contains("milestone"), "with nothing about the milestone left")
	Unlocks.everything_open = true
	t.check(not TitleBook.wear(player, "the Unyielding"), "the 600 title cannot be worn at 400")
	t.check(TitleBook.wear(player, "the Grindstone"), "the 300 title can")
	t.check(is_equal_approx(float(player.stats._modifiers.get("title", {}).get("armor", {}).get("percent", 0.0)), 0.03), "and gives +3% armour")
	TitleBook.wear(player, "")
	codex.stats["level"] = 349
	t.check(not "ironbound" in codex.skins(), "Ironbound waits for 350")
	codex.stats["level"] = 350
	t.check("ironbound" in codex.skins(), "and is in the Wardrobe from 350")
	t.check(not "heartforged" in codex.skins(), "Heartforged waits for 600")
	t.close_game()
