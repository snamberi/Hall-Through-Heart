extends RefCounted
## The look round the screen (ScreenTour): every card names real keys and
## frames a real part of the screen, and a played tour frames each part,
## keeps the game paused, opens the Menu for its second half and gives the
## game back at the end.


func test_steps_are_complete(t: TestContext) -> void:
	var actions := {}
	for pair: Array in GameSettings.REBINDABLE:
		actions[pair[0]] = true
	var ids := {}
	var regex := RegEx.create_from_string("\\{([a-z_0-9]+)\\}")
	for step: Dictionary in ScreenTour.STEPS:
		var id := str(step["id"])
		t.check(not ids.has(id), "tour card %s is listed once" % id)
		ids[id] = true
		t.check(str(step.get("title", "")) != "", "tour card %s has a title" % id)
		for found: RegExMatch in regex.search_all(str(step["text"])):
			t.check(actions.has(found.get_string(1)), "tour card %s names a real key ({%s})" % [id, found.get_string(1)])
		for target: String in step.get("targets", []):
			if target.begins_with("hub:"):
				var screen := target.substr(4)
				t.check(screen == "window" or MenuHub.MAIN.has(screen) or MenuHub.GROUPS.any(func(group: Array) -> bool: return (group[1] as Array).has(screen)),
					"tour card %s frames a way in on the Menu (%s)" % [id, screen])
			else:
				t.check(target.begins_with("hud:"), "tour card %s frames the game screen or the Menu" % id)
	for id: String in ["status", "experience", "menu_button", "minimap", "tracker", "abilities", "hotbar", "menu", "inventory", "abilities_screen", "quests", "map", "evolution", "handbook", "settings"]:
		t.check(ids.has(id), "the tour shows %s" % id)
	t.check(ScreenTour.STEPS[0].get("targets", []).is_empty() and ScreenTour.STEPS[-1].get("targets", []).is_empty(), "the tour opens and closes on a card in the middle")
	t.check(Handbook.page("screen").get("tour", false), "the Handbook has a page that plays the tour again")


func test_a_played_tour(t: TestContext) -> void:
	var main := await t.game()
	var tree := main.get_tree()
	var tour: ScreenTour = main.get_node("ScreenTour")
	var menus: Node = main.get_node("Menus")
	var hud: Node = main.get_node("HUD")
	t.check(not tour.is_active(), "the tour waits to be asked while the tests run")
	for part: String in ["status", "experience", "menu", "abilities", "hotbar"]:
		t.check(hud.tour_rect(part).has_area(), "the game screen shows its %s" % part)
	# Earlier suites may leave a screen open or the game paused.
	await _clear_the_way(t, main)
	if (main.get_node("Player") as Player).is_dead():
		# A tour never shows over a death; an earlier suite left one.
		return
	tour.restart()
	for frame in 60:
		await t.frames(1)
		if tour._active:
			break
	t.check(tour._active, "a tour asked for begins (%s)" % _blockers(main))
	if not tour._active:
		return
	t.check(tree.paused, "the game waits while the tour shows")
	var seen := {}
	var view := main.get_viewport().get_visible_rect()
	for guard in ScreenTour.STEPS.size() + 2:
		if not tour._active:
			break
		await t.frames(3)
		var step: Dictionary = ScreenTour.STEPS[tour._index]
		var id := str(step["id"])
		seen[id] = true
		t.check(tree.paused, "still paused on %s" % id)
		var wants_menu := bool(step.get("menu", false))
		t.equal(menus.open_id() == "wheel", wants_menu, "the Menu is %s on %s" % ["open" if wants_menu else "closed", id])
		if not (step.get("targets", []) as Array).is_empty():
			t.check(tour._hole.has_area(), "%s frames its part" % id)
		var card := Rect2(tour._panel.position, tour._panel.size)
		t.check(view.encloses(card), "%s's card is on the screen" % id)
		if tour._hole.has_area() and str(step["id"]) != "menu":
			t.check(not card.intersects(tour._hole.grow(-ScreenTour.PAD)), "%s's card leaves its part in view" % id)
		tour.next()
	t.check(not tour._active, "the last card ends the tour")
	t.check(not tree.paused and not menus.is_open(), "the game is given back")
	for id: String in ["welcome", "status", "menu_button", "hotbar", "menu", "quests", "settings", "done"]:
		t.check(seen.has(id), "the tour showed %s" % id)
	t.check(bool(tour.save_data()["done"]), "a finished tour is saved as seen")
	# Back steps back, and Skip ends it at once.
	await _clear_the_way(t, main)
	tour.restart()
	for frame in 60:
		await t.frames(1)
		if tour._active:
			break
	tour.next()
	tour.next()
	var at := tour._index
	tour._go(tour._index - 1, -1)
	t.check(tour._index < at, "Back steps back")
	tour._finish()
	t.check(not tour._active and not tree.paused, "Skip tour gives the game back")


func _clear_the_way(t: TestContext, main: Node) -> void:
	var menus: Node = main.get_node("Menus")
	if menus.is_open():
		menus.close()
	if BuildPalette.on:
		(main.get_node("HUD")._palette as BuildPalette).toggle()
	main.get_tree().paused = false
	await t.frames(2)


## What keeps a tour from starting, in words, for a failing check.
func _blockers(main: Node) -> String:
	var found := PackedStringArray()
	var player: Player = main.get_node("Player")
	if main.get_tree().paused:
		found.append("paused")
	if player.is_dead():
		found.append("player dead")
	if BuildPalette.on:
		found.append("build mode")
	if (main.get_node("Menus") as Node).is_open():
		found.append("a menu open")
	var photo: Node = main.get_node_or_null("PhotoMode")
	if photo and photo.get("active"):
		found.append("photo mode")
	var cinematic: Node = main.get_node_or_null("Cinematic")
	if cinematic and cinematic.get("_busy"):
		found.append("a cinematic")
	return "nothing in the way" if found.is_empty() else ", ".join(found)
