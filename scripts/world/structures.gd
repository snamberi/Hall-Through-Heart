class_name Structures
extends Node2D
## Builds the fixed and scattered structures of the world as chunks load:
## the temple at the start, walled ruins, shrines, mini-boss lairs, cave
## mouths, and void portals. Where they stand comes from the world seed.
##
## Chests hold real contents, opened in a loot window; whatever is left in
## them, cleared lairs, and used shrines are remembered in the save.

const T := TerrainTiles.Type
## Chance per chunk of each structure, checked in this order.
const CHANCES: Array[Array] = [["ruin", 0.07], ["shrine", 0.03], ["cave", 0.035], ["lair", 0.03], ["portal", 0.02], ["dungeon", 0.014], ["boss", 0.009],
	["camp", 0.04], ["waystone", 0.025], ["obelisk", 0.015], ["merchant", 0.015],
	["watchtower", 0.02], ["graveyard", 0.02], ["henge", 0.015], ["farmstead", 0.02], ["library", 0.012], ["dojo", 0.006],
	["colossus", 0.016], ["arches", 0.022],
	["battlefield", 0.015], ["hunters_lodge", 0.015], ["witch_hut", 0.012], ["old_mine", 0.015], ["landmark", 0.02],
	["hidden_shrine", 0.022]]
## Notes left in abandoned camps.
const NOTES: Array[String] = [
	"Day nine. The husks came again at dusk. We burned the fence to keep them back. No fence now.",
	"To whoever finds this: the stones by the road still wake if you touch them. They took us halfway home.",
	"Marta says the Heart beats under the world. I say it's the ground settling. We'll see who's right.",
	"Left the good knife in the crate. If you're reading this, it's yours. We won't be back.",
	"The bounty board said ten gold for the beast. It took three of us. Ten gold.",
	"Rain for four days. The bog has crept to the tents. Something moves in it at night.",
	"Saw lights over the void scar. Not fires. They moved against the wind.",
	"Buried the rest of the coin where the map says. Burned the copy. Kept this one.",
	"The old ones built those crypts to keep something in, not out. Remember that.",
	"If the moon turns red, stay by the fire. Do not go out. Do not answer them.",
]
## How far an obelisk shows the land around it, in tiles.
const OBELISK_SIGHT := 90
## Lairs and portals only appear where the area is at least this level.
## The land's level each kind needs before it stands there: the places of
## a feature only appear where the land matches the level it opens at
## (Unlocks), so the world leads the player outward.
const MIN_LEVEL := {"battlefield": 3, "old_mine": 2, "lair": 3, "portal": 225, "dungeon": 225, "boss": 575, "watchtower": 2, "graveyard": 2, "dojo": 25, "hidden_shrine": 15}
## Nothing but the temple within this many tiles of the origin.
const CLEAR_RADIUS := 26.0
## How far a structure's grounds reach, in tiles: nothing grows inside.
const GROUNDS := 6.0
## Monsters that can rule a lair, by the ground it stands on.
const LAIR_BOSSES := {T.ASH: "crag_golem", T.CINDER: "crag_golem", T.SALT: "crag_golem", T.BOG: "spore_shambler", T.FUNGAL: "spore_shambler",
	T.ROCK: "crag_golem", T.PEAK: "ash_wraith", T.DARK_GRASS: "thorn_stalker", T.THORN: "thorn_stalker", T.SNOW: "ash_wraith",
	T.VOIDSCAR: "ash_wraith", T.SAND: "bone_archer", T.CRIMSON: "rot_hound", T.FROSTPINE: "rot_hound"}

## Keys of structures already used up, e.g. "lair:12,-3".
var used: Dictionary = {}
## World boss arena key -> the day its boss was last beaten.
var boss_days: Dictionary = {}
## What is still inside each structure chest: key -> [saved items].
var chests: Dictionary = {}

var _world: World
var _player: Player
var _spawner: EnemySpawner
var _loot: Node2D
var _instances: Instances
var _by_chunk: Dictionary = {}
var _sites: Dictionary = {}
## The places stories put in the world (Saint Lull's House, its hatch, the
## Promise Stones), by chunk; worked out on first need.
var _story_sites: Dictionary = {}
var _story_ready := false
var _roadside_cave := NO_SPOT


func _ready() -> void:
	SaveGame.register("structures", self)


func setup(world: World, player: Player, spawner: EnemySpawner, loot: Node2D, instances: Instances) -> void:
	_world = world
	_player = player
	_spawner = spawner
	_loot = loot
	_instances = instances
	world.chunk_built.connect(_on_chunk_built)
	world.chunk_freed.connect(_on_chunk_freed)


func save_data() -> Dictionary:
	return {"used": used.keys(), "chests": chests.duplicate(true), "boss_days": boss_days.duplicate(), "broken": Prop.broken.keys()}


func load_data(data: Dictionary) -> void:
	used.clear()
	for key: Variant in data.get("used", []):
		used[str(key)] = true
	var saved: Variant = data.get("chests", {})
	chests = saved if saved is Dictionary else {}
	var days: Variant = data.get("boss_days", {})
	boss_days = days if days is Dictionary else {}
	Prop.broken.clear()
	for key: Variant in data.get("broken", []):
		Prop.broken[str(key)] = true


## What a chest holds: a few materials and gold, sometimes a potion, and gear
## if it is a rich one. `richness` 1 is a plain ruin chest.
static func roll_chest(level: int, richness: float) -> Array:
	var items: Array = [{"id": "gold_coins", "count": roundi(randf_range(8.0, 20.0) * pow(level, 0.9) * richness)}]
	var materials: Array[String] = ["stone", "copper_ore", "oak_wood", "healing_herb", "bone", "husk_fragment", "wild_berries", "torch", "wheat_seeds", "carrot_seeds", "pumpkin_seeds"]
	for i in randi_range(2, 3):
		items.append(Item.create(materials.pick_random(), randi_range(1, 4)).to_dict())
	if randf() < 0.35 * richness:
		items.append(Item.create("health_potion", randi_range(1, 2)).to_dict())
	if randf() < 0.15 * richness * richness:
		var rarity := LootGenerator.roll_rarity(0.0, (richness - 1.0) * 4.0)
		items.append(LootGenerator.make_equipment(level, maxi(rarity, 2 if richness >= 2.0 else 0)).to_dict())
	if richness >= 2.0:
		items.append(Item.create("heart_shard").to_dict())
	# A trinket now and then; very rarely, the Orb of Awakening.
	if randf() < 0.03 * richness:
		items.append(LootGenerator.make_trinket().to_dict())
	if randf() < 0.01:
		items.append(Item.create("orb_of_awakening").to_dict())
	return items


## The structure placed in a chunk, if any: {"kind", "cell", "key", "level"}.
func site_for(chunk: Vector2i) -> Dictionary:
	if _sites.has(chunk):
		return _sites[chunk]
	var site := {}
	var starter := starter_cave_cell()
	if _world.cell_to_chunk(starter) == chunk:
		site = {"kind": "cave", "cell": starter, "key": "roadside_cave", "level": 2, "seed": hash([_world.generator.world_seed, "roadside_cave"])}
		_sites[chunk] = site
		return site
	# The Altar of Magic has a chunk to itself.
	var altar := _world.generator.magic_altar_cell()
	if Vector2i((Vector2(altar) / World.CHUNK_SIZE).floor()) == chunk:
		site = {"kind": "altar", "cell": altar, "key": "altar", "level": _world.generator.enemy_level_at(altar), "seed": 7177}
		_sites[chunk] = site
		return site
	# So has the Sky Shrine.
	var shrine := _world.generator.sky_shrine_cell()
	if Vector2i((Vector2(shrine) / World.CHUNK_SIZE).floor()) == chunk:
		site = {"kind": "sky_shrine", "cell": shrine, "key": "sky_shrine", "level": _world.generator.enemy_level_at(shrine), "seed": 9091}
		_sites[chunk] = site
		return site
	# And the Heart Chamber, where the story ends.
	var heart := _world.generator.heart_chamber_cell()
	if Vector2i((Vector2(heart) / World.CHUNK_SIZE).floor()) == chunk:
		site = {"kind": "heart_chamber", "cell": heart, "key": "heart_chamber", "level": 1200, "seed": 1200}
		_sites[chunk] = site
		return site
	# And the places of stories.
	var story := _story_site(chunk)
	if not story.is_empty():
		_sites[chunk] = story
		return story
	# Places stand apart: only one chunk in each block of SPREAD x SPREAD
	# may hold one, and never right beside another block's.
	if not _may_hold_site(chunk):
		_sites[chunk] = site
		return site
	var random := RandomNumberGenerator.new()
	random.seed = hash(Vector3i(chunk.x, chunk.y, _world.generator.world_seed + 4242))
	var cell := chunk * World.CHUNK_SIZE + Vector2i(random.randi_range(4, World.CHUNK_SIZE - 5), random.randi_range(4, World.CHUNK_SIZE - 5))
	var roll := random.randf() * SITE_ROLL
	# A few tries for open, level, dry ground in the chunk.
	for attempt in 5:
		if _world.generator.is_island(cell) or _clear_ground(cell):
			break
		cell = chunk * World.CHUNK_SIZE + Vector2i(random.randi_range(4, World.CHUNK_SIZE - 5), random.randi_range(4, World.CHUNK_SIZE - 5))
	if _story_grounds(cell, 8.0):
		pass
	elif Vector2(cell).length() > CLEAR_RADIUS and _world.generator.is_island(cell) and _clear_ground(cell) and roll < 0.4:
		# Islands keep wrecks, and what the sea did not take.
		site = {"kind": "shipwreck", "cell": cell, "key": "shipwreck:%d,%d" % [chunk.x, chunk.y], "level": _world.generator.enemy_level_at(cell), "seed": random.randi()}
	elif Vector2(cell).length() > CLEAR_RADIUS and _clear_ground(cell):
		var level := _world.generator.enemy_level_at(cell)
		for entry in CHANCES:
			roll -= entry[1]
			if roll < 0.0:
				if level >= MIN_LEVEL.get(entry[0], 1):
					var at := _settle(chunk, cell, entry[0])
					if at == NO_SPOT:
						break
					site = {"kind": entry[0], "cell": at, "key": "%s:%d,%d" % [entry[0], chunk.x, chunk.y], "level": _world.generator.enemy_level_at(at), "seed": random.randi()}
				break
	_sites[chunk] = site
	return site


func starter_cave_cell() -> Vector2i:
	if _roadside_cave != NO_SPOT:
		return _roadside_cave
	var first := Vector2(_world.generator.first_village())
	var start := first.normalized() * 12.0
	var road := [start, first, 0.7]
	var span := start.distance_to(first)
	var side := (first - start).normalized().orthogonal()
	for distance in range(13, 43, 3):
		var along := WorldGenerator.road_point(road, clampf(float(distance) / span, 0.0, 1.0))
		for offset in [5.0, -5.0, 8.0, -8.0]:
			var cell := Vector2i((along + side * offset).round())
			if not _world.generator.on_road(cell) and _clear_ground(cell) and not _story_grounds(cell, 9.0):
				_roadside_cave = cell
				return cell
	# The inner grounds are open on every seed.
	_roadside_cave = Vector2i((start + side * 6.0).round())
	return _roadside_cave


## Places that keep to the roads, where travellers pass: set beside a road
## when one runs through their chunk.
const ROADSIDE: Array[String] = ["merchant", "watchtower", "waystone", "camp", "farmstead", "shrine", "graveyard"]
## Places that keep away from them: never within this many tiles of a road.
const WILD: Array[String] = ["lair", "boss", "dungeon", "portal", "cave", "colossus", "battlefield", "old_mine", "witch_hut"]
const WILD_SETBACK := 10.0
const NO_SPOT := Vector2i(2147483647, 2147483647)


## Where a place of this kind settles in its chunk: beside a road for
## roadside places (a few tiles off it, on clear ground), well back from any
## road for wild ones; NO_SPOT if a wild place cannot get clear of the road.
func _settle(chunk: Vector2i, cell: Vector2i, kind: String) -> Vector2i:
	var bounds := Rect2(Vector2(chunk * World.CHUNK_SIZE) + Vector2(3, 3), Vector2(World.CHUNK_SIZE - 6, World.CHUNK_SIZE - 6))
	var region := Vector2i((Vector2(cell) / WorldGenerator.VILLAGE_REGION).floor())
	var best := Vector2.INF
	var best_side := Vector2.ZERO
	for road: Array in _world.generator.roads_near(region):
		var length: float = (road[0] as Vector2).distance_to(road[1])
		var direction := ((road[1] as Vector2) - (road[0] as Vector2)).normalized()
		var steps := int(length)
		for k in steps + 1:
			var point := WorldGenerator.road_point(road, float(k) / maxf(steps, 1))
			if point.distance_squared_to(Vector2(cell)) < best.distance_squared_to(Vector2(cell)):
				best = point
				best_side = direction.orthogonal()
	var near_road: bool = best != Vector2.INF and best.distance_to(Vector2(cell)) < World.CHUNK_SIZE * 1.5
	if kind in WILD:
		if near_road and best.distance_to(Vector2(cell)) < WILD_SETBACK:
			# Step away from the road, across the chunk.
			var away := (Vector2(cell) - best).normalized()
			if away == Vector2.ZERO:
				away = best_side
			for push in [WILD_SETBACK, WILD_SETBACK + 3.0]:
				var spot := Vector2i((best + away * push).round())
				if bounds.has_point(Vector2(spot)) and _clear_ground(spot):
					return spot
			return NO_SPOT
		return cell
	if kind in ROADSIDE and near_road:
		for side: float in [1.0, -1.0]:
			for off in [5.0, 6.0, 7.0]:
				var spot := Vector2i((best + best_side * side * off).round())
				if bounds.has_point(Vector2(spot)) and not _world.generator.on_road(spot) and _clear_ground(spot):
					return spot
	return cell


## Structures stand at most one to a block of this many chunks a side...
const SPREAD := 2
## ...and the roll for what stands there is scaled by this (under 1 makes
## a place likelier where one may stand at all). The chances add up to about
## 0.51, so at 0.99 about half the blocks that may hold a place hold one.
const SITE_ROLL := 0.99


func _candidate_of(block: Vector2i) -> Vector2i:
	var h := absi(hash(Vector3i(block.x, block.y, _world.generator.world_seed + 515)))
	@warning_ignore("integer_division")
	return block * SPREAD + Vector2i(h % SPREAD, (h / SPREAD) % SPREAD)


func _site_rank(chunk: Vector2i) -> int:
	return absi(hash(Vector3i(chunk.x, chunk.y, _world.generator.world_seed + 77)))


func _may_hold_site(chunk: Vector2i) -> bool:
	var block := Vector2i((Vector2(chunk) / SPREAD).floor())
	if _candidate_of(block) != chunk:
		return false
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			if dx == 0 and dy == 0:
				continue
			var other := _candidate_of(block + Vector2i(dx, dy))
			if maxi(absi(other.x - chunk.x), absi(other.y - chunk.y)) <= 1 and _site_rank(other) < _site_rank(chunk):
				return false
	return true


func _story_site(chunk: Vector2i) -> Dictionary:
	if not _story_ready:
		_story_ready = true
		for site: Dictionary in SaintLull.sites(_world.generator):
			var home := Vector2i((Vector2(site["cell"]) / World.CHUNK_SIZE).floor())
			if _story_sites.has(home):
				continue
			site["level"] = _world.generator.enemy_level_at(site["cell"])
			site["seed"] = hash(site["key"])
			_story_sites[home] = site
	return _story_sites.get(chunk, {})


## Whether a tile lies on a story place's grounds (with `margin` more).
func _story_grounds(cell: Vector2i, margin: float = 0.0) -> bool:
	_story_site(Vector2i.ZERO)
	for site: Dictionary in _story_sites.values():
		if Vector2(cell - site["cell"]).length() <= float(site.get("grounds", GROUNDS)) + margin:
			return true
	return false


## What each kind of place is called on signs and in talk.
const SITE_NAMES := {"battlefield": "Old Battlefield", "hunters_lodge": "Hunter's Lodge", "witch_hut": "Witch's Hut", "old_mine": "Old Mine", "landmark": "Landmark", "ruin": "Ruins", "shrine": "Shrine", "cave": "Cave", "lair": "Lair", "portal": "Void Portal", "dungeon": "Sealed Crypt",
	"boss": "Boss Arena", "camp": "Abandoned Camp", "waystone": "Waystone", "obelisk": "Obelisk", "merchant": "Merchant's Camp",
	"watchtower": "Watchtower", "graveyard": "Graveyard", "henge": "Standing Stones", "farmstead": "Farmstead", "library": "Library",
	"dojo": "Dojo", "shipwreck": "Shipwreck", "altar": "Altar of Magic", "village": "Village", "orphanage": "Saint Lull's House",
	"bunker": "Grassy Hatch", "promise_stone": "Promise Stone", "colossus": "Fallen Colossus", "arches": "Broken Arches",
	"heart_chamber": "The Heart Chamber", "hidden_shrine": "Hidden Shrine"}


## A nearby discovered site for the HUD. Read the cache without generating land.
func known_site_near(cell: Vector2i, kind: String, exploration: Exploration) -> Variant:
	var chunk := _world.cell_to_chunk(cell)
	var best: Variant = null
	var best_distance := INF
	for y in range(-3, 4):
		for x in range(-3, 4):
			var site: Dictionary = _sites.get(chunk + Vector2i(x, y), {})
			if site.get("kind", "") != kind or not exploration.is_tile_seen(site["cell"]):
				continue
			var distance := Vector2(site["cell"] - cell).length_squared()
			if distance < best_distance:
				best = site["cell"]
				best_distance = distance
	return best


## The nearest places to a tile: up to `count` of {"kind", "name", "cell",
## "distance"} (in tiles), nearest first, from the structures within
## `reach` chunks and any villages close by.
func nearest_sites(cell: Vector2i, count: int, reach: int = 6, skip: Array = [], closest: float = 4.0) -> Array:
	var chunk := Vector2i((Vector2(cell) / World.CHUNK_SIZE).floor())
	var found: Array = []
	for dy in range(-reach, reach + 1):
		for dx in range(-reach, reach + 1):
			var site := site_for(chunk + Vector2i(dx, dy))
			if site.is_empty() or site["kind"] in skip:
				continue
			var distance := Vector2(site["cell"] - cell).length()
			if distance > closest:
				found.append({"kind": site["kind"], "name": SITE_NAMES.get(site["kind"], str(site["kind"]).capitalize()), "cell": site["cell"], "distance": distance})
	if not "village" in skip:
		var region := Vector2i((Vector2(cell) / WorldGenerator.VILLAGE_REGION).floor())
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				var center: Variant = _world.generator.village_center(region + Vector2i(dx, dy))
				if center != null:
					var distance := Vector2(Vector2i(center) - cell).length()
					if distance > WorldGenerator.VILLAGE_RADIUS:
						found.append({"kind": "village", "name": _world.generator.village_name(center), "cell": center, "distance": distance})
	found.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["distance"] < b["distance"])
	return found.slice(0, count)


## "north", "south-west"... for a step on the map (y grows southward).
static func compass(step: Vector2) -> String:
	var names: Array[String] = ["east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east"]
	return names[posmod(roundi(step.angle() / (PI / 4.0)), 8)]


## Whether a tile lies on a structure's grounds (the temple counts).
func is_reserved(cell: Vector2i) -> bool:
	if Vector2(cell).length() < 10.0:
		return true
	# The training ring and the Heartdeep's shaft, just outside the pillars.
	if Vector2(cell).length() < 18.0 and _world != null:
		if Vector2(cell - training_ring_cell()).length() <= TRAINING_RING_REACH + 1.5 or Vector2(cell - heartdeep_shaft_cell()).length() <= SHAFT_REACH + 1.5:
			return true
	if _story_grounds(cell):
		return true
	var chunk := Vector2i((Vector2(cell) / World.CHUNK_SIZE).floor())
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var site := site_for(chunk + Vector2i(dx, dy))
			if not site.is_empty() and Vector2(cell - site["cell"]).length() <= GROUNDS:
				return true
	return false


## The step of ground a structure's grounds are levelled to: that of the
## place's own middle (the Sanctuary's is level). Elsewhere, the land's own.
func ground_level(cell: Vector2i) -> int:
	if Vector2(cell).length() < 10.0:
		return 0
	_story_site(Vector2i.ZERO)
	for story: Dictionary in _story_sites.values():
		if Vector2(cell - story["cell"]).length() <= float(story.get("grounds", GROUNDS)):
			return _world.generator.height_at(story["cell"])
	var chunk := Vector2i((Vector2(cell) / World.CHUNK_SIZE).floor())
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var site := site_for(chunk + Vector2i(dx, dy))
			if not site.is_empty() and Vector2(cell - site["cell"]).length() <= GROUNDS:
				return _world.generator.height_at(site["cell"])
	return _world.generator.height_at(cell)


func _on_chunk_built(chunk: Vector2i) -> void:
	var placed: Array = []
	var bounds := Rect2i(chunk * World.CHUNK_SIZE, Vector2i(World.CHUNK_SIZE, World.CHUNK_SIZE))
	var practice_stands: Array[Prop] = []
	if bounds.has_point(Vector2i.ZERO):
		practice_stands = _build_temple(placed)
	var site := site_for(chunk)
	if not site.is_empty():
		var random := RandomNumberGenerator.new()
		random.seed = site["seed"]
		var shape := absi(hash(str(site["key"]) + "layout"))
		_layout = shape % 3
		@warning_ignore("integer_division")
		_mirror = (shape / 3) % 2 == 1 and not site["kind"] in NEVER_MIRRORED
		_mirror_x = (site["cell"] as Vector2i).x
		call("_build_" + site["kind"], site["cell"], site["key"], site["level"], random, placed)
		_layout = 0
		_mirror = false
	# One thing to a tile, the Sanctuary at the start included.
	if not placed.is_empty():
		PropSpacing.untangle(placed, {}, func(c: Vector2i) -> bool: return _world.generator.is_dry_land(c))
		Prop.join_runs(placed)
	for practice_stand: Prop in practice_stands:
		if not is_instance_valid(practice_stand):
			continue
		var dummy := _spawner.enemy_scene.instantiate() as Enemy
		dummy.set_script(preload("res://scripts/enemies/practice_dummy.gd"))
		dummy.position = practice_stand.position
		practice_stand.on_interact = func(player: Player) -> void: player.practice_at(dummy)
		placed.append(dummy)
	for node: Node in placed:
		if node.get_parent() == null:
			add_child(node)
	_by_chunk[chunk] = placed


func _on_chunk_freed(chunk: Vector2i) -> void:
	for node: Variant in _by_chunk.get(chunk, []):
		if is_instance_valid(node):
			node.queue_free()
	_by_chunk.erase(chunk)


## Open, dry ground for a few tiles around, and not in a village.
func _clear_ground(cell: Vector2i) -> bool:
	if _world.generator.village_near(cell) != null:
		return false
	for offset: Vector2i in [Vector2i.ZERO, Vector2i(3, 0), Vector2i(-3, 0), Vector2i(0, 3), Vector2i(0, -3)]:
		if not _world.generator.is_dry_land(cell + offset):
			return false
	# On level ground, low or high: a place across a hillside would be
	# levelled into a ledge cut into it.
	return _world.generator.is_level_ground(cell, 5) and _world.generator.is_level_ground(cell, 3)


## While a site is being built: its layout (0-2, chosen per site) and
## whether it is laid out mirrored left to right about its middle, so each
## kind stands in several ways. Only where things stand is mirrored, never
## the art.
var _layout := 0
var _mirror := false
var _mirror_x := 0
## Kinds always built as drawn (their places are told in stories).
const NEVER_MIRRORED: Array[String] = ["altar", "sky_shrine", "heart_chamber", "orphanage", "bunker", "promise_stone", "dojo", "library"]


func _at(cell: Vector2i, offset: Vector2 = Vector2.ZERO) -> Vector2:
	if _mirror:
		cell.x = 2 * _mirror_x - cell.x
		offset.x = -offset.x
	return _world.cell_to_world(cell) + offset


## Paving laid flat under a structure, one flagstone tile per world tile
## (tools/generate_floors.py). The rim uses worn tiles with stones missing,
## so the floor crumbles into the ground around it.
const FLOORS: Texture2D = preload("res://assets/tiles/floors.png")
const FLOOR_STYLES: Array[String] = ["temple", "ruin", "shrine", "basalt"]


func _floor(placed: Array, center: Vector2i, reach: int, style: String = "ruin") -> void:
	var row := maxi(FLOOR_STYLES.find(style), 0)
	var inside := func(dx: int, dy: int) -> bool: return Vector2(dx, dy).length() <= reach + 0.3
	for dy in range(-reach, reach + 1):
		for dx in range(-reach, reach + 1):
			if not inside.call(dx, dy):
				continue
			var rim: bool = not (inside.call(dx + 1, dy) and inside.call(dx - 1, dy) and inside.call(dx, dy + 1) and inside.call(dx, dy - 1))
			var pick := posmod(hash(Vector3i(center.x + dx, center.y + dy, row)), 97)
			# Now and then a worn tile inside too, so big floors look old.
			var worn: bool = rim or (reach >= 3 and pick % 13 == 0 and style != "temple")
			var column := (4 if worn else 0) + pick % 4
			var slab := Sprite2D.new()
			slab.texture = FLOORS
			slab.region_enabled = true
			slab.region_rect = Rect2(column * 44, row * 44, 44, 44)
			slab.position = _at(center + Vector2i(dx, dy))
			slab.z_index = -8
			placed.append(slab)


func _decor(placed: Array, art: Prop.Decor, cell: Vector2i, solid: float = 0.0, lit: bool = false, offset: Vector2 = Vector2.ZERO) -> Prop:
	var prop := Prop.create_decor(art, _at(cell, offset), solid)
	if lit:
		prop.add_light(0.9, 1.8)
	placed.append(prop)
	return prop


## The Sanctuary: paving, a ring of pillars, statues, braziers, and the altar.
func _build_temple(placed: Array) -> Array[Prop]:
	_floor(placed, Vector2i(0, -1), 3, "temple")
	for index in 10:
		var angle := TAU * index / 10.0 + 0.3
		# Leave the south side open as the way out.
		if absf(angle_difference(angle, PI / 2.0)) > 0.5:
			placed.append(Prop.create(Prop.Art.PILLAR, _at(Vector2i(Vector2.from_angle(angle) * 6.5)), 9.0))
	# Inside the ring of pillars (at (-3, -5) and (3, -5) they stood on two of them).
	_decor(placed, Prop.Decor.STATUE, Vector2i(-4, -4), 12.0)
	_decor(placed, Prop.Decor.STATUE, Vector2i(4, -4), 12.0)
	_decor(placed, Prop.Decor.BRAZIER, Vector2i(-2, -3), 8.0, true)
	_decor(placed, Prop.Decor.BRAZIER, Vector2i(2, -3), 8.0, true)
	_decor(placed, Prop.Decor.BANNER, Vector2i(-5, 1), 4.0)
	_decor(placed, Prop.Decor.BANNER, Vector2i(5, 1), 4.0)
	placed.append(_rest_spot(Prop.Art.ALTAR, Vector2i(0, -3), "the Sanctuary"))
	placed.append(_waystones().make_stone("sanctuary", "The Sanctuary", Waystones.SANCTUARY_CELL))
	# (A new character's first weapon now comes in its class's starter kit.)
	_build_heartdeep_shaft(placed)
	return _build_training_ring(placed)


## Where the training ring and the Heartdeep's shaft stand, worked out once
## per world: just outside the Sanctuary's pillars, on dry ground off the
## road and clear of the roadside cave.
var _training_ring := NO_SPOT
var _heartdeep_shaft := NO_SPOT
## Places the ring may take, nearest first: east of the pillars, then west.
const TRAINING_RING_SPOTS: Array[Vector2i] = [Vector2i(11, 1), Vector2i(11, -2), Vector2i(11, 4), Vector2i(-11, 1), Vector2i(-11, -2), Vector2i(-11, 4)]
## Tiles the ring reaches from its middle (a ring seven tiles across).
const TRAINING_RING_REACH := 3
## Places the Heartdeep's shaft may take: across from the ring first, then behind the temple.
const SHAFT_SPOTS: Array[Vector2i] = [Vector2i(-10, 0), Vector2i(-10, -3), Vector2i(10, 0), Vector2i(10, -3), Vector2i(-4, -10), Vector2i(4, -10)]
const SHAFT_REACH := 2


func training_ring_cell() -> Vector2i:
	if _training_ring == NO_SPOT:
		_training_ring = _open_spot(TRAINING_RING_SPOTS, TRAINING_RING_REACH, [])
	return _training_ring


func heartdeep_shaft_cell() -> Vector2i:
	if _heartdeep_shaft == NO_SPOT:
		_heartdeep_shaft = _open_spot(SHAFT_SPOTS, SHAFT_REACH, [training_ring_cell()])
	return _heartdeep_shaft


## The first of `spots` whose ground, `reach` tiles round, is dry, off the
## road and away from the roadside cave and from `taken`; else the first.
func _open_spot(spots: Array[Vector2i], reach: int, taken: Array) -> Vector2i:
	var cave := starter_cave_cell()
	for spot: Vector2i in spots:
		var open: bool = Vector2(spot - cave).length() > reach + 4.0
		for other: Variant in taken:
			if Vector2(spot - (other as Vector2i)).length() <= reach + TRAINING_RING_REACH + 2.0:
				open = false
		for dy in range(-reach - 1, reach + 2):
			for dx in range(-reach - 1, reach + 2):
				var cell := spot + Vector2i(dx, dy)
				if not open:
					break
				if not _world.generator.is_dry_land(cell) or _world.generator.on_road(cell):
					open = false
		if open:
			return spot
	return spots[0]


## The Heartdeep: a lit shaft on a little worn floor just outside the
## pillars, dropping toward the heart.
func _build_heartdeep_shaft(placed: Array) -> void:
	var cell := heartdeep_shaft_cell()
	_floor(placed, cell, 1, "basalt")
	_decor(placed, Prop.Decor.BRAZIER, cell + Vector2i(-2, -1), 8.0, true)
	_decor(placed, Prop.Decor.BRAZIER, cell + Vector2i(2, -1), 8.0, true)
	var shaft := Prop.create(Prop.Art.LADDER, _at(cell), 0.0, "Look down the Heartdeep", func(_p: Player) -> void:
		Events.screen_requested.emit("heartdeep")
	)
	shaft.add_light(0.8, 1.4, Color(1.0, 0.3, 0.4))
	placed.append(shaft)


## A small round fence with three practice dummies inside, its gap facing
## the Sanctuary. Returns the dummies' stands.
func _build_training_ring(placed: Array) -> Array[Prop]:
	var center := training_ring_cell()
	# Which way the gap faces: toward the Sanctuary.
	var side := -1 if center.x > 0 else 1
	# A ring of fence seven tiles across, stepped at the corners so every
	# piece touches the next and the rails join all the way round.
	var ring: Array[Vector2i] = [
		Vector2i(-1, -3), Vector2i(0, -3), Vector2i(1, -3),
		Vector2i(-2, -2), Vector2i(-1, -2), Vector2i(1, -2), Vector2i(2, -2),
		Vector2i(-3, -1), Vector2i(-2, -1), Vector2i(2, -1), Vector2i(3, -1),
		Vector2i(-3, 0), Vector2i(3, 0),
		Vector2i(-3, 1), Vector2i(-2, 1), Vector2i(2, 1), Vector2i(3, 1),
		Vector2i(-2, 2), Vector2i(-1, 2), Vector2i(1, 2), Vector2i(2, 2),
		Vector2i(-1, 3), Vector2i(0, 3), Vector2i(1, 3),
	]
	var gap := Vector2i(3 * side, 0)
	for offset: Vector2i in ring:
		if offset != gap:
			_decor(placed, Prop.Decor.FENCE, center + offset, 8.0)
	# The dummies stand along the far side, facing the way in.
	var stands: Array[Prop] = []
	for offset: Vector2i in [Vector2i(-side, -1), Vector2i(-2 * side, 0), Vector2i(-side, 1)]:
		var stand := Prop.create_decor(Prop.Decor.SCARECROW, _at(center + offset), 0.0, "Practice dummy · train without XP")
		placed.append(stand)
		stands.append(stand)
	return stands


## Somewhere to rest: heals, and becomes where the player wakes after dying.
func _rest_spot(art: Prop.Art, cell: Vector2i, place_name: String) -> Prop:
	var spot := Prop.create(art, _at(cell), 11.0, "Rest here", func(player: Player) -> void:
		player.health.heal_full()
		player.stamina.fill()
		player.mana.fill()
		Events.checkpoint_set.emit(_at(cell) + Vector2(0, 40), place_name)
		Events.announcement.emit("RESTED", "You will wake at %s" % place_name)
		RingBurst.spawn(self, _at(cell) + Vector2(0, -14), Color(1.0, 0.8, 0.4), 70.0)
	)
	spot.add_light(1.0, 2.0)
	return spot


## A roofless stone hall: paving, broken walls with a doorway, pillars at the
## corners, rubble, a statue, a brazier, and a chest at the heart.
func _build_ruin(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	_floor(placed, cell, 3)
	# Walls in runs with gaps where they have fallen, and a doorway to the south.
	var wall_cells: Array = []
	var fallen: Array[Vector2i] = []
	for dx in range(-3, 4):
		for dy: int in [-4, 4]:
			if absi(dx) <= 1 and dy == 4:
				continue
			if random.randf() < 0.8:
				wall_cells.append(cell + Vector2i(dx, dy))
			else:
				fallen.append(cell + Vector2i(dx, dy))
	for dy in range(-3, 4):
		for dx: int in [-4, 4]:
			if random.randf() < 0.75:
				wall_cells.append(cell + Vector2i(dx, dy))
			else:
				fallen.append(cell + Vector2i(dx, dy))
	for piece in StoneWall.build(wall_cells, func(c: Vector2i) -> Vector2: return _at(c)):
		placed.append(piece)
	# Ivy has climbed the old walls and spills down their faces.
	for wall: Vector2i in wall_cells:
		if (wall.y == cell.y - 4 or absi(wall.x - cell.x) == 4) and absi(hash(wall)) % 5 < 2:
			_decor(placed, Prop.Decor.IVY_WALL, wall, 0.0, false, Vector2(0, 6))
	# Where the wall came down, its blocks still lie in a heap.
	for gap: Vector2i in fallen:
		if random.randf() < 0.7:
			_decor(placed, Prop.Decor.RUBBLE, gap, 0.0, false, Vector2(random.randf_range(-6.0, 6.0), random.randf_range(-4.0, 6.0)))
	# The corners are pillars, not wall: each stands on its own corner tile.
	for corner: Vector2i in [Vector2i(-4, -4), Vector2i(4, -4), Vector2i(-4, 4), Vector2i(4, 4)]:
		placed.append(Prop.create(Prop.Art.PILLAR, _at(cell + corner, Vector2(0, 18)), 9.0))
	for i in 3:
		_decor(placed, Prop.Decor.RUBBLE, cell + Vector2i(random.randi_range(-3, 3), random.randi_range(-3, 3)))
	_decor(placed, Prop.Decor.STATUE, cell + Vector2i(0, -3), 12.0)
	_decor(placed, Prop.Decor.BRAZIER, cell + Vector2i(-2, -2), 8.0, true)
	_decor(placed, Prop.Decor.BANNER, cell + Vector2i(2, -3), 4.0)
	placed.append(_chest(cell, key, level, 1.0))
	# Some ruins still hold chime stones that remember an old song.
	if absi(hash(key + ":resonance")) % 2 == 0:
		_resonance(cell, key, level, placed)


## The four chime stones of a ruin, each with its own note, and an
## inscription with the song they once sang. Struck in that order, the
## ruin answers and a stair opens down to a hidden chamber.
const CHIMES := [
	{"name": "Root", "pitch": 0.75, "color": Color(0.6, 0.9, 0.5), "at": Vector2i(-3, -1)},
	{"name": "Tide", "pitch": 0.9, "color": Color(0.5, 0.8, 1.0), "at": Vector2i(-3, 2)},
	{"name": "Moon", "pitch": 1.12, "color": Color(0.85, 0.85, 1.0), "at": Vector2i(3, -1)},
	{"name": "Ember", "pitch": 1.34, "color": Color(1.0, 0.65, 0.35), "at": Vector2i(3, 2)},
]


func _resonance(cell: Vector2i, key: String, level: int, placed: Array) -> void:
	var song: Array[int] = []
	var notes := RandomNumberGenerator.new()
	notes.seed = hash(key + ":song")
	for i in 5:
		song.append(notes.randi_range(0, CHIMES.size() - 1))
	var words := ", ".join(song.map(func(index: int) -> String: return CHIMES[index]["name"]))
	var tablet := _decor(placed, Prop.Decor.RUNE_STELE, cell + Vector2i(1, 2), 8.0)
	tablet.prompt_text = "Read the inscription"
	tablet.on_interact = func(_p: Player) -> void:
		Events.announcement.emit("AN INSCRIPTION", "Carved in an old hand: \"Wake the hall as the song goes: %s.\"" % words)
	var solved := key + ":resonance"
	var stair_at := _at(cell + Vector2i(0, 2))
	var open_stair := func() -> Prop:
		return Prop.create(Prop.Art.CAVE, stair_at, 0.0, "Descend into the hidden chamber", func(_p: Player) -> void:
			_instances.enter_cave(hash(key + ":chamber"), level + 3, not used.has(key + ":chamber"), func() -> void:
				used[key + ":chamber"] = true
				SaveGame.request_save()
			)
		)
	if used.has(solved):
		placed.append(open_stair.call())
	var heard: Array[int] = []
	for index in CHIMES.size():
		var chime: Dictionary = CHIMES[index]
		var stone := Prop.create_decor(Prop.Decor.CHIME_STONE, _at(cell + (chime["at"] as Vector2i)), 9.0, "Strike the %s stone" % chime["name"])
		# Plain stone, with only a hint of its note's colour.
		stone.sprite().modulate = (chime["color"] as Color).lerp(Color.WHITE, 0.75)
		stone.on_interact = func(_p: Player) -> void:
			Audio.play_note("pickup", float(chime["pitch"]), -2.0)
			RingBurst.spawn(get_parent(), stone.global_position + Vector2(0, -26), chime["color"], 44.0)
			if used.has(solved):
				return
			heard.append(index)
			if heard[heard.size() - 1] != song[heard.size() - 1]:
				# A wrong note: a dull knock, and the song starts again.
				heard.clear()
				get_tree().create_timer(0.25).timeout.connect(func() -> void: Audio.play_note("hit", 0.5, -8.0))
				Events.announcement.emit("", "The stones fall silent.")
				return
			if heard.size() == song.size():
				used[solved] = true
				SaveGame.request_save()
				LightPillar.spawn(get_parent(), stair_at, Color(0.8, 0.85, 1.0))
				Events.codex_event.emit("resonance", 1)
				Events.announcement.emit("THE RUIN ANSWERS", "The song is whole again. A stair opens in the floor: a hidden chamber below.")
				var stair: Prop = open_stair.call()
				placed.append(stair)
				add_child(stair)
		placed.append(stone)


## The Altar of Magic: a raised stone ring of obelisks and candles round an
## altar that burns violet, with a pillar of light that shows from afar.
## There the player takes up (or changes) their school of magic.
func _build_altar(cell: Vector2i, _key: String, _level: int, random: RandomNumberGenerator, placed: Array) -> void:
	_floor(placed, cell, 5, "shrine")
	for index in 8:
		var spot := cell + Vector2i(Vector2.from_angle(TAU * index / 8.0 + 0.2) * 4.6)
		if index % 2 == 0:
			_decor(placed, Prop.Decor.STANDING_STONE, spot, 10.0)
		else:
			_decor(placed, Prop.Decor.CANDLES, spot, 0.0, true)
	for i in 3:
		_decor(placed, Prop.Decor.RUBBLE, cell + Vector2i(random.randi_range(-4, 4), random.randi_range(3, 5)))
	var altar := Prop.create(Prop.Art.ALTAR, _at(cell), 14.0, "Commune with the altar", func(_interactor: Player) -> void:
		Events.screen_requested.emit("magic")
	)
	altar.add_light(1.1, 2.6)
	placed.append(altar)
	var beam := AltarBeam.new()
	beam.position = _at(cell) + Vector2(0, -30)
	placed.append(beam)


## The Sky Shrine: a ring of pale standing stones on a floor of old
## flagstones, feathers carved in them, round an archway that opens on
## Puzzlementson, where flight is won.
# --- Saint Lull's: built by the story itself.

func _lull() -> SaintLull:
	return get_tree().get_first_node_in_group("saint_lull") as SaintLull


func _build_orphanage(cell: Vector2i, _key: String, _level: int, _random: RandomNumberGenerator, placed: Array) -> void:
	var lull := _lull()
	if lull:
		lull.build_orphanage(self, cell, placed)


func _build_bunker(cell: Vector2i, _key: String, _level: int, _random: RandomNumberGenerator, placed: Array) -> void:
	var lull := _lull()
	if lull:
		lull.build_bunker(cell, placed)


func _build_promise_stone(cell: Vector2i, key: String, _level: int, _random: RandomNumberGenerator, placed: Array) -> void:
	var lull := _lull()
	if lull:
		lull.build_stone(cell, int(key.get_slice(":", 1)), placed)


func _build_sky_shrine(cell: Vector2i, _key: String, _level: int, random: RandomNumberGenerator, placed: Array) -> void:
	_floor(placed, cell, 4, "shrine")
	for index in 6:
		var spot := cell + Vector2i(Vector2.from_angle(TAU * index / 6.0 + 0.5) * 3.6)
		var stone := Prop.create_decor(Prop.Decor.STANDING_STONE, _at(spot), 10.0)
		stone.sprite().modulate = Color(0.85, 0.92, 1.0)
		stone.add_light(0.5, 1.0, Color(0.75, 0.9, 1.0))
		placed.append(stone)
	for i in 3:
		_decor(placed, Prop.Decor.RUBBLE, cell + Vector2i(random.randi_range(-3, 3), random.randi_range(3, 4)))
	var arch := Prop.create(Prop.Art.PORTAL, _at(cell), 0.0, "Enter the Sky Shrine", func(player: Player) -> void:
		var trial: FlightTrial = get_parent().get_node_or_null("FlightTrial")
		if trial:
			trial.enter(player)
	)
	arch.sprite().modulate = Color(0.75, 0.9, 1.0)
	arch.add_light(1.0, 2.2, Color(0.7, 0.85, 1.0))
	placed.append(arch)


## A hidden shrine: a few broken pillars and ivy round a moss-grown slab.
## Until its slab is brushed clean it is only another heap of ruins, and it
## stays off the map (is_hidden). Under the slab is a puzzle hall built by
## the shrine-keepers (HiddenShrines).
func _build_hidden_shrine(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	_floor(placed, cell, 2, "ruin")
	for index in 5:
		var angle := TAU * index / 5.0 - PI / 2.0 + random.randf_range(-0.2, 0.2)
		var spot := cell + Vector2i(Vector2.from_angle(angle) * 3.2)
		if random.randf() < 0.65:
			placed.append(Prop.create(Prop.Art.PILLAR, _at(spot, Vector2(0, 18)), 9.0))
		else:
			_decor(placed, Prop.Decor.RUBBLE, spot)
	_decor(placed, Prop.Decor.IVY_WALL, cell + Vector2i(-2, -2), 0.0, false, Vector2(0, 6))
	_decor(placed, Prop.Decor.CARVED_PILLAR, cell + Vector2i(2, -2), 9.0)
	for i in 2:
		_decor(placed, Prop.Decor.RUBBLE, cell + Vector2i(random.randi_range(-2, 2), random.randi_range(1, 2)))
	var site := {"key": key, "level": level, "cell": cell}
	var slab := Prop.create_decor(Prop.Decor.HATCH, _at(cell), 0.0)
	var go_down := func(player: Player) -> void:
		var shrines: HiddenShrines = get_parent().get_node_or_null("HiddenShrines")
		if shrines:
			shrines.enter(player, site)
	if used.has(key + ":found"):
		slab.prompt_text = "Go down into the hidden shrine"
		slab.on_interact = go_down
		slab.sprite().modulate = Color(0.85, 0.8, 0.7)
	else:
		slab.prompt_text = "Brush the moss off the old slab"
		slab.sprite().modulate = Color(0.62, 0.8, 0.5)
		slab.on_interact = func(_player: Player) -> void:
			used[key + ":found"] = true
			slab.sprite().modulate = Color(0.85, 0.8, 0.7)
			slab.prompt_text = "Go down into the hidden shrine"
			slab.on_interact = go_down
			RingBurst.spawn(get_parent(), slab.global_position + Vector2(0, -10), Color("a2d260"), 50.0)
			Audio.play("rumble", -6.0)
			Events.announcement.emit("A HIDDEN SHRINE", "Under the moss, a slab carved with the keepers' sun. Stairs lead down.")
			Events.codex_event.emit("shrines_found", 1)
			SaveGame.request_save()
	placed.append(slab)


## Whether a site stays off the map until it is found: a hidden shrine
## shows only once its slab has been brushed clean.
func is_hidden(site: Dictionary) -> bool:
	return site.get("kind", "") == "hidden_shrine" and not used.has(str(site.get("key", "")) + ":found")


## The way down to the Heart: a ring of red stones round a pulsing door
## in the ground. It opens at level 1200 and when every door check passes
## (HeartChamber.door_problem).
func _build_heart_chamber(cell: Vector2i, _key: String, _level: int, random: RandomNumberGenerator, placed: Array) -> void:
	_floor(placed, cell, 4, "shrine")
	for index in 8:
		var spot := cell + Vector2i(Vector2.from_angle(TAU * index / 8.0 + 0.2) * 4.2)
		var stone := Prop.create_decor(Prop.Decor.STANDING_STONE, _at(spot), 10.0)
		stone.sprite().modulate = Color(1.0, 0.55, 0.55)
		stone.add_light(0.5, 1.0, Color(1.0, 0.3, 0.3))
		placed.append(stone)
	for i in 4:
		_decor(placed, Prop.Decor.BONES, cell + Vector2i(random.randi_range(-3, 3), random.randi_range(2, 4)))
	var door := Prop.create(Prop.Art.PORTAL, _at(cell), 0.0, "Go down to the Heart", func(player: Player) -> void:
		var problem := HeartChamber.door_problem(player)
		if problem != "":
			Events.announcement.emit("THE WAY IS SHUT", problem)
			return
		_instances.enter_heart_chamber(player)
	)
	door.sprite().modulate = Color(1.0, 0.45, 0.45)
	door.add_light(1.2, 2.6, Color(1.0, 0.25, 0.3))
	placed.append(door)


## A standing stone ringed with candles. Praying there blesses the player
## for a while, once a day.
func _build_shrine(cell: Vector2i, key: String, _level: int, random: RandomNumberGenerator, placed: Array) -> void:
	match _layout:
		1:
			# A wayside shrine: the house to one side, lanterns and flowers.
			_floor(placed, cell, 1, "shrine")
			placed.append(Prop.create_structure("shrine", _at(cell + Vector2i(-3, -2))))
			_decor(placed, Prop.Decor.LANTERN, cell + Vector2i(2, -1), 5.0, true)
			_decor(placed, Prop.Decor.FLOWER_BED, cell + Vector2i(-1, 2), 6.0)
			_decor(placed, Prop.Decor.FLOWER_BED, cell + Vector2i(1, 2), 6.0)
			_decor(placed, Prop.Decor.BENCH, cell + Vector2i(3, 1), 8.0)
		2:
			# A grove shrine: the stone in a ring of standing stones.
			_floor(placed, cell, 1, "shrine")
			for index in 5:
				_decor(placed, Prop.Decor.STANDING_STONE, cell + Vector2i(Vector2.from_angle(TAU * index / 5.0 - PI / 2.0) * 3.4), 10.0)
			for index in 3:
				_decor(placed, Prop.Decor.CANDLES, cell + Vector2i(index - 1, 1), 0.0, index == 1)
			placed.append(Prop.create_structure("shrine", _at(cell + Vector2i(0, -5))))
		_:
			_floor(placed, cell, 2, "shrine")
			for index in 6:
				_decor(placed, Prop.Decor.CANDLES, cell + Vector2i(Vector2.from_angle(TAU * index / 6.0) * 2.2), 0.0, index % 2 == 0)
			# The shrine house behind the stone, its saint in the niche.
			placed.append(Prop.create_structure("shrine", _at(cell + Vector2i(0, -3))))
	var stone := Prop.create_decor(Prop.Decor.RUNE_STELE, _at(cell), 12.0, "Pray at the shrine")
	stone.add_light(0.7, 1.4)
	stone.on_interact = func(player: Player) -> void:
		var day: int = get_parent().get_node("DayNight").day
		var today := "%s:day%d" % [key, day]
		if used.has(today):
			Events.announcement.emit("", "The shrine is silent. Come back tomorrow.")
			return
		used[today] = true
		var blessings := [
			["Blessing of Might", {"physical_damage": {"percent": 0.12}}],
			["Blessing of Vigor", {"max_health": {"percent": 0.15}, "health_regen": {"flat": 1.0}}],
			["Blessing of Fortune", {"magic_find": {"flat": 0.2}, "gold_find": {"percent": 0.2}}],
			["Blessing of Haste", {"move_speed": {"percent": 0.1}, "attack_speed": {"percent": 0.08}}],
		]
		var blessing: Array = blessings[random.randi_range(0, blessings.size() - 1)]
		player.buffs.add("blessing", blessing[0], 300.0, blessing[1])
		Events.announcement.emit(blessing[0].to_upper(), "For five minutes")
		RingBurst.spawn(self, stone.global_position + Vector2(0, -20), Color(0.75, 0.55, 1.0), 90.0)
		SaveGame.request_save()
	placed.append(stone)


## A war camp: totems, cages, bone piles, a tent and fire, and a sealed
## chest guarded by a mini-boss.
func _build_lair(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	match _layout:
		1:
			# A stockade: a palisade arc to the north, spikes at the gap.
			for dx in range(-5, 6):
				_decor(placed, Prop.Decor.PALISADE, cell + Vector2i(dx, -5), 10.0)
			for dy in range(-4, 1):
				_decor(placed, Prop.Decor.PALISADE, cell + Vector2i(-5, dy), 10.0)
				_decor(placed, Prop.Decor.PALISADE, cell + Vector2i(5, dy), 10.0)
			_decor(placed, Prop.Decor.SPIKE_TRAP, cell + Vector2i(-1, 4))
			_decor(placed, Prop.Decor.SPIKE_TRAP, cell + Vector2i(1, 4))
			placed.append(_tent(cell + Vector2i(-3, -3), key, level + 1, "Raiders' tent"))
			_decor(placed, Prop.Decor.CAGE, cell + Vector2i(3, -3), 16.0)
		2:
			# A killing field: bones everywhere, cages in a ring.
			for index in 6:
				_decor(placed, Prop.Decor.CAGE, cell + Vector2i(Vector2.from_angle(TAU * index / 6.0) * 4.5), 16.0)
			for i in 5:
				_decor(placed, Prop.Decor.BONES, cell + Vector2i(random.randi_range(-4, 4), random.randi_range(-3, 4)))
			placed.append(_tent(cell + Vector2i(0, -4), key, level + 1, "Raiders' tent"))
		_:
			for index in 8:
				placed.append(Prop.create(Prop.Art.TOTEM, _at(cell + Vector2i(Vector2.from_angle(TAU * index / 8.0 + 0.4) * 5.0)), 6.0))
			placed.append(_tent(cell + Vector2i(-3, -2), key, level + 1, "Raiders' tent"))
			_decor(placed, Prop.Decor.CAGE, cell + Vector2i(3, -2), 16.0)
			_decor(placed, Prop.Decor.CAGE, cell + Vector2i(3, 2), 16.0)
	for i in 3:
		_decor(placed, Prop.Decor.BONES, cell + Vector2i(random.randi_range(-3, 3), random.randi_range(-1, 3)))
	_decor(placed, Prop.Decor.BANNER, cell + Vector2i(-1, -3), 4.0)
	_decor(placed, Prop.Decor.BANNER, cell + Vector2i(1, -3), 4.0)
	var fire := Prop.create(Prop.Art.CAMPFIRE, _at(cell + Vector2i(-2, 2)), 11.0)
	fire.add_light(1.0, 2.0)
	placed.append(fire)
	var chest := _chest(cell + Vector2i(0, -1), key, level, 2.0)
	placed.append(chest)
	if used.has(key + ":boss"):
		return
	var boss_id: String = LAIR_BOSSES.get(_world.generator.tile_type_at(cell), "husk")
	var boss := _spawner.spawn_at(_at(cell + Vector2i(0, 1)), level + 1, Enemy.Rank.MINIBOSS, boss_id)
	boss.lair_home = _at(cell)
	placed.append(boss)
	# The chest is sealed while its guardian lives.
	var open_prompt := chest.prompt_text
	var open_action := chest.on_interact
	chest.prompt_text = "Sealed while the guardian lives"
	chest.on_interact = Callable()
	boss.died.connect(func(_enemy: Enemy) -> void:
		used[key + ":boss"] = true
		if is_instance_valid(chest):
			chest.prompt_text = open_prompt
			chest.on_interact = open_action
	)


func _build_cave(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	var cave_seed := random.randi()
	var lair: bool = key != "roadside_cave" and random.randf() < 0.12 and not used.has(key + ":boss")
	var cache := key + ":chest"
	if used.has(key + ":boss") and not chests.has(cache):
		chests[cache] = []
	_decor(placed, Prop.Decor.RUBBLE, cell + Vector2i(-2, 1))
	_decor(placed, Prop.Decor.RUBBLE, cell + Vector2i(2, 1))
	_decor(placed, Prop.Decor.BONES, cell + Vector2i(1, 2))
	_decor(placed, Prop.Decor.LANTERN, cell + Vector2i(-2, 0), 5.0, true)
	var entrance := Prop.create(Prop.Art.CAVE, _at(cell), 0.0, "Enter the cave")
	entrance.on_interact = func(_by: Player) -> void:
		_instances.enter_cave(cave_seed, level, lair and not used.has(key + ":boss"), func() -> void:
			used[key + ":boss"] = true
			if is_instance_valid(entrance):
				_show_cave_cache(entrance)
			SaveGame.request_save()
		, cache)
	if chests.has(cache):
		_show_cave_cache(entrance)
	placed.append(entrance)


func _show_cave_cache(entrance: Prop) -> void:
	entrance.prompt_text = "Enter the cave · Main chest opened"
	if entrance.has_node("ClaimedChest"):
		return
	var marker := Sprite2D.new()
	marker.name = "ClaimedChest"
	marker.texture = ItemDB.icon(ItemDB.GOLD_ICON)
	marker.position = Vector2(17, -32)
	marker.scale = Vector2(0.45, 0.45)
	marker.modulate = Color("c4b38c")
	entrance.add_child(marker)


func _build_portal(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	if used.has(key):
		_decor(placed, Prop.Decor.RUBBLE, cell)
		return
	_decor(placed, Prop.Decor.STONE_SHARD, cell + Vector2i(-2, 0), 10.0, true)
	_decor(placed, Prop.Decor.STONE_SHARD, cell + Vector2i(2, 0), 10.0, true)
	_decor(placed, Prop.Decor.CANDLES, cell + Vector2i(-1, 2))
	_decor(placed, Prop.Decor.CANDLES, cell + Vector2i(1, 2))
	var arena_seed := random.randi()
	var portal := Prop.create(Prop.Art.PORTAL, _at(cell), 0.0, "Step into the void portal")
	portal.on_interact = func(_interactor: Player) -> void:
		_instances.enter_arena(arena_seed, level, func() -> void:
			used[key] = true
			SaveGame.request_save()
			# The portal burns out once its arena is beaten.
			if is_instance_valid(portal):
				portal.queue_free()
		)
	var tween := portal.create_tween().set_loops()
	tween.tween_property(portal.sprite(), "scale", Vector2(1.08, 1.08), 0.8)
	tween.tween_property(portal.sprite(), "scale", Vector2(0.95, 0.95), 0.8)
	placed.append(portal)


## A world boss's colosseum: a great drum of stone with a gate in its face
## (Colosseum). Through the gate is its arena, a closed place of its own
## (BossArena, Instances.enter_boss_arena), where it is fought alone. It
## comes back some days after it is beaten.
func _build_boss(cell: Vector2i, key: String, level: int, _random: RandomNumberGenerator, placed: Array) -> void:
	var boss_id := BossDB.for_site(_world.generator.tile_type_at(cell), level, hash(key))
	var data: Dictionary = BossDB.BOSSES[boss_id]
	var name := str(data["name"])
	# The paved way up to the gate, a brazier either side of it.
	_floor(placed, cell + Vector2i(0, 3), 2, "basalt")
	var building := Colosseum.create(_at(cell), "", Callable())
	placed.append(building)
	placed.append(building.gate)
	for side: int in [-1, 1]:
		_decor(placed, Prop.Decor.BRAZIER, cell + Vector2i(side * 3, 2), 10.0, true)
	var day: int = (get_parent().get_node("DayNight") as DayNight).day
	var beaten: int = int(boss_days.get(key, -999))
	placed.append(Prop.create_decor(Prop.Decor.SIGNPOST, _at(cell + Vector2i(4, 4)), 0.0, "%s's arena" % name))
	# The gate stays barred until world bosses (or the Keeper) open (Unlocks).
	var feature := "sword_keeper" if boss_id == "sword_keeper" else "world_bosses"
	if not Unlocks.is_open(_player, feature):
		building.gate.prompt_text = "The gate of %s's arena is barred (opens at level %d)" % [name, Unlocks.level_of(feature)]
		return
	if day - beaten < BossDB.RESPAWN_DAYS:
		building.gate.prompt_text = "The arena stands empty: %s returns in %d days" % [name, BossDB.RESPAWN_DAYS - (day - beaten)]
		# Treasure left behind waits before the gate.
		var left_key := "%s:%d" % [key, beaten]
		if chests.has(left_key) and not (chests[left_key] as Array).is_empty():
			placed.append(_chest(cell + Vector2i(0, 3), left_key, level, 3.0))
		return
	building.gate.prompt_text = "Enter %s's arena" % name
	building.gate.on_interact = func(_p: Player) -> void: _enter_boss_arena(key, boss_id, level, cell)


## Through the colosseum's gate: the fight, alone; its treasure in the
## middle of the sand when the master falls.
func _enter_boss_arena(key: String, boss_id: String, level: int, cell: Vector2i) -> void:
	var data: Dictionary = BossDB.BOSSES[boss_id]
	_instances.enter_boss_arena(boss_id, level + 3, func(arena: BossArena) -> void:
		var now: int = (get_parent().get_node("DayNight") as DayNight).day
		boss_days[key] = now
		var chest := _chest(cell, "%s:%d" % [key, now], level, 3.0, BossDB.drops(boss_id, level + 3, _player))
		chest.position = arena.room.cell_position(Vector2i(0, -2))
		arena.room.add_prop(chest)
		LightPillar.spawn(arena.room, chest.position, data["color"])
		Events.announcement.emit("%s HAS FALLEN" % str(data["name"]).to_upper(), "Its treasure lies on the sand")
		Events.boss_defeated.emit(boss_id)
		SaveGame.request_save()
	)


func _waystones() -> Waystones:
	return get_parent().get_node("Waystones")


## An abandoned camp: a cold fire, a torn tent, crates, and a note.
func _build_camp(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	# What ivy may climb once the camp is left: [thing, width, height].
	var climbable: Array = []
	match _layout:
		1:
			# Two tents facing over the fire, a cart left behind.
			var tent := _tent(cell + Vector2i(-3, -1), key, level, "Abandoned tent")
			placed.append(tent)
			climbable.append([tent, 58.0, 48.0])
			climbable.append([_decor(placed, Prop.Decor.TENT, cell + Vector2i(4, -1), 22.0), 58.0, 48.0])
			climbable.append([_decor(placed, Prop.Decor.CART, cell + Vector2i(-4, 2), 14.0), 40.0, 22.0])
		2:
			# A lean-to by a cart, hay and firewood stacked.
			var tent := _tent(cell + Vector2i(-1, -2), key, level, "Abandoned tent")
			placed.append(tent)
			climbable.append([tent, 58.0, 48.0])
			climbable.append([_decor(placed, Prop.Decor.CART, cell + Vector2i(-4, -1), 14.0), 40.0, 22.0])
			climbable.append([_decor(placed, Prop.Decor.HAY_BALE, cell + Vector2i(-4, 1), 10.0), 30.0, 18.0])
			_decor(placed, Prop.Decor.FIREWOOD, cell + Vector2i(3, 2), 6.0)
		_:
			var tent := _tent(cell + Vector2i(-2, -1), key, level, "Abandoned tent")
			placed.append(tent)
			climbable.append([tent, 58.0, 48.0])
	var fire := Prop.create(Prop.Art.CAMPFIRE, _at(cell + Vector2i(1, 1)), 11.0)
	fire.sprite().modulate = Color(0.55, 0.5, 0.5)
	placed.append(fire)
	climbable.append([_decor(placed, Prop.Decor.CRATE, cell + Vector2i(2, -1), 10.0), 34.0, 28.0])
	climbable.append([_decor(placed, Prop.Decor.BARREL, cell + Vector2i(3, 0), 10.0), 30.0, 28.0])
	climbable.append([fire, 36.0, 10.0])
	_decor(placed, Prop.Decor.BONES, cell + Vector2i(-1, 2))
	var note: String = NOTES[random.randi_range(0, NOTES.size() - 1)]
	placed.append(Prop.create_decor(Prop.Decor.SIGNPOST, _at(cell + Vector2i(0, 2)), 0.0, "Read the note", func(_p: Player) -> void:
		Events.announcement.emit("A NOTE", note)
		Events.codex_event.emit("notes", 1)
	))
	var contents: Array = roll_chest(level, 1.2)
	if random.randf() < 0.3:
		contents.append(Item.create("treasure_map").to_dict())
	placed.append(_chest(cell + Vector2i(2, 1), key, level, 1.2, contents))
	# Once its chest has been emptied, nobody comes back: in a few days the
	# green starts taking the camp, and in a few more it is half buried.
	var memory: WorldMemory = get_parent().get_node_or_null("WorldMemory")
	var days: DayNight = get_parent().get_node_or_null("DayNight")
	if used.has(key) and memory and days:
		var since := memory.days_abandoned(key, days.day)
		if since >= 2:
			var stage := 2 if since >= 5 else 1
			fire.sprite().modulate = Color(0.45, 0.5, 0.42)
			# Weeds and saplings only on dry ground nothing of the camp stands on.
			var held := {}
			for node: Variant in placed:
				if node is Prop and (node as Prop).z_index >= 0:
					held[Vector2i(((node as Node2D).position / TerrainTiles.TILE_SIZE).floor())] = true
			var free_ground := func(at: Vector2) -> bool:
				var c := Vector2i((at / TerrainTiles.TILE_SIZE).floor())
				return not held.has(c) and _world.generator.is_dry_land(c)
			Overgrowth.cover(placed, _at(cell), climbable, stage, random, free_ground)


## A waystone in the wilds.
func _build_waystone(cell: Vector2i, key: String, _level: int, _random: RandomNumberGenerator, placed: Array) -> void:
	_floor(placed, cell, 1)
	var biome: String = TerrainTiles.Type.keys()[_world.generator.tile_type_at(cell + Vector2i(2, 2))].capitalize()
	placed.append(_waystones().make_stone(key, "Waystone (%s, %d, %d)" % [biome, cell.x, cell.y], cell))
	match _layout:
		1:
			# On a dais, four standing stones at its corners.
			_floor(placed, cell, 2)
			for corner: Vector2i in [Vector2i(-2, -2), Vector2i(2, -2), Vector2i(-2, 2), Vector2i(2, 2)]:
				_decor(placed, Prop.Decor.STANDING_STONE, cell + corner, 10.0)
		2:
			# A travellers' rest: braziers and a bench.
			_decor(placed, Prop.Decor.BRAZIER, cell + Vector2i(-2, 0), 8.0, true)
			_decor(placed, Prop.Decor.BRAZIER, cell + Vector2i(2, 0), 8.0, true)
			_decor(placed, Prop.Decor.BENCH, cell + Vector2i(0, 2), 8.0)
		_:
			_decor(placed, Prop.Decor.CANDLES, cell + Vector2i(-1, 1))
			_decor(placed, Prop.Decor.CANDLES, cell + Vector2i(1, 1))


## An ancient obelisk: touching it shows the land for miles around.
func _build_obelisk(cell: Vector2i, key: String, _level: int, _random: RandomNumberGenerator, placed: Array) -> void:
	_floor(placed, cell, 2)
	var read := used.has(key)
	var obelisk := Prop.create_decor(Prop.Decor.OBELISK, _at(cell), 12.0, "The obelisk is silent" if read else "Lay a hand on the obelisk")
	# Grey granite, drawn at its own size; a read one has gone dull.
	obelisk.sprite().modulate = Color.WHITE if not read else Color(0.72, 0.72, 0.76)
	if not read:
		obelisk.add_light(0.7, 1.4, Color(0.9, 0.92, 1.0))
		obelisk.on_interact = func(player: Player) -> void:
			if used.has(key):
				return
			used[key] = true
			(get_parent().get_node("Exploration") as Exploration).reveal(cell, OBELISK_SIGHT)
			player.leveling.add_xp(30 * level_xp(_level), "explore")
			LightPillar.spawn(get_parent(), _at(cell), Color(0.85, 0.75, 1.0))
			Events.announcement.emit("THE LAND IS REVEALED", "Your map shows the country around the obelisk")
			Events.codex_event.emit("obelisks", 1)
			obelisk.prompt_text = "The obelisk is silent"
			obelisk.on_interact = Callable()
			SaveGame.request_save()
	placed.append(obelisk)
	for index in 4:
		_decor(placed, Prop.Decor.RUBBLE, cell + Vector2i(Vector2.from_angle(TAU * index / 4.0 + 0.7) * 3.0))


static func level_xp(level: int) -> int:
	return maxi(level, 1)


## A wandering merchant's camp: rarer wares than any village stall.
func _build_merchant(cell: Vector2i, _key: String, _level: int, _random: RandomNumberGenerator, placed: Array) -> void:
	match _layout:
		1:
			placed.append(Prop.create_structure("pavilion", _at(cell + Vector2i(3, -2))))
			placed.append(Prop.create_structure("stall", _at(cell + Vector2i(-3, -1))))
			_decor(placed, Prop.Decor.CART, cell + Vector2i(-4, 2), 14.0)
			_decor(placed, Prop.Decor.BARREL, cell + Vector2i(-2, 2), 10.0)
		2:
			# A little fair: two stalls before the big top.
			placed.append(Prop.create_structure("pavilion", _at(cell + Vector2i(0, -4))))
			placed.append(Prop.create_structure("stall", _at(cell + Vector2i(-4, 0))))
			placed.append(Prop.create_structure("stall", _at(cell + Vector2i(4, 0))))
			_decor(placed, Prop.Decor.BANNER, cell + Vector2i(-2, -1), 4.0)
			_decor(placed, Prop.Decor.BANNER, cell + Vector2i(2, -1), 4.0)
		_:
			placed.append(Prop.create_structure("stall", _at(cell + Vector2i(2, -1))))
			placed.append(Prop.create_structure("pavilion", _at(cell + Vector2i(-3, -2))))
	_decor(placed, Prop.Decor.LANTERN, cell + Vector2i(2, 1), 5.0, true)
	var fire := Prop.create(Prop.Art.CAMPFIRE, _at(cell + Vector2i(-1, 2)), 11.0)
	fire.add_light(1.0, 2.0)
	placed.append(fire)
	var npc := Npc.create("merchant", _at(cell, Vector2(0, 16)))
	npc.wandering = true
	placed.append(npc)


## A wreck on an island shore: broken planks, spilled cargo, and a sea chest.
func _build_shipwreck(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	for i in 6:
		_decor(placed, [Prop.Decor.CRATE, Prop.Decor.BARREL, Prop.Decor.RUBBLE][random.randi_range(0, 2)], cell + Vector2i(random.randi_range(-4, 4), random.randi_range(-3, 3)), 0.0)
	_decor(placed, Prop.Decor.BANNER, cell + Vector2i(-2, -2), 4.0)
	_decor(placed, Prop.Decor.BONES, cell + Vector2i(1, 2))
	var contents: Array = roll_chest(level + 5, 2.5)
	contents.append(Item.create("treasure_map").to_dict())
	if random.randf() < 0.25:
		contents.append(LootGenerator.make_unique(level + 5).to_dict())
	placed.append(_chest(cell, key, level + 5, 2.5, contents))
	if not used.has(key + ":guard"):
		var guard := _spawner.spawn_at(_at(cell + Vector2i(2, 0)), level + 5, Enemy.Rank.CHAMPION, "bog_lurker" if random.randf() < 0.5 else "crimson_fiend")
		guard.lair_home = _at(cell)
		placed.append(guard)
		guard.died.connect(func(_e: Enemy) -> void: used[key + ":guard"] = true)


## A crypt's entrance: steps down into a dungeon of locked rooms.
func _build_dungeon(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	var dungeon_seed := random.randi()
	var boss_id := BossDB.for_site(_world.generator.tile_type_at(cell), level, dungeon_seed)
	_floor(placed, cell, 3, "basalt")
	_decor(placed, Prop.Decor.CARVED_PILLAR, cell + Vector2i(-3, -1), 10.0)
	_decor(placed, Prop.Decor.CARVED_PILLAR, cell + Vector2i(4, -1), 10.0)
	_decor(placed, Prop.Decor.STATUE, cell + Vector2i(-4, 1), 12.0)
	_decor(placed, Prop.Decor.STATUE, cell + Vector2i(5, 1), 12.0)
	_decor(placed, Prop.Decor.BRAZIER, cell + Vector2i(-1, 2), 8.0, true)
	_decor(placed, Prop.Decor.BRAZIER, cell + Vector2i(1, 2), 8.0, true)
	var cleared := used.has(key + ":cleared")
	var entrance := Prop.create_structure("crypt", _at(cell), true, "Descend into the crypt" + ("  (cleared)" if cleared else ""), func(_interactor: Player) -> void:
		_instances.enter_dungeon(dungeon_seed, level + 1, boss_id, func() -> void:
			used[key + ":cleared"] = true
			SaveGame.request_save()
		)
	)
	placed.append(entrance)


## A ruined watchtower: the stump of a round tower on old paving, fallen
## blocks, a lookout's brazier, and archers holding it until its chest is
## taken.
func _build_watchtower(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	_floor(placed, cell + Vector2i(0, 1), 2)
	placed.append(Prop.create_structure("watchtower", _at(cell)))
	for i in 4:
		_decor(placed, Prop.Decor.RUBBLE, cell + Vector2i(random.randi_range(-3, 3), random.randi_range(1, 3)), 0.0, false, Vector2(random.randf_range(-8.0, 8.0), 0))
	match _layout:
		1:
			# Still held: a palisade round its foot, spikes at the gate.
			for dx in range(-4, 5):
				if absi(dx) > 1:
					_decor(placed, Prop.Decor.PALISADE, cell + Vector2i(dx, 4), 10.0)
			for dy in range(0, 4):
				_decor(placed, Prop.Decor.PALISADE, cell + Vector2i(-4, dy), 10.0)
				_decor(placed, Prop.Decor.PALISADE, cell + Vector2i(4, dy), 10.0)
			_decor(placed, Prop.Decor.SPIKE_TRAP, cell + Vector2i(0, 5))
			_decor(placed, Prop.Decor.BRAZIER, cell + Vector2i(2, 2), 8.0, true)
		2:
			# Long fallen: more rubble, a broken ballista, no fire.
			for i in 4:
				_decor(placed, Prop.Decor.RUBBLE, cell + Vector2i(random.randi_range(-3, 3), random.randi_range(-1, 3)))
			_decor(placed, Prop.Decor.BALLISTA, cell + Vector2i(-3, 2), 12.0)
		_:
			_decor(placed, Prop.Decor.BRAZIER, cell + Vector2i(2, 2), 8.0, true)
			_decor(placed, Prop.Decor.BANNER, cell + Vector2i(-2, 1), 4.0)
			_decor(placed, Prop.Decor.CRATE, cell + Vector2i(-2, 3), 10.0)
	placed.append(_chest(cell + Vector2i(1, 3), key, level, 1.3))
	if used.has(key):
		return
	for spot: Vector2i in [Vector2i(-3, 2), Vector2i(3, 1)]:
		placed.append(_spawner.spawn_at(_at(cell + spot), level, Enemy.Rank.NORMAL, "bone_archer"))


## An old graveyard: rows of headstones inside a broken fence, candles on
## a few graves, and a crypt chest the dead still guard.
func _build_graveyard(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	for dx in range(-4, 5):
		for dy: int in [-4, 4]:
			if absi(dx) > 1 or dy == -4:
				if random.randf() < 0.8:
					_decor(placed, Prop.Decor.FENCE, cell + Vector2i(dx, dy), 8.0)
	for dy in range(-3, 4):
		for dx: int in [-4, 4]:
			if random.randf() < 0.8:
				_decor(placed, Prop.Decor.FENCE, cell + Vector2i(dx, dy), 8.0)
	# The tomb of whoever was laid here first, behind the north fence.
	placed.append(Prop.create_structure("mausoleum", _at(cell + Vector2i(0, -6))))
	var rite := GraveyardRite.new()
	rite.structures = self
	rite.cell = cell
	rite.key = key
	rite.level = level
	var plots: Array[Vector2i] = []
	match _layout:
		1:
			# Graves round a statue of the first-buried, in a ring.
			_decor(placed, Prop.Decor.STATUE, cell + Vector2i(-2, -1), 12.0)
			for index in 10:
				plots.append(Vector2i(Vector2.from_angle(TAU * index / 10.0) * 3.0) + Vector2i(0, -1))
		2:
			# Two long rows either side of a path up to the tomb.
			for dy in range(-3, 2, 2):
				plots.append(Vector2i(-3, dy))
				plots.append(Vector2i(-2, dy))
				plots.append(Vector2i(2, dy))
				plots.append(Vector2i(3, dy))
		_:
			for row in 3:
				for column in 4:
					plots.append(Vector2i(-3 + column * 2, -3 + row * 2))
	for plot: Vector2i in plots:
		if true:
			if random.randf() < 0.85:
				var grave := cell + plot
				if grave == cell + Vector2i(1, -1):
					continue
				_decor(placed, Prop.Decor.GRAVESTONE, grave, 8.0, false, Vector2(random.randf_range(-4.0, 4.0), 0))
				rite.graves.append(_at(grave))
				if random.randf() < 0.25:
					_decor(placed, Prop.Decor.CANDLES, grave + Vector2i(0, 1), 0.0, true)
	_floor(placed, cell + Vector2i(0, 2), 1)
	_decor(placed, Prop.Decor.BONES, cell + Vector2i(-1, 2))
	var contents: Array = roll_chest(level, 1.5)
	contents.append(Item.create("bone", random.randi_range(2, 5)).to_dict())
	placed.append(_chest(cell + Vector2i(0, 2), key, level, 1.5, contents))
	# The Corpse of Roots' hoard, if it has not been emptied yet.
	if boss_days.has(key):
		var hoard_key := "%s:%d" % [key, int(boss_days[key])]
		if chests.has(hoard_key) and not (chests[hoard_key] as Array).is_empty():
			placed.append(_chest(cell + Vector2i(0, 1), hoard_key, level, 3.0))
	placed.append(rite)


## Standing stones: a ring of carved menhirs round a capstone. Laying a
## hand on it blesses the traveller for a while.
func _build_henge(cell: Vector2i, _key: String, _level: int, random: RandomNumberGenerator, placed: Array) -> void:
	_floor(placed, cell, 1)
	for index in 8:
		var spot := cell + Vector2i((Vector2.from_angle(TAU * index / 8.0 + 0.2) * Vector2(4.2, 3.6)).round())
		if random.randf() < 0.85:
			_decor(placed, Prop.Decor.MENHIR, spot, 10.0)
		else:
			_decor(placed, Prop.Decor.RUBBLE, spot)
	var stone := Prop.create_decor(Prop.Decor.STANDING_STONE, _at(cell), 12.0, "Lay a hand on the old stone", func(player: Player) -> void:
		player.buffs.add("henge", "Blessing of the Stones", 300.0, {"physical_damage": {"percent": 0.08}, "magic_power": {"percent": 0.08}, "health_regen": {"flat": 1.0}}, null, "blessing")
		Events.announcement.emit("BLESSING OF THE STONES", "Stronger blows and spells, and wounds that close, for five minutes.")
		Audio.play("level_up", -8.0, 0.0)
	)
	stone.add_light(0.5, 1.2, Waystones.GLOW)
	placed.append(stone)


## Where a statue of the god fell: its face sunk to the jaw in the earth,
## its hand open beside it, a column toppled, stones of its plinth about.
## The setting on its brow is empty.
const COLOSSUS_WORDS := [
	"A face of the god, as tall as a house, sunk to the jaw in the earth. Its eyes are closed, as if it only sleeps.",
	"The setting on its brow is empty. A red stone was there once; a thin red line still runs from it, like a tear.",
	"Lichen fills the cracks. Something under the ground beats, slow, and the stone hums with it.",
]


func _build_colossus(cell: Vector2i, key: String, _level: int, random: RandomNumberGenerator, placed: Array) -> void:
	_floor(placed, cell, 3, "ruin")
	# (In an array: a lambda keeps its own copy of a plain number.)
	var words := [0]
	var face := Prop.create_ruin(Prop.Ruin.COLOSSUS_FACE, _at(cell + Vector2i(-1, 0)), 34.0, "Look upon the fallen face")
	face.on_interact = func(_interactor: Player) -> void:
		Events.announcement.emit("THE FALLEN COLOSSUS", COLOSSUS_WORDS[words[0] % COLOSSUS_WORDS.size()])
		words[0] += 1
		if not used.has(key):
			used[key] = true
			Events.codex_event.emit("colossus_seen", 1)
	placed.append(face)
	placed.append(Prop.create_ruin(Prop.Ruin.COLOSSUS_HAND, _at(cell + Vector2i(3, 2)), 26.0))
	placed.append(Prop.create_ruin(Prop.Ruin.COLUMN_DRUM, _at(cell + Vector2i(-4, 3)), 14.0))
	placed.append(Prop.create_ruin(Prop.Ruin.FALLEN_STONES, _at(cell + Vector2i(1, -3)), 10.0))
	for k in random.randi_range(3, 5):
		var spot := cell + Vector2i(random.randi_range(-5, 5), random.randi_range(-3, 4))
		if spot.distance_to(cell) > 2.5:
			_decor(placed, Prop.Decor.RUBBLE if random.randf() < 0.6 else Prop.Decor.STONE_SHARD, spot, 0.0, false, Vector2(random.randf_range(-8, 8), random.randf_range(-6, 6)))


## A road of the old god's city, its arches fallen: one still standing on
## one side, the stumps of another, the stones of a third in a heap; what a
## traveller left in the shelter of the arch.
func _build_arches(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	for dx in range(-6, 7):
		for dy in range(-1, 2):
			if random.randf() < 0.78:
				_decor(placed, Prop.Decor.FLOOR, cell + Vector2i(dx, dy))
	placed.append(Prop.create_ruin(Prop.Ruin.BROKEN_ARCH, _at(cell + Vector2i(0, 0)), 0.0))
	# The piers are solid; the way under the arch is open.
	for side: int in [-1, 1]:
		var pier := StaticBody2D.new()
		pier.position = _at(cell, Vector2(side * 34.0, -2.0))
		var shape := CollisionShape2D.new()
		var circle := CircleShape2D.new()
		circle.radius = 11.0
		shape.shape = circle
		pier.add_child(shape)
		placed.append(pier)
	placed.append(Prop.create_ruin(Prop.Ruin.ARCH_STUMPS, _at(cell + Vector2i(5, 0)), 12.0))
	placed.append(Prop.create_ruin(Prop.Ruin.FALLEN_STONES, _at(cell + Vector2i(-5, 1)), 10.0))
	if random.randf() < 0.6:
		placed.append(Prop.create_ruin(Prop.Ruin.COLUMN_DRUM, _at(cell + Vector2i(2, 3)), 14.0))
	placed.append(_chest(cell + Vector2i(1, 1), key, level, 0.8))
	for k in random.randi_range(2, 4):
		_decor(placed, Prop.Decor.RUBBLE, cell + Vector2i(random.randi_range(-6, 6), random.randi_range(-2, 3)), 0.0, false, Vector2(random.randf_range(-8, 8), random.randf_range(-6, 6)))


## An abandoned farmstead: a cottage, plots gone to weeds, a scarecrow, a
## well and a tipped cart, with seed and food left in the store.
func _build_farmstead(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	var house := Prop.create_building(Prop.People.HUMAN, 7, _at(cell + Vector2i(-2, -2)), 30.0, "Enter the farmhouse", func(_p: Player) -> void:
		_instances.enter_dwelling("cottage", "Farmhouse", level, hash(key), used.has(key + ":inside"), func() -> void: used[key + ":inside"] = true, "farmer")
	)
	HouseStyles.dress(house, _world.generator.tile_type_at(cell))
	placed.append(house)
	var rows := 2 if _layout == 0 else 3
	for row in rows:
		for column in (3 if _layout != 2 else 5):
			_decor(placed, Prop.Decor.SOIL, cell + Vector2i(1 + column, row))
	placed.append(Prop.create_structure("barn", _at(cell + (Vector2i(4, -5) if _layout != 1 else Vector2i(6, 1)))))
	if _layout == 2:
		# A paddock of hay beside the field.
		for k in 3:
			_decor(placed, Prop.Decor.HAY_BALE, cell + Vector2i(-4, -1 + k), 10.0)
	_decor(placed, Prop.Decor.SCARECROW, cell + Vector2i(2, 2), 6.0)
	_decor(placed, Prop.Decor.WELL, cell + Vector2i(-3, 2), 14.0)
	_decor(placed, Prop.Decor.CART, cell + Vector2i(0, 3), 14.0)
	_decor(placed, Prop.Decor.BARREL, cell + Vector2i(-1, 0), 10.0)
	for dx in range(0, 5):
		if random.randf() < 0.7:
			_decor(placed, Prop.Decor.FENCE, cell + Vector2i(dx, -2), 8.0)
	var seeds: Array[String] = ["wheat_seeds", "carrot_seeds", "potato_seeds", "pumpkin_seeds"]
	var contents: Array = roll_chest(level, 0.8)
	for i in 2:
		contents.append(Item.create(seeds[random.randi_range(0, seeds.size() - 1)], random.randi_range(2, 5)).to_dict())
	contents.append(Item.create("bread", random.randi_range(1, 3)).to_dict())
	placed.append(_chest(cell + Vector2i(-2, 0), key, level, 0.8, contents))


## A ruined library: broken walls round shelves of rotten books, a reading
## table lit by candles, and one book still worth reading.
## A master's shrine: a quiet paved square with braziers and banners where
## a master of one legendary combat style waits to teach it.
func _build_dojo(cell: Vector2i, key: String, _level: int, _random: RandomNumberGenerator, placed: Array) -> void:
	_floor(placed, cell, 3, "shrine")
	var legendary: Array = CombatStyles.STYLES.keys().filter(func(id: String) -> bool: return id != "fist")
	var style: String = legendary[absi(hash(key)) % legendary.size()]
	var info: Dictionary = CombatStyles.STYLES[style]
	for dx: int in [-3, 3]:
		_decor(placed, Prop.Decor.BRAZIER, cell + Vector2i(dx, -2), 8.0, true)
		_decor(placed, Prop.Decor.BANNER, cell + Vector2i(dx, 1), 6.0)
	_decor(placed, Prop.Decor.STATUE, cell + Vector2i(0, -3), 12.0)
	_decor(placed, Prop.Decor.RUG, cell + Vector2i(0, 1))
	var master := Npc.create("master", _at(cell + Vector2i(0, -1)))
	master.offer = {"style": style}
	master.title_text = info["teacher"]
	master.prompt_text = "Speak with %s" % info["teacher"]
	master.tint = (info["color"] as Color).lightened(0.2)
	placed.append(master)


func _build_library(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	_floor(placed, cell, 3, "temple")
	var wall_cells: Array = []
	for dx in range(-4, 5):
		if random.randf() < 0.75:
			wall_cells.append(cell + Vector2i(dx, -4))
	for dy in range(-3, 3):
		for dx: int in [-4, 4]:
			if random.randf() < 0.6:
				wall_cells.append(cell + Vector2i(dx, dy))
	for piece in StoneWall.build(wall_cells, func(c: Vector2i) -> Vector2: return _at(c)):
		placed.append(piece)
	for dx: int in [-3, -1, 1, 3]:
		_decor(placed, Prop.Decor.SHELF, cell + Vector2i(dx, -3), 12.0)
	_decor(placed, Prop.Decor.CHAIR, cell + Vector2i(-1, 1))
	_decor(placed, Prop.Decor.CANDLES, cell + Vector2i(1, 1), 0.0, true)
	_decor(placed, Prop.Decor.RUBBLE, cell + Vector2i(3, 2))
	var read_key := key + ":read"
	var table := Prop.create_decor(Prop.Decor.TABLE, _at(cell), 14.0, "The book is read" if used.has(read_key) else "Read the old book")
	table.on_interact = func(player: Player) -> void:
		if used.has(read_key):
			return
		used[read_key] = true
		var gained := maxi(40, roundi(player.leveling.xp_to_next() * 0.2))
		player.leveling.add_xp(gained, "library")
		table.prompt_text = "The book is read"
		Events.announcement.emit("AN OLD BOOK", "You read until the candles gutter. +%d experience." % gained)
		Events.codex_event.emit("notes", 1)
		SaveGame.request_save()
	placed.append(table)
	placed.append(_chest(cell + Vector2i(2, -1), key, level, 1.2))


## A tent that can be entered: inside are a bedroll, candles, a crate and
## a chest worth opening once.
## An old battlefield: bones and broken arms in the grass, a war banner
## still standing, spikes and a wrecked ballista, the dead that will not
## lie still, and a war chest under the banner.
func _build_battlefield(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	for i in 9:
		_decor(placed, Prop.Decor.BONES, cell + Vector2i(random.randi_range(-5, 5), random.randi_range(-4, 4)))
	for i in 3:
		_decor(placed, Prop.Decor.SPIKE_TRAP, cell + Vector2i(random.randi_range(-5, 5), random.randi_range(-4, 4)))
	_decor(placed, Prop.Decor.BALLISTA, cell + Vector2i(-4, -2), 12.0)
	_decor(placed, Prop.Decor.WEAPON_RACK, cell + Vector2i(3, -3), 10.0)
	_decor(placed, Prop.Decor.BANNER, cell + Vector2i(0, -2), 4.0)
	_decor(placed, Prop.Decor.RUBBLE, cell + Vector2i(4, 2))
	var contents: Array = roll_chest(level, 1.6)
	placed.append(_chest(cell + Vector2i(0, -1), key, level, 1.6, contents))
	if used.has(key):
		return
	for spot: Vector2i in [Vector2i(-3, 2), Vector2i(3, 1), Vector2i(0, 3)]:
		placed.append(_spawner.spawn_at(_at(cell + spot), level, Enemy.Rank.NORMAL, ["bone_archer", "husk"][absi(spot.x) % 2]))


## A hunter's lodge: a hide tent by a fire, pelts drying, a trophy stand,
## firewood and a chest of what the hunt brought in.
func _build_hunters_lodge(cell: Vector2i, key: String, level: int, _random: RandomNumberGenerator, placed: Array) -> void:
	placed.append(_tent(cell + Vector2i(-2, -2), key, level, "Hunter's lodge"))
	var fire := Prop.create(Prop.Art.CAMPFIRE, _at(cell + Vector2i(1, 1)), 11.0)
	fire.add_light(1.0, 2.0)
	placed.append(fire)
	_decor(placed, Prop.Decor.PELT_RUG, cell + Vector2i(-1, 2))
	_decor(placed, Prop.Decor.TROPHY_STAND, cell + Vector2i(3, -1), 10.0)
	_decor(placed, Prop.Decor.FIREWOOD, cell + Vector2i(3, 2), 6.0)
	_decor(placed, Prop.Decor.TOOL_RACK, cell + Vector2i(-4, 0), 10.0)
	_decor(placed, Prop.Decor.BARREL, cell + Vector2i(2, -2), 10.0)
	placed.append(_chest(cell + Vector2i(0, -1), key, level, 1.1))


## A witch's hut: a patched tent, a cauldron that bubbles day and night,
## herbs drying and jars on a shelf. Once a day the brew may be tasted.
func _build_witch_hut(cell: Vector2i, key: String, level: int, _random: RandomNumberGenerator, placed: Array) -> void:
	placed.append(_tent(cell + Vector2i(-2, -3), key, level + 1, "Witch's hut"))
	_decor(placed, Prop.Decor.HERB_RACK, cell + Vector2i(2, -3), 10.0)
	_decor(placed, Prop.Decor.JAR_SHELF, cell + Vector2i(3, -1), 10.0)
	_decor(placed, Prop.Decor.RUNE_STELE, cell + Vector2i(-4, 1), 10.0)
	for index in 4:
		_decor(placed, Prop.Decor.CANDLES, cell + Vector2i(Vector2.from_angle(TAU * index / 4.0 + 0.4) * 2.0), 0.0, index == 0)
	var cauldron := Prop.create_decor(Prop.Decor.CAULDRON, _at(cell), 12.0, "Taste the brew")
	cauldron.add_light(0.8, 1.6, Color(0.6, 1.0, 0.6))
	cauldron.on_interact = func(player: Player) -> void:
		var day: int = get_parent().get_node("DayNight").day
		var today := "%s:brew%d" % [key, day]
		if used.has(today):
			Events.announcement.emit("", "The cauldron is empty. Come back tomorrow.")
			return
		used[today] = true
		var brews := [
			["Witch's Fire", {"fire_damage": {"percent": 0.15}}],
			["Witch's Sight", {"magic_find": {"flat": 0.25}}],
			["Witch's Skin", {"armor": {"percent": 0.15}}],
			["Witch's Vigour", {"max_mana": {"percent": 0.2}, "mana_regen": {"flat": 1.0}}],
		]
		var brew: Array = brews[randi() % brews.size()]
		player.buffs.add("witch_brew", brew[0], 420.0, brew[1])
		Events.announcement.emit(str(brew[0]).to_upper(), "For seven minutes")
		SaveGame.request_save()
	placed.append(cauldron)
	placed.append(_chest(cell + Vector2i(1, 2), key, level, 1.3))


## An old mine: a shaft into the hill, a cart off its rails, picks on a
## rack, a lantern still hanging; inside, the dark goes a long way down.
func _build_old_mine(cell: Vector2i, key: String, level: int, random: RandomNumberGenerator, placed: Array) -> void:
	var mine_seed := random.randi()
	placed.append(Prop.create(Prop.Art.CAVE, _at(cell), 0.0, "Go down the old mine", func(_interactor: Player) -> void:
		_instances.enter_cave(mine_seed, level + 1, false, func() -> void: pass)
	))
	_decor(placed, Prop.Decor.CART, cell + Vector2i(3, 2), 14.0)
	_decor(placed, Prop.Decor.TOOL_RACK, cell + Vector2i(-3, 1), 10.0)
	_decor(placed, Prop.Decor.LANTERN, cell + Vector2i(-2, 0), 5.0, true)
	for i in 4:
		_decor(placed, Prop.Decor.RUBBLE, cell + Vector2i(random.randi_range(-4, 4), random.randi_range(1, 3)))
	var contents: Array = roll_chest(level, 1.0)
	for ore: String in ["iron_ore", "copper_ore", "coal"]:
		if ItemDB.ITEMS.has(ore) and random.randf() < 0.6:
			contents.append(Item.create(ore, random.randi_range(2, 5)).to_dict())
	placed.append(_chest(cell + Vector2i(2, -1), key, level, 1.0, contents))


## The land's own landmarks, one for each kind of country, each with a
## blessing given once to whoever finds it first:
##   frozen sentinel (snow), sun dial (sand, salt), drowned bell (mud, bog,
##   tar), ember forge (ash, cinder), witch ring (gloomwood, thorn, crimson,
##   spores), void spire (voidscar), barrow of the old king (elsewhere).
func _build_landmark(cell: Vector2i, key: String, level: int, _random: RandomNumberGenerator, placed: Array) -> void:
	var tile := _world.generator.tile_type_at(cell)
	var kind := "barrow"
	if tile in [T.SNOW, T.FROSTPINE, T.PEAK]:
		kind = "sentinel"
	elif tile in [T.SAND, T.SALT]:
		kind = "sundial"
	elif tile in [T.MUD, T.BOG, T.TAR]:
		kind = "bell"
	elif tile in [T.ASH, T.CINDER]:
		kind = "forge"
	elif tile in [T.DARK_GRASS, T.THORN, T.CRIMSON, T.FUNGAL]:
		kind = "ring"
	elif tile == T.VOIDSCAR:
		kind = "spire"
	var D := Prop.Decor
	var centre: Prop
	match kind:
		"sentinel":
			centre = Prop.create_decor(D.STATUE, _at(cell), 14.0)
			centre.sprite().modulate = Color(0.75, 0.9, 1.1)
			for index in 6:
				_decor(placed, D.STONE_SHARD, cell + Vector2i(Vector2.from_angle(TAU * index / 6.0) * 3.0), 8.0)
		"sundial":
			_floor(placed, cell, 3, "temple")
			centre = Prop.create_decor(D.CARVED_PILLAR, _at(cell), 12.0)
			for index in 8:
				_decor(placed, D.STONE_PEDESTAL, cell + Vector2i(Vector2.from_angle(TAU * index / 8.0) * 3.6), 8.0)
		"bell":
			centre = Prop.create_decor(D.CHIME_STONE, _at(cell), 12.0)
			for index in 4:
				_decor(placed, D.CANDLES, cell + Vector2i(Vector2.from_angle(TAU * index / 4.0) * 2.0), 0.0, index == 0)
			_decor(placed, D.BONES, cell + Vector2i(2, 2))
		"forge":
			centre = Prop.create_decor(D.FURNACE, _at(cell), 14.0)
			_decor(placed, D.ANVIL, cell + Vector2i(2, 1), 10.0)
			_decor(placed, D.BRAZIER, cell + Vector2i(-3, 0), 8.0, true)
			_decor(placed, D.BRAZIER, cell + Vector2i(3, -2), 8.0, true)
		"ring":
			centre = Prop.create_decor(D.RUNE_STELE, _at(cell), 12.0)
			for index in 7:
				_decor(placed, D.CANDLES if index % 2 == 0 else D.STANDING_STONE, cell + Vector2i(Vector2.from_angle(TAU * index / 7.0) * 3.2), 0.0 if index % 2 == 0 else 10.0, index % 2 == 0)
		"spire":
			centre = Prop.create_decor(D.OBELISK, _at(cell), 14.0)
			centre.sprite().modulate = Color(0.85, 0.65, 1.2)
			for index in 5:
				_decor(placed, D.STONE_SHARD, cell + Vector2i(Vector2.from_angle(TAU * index / 5.0) * 2.6), 8.0)
		_:
			centre = Prop.create_decor(D.MENHIR, _at(cell), 12.0)
			for index in 6:
				_decor(placed, D.STANDING_STONE, cell + Vector2i(Vector2.from_angle(TAU * index / 6.0) * 3.4), 10.0)
			_decor(placed, D.GRAVESTONE, cell + Vector2i(0, 2), 8.0)
	var blessing: Array = LANDMARK_BLESSINGS[kind]
	centre.add_light(0.8, 1.6, blessing[2])
	if used.has(key):
		centre.prompt_text = "%s (its blessing given)" % blessing[0]
	else:
		centre.prompt_text = "Touch %s" % blessing[0]
		centre.on_interact = func(player: Player) -> void:
			if used.has(key):
				return
			used[key] = true
			player.buffs.add("landmark", blessing[0], 900.0, blessing[1])
			player.leveling.add_xp(40 * level_xp(level), "explore")
			LightPillar.spawn(get_parent(), centre.global_position, blessing[2])
			Events.announcement.emit(str(blessing[0]).to_upper(), "Its blessing stays with you for fifteen minutes")
			Events.codex_event.emit("landmarks", 1)
			centre.prompt_text = "%s (its blessing given)" % blessing[0]
			centre.on_interact = Callable()
			SaveGame.request_save()
	placed.append(centre)
	placed.append(_chest(cell + Vector2i(0, 3), key + ":chest", level, 1.5))


## [name, blessing, colour] for each kind of landmark.
const LANDMARK_BLESSINGS := {
	"sentinel": ["the Frozen Sentinel", {"armor": {"percent": 0.2}}, Color(0.7, 0.9, 1.0)],
	"sundial": ["the Sun Dial", {"move_speed": {"percent": 0.12}}, Color(1.0, 0.9, 0.55)],
	"bell": ["the Drowned Bell", {"health_regen": {"flat": 2.0}}, Color(0.6, 0.85, 0.7)],
	"forge": ["the Ember Forge", {"physical_damage": {"percent": 0.15}}, Color(1.0, 0.55, 0.25)],
	"ring": ["the Witch Ring", {"magic_find": {"flat": 0.3}}, Color(0.75, 0.55, 1.0)],
	"spire": ["the Void Spire", {"critical_chance": {"flat": 0.06}}, Color(0.8, 0.5, 1.0)],
	"barrow": ["the Old King's Barrow", {"max_health": {"percent": 0.15}}, Color(0.95, 0.9, 0.7)],
}


func _tent(cell: Vector2i, key: String, level: int, title: String) -> Prop:
	var inside := key + ":tent"
	return Prop.create_decor(Prop.Decor.TENT, _at(cell), 22.0, "Enter the tent", func(_p: Player) -> void:
		_instances.enter_dwelling("tent", title, level, hash(inside), used.has(inside), func() -> void:
			used[inside] = true
			SaveGame.request_save()
		)
	)


## A chest whose contents are rolled the first time it is opened (or given
## in `contents`) and kept in the save until taken.
func _chest(cell: Vector2i, key: String, level: int, richness: float, contents: Array = []) -> Prop:
	var emptied: bool = chests.has(key) and (chests[key] as Array).is_empty()
	var chest := Prop.create(Prop.Art.CHEST_OPEN if emptied else Prop.Art.CHEST, _at(cell), 12.0, "Open the chest")
	chest.set_chest_grade(Prop.grade_for(richness))
	chest.on_interact = func(_interactor: Player) -> void:
		if not chests.has(key):
			chests[key] = contents if not contents.is_empty() else roll_chest(level, richness)
			used[key] = true
		chest.set_art(Prop.Art.CHEST_OPEN)
		# Found chests keep what is left in them (and what the player puts in).
		Events.loot_opened.emit({"items": chests[key], "title": "Chest"})
		SaveGame.request_save()
	return chest
