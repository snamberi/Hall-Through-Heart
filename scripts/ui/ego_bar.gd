class_name EgoBar
extends Control
## The line under the portrait and the pools: the Ego emblem in a gold
## medal (a little flame crown that grows taller with each tier, ringed by
## how full the Ego is, violet turning angry red), the tier's name, and the
## experience toward the next level at the far end, over the slim gold
## experience bar. From Vainglorious on the medal throbs like a heartbeat.
## Point at it for what the tier gives and costs. Before Ego opens, the
## line names experience alone.

var _player: Player
var _font: Font
var _shown := 0.0
var _time := 0.0
var _medal: Texture2D = UITheme.art("hud_medal")

const MEDAL := Vector2(22, 14)
const TEXT_X := 44.0
const RIGHT := 334.0


func setup(player: Player) -> void:
	_player = player
	_font = UITheme.body_bold()
	custom_minimum_size = Vector2(RIGHT + 6.0, 30)
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_PASS
	player.ego.changed.connect(_refresh)
	player.leveling.xp_changed.connect(func(_x: int, _r: int) -> void: queue_redraw())
	_refresh()


func _refresh() -> void:
	if Unlocks.is_open(_player, "ego"):
		tooltip_text = "Ego: %s (%d%%)\n%s" % [_player.ego.tier(), roundi(_player.ego.value), _player.ego.describe()]
	else:
		tooltip_text = "Experience toward level %d" % (_player.leveling.level + 1)


func _process(delta: float) -> void:
	if _player == null:
		return
	_time += delta
	_shown = move_toward(_shown, _player.ego.value, delta * 120.0)
	if Engine.get_process_frames() % 2 == 0:
		queue_redraw()


func _draw() -> void:
	if _player == null:
		return
	var open := Unlocks.is_open(_player, "ego")
	var hot := clampf(_shown / Ego.MAX, 0.0, 1.0)
	var fill := Color(0.6, 0.42, 0.95).lerp(Color(0.95, 0.25, 0.3), hot)
	var tier := Ego.index_of(_shown) if open else 0
	var beat := pow(maxf(sin(_time * 4.0), 0.0), 6.0) if tier >= 4 else 0.0
	# The medal, ringed by how full the Ego is.
	if beat > 0.0:
		draw_circle(MEDAL, 17.0 + beat * 3.0, Color(fill, 0.25 * beat))
	draw_texture(_medal, (MEDAL - _medal.get_size() / 2.0).round())
	if open and hot > 0.0:
		draw_arc(MEDAL, 15.0, -PI / 2.0, -PI / 2.0 + TAU * hot, 32, fill, 2.0)
	# Inside it, the crown, a tongue taller for each tier (or a star for
	# experience before Ego opens).
	var lit := fill.lightened(0.35) if tier > 0 else Color("f0c860")
	if open:
		var base := MEDAL + Vector2(0, 4)
		for k in 5:
			var x := base.x + (k - 2) * 3.0
			var tall := 2.0 + tier * 0.9 + (1.0 if k == 2 else 0.0) + roundf(sin(_time * 8.0 + k) * (0.4 + tier * 0.2))
			draw_rect(Rect2(x - 1, base.y - tall, 2, tall), lit)
		draw_rect(Rect2(base.x - 7, base.y, 15, 2), fill if tier > 0 else Color("c8902e"))
	else:
		for k in 4:
			var spoke := Vector2.from_angle(k * PI / 2.0) * 5.0
			draw_line(MEDAL - spoke, MEDAL + spoke, lit, 2.0)
		draw_circle(MEDAL, 2.0, Color("fff2c0"))
	# The tier's name, then the experience at the far end.
	var size_px := UITheme.px(16)
	var baseline := 20.0
	var label := _player.ego.tier() if open else "Experience"
	if open and _player.ego.tier_index() > 0:
		label += "  +%d%%" % roundi(Ego.DAMAGE[_player.ego.tier_index()] * 100.0)
	var colour := fill.lightened(0.3) if tier > 0 else UITheme.ON_WORLD
	draw_string_outline(_font, Vector2(TEXT_X, baseline), label, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, 4, Color(0.08, 0.03, 0.02, 0.9))
	draw_string(_font, Vector2(TEXT_X, baseline), label, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, colour)
	var numbers := "%s / %s" % [InventoryMenu._thousands(_player.leveling.xp), InventoryMenu._thousands(_player.leveling.xp_to_next())]
	var width := RIGHT - TEXT_X
	draw_string_outline(_font, Vector2(TEXT_X, baseline), numbers, HORIZONTAL_ALIGNMENT_RIGHT, width, size_px, 4, Color(0.08, 0.03, 0.02, 0.9))
	draw_string(_font, Vector2(TEXT_X, baseline), numbers, HORIZONTAL_ALIGNMENT_RIGHT, width, size_px, UITheme.ON_WORLD)
