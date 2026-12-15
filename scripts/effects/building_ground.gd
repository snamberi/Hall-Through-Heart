class_name BuildingGround
extends Node2D
## The ground a building stands on, so it sits in the world instead of
## lying over it like a picture:
##
##   under it   its shadow growing out of its foot along the sun's lean
##              (GroundShade), a thin dark line where the walls meet the
##              ground, earth trampled bare round the base, and a path of
##              flat stones worn to the door;
##   in front   (a second layer drawn over the building's foot) the lowest
##              course of its walls darkened by the ground's shade, and
##              weeds and pebbles growing up against it, so the base line
##              is broken rather than ruled.
##
## Drawn in whole pixels from the building's footprint: a rectangle, or an
## ellipse for round buildings.

const SHADOW := Color(0.02, 0.02, 0.07)
const EARTH := Color(0.2, 0.14, 0.08)
const DUST := Color(0.46, 0.38, 0.26)
const STONE := Color(0.58, 0.55, 0.52)
const STONE_LIGHT := Color(0.7, 0.67, 0.62)
const STONE_DARK := Color(0.3, 0.27, 0.3)
const WEED := [Color(0.17, 0.22, 0.1), Color(0.3, 0.37, 0.15), Color(0.5, 0.53, 0.22)]

## The walls' footprint, from the building's position.
var footprint := Rect2(-50, -10, 100, 24)
## Whether the footprint is the ellipse inside that rectangle.
var oval := false
## Where the door is across the front (NAN: no door to wear a path to).
var door := NAN
var _seed := 0
var _front_layer: Node2D


func _ready() -> void:
	z_as_relative = false
	z_index = -8
	_seed = absi(hash(Vector2i(global_position.round())))
	# The fringe over the building's foot: after the building's own picture
	# in the tree, at its height.
	_front_layer = Node2D.new()
	_front_layer.z_as_relative = false
	_front_layer.z_index = 0
	_front_layer.draw.connect(_draw_front)
	add_child(_front_layer)
	# Its shadow, over the trampled earth: the whole building's when sprites
	# cast no sun shadows, otherwise only round its foot, joining the
	# silhouette shadow its picture casts.
	var shade := GroundShade.new()
	shade.footprints.append(GroundShade.oval_outline(footprint) if oval else GroundShade.rect_outline(footprint))
	shade.height = _picture_height()
	if _casts_silhouette():
		shade.sun_reach = 14.0
	add_child(shade)


## Puts the ground under `building` (whose origin is on the ground).
static func under(building: Node2D, p_footprint: Rect2, p_door: float = NAN, p_oval: bool = false) -> BuildingGround:
	var ground := BuildingGround.new()
	ground.footprint = p_footprint
	ground.door = p_door
	ground.oval = p_oval
	building.add_child(ground)
	return ground


## How tall the building's picture stands above its foot (for the shadow
## it throws when sprites cast none of their own).
func _picture_height() -> float:
	var top := 0.0
	var parent := get_parent()
	if parent != null:
		for child in parent.get_children():
			var sprite := child as Sprite2D
			if sprite == null or sprite.texture == null or sprite.material == SunShadow.shared:
				continue
			var rect := sprite.get_rect()
			top = minf(top, sprite.position.y + rect.position.y * absf(sprite.scale.y))
	if top >= 0.0:
		return 60.0
	return clampf(-top * 0.75, 24.0, 240.0)


## Whether the building's picture casts a sun shadow of its own beside it.
func _casts_silhouette() -> bool:
	var parent := get_parent()
	if parent == null:
		return false
	for child in parent.get_children():
		var sprite := child as Sprite2D
		if sprite != null and sprite.material == SunShadow.shared:
			return true
	return false


func _roll(i: int, salt: int) -> float:
	var h := hash(Vector3i(i, salt, _seed))
	return float(absi(h) % 1000) / 1000.0


## The front edge's y at x (the ellipse's lower half, or the rectangle's
## bottom).
func _front(x: float) -> float:
	if not oval:
		return footprint.end.y
	var c := footprint.get_center()
	var r := footprint.size / 2.0
	var u := clampf((x - c.x) / r.x, -1.0, 1.0)
	return c.y + r.y * sqrt(1.0 - u * u)


func _near_door(x: float, half: float) -> bool:
	return not is_nan(door) and absf(x - door) < half


func _draw() -> void:
	var left := footprint.position.x
	var right := footprint.end.x
	var top := footprint.position.y
	# Trampled earth round the base: a ragged band in 2 px columns, bare
	# and dark near the walls, dusty further out.
	var x := left - 14.0
	var i := 0
	while x < right + 14.0:
		var y := floorf(_front(clampf(x, left, right))) - 4.0
		var depth := 8.0 + floorf(_roll(i / 2, 1) * 8.0) + (6.0 if _near_door(x, 20.0) else 0.0)
		var fade := clampf(minf(x - left + 14.0, right + 14.0 - x) / 10.0, 0.3, 1.0)
		draw_rect(Rect2(x, y, 2, depth + 4.0), Color(DUST, 0.16 * fade))
		draw_rect(Rect2(x, y, 2, floorf(depth * 0.6) + 4.0), Color(EARTH, 0.22 * fade))
		x += 2.0
		i += 1
	for side: float in [-1.0, 1.0]:
		var y := top + 8.0
		while y < footprint.end.y:
			var depth := 6.0 + floorf(_roll(i, 2) * 8.0)
			var edge := left if side < 0.0 else right
			if oval:
				var c := footprint.get_center()
				var v := clampf((y - c.y) / (footprint.size.y / 2.0), -1.0, 1.0)
				edge = c.x + side * footprint.size.x / 2.0 * sqrt(1.0 - v * v)
			var x0 := edge - depth if side < 0.0 else edge
			draw_rect(Rect2(x0, y, depth, 2), Color(DUST, 0.14))
			draw_rect(Rect2(x0 + (depth * 0.4 if side < 0.0 else 0.0), y, depth * 0.6, 2), Color(EARTH, 0.2))
			y += 2.0
			i += 1
	# Where the walls meet the ground: a thin dark line in hard rows.
	x = left - 3.0
	while x < right + 3.0:
		var y := floorf(_front(clampf(x + 1.0, left, right)))
		var ends := 0.6 if x < left or x > right - 1.0 else 1.0
		draw_rect(Rect2(x, y, 2, 1), Color(SHADOW, 0.42 * ends))
		draw_rect(Rect2(x, y + 1.0, 2, 1), Color(SHADOW, 0.2 * ends))
		x += 2.0
	# A path of flat stones worn to the door.
	if not is_nan(door):
		var y := floorf(_front(door))
		var stones := [[-10.0, 3.0, 9.0, 4.0], [1.0, 2.0, 10.0, 5.0], [-6.0, 10.0, 10.0, 4.0], [5.0, 13.0, 8.0, 4.0], [-3.0, 19.0, 9.0, 4.0]]
		for s: Array in stones:
			var sx := floorf(door + float(s[0]))
			var sy: float = y + float(s[1])
			var sw: float = s[2]
			var sh: float = s[3]
			draw_rect(Rect2(sx - 1.0, sy - 1.0, sw + 2.0, sh + 2.0), Color(STONE_DARK, 0.85))
			draw_rect(Rect2(sx, sy, sw, sh), Color(STONE, 0.95))
			draw_rect(Rect2(sx, sy, sw - 1.0, 1.0), Color(STONE_LIGHT, 0.95))
			draw_rect(Rect2(sx + sw - 2.0, sy + sh - 1.0, 2.0, 1.0), Color(STONE_DARK, 0.6))


## Over the building's foot: its lowest course in the ground's shade, and
## weeds and pebbles against it.
func _draw_front() -> void:
	var left := footprint.position.x
	var right := footprint.end.x
	var x := left
	while x < right:
		var y := floorf(_front(x + 1.0))
		_front_layer.draw_rect(Rect2(x, y - 3.0, 2, 3), Color(SHADOW, 0.22))
		_front_layer.draw_rect(Rect2(x, y - 5.0, 2, 2), Color(SHADOW, 0.1))
		x += 2.0
	# Weeds: thicker at the corners, none on the path.
	var count := int(footprint.size.x / 9.0)
	for k in count:
		var t := _roll(k, 8)
		# Bunch toward the corners.
		t = t * t * 0.5 if _roll(k, 9) < 0.5 else 1.0 - t * t * 0.5
		var wx := floorf(left - 3.0 + t * (footprint.size.x + 6.0))
		if _near_door(wx, 14.0) or _roll(k, 10) < 0.35:
			continue
		_weed(wx, floorf(_front(clampf(wx, left, right))) + 1.0, k)
	for k in int(footprint.size.x / 20.0):
		if _roll(k, 4) < 0.4:
			continue
		var px := floorf(left + 4.0 + _roll(k, 5) * (footprint.size.x - 8.0))
		if _near_door(px, 14.0):
			continue
		var py := floorf(_front(px)) + 1.0 + floorf(_roll(k, 6) * 3.0)
		var sw := 3.0 if _roll(k, 7) > 0.5 else 2.0
		_front_layer.draw_rect(Rect2(px - 1.0, py - 1.0, sw + 2.0, 3.0), Color(STONE_DARK, 0.9))
		_front_layer.draw_rect(Rect2(px, py - 1.0, sw, 1.0), Color(STONE_LIGHT, 0.95))
		_front_layer.draw_rect(Rect2(px, py, sw, 1.0), Color(STONE, 0.95))


## A tuft of three to five blades leaning out from x, its foot on y.
func _weed(x: float, y: float, k: int) -> void:
	var blades := 3 + int(_roll(k, 11) * 3.0)
	for b in blades:
		var h := 3.0 + floorf(_roll(k * 7 + b, 12) * 5.0)
		var lean := float(b) - float(blades - 1) / 2.0
		var bx := x + lean
		for j in int(h):
			var tone: Color = WEED[0] if j == 0 else (WEED[2] if j >= h - 2.0 and b % 2 == 0 else WEED[1])
			var off := roundf(lean * 0.35 * j / h * 2.0)
			_front_layer.draw_rect(Rect2(bx + off, y - j, 1, 1), tone)
