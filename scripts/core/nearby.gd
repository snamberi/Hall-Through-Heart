class_name Nearby
extends RefCounted
## The members of a group that could be near a point, without looking at
## every one each frame.
##
## Asking "which tree is under the mouse" or "which chest is in reach" used
## to go through every tree, rock and prop loaded, thousands of them, every
## frame. Here the ones round the player are gathered now and then, with
## room to spare, and the frame's question only looks at those. The answer
## is the same: a list is gathered afresh as soon as the point moves too far
## from where it was gathered, the group gains or loses a member, or it has
## been kept a moment (for things that move or change).
##
## The list is only of candidates: callers still check each one's distance,
## and that it still exists.

## Extra distance gathered beyond the reach asked for, in pixels: how far
## the point can move before the list is gathered again.
const SLACK := 192.0
## The longest a list is kept, in milliseconds.
const MAX_AGE_MS := 400

## key -> [anchor: Vector2, gathered at (ms), member count, nodes: Array]
static var _lists: Dictionary = {}


## The members of `group` that could be within `reach` of `center`, or
## within their own reach (the property named `own_reach`, when given) if
## that is longer. Each call site should ask with one fixed reach.
static func around(tree: SceneTree, group: StringName, center: Vector2, reach: float, own_reach: StringName = &"") -> Array:
	var key := "%s|%d|%s" % [group, roundi(reach), own_reach]
	var count := _count(tree, group)
	var now := Time.get_ticks_msec()
	var kept: Variant = _lists.get(key)
	if kept != null:
		var entry: Array = kept
		if count == int(entry[2]) and now - int(entry[1]) <= MAX_AGE_MS and center.distance_to(entry[0]) <= SLACK:
			return entry[3]
	var nodes: Array = []
	for node in tree.get_nodes_in_group(group):
		var thing := node as Node2D
		if thing == null:
			continue
		var limit := reach
		if own_reach != &"":
			var own: Variant = thing.get(own_reach)
			if own != null:
				limit = maxf(limit, float(own))
		limit += SLACK
		if thing.global_position.distance_squared_to(center) <= limit * limit:
			nodes.append(thing)
	_lists[key] = [center, now, count, nodes]
	return nodes


## How many the group holds, without copying it out (Godot 4.4 and later;
## -1 where the engine cannot tell, and then only time and distance renew
## a list).
static func _count(tree: SceneTree, group: StringName) -> int:
	if _can_count == 0:
		_can_count = 1 if tree.has_method(&"get_node_count_in_group") else -1
	return int(tree.call(&"get_node_count_in_group", group)) if _can_count == 1 else -1


static var _can_count := 0


## Forgets every list (a new game, or a test that moves things about).
static func clear() -> void:
	_lists.clear()
	_grids.clear()


## Things that stand still (trees, props and their pictures) sorted into
## squares of the world, so asking for those in a part of it looks at a few
## squares, not at the thousands loaded. The squares are sorted again when
## the group gains or loses a member, and every couple of seconds in case
## something was moved. Callers still check each one's distance and that it
## exists.
const GRID_CELL := 256.0
const GRID_MAX_AGE_MS := 2000

## group -> [member count, sorted at (ms), {Vector2i: Array}]
static var _grids: Dictionary = {}


## The members of a still group that could be within `rect`.
static func still_in(tree: SceneTree, group: StringName, rect: Rect2) -> Array:
	var cells: Dictionary = _grid(tree, group)
	var found: Array = []
	var from := Vector2i((rect.position / GRID_CELL).floor())
	var to := Vector2i((rect.end / GRID_CELL).floor())
	for y in range(from.y, to.y + 1):
		for x in range(from.x, to.x + 1):
			var square: Variant = cells.get(Vector2i(x, y))
			if square != null:
				found.append_array(square)
	return found


## The members of a still group that could be within `reach` of `center`.
static func still_around(tree: SceneTree, group: StringName, center: Vector2, reach: float) -> Array:
	return still_in(tree, group, Rect2(center - Vector2(reach, reach), Vector2(reach, reach) * 2.0))


static func _grid(tree: SceneTree, group: StringName) -> Dictionary:
	var count := _count(tree, group)
	var now := Time.get_ticks_msec()
	var kept: Variant = _grids.get(group)
	if kept != null:
		var entry: Array = kept
		if count != -1 and count == int(entry[0]) and now - int(entry[1]) <= GRID_MAX_AGE_MS:
			return entry[2]
	var cells := {}
	for node in tree.get_nodes_in_group(group):
		var thing := node as Node2D
		if thing == null:
			continue
		var key := Vector2i((thing.global_position / GRID_CELL).floor())
		var square: Variant = cells.get(key)
		if square == null:
			cells[key] = [thing]
		else:
			(square as Array).append(thing)
	_grids[group] = [count, now, cells]
	return cells
