extends RefCounted

const SharedWorld := preload("res://scripts/net/net_world.gd")


class CapturedReferee extends WorldReferee:
	var notices: Array = []

	func _tell(peer: int, kind: String, data: Variant, _from: int = 1, _reliable: bool = true) -> void:
		notices.append([peer, kind, data])


class CapturedSociety extends SocietyHost:
	var notices: Array = []

	func _tell(peer: int, _who: String, kind: String, data: Dictionary) -> void:
		notices.append([peer, kind, data])


func test_recipe_sources_favorites_and_meal_replacement(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var menus: Node = main.get_node("Menus")
	player.inventory.take("oak_wood", player.inventory.bag_count_of("oak_wood"))
	menus.open("professions")
	var screen: ProfessionsMenu = menus.get_menu("professions")
	screen._selected = "building"
	screen._recipe = RecipeDB.find("torch")
	t.check(not player.recipe_sources.has("oak_wood"), "an undiscovered ingredient source stays hidden")
	player.remember_recipe_source("oak_wood", "Gather in Withered Fields")
	screen.refresh()
	var labels := screen._needs.find_children("*", "Label", true, false)
	t.check(labels.any(func(line: Label) -> bool: return "Gather in Withered Fields" in line.text), "the ingredient row shows its discovered source")
	player.pinned_recipe = "bandage"
	screen._favorite.pressed.emit()
	screen._tabs["favorites"].pressed.emit()
	t.equal(player.favorite_recipes, ["torch"], "the star adds an accessible favorite")
	t.equal(player.pinned_recipe, "bandage", "HUD tracking is independent of favorites")
	t.check((player.save_data()["favorite_recipes"] as Array).has("torch"), "favorites are saved")
	menus.close()

	var tart := Item.create("roast_venison")
	var stew := Item.create("bear_stew")
	player.inventory.add(tart)
	player.inventory.add(stew)
	t.equal(player.use_item(tart), "", "using food without a current meal is immediate")
	var preview := player.use_item(stew)
	t.check("Roast Venison" in preview and "Bear Stew" in preview and "Use again" in preview, "the first press previews both meals")
	t.equal(player.inventory.count_of("bear_stew"), 1, "preview leaves the new meal in the bag")
	t.equal(player.use_item(stew), "", "a second use replaces the active meal")
	t.equal(player.buffs.active["food_meal"]["item"], "bear_stew", "the new course is active")
	t.close_game()


func test_chest_preview_and_quality_sounds(t: TestContext) -> void:
	var lines := OverlayHUD.chest_preview({"kind": "chest", "name": "Garden", "items": [{"id": "wheat", "count": 8},
		{"id": "wheat", "count": 4}, {"id": "stone", "count": 5}, {"id": "coal", "count": 3}, {"id": "bone", "count": 1}]})
	t.equal(lines, ["Garden", "Wheat ×12", "Stone ×5", "Coal ×3"] as PackedStringArray, "the hover card shows the chest name and its three most common items")
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var last_setting := GameSettings.loot_quality_sound
	Pickup._last_quality_cue = -1000
	GameSettings.loot_quality_sound = true
	for quality in [4, 5]:
		var gear := Item.create("sword")
		gear.rarity = quality
		var pickup := Pickup.create(player, gear)
		pickup.position = player.global_position + Vector2(100, 0)
		main.add_child(pickup)
		t.equal(Pickup._last_quality_rarity, quality, "the quality cue responds to legendary and mythic drops")
		pickup.queue_free()
	var last := Pickup._last_quality_cue
	GameSettings.loot_quality_sound = false
	var rare := Item.create("sword")
	rare.rarity = 5
	var silent := Pickup.create(player, rare)
	silent.position = player.global_position
	main.add_child(silent)
	t.equal(Pickup._last_quality_cue, last, "turning the cue off keeps the next drop quiet")
	GameSettings.loot_quality_sound = last_setting
	t.close_game()


func test_party_pins_are_private_temporary_and_saveable(t: TestContext) -> void:
	var main := await t.game()
	var clans := Clans.current
	var who := clans.my_name()
	var society := CapturedSociety.new()
	Net.roster = {1: {"name": who}, 7: {"name": "Rook"}, 8: {"name": "Moss"}}
	society.parties.parties = {"test": {"id": "test", "leader": who, "members": [who, "Rook"]}}
	var tile := Vector2i(22, 28)
	t.equal(society.request("party_pin", {"tile": tile, "name": "Iron vein"}, who, 1), "", "the party request is accepted")
	t.check(society.notices.any(func(note: Array) -> bool: return note[0] == 7 and note[1] == "party_pin"), "the teammate receives the pin")
	t.check(not society.notices.any(func(note: Array) -> bool: return note[0] == 8), "someone outside the party does not receive it")
	clans.parties = society.parties.parties.duplicate(true)
	clans._on_note("party_pin", {"tile": tile, "name": "Iron vein", "from": "Rook"})
	var menus: Node = main.get_node("Menus")
	menus.open("map")
	var map: MapMenu = menus.get_menu("map")
	map._focus_party_pin()
	t.equal(map._picked["tile"], tile, "Party pins opens the marker on the map")
	var original := MapMenu.pins.size()
	map._toggle_pin()
	t.equal(MapMenu.pins.size(), original + 1, "saving a copy creates a personal pin")
	clans.shared_pins["Rook"]["until"] = 0
	t.check(clans.visible_party_pins().is_empty(), "temporary party pins expire")
	t.check(MapMenu.pin_at(tile) >= 0, "the saved copy stays")
	menus.close()
	Net.roster.clear()
	society.free()
	t.close_game()


func test_party_hud_and_locked_boss_scaling(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var spawner: EnemySpawner = main.get_node("Enemies")
	var here := player.global_position
	var boss := spawner.spawn_at(here + Vector2(100, 0), 9, Enemy.Rank.MINIBOSS, "crag_golem")
	Net.roster = {1: {"name": "Host"}, 7: {"name": "Rook"}, 8: {"name": "Moss"}}
	Net._note_place(7, {"p": here + Vector2(132, 0), "hp": 40.0, "mhp": 60.0, "ik": ""})
	Net._note_place(8, {"p": here, "hp": 65.0, "mhp": 90.0, "ik": "Other cave"})
	var rows := OverlayHUD.party_rows({"members": ["Host", "Rook", "Moss"]}, "Host", "", here)
	t.equal(rows[0]["hp"], 40.0, "party HP shows the latest state")
	t.equal(rows[0]["distance"], 3, "the distance is shown in tiles")
	t.check(rows[1]["elsewhere"], "a different instance is dimmed")
	var shared := SharedWorld.new()
	shared._player = player
	shared._instances = main.get_node("Instances")
	SharedWorld.current = shared
	var base := boss.health.max_health
	boss.lock_boss_health()
	t.equal(boss.boss_participant_count, 2, "only nearby players in the encounter instance contribute to scaling")
	t.check(is_equal_approx(boss.health.max_health, base * 1.55), "two players increase the boss's health once")
	Net.places.erase(7)
	boss.lock_boss_health()
	t.check(is_equal_approx(boss.health.max_health, base * 1.55), "a participant leaving does not shrink this attempt")
	SharedWorld.current = null
	shared.free()
	Net.places.clear()
	Net.roster.clear()
	t.close_game()


func test_referee_rewards_support_and_respects_boss_loot_reservations(t: TestContext) -> void:
	var society := CapturedSociety.new()
	var referee := CapturedReferee.new()
	t.tree.root.add_child(society)
	t.tree.root.add_child(referee)
	referee.society = society
	Net.roster = {1: {"name": "Host"}, 7: {"name": "Healer"}, 8: {"name": "Guard"}, 9: {"name": "Control"}, 10: {"name": "Damage"}}
	society.parties.parties = {"test": {"id": "test", "leader": "Host", "members": ["Host", "Healer", "Guard", "Control", "Damage"]}}
	for peer: int in Net.roster:
		Net.places[peer] = {"p": Vector2(peer * 8, 0), "i": "", "dead": false}
	var spot := Vector2(84, 0)
	referee.handle("reg", {"id": 115, "p": spot, "i": "", "spec": {"r": Enemy.Rank.BOSS}}, 1)
	referee.handle("encounter_credit", {"id": 115, "who": 10, "action": "damage", "share": 0.1}, 1)
	referee.handle("encounter_credit", {"id": 115, "who": 9, "action": "control", "share": 0.12}, 1)
	referee.handle("encounter_support", {"who": 7, "action": "healing", "share": 0.18}, 1)
	referee.handle("encounter_support", {"action": "guard", "share": 0.16, "source": spot}, 8)
	referee.handle("died", {"id": 115, "killer": 1, "info": {"xp": 100, "rank": "boss"}}, 1)
	var rewarded: Array = referee.notices.filter(func(row: Array) -> bool: return row[1] == "encounter_reward")
	t.equal(rewarded.size(), 4, "meaningful damage and all three support contributions earn encounter credit")
	t.check(rewarded.all(func(row: Array) -> bool: return row[2]["boss"] and row[2]["xp"] > 0), "credited allies earn XP and their own boss shard")
	t.equal(WorldReferee.earned_share({"healing": 0.01}), 0.0, "tiny contributions are below the credit threshold")

	referee.handle("lreg", {"id": 901, "data": {"item": {"id": "heart_shard"}, "recipient": 7}}, 7)
	referee.handle("ltake", {"id": 901}, 8)
	t.check(referee.loot.has(901) and referee.notices.back()[1] == "lwait", "another player cannot take a reserved drop")
	referee.handle("ltake", {"id": 901}, 7)
	t.check(not referee.loot.has(901) and referee.notices[-1][1] == "lyes", "the intended recipient can collect immediately")
	referee.handle("lreg", {"id": 902, "data": {"item": {"id": "heart_shard"}, "recipient": 7}}, 7)
	referee.loot[902]["reserved_until"] = Time.get_unix_time_from_system() - 1.0
	referee.handle("ltake", {"id": 902}, 8)
	t.check(not referee.loot.has(902), "after expiry any nearby player can collect it")
	society.queue_free()
	referee.queue_free()
	Net.places.clear()
	Net.roster.clear()
