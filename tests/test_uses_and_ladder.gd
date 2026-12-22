extends RefCounted
## Ability slots show the uses they hold, and the Heartdeep's ladder pad no
## longer stands by the Sanctuary (its way in is the Sanctuary's waystone).


func test_no_ladder_pad_by_the_sanctuary(t: TestContext) -> void:
	var main: Node = await t.game()
	await t.frames(5)
	var ladders := 0
	for node: Node in main.get_tree().get_nodes_in_group("props"):
		if node is Prop and (node as Prop).prompt_text == "Look down the Heartdeep":
			ladders += 1
	t.equal(ladders, 0, "no ladder down the Heartdeep in the world")
	var structures: Node = main.get_node("Structures")
	t.check(not structures.has_method("heartdeep_shaft_cell"), "no spot is kept for it")


func test_heartdeep_is_entered_from_the_sanctuary_waystone(t: TestContext) -> void:
	var main: Node = await t.game()
	var stones: Waystones = main.get_node("Waystones")
	var menus := main.get_node("Menus")
	var was := stones.current
	stones.current = "sanctuary"
	menus.open("waystones")
	await t.frames(2)
	var menu: WaystoneMenu = menus.get_menu("waystones")
	var found := false
	for button: Node in menu._list.find_children("*", "Button", true, false):
		if (button as Button).text == "Go down":
			found = true
	t.check(found, "the Sanctuary's stone offers the way down")
	stones.current = "far_away"
	menu.refresh()
	await t.frames(2)
	var elsewhere := false
	for button: Node in menu._list.find_children("*", "Button", true, false):
		if (button as Button).text == "Go down" and not button.is_queued_for_deletion():
			elsewhere = true
	t.check(not elsewhere, "other stones do not")
	menus.close()
	stones.current = was


func test_slots_count_the_uses_they_hold(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var abilities := player.abilities
	var runner := abilities.runner
	# Every ability with charges stores more than one.
	var with_charges := 0
	for id: String in AbilityDB.ABILITIES:
		if AbilityDB.ABILITIES[id].has("charges"):
			with_charges += 1
			t.check(abilities.charges_of(id) > 1, "%s stores more than one use" % id)
	t.check(with_charges >= 5, "several moves hold charges (%d)" % with_charges)
	# The Charge Bank shows what it has stored.
	var bank_id := ""
	var step_id := ""
	for id: String in AbilityDB.ABILITIES:
		var shape := str(AbilityDB.ABILITIES[id].get("shape", ""))
		if shape == "charge_bank" and bank_id == "":
			bank_id = id
		if shape == "three_step" and step_id == "":
			step_id = id
	runner.bank = 0
	t.equal(runner.slot_count(bank_id), "0", "an empty bank shows 0")
	runner.bank = 5
	t.equal(runner.slot_count(bank_id), "5", "the bank shows its stored hits")
	runner.bank = 0
	# A Three-Step shows the step that comes next while it waits.
	t.equal(runner.slot_count(step_id), "", "nothing while no step waits")
	runner.steps[step_id] = 1
	abilities.open_recast(step_id, 2.0)
	t.check(runner.slot_count(step_id).begins_with("2/"), "the next step shows (%s)" % runner.slot_count(step_id))
	runner.steps.erase(step_id)
	abilities.close_recast(step_id)
	# Plain moves show nothing.
	t.equal(runner.slot_count("u_flash_step"), "", "charges are shown by the bar itself")


func test_the_bar_draws_uses_badges(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var abilities := player.abilities
	var was: Array = abilities.loadout.duplicate()
	var was_set := abilities.active_set
	abilities.active_set = 1
	abilities.assign(0, "u_flash_step")
	abilities.cooldowns.clear()
	abilities.charges_left.erase("u_flash_step")
	player.stamina.current = player.stamina.max_value
	abilities.use("u_flash_step")
	await t.frames(5)
	var bars := main.find_children("*", "ActionBar", true, false)
	t.check(not bars.is_empty(), "the bar is up")
	for bar: Node in bars:
		(bar as Control).queue_redraw()
	await t.frames(3)
	t.equal(abilities.charges_ready("u_flash_step"), 1, "one use left after the first")
	abilities.charges_left.erase("u_flash_step")
	abilities.cooldowns.clear()
	for index in was.size():
		abilities.loadout[index] = was[index]
	abilities.active_set = was_set
