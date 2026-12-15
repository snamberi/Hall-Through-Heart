class_name GroundShade
extends Node2D
## The shadow something tall throws on the ground from its foot (a
## building, a wall): its footprint swept along the sun's lean as far as
## its height reaches, so the shadow grows out of its base the way the
## sprites' own sun shadows do (behind, leaning west in the morning and
## east toward dusk) instead of lying offset under it like a drop shadow.
## A darker band right at the foot keeps it on the ground.
##
## Drawn in whole pixels with hard edges. It redraws only when the sun has
## moved a step (SunShadow._set_ground).

const GROUP := "ground_shades"
const COLOR := Color(0.03, 0.03, 0.08)
## How far up the darker band at the foot reaches, in px of height.
const FOOT_BAND := 8.0

## The ground it stands on: convex outlines in this node's space.
var footprints: Array[PackedVector2Array] = []
## How tall it is: how far its shadow reaches.
var height: float = 30.0
## While sprites cast sun shadows, how far this one reaches instead (its
## own silhouette shadow does the rest). Below 0: always its full height.
var sun_reach: float = -1.0
## Ground under neighbouring pieces that draw their own shade over where
## this one's would overlap theirs: their sweep is left out of this one, so
## a run of pieces casts one even shadow instead of darker stripes where
## neighbours overlap. (Only one of each pair should list the other.)
var neighbours: Array[PackedVector2Array] = []
## Called before each draw to refresh the footprints and neighbours, for pieces
## whose shape changes (a wall gaining a neighbour).
var refresh: Callable = Callable()


func _ready() -> void:
	z_as_relative = false
	z_index = -8
	add_to_group(GROUP)


## A rectangle as an outline.
static func rect_outline(rect: Rect2) -> PackedVector2Array:
	return PackedVector2Array([rect.position, Vector2(rect.end.x, rect.position.y), rect.end, Vector2(rect.position.x, rect.end.y)])


## The ellipse inside a rectangle as an outline.
static func oval_outline(rect: Rect2, points: int = 32) -> PackedVector2Array:
	var outline := PackedVector2Array()
	var centre := rect.get_center()
	var radii := rect.size / 2.0
	for k in points:
		var t := TAU * float(k) / float(points)
		outline.append(centre + Vector2(cos(t), sin(t)) * radii)
	return outline


func _draw() -> void:
	if refresh.is_valid():
		refresh.call()
	var strength: float = SunShadow.ground_strength
	if strength <= 0.001 or footprints.is_empty():
		return
	var lean: Vector2 = SunShadow.lean
	if sun_reach >= 0.0 and SunShadow.sun_on:
		# Only round the foot, under the silhouette shadow cast beside it.
		for shape in _swept(lean * minf(sun_reach, height)):
			draw_colored_polygon(shape, Color(COLOR, strength * 0.6))
		return
	var reach := height
	for shape in _swept(lean * reach):
		draw_colored_polygon(shape, Color(COLOR, strength * 0.9))
	for shape in _swept(lean * minf(reach, FOOT_BAND)):
		draw_colored_polygon(shape, Color(COLOR, strength * 0.55))


## The footprints swept by `by`, merged, less the neighbours' sweeps.
func _swept(by: Vector2) -> Array[PackedVector2Array]:
	var shapes: Array[PackedVector2Array] = []
	for outline in footprints:
		var hull := _sweep(outline, by)
		if hull.size() >= 3:
			shapes = _merge_in(shapes, hull)
	for outline in neighbours:
		var theirs := _sweep(outline, by)
		if theirs.size() < 3:
			continue
		var left: Array[PackedVector2Array] = []
		for shape in shapes:
			var pieces: Array[PackedVector2Array] = Geometry2D.clip_polygons(shape, theirs)
			# (Theirs never lies wholly inside, so this leaves no holes.)
			for piece in pieces:
				if piece.size() >= 3:
					left.append(piece)
		shapes = left
	return shapes


## One convex outline swept by `by`: the hull of it and its moved copy, in
## whole pixels.
static func _sweep(outline: PackedVector2Array, by: Vector2) -> PackedVector2Array:
	var points := PackedVector2Array()
	for point in outline:
		points.append(point.round())
		points.append((point + by).round())
	var hull := Geometry2D.convex_hull(points)
	# The hull comes back closed (its first point again at the end).
	if hull.size() > 1 and hull[0] == hull[hull.size() - 1]:
		hull.remove_at(hull.size() - 1)
	return hull


## Adds `shape` to `shapes`, joining it to any it overlaps.
static func _merge_in(shapes: Array[PackedVector2Array], shape: PackedVector2Array) -> Array[PackedVector2Array]:
	var current := shape
	var kept: Array[PackedVector2Array] = []
	for other in shapes:
		var merged: Array[PackedVector2Array] = Geometry2D.merge_polygons(other, current)
		if merged.size() == 1:
			current = merged[0]
		else:
			kept.append(other)
	kept.append(current)
	return kept
