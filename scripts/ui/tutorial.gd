class_name Tutorial
extends CanvasLayer
## The guided first minutes of a new world: a card above the hotbar that
## teaches one thing at a time (moving, the dash, attacking, the parry,
## gathering, crafting, the bag, the hotbar, the Quest Book and the
## Handbook) and moves on by itself the moment the player has done it.
##
## It starts by itself in a new world, after the look round the screen
## (ScreenTour), while Settings > Interface > "Show the
## tutorial in new worlds" is on, and the same page has a button to play it
## again. Every card can skip its step or end the tutorial. It keeps out of
## the way: hidden while a menu is open, the game is paused, in photo mode
## or after death. Where it got to is saved with the character, so it
## carries on after loading. Keys are shown as they are bound now.
##
## After it, the Quest Book's Main Story ("The First Step") and its Lessons
## (one for each feature as it opens) carry on the teaching, and the
## Handbook (Handbook) explains everything at length.

## A step: {"id", "title", "text" (keys as {action}, see Handbook.words),
##   and what finishes it: "move" (walk a little), "actions" (any of these
##   pressed, "count" times), "gather" (something gathered), "craft"
##   (something crafted) or "screen" (that menu screen opened)}.
const STEPS: Array[Dictionary] = [
	{"id": "move", "title": "Find your feet", "move": true,
		"text": "Walk with {move_up} {move_left} {move_down} {move_right}. {sprint} sprints, for as long as your stamina lasts."},
	{"id": "dash", "title": "Dash", "actions": ["dodge"],
		"text": "Press {dodge} to dash. Nothing can hurt you while a dash lasts, so it carries you clear of a big blow."},
	{"id": "attack", "title": "Strike", "actions": ["attack"], "count": 3,
		"text": "Press {attack} to swing at whatever you point at. Land blow after blow and the last of a combo is a finisher."},
	{"id": "parry", "title": "Parry", "actions": ["parry"],
		"text": "Press {parry} just as a blow lands, facing it: the blow is turned aside and its attacker is left open to a finisher. Try it now. A parry that catches nothing leaves you off balance for a moment."},
	{"id": "gather", "title": "Gather wood", "gather": true,
		"text": "Click a tree with {attack} to cut wood; the hatchet comes to hand by itself. Rocks and ore want the pickaxe, plants only your hands."},
	{"id": "craft", "title": "Make torches", "craft": true,
		"text": "Press {open_crafting} to open Crafting and make torches: one log makes three, by hand, no table needed. Nights are dark, so keep some."},
	{"id": "bag", "title": "Your bag", "screen": "inventory",
		"text": "Press {open_inventory} to open your bag. Everything you carry is there, beside what you wear."},
	{"id": "hotbar", "title": "The hotbar", "count": 1,
		"actions": ["hotbar_1", "hotbar_2", "hotbar_3", "hotbar_4", "hotbar_5", "hotbar_6", "hotbar_7", "hotbar_8", "hotbar_9", "hotbar_10", "quick_use"],
		"text": "Keys {hotbar_1} to {hotbar_7} take a style, magic, weapon or tool in hand. {hotbar_8} and {hotbar_9} hold potions, {hotbar_10} holds food, and {quick_use} drinks a potion. Press one now."},
	{"id": "quests", "title": "The Quest Book", "screen": "journal",
		"text": "Press {open_quests} for the Quest Book. The Main Story shows your next step, and a Lesson teaches each new feature as it opens."},
	{"id": "handbook", "title": "The Handbook", "screen": "handbook",
		"text": "Press {open_handbook} for the Handbook. It explains every part of the game, and gains a page each time something new opens."},
]
## Seconds of walking that finish the first step, or pixels walked.
const MOVE_SECONDS := 1.2
const MOVE_DISTANCE := 220.0
## Seconds of play before the first card, so the world can settle in.
const START_DELAY := 3.0
## How long a finished step shows its tick before the next.
const DONE_PAUSE := 0.9
## How long the last card stays.
const LAST_CARD_SECONDS := 14.0

## The tutorial of the world being played (null on the title screen).
static var current: Tutorial = null
## Asked for from the title screen's settings: starts in the next world.
static var replay_pending := false

var _player: Player
var _menus: Node
var _active := false
var _done := false
var _loaded := false
## Index into STEPS; STEPS.size() is the last card.
var _step := 0
var _presses := 0
var _moved := 0.0
var _walked := 0.0
var _last_position := Vector2.INF
var _wait := START_DELAY
## Seconds left on a finished step's tick, or on the last card.
var _tick := 0.0
var _finishing := false

var _panel: PanelContainer
var _counter: Label
var _title: Label
var _text: RichTextLabel
var _skip: Button
var _end: Button
var _handbook: Button


func setup(player: Player) -> void:
	_player = player
	_menus = player.get_parent().get_node_or_null("Menus")
	layer = 5
	process_mode = Node.PROCESS_MODE_ALWAYS
	current = self
	_build_card()
	SaveGame.register("tutorial", self)
	if replay_pending:
		replay_pending = false
		restart()
	elif not _loaded and GameSettings.tutorial and player.leveling.level <= 1:
		_begin(0)
	Events.resource_gathered.connect(func(_info: Dictionary) -> void: _note("gather"))
	Events.item_crafted.connect(func(_recipe: String) -> void: _note("craft"))
	GameSettings.changed.connect(func() -> void:
		# Turning the tutorial off ends one under way.
		if not GameSettings.tutorial and _active:
			_finish())


func _exit_tree() -> void:
	if current == self:
		current = null


## True in a world with no tutorial saved yet: a new one.
func is_new() -> bool:
	return not _loaded


## Plays the tutorial again from its first step.
func restart() -> void:
	_begin(0)
	_wait = 0.6


func _begin(step: int) -> void:
	_active = true
	_done = false
	_finishing = false
	_step = clampi(step, 0, STEPS.size())
	_reset_progress()
	_wait = START_DELAY
	_panel.visible = false


func _reset_progress() -> void:
	_presses = 0
	_moved = 0.0
	_walked = 0.0
	_last_position = Vector2.INF
	_tick = 0.0


func _build_card() -> void:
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
	_text.custom_minimum_size = Vector2(440, 0)
	_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UITheme.font_size(_text, 15, "normal_font_size")
	box.add_child(_text)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 8)
	buttons.alignment = BoxContainer.ALIGNMENT_END
	box.add_child(buttons)
	_handbook = UITheme.primary_button("Open the Handbook", func() -> void:
		_finish()
		if _menus:
			_menus.open("handbook")
	, 180.0)
	buttons.add_child(_handbook)
	_skip = UITheme.button("Skip step", _complete, 110.0)
	buttons.add_child(_skip)
	_end = UITheme.button("End tutorial", func() -> void:
		_finish()
		Events.announcement.emit("", "Tutorial ended. Settings > Interface can play it again.")
	, 130.0)
	buttons.add_child(_end)
	for button: Button in [_handbook, _skip, _end]:
		UITheme.font_size(button, 14)
		button.custom_minimum_size.y = 30.0
		button.focus_mode = Control.FOCUS_NONE


## Shows the card for the step the tutorial is on.
func _show_step() -> void:
	var last: bool = _step >= STEPS.size()
	_counter.text = "TUTORIAL" if last else "TUTORIAL  ·  %d of %d" % [_step + 1, STEPS.size()]
	_title.remove_theme_color_override("font_color")
	if last:
		_title.text = "You're ready"
		_text.text = Handbook.words("Follow the Main Story in the quest tracker: it starts with The First Step. The Handbook ({open_handbook}) has a page for everything, and Settings > Interface can play this tutorial again.")
		_tick = LAST_CARD_SECONDS
	else:
		var step: Dictionary = STEPS[_step]
		_title.text = step["title"]
		_text.text = Handbook.words(step["text"])
	_handbook.visible = last
	_skip.visible = not last
	_end.text = "Close" if last else "End tutorial"
	_panel.reset_size()
	_place()


func _place() -> void:
	var view := _panel.get_viewport_rect().size
	_panel.position = Vector2((view.x - _panel.size.x) / 2.0, view.y - _panel.size.y - 150.0).round()


## Whether the card may show now: in play, with nothing else in the way.
func _in_play() -> bool:
	if get_tree().paused or _player.is_dead():
		return false
	# The look round the screen comes first.
	if ScreenTour.current and ScreenTour.current.is_active():
		return false
	if _menus and _menus.is_open():
		return false
	var photo: Node = _player.get_parent().get_node_or_null("PhotoMode")
	return not (photo and photo.get("active"))


func _process(delta: float) -> void:
	if not _active or _player == null:
		return
	var playing := _in_play()
	_check_screen()
	if not playing:
		_panel.visible = false
		return
	if _wait > 0.0:
		_wait -= delta
		if _wait <= 0.0:
			_show_step()
		return
	if not _panel.visible:
		_panel.visible = true
		_place()
	if _tick > 0.0:
		_tick -= delta
		if _tick <= 0.0:
			if _step >= STEPS.size():
				_finish()
			elif _finishing:
				_finishing = false
				_step += 1
				_reset_progress()
				_show_step()
		return
	_check_moving(delta)


func _check_moving(delta: float) -> void:
	if _step >= STEPS.size() or not STEPS[_step].get("move", false):
		return
	if Input.get_vector("move_left", "move_right", "move_up", "move_down").length() > 0.3:
		_moved += delta
	if _last_position != Vector2.INF:
		_walked += minf(_player.global_position.distance_to(_last_position), 40.0)
	_last_position = _player.global_position
	if _moved >= MOVE_SECONDS or _walked >= MOVE_DISTANCE:
		_complete()


## A screen step finishes when its screen opens (the card itself is hidden
## behind the menu until it closes).
func _check_screen() -> void:
	if _wait > 0.0 or _tick > 0.0 or _step >= STEPS.size() or _menus == null:
		return
	var screen := str(STEPS[_step].get("screen", ""))
	if screen != "" and _menus.open_id() == screen:
		_complete()


func _input(event: InputEvent) -> void:
	if not _active or _wait > 0.0 or _tick > 0.0 or _step >= STEPS.size() or not _in_play():
		return
	if event.is_echo() or get_viewport().gui_get_focus_owner() is LineEdit:
		return
	var step: Dictionary = STEPS[_step]
	for action: String in step.get("actions", []):
		if InputMap.has_action(action) and event.is_action_pressed(action):
			_presses += 1
			if _presses >= int(step.get("count", 1)):
				_complete()
			return


func _note(kind: String) -> void:
	if _active and _wait <= 0.0 and _tick <= 0.0 and _step < STEPS.size() and STEPS[_step].get(kind, false):
		_complete()


## The step is done: a tick for a moment, then the next card.
func _complete() -> void:
	if not _active or _finishing or _step >= STEPS.size():
		return
	_finishing = true
	_tick = DONE_PAUSE
	_title.text = "Done: " + str(STEPS[_step]["title"])
	_title.add_theme_color_override("font_color", UITheme.GOOD)
	Audio.play("pickup", -4.0)
	SaveGame.request_save()


## Ends the tutorial for good (until it is played again).
func _finish() -> void:
	_active = false
	_done = true
	_finishing = false
	_panel.visible = false
	SaveGame.request_save()


func save_data() -> Dictionary:
	# A step being ticked off counts as done.
	return {"step": _step + (1 if _finishing else 0), "done": _done or not _active}


func load_data(data: Dictionary) -> void:
	_loaded = true
	if bool(data.get("done", true)):
		_active = false
		_done = true
	else:
		_begin(int(data.get("step", 0)))
