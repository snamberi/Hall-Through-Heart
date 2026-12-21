class_name DeepMenu
extends GameMenu
## The Heartdeep's page, at its shaft just outside the Sanctuary: your deepest floor,
## runs and floors cleared, what waits below, and where a run may start.

var _body: VBoxContainer


func _build() -> void:
	content.add_theme_constant_override("separation", 10)
	var heading := UITheme.heading("THE HEARTDEEP", 30)
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(heading)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UITheme.card("card", 12))
	panel.custom_minimum_size = Vector2(760, 0)
	content.add_child(panel)
	_body = VBoxContainer.new()
	_body.add_theme_constant_override("separation", 8)
	panel.add_child(_body)


## The records board: the deepest floors reached by every hero on this
## computer, and by friends met in shared games (DeepRecords).
func _add_records() -> void:
	_body.add_child(UITheme.heading("Records", 20))
	var entries := DeepRecords.all()
	if entries.is_empty():
		_body.add_child(UITheme.paragraph("No one has gone down yet. Clear a floor to put your name here.", 730.0, 15, UITheme.DIM))
		return
	var me := DeepRecords.me()
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 24)
	grid.add_theme_constant_override("v_separation", 2)
	_body.add_child(grid)
	for heading: String in ["#", "Hero", "World", "Deepest floor"]:
		grid.add_child(UITheme.label(heading, 13, UITheme.DIM))
	for index in mini(entries.size(), 10):
		var entry: Dictionary = entries[index]
		var mine: bool = str(entry.get("who", "")) == me[0] and str(entry.get("world", "")) == me[1]
		var colour := UITheme.GOLD if mine else UITheme.TEXT
		grid.add_child(UITheme.label(str(index + 1), 15, colour))
		var who := str(entry.get("who", ""))
		if int(entry.get("level", 0)) > 0:
			who += "  (Lv %d)" % int(entry.get("level", 0))
		grid.add_child(UITheme.label(who, 15, colour))
		grid.add_child(UITheme.label(str(entry.get("world", "")), 15, UITheme.DIM))
		grid.add_child(UITheme.strong(str(entry.get("floor", 0)), 16, colour))
	_body.add_child(UITheme.label("Kept on this computer: every hero who has played here, and friends met in shared games.", 13, UITheme.DIM))


func _deep() -> HeartDeep:
	return player.get_parent().get_node("HeartDeep")


func refresh() -> void:
	for child in _body.get_children():
		child.queue_free()
	var deep := _deep()
	var stats := HBoxContainer.new()
	stats.add_theme_constant_override("separation", 40)
	_body.add_child(stats)
	@warning_ignore("integer_division")
	var next_boss := (deep.best_floor / HeartDeep.BOSS_EVERY + 1) * HeartDeep.BOSS_EVERY
	for pair: Array in [["Deepest floor", str(deep.best_floor) if deep.best_floor > 0 else "-"], ["Runs", str(deep.runs)],
			["Floors cleared", str(deep.floors_cleared)], ["Monster level, floor 1", str(deep.level_at(1))], ["Next boss floor", str(next_boss)]]:
		var cell := VBoxContainer.new()
		cell.add_theme_constant_override("separation", 0)
		stats.add_child(cell)
		cell.add_child(UITheme.label(pair[0], 14, UITheme.DIM))
		cell.add_child(UITheme.strong(pair[1], 20, UITheme.GOLD))
	_body.add_child(UITheme.rule())
	_add_records()
	_body.add_child(UITheme.rule())
	_body.add_child(UITheme.heading("Below", 20))
	var lines: Array = [
		["Every floor", "Monsters %d levels stronger than the floor above, and more of them; elites grow common, champions from floor 10." % HeartDeep.LEVELS_PER_FLOOR],
		["Every 5th floor", "A guardian, one more monster affix (up to %d), a new land below, and a hoard." % HeartDeep.MAX_AFFIXES],
		["Every 10th floor", "A world boss holds the floor. Clear it and you may start your next run just below it."],
		["The hoard", "Gear that grows rarer with depth (mythic too), Heart and Rift Shards, runes, uniques, set pieces, and now and then an Orb of Awakening."],
	]
	for line: Array in lines:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 10)
		_body.add_child(row)
		var badge := UITheme.badge(line[0], "info")
		badge.custom_minimum_size.x = 130.0
		row.add_child(badge)
		row.add_child(UITheme.paragraph(line[1], 590.0, 15, UITheme.DIM))
	_body.add_child(UITheme.rule())
	_body.add_child(UITheme.paragraph("There is no clock. Clear a floor and the stairs open beside the way out: go down, or climb out with what you carry. Pick up what lies on the ground before you go down; it stays behind. Falling ends the run, and your deepest floor is kept.", 730.0, 15, UITheme.TEXT))
	for start: int in deep.start_floors():
		var label := "Go down from floor 1" if start == 1 else "Start below your deepest boss, at floor %d" % start
		var enter := UITheme.primary_button(label, func() -> void:
			player.get_parent().get_node("Menus").close()
			deep.start(start)
		, 730.0)
		enter.disabled = player.is_dead() or player.indoors
		enter.tooltip_text = "" if not enter.disabled else "Come back to the Sanctuary first."
		_body.add_child(enter)
