class_name UITheme
extends RefCounted
## The game's interface style: pixel-art boards of dark walnut bound in
## bronze with gold trim (like the covers of an old book), aged-vellum
## pages, wooden plaque buttons, leather slots, gold headings, and
## the Almendra typeface. The art is drawn by tools/generate_ui.py at twice
## size, so its pixels match the game's.
##
## Every screen uses this theme. New interface code should build from plain
## Controls and the helpers here rather than styling itself.
##
## Type: Almendra is the display face (titles and headings); everything
## meant to be read is set in Alegreya, with lining figures so numbers sit
## level. Gold has one job: it marks what is chosen. Ordinary cards and
## buttons wear dark oak; keyboard focus is a bright double ring.

## The interface styles the player can choose in Settings (art drawn by
## tools/generate_ui_styles.py into assets/ui/themes/<style>/): name, and
## the inks set on it: text, quiet text, headings, gold (what is chosen),
## rules, good, bad, info.
const STYLES := {
	"heartwood": {"metal": "b88a3e", "tones": ["2a1c12", "4a3a2c", "6a5640"], "name": "Heartwood", "ink": ["1c1610", "4a4036", "4a2a10", "7a4a10", "6a5640", "2a6a24", "a02424", "1e4a8a"]},
	"parchment": {"metal": "a8784a", "tones": ["2a1e12", "4a3826", "6a5034"], "name": "Parchment Book", "ink": ["3a2818", "6a5638", "5a2a10", "8a4a10", "a88a5a", "2e7a2a", "b02a2a", "1e5a9a"]},
	"forge": {"metal": "d06020", "tones": ["111113", "2a2a2e", "45454e"], "name": "Forged Iron", "ink": ["e8e4dc", "8e8a84", "ffb060", "ff9a40", "45454e", "8fd66a", "ff5a5a", "6fb6ff"]},
	"dwarven": {"metal": "a87a30", "tones": ["1e1e22", "34343a", "50505a"], "name": "Dwarven Hall", "ink": ["eceae4", "9c9a94", "f0c070", "e0b050", "50505a", "8fd66a", "e0555a", "6fb6ff"]},
	"ashen": {"metal": "a89a80", "tones": ["0f0e0d", "2a2826", "3e3a36"], "name": "Ashen Bone", "ink": ["ece8e0", "8e8880", "f0e8d8", "e8dcc0", "3e3a36", "9ad890", "e06a6a", "8ac0ff"]},
	"walnut": {"metal": "c8902e", "tones": ["120d09", "33281e", "403020"], "name": "Walnut & Gold (legacy)", "ink": ["e6dfcf", "9a8c74", "e8c878", "f2c14e", "5a4630", "8fd66a", "e0555a", "6fb6ff"]},
	"navy": {"metal": "8a6234", "tones": ["0a0c14", "2a2c36", "39415a"], "name": "Midnight Navy (legacy)", "ink": ["e6dfcf", "8f8a80", "e8c878", "f2c14e", "39415a", "8fd66a", "e0555a", "6fb6ff"]},
}
const DEFAULT_STYLE := "heartwood"
## The style in use (GameSettings.ui_style).
static var style := DEFAULT_STYLE
## Whether a style's inks have been put in use yet.
static var styled := false

static var TEXT := Color("e6dfcf")
static var DIM := Color("9a8c74")
static var GOLD := Color("f2c14e")
static var HEADING := Color("e8c878")
static var GOOD := Color("8fd66a")
static var BAD := Color("e0555a")
static var INFO := Color("6fb6ff")
## A quiet line colour for rules and neutral borders.
static var LINE := Color("5a4630")
## The style's own darks: the deepest well (bar tracks, stages), a shade
## for backdrops, and an edge for borders.
## The style's trim metal, for thin rules and rings drawn over the world.
static var METAL := Color("c8902e")
static var WELL := Color("120d09")
static var SHADE := Color("33281e")
static var EDGE := Color("403020")
## Text drawn straight over the world (not on a panel): always light, with
## a dark outline, whatever the style.
const ON_WORLD := Color("ece6d8")
const ON_WORLD_DIM := Color("b0a690")
const ON_WORLD_GOLD := Color("f2c14e")
const ON_WORLD_HEADING := Color("e8c878")
const ON_WORLD_GOOD := Color("8fd66a")
const ON_WORLD_BAD := Color("e0555a")
const ON_WORLD_INFO := Color("6fb6ff")


## Puts a style in use: its art and its inks. Screens built before keep
## what they had until they are built again (Settings reloads the scene).
static func use_style(id: String) -> void:
	if not STYLES.has(id):
		id = DEFAULT_STYLE
	style = id
	styled = true
	var ink_colors: Array = STYLES[id]["ink"]
	TEXT = Color(ink_colors[0])
	DIM = Color(ink_colors[1])
	HEADING = Color(ink_colors[2])
	GOLD = Color(ink_colors[3])
	LINE = Color(ink_colors[4])
	GOOD = Color(ink_colors[5])
	BAD = Color(ink_colors[6])
	INFO = Color(ink_colors[7])
	METAL = Color(STYLES[id]["metal"])
	var tones: Array = STYLES[id]["tones"]
	WELL = Color(tones[0])
	SHADE = Color(tones[1])
	EDGE = Color(tones[2])
	_theme = null
	_textures.clear()


static var _textures: Dictionary = {}


## A piece of interface art in the style in use (falling back to the base
## set in assets/ui/).
static func art(file: String) -> Texture2D:
	if not _textures.has(file):
		var themed := "res://assets/ui/themes/%s/%s.png" % [style, file]
		_textures[file] = load(themed) if ResourceLoader.exists(themed) else load("res://assets/ui/%s.png" % file)
	return _textures[file]


## Whether the style's pages are light (so text on them is dark).
static func light_pages() -> bool:
	return style in ["parchment", "heartwood"]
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
	# On light pages contrast means darker ink; on dark ones, brighter.
	if light_pages():
		return TEXT if color == DIM else color.darkened(0.25)
	if color == DIM:
		return Color("cfc8ba")
	return color.lightened(0.18)


## A bright accent colour (a rarity's, a status's, a gem's) made readable
## as text on this style's pages: on light pages it is darkened until it
## stands out from the paper; dark pages take it as it is.
static func accent(color: Color) -> Color:
	if not light_pages():
		return ink(color)
	# Its hue kept and its colour kept strong; only its brightness drops.
	var result := color
	var saturation := maxf(color.s, 0.8) if color.s > 0.2 else color.s
	for i in 8:
		if result.get_luminance() <= 0.3:
			break
		result = Color.from_hsv(color.h, saturation, result.v * 0.86, color.a)
	return ink(result)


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


## The plate the HUD's pieces sit on over the world: the style's material
## and metal, always dark enough for the HUD's light text.
static func hud_plate() -> StyleBoxTexture:
	return _frame("hud_plate", 8, 0)


## A HUD slot ("hud_slot", "hud_slot_hover", "hud_slot_active"): the style's
## metal round a dark well.
static func hud_slot(kind: String = "hud_slot") -> StyleBoxTexture:
	return _frame(kind, 8, 4)


## The inside of what was opened, so its screen looks like it: "pack" (the
## bag: stitched leather), "table" (a crafting table's planked top),
## "chest" (dark boards in iron) or "stone" (a furnace's sooty brick).
static func skin_panel(kind: String) -> StyleBoxTexture:
	return _frame("skin_" + kind, 16, 14)


## A slot in a container's own look: a sewn pocket, a well cut in the
## table, a box in the chest, a hollow in the brick. `state` is "slot",
## "slot_hover" or "slot_active".
static func skin_slot(kind: String, state: String = "slot") -> StyleBoxTexture:
	var suffix := "" if state == "slot" else state.trim_prefix("slot")
	return _frame("skin_%s_slot%s" % [kind, suffix], 8, 5)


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

	theme.set_stylebox("panel", "PanelContainer", _frame("panel", 20, 26))
	theme.set_type_variation("InsetPanel", "PanelContainer")
	theme.set_stylebox("panel", "InsetPanel", _frame("inset", 6, 14))
	theme.set_stylebox("panel", "TooltipPanel", tooltip_box())

	for state: Array in [["normal", "button"], ["hover", "button_hover"], ["pressed", "button_pressed"], ["disabled", "button_disabled"]]:
		var box := _frame(state[1], 6, 6)
		box.content_margin_left = 12.0
		box.content_margin_right = 12.0
		theme.set_stylebox(state[0], "Button", box)
	theme.set_stylebox("focus", "Button", focus_box())
	# The main action: a gold face with dark lettering.
	theme.set_type_variation("PrimaryButton", "Button")
	for state: Array in [["normal", "button_primary"], ["hover", "button_primary_hover"], ["pressed", "button_primary_pressed"]]:
		var box := _frame(state[1], 6, 6)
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
		var box := _frame(state[1], 6, 6)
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
		var box := _frame(state[1], 6, 6)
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
	var field_back := Color("d4ccc4") if style == "heartwood" else Color("f2e8cc") if light_pages() else Color("140f0a")
	var field := _flat(field_back, Color("6a5034"), 1, 5)
	field.content_margin_left = 9
	field.content_margin_right = 9
	var field_focus := _flat(field_back.lightened(0.08) if light_pages() else Color("18120c"), GOLD, 2, 4)
	field_focus.content_margin_left = 8
	field_focus.content_margin_right = 8
	theme.set_stylebox("normal", "LineEdit", field)
	theme.set_stylebox("focus", "LineEdit", field_focus)
	theme.set_stylebox("read_only", "LineEdit", field)
	theme.set_color("font_color", "LineEdit", TEXT)
	theme.set_color("font_placeholder_color", "LineEdit", Color("6a5e50") if light_pages() else Color("8a7c66"))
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
