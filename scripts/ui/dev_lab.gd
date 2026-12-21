class_name DevLab
extends CanvasLayer
## Dev test mode: a panel of buttons for trying everything in the game
## quickly. F9 opens and closes it while Dev mode is on (Settings >
## Gameplay); it never shows otherwise. The game keeps running behind it,
## so you can walk about and fight while it is open.
##
## Tabs:
##   Skills   try every one of the 52 kinds of ability at any tier, way and
##            rune; foes to try them on; ailments and reactions; Primed
##            marks; a full Ego bar (Unbound); the charge bank; charges.
##   Mobs     spawn any monster, animal, named foe or boss at a level and
##            rank, frozen if you like; a gallery of every monster in rows.
##   Areas    go to any kind of place, the nearest of any land, any level
##            of the world; set the time and the weather.
##   Animate  play every animation of the player, and of a monster.
##   Actions  strike, dash, parry, ride, every weapon, every ability for
##            free; god mode, endless stamina and mana, no cooldowns.
##   Perf     a live overlay (fps, frame times, draw calls, nodes), a ten
##            second benchmark, crowds of monsters, time speed.
##   States   save a test state (your level, the gear you wear and where
##            you stand) and load it again in one click.
##   Balance  damage per second dealt and taken, a time-to-kill test, the
##            numbers of the nearest monster against yours.
##
## What it changes in the world (levels, items, gold) is saved like
## anything else, so test on a spare world. Its own switches are not saved.

const TABS: Array[String] = ["Skills", "Mobs", "Areas", "Animate", "Actions", "States", "Perf", "Balance"]
## Test states (the States tab): saved on this computer, at most this many.
const STATES_PATH := "user://dev_states.json"
const MOST_STATES := 10
const PANEL_WIDTH := 500.0
const LIVE_EVERY := 0.25
## Monsters in one page of the gallery, and how they are laid out.
const GALLERY_PAGE := 20
const GALLERY_COLUMNS := 5
const GALLERY_STEP := Vector2(110, 100)
## How far back the damage-per-second meter looks, in seconds.
const DPS_WINDOW := 5.0
const BENCHMARK_SECONDS := 10.0
const LEVEL_ZONES: Array[int] = [1, 10, 25, 50, 100, 150, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200]
const PLAYER_LEVELS: Array[int] = [1, 10, 50, 100, 200, 300, 500, 700, 900, 1200]
const TIME_SCALES: Array[float] = [0.1, 0.25, 0.5, 1.0, 2.0, 4.0]
const CROWDS: Array[int] = [25, 50, 100, 200]
## Open-world lands the biome finder can look for.
const LANDS: Array[int] = [
	TerrainTiles.Type.DEAD_GRASS, TerrainTiles.Type.DARK_GRASS, TerrainTiles.Type.MUD, TerrainTiles.Type.BOG, TerrainTiles.Type.ASH,
	TerrainTiles.Type.SNOW, TerrainTiles.Type.FROSTPINE, TerrainTiles.Type.SALT, TerrainTiles.Type.THORN, TerrainTiles.Type.CRIMSON,
	TerrainTiles.Type.FUNGAL, TerrainTiles.Type.TAR, TerrainTiles.Type.SAND, TerrainTiles.Type.CINDER, TerrainTiles.Type.VOIDSCAR,
	TerrainTiles.Type.ROCK, TerrainTiles.Type.PEAK, TerrainTiles.Type.SHALLOW_WATER,
]
const RANK_NAMES: Array[String] = ["normal", "elite", "champion", "miniboss", "boss"]
const RANK_VALUES: Array = [Enemy.Rank.NORMAL, Enemy.Rank.ELITE, Enemy.Rank.CHAMPION, Enemy.Rank.MINIBOSS, Enemy.Rank.BOSS]

static var open_now := false
## Switches that last until the game is closed (never saved).
static var endless_resources := false
static var no_cooldowns := false
static var spawn_frozen := false
## 0: at the player's level.
static var spawn_level := 0
static var spawn_rank := 0
static var spawn_count := 1
static var chosen_mob := "husk"
static var overlay_on := false
## The Skills tab: the tier (0: yours), way (-1 its own, 0 none, 1 or 2)
## and rune ("?" its own, "" none) every cast from it uses.
static var skill_tier := 4
static var skill_way := -1
static var skill_rune := "?"

var _main: Node
var _player: Player
var _world: World
var _console: DevConsole
var _spawner: EnemySpawner
var _tab := 0
var _panel: PanelContainer
var _tab_buttons: Array[Button] = []
var _status: Label
var _content: VBoxContainer
var _scroll: ScrollContainer
var _live: Label
var _live_fill: Callable
var _live_left := 0.0
var _search := ""
var _list: HFlowContainer
var _hover_set := false
var _sequence := 0

## Monsters this panel made for the gallery and for crowds (freed, never
## killed, so they leave no loot).
var _gallery: Array = []
var _gallery_page := 0
var _crowd: Array = []
## The monster whose animations the Animate tab plays.
var _anim_target: Enemy

## [msec, amount] of each blow dealt and taken, for the meters.
var _dealt: Array = []
var _taken: Array = []
var _dealt_total := 0.0
var _taken_total := 0.0
var _hits := 0
var _biggest := 0.0
var _meter_since := 0
var _track_left := 0.0

## The time-to-kill test: its target, when the first blow landed, the result.
var _ttk_target: Enemy
var _ttk_started := 0
var _ttk_hits := 0
var _ttk_result := ""
## A target that is healed after every blow: endless practice.
var _endless: Array = []

## The performance overlay and benchmark.
var _overlay: Control
var _overlay_lines: PackedStringArray = []
var _fps_history: PackedFloat32Array = []
var _bench_left := 0.0
var _bench_frames: PackedFloat32Array = []
var _bench_draws := 0.0
var _bench_result := ""
var _overlay_left := 0.0


func setup(main: Node) -> void:
	_main = main
	_player = main.get_node("Player")
	_world = main.get_node("World")
	_console = main.get_node_or_null("DevConsole")
	_spawner = main.get_node("Enemies")
	layer = 96
	process_mode = Node.PROCESS_MODE_ALWAYS
	_build()
	_player.health.damaged.connect(func(amount: float) -> void:
		_taken.append([Time.get_ticks_msec(), amount])
		_taken_total += amount)
	_meter_since = Time.get_ticks_msec()
	_close()


# --- the panel --------------------------------------------------------------

func _build() -> void:
	_overlay = Control.new()
	_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	_overlay.draw.connect(_draw_overlay)
	add_child(_overlay)
	_panel = PanelContainer.new()
	_panel.theme = UITheme.get_theme()
	var plate := StyleBoxFlat.new()
	plate.bg_color = Color(0.04, 0.035, 0.03, 0.9)
	plate.border_color = Color(0.95, 0.76, 0.3, 0.6)
	plate.set_border_width_all(2)
	plate.set_content_margin_all(10)
	_panel.add_theme_stylebox_override("panel", plate)
	_panel.anchor_left = 1.0
	_panel.anchor_right = 1.0
	_panel.anchor_bottom = 1.0
	_panel.offset_left = -PANEL_WIDTH - 12.0
	_panel.offset_right = -12.0
	_panel.offset_top = 56.0
	_panel.offset_bottom = -56.0
	add_child(_panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	_panel.add_child(box)
	var top := HBoxContainer.new()
	box.add_child(top)
	var title := UITheme.label("Dev test mode", 18, UITheme.ON_WORLD_GOLD)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(title)
	top.add_child(_button("Close (F9)", _close))
	var tabs := HFlowContainer.new()
	tabs.add_theme_constant_override("h_separation", 4)
	tabs.add_theme_constant_override("v_separation", 4)
	box.add_child(tabs)
	for index in TABS.size():
		var tab := _button(TABS[index], func() -> void: _show_tab(index))
		tab.toggle_mode = true
		tabs.add_child(tab)
		_tab_buttons.append(tab)
	_status = UITheme.label("", 14, UITheme.ON_WORLD_DIM)
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_status)
	_scroll = ScrollContainer.new()
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(_scroll)
	_content = VBoxContainer.new()
	_content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_content.add_theme_constant_override("separation", 6)
	_scroll.add_child(_content)


func _unhandled_key_input(event: InputEvent) -> void:
	if not GameSettings.dev_mode or ChatBox.typing:
		return
	if event.is_action_pressed("dev_lab"):
		get_viewport().set_input_as_handled()
		if open_now:
			_close()
		else:
			open()


func open() -> void:
	open_now = true
	_panel.visible = true
	_show_tab(_tab)


func _close() -> void:
	open_now = false
	_panel.visible = false
	_release_hover()
	_sequence += 1


func _show_tab(index: int) -> void:
	_tab = index
	for i in _tab_buttons.size():
		_tab_buttons[i].set_pressed_no_signal(i == index)
	for child in _content.get_children():
		child.queue_free()
	_live = null
	_live_fill = Callable()
	_list = null
	_search = ""
	_scroll.scroll_vertical = 0
	match TABS[index]:
		"Skills": _build_skills()
		"Mobs": _build_mobs()
		"Areas": _build_areas()
		"Animate": _build_animate()
		"Actions": _build_actions()
		"States": _build_states()
		"Perf": _build_perf()
		"Balance": _build_balance()
	_refresh_live()


func _process(delta: float) -> void:
	if not GameSettings.dev_mode:
		# Off in Settings: nothing of it runs, and nothing shows.
		if open_now:
			_close()
		if overlay_on:
			overlay_on = false
			_overlay.queue_redraw()
		return
	_track_damage(delta)
	_keep_switches()
	_keep_endless()
	_update_benchmark(delta)
	_update_overlay()
	if not open_now:
		return
	_keep_hover()
	_live_left -= delta
	if _live_left <= 0.0:
		_live_left = LIVE_EVERY
		_refresh_live()


## While the mouse is over the panel its clicks are the panel's, not swings.
func _keep_hover() -> void:
	var over := _panel.get_global_rect().has_point(_panel.get_global_mouse_position())
	if over:
		HudMenuButton.hovered = true
		_hover_set = true
	elif _hover_set:
		_release_hover()


func _release_hover() -> void:
	if _hover_set:
		HudMenuButton.hovered = false
		_hover_set = false


func _refresh_live() -> void:
	if _live != null and _live_fill.is_valid():
		_live.text = str(_live_fill.call())


func _say(text: String, good: bool = true) -> void:
	_status.text = text
	_status.add_theme_color_override("font_color", UITheme.ON_WORLD_GOOD if good else UITheme.ON_WORLD_BAD)


# --- small builders ---------------------------------------------------------

func _button(text: String, action: Callable, width: float = 0.0) -> Button:
	var button := Button.new()
	button.text = text
	button.focus_mode = Control.FOCUS_NONE
	button.custom_minimum_size = Vector2(width, 28.0)
	button.add_theme_font_size_override("font_size", 14)
	button.pressed.connect(action)
	return button


func _switch(text: String, on: bool, action: Callable) -> Button:
	var button := _button(text, func() -> void: pass)
	button.toggle_mode = true
	button.set_pressed_no_signal(on)
	button.toggled.connect(action)
	return button


func _heading(text: String) -> void:
	_content.add_child(UITheme.label(text, 16, UITheme.ON_WORLD_HEADING))


func _note(text: String) -> void:
	var line := UITheme.label(text, 14, UITheme.ON_WORLD_DIM)
	line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	line.custom_minimum_size.x = PANEL_WIDTH - 40.0
	_content.add_child(line)


func _flow() -> HFlowContainer:
	var flow := HFlowContainer.new()
	flow.add_theme_constant_override("h_separation", 4)
	flow.add_theme_constant_override("v_separation", 4)
	_content.add_child(flow)
	return flow


func _live_label(fill: Callable) -> void:
	_live = UITheme.label("", 14, UITheme.ON_WORLD)
	_live.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_live.custom_minimum_size.x = PANEL_WIDTH - 40.0
	_content.add_child(_live)
	_live_fill = fill


func _search_box(hint: String, fill_list: Callable) -> void:
	var box := LineEdit.new()
	box.placeholder_text = hint
	box.clear_button_enabled = true
	box.add_theme_font_size_override("font_size", 14)
	# While it is typed in, the keys are words, not steps.
	box.focus_entered.connect(func() -> void: ChatBox.typing = true)
	box.focus_exited.connect(func() -> void: ChatBox.typing = false)
	box.text_submitted.connect(func(_text: String) -> void: box.release_focus())
	box.text_changed.connect(func(text: String) -> void:
		_search = text.strip_edges().to_lower()
		fill_list.call())
	_content.add_child(box)


func _matches(words: String) -> bool:
	return _search == "" or _search in words.to_lower()


func _guest_blocked() -> bool:
	if Net.is_guest():
		_say("Only the host can do that in a shared game.", false)
		return true
	return false


func _here() -> Vector2i:
	return _world.world_to_cell(_player.global_position)


func _level_for_spawn() -> int:
	return clampi(spawn_level if spawn_level > 0 else _player.leveling.level, 1, Leveling.MAX_LEVEL)


# --- Mobs -------------------------------------------------------------------

func _build_mobs() -> void:
	_heading("Spawn settings")
	_live_label(func() -> String:
		return "Level %s · %s · %d at a time%s · picked: %s" % [
			str(spawn_level) if spawn_level > 0 else "yours (%d)" % _player.leveling.level,
			RANK_NAMES[spawn_rank], spawn_count, " · frozen" if spawn_frozen else "",
			str(EnemyDB.ENEMIES.get(chosen_mob, {}).get("name", chosen_mob))])
	var levels := _flow()
	levels.add_child(_button("Your level", func() -> void: spawn_level = 0))
	for step: int in [-100, -10, -1, 1, 10, 100]:
		levels.add_child(_button(("%+d" % step), func() -> void:
			spawn_level = clampi((spawn_level if spawn_level > 0 else _player.leveling.level) + step, 1, Leveling.MAX_LEVEL)))
	var ranks := _flow()
	for index in RANK_NAMES.size():
		ranks.add_child(_button(RANK_NAMES[index].capitalize(), func() -> void: spawn_rank = index))
	var counts := _flow()
	for count: int in [1, 3, 5, 10]:
		counts.add_child(_button("x%d" % count, func() -> void: spawn_count = count))
	counts.add_child(_switch("Frozen (no AI)", spawn_frozen, func(on: bool) -> void: spawn_frozen = on))
	_heading("Monsters near you")
	var near := _flow()
	near.add_child(_button("Kill all near", func() -> void: _run_console("kill 40")))
	near.add_child(_button("Freeze all", func() -> void: _freeze_all(true)))
	near.add_child(_button("Unfreeze all", func() -> void: _freeze_all(false)))
	near.add_child(_button("Remove spawned", _clear_spawned))
	_heading("Gallery")
	_note("Lines up every monster and animal, frozen, %d to a page, above you. Walk among them to see their art; the Animate tab plays their animations." % GALLERY_PAGE)
	var gallery := _flow()
	gallery.add_child(_button("Show page 1", func() -> void: _show_gallery(0)))
	gallery.add_child(_button("Next page", func() -> void: _show_gallery(_gallery_page + 1)))
	gallery.add_child(_button("Clear gallery", _clear_gallery))
	_heading("Spawn")
	_note("Click a name to spawn it with the settings above (it also becomes the picked monster for crowds and the time-to-kill test).")
	_search_box("search monsters, named foes, bosses", _fill_mob_list)
	_list = _flow()
	_fill_mob_list()


func _fill_mob_list() -> void:
	if _list == null:
		return
	for child in _list.get_children():
		child.queue_free()
	var ids: Array = EnemyDB.ENEMIES.keys()
	ids.sort()
	for id: String in ids:
		var data: Dictionary = EnemyDB.ENEMIES[id]
		var name_shown := str(data.get("name", id)) + (" (animal)" if data.has("wild") else "")
		if _matches(name_shown + " " + id):
			_list.add_child(_button(name_shown, func() -> void: _spawn_mob(id)))
	for named: String in MinibossDB.NAMED:
		var title := str(MinibossDB.NAMED[named]["name"])
		if _matches(title + " " + named + " named"):
			_list.add_child(_button("★ " + title, func() -> void: _spawn_named(named)))
	for boss: String in BossDB.BOSSES:
		var boss_name := str(BossDB.BOSSES[boss]["name"])
		if _matches(boss_name + " " + boss + " boss"):
			_list.add_child(_button("Boss: " + boss_name, func() -> void: _run_console("boss %s %d" % [boss, _level_for_spawn()])))
			_list.add_child(_button("Arena", func() -> void: _run_console("arena %s %d" % [boss, _level_for_spawn()])))


func _spawn_mob(id: String) -> void:
	if _guest_blocked():
		return
	chosen_mob = id
	var level := _level_for_spawn()
	var spawned := spawn_monsters(id, level, spawn_rank, spawn_count, spawn_frozen)
	_say("Spawned %d %s, level %d%s." % [spawned.size(), str(EnemyDB.ENEMIES[id].get("name", id)), level, ", frozen" if spawn_frozen else ""])


## Spawns `count` of a monster round the player. Returns them.
func spawn_monsters(id: String, level: int, rank_index: int, count: int, frozen: bool, distance: float = 110.0) -> Array[Enemy]:
	var made: Array[Enemy] = []
	if not EnemyDB.ENEMIES.has(id):
		return made
	var rank: Enemy.Rank = RANK_VALUES[clampi(rank_index, 0, RANK_VALUES.size() - 1)]
	for i in count:
		var at := _player.global_position + Vector2.from_angle(TAU * i / maxf(count, 1.0) - PI / 2.0) * (distance + 14.0 * (i % 3))
		var enemy := _spawner.spawn_at(at, level, rank, id)
		if enemy == null:
			continue
		enemy.dormant = frozen
		made.append(enemy)
		_crowd.append(enemy)
	if not made.is_empty():
		_anim_target = made[made.size() - 1]
	return made


func _spawn_named(named: String) -> void:
	if _guest_blocked():
		return
	var enemy: Enemy = _spawner.call("_spawn_named", named, _player.global_position + Vector2(0, -120), _level_for_spawn())
	if enemy:
		enemy.dormant = spawn_frozen
		_crowd.append(enemy)
		_anim_target = enemy
	_say("Spawned %s." % str(MinibossDB.NAMED[named]["name"]))


func _freeze_all(frozen: bool) -> void:
	var changed := 0
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy and enemy.state != Enemy.State.DEAD and enemy.global_position.distance_to(_player.global_position) < 1600.0:
			enemy.dormant = frozen
			enemy.velocity = Vector2.ZERO
			changed += 1
	_say("%s %d monsters." % ["Froze" if frozen else "Woke", changed])


func _clear_spawned() -> void:
	var removed := 0
	for enemy in _crowd:
		if is_instance_valid(enemy):
			(enemy as Node).queue_free()
			removed += 1
	_crowd.clear()
	_endless.clear()
	_clear_gallery()
	_say("Removed %d spawned monsters." % removed)


func _show_gallery(page: int) -> void:
	if _guest_blocked():
		return
	_clear_gallery()
	var ids: Array = EnemyDB.ENEMIES.keys()
	ids.sort()
	@warning_ignore("integer_division")
	var pages := (ids.size() + GALLERY_PAGE - 1) / GALLERY_PAGE
	_gallery_page = posmod(page, maxi(pages, 1))
	var first := _gallery_page * GALLERY_PAGE
	var origin := _player.global_position + Vector2(-GALLERY_STEP.x * (GALLERY_COLUMNS - 1) / 2.0, -GALLERY_STEP.y * 4.5)
	var shown := PackedStringArray()
	for index in range(first, mini(first + GALLERY_PAGE, ids.size())):
		var id: String = ids[index]
		var slot := index - first
		@warning_ignore("integer_division")
		var at := origin + Vector2(GALLERY_STEP.x * (slot % GALLERY_COLUMNS), GALLERY_STEP.y * (slot / GALLERY_COLUMNS))
		var enemy := _spawner.spawn_at(at, _level_for_spawn(), Enemy.Rank.NORMAL, id)
		if enemy:
			enemy.dormant = true
			_gallery.append(enemy)
			shown.append(str(EnemyDB.ENEMIES[id].get("name", id)))
	if not _gallery.is_empty():
		_anim_target = _gallery[0] as Enemy
	_say("Gallery page %d of %d: %s." % [_gallery_page + 1, pages, ", ".join(shown)])


func _clear_gallery() -> void:
	for enemy in _gallery:
		if is_instance_valid(enemy):
			(enemy as Node).queue_free()
	_gallery.clear()


# --- Areas ------------------------------------------------------------------

func _build_areas() -> void:
	_live_label(func() -> String:
		var here := _here()
		return "You: tile %d, %d · %s · land level %d (area %s) · %d tiles out" % [here.x, here.y,
			TerrainTiles.display_name(_world.generator.tile_type_at(here)), _world.generator.enemy_level_at(here),
			WorldGenerator.range_text(_world.generator.enemy_range_at(here)), roundi(Vector2(here).length())])
	_heading("Quick")
	var quick := _flow()
	for where: String in ["spawn", "home", "waypoint", "village"]:
		quick.add_child(_button(where.capitalize(), func() -> void: _run_console("tp " + where)))
	_heading("Places (the nearest of each)")
	var places := _flow()
	if _console:
		for kind: String in _console.place_kinds():
			places.add_child(_button(str(Structures.SITE_NAMES.get(kind, kind.capitalize())), func() -> void: _run_console("tp " + kind)))
		for kind: String in ["altar", "sky_shrine", "heart_chamber", "orphanage"]:
			if not Structures.SITE_NAMES.has(kind):
				places.add_child(_button(kind.capitalize(), func() -> void: _run_console("tp " + kind)))
	_heading("Lands (the nearest of each)")
	var lands := _flow()
	for land: int in LANDS:
		lands.add_child(_button(TerrainTiles.display_name(land), func() -> void: _go_to_land(land)))
	_heading("World level (straight out from the start)")
	var zones := _flow()
	zones.add_child(_button("My level", func() -> void: _go_to_level(_player.leveling.level)))
	for level: int in LEVEL_ZONES:
		zones.add_child(_button(str(level), func() -> void: _go_to_level(level)))
	_heading("Time")
	var times := _flow()
	for time: String in ["dawn", "morning", "noon", "dusk", "night", "midnight"]:
		times.add_child(_button(time.capitalize(), func() -> void: _run_console("time " + time)))
	_heading("Weather")
	var weathers := _flow()
	weathers.add_child(_button("Clear", func() -> void: _run_console("weather clear")))
	weathers.add_child(_button("Back to the sky's", func() -> void: _run_console("weather auto")))
	for kind: String in Atmosphere.WEATHERS:
		weathers.add_child(_button(kind, func() -> void: _run_console("weather " + kind)))


## The nearest tile of a land, looked for in rings out to about 2,400
## tiles; null if none.
func find_land(type: int) -> Variant:
	var generator := _world.generator
	var here := _here()
	if generator.tile_type_at(here) == type:
		return here
	for radius in range(24, 2400, 24):
		var steps := maxi(8, int(TAU * radius / 24.0))
		var best: Variant = null
		for index in steps:
			var cell := here + Vector2i((Vector2.from_angle(TAU * index / steps) * radius).round())
			if generator.tile_type_at(cell) == type:
				best = cell
				break
		if best != null:
			return best
	return null


func _go_to_land(type: int) -> void:
	var found: Variant = find_land(type)
	if found == null:
		_say("No %s within 2,400 tiles." % TerrainTiles.display_name(type), false)
		return
	var cell: Vector2i = found
	if not type in TerrainTiles.WATER:
		cell = _world.generator.find_walkable_near(cell)
	_teleport_cell(cell)
	_say("%s at %d, %d (%d tiles away)." % [TerrainTiles.display_name(type), cell.x, cell.y, roundi(Vector2(cell - _here()).length())])


func _go_to_level(level: int) -> void:
	var heading := Vector2(_here()).normalized() if Vector2(_here()).length() > 50.0 else Vector2.RIGHT
	var cell := _world.generator.find_walkable_near(Vector2i((heading * WorldGenerator.distance_for_level(level)).round()))
	_teleport_cell(cell)
	_say("Out to where the land is about level %d: here it is %d (area %s)." % [level, _world.generator.enemy_level_at(cell),
		WorldGenerator.range_text(_world.generator.enemy_range_at(cell))])


func _teleport_cell(cell: Vector2i) -> void:
	if _console:
		_console.teleport(_world.cell_to_world(cell))


# --- Animate ----------------------------------------------------------------

func _build_animate() -> void:
	_live_label(func() -> String:
		if is_instance_valid(_anim_target):
			return "Monster: %s (level %d)%s" % [_anim_target.display_name, _anim_target.level, ", frozen" if _anim_target.dormant else ""]
		return "Monster: none picked (spawn one, or press Nearest monster).")
	_heading("Player")
	var whole := _flow()
	whole.add_child(_button("Play all, one by one", _play_all_player))
	whole.add_child(_button("Stop", func() -> void: _sequence += 1))
	var rows := _flow()
	for row: Dictionary in PlayerAnimator.ROWS:
		var animation_name := str(row["name"])
		rows.add_child(_button(animation_name, func() -> void:
			var seconds := _player.dev_preview_animation(animation_name)
			_say("Player: %s (%.1f s)." % [animation_name, seconds], seconds > 0.0)))
	_heading("Monster")
	var pick := _flow()
	pick.add_child(_button("Nearest monster", _pick_nearest))
	pick.add_child(_button("Freeze it", func() -> void:
		if is_instance_valid(_anim_target):
			_anim_target.dormant = true))
	pick.add_child(_button("Play all, one by one", _play_all_monster))
	if is_instance_valid(_anim_target):
		var names := _anim_target.dev_animations()
		names.sort()
		var monster_rows := _flow()
		for animation_name in names:
			monster_rows.add_child(_button(animation_name, func() -> void:
				if is_instance_valid(_anim_target):
					var seconds := _anim_target.dev_preview(animation_name)
					_say("%s: %s (%.1f s)." % [_anim_target.display_name, animation_name, seconds], seconds > 0.0)))
	_note("Freeze a monster first, or its own moves take over between animations.")


func _pick_nearest() -> void:
	var best: Enemy = null
	var best_distance := INF
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy and enemy.state != Enemy.State.DEAD:
			var distance := enemy.global_position.distance_to(_player.global_position)
			if distance < best_distance:
				best_distance = distance
				best = enemy
	_anim_target = best
	if best == null:
		_say("No monster near. Spawn one in Mobs.", false)
	_show_tab(_tab)


func _play_all_player() -> void:
	_sequence += 1
	var mine := _sequence
	for row: Dictionary in PlayerAnimator.ROWS:
		if mine != _sequence or not is_instance_valid(_player):
			return
		var animation_name := str(row["name"])
		var seconds := _player.dev_preview_animation(animation_name, 1.6 if bool(row["loop"]) else 0.0)
		_say("Player: %s." % animation_name)
		await get_tree().create_timer(maxf(seconds, 0.2), true, false, true).timeout
	_say("Played every player animation.")


func _play_all_monster() -> void:
	if not is_instance_valid(_anim_target):
		_say("Pick a monster first.", false)
		return
	_sequence += 1
	var mine := _sequence
	_anim_target.dormant = true
	var names := _anim_target.dev_animations()
	for animation_name in names:
		if mine != _sequence or not is_instance_valid(_anim_target):
			return
		var seconds := _anim_target.dev_preview(animation_name, 0.0)
		_say("%s: %s." % [_anim_target.display_name, animation_name])
		await get_tree().create_timer(maxf(seconds, 0.2), true, false, true).timeout
	_say("Played every animation of the monster.")


# --- Actions ----------------------------------------------------------------

func _build_actions() -> void:
	_heading("Switches")
	var switches := _flow()
	switches.add_child(_switch("God mode", DevConsole.god, func(on: bool) -> void: _run_console("god " + ("on" if on else "off"))))
	switches.add_child(_switch("Endless stamina and mana", endless_resources, func(on: bool) -> void: endless_resources = on))
	switches.add_child(_switch("No cooldowns", no_cooldowns, func(on: bool) -> void: no_cooldowns = on))
	switches.add_child(_switch("Every feature open", Unlocks.everything_open, func(on: bool) -> void: _run_console("unlock " + ("all" if on else "off"))))
	switches.add_child(_button("Heal", func() -> void: _run_console("heal")))
	_heading("Moves (aimed at the mouse)")
	var moves := _flow()
	moves.add_child(_button("Strike", func() -> void:
		if _player.state == Player.State.MOVE:
			_player.attack(_player.aim_direction())))
	moves.add_child(_button("Dash", func() -> void: _say("Dashed." if _player.dev_dash() else "Cannot dash now (busy or out of stamina).", true)))
	moves.add_child(_button("Parry", func() -> void: _say("Parry raised." if _player.dev_parry() else "Cannot parry now.", true)))
	moves.add_child(_button("Flinch", _player.dev_flinch))
	moves.add_child(_button("Eat", func() -> void: _player.dev_eat(Item.create("berry_tart", 1))))
	moves.add_child(_button("Fly / land", func() -> void:
		if not _player.flight_unlocked:
			_say("Flight is not won on this character yet (the Sky Shrine's trial).", false)
			return
		_player.toggle_flight()))
	moves.add_child(_button("Boat", func() -> void:
		var problem := _player.board_boat()
		_say(problem if problem != "" else "Afloat.", problem == "")))
	_heading("Injuries (real damage; heal or regenerate to watch them close)")
	var hurts := _flow()
	for kind: String in ["slash", "claw", "bite", "stab", "blunt", "burn", "frost", "acid", "hex", "shock"]:
		hurts.add_child(_button(kind.capitalize(), func() -> void: _player.dev_wound(kind, 0.12, 1 if randf() < 0.5 else -1)))
	var sizes := _flow()
	sizes.add_child(_button("Scratch 2%", func() -> void: _player.dev_wound("slash", 0.02)))
	sizes.add_child(_button("Deep cut 20%", func() -> void: _player.dev_wound("slash", 0.2)))
	sizes.add_child(_button("Grievous bite 30%", func() -> void: _player.dev_wound("bite", 0.3, -1)))
	sizes.add_child(_button("Venom bite 10%", func() -> void: _player.dev_wound("bite", 0.1, 1, "poison")))
	sizes.add_child(_button("Bleed", func() -> void: _player.apply_status("bleed", 4.0, _player.health.max_health * 0.02)))
	sizes.add_child(_button("Heal 25%", func() -> void: _player.health.heal(_player.health.max_health * 0.25)))
	_heading("Ride")
	var rides := _flow()
	for id: String in Mount.MOUNTS:
		rides.add_child(_button(str(Mount.MOUNTS[id]["name"]), func() -> void:
			_player.dismount()
			var problem := _player.ride(id)
			_say(problem if problem != "" else "Riding.", problem == "")))
	rides.add_child(_button("Dismount", _player.dismount))
	_heading("Weapons (made at your level and put in hand)")
	var weapons := _flow()
	var weapon_ids: Array = []
	for id: String in ItemDB.ITEMS:
		var data: Dictionary = ItemDB.ITEMS[id]
		if data.get("weapon", null) is Dictionary and data.has("slot") and str((data["weapon"] as Dictionary).get("type", "")) != "unarmed":
			weapon_ids.append(id)
	weapon_ids.sort_custom(func(a: String, b: String) -> bool:
		var type_a := str(ItemDB.ITEMS[a]["weapon"]["type"])
		var type_b := str(ItemDB.ITEMS[b]["weapon"]["type"])
		return type_a < type_b if type_a != type_b else a < b)
	for id: String in weapon_ids:
		weapons.add_child(_button(str(ItemDB.ITEMS[id].get("name", id)), func() -> void: _equip_weapon(id)))
	_heading("Abilities (free: no cost, no cooldown, no mastery)")
	_note("Weapon moves cast with whatever is in hand, so put the right weapon in hand to see them as meant. Tier: what you have, at least I.")
	_search_box("search abilities (weapon, class, school, universal...)", _fill_ability_list)
	_list = _flow()
	_fill_ability_list()


func _fill_ability_list() -> void:
	if _list == null:
		return
	for child in _list.get_children():
		child.queue_free()
	var ids: Array = AbilityDB.ABILITIES.keys()
	ids.sort_custom(func(a: String, b: String) -> bool: return _ability_group(a) + a < _ability_group(b) + b)
	var shown := 0
	for id: String in ids:
		var ability: Dictionary = AbilityDB.ABILITIES[id]
		var label := "%s · %s" % [str(ability.get("name", id)), _ability_group(id)]
		if not _matches(label + " " + id):
			continue
		shown += 1
		_list.add_child(_button(label, func() -> void:
			var cast := _player.abilities.dev_cast(id)
			_say(("Cast %s." % str(ability.get("name", id))) if cast else "Busy: wait until the last move ends.", cast)))
	if shown == 0:
		_list.add_child(UITheme.label("No ability matches.", 14, UITheme.ON_WORLD_DIM))


func _ability_group(id: String) -> String:
	var ability: Dictionary = AbilityDB.ABILITIES[id]
	if ability.has("school"):
		return "magic: " + str(ability["school"])
	if ability.has("class"):
		return "class: " + str(ability["class"])
	if ability.get("universal", false):
		return "universal"
	if ability.has("style"):
		return "style: " + str(ability["style"])
	if ability.has("weapon_item"):
		return "weapon: " + str(ItemDB.ITEMS.get(str(ability["weapon_item"]), {}).get("name", ability["weapon_item"]))
	return "other"


func _equip_weapon(id: String) -> void:
	var was := Unlocks.everything_open
	Unlocks.everything_open = true
	var item := LootGenerator.make_equipment(_player.leveling.level, 1, id)
	Unlocks.everything_open = was
	if item == null:
		_say("Could not make %s." % id, false)
		return
	if not _player.inventory.add(item):
		_say("No room in the bag.", false)
		return
	var problem := _player.equipment.equip(item)
	if problem != "":
		_say("%s is in your bag: %s" % [item.display_name(), problem], false)
		return
	_say("In hand: %s." % item.display_name())


func _keep_switches() -> void:
	if not is_instance_valid(_player):
		return
	if endless_resources:
		if _player.stamina.current < _player.stamina.max_value:
			_player.stamina.fill()
		if _player.mana.current < _player.mana.max_value:
			_player.mana.fill()
	if no_cooldowns and not _player.abilities.cooldowns.is_empty():
		_player.abilities.cooldowns.clear()
		_player.abilities.changed.emit()


# --- Skills -----------------------------------------------------------------

func _build_skills() -> void:
	_note("Every kind of ability, cast for free at the tier, way and rune picked here. Open the Abilities screen (M for the menu, then Abilities) to see each move's kind, its way at tier III and its rune slot.")
	var switches := _flow()
	switches.add_child(_switch("God mode", DevConsole.god, func(on: bool) -> void: _run_console("god " + ("on" if on else "off"))))
	switches.add_child(_switch("Endless stamina and mana", endless_resources, func(on: bool) -> void: endless_resources = on))
	switches.add_child(_switch("No cooldowns", no_cooldowns, func(on: bool) -> void: no_cooldowns = on))
	_heading("Foes to try them on")
	var foes := _flow()
	foes.add_child(_button("5 weak foes", func() -> void: _skill_foes(5, Enemy.Rank.NORMAL, false)))
	foes.add_child(_button("5 frozen foes", func() -> void: _skill_foes(5, Enemy.Rank.NORMAL, true)))
	foes.add_child(_button("An elite", func() -> void: _skill_foes(1, Enemy.Rank.ELITE, false)))
	foes.add_child(_button("A boss", func() -> void: _skill_foes(1, Enemy.Rank.BOSS, true)))
	foes.add_child(_button("Archers (for Mirror, Catch, Orbit)", func() -> void: _skill_archers()))
	foes.add_child(_button("Clear them", _clear_spawned))
	_heading("Tier, way and rune")
	var tiers := _flow()
	for t in range(1, 5):
		var b := _switch("Tier " + AbilityTiers.NAMES[t], skill_tier == t, func(_on: bool) -> void:
			skill_tier = t
			_show_tab(_tab))
		tiers.add_child(b)
	var ways := _flow()
	for w: Array in [[-1, "Its own way"], [0, "No way"], [1, "First way"], [2, "Second way"]]:
		ways.add_child(_switch(str(w[1]), skill_way == int(w[0]), func(_on: bool) -> void:
			skill_way = int(w[0])
			_show_tab(_tab)))
	_note("Ways need tier III: Ruin or Command (moves that hit), Endure or Swift (guards and boons), Many or Long (zones and summons).")
	var runes := _flow()
	runes.add_child(_switch("Its own rune", skill_rune == "?", func(_on: bool) -> void:
		skill_rune = "?"
		_show_tab(_tab)))
	runes.add_child(_switch("No rune", skill_rune == "", func(_on: bool) -> void:
		skill_rune = ""
		_show_tab(_tab)))
	for rune: String in AbilityPatterns.RUNES:
		var b := _switch(str(AbilityPatterns.RUNES[rune]["name"]).trim_prefix("Rune of "), skill_rune == rune, func(_on: bool) -> void:
			skill_rune = rune
			_show_tab(_tab))
		b.icon = PatternArt.texture("rune_" + rune, rune)
		b.expand_icon = false
		runes.add_child(b)
	_heading("Unbound, charges, the bank")
	var extras := _flow()
	extras.add_child(_button("Fill Ego (Unbound)", func() -> void:
		_player.ego.add(Ego.MAX)
		_say("Unbound for %d seconds: every ability plays as its bigger form." % roundi(Ego.UNBOUND_TIME))))
	extras.add_child(_button("Refill charges", func() -> void:
		_player.abilities.charges_left.clear()
		_player.abilities.cooldowns.clear()
		_player.abilities.changed.emit()
		_say("Charges full. Turn No cooldowns off and press Flash Step, Blink or Rift Step on the bar twice to see a charge used.")))
	extras.add_child(_button("Fill the charge bank", func() -> void:
		_player.abilities.runner.bank = PatternRunner.BANK_MOST
		_say("Charge bank full (needs a Charge Bank move on your bar to show its pips).")))
	extras.add_child(_button("Prime the nearest foes", func() -> void:
		var primed := 0
		for enemy: Enemy in _player.abilities.runner.enemies_near(_player.global_position, 260.0):
			_player.abilities.runner.mark(enemy, "primed", PatternRunner.PRIMED_SECONDS)
			primed += 1
		_say("%d foes Primed (gold ring): a Pays off move hits them 50%% harder." % primed)))
	_heading("Ailments and reactions (on the nearest foe)")
	var ailments := _flow()
	for status: String in ["burn", "chill", "poison", "bleed"]:
		ailments.add_child(_button(status.capitalize(), func() -> void: _ail([status])))
	var reactions := _flow()
	for pair: String in PatternRunner.REACTIONS:
		var parts := pair.split("+")
		reactions.add_child(_button(str(PatternRunner.REACTIONS[pair]), func() -> void: _ail([parts[0], parts[1]], true)))
	_heading("The 52 kinds (each casts one move of that kind)")
	_note("Hold the key kinds: Charged Shot and Beam run while held, so cast them from your bar to hold them; from here they fire at once. Rhythm: press on the pink ring's beat. Rune Loop: run a circle round foes. A green key on the bar is a free recast.")
	var by_group := {}
	for shape: String in AbilityPatterns.all_shapes():
		var group := AbilityPatterns.group_of(shape)
		if not by_group.has(group):
			by_group[group] = []
		(by_group[group] as Array).append(shape)
	for group: String in ["movement", "zone", "shot", "summon", "combo", "defense", "trick", "classic"]:
		_content.add_child(UITheme.label(str(AbilityPatterns.GROUPS[group]), 14, UITheme.ON_WORLD_GOLD))
		var row := _flow()
		for shape: String in by_group.get(group, []):
			var id := _sample_of(shape)
			if id == "":
				continue
			var shape_name := str(AbilityPatterns.SHAPES[shape]["name"]) if AbilityPatterns.is_pattern(shape) else shape.capitalize()
			var b := _button(shape_name, func() -> void: _try_kind(id))
			b.tooltip_text = "%s (%s)" % [str(AbilityDB.ABILITIES[id]["name"]), _ability_group(id)]
			row.add_child(b)


## A move of a kind to show it with: one that needs nothing in hand if
## there is one, else a weapon or style move.
func _sample_of(shape: String) -> String:
	var fallback := ""
	var ids: Array = AbilityDB.ABILITIES.keys()
	ids.sort()
	for id: String in ids:
		var ability: Dictionary = AbilityDB.ABILITIES[id]
		if str(ability.get("shape", "")) != shape:
			continue
		if not ability.has("weapon_item") and not ability.has("style"):
			return id
		if fallback == "":
			fallback = id
	return fallback


func _try_kind(id: String) -> void:
	var ability: Dictionary = AbilityDB.ABILITIES[id]
	if ability.has("weapon_item") and (_player.equipment.weapon() == null or _player.equipment.weapon().id != ability["weapon_item"]):
		_equip_weapon(str(ability["weapon_item"]))
	var cast := _player.abilities.dev_cast(id, skill_tier, skill_way, skill_rune)
	var shape := str(ability["shape"])
	var words := str(AbilityPatterns.SHAPES[shape]["text"]) if AbilityPatterns.is_pattern(shape) else ""
	_say(("%s: %s %s" % [str(ability["name"]), words, "Cast again from here for its free second use." if _player.abilities.recast.has(id) else ""]) if cast
		else "Busy: wait until the last move ends.", cast)


func _skill_foes(count: int, rank: Enemy.Rank, frozen: bool) -> void:
	if _guest_blocked():
		return
	var id := "husk"
	var level := maxi(_player.leveling.level - (5 if rank == Enemy.Rank.NORMAL else 0), 1)
	var made := spawn_monsters(id, level, RANK_VALUES.find(rank), count, frozen, 150.0)
	_say("%d to try your abilities on%s. Weak ones can be possessed; frozen ones stand still for reactions and marks." % [made.size(), " (frozen)" if frozen else ""])


func _skill_archers() -> void:
	if _guest_blocked():
		return
	var archer := "husk"
	for id: String in EnemyDB.ENEMIES:
		if str((EnemyDB.ENEMIES[id] as Dictionary).get("attack", {}).get("kind", "")) == "shoot":
			archer = id
			break
	var made := spawn_monsters(archer, maxi(_player.leveling.level - 5, 1), 0, 3, false, 220.0)
	_say("%d archers: their shots can be thrown back by Mirror and Catch and stopped by Orbit blades and the Time Bubble." % made.size())


func _ail(statuses: Array, react: bool = false) -> void:
	var foe := _nearest_living()
	if foe == null:
		_say("No foe near: spawn some above.", false)
		return
	for status: Variant in statuses:
		var power := 0.4 if str(status) == "chill" else _player.stats.get_stat("physical_damage") * 0.3
		foe.apply_status(str(status), 4.0, power, _player.weapon_type)
	if react:
		if foe.has_meta("reacted_at"):
			foe.remove_meta("reacted_at")
		_player.abilities.runner.react(foe)
	_say("%s on %s." % [" and ".join(PackedStringArray(statuses)).capitalize(), foe.display_name])


# --- Perf -------------------------------------------------------------------

func _build_perf() -> void:
	_live_label(func() -> String: return "\n".join(perf_lines()) + ("\n\n" + _bench_result if _bench_result != "" else ""))
	_heading("Overlay")
	var overlay := _flow()
	overlay.add_child(_switch("Show the overlay (stays when this closes)", overlay_on, func(on: bool) -> void:
		overlay_on = on
		_overlay.queue_redraw()))
	overlay.add_child(_button("Benchmark %d s" % int(BENCHMARK_SECONDS), _start_benchmark))
	overlay.add_child(_button("Clear worst times", func() -> void:
		clear_worst_times()
		_say("Worst chunk and save times cleared.")))
	_heading("Crowds (the picked monster, %s)" % str(EnemyDB.ENEMIES.get(chosen_mob, {}).get("name", chosen_mob)))
	var crowds := _flow()
	for count: int in CROWDS:
		crowds.add_child(_button("+%d" % count, func() -> void:
			if _guest_blocked():
				return
			var made := spawn_monsters(chosen_mob, _level_for_spawn(), 0, count, spawn_frozen, 260.0)
			_say("%d more %s round you%s." % [made.size(), str(EnemyDB.ENEMIES[chosen_mob].get("name", chosen_mob)), " (frozen)" if spawn_frozen else ""])))
	crowds.add_child(_button("Remove spawned", _clear_spawned))
	_note("Pick another monster, and Frozen, in the Mobs tab. Frozen crowds test drawing; moving ones test their thinking too.")
	_heading("Game speed")
	var speeds := _flow()
	for speed: float in TIME_SCALES:
		speeds.add_child(_button("x%s" % str(speed), func() -> void:
			Engine.time_scale = speed
			_say("Game speed x%s." % str(speed))))
	_heading("Frame cap (until the game is closed)")
	var caps := _flow()
	for cap: int in [0, 30, 60, 144]:
		caps.add_child(_button("None" if cap == 0 else str(cap), func() -> void:
			Engine.max_fps = cap
			_say("Frame cap: %s." % ("none" if cap == 0 else str(cap)))))
	caps.add_child(_switch("V-sync", DisplayServer.window_get_vsync_mode() != DisplayServer.VSYNC_DISABLED, func(on: bool) -> void:
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if on else DisplayServer.VSYNC_DISABLED)))


func perf_lines() -> PackedStringArray:
	var low := 9999.0
	var total := 0.0
	for fps in _fps_history:
		low = minf(low, fps)
		total += fps
	var average := total / maxf(_fps_history.size(), 1.0)
	return PackedStringArray([
		"%d fps (last %d s: avg %d, low %d)" % [Engine.get_frames_per_second(), int(_fps_history.size() * LIVE_EVERY), roundi(average), roundi(low if low < 9999.0 else 0.0)],
		"Frame %.1f ms · physics %.1f ms" % [Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0],
		"Draw calls %d · objects %d · primitives %d" % [int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
			int(Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)), int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))],
		"Nodes %d (orphans %d) · enemies %d · pickups %d · chunks %d" % [int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT)),
			int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)), get_tree().get_nodes_in_group("enemies").size(),
			get_tree().get_nodes_in_group("pickups").size(), _world.loaded_chunk_count()],
		"Memory %.0f MB · video %.0f MB · game speed x%s" % [Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0,
			Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0, str(Engine.time_scale)],
		# Where a stutter comes from: a new chunk (its ground, then what
		# stands on it) or a save. Worst since the counts were cleared.
		"Chunk ground %.1f ms · its things %.1f ms · worst %.1f ms" % [_world.last_ground_ms, _world.last_spawn_ms, _world.worst_chunk_ms],
		"Last save %.1f ms (worst %.1f) · asleep far off %d" % [SaveGame.last_save_ms, SaveGame.worst_save_ms, _asleep_count()],
	])


## How many creatures, villagers and props the active area has put to sleep.
func _asleep_count() -> int:
	var active: ActiveArea = null
	if is_instance_valid(_main):
		active = _main.get_node_or_null("ActiveArea") as ActiveArea
	return active.sleeping if active != null else 0


## Starts the worst chunk and save times again.
func clear_worst_times() -> void:
	_world.worst_chunk_ms = 0.0
	SaveGame.worst_save_ms = 0.0


func _start_benchmark() -> void:
	_bench_left = BENCHMARK_SECONDS
	_bench_frames = PackedFloat32Array()
	_bench_draws = 0.0
	_bench_result = "Benchmark running... keep playing as you would."
	_say("Benchmark: %d seconds." % int(BENCHMARK_SECONDS))


func _update_benchmark(delta: float) -> void:
	if _bench_left <= 0.0:
		return
	# Real time, whatever the game speed.
	var real := delta / maxf(Engine.time_scale, 0.001)
	_bench_frames.append(real)
	_bench_draws += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
	_bench_left -= real
	if _bench_left > 0.0:
		return
	_bench_result = benchmark_summary(_bench_frames, _bench_draws)
	_say("Benchmark done.")


## A run of frame times (seconds) summed up: average fps, the slowest 1%,
## the worst frame and how many went over 1/30 s.
static func benchmark_summary(frames: PackedFloat32Array, draws: float = 0.0) -> String:
	if frames.is_empty():
		return "No frames recorded."
	var sorted := frames.duplicate()
	sorted.sort()
	var total := 0.0
	var slow := 0
	for seconds in frames:
		total += seconds
		if seconds > 1.0 / 30.0:
			slow += 1
	var worst: float = sorted[sorted.size() - 1]
	var tail := sorted.slice(int(sorted.size() * 0.99))
	var tail_total := 0.0
	for seconds in tail:
		tail_total += seconds
	var low_one := tail.size() / maxf(tail_total, 0.0001)
	return "Benchmark: %d frames, avg %d fps, 1%% low %d fps, worst frame %.0f ms, %d frames slower than 30 fps, avg %d draw calls." % [
		frames.size(), roundi(frames.size() / maxf(total, 0.0001)), roundi(low_one), worst * 1000.0, slow, roundi(draws / frames.size())]


func _update_overlay() -> void:
	_live_left_overlay()
	if overlay_on:
		_overlay.queue_redraw()
	elif not _overlay_lines.is_empty():
		_overlay_lines = PackedStringArray()
		_overlay.queue_redraw()


func _live_left_overlay() -> void:
	_overlay_left -= get_process_delta_time()
	if _overlay_left > 0.0:
		return
	_overlay_left = LIVE_EVERY
	_fps_history.append(Engine.get_frames_per_second())
	if _fps_history.size() > 40:
		_fps_history = _fps_history.slice(_fps_history.size() - 40)
	if overlay_on:
		_overlay_lines = perf_lines()


func _draw_overlay() -> void:
	if not overlay_on or _overlay_lines.is_empty():
		return
	var font := ThemeDB.fallback_font
	var width := 430.0
	var left := (_overlay.size.x - width) / 2.0
	var y := 8.0
	var height := 19.0 * _overlay_lines.size() + 48.0
	_overlay.draw_rect(Rect2(left, y, width, height), Color(0.05, 0.05, 0.06, 0.72))
	for line in _overlay_lines:
		_overlay.draw_string(font, Vector2(left + 8.0, y + 15.0), line, HORIZONTAL_ALIGNMENT_LEFT, width - 16.0, 13, Color(0.9, 0.9, 0.88))
		y += 19.0
	# The fps of the last ten seconds, a bar for each quarter second.
	var graph := Rect2(left + 8.0, y + 4.0, width - 16.0, 34.0)
	_overlay.draw_rect(graph, Color(0, 0, 0, 0.4))
	var bar := graph.size.x / 40.0
	for index in _fps_history.size():
		var fps: float = _fps_history[index]
		var share := clampf(fps / 120.0, 0.02, 1.0)
		var color := Color(0.9, 0.35, 0.3)
		if fps >= 55.0:
			color = Color(0.55, 0.85, 0.4)
		elif fps >= 30.0:
			color = Color(0.95, 0.75, 0.3)
		_overlay.draw_rect(Rect2(graph.position.x + bar * index, graph.end.y - graph.size.y * share, bar - 1.0, graph.size.y * share), color)
	var sixty := graph.end.y - graph.size.y * 0.5
	_overlay.draw_line(Vector2(graph.position.x, sixty), Vector2(graph.end.x, sixty), Color(1, 1, 1, 0.25))


# --- Balance ----------------------------------------------------------------

func _build_balance() -> void:
	_live_label(_balance_text)
	_heading("Meters")
	var meters := _flow()
	meters.add_child(_button("Reset meters", reset_meters))
	meters.add_child(_switch("Small DPS meter on screen", GameSettings.dps_meter, func(on: bool) -> void: GameSettings.dps_meter = on))
	_heading("Time-to-kill test")
	_note("Spawns the picked monster (Mobs tab: %s, its level and rank) frozen in front of you. The clock starts at your first blow and stops when it falls." % str(EnemyDB.ENEMIES.get(chosen_mob, {}).get("name", chosen_mob)))
	var tests := _flow()
	tests.add_child(_button("Start time-to-kill test", start_ttk_test))
	tests.add_child(_button("Endless target (heals after every blow)", _spawn_endless))
	tests.add_child(_button("Fighting test (it fights back)", func() -> void:
		var made := spawn_monsters(chosen_mob, _level_for_spawn(), spawn_rank, 1, false, 130.0)
		if not made.is_empty():
			_watch_ttk(made[0])
			_say("%s comes at you. Its time to kill is timed." % made[0].display_name)))
	_heading("Your level")
	var levels := _flow()
	for level: int in PLAYER_LEVELS:
		levels.add_child(_button(str(level), func() -> void: _run_console("level %d" % level)))
	_note("Going up gives the points those levels would; spend them in the Character screen. Lowering keeps what you have.")


func _balance_text() -> String:
	var now := Time.get_ticks_msec()
	var window := _sum_since(_dealt, now - int(DPS_WINDOW * 1000.0))
	var window_taken := _sum_since(_taken, now - int(DPS_WINDOW * 1000.0))
	var seconds := maxf((now - _meter_since) / 1000.0, 0.001)
	var stats := _player.stats
	var lines := PackedStringArray([
		"Dealt: %d/s now (last %d s) · %d total, %.0f/s since reset · %d blows, avg %.0f, biggest %.0f" % [
			roundi(window / DPS_WINDOW), int(DPS_WINDOW), roundi(_dealt_total), _dealt_total / seconds, _hits,
			_dealt_total / maxf(_hits, 1.0), _biggest],
		"Taken: %d/s now · %d total since reset" % [roundi(window_taken / DPS_WINDOW), roundi(_taken_total)],
	])
	if _ttk_result != "":
		lines.append(_ttk_result)
	elif is_instance_valid(_ttk_target) and _ttk_started > 0:
		lines.append("Time to kill: %.1f s so far, %d blows, %d%% of its health left" % [(now - _ttk_started) / 1000.0, _ttk_hits,
			roundi(100.0 * _ttk_target.health.current / maxf(_ttk_target.health.max_health, 1.0))])
	lines.append("")
	lines.append("You: level %d · HP %d/%d · %s · %s · %s · %s · armor %d (cuts %d%% from a foe of your level) · difficulty %s" % [
		_player.leveling.level, roundi(_player.health.current), roundi(_player.health.max_health),
		"damage %d" % roundi(stats.get_stat("physical_damage")), "magic %d%%" % roundi(stats.get_stat("magic_power") * 100.0),
		"crit %.1f%% x%.1f" % [stats.get_stat("critical_chance") * 100.0, stats.get_stat("critical_damage")],
		"attack speed %.0f%%" % (stats.get_stat("attack_speed") * 100.0), roundi(stats.get_stat("armor")),
		roundi(stats.damage_reduction(_player.leveling.level) * 100.0), Difficulty.current])
	var foe := _nearest_living()
	if foe != null:
		lines.append("")
		lines.append(enemy_readout(foe))
	else:
		lines.append("")
		lines.append("No monster near to size up.")
	return "\n".join(lines)


## A monster's numbers against the player's: what it deals and takes.
func enemy_readout(foe: Enemy) -> String:
	var info := foe.dev_stats()
	var raw := float(info["damage"])
	var hit := maxf(raw * (1.0 - _player.stats.damage_reduction(foe.level)) * _player.stats.get_stat("damage_taken") * Difficulty.damage_to_player(), 1.0)
	var avg_blow := _dealt_total / _hits if _hits > 0 else 0.0
	var text := "Nearest: %s, level %d %s%s\nHP %d/%d%s · hits for %d raw, about %d to you (%d hits to down you) · speed %d · %s attack, wind-up %.2f s, recover %.2f s · XP %d" % [
		foe.display_name, foe.level, RANK_NAMES[int(foe.rank)], " (frozen)" if foe.dormant else "",
		roundi(foe.health.current), roundi(foe.health.max_health), (" + shield %d" % roundi(foe.shield)) if foe.shield > 0.0 else "",
		roundi(raw), roundi(hit), ceili(_player.health.max_health / hit), roundi(float(info["speed"])), str(info["attack"]),
		float(info["windup"]), float(info["recover"]), foe.xp_value()]
	if avg_blow > 0.0:
		text += "\nAt your average blow (%d) it takes about %d blows." % [roundi(avg_blow), ceili(foe.health.max_health / avg_blow)]
	if not foe.modifiers.is_empty():
		var names := PackedStringArray()
		for modifier in foe.modifiers:
			names.append(str(modifier))
		text += "\nModifiers: " + ", ".join(names)
	var traits: Array = info["traits"]
	if not traits.is_empty():
		var words := PackedStringArray()
		for found in traits:
			words.append(str(found))
		text += "\nTraits: " + ", ".join(words)
	return text


func _nearest_living() -> Enemy:
	var best: Enemy = null
	var best_distance := 900.0
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy and enemy.state != Enemy.State.DEAD and not enemy.practice_dummy:
			var distance := enemy.global_position.distance_to(_player.global_position)
			if distance < best_distance:
				best_distance = distance
				best = enemy
	return best


func _sum_since(entries: Array, since: int) -> float:
	var total := 0.0
	for index in range(entries.size() - 1, -1, -1):
		var entry: Array = entries[index]
		if int(entry[0]) < since:
			break
		total += float(entry[1])
	return total


func reset_meters() -> void:
	_dealt.clear()
	_taken.clear()
	_dealt_total = 0.0
	_taken_total = 0.0
	_hits = 0
	_biggest = 0.0
	_meter_since = Time.get_ticks_msec()
	_say("Meters reset.")


## Every monster near is watched for the blows it takes (all of them count:
## yours, your pets' and summons', and in a shared game the others' too).
func _track_damage(delta: float) -> void:
	_track_left -= delta
	if _track_left > 0.0:
		return
	_track_left = 0.5
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy == null or enemy.has_meta("dev_lab_watched") or enemy.health == null:
			continue
		enemy.set_meta("dev_lab_watched", true)
		enemy.health.damaged.connect(_on_enemy_damaged.bind(enemy))
	# Keep the logs short.
	var since := Time.get_ticks_msec() - int(DPS_WINDOW * 2000.0)
	while not _dealt.is_empty() and int((_dealt[0] as Array)[0]) < since:
		_dealt.pop_front()
	while not _taken.is_empty() and int((_taken[0] as Array)[0]) < since:
		_taken.pop_front()


func _on_enemy_damaged(amount: float, enemy: Enemy) -> void:
	note_dealt(amount)
	if enemy == _ttk_target and _ttk_result == "":
		if _ttk_started == 0:
			_ttk_started = Time.get_ticks_msec()
		_ttk_hits += 1


func note_dealt(amount: float) -> void:
	_dealt.append([Time.get_ticks_msec(), amount])
	_dealt_total += amount
	_hits += 1
	_biggest = maxf(_biggest, amount)


func start_ttk_test() -> void:
	if _guest_blocked():
		return
	var made := spawn_monsters(chosen_mob, _level_for_spawn(), spawn_rank, 1, true, 90.0)
	if made.is_empty():
		_say("Could not spawn %s." % chosen_mob, false)
		return
	_watch_ttk(made[0])
	_say("Time-to-kill test: %s, level %d, %d HP. Strike when ready." % [made[0].display_name, made[0].level, roundi(made[0].health.max_health)])


func _watch_ttk(target: Enemy) -> void:
	_ttk_target = target
	_ttk_started = 0
	_ttk_hits = 0
	_ttk_result = ""
	_track_left = 0.0
	_track_damage(0.0)
	target.died.connect(_on_ttk_died, CONNECT_ONE_SHOT)


func _on_ttk_died(dead: Enemy) -> void:
	if dead != _ttk_target:
		return
	var seconds := 0.0
	if _ttk_started > 0:
		seconds = (Time.get_ticks_msec() - _ttk_started) / 1000.0
	_ttk_result = "Time to kill %s (level %d %s, %d HP): %.1f s, %d blows, %.0f damage a second." % [dead.display_name, dead.level,
		RANK_NAMES[int(dead.rank)], roundi(dead.health.max_health), seconds, _ttk_hits, dead.health.max_health / maxf(seconds, 0.001)]
	_say(_ttk_result)


func _spawn_endless() -> void:
	if _guest_blocked():
		return
	var made := spawn_monsters(chosen_mob, _level_for_spawn(), spawn_rank, 1, true, 90.0)
	for enemy in made:
		# It never falls: a blow takes it down to 1 HP at most, then it heals.
		enemy.health.floor_health = 1.0
		_endless.append(enemy)
	reset_meters()
	_say("Endless target: strike it as long as you like and read the meters.")


func _keep_endless() -> void:
	for index in range(_endless.size() - 1, -1, -1):
		var entry: Variant = _endless[index]
		if not is_instance_valid(entry):
			_endless.remove_at(index)
			continue
		var enemy: Enemy = entry
		if enemy.state == Enemy.State.DEAD:
			_endless.remove_at(index)
		elif enemy.health.current < enemy.health.max_health:
			enemy.health.heal_full()


# --- shared ------------------------------------------------------------------

# --- States -----------------------------------------------------------------

func _build_states() -> void:
	_note("A test state is your level, the gear you wear and the spot you stand on. Save one, then load it again in one click to test the same thing over. Loading puts what you wear now in your bag first. Kept on this computer, across worlds; the spot is only right in the same world.")
	var top := _flow()
	top.add_child(_button("Save state now", func() -> void:
		var states := load_states()
		states.push_front(capture_state())
		if states.size() > MOST_STATES:
			states.resize(MOST_STATES)
		_store_states(states)
		_say("State saved.")
		_show_tab(_tab)))
	var states := load_states()
	if states.is_empty():
		_note("No states saved yet.")
		return
	_heading("Saved states")
	for index in states.size():
		var state: Dictionary = states[index]
		var line := UITheme.label(str(state.get("name", "State")), 14, UITheme.ON_WORLD)
		line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		line.custom_minimum_size.x = PANEL_WIDTH - 40.0
		_content.add_child(line)
		var row := _flow()
		row.add_child(_button("Load", func() -> void: _say(apply_state(state), true)))
		row.add_child(_button("Level only", func() -> void: _say(apply_state(state, true, false, false), true)))
		row.add_child(_button("Gear only", func() -> void: _say(apply_state(state, false, true, false), true)))
		row.add_child(_button("Place only", func() -> void: _say(apply_state(state, false, false, true), true)))
		row.add_child(_button("Overwrite", func() -> void:
			var all := load_states()
			if index < all.size():
				all[index] = capture_state()
				_store_states(all)
			_say("State overwritten.")
			_show_tab(_tab)))
		row.add_child(_button("Delete", func() -> void:
			var all := load_states()
			if index < all.size():
				all.remove_at(index)
				_store_states(all)
			_show_tab(_tab)))


## The player now, as a test state: level, worn gear, place.
func capture_state() -> Dictionary:
	var at := _player.global_position
	var inside := false
	var instances: Instances = _main.get_node_or_null("Instances")
	if instances and instances.is_inside():
		# Inside a cave or house: the door outside it.
		at = instances.return_position()
		inside = true
	var hand := _player.equipment.in_hand()
	var world_name := str(SaveGame.get_section("meta").get("name", "World"))
	var cell := _world.world_to_cell(at)
	return {"level": _player.leveling.level, "gear": _player.equipment.save_data(), "x": at.x, "y": at.y, "world": world_name,
		"name": "Level %d  ·  %s  ·  %s, tile %d, %d%s" % [_player.leveling.level, hand.display_name() if hand else "bare hands", world_name,
			cell.x, cell.y, "  (outside where you were)" if inside else ""]}


## Loads a test state (any of its parts); returns what was done.
func apply_state(state: Dictionary, level: bool = true, gear: bool = true, place: bool = true) -> String:
	if _guest_blocked():
		return "Only the host can load a state in a shared game."
	var done: Array[String] = []
	if level and _console and int(state.get("level", 0)) > 0 and int(state["level"]) != _player.leveling.level:
		_console.set_level(int(state["level"]))
		done.append("level %d" % int(state["level"]))
	if gear and state.get("gear") is Dictionary:
		var kept: Array[String] = []
		for slot: String in _player.equipment.equipped.keys():
			var worn: Item = _player.equipment.equipped[slot]
			if not _player.inventory.add(worn, false):
				kept.append(worn.display_name())
		if not kept.is_empty():
			return "No room in the bag for what you wear (%s). Make room and load again." % ", ".join(kept)
		# Fresh copies, so nothing shares a number with what went in the bag.
		var gear_data: Dictionary = (state["gear"] as Dictionary).duplicate(true)
		for slot: Variant in gear_data:
			if gear_data[slot] is Dictionary:
				(gear_data[slot] as Dictionary).erase("uid")
		_player.equipment.load_data(gear_data)
		_player.equipment._emit_changed()
		done.append("gear")
	if place and state.has("x"):
		if str(state.get("world", "")) != str(SaveGame.get_section("meta").get("name", "World")):
			done.append("not the place (it was saved in %s)" % state.get("world", "another world"))
		elif _console:
			_console.teleport(Vector2(float(state["x"]), float(state["y"])))
			done.append("place")
	return "Loaded %s." % ", ".join(done) if not done.is_empty() else "Nothing to change."


static func load_states() -> Array:
	if not FileAccess.file_exists(STATES_PATH):
		return []
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(STATES_PATH))
	var found: Array = []
	if parsed is Array:
		for entry: Variant in parsed:
			if entry is Dictionary:
				found.append(entry)
	return found


static func _store_states(states: Array) -> void:
	var file := FileAccess.open(STATES_PATH, FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(states))


func _run_console(line: String) -> void:
	if _console == null:
		_say("The console is missing.", false)
		return
	var done := _console.run(line)
	var last := _console.last_line()
	_say(last if last != "" else (line + (" done." if done else " failed.")), done)
