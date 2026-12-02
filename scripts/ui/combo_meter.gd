class_name ComboMeter
extends CanvasLayer
## The hit streak: every blow that lands within a breath of the last adds
## to it. A big number on the right of the screen pops with each hit, its
## colour climbing through the milestones (each with a shout and a jolt),
## and a bar under it drains until the streak lapses. Every 10 hits in a
## streak add 1% damage, up to 5%; the bonus ends with the streak.

const WINDOW := 2.4
const BONUS_PER_TEN := 0.01
const BONUS_MAX := 0.05
## [hits, shout, colour]
const MILESTONES := [[10, "FIERCE!", "f2c14e"], [25, "BRUTAL!", "ff9a2e"], [50, "SAVAGE!", "ff4d4d"], [100, "UNSTOPPABLE!", "c070ff"], [200, "LEGENDARY!", "6fe0ff"]]

var hits := 0
var best := 0
var _left := 0.0
var _player: Player
var _box: Control
var _number: Label
var _word: Label
var _shout: Label
var _bar: ColorRect
var _bar_back: ColorRect


func setup(player: Player) -> void:
	_player = player
	layer = 4
	_box = Control.new()
	_box.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
	_box.position = Vector2(-190.0, 40.0)
	_box.size = Vector2(170.0, 110.0)
	_box.pivot_offset = Vector2(85.0, 40.0)
	_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_box.visible = false
	add_child(_box)
	_number = _label(44)
	_number.size = Vector2(170.0, 50.0)
	_box.add_child(_number)
	_word = _label(16)
	_word.text = "HITS"
	_word.position = Vector2(0.0, 48.0)
	_word.size = Vector2(170.0, 20.0)
	_box.add_child(_word)
	_bar_back = ColorRect.new()
	_bar_back.color = Color(0.05, 0.03, 0.02, 0.8)
	_bar_back.position = Vector2(35.0, 72.0)
	_bar_back.size = Vector2(100.0, 5.0)
	_box.add_child(_bar_back)
	_bar = ColorRect.new()
	_bar.position = Vector2(36.0, 73.0)
	_bar.size = Vector2(98.0, 3.0)
	_box.add_child(_bar)
	_shout = _label(22)
	_shout.position = Vector2(-40.0, 82.0)
	_shout.size = Vector2(250.0, 28.0)
	_box.add_child(_shout)
	player.struck.connect(_on_struck)


func _label(size_px: int) -> Label:
	var label := Label.new()
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_override("font", UITheme.bold())
	label.add_theme_font_size_override("font_size", size_px)
	label.add_theme_color_override("font_color", Color.WHITE)
	label.add_theme_constant_override("outline_size", 7)
	label.add_theme_color_override("font_outline_color", Color(0.06, 0.03, 0.02, 0.95))
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return label


func _on_struck(_enemy: Node, _dealt: float) -> void:
	hits += 1
	best = maxi(best, hits)
	_left = WINDOW
	if hits < 2:
		return
	_box.visible = true
	_box.modulate.a = 1.0
	_number.text = str(hits)
	var colour := tier_colour(hits)
	_number.add_theme_color_override("font_color", colour)
	_bar.color = colour
	# A pop with each hit, bigger at the milestones.
	var milestone := ""
	for step: Array in MILESTONES:
		if hits == int(step[0]):
			milestone = step[1]
	_box.scale = Vector2.ONE * (1.45 if milestone != "" else 1.18)
	var pop := create_tween()
	pop.tween_property(_box, "scale", Vector2.ONE, 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	if milestone != "":
		_shout.text = milestone
		_shout.add_theme_color_override("font_color", colour)
		_shout.modulate.a = 1.0
		var fade := create_tween()
		fade.tween_interval(0.9)
		fade.tween_property(_shout, "modulate:a", 0.0, 0.5)
		Audio.play_note("level_up", 1.0 + MILESTONES.map(func(s: Array) -> int: return s[0]).find(hits) * 0.12, -8.0)
		if _player:
			_player.shake_camera_toward(Vector2.UP, 2.0)
	_apply()


func _process(delta: float) -> void:
	if hits == 0:
		return
	_left -= delta
	_bar.size.x = 98.0 * clampf(_left / WINDOW, 0.0, 1.0)
	if _left <= 0.0:
		hits = 0
		_apply()
		var fade := create_tween()
		fade.tween_property(_box, "modulate:a", 0.0, 0.35)
		fade.tween_callback(func() -> void: _box.visible = false)


## The colour of a streak this long.
static func tier_colour(count: int) -> Color:
	var colour := Color.WHITE
	for step: Array in MILESTONES:
		if count >= int(step[0]):
			colour = Color(step[2])
	return colour


## The damage bonus a streak this long gives.
static func bonus(count: int) -> float:
	return minf(floorf(count / 10.0) * BONUS_PER_TEN, BONUS_MAX)


func _apply() -> void:
	if _player == null or _player.stats == null:
		return
	var extra := bonus(hits)
	if extra > 0.0:
		_player.stats.set_modifiers_quietly("combo", {"physical_damage": {"percent": extra}})
	else:
		_player.stats.clear_modifiers("combo")
