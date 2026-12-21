class_name MuseumMenu
extends GameMenu
## The Museum of the Wilds. A tab for each wing; in it every exhibit is a
## card: its picture (dark until given), its name, and where to find it or
## that it is on show. At a village's hall a card you can give is lit, and
## clicking it donates. Away from a hall the museum can be looked round but
## takes nothing. Along the bottom: the wing's reward and what is owed.

const CARD := Vector2(250.0, 74.0)

var _wing := "fish"
var _tabs: HBoxContainer
var _intro: Label
var _grid: GridContainer
var _reward: Label
var _message: Label


func _build() -> void:
	title = "Museum"
	content.add_theme_constant_override("separation", 10)
	var heading := UITheme.heading("THE MUSEUM OF THE WILDS", 30)
	heading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	content.add_child(heading)
	_intro = UITheme.label("", 15, UITheme.DIM)
	_intro.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_intro.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	content.add_child(_intro)
	_tabs = HBoxContainer.new()
	_tabs.alignment = BoxContainer.ALIGNMENT_CENTER
	_tabs.add_theme_constant_override("separation", 8)
	content.add_child(_tabs)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size = Vector2(0, 360)
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	content.add_child(scroll)
	_grid = GridContainer.new()
	_grid.add_theme_constant_override("h_separation", 8)
	_grid.add_theme_constant_override("v_separation", 8)
	scroll.add_child(_grid)
	_reward = UITheme.label("", 15, UITheme.GOOD)
	_reward.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	content.add_child(_reward)
	_message = UITheme.label("", 14, UITheme.INFO)
	content.add_child(_message)


func _museum() -> Museum:
	return player.get_parent().get_node_or_null("Museum")


func refresh() -> void:
	var museum := _museum()
	for child in _tabs.get_children():
		child.queue_free()
	for child in _grid.get_children():
		child.queue_free()
	if museum == null:
		return
	var here := museum.at_hall()
	_intro.text = ("Every village keeps a hall for the museum. Click a lit case to give the first of a find; trophies are cast, so yours stay at home." if here
		else "Look round as you like. To give finds, visit the museum's hall on any village square.")
	for entry: Dictionary in Museum.WINGS:
		var id: String = entry["id"]
		var label := "%s\n%d / %d" % [entry["name"], museum.donated_in(id), Museum.exhibits(id).size()]
		var tab := UITheme.tab(label, func() -> void:
			_wing = id
			_message.text = ""
			refresh()
		, 170.0)
		tab.button_pressed = id == _wing
		_tabs.add_child(tab)
	var list := Museum.exhibits(_wing)
	_grid.columns = columns_for(CARD, list.size(), 2, 4, Vector2(40.0, 300.0))
	for exhibit: String in list:
		_grid.add_child(_card(museum, exhibit))
	var wing := Museum.wing(_wing)
	var full := museum.is_full(_wing)
	var achievement := Museum.achievement_id(_wing)
	var reward := _reward_words(achievement)
	_reward.text = "%s %s: %s%s." % [wing["text"], "Finished, for good" if full else "When it is full", wing["bonus"],
		(", " + reward) if reward != "" else ""]
	_reward.add_theme_color_override("font_color", UITheme.GOOD if full else UITheme.DIM)


## The achievement's gold, title or gift, in words.
func _reward_words(achievement_id: String) -> String:
	for achievement: Dictionary in Codex.ACHIEVEMENTS:
		if achievement["id"] != achievement_id:
			continue
		var parts: PackedStringArray = ["%d gold" % int(achievement.get("gold", 0))]
		if achievement.has("fishing_xp"):
			parts.append("%d fishing experience" % int(achievement["fishing_xp"]))
		if achievement.has("title"):
			parts.append("the title \"%s\"" % achievement["title"])
		return ", ".join(parts)
	return ""


func _card(museum: Museum, exhibit: String) -> Button:
	var given := museum.is_donated(_wing, exhibit)
	var why := museum.problem(_wing, exhibit)
	var can_give: bool = not given and why == ""
	var button := Button.new()
	button.custom_minimum_size = CARD
	var look := "card_selected" if can_give else ("card" if given else "card_dim")
	for state: String in ["normal", "pressed", "disabled"]:
		button.add_theme_stylebox_override(state, UITheme.card(look, 6))
	button.add_theme_stylebox_override("hover", UITheme.card("card_hover" if can_give else look, 6))
	button.disabled = not can_give
	button.tooltip_text = Museum.exhibit_hint(_wing, exhibit)
	var wing_id := _wing
	button.pressed.connect(func() -> void:
		var problem := museum.donate(wing_id, exhibit)
		_message.text = problem if problem != "" else "%s is on show now. Thank you." % Museum.exhibit_name(wing_id, exhibit)
		refresh()
	)
	UITheme.sounds(button)
	var row := HBoxContainer.new()
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 6)
	row.add_theme_constant_override("separation", 8)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_child(row)
	row.add_child(_picture(exhibit, given))
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", 0)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(words)
	words.add_child(UITheme.strong(Museum.exhibit_name(_wing, exhibit), 15, UITheme.GOLD if given else (UITheme.TEXT if can_give else UITheme.DIM)))
	var status := "On show" if given else ("Click to donate" if can_give else why)
	var line := UITheme.label(status, 13, UITheme.GOOD if given else (UITheme.INFO if can_give else UITheme.DIM))
	line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	words.add_child(line)
	for control: Control in words.get_children():
		control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return button


## The exhibit's picture: its item icon, or the trophy drawn in pixels;
## dark until it is on show.
func _picture(exhibit: String, given: bool) -> Control:
	if _wing == "trophies":
		var art := Control.new()
		art.custom_minimum_size = Vector2(48, 60)
		art.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var boss := exhibit
		art.draw.connect(func() -> void: Trophies.draw(art, boss, Vector2(24, 48), 3, not given))
		return art
	var item_id := Museum.icon_item(_wing, exhibit)
	var picture := TextureRect.new()
	picture.custom_minimum_size = Vector2(48, 48)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	picture.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if ItemDB.ITEMS.has(item_id):
		var item := Item.create(item_id)
		picture.texture = item.icon_sized(48.0)
		picture.modulate = item.icon_tint() if given else Color(0.16, 0.17, 0.22, 0.9)
	return picture
