class_name PingMark
extends Node2D
## A party ping on the ground: a pin of light with a ring that spreads from
## it a few times, and the name of whoever placed it, in their colour. It
## fades away after LIFE seconds. Drawn on whole pixels.

const LIFE := 8.0
## Seconds per spreading ring.
const RING_EVERY := 1.1
const RING_REACH := 26.0

var colour := Color(1.0, 0.86, 0.4)
var who := ""
var _age := 0.0


## Places a ping in the world and returns it.
static func place(parent: Node, at: Vector2, name_text: String, tint: Color) -> PingMark:
	var mark := PingMark.new()
	mark.position = at.round()
	mark.who = name_text
	mark.colour = tint
	parent.add_child(mark)
	return mark


func _ready() -> void:
	z_index = 40


func _process(delta: float) -> void:
	_age += delta
	if _age >= LIFE:
		queue_free()
		return
	queue_redraw()


func _draw() -> void:
	var fade := clampf((LIFE - _age) / 1.5, 0.0, 1.0)
	var tint := Color(colour, fade)
	# The spreading ring, flattened to lie on the ground.
	var share := fposmod(_age, RING_EVERY) / RING_EVERY
	var reach := roundf(4.0 + RING_REACH * share)
	var ring := Color(colour, fade * (1.0 - share) * 0.9)
	var points := PackedVector2Array()
	for step in 25:
		var angle := TAU * step / 24.0
		points.append(Vector2(cos(angle) * reach, sin(angle) * reach * 0.5).round())
	draw_polyline(points, ring, 1.0)
	# The pin: a small diamond over a stem, bobbing a pixel or two.
	var bob := roundf(sin(_age * 4.0) * 2.0)
	var top := Vector2(0, -22 + bob)
	draw_rect(Rect2(-0.5, top.y + 6, 1, 14 - bob), Color(tint, fade * 0.7))
	var diamond := PackedVector2Array([top + Vector2(0, -6), top + Vector2(5, 0), top + Vector2(0, 6), top + Vector2(-5, 0)])
	draw_colored_polygon(diamond, Color(0, 0, 0, fade * 0.6))
	var inner := PackedVector2Array([top + Vector2(0, -4), top + Vector2(3, 0), top + Vector2(0, 4), top + Vector2(-3, 0)])
	draw_colored_polygon(inner, tint)
	draw_rect(Rect2(top + Vector2(-1, -2), Vector2(1, 1)), Color(1, 1, 1, fade))
	# The ground spot.
	draw_rect(Rect2(-1, -1, 3, 2), tint)
	if who != "":
		var font := UITheme.get_theme().default_font
		draw_string_outline(font, Vector2(-60, top.y - 10), who, HORIZONTAL_ALIGNMENT_CENTER, 120, 12, 3, Color(0, 0, 0, fade))
		draw_string(font, Vector2(-60, top.y - 10), who, HORIZONTAL_ALIGNMENT_CENTER, 120, 12, tint)
