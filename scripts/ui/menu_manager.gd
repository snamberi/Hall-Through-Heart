extends CanvasLayer
## Every pause-time screen, and the wheel that leads to them.
##
## M (or `) opens the menu wheel; clicking a wedge opens that screen by
## itself, and every screen has a Back button to the wheel. No screen has a
## key of its own: the wheel is the one way in. Shops and boards open by
## talking to people. Esc closes whatever is open, or opens the pause menu
## if nothing is. The game is paused while anything here is showing.
##
## To add a screen: write a GameMenu subclass and add a line to SCREENS.

## Loaded by path, so a script cache that predates it still runs.
const BED_MENU := preload("res://scripts/ui/bed_menu.gd")
const WEATHER_BOARD_MENU := preload("res://scripts/ui/weather_board_menu.gd")

## "icon" is an index into the item icon atlas; "text" is the line shown in
## the wheel's hub. "wheel": false keeps a screen off the wheel.
## Main screens go on the wheel (exactly eight, clockwise from the top);
## the rest ("side") are listed in the panel to its left.
const SCREENS: Array[Dictionary] = [
	{"id": "inventory", "title": "Inventory", "icon": 17, "text": "Bags and gear"},
	{"id": "abilities", "title": "Abilities", "icon": 27, "text": "Choose and rank up\nyour active skills"},
	{"id": "class", "title": "Class", "icon": 6, "text": "Your calling\nand its path"},
	{"id": "magic", "title": "Magic", "icon": 33, "text": "Schools of magic\nand their spells"},
	{"id": "build", "title": "Build", "icon": 56, "text": "Walls, ground,\nfurniture and more"},
	{"id": "professions", "title": "Professions", "icon": 49, "text": "Mining, smithing,\ncooking and the rest"},
	{"id": "journal", "title": "Quests", "icon": 41, "text": "The quest book:\nevery chapter and goal"},
	{"id": "map", "title": "Map", "icon": 12, "text": "The land as far\nas you have walked"},
	{"id": "crafting", "title": "Crafting", "icon": 54, "text": "Make things by hand\nor at a table", "side": true, "group": "Character"},
	{"id": "progression", "title": "Progression", "icon": 101, "text": "What opens at which level", "side": true, "group": "Character"},
	{"id": "attributes", "title": "Character", "icon": 38, "text": "Attribute points", "side": true, "group": "Character"},
	{"id": "talents", "title": "Talents", "icon": 28, "text": "Passive gifts", "side": true, "group": "Character"},
	{"id": "mastery", "title": "Mastery", "icon": 0, "text": "Weapon skill", "side": true, "group": "Character"},
	{"id": "evolution", "title": "Evolution", "icon": 39, "text": "Your race's paths", "side": true, "group": "Character"},
	{"id": "runes", "title": "Runes", "icon": 156, "text": "Bind runes into gear", "side": true, "group": "Character"},
	{"id": "echoes", "title": "Echoes", "icon": 123, "text": "What you have devoured", "side": true, "group": "Character"},
	{"id": "pact", "title": "The Pact", "icon": 41, "text": "Trials, shadows, gates", "side": true, "group": "Character"},
	{"id": "titles", "title": "Titles", "icon": 0, "text": "Titles you have earned", "side": true, "group": "Character"},
	{"id": "clans", "title": "Clan", "icon": 0, "text": "Your clan and the rankings", "side": true, "group": "Character"},
	{"id": "party", "title": "Party", "icon": 0, "text": "Who you fight beside", "side": true, "group": "Character"},
	{"id": "codex", "title": "Codex", "icon": 53, "text": "Bestiary, fish and feats", "side": true, "group": "Collection"},
	{"id": "pets", "title": "Pets", "icon": 95, "text": "Companions, mounts", "side": true, "group": "Collection"},
	{"id": "town", "title": "Town", "icon": 56, "text": "Your monster citizens", "side": true, "group": "Collection"},
	{"id": "relics", "title": "Relics", "icon": 102, "text": "Boss relics and powers", "side": true, "group": "Collection"},
	{"id": "museum", "title": "Museum", "icon": 149, "text": "Finds given, wings filled", "side": true, "group": "Collection"},
	{"id": "wardrobe", "title": "Wardrobe", "icon": 7, "text": "Looks and colours", "side": true, "group": "Collection"},
	{"id": "handbook", "title": "Handbook", "icon": 53, "text": "How everything works", "side": true, "group": "System"},
	{"id": "log", "title": "Log", "icon": 41, "text": "What was said and seen", "side": true, "group": "System"},
	{"id": "settings", "title": "Settings", "icon": 5, "text": "Audio, display and controls", "side": true, "group": "System"},
]
## Screens that open with a feature (Unlocks): screen id -> feature id.
## A locked one shows the Progression page at that feature instead.
const SCREEN_FEATURES := {"magic": "magic", "build": "building", "talents": "talents", "evolution": "evolution", "runes": "runes",
	"echoes": "echoes", "pact": "pact", "pets": "pets", "town": "monster_town", "relics": "relics", "waystones": "waystones",
	"bounty_board": "bounties", "recruit": "settlers", "projects": "village_projects", "festival": "festivals", "heartdeep": "heartdeep",
	"teacher": "combat_styles"}
## Screens with a key of their own (rebindable): action -> screen id.
const SHORTCUTS := {"open_inventory": "inventory", "open_crafting": "crafting", "open_quests": "journal", "open_map": "map", "open_system": "pact", "open_handbook": "handbook"}
## Where a screen's Back button leads, when not to the wheel. "" closes.
const BACK := {"crafting_table": "", "dialogue": "", "cipher": "", "teacher": "", "villager": "", "furnace": "", "shop": "", "quest_board": "", "bounty_board": "", "waystones": "", "bed": "", "weather_board": "", "recruit": "", "workshop": "", "storage": "", "trophies": "", "projects": "", "heartdeep": "", "festival": "", "trade_board": "shop", "dice": "villager"}

var _menus: Dictionary[String, GameMenu] = {}
## "" when closed, "wheel", or a screen id.
var _open_id := ""
## Settings returns to the screen it was opened from.
var _settings_back := "wheel"
var _player: Player
var _root: Control
var _wheel: MenuWheel
## The panel left of the wheel, listing the other screens.
var _side: PanelContainer
var _side_badges: Dictionary = {}
var _hub: MenuHub
var _holder: CenterContainer
var _hint: Label
var _back: Button
var _close: Button
var _hardcore_marks: Control
const EVIL_HEART := preload("res://scripts/ui/evil_heart.gd")
var _fade: Tween
## The page-turn: a page's edge sweeping across a screen as it opens.
var _turn: Control
var _turn_t := 1.0


func _ready() -> void:
	# Keep handling input while the rest of the game is paused.
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false


func setup(player: Player) -> void:
	_player = player
	_root = Control.new()
	_root.theme = UITheme.get_theme()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_root)

	var dim := ColorRect.new()
	dim.color = Color(0.042, 0.032, 0.023, 0.78)
	dim.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.add_child(dim)
	# A Hardcore world wears its mark: a darker, bloodied backdrop with a
	# crimson edge, and the evil heart beating over every screen.
	_hardcore_marks = Control.new()
	_hardcore_marks.set_anchors_preset(Control.PRESET_FULL_RECT)
	_hardcore_marks.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hardcore_marks.draw.connect(_draw_hardcore)
	_root.add_child(_hardcore_marks)

	_wheel = MenuWheel.new()
	for screen in SCREENS:
		if not screen.get("side", false):
			_wheel.entries.append(screen)
	_wheel.chosen.connect(open)
	_wheel.badge_for = badge_for
	_wheel.locked_level = locked_level
	_wheel.hub_text = func() -> Array:
		var next := Unlocks.next_milestone(_player.leveling.level)
		var coming := "Next unlock at %d" % next if next > 0 else "%d gold" % _player.inventory.gold
		return ["Menu", "Level %d\n%s" % [_player.leveling.level, coming]]
	_root.add_child(_wheel)
	_side = _make_side_panel()
	_root.add_child(_side)
	# The hub (the hero's page) is what the menu key opens now; the wheel
	# and its side list stay built but hidden.
	_hub = MenuHub.new()
	_hub.badge_for = badge_for
	_hub.locked_level = locked_level
	for screen in SCREENS:
		_hub.titles[screen["id"]] = screen["title"]
	_root.add_child(_hub)
	_hub.setup(_player)
	_hub.visible = false
	_hub.chosen.connect(open)
	_hub.closing.connect(close)

	_holder = CenterContainer.new()
	_holder.set_anchors_preset(Control.PRESET_FULL_RECT)
	_holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(_holder)
	_turn = Control.new()
	_turn.set_anchors_preset(Control.PRESET_FULL_RECT)
	_turn.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_turn.draw.connect(_draw_turn)
	_root.add_child(_turn)

	_back = UITheme.button("<  Menu", _go_back, 118.0)
	_back.position = Vector2(18.0, 16.0)
	_back.custom_minimum_size.y = 34.0
	UITheme.font_size(_back, 17)
	_root.add_child(_back)
	# Every screen, and the wheel, can be closed with one press: top right,
	# big enough for a thumb.
	_close = UITheme.button("Close  X", close, 118.0)
	_close.custom_minimum_size.y = 34.0
	_close.tooltip_text = "Close (Esc)"
	UITheme.font_size(_close, 17)
	_root.add_child(_close)

	_hint = UITheme.label("", 14, UITheme.DIM)
	_hint.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_hint.offset_top = -30.0
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_root.add_child(_hint)

	_add("inventory", InventoryMenu.new())
	_add("crafting", CraftingMenu.new())
	_add("progression", ProgressionMenu.new())
	_add("attributes", CharacterMenu.new())
	_add("mastery", MasteryMenu.new())
	_add("talents", TalentMenu.new())
	_add("abilities", AbilitiesMenu.new())
	_add("class", ClassMenu.new())
	_add("professions", ProfessionsMenu.new())
	_add("journal", QuestBookMenu.new())
	_add("shop", ShopMenu.new())
	_add("quest_board", QuestBoardMenu.new())
	_add("bounty_board", BountyBoardMenu.new())
	_add("waystones", WaystoneMenu.new())
	_add("bed", BED_MENU.new())
	_add("weather_board", WEATHER_BOARD_MENU.new())
	_add("recruit", RecruitMenu.new())
	_add("workshop", WorkshopMenu.new())
	_add("codex", CodexMenu.new())
	_add("pets", PetsMenu.new())
	_add("relics", RelicsMenu.new())
	_add("museum", MuseumMenu.new())
	_add("teacher", TeacherMenu.new())
	_add("villager", VillagerMenu.new())
	_add("dice", DiceMenu.new())
	_add("furnace", FurnaceMenu.new())
	_add("crafting_table", CraftingTableMenu.new())
	_add("magic", MagicMenu.new())
	_add("evolution", EvolutionMenu.new())
	_add("build", BuildMenu.new())
	_add("wardrobe", WardrobeMenu.new())
	_add("storage", StorageMenu.new())
	_add("trophies", TrophyMenu.new())
	_add("projects", ProjectsMenu.new())
	_add("heartdeep", DeepMenu.new())
	_add("festival", FestivalMenu.new())
	_add("trade_board", TradeBoardMenu.new())
	_add("runes", RuneMenu.new())
	_add("titles", TitlesMenu.new())
	_add("clans", ClansMenu.new())
	_add("party", PartyMenu.new())
	Events.project_board_opened.connect(func(center: Vector2i) -> void:
		(_menus["projects"] as ProjectsMenu).center = center
		open("projects")
	)
	Events.trophy_stand_opened.connect(func(record: Dictionary) -> void:
		(_menus["trophies"] as TrophyMenu).stand = record
		open("trophies")
	)
	Events.screen_requested.connect(func(id: String) -> void:
		if id == "wheel":
			open_wheel()
		else:
			open(id)
	)
	get_viewport().size_changed.connect(_fit)
	Events.loot_opened.connect(func(container: Dictionary) -> void:
		(_menus["storage"] as StorageMenu).chest = container
		open("storage")
	)
	Events.storage_opened.connect(func(building: Dictionary) -> void:
		(_menus["storage"] as StorageMenu).chest = building
		open("storage")
	)
	Events.npc_interacted.connect(_on_npc_interacted)
	Events.furnace_opened.connect(func(record: Dictionary) -> void:
		(_menus["furnace"] as FurnaceMenu).record = record
		open("furnace")
	)
	_add("map", MapMenu.new())
	_add("log", LogMenu.new())
	_add("handbook", HandbookMenu.new())
	_add("dialogue", DialogueMenu.new())
	_add("cipher", CipherMenu.new())
	_add("echoes", EchoesMenu.new())
	_add("town", TownMenu.new())
	_add("pact", PactMenu.new())
	_add("pause", PauseMenu.new())
	_add("settings", SettingsMenu.new())


## Losing the window's focus pauses the game (Settings: pause when unfocused).
func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and GameSettings.pause_unfocused and _player != null and not is_open():
		var photo: Node = get_parent().get_node_or_null("PhotoMode")
		if photo and photo.active:
			return
		if not _player.is_dead():
			open("pause")


func is_open() -> bool:
	return _open_id != ""


func open_id() -> String:
	return _open_id


## The Menu's own page (what the menu key opens).
func hub() -> MenuHub:
	return _hub


func get_menu(id: String) -> GameMenu:
	return _menus[id]


## Opens one screen by id, alone.
func open(id: String) -> void:
	if _player.is_dead() or not _menus.has(id):
		return
	if id == "settings" and _open_id != "settings":
		_settings_back = "pause" if _open_id == "pause" else "wheel"
	# A screen not open yet shows where it opens on the Progression page.
	if locked_level(id) > 0:
		var page: ProgressionMenu = _menus["progression"]
		page.focus_id = SCREEN_FEATURES[id]
		id = "progression"
	_show(id)
	_menus[id].refresh()


func open_wheel() -> void:
	if not _player.is_dead():
		_show("wheel")


func open_quest_entry(id: String) -> void:
	open("journal")
	if _open_id == "journal":
		(_menus["journal"] as QuestBookMenu).open_entry(id)


func close() -> void:
	_open_id = ""
	visible = false
	var focused := get_viewport().gui_get_focus_owner()
	if focused:
		focused.release_focus()
	get_tree().paused = false


func _show(id: String) -> void:
	var changed: bool = id != _open_id
	_open_id = id
	_wheel.visible = false
	_side.visible = false
	_hub.visible = id == "wheel"
	for other in _menus:
		_menus[other].visible = other == id
	_back.visible = id != "wheel"
	_close.visible = id != "wheel"
	var back_target: String = _settings_back if id == "settings" else BACK.get(id, "wheel")
	_back.text = "<  Menu" if back_target == "wheel" else "<  Back" if back_target != "" else "x  Close"
	_hint.text = "%s  Close      1-0  Open a screen" % GameSettings.describe("toggle_menu").split(" / ")[0] if id == "wheel" else "Esc  Close"
	visible = true
	get_tree().paused = true
	if id != "wheel" and changed:
		# Screens ease in rather than snapping onto the screen.
		if _fade:
			_fade.kill()
		_holder.modulate.a = 0.0
		_fade = create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
		_fade.tween_property(_holder, "modulate:a", 1.0, 0.12)
		# ...and turn in like a book's page: its edge sweeps right to left.
		_turn_t = 0.0
		_fade.parallel().tween_method(func(t: float) -> void:
			_turn_t = t
			_turn.queue_redraw()
		, 0.0, 1.0, 0.26).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	_fit.call_deferred()


## The turning page: the part still to turn lies dim over the new screen,
## its edge a lit fold with a shadow under it, all in whole-pixel rects.
func _draw_turn() -> void:
	if _turn_t >= 1.0 or _open_id == "" or _open_id == "wheel" or not _menus.has(_open_id):
		return
	var menu: Control = _menus[_open_id]
	var area := Rect2(menu.get_global_rect().position - _turn.get_global_rect().position, menu.get_global_rect().size)
	if area.size.x < 8.0:
		return
	var edge := roundf(area.position.x + area.size.x * (1.0 - _turn_t))
	var top := roundf(area.position.y)
	var tall := roundf(area.size.y)
	var fade := 1.0 - _turn_t
	var under := UITheme.WELL
	under.a = 0.55 * fade
	_turn.draw_rect(Rect2(area.position.x, top, maxf(edge - area.position.x, 0.0), tall), under)
	var shade := UITheme.SHADE
	shade.a = 0.8 * fade
	_turn.draw_rect(Rect2(edge, top, 6.0, tall), shade)
	var lit := UITheme.GOLD
	lit.a = 0.7 * fade
	_turn.draw_rect(Rect2(edge - 2.0, top, 2.0, tall), lit)


func _draw_hardcore() -> void:
	if not Difficulty.hardcore:
		return
	var view := _hardcore_marks.size
	var t := Time.get_ticks_msec() / 1000.0
	# Crimson creeping in from the edges, in hard steps.
	for step in 6:
		var inset := step * 10.0
		var colour := Color(0.45, 0.02, 0.06, 0.16 - step * 0.025)
		_hardcore_marks.draw_rect(Rect2(inset, inset, view.x - inset * 2.0, view.y - inset * 2.0), colour, false, 10.0)
	EVIL_HEART.draw(_hardcore_marks, Vector2(view.x / 2.0, 30.0), 3, t)


func _process(_delta: float) -> void:
	if Difficulty.hardcore and is_open():
		_hardcore_marks.queue_redraw()
	# Screens can change size as they fill in; keep them inside the window.
	if is_open() and _open_id != "wheel":
		_fit()
		_place_buttons()


## The Back and Close buttons sit on the open window's top edge, just
## inside its corner vines, so they never cover the frame.
func _place_buttons() -> void:
	var menu: GameMenu = _menus[_open_id]
	var rect := menu.get_global_rect()
	if rect.size.x < 400.0:
		return
	var inset := 92.0 * _holder.scale.x
	var y := roundf(rect.position.y - _back.size.y / 2.0 - 2.0)
	_back.position = Vector2(roundf(rect.position.x + inset), y)
	_close.position = Vector2(roundf(rect.end.x - inset - _close.size.x), y)


## Where the Back button leads from the open screen.
func _go_back() -> void:
	var target: String = _settings_back if _open_id == "settings" else BACK.get(_open_id, "wheel")
	if target == "wheel":
		open_wheel()
	elif target == "":
		close()
	else:
		open(target)


## Shrinks a screen that is too big for the window (a large interface size
## on a small window) so nothing runs off the edge.
func _fit() -> void:
	if _holder == null or not is_open():
		return
	if _open_id == "wheel":
		_fit_wheel()
		return
	var menu: GameMenu = _menus[_open_id]
	# Clear of the Menu and Close buttons above (the plaque rises over the
	# window's top edge) and of the ribbon below.
	var room := _root.size - Vector2(32.0, 84.0)
	var need := menu.get_combined_minimum_size().max(menu.size)
	var scale_by := minf(1.0, minf(room.x / maxf(need.x, 1.0), room.y / maxf(need.y, 1.0)))
	if scale_by >= 0.999:
		_holder.pivot_offset = _root.size / 2.0
	else:
		# The holder grows to the menu's full size when the menu is bigger
		# than the screen, so its middle is no longer the screen's: pick the
		# pivot that lands the shrunk menu's middle on the screen's middle
		# (a little below it, clear of the top bar).
		var middle := _holder.size / 2.0
		var want := _root.size / 2.0 + Vector2(0.0, 28.0) - _holder.position
		_holder.pivot_offset = (want - middle * scale_by) / (1.0 - scale_by)
	_holder.scale = Vector2(scale_by, scale_by)


## A slim panel to the left of the wheel: every screen that is not on the
## wheel, one row each with its icon and a badge when something waits.
func _make_side_panel() -> PanelContainer:
	var panel := PanelContainer.new()
	panel.position = Vector2(26.0, 120.0)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 4)
	panel.add_child(box)
	var group := ""
	for screen in SCREENS:
		if not screen.get("side", false):
			continue
		if screen.get("group", "") != group:
			# A quiet heading over each group, so nine rows scan as three.
			group = screen["group"]
			var heading := UITheme.heading(group, 15)
			if box.get_child_count() > 0:
				var gap := Control.new()
				gap.custom_minimum_size = Vector2(0, 4)
				box.add_child(gap)
			box.add_child(heading)
		var row := Button.new()
		row.text = screen["title"]
		row.icon = MenuIcons.icon(screen["id"])
		row.expand_icon = false
		row.alignment = HORIZONTAL_ALIGNMENT_LEFT
		row.custom_minimum_size = Vector2(176.0, 34.0)
		row.add_theme_constant_override("icon_max_width", 22)
		UITheme.font_size(row, 16)
		row.tooltip_text = screen.get("text", "")
		var id: String = screen["id"]
		row.pressed.connect(func() -> void: open(id))
		UITheme.sounds(row)
		var badge := Label.new()
		badge.add_theme_color_override("font_color", Color(1.0, 0.6, 0.5))
		UITheme.font_size(badge, 15)
		badge.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
		badge.offset_left = -30.0
		badge.offset_right = -8.0
		badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(badge)
		_side_badges[id] = badge
		box.add_child(row)
	return panel


func _refresh_side() -> void:
	for id: String in _side_badges:
		var waiting := badge_for(id)
		var locked := locked_level(id)
		var badge := _side_badges[id] as Label
		badge.text = "Lv %d" % locked if locked > 0 else str(waiting) if waiting > 0 else ""
		badge.add_theme_color_override("font_color", UITheme.DIM if locked > 0 else Color(1.0, 0.6, 0.5))
		badge.offset_left = -64.0 if locked > 0 else -30.0
		var row := badge.get_parent() as Button
		if row:
			row.modulate = Color(0.62, 0.62, 0.66) if locked > 0 else Color.WHITE
	_fit_wheel()


## The wheel and its list beside it shrink together on a short screen (a
## phone, or a large interface size), so neither runs off the bottom.
func _fit_wheel() -> void:
	# The hub fits itself to the window (MenuHub._fit).
	pass


## The level a screen opens at while it is still locked, else 0.
func locked_level(id: String) -> int:
	var feature: String = SCREEN_FEATURES.get(id, "")
	if feature == "" or Unlocks.is_open(_player, feature):
		return 0
	return Unlocks.level_of(feature)


## How many things wait for the player on a screen (points to spend...).
func badge_for(id: String) -> int:
	if locked_level(id) > 0:
		return 0
	match id:
		"attributes":
			return _player.attributes.unspent
		"talents":
			return _player.leveling.talent_points
		"class":
			# A class to choose, points to spend in its tree, and the second
			# path once it opens.
			var waiting := maxi(_player.class_points_free(), 0)
			if _player.class_id == "adventurer" and _player.leveling.level >= HeroClasses.CHOICE_LEVEL:
				waiting += 1
			if _player.class_id != "adventurer" and _player.second_class == "" and _player.leveling.level >= HeroClasses.SECOND_CLASS_LEVEL:
				waiting += 1
			waiting += maxi(_player.second_points_free(), 0)
			return waiting
		"evolution":
			# The next stage is ready to be taken.
			if _player.evolution_path >= 0:
				return 1 if _player.evolution_blocked(_player.evolution_path) == "" else 0
			for path in EvolutionDB.paths(_player.race()).size():
				if _player.evolution_blocked(path) == "":
					return 1
			return 0
		"pets":
			var points := 0
			if _player.pets:
				for pet: Dictionary in _player.pets.pets:
					points += maxi(_player.pets.points_left(pet), 0)
			return points
		"inventory":
			return _player.inventory.fresh_count()
		"handbook":
			# Pages opened since they were last read.
			var book: Node = _player.get_parent().get_node_or_null("Handbook")
			return book.unread_count() if book else 0
		"pact":
			# Gates standing open in the world, waiting to be cleared.
			var gates: Node = _player.get_parent().get_node_or_null("Gates")
			return (gates.get("gates") as Array).size() if gates else 0
	return 0


## Everything waiting, across all screens: the number on the HUD's menu button.
func badge_total() -> int:
	var total := 0
	for screen in SCREENS:
		total += badge_for(screen["id"])
	return total


## Talking to someone opens their screen.
func _on_npc_interacted(npc: Node) -> void:
	# Someone in a story: their own conversation.
	if npc.kind == "story" and (npc.offer.get("talk") as Callable).is_valid():
		npc.attend(_player.global_position)
		(npc.offer["talk"] as Callable).call(npc)
		return
	if npc.kind == "festival":
		(_menus["festival"] as FestivalMenu).festival = npc.offer.get("festival", "harvest")
		open("festival")
		return
	if npc.kind == "master":
		(_menus["teacher"] as TeacherMenu).style = npc.offer.get("style", "fist")
		(_menus["teacher"] as TeacherMenu).master = npc.title_text
		open("teacher")
		return
	if npc.kind == "recruit":
		(_menus["recruit"] as RecruitMenu).offer = npc.offer
		open("recruit")
		return
	if npc.kind == "settler":
		# A blacksmith, alchemist or farmer at home: their workshop first,
		# with their wares (or basket) a button away.
		if Workshops.kind_of_role(npc.role) != "":
			var workshop := _menus["workshop"] as WorkshopMenu
			workshop.show_for(npc)
			workshop.on_wares = func() -> void:
				if npc.stock_kind != "":
					(_menus["shop"] as ShopMenu).npc = npc
					open("shop")
				else:
					close()
					(_player.get_parent().get_node("Settlers") as Settlers).talk(npc)
			open("workshop")
			return
		if npc.stock_kind != "":
			(_menus["shop"] as ShopMenu).npc = npc
			open("shop")
		else:
			(_player.get_parent().get_node("Settlers") as Settlers).talk(npc)
		return
	if npc.kind == "villager":
		if npc.villager_name != "":
			npc.attend(_player.global_position)
			(_menus["villager"] as VillagerMenu).npc = npc
			open("villager")
		else:
			Events.announcement.emit("", "\"%s\"" % npc.say_something())
		return
	if npc.kind == "merchant":
		(_menus["shop"] as ShopMenu).npc = npc
		open("shop")
	else:
		open("quest_board")


func _input(event: InputEvent) -> void:
	if _player == null:
		return
	var from_pad: bool = event is InputEventJoypadButton or event is InputEventJoypadMotion
	if event.is_action_pressed("ui_cancel") and not (from_pad and not is_open()):
		# (On a gamepad B is the dodge in play; it only backs out of menus.)
		if is_open():
			close()
		else:
			open("pause")
		get_viewport().set_input_as_handled()
	elif event.is_action_pressed("toggle_menu") and not get_viewport().gui_get_focus_owner() is LineEdit:
		if _open_id == "wheel":
			close()
		else:
			open_wheel()
		get_viewport().set_input_as_handled()
	elif _shortcut(event):
		get_viewport().set_input_as_handled()
	elif _open_id == "wheel" and (event is InputEventKey or from_pad) and event.is_pressed() and not event.is_echo() and _wheel_key(event):
		get_viewport().set_input_as_handled()
	elif is_open() and (event is InputEventKey or from_pad) and event.is_pressed() and get_viewport().gui_get_focus_owner() == null:
		# The first arrow or Tab press on a screen picks up its first control,
		# so every screen can be worked from the keyboard.
		for action: String in ["ui_focus_next", "ui_focus_prev", "ui_up", "ui_down", "ui_left", "ui_right"]:
			if event.is_action_pressed(action, true):
				var root := (_hub as Control) if _open_id == "wheel" else (_menus[_open_id] as Control)
				if UITheme.focus_first(root):
					get_viewport().set_input_as_handled()
				break


## A screen's own key: opens it, or closes it if it is the one showing.
func _shortcut(event: InputEvent) -> bool:
	if get_viewport().gui_get_focus_owner() is LineEdit:
		return false
	for action: String in SHORTCUTS:
		if InputMap.has_action(action) and event.is_action_pressed(action):
			if _open_id == SHORTCUTS[action]:
				close()
			elif not is_open() or _open_id == "wheel" or SHORTCUTS.values().has(_open_id):
				open(SHORTCUTS[action])
			return true
	return false


## The wheel from the keyboard: numbers open a wedge, the arrows step
## round it and Enter opens the lit one.
func _wheel_key(event: InputEvent) -> bool:
	if get_viewport().gui_get_focus_owner() != null:
		return false
	var key := event as InputEventKey
	if key and key.keycode >= KEY_0 and key.keycode <= KEY_9:
		_hub._press(MenuHub.MAIN[(key.keycode - KEY_1 + 10) % 10])
		return true
	return false


func _add(id: String, menu: GameMenu) -> void:
	menu.visible = false
	_holder.add_child(menu)
	menu.setup(_player)
	_menus[id] = menu
