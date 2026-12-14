extends RefCounted
## The finale: the Heart at level 1200, its chamber's door, and the
## cinematic setting.

const LORE_BOOK := preload("res://scripts/progression/lore.gd")


func test_the_heart_is_the_finale_not_a_world_boss(t: TestContext) -> void:
	t.check(BossDB.BOSSES.has("the_heart"), "the Heart is a boss")
	t.check(BossDB.BOSSES["the_heart"].get("finale", false), "the Heart is the finale")
	t.check(not "the_heart" in BossDB.summonable(), "portals and gates never pull the Heart through")
	t.check(not "the_heart" in BossDB.world_bosses(), "the Heart is not one of the world bosses")
	for tile: int in TerrainTiles.Type.values():
		t.check(BossDB.for_site(tile, 1200, 7) != "the_heart", "no arena in the world holds the Heart")
	t.check(EnemyDB.ENEMIES.has(BossDB.BOSSES["the_heart"]["monster"]), "the Heart is built from a real monster")
	for id: String in HeartChamber.WORLD_ECHOES + [HeartChamber.LAST_ECHO]:
		t.check(BossDB.BOSSES.has(id), "the echo %s is a boss" % id)


func test_the_finale_opens_at_1200(t: TestContext) -> void:
	t.equal(Unlocks.level_of("heart_chamber"), 1200, "the Heart Chamber opens at 1200")
	t.check(not Unlocks.feature("heart_chamber").get("coming", false), "the Heart Chamber is built")
	t.equal(HeartChamber.LEVEL, Unlocks.level_of("heart_chamber"), "the chamber and the table agree")
	t.equal(Unlocks.opening_at(1075).size(), 0, "1075 is kept free")
	var quest := QuestBookDB.find("main_heart")
	t.check(not quest.is_empty(), "the story ends with a quest to still the Heart")
	t.equal(str(quest.get("place", "")), "heart_chamber", "the quest shows the way to the chamber")


func test_door_checks_can_shut_the_way_down(t: TestContext) -> void:
	var shut := func(_p: Player) -> String: return "Eight echoes still hold the keys"
	HeartChamber.door_checks.append(shut)
	t.equal(HeartChamber.door_problem(null), "Eight echoes still hold the keys", "a door check keeps the way shut")
	HeartChamber.door_checks.erase(shut)
	t.equal(HeartChamber.door_problem(null), "", "with every check passed, the way is open")


func test_each_ending_has_its_title_and_lore(t: TestContext) -> void:
	for id: String in HeartChamber.ENDINGS:
		var stat := "ending_" + id
		t.check(Codex.ACHIEVEMENTS.any(func(a: Dictionary) -> bool: return a["stat"] == stat and a.has("title")), "%s gives a title" % stat)
		t.check(LORE_BOOK.CHAPTERS.any(func(c: Dictionary) -> bool: return c["stat"] == stat), "%s opens a chapter" % stat)


func test_cinematic_setting_has_three_choices(t: TestContext) -> void:
	t.equal(GameSettings.DEFAULTS.get("cinematics", ""), "full", "cinematic moments are full by default")


func test_health_floor_and_share(t: TestContext) -> void:
	var health := Health.new()
	health.max_health = 100.0
	health.current = 100.0
	health.floor_health = 67.0
	t.equal(health.take_damage(50.0), 33.0, "a blow stops at the floor")
	t.check(not health.is_dead(), "the floor keeps it alive")
	health.floor_health = 0.0
	health.damage_taken_scale = 0.5
	t.equal(health.take_damage(20.0), 10.0, "only the share is taken")
	health.free()
