class_name WorldGenerator
extends RefCounted
## Decides what terrain is at any tile of the endless world.
##
## Everything here is a pure function of the seed and the tile position, so a
## chunk can be thrown away and rebuilt identically at any time.
##
## Height makes water, shores, and crags. On dry land, temperature picks a
## climate band and moisture picks the biome inside it. Sampling positions
## are nudged by fine noise so borders come out ragged rather than smooth.

const T := TerrainTiles.Type
## Tiles around the origin that are always open ground, so the start is safe.
const SANCTUARY_INNER := 5.0
const SANCTUARY_OUTER := 14.0
## Inside this many tiles of the origin the climate is always temperate.
const HOME_CLIMATE_RADIUS := 70.0
## Areas: the land is cut into rings, each AREA_TILES of travel deep, and
## each area spans a range of enemy levels instead of one (the first is
## levels 1-5). Further out the ranges widen, so the far levels come sooner:
## [last level of the stretch, levels per area]. Each stretch divides evenly.
## 1-100 in fives, 101-300 in tens, 301-700 in twenties, then 25 at a time
## (701-725, ..., 1176-1200, and on past it).
const AREA_BANDS: Array[Array] = [[100, 5], [300, 10], [700, 20]]
const LAST_AREA_WIDTH := 25
## Tiles of travel across one area.
const AREA_TILES := 200.0


## How many whole areas lie before the one holding `level`, plus how far
## into that area the level is (0 at its first level, nearly 1 at its last).
static func area_position_of_level(level: int) -> float:
	var start := 1
	var areas := 0.0
	for band: Array in AREA_BANDS:
		var top: int = band[0]
		var width: int = band[1]
		if level <= top:
			return areas + float(maxi(level, 1) - start) / width
		@warning_ignore("integer_division")
		areas += (top - start + 1) / width
		start = top + 1
	return areas + float(level - start) / LAST_AREA_WIDTH


## The other way round: the level reached `position` areas out (with a
## fraction for how far into that area).
static func level_at_area_position(position: float) -> float:
	var start := 1
	for band: Array in AREA_BANDS:
		var top: int = band[0]
		var width: int = band[1]
		@warning_ignore("integer_division")
		var count: int = (top - start + 1) / width
		if position < count:
			return start + position * width
		position -= count
		start = top + 1
	return start + position * LAST_AREA_WIDTH


## The range of levels of the area a level falls in: 3 -> 1-5, 112 -> 111-120.
static func area_range_of_level(level: int) -> Vector2i:
	level = maxi(level, 1)
	var start := 1
	var width := LAST_AREA_WIDTH
	for band: Array in AREA_BANDS:
		if level <= int(band[0]):
			width = band[1]
			break
		start = int(band[0]) + 1
	@warning_ignore("integer_division")
	var low := start + (level - start) / width * width
	return Vector2i(low, low + width - 1)


## How far out the land reaches a level (before danger and terrain raise it).
static func distance_for_level(level: int) -> float:
	return SANCTUARY_OUTER + area_position_of_level(level) * AREA_TILES


## "1-5": an area's range of levels, for the banner, map and readouts.
static func range_text(levels: Vector2i) -> String:
	return "%d-%d" % [levels.x, levels.y]


## The Voidscar only opens up this far out.
const VOIDSCAR_MIN_DISTANCE := 150.0
## Climate bands, coldest first: [upper temperature, [[upper moisture, type], ...]].
const CLIMATES: Array[Array] = [
	[-0.24, [[-0.12, T.SALT], [0.16, T.SNOW], [9.0, T.FROSTPINE]]],
	[0.06, [[-0.18, T.ASH], [0.08, T.DEAD_GRASS], [0.3, T.DARK_GRASS], [9.0, T.BOG]]],
	[0.34, [[-0.14, T.THORN], [0.08, T.CRIMSON], [0.28, T.FUNGAL], [9.0, T.TAR]]],
	[9.0, [[0.02, T.SAND], [9.0, T.CINDER]]],
]
## How much tougher enemies are on harsh ground.
const DANGER := {T.ASH: 1.15, T.BOG: 1.1, T.SALT: 1.1, T.SNOW: 1.1, T.FROSTPINE: 1.1, T.THORN: 1.15, T.CRIMSON: 1.2,
	T.FUNGAL: 1.2, T.TAR: 1.2, T.SAND: 1.15, T.CINDER: 1.3, T.VOIDSCAR: 1.6}
const CACHE_LIMIT := 120000
## Villages: at most one per VILLAGE_REGION square of tiles, on cleared land
## VILLAGE_RADIUS tiles across with roads through the middle. One always
## stands about FIRST_VILLAGE_DISTANCE tiles from the start.
const VILLAGE_REGION := 190
const VILLAGE_CHANCE := 0.55
const VILLAGE_RADIUS := 15.0
const FIRST_VILLAGE_DISTANCE := 300.0

var world_seed: int

var _elevation := FastNoiseLite.new()
var _moisture := FastNoiseLite.new()
var _temperature := FastNoiseLite.new()
var _weird := FastNoiseLite.new()
var _danger := FastNoiseLite.new()
var _warp := FastNoiseLite.new()
var _islands := FastNoiseLite.new()
var _highland := FastNoiseLite.new()
## Rivers: they follow where this noise crosses zero (a long winding line),
## in the parts of the world the mask allows.
var _river := FastNoiseLite.new()
var _river_mask := FastNoiseLite.new()
## The land's own ground, remembered in blocks of 16 by 16 tiles, one
## packed array each (-1 for not yet worked out): far quicker to look up
## than a dictionary of every tile, which this was.
var _blocks: Dictionary = {}
## Ground the player has laid or dug (paths, decking, turf, ponds...):
## cell -> terrain type, over whatever the world would have there.
var overrides: Dictionary = {}
var _altar := Vector2i.ZERO
var _altar_found := false


func _init(p_seed: int) -> void:
	world_seed = p_seed
	# Low frequencies make broad regions: a biome is often a few hundred
	# tiles across.
	_setup(_elevation, p_seed, 0.0034, 5)
	_setup(_moisture, p_seed + 1013, 0.0021, 3)
	_setup(_temperature, p_seed + 4051, 0.0009, 2)
	_setup(_weird, p_seed + 6007, 0.0017, 2)
	_setup(_danger, p_seed + 2027, 0.004, 1)
	_setup(_warp, p_seed + 9001, 0.08, 1)
	_setup(_islands, p_seed + 7717, 0.03, 2)
	_setup(_highland, p_seed + 3301, 0.012, 2)
	_setup(_river, p_seed + 5501, 0.0042, 2)
	_setup(_river_mask, p_seed + 5507, 0.0011, 1)
	_setup(_hills, p_seed + 8803, 0.0055, 3)
	_setup(_crags, p_seed + 8807, 0.009, 1)


## Enemy level for an area. Rises with distance from the start, with pockets
## of extra danger and harsher biomes mixed in so it is not distance alone.
## This is the land's own level at this tile, inside its area's range
## (enemy_range_at). Before danger and terrain: levels 1-5 in the first 200
## tiles, 100 at 4,000 tiles out, 300 at 8,000, 700 at 12,000, 1200 at 16,000.
func enemy_level_at(cell: Vector2i) -> int:
	var distance := maxf(Vector2(cell).length() - SANCTUARY_OUTER, 0.0)
	var level := level_at_area_position(distance / AREA_TILES)
	level *= 1.0 + maxf(_danger.get_noise_2d(cell.x, cell.y), 0.0) * 0.8
	level *= DANGER.get(tile_type_at(cell), 1.0)
	if is_island(cell):
		level += 5.0
	# A hair over, so a level's own distance (distance_for_level) reads as it.
	return maxi(floori(level + 0.0001), 1)


## The range of enemy levels in the area round this tile: 1-5 at the start.
## Monsters here roll a level anywhere in it (see enemy_spawner).
func enemy_range_at(cell: Vector2i) -> Vector2i:
	return area_range_of_level(enemy_level_at(cell))


func tile_type_at(cell: Vector2i) -> int:
	if not overrides.is_empty():
		var forced: Variant = overrides.get(cell)
		if forced != null:
			return forced
	var key := Vector2i(cell.x >> 4, cell.y >> 4)
	var index := ((cell.y & 15) << 4) | (cell.x & 15)
	var kept: Variant = _blocks.get(key)
	var block: PackedInt32Array
	if kept != null:
		block = kept
		var known: int = block[index]
		if known >= 0:
			return known
	else:
		if _blocks.size() > CACHE_LIMIT >> 8:
			_blocks.clear()
		block = PackedInt32Array()
		block.resize(256)
		block.fill(-1)
	var type := _compute(cell)
	block[index] = type
	_blocks[key] = block
	return type


## Drops one tile's remembered ground.
func _forget_type(cell: Vector2i) -> void:
	var key := Vector2i(cell.x >> 4, cell.y >> 4)
	var kept: Variant = _blocks.get(key)
	if kept == null:
		return
	var block: PackedInt32Array = kept
	block[((cell.y & 15) << 4) | (cell.x & 15)] = -1
	_blocks[key] = block


## Which of the look-alike tile variants to draw at this tile.
func variant_at(cell: Vector2i) -> int:
	return TerrainTiles.pick_variant(hash(Vector3i(cell.x, cell.y, world_seed)))


func is_walkable(cell: Vector2i) -> bool:
	return not TerrainTiles.is_solid(tile_type_at(cell))


## Dry, open ground: where things can be placed and monsters can appear.
func is_dry_land(cell: Vector2i) -> bool:
	var type := tile_type_at(cell)
	return not TerrainTiles.is_solid(type) and not TerrainTiles.is_water(type)


## Nearest dry tile to `cell`, searching outward in square rings.
## Whether a cliff face stands on this tile: higher ground lies just north.
func is_cliff_base(cell: Vector2i) -> bool:
	return height_at(cell + Vector2i.UP) > height_at(cell) and not TerrainTiles.is_water(tile_type_at(cell))


## Ground that can stand as an earthen bank (a crag) where a hillside is
## steep: grass, snow and woods. Sand, salt, ash, cinder, mud and bog are
## too soft to hold a bank, so their hills always ease down in slopes (their
## banks were the same colour top and bottom and read as stray rectangles).
const RAISABLE: Array[int] = [T.DEAD_GRASS, T.DARK_GRASS, T.SNOW, T.FROSTPINE, T.THORN, T.CRIMSON, T.FUNGAL]
## Ground a road or path is made of: where one meets a rise, it climbs it.
const ROAD_GROUND: Array[int] = [T.PATH, T.TRACK, T.FLAGSTONE, T.PLANK]
## The heightmap: open country rolls in hills up to this many steps above
## the valley floors, and foothills climb another step or so toward the
## mountains (whose rock and peaks stand a step and two above that).
const HILL_STEPS := 3
const MAX_LAND_STEPS := 4
## The land round the Sanctuary stays level this far out, and has its full
## hills from HOME_HILLS_FULL on, so the start and the first homes built
## round it stay on flat ground.
const HOME_FLAT := 60.0
const HOME_HILLS_FULL := 120.0
## How far past HOME_FLAT the mountains take to rise to their full height.
const HOME_ROCK_EASE := 24.0
## A village sits level on its own step of ground, which eases back into
## the hills over this many tiles beyond its edge.
const VILLAGE_EASE := 16.0
## Where the crag noise is above this, a one-step rise of grass, snow or
## woods stands as a bank; everywhere else it is a slope to walk up.
const CRAG_LEVEL := 0.28

## The heightmap's own noise: broad hills, and where hillsides turn to crags.
var _hills := FastNoiseLite.new()
var _crags := FastNoiseLite.new()
var _hill_cache: Dictionary = {}
var _heights: Dictionary = {}


## How many steps up the ground stands here: the land's hills, cut into
## whole steps, with mountains standing above them by their rock (one step)
## and peaks (two). Rivers keep the height of the land they run through.
func height_at(cell: Vector2i) -> int:
	# Ground the player laid can change a tile's rock to path: never kept.
	if overrides.has(cell):
		return floori(hill_value(cell)) + _rock_lift(cell)
	var known: Variant = _heights.get(cell)
	if known != null:
		return known
	if _heights.size() > CACHE_LIMIT:
		_heights.clear()
	var height: int = floori(hill_value(cell)) + _rock_lift(cell)
	_heights[cell] = height
	return height


## How far rock and peaks stand above the land round them; nothing inside
## HOME_FLAT, where the Sanctuary's home ground stays level whatever lies on it.
func _rock_lift(cell: Vector2i) -> int:
	if Vector2(cell).length() < HOME_FLAT:
		return 0
	return CliffFaces.level(_bed_type(cell))


## How high the open land rises here, in steps, before it is cut into whole
## steps: broad rolling hills, foothills climbing toward the mountains,
## valleys where the rivers run, level ground at the shore and round the
## Sanctuary, and each village level on its own step.
func hill_value(cell: Vector2i) -> float:
	var known: Variant = _hill_cache.get(cell)
	if known != null:
		return known
	if _hill_cache.size() > CACHE_LIMIT:
		_hill_cache.clear()
	var value: float = _raw_hill(cell)
	var center: Variant = _nearest_village(cell)
	if center != null:
		var middle: Vector2i = center
		var reach: float = village_radius(middle) + 3.0
		var blend: float = smoothstep(reach, reach + VILLAGE_EASE, Vector2(cell - middle).length())
		value = lerpf(_village_level(middle), value, blend)
	_hill_cache[cell] = value
	return value


## The step a village sits on: the middle of the step its middle stands
## on, so the whole village rounds to the same one. Worked out once.
var _village_levels: Dictionary = {}


func _village_level(center: Vector2i) -> float:
	var known: Variant = _village_levels.get(center)
	if known != null:
		return known
	var level: float = float(floori(_raw_hill(center))) + 0.5
	_village_levels[center] = level
	return level


func _raw_hill(cell: Vector2i) -> float:
	var x: float = float(cell.x)
	var y: float = float(cell.y)
	var value: float = (_hills.get_noise_2d(x, y) + 0.1) * 2.0 * HILL_STEPS
	# Smaller rises and dips rolling over the broad hills.
	value += _highland.get_noise_2d(x, y) * 0.8
	var elevation: float = _elevation.get_noise_2d(x, y)
	# Foothills: the land climbs toward the mountains.
	value += clampf((elevation - 0.12) / 0.3, 0.0, 1.0) * 1.6
	# The land eases down to the shore, so the water lies level.
	value *= smoothstep(-0.22, -0.06, elevation)
	# Rivers run in valleys of their own.
	var distance: float = Vector2(cell).length()
	if distance >= RIVER_CLEAR and _river_mask.get_noise_2d(x, y) >= -0.08:
		value *= smoothstep(0.02, 0.14, absf(_river.get_noise_2d(x, y)))
	# The Sanctuary's home ground stays level.
	value *= smoothstep(HOME_FLAT, HOME_HILLS_FULL, distance)
	return clampf(value, 0.0, float(MAX_LAND_STEPS) + 0.99)


## The middle of the nearest village within easing reach, or null.
func _nearest_village(cell: Vector2i) -> Variant:
	var region := Vector2i((Vector2(cell) / VILLAGE_REGION).floor())
	var best: Variant = null
	var best_gap: float = INF
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var center: Variant = village_center(region + Vector2i(dx, dy))
			if center == null:
				continue
			var middle: Vector2i = center
			var gap: float = Vector2(cell - middle).length() - village_radius(middle)
			if gap < best_gap:
				best_gap = gap
				best = center
	return best if best_gap < 3.0 + VILLAGE_EASE else null


## Whether the ground is level here: the same step at the tile and `reach`
## tiles off it every way (where a building place can stand).
func is_level_ground(cell: Vector2i, reach: int) -> bool:
	var height := height_at(cell)
	for offset: Vector2i in [Vector2i(reach, 0), Vector2i(-reach, 0), Vector2i(0, reach), Vector2i(0, -reach), Vector2i(reach, reach), Vector2i(-reach, reach), Vector2i(reach, -reach), Vector2i(-reach, -reach)]:
		if height_at(cell + offset) != height:
			return false
	return true


## Whether the rise from `low` up to its neighbour `high` eases up in a
## slope that can be walked, instead of standing as a bank or cliff:
## mountains stand up out of the land in rock faces, a drop of two steps or
## more is a cliff, roads and paths always climb in an easy slope, soft
## ground never holds a bank, and grass, snow and woods stand as a crag
## only where the crag noise says so, in stretches of a hillside.
func is_gentle(low: Vector2i, high: Vector2i) -> bool:
	var rise := height_at(high) - height_at(low)
	if rise <= 0:
		return true
	if rise > 1:
		return false
	var upper := _bed_type(high)
	var lower := _bed_type(low)
	if CliffFaces.level(upper) > CliffFaces.level(lower):
		return false
	if tile_type_at(high) in ROAD_GROUND or tile_type_at(low) in ROAD_GROUND:
		return true
	if CliffFaces.level(upper) == 0 and not upper in RAISABLE:
		return true
	return _crags.get_noise_2d(float(high.x), float(high.y)) < CRAG_LEVEL


## Whether this tile is a slope: higher ground just north that can be
## walked up. Slopes replace the old steps cut into the hillsides.
func is_slope(cell: Vector2i) -> bool:
	return is_cliff_base(cell) and is_gentle(cell, cell + Vector2i.UP)


## Whether a cliff or bank stands on this tile: higher ground just north
## that cannot be walked up (only dropped down).
func is_cliff_face(cell: Vector2i) -> bool:
	return is_cliff_base(cell) and not is_gentle(cell, cell + Vector2i.UP)


## Which way is uphill on this tile, for walking: north at the foot of a
## slope, east or west on a hillside's edge (zero on level ground).
func uphill_at(cell: Vector2i) -> Vector2:
	var mine := height_at(cell)
	var up := Vector2.ZERO
	if height_at(cell + Vector2i.UP) > mine and is_gentle(cell, cell + Vector2i.UP):
		up += Vector2.UP
	if height_at(cell + Vector2i.LEFT) < mine and is_gentle(cell + Vector2i.LEFT, cell):
		up += Vector2.RIGHT
	if height_at(cell + Vector2i.RIGHT) < mine and is_gentle(cell + Vector2i.RIGHT, cell):
		up += Vector2.LEFT
	return up.normalized() if up != Vector2.ZERO else up


## Where the Altar of Magic stands: about MagicDB.altar_distance() tiles out
## from the temple, in a direction the world's seed chooses, on the nearest
## open dry ground.
func magic_altar_cell() -> Vector2i:
	if _altar_found:
		return _altar
	var random := RandomNumberGenerator.new()
	random.seed = world_seed + 7177
	var target := Vector2i(Vector2.from_angle(random.randf() * TAU) * MagicDB.altar_distance())
	_altar = target
	for radius in 120:
		var found := false
		for y in range(-radius, radius + 1):
			for x in range(-radius, radius + 1):
				if maxi(absi(x), absi(y)) != radius:
					continue
				var cell := target + Vector2i(x, y)
				if is_dry_land(cell) and not tile_type_at(cell) in TerrainTiles.HIGH and is_dry_land(cell + Vector2i(0, 2)) and is_dry_land(cell + Vector2i(0, -2)):
					_altar = cell
					found = true
					break
			if found:
				break
		if found:
			break
	_altar_found = true
	return _altar


## Where the Heart Chamber opens, the way down to the Heart and the end of
## the story: out where the land is HEART_CHAMBER_LEVEL, in a direction the
## seed chooses, on open dry ground. Found, not shown, on the map.
const HEART_CHAMBER_LEVEL := 1200
var _heart_chamber := Vector2i.ZERO
var _heart_chamber_found := false


func heart_chamber_cell() -> Vector2i:
	if _heart_chamber_found:
		return _heart_chamber
	var random := RandomNumberGenerator.new()
	random.seed = world_seed + 1200
	var target := Vector2i(Vector2.from_angle(random.randf() * TAU) * distance_for_level(HEART_CHAMBER_LEVEL))
	_heart_chamber = target
	for radius in 120:
		for y in range(-radius, radius + 1):
			for x in range(-radius, radius + 1):
				if maxi(absi(x), absi(y)) != radius:
					continue
				var cell := target + Vector2i(x, y)
				if is_dry_land(cell) and is_level_ground(cell, 3) and is_dry_land(cell + Vector2i(0, 3)) and is_dry_land(cell + Vector2i(0, -3)):
					_heart_chamber = cell
					_heart_chamber_found = true
					return _heart_chamber
	_heart_chamber_found = true
	return _heart_chamber


## Where the Sky Shrine stands, the way into Puzzlementson and the Trial of
## Panic: far out (where the land is SKY_SHRINE_LEVEL), in a direction the
## seed chooses, on open dry ground. Found, not shown, on the map.
## Out where the land is about level 925, when flight opens (Unlocks).
const SKY_SHRINE_LEVEL := 925
var _sky_shrine := Vector2i.ZERO
var _sky_shrine_found := false


func sky_shrine_cell() -> Vector2i:
	if _sky_shrine_found:
		return _sky_shrine
	var random := RandomNumberGenerator.new()
	random.seed = world_seed + 9091
	var target := Vector2i(Vector2.from_angle(random.randf() * TAU) * distance_for_level(SKY_SHRINE_LEVEL))
	_sky_shrine = target
	for radius in 120:
		for y in range(-radius, radius + 1):
			for x in range(-radius, radius + 1):
				if maxi(absi(x), absi(y)) != radius:
					continue
				var cell := target + Vector2i(x, y)
				if is_dry_land(cell) and is_level_ground(cell, 2) and is_dry_land(cell + Vector2i(0, 2)) and is_dry_land(cell + Vector2i(0, -2)):
					_sky_shrine = cell
					_sky_shrine_found = true
					return _sky_shrine
	_sky_shrine_found = true
	return _sky_shrine


var _landmarks: Dictionary = {}

## Saint Lull's House (see SaintLull): where it stands and how far its
## grounds reach. Its ground is laid here: a dark lawn inside the wall, a
## path from the front gate to the door, and withered wheat-land round it.
## Saint Lull's House stands where the land is about level 625 (Unlocks):
## [seed offset, land level, reach].
const LULL_HOUSE := [7313, 625, 15]
var _lull_home := Vector2i.MAX
var _finding_lull := false


func lull_house_cell() -> Vector2i:
	if _lull_home == Vector2i.MAX:
		_finding_lull = true
		_lull_home = landmark_cell(LULL_HOUSE[0], distance_for_level(LULL_HOUSE[1]), LULL_HOUSE[2])
		_finding_lull = false
		# Ground worked out during the search is the bare land: forget it.
		for y in range(-LULL_HOUSE[2], LULL_HOUSE[2] + 1):
			for x in range(-LULL_HOUSE[2], LULL_HOUSE[2] + 1):
				_forget_type(_lull_home + Vector2i(x, y))
				_heights.erase(_lull_home + Vector2i(x, y))
	return _lull_home


func _house_ground(cell: Vector2i) -> int:
	if _finding_lull:
		return -1
	var at := cell - lull_house_cell()
	var reach: int = LULL_HOUSE[2] - 1
	if absi(at.x) > reach or absi(at.y) > reach:
		return -1
	# Ragged at the edge, so the wheat-land fades into whatever is round it.
	if maxi(absi(at.x), absi(at.y)) >= reach - 1 and posmod(hash(Vector3i(cell.x, cell.y, world_seed + 77)), 3) == 0:
		return -1
	if absi(at.x) <= 1 and at.y >= 0 and at.y <= 7:
		return T.PATH
	if absi(at.x) <= 6 and absi(at.y) <= 6:
		return T.DARK_GRASS
	return T.DEAD_GRASS


## A fixed place for a landmark of this world: about `distance` tiles out
## from the temple in a direction `seed_offset` chooses, on the nearest
## open dry ground with room around it (`room` tiles every way), away from
## villages. The same for a world; worked out once.
func landmark_cell(seed_offset: int, distance: float, room: int = 4) -> Vector2i:
	var key := Vector3i(seed_offset, roundi(distance), room)
	if _landmarks.has(key):
		return _landmarks[key]
	var random := RandomNumberGenerator.new()
	random.seed = world_seed + seed_offset
	var target := Vector2i(Vector2.from_angle(random.randf() * TAU) * distance)
	var found := _open_ground_near(target, room, 150)
	_landmarks[key] = found
	return found


## The nearest open ground to a cell, for something that belongs beside
## another landmark (a hatch by the house).
func landmark_near(target: Vector2i, seed_offset: int, room: int = 2) -> Vector2i:
	var key := Vector3i(target.x * 7 + seed_offset, target.y, room)
	if _landmarks.has(key):
		return _landmarks[key]
	var found := _open_ground_near(target, room, 60)
	_landmarks[key] = found
	return found


## Searches out in square rings (every other ring, every other cell, to
## stay quick) for a cell whose surroundings are dry and away from villages.
func _open_ground_near(target: Vector2i, room: int, max_radius: int) -> Vector2i:
	for radius in range(0, max_radius, 2):
		for y in range(-radius, radius + 1, 2 if radius > 0 else 1):
			for x in range(-radius, radius + 1, 2 if radius > 0 else 1):
				if maxi(absi(x), absi(y)) != radius:
					continue
				var cell := target + Vector2i(x, y)
				if _has_room(cell, room):
					return cell
	return find_walkable_near(target)


func _has_room(cell: Vector2i, room: int) -> bool:
	if village_near(cell) != null or Vector2(cell).length() < SANCTUARY_OUTER + 30.0:
		return false
	@warning_ignore("integer_division")
	var step := maxi(room / 3, 1)
	for y in range(-room, room + 1, step):
		for x in range(-room, room + 1, step):
			if not is_dry_land(cell + Vector2i(x, y)):
				return false
	return village_near(cell + Vector2i(room, room)) == null and village_near(cell - Vector2i(room, room)) == null


## Drops a cell's remembered terrain, so it is worked out afresh.
func forget(cell: Vector2i) -> void:
	_forget_type(cell)
	_heights.erase(cell)


func find_walkable_near(cell: Vector2i, max_radius: int = 64) -> Vector2i:
	for radius in max_radius + 1:
		for y in range(-radius, radius + 1):
			for x in range(-radius, radius + 1):
				if maxi(absi(x), absi(y)) != radius:
					continue
				var candidate := cell + Vector2i(x, y)
				if is_dry_land(candidate):
					return candidate
	return cell


## Each region's village middle (or null), worked out once: the answer
## never changes for a world, and it is asked for every tile of every chunk
## as it loads (each time it made a random number generator and read the
## noise twice).
var _village_centers: Dictionary = {}
## Each village's radius, worked out once for the same reason.
var _village_radii: Dictionary = {}


## The middle of the village in a region, or null if it has none.
func village_center(region: Vector2i) -> Variant:
	if _village_centers.has(region):
		return _village_centers[region]
	var center: Variant = _find_village_center(region)
	_village_centers[region] = center
	return center


func _find_village_center(region: Vector2i) -> Variant:
	var first := first_village()
	if Vector2i((Vector2(first) / VILLAGE_REGION).floor()) == region:
		return first
	if region == Vector2i.ZERO or region == Vector2i(-1, 0) or region == Vector2i(0, -1) or region == Vector2i(-1, -1):
		return null
	var random := RandomNumberGenerator.new()
	random.seed = hash(Vector3i(region.x, region.y, world_seed + 515))
	if random.randf() > VILLAGE_CHANCE:
		return null
	var center := region * VILLAGE_REGION + Vector2i(random.randi_range(30, VILLAGE_REGION - 30), random.randi_range(30, VILLAGE_REGION - 30))
	# Not in the middle of a lake or on a peak.
	if _base_elevation(center) < -0.2 or _base_elevation(center) > 0.4:
		return null
	return center


## The village everyone can find: a set distance from the start in a
## direction picked by the seed.
func first_village() -> Vector2i:
	var angle := float(posmod(world_seed, 3600)) / 3600.0 * TAU
	return Vector2i(Vector2.from_angle(angle) * FIRST_VILLAGE_DISTANCE)


## The village a tile belongs to, or null.
func village_near(cell: Vector2i) -> Variant:
	var region := Vector2i((Vector2(cell) / VILLAGE_REGION).floor())
	var center: Variant = village_center(region)
	if center != null and Vector2(cell - center).length() <= village_radius(center) + 2.0:
		return center
	return null


## Capitals are bigger: more houses on a wider clearing.
const CAPITAL_RADIUS := 22.0
const CAPITAL_CHANCE := 0.18
const CASTLE_CHANCE := 0.05


func _village_roll(center: Vector2i, salt: int) -> float:
	var random := RandomNumberGenerator.new()
	random.seed = hash(Vector4i(center.x, center.y, world_seed, salt))
	return random.randf()


## Who built a village: "human", "elf" (in the deep woods) or "dwarf" (up
## in the high, rocky ground). The first village anyone finds is human.
func village_culture(center: Vector2i) -> String:
	if center == first_village():
		return "human"
	var roll := _village_roll(center, 1)
	var high: bool = _base_elevation(center) > 0.2
	var tile := _natural(center)
	var wooded: bool = tile in [T.DARK_GRASS, T.FUNGAL, T.THORN, T.FROSTPINE, T.BOG]
	if high:
		return "dwarf" if roll < 0.7 else "human"
	if wooded:
		return "elf" if roll < 0.6 else "human"
	return "elf" if roll < 0.18 else "dwarf" if roll < 0.3 else "human"


## A capital: the biggest village of its people for miles around.
func is_capital(center: Vector2i) -> bool:
	return center != first_village() and _village_roll(center, 2) < CAPITAL_CHANCE


## One village in twenty has a castle where the king sometimes stays.
func has_castle(center: Vector2i) -> bool:
	return village_culture(center) == "human" and _village_roll(center, 3) < CASTLE_CHANCE / 0.62


## How a village's middle is laid out, the same each visit:
##   "ring"     the roads cross inside a ring of paving round the square
##   "market"   a paved market square where the roads meet
##   "fountain" a round paved plaza with a fountain in the middle
##   "green"    a village green, the roads crossing it, a monument at its heart
const SQUARE_PLANS: Array[String] = ["ring", "market", "fountain", "green"]


func village_plan(center: Vector2i) -> String:
	if center == first_village():
		return "ring"
	return SQUARE_PLANS[int(_village_roll(center, 5) * SQUARE_PLANS.size()) % SQUARE_PLANS.size()]


func village_radius(center: Vector2i) -> float:
	var known: Variant = _village_radii.get(center)
	if known != null:
		return known
	var radius := CAPITAL_RADIUS if is_capital(center) or has_castle(center) else VILLAGE_RADIUS
	_village_radii[center] = radius
	return radius


const NAME_PARTS := {
	"human": [["Ash", "Briar", "Corn", "Dun", "Elder", "Fair", "Gold", "Hollow", "Ivy", "Kings", "Lark", "Mill", "Oak", "Red", "Stone", "Thorn", "Wey", "Wil"],
		["ford", "bury", "field", "wick", "stead", "brook", "haven", "ham", "mere", "gate", "cross", "dale"]],
	"elf": [["Sil", "Ael", "Lor", "Ith", "Fae", "Cael", "Elu", "Nym", "Thal", "Ver", "Ys", "Mir"],
		["varen", "aneth", "dorel", "ithil", "wyn", "lasse", "oriel", "athae", "enor", "iel"]],
	"dwarf": [["Khaz", "Dur", "Bar", "Grom", "Thor", "Kar", "Bel", "Dun", "Mor", "Az", "Gund", "Oth"],
		["-Dorran", "-Haldur", "grim", "dak", "rund", "-Bakar", "mar", "zul", "-Karak", "hold"]],
}


## What a village is called, after the people who built it.
func village_name(center: Vector2i) -> String:
	var parts: Array = NAME_PARTS[village_culture(center)]
	var random := RandomNumberGenerator.new()
	random.seed = hash(Vector4i(center.x, center.y, world_seed, 4))
	return str((parts[0] as Array)[random.randi() % (parts[0] as Array).size()]) + str((parts[1] as Array)[random.randi() % (parts[1] as Array).size()])


func _base_elevation(cell: Vector2i) -> float:
	return _elevation.get_noise_2d(cell.x, cell.y)


func _compute(cell: Vector2i) -> int:
	var village: Variant = village_near(cell)
	if village != null:
		return _village_tile(cell, village)
	var grounds := _house_ground(cell)
	if grounds >= 0:
		return grounds
	var natural := _natural(cell)
	var river := river_at(cell) if natural in RIVER_LANDS else 0
	if river > 0:
		natural = T.DEEP_WATER if river == 2 else T.SHALLOW_WATER
	if on_road(cell):
		# A road crosses a river on a bridge of planks.
		if river > 0:
			return T.PLANK
		# Roads cut through hills and cross shallows on planks; deep water
		# stops them.
		if natural == T.DEEP_WATER:
			return natural
		# Out in the country a road is a worn track of earth; the cobbles
		# are kept for the villages' own streets.
		return T.PLANK if natural == T.SHALLOW_WATER else T.TRACK
	return natural


# --- rivers

## Rivers keep away from the start, so the Sanctuary and the first homes
## built round it stay dry.
const RIVER_CLEAR := 90.0
## Land a river may run through (not the sea, tar pits or the void).
const RIVER_LANDS: Array[int] = [T.MUD, T.ASH, T.DEAD_GRASS, T.DARK_GRASS, T.BOG, T.ROCK, T.SNOW, T.FROSTPINE, T.SALT,
	T.THORN, T.CRIMSON, T.FUNGAL, T.SAND, T.CINDER, T.PEAK]


## How much river runs over a tile: 0 none, 1 its shallow banks, 2 its deep
## channel. Rivers wind for hundreds of tiles; where the mask is low there
## are none.
func river_at(cell: Vector2i) -> int:
	if Vector2(cell).length() < RIVER_CLEAR:
		return 0
	var mask := _river_mask.get_noise_2d(cell.x, cell.y)
	if mask < -0.08:
		return 0
	var x := cell.x + _warp.get_noise_2d(cell.x + 300.0, cell.y) * 1.0
	var y := cell.y + _warp.get_noise_2d(cell.x, cell.y + 300.0) * 1.0
	var signed := _river.get_noise_2d(x, y)
	var n := absf(signed)
	if n > 0.06:
		return 0
	# How far the tile is from the river's middle line, in tiles: the noise
	# divided by how fast it changes there. Measured this way a river keeps
	# its width wherever the noise runs steep or shallow, so it is never
	# narrower than two tiles: a stream at the edge of its country, wider
	# where the mask is strong.
	var slope := Vector2(_river.get_noise_2d(x + 1.0, y) - _river.get_noise_2d(x - 1.0, y), _river.get_noise_2d(x, y + 1.0) - _river.get_noise_2d(x, y - 1.0)) * 0.5
	var off := n / maxf(slope.length(), 0.0005)
	var half := 1.1 + 1.4 * clampf((mask + 0.08) / 0.3, 0.0, 1.0)
	if half > 1.6 and off < half * 0.45:
		return 2
	return 1 if off < half else 0


## Whether a tile is part of a river (not the sea or a lake a river runs
## into): only rivers fall as waterfalls.
func is_river(cell: Vector2i) -> bool:
	return TerrainTiles.is_water(tile_type_at(cell)) and not overrides.has(cell) and river_at(cell) > 0 and _natural(cell) in RIVER_LANDS


## The way a river flows over a tile (a unit vector; zero off rivers):
## along its course, downhill.
func river_flow(cell: Vector2i) -> Vector2:
	if not TerrainTiles.is_water(tile_type_at(cell)) or river_at(cell) == 0:
		return Vector2.ZERO
	var x := float(cell.x)
	var y := float(cell.y)
	var across := Vector2(_river.get_noise_2d(x + 1.0, y) - _river.get_noise_2d(x - 1.0, y), _river.get_noise_2d(x, y + 1.0) - _river.get_noise_2d(x, y - 1.0))
	if across.length_squared() < 1e-12:
		return Vector2.DOWN
	var along := Vector2(-across.y, across.x).normalized()
	var downhill := Vector2(_elevation.get_noise_2d(x - 4.0, y) - _elevation.get_noise_2d(x + 4.0, y), _elevation.get_noise_2d(x, y - 4.0) - _elevation.get_noise_2d(x, y + 4.0))
	return -along if along.dot(downhill) < 0.0 else along


## What a tile's ground would be without its river: a river keeps the
## height of the land it runs through, and falls where that land drops.
func _bed_type(cell: Vector2i) -> int:
	var type := tile_type_at(cell)
	if TerrainTiles.is_water(type) and not overrides.has(cell) and river_at(cell) > 0:
		return _natural(cell)
	return type


# --- roads

## Villages further apart than this have no road between them.
const ROAD_REACH := 340.0
## Roads that pass through each village region: region -> [[from, to, phase]].
var _roads: Dictionary = {}


## Whether a tile lies on a road: a wandering track two tiles wide between
## neighbouring villages, and one from the Sanctuary to the first village.
func on_road(cell: Vector2i) -> bool:
	var point := Vector2(cell)
	for road: Array in roads_near(Vector2i((point / VILLAGE_REGION).floor())):
		var from: Vector2 = road[0]
		var to: Vector2 = road[1]
		var length := from.distance_to(to)
		var direction := (to - from) / length
		var t := (point - from).dot(direction) / length
		if t < 0.0 or t > 1.0:
			continue
		if absf(direction.cross(point - from) - road_bend(road, t)) <= 1.05:
			return true
	return false


## How far a road strays to one side of the straight line, partway along.
static func road_bend(road: Array, t: float) -> float:
	var length: float = (road[0] as Vector2).distance_to(road[1])
	return (sin(t * length / 29.0 + road[2]) * 5.0 + sin(t * length / 11.0 + road[2] * 2.0) * 1.6) * sin(PI * t)


## A point on a road, partway along it, in tiles.
static func road_point(road: Array, t: float) -> Vector2:
	var from: Vector2 = road[0]
	var to: Vector2 = road[1]
	var direction := (to - from).normalized()
	return from.lerp(to, t) + direction.orthogonal() * -road_bend(road, t)


## Every road that passes through a village region.
func roads_near(region: Vector2i) -> Array:
	if _roads.has(region):
		return _roads[region]
	var area := Rect2(Vector2(region * VILLAGE_REGION), Vector2(VILLAGE_REGION, VILLAGE_REGION)).grow(10.0)
	var found: Array = []
	var candidates: Array = []
	for dy in range(-2, 3):
		for dx in range(-2, 3):
			candidates.append_array(roads_from(region + Vector2i(dx, dy)))
	var first := Vector2(first_village())
	candidates.append([first.normalized() * 12.0, first, 0.7])
	for road: Array in candidates:
		if Rect2(road[0], Vector2.ZERO).expand(road[1]).grow(10.0).intersects(area):
			found.append(road)
	_roads[region] = found
	return found


## The roads leading out of the village in a region toward its neighbours
## east and south (each pair of villages shares one road).
func roads_from(region: Vector2i) -> Array:
	var center: Variant = village_center(region)
	if center == null:
		return []
	var result: Array = []
	for step: Vector2i in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(1, -1)]:
		var other: Variant = village_center(region + step)
		if other != null and Vector2(other - center).length() < ROAD_REACH:
			result.append([Vector2(center), Vector2(other), float(posmod(hash(Vector3i(region.x, region.y, step.x * 3 + step.y)), 1000)) / 100.0])
	return result


## Inside a village: roads crossing the middle, and the land's own ground,
## never water or mountain.
func _village_tile(cell: Vector2i, center: Vector2i) -> int:
	var offset := cell - center
	var distance := Vector2(offset).length()
	var reach := village_radius(center)
	if distance <= reach and (absi(offset.x) <= 1 or absi(offset.y) <= 1 or (reach > VILLAGE_RADIUS and distance > 13.5 and distance < 15.0)):
		return T.PATH
	if distance <= reach:
		match village_plan(center):
			"ring":
				if distance > 5.5 and distance < 7.0:
					return T.PATH
			"market":
				if maxi(absi(offset.x), absi(offset.y)) <= 4:
					return T.PATH
			"fountain":
				if distance <= 4.6:
					return T.PATH
	var natural := _natural(cell)
	if TerrainTiles.is_water(natural) or natural in TerrainTiles.HIGH or natural == T.VOIDSCAR:
		var temperature := _temperature.get_noise_2d(cell.x, cell.y)
		return T.SNOW if temperature < -0.24 else T.SAND if temperature > 0.34 else T.DEAD_GRASS
	return natural


func _natural(cell: Vector2i) -> int:
	# Nudge where we sample so borders wander by a tile or two.
	var x := cell.x + _warp.get_noise_2d(cell.x, cell.y) * 3.0
	var y := cell.y + _warp.get_noise_2d(cell.x + 500.0, cell.y - 500.0) * 3.0
	var distance := Vector2(cell).length()
	var elevation := _elevation.get_noise_2d(x, y)
	if distance < SANCTUARY_OUTER:
		elevation = lerpf(0.05, elevation, smoothstep(SANCTUARY_INNER, SANCTUARY_OUTER, distance))
	if distance < HOME_FLAT + HOME_ROCK_EASE:
		# No rock or peaks on the level ground round the Sanctuary: the
		# mountains start a little beyond it.
		elevation = minf(elevation, lerpf(0.4, 1.0, smoothstep(HOME_FLAT, HOME_FLAT + HOME_ROCK_EASE, distance)))
	var temperature := _temperature.get_noise_2d(x, y)
	if distance < HOME_CLIMATE_RADIUS:
		temperature = lerpf(-0.05, temperature, smoothstep(HOME_CLIMATE_RADIUS * 0.5, HOME_CLIMATE_RADIUS, distance))

	if elevation < -0.38:
		# Out in deep water, islands rise here and there.
		var island := _island_height(x, y, elevation)
		if island > 0.1:
			return _island_tile(x, y, island, temperature)
		if island > 0.0:
			return T.SHALLOW_WATER
		return T.DEEP_WATER
	if elevation < -0.28:
		return T.SHALLOW_WATER
	if elevation < -0.23:
		# The shore takes after the climate.
		return T.SNOW if temperature < -0.24 else T.SAND if temperature > 0.34 else T.MUD
	if elevation > 0.56:
		return T.PEAK
	if elevation > 0.42:
		return T.ROCK
	if distance > VOIDSCAR_MIN_DISTANCE and _weird.get_noise_2d(x, y) > 0.62:
		return T.VOIDSCAR
	var moisture := _moisture.get_noise_2d(x, y)
	for climate in CLIMATES:
		if temperature < climate[0]:
			for band: Array in climate[1]:
				if moisture < band[0]:
					return band[1]
	return T.DEAD_GRASS


## How far above the sea an island stands at a point (0 or less: none).
## Islands only rise well out in deep water.
func _island_height(x: float, y: float, elevation: float) -> float:
	var depth := clampf((-0.38 - elevation) / 0.08, 0.0, 1.0)
	return (_islands.get_noise_2d(x, y) - 0.42) * 2.5 * depth


func _island_tile(x: float, y: float, height: float, temperature: float) -> int:
	if height < 0.25:
		return T.SNOW if temperature < -0.24 else T.SAND
	var moisture := _moisture.get_noise_2d(x * 3.0, y * 3.0)
	if temperature < -0.24:
		return T.FROSTPINE
	if moisture > 0.25:
		return T.FUNGAL
	if moisture < -0.25:
		return T.CRIMSON
	return T.DARK_GRASS


## Whether a tile is on an island out at sea.
func is_island(cell: Vector2i) -> bool:
	var x := cell.x + _warp.get_noise_2d(cell.x, cell.y) * 3.0
	var y := cell.y + _warp.get_noise_2d(cell.x + 500.0, cell.y - 500.0) * 3.0
	var elevation := _elevation.get_noise_2d(x, y)
	return elevation < -0.38 and _island_height(x, y, elevation) > 0.1


func _setup(noise: FastNoiseLite, noise_seed: int, frequency: float, octaves: int) -> void:
	noise.seed = noise_seed
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX
	noise.frequency = frequency
	if octaves > 1:
		noise.fractal_type = FastNoiseLite.FRACTAL_FBM
		noise.fractal_octaves = octaves
	else:
		noise.fractal_type = FastNoiseLite.FRACTAL_NONE
