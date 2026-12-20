class_name SaveTick
extends CanvasLayer
## A small tick in the bottom-right corner each time the game reaches the
## disk: a green check in a dark disc and the word Saved, which fades out
## after a moment. Saves close together keep it up rather than blinking it.

const SHOW_SECONDS := 1.6
const FADE_SECONDS := 0.5

var _mark: Control
var _left := 0.0


func _ready() -> void:
	layer = 5
	_mark = Control.new()
	_mark.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mark.anchor_left = 1.0
	_mark.anchor_right = 1.0
	_mark.anchor_top = 1.0
	_mark.anchor_bottom = 1.0
	_mark.offset_left = -96.0
	_mark.offset_right = -10.0
	_mark.offset_top = -34.0
	_mark.offset_bottom = -10.0
	_mark.modulate.a = 0.0
	_mark.draw.connect(_draw_mark)
	add_child(_mark)
	SaveGame.saved.connect(_on_saved)


func _on_saved() -> void:
	_left = SHOW_SECONDS + FADE_SECONDS
	_mark.modulate.a = 1.0


func _process(delta: float) -> void:
	if _left <= 0.0:
		return
	_left = maxf(_left - delta, 0.0)
	_mark.modulate.a = clampf(_left / FADE_SECONDS, 0.0, 1.0)


func _draw_mark() -> void:
	var font := UITheme.body_bold()
	var words := "Saved"
	var width := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
	var centre := Vector2(_mark.size.x - width - 20.0, _mark.size.y / 2.0).round()
	# The disc and its check, drawn in whole pixels.
	_mark.draw_circle(centre, 10.0, Color(0.04, 0.03, 0.03, 0.8))
	_mark.draw_arc(centre, 10.0, 0.0, TAU, 24, Color(UITheme.GOOD, 0.7), 1.0)
	_mark.draw_polyline(PackedVector2Array([centre + Vector2(-5, 0), centre + Vector2(-1.5, 4), centre + Vector2(5, -4)]), UITheme.GOOD, 2.5)
	var at := Vector2(_mark.size.x - width - 4.0, _mark.size.y / 2.0 + 5.0)
	_mark.draw_string_outline(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, 3, Color(0.04, 0.03, 0.03, 0.9))
	_mark.draw_string(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, UITheme.ON_WORLD)
