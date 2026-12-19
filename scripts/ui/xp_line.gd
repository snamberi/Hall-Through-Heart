class_name XPLine
extends Control
## The words over the slim experience bar under the portrait and the pools:
## "Experience" on the left, what is earned toward the next level on the
## right. It always names experience: Ego has its own bar above the hotbar
## (EgoBar). Its box also covers the bar beneath, so pointing at either
## shows the tooltip the HUD sets (the next level and what opens next).

const OUTLINE := Color(0.08, 0.03, 0.02, 0.9)
## Where the words sit; the bar is drawn by the HUD below them.
const BASELINE := 15.0

var _player: Player
var _font: Font


func setup(player: Player, width: float, height: float) -> void:
	_player = player
	_font = UITheme.body_bold()
	custom_minimum_size = Vector2(width, height)
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_PASS
	player.leveling.xp_changed.connect(func(_x: int, _r: int) -> void: queue_redraw())


func _draw() -> void:
	if _player == null:
		return
	var leveling := _player.leveling
	var size_px := UITheme.px(15)
	var label := "Experience"
	var numbers := "Highest level" if leveling.is_max_level() else "%s / %s" % [InventoryMenu._thousands(leveling.xp), InventoryMenu._thousands(leveling.xp_to_next())]
	var text_width := _font.get_string_size(label + "    " + numbers, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px).x
	if text_width > size.x:
		size_px = maxi(floori(float(size_px) * size.x / text_width), 10)
	var at := Vector2(0.0, BASELINE)
	draw_string_outline(_font, at, label, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, 4, OUTLINE)
	draw_string(_font, at, label, HORIZONTAL_ALIGNMENT_LEFT, -1, size_px, UITheme.ON_WORLD_GOLD)
	draw_string_outline(_font, at, numbers, HORIZONTAL_ALIGNMENT_RIGHT, size.x, size_px, 4, OUTLINE)
	draw_string(_font, at, numbers, HORIZONTAL_ALIGNMENT_RIGHT, size.x, size_px, UITheme.ON_WORLD)
