class_name FishLeap
extends Node2D
const PX := preload("res://scripts/effects/pixel_draw.gd")
## The end of a cast, drawn in whole pixels. A landed fish is pulled out
## of the water in a splash and flips through the air to the player's
## hands, shedding drops (sunken treasure comes up as a glinting coin
## pouch). A fish that got away leaves a swirl and a dark shape darting off.

const LEAP_SECONDS := 0.55
const ESCAPE_SECONDS := 0.7
const SPRAY := Color(0.86, 0.96, 1.0)
const RIPPLE := Color(0.76, 0.94, 1.0)
const POUCH := Color("b07a3a")
const POUCH_EDGE := Color("5a3a1a")
const COIN := Color("ffdb72")

## The water it leaves, relative to where it lands.
var _from := Vector2.ZERO
var _tint := Color.WHITE
var _treasure := false
var _escape := false
var _age := 0.0
var _heading := 1.0
## Spray in the air: [position, velocity, seconds left].
var _drops: Array = []


## A catch leaping from `from` to `to` (world positions). `catch` is an
## item id or "treasure".
static func leap(parent: Node, from: Vector2, to: Vector2, catch: String) -> FishLeap:
	var fx := FishLeap.new()
	fx._treasure = catch == "treasure"
	fx._tint = Color("c0d0d8")
	if ItemDB.ITEMS.has(catch):
		fx._tint = ItemDB.ITEMS[catch].get("tint", fx._tint)
	parent.add_child(fx)
	fx.global_position = to
	fx._from = from - to
	fx._heading = signf(from.x - to.x) if absf(from.x - to.x) > 0.5 else 1.0
	fx._throw(8, 70.0, fx._from)
	return fx


## A fish slipping away from the float at `at`.
static func escape(parent: Node, at: Vector2) -> FishLeap:
	var fx := FishLeap.new()
	fx._escape = true
	fx._heading = 1.0 if randf() < 0.5 else -1.0
	parent.add_child(fx)
	fx.global_position = at
	fx._throw(3, 30.0, Vector2.ZERO)
	return fx


func _ready() -> void:
	z_as_relative = false
	z_index = 56


func _process(delta: float) -> void:
	_age += delta
	for drop: Array in _drops:
		drop[1].y += 260.0 * delta
		drop[0] += drop[1] * delta
		drop[2] -= delta
	_drops = _drops.filter(func(drop: Array) -> bool: return drop[2] > 0.0)
	# Drops shake loose along the way.
	if not _escape and _age < LEAP_SECONDS and randf() < delta * 14.0:
		_throw(1, 15.0, _fish_at())
	if _age >= (ESCAPE_SECONDS if _escape else LEAP_SECONDS + 0.35):
		queue_free()
	queue_redraw()


func _throw(count: int, strength: float, at: Vector2) -> void:
	for k in count:
		var velocity := Vector2(randf_range(-0.7, 0.7), -1.0).normalized() * randf_range(0.4, 1.0) * strength
		_drops.append([at + Vector2(randf_range(-3.0, 3.0), 0.0), velocity, randf_range(0.3, 0.55)])


## Where the catch is in its flight, relative to the player's hands.
func _fish_at() -> Vector2:
	var share := clampf(_age / LEAP_SECONDS, 0.0, 1.0)
	var eased := 1.0 - (1.0 - share) * (1.0 - share)
	return _from.lerp(Vector2(0, -20), eased) + Vector2(0, -sin(share * PI) * 30.0)


func _draw() -> void:
	# Rings where it left the water.
	var ring := clampf(_age / 0.6, 0.0, 1.0)
	if ring < 1.0:
		draw_set_transform(_from + Vector2(0, 2), 0.0, Vector2(1.0, 0.45))
		PX.arc(self, Vector2.ZERO, 4.0 + ring * 18.0, 0.0, TAU, 20, Color(RIPPLE, 0.9 * (1.0 - ring)), 1.0)
		draw_set_transform(Vector2.ZERO)
	for drop: Array in _drops:
		draw_rect(Rect2((drop[0] as Vector2).round(), Vector2(1, 1)), Color(SPRAY, clampf(drop[2] * 3.0, 0.0, 1.0)))
	if _escape:
		# A dark shape darting off under the surface.
		var share := clampf(_age / ESCAPE_SECONDS, 0.0, 1.0)
		var at := Vector2(_heading * share * 22.0, 3.0 + share * 2.0).round()
		var shade := Color(0.02, 0.05, 0.09, 0.55 * (1.0 - share))
		draw_rect(Rect2(at - Vector2(4, 1), Vector2(8, 3)), shade)
		draw_rect(Rect2(at.x - _heading * 5.0 - 1.0, at.y - 2.0, 2.0, 5.0), shade)
		return
	if _age > LEAP_SECONDS:
		# In hand: a wink of light, then gone.
		var wink := (_age - LEAP_SECONDS) / 0.35
		var size := roundf(sin(wink * PI) * 4.0)
		var glow := Color(1.0, 0.95, 0.75, 1.0 - wink)
		draw_rect(Rect2(-size, -20, size * 2.0 + 1.0, 1.0), glow)
		draw_rect(Rect2(0, -20 - size, 1.0, size * 2.0 + 1.0), glow)
		return
	var at := _fish_at().round()
	if _treasure:
		_draw_pouch(at)
	else:
		_draw_fish(at)


## A fish side on, flipping as it flies: body in its own colour with a
## darker outline in the same hue, a pale belly, a fin and an eye.
func _draw_fish(at: Vector2) -> void:
	var flip := -1.0 if int(_age * 14.0) % 2 == 0 else 1.0
	var face := -_heading
	var edge := _tint.darkened(0.55)
	var belly := _tint.lightened(0.35)
	var fin := _tint.darkened(0.25)
	var eye := _tint.darkened(0.75)
	var body := Rect2(at.x - 5.0, at.y - 2.0, 10.0, 5.0)
	draw_rect(body.grow(1.0), edge)
	draw_rect(body, _tint)
	draw_rect(Rect2(at.x - 4.0, at.y + (1.0 if flip > 0.0 else -2.0), 8.0, 1.0), belly)
	# The tail, flicking up and down as it flips.
	var tail_x := at.x - face * 7.0 - (1.0 if face > 0.0 else 0.0)
	draw_rect(Rect2(tail_x - 1.0, at.y - 3.0 + flip, 3.0, 6.0), edge)
	draw_rect(Rect2(tail_x, at.y - 2.0 + flip, 1.0, 4.0), fin)
	draw_rect(Rect2(at.x - 1.0, at.y - 3.0, 3.0, 1.0), fin)
	draw_rect(Rect2(at.x + face * 3.0, at.y - 1.0, 1.0, 1.0), eye)


## Sunken treasure: a dripping pouch with a coin catching the light.
func _draw_pouch(at: Vector2) -> void:
	draw_rect(Rect2(at.x - 4.0, at.y - 4.0, 8.0, 8.0), POUCH_EDGE)
	draw_rect(Rect2(at.x - 3.0, at.y - 3.0, 6.0, 6.0), POUCH)
	draw_rect(Rect2(at.x - 1.0, at.y - 6.0, 2.0, 2.0), POUCH_EDGE)
	if int(_age * 10.0) % 2 == 0:
		draw_rect(Rect2(at.x + 3.0, at.y - 6.0, 2.0, 2.0), COIN)
