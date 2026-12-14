extends RefCounted
## The Handbook (a page for every feature, opening at its level) and the
## guided tutorial (every step names real keys and finishes some way).


func test_every_feature_has_a_page_at_its_level(t: TestContext) -> void:
	for feature: Dictionary in Unlocks.FEATURES:
		var entry := Handbook.page(feature["id"])
		t.check(not entry.is_empty(), "%s has a Handbook page" % feature["id"])
		if not entry.is_empty():
			t.equal(Handbook.level_of(feature["id"]), int(feature["level"]), "%s's page opens with it" % feature["id"])


func test_pages_are_unique_and_complete(t: TestContext) -> void:
	var seen := {}
	var last_level := 0
	for entry: Dictionary in Handbook.pages():
		var id := str(entry["id"])
		t.check(not seen.has(id), "page %s is listed once" % id)
		seen[id] = true
		t.check(str(entry.get("title", "")) != "", "page %s has a title" % id)
		t.check(not (entry.get("text", []) as Array).is_empty(), "page %s has text" % id)
		t.check(Handbook.icon(entry) != null, "page %s has an icon" % id)
		t.check(int(entry["level"]) >= last_level, "page %s is in level order" % id)
		last_level = int(entry["level"])
		var screen := str(entry.get("screen", ""))
		if screen != "":
			var found := false
			var screens: Array = (load("res://scripts/ui/menu_manager.gd") as GDScript).get_script_constant_map()["SCREENS"]
			for screen_entry: Dictionary in screens:
				found = found or screen_entry["id"] == screen
			t.check(found, "page %s opens a real screen (%s)" % [id, screen])
	for id: String in ["welcome", "parry", "hotbar", "professions", "fishing", "fishing_journal", "pets", "mounts", "settlers", "blood_moon", "milestones"]:
		t.check(seen.has(id), "the Handbook explains %s" % id)


func test_page_keys_are_real_actions(t: TestContext) -> void:
	var actions := {}
	for pair: Array in GameSettings.REBINDABLE:
		actions[pair[0]] = true
	for entry: Dictionary in Handbook.pages():
		for key: Array in entry.get("keys", []):
			t.check(actions.has(key[0]), "page %s's key %s can be rebound" % [entry["id"], key[0]])
		for line: String in (entry.get("text", []) as Array) + (entry.get("tips", []) as Array):
			_check_placeholders(t, line, actions, "page " + str(entry["id"]))


func test_tutorial_steps(t: TestContext) -> void:
	var actions := {}
	for pair: Array in GameSettings.REBINDABLE:
		actions[pair[0]] = true
	var ids := {}
	for step: Dictionary in Tutorial.STEPS:
		var id := str(step["id"])
		t.check(not ids.has(id), "tutorial step %s is unique" % id)
		ids[id] = true
		var finishes: bool = step.get("move", false) or step.get("gather", false) or step.get("craft", false) \
			or step.has("screen") or not (step.get("actions", []) as Array).is_empty()
		t.check(finishes, "tutorial step %s can be finished" % id)
		for action: String in step.get("actions", []):
			t.check(actions.has(action), "tutorial step %s listens for %s" % [id, action])
		_check_placeholders(t, str(step["text"]), actions, "tutorial step " + id)
	for id: String in ["move", "attack", "parry", "gather", "craft", "bag", "hotbar", "quests"]:
		t.check(ids.has(id), "the tutorial teaches %s" % id)


func _check_placeholders(t: TestContext, line: String, actions: Dictionary, where: String) -> void:
	var regex := RegEx.create_from_string("\\{([a-z_0-9]+)\\}")
	for found: RegExMatch in regex.search_all(line):
		t.check(actions.has(found.get_string(1)), "%s names a real key ({%s})" % [where, found.get_string(1)])
