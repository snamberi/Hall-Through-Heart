class_name MenuHub
extends Control
## The menu key's screen, in the window style of every other screen: the
## hero along the top (portrait, name, class and race, level, experience,
## power, points to spend), then the ten main screens as large labelled
## tiles (number keys 1-0 open them), then every other screen in three
## labelled groups. Nothing is an unlabelled picture: each way in says
## where it leads.

signal chosen(id: String)
signal closing

## The ten main screens, in number-key order (1 to 0).
const MAIN: Array[String] = ["inventory", "crafting", "abilities", "class", "attributes", "magic", "professions", "build", "journal", "map"]
## Kept for the menu's number keys: the main screens, in key order.
const LEFT: Array[String] = ["inventory", "crafting", "abilities", "class", "attributes"]
const RIGHT: Array[String] = ["magic", "professions", "build", "journal", "map"]
const TITLES := {"inventory": "Inventory", "crafting": "Crafting", "abilities": "Abilities", "class": "Class", "attributes": "Character",
	"magic": "Magic", "professions": "Professions", "build": "Build", "journal": "Quests", "map": "Map", "settings": "Settings", "exit": "Close"}
## The other screens, grouped: [heading, screen ids].
const GROUPS: Array[Array] = [
	["Growth", ["progression", "talents", "mastery", "evolution", "runes", "echoes"]],
	["Collection", ["codex", "pets", "town", "relics", "museum", "wardrobe", "titles"]],
	["Fellows & more", ["pact", "clans", "party", "handbook", "log", "settings"]],
]
const TILE := Vector2(150.0, 84.0)
const SMALL := Vector2(124.0, 34.0)

## Called with a screen id; returns how many things wait there.
var badge_for: Callable
## A screen's opening level while it is locked, else 0.
var locked_level: Callable
## Screen id -> title (the menu's screen list).
var titles: Dictionary = {}

var _player: Player
var _window: PanelContainer
var _name: Label
var _title: Label
var _class: Label
var _level: Label
var _xp: Control
var _xp_text: Label
var _power: Label
var _points: Button
var _no_points: Label
var _clan_banner: BannerView
var _buttons: Dictionary = {}
var _portrait: HubPortrait
var _opened := 0.0


func setup(player: Player) -> void:
	_player = player
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS
	_window = PanelContainer.new()
	_window.theme = UITheme.get_theme()
	add_child(_window)
	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 16)
	_window.add_child(content)
	_build_hero(content)
	_build_tiles(content)
	_build_groups(content)
	UITheme.dress(_window, "Menu")
	resized.connect(_fit)
	_window.minimum_size_changed.connect(_fit)
	visibility_changed.connect(func() -> void:
		if visible:
			_opened = 0.0
			refresh()
			_fit())
	player.attributes.changed.connect(func() -> void:
		if is_visible_in_tree():
			refresh())


func _fit() -> void:
	if _window == null:
		return
	var need := _window.get_combined_minimum_size()
	_window.size = need
	# Room for the plaque above and the ribbon below.
	var room := size - Vector2(24.0, UITheme.DRESS_ABOVE + UITheme.DRESS_BELOW)
	var fit := minf(1.0, minf(room.x / need.x, room.y / need.y))
	_window.scale = Vector2(fit, fit)
	_window.position = ((size - need * fit) / 2.0 + Vector2(0.0, (UITheme.DRESS_ABOVE - UITheme.DRESS_BELOW) * fit / 2.0)).round()


func _process(delta: float) -> void:
	if not is_visible_in_tree() or _window == null:
		return
	if _opened < 1.0:
		_opened = minf(_opened + delta * 6.0, 1.0)
		_window.modulate.a = 1.0 - pow(1.0 - _opened, 3.0)


# --- building ----------------------------------------------------------------

func _build_hero(parent: VBoxContainer) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	parent.add_child(row)
	# The portrait, in a gold-rimmed well.
	var frame := PanelContainer.new()
	frame.add_theme_stylebox_override("panel", UITheme.slot("slot_active"))
	frame.custom_minimum_size = Vector2(96.0, 96.0)
	row.add_child(frame)
	var window := Control.new()
	window.clip_contents = true
	window.custom_minimum_size = Vector2(84.0, 84.0)
	window.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(window)
	_portrait = HubPortrait.new()
	_portrait.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_portrait.face_at = 0.46
	window.add_child(_portrait)
	_portrait.setup(_player)
	# Name (and the worn title), class and race, power.
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", 4)
	words.custom_minimum_size.x = 300.0
	words.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(words)
	var name_row := HBoxContainer.new()
	name_row.add_theme_constant_override("separation", 10)
	words.add_child(name_row)
	_name = UITheme.heading("", 28)
	name_row.add_child(_name)
	_title = UITheme.label("", 16, UITheme.GOLD)
	_title.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	name_row.add_child(_title)
	_class = UITheme.strong("", 18, UITheme.GOLD)
	words.add_child(_class)
	_power = UITheme.label("", 15, UITheme.DIM)
	_power.mouse_filter = Control.MOUSE_FILTER_PASS
	words.add_child(_power)
	# Level, experience, and points waiting to be spent.
	var growth := VBoxContainer.new()
	growth.add_theme_constant_override("separation", 8)
	growth.custom_minimum_size.x = 320.0
	growth.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	growth.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_child(growth)
	var level_row := HBoxContainer.new()
	level_row.add_theme_constant_override("separation", 10)
	growth.add_child(level_row)
	_level = UITheme.heading("", 22)
	level_row.add_child(_level)
	_xp_text = UITheme.label("", 15, UITheme.TEXT)
	_xp_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_xp_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_xp_text.size_flags_vertical = Control.SIZE_SHRINK_END
	level_row.add_child(_xp_text)
	_xp = Control.new()
	_xp.custom_minimum_size = Vector2(300.0, 16.0)
	_xp.draw.connect(_draw_xp)
	growth.add_child(_xp)
	# The points button, or a quiet line in its place, so the card keeps
	# its height either way.
	var points_row := HBoxContainer.new()
	points_row.custom_minimum_size.y = 30.0
	growth.add_child(points_row)
	_points = UITheme.primary_button("", func() -> void: chosen.emit("attributes"), 0.0)
	_points.custom_minimum_size.y = 30.0
	_points.size_flags_horizontal = Control.SIZE_SHRINK_BEGIN
	_points.tooltip_text = "Spend them on the Character screen."
	points_row.add_child(_points)
	_no_points = UITheme.label("No points waiting", 14, UITheme.DIM)
	_no_points.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	points_row.add_child(_no_points)
	# The clan's banner, when the hero has a clan.
	_clan_banner = BannerView.new({}, 2)
	_clan_banner.custom_minimum_size = Vector2(ClanBanner.W, ClanBanner.H) * 2
	_clan_banner.visible = false
	row.add_child(_clan_banner)


## The experience bar: a dark well in a copper line, filled in gold.
func _draw_xp() -> void:
	var r := Rect2(Vector2.ZERO, _xp.size)
	_xp.draw_rect(r, Color(UITheme.LINE))
	_xp.draw_rect(r.grow(-1.0), Color(UITheme.WELL))
	var share := 1.0
	if not _player.leveling.is_max_level():
		share = clampf(float(_player.leveling.xp) / maxf(_player.leveling.xp_to_next(), 1.0), 0.0, 1.0)
	var fill := r.grow(-3.0)
	fill.size.x = roundf(fill.size.x * share)
	if fill.size.x > 0.0:
		_xp.draw_rect(fill, Color("c8902e"))
		_xp.draw_rect(Rect2(fill.position, Vector2(fill.size.x, 2.0)), Color("f8d070"))
		_xp.draw_rect(Rect2(fill.position + Vector2(0.0, fill.size.y - 2.0), Vector2(fill.size.x, 2.0)), Color("7a4a12"))


func _build_tiles(parent: VBoxContainer) -> void:
	var grid := GridContainer.new()
	grid.columns = 5
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	parent.add_child(grid)
	for index in MAIN.size():
		var id := MAIN[index]
		var tile := _tile(id, str((index + 1) % 10))
		grid.add_child(tile)
		_buttons[id] = tile


## A main screen: a card with its picture, its name and its number key.
func _tile(id: String, key: String) -> Button:
	var tile := Button.new()
	tile.custom_minimum_size = TILE
	tile.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tile.focus_mode = Control.FOCUS_ALL
	tile.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	tile.add_theme_stylebox_override("normal", UITheme.card("card", 6))
	tile.add_theme_stylebox_override("hover", UITheme.card("card_hover", 6))
	tile.add_theme_stylebox_override("pressed", UITheme.card("card_selected", 6))
	tile.add_theme_stylebox_override("focus", UITheme.focus_box())
	tile.tooltip_text = "%s  (%s)" % [_title_of(id), key]
	tile.pressed.connect(func() -> void:
		Audio.play("ui_click", -10.0)
		_press(id))
	tile.mouse_entered.connect(func() -> void: Audio.play("ui_hover", -18.0, 0.03))
	var icon := TextureRect.new()
	icon.name = "Icon"
	icon.texture = MenuIcons.icon(id)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	icon.anchor_left = 0.5
	icon.anchor_right = 0.5
	icon.offset_left = -24.0
	icon.offset_right = 24.0
	icon.offset_top = 6.0
	icon.offset_bottom = 54.0
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tile.add_child(icon)
	var words := UITheme.strong(_title_of(id), 16, UITheme.HEADING)
	words.name = "Words"
	words.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	words.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	words.offset_top = -28.0
	words.offset_bottom = -6.0
	words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tile.add_child(words)
	var number := UITheme.label(key, 14, UITheme.DIM)
	number.position = Vector2(8.0, 3.0)
	number.mouse_filter = Control.MOUSE_FILTER_IGNORE
	tile.add_child(number)
	_add_marks(tile, TILE)
	return tile


func _build_groups(parent: VBoxContainer) -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	parent.add_child(row)
	for group: Array in GROUPS:
		var section := UITheme.section_panel()
		section.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(section)
		var box := VBoxContainer.new()
		box.add_theme_constant_override("separation", 8)
		section.add_child(box)
		box.add_child(UITheme.ribbon_header(group[0]))
		var grid := GridContainer.new()
		grid.columns = 2
		grid.add_theme_constant_override("h_separation", 8)
		grid.add_theme_constant_override("v_separation", 8)
		box.add_child(grid)
		for id: String in group[1]:
			var button := UITheme.button(_title_of(id), func() -> void: _press(id), SMALL.x)
			button.custom_minimum_size.y = SMALL.y
			button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			button.icon = MenuIcons.icon(id)
			button.expand_icon = false
			button.alignment = HORIZONTAL_ALIGNMENT_LEFT
			button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
			UITheme.font_size(button, 15)
			_add_marks(button, SMALL)
			grid.add_child(button)
			_buttons[id] = button


## A count of what waits there, and the level a locked screen opens at.
func _add_marks(button: Control, room: Vector2) -> void:
	var badge := UITheme.strong("", 13, Color.WHITE)
	badge.name = "Badge"
	var plate := StyleBoxFlat.new()
	plate.bg_color = Color("b02a2a")
	plate.border_color = Color("f07a78")
	plate.set_border_width_all(1)
	plate.set_corner_radius_all(2)
	plate.content_margin_left = 4
	plate.content_margin_right = 4
	badge.add_theme_stylebox_override("normal", plate)
	badge.anchor_left = 1.0
	badge.anchor_right = 1.0
	badge.offset_left = -20.0
	badge.offset_top = -6.0
	badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_child(badge)
	# On a tile the opening level is written; on a small button a lock
	# stands at its right end (the level is in its tooltip).
	var lock := UITheme.strong("", 13, UITheme.DIM)
	lock.name = "Lock"
	lock.anchor_left = 1.0
	lock.anchor_right = 1.0
	lock.offset_left = -54.0
	lock.offset_right = -6.0
	lock.offset_top = 3.0
	lock.offset_bottom = 19.0
	lock.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	lock.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.add_child(lock)
	if room.y < TILE.y:
		var padlock := TextureRect.new()
		padlock.name = "Padlock"
		padlock.texture = UITheme.lock_texture()
		padlock.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		padlock.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		padlock.anchor_left = 1.0
		padlock.anchor_right = 1.0
		padlock.offset_left = -24.0
		padlock.offset_right = -8.0
		padlock.offset_top = (room.y - 16.0) / 2.0
		padlock.offset_bottom = padlock.offset_top + 16.0
		padlock.mouse_filter = Control.MOUSE_FILTER_IGNORE
		button.add_child(padlock)


func _title_of(id: String) -> String:
	return TITLES.get(id, titles.get(id, id.capitalize()))


# --- refreshing --------------------------------------------------------------

func refresh() -> void:
	if _player == null:
		return
	var leveling := _player.leveling
	var hero := str(_player.hero_name).strip_edges()
	_name.text = hero if hero != "" else "Wanderer"
	var class_name_text: String = HeroClasses.CLASSES.get(_player.class_id, {}).get("name", "Adventurer")
	if _player.second_class != "" and HeroClasses.CLASSES.has(_player.second_class):
		class_name_text += " / " + str(HeroClasses.CLASSES[_player.second_class]["name"])
	var race := str(_player.appearance.get("race", "human"))
	_class.text = "%s  ·  %s" % [class_name_text, str(Appearance.RACES.get(race, {}).get("name", race.capitalize()))]
	_level.text = "Level %d" % leveling.level
	var codex: Node = _player.get_parent().get_node_or_null("Codex")
	var worn: String = str(codex.title) if codex else ""
	_title.text = worn
	_title.add_theme_color_override("font_color", TitleBook.tier_color(int(TitleBook.find(worn).get("tier", 0))).lerp(Color.WHITE, 0.25))
	var clan: Dictionary = Clans.current.my_clan() if Clans.current else {}
	_clan_banner.visible = not clan.is_empty()
	if not clan.is_empty():
		_clan_banner.spec = ClanBanner.normalize(clan)
		_clan_banner.tooltip_text = "[%s] %s  ·  clan level %d" % [clan["tag"], clan["name"], int(clan["level"])]
	var power := PowerRating.of(_player)
	_power.text = "Power %s  ·  %s" % [TitleBook._thousands(int(power["total"])), PowerRating.grade(int(power["total"]))]
	var lines: PackedStringArray = []
	for part: Array in power["parts"]:
		lines.append("%s: %s" % [part[0], TitleBook._thousands(int(part[1]))])
	_power.tooltip_text = "Power rating\n" + "\n".join(lines)
	if leveling.is_max_level():
		_xp_text.text = "Highest level"
	else:
		_xp_text.text = "%s / %s XP" % [InventoryMenu._thousands(leveling.xp), InventoryMenu._thousands(leveling.xp_to_next())]
	_xp.queue_redraw()
	var unspent := _player.attributes.unspent
	_points.visible = unspent > 0
	_no_points.visible = unspent <= 0
	_points.text = "%d attribute point%s to spend" % [unspent, "" if unspent == 1 else "s"]
	for id: String in _buttons:
		_mark(_buttons[id], id)


func _mark(button: Control, id: String) -> void:
	var waiting := int(badge_for.call(id)) if badge_for.is_valid() else 0
	var badge: Label = button.get_node("Badge")
	badge.text = str(waiting)
	badge.visible = waiting > 0
	var locked := int(locked_level.call(id)) if locked_level.is_valid() else 0
	var lock: Label = button.get_node("Lock")
	lock.text = "Lv %d" % locked if locked > 0 and not button.has_node("Padlock") else ""
	if button.has_node("Padlock"):
		(button.get_node("Padlock") as CanvasItem).visible = locked > 0
	if button.has_node("Icon"):
		(button.get_node("Icon") as CanvasItem).modulate = Color(0.45, 0.42, 0.4) if locked > 0 else Color.WHITE
	else:
		(button as Button).add_theme_color_override("icon_normal_color", Color(0.45, 0.42, 0.4) if locked > 0 else Color.WHITE)
	button.modulate = Color(0.8, 0.78, 0.76) if locked > 0 else Color.WHITE
	button.tooltip_text = "%s: opens at level %d" % [_title_of(id), locked] if locked > 0 else _title_of(id)


func _unhandled_key_input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var key := event as InputEventKey
	if key == null or not key.pressed or key.echo:
		return
	if key.keycode >= KEY_1 and key.keycode <= KEY_9:
		_press(MAIN[key.keycode - KEY_1])
	elif key.keycode == KEY_0:
		_press(MAIN[9])
	else:
		return
	get_viewport().set_input_as_handled()


## Whether the screen tour (ScreenTour) can frame this: "window" (the
## whole Menu) or a screen id with a way in on the Menu.
func has_tour_target(id: String) -> bool:
	return id == "window" or _buttons.has(id)


## Where the Menu, or a screen's way in on it, is on the screen now.
func tour_rect(id: String) -> Rect2:
	if id == "window":
		return ScreenTour.screen_rect(_window)
	return ScreenTour.screen_rect(_buttons.get(id) as Control)


func _press(id: String) -> void:
	if id == "exit":
		closing.emit()
	else:
		chosen.emit(id)


## The hero's head and shoulders, as they look now (their sprite layers),
## at a whole-number zoom inside the portrait frame.
class HubPortrait:
	extends Control
	const ZOOM := 3.0
	const IDLE_FPS := 4.0
	const FACE_Y := 49.0
	## Where the face lands, as a share of the portrait's height.
	var face_at := 0.42
	var _player: Player
	var _sprites: Array[Sprite2D] = []

	func setup(player: Player) -> void:
		_player = player
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		process_mode = Node.PROCESS_MODE_ALWAYS
		texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

	func _process(_delta: float) -> void:
		if not is_visible_in_tree() or _player == null:
			return
		var body: AnimatedSprite2D = _player.get_node("Visual/Sprite")
		var sources: Array[AnimatedSprite2D] = []
		for child in body.get_children():
			if child is AnimatedSprite2D and child.visible and child.show_behind_parent:
				sources.append(child)
		sources.append(body)
		for child in body.get_children():
			if child is AnimatedSprite2D and child.visible and not child.show_behind_parent:
				sources.append(child)
		while _sprites.size() < sources.size():
			var sprite := Sprite2D.new()
			sprite.scale = Vector2(ZOOM, ZOOM)
			add_child(sprite)
			_sprites.append(sprite)
		var frame := int(Time.get_ticks_msec() / 1000.0 * IDLE_FPS) % 4
		# Frames are 96 px, drawn centred; the face sits about 49 px from
		# the top. It lands `face_at` of the way down the portrait.
		var anchor := Vector2(roundf(size.x / 2.0), roundf(size.y * face_at + (48.0 - FACE_Y) * ZOOM))
		for index in _sprites.size():
			var sprite := _sprites[index]
			sprite.visible = index < sources.size()
			if sprite.visible:
				sprite.texture = sources[index].sprite_frames.get_frame_texture("idle", frame)
				sprite.material = sources[index].material
				var fit: Vector2 = Vector2.ZERO if sources[index] == body else BodyFit.offset(sources[index].get_meta("fit_shift", Vector2i.ZERO), &"idle", frame)
				sprite.position = anchor + fit * ZOOM
