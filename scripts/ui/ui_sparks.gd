class_name UiSparks
extends Control
## Small effects drawn over interface pieces, in whole pixels:
##  - a glint: a bright diagonal line that runs once across a slot (on
##    hover, and in gold when something new lands there);
##  - a forge burst: a white flash, a ring of the item's colour, sparks
##    thrown out and falling, and a few embers rising, over an item's
##    picture when it is upgraded, enchanted, infused or set with a gem.
## Each lays itself over its target, plays once and frees itself.

const GLINT_SECONDS := 0.28
const FORGE_SECONDS := 1.1

var kind := "glint"
var tint := Color(1, 1, 1)
var _age := 0.0
var _sparks: Array[Dictionary] = []


## A glint across `target` (a slot), in `tint`.
static func glint(target: Control, tint_color: Color = Color(1, 1, 0.92, 0.85)) -> void:
	_lay(target, "glint", tint_color)


## A forge burst over `target` (an item's picture).
static func forge(target: Control, tint_color: Color = Color(1.0, 0.75, 0.35)) -> void:
	var fx := _lay(target, "forge", tint_color)
	if fx == null:
		return
	for k in 28:
		var angle := randf() * TAU
		fx._sparks.append({"pos": target.size / 2.0, "vel": Vector2.from_angle(angle) * randf_range(60.0, 170.0) + Vector2(0, -40),
			"life": randf_range(0.6, 1.05), "ember": k % 4 == 0})


static func _lay(target: Control, what: String, tint_color: Color) -> UiSparks:
	if target == null or not target.is_inside_tree():
		return null
	var fx := UiSparks.new()
	fx.kind = what
	fx.tint = tint_color
	fx.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fx.z_index = 5
	target.add_child(fx)
	fx.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	return fx


func _process(delta: float) -> void:
	_age += delta
	for spark in _sparks:
		spark["vel"] += Vector2(0, -60.0 if spark["ember"] else 260.0) * delta
		spark["pos"] += spark["vel"] * delta
	queue_redraw()
	if _age > (GLINT_SECONDS if kind == "glint" else FORGE_SECONDS):
		queue_free()


func _draw() -> void:
	if kind == "glint":
		# A diagonal line, two pixels thick, crossing from the top left.
		var glint_progress := _age / GLINT_SECONDS
		var reach := size.x + size.y
		var at := -size.y + reach * glint_progress
		for y in int(size.y):
			var x := roundf(at + y * 0.6)
			if x >= 2.0 and x < size.x - 3.0 and y >= 2 and y < size.y - 2.0:
				draw_rect(Rect2(x, y, 2, 1), Color(tint, tint.a * (1.0 - glint_progress * 0.6)))
		return
	var t := _age / FORGE_SECONDS
	var c := (size / 2.0).round()
	if t < 0.18:
		draw_rect(Rect2(Vector2.ZERO, size), Color(1, 1, 1, 0.55 * (1.0 - t / 0.18)))
	var ring := roundf(6.0 + 60.0 * t)
	for k in 16:
		if k % 4 == 3:
			continue
		var p := (c + Vector2.from_angle(k * TAU / 16.0 + t) * ring).floor()
		draw_rect(Rect2(p, Vector2(2, 2)), Color(tint.lightened(0.3), 1.0 - t))
	for spark in _sparks:
		var life: float = spark["life"]
		if _age > life:
			continue
		var fade: float = 1.0 - _age / life
		var colour := Color(1.0, 0.95, 0.7) if not spark["ember"] else tint.lightened(0.2)
		var side := 3.0 if not spark["ember"] and fade > 0.5 else 2.0
		draw_rect(Rect2((spark["pos"] as Vector2).floor(), Vector2(side, side)), Color(colour, fade))
