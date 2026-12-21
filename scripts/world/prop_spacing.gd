class_name PropSpacing
extends RefCounted
## One thing to a tile. Structures and villages lay out their props from
## fixed plans plus a little chance, and the chance used to drop a crate on
## a chest or rubble on a statue. Before anything is added to the world
## this sorts the props by how much they matter (things you use first,
## then things that block, then loose scenery), lets each claim its tiles,
## and moves anything that lands on a claimed tile to the nearest free one
## close by. If none is free it is left out.

const TILE := 44.0


## `placed` holds the nodes about to be added; non-props are left alone.
## `taken` may already hold cells (as keys) claimed by something else,
## such as house walls or the paths of a village. `free_land` says whether
## a cell may hold a prop at all (dry, not a road).
static func untangle(placed: Array, taken: Dictionary = {}, free_land: Callable = Callable()) -> void:
	# Walls are not props, but they hold their tiles all the same: claim
	# them first so no pillar, chest or heap of rubble is set on a wall.
	for node: Variant in placed:
		if node is StoneWall:
			taken[Vector2i(((node as Node2D).position / TILE).floor())] = true
	var order: Array = []
	for index in placed.size():
		var prop := placed[index] as Prop
		if prop == null or prop.z_index < 0 or prop.is_wall_dressing():
			continue
		order.append([_weight(prop), index, prop])
	order.sort_custom(func(a: Array, b: Array) -> bool:
		return a[0] > b[0] or (a[0] == b[0] and a[1] < b[1]))
	var dropped: Array = []
	for entry: Array in order:
		var prop: Prop = entry[2]
		var cell := Vector2i((prop.position / TILE).floor())
		var reach := _reach(prop)
		# Buildings stand where they were planned: villagers' doors and
		# saved homes are tied to them.
		# Nothing stands in the water: a prop planned onto it is moved to
		# dry ground close by like any other clash, or left out.
		var dry: bool = not free_land.is_valid() or bool(free_land.call(cell))
		if (_fits(cell, reach, taken) and dry) or prop.is_house():
			_claim(cell, reach, taken)
			continue
		var moved := false
		for ring in range(1, 3):
			for dy in range(-ring, ring + 1):
				for dx in range(-ring, ring + 1):
					if moved or maxi(absi(dx), absi(dy)) != ring:
						continue
					var spot := cell + Vector2i(dx, dy)
					if not _fits(spot, reach, taken):
						continue
					if free_land.is_valid() and not bool(free_land.call(spot)):
						continue
					prop.position += Vector2(dx, dy) * TILE
					_claim(spot, reach, taken)
					moved = true
			if moved:
				break
		if not moved:
			dropped.append(prop)
	for prop: Prop in dropped:
		placed.erase(prop)
		prop.free()


## Used things, then blocking ones, then upright scenery, then flat bits.
static func _weight(prop: Prop) -> int:
	if prop.is_house():
		return 5
	if prop.prompt_text != "" or prop.is_in_group("props"):
		return 4
	if prop.solid_radius >= 12.0:
		return 3
	if prop.solid_radius > 0.0:
		return 2
	return 0 if prop.is_flat() else 1


## The tiles a prop holds round its own, as a rectangle of offsets: a
## house its whole front and the rows its walls rise over, the castle its
## curtain wall, big things their neighbours.
static func _reach(prop: Prop) -> Rect2i:
	if prop.has_meta("building") and int(prop.get_meta("building")) < 0:
		return Rect2i(-3, -2, 7, 3)
	if prop.is_house():
		if prop.has_meta("footprint"):
			var walls: Rect2 = prop.get_meta("footprint")
			var left := floori((walls.position.x + 6.0) / TILE)
			var right := floori((walls.end.x - 6.0) / TILE)
			# The rows behind the walls are under the roof.
			return Rect2i(left, -3, right - left + 1, 4)
		return Rect2i(-1, -2, 3, 4)
	if prop.solid_radius >= 22.0:
		return Rect2i(-1, -1, 3, 3)
	return Rect2i(0, 0, 1, 1)


static func _fits(cell: Vector2i, reach: Rect2i, taken: Dictionary) -> bool:
	for dy in range(reach.position.y, reach.end.y):
		for dx in range(reach.position.x, reach.end.x):
			if taken.has(cell + Vector2i(dx, dy)):
				return false
	return true


static func _claim(cell: Vector2i, reach: Rect2i, taken: Dictionary) -> void:
	for dy in range(reach.position.y, reach.end.y):
		for dx in range(reach.position.x, reach.end.x):
			taken[cell + Vector2i(dx, dy)] = true
