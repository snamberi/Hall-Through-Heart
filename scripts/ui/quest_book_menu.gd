class_name QuestBookMenu
extends GameMenu
## The Quest Book: a bar along the top (the views, the chapter to look at,
## search), every quest as a node on a large map (drag to move, scroll or
## the buttons to zoom), and the chosen quest's story, objectives and
## rewards on the right.

const STEP := Vector2(66.0, 84.0)
const NODE := 44.0
const BIG := 58.0
const ZOOM_MIN := 0.25
const ZOOM_MAX := 1.6
## Chapters laid out to the right and left of the Main Story, in order.
const RIGHT: Array[String] = ["lessons", "combat", "magic", "classes", "equipment", "raids", "legends", "side"]
const LEFT: Array[String] = ["crafting", "mining", "farming", "fishing", "hunting", "exploration", "dead"]
## The colour of the chapter being read (each category has its own).
var PURPLE := Color("e0b860")
const LOCKED := Color(0.32, 0.31, 0.38)

static var _layout: Dictionary = {}
static var _roots: Dictionary = {}
static var _bounds: Dictionary = {}

var _book: QuestBook
var _canvas: Control
var _chapter_pick: OptionButton
var _zoom_label: Label
var _progress_label: Label
var _progress_bar: ProgressBar
var _details: VBoxContainer
var _picture: TextureRect
var _picture_back: PanelContainer
var _title: Label
var _chapter_label: Label
var _text: Label
var _objectives: VBoxContainer
var _rewards: HFlowContainer
var _status: Label
var _track: Button

var _list_scroll: ScrollContainer
var _list: VBoxContainer
var _crumb: Label
var _quest_search: LineEdit
var _view_buttons: Dictionary = {}
var _tabs: VBoxContainer
var _tab_buttons: Dictionary = {}
var _map_tools: Array[Control] = []
## "map" shows the chapters as trees; "list" shows everything open now.
var _view := "pages"

var _chapter := "main"
var _selected := ""
var _hover := ""
var _zoom := 0.6
var _center := Vector2.ZERO
var _dragging := false
var _drag_moved := 0.0
var _textures: Dictionary = {}


var _map_button: Button


func _build() -> void:
	title = "Quest Book"
	content.add_theme_constant_override("separation", 8)
	# Along the top: the three ways to read the book, and the search.
	var top_bar := HBoxContainer.new()
	top_bar.add_theme_constant_override("separation", 8)
	content.add_child(top_bar)
	for view: Array in [["pages", "Chapters", 41], ["list", "Open now", 40], ["map", "Tree", 28]]:
		var view_button := UITheme.tab(view[1], func() -> void: _set_view(view[0]), 136.0)
		view_button.custom_minimum_size.y = 36.0
		view_button.icon = ItemDB.icon(view[2])
		view_button.expand_icon = false
		view_button.add_theme_constant_override("icon_max_width", 22)
		top_bar.add_child(view_button)
		_view_buttons[view[0]] = view_button
	# The chapter picker stays for anything that reads it, unseen: the
	# chapters are the column on the left.
	_chapter_pick = OptionButton.new()
	_chapter_pick.visible = false
	for chapter in QuestBookDB.CHAPTERS:
		_chapter_pick.add_icon_item(QuestBookDB.icon_texture(chapter["icon"]), chapter["name"])
	top_bar.add_child(_chapter_pick)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top_bar.add_child(gap)
	_quest_search = UITheme.search_box("Search quests...", 300.0, func() -> void:
		_view = "list" if _quest_search.text.strip_edges() != "" else "pages"
		refresh()
	)
	top_bar.add_child(_quest_search)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	content.add_child(row)

	# Left: every part of the book, with how much of it is done, and the
	# whole book's progress underneath.
	var left_panel := UITheme.section_panel()
	row.add_child(left_panel)
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 8)
	left_panel.add_child(left)
	var chapters_scroll := ScrollContainer.new()
	chapters_scroll.custom_minimum_size = Vector2(226, 0)
	chapters_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	chapters_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	left.add_child(chapters_scroll)
	_tabs = VBoxContainer.new()
	_tabs.add_theme_constant_override("separation", 4)
	_tabs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	chapters_scroll.add_child(_tabs)
	for chapter in QuestBookDB.CHAPTERS:
		var id: String = chapter["id"]
		var tab := Button.new()
		tab.toggle_mode = true
		tab.custom_minimum_size = Vector2(212, 36)
		tab.pressed.connect(func() -> void: _open_page(id))
		UITheme.sounds(tab)
		_tabs.add_child(tab)
		var picture := TextureRect.new()
		picture.texture = QuestBookDB.icon_texture(chapter["icon"])
		picture.position = Vector2(8, 6)
		picture.size = Vector2(24, 24)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tab.add_child(picture)
		var name_label := UITheme.label(chapter["name"], 15)
		name_label.position = Vector2(40, 7)
		name_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tab.add_child(name_label)
		var count := UITheme.label("", 14, UITheme.GOLD)
		count.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
		count.offset_left = -70.0
		count.offset_right = -10.0
		count.offset_top = 8.0
		count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		count.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tab.add_child(count)
		_tab_buttons[id] = {"button": tab, "count": count, "name": name_label, "color": chapter["color"]}
	var progress_box := VBoxContainer.new()
	progress_box.add_theme_constant_override("separation", 3)
	left.add_child(progress_box)
	_progress_label = UITheme.label("", 14)
	progress_box.add_child(_progress_label)
	_progress_bar = ProgressBar.new()
	_progress_bar.show_percentage = false
	_progress_bar.custom_minimum_size = Vector2(212, 10)
	var fill_style := StyleBoxFlat.new()
	fill_style.bg_color = Color("d9a441")
	_progress_bar.add_theme_stylebox_override("fill", fill_style)
	var back_style := StyleBoxFlat.new()
	back_style.bg_color = Color(0.092, 0.070, 0.051)
	back_style.border_color = Color("8a683a")
	back_style.set_border_width_all(1)
	_progress_bar.add_theme_stylebox_override("background", back_style)
	progress_box.add_child(_progress_bar)

	# The map, under a line that says where you are and what the marks mean.
	var map_frame := UITheme.section_panel()
	map_frame.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(map_frame)
	var map_box := VBoxContainer.new()
	map_box.add_theme_constant_override("separation", 6)
	map_frame.add_child(map_box)
	var where := HBoxContainer.new()
	where.add_theme_constant_override("separation", 14)
	map_box.add_child(where)
	_crumb = UITheme.strong("", 15, PURPLE.lightened(0.35))
	_crumb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_crumb.clip_text = true
	where.add_child(_crumb)
	for entry: Array in [["open", "Current path"], ["done", "Completed"], ["locked", "Locked"]]:
		where.add_child(_legend(entry[0], entry[1]))
	var map_stack := Control.new()
	map_stack.custom_minimum_size = Vector2(590, 424)
	map_stack.size_flags_vertical = Control.SIZE_EXPAND_FILL
	map_box.add_child(map_stack)
	_canvas = Control.new()
	_canvas.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_canvas.custom_minimum_size = Vector2(590, 424)
	_canvas.clip_contents = true
	_canvas.mouse_filter = Control.MOUSE_FILTER_STOP
	_canvas.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_canvas.draw.connect(_draw_map)
	_canvas.gui_input.connect(_on_map_input)
	_canvas.mouse_exited.connect(func() -> void:
		_hover = ""
		_canvas.queue_redraw()
	)
	map_stack.add_child(_canvas)
	_list_scroll = ScrollContainer.new()
	_list_scroll.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_list_scroll.custom_minimum_size = Vector2(590, 424)
	_list_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_list_scroll.visible = false
	map_stack.add_child(_list_scroll)
	_list = VBoxContainer.new()
	_list.add_theme_constant_override("separation", 6)
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list_scroll.add_child(_list)

	# Details.
	var right := UITheme.section_panel()
	right.custom_minimum_size = Vector2(290, 0)
	row.add_child(right)
	_details = VBoxContainer.new()
	_details.add_theme_constant_override("separation", 6)
	right.add_child(_details)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 10)
	_details.add_child(top)
	_picture_back = PanelContainer.new()
	_picture_back.custom_minimum_size = Vector2(84, 84)
	top.add_child(_picture_back)
	_picture = TextureRect.new()
	_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_picture.custom_minimum_size = Vector2(76, 76)
	_picture_back.add_child(_picture)
	var heading := VBoxContainer.new()
	heading.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(heading)
	_title = UITheme.heading("", 19)
	_title.autowrap_mode = TextServer.AUTOWRAP_WORD
	_title.custom_minimum_size = Vector2(160, 0)
	heading.add_child(_title)
	_chapter_label = UITheme.label("", 14, PURPLE.lightened(0.25))
	heading.add_child(_chapter_label)
	_text = UITheme.label("", 14)
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD
	_text.custom_minimum_size = Vector2(256, 0)
	_details.add_child(_text)
	_details.add_child(_rule())
	_details.add_child(_purple_heading("Objectives"))
	_objectives = VBoxContainer.new()
	_objectives.add_theme_constant_override("separation", 3)
	_details.add_child(_objectives)
	_details.add_child(_rule())
	_details.add_child(_purple_heading("Rewards"))
	_rewards = HFlowContainer.new()
	_rewards.add_theme_constant_override("h_separation", 10)
	_rewards.add_theme_constant_override("v_separation", 4)
	_rewards.custom_minimum_size = Vector2(256, 0)
	_details.add_child(_rewards)
	var spacer := Control.new()
	spacer.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_details.add_child(spacer)
	_status = UITheme.label("", 14, UITheme.DIM)
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD
	_status.custom_minimum_size = Vector2(256, 0)
	_details.add_child(_status)
	_track = UITheme.primary_button("Track quest", func() -> void:
		if _selected != "":
			_book.toggle_track(_selected)
			_show_details()
	, 256.0)
	_details.add_child(_track)
	_map_button = UITheme.button("Show on map", func() -> void:
		if _selected != "" and _book.show_on_map(_selected) != null:
			Events.announcement.emit("", "Marked on your map")
	, 256.0)
	_map_button.tooltip_text = "Set a waypoint to the nearest place for this quest, or the way out to land of its level."
	_details.add_child(_map_button)

	# Under the tree: where to look and how close.
	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 6)
	map_box.add_child(bar)
	var focus := UITheme.button("Focus active", _recentre, 112.0)
	focus.tooltip_text = "Centre on the quest you can work on now, close enough to read."
	bar.add_child(focus)
	var fit := UITheme.button("Fit chapter", func() -> void: _fit_chapter(), 104.0)
	fit.tooltip_text = "Pull back until the whole chapter is in view."
	bar.add_child(fit)
	bar.add_child(_small_button("−", "Zoom out", func() -> void: _set_zoom(_zoom / 1.25, _canvas.size / 2.0)))
	_zoom_label = UITheme.label("", 15)
	_zoom_label.custom_minimum_size = Vector2(52, 0)
	_zoom_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_zoom_label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bar.add_child(_zoom_label)
	bar.add_child(_small_button("+", "Zoom in", func() -> void: _set_zoom(_zoom * 1.25, _canvas.size / 2.0)))
	var hint := UITheme.label("Drag to move · scroll to zoom", 14, UITheme.DIM)
	hint.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bar.add_child(hint)
	# The zoom and focus tools only mean anything on the tree.
	_map_tools.append(bar)


func _rule() -> ColorRect:
	var rule := ColorRect.new()
	rule.color = Color(0.4, 0.3, 0.55, 0.6)
	rule.custom_minimum_size = Vector2(256, 1)
	return rule


func _purple_heading(text: String) -> Label:
	var label := UITheme.heading(text, 16)
	label.add_theme_color_override("font_color", PURPLE.lightened(0.2))
	return label


## One entry of the key above the map: a small sample of a state and its name.
func _legend(state: String, text: String) -> HBoxContainer:
	var box := HBoxContainer.new()
	box.add_theme_constant_override("separation", 5)
	var sample := Control.new()
	sample.custom_minimum_size = Vector2(18, 18)
	sample.draw.connect(func() -> void:
		var rect := Rect2(2, 2, 14, 14)
		sample.draw_rect(rect, Color(0.17, 0.13, 0.26) if state == "open" else Color(0.18, 0.15, 0.1) if state == "done" else Color(0.154, 0.117, 0.086))
		sample.draw_rect(rect, PURPLE.lightened(0.3) if state == "open" else Color(0.98, 0.8, 0.38) if state == "done" else Color(0.44, 0.42, 0.52), false, 2.0)
		if state == "done":
			sample.draw_polyline(PackedVector2Array([Vector2(5, 9), Vector2(8, 12), Vector2(13, 5)]), Color(0.75, 1.0, 0.65), 2.0)
		elif state == "locked":
			sample.draw_texture_rect(UITheme.lock_texture(), Rect2(3, 3, 12, 12), false, Color(0.8, 0.8, 0.86))
	)
	box.add_child(sample)
	box.add_child(UITheme.label(text, 14, UITheme.DIM))
	return box


func _small_button(text: String, tip: String, action: Callable) -> Button:
	var button := UITheme.button(text, action, 38.0)
	button.custom_minimum_size = Vector2(38, 38)
	button.tooltip_text = tip
	return button


func _set_view(view: String) -> void:
	_view = view
	refresh()


func open_entry(id: String) -> void:
	var quest := QuestBookDB.find(id)
	if not quest.is_empty():
		_selected = id
		_focus_chapter(quest["chapter"], false)


func refresh() -> void:
	for view: String in _view_buttons:
		(_view_buttons[view] as Button).set_pressed_no_signal(view == _view)
	if _canvas:
		_canvas.visible = _view == "map"
		_list_scroll.visible = _view != "map"
		for tool in _map_tools:
			tool.visible = _view == "map"
	if _book == null:
		_book = player.get_parent().get_node("QuestBook")
		_book.changed.connect(refresh_if_open)
		_ensure_layout()
		# Open close in on what can be worked on now, not on the whole tree.
		_chapter = _first_open_chapter()
		_selected = _book.tracked[0] if not _book.tracked.is_empty() and _book.is_open(_book.tracked[0]) else _first_open_in(_chapter)
		_focus_quest(_selected)
	for index in QuestBookDB.CHAPTERS.size():
		var chapter: Dictionary = QuestBookDB.CHAPTERS[index]
		var id: String = chapter["id"]
		_chapter_pick.set_item_text(index, "%s   %d/%d" % [chapter["name"], _book.count_done(id), _book.count_all(id)])
		if id == _chapter:
			_chapter_pick.select(index)
	PURPLE = QuestBookDB.chapter_color(_chapter)
	var done := _book.count_done()
	var total := _book.count_all()
	_progress_label.text = "Whole book: %d%%   ·   %d / %d" % [roundi(100.0 * done / maxf(total, 1)), done, total]
	_progress_bar.max_value = total
	_progress_bar.value = done
	_zoom_label.text = "%d%%" % roundi(_zoom * 100.0)
	if _selected == "" or QuestBookDB.find(_selected).is_empty():
		_selected = _first_open_in(_chapter)
	var chosen := QuestBookDB.find(_selected)
	_crumb.text = "%s  /  %s" % [QuestBookDB.chapter_name(_chapter), chosen["title"]] if not chosen.is_empty() else QuestBookDB.chapter_name(_chapter)
	_show_details()
	_canvas.queue_redraw()
	for id: String in _tab_buttons:
		var entry: Dictionary = _tab_buttons[id]
		var showing: bool = _view == "pages" and id == _chapter
		(entry["button"] as Button).set_pressed_no_signal(showing)
		(entry["count"] as Label).text = "%d / %d" % [_book.count_done(id), _book.count_all(id)]
		(entry["name"] as Label).add_theme_color_override("font_color", entry["color"] if showing else UITheme.TEXT)
	if _quest_search.text.strip_edges() != "":
		_fill_search()
	elif _view == "list":
		_fill_list()
	elif _view == "pages":
		_fill_page()


# --- a page of the book: one category

func _open_page(chapter: String) -> void:
	_chapter = chapter
	_view = "pages"
	_quest_search.text = ""
	var open := _first_open_in(chapter)
	_selected = open if open != "" else _selected
	refresh()


func _fill_page() -> void:
	for child in _list.get_children():
		child.queue_free()
	var done := _book.count_done(_chapter)
	var total := _book.count_all(_chapter)
	_list.add_child(_section("%s   ·   %d / %d" % [QuestBookDB.chapter_name(_chapter), done, total], "Quests complete themselves the moment their goals are met."))
	if _chapter == "main":
		_fill_story()
		return
	var open: Array[Dictionary] = []
	var locked: Array[Dictionary] = []
	var waiting: Array[Dictionary] = []
	var finished: Array[Dictionary] = []
	for quest in QuestBookDB.all():
		if quest["chapter"] != _chapter:
			continue
		match _book.state(quest["id"]):
			"open":
				open.append(quest)
			"done":
				finished.append(quest)
			"waiting":
				waiting.append(quest)
			_:
				locked.append(quest)
	waiting.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a["level"]) < int(b["level"]))
	_list.add_child(_section("Open now  (%d)" % open.size(), ""))
	if open.is_empty():
		_list.add_child(UITheme.label("   Nothing open here yet: finish what comes before.", 13, UITheme.DIM))
	for quest in open:
		_list.add_child(_quest_row(quest))
	if not waiting.is_empty():
		_list.add_child(_section("Opens with your level  (%d)" % waiting.size(), "Ready to go once you reach the level each needs."))
		for quest in waiting.slice(0, 8):
			_list.add_child(_small_row(quest, "waiting"))
		if waiting.size() > 8:
			_list.add_child(UITheme.label("   ...and %d more further on." % (waiting.size() - 8), 13, UITheme.DIM))
	if not locked.is_empty():
		_list.add_child(_section("Still to come  (%d)" % locked.size(), "These open as the quests before them are done."))
		for quest in locked.slice(0, 6):
			_list.add_child(_small_row(quest, "locked"))
		if locked.size() > 6:
			_list.add_child(UITheme.label("   ...and %d more further on." % (locked.size() - 6), 13, UITheme.DIM))
	if not finished.is_empty():
		_list.add_child(_section("Completed  (%d)" % finished.size(), ""))
		for quest in finished:
			_list.add_child(_small_row(quest, "done"))


## The Main Story, chapter by chapter: each opens once the one before it is
## finished; those not yet reached stay sealed.
func _fill_story() -> void:
	var reached := true
	for index in QuestBookDB.STORY.size():
		var part: Array = QuestBookDB.STORY[index]
		var ids: Array = part[1]
		var finished := 0
		for id: String in ids:
			if _book.state(id) == "done":
				finished += 1
		var number: String = QuestBookDB.ROMAN[index]
		if not reached:
			var sealed := _row_panel(false)
			var line := HBoxContainer.new()
			line.add_theme_constant_override("separation", 10)
			sealed.add_child(line)
			var lock := TextureRect.new()
			lock.texture = UITheme.lock_texture()
			lock.custom_minimum_size = Vector2(20, 20)
			lock.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			lock.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
			line.add_child(lock)
			line.add_child(UITheme.strong("Chapter %s   ·   sealed" % number, 15, UITheme.DIM))
			line.add_child(UITheme.label("Finish Chapter %s to open it." % QuestBookDB.ROMAN[index - 1], 13, UITheme.DIM))
			_list.add_child(sealed)
			continue
		var complete := finished == ids.size()
		if complete and index < QuestBookDB.STORY.size() - 1:
			# A finished chapter folds to one line.
			var folded := _row_panel(false)
			folded.add_child(UITheme.strong("✔  Chapter %s:  %s   ·   all %d done" % [number, part[0], ids.size()], 15, UITheme.GOOD))
			_list.add_child(folded)
			continue
		_list.add_child(_section("Chapter %s:  %s   %s" % [number, part[0], "· complete" if complete else "%d / %d" % [finished, ids.size()]], ""))
		for id: String in ids:
			var quest := QuestBookDB.find(id)
			match _book.state(id):
				"open":
					_list.add_child(_quest_row(quest))
				"done":
					_list.add_child(_small_row(quest, "done"))
				"waiting":
					_list.add_child(_small_row(quest, "waiting"))
				_:
					_list.add_child(_small_row(quest, "locked"))
		reached = complete


## A quest on one line: done (ticked) or still to come (locked).
func _small_row(quest: Dictionary, state: String) -> PanelContainer:
	var id: String = quest["id"]
	var panel := _row_panel(id == _selected)
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	panel.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			_selected = id
			refresh()
	)
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 10)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(line)
	var icon := TextureRect.new()
	icon.texture = _texture(quest["icon"])
	icon.modulate = QuestBookDB.icon_tint(quest["icon"]) * (Color.WHITE if state == "done" else Color(0.5, 0.5, 0.55))
	icon.custom_minimum_size = Vector2(24, 24)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	line.add_child(icon)
	var title := UITheme.strong(("✔  " if state == "done" else "") + str(quest["title"]), 14, UITheme.GOOD if state == "done" else UITheme.DIM)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.add_child(title)
	if state == "waiting":
		line.add_child(UITheme.badge("Level %d" % int(quest["level"]), "gold"))
	elif state == "locked":
		line.add_child(UITheme.label("after " + ", ".join(quest["requires"].map(func(r: String) -> String: return str(QuestBookDB.find(r).get("title", r)))), 12, UITheme.DIM))
		if int(quest.get("level", 1)) > player.leveling.level:
			line.add_child(UITheme.badge("Lv %d" % int(quest["level"]), "plain"))
	return panel


# --- what a search finds

func _fill_search() -> void:
	for child in _list.get_children():
		child.queue_free()
	var words := _quest_search.text.strip_edges().to_lower()
	var found: Array[Dictionary] = []
	for quest in QuestBookDB.all():
		if str(quest["title"]).to_lower().contains(words) or str(quest["text"]).to_lower().contains(words):
			found.append(quest)
	# Open first, then done, then locked.
	var order := {"open": 0, "done": 1, "locked": 2}
	found.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return order[_book.state(a["id"])] < order[_book.state(b["id"])])
	_list.add_child(_section("Search: %d found" % found.size(), "Click a quest to read it on its page."))
	for quest in found.slice(0, 40):
		var id: String = quest["id"]
		var state := _book.state(id)
		var panel := _row_panel(id == _selected)
		panel.mouse_filter = Control.MOUSE_FILTER_STOP
		panel.gui_input.connect(func(event: InputEvent) -> void:
			if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
				_selected = id
				_chapter = quest["chapter"]
				_quest_search.text = ""
				_view = "pages"
				refresh()
		)
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 10)
		line.mouse_filter = Control.MOUSE_FILTER_IGNORE
		panel.add_child(line)
		var icon := TextureRect.new()
		icon.texture = _texture(quest["icon"])
		icon.modulate = QuestBookDB.icon_tint(quest["icon"])
		icon.custom_minimum_size = Vector2(28, 28)
		icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		line.add_child(icon)
		var title := UITheme.strong(quest["title"], 15, UITheme.TEXT if state != "locked" else UITheme.DIM)
		title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		line.add_child(title)
		line.add_child(UITheme.label(QuestBookDB.chapter_name(quest["chapter"]), 14, QuestBookDB.chapter_color(quest["chapter"])))
		line.add_child(UITheme.badge("Available" if state == "open" else ("Completed" if state == "done" else "Locked"), "gold" if state == "open" else ("good" if state == "done" else "plain")))
		_list.add_child(panel)
	if found.size() > 40:
		_list.add_child(UITheme.label("   ...and %d more. Type more to narrow it." % (found.size() - 40), 14, UITheme.DIM))


# --- the list of everything open now

func _fill_list() -> void:
	for child in _list.get_children():
		child.queue_free()
	var open: Array[Dictionary] = []
	for quest in QuestBookDB.all():
		if _book.is_open(quest["id"]):
			open.append(quest)
	# Tracked first, then the closest to done, then the cheapest.
	open.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		var ta: bool = a["id"] in _book.tracked
		var tb: bool = b["id"] in _book.tracked
		if ta != tb:
			return ta
		var pa := _share_done(a)
		var pb := _share_done(b)
		if not is_equal_approx(pa, pb):
			return pa > pb
		return int(a["rewards"]["xp"]) < int(b["rewards"]["xp"])
	)
	_list.add_child(_section("Open quests  (%d)" % open.size(), "Every quest you can work on now. They complete by themselves."))
	for quest in open:
		_list.add_child(_quest_row(quest))
	var jobs: Array = player.quests.active
	var errands: Array = []
	var board: Node = player.get_parent().get_node_or_null("Errands")
	if board:
		errands = board.active_list()
	_list.add_child(_section("Jobs and errands  (%d)" % (jobs.size() + errands.size()), "Work taken from warden boards and from villagers."))
	if jobs.is_empty() and errands.is_empty():
		_list.add_child(UITheme.label("   Nothing taken on. Wardens post work on village boards, and villagers ask for help.", 13, UITheme.DIM))
	for job: Dictionary in jobs:
		var objective: Dictionary = job["objective"]
		_list.add_child(_job_row(job["title"], "Warden's job", [[QuestDB.describe_objective(objective), int(job["progress"]), int(objective["count"])]], ", ".join(QuestDB.describe_rewards(job["rewards"]))))
	for errand: Dictionary in errands:
		_list.add_child(_job_row(errand["title"], errand["giver"], [[errand["goal_text"], int(errand["have"]), int(errand["need"])]], errand["reward_text"]))


func _share_done(quest: Dictionary) -> float:
	var have := 0.0
	var need := 0.0
	for objective: Dictionary in quest["objectives"]:
		have += _book.progress(objective)
		need += _book.goal(objective)
	return have / maxf(need, 1.0)


func _section(title: String, note: String) -> VBoxContainer:
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 0)
	var heading := _purple_heading(title)
	box.add_child(heading)
	if note != "":
		box.add_child(UITheme.label(note, 13, UITheme.DIM))
	return box


func _row_panel(selected: bool) -> PanelContainer:
	var panel := PanelContainer.new()
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.179, 0.136, 0.100) if selected else Color(0.117, 0.089, 0.065)
	style.border_color = UITheme.GOLD if selected else Color("5a3618")
	style.set_border_width_all(1)
	style.set_corner_radius_all(4)
	style.content_margin_left = 8
	style.content_margin_right = 8
	style.content_margin_top = 6
	style.content_margin_bottom = 6
	panel.add_theme_stylebox_override("panel", style)
	panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return panel


func _quest_row(quest: Dictionary) -> PanelContainer:
	var id: String = quest["id"]
	var panel := _row_panel(id == _selected)
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	panel.gui_input.connect(func(event: InputEvent) -> void:
		if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			_selected = id
			_chapter = quest["chapter"]
			refresh()
	)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(row)
	var icon := TextureRect.new()
	icon.texture = _texture(quest["icon"])
	icon.modulate = QuestBookDB.icon_tint(quest["icon"])
	icon.custom_minimum_size = Vector2(40, 40)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(icon)
	var middle := VBoxContainer.new()
	middle.add_theme_constant_override("separation", 2)
	middle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	middle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(middle)
	var top := HBoxContainer.new()
	top.mouse_filter = Control.MOUSE_FILTER_IGNORE
	middle.add_child(top)
	top.add_child(UITheme.heading(quest["title"], 15))
	top.add_child(UITheme.label("   " + QuestBookDB.chapter_name(quest["chapter"]), 12, QuestBookDB.chapter_color(quest["chapter"])))
	if quest.has("hint"):
		var hint := UITheme.label(str(quest["hint"]), 13, UITheme.DIM)
		hint.autowrap_mode = TextServer.AUTOWRAP_WORD
		hint.custom_minimum_size = Vector2(300, 0)
		middle.add_child(hint)
	for objective: Dictionary in quest["objectives"]:
		middle.add_child(_progress_line(_book.describe(objective), _book.progress(objective), _book.goal(objective)))
	var rewards := HFlowContainer.new()
	rewards.add_theme_constant_override("h_separation", 8)
	rewards.mouse_filter = Control.MOUSE_FILTER_IGNORE
	middle.add_child(rewards)
	rewards.add_child(UITheme.label("+%d XP" % quest["rewards"]["xp"], 13, Color(0.8, 0.68, 1.0)))
	rewards.add_child(_reward_chip(ItemDB.icon(17), "+%d" % quest["rewards"]["gold"], UITheme.GOLD))
	for entry: Array in quest["rewards"].get("items", []):
		rewards.add_child(_item_chip(entry))
	var buttons := VBoxContainer.new()
	buttons.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(buttons)
	var track := UITheme.button("Untrack" if id in _book.tracked else "Track", func() -> void:
		_book.toggle_track(id)
		refresh()
	, 86.0)
	buttons.add_child(track)
	if str(quest.get("place", "")) != "":
		buttons.add_child(UITheme.button("Map", func() -> void:
			if _book.show_on_map(id) != null:
				Events.announcement.emit("", "Marked on your map")
		, 86.0))
	return panel


func _job_row(title: String, giver: String, steps: Array, reward_text: String) -> PanelContainer:
	var panel := _row_panel(false)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 2)
	panel.add_child(column)
	var top := HBoxContainer.new()
	column.add_child(top)
	top.add_child(UITheme.heading(title, 15))
	top.add_child(UITheme.label("   " + giver, 12, UITheme.INFO))
	for step: Array in steps:
		column.add_child(_progress_line(step[0], step[1], step[2]))
	column.add_child(UITheme.label("Reward: " + reward_text, 13, UITheme.GOOD))
	return panel


## "Gather Oak Wood   3 / 8" with a thin bar under it.
func _progress_line(text: String, have: int, need: int) -> HBoxContainer:
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 8)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var done := have >= need
	var label := UITheme.label(text, 13, UITheme.GOOD if done else UITheme.TEXT)
	label.custom_minimum_size = Vector2(196, 0)
	label.clip_text = true
	line.add_child(label)
	var bar := Control.new()
	bar.custom_minimum_size = Vector2(100, 14)
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var share := clampf(float(have) / maxf(need, 1.0), 0.0, 1.0)
	bar.draw.connect(func() -> void:
		bar.draw_rect(Rect2(0, 4, bar.size.x, 7), Color(0.075, 0.057, 0.042))
		bar.draw_rect(Rect2(0, 4, bar.size.x * share, 7), UITheme.GOOD if done else PURPLE)
		bar.draw_rect(Rect2(0, 4, bar.size.x, 7), Color("8a683a"), false, 1.0)
	)
	line.add_child(bar)
	line.add_child(UITheme.label("%d / %d" % [have, need], 13, UITheme.GOOD if done else UITheme.DIM))
	return line


func _first_open_chapter() -> String:
	for chapter in QuestBookDB.CHAPTERS:
		if _first_open_in(chapter["id"]) != "" and _book.state(_first_open_in(chapter["id"])) == "open":
			return chapter["id"]
	return "main"


func _first_open_in(chapter: String) -> String:
	var fallback := ""
	for quest in QuestBookDB.all():
		if quest["chapter"] != chapter:
			continue
		if fallback == "":
			fallback = quest["id"]
		if _book and _book.is_open(quest["id"]):
			return quest["id"]
	return fallback


# --- layout: every chapter is a tree hanging off a long spine

func _ensure_layout() -> void:
	if not _layout.is_empty():
		return
	var children := {}
	var by_chapter := {}
	for quest in QuestBookDB.all():
		var chapter: String = quest["chapter"]
		if not by_chapter.has(chapter):
			by_chapter[chapter] = []
		by_chapter[chapter].append(quest["id"])
		children[quest["id"]] = []
	for chapter: String in by_chapter:
		var ids: Array = by_chapter[chapter]
		_roots[chapter] = ids[0]
		for id: String in ids.slice(1):
			var parent: String = ids[0]
			for need: String in QuestBookDB.find(id)["requires"]:
				if QuestBookDB.find(need)["chapter"] == chapter:
					parent = need
					break
			children[parent].append(id)
	var widths := {}
	var measure := func(id: String, self_ref: Callable) -> float:
		var total := 0.0
		for child: String in children[id]:
			total += self_ref.call(child, self_ref)
		widths[id] = maxf(total, 1.0)
		return widths[id]
	var place := func(id: String, left: float, depth: int, direction: float, self_ref: Callable) -> void:
		_layout[id] = Vector2((left + widths[id] / 2.0) * STEP.x, direction * depth * STEP.y)
		var row_cursor := left
		for child: String in children[id]:
			self_ref.call(child, row_cursor, depth + 1, direction, self_ref)
			row_cursor += widths[child]
	# Each chapter: its first branches alternate up and down from the spine.
	var spans := {}
	for chapter: String in by_chapter:
		var root: String = _roots[chapter]
		measure.call(root, measure)
		var up := 0.0
		var down := 0.0
		for index in (children[root] as Array).size():
			var child: String = children[root][index]
			if chapter == "main" or index % 2 == 0:
				up += widths[child]
			else:
				down += widths[child]
		spans[chapter] = [up, down, maxf(maxf(up, down), 2.0)]
	var lay_chapter := func(chapter: String, center: float) -> void:
		var root: String = _roots[chapter]
		_layout[root] = Vector2(center * STEP.x, 0.0)
		var up_left: float = center - spans[chapter][0] / 2.0
		var down_left: float = center - spans[chapter][1] / 2.0
		for index in (children[root] as Array).size():
			var child: String = children[root][index]
			if chapter == "main" or index % 2 == 0:
				place.call(child, up_left, 1, -1.0, place)
				up_left += widths[child]
			else:
				place.call(child, down_left, 1, 1.0, place)
				down_left += widths[child]
	lay_chapter.call("main", 0.0)
	var cursor: float = spans["main"][2] / 2.0 + 2.0
	for chapter in RIGHT:
		cursor += spans[chapter][2] / 2.0
		lay_chapter.call(chapter, cursor)
		cursor += spans[chapter][2] / 2.0 + 2.0
	cursor = -spans["main"][2] / 2.0 - 2.0
	for chapter in LEFT:
		cursor -= spans[chapter][2] / 2.0
		lay_chapter.call(chapter, cursor)
		cursor -= spans[chapter][2] / 2.0 + 2.0
	for quest in QuestBookDB.all():
		var chapter: String = quest["chapter"]
		var point: Vector2 = _layout[quest["id"]]
		if not _bounds.has(chapter):
			_bounds[chapter] = Rect2(point, Vector2.ZERO)
		_bounds[chapter] = (_bounds[chapter] as Rect2).expand(point)


# --- moving around

func _to_screen(point: Vector2) -> Vector2:
	return (point - _center) * _zoom + _canvas.size / 2.0


func _to_map(point: Vector2) -> Vector2:
	return (point - _canvas.size / 2.0) / _zoom + _center


func _set_zoom(value: float, around: Vector2) -> void:
	var before := _to_map(around)
	_zoom = clampf(value, ZOOM_MIN, ZOOM_MAX)
	_center += before - _to_map(around)
	_zoom_label.text = "%d%%" % roundi(_zoom * 100.0)
	_canvas.queue_redraw()


## Close enough to read: a quest, what it needs and what it leads to.
const READING_ZOOM := 1.0


## Centres on one quest at a readable size.
func _focus_quest(id: String) -> void:
	if not _layout.has(id):
		return
	_center = _layout[id]
	_zoom = READING_ZOOM
	if _zoom_label:
		_zoom_label.text = "%d%%" % roundi(_zoom * 100.0)


## Choosing a chapter goes to what is open in it, close in.
func _focus_chapter(chapter: String, select: bool = true) -> void:
	_chapter = chapter
	_view = "map"
	if _quest_search:
		_quest_search.text = ""
	if select:
		_selected = _first_open_in(chapter)
	_focus_quest(_selected if select else _first_open_in(chapter))
	if _book:
		refresh()


## Pulls back until the whole chapter shows.
func _fit_chapter() -> void:
	var bounds: Rect2 = _bounds.get(_chapter, Rect2())
	_center = bounds.get_center()
	var room := _canvas.size if _canvas.size.x > 10.0 else _canvas.custom_minimum_size
	var fit := minf(room.x / maxf(bounds.size.x + 160.0, 1.0), room.y / maxf(bounds.size.y + 160.0, 1.0))
	_zoom = clampf(fit, ZOOM_MIN, 1.0)
	refresh()


func _step_chapter(step: int) -> void:
	var ids: Array = QuestBookDB.CHAPTERS.map(func(c: Dictionary) -> String: return c["id"])
	_focus_chapter(ids[posmod(ids.find(_chapter) + step, ids.size())])


func _recentre() -> void:
	_view = "map"
	var open: String = _book.tracked[0] if not _book.tracked.is_empty() and _book.is_open(_book.tracked[0]) else _first_open_in(_first_open_chapter())
	if open != "":
		_selected = open
		_chapter = QuestBookDB.find(open)["chapter"]
		_focus_quest(open)
		refresh()


func _node_at(point: Vector2) -> String:
	var map_point := _to_map(point)
	var reach := BIG / 2.0 + 4.0
	for quest in QuestBookDB.all():
		var at: Vector2 = _layout[quest["id"]]
		if absf(at.x - map_point.x) < reach and absf(at.y - map_point.y) < reach:
			var marker_radius := (BIG if quest["big"] else NODE) / 2.0 + 2.0
			if absf(at.x - map_point.x) < marker_radius and absf(at.y - map_point.y) < marker_radius:
				return quest["id"]
	return ""


func _on_map_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		var button := event as InputEventMouseButton
		if button.button_index == MOUSE_BUTTON_WHEEL_UP and button.pressed:
			_set_zoom(_zoom * 1.12, button.position)
		elif button.button_index == MOUSE_BUTTON_WHEEL_DOWN and button.pressed:
			_set_zoom(_zoom / 1.12, button.position)
		elif button.button_index in [MOUSE_BUTTON_LEFT, MOUSE_BUTTON_RIGHT, MOUSE_BUTTON_MIDDLE]:
			if button.pressed:
				_dragging = true
				_drag_moved = 0.0
			else:
				_dragging = false
				if _drag_moved < 6.0 and button.button_index == MOUSE_BUTTON_LEFT:
					var id := _node_at(button.position)
					if id != "":
						_selected = id
						_chapter = QuestBookDB.find(id)["chapter"]
						refresh()
	elif event is InputEventMouseMotion:
		var motion := event as InputEventMouseMotion
		if _dragging:
			_center -= motion.relative / _zoom
			_drag_moved += motion.relative.length()
			_canvas.queue_redraw()
		else:
			var id := _node_at(motion.position)
			if id != _hover:
				_hover = id
				_canvas.queue_redraw()


# --- drawing

func _texture(spec: Dictionary) -> Texture2D:
	var key := str(spec)
	if not _textures.has(key):
		_textures[key] = QuestBookDB.icon_texture(spec)
	return _textures[key]


func _draw_map() -> void:
	var canvas_size := _canvas.size
	_canvas.draw_rect(Rect2(Vector2.ZERO, canvas_size), Color(0.079, 0.060, 0.044))
	# A faint grid of dots, moving with the map.
	var grid := 32.0 * _zoom
	if grid > 6.0:
		var origin := _to_screen(Vector2.ZERO)
		var start := Vector2(fposmod(origin.x, grid), fposmod(origin.y, grid))
		var y := start.y
		while y < canvas_size.y:
			var x := start.x
			while x < canvas_size.x:
				_canvas.draw_rect(Rect2(Vector2(x, y), Vector2(1.5, 1.5)), Color(0.35, 0.3, 0.5, 0.18))
				x += grid
			y += grid
	if _layout.is_empty():
		return
	var font := UITheme.get_theme().default_font
	var bold := UITheme.bold()
	# The spine joining every chapter.
	var xs: Array = _roots.values().map(func(id: String) -> float: return _layout[id].x)
	_canvas.draw_line(_to_screen(Vector2(xs.min(), 0)), _to_screen(Vector2(xs.max(), 0)), Color(PURPLE, 0.55), maxf(3.0 * _zoom, 1.5))
	# Lines from each quest to what it needs: elbows down the tree, straight
	# lines for extra needs.
	var line_width := maxf(2.5 * _zoom, 1.2)
	for quest in QuestBookDB.all():
		var to := _to_screen(_layout[quest["id"]])
		var first := true
		for need: String in quest["requires"]:
			var from_quest := QuestBookDB.find(need)
			if from_quest["chapter"] != quest["chapter"]:
				continue
			var from := _to_screen(_layout[need])
			if not _visible_segment(from, to, canvas_size):
				first = false
				continue
			var state := _book.state(quest["id"])
			var color := Color(0.95, 0.78, 0.45, 0.95) if state == "done" else Color(PURPLE, 0.9) if state == "open" else Color(0.42, 0.38, 0.55, 0.85)
			if quest["chapter"] != _chapter:
				color.a *= 0.4
			# Three kinds of line: done is solid gold, the path to what can be
			# done now is solid and bright, what is still locked is dashed.
			var points := PackedVector2Array([from, to])
			if first and absf(from.x - to.x) > 1.0:
				var mid := from.y + (to.y - from.y) * 0.5
				points = PackedVector2Array([from, Vector2(from.x, mid), Vector2(to.x, mid), to])
			var width := line_width if first else line_width * 0.6
			if state == "locked":
				for index in points.size() - 1:
					_canvas.draw_dashed_line(points[index], points[index + 1], color, maxf(width * 0.8, 1.0), maxf(7.0 * _zoom, 3.0))
			else:
				_canvas.draw_polyline(points, color, width * (1.25 if state == "open" else 1.0))
			first = false
	# The quests themselves.
	var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 300.0)
	for quest in QuestBookDB.all():
		var id: String = quest["id"]
		var center := _to_screen(_layout[id])
		var half := (BIG if quest["big"] else NODE) * _zoom / 2.0
		if center.x < -half or center.y < -half or center.x > canvas_size.x + half or center.y > canvas_size.y + half:
			continue
		var state := _book.state(id)
		var faded: bool = quest["chapter"] != _chapter
		var rect := Rect2(center - Vector2(half, half), Vector2(half, half) * 2.0)
		var border := Color(0.98, 0.8, 0.38) if state == "done" else PURPLE.lerp(Color(0.88, 0.75, 1.0), pulse) if state == "open" else Color(0.44, 0.42, 0.52)
		if faded:
			border.a = 0.5
		if state == "open" and not faded:
			var glow := StyleBoxFlat.new()
			glow.bg_color = Color(PURPLE, 0.0)
			glow.shadow_color = Color(PURPLE, 0.35 + 0.25 * pulse)
			glow.shadow_size = int(8.0 * _zoom + 3.0)
			glow.set_corner_radius_all(int(8.0 * _zoom))
			_canvas.draw_style_box(glow, rect)
		var box := StyleBoxFlat.new()
		box.bg_color = Color(0.17, 0.13, 0.26) if state == "open" else Color(0.18, 0.15, 0.1) if state == "done" else Color(0.154, 0.117, 0.086)
		if faded:
			box.bg_color = box.bg_color.darkened(0.4)
		box.border_color = border
		box.set_border_width_all(maxi(roundi(2.5 * _zoom), 1) + (1 if quest["big"] else 0))
		box.set_corner_radius_all(int((10.0 if quest["big"] else 7.0) * _zoom))
		box.anti_aliasing = true
		_canvas.draw_style_box(box, rect)
		# A lighter top half, like a bevel.
		_canvas.draw_rect(Rect2(rect.position + Vector2(3, 3) * _zoom, Vector2(rect.size.x - 6.0 * _zoom, rect.size.y * 0.35)), Color(1, 1, 1, 0.05 if not faded else 0.02))
		var tint := QuestBookDB.icon_tint(quest["icon"])
		if state == "locked":
			tint = tint.darkened(0.35).lerp(Color(0.6, 0.6, 0.65), 0.25)
		if faded:
			tint.a = 0.45
		_canvas.draw_texture_rect(_texture(quest["icon"]), rect.grow(-half * 0.22), false, tint)
		if quest["big"] and not faded:
			var ring := StyleBoxFlat.new()
			ring.draw_center = false
			ring.border_color = Color(border, 0.45)
			ring.set_border_width_all(1)
			ring.set_corner_radius_all(int(12.0 * _zoom))
			_canvas.draw_style_box(ring, rect.grow(4.0 * _zoom + 1.0))
		if state == "done" and _zoom > 0.3:
			var badge := rect.position + Vector2(rect.size.x - 2.0, 2.0)
			_canvas.draw_circle(badge, 7.0 * _zoom + 2.0, Color(0.08, 0.3, 0.1))
			_canvas.draw_arc(badge, 7.0 * _zoom + 2.0, 0.0, TAU, 16, Color(0.6, 0.95, 0.5), 1.0)
			_canvas.draw_polyline(PackedVector2Array([badge + Vector2(-3.5, 0) * _zoom, badge + Vector2(-1, 3) * _zoom, badge + Vector2(4, -3.5) * _zoom]), Color(0.75, 1.0, 0.65), maxf(1.8 * _zoom, 1.0))
		elif state == "locked" and _zoom > 0.45 and not faded:
			# A little padlock in the corner.
			var lock := rect.end - Vector2(9, 9) * _zoom
			_canvas.draw_rect(Rect2(lock - Vector2(4, 2) * _zoom, Vector2(8, 6) * _zoom), Color(0.3, 0.3, 0.36))
			_canvas.draw_arc(lock - Vector2(0, 2) * _zoom, 2.6 * _zoom, PI, TAU, 8, Color(0.4, 0.4, 0.46), maxf(1.2 * _zoom, 1.0))
		if id == _selected:
			var mark := StyleBoxFlat.new()
			mark.draw_center = false
			mark.border_color = Color(1, 1, 1, 0.95)
			mark.set_border_width_all(2)
			mark.set_corner_radius_all(int(9.0 * _zoom) + 2)
			_canvas.draw_style_box(mark, rect.grow(5.0))
		elif id == _hover:
			var mark := StyleBoxFlat.new()
			mark.draw_center = false
			mark.border_color = Color(1, 1, 1, 0.5)
			mark.set_border_width_all(1)
			mark.set_corner_radius_all(int(9.0 * _zoom) + 1)
			_canvas.draw_style_box(mark, rect.grow(3.0))
	# Names under the chosen quest, what it needs, what it leads to, and
	# everything that can be worked on now: readable once close enough.
	if _zoom >= 0.8:
		var near := {}
		if _selected != "":
			near[_selected] = true
			for need: String in QuestBookDB.find(_selected).get("requires", []):
				near[need] = true
		for quest in QuestBookDB.all():
			if quest["chapter"] != _chapter:
				continue
			var id: String = quest["id"]
			if _selected in quest["requires"] or _book.is_open(id):
				near[id] = true
		for id: String in near:
			var quest := QuestBookDB.find(id)
			if quest.is_empty() or not _layout.has(id):
				continue
			var at := _to_screen(_layout[id])
			if at.x < -80.0 or at.y < -40.0 or at.x > canvas_size.x + 80.0 or at.y > canvas_size.y + 20.0:
				continue
			var state := _book.state(id)
			var text: String = quest["title"]
			if state == "open":
				var have := 0
				var need_total := 0
				for objective: Dictionary in quest["objectives"]:
					have += _book.progress(objective)
					need_total += _book.goal(objective)
				text += "  %d/%d" % [have, need_total]
			# Neighbours stand close together: every other name sits a line lower.
			var column := roundi(_layout[id].x / STEP.x)
			var drop := 15.0 if posmod(column, 2) == 1 else 0.0
			if id in _roots.values():
				# Clear of the chapter's own banner under its first quest.
				drop = 24.0
			var half := (BIG if quest["big"] else NODE) * _zoom / 2.0
			var max_width := STEP.x * _zoom * 2.0 - 10.0
			var width := minf(font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x, max_width) + 10.0
			var pill := Rect2(at + Vector2(-width / 2.0, half + 5.0 + drop), Vector2(width, 18))
			_canvas.draw_rect(pill, Color(0.079, 0.060, 0.044, 0.92))
			if id == _selected:
				_canvas.draw_rect(pill, Color(1, 1, 1, 0.7), false, 1.0)
			var color := Color.WHITE if id == _selected else (UITheme.TEXT if state == "open" else Color(0.98, 0.84, 0.5) if state == "done" else UITheme.DIM)
			_canvas.draw_string(font, pill.position + Vector2(5, 14), text, HORIZONTAL_ALIGNMENT_LEFT, max_width, 14, color)
	_draw_overview(canvas_size)
	# Chapter names on little banners by their roots.
	for chapter in QuestBookDB.CHAPTERS:
		var root: String = _roots.get(chapter["id"], "")
		if root == "":
			continue
		var text: String = chapter["name"]
		var text_width := bold.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 18.0
		var at := _to_screen(_layout[root]) + Vector2(0, (BIG * _zoom / 2.0) + 8.0)
		var pill := Rect2(at - Vector2(text_width / 2.0, 0), Vector2(text_width, 20))
		var current: bool = chapter["id"] == _chapter
		var style := StyleBoxFlat.new()
		style.bg_color = Color(0.179, 0.136, 0.100, 0.95) if current else Color(0.117, 0.089, 0.065, 0.9)
		style.border_color = PURPLE if current else Color(0.35, 0.33, 0.42)
		style.set_border_width_all(1)
		style.set_corner_radius_all(9)
		_canvas.draw_style_box(style, pill)
		_canvas.draw_string(bold, pill.position + Vector2(9, 15), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, UITheme.HEADING if current else UITheme.DIM)
	# The name of the quest under the mouse.
	if _hover != "":
		var quest := QuestBookDB.find(_hover)
		var at := _to_screen(_layout[_hover]) + Vector2(0, -(NODE * _zoom / 2.0) - 10.0)
		var text: String = quest["title"]
		var width := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x + 16.0
		var box := Rect2(at - Vector2(width / 2.0, 20), Vector2(width, 22))
		_canvas.draw_rect(box, Color(0.088, 0.067, 0.049, 0.95))
		_canvas.draw_rect(box, PURPLE, false, 1.0)
		_canvas.draw_string(font, box.position + Vector2(8, 16), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, UITheme.TEXT)
	# A soft dark edge.
	for i in 4:
		_canvas.draw_rect(Rect2(Vector2(i * 3, i * 3), canvas_size - Vector2(i * 6, i * 6)), Color(0, 0, 0, 0.12), false, 3.0)


## A small picture of the whole chapter in the corner: every quest a dot
## in its state's colour, and a frame round what the map shows now.
func _draw_overview(canvas_size: Vector2) -> void:
	var bounds: Rect2 = (_bounds.get(_chapter, Rect2()) as Rect2).grow(60.0)
	if bounds.size.x < 1.0 or bounds.size.y < 1.0:
		return
	var box := Rect2(canvas_size - Vector2(150, 92), Vector2(140, 82))
	_canvas.draw_rect(box, Color(0.050, 0.038, 0.028, 0.92))
	_canvas.draw_rect(box, Color(0.4, 0.36, 0.52), false, 1.0)
	var overview_scale := minf((box.size.x - 8.0) / bounds.size.x, (box.size.y - 8.0) / bounds.size.y)
	var origin := box.get_center() - bounds.get_center() * overview_scale
	for quest in QuestBookDB.all():
		if quest["chapter"] != _chapter:
			continue
		var state := _book.state(quest["id"])
		var dot: Vector2 = origin + (_layout[quest["id"]] as Vector2) * overview_scale
		var color := Color(0.98, 0.8, 0.38) if state == "done" else PURPLE.lightened(0.3) if state == "open" else Color(0.4, 0.4, 0.48)
		_canvas.draw_rect(Rect2(dot - Vector2(1.5, 1.5), Vector2(3, 3)), Color.WHITE if quest["id"] == _selected else color)
	var view := Rect2(origin + _to_map(Vector2.ZERO) * overview_scale, canvas_size / _zoom * overview_scale).intersection(box)
	if view.size.x > 2.0 and view.size.y > 2.0:
		_canvas.draw_rect(view, Color(1, 1, 1, 0.75), false, 1.0)


func _visible_segment(a: Vector2, b: Vector2, canvas_size: Vector2) -> bool:
	return not ((a.x < 0 and b.x < 0) or (a.y < 0 and b.y < 0) or (a.x > canvas_size.x and b.x > canvas_size.x) or (a.y > canvas_size.y and b.y > canvas_size.y))


# --- the details panel

func _show_details() -> void:
	var quest := QuestBookDB.find(_selected)
	_details.visible = not quest.is_empty()
	if quest.is_empty():
		return
	if is_visible_in_tree():
		_book.read_entry(_selected)
	var state := _book.state(_selected)
	_picture.texture = _texture(quest["icon"])
	_picture.modulate = QuestBookDB.icon_tint(quest["icon"]) if state != "locked" else Color(0.45, 0.45, 0.5)
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.16, 0.1, 0.26)
	style.border_color = Color(0.95, 0.78, 0.35) if state == "done" else PURPLE
	style.set_border_width_all(2)
	style.set_corner_radius_all(4)
	style.shadow_color = Color(PURPLE, 0.3)
	style.shadow_size = 4
	_picture_back.add_theme_stylebox_override("panel", style)
	_title.text = quest["title"]
	_chapter_label.text = QuestBookDB.chapter_name(quest["chapter"])
	_text.text = quest["text"]
	for child in _objectives.get_children() + _rewards.get_children():
		child.queue_free()
	for objective: Dictionary in quest["objectives"]:
		var have := _book.progress(objective)
		var need := _book.goal(objective)
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 8)
		var tick := Control.new()
		tick.custom_minimum_size = Vector2(16, 16)
		var met := have >= need or state == "done"
		tick.draw.connect(func() -> void:
			tick.draw_rect(Rect2(1, 1, 14, 14), Color(0.092, 0.070, 0.051))
			tick.draw_rect(Rect2(1, 1, 14, 14), UITheme.GOOD if met else Color(0.5, 0.48, 0.55), false, 1.5)
			if met:
				tick.draw_polyline(PackedVector2Array([Vector2(4, 8), Vector2(7, 11), Vector2(12, 4)]), UITheme.GOOD, 2.0)
		)
		line.add_child(tick)
		var text := UITheme.label("%s (%d/%d)" % [_book.describe(objective), need if state == "done" else have, need], 14, UITheme.GOOD if met else UITheme.TEXT)
		text.autowrap_mode = TextServer.AUTOWRAP_WORD
		text.custom_minimum_size = Vector2(228, 0)
		line.add_child(text)
		_objectives.add_child(line)
	var rewards: Dictionary = quest["rewards"]
	_rewards.add_child(_xp_chip(rewards["xp"]))
	_rewards.add_child(_reward_chip(ItemDB.icon(17), "+%d" % rewards["gold"], UITheme.GOLD))
	for entry: Array in rewards.get("items", []):
		_rewards.add_child(_item_chip(entry))
	match state:
		"done":
			_status.text = "Complete. Rewards received."
			_status.add_theme_color_override("font_color", UITheme.GOOD)
		"open":
			_status.text = "Completes by itself when all %d objective%s are met." % [(quest["objectives"] as Array).size(), "" if (quest["objectives"] as Array).size() == 1 else "s"]
			_status.add_theme_color_override("font_color", PURPLE.lightened(0.3))
		"waiting":
			_status.text = "Opens at level %d (%d levels to go)." % [QuestBook.level_of(_selected), QuestBook.level_of(_selected) - player.leveling.level]
			_status.add_theme_color_override("font_color", UITheme.GOLD)
		_:
			var needs: PackedStringArray = []
			for need: String in quest["requires"]:
				if not _book.is_done(need):
					needs.append(QuestBookDB.find(need)["title"])
			_status.text = "Locked. First finish: " + ", ".join(needs)
			_status.add_theme_color_override("font_color", UITheme.DIM)
	# How to go about it, and where.
	if quest.has("hint") and state != "done":
		_status.text = "Hint: %s\n\n%s" % [quest["hint"], _status.text]
	_chapter_label.text = "%s   ·   Level %d" % [QuestBookDB.chapter_name(quest["chapter"]), QuestBook.level_of(_selected)]
	_track.visible = state == "open"
	_track.text = "Stop tracking" if _selected in _book.tracked else "Track quest"
	_map_button.visible = state != "done" and str(quest.get("place", "")) != ""


## A round purple "XP" badge and the amount.
func _xp_chip(amount: int) -> HBoxContainer:
	var chip := HBoxContainer.new()
	chip.add_theme_constant_override("separation", 3)
	var badge := Control.new()
	badge.custom_minimum_size = Vector2(22, 22)
	badge.draw.connect(func() -> void:
		badge.draw_circle(Vector2(11, 11), 10.5, Color(0.2, 0.1, 0.35))
		badge.draw_circle(Vector2(11, 11), 9.0, PURPLE)
		badge.draw_arc(Vector2(11, 11), 10.5, 0.0, TAU, 20, Color(0.85, 0.75, 1.0), 1.0)
		badge.draw_string(UITheme.bold(), Vector2(0, 15), "XP", HORIZONTAL_ALIGNMENT_CENTER, 22, 12, Color.WHITE)
	)
	chip.add_child(badge)
	chip.add_child(UITheme.label("+%d XP" % amount, 14, Color(0.8, 0.68, 1.0)))
	return chip


## One reward in goods: its picture and count, or a rarity-coloured piece
## of gear that is rolled when the quest is won.
func _item_chip(entry: Array) -> HBoxContainer:
	if entry[0] == QuestBookDB.GEAR:
		var rarity: Dictionary = ItemDB.RARITIES[int(entry[1])]
		var gear_chip := _reward_chip(ItemDB.icon(7), rarity["name"] + " gear", rarity["color"], rarity["color"].lightened(0.3))
		gear_chip.tooltip_text = "A piece of %s gear at your level, rolled when the quest is won." % str(rarity["name"]).to_lower()
		return gear_chip
	var item := Item.create(entry[0])
	var chip := _reward_chip(item.icon(), "x%d" % entry[1], UITheme.TEXT, item.icon_tint())
	chip.tooltip_text = item.display_name()
	chip.mouse_filter = Control.MOUSE_FILTER_PASS
	return chip


func _reward_chip(texture: Texture2D, text: String, color: Color, tint: Color = Color.WHITE) -> HBoxContainer:
	var chip := HBoxContainer.new()
	chip.add_theme_constant_override("separation", 3)
	var icon := TextureRect.new()
	icon.texture = texture
	icon.modulate = tint
	icon.custom_minimum_size = Vector2(20, 20)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	chip.add_child(icon)
	chip.add_child(UITheme.label(text, 14, color))
	return chip


func _process(_delta: float) -> void:
	# The open quests glow; keep them breathing while the book is open.
	if is_visible_in_tree():
		_canvas.queue_redraw()
