class_name ScreenTour
extends CanvasLayer
## A look round the screen before a new world's first steps: the game
## pauses, everything goes dim but one part of the screen, framed in gold
## with an arrow to it, and a card beside it says what it is. First the
## game screen itself (health and the pools, experience, the Menu button,
## the minimap, the quest tracker, the abilities and the hotbar), then the
## Menu, opened for real, and its main screens one by one. Next, Back and
## Skip tour on every card (or Enter, the arrows and Esc).
##
## It plays once, in a new world, before the guided tutorial (Tutorial),
## while Settings > Interface > "Show the guided tutorial in new worlds" is
## on. Worlds already under way are left alone. Settings > Interface and the
## Handbook's "Your Screen" page can play it again. Whether it has been seen
## is saved with the character.

## A step: {"id", "title", "text" (keys as {action}, see Handbook.words),
##   "targets": what to frame ("hud:<part>" for a part of the game screen,
##   see HUD.tour_rect, "hub:<screen id>" for a way into a screen on the
##   Menu, "hub:window" for the whole Menu; none for a card in the middle),
##   "menu": true to show it with the Menu open}.
## A step whose part is not on the screen (the minimap turned off, no
## quests tracked) is passed by.
const STEPS: Array[Dictionary] = [
	{"id": "welcome", "title": "Welcome to Hall Through Heart",
		"text": "Before you set off, a quick look round your screen and the Menu. Next (or Enter) goes on, Back steps back, and Skip tour (or Esc) ends it. Settings and the Handbook can play it again."},
	{"id": "status", "title": "Health, mana and stamina", "targets": ["hud:status"],
		"text": "Your face, and your three pools. Red is health: lose it all and you fall. Blue is mana, which magic uses. Gold is stamina, used by sprinting and the dash. The tag at their end is your level."},
	{"id": "experience", "title": "Experience", "targets": ["hud:experience"],
		"text": "The thin gold line fills with experience. Fill it and you level up. Point at it to see what opens at the next milestone."},
	{"id": "menu_button", "title": "The Menu button", "targets": ["hud:menu"],
		"text": "Menu opens every screen of the game ({toggle_menu}). A number on it means something waits for you, like points to spend. Beside it are the bag ({open_inventory}), the Quest Book ({open_quests}) and the map ({open_map}). Buffs and effects show below."},
	{"id": "minimap", "title": "The minimap", "targets": ["hud:minimap"],
		"text": "The land round you, with you in the middle and north at the top. Settings > Interface can hide it."},
	{"id": "tracker", "title": "The quest tracker", "targets": ["hud:tracker"],
		"text": "The quests you track, and what each still needs. The Main Story's next step is always here, so it is the place to look when you wonder what to do."},
	{"id": "abilities", "title": "Your abilities", "targets": ["hud:abilities"],
		"text": "Four abilities, on {ability_1} {ability_2} {ability_3} {ability_4}. You have three sets of them: your weapon's, the universal set and your class's. {ability_swap} switches set, and the bar names the one in use."},
	{"id": "hotbar", "title": "The hotbar", "targets": ["hud:hotbar"],
		"text": "{hotbar_1} to {hotbar_7} take a style, magic, a weapon or a tool in hand. {hotbar_8} and {hotbar_9} hold potions, {hotbar_10} holds food, and {quick_use} drinks a potion. You can click a slot too."},
	{"id": "menu", "title": "The Menu", "targets": ["hub:window"], "menu": true,
		"text": "This is the Menu. Its top shows your hero: level, experience and points to spend. Every screen opens from here, and the number keys 1 to 0 open the big tiles."},
	{"id": "inventory", "title": "Inventory", "targets": ["hub:inventory"], "menu": true,
		"text": "Your bag, and the character with everything you wear. {open_inventory} opens it from anywhere."},
	{"id": "crafting", "title": "Crafting", "targets": ["hub:crafting"], "menu": true,
		"text": "Make things by hand, or at a crafting table close by. {open_crafting} opens it from anywhere."},
	{"id": "abilities_screen", "title": "Abilities", "targets": ["hub:abilities"], "menu": true,
		"text": "Choose what goes in each of your three ability sets, and rank abilities up. Settings > Comfort sets the order {ability_swap} switches the sets in."},
	{"id": "character", "title": "Class and Character", "targets": ["hub:class", "hub:attributes"], "menu": true,
		"text": "At level 10 you choose a class. Every level gives 5 attribute points to spend on Character. A number on a tile means something waits there."},
	{"id": "quests", "title": "Quests", "targets": ["hub:journal"], "menu": true,
		"text": "The Quest Book ({open_quests}). Pick a chapter to see it as a tree of quests joined by their paths. The Main Story always shows your next step, and Lessons teach each new feature."},
	{"id": "map", "title": "Map", "targets": ["hub:map"], "menu": true,
		"text": "The land as far as you have walked, with the places you have found ({open_map})."},
	{"id": "evolution", "title": "Evolution", "targets": ["hub:evolution"], "menu": true,
		"text": "Your race's paths of evolution. It opens when your first boss falls. Until a screen opens, it shows when it will."},
	{"id": "handbook", "title": "The Handbook", "targets": ["hub:handbook"], "menu": true,
		"text": "How everything works, a page for each part of the game ({open_handbook}). It gains a page each time something new opens."},
	{"id": "settings", "title": "Settings", "targets": ["hub:settings"], "menu": true,
		"text": "Sound, display, controls and keys. Settings > Interface can play this tour and the tutorial again."},
	{"id": "done", "title": "That's your screen",
		"text": "Now for your first steps. A card above the hotbar teaches one thing at a time, and moves on as soon as you have done it."},
]
## Seconds of play before the tour, so the world can settle in.
const START_DELAY := 1.2
## Room kept round a framed part, and between it and the card.
const PAD := 6.0
const GAP := 26.0
## How dark the rest of the screen goes.
const DIM := Color(0.035, 0.024, 0.016, 0.74)

## The tour of the world being played (null on the title screen).
static var current: ScreenTour = null
## Asked for from the title screen's settings: plays in the next world.
static var replay_pending := false
## False while the test suites run, so their games are never paused.
static var auto_start := true

var _player: Player
var _menus: Node
var _hud: Node
## Waiting to start (a new world, or asked to play again).
var _pending := false
var _active := false
var _done := false
var _loaded := false
var _wait := START_DELAY
var _index := 0
var _time := 0.0
## Where the framed part is now (empty for a card in the middle).
var _hole := Rect2()

var _shade: Control
var _panel: PanelContainer
var _counter: Label
var _title: Label
var _text: RichTextLabel
var _back: Button
var _next: Button
var _skip: Button


func setup(player: Player) -> void:
	_player = player
	_menus = player.get_parent().get_node_or_null("Menus")
	_hud = player.get_parent().get_node_or_null("HUD")
	# Over the menus (10), so it can frame things on them too.
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	current = self
	_build()
	SaveGame.register("screen_tour", self)
	if replay_pending:
		replay_pending = false
		restart()
	elif auto_start and not _loaded and GameSettings.tutorial and player.leveling.level <= 1 and not SaveGame.guest \
			and (Tutorial.current == null or Tutorial.current.is_new()):
		_pending = true
		_wait = START_DELAY


func _exit_tree() -> void:
	if current == self:
		current = null


## True while the tour is showing (the guided tutorial waits for it).
func is_active() -> bool:
	return _active or _pending


## Plays the tour again from its first card, once back in the game.
func restart() -> void:
	_pending = true
	_wait = 0.3


func _build() -> void:
	_shade = Control.new()
	_shade.set_anchors_preset(Control.PRESET_FULL_RECT)
	# Catches every click, so nothing under the tour is pressed by mistake.
	_shade.mouse_filter = Control.MOUSE_FILTER_STOP
	_shade.draw.connect(_draw_shade)
	_shade.visible = false
	add_child(_shade)
	_panel = PanelContainer.new()
	_panel.theme = UITheme.get_theme()
	var plate := UITheme.hud_plate()
	plate.content_margin_left = 22.0
	plate.content_margin_right = 22.0
	plate.content_margin_top = 18.0
	plate.content_margin_bottom = 18.0
	_panel.add_theme_stylebox_override("panel", plate)
	_panel.visible = false
	add_child(_panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 6)
	_panel.add_child(box)
	_counter = UITheme.label("", 13, UITheme.DIM)
	box.add_child(_counter)
	_title = UITheme.heading("", 21)
	box.add_child(_title)
	_text = RichTextLabel.new()
	_text.bbcode_enabled = true
	_text.fit_content = true
	_text.scroll_active = false
	_text.custom_minimum_size = Vector2(400, 0)
	_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UITheme.font_size(_text, 15, "normal_font_size")
	box.add_child(_text)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 8)
	box.add_child(buttons)
	_skip = UITheme.button("Skip tour", _finish, 110.0)
	buttons.add_child(_skip)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	buttons.add_child(spacer)
	_back = UITheme.button("Back", func() -> void: _go(_index - 1, -1), 90.0)
	buttons.add_child(_back)
	_next = UITheme.primary_button("Next", next, 110.0)
	buttons.add_child(_next)
	for button: Button in [_skip, _back, _next]:
		UITheme.font_size(button, 14)
		button.custom_minimum_size.y = 30.0
		button.focus_mode = Control.FOCUS_NONE


## Whether the tour may begin now: in play, with nothing else in the way.
func _can_start() -> bool:
	if get_tree().paused or _player.is_dead() or BuildPalette.on:
		return false
	if _menus and _menus.is_open():
		return false
	var photo: Node = _player.get_parent().get_node_or_null("PhotoMode")
	if photo and photo.get("active"):
		return false
	var cinematic: Node = _player.get_parent().get_node_or_null("Cinematic")
	return not (cinematic and cinematic.get("_busy"))


func _process(delta: float) -> void:
	if _player == null:
		return
	if _pending and not _active:
		if not _can_start():
			return
		_wait -= delta
		if _wait <= 0.0:
			_begin()
		return
	if not _active:
		return
	_time += delta
	# Kept paused the whole way (opening or closing the Menu unpauses).
	get_tree().paused = true
	if _player.is_dead():
		_finish()
		return
	_hole = _target_rect(STEPS[_index])
	_place()
	_shade.queue_redraw()


func _begin() -> void:
	_pending = false
	_active = true
	_time = 0.0
	_shade.visible = true
	_panel.visible = true
	get_tree().paused = true
	_go(0, 1)


## The step after this one, or the end.
func next() -> void:
	if _index >= STEPS.size() - 1:
		_finish()
	else:
		_go(_index + 1, 1)


## Shows a step; one whose part is not on the screen is passed by in the
## direction travelled.
func _go(index: int, direction: int) -> void:
	if not _active:
		return
	var step := clampi(index, 0, STEPS.size() - 1)
	while step > 0 and step < STEPS.size() - 1 and not _available(STEPS[step]):
		step += 1 if direction >= 0 else -1
	_index = step
	var info: Dictionary = STEPS[_index]
	_set_menu(bool(info.get("menu", false)))
	var shown := _index + 1
	_counter.text = "SCREEN TOUR  ·  %d of %d" % [shown, STEPS.size()]
	_title.text = str(info["title"])
	_text.text = Handbook.words(str(info["text"]))
	_back.disabled = _index == 0
	_next.text = "Start playing" if _index == STEPS.size() - 1 else "Next"
	_skip.visible = _index < STEPS.size() - 1
	_panel.reset_size()
	_hole = _target_rect(info)
	_place()
	_shade.queue_redraw()
	if _index > 0:
		Audio.play("ui_click", -10.0)


## The Menu open (on its first page) or closed, as the step wants.
func _set_menu(open: bool) -> void:
	if _menus == null:
		return
	if open and _menus.open_id() != "wheel":
		_menus.open_wheel()
	elif not open and _menus.is_open():
		_menus.close()
	get_tree().paused = true


func _available(step: Dictionary) -> bool:
	var targets: Array = step.get("targets", [])
	if targets.is_empty():
		return true
	for target: String in targets:
		if target.begins_with("hud:"):
			if _hud == null or not _hud.has_method("tour_rect") or not _hud.tour_rect(target.substr(4)).has_area():
				return false
		elif target.begins_with("hub:"):
			if _menus == null or not _menus.has_method("hub") or not _menus.hub().has_tour_target(target.substr(4)):
				return false
	return true


## Where the step's part is on the screen now (all its parts together).
func _target_rect(step: Dictionary) -> Rect2:
	var result := Rect2()
	for target: String in step.get("targets", []):
		var rect := Rect2()
		if target.begins_with("hud:") and _hud and _hud.has_method("tour_rect"):
			rect = _hud.tour_rect(target.substr(4))
		elif target.begins_with("hub:") and _menus and _menus.has_method("hub"):
			rect = _menus.hub().tour_rect(target.substr(4))
		if not rect.has_area():
			continue
		result = rect if not result.has_area() else result.merge(rect)
	if not result.has_area():
		return Rect2()
	return result.grow(PAD)


## Where a control is on the screen, its layer, scale and all.
static func screen_rect(control: Control) -> Rect2:
	if control == null or not control.is_visible_in_tree():
		return Rect2()
	var xform := control.get_global_transform_with_canvas()
	return Rect2(xform.origin, control.size * xform.get_scale())


## The card beside the framed part (below it, else above, else to a side),
## or in the middle when nothing is framed.
func _place() -> void:
	var view := _shade.get_viewport_rect().size
	var card := _panel.get_combined_minimum_size().max(_panel.size)
	_panel.size = card
	var at := (view - card) / 2.0
	if _hole.has_area():
		var middle_x := _hole.get_center().x - card.x / 2.0
		var middle_y := _hole.get_center().y - card.y / 2.0
		if _hole.end.y + GAP + card.y <= view.y - 8.0:
			at = Vector2(middle_x, _hole.end.y + GAP)
		elif _hole.position.y - GAP - card.y >= 8.0:
			at = Vector2(middle_x, _hole.position.y - GAP - card.y)
		elif _hole.end.x + GAP + card.x <= view.x - 8.0:
			at = Vector2(_hole.end.x + GAP, middle_y)
		elif _hole.position.x - GAP - card.x >= 8.0:
			at = Vector2(_hole.position.x - GAP - card.x, middle_y)
		else:
			# Too big to sit beside (the whole Menu): over its foot.
			at = Vector2((view.x - card.x) / 2.0, view.y - card.y - 24.0)
	at.x = clampf(at.x, 8.0, maxf(view.x - card.x - 8.0, 8.0))
	at.y = clampf(at.y, 8.0, maxf(view.y - card.y - 8.0, 8.0))
	_panel.position = at.round()


## The dark round the framed part, its gold frame, and an arrow from the
## card to it, all on whole pixels.
func _draw_shade() -> void:
	var view := _shade.size
	if not _hole.has_area():
		_shade.draw_rect(Rect2(Vector2.ZERO, view), DIM)
		return
	var hole := Rect2(_hole.position.round(), _hole.size.round())
	_shade.draw_rect(Rect2(0.0, 0.0, view.x, hole.position.y), DIM)
	_shade.draw_rect(Rect2(0.0, hole.end.y, view.x, view.y - hole.end.y), DIM)
	_shade.draw_rect(Rect2(0.0, hole.position.y, hole.position.x, hole.size.y), DIM)
	_shade.draw_rect(Rect2(hole.end.x, hole.position.y, view.x - hole.end.x, hole.size.y), DIM)
	# A dark edge outside, then a gold frame that brightens and fades.
	var glow := 0.65 + 0.35 * sin(_time * 4.0)
	_shade.draw_rect(hole.grow(3.0), UITheme.SHADE, false, 2.0)
	var gold := UITheme.GOLD
	gold.a = glow
	_shade.draw_rect(hole.grow(1.0), gold, false, 2.0)
	_draw_arrow(hole, glow)


func _draw_arrow(hole: Rect2, glow: float) -> void:
	var card := Rect2(_panel.position, _panel.size)
	if card.intersects(hole):
		return
	# Which way the arrow points, and where its tip sits.
	var tip := Vector2.ZERO
	var dir := Vector2.ZERO
	var bob := roundf(2.0 + 2.0 * sin(_time * 5.0))
	var span_x := clampf((maxf(card.position.x, hole.position.x) + minf(card.end.x, hole.end.x)) / 2.0, hole.position.x + 8.0, hole.end.x - 8.0)
	var span_y := clampf((maxf(card.position.y, hole.position.y) + minf(card.end.y, hole.end.y)) / 2.0, hole.position.y + 8.0, hole.end.y - 8.0)
	if card.position.y >= hole.end.y:
		dir = Vector2.UP
		tip = Vector2(span_x, hole.end.y + 4.0 + bob)
	elif card.end.y <= hole.position.y:
		dir = Vector2.DOWN
		tip = Vector2(span_x, hole.position.y - 4.0 - bob)
	elif card.position.x >= hole.end.x:
		dir = Vector2.LEFT
		tip = Vector2(hole.end.x + 4.0 + bob, span_y)
	else:
		dir = Vector2.RIGHT
		tip = Vector2(hole.position.x - 4.0 - bob, span_y)
	tip = tip.round()
	var gold := UITheme.GOLD
	gold.a = 0.75 + 0.25 * glow
	# A stepped wedge: rows two pixels deep, each two pixels wider a side,
	# with a dark edge one row out.
	const ROWS := 6
	const STEP := 2.0
	for pass_index in 2:
		var colour: Color = UITheme.SHADE if pass_index == 0 else gold
		var grow := 2.0 if pass_index == 0 else 0.0
		for row in ROWS:
			var depth := row * STEP
			var half := row * STEP + 1.0 + grow
			if dir == Vector2.UP or dir == Vector2.DOWN:
				var y := tip.y - dir.y * depth - (0.0 if dir == Vector2.UP else STEP)
				_shade.draw_rect(Rect2(tip.x - half, y - grow, half * 2.0, STEP + grow * 2.0), colour)
			else:
				var x := tip.x - dir.x * depth - (0.0 if dir == Vector2.LEFT else STEP)
				_shade.draw_rect(Rect2(x - grow, tip.y - half, STEP + grow * 2.0, half * 2.0), colour)


func _input(event: InputEvent) -> void:
	if not _active:
		return
	var key_like: bool = event is InputEventKey or event is InputEventJoypadButton or event is InputEventJoypadMotion
	if not key_like:
		return
	# Nothing reaches the game or the Menu while the tour shows.
	get_viewport().set_input_as_handled()
	if not event.is_pressed() or event.is_echo():
		return
	if event.is_action_pressed("ui_cancel"):
		_finish()
	elif event.is_action_pressed("ui_accept") or event.is_action_pressed("ui_right"):
		next()
	elif event.is_action_pressed("ui_left"):
		_go(_index - 1, -1)


## Ends the tour (until it is played again) and gives the game back.
func _finish() -> void:
	if not _active:
		return
	_active = false
	_pending = false
	_done = true
	_shade.visible = false
	_panel.visible = false
	_hole = Rect2()
	if _menus and _menus.is_open():
		_menus.close()
	get_tree().paused = false
	SaveGame.request_save()


func save_data() -> Dictionary:
	return {"done": _done or not (_active or _pending)}


func load_data(data: Dictionary) -> void:
	_loaded = true
	_done = bool(data.get("done", true))
	if not _done:
		# Saved part way through: it plays again from the start.
		_pending = true
		_wait = START_DELAY
