class_name TitlesMenu
extends GameMenu
## Titles: the one worn now (and what it gives) at the top; under it every
## title as a card, coloured by its tier, with where it comes from, what
## earns it and how far along you are. Earned ones can be worn.

const COLUMNS := 3
const CARD := Vector2(300.0, 118.0)

var _filter := "all"
var _worn_name: Label
var _worn_text: Label
var _count: Label
var _grid: GridContainer
var _tabs: Dictionary = {}


func _build() -> void:
	custom_minimum_size = Vector2(1000.0, 600.0)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 16)
	content.add_child(head)
	head.add_child(UITheme.heading("TITLES", 26))
	_count = UITheme.label("", 15, UITheme.DIM)
	_count.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(_count)
	var gap := Control.new()
	gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	head.add_child(gap)
	for id: String in ["all", "earned", "locked"]:
		var tab := UITheme.tab(id.capitalize(), func() -> void:
			_filter = id
			refresh(), 96.0)
		tab.toggle_mode = true
		_tabs[id] = tab
		head.add_child(tab)
	# The title worn now.
	var worn := PanelContainer.new()
	worn.add_theme_stylebox_override("panel", UITheme.card("card_selected", 12))
	content.add_child(worn)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	worn.add_child(row)
	var words := VBoxContainer.new()
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(words)
	words.add_child(UITheme.label("Worn now", 13, UITheme.DIM))
	_worn_name = UITheme.heading("", 24)
	words.add_child(_worn_name)
	_worn_text = UITheme.label("", 14, UITheme.TEXT)
	words.add_child(_worn_text)
	var off := UITheme.button("Take off", func() -> void:
		TitleBook.wear(player, "")
		refresh(), 110.0)
	off.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(off)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(COLUMNS * (CARD.x + 12.0) + 10.0, 400.0)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	content.add_child(scroll)
	_grid = GridContainer.new()
	_grid.columns = COLUMNS
	_grid.add_theme_constant_override("h_separation", 12)
	_grid.add_theme_constant_override("v_separation", 12)
	scroll.add_child(_grid)
	content.add_child(UITheme.label("A worn title shows beside your name and gives its bonus. Titles of higher tiers give more.", 13, UITheme.DIM))


func refresh() -> void:
	if player == null:
		return
	for id: String in _tabs:
		(_tabs[id] as Button).set_pressed_no_signal(id == _filter)
	var codex: Codex = player.get_parent().get_node_or_null("Codex")
	var worn := codex.title if codex else ""
	var worn_entry := TitleBook.find(worn)
	_worn_name.text = worn if worn != "" else "No title"
	_worn_name.add_theme_color_override("font_color", TitleBook.tier_color(int(worn_entry.get("tier", 0))) if worn != "" else UITheme.DIM)
	_worn_text.text = "%s  ·  %s" % [worn_entry.get("source", ""), TitleBook.bonus_text(worn_entry)] if not worn_entry.is_empty() else "Earn a title below and wear it."
	for child in _grid.get_children():
		child.queue_free()
	var all := TitleBook.all()
	var have := 0
	var entries: Array = []
	for entry: Dictionary in all:
		var earned := TitleBook.earned(entry, player)
		if earned:
			have += 1
		if _filter == "earned" and not earned or _filter == "locked" and earned:
			continue
		entries.append([entry, earned])
	# Earned first, then by tier.
	entries.sort_custom(func(a: Array, b: Array) -> bool:
		if a[1] != b[1]:
			return a[1]
		return int(a[0]["tier"]) < int(b[0]["tier"]))
	_count.text = "%d of %d earned" % [have, all.size()]
	for pair: Array in entries:
		_grid.add_child(_card(pair[0], pair[1], pair[0]["title"] == worn))


func _card(entry: Dictionary, earned: bool, worn: bool) -> PanelContainer:
	var card := PanelContainer.new()
	card.custom_minimum_size = CARD
	card.add_theme_stylebox_override("panel", UITheme.card("card_selected" if worn else "card" if earned else "card_dim", 10))
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 3)
	card.add_child(box)
	var colour := TitleBook.tier_color(int(entry["tier"]))
	var title_label := UITheme.strong(entry["title"], 19, colour if earned else UITheme.DIM)
	title_label.add_theme_constant_override("outline_size", 3)
	title_label.add_theme_color_override("font_outline_color", Color(0.1, 0.07, 0.05, 0.85) if earned else Color(0, 0, 0, 0))
	box.add_child(title_label)
	box.add_child(UITheme.label("%s  ·  %s" % [ItemDB.RARITIES[int(entry["tier"])]["name"], entry["source"]], 12, UITheme.DIM))
	box.add_child(UITheme.paragraph(entry["text"], CARD.x - 24.0, 13, UITheme.TEXT if earned else UITheme.DIM))
	var foot := HBoxContainer.new()
	foot.add_theme_constant_override("separation", 8)
	box.add_child(foot)
	if earned:
		var gives := UITheme.label(TitleBook.bonus_text(entry), 13, UITheme.GOOD)
		gives.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		foot.add_child(gives)
		if worn:
			foot.add_child(UITheme.badge("Worn", "gold"))
		else:
			var wear := UITheme.button("Wear", func() -> void:
				TitleBook.wear(player, entry["title"])
				Audio.play("ui_click", -8.0)
				refresh(), 70.0)
			foot.add_child(wear)
	else:
		var have: Array = TitleBook.progress(entry, player)
		var bar := ProgressBar.new()
		bar.max_value = maxi(int(have[1]), 1)
		bar.value = int(have[0])
		bar.show_percentage = false
		bar.custom_minimum_size = Vector2(150.0, 10.0)
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		foot.add_child(bar)
		foot.add_child(UITheme.label("%s / %s" % [TitleBook._thousands(int(have[0])), TitleBook._thousands(int(have[1]))], 12, UITheme.DIM))
	return card
