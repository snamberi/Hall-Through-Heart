extends Node2D
## A shot in flight: a picture drawn by hand for each of 16 directions
## (tools/fx_own.py, assets/effects/projectiles.png), never a turned one:
## an arrow with its steel head, shaft and red fletching, air streaming off
## it; an arcane orb with threads twisting behind; a fireball streaming
## flame; a shard of ice. Behind a magic shot, a trail of shrinking motes
## and sparks where it has been. (Loaded by path.)
##
## `kind` is the sheet's row: 0 arrow, 1 arcane, 2 fire, 3 frost.

const SHEET: Texture2D = preload("res://assets/effects/projectiles.png")
const DIRECTIONS := 16
const FRAMES := 4
const FPS := 14.0
## The trail's colours by kind: bright, mid, deep.
const PALETTES := {
	1: [Color("f4e8ff"), Color("c8a4ff"), Color("6a40c8")],
	2: [Color("fff8ce"), Color("ff922c"), Color("de4a1e")],
	3: [Color("ffffff"), Color("c8f0ff"), Color("3a8ad0")],
}

var kind := 0
var direction := Vector2.RIGHT
## A colour cast over the whole (monsters' shots in their own colour).
var tint := Color.WHITE
var _time := 0.0
var _sprite: Sprite2D
var _turn := 0
## Where the shot has been, in world space, newest first.
var _trail: Array[Vector2] = []
var _sparks: Array = []


func _ready() -> void:
	z_index = 1
	kind = clampi(kind, 0, 3)
	_turn = posmod(roundi(direction.angle() / (TAU / DIRECTIONS)), DIRECTIONS)
	_sprite = Sprite2D.new()
	_sprite.texture = SHEET
	_sprite.hframes = DIRECTIONS * FRAMES
	_sprite.vframes = 4
	_sprite.modulate = tint
	_time = randf() * FRAMES / FPS
	add_child(_sprite)
	_show()


## Turns the shot to a new heading (a bounce, a boomerang's return).
func point(new_direction: Vector2) -> void:
	direction = new_direction
	_turn = posmod(roundi(direction.angle() / (TAU / DIRECTIONS)), DIRECTIONS)


func _show() -> void:
	_sprite.frame = kind * DIRECTIONS * FRAMES + _turn * FRAMES + int(_time * FPS) % FRAMES


func _process(delta: float) -> void:
	_time += delta
	_show()
	if kind == 0:
		return
	_trail.push_front(global_position)
	if _trail.size() > 9:
		_trail.pop_back()
	if randf() < delta * 30.0:
		var side := Vector2(-direction.y, direction.x) * randf_range(-4.0, 4.0)
		_sparks.append([global_position - direction.normalized() * 8.0 + side, 0.0])
	for spark: Array in _sparks:
		spark[1] += delta
	_sparks = _sparks.filter(func(s: Array) -> bool: return s[1] < 0.3)
	queue_redraw()


func _px(at: Vector2, c: Color, size: int = 1) -> void:
	@warning_ignore("integer_division")
	draw_rect(Rect2(at.floor() - Vector2(size / 2, size / 2), Vector2(size, size)), c * tint)


## The trail, under the shot's picture: motes shrinking and fading where it
## has been (past its own drawn tail), and sparks winking out.
func _draw() -> void:
	if kind == 0:
		return
	var colours: Array = PALETTES[kind]
	var tail := 10.0
	for i in range(1, _trail.size()):
		var at := _trail[i] - global_position
		if at.length() < tail:
			continue
		var share := 1.0 - float(i) / _trail.size()
		var c: Color = colours[1] if i < 4 else colours[2]
		_px(at, Color(c, 0.8 * share), 2 if i < 4 else 1)
	for spark: Array in _sparks:
		var fade := 1.0 - float(spark[1]) / 0.3
		_px((spark[0] as Vector2) - global_position, Color(colours[0], fade))
