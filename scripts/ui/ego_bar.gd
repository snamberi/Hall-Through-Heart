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
var _emblem: Texture2D = UITheme.art("hud_emblem")

const MEDAL := Vector2(24, 16)
const TEXT_X := 50.0


func setup(player: Player, width: float) -> void:
	_player = player
	_font = UITheme.body_bold()
	custom_minimum_size = Vector2(width, 30)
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
	if beat > 0.0:
		draw_circle(MEDAL, 18.0 + beat * 3.0, Color(fill, 0.25 * beat))
	# The gold sun, ringed by how full the Ego is; from Proud on its heart
	# burns the Ego's colour.
	if open and hot > 0.0:
		draw_arc(MEDAL, 17.0, -PI / 2.0, -PI / 2.0 + TAU * hot, 40, Color(0.08, 0.03, 0.02, 0.9), 4.0)
		draw_arc(MEDAL, 17.0, -PI / 2.0, -PI / 2.0 + TAU * hot, 40, fill, 2.0)
	draw_texture(_emblem, (MEDAL - _emblem.get_size() / 2.0).round())
	if open and tier > 0:
		draw_circle(MEDAL, 4.0 + 0.6 * sin(_time * 6.0), fill.lightened(0.2))
	# The tier's name, then the experience at the far end.
	var size_px := UITheme.px(17)
	var baseline := 22.0
	var label := _player.ego.tier() if open else "Experience"
	var numbers := "%s / %s" % [InventoryMenu._thousands(_player.leveling.xp), InventoryMenu._thousands(_player.leveling.xp_to_next())]
	var width := size.x - TEXT_X
	var active_tier := _player.ego.tier_index()
	if open and active_tier > 0:
		var with_bonus := "%s  +%d%%" % [label, roundi(Ego.DAMAGE[active_tier] * 100.0)]
		if _font.get_string_size(with_bonus + "   " + numbers, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x <= width:
			label = with_bonus
	var text_width := _font.get_string_size(label + "   " + numbers, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x
	if text_width > width:
		size_px = floori(float(size_px) * width / text_width)
	var colour := fill.lightened(0.3) if tier > 0 else UITheme.ON_WORLD
	draw_string_outline(_font, Vector2(TEXT_X, baseline), label, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, 4, Color(0.08, 0.03, 0.02, 0.9))
	draw_string(_font, Vector2(TEXT_X, baseline), label, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, colour)
	draw_string_outline(_font, Vector2(TEXT_X, baseline), numbers, HORIZONTAL_ALIGNMENT_RIGHT, width, size_px, 4, Color(0.08, 0.03, 0.02, 0.9))
	draw_string(_font, Vector2(TEXT_X, baseline), numbers, HORIZONTAL_ALIGNMENT_RIGHT, width, size_px, UITheme.ON_WORLD)
