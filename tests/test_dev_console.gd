extends RefCounted
## Dev mode's command console: each command does what it says.


func test_dev_console_commands(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var console: DevConsole = main.get_node("DevConsole")
	var world: World = main.get_node("World")
	t.check(console.run("/tp 40 -25"), "tp to tiles works")
	t.check(world.world_to_cell(player.global_position) == Vector2i(40, -25), "and lands on them")
	t.check(console.run("tp ~5 ~0"), "relative tp works")
	t.check(world.world_to_cell(player.global_position) == Vector2i(45, -25), "and steps from where you stand")
	t.check(console.run("locate village"), "locate finds a village")
	t.check(MapMenu.waypoint != null, "and sets the map waypoint")
	t.check(console.run("tp village"), "tp to the nearest village")
	t.check(not console.run("summon not_a_monster"), "an unknown monster is refused")
<<<<<<< HEAD
	# Count husks, not every enemy: others nearby may wander off or despawn
	# in the same frame.
	var husks := func() -> int:
		return main.get_tree().get_nodes_in_group("enemies").filter(func(e: Node) -> bool:
			return e is Enemy and (e as Enemy).enemy_id == "husk").size()
	var before: int = husks.call()
	t.check(console.run("summon husk 10 elite 3"), "summon works")
	await main.get_tree().process_frame
	t.check(int(husks.call()) >= before + 3, "three monsters came")
=======
	# Counted by who is new: monsters left far behind by the jumps above may
	# be let go in the same frame.
	var before := main.get_tree().get_nodes_in_group("enemies")
	t.check(console.run("summon husk 10 elite 3"), "summon works")
	await main.get_tree().process_frame
	var came := main.get_tree().get_nodes_in_group("enemies").filter(func(e: Node) -> bool: return not e in before)
	t.check(came.size() >= 3, "three monsters came")
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
	t.check(console.run("kill 30"), "kill works")
	var boss_id: String = BossDB.BOSSES.keys()[0]
	t.check(console.run("boss %s 50" % boss_id), "a boss can be summoned")
	var gold := player.inventory.gold
	t.check(console.run("gold 500") and player.inventory.gold == gold + 500, "gold is added")
	var iron := player.inventory.count_of("iron_ore")
	t.check(console.run("give iron_ore 40"), "give works")
	t.check(player.inventory.count_of("iron_ore") >= iron + 40, "and the items arrive")
	t.check(console.run("level 300") and player.leveling.level == 300, "level is set")
	t.check(player.attributes.unspent >= 299 * Leveling.STAT_POINTS_PER_LEVEL, "with the points those levels give")
	t.check(console.run("god on") and player.health.take_damage(50.0) == 0.0, "god mode takes no damage")
	console.run("god off")
	t.check(player.health.take_damage(1.0) > 0.0, "and off again it does")
	t.check(console.run("time midnight"), "time is set")
	t.check(console.run("weather Thunderstorm") and DevConsole.forced_weather == "Thunderstorm", "weather is forced")
	t.check(console.run("weather ash storm") and DevConsole.forced_weather == "Ash storm", "two-word weather works")
	console.run("weather auto")
	t.check(DevConsole.forced_weather == "", "and given back")
	t.check(console.options_for("summon", 0).has("husk"), "monsters complete with Tab")
	t.check(console.options_for("give", 0).has("iron_ore"), "items complete with Tab")
	t.check(console.options_for("locate", 0).has("dungeon"), "places complete with Tab")
	t.check(not console.run("nonsense"), "an unknown command is refused")
	t.check(console.run("help"), "help lists the commands")


func test_menu_hub_opens_screens(t: TestContext) -> void:
	var main := await t.game()
	var menus: Node = main.get_node("Menus")
	menus.open_wheel()
	await main.get_tree().process_frame
	var hub: MenuHub = menus._hub
	t.check(hub.visible, "the menu key opens the hub")
	var player: Player = main.get_node("Player")
	player.attributes.grant_points(1)
	hub.refresh()
	t.check(hub._points.visible, "points to spend are shown, leading to the Character screen")
	(hub._buttons["inventory"] as Button).pressed.emit()
	t.check(menus.open_id() == "inventory", "a main tile opens its screen")
	menus.open_wheel()
	(hub._buttons["crafting"] as Button).pressed.emit()
	t.check(menus.open_id() == "crafting", "crafting has a screen of its own")
	menus.open_wheel()
	(hub._buttons["codex"] as Button).pressed.emit()
	t.check(menus.open_id() == "codex" or menus.open_id() == "progression", "a grouped button opens its screen")
	menus.open_wheel()
	hub._press("exit")
	t.check(not menus.is_open(), "the door closes the menu")
