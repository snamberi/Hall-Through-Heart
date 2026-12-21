class_name QuestBookMenu
extends GameMenu
## The Quest Book. On the left, the book's categories (Main Story, Lessons &
## Skills, Trades, The Wide World), each folding open to its chapters. In the
## middle, the chosen chapter as a tree of quests joined by the paths between
## them: a quest opens once the quests it needs are done. Drag to move, scroll
## (or pinch) to zoom. Clicking a quest opens its page over the tree: what it
## asks, how far along it is, what it pays and what it needs.

## The room a column and a row of the tree take, in map units.
const STEP := Vector2(100.0, 80.0)
const NODE := 44.0
const BIG := 56.0
const ZOOM_MIN := 0.2
const ZOOM_MAX := 2.0
## Close enough to read: a quest, what it needs and what it leads to.
const READING_ZOOM := 1.0
## Labels under every quest show from this zoom on.
const LABEL_ZOOM := 0.85

## How each look is drawn: frame colour (the chapter's own colour stands in
## for "chapter").
const DONE_METAL := Color("d9a441")
const IRON := Color("6a6472")
const IRON_DARK := Color("4a4552")
const WELL := Color("1a120b")
const MAP_BACK := Color(0.079, 0.060, 0.044)
const LINE_BACK := Color("140c07")

## The colour of the chapter being read (each chapter has its own).
var PURPLE := Color("e0b860")

## Each page's layout: {"pos": {quest id: Vector2}, "bounds": Rect2,
## "outside": {quest id: [ids it needs on other pages]}}.
static var _layouts: Dictionary = {}

var _book: QuestBook
var _canvas: Control
var _map_stack: Control
var _zoom_label: Label
var _progress_label: Label
var _progress_bar: ProgressBar
var _crumb: Label
var _quest_search: LineEdit
var _view_buttons: Dictionary = {}
var _tabs: VBoxContainer
var _tab_buttons: Dictionary = {}
var _category_rows: Dictionary = {}
var _collapsed: Dictionary = {}
var _map_tools: Array[Control] = []
var _legend_samples: Array[Control] = []
var _list_scroll: ScrollContainer
var _list: VBoxContainer

# The quest's page, shown over the tree.
var _popup: PanelContainer
var _details: VBoxContainer
var _picture: Control
var _title: Label
var _chapter_label: Label
var _state_badge_box: HBoxContainer
var _text: Label
var _hint: Label
var _objectives: VBoxContainer
var _rewards: VBoxContainer
var _overall: Control
var _overall_label: Label
var _needs: HFlowContainer
var _needs_box: VBoxContainer
var _leads: HFlowContainer
var _leads_box: VBoxContainer
var _status: Label
var _track: Button
var _map_button: Button

## "map" shows a chapter as its tree; "list" shows everything open now.
var _view := "map"
var _page := ""
var _selected := ""
var _hover := ""
var _popup_open := false
var _zoom := READING_ZOOM
var _center := Vector2.ZERO
var _dragging := false
var _drag_moved := 0.0
var _textures: Dictionary = {}
## How each quest on the page looks now ("done", "progress", "open",
## "waiting", "locked"), worked out now and then rather than every frame.
var _looks: Dictionary = {}
var _looks_left := 0.0


func _build() -> void:
	title = "Quest Book"
	content.add_theme_constant_override("separation", 8)
	# Along the top: the tree or what is open now, and the search.
	var top_bar := HBoxContainer.new()
	top_bar.add_theme_constant_override("separation", 8)
	content.add_child(top_bar)
	for view: Array in [["map", "Quest tree", 28], ["list", "Open now", 40]]:
		var view_id: String = view[0]
		var view_button := UITheme.tab(view[1], func() -> void: _set_view(view_id), 150.0)
		view_button.custom_minimum_size.y = 36.0
		view_button.icon = ItemDB.icon(view[2])
		view_button.expand_icon = false
		view_button.add_theme_constant_override("icon_max_width", 22)
		top_bar.add_child(view_button)
		_view_buttons[view_id] = view_button
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top_bar.add_child(gap)
	_quest_search = UITheme.search_box("Search quests...", 300.0, func() -> void:
		_view = "list" if _quest_search.text.strip_edges() != "" else "map"
		refresh()
	)
	top_bar.add_child(_quest_search)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 10)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	content.add_child(row)

	# Left: the categories and their chapters, and the whole book's progress.
	var left_panel := UITheme.section_panel()
	row.add_child(left_panel)
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 8)
	left_panel.add_child(left)
	var chapters_scroll := ScrollContainer.new()
	chapters_scroll.custom_minimum_size = Vector2(244, 0)
	chapters_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	chapters_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	left.add_child(chapters_scroll)
	_tabs = VBoxContainer.new()
	_tabs.add_theme_constant_override("separation", 3)
	_tabs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	chapters_scroll.add_child(_tabs)
	_build_sidebar()
	var progress_box := VBoxContainer.new()
	progress_box.add_theme_constant_override("separation", 3)
	left.add_child(progress_box)
	_progress_label = UITheme.label("", 14)
	progress_box.add_child(_progress_label)
	_progress_bar = ProgressBar.new()
	_progress_bar.show_percentage = false
	_progress_bar.custom_minimum_size = Vector2(228, 10)
	var fill_style := StyleBoxFlat.new()
	fill_style.bg_color = DONE_METAL
	_progress_bar.add_theme_stylebox_override("fill", fill_style)
	var back_style := StyleBoxFlat.new()
	back_style.bg_color = Color(0.092, 0.070, 0.051)
	back_style.border_color = Color("8a683a")
	back_style.set_border_width_all(1)
	_progress_bar.add_theme_stylebox_override("background", back_style)
	progress_box.add_child(_progress_bar)

	# The tree, under a line that says where you are and what the marks mean.
	var map_frame := UITheme.section_panel()
	map_frame.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(map_frame)
	var map_box := VBoxContainer.new()
	map_box.add_theme_constant_override("separation", 6)
	map_frame.add_child(map_box)
	var where := HBoxContainer.new()
	where.add_theme_constant_override("separation", 12)
	map_box.add_child(where)
	_crumb = UITheme.strong("", 15, PURPLE.lightened(0.35))
	_crumb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_crumb.clip_text = true
	where.add_child(_crumb)
	for entry: Array in [["done", "Completed"], ["progress", "In progress"], ["open", "Available"], ["locked", "Locked"]]:
		where.add_child(_legend(entry[0], entry[1]))
	_map_stack = Control.new()
	_map_stack.custom_minimum_size = Vector2(720, 460)
	_map_stack.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_map_stack.clip_contents = true
	_map_stack.resized.connect(_place_popup)
	map_box.add_child(_map_stack)
	_canvas = Control.new()
	_canvas.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_canvas.clip_contents = true
	_canvas.mouse_filter = Control.MOUSE_FILTER_STOP
	_canvas.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_canvas.draw.connect(_draw_map)
	_canvas.gui_input.connect(_on_map_input)
	_canvas.mouse_exited.connect(func() -> void:
		_hover = ""
		_canvas.queue_redraw()
	)
	_map_stack.add_child(_canvas)
	_list_scroll = ScrollContainer.new()
	_list_scroll.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_list_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_list_scroll.visible = false
	_map_stack.add_child(_list_scroll)
	_list = VBoxContainer.new()
	_list.add_theme_constant_override("separation", 6)
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list_scroll.add_child(_list)
	_build_popup()

	# Under the tree: where to look and how close.
	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 6)
	map_box.add_child(bar)
	var focus := UITheme.button("Focus active", _recentre, 112.0)
	focus.tooltip_text = "Centre on the quest you can work on now, close enough to read."
	bar.add_child(focus)
	var fit := UITheme.button("Fit chapter", func() -> void: _fit_page(), 104.0)
	fit.tooltip_text = "Pull back until the whole chapter is in view."
	bar.add_child(fit)
	bar.add_child(_small_button("−", "Zoom out", func() -> void: _set_zoom(_zoom / 1.25, _canvas.size / 2.0)))
	_zoom_label = UITheme.label("", 15)
	_zoom_label.custom_minimum_size = Vector2(52, 0)
	_zoom_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_zoom_label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	bar.add_child(_zoom_label)
	bar.add_child(_small_button("+", "Zoom in", func() -> void: _set_zoom(_zoom * 1.25, _canvas.size / 2.0)))
	var hint := UITheme.label("Drag to move · scroll to zoom · click a quest to read it", 14, UITheme.DIM)
	hint.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	hint.clip_text = true
	hint.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_child(hint)
	# The zoom and focus tools only mean anything on the tree.
	_map_tools.append(bar)


# --- the side column: categories that fold open to their chapters

func _build_sidebar() -> void:
	var by_category := {}
	for entry in QuestBookDB.pages():
		var category: String = entry["category"]
		if not by_category.has(category):
			by_category[category] = []
		(by_category[category] as Array).append(entry)
	for category in QuestBookDB.CATEGORIES:
		var category_id: String = category["id"]
		if not by_category.has(category_id):
			continue
		var header := Button.new()
		header.custom_minimum_size = Vector2(232, 32)
		header.flat = true
		header.focus_mode = Control.FOCUS_ALL
		header.pressed.connect(func() -> void:
			_collapsed[category_id] = not bool(_collapsed.get(category_id, true))
			_update_sidebar()
		)
		UITheme.sounds(header)
		_tabs.add_child(header)
		var arrow := Control.new()
		arrow.position = Vector2(6, 10)
		arrow.size = Vector2(12, 12)
		arrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var tone: Color = category["color"]
		arrow.draw.connect(func() -> void: _draw_arrow(arrow, not bool(_collapsed.get(category_id, true)), tone))
		header.add_child(arrow)
		var picture := _icon_rect(QuestBookDB.icon_texture(category["icon"]), 22.0)
		picture.position = Vector2(22, 5)
		header.add_child(picture)
		var name_label := UITheme.strong(category["name"], 15, tone)
		name_label.position = Vector2(50, 6)
		name_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
		header.add_child(name_label)
		var count := UITheme.label("", 13, UITheme.DIM)
		count.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
		count.offset_left = -70.0
		count.offset_right = -6.0
		count.offset_top = 8.0
		count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		count.mouse_filter = Control.MOUSE_FILTER_IGNORE
		header.add_child(count)
		var pages: Array = by_category[category_id]
		_category_rows[category_id] = {"header": header, "arrow": arrow, "count": count, "pages": pages.map(func(p: Dictionary) -> String: return p["id"])}
		for entry: Dictionary in pages:
			_tabs.add_child(_page_tab(entry))


func _page_tab(entry: Dictionary) -> Button:
	var id: String = entry["id"]
	var tab := Button.new()
	tab.toggle_mode = true
	tab.custom_minimum_size = Vector2(232, 32)
	tab.pressed.connect(func() -> void: _open_page(id))
	UITheme.sounds(tab)
	var picture := _icon_rect(_texture(entry["icon"]), 22.0)
	picture.position = Vector2(18, 5)
	picture.modulate = QuestBookDB.icon_tint(entry["icon"])
	tab.add_child(picture)
	var name_label := UITheme.label(entry["name"], 14)
	name_label.position = Vector2(46, 6)
	name_label.size = Vector2(130, 20)
	name_label.clip_text = true
	name_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tab.add_child(name_label)
	var count := UITheme.label("", 13, UITheme.GOLD)
	count.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	count.offset_left = -58.0
	count.offset_right = -8.0
	count.offset_top = 7.0
	count.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	count.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tab.add_child(count)
	var lock := TextureRect.new()
	lock.texture = UITheme.lock_texture()
	lock.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	lock.offset_left = -76.0
	lock.offset_right = -62.0
	lock.offset_top = 9.0
	lock.offset_bottom = 23.0
	lock.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	lock.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	lock.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	lock.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tab.add_child(lock)
	_tab_buttons[id] = {"button": tab, "count": count, "name": name_label, "lock": lock, "picture": picture, "color": entry["color"]}
	return tab


func _icon_rect(texture: Texture2D, side: float) -> TextureRect:
	var picture := TextureRect.new()
	picture.texture = texture
	picture.size = Vector2(side, side)
	picture.custom_minimum_size = Vector2(side, side)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return picture


## A small pixel arrow: pointing right when folded, down when open.
func _draw_arrow(target: Control, open: bool, color: Color) -> void:
	var unit := 2.0
	if open:
		for index in 3:
			target.draw_rect(Rect2(Vector2(index, index + 1) * unit, Vector2(5 - index * 2, 1) * unit), color)
	else:
		for index in 5:
			var width := 3 - absi(index - 2)
			target.draw_rect(Rect2(Vector2(1, index) * unit, Vector2(width, 1) * unit), color)


func _update_sidebar() -> void:
	for category_id: String in _category_rows:
		var entry: Dictionary = _category_rows[category_id]
		var open: bool = not bool(_collapsed.get(category_id, true))
		var done := 0
		var total := 0
		for page_id: String in entry["pages"]:
			var counts := _page_counts(page_id)
			done += counts.x
			total += counts.y
			(_tab_buttons[page_id]["button"] as Button).visible = open
		(entry["count"] as Label).text = "%d / %d" % [done, total]
		(entry["arrow"] as Control).queue_redraw()
	for page_id: String in _tab_buttons:
		var entry: Dictionary = _tab_buttons[page_id]
		var showing: bool = page_id == _page
		var counts := _page_counts(page_id)
		var sealed := _page_sealed(page_id)
		(entry["button"] as Button).set_pressed_no_signal(showing)
		(entry["count"] as Label).text = "%d/%d" % [counts.x, counts.y]
		(entry["count"] as Label).add_theme_color_override("font_color", UITheme.GOOD if counts.x == counts.y else (UITheme.DIM if sealed else UITheme.GOLD))
		(entry["lock"] as TextureRect).visible = sealed
		(entry["picture"] as TextureRect).self_modulate = Color(0.45, 0.43, 0.48) if sealed else Color.WHITE
		(entry["name"] as Label).add_theme_color_override("font_color", entry["color"] if showing else (UITheme.DIM if sealed else UITheme.TEXT))
		(entry["button"] as Button).tooltip_text = _sealed_reason(page_id) if sealed else ""


## Done and total on a page.
func _page_counts(page_id: String) -> Vector2i:
	var ids: Array = QuestBookDB.page(page_id).get("quests", [])
	var done := 0
	for id: String in ids:
		if _book.is_done(id):
			done += 1
	return Vector2i(done, ids.size())


## A page with nothing done and nothing open yet.
func _page_sealed(page_id: String) -> bool:
	for id: String in QuestBookDB.page(page_id).get("quests", []):
		if _book.state(id) != "locked":
			return false
	return true


func _sealed_reason(page_id: String) -> String:
	var needs: PackedStringArray = []
	var layout := _layout(page_id)
	var outside: Dictionary = layout["outside"]
	for id: String in outside:
		for need: String in outside[id]:
			if not _book.is_done(need):
				var title_text := str(QuestBookDB.find(need).get("title", need))
				if not title_text in needs:
					needs.append(title_text)
	if needs.is_empty():
		return "Sealed: finish the quests before it."
	return "Sealed: opens after " + ", ".join(needs.slice(0, 3))


# --- the quest's page, over the tree

func _build_popup() -> void:
	_popup = PanelContainer.new()
	_popup.add_theme_stylebox_override("panel", UITheme.card("card_selected", 14))
	_popup.visible = false
	_popup.mouse_filter = Control.MOUSE_FILTER_STOP
	_map_stack.add_child(_popup)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_popup.add_child(scroll)
	_details = VBoxContainer.new()
	_details.add_theme_constant_override("separation", 6)
	_details.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_details)
	# The title bar: the quest's picture, its name, where it is, a close mark.
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 10)
	_details.add_child(top)
	_picture = Control.new()
	_picture.custom_minimum_size = Vector2(56, 56)
	_picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_picture.draw.connect(_draw_picture)
	top.add_child(_picture)
	var heading := VBoxContainer.new()
	heading.add_theme_constant_override("separation", 2)
	heading.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(heading)
	_title = UITheme.heading("", 19)
	_title.autowrap_mode = TextServer.AUTOWRAP_WORD
	heading.add_child(_title)
	_chapter_label = UITheme.label("", 14, PURPLE.lightened(0.25))
	heading.add_child(_chapter_label)
	_state_badge_box = HBoxContainer.new()
	heading.add_child(_state_badge_box)
	var close := Button.new()
	close.custom_minimum_size = Vector2(34, 34)
	close.tooltip_text = "Close (Esc)"
	close.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	close.pressed.connect(_close_popup)
	UITheme.sounds(close)
	var cross := Control.new()
	cross.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	cross.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cross.draw.connect(func() -> void:
		var middle := (cross.size / 2.0).floor()
		for step in range(-4, 5):
			cross.draw_rect(Rect2(middle + Vector2(step, step) * 1.0 - Vector2(1, 1), Vector2(2, 2)), UITheme.TEXT)
			cross.draw_rect(Rect2(middle + Vector2(step, -step) * 1.0 - Vector2(1, 1), Vector2(2, 2)), UITheme.TEXT)
	)
	close.add_child(cross)
	top.add_child(close)
	_details.add_child(_rule())
	# Two columns, as in the book: what it asks, and what it pays.
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 14)
	_details.add_child(columns)
	var tasks := VBoxContainer.new()
	tasks.add_theme_constant_override("separation", 4)
	tasks.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tasks.size_flags_stretch_ratio = 1.4
	columns.add_child(tasks)
	tasks.add_child(_purple_heading("Tasks"))
	_objectives = VBoxContainer.new()
	_objectives.add_theme_constant_override("separation", 3)
	tasks.add_child(_objectives)
	var overall_line := HBoxContainer.new()
	overall_line.add_theme_constant_override("separation", 8)
	tasks.add_child(overall_line)
	_overall = Control.new()
	_overall.custom_minimum_size = Vector2(150, 14)
	_overall.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_overall.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_overall.draw.connect(_draw_overall)
	overall_line.add_child(_overall)
	_overall_label = UITheme.label("", 13, UITheme.DIM)
	overall_line.add_child(_overall_label)
	var divider := ColorRect.new()
	divider.color = Color(0.48, 0.36, 0.2, 0.6)
	divider.custom_minimum_size = Vector2(1, 0)
	columns.add_child(divider)
	var rewards_column := VBoxContainer.new()
	rewards_column.add_theme_constant_override("separation", 4)
	rewards_column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	columns.add_child(rewards_column)
	rewards_column.add_child(_purple_heading("Rewards"))
	_rewards = VBoxContainer.new()
	_rewards.add_theme_constant_override("separation", 4)
	rewards_column.add_child(_rewards)
	_details.add_child(_rule())
	_text = UITheme.label("", 15)
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD
	_text.custom_minimum_size = Vector2(300, 0)
	_details.add_child(_text)
	_hint = UITheme.label("", 14, UITheme.INFO.lightened(0.2))
	_hint.autowrap_mode = TextServer.AUTOWRAP_WORD
	_hint.custom_minimum_size = Vector2(300, 0)
	_details.add_child(_hint)
	# What it needs, and what it opens.
	_needs_box = VBoxContainer.new()
	_needs_box.add_theme_constant_override("separation", 3)
	_details.add_child(_needs_box)
	_needs_box.add_child(UITheme.strong("Needs", 14, UITheme.HEADING))
	_needs = HFlowContainer.new()
	_needs.add_theme_constant_override("h_separation", 6)
	_needs.add_theme_constant_override("v_separation", 4)
	_needs_box.add_child(_needs)
	_leads_box = VBoxContainer.new()
	_leads_box.add_theme_constant_override("separation", 3)
	_details.add_child(_leads_box)
	_leads_box.add_child(UITheme.strong("Leads to", 14, UITheme.HEADING))
	_leads = HFlowContainer.new()
	_leads.add_theme_constant_override("h_separation", 6)
	_leads.add_theme_constant_override("v_separation", 4)
	_leads_box.add_child(_leads)
	_status = UITheme.label("", 14, UITheme.DIM)
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD
	_status.custom_minimum_size = Vector2(300, 0)
	_details.add_child(_status)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 8)
	_details.add_child(buttons)
	_track = UITheme.primary_button("Track quest", func() -> void:
		if _selected != "":
			_book.toggle_track(_selected)
			_show_details()
	, 170.0)
	buttons.add_child(_track)
	_map_button = UITheme.button("Show on map", func() -> void:
		if _selected != "" and _book.show_on_map(_selected) != null:
			Events.announcement.emit("", "Marked on your map")
	, 170.0)
	_map_button.tooltip_text = "Set a waypoint to the nearest place for this quest, or the way out to land of its level."
	buttons.add_child(_map_button)


## The quest's page sits in the lower part of the tree, so the quest it
## belongs to still shows above it.
func _place_popup() -> void:
	if _popup == null or _map_stack == null:
		return
	var room := _map_stack.size if _map_stack.size.x > 10.0 else _map_stack.custom_minimum_size
	var width := minf(640.0, room.x - 28.0)
	var height := clampf(room.y * 0.62, 220.0, room.y - 24.0)
	_popup.size = Vector2(width, height)
	_popup.position = Vector2(floorf((room.x - width) / 2.0), floorf(room.y - height - 10.0))


func _open_popup() -> void:
	_popup_open = _selected != ""
	_place_popup()
	_show_details()


func _close_popup() -> void:
	_popup_open = false
	_popup.visible = false
	if _canvas:
		_canvas.queue_redraw()


## Esc closes the quest's page before it closes the book.
func _input(event: InputEvent) -> void:
	if _popup_open and is_visible_in_tree() and event.is_action_pressed("ui_cancel"):
		_close_popup()
		get_viewport().set_input_as_handled()


func _rule() -> ColorRect:
	var rule := ColorRect.new()
	rule.color = Color(0.48, 0.36, 0.2, 0.6)
	rule.custom_minimum_size = Vector2(200, 1)
	return rule


func _purple_heading(text: String) -> Label:
	var label := UITheme.heading(text, 16)
	label.add_theme_color_override("font_color", PURPLE.lightened(0.2))
	return label


## One entry of the key above the tree: a small node in that look and its name.
func _legend(look: String, text: String) -> HBoxContainer:
	var box := HBoxContainer.new()
	box.add_theme_constant_override("separation", 5)
	var sample := Control.new()
	sample.custom_minimum_size = Vector2(20, 20)
	sample.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	sample.draw.connect(func() -> void:
		_draw_frame(sample, Rect2(1, 1, 18, 18), 1.0, look, PURPLE, false, 0.0)
		if look == "done":
			_draw_tick(sample, Vector2(13, 13), 1.0)
		elif look == "progress":
			sample.draw_rect(Rect2(4, 14, 7, 2), PURPLE.lightened(0.3))
		elif look == "open":
			_draw_bang(sample, Vector2(13, 1), 1.0)
	)
	box.add_child(sample)
	_legend_samples.append(sample)
	var words := UITheme.label(text, 14, UITheme.DIM)
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	box.add_child(words)
	return box


func _small_button(text: String, tip: String, action: Callable) -> Button:
	var button := UITheme.button(text, action, 38.0)
	button.custom_minimum_size = Vector2(38, 38)
	button.tooltip_text = tip
	return button


func _set_view(view: String) -> void:
	_view = view
	if view == "map":
		_quest_search.text = ""
	refresh()


## Opens the book at one quest: its chapter, centred, with its page open.
func open_entry(id: String) -> void:
	if not QuestBookDB.find(id).is_empty():
		_go_to(id)


func _go_to(id: String) -> void:
	var page_id := QuestBookDB.page_of(id)
	if page_id == "":
		return
	_page = page_id
	_selected = id
	_view = "map"
	if _quest_search:
		_quest_search.text = ""
	_expand_category_of(page_id)
	_popup_open = true
	_place_popup()
	_focus_quest(id)
	if _book:
		_refresh_looks()
		refresh()


func _expand_category_of(page_id: String) -> void:
	var category: String = QuestBookDB.page(page_id).get("category", "")
	if category != "":
		_collapsed[category] = false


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
	var order := {"open": 0, "done": 1, "waiting": 2, "locked": 3}
	found.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return order[_book.state(a["id"])] < order[_book.state(b["id"])])
	_list.add_child(_section("Search: %d found" % found.size(), "Click a quest to see it in its chapter's tree."))
	for quest in found.slice(0, 40):
		var id: String = quest["id"]
		var state := _book.state(id)
		var panel := _row_panel(id == _selected)
		panel.mouse_filter = Control.MOUSE_FILTER_STOP
		panel.gui_input.connect(func(event: InputEvent) -> void:
			if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
				_go_to(id)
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
			_go_to(id)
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
	var done: bool = have >= need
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


func refresh() -> void:
	if _book == null:
		_book = player.get_parent().get_node("QuestBook")
		_book.changed.connect(refresh_if_open)
		# Open close in on what can be worked on now, not on the whole book.
		var start := _start_quest()
		if start != "":
			_page = QuestBookDB.page_of(start)
			_selected = start
		else:
			_page = str(QuestBookDB.pages()[0]["id"])
		_expand_category_of(_page)
		if _selected != "":
			_focus_quest(_selected)
		else:
			_fit_page(false)
	if _page == "" or QuestBookDB.page(_page).is_empty():
		_page = str(QuestBookDB.pages()[0]["id"])
		_expand_category_of(_page)
	var searching: bool = _quest_search.text.strip_edges() != ""
	var on_map: bool = _view == "map" and not searching
	for view: String in _view_buttons:
		(_view_buttons[view] as Button).set_pressed_no_signal(view == _view and not searching)
	_canvas.visible = on_map
	_list_scroll.visible = not on_map
	for tool in _map_tools:
		tool.visible = on_map
	var page := QuestBookDB.page(_page)
	PURPLE = page.get("color", Color("e0b860"))
	var done := _book.count_done()
	var total := _book.count_all()
	_progress_label.text = "Whole book: %d%%   ·   %d / %d" % [roundi(100.0 * done / maxf(total, 1)), done, total]
	_progress_bar.max_value = total
	_progress_bar.value = done
	_zoom_label.text = "%d%%" % roundi(_zoom * 100.0)
	if _selected != "" and QuestBookDB.page_of(_selected) != _page:
		_selected = ""
		_popup_open = false
	var crumb := "%s  /  %s" % [QuestBookDB.category_name(str(page.get("category", ""))), str(page.get("name", ""))]
	if _selected != "":
		crumb += "  /  " + str(QuestBookDB.find(_selected)["title"])
	_crumb.text = crumb if on_map else ("Search" if searching else "Open quests, jobs and errands")
	_crumb.add_theme_color_override("font_color", PURPLE.lightened(0.35))
	_update_sidebar()
	for sample in _legend_samples:
		sample.queue_redraw()
	_refresh_looks()
	_show_details()
	_canvas.queue_redraw()
	if searching:
		_fill_search()
	elif not on_map:
		_fill_list()


## The quest to open the book at: the tracked one, or the first one open.
func _start_quest() -> String:
	if not _book.tracked.is_empty() and _book.is_open(_book.tracked[0]):
		return _book.tracked[0]
	for entry in QuestBookDB.pages():
		for id: String in entry["quests"]:
			if _book.is_open(id):
				return id
	return ""


func _first_open_in_page(page_id: String) -> String:
	for id: String in QuestBookDB.page(page_id).get("quests", []):
		if _book and _book.is_open(id):
			return id
	return ""


func _open_page(page_id: String) -> void:
	_page = page_id
	_view = "map"
	_quest_search.text = ""
	_close_popup()
	var open := _first_open_in_page(page_id)
	if open != "":
		_selected = open
		_focus_quest(open)
	else:
		_selected = ""
		_fit_page(false)
	refresh()


## How a quest looks now: "done", "progress" (open and partly done), "open",
## "waiting" (only the level is missing) or "locked".
func _look(id: String) -> String:
	var state := _book.state(id)
	if state == "open" and _share_done(QuestBookDB.find(id)) > 0.0:
		return "progress"
	return state


var _shares: Dictionary = {}


func _refresh_looks() -> void:
	_looks_left = 0.5
	_looks.clear()
	_shares.clear()
	if _book == null:
		return
	for id: String in QuestBookDB.page(_page).get("quests", []):
		var state := _book.state(id)
		var share := _share_done(QuestBookDB.find(id)) if state == "open" else (1.0 if state == "done" else 0.0)
		_shares[id] = share
		_looks[id] = "progress" if state == "open" and share > 0.0 else state


# --- layout: each page is a tree, read from left to right

## Lays out a page once: each quest's column is the longest path to it from
## the page's first quests, so every path runs rightwards; its row comes from
## the quest it follows most closely, so a chain stays on one line and
## branches fan out above and below. Quests that need nothing on the page and
## open nothing on it sit in a grid underneath, by the level they open at.
func _layout(page_id: String) -> Dictionary:
	if _layouts.has(page_id):
		return _layouts[page_id]
	var ids: Array[String] = []
	ids.assign(QuestBookDB.page(page_id).get("quests", []))
	var on_page := {}
	for id in ids:
		on_page[id] = true
	var parents := {}
	var kids := {}
	var outside := {}
	for id in ids:
		kids[id] = []
	for id in ids:
		var inside: Array[String] = []
		var away: Array[String] = []
		for need: String in QuestBookDB.find(id).get("requires", []):
			if on_page.has(need):
				inside.append(need)
			else:
				away.append(need)
		parents[id] = inside
		if not away.is_empty():
			outside[id] = away
		for need in inside:
			(kids[need] as Array).append(id)
	var depth := {}
	var depth_of := func(id: String, self_ref: Callable) -> int:
		if depth.has(id):
			return int(depth[id])
		depth[id] = 0
		var best := 0
		for need: String in parents[id]:
			best = maxi(best, int(self_ref.call(need, self_ref)) + 1)
		depth[id] = best
		return best
	for id in ids:
		depth_of.call(id, depth_of)
	# Each quest hangs under the deepest quest it needs.
	var tree_kids := {}
	for id in ids:
		tree_kids[id] = []
	var roots: Array[String] = []
	for id in ids:
		var inside: Array = parents[id]
		var primary := ""
		for need: String in inside:
			if int(depth[need]) < int(depth[id]) and (primary == "" or int(depth[need]) > int(depth[primary])):
				primary = need
		if primary == "":
			roots.append(id)
		else:
			(tree_kids[primary] as Array).append(id)
	var span := {}
	var span_of := func(id: String, self_ref: Callable) -> float:
		var total := 0.0
		for child: String in tree_kids[id]:
			total += float(self_ref.call(child, self_ref))
		span[id] = maxf(total, 1.0)
		return float(span[id])
	var pos := {}
	var place := func(id: String, top: float, self_ref: Callable) -> void:
		var row := top + float(span[id]) / 2.0 - 0.5
		pos[id] = Vector2(float(depth[id]) * STEP.x, row * STEP.y)
		var cursor := top
		for child: String in tree_kids[id]:
			self_ref.call(child, cursor, self_ref)
			cursor += float(span[child])
	var loose: Array[String] = []
	var row_cursor := 0.0
	var trees := 0
	for id in roots:
		if (kids[id] as Array).is_empty():
			loose.append(id)
			continue
		span_of.call(id, span_of)
		place.call(id, row_cursor, place)
		row_cursor += float(span[id]) + 0.5
		trees += 1
	for id in ids:
		if not pos.has(id) and not id in loose:
			loose.append(id)
	if not loose.is_empty():
		var order := {}
		for index in ids.size():
			order[ids[index]] = index
		loose.sort_custom(func(a: String, b: String) -> bool:
			var level_a := QuestBook.level_of(a)
			var level_b := QuestBook.level_of(b)
			if level_a != level_b:
				return level_a < level_b
			return int(order[a]) < int(order[b])
		)
		var rows := clampi(ceili(sqrt(loose.size() / 2.0)), 1, 6)
		var columns := ceili(float(loose.size()) / float(rows))
		var top_row := row_cursor + 0.5 if trees > 0 else 0.0
		for index in loose.size():
			var column := index % columns
			var line := floori(float(index) / float(columns))
			pos[loose[index]] = Vector2(float(column) * STEP.x, (top_row + float(line)) * STEP.y)
	var bounds := Rect2()
	var first := true
	for id: String in pos:
		var point: Vector2 = pos[id]
		if first:
			bounds = Rect2(point, Vector2.ZERO)
			first = false
		else:
			bounds = bounds.expand(point)
	var result := {"pos": pos, "bounds": bounds, "outside": outside, "parents": parents}
	_layouts[page_id] = result
	return result


# --- moving around

func _to_screen(point: Vector2) -> Vector2:
	return (point - _center) * _zoom + _canvas.size / 2.0


func _to_map(point: Vector2) -> Vector2:
	return (point - _canvas.size / 2.0) / _zoom + _center


func _room() -> Vector2:
	return _canvas.size if _canvas and _canvas.size.x > 10.0 else Vector2(720, 460)


func _set_zoom(value: float, around: Vector2) -> void:
	var before := _to_map(around)
	_zoom = clampf(value, ZOOM_MIN, ZOOM_MAX)
	_center += before - _to_map(around)
	_zoom_label.text = "%d%%" % roundi(_zoom * 100.0)
	_canvas.queue_redraw()


## Centres on one quest at a readable size; with its page open, the quest
## sits above the page.
func _focus_quest(id: String) -> void:
	var pos: Dictionary = _layout(_page)["pos"] if _page != "" else {}
	if not pos.has(id):
		return
	_zoom = READING_ZOOM
	_center = pos[id]
	if _popup_open:
		_center.y += _room().y * 0.3 / _zoom
	if _zoom_label:
		_zoom_label.text = "%d%%" % roundi(_zoom * 100.0)


## Pulls back until the whole page shows.
func _fit_page(and_refresh: bool = true) -> void:
	var bounds: Rect2 = _layout(_page)["bounds"]
	_center = bounds.get_center()
	var room := _room()
	var fit := minf(room.x / maxf(bounds.size.x + STEP.x * 1.6, 1.0), room.y / maxf(bounds.size.y + STEP.y * 1.6, 1.0))
	_zoom = clampf(fit, ZOOM_MIN, READING_ZOOM)
	if and_refresh:
		_close_popup()
		refresh()


func _recentre() -> void:
	var open := _start_quest()
	if open == "":
		return
	_view = "map"
	_page = QuestBookDB.page_of(open)
	_selected = open
	_expand_category_of(_page)
	_close_popup()
	_focus_quest(open)
	refresh()


## Moves the tree so a quest shows above its open page.
func _keep_above_popup(id: String) -> void:
	var pos: Dictionary = _layout(_page)["pos"]
	if not pos.has(id):
		return
	var screen := _to_screen(pos[id])
	var limit := _popup.position.y - (BIG * _zoom) / 2.0 - 24.0
	if screen.y > limit:
		_center.y += (screen.y - maxf(limit * 0.6, 40.0)) / _zoom


func _node_at(point: Vector2) -> String:
	var map_point := _to_map(point)
	var pos: Dictionary = _layout(_page)["pos"]
	for id: String in pos:
		var at: Vector2 = pos[id]
		var half := (BIG if QuestBookDB.find(id)["big"] else NODE) / 2.0 + 2.0
		if absf(at.x - map_point.x) < half and absf(at.y - map_point.y) < half:
			return id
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
						_open_popup()
						_keep_above_popup(id)
						refresh()
					elif _popup_open:
						_close_popup()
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
	elif event is InputEventMagnifyGesture:
		var pinch := event as InputEventMagnifyGesture
		_set_zoom(_zoom * pinch.factor, pinch.position)
	elif event is InputEventPanGesture:
		var pan := event as InputEventPanGesture
		_center += pan.delta * 12.0 / _zoom
		_canvas.queue_redraw()


# --- drawing: pixel frames and paths, in whole pixels

func _texture(spec: Dictionary) -> Texture2D:
	var key := str(spec)
	if not _textures.has(key):
		_textures[key] = QuestBookDB.icon_texture(spec)
	return _textures[key]


## A filled rectangle snapped to whole pixels.
func _box(target: CanvasItem, rect: Rect2, color: Color) -> void:
	var start := rect.position.round()
	var end := rect.end.round()
	if end.x > start.x and end.y > start.y:
		target.draw_rect(Rect2(start, end - start), color)


## A quest's frame in its look: an outline in the frame's own deep tone, a
## bevel lit from the upper left, and a dark well for the picture. Milestones
## have stepped corners and a stud at each corner.
func _draw_frame(target: CanvasItem, rect: Rect2, u: float, look: String, color: Color, big: bool, pulse: float) -> void:
	var base := IRON_DARK
	match look:
		"done":
			base = DONE_METAL
		"open":
			base = color.lerp(color.lightened(0.25), pulse * 0.5)
		"progress":
			base = color
		"waiting":
			base = IRON
	var outline := base.darkened(0.62)
	var light := base.lightened(0.3)
	var shade := base.darkened(0.3)
	# The outline, its corners cut (stepped twice on a milestone).
	_notched(target, rect, u * (2.0 if big else 1.0), outline)
	if big:
		_box(target, rect.grow(-u), outline)
	# The rim: lit on its top and left, shaded on its bottom and right.
	var cut := u if big else 0.0
	var rim := rect.grow(-u)
	_notched(target, rim, cut, base)
	_box(target, Rect2(rim.position + Vector2(cut, 0.0), Vector2(rim.size.x - u - cut, u)), light)
	_box(target, Rect2(rim.position + Vector2(0.0, cut), Vector2(u, rim.size.y - u - cut)), light)
	_box(target, Rect2(Vector2(rim.position.x + maxf(u, cut), rim.end.y - u), Vector2(rim.size.x - maxf(u, cut) - cut, u)), shade)
	_box(target, Rect2(Vector2(rim.end.x - u, rim.position.y + maxf(u, cut)), Vector2(u, rim.size.y - maxf(u, cut) - cut)), shade)
	# The well the picture sits in, sunk: its top and left edges in shade.
	var well := rim.grow(-2.0 * u)
	_box(target, well.grow(u), outline)
	var fill := WELL.lerp(base, 0.05 if look == "locked" else 0.14)
	_box(target, well, fill)
	_box(target, Rect2(well.position, Vector2(well.size.x, u)), fill.darkened(0.4))
	_box(target, Rect2(well.position, Vector2(u, well.size.y)), fill.darkened(0.4))
	if big:
		# A stud at each inner corner.
		var stud := DONE_METAL.lightened(0.25) if look != "locked" else IRON.lightened(0.15)
		var inner := rim.grow(-u)
		for corner: Vector2 in [inner.position, Vector2(inner.end.x - 2.0 * u, inner.position.y), Vector2(inner.position.x, inner.end.y - 2.0 * u), inner.end - Vector2(2.0, 2.0) * u]:
			_box(target, Rect2(corner, Vector2(2.0, 2.0) * u), stud.darkened(0.35))
			_box(target, Rect2(corner, Vector2(u, u)), stud)


## A rectangle with its corners cut by `cut` pixels.
func _notched(target: CanvasItem, rect: Rect2, cut: float, color: Color) -> void:
	if cut <= 0.0:
		_box(target, rect, color)
		return
	_box(target, Rect2(rect.position + Vector2(cut, 0.0), rect.size - Vector2(cut * 2.0, 0.0)), color)
	_box(target, Rect2(rect.position + Vector2(0.0, cut), rect.size - Vector2(0.0, cut * 2.0)), color)


## A small green plate with a tick; `at` is its lower right corner.
func _draw_tick(target: CanvasItem, at: Vector2, u: float) -> void:
	var plate := Rect2(at - Vector2(7.0, 7.0) * u, Vector2(7.0, 7.0) * u)
	_box(target, plate, Color("1d4a1a"))
	_box(target, plate.grow(-u), Color("3e8a32"))
	for cell: Vector2 in [Vector2(0, 2), Vector2(1, 3), Vector2(2, 2), Vector2(3, 1), Vector2(4, 0)]:
		_box(target, Rect2(plate.position + (cell + Vector2(1, 1)) * u, Vector2(u, u)), Color("d8f8b0"))


## A small gold plate with "!" for a quest that can be started; `at` is its
## upper left corner.
func _draw_bang(target: CanvasItem, at: Vector2, u: float) -> void:
	var plate := Rect2(at, Vector2(5.0, 7.0) * u)
	_box(target, plate, Color("6a420c"))
	_box(target, plate.grow(-u), UITheme.GOLD)
	_box(target, Rect2(at + Vector2(2.0, 1.0) * u, Vector2(1.0, 3.0) * u), Color("3a2206"))
	_box(target, Rect2(at + Vector2(2.0, 5.0) * u, Vector2(u, u)), Color("3a2206"))


## A small pixel diamond, where a path comes in from another chapter.
func _draw_pin(target: CanvasItem, at: Vector2, u: float, color: Color) -> void:
	for line in range(-3, 4):
		var half := 3 - absi(line)
		_box(target, Rect2(at + Vector2(-float(half) - 0.5, float(line) - 0.5) * u, Vector2(float(half) * 2.0 + 1.0, 1.0) * u), color.darkened(0.55))
	for line in range(-2, 3):
		var half := 2 - absi(line)
		_box(target, Rect2(at + Vector2(-float(half) - 0.5, float(line) - 0.5) * u, Vector2(float(half) * 2.0 + 1.0, 1.0) * u), color)


## An axis-aligned piece of path, solid or dashed.
func _segment(a: Vector2, b: Vector2, width: float, color: Color, dashed: bool) -> void:
	var low := Vector2(minf(a.x, b.x), minf(a.y, b.y))
	var high := Vector2(maxf(a.x, b.x), maxf(a.y, b.y))
	var across: bool = absf(a.y - b.y) < 0.5
	var half := width / 2.0
	if not dashed:
		_box(_canvas, Rect2(low - Vector2(half, half), high - low + Vector2(width, width)), color)
		return
	var dash := maxf(8.0 * _zoom, 3.0)
	var gap := maxf(6.0 * _zoom, 3.0)
	var length := (high.x - low.x) if across else (high.y - low.y)
	var at := 0.0
	while at < length:
		var stop := minf(at + dash, length)
		if across:
			_box(_canvas, Rect2(Vector2(low.x + at, low.y - half), Vector2(stop - at, width)), color)
		else:
			_box(_canvas, Rect2(Vector2(low.x - half, low.y + at), Vector2(width, stop - at)), color)
		at += dash + gap


## A path from a quest to one it opens: along the row, down or up just
## before the column it reaches, then along again. Square corners keep it
## crisp.
func _route(from: Vector2, to: Vector2) -> PackedVector2Array:
	if absf(from.y - to.y) < 1.0 or absf(from.x - to.x) < 1.0:
		return PackedVector2Array([from, to])
	var turn := to.x - STEP.x * _zoom * 0.5
	if turn <= from.x:
		turn = (from.x + to.x) / 2.0
	turn = roundf(turn)
	return PackedVector2Array([from, Vector2(turn, from.y), Vector2(turn, to.y), to])


func _route_on_screen(points: PackedVector2Array, canvas_size: Vector2) -> bool:
	var low := points[0]
	var high := points[0]
	for point in points:
		low = Vector2(minf(low.x, point.x), minf(low.y, point.y))
		high = Vector2(maxf(high.x, point.x), maxf(high.y, point.y))
	return not (high.x < -8.0 or high.y < -8.0 or low.x > canvas_size.x + 8.0 or low.y > canvas_size.y + 8.0)


## Which kind of path joins a quest to one it opens: "done" when both are
## done, "open" when the first is done and the second can be worked on,
## otherwise "locked".
func _path_kind(need: String, id: String) -> String:
	var look: String = _looks.get(id, "locked")
	if look == "done":
		return "done"
	if _book.is_done(need) and (look == "open" or look == "progress"):
		return "open"
	return "locked"


func _draw_map() -> void:
	var canvas_size := _canvas.size
	_canvas.draw_rect(Rect2(Vector2.ZERO, canvas_size), MAP_BACK)
	# A faint grid of dots in the chapter's colour, moving with the map.
	var grid := 32.0 * _zoom
	if grid > 6.0:
		var origin := _to_screen(Vector2.ZERO)
		var start := Vector2(fposmod(origin.x, grid), fposmod(origin.y, grid))
		var dot := Color(PURPLE.darkened(0.3), 0.16)
		var y := start.y
		while y < canvas_size.y:
			var x := start.x
			while x < canvas_size.x:
				_canvas.draw_rect(Rect2(Vector2(x, y).floor(), Vector2(2, 2)), dot)
				x += grid
			y += grid
	if _book == null or _page == "":
		return
	var layout := _layout(_page)
	var pos: Dictionary = layout["pos"]
	var parents: Dictionary = layout["parents"]
	var outside: Dictionary = layout["outside"]
	var u := maxf(1.0, floorf(2.0 * _zoom))
	var width := maxf(2.0, roundf(4.0 * _zoom))
	var font := UITheme.get_theme().default_font
	var bold := UITheme.bold()
	var now := Time.get_ticks_msec() / 1000.0
	var pulse := 0.5 + 0.5 * sin(now * 3.3)
	# The paths: locked ones dashed and dim at the back, done ones in gold,
	# and the paths to what can be worked on now bright on top.
	var routes := {"locked": [], "done": [], "open": []}
	for id: String in pos:
		for need: String in parents[id]:
			var points := _route(_to_screen(pos[need]).round(), _to_screen(pos[id]).round())
			if _route_on_screen(points, canvas_size):
				(routes[_path_kind(need, id)] as Array).append(points)
	var colors := {"locked": Color(0.40, 0.36, 0.44), "done": DONE_METAL, "open": PURPLE.lightened(0.15)}
	for kind: String in ["done", "open"]:
		for points: PackedVector2Array in routes[kind]:
			for index in points.size() - 1:
				_segment(points[index], points[index + 1], width + 2.0 * u, LINE_BACK, false)
	for kind: String in ["locked", "done", "open"]:
		var color: Color = colors[kind]
		for points: PackedVector2Array in routes[kind]:
			for index in points.size() - 1:
				_segment(points[index], points[index + 1], width, color, kind == "locked")
	# Little lights run along the paths to what can be worked on now.
	var spacing := maxf(26.0 * _zoom, 12.0)
	for points: PackedVector2Array in routes["open"]:
		var travelled := fposmod(now * 40.0 * _zoom, spacing)
		var length := 0.0
		for index in points.size() - 1:
			var piece := points[index].distance_to(points[index + 1])
			while travelled < length + piece:
				var at := points[index].lerp(points[index + 1], (travelled - length) / maxf(piece, 0.001))
				_box(_canvas, Rect2(at - Vector2(u, u), Vector2(2.0, 2.0) * u), PURPLE.lightened(0.6))
				travelled += spacing
			length += piece
	# Paths that come in from other chapters end in a small pin.
	for id: String in outside:
		var at := _to_screen(pos[id]).round()
		var half := (BIG if QuestBookDB.find(id)["big"] else NODE) * _zoom / 2.0
		var all_done := true
		for need: String in outside[id]:
			if not _book.is_done(need):
				all_done = false
		var stub_end := at - Vector2(roundf(STEP.x * 0.42 * _zoom) + half, 0.0)
		var stub_color := DONE_METAL if all_done else Color(0.40, 0.36, 0.44)
		_segment(stub_end, at, width, stub_color, not all_done)
		_draw_pin(_canvas, stub_end, u, stub_color)
	# The quests.
	for id: String in pos:
		var quest := QuestBookDB.find(id)
		var big: bool = quest["big"]
		var side := maxf(roundf((BIG if big else NODE) * _zoom / 2.0) * 2.0, 8.0)
		var center := _to_screen(pos[id]).round()
		var rect := Rect2(center - Vector2(side, side) / 2.0, Vector2(side, side))
		if rect.end.x < -20.0 or rect.end.y < -20.0 or rect.position.x > canvas_size.x + 20.0 or rect.position.y > canvas_size.y + 40.0:
			continue
		var look: String = _looks.get(id, "locked")
		_draw_node(rect, u, id, quest, look, pulse)
		if _zoom >= LABEL_ZOOM or id == _selected:
			var max_width := STEP.x * _zoom - 8.0
			var text := _fit_text(font, str(quest["title"]), 13, max_width)
			var text_width := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
			var top := rect.end.y + 2.0 * u
			if look == "progress":
				top = rect.end.y + 4.0 * u + 1.0
			elif look == "waiting" and _zoom >= 0.55:
				top = rect.end.y + 9.0
			var pill := Rect2(Vector2(roundf(center.x - text_width / 2.0 - 4.0), roundf(top)), Vector2(roundf(text_width + 8.0), 17.0))
			_canvas.draw_rect(pill, Color(MAP_BACK, 0.86))
			var tone := Color.WHITE if id == _selected else (Color(0.98, 0.84, 0.5) if look == "done" else (UITheme.TEXT if look == "open" or look == "progress" else UITheme.DIM))
			_canvas.draw_string(font, pill.position + Vector2(4, 13), text, HORIZONTAL_ALIGNMENT_LEFT, max_width, 13, tone)
	_draw_overview(canvas_size)
	# The name of the quest under the mouse, and how it stands.
	if _hover != "" and pos.has(_hover):
		var quest := QuestBookDB.find(_hover)
		var at := _to_screen(pos[_hover]) + Vector2(0, -((BIG if quest["big"] else NODE) * _zoom / 2.0) - 8.0)
		var text: String = quest["title"]
		var note := _hover_note(_hover)
		var box_width := maxf(bold.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x, font.get_string_size(note, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x) + 18.0
		var box := Rect2((at - Vector2(box_width / 2.0, 40.0)).round(), Vector2(roundf(box_width), 40.0))
		box.position.x = clampf(box.position.x, 4.0, maxf(canvas_size.x - box.size.x - 4.0, 4.0))
		box.position.y = maxf(box.position.y, 4.0)
		_canvas.draw_rect(box, Color(0.088, 0.067, 0.049, 0.96))
		_canvas.draw_rect(box, PURPLE.darkened(0.2), false, 2.0)
		_canvas.draw_string(bold, box.position + Vector2(9, 17), text, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, UITheme.HEADING)
		_canvas.draw_string(font, box.position + Vector2(9, 33), note, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, UITheme.DIM)
	# A dark edge, two pixels wide, all round.
	_canvas.draw_rect(Rect2(Vector2.ZERO, canvas_size), Color(0, 0, 0, 0.45), false, 2.0)


## Text cut to fit a width, with ".." where it was cut.
func _fit_text(font: Font, text: String, font_size: int, width: float) -> String:
	if font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x <= width:
		return text
	var cut := text
	while cut.length() > 1 and font.get_string_size(cut + "..", HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x > width:
		cut = cut.substr(0, cut.length() - 1)
	return cut.strip_edges() + ".."


## One quest on the tree.
func _draw_node(rect: Rect2, u: float, id: String, quest: Dictionary, look: String, pulse: float) -> void:
	var big: bool = quest["big"]
	# What can be started glows round its frame.
	if look == "open":
		var halo := rect.grow(2.0 * u)
		var glow := Color(PURPLE.lightened(0.35), 0.25 + 0.45 * pulse)
		_box(_canvas, Rect2(halo.position + Vector2(u, 0.0), Vector2(halo.size.x - 2.0 * u, u)), glow)
		_box(_canvas, Rect2(Vector2(halo.position.x + u, halo.end.y - u), Vector2(halo.size.x - 2.0 * u, u)), glow)
		_box(_canvas, Rect2(halo.position + Vector2(0.0, u), Vector2(u, halo.size.y - 2.0 * u)), glow)
		_box(_canvas, Rect2(Vector2(halo.end.x - u, halo.position.y + u), Vector2(u, halo.size.y - 2.0 * u)), glow)
	_draw_frame(_canvas, rect, u, look, PURPLE, big, pulse)
	# The picture, at a whole multiple of its size where there is room.
	var well := rect.grow(-4.0 * u)
	var side := well.size.x
	if side >= 16.0:
		side = floorf(side / 16.0) * 16.0
	var picture := Rect2((well.get_center() - Vector2(side, side) / 2.0).round(), Vector2(side, side))
	var tint := QuestBookDB.icon_tint(quest["icon"])
	match look:
		"locked":
			tint = Color(0.17, 0.15, 0.21, 0.95)
		"waiting":
			tint = tint.darkened(0.45)
	_canvas.draw_texture_rect(_texture(quest["icon"]), picture, false, tint)
	# The marks: a tick, a "!", a bar of progress, a padlock, a level.
	if _zoom >= 0.35:
		match look:
			"done":
				_draw_tick(_canvas, rect.end + Vector2(2.0, 2.0) * u, u)
			"open":
				_draw_bang(_canvas, Vector2(rect.end.x - 3.0 * u, rect.position.y - 2.0 * u), u)
			"progress":
				var bar := Rect2(Vector2(rect.position.x + u, rect.end.y + u), Vector2(rect.size.x - 2.0 * u, 3.0 * u))
				_box(_canvas, bar, PURPLE.darkened(0.62))
				var inner := bar.grow(-u)
				_box(_canvas, inner, WELL)
				var share: float = clampf(float(_shares.get(id, 0.0)), 0.0, 1.0)
				_box(_canvas, Rect2(inner.position, Vector2(maxf(inner.size.x * share, u), inner.size.y)), PURPLE.lightened(0.35))
			"locked":
				var lock_side := 8.0 * u
				_canvas.draw_texture_rect(UITheme.lock_texture(), Rect2(rect.end - Vector2(lock_side * 0.75, lock_side * 0.75), Vector2(lock_side, lock_side)), false, Color(0.88, 0.84, 0.92))
			"waiting":
				if _zoom >= 0.55:
					var words := "Lv %d" % QuestBook.level_of(id)
					var font := UITheme.get_theme().default_font
					var tag_width := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 8.0
					var tag := Rect2(Vector2(roundf(rect.get_center().x - tag_width / 2.0), rect.end.y - 8.0), Vector2(roundf(tag_width), 15.0))
					_box(_canvas, tag, Color("3a2a10"))
					_box(_canvas, tag.grow(-1.0), Color("221708"))
					_canvas.draw_string(font, tag.position + Vector2(4, 12), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UITheme.GOLD)
	# The chosen quest, and the one under the mouse, have a ring round them.
	if id == _selected or id == _hover:
		var ring := rect.grow(3.0 * u + 1.0)
		var tone := Color(1.0, 0.95, 0.8, 0.95) if id == _selected else Color(1.0, 0.95, 0.8, 0.45)
		_box(_canvas, Rect2(ring.position + Vector2(u, 0.0), Vector2(ring.size.x - 2.0 * u, u)), tone)
		_box(_canvas, Rect2(Vector2(ring.position.x + u, ring.end.y - u), Vector2(ring.size.x - 2.0 * u, u)), tone)
		_box(_canvas, Rect2(ring.position + Vector2(0.0, u), Vector2(u, ring.size.y - 2.0 * u)), tone)
		_box(_canvas, Rect2(Vector2(ring.end.x - u, ring.position.y + u), Vector2(u, ring.size.y - 2.0 * u)), tone)


func _hover_note(id: String) -> String:
	var look: String = _looks.get(id, "locked")
	match look:
		"done":
			return "Completed"
		"progress":
			return "In progress: %d%%" % roundi(100.0 * float(_shares.get(id, 0.0)))
		"open":
			return "Available: click to read it"
		"waiting":
			return "Opens at level %d" % QuestBook.level_of(id)
	var needs: PackedStringArray = []
	for need: String in QuestBookDB.find(id).get("requires", []):
		if not _book.is_done(need):
			needs.append(str(QuestBookDB.find(need).get("title", need)))
	return "Locked: after " + ", ".join(needs.slice(0, 2)) if not needs.is_empty() else "Locked"


## A small picture of the whole page in the corner: every quest a dot in its
## look's colour, and a frame round what the tree shows now.
func _draw_overview(canvas_size: Vector2) -> void:
	var layout := _layout(_page)
	var bounds: Rect2 = (layout["bounds"] as Rect2).grow(60.0)
	if bounds.size.x < 1.0 or bounds.size.y < 1.0 or canvas_size.x < 300.0:
		return
	var pos: Dictionary = layout["pos"]
	var box := Rect2(Vector2(canvas_size.x - 150.0, 10.0), Vector2(140, 82))
	if _popup_open:
		return
	_canvas.draw_rect(box, Color(0.050, 0.038, 0.028, 0.92))
	_canvas.draw_rect(box, PURPLE.darkened(0.35), false, 2.0)
	var overview_scale := minf((box.size.x - 8.0) / bounds.size.x, (box.size.y - 8.0) / bounds.size.y)
	var origin := box.get_center() - bounds.get_center() * overview_scale
	for id: String in pos:
		var look: String = _looks.get(id, "locked")
		var dot: Vector2 = origin + (pos[id] as Vector2) * overview_scale
		var color := DONE_METAL if look == "done" else (PURPLE.lightened(0.3) if look == "open" or look == "progress" else Color(0.4, 0.38, 0.46))
		_canvas.draw_rect(Rect2((dot - Vector2(1.5, 1.5)).round(), Vector2(3, 3)), Color.WHITE if id == _selected else color)
	var view := Rect2(origin + _to_map(Vector2.ZERO) * overview_scale, canvas_size / _zoom * overview_scale).intersection(box)
	if view.size.x > 2.0 and view.size.y > 2.0:
		_canvas.draw_rect(view, Color(1, 1, 1, 0.75), false, 1.0)


# --- the quest's page

func _draw_picture() -> void:
	var quest := QuestBookDB.find(_selected)
	if quest.is_empty():
		return
	var look: String = _looks.get(_selected, "locked")
	var rect := Rect2(Vector2.ZERO, _picture.size)
	_draw_frame(_picture, rect, 2.0, look, PURPLE, quest["big"], 0.5)
	var tint := QuestBookDB.icon_tint(quest["icon"]) if look != "locked" else Color(0.45, 0.43, 0.5)
	_picture.draw_texture_rect(_texture(quest["icon"]), Rect2((rect.get_center() - Vector2(16, 16)).round(), Vector2(32, 32)), false, tint)


var _overall_share := 0.0


func _draw_overall() -> void:
	var rect := Rect2(Vector2(0, 3), Vector2(_overall.size.x, 8))
	_box(_overall, rect, Color("8a683a"))
	var inner := rect.grow(-1.0)
	_box(_overall, inner, Color(0.075, 0.057, 0.042))
	_box(_overall, Rect2(inner.position, Vector2(inner.size.x * _overall_share, inner.size.y)), UITheme.GOOD if _overall_share >= 1.0 else PURPLE)


func _show_details() -> void:
	var quest := QuestBookDB.find(_selected)
	if quest.is_empty() or not _popup_open:
		_popup.visible = false
		return
	_popup.visible = _view == "map" and _quest_search.text.strip_edges() == ""
	if is_visible_in_tree():
		_book.read_entry(_selected)
	var state := _book.state(_selected)
	var look: String = _looks.get(_selected, _look(_selected))
	_picture.queue_redraw()
	_title.text = quest["title"]
	var page := QuestBookDB.page(QuestBookDB.page_of(_selected))
	_chapter_label.text = "%s   ·   Level %d" % [str(page.get("name", "")), QuestBook.level_of(_selected)]
	_chapter_label.add_theme_color_override("font_color", PURPLE.lightened(0.25))
	for child in _state_badge_box.get_children() + _objectives.get_children() + _rewards.get_children() + _needs.get_children() + _leads.get_children():
		child.queue_free()
	var badges := {"done": ["Completed", "good"], "progress": ["In progress", "gold"], "open": ["Available", "gold"],
		"waiting": ["Opens at level %d" % QuestBook.level_of(_selected), "plain"], "locked": ["Locked", "plain"]}
	var badge: Array = badges.get(look, badges["locked"])
	_state_badge_box.add_child(UITheme.badge(badge[0], badge[1]))
	if _selected in _book.tracked:
		_state_badge_box.add_child(UITheme.badge("Tracked", "info"))
	# What it asks.
	var have_all := 0
	var need_all := 0
	for objective: Dictionary in quest["objectives"]:
		var need := _book.goal(objective)
		var have := need if state == "done" else mini(_book.progress(objective), need)
		have_all += have
		need_all += need
		var met: bool = have >= need
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 6)
		var tick := Control.new()
		tick.custom_minimum_size = Vector2(16, 16)
		tick.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		tick.draw.connect(func() -> void:
			_box(tick, Rect2(1, 1, 14, 14), Color("5a4a30") if not met else Color("1d4a1a"))
			_box(tick, Rect2(2, 2, 12, 12), Color(0.092, 0.070, 0.051) if not met else Color("3e8a32"))
			if met:
				for cell: Vector2 in [Vector2(3, 7), Vector2(4, 8), Vector2(5, 9), Vector2(6, 8), Vector2(7, 7), Vector2(8, 6), Vector2(9, 5), Vector2(10, 4)]:
					_box(tick, Rect2(cell, Vector2(2, 2)), Color("d8f8b0"))
		)
		line.add_child(tick)
		var words := UITheme.label(_book.describe(objective), 14, UITheme.GOOD if met else UITheme.TEXT)
		words.autowrap_mode = TextServer.AUTOWRAP_WORD
		words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		words.custom_minimum_size = Vector2(150, 0)
		line.add_child(words)
		line.add_child(UITheme.label("%d / %d" % [have, need], 14, UITheme.GOOD if met else UITheme.DIM))
		_objectives.add_child(line)
	_overall_share = 1.0 if state == "done" else clampf(float(have_all) / maxf(float(need_all), 1.0), 0.0, 1.0)
	_overall.queue_redraw()
	_overall_label.text = "%d%%" % roundi(_overall_share * 100.0)
	# What it pays.
	var rewards: Dictionary = quest["rewards"]
	_rewards.add_child(_xp_chip(rewards["xp"]))
	_rewards.add_child(_reward_chip(ItemDB.icon(17), "+%d gold" % rewards["gold"], UITheme.GOLD))
	for entry: Array in rewards.get("items", []):
		_rewards.add_child(_item_chip(entry))
	_text.text = quest["text"]
	_hint.visible = quest.has("hint") and state != "done"
	_hint.text = "Hint: %s" % str(quest.get("hint", ""))
	# What it needs, and what it opens: click one to go to it.
	var requires: Array = quest["requires"]
	_needs_box.visible = not requires.is_empty()
	for need: String in requires:
		_needs.add_child(_quest_link(need))
	var leads := 0
	for other in QuestBookDB.all():
		if _selected in (other["requires"] as Array):
			if leads < 8:
				_leads.add_child(_quest_link(other["id"]))
			leads += 1
	if leads > 8:
		_leads.add_child(UITheme.label("and %d more" % (leads - 8), 13, UITheme.DIM))
	_leads_box.visible = leads > 0
	match state:
		"done":
			_status.text = "Complete. Rewards received."
			_status.add_theme_color_override("font_color", UITheme.GOOD)
		"open":
			var count := (quest["objectives"] as Array).size()
			_status.text = "Completes by itself when %s met." % ("its objective is" if count == 1 else "all %d objectives are" % count)
			_status.add_theme_color_override("font_color", PURPLE.lightened(0.3))
		"waiting":
			_status.text = "Opens at level %d (%d levels to go)." % [QuestBook.level_of(_selected), QuestBook.level_of(_selected) - player.leveling.level]
			_status.add_theme_color_override("font_color", UITheme.GOLD)
		_:
			var needs: PackedStringArray = []
			for need: String in requires:
				if not _book.is_done(need):
					needs.append(str(QuestBookDB.find(need).get("title", need)))
			_status.text = "Locked. First finish: " + ", ".join(needs)
			_status.add_theme_color_override("font_color", UITheme.DIM)
	_track.visible = state == "open"
	_track.text = "Stop tracking" if _selected in _book.tracked else "Track quest"
	_map_button.visible = state != "done" and str(quest.get("place", "")) != ""


## A quest named as a button: done ones ticked, locked ones dim. It goes to
## that quest, in its own chapter if need be.
func _quest_link(id: String) -> Button:
	var other := QuestBookDB.find(id)
	var state := _book.state(id)
	var page_id := QuestBookDB.page_of(id)
	var words := str(other.get("title", id))
	if state == "done":
		words = "✔ " + words
	var link := UITheme.button(words, func() -> void: _go_to(id), 0.0)
	link.custom_minimum_size = Vector2(0, 30)
	link.add_theme_color_override("font_color", UITheme.GOOD if state == "done" else (UITheme.TEXT if state == "open" else UITheme.DIM))
	link.tooltip_text = str(QuestBookDB.page(page_id).get("name", "")) if page_id != _page else ""
	if page_id != _page and page_id != "":
		link.text = words + "  (" + str(QuestBookDB.page(page_id).get("name", "")) + ")"
	return link


## A round "XP" badge and the amount.
func _xp_chip(amount: int) -> HBoxContainer:
	var chip := HBoxContainer.new()
	chip.add_theme_constant_override("separation", 5)
	var badge := Control.new()
	badge.custom_minimum_size = Vector2(22, 22)
	badge.draw.connect(func() -> void:
		badge.draw_circle(Vector2(11, 11), 10.5, Color(0.2, 0.1, 0.35))
		badge.draw_circle(Vector2(11, 11), 9.0, Color(0.55, 0.38, 0.85))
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
	var chip := _reward_chip(item.icon(), "%s x%d" % [item.display_name(), entry[1]], UITheme.TEXT, item.icon_tint())
	chip.tooltip_text = item.display_name()
	chip.mouse_filter = Control.MOUSE_FILTER_PASS
	return chip


func _reward_chip(texture: Texture2D, text: String, color: Color, tint: Color = Color.WHITE) -> HBoxContainer:
	var chip := HBoxContainer.new()
	chip.add_theme_constant_override("separation", 5)
	var icon := TextureRect.new()
	icon.texture = texture
	icon.modulate = tint
	icon.custom_minimum_size = Vector2(22, 22)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	chip.add_child(icon)
	chip.add_child(UITheme.label(text, 14, color))
	return chip


func _process(delta: float) -> void:
	# The open quests glow and their paths run; keep the tree moving while
	# the book is open, and check how far along each quest is now and then.
	if not is_visible_in_tree():
		return
	_looks_left -= delta
	if _looks_left <= 0.0:
		_refresh_looks()
	if _canvas.visible:
		_canvas.queue_redraw()
