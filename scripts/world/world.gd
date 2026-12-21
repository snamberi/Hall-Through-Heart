class_name World
extends Node2D
## Streams the endless world in chunks around a target (the player).
##
## Chunks near the target are built a few per frame; chunks left far behind
## are freed. Each chunk is its own TileMapLayer, with border-blending
## layers on top.

signal chunk_built(chunk: Vector2i)
signal chunk_freed(chunk: Vector2i)

## The four sides of a tile, clockwise from the top, and the turn that
## points a top-edge fringe (or top-right corner) at each.
const SIDES: Array[Vector2i] = [Vector2i.UP, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT]
const TURNS: Array[int] = [
	0,
	TileSetAtlasSource.TRANSFORM_TRANSPOSE | TileSetAtlasSource.TRANSFORM_FLIP_H,
	TileSetAtlasSource.TRANSFORM_FLIP_H | TileSetAtlasSource.TRANSFORM_FLIP_V,
	TileSetAtlasSource.TRANSFORM_TRANSPOSE | TileSetAtlasSource.TRANSFORM_FLIP_V,
]

## Chunk width and height, in tiles.
const CHUNK_SIZE := 16

## How many chunks to keep loaded in every direction from the target.
@export_range(1, 6) var load_radius := 2
## Chunks built per frame while catching up. Higher loads faster but can stutter.
@export_range(1, 8) var chunks_per_frame := 1

var generator: WorldGenerator
var target: Node2D

var _tile_set: TileSet
var _chunks: Dictionary[Vector2i, TileMapLayer] = {}
## Called with a tile; true where a structure or village has levelled the
## ground, so cliffs do not cut through it. Set by the game before chunks load.
var levelled: Callable
## Called with a levelled tile: the step it is levelled to (a structure
## stands on the step of its middle). Without it, levelled ground is 0.
var level_to: Callable
var _queue: Array[Vector2i] = []
## Chunks whose ground is down but whose trees, rocks and the rest are still
## to be spawned: done on the next frame, so walking never pays for both at
## once (each is several milliseconds).
var _to_announce: Array[Vector2i] = []
## While streaming in _process; teleports (load_around_now) fill at once.
var _streaming := false
var _center := Vector2i.MAX
## Chunks left behind, to be freed one a frame while walking: freeing a
## whole row at once (each with its trees, rocks, grass and creatures, a
## few thousand nodes in all) was a hitch every time a chunk border was
## crossed. One the player comes back to before its turn is kept.
var _to_free: Array[Vector2i] = []
## How long the last chunk took, in milliseconds: laying its ground, and
## spawning what stands on it (every system that fills a new chunk), and
## the slowest of either since the count was cleared. For the dev panel's
## Perf tab: a stutter while walking shows here.
var last_ground_ms := 0.0
var last_spawn_ms := 0.0
var worst_chunk_ms := 0.0


func _ready() -> void:
	add_to_group("world")


func setup(world_seed: int) -> void:
	generator = WorldGenerator.new(world_seed)
	_tile_set = TerrainTiles.build_tileset()
	load_radius = GameSettings.load_radius()
	if not GameSettings.graphics_changed.is_connected(_on_graphics_changed):
		GameSettings.graphics_changed.connect(_on_graphics_changed)


## The graphics settings changed: load as far as the view distance says and
## build every chunk again in the new detail.
func _on_graphics_changed() -> void:
	load_radius = GameSettings.load_radius()
	for chunk: Vector2i in _chunks.keys():
		_chunks[chunk].queue_free()
		_chunks.erase(chunk)
		chunk_freed.emit(chunk)
	if target != null:
		_recenter(cell_to_chunk(world_to_cell(target.global_position)))


func world_to_cell(world_position: Vector2) -> Vector2i:
	return Vector2i((world_position / TerrainTiles.TILE_SIZE).floor())


## World position of the centre of a tile.
func cell_to_world(cell: Vector2i) -> Vector2:
	return (Vector2(cell) + Vector2(0.5, 0.5)) * TerrainTiles.TILE_SIZE


func cell_to_chunk(cell: Vector2i) -> Vector2i:
	return Vector2i((Vector2(cell) / CHUNK_SIZE).floor())


## How far a shore drawn on a water tile reaches into it from the land beside
## it (tools/generate_shores.py D0), and on land to the north, with the
## bank's face below its lip.
const SHORE_REACH := 8.0
const BANK_REACH := 12.0


## The ground at a point. Where land meets water its ground is drawn a few
## pixels out over the water tile (shores.png): a point there is on that
## land, so nobody swims while standing on the bank they are drawn on.
func tile_type_at_position(world_position: Vector2) -> int:
	var cell := world_to_cell(world_position)
	var type := generator.tile_type_at(cell)
	if not TerrainTiles.is_water(type):
		return type
	var size := float(TerrainTiles.TILE_SIZE)
	var local := world_position - Vector2(cell) * size
	var from_north := local.y
	var from_east := size - local.x
	var from_south := size - local.y
	var from_west := local.x
	var land := -1
	var nearest := INF
	for side: Array in [[Vector2i.UP, from_north, BANK_REACH], [Vector2i.RIGHT, from_east, SHORE_REACH],
			[Vector2i.DOWN, from_south, SHORE_REACH], [Vector2i.LEFT, from_west, SHORE_REACH]]:
		var distance: float = side[1]
		if distance < side[2] and distance < nearest:
			var other := generator.tile_type_at(cell + (side[0] as Vector2i))
			if not TerrainTiles.is_water(other):
				land = other
				nearest = distance
	if land >= 0:
		return land
	# Land only across a corner: a rounded piece reaching in from it.
	var dx := from_west if from_west < from_east else from_east
	var dy := from_north if from_north < from_south else from_south
	if Vector2(dx, dy).length() < SHORE_REACH:
		var corner := Vector2i(-1 if from_west < from_east else 1, -1 if from_north < from_south else 1)
		var other := generator.tile_type_at(cell + corner)
		if not TerrainTiles.is_water(other):
			return other
	return type


func tile_set() -> TileSet:
	return _tile_set


func loaded_chunk_count() -> int:
	return _chunks.size()


## Builds every chunk around a position immediately. Use after teleporting
## so the target never stands on missing ground.
func load_around_now(world_position: Vector2) -> void:
	var center := cell_to_chunk(world_to_cell(world_position))
	_recenter(center, true)
	# The near ones now; any further out (long view distances) over the
	# next frames.
	var later: Array[Vector2i] = []
	for chunk in _queue:
		if _chunk_distance(chunk, center) <= 2:
			_build_chunk(chunk)
		else:
			later.append(chunk)
	_queue = later


func _process(_delta: float) -> void:
	if generator == null or target == null:
		return
	var center := cell_to_chunk(world_to_cell(target.global_position))
	if center != _center:
		_recenter(center)
	if not _to_free.is_empty():
		var behind: Vector2i = _to_free.pop_front()
		if _chunk_distance(behind, _center) > load_radius + 1:
			_free_chunk(behind)
	# One step a frame: spawn what stands on the last chunk laid, or lay
	# the next one's ground.
	if not _announce_left.is_empty() or not _to_announce.is_empty():
		var spawn_from := Time.get_ticks_usec()
		_announce_step()
		last_spawn_ms = (Time.get_ticks_usec() - spawn_from) / 1000.0
		worst_chunk_ms = maxf(worst_chunk_ms, last_spawn_ms)
		return
	if _queue.is_empty() and _to_free.is_empty():
		_load_ahead()
	_streaming = true
	for i in chunks_per_frame:
		if _queue.is_empty():
			break
		var ground_from := Time.get_ticks_usec()
		_build_chunk(_queue.pop_front())
		last_ground_ms = (Time.get_ticks_usec() - ground_from) / 1000.0
		worst_chunk_ms = maxf(worst_chunk_ms, last_ground_ms)
	_streaming = false


## A chunk laid while walking is filled one system a frame: the trees and
## rocks, the villages, the ruins, the people, the camps... each told of the
## chunk on a frame of its own, in the order they always are, so walking
## into new land never pays for all of them in one frame. (A teleport still
## fills everything at once.) The systems still to be told, and the chunk.
var _announce_left: Array[Callable] = []
var _announcing := Vector2i.MAX
var _announcing_layer: TileMapLayer


func _announce_step() -> void:
	if _announce_left.is_empty():
		var ready_cell: Vector2i = _to_announce.pop_front()
		if not _chunks.has(ready_cell):
			return
		var plain := true
		for connection: Dictionary in chunk_built.get_connections():
			plain = plain and (int(connection["flags"]) & (CONNECT_DEFERRED | CONNECT_ONE_SHOT)) == 0
			_announce_left.append(connection["callable"])
		if not plain:
			# Anything listening in an unusual way: the old way, all at once.
			_announce_left.clear()
			chunk_built.emit(ready_cell)
			return
		_announcing = ready_cell
		_announcing_layer = _chunks[ready_cell]
	var listener: Callable = _announce_left.pop_front()
	# The chunk was freed (or freed and laid again) before its turn came:
	# the rest are not told of it; a chunk laid again is told anew.
	if _chunks.get(_announcing) != _announcing_layer:
		_announce_left.clear()
		return
	if listener.is_valid():
		listener.call(_announcing)


## Loading ahead: with nothing else to load, the next ring of chunks in the
## way the player is going (one past the load radius, which is kept loaded
## anyway) is laid one a frame, so the land is there before they reach it
## and crossing into it has nothing left to load. Only while moving.
func _load_ahead() -> void:
	var mover := target as CharacterBody2D
	if mover == null or mover.velocity.length() < 40.0:
		return
	var way := Vector2i(signi(roundi(mover.velocity.x * 10.0)), signi(roundi(mover.velocity.y * 10.0)))
	var reach := load_radius + 1
	for side in range(0, load_radius + 1):
		for turn: int in ([side] if side == 0 else [side, -side]):
			for chunk: Vector2i in [_center + Vector2i(way.x * reach, turn), _center + Vector2i(turn, way.y * reach)]:
				if (chunk == _center + Vector2i(0, turn) and way.x == 0) or (chunk == _center + Vector2i(turn, 0) and way.y == 0):
					continue
				if not _chunks.has(chunk):
					_queue.append(chunk)
					return


## `at_once` frees what is left behind now (after a teleport), not a
## chunk a frame.
func _recenter(center: Vector2i, at_once := false) -> void:
	_center = center

	# Free chunks one ring beyond the load radius, so walking back and forth
	# over a chunk border does not rebuild the same chunks repeatedly.
	for chunk: Vector2i in _chunks.keys():
		if _chunk_distance(chunk, center) > load_radius + 1:
			if at_once:
				_free_chunk(chunk)
			elif not chunk in _to_free:
				_to_free.append(chunk)
	if at_once:
		_to_free.clear()

	_queue.clear()
	for y in range(-load_radius, load_radius + 1):
		for x in range(-load_radius, load_radius + 1):
			var chunk := center + Vector2i(x, y)
			if not _chunks.has(chunk):
				_queue.append(chunk)
	_queue.sort_custom(func(a: Vector2i, b: Vector2i) -> bool:
		return (a - center).length_squared() < (b - center).length_squared()
	)


func _free_chunk(chunk: Vector2i) -> void:
	if not _chunks.has(chunk):
		return
	_chunks[chunk].queue_free()
	_chunks.erase(chunk)
	chunk_freed.emit(chunk)


func _chunk_distance(a: Vector2i, b: Vector2i) -> int:
	return maxi(absi(a.x - b.x), absi(a.y - b.y))


## A chunk's shore layers, made the first time a chunk has a shore: 0 holds
## the pieces for whole sides, 1-4 the lone corners (NE, SE, SW, NW), each
## its own layer since a narrow channel can have several in one tile, and
## 5-7 the sides of a second, third or fourth kind of land.
func _shore_layer(chunk_layer: TileMapLayer, index: int) -> TileMapLayer:
	var name_wanted := "Shore%d" % index
	var found := chunk_layer.get_node_or_null(name_wanted) as TileMapLayer
	if found:
		return found
	var shore := TileMapLayer.new()
	shore.name = name_wanted
	shore.tile_set = _tile_set
	shore.collision_enabled = false
	shore.use_parent_material = true
	chunk_layer.add_child(shore)
	return shore


## Redraws the ground of the chunks holding these cells (and their edges)
## after the player has changed it, without disturbing what stands there.
func refresh_cells(cells: Array) -> void:
	var chunks := {}
	for cell: Vector2i in cells:
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				chunks[cell_to_chunk(cell + Vector2i(dx, dy))] = true
	for chunk: Vector2i in chunks:
		if not _chunks.has(chunk):
			continue
		(_chunks[chunk] as Node).queue_free()
		_chunks.erase(chunk)
		_build_chunk(chunk, false)


func _build_chunk(chunk: Vector2i, announce: bool = true) -> void:
	if _chunks.has(chunk):
		return
	var layer := TileMapLayer.new()
	layer.name = "Chunk_%d_%d" % [chunk.x, chunk.y]
	layer.tile_set = _tile_set
	layer.position = Vector2(chunk * CHUNK_SIZE * TerrainTiles.TILE_SIZE)
	layer.material = TerrainTiles.ground_material()
	# Waves on the shores, the sky in the water and puddles in the rain,
	# under the fringes so the banks' ragged edges lie over them.
	var surface: Node2D = null
	if GameSettings.shader_level() > 0:
		var origin_cell := chunk * CHUNK_SIZE
		surface = WaterSurface.chunk_surface(origin_cell, CHUNK_SIZE, generator.tile_type_at, generator.river_flow)
		# In winter the ice lies over the shallows' edges too (it is added
		# after them, below); otherwise the surface goes first.
		if not Seasons.frozen():
			layer.add_child(surface)
			surface = null
	# Four more layers hold the ragged strips that blend each terrain over
	# its neighbours, one layer per side.
	var fringes: Array[TileMapLayer] = []
	for side in 5:
		var fringe := TileMapLayer.new()
		fringe.tile_set = _tile_set
		fringe.collision_enabled = false
		fringe.use_parent_material = true
		layer.add_child(fringe)
		fringes.append(fringe)
	if surface != null:
		layer.add_child(surface)

	# Terrain for the chunk plus a one-tile border, looked up once.
	var origin := chunk * CHUNK_SIZE
	var span := CHUNK_SIZE + 2
	var types: PackedInt32Array = []
	types.resize(span * span)
	for y in span:
		for x in span:
			types[y * span + x] = generator.tile_type_at(origin + Vector2i(x - 1, y - 1))

	# A skirt of the neighbours' edge tiles, drawn underneath, so no hairline
	# of background ever shows where two chunks meet.
	var skirt := TileMapLayer.new()
	skirt.tile_set = _tile_set
	skirt.collision_enabled = false
	skirt.z_index = -1
	skirt.use_parent_material = true
	layer.add_child(skirt)
	for y in span:
		for x in span:
			if x == 0 or y == 0 or x == span - 1 or y == span - 1:
				var ring := Vector2i(x - 1, y - 1)
				skirt.set_cell(ring, TerrainTiles.TERRAIN_SOURCE, TerrainTiles.atlas_coords(types[y * span + x], generator.variant_at(origin + ring)))

	for y in CHUNK_SIZE:
		for x in CHUNK_SIZE:
			var here := Vector2i(x, y)
			var type := types[(y + 1) * span + x + 1]
			layer.set_cell(here, TerrainTiles.TERRAIN_SOURCE, TerrainTiles.atlas_coords(type, generator.variant_at(origin + here)))
			var rank := TerrainTiles.priority(type)
			var spills: Array[bool] = [false, false, false, false]
			# Water meeting land: the shore drawn for that land, one piece
			# for all the sides the land lies on (shores.png).
			# Where different lands lie on different sides, each land gets its
			# own piece (on its own layer), lowest first.
			var water := TerrainTiles.is_water(type)
			var shore_variant := 0
			if water:
				shore_variant = posmod(generator.variant_at(origin + here), 2)
				var masks := {}
				for side in 4:
					var beside: Vector2i = SIDES[side]
					var other := types[(y + 1 + beside.y) * span + x + 1 + beside.x]
					if not TerrainTiles.is_water(other):
						masks[other] = int(masks.get(other, 0)) | (1 << side)
						spills[side] = true
				var lands: Array = masks.keys()
				lands.sort_custom(func(a: int, b: int) -> bool: return TerrainTiles.priority(a) < TerrainTiles.priority(b))
				for k in lands.size():
					var land: int = lands[k]
					_shore_layer(layer, 0 if k == 0 else 4 + k).set_cell(here, TerrainTiles.SHORE_SOURCE, Vector2i(shore_variant * TerrainTiles.SHORE_COLUMNS + int(masks[land]) - 1, land))
			for side in 4:
				var beside: Vector2i = SIDES[side]
				var other := types[(y + 1 + beside.y) * span + x + 1 + beside.x]
				if water and not TerrainTiles.is_water(other):
					continue
				if TerrainTiles.priority(other) > rank:
					spills[side] = true
					fringes[side].set_cell(here, TerrainTiles.FRINGE_SOURCE, Vector2i(0, other), TURNS[side])
			# A corner piece where only the diagonal neighbour spills over.
			for side in 4:
				if spills[side] or spills[(side + 1) % 4]:
					continue
				var diagonal: Vector2i = SIDES[side] + SIDES[(side + 1) % 4]
				var other := types[(y + 1 + diagonal.y) * span + x + 1 + diagonal.x]
				if water and not TerrainTiles.is_water(other):
					_shore_layer(layer, 1 + side).set_cell(here, TerrainTiles.SHORE_SOURCE, Vector2i(shore_variant * TerrainTiles.SHORE_COLUMNS + TerrainTiles.SHORE_CORNER + side, other))
				elif TerrainTiles.priority(other) > rank:
					fringes[side].set_cell(here, TerrainTiles.FRINGE_SOURCE, Vector2i(1, other), TURNS[side])
	# Cliffs: the faces, edges and shadows where high ground drops away.
	var heights: PackedInt32Array = []
	heights.resize(span * span)
	var has_high := false
	for y in span:
		for x in span:
			var cell := origin + Vector2i(x - 1, y - 1)
			# Ground a structure stands on is levelled to its own step: no
			# hill or bank cuts through it.
			var height := generator.height_at(cell)
			if levelled.is_valid() and levelled.call(cell):
				height = int(level_to.call(cell)) if level_to.is_valid() else 0
			heights[y * span + x] = height
			has_high = has_high or height > 0
	if has_high:
		var cliffs := CliffFaces.new()
		cliffs.types = types
		cliffs.heights = heights
		cliffs.gentle = generator.is_gentle
		cliffs.river = generator.is_river
		cliffs.span = span
		cliffs.origin = origin
		cliffs.levelled = levelled
		layer.add_child(cliffs)
	# Layers left empty (fringes on a side with no neighbour to blend,
	# shores never used) are dropped: each is drawn and culled every frame
	# whether it holds anything or not, and there were hundreds.
	for child in layer.get_children():
		if child is TileMapLayer and (child as TileMapLayer).get_used_cells().is_empty():
			layer.remove_child(child)
			child.free()
	add_child(layer)
	_chunks[chunk] = layer
	if announce and _streaming:
		_to_announce.append(chunk)
	elif announce:
		chunk_built.emit(chunk)
