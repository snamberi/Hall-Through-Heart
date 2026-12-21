extends Control
## The short list of quests on the game screen, under the minimap: the
## ones tracked in the Quest Book (or the next story quests), then any
## warden jobs.

var _player: Player
var _book: QuestBook
## The panel as last drawn, in this control's own space (empty when
## nothing is shown); the screen tour frames it.
var drawn_panel := Rect2()


func setup(player: Player) -> void:
	_player = player
	player.quests.changed.connect(queue_redraw)
	player.inventory.changed.connect(queue_redraw)
	player.pinned_changed.connect(queue_redraw)
	GameSettings.changed.connect(queue_redraw)


func _process(_delta: float) -> void:
	if Engine.get_process_frames() % (6 if _book and not _book.flashed.is_empty() else 30) == 0:
		queue_redraw()


## What to show: [title, [[objective text, have, need], ...], tracked].
func _lines() -> Array:
	var result: Array = []
	# A recipe pinned from the crafting screen: what it still needs (the
	# bag, the satchel and your chests nearby all count).
	if _player.pinned_recipe != "":
		var recipe := RecipeDB.find(_player.pinned_recipe)
		if not recipe.is_empty():
			var steps: Array = []
			for item_id: String in recipe["inputs"]:
				steps.append([str(ItemDB.ITEMS[item_id]["name"]), mini(Stash.available(_player, item_id), int(recipe["inputs"][item_id])), int(recipe["inputs"][item_id])])
			var made_id: String = recipe.get("equipment", recipe.get("item", ""))
			result.append(["Craft: " + str(ItemDB.ITEMS.get(made_id, {}).get("name", "something")), steps.slice(0, 4), true])
	# The oath sworn, with its countdown.
	var oaths: Oaths = _player.get_parent().get_node_or_null("Oaths")
	if oaths:
		var ribbon := oaths.ribbon()
		if not ribbon.is_empty():
			result.append(ribbon)
	var caravans: Caravans = _player.get_parent().get_node_or_null("Caravans")
	if caravans:
		var escorting := caravans.ribbon()
		if not escorting.is_empty():
			result.append(escorting)
	# Saint Lull's, while its story is under way.
	var lull: Node = _player.get_parent().get_node_or_null("SaintLull")
	if lull:
		var story: Array = lull.tracker_lines()
		if not story.is_empty():
			result.append(story)
	if _book == null:
		_book = _player.get_parent().get_node_or_null("QuestBook")
	if _book:
		var ids: Array = _book.tracked.duplicate()
		var chosen: bool = not ids.is_empty()
		if ids.is_empty():
			for quest in QuestBookDB.all():
				if quest["chapter"] == "main" and _book.is_open(quest["id"]):
					ids.append(quest["id"])
				if ids.size() >= 2:
					break
		for id: String in ids:
			var quest := QuestBookDB.find(id)
			if quest.is_empty() or _book.is_done(id):
				continue
			var steps: Array = []
			var index := 0
			for objective: Dictionary in quest["objectives"]:
				# A step that just moved on glows for a moment.
				var lit: bool = Time.get_ticks_msec() - int(_book.flashed.get("%s:%d" % [id, index], -99999)) < 1600
				steps.append([_book.describe(objective), _book.progress(objective), _book.goal(objective), lit])
				index += 1
			var title: String = quest["title"]
			if quest.get("lesson", false):
				title = "Lesson: " + title
			var distance := _book.tracked_distance(id) if chosen else -1
			result.append([title, steps.slice(0, 3), chosen, distance])
	for quest in _player.quests.active.slice(0, 2):
		var objective: Dictionary = quest["objective"]
		result.append([quest["title"], [[QuestDB.describe_objective(objective), quest["progress"], objective["count"]]], false])
	return result


var _plate := UITheme.hud_plate()


## A panel under the minimap: each quest's title by a diamond (filled gold
## when you chose to track it), and its steps with tick boxes and counts.
func _draw() -> void:
	drawn_panel = Rect2()
	if _player == null:
		return
	if GameSettings.tracker_mode == "off":
		return
	var entries := _lines().slice(0, 4)
	if entries.is_empty():
		return
	# Compact: each quest is one line, its title and how many steps are done.
	var compact: bool = GameSettings.tracker_mode == "compact"
	var font := UITheme.get_theme().default_font
	var bold := UITheme.bold()
	const WIDTH := 280.0
	const LINE := 19.0
	var height := 10.0
	for entry: Array in entries:
		height += 22.0 + (0.0 if compact else (entry[1] as Array).size() * LINE + 6.0)
	var top := 248.0 if GameSettings.show_minimap else 14.0
	height += 12.0
	var panel := Rect2(size.x - WIDTH - 10.0, top, WIDTH, height)
	drawn_panel = panel
	# The gold HUD frame, as round the minimap.
	draw_style_box(_plate, panel)
	var y := top + 14.0
	var first := true
	for entry: Array in entries:
		if not first:
			# A thin gold rule between quests.
			draw_rect(Rect2(panel.position.x + 16.0, y - 4.0, WIDTH - 32.0, 1.0), Color(UITheme.METAL, 0.5))
		first = false
		var marker := Vector2(panel.position.x + 20.0, y + 9.0)
		var diamond := PackedVector2Array([marker + Vector2(0, -6), marker + Vector2(6, 0), marker + Vector2(0, 6), marker + Vector2(-6, 0)])
		draw_colored_polygon(diamond, UITheme.GOLD if entry[2] else Color(0.179, 0.136, 0.100))
		draw_polyline(diamond + PackedVector2Array([diamond[0]]), UITheme.GOLD, 1.5)
		var tally := ""
		if compact:
			var met := (entry[1] as Array).filter(func(step: Array) -> bool: return step[1] >= step[2]).size()
			tally = "%d / %d" % [met, (entry[1] as Array).size()]
		if entry.size() > 3 and int(entry[3]) >= 0:
			var distance := "%s tiles" % InventoryMenu._thousands(int(entry[3]))
			tally = distance if tally.is_empty() else "%s  ·  %s" % [tally, distance]
		var tally_width := font.get_string_size(tally, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x if tally != "" else 0.0
		var title_room := WIDTH - 36.0 - tally_width - (6.0 if tally != "" else 0.0)
		draw_string_outline(bold, Vector2(panel.position.x + 32.0, y + 15.0), entry[0], HORIZONTAL_ALIGNMENT_LEFT, title_room, 15, 3, Color(0, 0, 0, 0.7))
		draw_string(bold, Vector2(panel.position.x + 32.0, y + 15.0), entry[0], HORIZONTAL_ALIGNMENT_LEFT, title_room, 15, UITheme.HEADING)
		if tally != "":
			draw_string(font, Vector2(panel.end.x - 16.0 - tally_width, y + 15.0), tally, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, UITheme.GOLD)
		if compact:
			y += 22.0
			continue
		y += 22.0
		for step: Array in entry[1]:
			var done: bool = step[1] >= step[2]
			if step.size() > 3 and step[3]:
				draw_rect(Rect2(panel.position.x + 8.0, y, WIDTH - 16.0, LINE - 1.0), Color(UITheme.GOLD, 0.18))
			var box := Rect2(panel.position.x + 16.0, y + 2.0, 12.0, 12.0)
			draw_rect(box.grow(1.0), Color("2a1606"))
			draw_rect(box, Color(0.083, 0.063, 0.047))
			draw_rect(box, Color("e0a640") if not done else UITheme.GOOD, false, 1.0)
			if done:
				draw_polyline(PackedVector2Array([box.position + Vector2(2, 6), box.position + Vector2(5, 9), box.position + Vector2(10, 1)]), UITheme.GOOD, 2.0)
			var color := UITheme.DIM if done else UITheme.TEXT
			var count := "%d / %d" % [mini(step[1], step[2]), step[2]]
			var count_width := font.get_string_size(count, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
			draw_string_outline(font, Vector2(panel.position.x + 36.0, y + 13.0), step[0], HORIZONTAL_ALIGNMENT_LEFT, WIDTH - 56.0 - count_width, 14, 3, Color(0, 0, 0, 0.6))
			draw_string(font, Vector2(panel.position.x + 36.0, y + 13.0), step[0], HORIZONTAL_ALIGNMENT_LEFT, WIDTH - 56.0 - count_width, 14, color)
			draw_string(font, Vector2(panel.end.x - 16.0 - count_width, y + 13.0), count, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, UITheme.GOOD if done else UITheme.GOLD)
			y += LINE
		y += 6.0
