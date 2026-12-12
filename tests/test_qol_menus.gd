extends RefCounted


func test_loadout_names_in_inventory(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var menus := main.get_node("Menus")
	menus.open("inventory")
	var bag: InventoryMenu = menus.get_menu("inventory")
	t.check(bag._rename_set.disabled, "empty loadouts cannot be renamed")
	bag._use_set(0, true)
	t.equal(bag._set_buttons[0].text, "Set 1", "an unnamed set keeps its numbered label")
	bag._rename_set.pressed.emit()
	await t.frames(2)
	var popups := bag.find_children("*", "PopupPanel", false, false)
	t.check(not popups.is_empty(), "the Rename button opens the editor")
	if popups.is_empty():
		return
	var popup := popups.back() as PopupPanel
	var form := popup.get_child(0)
	var slots := form.find_children("*", "OptionButton", false, false)[0] as OptionButton
	var field := form.find_children("*", "LineEdit", false, false)[0] as LineEdit
	t.equal(slots.get_selected_id(), 0, "the saved loadout is selected")
	t.equal(field.get_signal_connection_list("text_submitted").size(), 1, "the editor accepts Enter")
	field.text = "  Cave gear  "
	field.text_submitted.emit(field.text)
	t.equal(bag._set_buttons[0].text, "Cave gear", "submitting a name updates the loadout row")
	bag._use_set(0, true)
	player.loadouts.load_data(player.loadouts.save_data())
	t.equal(player.loadouts.name_of(0), "Cave gear", "a name survives overwriting and reloading the set")
	player.loadouts.rename_set(0, " ")
	t.equal(player.loadouts.name_of(0), "Set 1", "clearing the name restores the default")
	menus.close()


func test_crafting_material_sources_and_batch_totals(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var buildings: Buildings = main.get_node("Buildings")
	var menus := main.get_node("Menus")
	player.inventory.items.clear()
	player.inventory.materials = {"oak_wood|0": 2}
	player.inventory.add(Item.create("oak_wood"), false)
	var near := {"id": 9003, "kind": "chest", "where": buildings.current_place(), "x": player.position.x + 40, "y": player.position.y, "items": [{"id": "oak_wood", "count": 2}, {"id": "stone", "count": 4}]}
	var far := {"id": 9004, "kind": "chest", "where": buildings.current_place(), "x": player.position.x + 5000, "y": player.position.y, "items": [{"id": "oak_wood", "count": 20}]}
	buildings.records.append_array([near, far])
	menus.open("professions")
	var craft: ProfessionsMenu = menus.get_menu("professions")
	craft._selected = "building"
	craft._recipe = RecipeDB.find("crafting_table")
	craft.refresh()
	await t.frames(2)
	var labels := craft._needs.get_child(0).find_children("*", "Label", false, false)
	t.check(labels.any(func(label: Node) -> bool: return label.text == "Bag 1  ·  Satchel 2  ·  Nearby chests 2"), "ingredients show counts from each source")
	t.check(labels.any(func(label: Node) -> bool: return label.text.contains("1 short")), "a missing ingredient shows its shortage")
	t.equal(craft._craft.tooltip_text, "Need 1 more Oak Wood.", "the blocked action gives an exact missing amount")
	craft._recipe = RecipeDB.find("torch")
	craft.refresh()
	t.equal(craft._craft_all.text, "Craft all (15 items)", "five torch batches show their fifteen items")
	craft._craft_all.pressed.emit()
	t.equal(player.inventory.count_of("torch"), 15, "Craft All produces the displayed items")
	buildings.records.erase(near)
	buildings.records.erase(far)
	menus.close()


func test_shop_unit_price_and_duplicate_warning(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var menus := main.get_node("Menus")
	var npc := Npc.new()
	main.add_child(npc)
	npc._stock_period = npc._period()
	var potion := {"item": Item.create("health_potion"), "price": 12, "endless": true}
	var whistle := {"item": Item.create("pony_whistle"), "price": 300, "endless": false}
	npc.stock.assign([potion, whistle])
	player.inventory.add_gold(1000)
	player.inventory.add(Item.create("pony_whistle"))
	var shop: ShopMenu = menus.get_menu("shop")
	shop.npc = npc
	menus.open("shop")
	shop._choose(potion["item"], potion["price"], false, potion)
	shop._set_quantity(3)
	t.check(shop._deal.text.contains("36 gold (12 each)"), "a bulk quote shows both total and unit price")
	var gold := player.inventory.gold
	shop._action.pressed.emit()
	t.equal(player.inventory.gold, gold - 36, "a repeatable ware buys at the quoted price")
	await t.frames(2)
	var card := shop._wares.get_child(1) as Button
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_RIGHT
	click.pressed = true
	gold = player.inventory.gold
	card.gui_input.emit(click)
	t.equal(player.inventory.gold, gold, "the first attempt holds gold on duplicate wares")
	t.check(shop._action.text.begins_with("Buy anyway") and shop._message.text.contains("already own"), "the warning offers explicit confirmation")
	shop._action.pressed.emit()
	t.equal(player.inventory.gold, gold - 300, "confirming spends gold once")
	t.equal(player.inventory.bag_count_of("pony_whistle"), 2, "confirming delivers the duplicate")
	menus.close()
	npc.queue_free()
	t.close_game()


func test_settings_search_finds_and_hides_rows(t: TestContext) -> void:
	var panel := SettingsPanel.new()
	t.tree.root.add_child(panel)
	await t.frames(2)
	t.check(SettingsPanel.matches("graphics bloom glow", "glow bloom"), "every word of a search must match, in any order")
	t.check(not SettingsPanel.matches("audio music", "music fog"), "a word that is nowhere fails the match")
	panel._search.text = "minimap"
	panel._apply_search()
	var shown := 0
	for entry: Dictionary in panel._entries:
		if (entry["nodes"][0] as Control).visible:
			shown += 1
			t.equal(entry["tab"], "Interface", "the minimap row is on Interface")
	t.equal(shown, 1, "only the minimap row shows")
	t.equal(panel._current, "Interface", "the panel moves to the tab that has the result")
	t.check(panel._tab_buttons["Audio"].disabled, "tabs with nothing found are greyed")
	t.check(not panel._tab_buttons["Interface"].disabled, "the tab with the result is not")
	panel._search.text = "dodge"
	panel._apply_search()
	t.equal(panel._current, "Controls", "a key binding is found by its action's name")
	panel._search.text = "volume"
	panel._apply_search()
	t.equal(panel._current, "Audio", "a word in a setting's name finds it")
	panel._search.text = "zzzz nothing"
	panel._apply_search()
	t.check(panel._no_match.visible, "a search with no result says so")
	panel._search.text = ""
	panel._apply_search()
	for entry: Dictionary in panel._entries:
		for node: Control in entry["nodes"]:
			if not node.visible:
				t.check(false, "clearing the search shows every row again")
				break
	for tab in SettingsPanel.TABS:
		t.check(not panel._tab_buttons[tab].disabled, "and no tab stays greyed")
	panel.queue_free()
	await t.frames(1)


func test_crafting_table_opens_its_own_screen(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var buildings: Buildings = main.get_node("Buildings")
	var menus := main.get_node("Menus")
	buildings.place("table", player.global_position + Vector2(50, 40), "crafting_table")
	var record: Dictionary = buildings.records.back()
	await t.frames(2)
	buildings._use(player, record)
	t.equal(menus.open_id(), "crafting_table", "using a crafting table opens its own screen, not Professions")
	var bench: CraftingTableMenu = menus.get_menu("crafting_table")
	player.inventory.items.clear()
	player.inventory.materials = {}
	player.inventory.add(Item.create("oak_wood", 2), false)
	var torches := player.inventory.count_of("torch")
	bench._search.text = "torch"
	bench._open_category("all")
	t.check(not bench._shown.is_empty() and bench._shown[0]["id"] == "torch", "the bench search finds the torch")
	t.equal(bench._recipe.get("id", ""), "torch", "the first match is laid on the bench")
	t.equal(bench._parts.get_child_count(), 1, "the torch's one ingredient is laid out")
	bench._step(1)
	t.equal(bench._quantity, 2, "two batches can be chosen with two oak wood")
	bench._craft.pressed.emit()
	t.equal(player.inventory.count_of("torch") - torches, 6, "crafting two batches makes six torches")
	bench._ready_box.button_pressed = true
	t.check(bench._shown.is_empty(), "with no wood left, only-what-I-can-make hides the torch")
	bench._ready_box.button_pressed = false
	bench._search.text = ""
	bench._open_category("cooking")
	t.check(bench._shown.all(func(r: Dictionary) -> bool: return r["profession"] == "cooking"), "a trade lists only its own recipes")
	menus.close()
	menus.open("professions")
	t.equal(menus.open_id(), "professions", "the Professions screen still opens by itself")
	menus.close()
	buildings.take_down(record)


func test_select_mode_ends_after_acting_on_marked_items(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var menus := main.get_node("Menus")
	menus.open("inventory")
	var bag: InventoryMenu = menus.get_menu("inventory")
	var first := Item.create("rusty_sword")
	var second := Item.create("rusty_sword")
	player.inventory.add(first)
	player.inventory.add(second)
	bag._toggle_picking()
	bag._marked.assign([first, second])
	bag._discard_selected()
	bag._discard_selected()
	t.check(not first in player.inventory.items and not second in player.inventory.items, "discarding throws away every marked item")
	t.check(not bag._picking, "select mode turns off once the marked items are gone")
	t.equal(bag._pick_toggle.text, "Select", "the toggle reads Select again")
	menus.close()

	var npc := Npc.new()
	main.add_child(npc)
	npc._stock_period = npc._period()
	var shop: ShopMenu = menus.get_menu("shop")
	shop.npc = npc
	menus.open("shop")
	var spare := Item.create("rusty_sword")
	player.inventory.add(spare)
	shop._picking = true
	shop._bag_grid.marked.assign([spare])
	shop._sell_all_marked()
	t.check(not spare in player.inventory.items, "selling marked items sells them")
	t.check(not shop._picking, "select mode turns off at the merchant after selling")
	menus.close()
	npc.queue_free()
	t.close_game()
