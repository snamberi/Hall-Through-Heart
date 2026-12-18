class_name HandbookMenu
extends GameMenu
## The Handbook (Handbook): every system in the game explained, one page
## each. The left side lists the pages by section, the basics first and
## then each act's features in the order they open; a page not open yet
## shows only the level it opens at. The right side is the page itself: what
## the system is, the keys it uses, tips, its lesson from the Quest Book and
## a button to the screen it lives on. Pages are searchable, and new ones
## are marked until read.

## A page another screen asked to open on (the tutorial's last step).
static var requested_page := ""

var _picked := "welcome"
var _search: LineEdit
var _count: Label
var _left: VBoxContainer
var _right: VBoxContainer
var _left_scroll: ScrollContainer


func _build() -> void:
	title = "Handbook"
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 14)
	content.add_child(top)
	_search = UITheme.search_box("Search the Handbook", 300.0, refresh)
	top.add_child(_search)
	_count = UITheme.label("", 15, UITheme.DIM)
	_count.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(_count)
	var columns := HBoxContainer.new()
	columns.add_theme_constant_override("separation", 14)
	content.add_child(columns)
	var left_panel := UITheme.inset_panel()
	columns.add_child(left_panel)
	_left_scroll = ScrollContainer.new()
	_left_scroll.custom_minimum_size = Vector2(340, 430)
	_left_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	left_panel.add_child(_left_scroll)
	_left = VBoxContainer.new()
	_left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_left.add_theme_constant_override("separation", 5)
	_left_scroll.add_child(_left)
	var right_panel := UITheme.inset_panel()
	columns.add_child(right_panel)
	var right_scroll := ScrollContainer.new()
	right_scroll.custom_minimum_size = Vector2(580, 430)
	right_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	right_panel.add_child(right_scroll)
	_right = VBoxContainer.new()
	_right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_right.add_theme_constant_override("separation", 8)
	right_scroll.add_child(_right)


func _book() -> Handbook:
	return player.get_parent().get_node_or_null("Handbook") as Handbook


func refresh() -> void:
	if requested_page != "":
		_picked = requested_page
		requested_page = ""
		_search.text = ""
	if not Handbook.is_open(player, _picked):
		_picked = "welcome"
	for child in _left.get_children() + _right.get_children():
		child.queue_free()
	var book := _book()
	_count.text = "%d of %d pages open" % [Handbook.open_count(player), Handbook.pages().size()]
	var query := _search.text.strip_edges().to_lower()
	var shown := 0
	for section: String in Handbook.sections():
		var rows: Array[Dictionary] = []
		for entry: Dictionary in Handbook.pages():
			if entry["section"] != section:
				continue
			var open := Handbook.is_open(player, entry["id"])
			if query != "" and (not open or not _matches(entry, query)):
				continue
			rows.append(entry)
		if rows.is_empty():
			continue
		_left.add_child(UITheme.label(section.to_upper(), 14, UITheme.GOLD))
		for entry: Dictionary in rows:
			_row(entry, book)
			shown += 1
	if shown == 0:
		_left.add_child(UITheme.paragraph("No open page matches that search.", 300.0, 15, UITheme.DIM))
	_page(Handbook.page(_picked), book)


func _matches(entry: Dictionary, query: String) -> bool:
	var words := str(entry["title"]).to_lower()
	for line: Variant in entry["text"] + entry["tips"]:
		words += " " + str(line).to_lower()
	return query in words


## One page in the list: its picture and title, or, while it is locked,
## only the level it opens at.
func _row(entry: Dictionary, book: Handbook) -> void:
	var open := Handbook.is_open(player, entry["id"])
	var text := str(entry["title"])
	if not open:
		text = Unlocks.opens_text(str(entry["feature"])) if entry.has("feature") else "Opens at level %d" % int(entry["level"])
	elif book and int(entry["level"]) > 1 and not book.read.has(entry["id"]):
		text += "   (new)"
	var button := UITheme.button(text, func() -> void:
		_picked = entry["id"]
		refresh()
	, 312.0)
	button.alignment = HORIZONTAL_ALIGNMENT_LEFT
	button.icon = Handbook.icon(entry) if open else UITheme.lock_texture()
	button.expand_icon = false
	button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	button.add_theme_constant_override("icon_max_width", 22)
	button.disabled = not open
	button.toggle_mode = true
	button.set_pressed_no_signal(entry["id"] == _picked)
	UITheme.font_size(button, 15)
	_left.add_child(button)


## The page itself.
func _page(entry: Dictionary, book: Handbook) -> void:
	if entry.is_empty():
		return
	if book:
		book.mark_read(entry["id"])
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	_right.add_child(head)
	var picture := TextureRect.new()
	picture.texture = Handbook.icon(entry)
	picture.custom_minimum_size = Vector2(48, 48)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	head.add_child(picture)
	var names := VBoxContainer.new()
	names.add_theme_constant_override("separation", 0)
	head.add_child(names)
	names.add_child(UITheme.heading(entry["title"], 24))
	var when := "Open from the start" if int(entry["level"]) <= 1 else "Opened at level %d" % int(entry["level"])
	if entry.has("feature") and Unlocks.after_of(str(entry["feature"])) == "first_boss":
		when = "Opened when your first boss fell"
	if entry.get("coming", false):
		when += "  ·  still being built"
	names.add_child(UITheme.label("%s  ·  %s" % [entry["section"], when], 13, UITheme.DIM))
	_right.add_child(UITheme.rule())
	for paragraph: Variant in entry["text"]:
		_say(Handbook.words(str(paragraph)))
	var keys: Array = entry["keys"]
	if not keys.is_empty():
		_right.add_child(UITheme.label("KEYS", 14, UITheme.GOLD))
		var grid := GridContainer.new()
		grid.columns = 2
		grid.add_theme_constant_override("h_separation", 18)
		grid.add_theme_constant_override("v_separation", 6)
		_right.add_child(grid)
		for pair: Array in keys:
			if InputMap.has_action(pair[0]):
				grid.add_child(UITheme.key_hint(Handbook.key_name(pair[0]), pair[1]))
	var tips: Array = entry["tips"]
	if not tips.is_empty():
		_right.add_child(UITheme.label("TIPS", 14, UITheme.GOLD))
		for tip: Variant in tips:
			_say("•  " + Handbook.words(str(tip)))
	_lesson(entry)
	_screen_button(entry)
	_tour_button(entry)


## "Show me around the screen": closes the Handbook and plays the tour.
func _tour_button(entry: Dictionary) -> void:
	if not entry.get("tour", false):
		return
	var menus: Node = player.get_parent().get_node_or_null("Menus")
	var button := UITheme.primary_button("Show me around the screen", func() -> void:
		if menus:
			menus.close()
		if ScreenTour.current:
			ScreenTour.current.restart()
	, 260.0)
	button.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_right.add_child(button)


## The feature's lesson in the Quest Book: what it asks, its hint, and a
## way to it.
func _lesson(entry: Dictionary) -> void:
	if not entry.has("feature"):
		return
	var id := "lesson_" + str(entry["feature"])
	var lesson := QuestBookDB.find(id)
	if lesson.is_empty():
		return
	var book: Node = player.get_parent().get_node_or_null("QuestBook")
	var done: bool = book != null and book.is_done(id)
	_right.add_child(UITheme.label("LESSON: %s%s" % [str(lesson["title"]).to_upper(), "  (done)" if done else ""], 14, UITheme.GOLD))
	_say("%s\n[color=#%s]%s[/color]" % [lesson.get("text", ""), UITheme.DIM.to_html(false), lesson.get("hint", "")])
	var menus: Node = player.get_parent().get_node_or_null("Menus")
	if menus and menus.has_method("open_quest_entry"):
		var button := UITheme.button("See it in the Quest Book", func() -> void: menus.open_quest_entry(id), 240.0)
		button.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
		_right.add_child(button)


## A way to the screen the system lives on.
func _screen_button(entry: Dictionary) -> void:
	var screen := str(entry.get("screen", ""))
	var menus: Node = player.get_parent().get_node_or_null("Menus")
	if screen == "" or menus == null:
		return
	var screen_title := ""
	for info: Dictionary in menus.SCREENS:
		if info["id"] == screen:
			screen_title = info["title"]
	if screen_title == "":
		return
	var button := UITheme.primary_button("Open %s" % screen_title, func() -> void:
		if entry.has("codex_tab"):
			CodexMenu.requested_tab = entry["codex_tab"]
		menus.open(screen)
	, 240.0)
	button.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_right.add_child(button)


func _say(bbcode: String) -> void:
	var text := RichTextLabel.new()
	text.bbcode_enabled = true
	text.fit_content = true
	text.scroll_active = false
	text.custom_minimum_size = Vector2(556, 0)
	UITheme.font_size(text, 15, "normal_font_size")
	text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	text.text = bbcode
	_right.add_child(text)
