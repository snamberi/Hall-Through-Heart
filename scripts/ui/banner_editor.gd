class_name BannerEditor
extends HBoxContainer
## Designing a clan banner: a large waving preview beside the choices,
## each one changing the preview at once: the cloth's shape, its colour,
## a division and its second colour, the emblem and its colour, the trim
## and the rod's finials, and a button for a random banner.

signal changed(spec: Dictionary)

var spec: Dictionary = ClanBanner.normalize({})
var _preview: BannerView
var _options: VBoxContainer


func _init(start: Dictionary = {}) -> void:
	spec = ClanBanner.normalize(start)
	add_theme_constant_override("separation", 14)


func _ready() -> void:
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 8)
	add_child(left)
	var stage := PanelContainer.new()
	var back := StyleBoxFlat.new()
	back.bg_color = Color("2a1c12")
	back.border_color = Color("b88a3e")
	back.set_border_width_all(2)
	back.set_content_margin_all(8)
	stage.add_theme_stylebox_override("panel", back)
	left.add_child(stage)
	_preview = BannerView.new(spec, 3)
	stage.add_child(_preview)
	left.add_child(UITheme.button("Random banner", func() -> void:
		spec = ClanBanner.random_spec()
		_update(), 124.0))
	_options = VBoxContainer.new()
	_options.add_theme_constant_override("separation", 4)
	_options.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	add_child(_options)
	_rebuild()


func _update() -> void:
	_preview.spec = spec
	_rebuild()
	changed.emit(spec)


func _rebuild() -> void:
	for child in _options.get_children():
		child.queue_free()
	_words_row("Shape", ClanBanner.SHAPES, "shape")
	_colour_row("Cloth", "field")
	_words_row("Division", ClanBanner.DIVISIONS, "division")
	if spec["division"] != "none":
		_colour_row("Second colour", "second")
	_emblem_row()
	_colour_row("Emblem colour", "emblem_colour")
	var names := {}
	for id: String in ClanBanner.TRIMS:
		names[id] = id.capitalize() if id != "none" else "No trim"
	_words_row("Trim", names, "trim")
	_words_row("Pole tops", ClanBanner.FINIALS, "finial")


func _label(text: String) -> void:
	_options.add_child(UITheme.label(text, 12, UITheme.DIM))


func _words_row(title: String, choices: Dictionary, key: String) -> void:
	_label(title)
	var flow := HFlowContainer.new()
	flow.add_theme_constant_override("h_separation", 4)
	flow.add_theme_constant_override("v_separation", 4)
	_options.add_child(flow)
	for id: String in choices:
		var button := Button.new()
		button.text = choices[id]
		button.toggle_mode = true
		button.button_pressed = spec[key] == id
		button.focus_mode = Control.FOCUS_NONE
		UITheme.font_size(button, 12)
		button.custom_minimum_size.y = 24.0
		button.pressed.connect(func() -> void:
			spec[key] = id
			_update())
		flow.add_child(button)


func _colour_row(title: String, key: String) -> void:
	_label(title)
	var flow := HFlowContainer.new()
	flow.add_theme_constant_override("h_separation", 3)
	flow.add_theme_constant_override("v_separation", 3)
	_options.add_child(flow)
	for id: String in ClanBanner.COLOURS:
		var swatch := Button.new()
		swatch.custom_minimum_size = Vector2(22.0, 22.0)
		swatch.focus_mode = Control.FOCUS_NONE
		swatch.tooltip_text = id.capitalize()
		var chosen: bool = spec[key] == id
		var face := StyleBoxFlat.new()
		face.bg_color = Color(ClanBanner.COLOURS[id])
		face.border_color = Color("fff0b0") if chosen else Color("1a1008")
		face.set_border_width_all(3 if chosen else 1)
		for state in ["normal", "hover", "pressed", "focus"]:
			swatch.add_theme_stylebox_override(state, face)
		swatch.pressed.connect(func() -> void:
			spec[key] = id
			_update())
		flow.add_child(swatch)


func _emblem_row() -> void:
	_label("Emblem")
	var flow := HFlowContainer.new()
	flow.add_theme_constant_override("h_separation", 3)
	flow.add_theme_constant_override("v_separation", 3)
	_options.add_child(flow)
	for index in ClanBanner.EMBLEMS.size():
		var id := ClanBanner.EMBLEMS[index]
		var button := Button.new()
		button.custom_minimum_size = Vector2(34.0, 34.0)
		button.focus_mode = Control.FOCUS_NONE
		button.tooltip_text = id.capitalize().replace("_", " ")
		var chosen: bool = spec["emblem"] == id
		var face := StyleBoxFlat.new()
		face.bg_color = Color(ClanBanner.COLOURS[spec["field"]]).darkened(0.1)
		face.border_color = Color("fff0b0") if chosen else Color("1a1008")
		face.set_border_width_all(3 if chosen else 1)
		for state in ["normal", "hover", "pressed", "focus"]:
			button.add_theme_stylebox_override(state, face)
		var atlas := AtlasTexture.new()
		atlas.atlas = ClanBanner.SHEET
		atlas.region = Rect2(index * 16, 0, 16, 16)
		var picture := TextureRect.new()
		picture.texture = atlas
		picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.size = Vector2(32.0, 32.0)
		picture.position = Vector2(1.0, 1.0)
		picture.modulate = Color(ClanBanner.COLOURS[spec["emblem_colour"]]).lightened(0.1)
		picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
		button.add_child(picture)
		button.pressed.connect(func() -> void:
			spec["emblem"] = id
			_update())
		flow.add_child(button)
