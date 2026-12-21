class_name DevConsole
extends CanvasLayer
## Dev mode: a command line like Minecraft's, for changing things while
## building and testing the game. "/" opens it (when Dev mode is on in
## Settings > Gameplay); type a command and press Enter. Tab completes
## commands and their words (items, monsters, places), Up and Down walk
## through what was typed before, Esc closes it. "help" lists everything.
##
## Positions are in tiles (cells), as the map and "pos" show them. "~"
## means "where I am": "tp ~10 ~-5" steps 10 east and 5 north.

const LOG_LINES := 14
const SHOW_AFTER_CLOSE := 5.0

## [name, usage, what it does]
const COMMANDS: Array[Array] = [
	["help", "help [command]", "List the commands, or explain one."],
	["tp", "tp <x> <y> | tp <place> | tp home | tp spawn | tp waypoint", "Teleport to tiles, the nearest place of a kind, home, the start or the map waypoint."],
	["locate", "locate <place> | locate list", "Find the nearest place of a kind; sets the map waypoint to it."],
	["summon", "summon <monster> [level] [rank] [count]", "Summon monsters (and animals) next to you. Rank: normal, elite, champion, miniboss, boss."],
	["boss", "boss <boss id> [level]", "Summon a world boss next to you."],
	["arena", "arena <boss id> [level]", "Step into a world boss's arena."],
	["give", "give <item> [count] [rarity 0-5]", "Put items in your bag. Gear is made at your level."],
	["gold", "gold <amount>", "Add (or with a minus, take) gold."],
	["xp", "xp <amount>", "Give experience, as if earned."],
	["level", "level <1-1200>", "Set your level. Raising it gives the points those levels would have."],
	["heal", "heal", "Fill health, stamina and mana."],
	["god", "god [on|off]", "Take no damage."],
	["speed", "speed <multiplier>", "Walk faster (1 is normal)."],
	["kill", "kill [radius in tiles]", "Kill the monsters around you (default 20 tiles)."],
	["time", "time <day|noon|dusk|night|midnight|0-24>", "Set the time of day."],
	["weather", "weather <clear|auto|Rain|Thunderstorm|...>", "Force the weather, or give it back to the sky."],
	["unlock", "unlock <all|off>", "Open every feature regardless of level, or go back to the level gates."],
	["pos", "pos", "Where you stand: tiles, land level, distance from the start."],
	["clear", "clear", "Clear this log."],
]
const RANKS := {"normal": Enemy.Rank.NORMAL, "elite": Enemy.Rank.ELITE, "champion": Enemy.Rank.CHAMPION,
	"miniboss": Enemy.Rank.MINIBOSS, "boss": Enemy.Rank.BOSS}
const TIMES := {"day": 8.0, "morning": 8.0, "noon": 12.0, "dusk": 19.0, "evening": 19.0, "night": 22.0, "midnight": 0.0, "dawn": 6.0}

## Set by the "god" command: the player takes no damage.
static var god := false
## Set by the "weather" command: the weather the sky must show ("" lets it be).
static var forced_weather := ""
static var open_now := false

var _main: Node
var _player: Player
var _world: World
var _panel: PanelContainer
var _log: RichTextLabel
var _field: LineEdit
var _hints: Label
var _lines: PackedStringArray = []
var _history: PackedStringArray = []
var _history_at := -1
var _fade_left := 0.0
var _tab_options: PackedStringArray = []
var _tab_index := -1
var _tab_stem := ""
var _completing := false


func setup(main: Node) -> void:
	_main = main
	_player = main.get_node("Player")
	_world = main.get_node("World")
	layer = 95
	process_mode = Node.PROCESS_MODE_ALWAYS
	_build()
	_close(false)


func _build() -> void:
	_panel = PanelContainer.new()
	var plate := StyleBoxFlat.new()
	plate.bg_color = Color(0.04, 0.035, 0.03, 0.82)
	plate.border_color = Color(0.95, 0.76, 0.3, 0.55)
	plate.set_border_width_all(2)
	plate.set_content_margin_all(10)
	_panel.add_theme_stylebox_override("panel", plate)
	_panel.anchor_top = 1.0
	_panel.anchor_bottom = 1.0
	_panel.offset_left = 16.0
	_panel.offset_right = 760.0
	_panel.offset_top = -372.0
	_panel.offset_bottom = -96.0
	_panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	_panel.add_child(box)
	_log = RichTextLabel.new()
	_log.bbcode_enabled = true
	_log.scroll_following = true
	_log.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_log.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_log.add_theme_font_override("normal_font", UITheme.body())
	_log.add_theme_font_override("bold_font", UITheme.body_bold())
	_log.add_theme_font_size_override("normal_font_size", 15)
	_log.add_theme_font_size_override("bold_font_size", 15)
	_log.add_theme_color_override("default_color", UITheme.ON_WORLD)
	box.add_child(_log)
	_hints = UITheme.label("", 13, UITheme.ON_WORLD_DIM)
	_hints.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_hints)
	_field = LineEdit.new()
	_field.placeholder_text = "type a command (help lists them)"
	_field.add_theme_font_override("font", UITheme.body())
	_field.add_theme_font_size_override("font_size", 16)
	_field.add_theme_color_override("font_color", Color.WHITE)
	var field := StyleBoxFlat.new()
	field.bg_color = Color(0, 0, 0, 0.55)
	field.set_content_margin_all(6)
	_field.add_theme_stylebox_override("normal", field)
	_field.add_theme_stylebox_override("focus", field)
	_field.text_submitted.connect(_on_submit)
	_field.text_changed.connect(func(_t: String) -> void:
		if not _completing:
			_tab_index = -1
		_show_hints())
	box.add_child(_field)
	print_line("[color=#f2c14e]Dev console.[/color] Type [b]help[/b]. Tab completes, Up/Down for history, Esc closes.")


func _unhandled_key_input(event: InputEvent) -> void:
	if open_now or not GameSettings.dev_mode:
		return
	if event.is_action_pressed("dev_console") and not ChatBox.typing:
		get_viewport().set_input_as_handled()
		open()


func _input(event: InputEvent) -> void:
	if not open_now:
		return
	var key := event as InputEventKey
	if key == null or not key.pressed:
		return
	match key.keycode:
		KEY_ESCAPE:
			_close()
		KEY_TAB:
			_complete()
		KEY_UP:
			_walk_history(1)
		KEY_DOWN:
			_walk_history(-1)
		_:
			return
	get_viewport().set_input_as_handled()


func open() -> void:
	open_now = true
	ChatBox.typing = true
	_panel.visible = true
	_panel.modulate.a = 1.0
	_field.visible = true
	_hints.visible = true
	_field.text = ""
	_field.grab_focus.call_deferred()
	_show_hints()


func _close(keep_log: bool = true) -> void:
	open_now = false
	ChatBox.typing = false
	_field.release_focus()
	_field.visible = false
	_hints.visible = false
	_fade_left = SHOW_AFTER_CLOSE if keep_log else 0.0
	_panel.visible = keep_log


func _process(delta: float) -> void:
	if god and is_instance_valid(_player) and _player.health:
		_player.health.godmode = true
	if open_now or not _panel.visible:
		return
	_fade_left -= delta
	_panel.modulate.a = clampf(_fade_left, 0.0, 1.0)
	if _fade_left <= 0.0:
		_panel.visible = false


func print_line(text: String) -> void:
	_lines.append(text)
	if _lines.size() > 200:
		_lines = _lines.slice(_lines.size() - 200)
	_log.text = "\n".join(_lines.slice(maxi(0, _lines.size() - LOG_LINES * 4)))


## The last line printed, without its colour marks (for the Dev test mode
## panel, which shows it as its own line).
func last_line() -> String:
	if _lines.is_empty():
		return ""
	var marks := RegEx.create_from_string("\\[[^\\]]*\\]")
	return marks.sub(_lines[_lines.size() - 1], "", true)


func _ok(text: String) -> void:
	print_line("[color=#8fd66a]%s[/color]" % text)


func _err(text: String) -> void:
	print_line("[color=#e0555a]%s[/color]" % text)


func _on_submit(text: String) -> void:
	text = text.strip_edges()
	if text != "":
		if _history.is_empty() or _history[_history.size() - 1] != text:
			_history.append(text)
		print_line("[color=#b0a690]> %s[/color]" % text.replace("[", "[lb]"))
		run(text)
	_history_at = -1
	_field.text = ""
	_close()


## Runs one command line ("/" in front is fine). Returns false on a mistake.
func run(text: String) -> bool:
	var words := text.strip_edges().trim_prefix("/").split(" ", false)
	if words.is_empty():
		return false
	var cmd := words[0].to_lower()
	var args := words.slice(1)
	if Net.is_guest() and cmd in ["summon", "boss", "arena", "kill", "time", "weather"]:
		_err("Only the host can do that in a shared game.")
		return false
	match cmd:
		"help": return _help(args)
		"tp", "teleport": return _tp(args)
		"locate": return _locate(args)
		"summon": return _summon(args)
		"boss": return _boss(args)
		"arena": return _arena(args)
		"give": return _give(args)
		"gold": return _gold(args)
		"xp": return _xp(args)
		"level": return _level(args)
		"heal": return _heal()
		"god": return _god(args)
		"speed": return _speed(args)
		"kill": return _kill(args)
		"time": return _time(args)
		"weather": return _weather(args)
		"unlock": return _unlock(args)
		"pos": return _pos()
		"clear":
			_lines.clear()
			_log.text = ""
			return true
	_err("Unknown command \"%s\". Type help." % cmd)
	return false


# --- commands ---------------------------------------------------------------

func _help(args: PackedStringArray) -> bool:
	if not args.is_empty():
		for command: Array in COMMANDS:
			if command[0] == args[0].to_lower():
				print_line("[b]%s[/b]: %s" % [command[1], command[2]])
				return true
		_err("No command \"%s\"." % args[0])
		return false
	for command: Array in COMMANDS:
		print_line("[color=#e8c878]%s[/color]  %s" % [command[1], command[2]])
	return true


func _here() -> Vector2i:
	return _world.world_to_cell(_player.global_position)


## A number, or "~" / "~n" relative to `base`. Returns null when not a number.
func _coord(word: String, base: int) -> Variant:
	if word.begins_with("~"):
		var rest := word.substr(1)
		if rest == "":
			return base
		if rest.is_valid_int():
			return base + int(rest)
		return null
	if word.is_valid_int():
		return int(word)
	return null


func _tp(args: PackedStringArray) -> bool:
	if args.is_empty():
		_err("Usage: tp <x> <y> | tp <place> | tp home | tp spawn | tp waypoint")
		return false
	var here := _here()
	if args.size() >= 2:
		var x: Variant = _coord(args[0], here.x)
		var y: Variant = _coord(args[1], here.y)
		if x != null and y != null:
			_teleport(_world.cell_to_world(Vector2i(x, y)))
			_ok("Teleported to %d, %d." % [x, y])
			return true
	var what := args[0].to_lower()
	match what:
		"spawn", "start":
			_teleport(_world.cell_to_world(Vector2i.ZERO))
			_ok("Teleported to the start.")
			return true
		"home":
			var buildings: Node = _main.get_node_or_null("Buildings")
			var home: Dictionary = buildings.get("home") if buildings else {}
			if home.is_empty():
				_err("No home yet (sleep in a bed first).")
				return false
			_teleport(Vector2(home["position"][0], home["position"][1]))
			_ok("Teleported home.")
			return true
		"waypoint":
			if MapMenu.waypoint == null:
				_err("No waypoint set on the map.")
				return false
			_teleport(MapMenu.waypoint)
			_ok("Teleported to the waypoint.")
			return true
	var found := find_place(what)
	if found.is_empty():
		_err("No %s found nearby (try locate list)." % what)
		return false
	_teleport(_world.cell_to_world(found["cell"]) + Vector2(0, 48))
	_ok("Teleported to %s at %d, %d." % [found["name"], found["cell"].x, found["cell"].y])
	return true


## Moves the player to a world position (out of any cave or house first).
func teleport(at: Vector2) -> void:
	_teleport(at)


func _teleport(at: Vector2) -> void:
	var instances: Instances = _main.get_node_or_null("Instances")
	if instances and instances.is_inside():
		instances.leave(at)
	_player.boating = false
	_player.global_position = at
	_world.load_around_now(at)
	_player.reset_physics_interpolation()
	_player.camera.reset_smoothing()
	RingBurst.spawn(_main, at + Vector2(0, -14), Color(0.6, 0.9, 1.0), 80.0)


## Every kind of place "locate" knows.
func place_kinds() -> PackedStringArray:
	var kinds := PackedStringArray(Structures.SITE_NAMES.keys())
	kinds.sort()
	return kinds


## The nearest place of a kind: {"name", "cell", "distance"}; {} if none.
func find_place(kind: String) -> Dictionary:
	var generator := _world.generator
	var here := _here()
	var cell: Variant = null
	match kind:
		"altar":
			cell = generator.magic_altar_cell()
		"sky_shrine":
			cell = generator.sky_shrine_cell()
		"heart_chamber":
			cell = generator.heart_chamber_cell()
		"orphanage":
			cell = generator.lull_house_cell()
		"village":
			var best := INF
			var region := Vector2i((Vector2(here) / WorldGenerator.VILLAGE_REGION).floor())
			for dy in range(-3, 4):
				for dx in range(-3, 4):
					var center: Variant = generator.village_center(region + Vector2i(dx, dy))
					if center != null and Vector2(center - here).length() < best:
						best = Vector2(center - here).length()
						cell = center
		_:
			var structures: Structures = _main.get_node_or_null("Structures")
			if structures == null or not Structures.SITE_NAMES.has(kind):
				return {}
			var chunk := Vector2i((Vector2(here) / World.CHUNK_SIZE).floor())
			# Ring by ring outwards, so the first found is about the nearest.
			for radius in 64:
				var best := INF
				for y in range(-radius, radius + 1):
					for x in range(-radius, radius + 1):
						if maxi(absi(x), absi(y)) != radius:
							continue
						var site: Dictionary = structures.site_for(chunk + Vector2i(x, y))
						if not site.is_empty() and site["kind"] == kind and Vector2(site["cell"] - here).length() < best:
							best = Vector2(site["cell"] - here).length()
							cell = site["cell"]
				if cell != null:
					break
	if cell == null:
		return {}
	return {"name": Structures.SITE_NAMES.get(kind, kind.capitalize()), "cell": Vector2i(cell), "distance": Vector2(Vector2i(cell) - here).length()}


func _locate(args: PackedStringArray) -> bool:
	if args.is_empty() or args[0] == "list":
		print_line("Places: " + ", ".join(place_kinds()))
		return args.size() > 0
	var found := find_place(args[0].to_lower())
	if found.is_empty():
		_err("No %s found nearby." % args[0])
		return false
	var step := Vector2(found["cell"] - _here())
	MapMenu.waypoint = _world.cell_to_world(found["cell"])
	_ok("%s at %d, %d: %d tiles %s (waypoint set). tp %s to go." % [found["name"], found["cell"].x, found["cell"].y,
		roundi(found["distance"]), Structures.compass(step), args[0].to_lower()])
	return true


func _summon(args: PackedStringArray) -> bool:
	if args.is_empty() or not EnemyDB.ENEMIES.has(args[0]):
		_err("Usage: summon <monster> [level] [rank] [count]. Tab lists monsters.")
		return false
	var level := int(args[1]) if args.size() > 1 and args[1].is_valid_int() else _player.leveling.level
	var rank: Enemy.Rank = RANKS.get(args[2].to_lower(), Enemy.Rank.NORMAL) if args.size() > 2 else Enemy.Rank.NORMAL
	var count := clampi(int(args[3]), 1, 50) if args.size() > 3 and args[3].is_valid_int() else 1
	var spawner: EnemySpawner = _main.get_node("Enemies")
	for i in count:
		var at := _player.global_position + Vector2.from_angle(TAU * i / count + 0.4) * (90.0 + 12.0 * (i % 3))
		spawner.spawn_at(at, clampi(level, 1, Leveling.MAX_LEVEL), rank, args[0])
	_ok("Summoned %d %s (level %d)." % [count, EnemyDB.ENEMIES[args[0]].get("name", args[0]), level])
	return true


func _boss(args: PackedStringArray) -> bool:
	if args.is_empty() or not BossDB.BOSSES.has(args[0]):
		_err("Usage: boss <boss id> [level]. Tab lists bosses.")
		return false
	var data: Dictionary = BossDB.BOSSES[args[0]]
	var level := int(args[1]) if args.size() > 1 and args[1].is_valid_int() else _player.leveling.level
	var spawner: EnemySpawner = _main.get_node("Enemies")
	var boss: Enemy = spawner.enemy_scene.instantiate()
	boss.boss_id = args[0]
	boss.position = _player.global_position + Vector2(0, -140)
	boss.target = _player
	boss.configure(clampi(level, 1, Leveling.MAX_LEVEL), Enemy.Rank.BOSS, data["monster"])
	boss.lair_home = boss.position
	boss.wants_minion.connect(func(from: Enemy) -> void:
		spawner.spawn_at(from.global_position + Vector2.from_angle(randf() * TAU) * 70.0, from.level, Enemy.Rank.NORMAL, from.enemy_id))
	spawner.add_child(boss)
	_ok("Summoned %s (level %d)." % [data["name"], level])
	return true


func _arena(args: PackedStringArray) -> bool:
	if args.is_empty() or not BossDB.BOSSES.has(args[0]):
		_err("Usage: arena <boss id> [level]. Tab lists bosses.")
		return false
	var instances: Instances = _main.get_node_or_null("Instances")
	if instances == null:
		return false
	var level := int(args[1]) if args.size() > 1 and args[1].is_valid_int() else _player.leveling.level
	instances.enter_boss_arena(args[0], clampi(level, 1, Leveling.MAX_LEVEL), Callable())
	_ok("Into %s's arena." % BossDB.BOSSES[args[0]]["name"])
	return true


func _give(args: PackedStringArray) -> bool:
	if args.is_empty():
		_err("Usage: give <item> [count] [rarity 0-5]. Tab lists items.")
		return false
	var id := args[0]
	if id == "gold":
		return _gold(args.slice(1))
	if not ItemDB.ITEMS.has(id):
		_err("No item \"%s\"." % id)
		return false
	var count := clampi(int(args[1]), 1, 9999) if args.size() > 1 and args[1].is_valid_int() else 1
	var rarity := clampi(int(args[2]), 0, 5) if args.size() > 2 and args[2].is_valid_int() else -1
	var given := 0
	var data: Dictionary = ItemDB.ITEMS[id]
	if data.has("slot") and not data.has("material_rarity"):
		# Gear: made at your level, one at a time.
		var was := Unlocks.everything_open
		Unlocks.everything_open = true
		for i in mini(count, 50):
			var item := LootGenerator.make_equipment(_player.leveling.level, rarity if rarity >= 0 else 1, id)
			if item and _player.inventory.add(item):
				given += 1
		Unlocks.everything_open = was
	else:
		var left := count
		while left > 0:
			var item := Item.create(id, mini(left, ItemDB.MAX_STACK))
			if rarity >= 0 and not data.has("material_rarity"):
				item.rarity = rarity
			var amount := item.count
			if not _player.inventory.add(item):
				break
			given += amount
			left -= amount
	if given == 0:
		_err("No room in the bag.")
		return false
	_ok("Gave %d %s." % [given, data.get("name", id)])
	return true


func _gold(args: PackedStringArray) -> bool:
	if args.is_empty() or not args[0].is_valid_int():
		_err("Usage: gold <amount>")
		return false
	_player.inventory.add_gold(int(args[0]))
	_player.inventory.changed.emit()
	_ok("Gold: %d." % _player.inventory.gold)
	return true


func _xp(args: PackedStringArray) -> bool:
	if args.is_empty() or not args[0].is_valid_int():
		_err("Usage: xp <amount>")
		return false
	_player.leveling.add_xp(int(args[0]), "dev")
	if _player.leveling.is_max_level():
		_ok("Level %d, max level." % _player.leveling.level)
	else:
		_ok("Level %d, %d / %d xp." % [_player.leveling.level, _player.leveling.xp, _player.leveling.xp_to_next()])
	return true


func _level(args: PackedStringArray) -> bool:
	if args.is_empty() or not args[0].is_valid_int():
		_err("Usage: level <1-%d>" % Leveling.MAX_LEVEL)
		return false
	set_level(int(args[0]))
	_ok("Level %d." % _player.leveling.level)
	return true


## Jumps to a level. Going up gives the attribute and talent points those
## levels would have; going down keeps what you have.
func set_level(target: int) -> void:
	var leveling := _player.leveling
	target = clampi(target, 1, Leveling.MAX_LEVEL)
	var old := leveling.level
	if target > old:
		_player.attributes.grant_points((target - old) * Leveling.STAT_POINTS_PER_LEVEL)
		@warning_ignore("integer_division")
		leveling.talent_points += target / Leveling.LEVELS_PER_TALENT_POINT - old / Leveling.LEVELS_PER_TALENT_POINT
	elif target < old:
		# Going down takes back the points of the levels left behind, so a
		# lower test level plays as that level would: what was spent comes
		# back first, then the extra is taken away (points from anything else
		# are kept).
		_player.attributes.reset()
		_player.attributes.unspent = maxi(_player.attributes.unspent - (old - target) * Leveling.STAT_POINTS_PER_LEVEL, 0)
		_player.attributes.grant_points(0)
		_player.talents.reset()
		@warning_ignore("integer_division")
		leveling.talent_points = maxi(leveling.talent_points - (old / Leveling.LEVELS_PER_TALENT_POINT - target / Leveling.LEVELS_PER_TALENT_POINT), 0)
	# Each level on the way up, as earning it would: the second class's
	# abilities open and each milestone is reached (one banner at the end).
	for step in range(old + 1, target + 1):
		leveling.level = step
		_player._second_class_grew(step)
		if step % Leveling.MILESTONE_INTERVAL == 0:
			Events.milestone_reached.emit(step)
	leveling.level = target
	leveling.xp = 0
	if target > old:
		Events.level_up.emit(target)
	leveling.xp_changed.emit(leveling.xp, leveling.xp_to_next())
	_player._restore_all()
	SaveGame.request_save()


func _heal() -> bool:
	_player._restore_all()
	_ok("Healed.")
	return true


func _god(args: PackedStringArray) -> bool:
	god = (args[0].to_lower() in ["on", "1", "true"]) if not args.is_empty() else not god
	_player.health.godmode = god
	_ok("God mode %s." % ("on" if god else "off"))
	return true


func _speed(args: PackedStringArray) -> bool:
	if args.is_empty() or not args[0].is_valid_float():
		_err("Usage: speed <multiplier>")
		return false
	var times := clampf(float(args[0]), 0.1, 20.0)
	_player.buffs.remove("dev_speed")
	if not is_equal_approx(times, 1.0):
		_player.buffs.add("dev_speed", "Dev speed", 86400.0, {"move_speed": {"percent": times - 1.0}})
	_ok("Speed x%s." % args[0])
	return true


func _kill(args: PackedStringArray) -> bool:
	var reach := (float(args[0]) if not args.is_empty() and args[0].is_valid_float() else 20.0) * TerrainTiles.TILE_SIZE
	var killed := 0
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy and is_instance_valid(enemy) and enemy.global_position.distance_to(_player.global_position) <= reach and not enemy.health.is_dead():
			enemy.health.take_damage(enemy.health.current + 1.0)
			killed += 1
	_ok("Killed %d." % killed)
	return true


func _time(args: PackedStringArray) -> bool:
	if args.is_empty():
		_err("Usage: time <day|noon|dusk|night|midnight|0-24>")
		return false
	var hour: float
	if TIMES.has(args[0].to_lower()):
		hour = TIMES[args[0].to_lower()]
	elif args[0].is_valid_float():
		hour = fposmod(float(args[0]), 24.0)
	else:
		_err("Not a time: %s" % args[0])
		return false
	var day_night: DayNight = _main.get_node("DayNight")
	day_night.time = hour / 24.0
	_ok("Time %s." % day_night.clock())
	return true


func _weather(args: PackedStringArray) -> bool:
	if args.is_empty():
		_err("Usage: weather <clear|auto|%s>" % "|".join(Atmosphere.WEATHERS.keys()))
		return false
	var want := " ".join(args).replace("_", " ")
	if want.to_lower() == "auto":
		forced_weather = ""
		_ok("The weather is the sky's again.")
		return true
	if want.to_lower() == "clear":
		forced_weather = "clear"
		_ok("Clear skies.")
		return true
	for kind: String in Atmosphere.WEATHERS:
		if kind.to_lower() == want.to_lower():
			forced_weather = kind
			_ok("Weather: %s." % kind)
			return true
	_err("No weather \"%s\". Try: clear, auto, %s" % [want, ", ".join(Atmosphere.WEATHERS.keys())])
	return false


func _unlock(args: PackedStringArray) -> bool:
	var off: bool = not args.is_empty() and args[0].to_lower() in ["off", "reset", "none"]
	Unlocks.everything_open = not off
	_ok("Every feature open." if not off else "Features open by level again.")
	return true


func _pos() -> bool:
	var here := _here()
	print_line("Tile %d, %d. Land level %d (area %s). %d tiles from the start. %s" % [here.x, here.y,
		_world.generator.enemy_level_at(here), WorldGenerator.range_text(_world.generator.enemy_range_at(here)), roundi(Vector2(here).length()), "Inside a place." if _player.indoors else ""])
	return true


# --- completion and history ------------------------------------------------

## The words that may come at a position of a command.
func options_for(command: String, index: int) -> PackedStringArray:
	var out := PackedStringArray()
	match [command, index]:
		["help", 0]:
			for entry: Array in COMMANDS:
				out.append(entry[0])
		["tp", 0]:
			out = place_kinds()
			out.append_array(["home", "spawn", "waypoint", "~"])
		["locate", 0]:
			out = place_kinds()
			out.append("list")
		["summon", 0]:
			out = PackedStringArray(EnemyDB.ENEMIES.keys())
		["summon", 2]:
			out = PackedStringArray(RANKS.keys())
		["boss", 0], ["arena", 0]:
			out = PackedStringArray(BossDB.BOSSES.keys())
		["give", 0]:
			out = PackedStringArray(ItemDB.ITEMS.keys())
			out.append("gold")
		["time", 0]:
			out = PackedStringArray(TIMES.keys())
		["weather", 0]:
			out = PackedStringArray(["clear", "auto"])
			out.append_array(PackedStringArray(Atmosphere.WEATHERS.keys()))
		["god", 0]:
			out = PackedStringArray(["on", "off"])
		["unlock", 0]:
			out = PackedStringArray(["all", "off"])
	out.sort()
	return out


## Matches for what is being typed: [stem before the word, matches].
func _matches(text: String) -> Array:
	var bare := text.trim_prefix("/")
	var words := bare.split(" ", true)
	var last := words[words.size() - 1].to_lower()
	var stem := text.substr(0, text.length() - words[words.size() - 1].length())
	var pool: PackedStringArray
	if words.size() == 1:
		pool = PackedStringArray()
		for entry: Array in COMMANDS:
			pool.append(entry[0])
	else:
		pool = options_for(words[0].to_lower(), words.size() - 2)
	var found := PackedStringArray()
	for option in pool:
		if option.to_lower().begins_with(last):
			found.append(option)
	if found.is_empty() and last.length() >= 2:
		for option in pool:
			if last in option.to_lower():
				found.append(option)
	return [stem, found]


func _show_hints() -> void:
	var text := _field.text
	if text.strip_edges() == "":
		_hints.text = "help  tp  locate  summon  boss  give  gold  xp  level  heal  god  speed  kill  time  weather  unlock  pos"
		return
	var words := text.trim_prefix("/").split(" ", true)
	var usage := ""
	for entry: Array in COMMANDS:
		if entry[0] == words[0].to_lower():
			usage = entry[1]
	var result := _matches(text)
	var found: PackedStringArray = result[1]
	var shown := "  ".join(found.slice(0, 12)) + ("  ... (%d)" % found.size() if found.size() > 12 else "")
	_hints.text = usage if found.is_empty() or (words.size() > 1 and words[words.size() - 1] == "" and usage != "" and found.size() > 40) else shown
	if usage != "" and not found.is_empty() and words.size() > 1:
		_hints.text = usage + "\n" + shown


func _complete() -> void:
	if _tab_index < 0:
		var result := _matches(_field.text)
		_tab_stem = result[0]
		_tab_options = result[1]
		if _tab_options.is_empty():
			return
	_tab_index = (_tab_index + 1) % _tab_options.size()
	var chosen := _tab_options[_tab_index]
	_completing = true
	_field.text = _tab_stem + chosen + (" " if _tab_options.size() == 1 else "")
	_completing = false
	_field.caret_column = _field.text.length()
	if _tab_options.size() == 1:
		_tab_index = -1
	_show_hints()


func _walk_history(step: int) -> void:
	if _history.is_empty():
		return
	_history_at = clampi(_history_at + step, -1, _history.size() - 1)
	_field.text = "" if _history_at < 0 else _history[_history.size() - 1 - _history_at]
	_field.caret_column = _field.text.length()
