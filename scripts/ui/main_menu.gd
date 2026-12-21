extends Control
## The title screen: continue the last world, pick another from the save
## list, make a new world with a difficulty, change settings, or quit.

## The beating heart shown while a world loads.
const LOADING := preload("res://scripts/ui/loading_screen.gd")
const GAME := "res://scenes/main.tscn"
## The logo and the panorama behind everything (tools/generate_title.py):
## the sky stands still; the layers in front drift past at their own pace,
## a screen pixel at a time (so they glide rather than hop a whole art
## pixel at once), wrapping round.
const TITLE_LOGO := preload("res://scripts/ui/title_logo.gd")
const SKY: Texture2D = preload("res://assets/ui/title_sky.png")
const SKY_SIZE := Vector2(427, 240)
const LAYER_WIDTH := 640.0
## [picture, art pixels a second]
const LAYERS := [
	[preload("res://assets/ui/title_far.png"), 1.5],
	[preload("res://assets/ui/title_hills.png"), 4.0],
	[preload("res://assets/ui/title_woods.png"), 10.0],
]

var _pages: Dictionary[String, Control] = {}
var _save_list: VBoxContainer
var _name_field: LineEdit
var _seed_field: LineEdit
## The hero's own name, shown over them in the world.
var _hero_field: LineEdit
var _difficulty := "normal"
var _appearance: Dictionary = Appearance.DEFAULT.duplicate()
var _difficulty_buttons: Dictionary[String, Button] = {}
var _difficulty_text: Label
var _armed_delete := ""
var _hardcore: CheckBox
var _class := "warrior"
## The professions chosen: one main, two side.
var _trade_main := "guard"
var _trade_sides: Array[String] = ["miner", "cook"]
var _trade_main_buttons: Dictionary = {}
var _trade_side_buttons: Dictionary = {}
var _trade_text: RichTextLabel
var _class_buttons: Dictionary[String, Button] = {}
var _class_text: RichTextLabel
var _figure: LookPreview
var _editor: AppearanceEditor
var _servers: ServersPage
## "Your server is running": shown on the title while one of ours is up.
var _running_banner: PanelContainer
var _running_text: Label
var _running_id := ""
var _banner_left := 0.0


func _ready() -> void:
	theme = UITheme.get_theme()
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	get_tree().paused = false
	Engine.time_scale = 1.0
	Player.time_held = false
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var stack := Control.new()
	center.add_child(stack)
	_pages["home"] = _home_page()
	_pages["load"] = _load_page()
	_pages["new"] = _new_page()
	var together := MultiplayerPage.new()
	together.back.connect(show_page.bind("home"))
	together.play.connect(_enter_world)
	together.servers.connect(show_page.bind("servers"))
	together.create_character.connect(create_for_server.bind("together"))
	_pages["together"] = together
	_servers = ServersPage.new()
	_servers.back.connect(show_page.bind("together"))
	_servers.play.connect(_enter_world)
	_servers.create_character.connect(create_for_server.bind("servers"))
	_pages["servers"] = _servers
	var settings := SettingsPanel.new()
	settings.show_heading = false
	settings.closed.connect(show_page.bind("home"))
	_pages["settings"] = _framed(settings, "Settings")
	for page: Control in _pages.values():
		center.add_child(page)
	stack.queue_free()
	show_page("home")


func _enter_world(id: String, as_guest: bool) -> void:
	SaveGame.use_slot(id, as_guest)
	LOADING.go(get_tree(), GAME)


func show_page(page: String) -> void:
	_armed_delete = ""
	for page_id in _pages:
		_pages[page_id].visible = page_id == page
	if page == "load":
		_fill_save_list()


func _draw() -> void:
	# The night over the land, at the largest whole scale that fills the
	# window (cropped evenly), so each art pixel is a square of screen ones.
	var now := Time.get_ticks_msec() / 1000.0
	var sky_scale := ceilf(maxf(size.y / SKY_SIZE.y, size.x / SKY_SIZE.x))
	var view := SKY_SIZE * sky_scale
	var origin := ((size - view) / 2.0).floor()
	draw_rect(Rect2(Vector2.ZERO, size), Color("05070e"))
	draw_texture_rect(SKY, Rect2(origin, view), false)
	# A faint glow low in the sky, beating with the heart under the land.
	var beat := _beat(now)
	var middle := Vector2(size.x / 2.0, origin.y + 168.0 * sky_scale)
	for ring in 7:
		draw_circle(middle, (150.0 - ring * 18.0 + beat * 4.0) * sky_scale, Color(0.5, 0.08, 0.14, 0.025 + 0.012 * beat))
	for layer: Array in LAYERS:
		var picture: Texture2D = layer[0]
		var width := LAYER_WIDTH * sky_scale
		var shift := fmod(floorf(now * float(layer[1]) * sky_scale), width)
		var x := origin.x - shift
		while x < size.x:
			draw_texture_rect(picture, Rect2(Vector2(x, origin.y), Vector2(width, view.y)), false)
			x += width
	# Embers rising from the woods.
	for index in 24:
		var star_seed := float(index) * 37.13
		var drift := fmod(now * (0.02 + fmod(star_seed, 0.03)) + fmod(star_seed, 1.0), 1.0)
		var at := Vector2(fmod(star_seed * 91.7, size.x), size.y * 0.92 - drift * size.y * 0.7)
		draw_rect(Rect2(at.floor(), Vector2(sky_scale, sky_scale)), Color(1.0, 0.55, 0.3, 0.55 * (1.0 - drift)))
	# A gold frame round the whole scene, studded at the corners.
	if _border == null:
		_border = UITheme._frame("panel", 24, 28)
		_border.draw_center = false
	var inset := Rect2(Vector2(8, 8), size - Vector2(16, 16))
	draw_style_box(_border, inset)
	var stud := UITheme.art("stud")
	var half := (stud.get_size() / 2.0).floor()
	for corner: Vector2 in [inset.position, Vector2(inset.end.x, inset.position.y), Vector2(inset.position.x, inset.end.y), inset.end]:
		draw_texture(stud, (corner - half).round())


var _border: StyleBoxTexture


## The heartbeat: two quick thumps, then a rest (0 to 1).
static func _beat(now: float) -> float:
	var t := fmod(now, 1.4)
	return maxf(exp(-pow((t - 0.1) / 0.06, 2.0)), 0.7 * exp(-pow((t - 0.32) / 0.06, 2.0)))


## A server of ours is up (perhaps from before the game was opened): say
## so, with a way straight back in.
func _running_banner_panel() -> PanelContainer:
	_running_banner = PanelContainer.new()
	_running_banner.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_running_banner.visible = false
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	_running_banner.add_child(row)
	var words := VBoxContainer.new()
	row.add_child(words)
	words.add_child(UITheme.heading("Your Server Is Running", 18))
	_running_text = UITheme.label("", 14, UITheme.DIM)
	words.add_child(_running_text)
	var rejoin := UITheme.primary_button("Rejoin", func() -> void:
		show_page("servers")
		_servers.rejoin(_running_id)
	, 120.0)
	rejoin.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(rejoin)
	var manage := UITheme.button("Manage", show_page.bind("servers"), 110.0)
	manage.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	row.add_child(manage)
	return _running_banner


func _refresh_banner() -> void:
	var server := ServerStore.running()
	_running_banner.visible = not server.is_empty()
	if server.is_empty():
		_running_id = ""
		return
	_running_id = server["id"]
	var status: Dictionary = server["status"]
	_running_text.text = "%s  -  world %s  -  %d/%d players  -  day %d" % [server["config"]["name"], server["config"]["world_name"],
		int(status.get("player_count", 0)), int(status.get("max_players", 8)), int(status.get("day", 1))]


func _process(delta: float) -> void:
	_banner_left -= delta
	if _banner_left <= 0.0 and _pages.has("home") and _pages["home"].visible:
		_banner_left = 2.0
		_refresh_banner()
	queue_redraw()
	# A page too big for a small window (or a large interface size) shrinks to fit.
	# The pivot is chosen so the shrunk page sits in the middle of the
	# screen (its container grows to the page's full size, so scaling about
	# the page's own middle would leave it hanging off the bottom).
	var view := get_viewport().get_visible_rect().size
	var room := view - Vector2(24.0, 24.0)
	for page: Control in _pages.values():
		if page.visible:
			var need := page.get_combined_minimum_size().max(page.size)
			var fit := minf(1.0, minf(room.x / maxf(need.x, 1.0), room.y / maxf(need.y, 1.0)))
			if fit >= 0.999:
				page.pivot_offset = page.size / 2.0
			else:
				var at := (page.get_parent() as Control).global_position + page.position
				var want := (view - need * fit) / 2.0
				page.pivot_offset = (want - at) / (1.0 - fit)
			page.scale = Vector2(fit, fit)


## A page in a gold window, its name on the plaque across the top.
func _framed(inner: Control, title: String = "") -> PanelContainer:
	var panel := PanelContainer.new()
	panel.add_child(inner)
	UITheme.dress(panel, title)
	return panel


func _home_page() -> Control:
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 12)
	# The logo, alive, at three screen pixels to each of its own (its heart
	# beats, light glints over it, its gem sparkles).
	var title: Control = TITLE_LOGO.new()
	title.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	box.add_child(title)
	var line := UITheme.label("The land is the corpse of a god. Its heart still beats.", 18, Color("c8c0b0"))
	line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	# Dark-edged, so it reads over the sky and the mountains behind.
	line.add_theme_color_override("font_outline_color", Color(0.037, 0.028, 0.021, 0.95))
	line.add_theme_constant_override("outline_size", 6)
	box.add_child(line)
	box.add_child(_divider(true))
	box.add_child(_running_banner_panel())
	var panel := PanelContainer.new()
	panel.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	box.add_child(panel)
	var buttons := VBoxContainer.new()
	buttons.add_theme_constant_override("separation", 10)
	panel.add_child(buttons)
	# One way in: Play opens your worlds, with a new one at the bottom.
	var play := UITheme.primary_button("PLAY", show_page.bind("load"), 320.0)
	play.custom_minimum_size.y = 56.0
	UITheme.font_size(play, 24)
	play.icon = _glyph("play")
	buttons.add_child(play)
	for entry: Array in [["Multiplayer", show_page.bind("together"), MenuIcons.icon("party")],
			["Settings", show_page.bind("settings"), MenuIcons.icon("settings")], ["Quit", get_tree().quit, _glyph("quit")]]:
		var button := UITheme.button(entry[0], entry[1], 320.0)
		button.custom_minimum_size.y = 42.0
		button.icon = entry[2]
		buttons.add_child(button)
	for button in buttons.get_children():
		(button as Button).expand_icon = false
		(button as Button).add_theme_constant_override("icon_max_width", 24)
		(button as Button).add_theme_constant_override("h_separation", 10)
	return box


## A thin gold rule with a pink gem at its middle, as under the logo.
func _divider(short: bool = false) -> Control:
	var line := Control.new()
	line.custom_minimum_size = Vector2(240.0 if short else 520.0, 18.0)
	line.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	line.draw.connect(func() -> void:
		var middle := line.size / 2.0
		var gold := Color("d9a441")
		var deep := Color("7a4a1a")
		for side: float in [-1.0, 1.0]:
			var from := middle + Vector2(side * 12.0, 0.0)
			var to := Vector2(middle.x + side * (line.size.x / 2.0 - 4.0), middle.y)
			line.draw_line(from + Vector2(0, 1), to + Vector2(0, 1), deep, 2.0)
			line.draw_line(from, to, gold, 2.0)
			# A small knot at each end.
			line.draw_rect(Rect2(to - Vector2(2, 2), Vector2(4, 4)), gold)
		var size := 5.0 if short else 8.0
		var gem := PackedVector2Array([middle + Vector2(0, -size), middle + Vector2(size, 0), middle + Vector2(0, size), middle + Vector2(-size, 0)])
		line.draw_colored_polygon(gem, Color("8a2848"))
		var inner := PackedVector2Array([middle + Vector2(0, -size + 2), middle + Vector2(size - 2, 0), middle + Vector2(0, size - 2), middle + Vector2(-size + 2, 0)])
		line.draw_colored_polygon(inner, Color("e05a8a"))
		line.draw_rect(Rect2(middle + Vector2(-2, -size + 3), Vector2(2, 2)), Color("ffd0e0"))
	)
	return line


## A small picture for a title button, drawn here: "play" (a pointer) or
## "quit" (an open door and an arrow out). Coloured outlines, never black.
static func _glyph(kind: String) -> ImageTexture:
	var image := Image.create(11, 11, false, Image.FORMAT_RGBA8)
	var light := Color("fff0c8")
	var edge := Color("7a4a1a")
	if kind == "play":
		for y in 11:
			var reach := 5 - absi(y - 5)
			# The widest row (y = 5) ends at x = 10, the image's last column.
			for x in range(0, 1 + reach * 2):
				var outside: bool = x == 0 or x == reach * 2 or y == 0 or y == 10
				image.set_pixel(x, y, edge if outside else light)
	else:
		var wood := Color("c8a070")
		for y in range(0, 11):
			for x in range(0, 6):
				var rim: bool = x == 0 or x == 5 or y == 0 or y == 10
				image.set_pixel(x, y, Color("6a4428") if rim else wood)
		image.set_pixel(4, 5, light)
		for x in range(6, 11):
			image.set_pixel(x, 5, light)
		for step in 3:
			image.set_pixel(9 - step, 5 - step, light)
			image.set_pixel(9 - step, 5 + step, light)
	image.resize(22, 22, Image.INTERPOLATE_NEAREST)
	return ImageTexture.create_from_image(image)


func _load_page() -> Control:
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 12)
	var scroll := ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(860.0, 420.0)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)
	_save_list = VBoxContainer.new()
	_save_list.add_theme_constant_override("separation", 8)
	_save_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_save_list)
	var bottom := HBoxContainer.new()
	bottom.add_theme_constant_override("separation", 12)
	bottom.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_child(bottom)
	bottom.add_child(UITheme.button("Back", show_page.bind("home"), 160.0))
	bottom.add_child(UITheme.primary_button("+  Create New World", show_page.bind("new"), 300.0))
	return _framed(box, "Your Worlds")


func _fill_save_list() -> void:
	for child in _save_list.get_children():
		child.queue_free()
	var slots := SaveGame.list_slots()
	if slots.is_empty():
		var none := UITheme.label("No worlds yet. Create one below.", 16, UITheme.DIM)
		none.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		_save_list.add_child(none)
	for slot in slots:
		var meta: Dictionary = slot["meta"]
		# The world last played is lit gold and its Play is the main button.
		var last: bool = slot["id"] == GameSettings.last_slot
		var card := PanelContainer.new()
		card.add_theme_stylebox_override("panel", UITheme.card("card_selected" if last else "card", 8))
		_save_list.add_child(card)
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 12)
		card.add_child(row)
		# A picture of the world as it was last played (WorldPicture).
		var view := WorldPicture.load_for(str(slot["id"]))
		if view != null:
			var frame := PanelContainer.new()
			frame.add_theme_stylebox_override("panel", UITheme.slot("slot_active" if last else "slot"))
			row.add_child(frame)
			var picture := TextureRect.new()
			picture.texture = view
			picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
			picture.custom_minimum_size = Vector2(114.0, 64.0)
			picture.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
			picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
			frame.add_child(picture)
		# The hero of that world, standing in a slot.
		var portrait := PanelContainer.new()
		portrait.add_theme_stylebox_override("panel", UITheme.slot("slot_active" if last else "slot"))
		row.add_child(portrait)
		var hero := LookPreview.new()
		hero.framed = false
		hero.zoom = 1.5
		hero.custom_minimum_size = Vector2(64.0, 64.0)
		hero.mouse_filter = Control.MOUSE_FILTER_IGNORE
		portrait.add_child(hero)
		var look: Dictionary = Appearance.DEFAULT.duplicate()
		look.merge(meta.get("appearance", {}) as Dictionary, true)
		hero.show_look.call_deferred(look)
		var text := VBoxContainer.new()
		text.add_theme_constant_override("separation", 2)
		text.alignment = BoxContainer.ALIGNMENT_CENTER
		text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(text)
		var heading := UITheme.heading(str(meta.get("name", "World")) + ("  (last played)" if last else ""), 20)
		text.add_child(heading)
		var played := Time.get_datetime_string_from_unix_time(int(meta.get("played_at", 0)), true)
		var race := str(Appearance.RACES.get(str((meta.get("appearance", {}) as Dictionary).get("race", "human")), Appearance.RACES["human"])["name"])
		var calling := str(HeroClasses.CLASSES.get(str(meta.get("class", meta.get("class_id", "adventurer"))), HeroClasses.CLASSES["adventurer"])["name"])
		text.add_child(UITheme.label("%s%s  ·  %s %s  ·  Level %d  ·  Day %d" % [
			"HARDCORE  ·  " if meta.get("hardcore", false) else "", Difficulty.display_name(str(meta.get("difficulty", "normal"))), race, calling,
			int(meta.get("level", 1)), int(meta.get("day", 1))], 15, UITheme.BAD if meta.get("hardcore", false) else UITheme.TEXT))
		text.add_child(UITheme.label("Last played %s" % played.replace("T", " "), 14, UITheme.DIM))
		if slot.get("unreadable", false):
			text.add_child(UITheme.label("This save can't be read. Restore one of its backups, or Play to load the newest one.", 14, UITheme.BAD))
		var play := UITheme.primary_button("Play", _play.bind(slot["id"]), 100.0) if last else UITheme.button("Play", _play.bind(slot["id"]), 100.0)
		play.custom_minimum_size.y = 40.0
		play.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(play)
		# Only the open list reads its backups; the rest are just counted.
		var backups: Array[Dictionary] = []
		if _backups_open == slot["id"]:
			backups = SaveGame.backups_for(slot["id"])
		var backup_total := backups.size() if _backups_open == slot["id"] else SaveGame.backup_count(slot["id"])
		var history := UITheme.button("Backups (%d)" % backup_total, func() -> void:
			_backups_open = "" if _backups_open == slot["id"] else slot["id"]
			_fill_save_list()
		, 120.0)
		history.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		history.custom_minimum_size.y = 40.0
		history.disabled = backup_total == 0
		history.tooltip_text = "Copies of this world saved every ten minutes of play. The newest five are kept."
		row.add_child(history)
		var delete := UITheme.button("Delete", func() -> void: _delete(slot["id"]), 100.0)
		delete.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		delete.custom_minimum_size.y = 40.0
		delete.name = "Delete"
		row.add_child(delete)
		if _armed_delete == slot["id"]:
			delete.text = "Sure?"
			delete.add_theme_color_override("font_color", UITheme.BAD)
		# The world's backups, each with a button to bring it back.
		if _backups_open == slot["id"]:
			var list := VBoxContainer.new()
			list.add_theme_constant_override("separation", 4)
			_save_list.add_child(list)
			for backup: Dictionary in backups:
				var line := HBoxContainer.new()
				line.add_theme_constant_override("separation", 10)
				list.add_child(line)
				var words: Label
				if backup.get("unreadable", false):
					words = UITheme.label("      %s" % backup["when"], 15, UITheme.DIM)
				else:
					words = UITheme.label("      %s   -   Level %d  -  Day %d" % [backup["when"], backup["level"], backup["day"]], 15, UITheme.TEXT)
				words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
				line.add_child(words)
				var key := "%s|%s" % [slot["id"], backup["file"]]
				var restore := UITheme.button("Sure? Restore" if _armed_restore == key else "Restore", func() -> void:
					if _armed_restore != key:
						_armed_restore = key
					else:
						_armed_restore = ""
						SaveGame.restore_backup(slot["id"], backup["file"])
						_backups_open = ""
					_fill_save_list()
				, 130.0)
				restore.disabled = backup.get("unreadable", false)
				line.add_child(restore)
	_add_memorial()


## The hardcore memorial wall (Memorial): every hardcore hero who fell on
## this computer, what they reached and what killed them.
func _add_memorial() -> void:
	var fallen := Memorial.all()
	if fallen.is_empty():
		return
	var card := PanelContainer.new()
	card.add_theme_stylebox_override("panel", UITheme.card("card", 8))
	_save_list.add_child(card)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 4)
	card.add_child(box)
	var heading := UITheme.heading("The Fallen  ·  hardcore heroes remembered", 18)
	heading.add_theme_color_override("font_color", UITheme.BAD)
	box.add_child(heading)
	for index in mini(fallen.size(), 12):
		var entry: Dictionary = fallen[index]
		var line := UITheme.label(Memorial.line_for(entry), 14, UITheme.TEXT if index == 0 else UITheme.DIM)
		line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		line.tooltip_text = str(entry.get("recap", ""))
		line.mouse_filter = Control.MOUSE_FILTER_PASS
		box.add_child(line)
	if fallen.size() > 12:
		box.add_child(UITheme.label("and %d more before them" % (fallen.size() - 12), 13, UITheme.DIM))


## The world whose backups are listed, and a restore waiting to be confirmed.
var _backups_open := ""
var _armed_restore := ""


func _delete(id: String) -> void:
	if _armed_delete != id:
		_armed_delete = id
	else:
		_armed_delete = ""
		SaveGame.delete_slot(id)
	_fill_save_list()


## A step of the character creator: [id, title, hint].
const STEPS: Array[Array] = [["look", "Race & Look", "Who they are"], ["class", "Class", "Their calling"], ["trades", "Professions", "Their work"], ["world", "World", "Where they wake"]]
const TRADES := preload("res://scripts/progression/trades.gd")


func _new_page() -> Control:
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	# --- the steps, as one line: 1 Look > 2 Class > 3 World
	var steps := HBoxContainer.new()
	steps.alignment = BoxContainer.ALIGNMENT_CENTER
	steps.add_theme_constant_override("separation", 8)
	box.add_child(steps)
	for index in STEPS.size():
		var step: Array = STEPS[index]
		if index > 0:
			var arrow := UITheme.strong(">", 18, UITheme.DIM)
			arrow.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			steps.add_child(arrow)
		var button := UITheme.tab("%d  %s" % [index + 1, step[1]], _show_step.bind(step[0]), 170.0)
		button.custom_minimum_size.y = 34.0
		button.tooltip_text = step[2]
		steps.add_child(button)
		_step_buttons[step[0]] = button
	var body := HBoxContainer.new()
	body.add_theme_constant_override("separation", 10)
	box.add_child(body)
	var pages := HBoxContainer.new()
	body.add_child(pages)

	# --- step 1: race, the figure, and every part of the look
	var look := HBoxContainer.new()
	look.add_theme_constant_override("separation", 10)
	pages.add_child(look)
	_step_pages["look"] = look
	var races_panel := UITheme.inset_panel()
	look.add_child(races_panel)
	var races_box := VBoxContainer.new()
	races_box.add_theme_constant_override("separation", 6)
	races_panel.add_child(races_box)
	races_box.add_child(UITheme.ribbon_header("Choose a race"))
	var races_scroll := ScrollContainer.new()
	races_scroll.custom_minimum_size = Vector2(300.0, 214.0)
	races_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	races_box.add_child(races_scroll)
	var race_grid := GridContainer.new()
	race_grid.columns = 3
	race_grid.add_theme_constant_override("h_separation", 5)
	race_grid.add_theme_constant_override("v_separation", 5)
	races_scroll.add_child(race_grid)
	for race: String in Appearance.RACES:
		var button := Button.new()
		button.toggle_mode = true
		button.custom_minimum_size = Vector2(92.0, 92.0)
		var picture := TextureRect.new()
		picture.texture = AppearanceEditor.race_portrait(race)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		picture.mouse_filter = Control.MOUSE_FILTER_IGNORE
		picture.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 4)
		picture.offset_bottom = -20.0
		button.add_child(picture)
		var name_label := UITheme.label(Appearance.RACES[race]["name"], 14)
		name_label.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
		name_label.offset_top = -22.0
		name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		name_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
		button.add_child(name_label)
		button.pressed.connect(func() -> void:
			_editor.choose_race(race)
		)
		UITheme.sounds(button)
		race_grid.add_child(button)
		_race_buttons[race] = button
	_race_info = RichTextLabel.new()
	_race_info.bbcode_enabled = true
	_race_info.fit_content = true
	_race_info.scroll_active = false
	_race_info.custom_minimum_size = Vector2(300.0, 140.0)
	UITheme.font_size(_race_info, 14, "normal_font_size")
	_race_info.mouse_filter = Control.MOUSE_FILTER_IGNORE
	races_box.add_child(_race_info)
	# The figure: turn it, roll a new one, see it move.
	var figure_panel := UITheme.inset_panel()
	look.add_child(figure_panel)
	var middle := VBoxContainer.new()
	middle.add_theme_constant_override("separation", 6)
	figure_panel.add_child(middle)
	_figure = LookPreview.new()
	_figure.custom_minimum_size = Vector2(250.0, 250.0)
	middle.add_child(_figure)
	var turn_row := HBoxContainer.new()
	turn_row.alignment = BoxContainer.ALIGNMENT_CENTER
	turn_row.add_theme_constant_override("separation", 6)
	middle.add_child(turn_row)
	turn_row.add_child(UITheme.button("<", func() -> void: _figure.turn(), 40.0))
	var roll := UITheme.button("Randomise look", _randomise_look, 150.0)
	roll.tooltip_text = "New colours, hair and clothes. Keeps your race."
	turn_row.add_child(roll)
	turn_row.add_child(UITheme.button(">", func() -> void: _figure.turn(), 40.0))
	middle.add_child(UITheme.label("Preview", 14, UITheme.DIM))
	var poses := HBoxContainer.new()
	poses.add_theme_constant_override("separation", 2)
	middle.add_child(poses)
	for pose: String in ["idle", "walk", "attack", "hurt"]:
		var small := LookPreview.new()
		small.zoom = 1.5
		small.framed = false
		small.pose = pose
		small.custom_minimum_size = Vector2(61.0, 66.0)
		poses.add_child(small)
		_poses.append(small)
	var count := UITheme.label("%d choices" % Appearance.option_count(), 13, UITheme.DIM)
	count.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	middle.add_child(count)
	# Every part of the look.
	var look_panel := UITheme.inset_panel()
	look.add_child(look_panel)
	_editor = AppearanceEditor.new()
	_editor.allow_race = false
	_editor.width = 400.0
	_editor.changed.connect(_on_look_changed)
	look_panel.add_child(_editor)

	# --- step 2: the class
	var class_page := HBoxContainer.new()
	class_page.add_theme_constant_override("separation", 10)
	pages.add_child(class_page)
	_step_pages["class"] = class_page
	var class_panel := UITheme.inset_panel()
	class_page.add_child(class_panel)
	var class_box := VBoxContainer.new()
	class_box.add_theme_constant_override("separation", 6)
	class_panel.add_child(class_box)
	class_box.add_child(UITheme.ribbon_header("Choose a class"))
	var classes := GridContainer.new()
	classes.columns = 2
	classes.add_theme_constant_override("h_separation", 6)
	classes.add_theme_constant_override("v_separation", 6)
	class_box.add_child(classes)
	for id: String in HeroClasses.CHOICES:
		var data: Dictionary = HeroClasses.CLASSES[id]
		var button := Button.new()
		button.text = "  " + data["name"]
		button.icon = ItemDB.icon(data["icon"])
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.toggle_mode = true
		button.custom_minimum_size = Vector2(240.0, 52.0)
		UITheme.font_size(button, 16)
		button.add_theme_constant_override("icon_max_width", 30)
		button.pressed.connect(_choose_class.bind(id))
		UITheme.sounds(button)
		classes.add_child(button)
		_class_buttons[id] = button
	var class_detail := UITheme.inset_panel()
	class_page.add_child(class_detail)
	var detail_box := VBoxContainer.new()
	class_detail.add_child(detail_box)
	_class_figure = LookPreview.new()
	_class_figure.custom_minimum_size = Vector2(300.0, 186.0)
	_class_figure.zoom = 3.0
	_class_figure.framed = false
	_class_figure.pose = "attack"
	detail_box.add_child(_class_figure)
	_class_text = RichTextLabel.new()
	_class_text.bbcode_enabled = true
	_class_text.fit_content = true
	_class_text.scroll_active = false
	_class_text.custom_minimum_size = Vector2(320.0, 150.0)
	UITheme.font_size(_class_text, 15, "normal_font_size")
	_class_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	detail_box.add_child(_class_text)
	_class_skills = HBoxContainer.new()
	_class_skills.add_theme_constant_override("separation", 8)
	detail_box.add_child(_class_skills)

	# --- step 3: the professions
	var trade_page := HBoxContainer.new()
	trade_page.add_theme_constant_override("separation", 10)
	pages.add_child(trade_page)
	_step_pages["trades"] = trade_page
	for half: String in ["main", "side"]:
		var panel := UITheme.inset_panel()
		trade_page.add_child(panel)
		var column := VBoxContainer.new()
		column.add_theme_constant_override("separation", 4)
		panel.add_child(column)
		column.add_child(UITheme.ribbon_header("Main profession (to level %d)" % TRADES.MAIN_MAX if half == "main" else "Two side professions (to level %d)" % TRADES.SIDE_MAX))
		var grid := GridContainer.new()
		grid.columns = 2
		grid.add_theme_constant_override("h_separation", 4)
		grid.add_theme_constant_override("v_separation", 4)
		column.add_child(grid)
		for id: String in TRADES.LIST:
			var button := Button.new()
			button.text = "  " + str(TRADES.LIST[id]["name"])
			button.icon = TRADES.icon(id)
			button.alignment = HORIZONTAL_ALIGNMENT_LEFT
			button.toggle_mode = true
			button.custom_minimum_size = Vector2(150.0, 40.0)
			UITheme.font_size(button, 15)
			button.add_theme_constant_override("icon_max_width", 24)
			button.pressed.connect(_choose_trade.bind(id, half))
			UITheme.sounds(button)
			grid.add_child(button)
			(_trade_main_buttons if half == "main" else _trade_side_buttons)[id] = button
	var trade_detail := UITheme.inset_panel()
	trade_page.add_child(trade_detail)
	_trade_text = RichTextLabel.new()
	_trade_text.bbcode_enabled = true
	_trade_text.fit_content = true
	_trade_text.scroll_active = false
	_trade_text.custom_minimum_size = Vector2(250.0, 300.0)
	UITheme.font_size(_trade_text, 15, "normal_font_size")
	_trade_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	trade_detail.add_child(_trade_text)

	# --- step 4: the world: who you are and where, beside how hard
	var world_panel := HBoxContainer.new()
	world_panel.add_theme_constant_override("separation", 10)
	pages.add_child(world_panel)
	_step_pages["world"] = world_panel
	var left_panel := UITheme.section_panel()
	world_panel.add_child(left_panel)
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 8)
	left.custom_minimum_size = Vector2(440.0, 0.0)
	left_panel.add_child(left)
	left.add_child(UITheme.ribbon_header("Your name"))
	_hero_field = LineEdit.new()
	_hero_field.placeholder_text = HERO_NAMES.pick_random()
	_hero_field.max_length = 24
	_hero_field.custom_minimum_size = Vector2(440.0, 34.0)
	_hero_field.text_changed.connect(func(_text: String) -> void: _update_summary())
	left.add_child(_hero_field)
	left.add_child(UITheme.ribbon_header("The world"))
	_name_field = LineEdit.new()
	_name_field.placeholder_text = "World %d" % (SaveGame.list_slots().size() + 1)
	_name_field.text_changed.connect(func(_text: String) -> void: _update_summary())
	left.add_child(_field_row("Name", _name_field))
	_seed_field = LineEdit.new()
	_seed_field.placeholder_text = "Empty for a random world"
	_seed_field.text_changed.connect(func(_text: String) -> void: _update_summary())
	left.add_child(_field_row("Seed", _seed_field))
	left.add_child(UITheme.ribbon_header("Summary"))
	_summary = RichTextLabel.new()
	_summary.bbcode_enabled = true
	_summary.fit_content = true
	_summary.scroll_active = false
	_summary.custom_minimum_size = Vector2(440.0, 96.0)
	UITheme.font_size(_summary, 15, "normal_font_size")
	_summary.mouse_filter = Control.MOUSE_FILTER_IGNORE
	left.add_child(_summary)
	var right_panel := UITheme.section_panel()
	world_panel.add_child(right_panel)
	var right := VBoxContainer.new()
	right.add_theme_constant_override("separation", 8)
	right.custom_minimum_size = Vector2(440.0, 0.0)
	right_panel.add_child(right)
	right.add_child(UITheme.ribbon_header("Difficulty"))
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	right.add_child(row)
	for level in Difficulty.LEVELS:
		var button := Button.new()
		button.text = Difficulty.display_name(level)
		button.toggle_mode = true
		button.custom_minimum_size = Vector2(0.0, 36.0)
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		UITheme.font_size(button, 15)
		button.pressed.connect(_choose_difficulty.bind(level))
		UITheme.sounds(button)
		row.add_child(button)
		_difficulty_buttons[level] = button
	_difficulty_text = UITheme.label("", 14, UITheme.DIM)
	_difficulty_text.autowrap_mode = TextServer.AUTOWRAP_WORD
	_difficulty_text.custom_minimum_size = Vector2(440.0, 46.0)
	right.add_child(_difficulty_text)
	var hardcore_card := PanelContainer.new()
	hardcore_card.add_theme_stylebox_override("panel", UITheme.card("card", 8))
	right.add_child(hardcore_card)
	var hardcore_box := VBoxContainer.new()
	hardcore_box.add_theme_constant_override("separation", 2)
	hardcore_card.add_child(hardcore_box)
	_hardcore = CheckBox.new()
	_hardcore.text = "Hardcore"
	UITheme.font_size(_hardcore, 17)
	hardcore_box.add_child(_hardcore)
	hardcore_box.add_child(UITheme.paragraph("One life, always Insane. When you die, this world is deleted for good.", 400.0, 15, Color("e8a070")))
	_hardcore.toggled.connect(func(on: bool) -> void:
		for level in _difficulty_buttons:
			_difficulty_buttons[level].disabled = on
		_choose_difficulty("insane" if on else "normal")
	)

	# --- along the bottom
	var buttons := HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_CENTER
	buttons.add_theme_constant_override("separation", 12)
	box.add_child(buttons)
	_back_button = UITheme.button("<  Back", _step_back, 140.0)
	_back_button.flat = true
	buttons.add_child(_back_button)
	var roll_all := UITheme.button("Randomise all", _randomise_all, 170.0)
	roll_all.tooltip_text = "A new race, look and class at once."
	buttons.add_child(roll_all)
	_undo_button = UITheme.button("Undo", _undo, 100.0)
	_undo_button.tooltip_text = "Back to how it was before the last Randomise."
	_undo_button.disabled = true
	buttons.add_child(_undo_button)
	_next_button = UITheme.primary_button("Next  >", _step_next, 240.0)
	buttons.add_child(_next_button)
	_choose_difficulty("normal")
	_choose_class("warrior")
	_choose_trade("", "")
	_on_look_changed(_appearance)
	_show_step("look")
	return _framed(box, "New Character")


## A field with its name before it, on one line.
func _field_row(words: String, field: LineEdit) -> HBoxContainer:
	var line := HBoxContainer.new()
	line.add_theme_constant_override("separation", 10)
	var label := UITheme.label(words, 15, UITheme.DIM)
	label.custom_minimum_size.x = 50.0
	label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	line.add_child(label)
	field.custom_minimum_size = Vector2(0.0, 34.0)
	field.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	line.add_child(field)
	return line


## The creator's steps.
var _step := "look"
var _step_buttons: Dictionary[String, Button] = {}
var _step_pages: Dictionary[String, Control] = {}
var _race_buttons: Dictionary[String, Button] = {}
var _race_info: RichTextLabel
var _poses: Array[LookPreview] = []
var _class_figure: LookPreview
var _summary: RichTextLabel
var _back_button: Button
var _next_button: Button
var _undo_button: Button
var _class_skills: HBoxContainer
## What Undo puts back: [appearance, class] before each Randomise.
var _history: Array = []


func _show_step(step: String) -> void:
	_step = step
	for id in _step_pages:
		_step_pages[id].visible = id == step
		_step_buttons[id].set_pressed_no_signal(id == step)
	_next_button.text = ("Create Character  >" if _for_server != "" else "Create World  >") if step == "world" else "Next  >"
	_back_button.text = ("<  Servers" if _for_server != "" else "<  Worlds") if step == "look" else "<  Back"
	if step == "world":
		_update_summary()


func _step_next() -> void:
	var index := STEPS.map(func(s: Array) -> String: return s[0]).find(_step)
	if index >= STEPS.size() - 1:
		_create()
	else:
		_show_step(STEPS[index + 1][0])


func _step_back() -> void:
	var index := STEPS.map(func(s: Array) -> String: return s[0]).find(_step)
	if index <= 0:
		var back_to := _for_server if _for_server != "" else "load"
		_for_server = ""
		show_page(back_to)
	else:
		_show_step(STEPS[index - 1][0])


## New colours, hair and clothes; the race stays.
func _randomise_look() -> void:
	_remember()
	var race: String = Appearance.resolved(_appearance)["race"]
	var look := Appearance.random()
	for attempt in 40:
		if Appearance.resolved(look)["race"] == race:
			break
		look = Appearance.random()
	if Appearance.resolved(look)["race"] != race:
		look["race"] = race
	_set_look(look)


## A new race, look and class.
func _randomise_all() -> void:
	_remember()
	_set_look(Appearance.random())
	_choose_class(HeroClasses.CHOICES.pick_random())
	var ids: Array = TRADES.LIST.keys()
	ids.shuffle()
	_trade_main = ids[0]
	_trade_sides.assign([ids[1], ids[2]])
	_choose_trade("", "")


## Picks a main or side profession (a side one replaces the older of the
## two); "" just shows the choice as it stands.
func _choose_trade(id: String, half: String) -> void:
	if half == "main" and id != "":
		_trade_main = id
		_trade_sides.erase(id)
	elif half == "side" and id != "" and id != _trade_main and not id in _trade_sides:
		_trade_sides.append(id)
		if _trade_sides.size() > TRADES.SIDES:
			_trade_sides.pop_front()
	var spare: Array = TRADES.LIST.keys().filter(func(other: String) -> bool: return other != _trade_main and not other in _trade_sides)
	while _trade_sides.size() < TRADES.SIDES:
		_trade_sides.append(spare.pop_front())
	for other: String in _trade_main_buttons:
		_trade_main_buttons[other].set_pressed_no_signal(other == _trade_main)
		_trade_side_buttons[other].set_pressed_no_signal(other in _trade_sides)
		_trade_side_buttons[other].disabled = other == _trade_main
	if _trade_text == null:
		return
	var shown := id if id != "" else _trade_main
	var data: Dictionary = TRADES.LIST[shown]
	var gold := UITheme.GOLD.to_html(false)
	var dim := UITheme.DIM.to_html(false)
	var lines: PackedStringArray = ["[font_size=20][color=#%s]%s[/color][/font_size]" % [gold, data["name"]], str(data["text"]), ""]
	var earns: String = "by %s" % ", ".join((data.get("skills", []) as Array).map(func(s: String) -> String: return Professions.NAMES.get(s, s).to_lower())) if data.has("skills") else \
		{"monsters": "by putting monsters down", "beasts": "by hunting wild beasts", "trade": "by buying and selling", "harvest": "by bringing in harvests"}[data["earns"]]
	lines.append("[color=#%s]Levels up %s.[/color]" % [dim, earns])
	lines.append("")
	lines.append("[color=#%s]Main:[/color] %s  [color=#%s]Side:[/color] %s, %s" % [dim, TRADES.LIST[_trade_main]["name"], dim,
		TRADES.LIST[_trade_sides[0]]["name"], TRADES.LIST[_trade_sides[1]]["name"]])
	_trade_text.text = "\n".join(lines)


func _remember() -> void:
	_history.append([_appearance.duplicate(), _class])
	if _history.size() > 20:
		_history.pop_front()
	_undo_button.disabled = false


func _undo() -> void:
	if _history.is_empty():
		return
	var last: Array = _history.pop_back()
	_set_look(last[0])
	_choose_class(last[1])
	_undo_button.disabled = _history.is_empty()


func _set_look(look: Dictionary) -> void:
	_appearance = look
	_editor.set_appearance(_appearance)
	_on_look_changed(_appearance)


## The look changed: the figures, the race buttons, the race's words.
func _on_look_changed(look: Dictionary) -> void:
	_appearance = look.duplicate()
	_figure.show_look(_appearance)
	_class_figure.show_look(_appearance)
	for small in _poses:
		small.show_look(_appearance)
		small.play(small.pose)
	var race: String = Appearance.resolved(_appearance)["race"]
	for id in _race_buttons:
		_race_buttons[id].set_pressed_no_signal(id == race)
	_race_info.text = AppearanceEditor.race_text(race)


func _update_summary() -> void:
	if _summary == null or _hardcore == null:
		return
	var worn := Appearance.resolved(_appearance)
	var dim := UITheme.DIM.to_html(false)
	var gold := UITheme.GOLD.to_html(false)
	var world_name := _name_field.text.strip_edges() if _name_field.text.strip_edges() != "" else _name_field.placeholder_text
	var seed_words := _seed_field.text.strip_edges() if _seed_field.text.strip_edges() != "" else "random"
	var lines: PackedStringArray = []
	lines.append("[color=#%s]Name[/color]  [color=#%s]%s[/color]" % [dim, gold, _hero_name()])
	lines.append("[color=#%s]Race[/color]  [color=#%s]%s[/color]  [color=#%s](for life)[/color]" % [dim, gold, Appearance.RACES[worn["race"]]["name"], dim])
	lines.append("[color=#%s]Class[/color]  [color=#%s]%s[/color]  [color=#%s](for life; its first ability is yours from the start)[/color]" % [dim, gold, HeroClasses.CLASSES[_class]["name"], dim])
	lines.append("[color=#%s]Professions[/color]  [color=#%s]%s[/color]  [color=#%s](main)  ·  %s, %s (side)[/color]" % [dim, gold, TRADES.LIST[_trade_main]["name"], dim,
		TRADES.LIST[_trade_sides[0]]["name"], TRADES.LIST[_trade_sides[1]]["name"]])
	lines.append("[color=#%s]World[/color]  [color=#%s]%s[/color]  [color=#%s]·  seed %s  ·[/color]  [color=#%s]%s[/color]" % [dim, gold, world_name, dim, seed_words,
		UITheme.BAD.to_html(false) if _hardcore.button_pressed else gold, "Hardcore (Insane)" if _hardcore.button_pressed else Difficulty.display_name(_difficulty)])
	_summary.text = "\n".join(lines)


func _choose_difficulty(level: String) -> void:
	_difficulty = level
	for other in _difficulty_buttons:
		_difficulty_buttons[other].set_pressed_no_signal(other == level)
	var data: Dictionary = Difficulty.DATA[level]
	_difficulty_text.text = "%s\nMonster damage x%s, health x%s  ·  XP x%s, loot x%s  ·  dying costs %d%%" % [data["text"], str(data["damage"]), str(data["health"]), str(data["xp"]), str(data["loot"]), roundi(float(data["death_loss"]) * 100.0)]
	if _hardcore and _hardcore.button_pressed:
		_difficulty_text.text = "One life: when you die the world is deleted.\n" + _difficulty_text.text
	_update_summary()


func _choose_class(id: String) -> void:
	_class = id
	if _class_figure:
		_class_figure.play("attack" if id != "adventurer" else "idle")
	for other in _class_buttons:
		_class_buttons[other].set_pressed_no_signal(other == id)
	var data: Dictionary = HeroClasses.CLASSES[id]
	var lines: PackedStringArray = []
	if id == "adventurer":
		lines.append("[color=#%s]Decide later[/color]" % UITheme.HEADING.to_html(false))
		lines.append("[color=#%s]Start as an Adventurer with no class bonuses. At level %d the Class screen lets you choose one for good, once you know how you like to fight.[/color]" % [UITheme.TEXT.to_html(false), HeroClasses.CHOICE_LEVEL])
	else:
		lines.append("[color=#%s]%s[/color]  [color=#%s]·  for life[/color]" % [UITheme.HEADING.to_html(false), data["name"], UITheme.DIM.to_html(false)])
		lines.append("[color=#%s]%s[/color]" % [UITheme.TEXT.to_html(false), data["text"]])
		for stat: String in data["mods"]:
			for kind: String in data["mods"][stat]:
				lines.append("[color=#%s]%s[/color]" % [UITheme.GOOD.to_html(false), ItemDB.describe_modifier({"stat": stat, "kind": kind, "value": data["mods"][stat][kind]})])
		var weapons: PackedStringArray = []
		for weapon: String in data["weapons"]:
			weapons.append(weapon.capitalize())
		var penalty := HeroClasses.off_class_penalty("normal")
		lines.append("[color=#%s]Trains with %s (+%d%% damage). Any other weapon: %d%% damage, %d%% slower (on Normal).[/color]" % [UITheme.DIM.to_html(false), ", ".join(weapons).to_lower(),
			roundi(HeroClasses.WEAPON_BONUS * 100.0), roundi(float(penalty[0]) * 100.0), roundi(float(penalty[1]) * 100.0)])
		var kit: PackedStringArray = []
		for entry: Array in data.get("kit", []):
			if ItemDB.ITEMS.has(entry[0]):
				kit.append(("%s x%d" % [ItemDB.ITEMS[entry[0]]["name"], int(entry[1])]) if int(entry[1]) > 1 else str(ItemDB.ITEMS[entry[0]]["name"]))
		lines.append("[color=#%s]Starts with: %s.[/color]" % [UITheme.INFO.to_html(false), ", ".join(kit)])
		lines.append("[color=#%s]Class abilities, opening as the class levels up:[/color]" % UITheme.DIM.to_html(false))
	_class_text.text = "\n".join(lines)
	if _class_skills:
		for child in _class_skills.get_children():
			child.queue_free()
		if id != "adventurer" and HeroClasses.TREES.has(id):
			for entry: Array in HeroClasses.TREES[id]["abilities"]:
				var cell := VBoxContainer.new()
				cell.add_theme_constant_override("separation", 0)
				cell.custom_minimum_size.x = 74.0
				var picture := TextureRect.new()
				picture.texture = AbilityDB.icon(entry[0])
				picture.custom_minimum_size = Vector2(32, 32)
				picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
				picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
				picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
				picture.tooltip_text = AbilityDB.ABILITIES[entry[0]]["text"]
				cell.add_child(picture)
				var name_label := UITheme.label(AbilityDB.ABILITIES[entry[0]]["name"], 14, UITheme.INFO)
				name_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
				name_label.autowrap_mode = TextServer.AUTOWRAP_WORD
				name_label.custom_minimum_size.x = 74.0
				cell.add_child(name_label)
				_class_skills.add_child(cell)
	_update_summary()


## A character made to play on servers rather than a world to play in:
## the same creator, and back to `page` (with it chosen) when it is made.
var _for_server := ""


func create_for_server(page: String) -> void:
	_for_server = page
	show_page("new")
	_show_step("look")


## Names offered when none is typed.
const HERO_NAMES: Array[String] = ["Ashwin", "Brenna", "Corvin", "Della", "Edric", "Fenna", "Garrick", "Hesper", "Ivo", "Jessa",
	"Kael", "Lirien", "Maddoc", "Nessa", "Orin", "Perrin", "Quill", "Rowan", "Sable", "Tamsin", "Ulric", "Vesna", "Wren", "Yara"]


func _hero_name() -> String:
	if _hero_field == null:
		return ""
	var typed := _hero_field.text.strip_edges()
	return typed if typed != "" else _hero_field.placeholder_text


func _create() -> void:
	var world_name := _name_field.text.strip_edges()
	if world_name == "":
		world_name = _name_field.placeholder_text
	if _for_server != "":
		SaveGame.create_slot(world_name, _difficulty, 0, _appearance, _class, false)
		SaveGame.set_meta_value("server_character", true)
		SaveGame.set_meta_value("hero_name", _hero_name())
		SaveGame.set_meta_value("trades", {"main": _trade_main, "sides": _trade_sides.duplicate()})
		var back_to := _for_server
		_for_server = ""
		# Shown again, the page fills its list and picks the newest (the
		# last slot used).
		show_page(back_to)
		return
	var seed_text := _seed_field.text.strip_edges()
	var world_seed := 0
	if seed_text != "":
		world_seed = int(seed_text) if seed_text.is_valid_int() else hash(seed_text)
	var id := SaveGame.create_slot(world_name, _difficulty, world_seed, _appearance, _class, _hardcore.button_pressed)
	SaveGame.set_meta_value("trades", {"main": _trade_main, "sides": _trade_sides.duplicate()})
	SaveGame.set_meta_value("hero_name", _hero_name())
	_play(id)


func _play(id: String) -> void:
	if Net.online() or Net.mode == "joining":
		Net.leave("")
	SaveGame.use_slot(id)
	LOADING.go(get_tree(), GAME)
