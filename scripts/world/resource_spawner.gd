class_name ResourceSpawner
extends Node2D
## Fills each chunk as it loads, the same way every time for a given seed:
## ore, herbs, and fishing spots to gather; woods of choppable trees where
## the forest noise is high; bushes and scenery; flowers and grass; and
## wildlife.
##
## Gathered nodes stay gone for REGROW_SECONDS, tracked only while the game
## is running.

const REGROW_SECONDS := 240.0
## Nothing grows this close to the world origin, in tiles.
const CLEAR_RADIUS := 6.0
const CRITTERS_PER_CHUNK := 2

## Which way each felled tree fell (true: to the left), for its stump.
var _fall_side: Dictionary = {}
var _world: World
var _forest := FastNoiseLite.new()
## Where flowers grow in colonies.
var _patches := FastNoiseLite.new()
## chunk -> nodes placed for it
var _by_chunk: Dictionary = {}
## cell -> time it was gathered (seconds since start)
var _gathered: Dictionary = {}


func setup(world: World) -> void:
	_world = world
	_forest.seed = world.generator.world_seed + 3131
	_forest.frequency = 0.03
	_forest.fractal_octaves = 2
	_patches.seed = world.generator.world_seed + 5151
	_patches.frequency = 0.11
	_patches.fractal_octaves = 1
	world.chunk_built.connect(_on_chunk_built)
	world.chunk_freed.connect(_on_chunk_freed)


## The flowers, grass, stones and bones on one tile, in patterns rather
## than evenly: flowers grow in colonies of one kind, stones gather at the
## foot of cliffs, bones lie about old sites, mushrooms crowd round trees.
func _cover_tile(cover: GroundCover, cell: Vector2i, local: Vector2i, tile: int, biome: Dictionary, type_at: Callable,
		sites: Array[Vector2i], trees_at: Dictionary, random: RandomNumberGenerator) -> void:
	var center := _world.cell_to_world(cell)
	var spot := func() -> Vector2:
		return center + Vector2(random.randf_range(-18, 18), random.randf_range(-14, 18))
	var ground: Array = biome["ground"]
	# Under a cliff: rock fallen from above.
	var under_cliff := false
	for offset: Vector2i in [Vector2i(0, -1), Vector2i(0, -2), Vector2i(-1, -1), Vector2i(1, -1)]:
		if (type_at.call(local + offset) as int) in TerrainTiles.HIGH:
			under_cliff = not tile in TerrainTiles.HIGH
			break
	if under_cliff and random.randf() < 0.55:
		for k in random.randi_range(1, 3):
			cover.plants.append([spot.call(), Flora.STONES[0] if random.randf() < 0.8 else Flora.STONES[1], random.randf() < 0.5])
		if random.randf() < 0.4:
			cover.decals.append([spot.call(), Flora.PEBBLE_DECAL, random.randf() < 0.5])
		return
	# About an old site: bones, thicker the closer.
	for site: Vector2i in sites:
		var away := Vector2(cell - site).length()
		if away > Structures.GROUNDS and away < Structures.GROUNDS + 5.0 and random.randf() < 0.14 * (1.0 - (away - Structures.GROUNDS) / 5.0):
			cover.plants.append([spot.call(), Flora.BONES, random.randf() < 0.5])
			if random.randf() < 0.3:
				cover.decals.append([spot.call(), Flora.DUST_DECAL, random.randf() < 0.5])
			return
	var flowers: Array = ground.filter(func(index: int) -> bool: return index in Flora.FLOWERS)
	var mushrooms: Array = ground.filter(func(index: int) -> bool: return index in Flora.MUSHROOMS)
	var plain: Array = ground.filter(func(index: int) -> bool: return not index in Flora.FLOWERS and not index in Flora.MUSHROOMS)
	# Beside a tree: mushrooms in its shade.
	if not mushrooms.is_empty() and random.randf() < 0.45:
		for offset: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			if trees_at.has(cell + offset):
				for k in random.randi_range(1, 2):
					cover.plants.append([spot.call(), mushrooms[random.randi_range(0, mushrooms.size() - 1)], random.randf() < 0.5])
				return
	var patch := _patches.get_noise_2d(cell.x, cell.y)
	if patch > 0.22 and not flowers.is_empty():
		# A colony: one kind of flower across the patch, thick in its middle.
		if random.randf() < biome["cover"] * 1.5:
			var region := Vector2i((Vector2(cell) / 7.0).floor())
			var kind: int = flowers[posmod(hash(region), flowers.size())]
			for k in (2 if patch > 0.4 else 1) + random.randi_range(0, 1):
				var pick: int = kind if random.randf() < 0.8 else ground[random.randi_range(0, ground.size() - 1)]
				cover.plants.append([spot.call(), pick, random.randf() < 0.5])
		return
	# Between patches: grass, stones and the like, and only a stray flower.
	if random.randf() < biome["cover"] * 0.8:
		var choices: Array = plain if not plain.is_empty() and random.randf() < 0.88 else ground
		for k in (1 if random.randf() < 0.6 else 2):
			cover.plants.append([spot.call(), choices[random.randi_range(0, choices.size() - 1)], random.randf() < 0.5])


## How wooded a tile is, 0 to 1.
func forest_at(cell: Vector2i) -> float:
	return clampf(_forest.get_noise_2d(cell.x, cell.y) * 1.6 + 0.35, 0.0, 1.0)


func _on_chunk_built(chunk: Vector2i) -> void:
	var generator := _world.generator
	var random := RandomNumberGenerator.new()
	random.seed = hash(Vector3i(chunk.x, chunk.y, generator.world_seed))
	var placed: Array = []
	var used := {}
	var origin := chunk * World.CHUNK_SIZE
	var cover := GroundCover.new()
	var memory: WorldMemory = get_parent().get_node_or_null("WorldMemory")

	# Village and structure grounds stay clear of growth.
	var villages: Villages = get_parent().get_node_or_null("Villages")
	var structures: Structures = get_parent().get_node_or_null("Structures")
	# Nothing grows on built-up ground, nor on the face of a cliff.
	var keep_clear := func(c: Vector2i) -> bool:
		return (villages != null and villages.is_built_up(c)) or (structures != null and structures.is_reserved(c)) or generator.is_cliff_face(c)

	# Things to gather, a few per chunk.
	var has_fishing_spot := false
	for kind: String in GatherDB.PER_CHUNK:
		for attempt: int in GatherDB.PER_CHUNK[kind]:
			var cell := origin + Vector2i(random.randi_range(0, World.CHUNK_SIZE - 1), random.randi_range(0, World.CHUNK_SIZE - 1))
			var id := GatherDB.pick(kind, generator.tile_type_at(cell), generator.enemy_level_at(cell), random)
			if id == "" or used.has(cell) or Vector2(cell).length() < CLEAR_RADIUS or keep_clear.call(cell):
				continue
			used[cell] = true
			_place_node(placed, id, cell, -1)
			if kind == "fish":
				has_fishing_spot = true

	# The chunk's terrain with a two-tile border, looked up once, so the
	# ground cover can see what is around each tile.
	var span := World.CHUNK_SIZE + 4
	var types: PackedInt32Array = []
	types.resize(span * span)
	for y in span:
		for x in span:
			types[y * span + x] = generator.tile_type_at(origin + Vector2i(x - 2, y - 2))
	var type_at := func(local: Vector2i) -> int:
		return types[(local.y + 2) * span + local.x + 2]
	# Old sites nearby, where bones lie scattered.
	var sites: Array[Vector2i] = []
	if structures:
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				var site := structures.site_for(chunk + Vector2i(dx, dy))
				if not site.is_empty() and site["kind"] in ["ruin", "lair", "boss", "shipwreck", "camp"]:
					sites.append(site["cell"])
	var trees_at := {}

	# Woods, bushes, scenery, and ground cover, tile by tile.
	for y in World.CHUNK_SIZE:
		for x in World.CHUNK_SIZE:
			var cell := origin + Vector2i(x, y)
			if used.has(cell) or Vector2(cell).length() < CLEAR_RADIUS or keep_clear.call(cell):
				continue
			var tile: int = type_at.call(Vector2i(x, y))
			var biome: Dictionary = Flora.BIOMES.get(tile, {})
			if biome.is_empty():
				continue
			var roll := random.randf()
			var tree_chance: float = biome["forest"] * (0.08 + 0.55 * forest_at(cell) * forest_at(cell))
			var jitter := Vector2(random.randf_range(-14, 14), random.randf_range(-12, 12))
			# Woods felled again and again: first some trees are only stumps,
			# then the whole patch is an open clearing with a few stumps left.
			var felled := memory.count(cell, "chops") if memory else 0
			@warning_ignore("integer_division")
			var cut_down: bool = felled >= WorldMemory.STUMPS and absi(hash(Vector3i(cell.x, cell.y, 909))) % 100 \
					< (felled - WorldMemory.STUMPS + 1) * 100 / (WorldMemory.CLEARING - WorldMemory.STUMPS + 1)
			if roll < tree_chance and not biome["trees"].is_empty() and cut_down:
				if felled < WorldMemory.CLEARING or absi(hash(cell)) % 4 == 0:
					used[cell] = true
					var kinds: Array = biome["trees"]
					var was: int = kinds[absi(hash(Vector3i(cell.x, cell.y, 31))) % kinds.size()]
					# Only a tree leaves a stump (not a bone or a cactus).
					if was in Flora.WOODEN:
						placed.append(_stump(_world.cell_to_world(cell) + jitter, was, hash(cell) % 2 == 0))
			elif roll < tree_chance and not biome["trees"].is_empty():
				used[cell] = true
				var look: int = biome["trees"][random.randi_range(0, biome["trees"].size() - 1)]
				if not look in Flora.NOT_TREES:
					trees_at[cell] = true
				if look in Flora.WOODEN:
					var id := GatherDB.pick("tree", tile, generator.enemy_level_at(cell), random)
					_place_node(placed, id if id != "" else "oak", cell, look, jitter)
				else:
					placed.append(_scenery(look, _world.cell_to_world(cell) + jitter, 10.0))
			elif roll < tree_chance + 0.035 and not biome["bushes"].is_empty():
				used[cell] = true
				var bush: int = biome["bushes"][random.randi_range(0, biome["bushes"].size() - 1)]
				# Berry bushes can be picked.
				if bush == Flora.Tall.BERRY_BUSH:
					_place_node(placed, "berry_bush", cell, bush, jitter)
				elif bush == Flora.Tall.THORN_BUSH and random.randf() < 0.5:
					_place_node(placed, "thornberry_bush", cell, bush, jitter)
				else:
					placed.append(_scenery(bush, _world.cell_to_world(cell) + jitter, 0.0))
			elif biome.get("logs", false) and roll < tree_chance + 0.043 and forest_at(cell) > 0.35:
				# A fallen trunk, mossy and old, in the deeper woods.
				used[cell] = true
				placed.append(_scenery(Flora.Tall.FALLEN_LOG, _world.cell_to_world(cell) + jitter, 0.0))
			# Ground detail uses its own hash, so it never moves anything else.
			var detail := absi(hash(Vector3i(cell.x, cell.y, 77)))
			if detail % 100 < 7 and biome.has("decals"):
				var decals: Array = biome["decals"]
				@warning_ignore("integer_division")
				cover.decals.append([_world.cell_to_world(cell) + Vector2(detail % 23 - 11, detail / 23 % 19 - 9), decals[detail / 437 % decals.size()], detail % 2 == 0])
			if used.has(cell):
				continue
			# Nothing grows round a Sorrow Bloom but the bloom itself.
			if memory and memory.is_sorrow_ground(cell):
				continue
			var worn := memory.wear(cell) if memory else 0
			if worn > 0:
				# Which neighbours are worn too, so the track runs on unbroken.
				var joined := 0
				for side in 4:
					if memory.wear(cell + [Vector2i.UP, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT][side]) > 0:
						joined |= 1 << side
				cover.trails.append([_world.cell_to_world(cell), worn, absi(hash(cell)), joined])
				if worn == 2 or random.randf() < 0.5:
					continue
			_cover_tile(cover, cell, Vector2i(x, y), tile, biome, type_at, sites, trees_at, random)
	_thin(cover, origin)
	add_child(cover)
	placed.append(cover)

	# A little wildlife.
	for i in roundi(CRITTERS_PER_CHUNK * minf(GameSettings.detail_share(), 1.0)):
		var cell := origin + Vector2i(random.randi_range(0, World.CHUNK_SIZE - 1), random.randi_range(0, World.CHUNK_SIZE - 1))
		var biome: Dictionary = Flora.BIOMES.get(generator.tile_type_at(cell), {})
		if biome.is_empty() or biome["critters"].is_empty() or random.randf() < 0.4:
			continue
		# Peaceful creatures keep away from where blood was spilled.
		@warning_ignore("integer_division")
		if memory and memory.count(cell, "kills") >= WorldMemory.BLOODY / 2:
			continue
		var kind: String = biome["critters"][random.randi_range(0, biome["critters"].size() - 1)]
		# Rabbits are real wild hares, so every rabbit can be hunted.
		if kind == "rabbit":
			var spawner := get_parent().get_node_or_null("Enemies") as EnemySpawner
			if spawner == null:
				continue
			var hare := spawner.spawn_wild_rabbit(_world.cell_to_world(cell), _world.generator.enemy_level_at(cell), random)
			if hare != null:
				placed.append(hare)
			continue
		var critter := Critter.create(kind, _world.cell_to_world(cell))
		add_child(critter)
		placed.append(critter)
	if not has_fishing_spot:
		_place_shore_fishing_spot(placed, origin, used, type_at, keep_clear)
	_by_chunk[chunk] = placed


## If the random attempt missed the water, look for shallow water that can
## be reached from dry ground. A stable choice keeps the spot on chunk reload.
func _place_shore_fishing_spot(placed: Array, origin: Vector2i, used: Dictionary, type_at: Callable, keep_clear: Callable) -> void:
	var best := Vector2i.ZERO
	var best_score := -1
	for y in World.CHUNK_SIZE:
		for x in World.CHUNK_SIZE:
			var local := Vector2i(x, y)
			if type_at.call(local) != TerrainTiles.Type.SHALLOW_WATER:
				continue
			var cell := origin + local
			if used.has(cell) or Vector2(cell).length() < CLEAR_RADIUS or keep_clear.call(cell):
				continue
			for direction: Vector2i in [Vector2i.UP, Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT]:
				var bank: int = type_at.call(local + direction)
				if not TerrainTiles.is_water(bank) and not TerrainTiles.is_solid(bank):
					var score := hash(cell)
					if score > best_score:
						best = cell
						best_score = score
					break
	if best_score >= 0:
		_place_node(placed, "fishing_spot", best, -1)


func _place_node(placed: Array, id: String, cell: Vector2i, look: int, offset: Vector2 = Vector2.ZERO) -> void:
	var tree: bool = look in Flora.WOODEN
	var ore: bool = GatherDB.RESOURCES.has(id) and GatherDB.RESOURCES[id]["kind"] == "ore"
	if _gathered.has(cell) and _now() - _gathered[cell] < REGROW_SECONDS:
		# A felled tree's stump stands until it grows back; a mined rock's rubble.
		if tree:
			placed.append(_stump(_world.cell_to_world(cell) + offset, look, bool(_fall_side.get(cell, hash(cell) % 2 == 0))))
		elif ore:
			placed.append(_rubble(_world.cell_to_world(cell) + offset, GatherDB.color(id)))
		return
	var node := ResourceNode.create(id, cell, _world.cell_to_world(cell) + offset)
	node.tall_look = look
	node.harvested.connect(func(gone: ResourceNode) -> void:
		_gathered[gone.cell] = _now()
		if tree:
			# It comes down away from whoever cut it.
			var standing: bool = hash(gone.cell) % 2 == 0
			var cutter := get_tree().get_first_node_in_group("player") as Node2D
			var fall_left := standing
			if cutter:
				fall_left = cutter.global_position.x > gone.global_position.x
			_fall_side[gone.cell] = fall_left
			placed.append(_stump(gone.position, look, fall_left))
			_fell_animation(gone.position, look, fall_left, standing)
		elif ore:
			placed.append(_rubble(gone.position, GatherDB.color(id)))
			var memory: WorldMemory = get_parent().get_node_or_null("WorldMemory")
			if memory:
				memory.note(gone.cell, "chops"))
	add_child(node)
	placed.append(node)


## Gathered things, for a shared world: cell -> how many seconds ago.
func gathered_ages() -> Dictionary:
	var out := {}
	var now := _now()
	for cell: Vector2i in _gathered:
		if now - float(_gathered[cell]) < REGROW_SECONDS:
			out[cell] = now - float(_gathered[cell])
	return out


## Gathered in another player's game `ago` seconds since: gone here too (a
## felled tree leaves its stump), until it grows back.
func fell(cell: Vector2i, ago: float) -> void:
	if ago >= REGROW_SECONDS:
		return
	_gathered[cell] = _now() - ago
	var chunk := _world.cell_to_chunk(cell)
	var placed: Array = _by_chunk.get(chunk, [])
	for node: Variant in placed.duplicate():
		if node is ResourceNode and is_instance_valid(node) and (node as ResourceNode).cell == cell:
			var gone := node as ResourceNode
			if gone.tall_look in Flora.WOODEN:
				placed.append(_stump(gone.position, gone.tall_look, hash(gone.cell) % 2 == 0))
			elif gone.kind() == "ore":
				placed.append(_rubble(gone.position, GatherDB.color(gone.resource_id)))
			placed.erase(gone)
			gone.queue_free()


## A tree coming down, drawn frame by frame (tools/generate_felling.py, so
## nothing is turned in the game and its pixels stay whole): it shudders,
## leans, topples faster and faster and hits the ground in a burst of dust
## and leaves; its crown is shaken off and its own trunk lies beside the
## stump a while before it is carried off. It falls away from the one who
## cut it (`flipped`: toward the left).
func _fell_animation(at: Vector2, look: int, flipped: bool, standing_flipped: Variant = null) -> void:
	var holder := Node2D.new()
	holder.position = at.round()
	add_child(holder)
	var tree := Sprite2D.new()
	tree.texture = Flora.tall_texture(look)
	tree.region_enabled = true
	tree.region_rect = Flora.tall_region(look)
	tree.position.y = Flora.tall_offset(look)
	# The standing tree as it stood; the falling frames go the way it falls.
	tree.flip_h = flipped if standing_flipped == null else bool(standing_flipped)
	tree.material = Seasons.material_for(look)
	holder.add_child(tree)
	var falling := Flora.fell_sprite(look, Flora.FELL_TILT, flipped)
	# Where the standing tree's picture sits, so the season shader takes it
	# for the same tree (its autumn colour is picked by place).
	falling.position.y = tree.position.y
	falling.offset.y -= tree.position.y
	# In the colours of the season, but held still: the frames are drawn
	# turning, not a sway sheet, and no row may rustle.
	if tree.material is ShaderMaterial:
		var still := (tree.material as ShaderMaterial).duplicate() as ShaderMaterial
		still.set_shader_parameter("sway_frames", -1)
		falling.material = still
	falling.visible = false
	holder.add_child(falling)
	var way := -1.0 if flipped else 1.0
	var crown := Vector2(way * 62.0, -14.0)
	var burst := LeafBurst.new()
	burst.colour = Color("4a7a3a") if Seasons.is_leafy(look) else Color("3e6058") if look in [Flora.Tall.PINE, Flora.Tall.SNOW_PINE, Flora.Tall.SLENDER_PINE, Flora.Tall.SLENDER_SNOW_PINE, Flora.Tall.SQUAT_PINE, Flora.Tall.GREAT_FIR, Flora.Tall.GREAT_SNOW_FIR, Flora.Tall.MOUNTAIN_PINE] else Color("6a5a40")
	burst.position = crown
	holder.add_child(burst)
	var dust := LeafBurst.new()
	dust.colour = Color(0.62, 0.55, 0.44)
	dust.position = Vector2(way * 36.0, -2.0)
	holder.add_child(dust)
	var tween := holder.create_tween()
	# The last blows: a shudder.
	for k in 5:
		tween.tween_property(tree, "position:x", 2.0 if k % 2 == 0 else -2.0, 0.05)
	tween.tween_property(tree, "position:x", 0.0, 0.04)
	# Over it goes, a frame at a time, quicker as it falls.
	tween.tween_callback(func() -> void:
		tree.visible = false
		falling.visible = true)
	for step: Array in [[Flora.FELL_TILT, 0.16], [Flora.FELL_TILT + 1, 0.1], [Flora.FELL_TILT + 2, 0.06], [Flora.FELL_LYING, 0.0]]:
		tween.tween_callback(func() -> void: falling.region_rect = Flora.fell_region(look, step[0]))
		if step[1] > 0.0:
			tween.tween_interval(step[1])
	# It lands: dust and leaves fly, the ground shakes underfoot.
	tween.tween_callback(func() -> void:
		dust.start()
		burst.start()
		Audio.play("chop", -4.0, 0.1)
		var player := get_tree().get_first_node_in_group("player")
		if player and player.has_method("shake_camera") and (player as Node2D).global_position.distance_to(holder.global_position) < 240.0:
			player.shake_camera(2.5))
	tween.tween_interval(0.45)
	# The crown is shaken off; the trunk stays as a log.
	tween.tween_callback(func() -> void:
		falling.region_rect = Flora.fell_region(look, Flora.FELL_LOG)
		var shed := LeafBurst.new()
		shed.colour = burst.colour
		shed.position = crown
		holder.add_child(shed)
		shed.start())
	tween.tween_interval(2.6)
	tween.tween_property(falling, "modulate:a", 0.0, 0.8)
	tween.tween_callback(holder.queue_free)


## Leaves and dust flying off a falling tree: whole-pixel flecks that
## scatter, drift down and fade.
class LeafBurst:
	extends Node2D
	var colour := Color("4a7a3a")
	var _bits: Array[Vector4] = []
	var _age := -1.0

	func start() -> void:
		_age = 0.0
		for k in 26:
			var angle := randf_range(-PI, 0.0)
			var speed := randf_range(30.0, 90.0)
			_bits.append(Vector4(randf_range(-18, 18), randf_range(-30, 10), cos(angle) * speed, sin(angle) * speed))

	func _process(delta: float) -> void:
		if _age < 0.0:
			return
		_age += delta
		for i in _bits.size():
			var b := _bits[i]
			b.x += b.z * delta
			b.y += b.w * delta
			b.w += 120.0 * delta
			b.z *= 0.96
			_bits[i] = b
		queue_redraw()

	func _draw() -> void:
		if _age < 0.0:
			return
		var fade := clampf(1.0 - _age / 1.4, 0.0, 1.0)
		for i in _bits.size():
			var b := _bits[i]
			var c := colour.lightened(0.25) if i % 3 == 0 else colour if i % 3 == 1 else Color(0.55, 0.48, 0.38)
			draw_rect(Rect2(Vector2(b.x, b.y).round(), Vector2(2 if i % 4 == 0 else 1, 1)), Color(c, fade))


## What is left of a felled tree: its own stump, mirrored as it stood
## (an older drawn stump if the kind of tree is not known).
func _stump(at: Vector2, look: int = -1, flipped: bool = false) -> Node2D:
	if look in Flora.WOODEN:
		var holder := Node2D.new()
		holder.position = at.round()
		holder.add_child(Flora.fell_sprite(look, Flora.FELL_STUMP, flipped))
		add_child(holder)
		return holder
	var stump := Stump.new()
	stump.position = at.round()
	add_child(stump)
	return stump


## What is left of a mined rock: broken stone and grit, flecked with the
## ore, until the vein comes back.
func _rubble(at: Vector2, tint: Color) -> Node2D:
	var rubble := Rubble.new()
	rubble.tint = tint
	rubble.position = at.round()
	add_child(rubble)
	return rubble


## Broken rock drawn pixel by pixel: a few chunks lit from the top-left,
## their fresh-broken faces paler, grit between them, ore flecks.
class Rubble:
	extends Node2D
	var tint := Color.WHITE
	const STONE := [Color("2e2c30"), Color("4a464c"), Color("67626a"), Color("858088"), Color("a29ea4")]

	func _draw() -> void:
		var position_seed := absi(hash(position))
		for y in range(-2, 3):
			var half := floorf(14.0 * sqrt(1.0 - y * y / 9.0))
			draw_rect(Rect2(-half + 1, y, half * 2.0, 1.0), Color(0.02, 0.02, 0.05, 0.25))
		var chunks: Array = [[-8, -4, 6, 5], [3, -5, 7, 6], [-2, -8, 5, 4], [-12, -1, 4, 3], [9, -1, 4, 3]]
		for k in chunks.size():
			var c: Array = chunks[k]
			var jitter := (position_seed >> (k * 3)) % 3 - 1
			var x: int = c[0] + jitter
			var y: int = c[1]
			var w: int = c[2]
			var h: int = c[3]
			draw_rect(Rect2(x - 1, y, w + 2, h), STONE[0])
			draw_rect(Rect2(x, y - 1, w, h + 2), STONE[0])
			draw_rect(Rect2(x, y, w, h), STONE[2])
			draw_rect(Rect2(x, y, w - 1, 1), STONE[4])
			draw_rect(Rect2(x, y + 1, 1, h - 2), STONE[3])
			draw_rect(Rect2(x + w - 1, y + 1, 1, h - 1), STONE[1])
			draw_rect(Rect2(x + 1, y + h - 1, w - 1, 1), STONE[1])
			# A fresh-broken face, and a fleck of the ore.
			if k % 2 == 0:
				draw_rect(Rect2(x + 1, y + 1, 2, 1), STONE[4])
			@warning_ignore("integer_division")
			draw_rect(Rect2(x + w / 2, y + h / 2, 1, 1), tint)
			if w > 5:
				@warning_ignore("integer_division")
				draw_rect(Rect2(x + w / 2 + 1, y + h / 2 - 1, 1, 1), tint.lightened(0.3))
		for k in 9:
			var gx := (position_seed >> k) % 26 - 13
			var gy := (position_seed >> (k + 4)) % 5 - 2
			draw_rect(Rect2(gx, gy, 1, 1), STONE[1] if k % 3 else STONE[3])


## A tree stump drawn pixel by pixel: cut rings on top, bark down the
## sides, roots spreading into the ground, and moss on the shaded side.
class Stump:
	extends Node2D

	const BARK := [Color("2e2117"), Color("4a3524"), Color("644a32")]
	const WOOD := [Color("b08a5c"), Color("caa474"), Color("8e6a44")]

	func _draw() -> void:
		var grain := absi(hash(position))
		# Shadow on the ground.
		for y in range(-2, 3):
			var half := floorf(13.0 * sqrt(1.0 - y * y / 9.0))
			draw_rect(Rect2(-half + 2, y, half * 2.0, 1.0), Color(0.02, 0.02, 0.05, 0.28))
		# Roots.
		for root: Array in [[-11, -2, 5], [7, -2, 5], [-4, 0, 3], [3, -1, 3]]:
			draw_rect(Rect2(root[0], root[1], root[2], 2), BARK[1])
			draw_rect(Rect2(root[0], root[1], root[2], 1), BARK[2])
		# Bark sides.
		draw_rect(Rect2(-8, -11, 16, 10), BARK[1])
		draw_rect(Rect2(-8, -11, 3, 10), BARK[2])
		draw_rect(Rect2(5, -11, 3, 10), BARK[0])
		for x in [-4, 0, 3]:
			draw_rect(Rect2(x, -9 + (grain + x) % 3, 1, 5), BARK[0])
		# Moss on the north-facing side.
		if grain % 3 != 0:
			draw_rect(Rect2(4, -6, 4, 3), Color("4f6a34"))
			draw_rect(Rect2(5, -7, 2, 1), Color("6d8a44"))
		# The cut top: an oval of pale wood with rings.
		for y in range(-3, 4):
			var half := floorf(8.0 * sqrt(1.0 - y * y / 16.0))
			draw_rect(Rect2(-half, -14 + y, half * 2.0, 1.0), WOOD[0])
		for y in range(-2, 3):
			var half := floorf(5.0 * sqrt(1.0 - y * y / 9.0))
			draw_rect(Rect2(-half, -14 + y, half * 2.0, 1.0), WOOD[1])
		draw_rect(Rect2(-3, -15, 6, 1), WOOD[2])
		draw_rect(Rect2(-3, -13, 6, 1), WOOD[2])
		draw_rect(Rect2(-1, -14, 2, 1), WOOD[2])
		# The bark rim round the cut.
		draw_rect(Rect2(-6, -18, 12, 1), BARK[0])
		draw_rect(Rect2(-8, -16, 1, 4), BARK[0])
		draw_rect(Rect2(7, -16, 1, 4), BARK[0])


## A tree or bush that is only there to look at. `solid` > 0 blocks movement.
func _scenery(look: int, at: Vector2, solid: float) -> Node2D:
	var holder := Node2D.new()
	holder.position = at
	holder.add_to_group("reflects")
	var sprite := Sprite2D.new()
	sprite.texture = Flora.tall_texture(look)
	sprite.region_enabled = true
	sprite.region_rect = Flora.tall_region(look)
	sprite.position.y = Flora.tall_offset(look)
	sprite.flip_h = hash(at) % 2 == 0
	# A bone or a cactus does not bend in the wind.
	sprite.material = Wind.still if look in Flora.NOT_TREES else Seasons.material_for(look)
	if Seasons.is_leafy(look):
		holder.add_to_group("leafy_trees")
		holder.set_meta("tall", look)
	holder.add_child(sprite)
	SunShadow.cast(sprite)
	if solid > 0.0:
		var body := StaticBody2D.new()
		var shape := CollisionShape2D.new()
		var circle := CircleShape2D.new()
		circle.radius = solid
		shape.shape = circle
		body.add_child(shape)
		holder.add_child(body)
	add_child(holder)
	return holder


func _on_chunk_freed(chunk: Vector2i) -> void:
	for node: Variant in _by_chunk.get(chunk, []):
		if is_instance_valid(node):
			node.queue_free()
	_by_chunk.erase(chunk)


func _now() -> float:
	return Time.get_ticks_msec() / 1000.0


## Grass and flowers as thick as the graphics settings ask (fewer, or some
## doubled beside themselves), and ground detail likewise.
func _thin(cover: GroundCover, origin: Vector2i) -> void:
	var random := RandomNumberGenerator.new()
	random.seed = hash(Vector3i(origin.x, origin.y, 404))
	cover.plants = _scaled_list(cover.plants, GameSettings.grass_density, random)
	cover.decals = _scaled_list(cover.decals, GameSettings.detail_share(), random)


static func _scaled_list(list: Array, share: float, random: RandomNumberGenerator) -> Array:
	if is_equal_approx(share, 1.0):
		return list
	var out: Array = []
	for entry: Array in list:
		if share < 1.0 and random.randf() > share:
			continue
		out.append(entry)
		if share > 1.0 and random.randf() < share - 1.0:
			out.append([(entry[0] as Vector2) + Vector2(random.randf_range(-12.0, 12.0), random.randf_range(-8.0, 8.0)), entry[1], not entry[2]])
	return out
