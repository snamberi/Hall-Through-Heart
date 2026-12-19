class_name UnlockCard
extends CanvasLayer
## When a level opens new features (Unlocks), a card rises at the top of
## the screen: "NEW AT LEVEL 25", each feature with its picture, name and
## what it does. It stays a few seconds; clicking it opens the Progression
## page at those features. The grind's milestone rewards (MilestoneRewards,
## every 50 levels from 300 to 600) rise the same way: "MILESTONE REWARD
## AT LEVEL 300". A feature opened by a deed (Race evolution, when the
## first boss falls) gets a card of its own, and clicking it opens its screen.

const SHOW_FOR := 8.0

var _player: Player
var _panel: PanelContainer
var _list: VBoxContainer
var _title: Label
var _hint: Label
## Cards waiting: [level, true for milestone rewards, false for features],
## or [0, false, feature id] for a feature opened by a deed.
var _queue: Array = []
var _left := 0.0
var _focus := ""
## The screen a click opens instead of the Progression page, or "".
var _screen := ""


func setup(player: Player) -> void:
	_player = player
	layer = 60
	process_mode = Node.PROCESS_MODE_ALWAYS
	_panel = PanelContainer.new()
	_panel.add_theme_stylebox_override("panel", UITheme.card("card_selected", 14))
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	_panel.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	_panel.visible = false
	_panel.gui_input.connect(_on_click)
	add_child(_panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	_panel.add_child(box)
	_title = UITheme.heading("", 24)
	_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(_title)
	box.add_child(UITheme.rule())
	_list = VBoxContainer.new()
	_list.add_theme_constant_override("separation", 8)
	box.add_child(_list)
	_hint = UITheme.label("Click to see it on the Progression page", 13, UITheme.DIM)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(_hint)
	Events.level_up.connect(_on_level_up)
	Events.feature_opened.connect(_on_feature_opened)


func _on_feature_opened(id: String) -> void:
	if Unlocks.feature(id).is_empty():
		return
	_queue.append([0, false, id])
	if not _panel.visible:
		_show_next.call_deferred()


var _last_level := -1


func _on_level_up(level: int) -> void:
	# Every milestone passed since the last level seen (several at once
	# when a lot of experience comes in together).
	var from := _last_level if _last_level >= 0 else level - 1
	_last_level = level
	var passed: Array = []
	for milestone: int in Unlocks.milestones():
		if milestone > from and milestone <= level:
			passed.append([milestone, false])
	for milestone: int in MilestoneRewards.levels():
		if milestone > from and milestone <= level:
			passed.append([milestone, true])
	passed.sort_custom(func(a: Array, b: Array) -> bool: return int(a[0]) < int(b[0]) if a[0] != b[0] else (not a[1]) and b[1])
	_queue.append_array(passed)
	if not _panel.visible and not _queue.is_empty():
		_show_next.call_deferred()


func _show_next() -> void:
	if _queue.is_empty():
		return
	var next: Array = _queue.pop_front()
	var milestone: int = next[0]
	var rewards: bool = next[1]
	for child in _list.get_children():
		child.queue_free()
	_screen = ""
	if next.size() > 2:
		_show_opened(str(next[2]))
		return
	if rewards:
		_show_rewards(milestone)
		return
	var features := Unlocks.opening_at(milestone)
	_title.text = "NEW AT LEVEL %d" % milestone
	_hint.text = "Click to see it on the Progression page"
	_focus = str(features[0]["id"]) if not features.is_empty() else ""
	for feature: Dictionary in features:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 12)
		_list.add_child(row)
		var picture := TextureRect.new()
		picture.texture = Unlocks.icon(feature["id"])
		picture.custom_minimum_size = Vector2(48, 48)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		row.add_child(picture)
		var words := VBoxContainer.new()
		words.add_theme_constant_override("separation", 0)
		row.add_child(words)
		words.add_child(UITheme.strong(feature["name"], 18, UITheme.HEADING))
		words.add_child(UITheme.paragraph(feature["text"], 380.0, 14, UITheme.TEXT))
	_rise()


## A feature that a deed opened, such as Race evolution after the first boss.
func _show_opened(id: String) -> void:
	var feature := Unlocks.feature(id)
	_title.text = "YOUR FIRST BOSS HAS FALLEN" if str(feature.get("after", "")) == "first_boss" else "NEW: %s" % str(feature["name"]).to_upper()
	_focus = id
	_screen = str(feature.get("screen", ""))
	_hint.text = "Click to open it" if _screen != "" else "Click to see it on the Progression page"
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	_list.add_child(row)
	var picture := TextureRect.new()
	picture.texture = Unlocks.icon(id)
	picture.custom_minimum_size = Vector2(48, 48)
	picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	row.add_child(picture)
	var words := VBoxContainer.new()
	words.add_theme_constant_override("separation", 0)
	row.add_child(words)
	words.add_child(UITheme.strong("%s is open" % feature["name"], 18, UITheme.GOLD))
	words.add_child(UITheme.paragraph(str(feature["text"]).replace(" Opens when your first boss falls.", ""), 380.0, 14, UITheme.TEXT))
	_rise()


## The grind's reward for a milestone: each with its picture and words.
func _show_rewards(milestone: int) -> void:
	_title.text = "MILESTONE REWARD AT LEVEL %d" % milestone
	_hint.text = "Click to see what the grind still holds"
	_focus = ""
	for reward: Dictionary in MilestoneRewards.at(milestone):
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 12)
		_list.add_child(row)
		var picture := TextureRect.new()
		picture.texture = MilestoneRewards.icon(reward)
		picture.custom_minimum_size = Vector2(48, 48)
		picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		picture.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		picture.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		row.add_child(picture)
		var words := VBoxContainer.new()
		words.add_theme_constant_override("separation", 0)
		row.add_child(words)
		words.add_child(UITheme.strong(reward["name"], 18, UITheme.GOLD))
		words.add_child(UITheme.paragraph(reward["text"], 380.0, 14, UITheme.TEXT))
	_rise()


func _rise() -> void:
	_panel.visible = true
	_panel.reset_size()
	var view := _panel.get_viewport_rect().size
	_panel.position = Vector2((view.x - _panel.size.x) / 2.0, 34.0).round()
	_panel.modulate.a = 0.0
	var rise := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_panel.position.y += 16.0
	rise.tween_property(_panel, "modulate:a", 1.0, 0.35)
	rise.parallel().tween_property(_panel, "position:y", _panel.position.y - 16.0, 0.35).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	_left = SHOW_FOR
	Audio.play("level_up", -6.0)


func _process(delta: float) -> void:
	if not _panel.visible:
		return
	_left -= delta
	if _left <= 0.0:
		_hide()


func _hide() -> void:
	var fall := create_tween().set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	fall.tween_property(_panel, "modulate:a", 0.0, 0.4)
	fall.tween_callback(func() -> void:
		_panel.visible = false
		if not _queue.is_empty():
			_show_next())
	_left = INF


func _on_click(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var menus: Node = _player.get_parent().get_node_or_null("Menus")
		if menus and _screen != "":
			menus.open(_screen)
		elif menus:
			var page: ProgressionMenu = menus.get_menu("progression")
			page.focus_id = _focus
			menus.open("progression")
		_hide()
