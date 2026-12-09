class_name UITheme
extends RefCounted
## The game's interface, after the player's own design: dark carved-wood
## pages in a gold frame with gold studs at the corners, leafy vines, a
## dark title plaque under a gold crest with a red gem, and a red ribbon
## with a heart below. Buttons are dark wood edged in copper; the main
## action is gold; what cannot be undone is dark red. The art is drawn by
## tools/ui_own.py (through tools/generate_ui.py) at twice size, so its
## pixels match the game's. There is one style; there is no picker.
##
## Every screen uses this theme. New interface code should build from plain
## Controls and the helpers here rather than styling itself.
##
## Type: Almendra is the display face (titles and headings); everything
## meant to be read is set in Alegreya, with lining figures so numbers sit
## level. Gold has one job: it marks what is chosen. Keyboard focus is a
## bright double ring.

const TEXT := Color("ece0c6")
const DIM := Color("a8977a")
const GOLD := Color("f0b848")
const HEADING := Color("f6e4bc")
const GOOD := Color("8fd66a")
const BAD := Color("e0555a")
const INFO := Color("6fb6ff")
## A quiet line colour for rules and neutral borders.
const LINE := Color("7a4a12")
## The trim metal, for thin rules and rings drawn over the world.
const METAL := Color("c8902e")
## The darks: the deepest well (bar tracks, stages), a shade for
## backdrops, and an edge for borders.
const WELL := Color("140c07")
const SHADE := Color("21150d")
const EDGE := Color("4a3018")
## Text drawn straight over the world (not on a panel): always light, with
## a dark outline.
const ON_WORLD := Color("ece6d8")
const ON_WORLD_DIM := Color("b0a690")
const ON_WORLD_GOLD := Color("f2c14e")
const ON_WORLD_HEADING := Color("e8c878")
const ON_WORLD_GOOD := Color("8fd66a")
const ON_WORLD_BAD := Color("e0555a")
const ON_WORLD_INFO := Color("6fb6ff")


static var _textures: Dictionary = {}


## A piece of interface art (assets/ui/<file>.png).
static func art(file: String) -> Texture2D:
	if not _textures.has(file):
		_textures[file] = load("res://assets/ui/%s.png" % file)
	return _textures[file]


## Text sizes: what is read, what is secondary, and the smallest allowed.
const BODY := 16
const SMALL := 14

static var _theme: Theme
static var _bold: Font
static var _body: Font
static var _body_bold: Font
## The reading-size setting (see GameSettings.text_scale): scales every
## piece of text set through this class, without resizing the panels.
static var text_scale := 1.0


static func get_theme() -> Theme:
	if _theme == null:
		_theme = _build()
	return _theme


## The heavier face, for titles.
static func bold() -> Font:
	if _bold == null:
		_bold = load("res://assets/fonts/almendra-bold.woff2")
	return _bold


## The reading face, at a comfortable weight.
static func body() -> Font:
	if _body == null:
		_body = _alegreya(520)
	return _body


## The reading face, heavier: for names and values that should stand out.
static func body_bold() -> Font:
	if _body_bold == null:
		_body_bold = _alegreya(720)
	return _body_bold


static func _alegreya(weight: int) -> Font:
	var font := FontVariation.new()
	font.base_font = load("res://assets/fonts/alegreya.ttf")
	var server := TextServerManager.get_primary_interface()
	font.variation_opentype = {server.name_to_tag("wght"): weight}
	# Lining figures: numbers all the same height.
	font.opentype_features = {server.name_to_tag("lnum"): 1}
	return font


## Sets a control's text size (a theme font-size item), kept at or above
## the smallest readable size and scaled by the player's text-size setting.
## Use this instead of add_theme_font_size_override so the setting reaches it.
static func font_size(target: Control, size: int, item: String = "font_size") -> void:
	target.set_meta("ui_size_" + item, size)
	target.add_theme_font_size_override(item, px(size))
	target.add_to_group("ui_text")


## A text size in pixels after the smallest-size rule and the text-size setting.
static func px(size: int) -> int:
	return roundi(maxi(size, MIN_TEXT) * text_scale)


## Applies a new text-size setting to everything already on screen.
static func set_text_scale(tree: SceneTree, scale: float) -> void:
	text_scale = scale
	if _theme:
		_theme.default_font_size = px(BODY)
	for node in tree.get_nodes_in_group("ui_text"):
		for meta: String in node.get_meta_list():
			if meta.begins_with("ui_size_"):
				(node as Control).add_theme_font_size_override(meta.trim_prefix("ui_size_"), px(int(node.get_meta(meta))))


## Gives every Control directly under a CanvasLayer the theme.
static func apply(layer: Node) -> void:
	for child in layer.get_children():
		if child is Control:
			child.theme = get_theme()


## The smallest text the game shows.
const MIN_TEXT := 14


static func label(text: String, size: int = BODY, color: Color = TEXT) -> Label:
	var result := Label.new()
	result.text = text
	font_size(result, size)
	result.set_meta("ui_ink", color)
	_ink_label(result)
	return result


## Colours a label from its own colour and the contrast setting.
static func _ink_label(target: Label) -> void:
	target.add_theme_color_override("font_color", ink(target.get_meta("ui_ink", TEXT)))
	if GameSettings.high_contrast:
		target.add_theme_color_override("font_outline_color", Color(0.0, 0.0, 0.0, 0.9))
		target.add_theme_constant_override("outline_size", 3)
	else:
		target.remove_theme_color_override("font_outline_color")
		target.remove_theme_constant_override("outline_size")


## Applies the contrast setting to every label already on screen.
static func refresh_contrast(tree: SceneTree) -> void:
	for node in tree.get_nodes_in_group("ui_text"):
		if node is Label and node.has_meta("ui_ink"):
			_ink_label(node)


## A text colour as shown: with High contrast on, quiet text is lifted to
## near the body colour and every other colour is brightened.
static func ink(color: Color) -> Color:
	if not GameSettings.high_contrast:
		return color
	if color == DIM:
		return Color("cfc8ba")
	return color.lightened(0.18)


## A bright accent colour (a rarity's, a status's, a gem's) as text on the
## dark pages.
static func accent(color: Color) -> Color:
	return ink(color)


## Body text that wraps within a width.
static func paragraph(text: String, width: float, size: int = BODY, color: Color = TEXT) -> Label:
	var result := label(text, size, color)
	result.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	result.custom_minimum_size = Vector2(width, 0)
	return result


## A section title: gold, in the display face.
static func heading(text: String, size: int = 20) -> Label:
	var result := label(text, size, HEADING)
	result.add_theme_font_override("font", bold())
	return result


## A name or value that should stand out within body text.
static func strong(text: String, size: int = BODY, color: Color = TEXT) -> Label:
	var result := label(text, size, color)
	result.add_theme_font_override("font", body_bold())
	return result


static func button(text: String, action: Callable, minimum_width: float = 84.0) -> Button:
	var result := Button.new()
	result.text = text
	result.custom_minimum_size = Vector2(minimum_width, 34.0)
	result.pressed.connect(action)
	sounds(result)
	return result


## A tab along the top of a page (pressed while its page is shown).
static func tab(text: String, action: Callable, minimum_width: float = 120.0) -> Button:
	var result := button(text, action, minimum_width)
	result.theme_type_variation = "TabButton"
	result.toggle_mode = true
	return result


## The one main action of a screen or panel: a gold button.
static func primary_button(text: String, action: Callable, minimum_width: float = 120.0) -> Button:
	var result := button(text, action, minimum_width)
	result.theme_type_variation = "PrimaryButton"
	result.custom_minimum_size.y = 40.0
	return result


## Something that destroys or cannot be undone: set apart in red.
static func danger_button(text: String, action: Callable, minimum_width: float = 84.0) -> Button:
	var result := button(text, action, minimum_width)
	result.theme_type_variation = "DangerButton"
	return result


## A small label in a box that states one fact about a thing: "Equipped",
## "Active", "Locked". `kind` is "gold" (chosen), "good", "bad", "info" or
## "plain".
static func badge(text: String, kind: String = "plain") -> PanelContainer:
	var colors := {"gold": GOLD, "good": GOOD, "bad": BAD, "info": INFO, "plain": Color("c8bca0")}
	var color: Color = colors.get(kind, colors["plain"])
	var box := PanelContainer.new()
	var box_style := StyleBoxFlat.new()
	box_style.bg_color = Color(color, 0.14)
	box_style.border_color = color
	box_style.set_border_width_all(1)
	box_style.set_corner_radius_all(2)
	box_style.content_margin_left = 7
	box_style.content_margin_right = 7
	box_style.content_margin_top = 1
	box_style.content_margin_bottom = 1
	box.add_theme_stylebox_override("panel", box_style)
	box.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	box.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var text_label := label(text, SMALL, color.lightened(0.25))
	text_label.add_theme_font_override("font", body_bold())
	box.add_child(text_label)
	return box


## A key on the keyboard, drawn as a small cap: for hints like [Tab] Switch.
static func key_cap(text: String) -> PanelContainer:
	var box := PanelContainer.new()
	var box_style := StyleBoxFlat.new()
	box_style.bg_color = Color("2a1e14")
	box_style.border_color = Color("a89070")
	box_style.set_border_width_all(1)
	box_style.border_width_bottom = 3
	box_style.set_corner_radius_all(3)
	box_style.content_margin_left = 6
	box_style.content_margin_right = 6
	box_style.content_margin_top = 0
	box_style.content_margin_bottom = 0
	box.add_theme_stylebox_override("panel", box_style)
	box.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	box.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var text_label := label(text, SMALL, Color.WHITE)
	text_label.add_theme_font_override("font", body_bold())
	box.add_child(text_label)
	return box


## A key cap and what it does, side by side.
static func key_hint(key: String, action: String) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	row.add_child(key_cap(key))
	row.add_child(label(action, SMALL, DIM))
	return row


## Why an action cannot be taken: a short line to sit beside its button.
static func reason(text: String = "", width: float = 0.0) -> Label:
	var result := label(text, SMALL, Color("e8a070"))
	if width > 0.0:
		result.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		result.custom_minimum_size = Vector2(width, 0)
	return result


## A one-line text box for searching, with a hint shown while empty.
static func search_box(hint: String, width: float, on_change: Callable) -> LineEdit:
	var box := LineEdit.new()
	box.placeholder_text = hint
	box.clear_button_enabled = true
	box.custom_minimum_size = Vector2(width, 32.0)
	font_size(box, BODY)
	box.text_changed.connect(func(_text: String) -> void: on_change.call())
	return box


## A thin plain rule between groups.
static func rule(width: float = 0.0) -> ColorRect:
	var line := ColorRect.new()
	line.color = LINE
	line.custom_minimum_size = Vector2(width, 1)
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return line


## The small padlock and tick pictures used for locked and done things.
static func lock_texture() -> Texture2D:
	return art("lock")


static func tick_texture() -> Texture2D:
	return art("tick")


## Puts keyboard focus on the first thing in `root` that can take it.
static func focus_first(root: Control) -> bool:
	for node in root.find_children("*", "Control", true, false):
		var control := node as Control
		if control.focus_mode == Control.FOCUS_ALL and control.is_visible_in_tree() and not (control is BaseButton and (control as BaseButton).disabled):
			control.grab_focus()
			return true
	return false


## Gives any button the soft tick on hover and click on press.
static func sounds(target: BaseButton) -> void:
	target.mouse_entered.connect(func() -> void:
		if not target.disabled:
			Audio.play("ui_hover", -16.0, 0.03)
	)
	target.pressed.connect(func() -> void: Audio.play("ui_click", -10.0, 0.05))


static func icon(index: int, size: float = 22.0) -> TextureRect:
	var result := TextureRect.new()
	result.texture = ItemDB.icon(index)
	result.custom_minimum_size = Vector2(size, size)
	result.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	result.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	result.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	result.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	return result


## A recessed box for details inside a panel.
static func inset_panel() -> PanelContainer:
	var result := PanelContainer.new()
	result.theme_type_variation = "InsetPanel"
	return result


## A part of a window (the bag, the character, the inspector): a darker
## well in a thin gold line with a diamond at each corner.
static func section_panel() -> PanelContainer:
	var result := PanelContainer.new()
	result.theme_type_variation = "SectionPanel"
	return result


## A pointed gold bar naming a part of a window ("Trinkets").
static func ribbon_header(text: String, width: float = 0.0) -> PanelContainer:
	var result := PanelContainer.new()
	result.add_theme_stylebox_override("panel", _ribbon("ribbon_bar"))
	result.custom_minimum_size = Vector2(width, 30.0)
	var words := strong(text, 16, HEADING)
	words.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	words.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	result.add_child(words)
	return result


## The wide main action of a window (Equip), in the pointed bar.
static func ribbon_button(text: String, action: Callable, minimum_width: float = 120.0) -> Button:
	var result := button(text, action, minimum_width)
	result.theme_type_variation = "RibbonButton"
	result.custom_minimum_size.y = 32.0
	return result


static func _ribbon(file: String) -> StyleBoxTexture:
	var box := StyleBoxTexture.new()
	box.texture = art(file)
	box.texture_margin_left = 16.0
	box.texture_margin_right = 16.0
	box.texture_margin_top = 14.0
	box.texture_margin_bottom = 14.0
	box.content_margin_left = 18.0
	box.content_margin_right = 18.0
	box.content_margin_top = 2.0
	box.content_margin_bottom = 2.0
	box.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
	box.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
	return box


static func _frame(file: String, margin: int, content: int) -> StyleBoxTexture:
	var box := StyleBoxTexture.new()
	box.texture = art(file)
	box.set_texture_margin_all(margin)
	box.set_content_margin_all(content)
	# The middles and edges repeat rather than stretch, so no pixel smears.
	box.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
	box.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_TILE_FIT
	return box


## A framed card for a list or grid entry: "card", "card_hover",
## "card_selected" (gold, with gem corners) or "card_dim" (iron, for
## locked or closed things).
static func card(kind: String = "card", content: int = 10) -> StyleBoxTexture:
	return _frame(kind, 12, content)


## An item slot: "slot", "slot_hover" or "slot_active".
static func slot(kind: String = "slot") -> StyleBoxTexture:
	return _frame(kind, 8, 4)


## The frame the HUD's blocks sit in over the world: a heavy gold band with
## jewelled corner pieces round dark wood, dark enough for light text.
## Its band and corners take 16 pixels at each edge.
static func hud_plate() -> StyleBoxTexture:
	return _frame("hud_frame", 16, 0)


## A HUD slot ("hud_slot", "hud_slot_hover", "hud_slot_active"): the style's
## metal round a dark well.
static func hud_slot(kind: String = "hud_slot") -> StyleBoxTexture:
	return _frame(kind, 8, 4)


## The page a container's screen sits on. Every container uses the one
## frame now; `kind` is kept so callers need not change.
static func skin_panel(_kind: String) -> StyleBoxTexture:
	return _frame("panel", 24, 28)


## A slot on a container's page: "slot", "slot_hover" or "slot_active".
static func skin_slot(_kind: String, state: String = "slot") -> StyleBoxTexture:
	return slot(state)


## An item slot in its rarity's look (0 common .. 5 mythic): the lip in
## that rarity's metal, the well glowing its colour, gems and filigree on
## the finer ones. Stretched, not tiled, so the glow stays centred.
static func rarity_slot(rarity: int) -> StyleBoxTexture:
	var box := _frame("slot_r%d" % clampi(rarity, 0, 5), 8, 5)
	box.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
	box.axis_stretch_vertical = StyleBoxTexture.AXIS_STRETCH_MODE_STRETCH
	return box


## The box tooltips sit in.
static func tooltip_box() -> StyleBoxTexture:
	return _frame("tooltip", 6, 10)


## The design's dressing round a window: gold studs at its corners, leafy
## vines over its top and bottom corners, its title (when it has one) on a
## dark plaque across its top edge under a gold crest with a red gem, and a
## red ribbon with a heart hanging below. Drawn by the window itself, so it
## moves and scales with it; call again to change the title.
static func dress(target: Control, title: String = "", ribbon: bool = true) -> void:
	target.set_meta("ui_title", title)
	target.set_meta("ui_ribbon", ribbon)
	if not target.has_meta("ui_dressed"):
		target.set_meta("ui_dressed", true)
		target.draw.connect(_draw_dressing.bind(target))
		target.add_to_group("ui_dressed")
	# A titled window keeps its content clear of the plaque's lower half.
	if title != "" and not target.has_theme_stylebox_override("panel"):
		var box := _frame("panel", 24, 28)
		box.content_margin_top = 44.0
		target.add_theme_stylebox_override("panel", box)
	target.queue_redraw()


## How tall the plaque, crest and vines stand above a dressed window's top
## edge (so callers can leave room for them).
const DRESS_ABOVE := 44.0
const DRESS_BELOW := 46.0


static func _draw_dressing(target: Control) -> void:
	var size := target.size
	if size.x < 64.0 or size.y < 64.0:
		return
	var title: String = target.get_meta("ui_title", "")
	# Vines first, so the studs sit over their stems.
	var vine := art("vine")
	var vine_size := vine.get_size()
	if size.x >= vine_size.x * 2.0 + 260.0:
		for bottom in [false, true]:
			var y: float = size.y - 8.0 if bottom else -vine_size.y + 6.0
			target.draw_texture(vine, Vector2(18.0, y))
			target.draw_set_transform(Vector2(size.x, 0.0), 0.0, Vector2(-1.0, 1.0))
			target.draw_texture(vine, Vector2(18.0, y))
			target.draw_set_transform(Vector2.ZERO)
	var stud := art("stud")
	var half := (stud.get_size() / 2.0).floor()
	for corner: Vector2 in [Vector2.ZERO, Vector2(size.x, 0.0), Vector2(0.0, size.y), size]:
		target.draw_texture(stud, (corner - half).round())
	if title != "":
		var cap := art("plaque_cap")
		var mid := art("plaque_mid")
		var font := bold()
		var font_px := px(26)
		var text_width := font.get_string_size(title, HORIZONTAL_ALIGNMENT_LEFT, -1, font_px).x
		var width := clampf(roundf(text_width + cap.get_width() * 2.0 + 36.0), 200.0, size.x - 80.0)
		var left := roundf((size.x - width) / 2.0)
		var top := roundf(-cap.get_height() / 2.0)
		var middle := Rect2(left + cap.get_width(), top, width - cap.get_width() * 2.0, cap.get_height())
		target.draw_texture_rect(mid, middle, true)
		target.draw_texture(cap, Vector2(left, top))
		target.draw_set_transform(Vector2(left + width, 0.0), 0.0, Vector2(-1.0, 1.0))
		target.draw_texture(cap, Vector2(0.0, top))
		target.draw_set_transform(Vector2.ZERO)
		var crest := art("crest")
		target.draw_texture(crest, Vector2(roundf((size.x - crest.get_width()) / 2.0), top - crest.get_height() + 6.0))
		var baseline := roundf(top + cap.get_height() / 2.0 + (font.get_ascent(font_px) - font.get_descent(font_px)) / 2.0)
		target.draw_string(font, Vector2(middle.position.x, baseline + 1.0), title, HORIZONTAL_ALIGNMENT_CENTER, middle.size.x, font_px, Color(WELL, 0.8))
		target.draw_string(font, Vector2(middle.position.x, baseline), title, HORIZONTAL_ALIGNMENT_CENTER, middle.size.x, font_px, HEADING)
	if target.get_meta("ui_ribbon", true):
		var hanging := art("ribbon")
		target.draw_texture(hanging, Vector2(roundf((size.x - hanging.get_width()) / 2.0), size.y - 8.0))


## A worked rule to put under a heading.
static func divider(width: float = 160.0) -> TextureRect:
	var rule_image := TextureRect.new()
	rule_image.texture = art("divider")
	rule_image.custom_minimum_size = Vector2(width, 10.0)
	rule_image.stretch_mode = TextureRect.STRETCH_KEEP_CENTERED
	rule_image.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	return rule_image


static func _flat(fill: Color, border: Color, width: int = 1, margin: int = 6) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = fill
	box.border_color = border
	box.set_border_width_all(width)
	box.set_content_margin_all(margin)
	return box


## The ring drawn round whatever has keyboard focus.
static func focus_box() -> StyleBoxTexture:
	var box := StyleBoxTexture.new()
	box.texture = art("focus")
	box.set_texture_margin_all(6)
	box.set_expand_margin_all(3)
	box.draw_center = false
	return box


static func _build() -> Theme:
	var theme := Theme.new()
	theme.default_font = body()
	theme.default_font_size = px(BODY)

	theme.set_stylebox("panel", "PanelContainer", _frame("panel", 24, 28))
	theme.set_type_variation("InsetPanel", "PanelContainer")
	theme.set_stylebox("panel", "InsetPanel", _frame("section", 12, 12))
	theme.set_stylebox("panel", "TooltipPanel", tooltip_box())
	theme.set_type_variation("SectionPanel", "PanelContainer")
	theme.set_stylebox("panel", "SectionPanel", _frame("section", 12, 12))
	theme.set_type_variation("RibbonButton", "Button")
	for state: Array in [["normal", "ribbon_bar"], ["hover", "ribbon_bar_hover"], ["pressed", "ribbon_bar_pressed"], ["hover_pressed", "ribbon_bar_pressed"], ["disabled", "ribbon_bar_disabled"]]:
		theme.set_stylebox(state[0], "RibbonButton", _ribbon(state[1]))
	theme.set_color("font_color", "RibbonButton", HEADING)
	theme.set_color("font_hover_color", "RibbonButton", Color("fff4d8"))
	theme.set_font("font", "RibbonButton", body_bold())

	for state: Array in [["normal", "button"], ["hover", "button_hover"], ["pressed", "button_pressed"], ["disabled", "button_disabled"]]:
		var box := _frame(state[1], 8, 6)
		box.content_margin_left = 12.0
		box.content_margin_right = 12.0
		theme.set_stylebox(state[0], "Button", box)
	theme.set_stylebox("focus", "Button", focus_box())
	# The main action: a gold face with dark lettering.
	theme.set_type_variation("PrimaryButton", "Button")
	for state: Array in [["normal", "button_primary"], ["hover", "button_primary_hover"], ["pressed", "button_primary_pressed"]]:
		var box := _frame(state[1], 8, 6)
		box.content_margin_left = 14.0
		box.content_margin_right = 14.0
		theme.set_stylebox(state[0], "PrimaryButton", box)
	theme.set_color("font_color", "PrimaryButton", Color("201404"))
	theme.set_color("font_hover_color", "PrimaryButton", Color("140c02"))
	theme.set_color("font_pressed_color", "PrimaryButton", Color("140c02"))
	theme.set_color("font_focus_color", "PrimaryButton", Color("140c02"))
	theme.set_color("font_hover_pressed_color", "PrimaryButton", Color("140c02"))
	theme.set_font("font", "PrimaryButton", body_bold())
	# Tabs: folder tabs standing on their page; the open one is the page's
	# own colour, joined to it.
	theme.set_type_variation("TabButton", "Button")
	for state: Array in [["normal", "tab"], ["hover", "tab_hover"], ["pressed", "tab_active"], ["hover_pressed", "tab_active"], ["disabled", "tab"]]:
		var box := _frame(state[1], 8, 6)
		box.content_margin_left = 14.0
		box.content_margin_right = 14.0
		box.content_margin_bottom = 4.0
		theme.set_stylebox(state[0], "TabButton", box)
	theme.set_color("font_pressed_color", "TabButton", HEADING)
	theme.set_color("font_hover_pressed_color", "TabButton", HEADING)
	theme.set_font("font", "TabButton", body_bold())
	# Destructive actions: red-rimmed.
	theme.set_type_variation("DangerButton", "Button")
	for state: Array in [["normal", "button_danger"], ["hover", "button_danger_hover"], ["pressed", "button_danger_hover"]]:
		var box := _frame(state[1], 8, 6)
		box.content_margin_left = 12.0
		box.content_margin_right = 12.0
		theme.set_stylebox(state[0], "DangerButton", box)
	theme.set_color("font_color", "DangerButton", Color("f0a0a4"))
	theme.set_color("font_hover_color", "DangerButton", Color("ffd0d2"))
	theme.set_color("font_color", "Button", TEXT)
	theme.set_color("font_focus_color", "Button", Color.WHITE)
	theme.set_color("font_hover_color", "Button", Color.WHITE)
	theme.set_color("font_pressed_color", "Button", Color("ffe7a8"))
	theme.set_color("font_hover_pressed_color", "Button", Color("ffe7a8"))
	# Disabled labels stay legible: dim, not invisible.
	theme.set_color("font_disabled_color", "Button", Color("7e7264"))

	theme.set_color("font_color", "Label", TEXT)
	theme.set_color("font_color", "CheckBox", TEXT)
	theme.set_color("font_pressed_color", "CheckBox", TEXT)
	theme.set_color("font_hover_color", "CheckBox", Color.WHITE)
	theme.set_color("font_hover_pressed_color", "CheckBox", Color.WHITE)
	theme.set_color("font_focus_color", "CheckBox", Color.WHITE)
	for state: String in ["normal", "hover", "pressed", "hover_pressed", "disabled"]:
		var pad := StyleBoxEmpty.new()
		pad.set_content_margin_all(4)
		theme.set_stylebox(state, "CheckBox", pad)
	theme.set_stylebox("focus", "CheckBox", focus_box())
	theme.set_icon("checked", "CheckBox", art("check_on"))
	theme.set_icon("unchecked", "CheckBox", art("check_off"))
	theme.set_icon("checked_disabled", "CheckBox", art("check_on"))
	theme.set_icon("unchecked_disabled", "CheckBox", art("check_off"))
	theme.set_constant("h_separation", "CheckBox", 10)
	theme.set_color("default_color", "RichTextLabel", TEXT)
	theme.set_font("bold_font", "RichTextLabel", body_bold())

	# Sliders: a clear track, a filled part, and a handle big enough to catch.
	var track := _flat(Color(WELL), Color("5a4630"), 1, 0)
	track.content_margin_top = 4
	track.content_margin_bottom = 4
	var filled := _flat(Color("8a6234"), Color(WELL), 1, 0)
	var filled_lit := _flat(Color("c8902e"), Color(WELL), 1, 0)
	theme.set_stylebox("slider", "HSlider", track)
	theme.set_stylebox("grabber_area", "HSlider", filled)
	theme.set_stylebox("grabber_area_highlight", "HSlider", filled_lit)
	theme.set_icon("grabber", "HSlider", art("grabber"))
	theme.set_icon("grabber_highlight", "HSlider", art("grabber_hover"))
	theme.set_icon("grabber_disabled", "HSlider", art("grabber"))

	# Text boxes.
	# Light pages get light boxes, so the dark ink reads in them.
	var field_back := Color("140c07")
	var field := _flat(field_back, Color("7a4a12"), 1, 5)
	field.content_margin_left = 9
	field.content_margin_right = 9
	var field_focus := _flat(Color("1c120a"), GOLD, 2, 4)
	field_focus.content_margin_left = 8
	field_focus.content_margin_right = 8
	theme.set_stylebox("normal", "LineEdit", field)
	theme.set_stylebox("focus", "LineEdit", field_focus)
	theme.set_stylebox("read_only", "LineEdit", field)
	theme.set_color("font_color", "LineEdit", TEXT)
	theme.set_color("font_placeholder_color", "LineEdit", Color("8a7a60"))
	theme.set_color("caret_color", "LineEdit", GOLD)

	# Slim scroll bars that do not shout.
	for bar: String in ["VScrollBar", "HScrollBar"]:
		var groove := _flat(Color(WELL, 0.6), Color(WELL, 0.0), 0, 3)
		theme.set_stylebox("scroll", bar, groove)
		theme.set_stylebox("scroll_focus", bar, groove)
		theme.set_stylebox("grabber", bar, _flat(Color("5a4630"), Color(WELL), 1, 3))
		theme.set_stylebox("grabber_highlight", bar, _flat(Color("8a6234"), Color(WELL), 1, 3))
		theme.set_stylebox("grabber_pressed", bar, _flat(Color("c8902e"), Color(WELL), 1, 3))

	# Drop-down lists.
	theme.set_stylebox("focus", "OptionButton", focus_box())
	theme.set_stylebox("panel", "PopupMenu", _flat(Color("1c140e"), Color("8a6234"), 2, 6))
	theme.set_stylebox("hover", "PopupMenu", _flat(Color("2a2414"), GOLD, 1, 4))
	theme.set_color("font_color", "PopupMenu", TEXT)
	theme.set_color("font_hover_color", "PopupMenu", Color.WHITE)
	theme.set_font_size("font_size", "PopupMenu", px(BODY))
	theme.set_stylebox("panel", "TooltipPanel", tooltip_box())
	theme.set_font_size("font_size", "TooltipLabel", px(SMALL))

	var bar_back := StyleBoxFlat.new()
	bar_back.bg_color = Color(WELL)
	bar_back.border_color = Color(EDGE)
	bar_back.set_border_width_all(1)
	var bar_fill := StyleBoxFlat.new()
	bar_fill.bg_color = Color("c8b48a")
	bar_fill.set_border_width_all(1)
	bar_fill.border_color = Color(WELL)
	theme.set_stylebox("background", "ProgressBar", bar_back)
	theme.set_stylebox("fill", "ProgressBar", bar_fill)
	return theme
