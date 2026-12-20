class_name EgoBar
extends Control
## Ego, in a bar of its own just above the hotbar. It shows only once Ego
## opens (level 375); experience keeps its own line under the portrait and
## never turns into Ego. At the left end the gold Ego medal (its heart burns
## the Ego's colour from Proud on, and from Vainglorious it throbs like a
## heartbeat), then a framed bar that fills violet turning angry red, with a
## notch where each tier starts, the tier's name and damage bonus on the
## left and how full it is on the right. Point at it for what the tier
## gives and costs.

## Ego opened or closed (the bars round the hotbar make room for it).
signal shown_changed(shown: bool)

const WIDTH := 360.0
const HEIGHT := 30.0
const MEDAL := Vector2(16, 15)
## The bar inside its gold rim (the rim is drawn 6 pixels round it).
const BAR := Rect2(40, 7, WIDTH - 46, 16)
const OUTLINE := Color(0.08, 0.03, 0.02, 0.9)

var _player: Player
var _font: Font
var _shown := 0.0
var _time := 0.0
var _check := 0.0
var _open := false
var _emblem: Texture2D = UITheme.art("hud_emblem")
var _frame: StyleBoxTexture = UITheme._frame("hud_bar", 10, 0)


func setup(player: Player) -> void:
	_player = player
	_font = UITheme.body_bold()
	custom_minimum_size = Vector2(WIDTH, HEIGHT)
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_PASS
	_shown = player.ego.value
	player.ego.changed.connect(_refresh)
	player.leveling.xp_changed.connect(func(_x: int, _r: int) -> void: _refresh())
	_open = Unlocks.is_open(player, "ego")
	visible = _open
	_refresh()


## Whether Ego is open, so the bar is meant to be on the screen.
func is_open() -> bool:
	return _open


func _refresh() -> void:
	if _player == null:
		return
	var open := Unlocks.is_open(_player, "ego")
	if open != _open:
		_open = open
		visible = open
		shown_changed.emit(open)
	if _open:
		tooltip_text = "Ego: %s (%d%%)\n%s" % [_player.ego.tier(), roundi(_player.ego.value), _player.ego.describe()]


func _process(delta: float) -> void:
	if _player == null:
		return
	# A level set some other way (the dev panel, a loaded save) opens it too.
	_check -= delta
	if _check <= 0.0:
		_check = 0.5
		_refresh()
	if not _open or not visible:
		return
	_time += delta
	_shown = move_toward(_shown, _player.ego.value, delta * 120.0)
	if Engine.get_process_frames() % 2 == 0:
		queue_redraw()


func _draw() -> void:
	if _player == null or not _open:
		return
	var hot := clampf(_shown / Ego.MAX, 0.0, 1.0)
	var fill := Color(0.6, 0.42, 0.95).lerp(Color(0.95, 0.25, 0.3), hot)
	var tier := Ego.index_of(_shown)
	# The medal's heartbeat rests when flashes are turned down.
	var beat := pow(maxf(sin(_time * 4.0), 0.0), 6.0) if tier >= 4 and not GameSettings.reduce_flashes else 0.0
	# The trough, then the fill with a light top and a dark bottom.
	draw_rect(BAR, fill.darkened(0.84))
	var filled := Rect2(BAR.position, Vector2(roundf(BAR.size.x * hot), BAR.size.y))
	if filled.size.x > 0.0:
		draw_rect(filled, fill)
		draw_rect(Rect2(filled.position, Vector2(filled.size.x, 4.0)), fill.lightened(0.32))
		draw_rect(Rect2(filled.position + Vector2(0, filled.size.y - 4.0), Vector2(filled.size.x, 4.0)), fill.darkened(0.3))
	# A notch where each tier after Humble begins.
	for index in range(1, Ego.TIERS.size()):
		var at: float = Ego.TIERS[index][0]
		if at >= Ego.MAX:
			continue
		var x := roundf(BAR.position.x + BAR.size.x * at / Ego.MAX)
		draw_rect(Rect2(x, BAR.position.y, 1.0, BAR.size.y), Color(0.08, 0.03, 0.02, 0.6))
	# Unbound burns down: a bright strip along the bottom shows the seconds left.
	if _player.ego.unbound_left > 0.0:
		var left_share := clampf(_player.ego.unbound_left / Ego.UNBOUND_TIME, 0.0, 1.0)
		draw_rect(Rect2(BAR.position + Vector2(0, BAR.size.y - 3.0), Vector2(roundf(BAR.size.x * left_share), 3.0)), Color(1.0, 0.9, 0.55, 0.9))
	draw_style_box(_frame, BAR.grow(6.0))
	# The medal, glowing as it throbs.
	if beat > 0.0:
		draw_circle(MEDAL, 18.0 + beat * 3.0, Color(fill, 0.25 * beat))
	draw_texture(_emblem, (MEDAL - _emblem.get_size() / 2.0).round())
	if tier > 0:
		draw_circle(MEDAL, 4.0 + (0.0 if GameSettings.reduce_flashes else 0.6 * sin(_time * 6.0)), fill.lightened(0.2))
	# "Ego · Proud +5%" on the left, how full it is on the right.
	var size_px := UITheme.px(14)
	var room := BAR.size.x - 16.0
	var label := "Ego  ·  %s" % _player.ego.tier()
	var active := _player.ego.tier_index()
	var percent := "%d%%" % roundi(_player.ego.value)
	if _player.ego.unbound_left > 0.0:
		percent = "%ds left" % ceili(_player.ego.unbound_left)
	if active > 0:
		var with_bonus := "%s  +%d%%" % [label, roundi(Ego.DAMAGE[active] * 100.0)]
		if _font.get_string_size(with_bonus + "    " + percent, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x <= room:
			label = with_bonus
	var text_width := _font.get_string_size(label + "    " + percent, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x
	if text_width > room:
		size_px = maxi(floori(float(size_px) * room / text_width), 10)
	var baseline := roundf(BAR.get_center().y + (_font.get_ascent(size_px) - _font.get_descent(size_px)) / 2.0)
	var left := Vector2(BAR.position.x + 8.0, baseline)
	var text_colour := Color(1, 0.97, 0.9)
	draw_string_outline(_font, left, label, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, 4, OUTLINE)
	draw_string(_font, left, label, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, text_colour)
	draw_string_outline(_font, left, percent, HORIZONTAL_ALIGNMENT_RIGHT, room, size_px, 4, OUTLINE)
	draw_string(_font, left, percent, HORIZONTAL_ALIGNMENT_RIGHT, room, size_px, text_colour)
