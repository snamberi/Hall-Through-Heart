extends RefCounted


func test_settings_and_map_navigation(t: TestContext) -> void:
	var main := await t.game()
	var menus := main.get_node("Menus")
	var old_tab := GameSettings.settings_tab
	menus.open("settings")
	var panel: SettingsPanel = menus.get_menu("settings").content.get_child(0)
	panel._tab_buttons["Graphics"].pressed.emit()
	var saved: Variant = JSON.parse_string(FileAccess.get_file_as_string(GameSettings.PATH))
	t.check(saved is Dictionary and saved.get("settings_tab") == "Graphics", "the chosen tab persists in settings")
	var other := SettingsPanel.new()
	main.add_child(other)
	t.check(other._pages["Graphics"].visible, "a new settings panel restores the tab")
	other.queue_free()
	GameSettings.remember_settings_tab(old_tab)
	menus.open("map")
	var map: MapMenu = menus.get_menu("map")
	var centered := map._center
	map._center += Vector2(20, 30)
	var home := InputEventKey.new()
	home.keycode = KEY_HOME
	home.pressed = true
	map._input(home)
	t.equal(map._center, centered, "Home recenters the open map")
	map._pin_name.grab_focus()
	map._center += Vector2(20, 30)
	map._input(home)
	t.check(map._center != centered, "Home still edits text while a pin name has focus")
	menus.close()


func test_comparison_and_recipe_pin(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var menus := main.get_node("Menus")
	var old_slot := player.equipment.get_item("weapon_2")
	var worn := Item.create("sword")
	player.equipment.equipped["weapon_2"] = worn
	var candidate := Item.create("sword")
	player.inventory.add(candidate)
	menus.open("inventory")
	var bag: InventoryMenu = menus.get_menu("inventory")
	var button: Button = bag._bag_buttons[player.inventory.items.find(candidate)]
	button.mouse_entered.emit()
	t.check(not candidate.fresh, "inspecting existing New items marks them seen")
	t.check(bag._tip._worn == null or not bag._tip._worn.visible, "inventory starts with one tooltip")
	var shift := InputEventKey.new()
	shift.keycode = KEY_SHIFT
	shift.pressed = true
	Input.parse_input_event(shift)
	await t.frames(2)
	t.check(bag._tip._worn != null and bag._tip._worn.visible, "holding Shift reveals equipped comparison")
	shift = shift.duplicate()
	shift.pressed = false
	Input.parse_input_event(shift)
	await t.frames(2)
	t.check(bag._tip._worn == null or not bag._tip._worn.visible, "releasing Shift hides the comparison card")
	player.inventory.remove(candidate)
	if old_slot == null:
		player.equipment.equipped.erase("weapon_2")
	else:
		player.equipment.equipped["weapon_2"] = old_slot
	menus.open("professions")
	var professions: ProfessionsMenu = menus.get_menu("professions")
	var recipes := RecipeDB.for_profession("cooking")
	professions._recipe = recipes[1]
	professions._pin.pressed.emit()
	await t.frames(2)
	var rows := professions._list.get_children().filter(func(node: Node) -> bool: return node is Button)
	var first: Button = rows[0]
	t.check(first.get_children().any(func(node: Node) -> bool: return node is Label and node.text == RecipeDB.display_name(recipes[1])), "the pinned recipe is first in its list")
	player.pinned_recipe = ""
	menus.close()


func test_resource_warnings_and_combat_highlights(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var old_stamina := player.stamina.current
	player.stamina.current = 0.0
	t.check(not player.abilities.use("u_flash_step", 0), "an empty stamina pool prevents casting")
	t.check(player.abilities.cost_warning(0, "u_flash_step").a > 0.0, "the failed slot gets a resource warning")
	t.equal(player.abilities.cost_warning(1, "u_flash_step").a, 0.0, "another slot stays quiet")
	player.stamina.current = old_stamina
	var old_bonus := player.inventory.bonus_slots
	player.inventory.bonus_slots = -Inventory.BASE
	var old_items := player.inventory.items.duplicate()
	for i in player.inventory.capacity():
		player.inventory.items.append(Item.create("sword"))
	var pickup := Pickup.create(player, Item.create("sword"))
	main.add_child(pickup)
	pickup.position = player.position
	pickup._collect()
	t.check(not pickup.is_queued_for_deletion() and pickup._blocked_left > 0.0, "a full bag keeps the pickup on the ground")
	t.check(player._pickup_warning_until > Time.get_ticks_msec(), "the full-bag cue is rate limited across pickups")
	player.inventory.items.assign(old_items)
	player.inventory.bonus_slots = old_bonus
	pickup.queue_free()
	var old_mode := GameSettings.combat_text
	GameSettings.combat_text = "highlights"
	var holder := Node2D.new()
	main.add_child(holder)
	DamageNumber.spawn(holder, Vector2.ZERO, 14, Color.WHITE, false, 100)
	DamageNumber.spawn(holder, Vector2.ZERO, 15, Color.WHITE, false, 100)
	DamageNumber.spawn(holder, Vector2.ZERO, 3, Color.WHITE, true, 100)
	DamageNumber.spawn_heal(holder, Vector2.ZERO, 8)
	var numbers: Array = holder.get_children().map(func(node: Node) -> String: return node.text)
	t.equal(numbers, ["15", "3!", "+8"], "highlights show significant damage, crits and healing")
	GameSettings.combat_text = "off"
	DamageNumber.spawn_heal(holder, Vector2.ZERO, 8)
	t.equal(holder.get_child_count(), 3, "Off hides healing numbers too")
	GameSettings.combat_text = old_mode
	holder.queue_free()


func test_tracked_quest_distance_is_read_only(t: TestContext) -> void:
	var main := await t.game()
	var book: QuestBook = main.get_node("QuestBook")
	var original_waypoint: Variant = MapMenu.waypoint
	var waypoint := Vector2(123, 456)
	MapMenu.waypoint = waypoint
	t.check(book.tracked_distance("lesson_magic") > 0, "fixed quest destinations report their distance")
	t.equal(book.tracked_distance("lesson_farming"), -1, "quests without a destination omit distance")
	var structures: Structures = main.get_node("Structures")
	var world: World = main.get_node("World")
	var player: Player = main.get_node("Player")
	var chunk := world.cell_to_chunk(world.world_to_cell(player.global_position))
	var previous: Dictionary = structures._sites.get(chunk, {})
	structures._sites[chunk] = {"kind": "dojo", "cell": world.world_to_cell(player.global_position) + Vector2i(1, 0)}
	t.equal(book.tracked_distance("lesson_combat_styles"), 1, "a discovered site can be tracked without opening the map")
	structures._sites[chunk] = previous
	t.equal(MapMenu.waypoint, waypoint, "reading quest distance does not replace the player's waypoint")
	MapMenu.waypoint = original_waypoint
