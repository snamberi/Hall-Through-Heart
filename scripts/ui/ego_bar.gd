class_name EgoBar
extends Control
## The Ego gauge under the pools: a little flame crown that grows taller
## with each tier, a thick bar cut into the five tiers (Humble, Proud,
## Arrogant, Vain, Insufferable) that fills violet and turns angry red, a
## tick where it starts to cost, and the tier and its price beside it.
## From Vain on the whole gauge throbs like a heartbeat. Point at it for
## what it costs now and how to bring it down.

var _player: Player
var _font: Font
var _shown := 0.0
var _time := 0.0

const BAR := Rect2(34, 6, 230, 10)


func setup(player: Player) -> void:
	_player = player
	_font = UITheme.body_bold()
	custom_minimum_size = Vector2(400, 22)
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_PASS
	player.ego.changed.connect(_refresh)
	_refresh()


func _refresh() -> void:
	tooltip_text = "Ego: %s (%d / 100)\n%s" % [_player.ego.tier(), roundi(_player.ego.value), _player.ego.describe()]


func _process(delta: float) -> void:
	if _player == null:
		return
	_time += delta
	visible = Unlocks.is_open(_player, "ego")
	if not visible:
		return
	_shown = move_toward(_shown, _player.ego.value, delta * 120.0)
	if Engine.get_process_frames() % 2 == 0:
		queue_redraw()


func _tier_index(value: float) -> int:
	for index in Ego.TIERS.size():
		if value < float(Ego.TIERS[index][0]):
			return index
	return Ego.TIERS.size() - 1


func _draw() -> void:
	if _player == null:
		return
	var ego := _player.ego
	var hot := clampf((_shown - Ego.FREE) / (Ego.MAX - Ego.FREE), 0.0, 1.0)
	var fill := Color(0.6, 0.42, 0.95).lerp(Color(0.95, 0.25, 0.3), hot)
	var tier := _tier_index(_shown)
	var beat := pow(maxf(sin(_time * 4.0), 0.0), 6.0) if tier >= 3 else 0.0
	# The crown, a tongue taller for each tier.
	var crown := Vector2(16, 13)
	for k in 5:
		var x := crown.x + (k - 2) * 4.0
		var tall := 2.0 + tier * 1.6 + (1.0 if k == 2 else 0.0) + roundf(sin(_time * 8.0 + k) * (0.5 + tier * 0.3))
		draw_rect(Rect2(x - 1, crown.y - tall, 3, tall), Color(0.05, 0.03, 0.06, 0.9))
		draw_rect(Rect2(x, crown.y - tall + 1, 1, tall - 1), fill.lightened(0.35) if tier > 0 else Color(0.5, 0.48, 0.55))
	draw_rect(Rect2(crown.x - 10, crown.y, 21, 4), Color(0.05, 0.03, 0.06, 0.9))
	draw_rect(Rect2(crown.x - 9, crown.y + 1, 19, 2), fill if tier > 0 else Color(0.5, 0.48, 0.55))
	# The bar, cut into its tiers.
	var bar := BAR
	if beat > 0.0:
		draw_rect(bar.grow(3.0 + beat * 2.0), Color(fill, 0.25 * beat))
	draw_rect(bar.grow(2.0), Color(0.071, 0.054, 0.040, 0.95))
	var share := _shown / Ego.MAX
	if share > 0.0:
		var width := roundf(bar.size.x * share)
		draw_rect(Rect2(bar.position, Vector2(width, bar.size.y)), fill)
		draw_rect(Rect2(bar.position, Vector2(width, 3)), fill.lightened(0.35))
		draw_rect(Rect2(bar.position + Vector2(0, bar.size.y - 2), Vector2(width, 2)), fill.darkened(0.3))
	for entry: Array in Ego.TIERS:
		var at := float(entry[0])
		if at >= Ego.MAX:
			continue
		var x := bar.position.x + roundf(bar.size.x * at / Ego.MAX)
		draw_rect(Rect2(x, bar.position.y, 1, bar.size.y), Color(0.071, 0.054, 0.040, 0.8))
	# Where it starts to cost.
	var tick := bar.position.x + roundf(bar.size.x * Ego.FREE / Ego.MAX)
	draw_rect(Rect2(tick, bar.position.y - 3, 1, bar.size.y + 6), Color(1, 1, 1, 0.7))
	draw_rect(bar.grow(2.0), Color(0.55, 0.45, 0.3), false, 1.0)
	var label := "%s%s" % [ego.tier(), "  -%d%%" % roundi(ego.damage_loss() * 100.0) if ego.weight() > 0.0 else ""]
	var colour := fill.lightened(0.3) if tier > 0 else Color(0.78, 0.74, 0.84)
	draw_string_outline(_font, Vector2(bar.end.x + 8, 17), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 4, Color(0, 0, 0, 0.85))
	draw_string(_font, Vector2(bar.end.x + 8, 17), label, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, colour)
