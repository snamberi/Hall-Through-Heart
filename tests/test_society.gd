extends RefCounted
## Clans, parties, titles and power ratings.


func test_clan_ledger_rules(t: TestContext) -> void:
	var ledger := ClanLedger.new()
	t.equal(ledger.handle({"op": "create", "name": "Ember Oath", "tag": "emb"}, "Ada"), "", "a clan is founded")
	var id := ledger.clan_of("Ada")
	t.check(id != "" and ledger.clans[id]["tag"] == "EMB" and ledger.clans[id]["leader"] == "Ada", "with its founder, and the tag in capitals")
	t.check(ledger.handle({"op": "create", "name": "Other", "tag": "EMB"}, "Bo") != "", "a tag cannot be taken twice")
	t.equal(ledger.handle({"op": "join", "id": id, "power": 500}, "Bo"), "", "someone joins")
	t.check(ledger.handle({"op": "kick", "name": "Ada"}, "Bo") != "", "only the founder casts out")
	ledger.handle({"op": "xp", "n": ClanLedger.xp_required(1) + 10}, "Bo")
	t.equal(int(ledger.clans[id]["level"]), 2, "experience given levels the clan up")
	t.equal(int(ledger.clans[id]["members"]["Bo"]["given"]), ClanLedger.xp_required(1) + 10, "and is counted for the giver")
	t.equal(ClanLedger.points_left(ledger.clans[id]), 1, "a level gives an upgrade point")
	t.check(ledger.handle({"op": "upgrade", "u": "might"}, "Bo") != "", "only the founder spends it")
	t.equal(ledger.handle({"op": "upgrade", "u": "might"}, "Ada"), "", "the founder buys Might")
	t.check(ClanLedger.modifiers(ledger.clans[id]).has("physical_damage"), "which every member gets")
	t.equal(ledger.handle({"op": "power", "power": 800}, "Ada"), "", "power is reported")
	t.equal(ClanLedger.power_of(ledger.clans[id]), 1300, "a clan's power is its members' together")
	var saved := ledger.save_data()
	var again := ClanLedger.new()
	again.load_data(saved)
	t.equal(again.clan_of("Bo"), id, "membership is remembered (with the world)")
	t.equal(ledger.handle({"op": "leave"}, "Ada"), "", "the founder leaves")
	t.equal(ledger.clans[id]["leader"], "Bo", "and the clan passes to the one who gave most")
	ledger.handle({"op": "leave"}, "Bo")
	t.check(not ledger.clans.has(id), "an empty clan is gone")


func test_party_ledger_rules(t: TestContext) -> void:
	var ledger := PartyLedger.new()
	var here := ["Ada", "Bo", "Cy"]
	t.equal(ledger.handle({"op": "invite", "to": "Bo"}, "Ada", here, 0.0), "", "an invitation goes out")
	t.check(ledger.handle({"op": "invite", "to": "Zed"}, "Ada", here, 0.0) != "", "only to someone here")
	t.equal(ledger.handle({"op": "accept"}, "Bo", here, 1.0), "", "and is accepted")
	var id := ledger.party_of("Ada")
	t.check(id != "" and ledger.party_of("Bo") == id, "both are in the party")
	ledger.handle({"op": "invite", "to": "Cy"}, "Ada", here, 2.0)
	t.check(ledger.handle({"op": "accept"}, "Cy", here, 100.0) != "", "an old invitation lapses")
	ledger.gone("Ada")
	t.check(ledger.party_of("Bo") == "", "a party of one is no party")


func test_titles_and_power(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	t.check(TitleBook.all().size() > 40, "many titles to earn (%d)" % TitleBook.all().size())
	var power := PowerRating.of(player)
	t.check(int(power["total"]) > 0 and (power["parts"] as Array).size() >= 6, "a power rating with its parts")
	var before := int(power["total"])
	player.attributes.grant_points(10)
	for i in 10:
		player.attributes.spend("strength", 1)
	t.check(PowerRating.total(player) > before, "placing points raises it")
	t.check(not TitleBook.wear(player, "the Last Beat"), "an unearned title cannot be worn")
	player.leveling.level = 60
	t.check(TitleBook.wear(player, "the Blooded"), "an earned one can")
	t.check(player.stats.sources_of("max_health").size() > 0, "and gives its bonus")
	var plate: Label = player.get_node("Titleplate")
	t.check(plate.visible and plate.text == "the Blooded", "the worn title shows over the head")
	TitleBook.wear(player, "")
	t.check(not plate.visible, "and goes when it is taken off")


func test_clans_in_game(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var clans: Clans = main.get_node("Clans")
	player.inventory.add_gold(1000)
	var gold := player.inventory.gold
	t.equal(clans.found("Test Wardens", "TW", "Hold", ClanLedger.COLOURS[1]), "", "the player founds a clan")
	t.check(not clans.my_clan().is_empty() and clans.is_leader(), "and leads it")
	t.equal(player.inventory.gold, gold - Clans.FOUND_COST, "for its price")
	clans._on_kill({"xp": 200, "id": "husk", "position": player.global_position})
	clans._xp_left = 0.0
	clans._process(0.01)
	t.check(int(clans.my_clan()["members"][clans.my_name()]["given"]) >= 10, "5%% of kill experience goes to the clan")
	t.equal(clans.save_data().get("clans", {}).size(), 1, "the world keeps its clans")
	var menus: Node = main.get_node("Menus")
	menus.open("clans")
	await main.get_tree().process_frame
	t.check(menus.open_id() == "clans", "the clan screen opens")
	var clan_menu: ClansMenu = menus._menus["clans"]
	var editor_panel := VBoxContainer.new()
	clan_menu.add_child(editor_panel)
	clan_menu._banner_page(editor_panel, clans.my_clan(), clans)
	var banner_row := editor_panel.get_child(0)
	var editor := banner_row.get_child(0) as BannerEditor
	var raise_banner := banner_row.get_child(1) as Button
	var next_banner := editor.spec.duplicate()
	next_banner["field"] = "crimson" if next_banner["field"] != "crimson" else "sky"
	editor.spec = next_banner
	editor.changed.emit(next_banner)
	raise_banner.pressed.emit()
	t.equal(clans.my_clan()["banner"]["field"], next_banner["field"], "raising the banner saves the latest design")
	editor_panel.queue_free()
	menus.open("titles")
	await main.get_tree().process_frame
	t.check(menus.open_id() == "titles", "the titles screen opens")
	menus.open("party")
	await main.get_tree().process_frame
	t.check(menus.open_id() == "party", "the party screen opens")


func test_clan_banners(t: TestContext) -> void:
	var old := ClanBanner.normalize({"colour": "4a86c0"})
	t.equal(old["field"], "sky", "an old clan's colour becomes its banner's cloth")
	var random := RandomNumberGenerator.new()
	random.seed = 7
	for i in 12:
		var spec := ClanBanner.random_spec(random)
		var frames := ClanBanner.frames(spec)
		t.check(frames.size() == ClanBanner.FRAMES and (frames[0] as Texture2D).get_size() == Vector2(ClanBanner.W, ClanBanner.H), "banner %d is drawn in %d frames" % [i, ClanBanner.FRAMES])
	var image := ClanBanner.draw(ClanBanner.normalize({"field": "crimson", "emblem": "skull", "emblem_colour": "snow"}))
	t.check(image.get_pixel(18, 23).a > 0.0, "the cloth is there")
	var ledger := ClanLedger.new()
	ledger.handle({"op": "create", "name": "Banner Test", "tag": "BT", "banner": {"shape": "point", "field": "navy", "emblem": "wolf"}}, "Ada")
	var id := ledger.clan_of("Ada")
	t.equal(ledger.clans[id]["banner"]["emblem"], "wolf", "a clan keeps the banner it was founded with")
	ledger.handle({"op": "join", "id": id}, "Bo")
	t.check(ledger.handle({"op": "banner", "banner": {"emblem": "crown"}}, "Bo") != "", "only the founder changes it")
	t.equal(ledger.handle({"op": "banner", "banner": {"emblem": "crown", "field": "plum"}}, "Ada"), "", "the founder does")
	t.equal(ledger.clans[id]["banner"]["emblem"], "crown", "and it changes")
