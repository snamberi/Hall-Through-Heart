extends RefCounted
## The Fishing Journal: its pages, the rare fish and when they bite, and the
## rewards for a full page.


func test_every_page_has_real_fish_and_a_reward(t: TestContext) -> void:
	var seen := {}
	for page: Dictionary in FishJournal.PAGES:
		var achievement := {}
		for entry: Dictionary in Codex.ACHIEVEMENTS:
			if entry["id"] == FishJournal.achievement_id(page["id"]):
				achievement = entry
		t.check(not achievement.is_empty(), "page %s has an achievement" % page["id"])
		if not achievement.is_empty():
			t.equal(int(achievement["goal"]), (page["fish"] as Array).size(), "page %s's goal is its size" % page["id"])
			t.equal(achievement["stat"], "journal_" + page["id"], "page %s's achievement counts the page" % page["id"])
			if achievement.has("item"):
				t.check(ItemDB.ITEMS.has(achievement["item"]), "page %s gives a real item" % page["id"])
		for id: String in page["fish"]:
			t.check(ItemDB.ITEMS.has(id), "%s is an item" % id)
			t.check(not seen.has(id), "%s is on one page only" % id)
			seen[id] = true
	for fish: Array in GatherDB.FISH:
		t.check(seen.has(fish[0]), "%s is in the journal" % fish[0])
	for id: String in FishJournal.RARE:
		t.check(seen.has(id), "rare %s is in the journal" % id)
		t.equal(ItemText.type_name(Item.create(id)), "Raw food", "%s counts as raw food" % id)
		t.check(FishingCast.difficulty_of(id) > FishingCast.difficulty_of("minnow"), "%s fights harder than a minnow" % id)


func test_rare_fish_keep_their_weather_hour_and_water(t: TestContext) -> void:
	var clear := {"weather": "", "phase": "Morning", "blood_moon": false, "river": false, "deep": false, "cave": false, "shore": {TerrainTiles.Type.DARK_GRASS: true}}
	t.check(FishJournal.rare_here(clear, 100).is_empty(), "a clear morning on a grassy pond has no rare fish")
	var storm := clear.duplicate()
	storm["weather"] = "Thunderstorm"
	t.check("stormscale" in FishJournal.rare_here(storm, 100) and "rain_loach" in FishJournal.rare_here(storm, 100), "a storm brings the stormscale and the rain loach")
	t.check(not "stormscale" in FishJournal.rare_here(storm, 10), "but not below the stormscale's level")
	var night := clear.duplicate()
	night["phase"] = "Night"
	t.equal(FishJournal.rare_here(night, 100), ["moonfish"] as Array[String], "an ordinary night brings only the moonfish")
	night["blood_moon"] = true
	t.check("blood_koi" in FishJournal.rare_here(night, 100), "a blood moon brings the blood koi")
	var river := clear.duplicate()
	river["river"] = true
	river["deep"] = true
	t.check("riverrunner" in FishJournal.rare_here(river, 100) and not "abyssal_angler" in FishJournal.rare_here(river, 100), "a deep river has the riverrunner, not the angler")
	var lake := clear.duplicate()
	lake["deep"] = true
	t.check("abyssal_angler" in FishJournal.rare_here(lake, 100), "deep still water has the angler")
	var cave := clear.duplicate()
	cave["cave"] = true
	cave["phase"] = ""
	t.equal(FishJournal.rare_here(cave, 100), ["blindfish"] as Array[String], "water underground has the blindfish")
	var bog := clear.duplicate()
	bog["shore"] = {TerrainTiles.Type.BOG: true}
	t.check("bog_gulper" in FishJournal.rare_here(bog, 100), "water by a bog has the bog gulper")
	var rolled := {}
	for i in 400:
		rolled[FishJournal.roll_rare(storm, 100, 2, true)] = true
	t.check(rolled.has("") and rolled.has("stormscale"), "a rare fish is a chance, not a certainty")
	t.equal(FishJournal.roll_rare(clear, 100, 2, true), "", "no rare fish where none bites")


func test_a_catch_fills_the_journal_and_a_full_page_pays(t: TestContext) -> void:
	t.close_game()
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var codex: Codex = main.get_node("Codex")
	codex.caught.clear()
	codex.done.erase("journal_common")
	for key: String in codex.stats.keys():
		if (key as String).begins_with("journal_"):
			codex.stats.erase(key)
	var gold := player.inventory.gold
	var fishing_xp := player.professions.xp.get("fishing", 0.0) as float
	var fishing_level := player.professions.level("fishing")
	var page: Dictionary = FishJournal.page("common")
	for id: String in page["fish"].slice(0, -1):
		Events.resource_gathered.emit({"resource": "fishing_spot", "item": id, "count": 1, "kind": "fish"})
	t.equal(int(codex.stats.get("journal_common", 0)), (page["fish"] as Array).size() - 1, "each new fish is counted on its page")
	t.check(not codex.is_done("journal_common"), "a page with a gap pays nothing yet")
	Events.resource_gathered.emit({"resource": "fishing_spot", "item": page["fish"][0], "count": 2, "kind": "fish"})
	t.equal(int(codex.stats.get("journal_common", 0)), (page["fish"] as Array).size() - 1, "the same fish again does not count twice")
	Events.resource_gathered.emit({"resource": "fishing_spot", "item": page["fish"][-1], "count": 1, "kind": "fish"})
	t.check(codex.is_done("journal_common"), "the last fish fills the page")
	t.check(player.inventory.gold > gold, "a full page pays gold")
	t.check(player.professions.level("fishing") > fishing_level or (player.professions.xp.get("fishing", 0.0) as float) > fishing_xp, "and fishing experience")
	t.equal(FishJournal.caught_on("common", codex.caught), (page["fish"] as Array).size(), "the journal shows the page full")
	var menus := main.get_node("Menus")
	CodexMenu.requested_tab = "journal"
	menus.open("codex")
	await t.frames(2)
	var menu: CodexMenu = menus.get_menu("codex")
	t.equal(menu._tab, "journal", "the Codex opens on the journal")
	menu._picked = "blood_koi"
	menu.refresh()
	await t.frames(1)
	t.check(menu._right.get_child_count() > 3, "an uncaught fish shows where to look for it")
	menus.close()
	t.close_game()


func test_timed_fish_are_told_apart_from_water_fish(t: TestContext) -> void:
	t.check(FishJournal.is_timed("stormscale") and FishJournal.is_timed("dawn_dace") and FishJournal.is_timed("blood_koi"), "weather, hour and blood-moon fish keep to a time")
	t.check(not FishJournal.is_timed("riverrunner") and not FishJournal.is_timed("blindfish"), "river and cave fish keep to their water")
	var storm := {"weather": "Thunderstorm", "phase": "Night", "blood_moon": false, "river": true, "deep": false, "cave": false, "shore": {}}
	var now := FishJournal.timed_now(storm, 100)
	t.check("stormscale" in now and "moonfish" in now, "a stormy night tells of the stormscale and the moonfish")
	t.check(not "riverrunner" in now, "but not of the riverrunner, which is told at the water")
	t.equal(FishJournal.names_of(["stormscale"]), "Stormscale", "one name stands alone")
	t.equal(FishJournal.names_of(["rain_loach", "stormscale", "moonfish"]), "Rain Loach, Stormscale and Moonfish", "several names read as a list")

