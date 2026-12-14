extends RefCounted
## Five habits the game now keeps for you: eating when peckish, holding to
## keep gathering, finding things in your chests from the bag's search, a
## banner when a pinned recipe is ready, and a warning before the bag fills.


func _clear_foes(t: TestContext, main: Node) -> void:
	for node in main.get_tree().get_nodes_in_group("enemies"):
		node.queue_free()
	await t.frames(2)


func test_eats_from_slot_zero_when_peckish(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	await _clear_foes(t, main)
	var old := GameSettings.auto_eat
	t.check(Hotbar.is_food("bread"), "bread is food for slot 0")
	player.inventory.add(Item.create("bread", 3), false)
	t.equal(player.hotbar.assign(Hotbar.FOOD_SLOT, player.hotbar._stack("bread")), "", "bread goes in slot 0")
	var hunger := player.hunger
	hunger.fullness = Hunger.LOW + 0.1
	GameSettings.auto_eat = true
	t.check(not hunger.try_auto_eat(), "nothing is eaten while not peckish")
	hunger.fullness = Hunger.LOW * 0.5
	GameSettings.auto_eat = false
	t.check(not hunger.try_auto_eat(), "with the setting off nothing is eaten")
	GameSettings.auto_eat = true
	var before := player.inventory.count_of("bread")
	t.check(hunger.try_auto_eat(), "peckish with food in slot 0: it is eaten")
	t.check(hunger.fullness >= Hunger.LOW, "and the stomach fills")
	t.equal(player.inventory.count_of("bread"), before - 1, "one bread is used")
	# A foe close by stops a meal by itself.
	hunger.fullness = Hunger.LOW * 0.5
	player.buffs.remove("food")
	var spawner: EnemySpawner = main.get_node("Enemies")
	var enemy := spawner.spawn_at(player.position + Vector2(120, 0), 5)
	if not enemy.is_wild() and not enemy._at_peace():
		t.check(not hunger.try_auto_eat(), "no meal in the middle of a fight")
	enemy.queue_free()
	# An empty slot 0 eats nothing else from the bag.
	player.hotbar.slots[Hotbar.FOOD_SLOT - Hotbar.BELT_SIZE] = ""
	t.check(not hunger.try_auto_eat(), "with slot 0 empty, nothing else is eaten")
	GameSettings.auto_eat = old
	t.close_game()


func test_keep_gathering_moves_to_the_next_of_its_kind(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	await _clear_foes(t, main)
	var old := GameSettings.keep_gathering
	player.inventory.add(Item.create("worn_hatchet"), false)
	var first := ResourceNode.create("oak", Vector2i(3, 3), player.global_position + Vector2(20, 0))
	var second := ResourceNode.create("oak", Vector2i(4, 3), player.global_position + Vector2(-30, 0))
	var rock := ResourceNode.create("stone", Vector2i(5, 3), player.global_position + Vector2(0, 10))
	for node: ResourceNode in [first, second, rock]:
		main.add_child(node)
	await t.frames(1)
	var next := player.next_to_gather("tree", first)
	t.check(next != null and next != first and next.kind() == "tree", "the next tree in reach is found, not the rock")
	GameSettings.keep_gathering = true
	Input.action_press("attack")
	first.queue_free()
	player._keep_gathering(first, "tree")
	t.check(is_instance_valid(player.gather_target) and player.gather_target.kind() == "tree" and player.gather_target != first, "holding the button starts on the next tree")
	player._stop_gathering()
	Input.action_release("attack")
	player._keep_gathering(second, "tree")
	t.check(player.gather_target == null, "letting go stops it")
	GameSettings.keep_gathering = false
	Input.action_press("attack")
	player._keep_gathering(second, "tree")
	t.check(player.gather_target == null, "the setting turns it off")
	Input.action_release("attack")
	player._stop_gathering()
	GameSettings.keep_gathering = old
	for node: ResourceNode in [second, rock]:
		node.queue_free()
	t.close_game()


func test_bag_search_finds_things_in_chests(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var buildings: Node = main.get_node("Buildings")
	var near := {"id": 9101, "kind": "chest", "where": "world", "name": "Ore chest", "x": player.global_position.x + 60.0, "y": player.global_position.y, "items": [{"id": "copper_ore", "count": 34}]}
	var far := {"id": 9102, "kind": "chest", "where": "world", "x": player.global_position.x + 4400.0, "y": player.global_position.y, "items": [{"id": "copper_ore", "count": 50}, {"id": "stone", "count": 9}]}
	buildings.records.append(near)
	buildings.records.append(far)
	var found := Stash.find_everywhere(player, "copper")
	t.equal(found.size(), 2, "both chests holding copper ore are found")
	if found.size() == 2:
		t.check(found[0]["near"] and str(found[0]["chest"]).contains("Ore chest"), "the named chest close by comes first")
		t.equal(int(found[1]["count"]), 50, "with the far chest's count")
		t.check(str(found[1]["chest"]).contains("100 tiles"), "an unnamed chest says how far it is (%s)" % found[1]["chest"])
	t.check(Stash.find_everywhere(player, "").is_empty(), "no search, no list")
	var menus := main.get_node("Menus")
	menus.open("inventory")
	var bag: InventoryMenu = menus.get_menu("inventory")
	bag._search.text = "copper"
	bag.refresh()
	t.check(bag._chest_hint.visible and bag._chest_hint.text.contains("84"), "the bag's search shows 84 in your chests (%s)" % bag._chest_hint.text)
	bag._search.text = ""
	bag.refresh()
	t.check(not bag._chest_hint.visible, "and hides it when the search is cleared")
	menus.close()
	buildings.records.erase(near)
	buildings.records.erase(far)
	t.close_game()


func test_pinned_recipe_ready_banner(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var heads: HeadsUp = main.get_node("HeadsUp")
	player.inventory.items.clear()
	player.inventory.materials.clear()
	player.inventory.satchel_auto = false
	var banners: Array = []
	var note := func(title: String, _detail: String) -> void: banners.append(title)
	Events.announcement.connect(note)
	player.pinned_recipe = "crafting_table"
	t.check(not heads.check_pin(), "pinning says nothing by itself")
	player.inventory.add(Item.create("oak_wood", 6), false)
	t.check(not heads.check_pin(), "half the materials: not yet")
	player.inventory.add(Item.create("stone", 4), false)
	t.check(heads.check_pin(), "everything in the bag: the banner")
	t.check(banners.has("READY TO CRAFT"), "it reads Ready to Craft")
	t.check(not heads.check_pin(), "and it is said once")
	player.inventory.take("stone", 4)
	heads.check_pin()
	player.inventory.add(Item.create("stone", 4), false)
	t.check(heads.check_pin(), "ready again after being short says so again")
	player.pinned_recipe = ""
	Events.announcement.disconnect(note)
	t.close_game()


func test_bag_nearly_full_warning(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var heads: HeadsUp = main.get_node("HeadsUp")
	var old := GameSettings.bag_warning
	GameSettings.bag_warning = true
	heads._settled = true
	player.inventory.items.clear()
	player.inventory.satchel_auto = false
	heads.check_bag()
	var banners: Array = []
	var note := func(title: String, _detail: String) -> void: banners.append(title)
	Events.announcement.connect(note)
	var fill := player.inventory.capacity() - HeadsUp.BAG_SPACES
	for index in fill:
		player.inventory.add(LootGenerator.make_equipment(5, 0, "chestplate"), false)
	t.equal(banners.count("BAG NEARLY FULL"), 1, "one warning as the last ten spaces are reached")
	player.inventory.add(LootGenerator.make_equipment(5, 0, "chestplate"), false)
	t.equal(banners.count("BAG NEARLY FULL"), 1, "not again for every pickup after it")
	player.inventory.items.clear()
	player.inventory.changed.emit()
	for index in fill:
		player.inventory.add(LootGenerator.make_equipment(5, 0, "chestplate"), false)
	t.equal(banners.count("BAG NEARLY FULL"), 2, "once cleared out, it warns again")
	GameSettings.bag_warning = false
	player.inventory.items.clear()
	player.inventory.changed.emit()
	for index in fill:
		player.inventory.add(LootGenerator.make_equipment(5, 0, "chestplate"), false)
	t.equal(banners.count("BAG NEARLY FULL"), 2, "the setting turns it off")
	Events.announcement.disconnect(note)
	player.inventory.items.clear()
	GameSettings.bag_warning = old
	t.close_game()
