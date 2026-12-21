class_name MapMenu
extends GameMenu
## The world map. A heading row names the land you stand in and the zoom;
## the map itself (drag to move, scroll to zoom, click a marker to see what
## it is, right-click to set a waypoint, type in the search box to find the
## nearest place of a kind or name) has a compass and fog over what is
## unexplored; beside it, a legend whose groups can be hidden, and the
## chosen marker or spot with its distance and direction. Only places the
## player has seen are shown.

## Screen pixels per map cell at each zoom step.
const ZOOMS: Array[float] = [1.0, 2.0, 3.0, 5.0, 8.0, 12.0]
const ICONS := {
	"village": [Color("f0cf6a"), "Village"], "ruin": [Color("c8c4b8"), "Ruin"], "shrine": [Color("c08cff"), "Shrine"],
	"cave": [Color("8a8794"), "Cave"], "lair": [Color("e05a5a"), "Lair"], "portal": [Color("9a6cf0"), "Void portal"],
	"camp": [Color("c0a080"), "Abandoned camp"], "waystone": [Color("8fe0ff"), "Waystone"], "obelisk": [Color("c8c4d0"), "Obelisk"],
	"merchant": [Color("ffd060"), "Wandering merchant"], "shipwreck": [Color("a08060"), "Shipwreck"], "treasure": [Color("ff4030"), "Buried treasure"],
	"boss": [Color("ff4d4d"), "World boss"], "altar": [Color("c08cff"), "Altar of Magic"], "sky_shrine": [Color("a8d8ff"), "Sky Shrine"], "heart_chamber": [Color("ff4060"), "The Heart Chamber"], "dungeon": [Color("b0a0d0"), "Crypt"], "bounty": [Color("ff8a3a"), "Bounty target"],
	"temple": [Color("ffe8a0"), "The Sanctuary"], "home": [Color("8fd66a"), "Home"], "checkpoint": [Color("ffb060"), "Resting place"],
	"watchtower": [Color("b0acb8"), "Ruined watchtower"], "graveyard": [Color("a0a8b8"), "Graveyard"], "henge": [Color("9ad0c0"), "Standing stones"],
	"farmstead": [Color("d8b070"), "Abandoned farmstead"], "library": [Color("c8a070"), "Ruined library"],
	"dojo": [Color("e8a060"), "Dojo"], "orphanage": [Color("f4f0e8"), "Saint Lull's House"], "bunker": [Color("a08060"), "A grassy hatch"],
	"promise_stone": [Color("f0e0b0"), "Promise Stone"], "hidden_shrine": [Color("f2c14e"), "Hidden shrine"],
	"gate": [Color("b07af0"), "Gate"], "goblin": [Color("8ad06a"), "Goblin camp"], "hermit": [Color("c8b080"), "Hermit's hut"],
	"castle": [Color("c8c4d0"), "Castle"], "quest": [Color("ffd060"), "Errand"], "building": [Color("8fd66a"), "Your building"],
	"battlefield": [Color("c8c4b8"), "Old battlefield"], "hunters_lodge": [Color("c89a6a"), "Hunter's lodge"], "witch_hut": [Color("8ad06a"), "Witch's hut"],
	"old_mine": [Color("b4b0bd"), "Old mine"], "landmark": [Color("f0c040"), "Landmark"],
	"heartroot": [Color("e0555a"), "Heartroot"], "oath": [Color("f0c040"), "Oath stone"], "caravan": [Color("d8b070"), "Caravan"],
}

## A marker kind's name, for any kind (unknown ones are named from their id).
static func marker_name(kind: String) -> String:
	return str(ICONS[kind][1]) if ICONS.has(kind) else kind.capitalize()


## Marker kinds by group, for the legend and its filters.
const GROUPS := [
	["places", "Settlements", ["village", "castle", "temple", "home", "building", "farmstead", "hermit"]],
	["travel", "Travel", ["waystone", "portal", "checkpoint", "caravan"]],
	["quests", "Quests", ["quest", "bounty"]],
	["danger", "Danger", ["lair", "boss", "gate", "goblin", "dungeon", "graveyard", "battlefield"]],
	["treasure", "Treasure and trade", ["treasure", "shipwreck", "merchant", "altar"]],
	["sights", "Ruins and sights", ["ruin", "shrine", "cave", "camp", "obelisk", "watchtower", "henge", "library", "dojo", "sky_shrine", "heart_chamber", "orphanage", "bunker", "promise_stone", "hunters_lodge", "witch_hut", "old_mine", "landmark", "heartroot", "oath", "hidden_shrine"]],
	["life", "Creatures and people", ["monster", "animal", "npc", "pet"]],
]
## The smallest the map's view gets; it grows to fill the window.
const VIEW := Vector2(420.0, 260.0)
const SIDE := 290.0

## Legend groups the player has hidden.
static var hidden_groups: Dictionary = {}
## The player's waypoint in world pixels, or null.
static var waypoint: Variant = null
## The player's own pins: [{"tile": [x, y], "name", "style", "tracked", "note"}].
static var pins: Array = []
## Where the player last fell (world pixels), or null once they have been back.
static var last_death: Variant = null
## Pin looks: [name, colour].
const PIN_STYLES := [["Star", Color("f4d27a")], ["Danger", Color("e0524a")], ["Home", Color("6aa8f0")], ["Loot", Color("7ad07a")],
	["Quest", Color("c08ae8")], ["Note", Color("e8e4dc")]]


## The pin on a tile, as an index into `pins`, or -1.
static func pin_at(tile: Vector2i) -> int:
	for index in pins.size():
		var spot: Array = pins[index]["tile"]
		if Vector2i(int(spot[0]), int(spot[1])) == tile:
			return index
	return -1


## The pin chosen to show an arrow at the screen's edge, or -1.
static func tracked_pin() -> int:
	for index in pins.size():
		if pins[index].get("tracked", false):
			return index
	return -1

var _view: Control
var _ground: TextureRect
var _hover: Label
var _minimap: CheckBox
var _region: Label
var _zoom_label: Label
var _pick_name: Label
var _pick_text: Label
var _pick_distance: Label
var _copy_coords: Button
var _pin_previous: Button
var _pin_next: Button
var _pin_position: Label
var _waypoint_button: Button
var _pin_name: LineEdit
## A pin's note ("iron here", "troll den"): shown when it is picked and by
## its arrow at the screen's edge.
var _pin_note: LineEdit
var _pin_button: Button
var _share_pin_button: Button
var _party_pin_button: Button
var _track_button: Button
var _travel_button: Button
var _pin_style := 0
var _style_buttons: Array[Button] = []
## What was clicked: {"tile": Vector2i, "name": String, "kind": String}.
var _picked: Dictionary = {}
var _press_at := Vector2.ZERO
var _moved := false
var _world: World
var _exploration: Exploration
## The map cell at the middle of the view.
var _center := Vector2.ZERO
## Kept between openings: the map opens at the zoom you left it.
static var _zoom_index := 2
var _dragging := false
## The part of the map last drawn into the ground texture.
var _drawn_origin := Vector2i.ZERO
var _drawn_cells := Vector2i.ZERO
var _drawn_sub := 0
var _image: Image
var _texture: ImageTexture
var _dirty := true
var _icons: Array = []
var _colors: Dictionary = {}
var _water: Dictionary = {}
var _rendered_revision := -1
var _rendering := false
var _render_request := 0
var _discovered_places: Array = []
## A place another screen asked to see: [tile, name], drawn ringed.
var _marker: Array = []
var _head: HBoxContainer

## The search box: type a kind of place ("cave", "shrine") or a name, press
## Enter for the nearest one you have found, Enter again for the next.
var _search: LineEdit
var _search_request := 0
var _search_query := ""
## [tile, name, kind] for each match, nearest first.
var _search_hits: Array = []
var _search_index := -1
## How far the search looks, in map cells each way.
const SEARCH_REACH := 600

## Waiting for the map's next opening: [world position, name], or empty.
static var _focus: Array = []


## Asks the map to open on a place, marked with its name (the Magic screen
## uses this for the Altar of Magic).
static func focus_on(world_position: Vector2, place: String) -> void:
	_focus = [world_position, place]


func _build() -> void:
	# The waypoint, pins and the legend's filters belong to this world.
	waypoint = null
	pins = []
	last_death = null
	hidden_groups = {}
	Events.player_died.connect(func(_xp: int) -> void:
		if not player.indoors:
			last_death = player.global_position
	)
	SaveGame.register("map", self)
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 12)
	content.add_child(head)
	_head = head
	title = "Map"
	head.add_child(UITheme.icon(12, 26.0))
	_region = UITheme.label("", 16, UITheme.TEXT)
	_region.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_region.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(_region)
	var pin_nav := HBoxContainer.new()
	head.add_child(pin_nav)
	_pin_previous = _small_button("‹", _cycle_pin.bind(-1))
	_pin_previous.tooltip_text = "Previous pin"
	pin_nav.add_child(_pin_previous)
	_pin_position = UITheme.label("", 14, UITheme.DIM)
	_pin_position.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	pin_nav.add_child(_pin_position)
	_pin_next = _small_button("›", _cycle_pin.bind(1))
	_pin_next.tooltip_text = "Next pin"
	pin_nav.add_child(_pin_next)
	head.add_child(_small_button("-", func() -> void: _zoom_by(-1)))
	_zoom_label = UITheme.strong("", 15, UITheme.TEXT)
	_zoom_label.custom_minimum_size.x = 84.0
	_zoom_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_zoom_label.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(_zoom_label)
	head.add_child(_small_button("+", func() -> void: _zoom_by(1)))
	_search = LineEdit.new()
	_search.placeholder_text = "Find: cave, shrine..."
	_search.max_length = 32
	_search.custom_minimum_size = Vector2(190, 34)
	_search.tooltip_text = "Type a kind of place or a name and press Enter for the nearest one you have found. Enter again for the next. (Ctrl+F)"
	UITheme.font_size(_search, 15)
	# Enter again steps to the next match, so the box keeps the focus.
	_search.keep_editing_on_text_submit = true
	_search.text_submitted.connect(_run_search)
	_search.text_changed.connect(func(_text: String) -> void: _search_query = "")
	head.add_child(_search)
	var find_me := UITheme.button("Find me", _find_me, 110.0)
	find_me.tooltip_text = "Center the map on you (Home)"
	head.add_child(find_me)
	_minimap = CheckBox.new()
	_minimap.text = "Minimap"
	_minimap.toggled.connect(func(on: bool) -> void: GameSettings.set_value("show_minimap", on))
	head.add_child(_minimap)

	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	content.add_child(row)
	var left := VBoxContainer.new()
	left.add_theme_constant_override("separation", 4)
	row.add_child(left)
	_view = Control.new()
	_view.custom_minimum_size = VIEW
	_view.clip_contents = true
	_view.mouse_filter = Control.MOUSE_FILTER_STOP
	_view.gui_input.connect(_on_view_input)
	_view.draw.connect(_draw_view)
	# The land itself, in crisp pixels like the rest of the game; drawn
	# behind the view's marks.
	_ground = TextureRect.new()
	_ground.show_behind_parent = true
	_ground.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_ground.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_ground.stretch_mode = TextureRect.STRETCH_SCALE
	_ground.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_view.add_child(_ground)
	left.add_child(_view)
	_hover = UITheme.label("", 15)
	_hover.custom_minimum_size.x = VIEW.x
	_hover.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_hover.clip_text = true
	left.add_child(_hover)

	var side := UITheme.section_panel()
	side.custom_minimum_size.x = SIDE
	row.add_child(side)
	# The legend and the rest scroll when the window is short, so the map
	# itself can have all the room there is.
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size = Vector2(SIDE - 24.0, 120.0)
	side.add_child(scroll)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 5)
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(box)
	box.add_child(UITheme.ribbon_header("Legend"))
	for group: Array in GROUPS:
		var line := HBoxContainer.new()
		line.add_theme_constant_override("separation", 4)
		box.add_child(line)
		var check := CheckBox.new()
		check.text = group[1]
		check.button_pressed = not hidden_groups.has(group[0])
		check.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		check.tooltip_text = "Show or hide: " + ", ".join((group[2] as Array).map(func(kind: String) -> String: return str(ICONS[kind][1]) if ICONS.has(kind) else kind.capitalize()))
		check.toggled.connect(func(on: bool) -> void:
			if on:
				hidden_groups.erase(group[0])
			else:
				hidden_groups[group[0]] = true
			SaveGame.request_save()
			_view.queue_redraw()
		)
		line.add_child(check)
		var icons := Control.new()
		icons.custom_minimum_size = Vector2(76, 24)
		icons.mouse_filter = Control.MOUSE_FILTER_IGNORE
		icons.draw.connect(func() -> void:
			for index in mini(4, group[2].size()):
				MapIcons.draw(icons, Vector2(10 + index * 19, 12), group[2][index], 17.0)
		)
		line.add_child(icons)
	var fog := HBoxContainer.new()
	fog.add_theme_constant_override("separation", 8)
	box.add_child(fog)
	var swatch := ColorRect.new()
	swatch.color = Color(0.08, 0.085, 0.1)
	swatch.custom_minimum_size = Vector2(22, 16)
	swatch.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	fog.add_child(swatch)
	fog.add_child(UITheme.label("Unexplored: walk there to reveal it", 14, UITheme.DIM))
	box.add_child(UITheme.ribbon_header("Selected"))
	_pick_name = UITheme.strong("", 17, UITheme.GOLD)
	_pick_name.autowrap_mode = TextServer.AUTOWRAP_WORD
	_pick_name.custom_minimum_size.x = SIDE - 24.0
	box.add_child(_pick_name)
	_pick_text = UITheme.paragraph("", SIDE - 24.0, 14, UITheme.DIM)
	box.add_child(_pick_text)
	var location := HBoxContainer.new()
	box.add_child(location)
	_pick_distance = UITheme.label("", 15, UITheme.TEXT)
	_pick_distance.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_pick_distance.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_pick_distance.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	location.add_child(_pick_distance)
	_copy_coords = UITheme.button("Copy coords", _copy_selection, 102.0)
	_copy_coords.tooltip_text = "Copy selected coordinates (x, y)"
	location.add_child(_copy_coords)
	var fill := Control.new()
	fill.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_child(fill)
	# Travel straight to a woken waystone picked on the map.
	_travel_button = UITheme.primary_button("Travel here", _travel, SIDE - 24.0)
	_travel_button.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	_travel_button.visible = false
	box.add_child(_travel_button)
	# Your own pins: a name, a look, and whether it gets an arrow.
	_pin_name = LineEdit.new()
	_pin_name.placeholder_text = "Name a pin..."
	_pin_name.max_length = 28
	_pin_name.custom_minimum_size = Vector2(SIDE - 24.0, 30)
	UITheme.font_size(_pin_name, 15)
	_pin_name.add_theme_color_override("font_uneditable_color", UITheme.DIM)
	box.add_child(_pin_name)
	_pin_note = LineEdit.new()
	_pin_note.placeholder_text = "A note (iron here, troll den...)"
	_pin_note.max_length = 60
	_pin_note.custom_minimum_size = Vector2(SIDE - 24.0, 30)
	UITheme.font_size(_pin_note, 14)
	# Writing in it changes the picked pin's note at once.
	_pin_note.text_changed.connect(func(text: String) -> void:
		var at := pin_at(_picked.get("tile", Vector2i(1 << 30, 0))) if not _picked.is_empty() else -1
		if at >= 0:
			pins[at]["note"] = text.strip_edges()
			SaveGame.request_save()
	)
	box.add_child(_pin_note)
	var styles := HBoxContainer.new()
	styles.add_theme_constant_override("separation", 4)
	box.add_child(styles)
	for index in PIN_STYLES.size():
		var choice := Button.new()
		choice.custom_minimum_size = Vector2(38, 26)
		choice.toggle_mode = true
		choice.tooltip_text = PIN_STYLES[index][0]
		choice.pressed.connect(func() -> void:
			_pin_style = index
			var at := pin_at(_picked.get("tile", Vector2i(1 << 30, 0))) if not _picked.is_empty() else -1
			if at >= 0:
				pins[at]["style"] = index
				SaveGame.request_save()
			_show_picked()
			_view.queue_redraw()
		)
		var pin_look := Control.new()
		pin_look.mouse_filter = Control.MOUSE_FILTER_IGNORE
		pin_look.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		pin_look.draw.connect(func() -> void: _draw_pin_shape(pin_look, pin_look.size / 2.0 + Vector2(0, 4), index, 0.8))
		choice.add_child(pin_look)
		styles.add_child(choice)
		_style_buttons.append(choice)
	var pin_row := HBoxContainer.new()
	pin_row.add_theme_constant_override("separation", 6)
	box.add_child(pin_row)
	_pin_button = UITheme.button("Pin here", _toggle_pin, 130.0)
	pin_row.add_child(_pin_button)
	_track_button = UITheme.button("Show arrow", _toggle_track, 130.0)
	pin_row.add_child(_track_button)
	var party_row := HBoxContainer.new()
	box.add_child(party_row)
	_share_pin_button = UITheme.button("Share with party", _share_party_pin, 130.0)
	_party_pin_button = UITheme.button("Party pins", _focus_party_pin, 110.0)
	party_row.add_child(_share_pin_button)
	party_row.add_child(_party_pin_button)
	_waypoint_button = UITheme.primary_button("Set waypoint", _toggle_waypoint, SIDE - 24.0)
	box.add_child(_waypoint_button)
	box.add_child(UITheme.label("Click: select   Right-click: waypoint", 14, UITheme.DIM))
	box.add_child(UITheme.label("Drag: move   Scroll: zoom", 14, UITheme.DIM))


## Grows the map's view to fill the window: everything but the legend
## column, the heading row and the frame round it.
func _fill_window() -> void:
	# The room the menus have (the holder fills it), less the margin the
	# menu manager keeps clear for its top bar and hint: the map takes all
	# of it, and its view takes all the map but the heading and legend.
	var holder := get_parent() as Control
	var window := holder.size if holder != null and holder.size.x > 0.0 else get_viewport().get_visible_rect().size
	var whole := (window - Vector2(32.0, 84.0)).floor()
	var frame := get_theme_stylebox("panel")
	var pad := Vector2(frame.get_margin(SIDE_LEFT) + frame.get_margin(SIDE_RIGHT), frame.get_margin(SIDE_TOP) + frame.get_margin(SIDE_BOTTOM)) if frame else Vector2(40, 40)
	var head_h := maxf(_head.get_combined_minimum_size().y, 36.0) if _head else 44.0
	var hover_h := maxf(_hover.get_combined_minimum_size().y, 20.0)
	var room := whole - pad - Vector2(SIDE + 18.0, head_h + 14.0 + hover_h + 4.0)
	var map_size := Vector2(maxf(room.x, VIEW.x), maxf(room.y, VIEW.y)).floor()
	custom_minimum_size = whole
	if _view.custom_minimum_size != map_size:
		_view.custom_minimum_size = map_size
		_hover.custom_minimum_size.x = map_size.x
		_dirty = true


func _notification(what: int) -> void:
	# The window changed size while the map is open: fill it again.
	if what == NOTIFICATION_VISIBILITY_CHANGED or what == NOTIFICATION_RESIZED:
		if is_visible_in_tree() and _view != null:
			_fill_window.call_deferred()
		elif what == NOTIFICATION_VISIBILITY_CHANGED and _rendering:
			_render_request += 1
			_rendering = false
			_dirty = true


func refresh() -> void:
	if Clans.current and not Clans.current.changed.is_connected(_party_pins_changed):
		Clans.current.changed.connect(_party_pins_changed)
	_fill_window()
	if _world == null:
		_world = player.get_parent().get_node("World")
		_exploration = player.get_parent().get_node("Exploration")
	_minimap.set_pressed_no_signal(GameSettings.show_minimap)
	_center_on_player()
	_marker = []
	_picked = {}
	_search_query = ""
	if not _focus.is_empty():
		var tile := _world.world_to_cell(_focus[0])
		_marker = [tile, _focus[1]]
		_center = Vector2(tile) / Exploration.CELL
		_picked = {"tile": tile, "name": _focus[1], "kind": ""}
		_focus = []
	elif waypoint != null:
		_picked = {"tile": _world.world_to_cell(waypoint), "name": "Your waypoint", "kind": ""}
	var here := _player_tile()
	_region.text = "%s  ·  area levels %s  ·  you are at %d, %d" % [TerrainTiles.display_name(_world.generator.tile_type_at(here)), WorldGenerator.range_text(_world.generator.enemy_range_at(here)), here.x, here.y]
	_fill_pin_fields()
	_show_picked()
	_view.queue_redraw()


func _player_tile() -> Vector2i:
	return _world.world_to_cell(player.global_position if not player.indoors else player.get_parent().get_node("Instances").return_position())


func _zoom_by(step: int) -> void:
	_zoom_index = clampi(_zoom_index + step, 0, ZOOMS.size() - 1)
	_dirty = true
	_view.queue_redraw()


static func _small_button(text: String, action: Callable) -> Button:
	var button := UITheme.button(text, action, 34.0)
	button.custom_minimum_size = Vector2(34, 34)
	return button


## Fills the Selected part of the side panel.
func _show_picked() -> void:
	_zoom_label.text = "Zoom %d / %d" % [_zoom_index + 1, ZOOMS.size()]
	var pinned := pin_at(_picked["tile"]) if not _picked.is_empty() else -1
	_pin_previous.disabled = pins.is_empty() or (pinned >= 0 and pins.size() == 1)
	_pin_next.disabled = _pin_previous.disabled
	_pin_position.text = "Pin %d / %d" % [pinned + 1, pins.size()] if pinned >= 0 else "%d pins" % pins.size()
	_copy_coords.disabled = _picked.is_empty()
	_pin_name.editable = pinned < 0 and not _picked.is_empty()
	var party := Clans.current.my_party() if Clans.current and Net.online() else {}
	_share_pin_button.visible = not party.is_empty()
	_share_pin_button.disabled = _picked.is_empty() or player.indoors
	_update_shared_buttons()
	if _picked.is_empty():
		_pin_button.disabled = true
		_track_button.disabled = true
		_travel_button.visible = false
		_pick_name.text = "Nothing selected"
		_pick_text.text = "Click a marker or a spot on the map to see what it is and how far."
		_pick_distance.text = ""
		_waypoint_button.text = "Clear waypoint" if waypoint != null else "Set waypoint"
		_waypoint_button.disabled = waypoint == null
		return
	var tile: Vector2i = _picked["tile"]
	_pick_name.text = _picked["name"]
	var seen := _exploration.is_tile_seen(tile)
	_pick_text.text = "%s, area levels %s  ·  %d, %d" % [TerrainTiles.display_name(_world.generator.tile_type_at(tile)), WorldGenerator.range_text(_world.generator.enemy_range_at(tile)), tile.x, tile.y] if seen else "Not explored yet."
	var offset := Vector2(tile - _player_tile())
	var tiles := roundi(offset.length())
	_pick_distance.text = "You are here." if tiles < 2 else "%s tiles to the %s" % [InventoryMenu._thousands(tiles), MagicMenu._compass(offset)]
	if str(_picked.get("kind", "")).begins_with("party_pin:"):
		_pick_text.text += "\nShared by %s · Temporary" % str(_picked["kind"]).substr(10)
	if _picked.get("kind", "") in ["village", "merchant"]:
		_pick_text.text += "\nMerchants bring new wares in %d min." % ceili(Npc.restock_in() / 60.0)
	var on_it: bool = waypoint != null and _world.world_to_cell(waypoint) == tile
	_waypoint_button.text = "Clear waypoint" if on_it else "Set waypoint here"
	_waypoint_button.disabled = false
	_pin_button.text = "Remove pin" if pinned >= 0 else ("Save a copy" if str(_picked.get("kind", "")).begins_with("party_pin:") else "Pin here")
	_pin_button.disabled = false
	_track_button.disabled = pinned < 0
	_track_button.text = "Hide arrow" if pinned >= 0 and pins[pinned].get("tracked", false) else "Show arrow"
	for index in _style_buttons.size():
		_style_buttons[index].set_pressed_no_signal(index == (int(pins[pinned]["style"]) if pinned >= 0 else _pin_style))
	if pinned >= 0 and str(pins[pinned].get("note", "")) != "":
		_pick_text.text += "\nNote: " + str(pins[pinned]["note"])
	var stone := _waystone_key(tile)
	_travel_button.visible = stone != "" and not player.indoors
	if _travel_button.visible:
		var stones: Waystones = player.get_parent().get_node("Waystones")
		_travel_button.text = "%s · %d gold" % [stones.known[stone]["name"], stones.fee(stone)]
		_travel_button.tooltip_text = "Travel to " + _travel_button.text


func _fill_pin_fields() -> void:
	var pinned := pin_at(_picked["tile"]) if not _picked.is_empty() else -1
	_pin_name.text = str(pins[pinned]["name"]) if pinned >= 0 else ""
	_pin_note.text = str(pins[pinned].get("note", "")) if pinned >= 0 else ""
	if pinned < 0 and _picked.get("kind", "") != "":
		_pin_name.text = str(_picked["name"]).left(_pin_name.max_length)
	_copy_coords.text = "Copy coords"


func _cycle_pin(step: int) -> void:
	if pins.is_empty():
		return
	var current := pin_at(_picked["tile"]) if not _picked.is_empty() else -1
	var index := posmod(current + step, pins.size()) if current >= 0 else (0 if step > 0 else pins.size() - 1)
	var pin: Dictionary = pins[index]
	var tile := Vector2i(int(pin["tile"][0]), int(pin["tile"][1]))
	_center = Vector2(tile) / Exploration.CELL
	_picked = {"tile": tile, "name": pin["name"], "kind": "pin:%d" % index}
	_fill_pin_fields()
	_show_picked()
	_view.queue_redraw()


func _copy_selection() -> void:
	if _picked.is_empty():
		return
	var tile: Vector2i = _picked["tile"]
	DisplayServer.clipboard_set("%d, %d" % [tile.x, tile.y])
	_copy_coords.text = "Copied"


## The key of the woken waystone on a tile, or "".
func _waystone_key(tile: Vector2i) -> String:
	var stones: Waystones = player.get_parent().get_node_or_null("Waystones")
	if stones == null:
		return ""
	for key: String in stones.known:
		if key.begins_with("waystone:") and stones.cell_of(key) == tile:
			return key
	return ""


func _travel() -> void:
	var key := _waystone_key(_picked.get("tile", Vector2i(1 << 30, 0)))
	var stones: Waystones = player.get_parent().get_node_or_null("Waystones")
	if key == "" or stones == null:
		return
	var problem := stones.travel(key)
	if problem != "":
		_pick_text.text = problem
		return
	player.get_parent().get_node("Menus").close()


func _party_pins_changed() -> void:
	if not visible:
		return
	var kind := str(_picked.get("kind", ""))
	if kind.begins_with("party_pin:") and not Clans.current.visible_party_pins().has(kind.substr(10)):
		_picked = {}
		_fill_pin_fields()
		_show_picked()
	else:
		_update_shared_buttons()
	_view.queue_redraw()


func _update_shared_buttons() -> void:
	var received := Clans.current.visible_party_pins() if Clans.current and Net.online() else {}
	_party_pin_button.visible = not received.is_empty()
	_party_pin_button.text = "Party pins (%d)" % received.size()


func _share_party_pin() -> void:
	if Clans.current and not _picked.is_empty() and not player.indoors:
		var title := _pin_name.text.strip_edges()
		Clans.current.share_pin(_picked["tile"], title if title != "" else str(_picked["name"]))


func _focus_party_pin() -> void:
	if not Clans.current:
		return
	var received := Clans.current.visible_party_pins()
	if received.is_empty():
		_update_shared_buttons()
		return
	var senders := received.keys()
	var kind := str(_picked.get("kind", ""))
	var last := senders.find(kind.substr(10)) if kind.begins_with("party_pin:") else -1
	var sender: String = senders[posmod(last + 1, senders.size())]
	var pin: Dictionary = received[sender]
	var tile: Vector2i = pin["tile"]
	_center = Vector2(tile) / Exploration.CELL
	_picked = {"tile": tile, "name": pin["name"], "kind": "party_pin:" + sender}
	_fill_pin_fields()
	_show_picked()
	_view.queue_redraw()


func _toggle_pin() -> void:
	if _picked.is_empty():
		return
	var tile: Vector2i = _picked["tile"]
	var at := pin_at(tile)
	if at >= 0:
		pins.remove_at(at)
		if str(_picked["kind"]).begins_with("pin:"):
			_picked["kind"] = ""
			_picked["name"] = TerrainTiles.display_name(_world.generator.tile_type_at(tile)) if _exploration.is_tile_seen(tile) else "Unexplored"
	else:
		var pin_name := _pin_name.text.strip_edges()
		if pin_name == "":
			pin_name = str(_picked.get("name", "Pin"))
		pins.append({"tile": [tile.x, tile.y], "name": pin_name, "style": _pin_style, "tracked": false, "note": _pin_note.text.strip_edges()})
	SaveGame.request_save()
	_fill_pin_fields()
	_show_picked()
	_view.queue_redraw()


## One pin at a time gets an arrow at the edge of the game screen.
func _toggle_track() -> void:
	var at := pin_at(_picked.get("tile", Vector2i(1 << 30, 0)))
	if at < 0:
		return
	var on: bool = not pins[at].get("tracked", false)
	for pin: Dictionary in pins:
		pin["tracked"] = false
	pins[at]["tracked"] = on
	SaveGame.request_save()
	_show_picked()


## A map pin: a round head in its colour on a short dark point, with a
## mark of its kind in the head.
static func _draw_pin_shape(canvas: CanvasItem, at: Vector2, style: int, pin_scale: float = 1.0) -> void:
	var color: Color = PIN_STYLES[style][1]
	var head := at + Vector2(0, -12) * pin_scale
	canvas.draw_colored_polygon(PackedVector2Array([head + Vector2(-5, 3) * pin_scale, head + Vector2(5, 3) * pin_scale, at]), Color(0.05, 0.04, 0.06))
	canvas.draw_circle(head, 7.5 * pin_scale, Color(0.05, 0.04, 0.06))
	canvas.draw_circle(head, 6.0 * pin_scale, color)
	canvas.draw_circle(head + Vector2(-2, -2) * pin_scale, 2.0 * pin_scale, color.lightened(0.45))
	var ink := Color(0.08, 0.06, 0.1)
	match style:
		0:
			canvas.draw_colored_polygon(PackedVector2Array([head + Vector2(0, -3.5) * pin_scale, head + Vector2(1.2, -0.8) * pin_scale, head + Vector2(3.5, -0.8) * pin_scale,
				head + Vector2(1.6, 1.0) * pin_scale, head + Vector2(2.3, 3.5) * pin_scale, head + Vector2(0, 2.0) * pin_scale, head + Vector2(-2.3, 3.5) * pin_scale,
				head + Vector2(-1.6, 1.0) * pin_scale, head + Vector2(-3.5, -0.8) * pin_scale, head + Vector2(-1.2, -0.8) * pin_scale]), ink)
		1:
			canvas.draw_line(head + Vector2(-3, -3) * pin_scale, head + Vector2(3, 3) * pin_scale, ink, 1.6 * pin_scale)
			canvas.draw_line(head + Vector2(3, -3) * pin_scale, head + Vector2(-3, 3) * pin_scale, ink, 1.6 * pin_scale)
		2:
			canvas.draw_colored_polygon(PackedVector2Array([head + Vector2(0, -4) * pin_scale, head + Vector2(4, 0) * pin_scale, head + Vector2(2.5, 0) * pin_scale,
				head + Vector2(2.5, 3.5) * pin_scale, head + Vector2(-2.5, 3.5) * pin_scale, head + Vector2(-2.5, 0) * pin_scale, head + Vector2(-4, 0) * pin_scale]), ink)
		3:
			canvas.draw_rect(Rect2(head + Vector2(-3.5, -2) * pin_scale, Vector2(7, 5) * pin_scale), ink)
			canvas.draw_rect(Rect2(head + Vector2(-0.8, -1) * pin_scale, Vector2(1.6, 2) * pin_scale), color)
		4:
			canvas.draw_rect(Rect2(head + Vector2(-0.9, -4) * pin_scale, Vector2(1.8, 5) * pin_scale), ink)
			canvas.draw_rect(Rect2(head + Vector2(-0.9, 2.2) * pin_scale, Vector2(1.8, 1.6) * pin_scale), ink)
		_:
			canvas.draw_circle(head, 2.0 * pin_scale, ink)


func _toggle_waypoint() -> void:
	if _picked.is_empty() or (waypoint != null and _world.world_to_cell(waypoint) == _picked["tile"]):
		waypoint = null
	else:
		waypoint = _world.cell_to_world(_picked["tile"])
	SaveGame.request_save()
	_show_picked()
	_view.queue_redraw()


func _center_on_player() -> void:
	var tile := _world.world_to_cell(player.global_position if not player.indoors else player.get_parent().get_node("Instances").return_position())
	_center = Vector2(tile) / Exploration.CELL


func _find_me() -> void:
	_center_on_player()
	_view.queue_redraw()


func _input(event: InputEvent) -> void:
	if _world == null or not is_visible_in_tree() or not event is InputEventKey:
		return
	if event.pressed and not event.echo and event.keycode == KEY_HOME and not get_viewport().gui_get_focus_owner() is LineEdit:
		_find_me()
		get_viewport().set_input_as_handled()
	elif event.pressed and not event.echo and event.keycode == KEY_F and event.is_command_or_control_pressed():
		_search.grab_focus()
		_search.select_all()
		get_viewport().set_input_as_handled()


func _scale() -> float:
	return ZOOMS[_zoom_index]


func _on_view_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_LEFT:
			if event.pressed:
				_dragging = true
				_moved = false
				_press_at = event.position
			else:
				_dragging = false
				if not _moved:
					_select_at(event.position)
		elif event.pressed and event.button_index == MOUSE_BUTTON_RIGHT:
			_select_at(event.position)
			_toggle_waypoint()
		elif event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			# Zoom about the point under the mouse.
			var before := _map_at(event.position)
			_zoom_index = clampi(_zoom_index + (1 if event.button_index == MOUSE_BUTTON_WHEEL_UP else -1), 0, ZOOMS.size() - 1)
			_center += before - _map_at(event.position)
			_zoom_label.text = "Zoom %d / %d" % [_zoom_index + 1, ZOOMS.size()]
			_dirty = true
			_view.queue_redraw()
	elif event is InputEventMouseMotion:
		if _dragging and (_moved or event.position.distance_to(_press_at) > 4.0):
			_moved = true
			_center -= event.relative / _scale()
			# Dragging only slides what is already drawn; the land is drawn
			# again only when the view nears the edge of it.
			_view.queue_redraw()
		_describe(event.position)


func save_data() -> Dictionary:
	return {"waypoint": [waypoint.x, waypoint.y] if waypoint != null else [], "hidden": hidden_groups.keys(), "pins": pins.duplicate(true),
		"last_death": [last_death.x, last_death.y] if last_death != null else []}


func load_data(data: Dictionary) -> void:
	waypoint = _load_world_point(data.get("waypoint"))
	hidden_groups = {}
	var saved_pins: Variant = data.get("pins", [])
	pins = []
	if saved_pins is Array:
		for pin: Variant in saved_pins:
			if pin is Dictionary and pin.get("tile") is Array and (pin["tile"] as Array).size() == 2:
				pins.append({"tile": pin["tile"], "name": str(pin.get("name", "Pin")), "style": clampi(int(pin.get("style", 0)), 0, PIN_STYLES.size() - 1), "tracked": bool(pin.get("tracked", false))})
	last_death = _load_world_point(data.get("last_death"))
	var hidden_pins: Variant = data.get("hidden", [])
	if hidden_pins is Array:
		for group: Variant in hidden_pins:
			hidden_groups[str(group)] = true


static func _load_world_point(point: Variant) -> Variant:
	if point is Array and point.size() == 2:
		return Vector2(float(point[0]), float(point[1]))
	return null


## Finds what the search box asks for: the nearest match first; the same
## words again step on to the next nearest.
func _run_search(text: String) -> void:
	var query := text.strip_edges().to_lower()
	if query == "" or _world == null:
		return
	if query == _search_query and not _search_hits.is_empty():
		_search_index = (_search_index + 1) % _search_hits.size()
		_show_hit()
		return
	_search_query = query
	_search_hits = []
	_search_index = -1
	_hover.text = "Searching..."
	_search_request += 1
	var request := _search_request
	var hits: Array = await _find_matches(query, request)
	if request != _search_request or not is_visible_in_tree():
		return
	_search_hits = hits
	if hits.is_empty():
		_hover.text = "Nothing called \"%s\" found yet. Only places you have seen are searched." % text.strip_edges()
		return
	_search_index = 0
	_show_hit()


## Centres the map on the search's current match, rings and selects it.
func _show_hit() -> void:
	var hit: Array = _search_hits[_search_index]
	var tile: Vector2i = hit[0]
	_center = Vector2(tile) / Exploration.CELL
	_marker = [tile, "%s  (%d of %d)" % [hit[1], _search_index + 1, _search_hits.size()]] if _search_hits.size() > 1 else [tile, hit[1]]
	_picked = {"tile": tile, "name": hit[1], "kind": hit[2]}
	_fill_pin_fields()
	_show_picked()
	_hover.text = "Press Enter again for the next nearest." if _search_hits.size() > 1 else "The only one you have found."
	_view.queue_redraw()


## Whether a marker kind answers the search words.
func _kind_matches(kind: String, query: String) -> bool:
	return marker_name(kind).to_lower().contains(query) or kind.replace("_", " ").contains(query)


## Every seen place that answers the search words, as [tile, name, kind],
## nearest first.
func _find_matches(query: String, request: int) -> Array:
	var hits: Array = []
	var here := _player_tile()
	var main := player.get_parent()
	# Places in the land: villages (also by name), castles, structures,
	# goblin camps, hermits, Heartroots.
	var kinds := ["village", "castle", "goblin", "hermit", "heartroot"]
	kinds.append_array(ICONS.keys())
	var wanted: bool = query.length() >= 3 or kinds.any(func(kind: String) -> bool: return _kind_matches(kind, query))
	if wanted:
		var middle := Vector2i((Vector2(here) / Exploration.CELL).floor())
		var seen := _exploration.seen_cells_in(Rect2i(middle - Vector2i(SEARCH_REACH, SEARCH_REACH), Vector2i(SEARCH_REACH, SEARCH_REACH) * 2))
		var places: Array = await _find_discovered_places(seen, true, request, true)
		if request != _search_request:
			return []
		for place: Array in places:
			var tile: Vector2i = place[0]
			var kind: String = place[1]
			if kind == "village":
				var named := _world.generator.village_name(tile)
				if named.to_lower().contains(query) or _kind_matches(kind, query):
					hits.append([tile, "%s (village)" % named if named != "" else marker_name(kind), kind])
			elif _kind_matches(kind, query):
				hits.append([tile, marker_name(kind), kind])
	# The Sanctuary.
	if _kind_matches("temple", query) and _exploration.is_tile_seen(Vector2i.ZERO):
		hits.append([Vector2i.ZERO, marker_name("temple"), "temple"])
	# Woken waystones, by name too.
	var stones: Waystones = main.get_node_or_null("Waystones")
	if stones:
		for key: String in stones.known:
			var stone_cell: Variant = stones.cell_of(key)
			var stone_name := str(stones.known[key]["name"])
			if stone_cell is Vector2i and stone_cell != Vector2i.MAX and (_kind_matches("waystone", query) or stone_name.to_lower().contains(query)):
				hits.append([stone_cell, stone_name, "waystone"])
	# Your pins, by name or note.
	for index in pins.size():
		var pin: Dictionary = pins[index]
		if str(pin["name"]).to_lower().contains(query) or str(pin.get("note", "")).to_lower().contains(query) or "pin".contains(query):
			hits.append([Vector2i(int(pin["tile"][0]), int(pin["tile"][1])), str(pin["name"]), "pin:%d" % index])
	# Home, treasure and bounties.
	var buildings: Buildings = main.get_node_or_null("Buildings")
	if buildings and not buildings.home.is_empty() and _kind_matches("home", query):
		hits.append([_world.world_to_cell(Vector2(buildings.home["position"][0], buildings.home["position"][1])), marker_name("home"), "home"])
	var hunts: TreasureMaps = main.get_node_or_null("TreasureMaps")
	if hunts and _kind_matches("treasure", query):
		for spot: Dictionary in hunts.spots:
			hits.append([hunts.cell_of(spot), marker_name("treasure"), "treasure"])
	var bounties: Bounties = main.get_node_or_null("Bounties")
	if bounties:
		for bounty: Dictionary in bounties.active:
			if _kind_matches("bounty", query) or str(bounty.get("name", "")).to_lower().contains(query):
				hits.append([bounties.cell_of(bounty), str(bounty.get("name", marker_name("bounty"))), "bounty"])
	# Your grave, or where you fell.
	if last_death != null and ("grave".begins_with(query) or "where you fell".contains(query) or query == "death"):
		hits.append([_world.world_to_cell(last_death), "Your grave" if not DeathGrave.current().is_empty() else "Where you fell", "fell"])
	# Nearest first; one of each spot.
	var unique := {}
	var out: Array = []
	for hit: Array in hits:
		if not unique.has(hit[0]):
			unique[hit[0]] = true
			out.append(hit)
	out.sort_custom(func(a: Array, b: Array) -> bool: return Vector2(a[0] - here).length_squared() < Vector2(b[0] - here).length_squared())
	return out


## Picks the marker under a point, or else the spot itself.
func _select_at(point: Vector2) -> void:
	var best: Array = []
	var best_distance := 14.0
	for icon: Array in _icons:
		var distance := (icon[0] as Vector2).distance_to(point)
		if distance < best_distance:
			best_distance = distance
			best = icon
	if not best.is_empty():
		var named := marker_name(best[1])
		if str(best[1]).begins_with("pin:"):
			named = str(pins[int(str(best[1]).get_slice(":", 1))]["name"])
		elif str(best[1]).begins_with("party_pin:") and Clans.current:
			var pin: Dictionary = Clans.current.visible_party_pins().get(str(best[1]).substr(10), {})
			named = str(pin.get("name", "Party pin"))
		elif best[1] == "fell":
			named = "Where you fell"
		elif best[1] == "waystone":
			var stone := _waystone_key(best[2])
			if stone != "":
				var stones: Waystones = player.get_parent().get_node("Waystones")
				named = stones.known[stone]["name"]
		_picked = {"tile": best[2], "name": named, "kind": best[1]}
	else:
		var tile := Vector2i((_map_at(point) * Exploration.CELL).floor())
		_picked = {"tile": tile, "name": TerrainTiles.display_name(_world.generator.tile_type_at(tile)) if _exploration.is_tile_seen(tile) else "Unexplored", "kind": ""}
	_fill_pin_fields()
	_show_picked()
	_view.queue_redraw()


## The map cell (fractional) under a point in the view.
func _map_at(point: Vector2) -> Vector2:
	return _center + (point - _view.size / 2.0) / _scale()


func _describe(point: Vector2) -> void:
	var map_cell := Vector2i(_map_at(point).floor())
	var tile := map_cell * Exploration.CELL + Vector2i(2, 2)
	if not _exploration.is_seen(map_cell):
		_hover.text = "Unexplored"
		return
	var text := "%s   -   area levels %s   -   %d, %d" % [TerrainTiles.display_name(_world.generator.tile_type_at(tile)), WorldGenerator.range_text(_world.generator.enemy_range_at(tile)), tile.x, tile.y]
	for icon: Array in _icons:
		if (icon[0] as Vector2).distance_to(point) < 12.0:
			var named := marker_name(icon[1])
			if str(icon[1]).begins_with("pin:"):
				named = str(pins[int(str(icon[1]).get_slice(":", 1))]["name"])
			elif icon[1] == "fell":
				named = "Where you fell"
			text = "%s   -   %s" % [named, text]
	_hover.text = text


func _draw_view() -> void:
	var map_scale := _scale()
	var need := Vector2i((_view.size / map_scale).ceil()) + Vector2i(2, 2)
	var need_origin := Vector2i((_center - Vector2(need) / 2.0).floor())
	# As fine as one sample a tile, never more than two screen pixels each
	# way to a sample at the closer zooms.
	var sub := clampi(ceili(map_scale / 2.0), 1, Exploration.CELL)
	var drawn := Rect2i(_drawn_origin, _drawn_cells)
	if _dirty or (not _rendering and _rendered_revision != _exploration.revision) or sub != _drawn_sub or not drawn.encloses(Rect2i(need_origin, need)):
		_dirty = false
		# Drawn with a quarter of a view to spare on every side, so a drag
		# slides over land already drawn.
		@warning_ignore("integer_division")
		_drawn_cells = need + need / 2
		@warning_ignore("integer_division")
		_drawn_origin = need_origin - need / 4
		_drawn_sub = sub
		_render(_drawn_origin, _drawn_cells, sub, map_scale >= 2.0)
	var origin := _drawn_origin
	var cells := _drawn_cells
	var offset := ((Vector2(origin) - _center) * map_scale + _view.size / 2.0).round()
	_ground.texture = _texture
	_ground.visible = not _rendering
	_ground.position = offset
	_ground.size = Vector2(cells) * map_scale
	if _rendering:
		_view.draw_rect(Rect2(Vector2.ZERO, _view.size), Color(0.08, 0.084, 0.1))
		_view.draw_string(UITheme.body(), Vector2(14, 24), "Loading map...", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UITheme.TEXT)
	_collect_icons(origin, offset, map_scale)
	_draw_veins(origin, offset, map_scale)
	for icon: Array in _icons:
		_draw_icon(icon[0], icon[1])
	# The player, pointing the way they face.
	var tile := _world.world_to_cell(player.global_position if not player.indoors else player.get_parent().get_node("Instances").return_position())
	var at := (Vector2(tile) / Exploration.CELL - _center) * map_scale + _view.size / 2.0
	# Living things near the player: beasts, monsters, companions, people.
	if not player.indoors and not hidden_groups.has("life"):
		var to_map := func(world_position: Vector2) -> Vector2:
			return (world_position / TerrainTiles.TILE_SIZE / Exploration.CELL - _center) * map_scale + _view.size / 2.0
		for node in get_tree().get_nodes_in_group("enemies"):
			var enemy := node as Enemy
			if enemy and not enemy.health.is_dead():
				MapIcons.draw(_view, to_map.call(enemy.global_position), "animal" if enemy.is_wild() else "monster", 14.0 if enemy.is_wild() else 12.0)
		for node in get_tree().get_nodes_in_group("npcs"):
			MapIcons.draw(_view, to_map.call((node as Node2D).global_position), "npc", 14.0)
		if player.pets and player.pets.active >= 0:
			MapIcons.draw(_view, to_map.call(player.pets.global_position), "pet", 13.0)
	var tile_to_view := func(spot_tile: Vector2i) -> Vector2:
		return (Vector2(spot_tile) / Exploration.CELL - _center) * map_scale + _view.size / 2.0
	# The waypoint: a dashed line from you, a flag and how far.
	if waypoint != null:
		var flag: Vector2 = tile_to_view.call(_world.world_to_cell(waypoint))
		_draw_waypoint_line(at, flag)
		_view.draw_colored_polygon(PackedVector2Array([flag + Vector2(0, -10), flag + Vector2(8, 0), flag + Vector2(0, 10), flag + Vector2(-8, 0)]), Color(0, 0, 0, 0.7))
		_view.draw_colored_polygon(PackedVector2Array([flag + Vector2(0, -7), flag + Vector2(5.5, 0), flag + Vector2(0, 7), flag + Vector2(-5.5, 0)]), UITheme.GOLD)
	# What is selected: a white ring.
	if not _picked.is_empty():
		var ring: Vector2 = tile_to_view.call(_picked["tile"])
		_view.draw_arc(ring, 15.0, 0.0, TAU, 28, Color(0, 0, 0, 0.6), 4.0)
		_view.draw_arc(ring, 15.0, 0.0, TAU, 28, Color.WHITE, 2.0)
	MapIcons.draw_player(_view, at, player.facing, 22.0)
	_draw_compass(Vector2(_view.size.x - 36.0, 46.0))
	if not _marker.is_empty():
		var spot := (Vector2(_marker[0]) / Exploration.CELL - _center) * map_scale + _view.size / 2.0
		_view.draw_arc(spot, 20.0, 0.0, TAU, 32, Color(0, 0, 0, 0.6), 5.0)
		_view.draw_arc(spot, 20.0, 0.0, TAU, 32, UITheme.GOLD, 2.5)
		var font := UITheme.body_bold()
		var words: String = _marker[1]
		var width := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
		_view.draw_rect(Rect2(spot + Vector2(-width / 2.0 - 6.0, -50.0), Vector2(width + 12.0, 24.0)), Color(0.071, 0.054, 0.040, 0.85))
		_view.draw_string(font, spot + Vector2(-width / 2.0, -32.0), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, UITheme.GOLD)
	# A frame around the map.
	_view.draw_rect(Rect2(Vector2.ZERO, _view.size), Color(UITheme.EDGE), false, 4.0)
	_view.draw_rect(Rect2(Vector2(2, 2), _view.size - Vector2(4, 4)), Color("8a683a"), false, 1.5)


## Draw only the visible dashes, even if the waypoint is very far away.
func _draw_waypoint_line(start: Vector2, finish: Vector2) -> void:
	var line := finish - start
	var dashes := int(line.length() / 12.0)
	if dashes == 0:
		return
	var first := 0.0
	var last := 1.0
	for axis in 2:
		if is_zero_approx(line[axis]):
			if start[axis] < 0.0 or start[axis] > _view.size[axis]:
				return
			continue
		var a := -start[axis] / line[axis]
		var b := (_view.size[axis] - start[axis]) / line[axis]
		first = maxf(first, minf(a, b))
		last = minf(last, maxf(a, b))
	if first >= last:
		return
	var begin := floori(first * dashes)
	for index in range(begin - begin % 2, ceili(last * dashes), 2):
		_view.draw_line(start + line * (float(index) / dashes), start + line * (float(index + 1) / dashes), Color(UITheme.GOLD, 0.8), 2.0)


## Draws the land in view: `sub` pixels a side to each map cell when zoomed
## in, each read from its own tiles, so shores and borders run in curves
## rather than in squares; land a little lit where it rises.
func _render(origin: Vector2i, cells: Vector2i, sub: int, detailed_places: bool) -> void:
	_render_request += 1
	var request := _render_request
	var revision := _exploration.revision
	_rendering = true
	var slice_start := Time.get_ticks_usec()
	var wide := cells.x * sub
	var tall := cells.y * sub
	var image := Image.create(wide, tall, false, Image.FORMAT_RGBA8)
	image.fill(Color(0.08, 0.084, 0.1))
	var generator := _world.generator
	var step := float(Exploration.CELL) / sub
	var kinds := PackedByteArray()
	kinds.resize(wide * tall)
	var samples := PackedInt32Array()
	var seen := _exploration.seen_cells_in(Rect2i(origin, cells))
	# Unexplored terrain is already filled in native code. Only visit revealed cells.
	for map_cell: Vector2i in seen:
		# Keep input and menu animation responsive on large explored maps.
		if Time.get_ticks_usec() - slice_start >= 2000:
			await get_tree().process_frame
			if request != _render_request:
				return
			slice_start = Time.get_ticks_usec()
		for sy in sub:
			for sx in sub:
				var x := (map_cell.x - origin.x) * sub + sx
				var y := (map_cell.y - origin.y) * sub + sy
				var tile := map_cell * Exploration.CELL + Vector2i(int((sx + 0.5) * step), int((sy + 0.5) * step))
				if not _colors.has(tile):
					var type := generator.tile_type_at(tile)
					var color: Color = TerrainTiles.COLORS[type].lightened(0.12)
					# Hills shade lighter with each step up, so the lie of the
					# land shows on the map.
					var rise: int = generator.height_at(tile)
					if rise > 0 and not type in TerrainTiles.HIGH:
						color = color.lightened(minf(0.05 * rise, 0.2))
					_colors[tile] = color
					_water[tile] = TerrainTiles.is_water(type)
				var index := y * wide + x
				kinds[index] = 2 if _water[tile] else 1
				samples.append(index)
				image.set_pixel(x, y, _colors[tile])
	# Coastlines only need checks at revealed samples, not across the fog.
	for index in samples:
		if Time.get_ticks_usec() - slice_start >= 2000:
			await get_tree().process_frame
			if request != _render_request:
				return
			slice_start = Time.get_ticks_usec()
		var x := index % wide
		@warning_ignore("integer_division")
		var y := index / wide
		var here := kinds[index]
		var edge := false
		for d: Vector2i in [Vector2i.RIGHT, Vector2i.LEFT, Vector2i.DOWN, Vector2i.UP]:
			var nx := x + d.x
			var ny := y + d.y
			if nx < 0 or ny < 0 or nx >= wide or ny >= tall:
				continue
			var there := kinds[ny * wide + nx]
			if there != 0 and there != here:
				edge = true
				break
		if edge:
			var color := image.get_pixel(x, y)
			image.set_pixel(x, y, color.darkened(0.35) if here == 2 else color.lightened(0.18))
	var places: Array = await _find_discovered_places(seen, detailed_places, request)
	if request != _render_request:
		return
	_discovered_places = places
	_image = image
	if _texture == null or _texture.get_size() != Vector2(wide, tall):
		_texture = ImageTexture.create_from_image(_image)
	else:
		_texture.update(_image)
	_rendered_revision = revision
	_rendering = false
	_view.queue_redraw()


## The Heartroots' veins, red lines between bound roots (grey where gnawed).
func _draw_veins(origin: Vector2i, offset: Vector2, map_scale: float) -> void:
	var roots: Heartroots = player.get_parent().get_node_or_null("Heartroots")
	if roots == null or hidden_groups.has("sights"):
		return
	for link: Dictionary in roots.links:
		var a := (Vector2(Heartroots.cell_from(link["a"])) / Exploration.CELL - Vector2(origin)) * map_scale + offset
		var b := (Vector2(Heartroots.cell_from(link["b"])) / Exploration.CELL - Vector2(origin)) * map_scale + offset
		var colour := Color(0.6, 0.6, 0.6, 0.8) if link["cut"] else Color(0.85, 0.15, 0.2, 0.9)
		_view.draw_line(a, b, Color(0, 0, 0, 0.6), 4.0)
		_view.draw_line(a, b, colour, 2.0)


## Generates static landmarks once alongside the terrain, budgeted across frames.
func _find_discovered_places(seen: Array[Vector2i], detailed: bool, request: int, searching: bool = false) -> Array:
	var places: Array = []
	var generator := _world.generator
	var villages := func(region: Vector2i) -> Array:
		var center: Variant = generator.village_center(region)
		if center == null or not _exploration.is_tile_seen(center):
			return []
		var markers := [[center, "village"]]
		if generator.has_castle(center):
			markers.append([center + Villages.CASTLE_SPOT, "castle"])
		return markers
	var sources: Array = [[WorldGenerator.VILLAGE_REGION, villages]]
	if detailed:
		var structures: Structures = player.get_parent().get_node("Structures")
		var sites := func(chunk: Vector2i) -> Array:
			var site := structures.site_for(chunk)
			if site.is_empty() or site["kind"] == "altar" or structures.is_hidden(site) or not _exploration.is_tile_seen(site["cell"]):
				return []
			return [[site["cell"], site["kind"]]]
		sources.push_front([World.CHUNK_SIZE, sites])
		var camps: Node = player.get_parent().get_node_or_null("GoblinCamps")
		if camps:
			sources.append([camps.CAMP_REGION, _seen_place.bind(camps.camp_center, "goblin")])
			sources.append([camps.HERMIT_REGION, _seen_place.bind(camps.hermit_home, "hermit")])
		var roots: Heartroots = player.get_parent().get_node_or_null("Heartroots")
		if roots:
			sources.append([Heartroots.REGION, _seen_place.bind(roots.root_in, "heartroot")])
	var slice_start := Time.get_ticks_usec()
	for source: Array in sources:
		for region: Vector2i in Exploration.seen_regions(source[0], seen):
			if Time.get_ticks_usec() - slice_start >= 2000:
				await get_tree().process_frame
				if request != (_search_request if searching else _render_request):
					return []
				slice_start = Time.get_ticks_usec()
			places.append_array(source[1].call(region))
	return places


func _seen_place(region: Vector2i, locate: Callable, kind: String) -> Array:
	var tile: Variant = locate.call(region)
	return [[tile, kind]] if tile != null and _exploration.is_tile_seen(tile) else []


func _collect_icons(origin: Vector2i, offset: Vector2, map_scale: float) -> void:
	_icons.clear()
	var to_view := func(tile: Vector2i) -> Vector2:
		return (Vector2(tile) / Exploration.CELL - Vector2(origin)) * map_scale + offset
	if not _rendering:
		for place: Array in _discovered_places:
			_add_icon(to_view, place[0], place[1])
	var generator := _world.generator
	# Caravans on the roads near you.
	var caravans: Caravans = player.get_parent().get_node_or_null("Caravans")
	if caravans and map_scale >= 2.0 and not player.indoors:
		for pair: Array in caravans.caravans_near(_world.world_to_cell(player.global_position)):
			_add_icon(to_view, _world.world_to_cell(caravans.position_at(pair[0], pair[1])), "caravan")
	# Gates standing open in the world.

	var gate_book: Gates = player.get_parent().get_node_or_null("Gates")
	if gate_book:
		for gate: Dictionary in gate_book.gates:
			if not gate.get("broken", false) and gate.has("cell"):
				var spot: Variant = gate["cell"]
				var gate_cell: Vector2i = spot if spot is Vector2i else Vector2i(int(spot[0]), int(spot[1]))
				_add_icon(to_view, gate_cell, "gate")
	# Errands you have taken: marked at the village of the one who asked.
	var errands: Errands = player.get_parent().get_node_or_null("Errands")
	if errands:
		for key: String in errands.taken:
			var parts := key.split(":")
			if parts.size() >= 2 and parts[0] == "villager":
				var xy := parts[1].split(",")
				if xy.size() == 2:
					_add_icon(to_view, Vector2i(int(xy[0]), int(xy[1])) + Vector2i(2, -2), "quest")
	if _exploration.is_tile_seen(Vector2i.ZERO):
		_add_icon(to_view, Vector2i.ZERO, "temple")
	# The Altar of Magic is known by rumour from the start.
	_add_icon(to_view, generator.magic_altar_cell(), "altar")
	var hunts: TreasureMaps = player.get_parent().get_node_or_null("TreasureMaps")
	if hunts:
		for spot: Dictionary in hunts.spots:
			_add_icon(to_view, hunts.cell_of(spot), "treasure")
	var stones: Waystones = player.get_parent().get_node_or_null("Waystones")
	if stones:
		# Every kind of stone woken: by the road, in villages, your own
		# waygates (a village's sits under its own marker, so is left out).
		for key: String in stones.known:
			if key.begins_with("village:"):
				continue
			var stone_cell: Variant = stones.cell_of(key)
			if stone_cell is Vector2i and stone_cell != Vector2i.MAX:
				_add_icon(to_view, stone_cell, "waystone")
	var bounties: Bounties = player.get_parent().get_node_or_null("Bounties")
	if bounties:
		for bounty: Dictionary in bounties.active:
			_add_icon(to_view, bounties.cell_of(bounty), "bounty")
	for index in pins.size():
		var spot: Array = pins[index]["tile"]
		_icons.append([to_view.call(Vector2i(int(spot[0]), int(spot[1]))), "pin:%d" % index, Vector2i(int(spot[0]), int(spot[1]))])
	if Clans.current and Net.online():
		var shared := Clans.current.visible_party_pins()
		for sender: String in shared:
			var tile: Vector2i = shared[sender]["tile"]
			_icons.append([to_view.call(tile), "party_pin:" + sender, tile])
	if last_death != null:
		_icons.append([to_view.call(_world.world_to_cell(last_death)), "fell", _world.world_to_cell(last_death)])
	var buildings: Buildings = player.get_parent().get_node("Buildings")
	var home_cell := Vector2i.MAX
	if not buildings.home.is_empty():
		home_cell = _world.world_to_cell(Vector2(buildings.home["position"][0], buildings.home["position"][1]))
		_add_icon(to_view, home_cell, "home")
	# What you have built out in the world, one marker to each patch of
	# ground (not the walls and floors, and not by your home).
	var patches := {}
	for record: Dictionary in buildings.records:
		if record.get("where", "") != "world" or record["kind"] in ["ground", "wall", "floor"]:
			continue
		var cell := _world.world_to_cell(Vector2(float(record["x"]), float(record["y"])))
		if home_cell != Vector2i.MAX and Vector2(cell - home_cell).length() < 14.0:
			continue
		patches[Vector2i((Vector2(cell) / 16.0).floor())] = cell
	for patch: Vector2i in patches:
		_add_icon(to_view, patches[patch], "building")


## Where you fell: a small pale skull.
static func _draw_skull(canvas: CanvasItem, at: Vector2, icon_scale: float) -> void:
	var bone := Color("ece4d2")
	var ink := Color(0.08, 0.05, 0.07)
	canvas.draw_circle(at + Vector2(0, 1) * icon_scale, 8.0 * icon_scale, Color(0, 0, 0, 0.5))
	canvas.draw_circle(at + Vector2(0, -1) * icon_scale, 6.0 * icon_scale, bone)
	canvas.draw_rect(Rect2(at + Vector2(-3.5, 2) * icon_scale, Vector2(7, 4) * icon_scale), bone)
	canvas.draw_circle(at + Vector2(-2.3, -1) * icon_scale, 1.7 * icon_scale, ink)
	canvas.draw_circle(at + Vector2(2.3, -1) * icon_scale, 1.7 * icon_scale, ink)
	canvas.draw_rect(Rect2(at + Vector2(-0.6, 4) * icon_scale, Vector2(1.2, 2) * icon_scale), ink)


## A small compass rose: north is up.
func _draw_compass(middle: Vector2) -> void:
	_view.draw_circle(middle, 22.0, Color(0.058, 0.044, 0.033, 0.8))
	_view.draw_arc(middle, 22.0, 0.0, TAU, 32, Color("8a683a"), 1.5)
	_view.draw_colored_polygon(PackedVector2Array([middle + Vector2(0, -16), middle + Vector2(5, 0), middle + Vector2(-5, 0)]), UITheme.BAD)
	_view.draw_colored_polygon(PackedVector2Array([middle + Vector2(0, 16), middle + Vector2(5, 0), middle + Vector2(-5, 0)]), Color(0.8, 0.8, 0.85))
	var font := UITheme.body_bold()
	_view.draw_string_outline(font, middle + Vector2(-5, -24), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, 4, Color.BLACK)
	_view.draw_string(font, middle + Vector2(-5, -24), "N", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, UITheme.GOLD)


## Keeps a marker for drawing and clicking, unless its group is hidden.
func _add_icon(to_view: Callable, tile: Vector2i, kind: String) -> void:
	if hidden_groups.has(group_of(kind)):
		return
	_icons.append([to_view.call(tile), kind, tile])


static func group_of(kind: String) -> String:
	for group: Array in GROUPS:
		if kind in group[2]:
			return group[0]
	return "sights"


func _draw_icon(at: Vector2, kind: String) -> void:
	if kind.begins_with("party_pin:"):
		_view.draw_circle(at, 8.5, Color(0.02, 0.04, 0.08, 0.9))
		_view.draw_colored_polygon(PackedVector2Array([at + Vector2(0, -7), at + Vector2(7, 0), at + Vector2(0, 7), at + Vector2(-7, 0)]), Color("79cfea"))
		return
	if kind.begins_with("pin:"):
		var index := int(kind.get_slice(":", 1))
		if index < pins.size():
			_draw_pin_shape(_view, at + Vector2(0, 8), int(pins[index]["style"]))
			if _scale() >= 2.0:
				var font := UITheme.body_bold()
				var words := str(pins[index]["name"])
				_view.draw_string_outline(font, at + Vector2(10, -6), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, 4, Color.BLACK)
				_view.draw_string(font, at + Vector2(10, -6), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, PIN_STYLES[int(pins[index]["style"])][1])
		return
	if kind == "fell":
		_draw_skull(_view, at, 1.0)
		return
	# A dark pad under each picture keeps it clear of the land's colours.
	var icon_size := 24.0 if kind in ["village", "temple", "boss", "home"] else 20.0
	_view.draw_circle(at + Vector2(0, 1), icon_size * 0.5, Color(0, 0, 0, 0.45))
	MapIcons.draw(_view, at, kind, icon_size)
	# Where merchants trade, a small tag: minutes until new wares.
	if kind in ["village", "merchant"] and _scale() >= 3.0:
		var words := "%dm" % ceili(Npc.restock_in() / 60.0)
		var font := UITheme.body_bold()
		var spot := at + Vector2(icon_size * 0.45, icon_size * 0.55)
		_view.draw_rect(Rect2(spot + Vector2(-2, -12), Vector2(font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 12).x + 4, 15)), Color(0.071, 0.054, 0.040, 0.85))
		_view.draw_string(font, spot, words, HORIZONTAL_ALIGNMENT_LEFT, -1, 12, UITheme.GOLD)
