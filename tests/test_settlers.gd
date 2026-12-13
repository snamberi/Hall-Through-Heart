extends RefCounted
## Settlers living in the houses you build: moving in, newcomers, old saves,
## the trainer's drill and the elder's quest line.


func _house(buildings: Buildings, id: int, at: Vector2, bed: bool) -> void:
	buildings.records.append({"id": id, "kind": "house", "where": "world", "x": at.x, "y": at.y, "items": [], "tier": 1})
	if bed:
		buildings.records.append({"id": id + 500, "kind": "bed", "where": "house:%d" % id, "x": 2, "y": 2, "items": []})


func test_settlers_move_into_built_houses(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var buildings: Buildings = main.get_node("Buildings")
	var settlers: Settlers = main.get_node("Settlers")
	var saved_records := buildings.records.duplicate(true)
	var saved_home := buildings.home.duplicate(true)
	var saved_settlers := settlers.save_data()
	settlers.load_data({})
	var base := player.global_position + Vector2(4000, 0)

	t.check(settlers.recruit_problem("1,1").contains("house"), "with no house nobody can move in")
	# The player's own house (their home bed is in it) and a second house.
	_house(buildings, 991001, base, true)
	buildings.home = {"position": [base.x, base.y + 40.0], "name": "home"}
	_house(buildings, 991002, base + Vector2(400, 0), false)
	settlers.reindex()
	t.equal(settlers.own_house_id(), 991001, "the house with the home bed is the player's own")
	t.equal(settlers.free_house(), -1, "a house with no bed is not ready, and the player's own is not free")
	t.check(settlers.recruit_problem("1,1").contains("house of their own"), "so a recruit waits for one")
	buildings.records.append({"id": 991502, "kind": "bed", "where": "house:991002", "x": 2, "y": 2, "items": []})
	settlers.reindex()
	t.equal(settlers.free_house(), 991002, "a bed makes the second house ready")
	player.inventory.add_gold(5000)
	t.equal(settlers.recruit({"id": "1,1", "role": "blacksmith", "name": "Edda"}), "", "a blacksmith is invited")
	t.equal(int(settlers.settler("1,1")["house"]), 991002, "and moves into that house")
	t.equal(settlers.spot_of(settlers.settler("1,1")), base + Vector2(400, 0) + Settlers.DOORSTEP, "standing at its door")
	t.equal(settlers.free_house(), -1, "the house is taken now")
	t.equal(settlers.welcome_newcomer(3), {}, "no newcomer comes with no empty house")

	# Each morning a newcomer moves into an empty house with a bed.
	_house(buildings, 991003, base + Vector2(800, 0), true)
	settlers.reindex()
	var newcomer := settlers.welcome_newcomer(4)
	t.check(not newcomer.is_empty() and int(newcomer["house"]) == 991003, "a newcomer moves into the empty house")
	t.check(newcomer["role"] != "blacksmith", "bringing a trade the home lacks")
	t.equal(settlers.housed(), 2, "two settlers in houses of their own")
	var book: QuestBook = main.get_node("QuestBook")
	t.equal(book.progress({"type": "settlers_housed", "count": 4}), 2, "the quest book counts them")

	# A settler from an old save, kept by the home bed, moves into a house.
	var data := settlers.save_data()
	(data["settlers"] as Array).append({"id": "2,2", "role": "guard", "name": "Garr"})
	settlers.load_data(data)
	t.check(settlers.house_of(settlers.settler("2,2")).is_empty(), "an old settler starts with no house")
	t.check(settlers.spot_of(settlers.settler("2,2")) != null, "and waits by the home")
	_house(buildings, 991004, base + Vector2(1200, 0), true)
	settlers.reindex()
	t.equal(settlers.settle_homeless(false), 1, "one moves once a house is ready")
	t.equal(int(settlers.settler("2,2")["house"]), 991004, "into that house")
	# Their house taken down: they wait for another.
	buildings.records = buildings.records.filter(func(r: Dictionary) -> bool: return int(r["id"]) != 991004 and r["where"] != "house:991004")
	settlers.reindex()
	settlers.settle_homeless(false)
	t.check(settlers.house_of(settlers.settler("2,2")).is_empty(), "a settler whose house is gone has none")
	var saved := settlers.save_data()
	settlers.load_data(saved)
	t.equal(int(settlers.settler("1,1")["house"]), 991002, "houses are saved with the settlers")

	settlers.load_data(saved_settlers)
	buildings.records = saved_records
	buildings.home = saved_home
	settlers.reindex()


func test_trainer_and_elder(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var settlers: Settlers = main.get_node("Settlers")
	var saved := settlers.save_data()
	var key := player.mastery_key()
	var before := [player.mastery.level_of(key), player.mastery.xp_of(key)]
	t.equal(settlers.drill(9001), "", "the trainer drills you")
	var after := [player.mastery.level_of(key), player.mastery.xp_of(key)]
	t.check(after[0] > before[0] or after[1] > before[1], "the weapon in hand gains mastery")
	t.check(player.buffs.active.has("drilled"), "and you are drilled for a while")
	t.check(settlers.drill(9001) != "", "but only once a day")
	t.equal(settlers.drill(9002), "", "and again the next day")
	t.check(settlers.elder_advice().length() > 10, "the elder has advice")
	var line := QuestBookDB.find(QuestBookDB.VILLAGE_LINE[0])
	t.equal(line.get("requires"), ["raids_settler_elder"], "the village quest line opens once an elder lives with you")
	for id: String in QuestBookDB.VILLAGE_LINE:
		t.check(not QuestBookDB.find(id).is_empty(), "the village quest %s exists" % id)
	settlers.load_data(saved)
	player.buffs.active.erase("drilled")


func test_villages_offer_every_trade(t: TestContext) -> void:
	var seen := {}
	for x in 60:
		var offer := Settlers.offer_for(Vector2i(x * 40, 17), 12345)
		t.check(Settlers.ROLES.has(offer["role"]), "a village offers a known trade")
		seen[offer["role"]] = true
		t.equal(Settlers.offer_for(Vector2i(x * 40, 17), 12345), offer, "the same person each time")
	t.check(seen.has("trainer") or seen.has("elder"), "some villages offer the new trades")
	t.check(seen.has("blacksmith") or seen.has("guard"), "and the old ones still")


func test_settlers_open_at_400(t: TestContext) -> void:
	t.equal(Unlocks.level_of("settlers"), 400, "settlers open at 400")
	Unlocks.everything_open = false
	t.check(not Unlocks.is_open_at("settlers", 399) and Unlocks.is_open_at("settlers", 400), "at 400, not 399")
	t.check(int(QuestBookDB.find("raids_settler_elder")["level"]) >= 400, "the settler quests wait for settlers to open")
	Unlocks.everything_open = true
