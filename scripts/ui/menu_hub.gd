class_name MenuHub
extends Control
## The menu key's screen: the hero's page, framed in heartwood (art from
## tools/generate_menu_hub.py). In the middle, the portrait, name, class
## and race, the level plaque and the experience bar over a dusk landscape
## carved in the wood; under it the six attributes on stone rows (click +
## to spend a point, or a row for the full Character screen); under those,
## a strip of the smaller screens. Down each side, five carved buttons for
## the main screens (number keys 1-0 open them too); the door closes.

signal chosen(id: String)
signal closing

const ART := "res://assets/ui/hub/%s.png"
## The size it is laid out at; the menu scales it to fit the window.
const DESIGN := Vector2(1240.0, 668.0)
const FRAME := Rect2(92.0, 56.0, 1056.0, 548.0)
const BORDER := 24.0
const BUTTON := 68.0
const LEFT: Array[String] = ["inventory", "abilities", "class", "journal", "settings"]
const RIGHT: Array[String] = ["magic", "professions", "build", "map", "exit"]
const TITLES := {"inventory": "Inventory", "abilities": "Abilities", "class": "Class", "journal": "Quests", "settings": "Settings",
	"magic": "Magic", "professions": "Professions", "build": "Build", "map": "Map", "exit": "Close"}
## The smaller screens along the strip under the stats.
const STRIP: Array[String] = ["titles", "clans", "party", "progression", "talents", "mastery", "evolution", "runes", "echoes", "pact",
	"codex", "pets", "town", "relics", "wardrobe", "log"]
const STAT_ORDER: Array[String] = ["vitality", "strength", "endurance", "agility", "luck", "intelligence"]

const LIGHT_TEXT := Color("f4ece0")
const NAME_GOLD := Color("e8c060")
const STONE_INK := Color("1c1610")
const STONE_DIM := Color("3e352c")

## Called with a screen id; returns how many things wait there.
var badge_for: Callable
## A screen's opening level while it is locked, else 0.
var locked_level: Callable
## Screen id -> title (the menu's screen list).
var titles: Dictionary = {}

var _player: Player
var _body: Control
var _name: Label
var _class: Label
var _race: Label
var _level: Label
var _xp_fill: NinePatchRect
var _xp_text: Label
var _points: Label
var _title: Label
var _clan_banner: BannerView
var _power: Label
var _rows: Dictionary = {}
var _buttons: Dictionary = {}
var _strip_buttons: Dictionary = {}
var _portrait: HubPortrait
var _opened := 0.0


static func art(file: String) -> Texture2D:
	return load(ART % file)


func setup(player: Player) -> void:
	_player = player
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	process_mode = Node.PROCESS_MODE_ALWAYS
	_body = Control.new()
	_body.size = DESIGN
	_body.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_body)
	_build_frame()
	_build_header()
	_build_stats()
	_build_strip()
	_build_columns()
	resized.connect(_fit)
	visibility_changed.connect(func() -> void:
		if visible:
			_opened = 0.0
			refresh()
			_fit())
	player.attributes.changed.connect(func() -> void:
		if is_visible_in_tree():
			refresh())


func _fit() -> void:
	var room := size - Vector2(16.0, 24.0)
	var fit := minf(1.0, minf(room.x / DESIGN.x, room.y / DESIGN.y))
	_body.scale = Vector2(fit, fit)
	_body.position = ((size - DESIGN * fit) / 2.0).round()


func _process(delta: float) -> void:
	if not is_visible_in_tree():
		return
	if _opened < 1.0:
		_opened = minf(_opened + delta * 6.0, 1.0)
		var open_progress := 1.0 - pow(1.0 - _opened, 3.0)
		_body.modulate.a = open_progress
		for index in LEFT.size():
			(_buttons[LEFT[index]] as Control).position.x = -40.0 * (1.0 - open_progress) + 4.0
		for index in RIGHT.size():
			(_buttons[RIGHT[index]] as Control).position.x = DESIGN.x - BUTTON - 4.0 + 40.0 * (1.0 - open_progress)


# --- building ----------------------------------------------------------------

func _patch(texture: String, rect: Rect2, margin: int, parent: Control = null) -> NinePatchRect:
	var patch := NinePatchRect.new()
	patch.texture = art(texture)
	patch.patch_margin_left = margin
	patch.patch_margin_right = margin
	patch.patch_margin_top = margin
	patch.patch_margin_bottom = margin
	patch.axis_stretch_horizontal = NinePatchRect.AXIS_STRETCH_MODE_TILE
	patch.axis_stretch_vertical = NinePatchRect.AXIS_STRETCH_MODE_TILE
	patch.position = rect.position
	patch.size = rect.size
	patch.mouse_filter = Control.MOUSE_FILTER_IGNORE
	patch.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	(parent if parent else _body).add_child(patch)
	return patch


func _picture(texture: Texture2D, at: Vector2, flip: bool = false, parent: Control = null) -> TextureRect:
	var picture := TextureRect.new()
	picture.texture = texture
	picture.position = at
	picture.size = texture.get_size()
	picture.flip_h = flip
	picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	(parent if parent else _body).add_child(picture)
	return picture


func _text(text: String, size_px: int, colour: Color, bold: bool = true, parent: Control = null) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_override("font", UITheme.bold() if bold else UITheme.body())
	label.add_theme_font_size_override("font_size", size_px)
	label.add_theme_color_override("font_color", colour)
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	(parent if parent else _body).add_child(label)
	return label


func _build_frame() -> void:
	# A soft shadow under the whole frame.
	var shadow := ColorRect.new()
	shadow.color = Color(0, 0, 0, 0.35)
	shadow.position = FRAME.position + Vector2(8, 10)
	shadow.size = FRAME.size
	shadow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_body.add_child(shadow)
	_patch("frame", FRAME, 24)
	var crest := art("crest")
	_picture(crest, Vector2(FRAME.position.x + (FRAME.size.x - crest.get_width()) / 2.0, FRAME.position.y - 14.0))
	var sprig := art("sprig")
	_picture(sprig, FRAME.position + Vector2(-10.0, -10.0))
	_picture(sprig, Vector2(FRAME.end.x - sprig.get_width() + 10.0, FRAME.position.y - 10.0), true)


func _build_header() -> void:
	var inner := FRAME.grow(-BORDER)
	var top := inner.position
	# The carved landscape, along the right of the header.
	var scene := art("header")
	_picture(scene, Vector2(inner.end.x - scene.get_width() - 6.0, top.y + 120.0 - scene.get_height()))
	# The portrait.
	var frame := art("portrait_frame")
	var back := art("portrait_back")
	var at := top + Vector2(10.0, 10.0)
	var window := Control.new()
	window.clip_contents = true
	window.position = at + Vector2(10.0, 10.0)
	window.size = back.get_size()
	window.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_body.add_child(window)
	_picture(back, Vector2.ZERO, false, window)
	_portrait = HubPortrait.new()
	_portrait.size = back.get_size()
	window.add_child(_portrait)
	_portrait.setup(_player)
	_picture(frame, at)
	# Name, class and race.
	var words := top + Vector2(frame.get_width() + 28.0, 12.0)
	_name = _text("", 30, LIGHT_TEXT)
	_name.position = words
	_class = _text("", 21, NAME_GOLD)
	_class.position = words + Vector2(0.0, 38.0)
	_race = _text("", 21, Color("c8a050"))
	_race.position = words + Vector2(0.0, 66.0)
	_title = _text("", 18, Color("f4d890"), false)
	_title.position = words + Vector2(0.0, 10.0)
	# The level plaque.
	var badge := art("badge")
	var badge_at := Vector2(top.x + 430.0, top.y + 22.0)
	_picture(badge, badge_at)
	_power = _text("", 16, LIGHT_TEXT)
	_power.position = badge_at + Vector2(-20.0, badge.get_height() + 8.0)
	_power.mouse_filter = Control.MOUSE_FILTER_PASS
	_level = _text("", 22, NAME_GOLD)
	_level.position = badge_at
	_level.size = badge.get_size()
	_level.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_level.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	# The experience bar.
	# (Room is left at the right end for the clan's banner.)
	var bar := Rect2(badge_at + Vector2(badge.get_width() + 18.0, 10.0), Vector2(inner.end.x - badge_at.x - badge.get_width() - 34.0 - ClanBanner.W * 2 - 12.0, 20.0))
	_patch("xp_back", bar, 6)
	_xp_fill = _patch("xp_fill", Rect2(bar.position + Vector2(4.0, 4.0), Vector2(0.0, bar.size.y - 8.0)), 4)
	_xp_fill.set_meta("full", bar.size.x - 8.0)
	_xp_text = _text("", 15, LIGHT_TEXT, false)
	_xp_text.position = bar.position + Vector2(0.0, 24.0)
	_xp_text.size = Vector2(bar.size.x, 20.0)
	_xp_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_points = _text("", 15, NAME_GOLD)
	_points.position = bar.position + Vector2(0.0, 24.0)
	# The clan's banner hangs at the right end of the header.
	_clan_banner = BannerView.new({}, 2)
	_clan_banner.position = Vector2(inner.end.x - ClanBanner.W * 2 - 8.0, top.y - 6.0)
	_clan_banner.size = Vector2(ClanBanner.W, ClanBanner.H) * 2
	_clan_banner.visible = false
	_body.add_child(_clan_banner)
	# A gold rule under the header.
	var rule := ColorRect.new()
	rule.color = Color("b88a3e")
	rule.position = Vector2(inner.position.x + 4.0, top.y + 124.0)
	rule.size = Vector2(inner.size.x - 8.0, 2.0)
	rule.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_body.add_child(rule)


func _build_stats() -> void:
	var inner := FRAME.grow(-BORDER)
	var area := Rect2(inner.position + Vector2(10.0, 136.0), Vector2(inner.size.x - 20.0, 6 * 46.0 + 16.0))
	# The stone slab the rows lie on.
	var slab := ColorRect.new()
	slab.color = Color("5a504a")
	slab.position = area.position
	slab.size = area.size
	slab.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_body.add_child(slab)
	var lip := ColorRect.new()
	lip.color = Color("b88a3e")
	lip.position = area.position - Vector2(2.0, 2.0)
	lip.size = area.size + Vector2(4.0, 4.0)
	lip.show_behind_parent = true
	lip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_body.add_child(lip)
	_body.move_child(lip, slab.get_index())
	var icons := art("stats")
	for index in STAT_ORDER.size():
		var id := STAT_ORDER[index]
		var rect := Rect2(area.position + Vector2(8.0, 8.0 + index * 46.0), Vector2(area.size.x - 16.0, 42.0))
		var row := Button.new()
		row.flat = false
		row.position = rect.position
		row.size = rect.size
		row.focus_mode = Control.FOCUS_NONE
		row.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
		row.tooltip_text = "%s: %s\nClick for the Character screen." % [Attributes.NAMES[id], Attributes.TEXT[id]]
		for state in ["normal", "pressed", "focus", "disabled"]:
			row.add_theme_stylebox_override(state, _row_box("row" if index % 2 == 0 else "row_alt"))
		row.add_theme_stylebox_override("hover", _row_box("row_hover"))
		row.pressed.connect(func() -> void: chosen.emit("attributes"))
		_body.add_child(row)
		var icon := AtlasTexture.new()
		icon.atlas = icons
		icon.region = Rect2(index * 32, 0, 32, 32)
		_picture(icon, Vector2(18.0, 5.0), false, row)
		var name_label := _text(Attributes.NAMES[id], 21, STONE_INK, true, row)
		name_label.position = Vector2(66.0, 7.0)
		var about := _text(Attributes.TEXT[id], 14, STONE_DIM, false, row)
		about.position = Vector2(230.0, 12.0)
		var value := _text("0", 22, STONE_INK, true, row)
		value.size = Vector2(120.0, 42.0)
		value.position = Vector2(rect.size.x - 186.0, 0.0)
		value.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		value.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		var plus := UITheme.button("+", func() -> void:
			if _player.attributes.unspent > 0:
				_player.attributes.spend(id, 1)
				Audio.play("ui_click", -10.0)
				refresh(), 36.0)
		plus.position = Vector2(rect.size.x - 50.0, 5.0)
		plus.size = Vector2(36.0, 32.0)
		plus.tooltip_text = "Spend a point on %s" % Attributes.NAMES[id]
		row.add_child(plus)
		_rows[id] = {"value": value, "plus": plus}


func _row_box(file: String) -> StyleBoxTexture:
	var box := StyleBoxTexture.new()
	box.texture = art(file)
	box.set_texture_margin_all(6)
	box.axis_stretch_horizontal = StyleBoxTexture.AXIS_STRETCH_MODE_TILE
	return box


func _build_strip() -> void:
	var inner := FRAME.grow(-BORDER)
	var y := inner.position.y + 136.0 + 6 * 46.0 + 16.0 + 12.0
	var size_px := 44.0
	var gap := 8.0
	var total := STRIP.size() * size_px + (STRIP.size() - 1) * gap
	var x := inner.position.x + (inner.size.x - total) / 2.0
	for id in STRIP:
		var button := _square_button(id, Vector2(x, y), size_px, 1)
		button.tooltip_text = _title_of(id)
		_strip_buttons[id] = button
		x += size_px + gap
	# Vines along the bottom edge, and the Heart's banner in the middle.
	var vine := art("vine")
	for vx in [FRAME.position.x + 40.0, FRAME.position.x + 300.0, FRAME.end.x - 300.0 - vine.get_width(), FRAME.end.x - 40.0 - vine.get_width()]:
		_picture(vine, Vector2(vx, FRAME.end.y - 14.0), vx > FRAME.get_center().x)
	var banner := art("banner")
	_picture(banner, Vector2(FRAME.get_center().x - banner.get_width() / 2.0, FRAME.end.y - 8.0))


func _build_columns() -> void:
	var top := FRAME.position.y + (FRAME.size.y - (5 * BUTTON + 4 * 16.0)) / 2.0
	for index in LEFT.size():
		_buttons[LEFT[index]] = _column_button(LEFT[index], Vector2(4.0, top + index * (BUTTON + 16.0)), index)
	for index in RIGHT.size():
		_buttons[RIGHT[index]] = _column_button(RIGHT[index], Vector2(DESIGN.x - BUTTON - 4.0, top + index * (BUTTON + 16.0)), index + 5)


func _column_button(id: String, at: Vector2, index: int) -> Control:
	var button := _square_button(id, at, BUTTON, 2)
	var key := str((index + 1) % 10)
	button.tooltip_text = "%s  (%s)" % [TITLES[id], key]
	return button


## A carved square button with a screen's icon (at a whole `zoom`).
func _square_button(id: String, at: Vector2, side: float, zoom: int) -> TextureButton:
	var button := TextureButton.new()
	button.texture_normal = art("button")
	button.texture_hover = art("button_hover")
	button.texture_pressed = art("button_active")
	button.texture_focused = art("button_hover")
	button.ignore_texture_size = true
	button.stretch_mode = TextureButton.STRETCH_SCALE
	button.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	button.position = at
	button.size = Vector2(side, side)
	button.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	button.pressed.connect(func() -> void:
		Audio.play("ui_click", -10.0)
		if id == "exit":
			closing.emit()
		else:
			chosen.emit(id))
	button.mouse_entered.connect(func() -> void: Audio.play("ui_hover", -18.0, 0.03))
	_body.add_child(button)
	var icon_texture := art("door") if id == "exit" else MenuIcons.icon(id)
	var icon := TextureRect.new()
	icon.texture = icon_texture
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_SCALE
	icon.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var icon_side := (24.0 if id != "exit" else 24.0) * zoom * (1.0 if id != "exit" else 0.5) if id == "exit" else 24.0 * zoom
	if id == "exit":
		icon_side = icon_texture.get_width() * zoom / 2.0
	icon.size = Vector2(icon_side, icon_side)
	icon.position = ((Vector2(side, side) - icon.size) / 2.0).round()
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	icon.name = "Icon"
	button.add_child(icon)
	# A count of what waits there, and the level a locked screen opens at.
	var badge := _text("", 13, Color.WHITE, true, button)
	badge.name = "Badge"
	var plate := StyleBoxFlat.new()
	plate.bg_color = Color("b02a2a")
	plate.border_color = Color("200608")
	plate.set_border_width_all(1)
	plate.set_corner_radius_all(2)
	plate.content_margin_left = 4
	plate.content_margin_right = 4
	badge.add_theme_stylebox_override("normal", plate)
	badge.position = Vector2(side - 18.0, -6.0)
	var lock := _text("", 12, LIGHT_TEXT, true, button)
	lock.name = "Lock"
	lock.size = Vector2(side, 16.0)
	lock.position = Vector2(0.0, side - 18.0)
	lock.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return button


func _title_of(id: String) -> String:
	return titles.get(id, TITLES.get(id, id.capitalize()))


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
	_class.text = class_name_text
	var race := str(_player.appearance.get("race", "human"))
	_race.text = str(Appearance.RACES.get(race, {}).get("name", race.capitalize()))
	_level.text = "Lv. %d" % leveling.level
	var codex: Node = _player.get_parent().get_node_or_null("Codex")
	var worn: String = str(codex.title) if codex else ""
	_title.text = worn
	_title.position.x = _name.position.x + _name.get_combined_minimum_size().x + 14.0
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
	var full: float = _xp_fill.get_meta("full")
	if leveling.is_max_level():
		_xp_fill.size.x = full
		_xp_text.text = "Highest level"
	else:
		var share := clampf(float(leveling.xp) / maxf(leveling.xp_to_next(), 1.0), 0.0, 1.0)
		_xp_fill.size.x = roundf(full * share / 2.0) * 2.0
		_xp_fill.visible = _xp_fill.size.x >= 8.0
		_xp_text.text = "%s / %s XP" % [InventoryMenu._thousands(leveling.xp), InventoryMenu._thousands(leveling.xp_to_next())]
	var unspent := _player.attributes.unspent
	_points.text = "%d point%s to spend" % [unspent, "" if unspent == 1 else "s"] if unspent > 0 else ""
	for id: String in _rows:
		var row: Dictionary = _rows[id]
		(row["value"] as Label).text = str(_player.attributes.points[id])
		(row["plus"] as Button).visible = unspent > 0
	for id: String in _buttons:
		_mark(_buttons[id], id)
	for id: String in _strip_buttons:
		_mark(_strip_buttons[id], id)


func _mark(button: Control, id: String) -> void:
	var waiting := int(badge_for.call(id)) if badge_for.is_valid() and id != "exit" else 0
	var badge: Label = button.get_node("Badge")
	badge.text = str(waiting) if waiting > 0 else ""
	badge.visible = waiting > 0
	var locked := int(locked_level.call(id)) if locked_level.is_valid() and id != "exit" else 0
	var lock: Label = button.get_node("Lock")
	lock.text = "Lv %d" % locked if locked > 0 and button.size.x >= BUTTON else ""
	(button.get_node("Icon") as CanvasItem).modulate = Color(0.45, 0.42, 0.4) if locked > 0 else Color.WHITE
	if locked > 0:
		button.tooltip_text = "%s: opens at level %d" % [_title_of(id), locked]


func _unhandled_key_input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var key := event as InputEventKey
	if key == null or not key.pressed or key.echo:
		return
	var order: Array[String] = LEFT + RIGHT
	if key.keycode >= KEY_1 and key.keycode <= KEY_9:
		_press(order[key.keycode - KEY_1])
	elif key.keycode == KEY_0:
		_press(order[9])
	else:
		return
	get_viewport().set_input_as_handled()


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
