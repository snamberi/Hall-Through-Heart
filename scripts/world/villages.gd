class_name Villages
extends Node2D
## Builds villages as their chunks load: houses round a crossroads, a well,
## a market stall, lanterns, fences, a fire to rest at, the merchant and
## warden, and villagers going about their day. Where villages stand comes
## from WorldGenerator.village_center.

const T := TerrainTiles.Type
const HOUSE_ART := preload("res://scripts/world/house_art.gd")
## Where a castle stands in a village that has one, off the north road.
const CASTLE_SPOT := Vector2i(-11, -18)
## How often the king is in residence when you come by.
const KING_CHANCE := 0.3
const LINES: Array[String] = [
	"Stay off the roads after dark.",
	"The husks never come this close. Not yet.",
	"My grandmother said the ground used to be warm.",
	"Have you seen the lights out in the Voidscar?",
	"Trade's slow. Everyone's afraid to travel.",
	"If you find copper, the merchant pays fair.",
	"They say there's a heart under all of this.",
	"Sleep somewhere safe. The night is long.",
]

var _world: World
var _by_chunk: Dictionary = {}
var _built: Dictionary = {}
## Signposts along the roads, by the chunk they stand in.
var _signs: Dictionary = {}


func setup(world: World) -> void:
	_world = world
	world.chunk_built.connect(_on_chunk_built)
	world.chunk_freed.connect(_on_chunk_freed)
	var festivals: Festivals = get_parent().get_node_or_null("Festivals")
	if festivals:
		festivals.changed.connect(func() -> void:
			for center: Vector2i in _built.keys():
				rebuild(center)
		)
	var projects := _projects()
	if projects:
		projects.changed.connect(func(key: String) -> void:
			var parts := key.split(",")
			rebuild(Vector2i(int(parts[0]), int(parts[1])))
		)


func _projects() -> VillageProjects:
	return get_parent().get_node_or_null("VillageProjects")


## Builds a village again (after a project is finished), if it stands now.
func rebuild(center: Vector2i) -> void:
	if not _built.has(center):
		return
	var chunk: Vector2i = _built[center]
	for node: Variant in _by_chunk.get(chunk, []):
		if is_instance_valid(node):
			node.queue_free()
	_by_chunk[chunk] = _build(center)


## Whether a tile is part of a village (so nothing grows there).
func is_built_up(cell: Vector2i) -> bool:
	return _world.generator.village_near(cell) != null


func _on_chunk_built(chunk: Vector2i) -> void:
	_place_road_signs(chunk)
	var origin := chunk * World.CHUNK_SIZE
	@warning_ignore("integer_division")
	var middle := origin + Vector2i(World.CHUNK_SIZE / 2, World.CHUNK_SIZE / 2)
	var center: Variant = _world.generator.village_near(middle)
	if center == null:
		# A village may only touch this chunk at an edge; check the corners.
		for corner: Vector2i in [origin, origin + Vector2i(World.CHUNK_SIZE - 1, 0), origin + Vector2i(0, World.CHUNK_SIZE - 1), origin + Vector2i(World.CHUNK_SIZE - 1, World.CHUNK_SIZE - 1)]:
			center = _world.generator.village_near(corner)
			if center != null:
				break
	if center == null or _built.has(center):
		return
	# The whole village is built by the first of its chunks to load, and
	# belongs to that chunk.
	_built[center] = chunk
	_by_chunk[chunk] = _build(center)


func _on_chunk_freed(chunk: Vector2i) -> void:
	for signpost: Variant in _signs.get(chunk, []):
		if is_instance_valid(signpost):
			signpost.queue_free()
	_signs.erase(chunk)
	if not _by_chunk.has(chunk):
		return
	for node: Variant in _by_chunk[chunk]:
		if is_instance_valid(node):
			node.queue_free()
	_by_chunk.erase(chunk)
	for center: Vector2i in _built.keys():
		if _built[center] == chunk:
			_built.erase(center)


## Shuffles in place with the village's own dice, so it is the same each time.
static func _shuffle(list: Array, random: RandomNumberGenerator) -> void:
	for i in range(list.size() - 1, 0, -1):
		var j := random.randi_range(0, i)
		var held: Variant = list[i]
		list[i] = list[j]
		list[j] = held


## Someone of the village in a given role, standing at `at`.
func _person(center: Vector2i, index: int, people: String, job: String, at: Vector2, doors: Array[Vector2]) -> Npc:
	var person := VillagerLife.make(center, index, _world.generator.world_seed, people, job)
	var npc := Npc.create("villager", at)
	npc.lines = LINES
	npc.villager_name = person["name"]
	npc.job = person["job"]
	npc.look = (person["look"] as Dictionary).duplicate()
	npc.villager_key = person["key"]
	npc.square = _at(center)
	npc.door = doors[index % doors.size()] if not doors.is_empty() else Vector2.ZERO
	npc.home = at
	return npc


## Every so often along a road, a signpost to the places nearby.
const SIGN_EVERY := 80.0


func _place_road_signs(chunk: Vector2i) -> void:
	var bounds := Rect2i(chunk * World.CHUNK_SIZE, Vector2i(World.CHUNK_SIZE, World.CHUNK_SIZE))
	var region := Vector2i((Vector2(bounds.get_center()) / WorldGenerator.VILLAGE_REGION).floor())
	var placed: Array = []
	for road: Array in _world.generator.roads_near(region):
		var length: float = (road[0] as Vector2).distance_to(road[1])
		# The road out of the Sanctuary gets a sign close to the temple.
		var along := 8.0 if (road[0] as Vector2).length() < 20.0 else WorldGenerator.VILLAGE_RADIUS + 30.0
		var structures: Structures = get_parent().get_node_or_null("Structures")
		while along < length - WorldGenerator.VILLAGE_RADIUS - 20.0:
			var t := along / length
			var spot := _beside_road(road, t)
			if bounds.has_point(spot) and not _world.generator.on_road(spot) and _world.generator.is_dry_land(spot) \
					and (structures == null or not structures.is_reserved(spot) or along < 10.0):
				var signpost := Signpost.create(_at(spot), spot, get_parent().get_node_or_null("Structures"))
				add_child(signpost)
				placed.append(signpost)
			along += SIGN_EVERY
		# Life along the road between the signs.
		along = SIGN_EVERY * 0.5 + (WorldGenerator.VILLAGE_RADIUS + 30.0)
		while along < length - WorldGenerator.VILLAGE_RADIUS - 20.0:
			var t := along / length
			var roll := posmod(hash(Vector3i(int(along), int((road[0] as Vector2).x), _world.generator.world_seed + 313)), 100)
			var direction := ((road[1] as Vector2) - (road[0] as Vector2)).normalized()
			var side := 1.0 if roll % 2 == 0 else -1.0
			var spot := Vector2i((WorldGenerator.road_point(road, t) + direction.orthogonal() * side * 4.5).round())
			if bounds.has_point(spot) and _world.generator.village_near(spot) == null \
					and (structures == null or not structures.is_reserved(spot)):
				placed.append_array(_roadside(spot, roll, direction.orthogonal() * side))
			along += ROADSIDE_EVERY
	if not placed.is_empty():
		_signs[chunk] = placed


## How far apart things by the road stand (a sign between each pair).
const ROADSIDE_EVERY := 40.0


## Something by the road, chosen by `roll` (0-99): a milestone, a wayside
## shrine with candles and flowers, a cart left by the road with its load
## spilled, a travellers' camp gone cold, or nothing. `out` points away
## from the road. Only on dry ground clear of the road.
func _roadside(spot: Vector2i, roll: int, out: Vector2) -> Array:
	var D := Prop.Decor
	var pieces: Array = []
	var step := Vector2i(out.round())
	var along := Vector2i(Vector2(-out.y, out.x).round())
	@warning_ignore("integer_division")
	match roll / 20:
		0:
			pieces = [[D.MENHIR, Vector2i.ZERO, 10.0]]
		1:
			pieces = [[D.STONE_PEDESTAL, Vector2i.ZERO, 10.0], [D.CANDLES, along, 0.0], [D.FLOWER_BED, -along, 6.0]]
		2:
			pieces = [[D.CART, Vector2i.ZERO, 14.0], [D.CRATE, along + step, 8.0], [D.BARREL, -along, 8.0]]
		3:
			pieces = [[D.TENT, step, 18.0], [D.FIREWOOD, along, 6.0], [D.BENCH, -along, 8.0]]
		_:
			return []
	var nodes: Array = []
	for piece: Array in pieces:
		var cell: Vector2i = spot + (piece[1] as Vector2i)
		if not _world.generator.is_dry_land(cell) or _world.generator.on_road(cell):
			continue
		nodes.append(Prop.create_decor(piece[0], _at(cell), float(piece[2])))
	PropSpacing.untangle(nodes, {}, func(c: Vector2i) -> bool: return _world.generator.is_dry_land(c) and not _world.generator.on_road(c))
	for node: Node in nodes:
		add_child(node)
	return nodes


## Where finished projects may stand, from the centre, nearest first.
const PROJECT_SPOTS: Array[Vector2i] = [Vector2i(5, -10), Vector2i(-5, 10), Vector2i(5, 10), Vector2i(-5, -11), Vector2i(6, -13), Vector2i(-6, 13),
	Vector2i(6, 13), Vector2i(-6, -13), Vector2i(0, -17), Vector2i(0, 17),
	Vector2i(-17, 0), Vector2i(17, 0), Vector2i(14, -14), Vector2i(-14, 14), Vector2i(14, 14), Vector2i(-14, -14), Vector2i(20, 6), Vector2i(-20, -6)]
## The plot each built project stands on: "village key:project" -> cell.
var _plots: Dictionary = {}


## The cell a built project stands on, if its village is standing.
func plot_of(center: Vector2i, project: String) -> Variant:
	return _plots.get(VillageProjects.key_of(center) + ":" + project)


## The first project spot clear of everything placed and of other plots,
## on dry ground: a project takes about five tiles by three.
func _free_plot(center: Vector2i, placed: Array, taken: Array[Vector2i]) -> Vector2i:
	for spot in PROJECT_SPOTS:
		var plot := center + spot
		if plot in taken:
			continue
		var clear := true
		for dy in range(-2, 3):
			for dx in range(-3, 4):
				if not _world.generator.is_dry_land(plot + Vector2i(dx, dy)):
					clear = false
		var middle := _at(plot)
		for node: Variant in placed:
			if not clear or not is_instance_valid(node) or not node is Node2D or node is Npc:
				continue
			# Houses keep a wide berth; lanterns and barrels a small one.
			var house: bool = node is Prop and (node as Prop).is_house()
			if (node as Node2D).position.distance_to(middle) < (6.0 if house else 3.2) * TerrainTiles.TILE_SIZE:
				clear = false
		for other in taken:
			if Vector2(other - plot).length() < 7.0:
				clear = false
		if clear:
			return plot
	return center + PROJECT_SPOTS[taken.size() % PROJECT_SPOTS.size()]


func _build_project(project: String, plot: Vector2i, center: Vector2i, add: Callable) -> void:
	match project:
		"smithy":
			var forge := Prop.create_structure("smithy", _at(plot))
			forge.add_light(0.6, 0.8, Color(1.0, 0.6, 0.3))
			add.call(forge)
			var smith := Npc.create("settler", _at(plot + Vector2i(0, 1), Vector2(0, 16)))
			smith.title_text = "Village Smith"
			smith.prompt_text = "Trade with the smith"
			smith.stock_kind = "smith"
			smith.tint = Color(0.8, 0.8, 0.9)
			smith.home = _at(plot + Vector2i(0, 1))
			smith.village = center
			add.call(smith)
		"inn":
			var inn := Prop.create_building(Prop.People.HUMAN, 4, _at(plot), 34.0, "Rest at the inn", func(player: Player) -> void:
				# The shared rest rules (Rest): monsters near keep you up, and a
				# longer home rest is never cut short.
				var why := Rest.rest_at_inn(player)
				if why != "":
					Events.announcement.emit("YOU CANNOT REST", why)
				else:
					Events.announcement.emit("WELL RESTED", "+10% experience and faster healing for 20 minutes")
			)
			inn.sprite().material = Wind.roof
			add.call(inn)
			var banner := Prop.create_decor(Prop.Decor.BANNER, _at(plot + Vector2i(3, 1)), 5.0)
			banner.sprite().modulate = Color(0.9, 0.75, 0.5)
			add.call(banner)
		"chapel":
			var shrine := Prop.create_decor(Prop.Decor.STATUE, _at(plot), 14.0, "Pray at the shrine", func(player: Player) -> void:
				player.health.heal_full()
				player.buffs.add("blessed", "Blessed", 1200.0, {"max_health": {"percent": 0.06}})
				RingBurst.spawn(get_parent(), player.global_position + Vector2(0, -14), Color(1.0, 0.95, 0.7), 60.0)
				Events.announcement.emit("BLESSED", "+6% maximum health for 20 minutes")
			)
			shrine.add_light(0.8, 1.4, Color(1.0, 0.92, 0.7))
			add.call(shrine)
			for side: int in [-2, 2]:
				var candles := Prop.create_decor(Prop.Decor.CANDLES, _at(plot + Vector2i(side, 1)), 0.0)
				candles.add_light(0.6, 1.0)
				add.call(candles)
			add.call(Prop.create_decor(Prop.Decor.CARVED_PILLAR, _at(plot + Vector2i(0, -2)), 10.0))
		"market":
			add.call(Prop.create_structure("stall", _at(plot)))
			add.call(Prop.create_decor(Prop.Decor.BARREL, _at(plot + Vector2i(4, 1)), 10.0))
		"garden":
			for offset: Vector2i in [Vector2i(-1, 0), Vector2i(0, 0), Vector2i(1, 0), Vector2i(-1, 1), Vector2i(0, 1), Vector2i(1, 1)]:
				var soil := Prop.create_decor(Prop.Decor.SOIL, _at(plot + offset), 0.0)
				soil.z_index = -5
				soil.set_meta("flat", true)
				add.call(soil)
			var pot := Prop.create_decor(Prop.Decor.PLANT_POT, _at(plot + Vector2i(0, -1)), 8.0, "Gather from the herb garden", func(player: Player) -> void:
				var day_night: DayNight = get_parent().get_node("DayNight")
				var found := _projects().harvest_garden(center, player, day_night.day)
				if found.is_empty():
					DamageNumber.spawn_text(get_parent(), player.global_position + Vector2(0, -40), "Picked clean today", UITheme.DIM, 12)
				for pair: Array in found:
					Events.pickup_noted.emit(ItemDB.ITEMS[pair[0]]["name"], pair[1], UITheme.GOOD)
			)
			add.call(pot)


## A tile just off the side of a road, partway along it.
func _beside_road(road: Array, t: float) -> Vector2i:
	var direction := ((road[1] as Vector2) - (road[0] as Vector2)).normalized()
	var point := WorldGenerator.road_point(road, t) + direction.orthogonal() * 2.6
	return Vector2i(point.round())


## Where things stand in a village square, by plan (offsets from the
## middle; the roads run along x = 0 and y = 0, two tiles wide either way).
## "dressing" holds [decor, offset, solid] for the benches, flowers and the
## rest; anything that lands on a road or another thing is left out.
func _square_layout(plan: String) -> Dictionary:
	var D := Prop.Decor
	var L := {
		"well": Vector2i(3, -3), "stall": Vector2i(-3, -3), "fire": Vector2i(3, 3), "merchant": Vector2i(-3, -2),
		"warden": Vector2i(-3, 3), "board": Vector2i(-5, 3), "recruit": Vector2i(5, 4), "waystone": Vector2i(5, -3),
		"banner": Vector2i(2, -6), "race": Vector2i(-6, -7), "project": Vector2i(6, -6), "oath": Vector2i(6, 6),
		"dressing": [[D.BENCH, Vector2i(5, 2)], [D.BENCH, Vector2i(2, 5)], [D.FLOWER_BED, Vector2i(2, 2), 6.0],
			[D.FLOWER_BED, Vector2i(-2, -2), 6.0], [D.STONE_PLANTER, Vector2i(2, -2)], [D.HAY_BALE, Vector2i(-6, -4), 10.0],
			[D.CART, Vector2i(-7, -2), 14.0], [D.ANVIL, Vector2i(-4, 6), 10.0], [D.WEAPON_RACK, Vector2i(-6, 6), 10.0]],
	}
	match plan:
		"market":
			# Two stalls facing each other across the north road, the well
			# at the square's corner, crates and barrels of trade about.
			L["stall"] = Vector2i(-3, -3)
			L["stall2"] = Vector2i(3, -3)
			L["well"] = Vector2i(-3, 3)
			L["fire"] = Vector2i(6, 6)
			L["warden"] = Vector2i(3, 3)
			L["board"] = Vector2i(-6, -2)
			L["project"] = Vector2i(6, -2)
			L["recruit"] = Vector2i(5, 5)
			L["waystone"] = Vector2i(-6, 5)
			L["oath"] = Vector2i(-5, -5)
			L["dressing"] = [[D.CRATE, Vector2i(-2, -4), 8.0], [D.BARREL, Vector2i(2, -4), 8.0], [D.BARREL, Vector2i(4, -2), 8.0],
				[D.GRAIN_SACKS, Vector2i(-4, -2), 8.0], [D.BENCH, Vector2i(2, 3)], [D.STONE_PLANTER, Vector2i(4, 4)],
				[D.STONE_PLANTER, Vector2i(-4, 4)], [D.CART, Vector2i(-6, 7), 14.0], [D.ANVIL, Vector2i(-5, 7), 10.0],
				[D.WEAPON_RACK, Vector2i(5, 7), 10.0], [D.HAY_BALE, Vector2i(7, 5), 10.0]]
		"fountain":
			# A fountain where the roads meet, benches round it, flower beds
			# at the plaza's edge, the stall and fire to either side.
			L.erase("well")
			L["middle"] = Vector2i(2, 2)
			L["middle_kind"] = D.FOUNTAIN
			L["stall"] = Vector2i(-3, -3)
			L["fire"] = Vector2i(6, 4)
			L["warden"] = Vector2i(-3, 3)
			L["board"] = Vector2i(-6, 2)
			L["project"] = Vector2i(6, -3)
			L["recruit"] = Vector2i(4, 6)
			L["waystone"] = Vector2i(3, -4)
			L["oath"] = Vector2i(6, -6)
			L["dressing"] = [[D.BENCH, Vector2i(4, 2)], [D.BENCH, Vector2i(2, 4)], [D.FLOWER_BED, Vector2i(-4, -4), 6.0],
				[D.FLOWER_BED, Vector2i(4, -4), 6.0], [D.FLOWER_BED, Vector2i(-4, 4), 6.0], [D.STONE_PLANTER, Vector2i(5, 5)],
				[D.HAY_BALE, Vector2i(-6, -4), 10.0], [D.CART, Vector2i(-7, -2), 14.0], [D.ANVIL, Vector2i(-5, 6), 10.0],
				[D.WEAPON_RACK, Vector2i(-7, 6), 10.0]]
		"green":
			# A grassy green: a statue of the founder, standing stones and
			# flowers round it, the well and stall at its far side.
			L["middle"] = Vector2i(3, 3)
			L["middle_kind"] = D.STATUE
			L["well"] = Vector2i(-3, 4)
			L["stall"] = Vector2i(3, -4)
			L["fire"] = Vector2i(-4, -4)
			L["merchant"] = Vector2i(3, -3)
			L["warden"] = Vector2i(-6, 2)
			L["board"] = Vector2i(6, 2)
			L["project"] = Vector2i(-6, -2)
			L["recruit"] = Vector2i(-2, -6)
			L["waystone"] = Vector2i(6, -6)
			L["oath"] = Vector2i(2, 7)
			L["dressing"] = [[D.FLOWER_BED, Vector2i(2, 2), 6.0], [D.FLOWER_BED, Vector2i(4, 4), 6.0], [D.FLOWER_BED, Vector2i(2, 5), 6.0],
				[D.BENCH, Vector2i(5, 3)], [D.BENCH, Vector2i(-3, -2)], [D.STANDING_STONE, Vector2i(-5, 5), 10.0],
				[D.HAY_BALE, Vector2i(6, -3), 10.0], [D.CART, Vector2i(7, -2), 14.0], [D.ANVIL, Vector2i(-5, 7), 10.0],
				[D.WEAPON_RACK, Vector2i(-7, 7), 10.0]]
	return L


## Whether a spot lies on a plan's paved plaza (where things may stand on
## paving).
func _on_plaza(plan: String, off: Vector2i) -> bool:
	match plan:
		"market":
			return maxi(absi(off.x), absi(off.y)) <= 4
		"fountain":
			return Vector2(off).length() <= 4.6
	return false


const NO_CELL := Vector2i(2147483647, 2147483647)


## The nearest dry tile within `reach` of a cell (the cell itself if dry),
## or NO_CELL when there is only water and rock about.
func _dry_near(cell: Vector2i, reach: int = 3) -> Vector2i:
	for radius in reach + 1:
		for y in range(-radius, radius + 1):
			for x in range(-radius, radius + 1):
				if maxi(absi(x), absi(y)) == radius and _world.generator.is_dry_land(cell + Vector2i(x, y)):
					return cell + Vector2i(x, y)
	return NO_CELL


func _at(cell: Vector2i, offset: Vector2 = Vector2.ZERO) -> Vector2:
	return _world.cell_to_world(cell) + offset


func _build(center: Vector2i) -> Array:
	var random := RandomNumberGenerator.new()
	random.seed = hash(Vector3i(center.x, center.y, _world.generator.world_seed + 99))
	var placed: Array = []
	# Everything is gathered first and added at the end, once each prop
	# has a tile of its own (PropSpacing).
	var add := func(node: Node2D) -> Node2D:
		placed.append(node)
		return node
	var tile := _world.generator.tile_type_at(center + Vector2i(3, 3))
	var people := _world.generator.village_culture(center)
	var capital := _world.generator.is_capital(center)
	var castle := _world.generator.has_castle(center)
	var town_name := _world.generator.village_name(center)
	# The square, laid out by the village's own plan (WorldGenerator.
	# village_plan): where its well or fountain, stalls, fire, people and
	# boards stand.
	var plan := _world.generator.village_plan(center)
	var L := _square_layout(plan)
	# Tiles already taken, so the dressing below never piles up or lands on a road.
	var used := {}
	for key: String in ["well", "stall", "fire", "warden", "board", "recruit", "waystone", "banner", "race", "project", "stall2", "middle"]:
		if L.has(key):
			used[center + (L[key] as Vector2i)] = true
	var board_at: Vector2i = L["board"]
	used[center + board_at + Vector2i(1 if board_at.x >= 0 else -1, 0)] = true
	used[center + (L["merchant"] as Vector2i)] = true
	var decor := func(kind: int, cell: Vector2i, solid: float = 8.0) -> Prop:
		var off := cell - center
		# Paving is fine inside a plaza; the roads through it stay clear.
		var on_road: bool = absi(off.x) <= 1 or absi(off.y) <= 1
		var paved: bool = _world.generator.tile_type_at(cell) in [T.PATH, T.TRACK]
		if used.has(cell) or on_road or (paved and not _on_plaza(plan, off)) or not _world.generator.is_dry_land(cell):
			return null
		used[cell] = true
		return add.call(Prop.create_decor(kind, _at(cell), solid))

	# The square: a well (or the plan's centrepiece), a market stall, a fire.
	if L.has("well"):
		add.call(Prop.create_decor(Prop.Decor.WELL, _at(center + (L["well"] as Vector2i)), 20.0))
	if L.has("middle"):
		var piece := Prop.create_decor(L["middle_kind"], _at(center + (L["middle"] as Vector2i)), 20.0)
		add.call(piece)
	add.call(Prop.create_structure("stall", _at(center + (L["stall"] as Vector2i))))
	if L.has("stall2"):
		add.call(Prop.create_structure("stall", _at(center + (L["stall2"] as Vector2i))))
	var fire_cell: Vector2i = center + (L["fire"] as Vector2i)
	var fire := Prop.create(Prop.Art.CAMPFIRE, _at(fire_cell), 11.0, "Rest here", func(player: Player) -> void:
		player.health.heal_full()
		player.stamina.fill()
		player.mana.fill()
		Events.checkpoint_set.emit(_at(fire_cell + Vector2i(0, 1)), "the village")
		Events.announcement.emit("RESTED", "You will wake in the village")
	)
	fire.add_light(1.0, 2.2)
	add.call(fire)
	var merchant := Npc.create("merchant", _at(center + (L["merchant"] as Vector2i), Vector2(0, 16)))
	merchant.village = center
	if _projects() and _projects().has(center, "market"):
		merchant.extra_shelf = 1
		merchant.discount = 0.05
	add.call(merchant)
	add.call(Npc.create("warden", _at(center + (L["warden"] as Vector2i))))
	var board := Prop.create_decor(Prop.Decor.SIGNPOST, _at(center + (L["board"] as Vector2i)), 6.0, "Read the bounty board", func(_player: Player) -> void:
		Events.screen_requested.emit("bounty_board")
	)
	board.sprite().modulate = Color(1.0, 0.8, 0.7)
	add.call(board)
	# The weather board beside it: today's and tomorrow's outlook, and the
	# rare fish tomorrow's weather may bring up (Atmosphere.board_text).
	var board_cell: Vector2i = L["board"]
	var weather_cell := center + board_cell + Vector2i(1 if board_cell.x >= 0 else -1, 0)
	var weather_board := Prop.create_decor(Prop.Decor.SIGNPOST, _at(weather_cell), 6.0, "Read the weather board", func(_player: Player) -> void:
		Events.screen_requested.emit("weather_board")
	)
	weather_board.sprite().modulate = Color(0.7, 0.85, 1.0)
	add.call(weather_board)
	# Someone here would move to the player's home, given a bed.
	var recruit := Npc.create("recruit", _at(center + (L["recruit"] as Vector2i)))
	recruit.offer = Settlers.offer_for(center, _world.generator.world_seed)
	# Someone who already came keeps the name and trade they came with.
	var settlers: Settlers = get_parent().get_node_or_null("Settlers")
	if settlers and settlers.has_settler(recruit.offer["id"]):
		recruit.offer = settlers.settler(recruit.offer["id"]).duplicate()
	recruit.title_text = "%s the %s" % [recruit.offer["name"], Settlers.ROLES[recruit.offer["role"]]["title"]]
	recruit.prompt_text = "Talk to %s" % recruit.offer["name"]
	recruit.tint = Settlers.ROLES[recruit.offer["role"]]["tint"]
	add.call(recruit)
	var stones: Waystones = get_parent().get_node_or_null("Waystones")
	if stones:
		add.call(stones.make_stone("village:%d,%d" % [center.x, center.y], ("%s (capital)" if capital else "%s") % town_name, center + (L["waystone"] as Vector2i)))

	# The square's dressing, by plan.
	for entry: Array in L["dressing"]:
		decor.call(entry[0], center + (entry[1] as Vector2i), float(entry[2]) if entry.size() > 2 else 8.0)
	# A field outside, its rows tilled, a scarecrow and hay at its edge.
	var field_quarter: Vector2i = [Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)][random.randi_range(0, 2 if castle else 3)]
	var field := Vector2i(field_quarter.x * 15, field_quarter.y * 15)
	for row in 3:
		for column in 4:
			decor.call(Prop.Decor.SOIL, center + field + Vector2i(column, row), 0.0)
	decor.call(Prop.Decor.SCARECROW, center + field + Vector2i(2, -1), 6.0)
	decor.call(Prop.Decor.HAY_BALE, center + field + Vector2i(-1, 1), 10.0)
	decor.call(Prop.Decor.HAY_BALE, center + field + Vector2i(-1, 2), 10.0)

	# Lanterns along the roads, staggered from side to side.
	for distance in [6, 12]:
		var flip := 1 if distance == 6 else -1
		for side: Vector2i in [Vector2i(2 * flip, distance), Vector2i(-2 * flip, -distance), Vector2i(distance, -2 * flip), Vector2i(-distance, 2 * flip)]:
			var lamp_at := _dry_near(center + side, 1)
			if lamp_at == NO_CELL:
				continue
			var lantern := Prop.create_decor(Prop.Decor.LANTERN, _at(lamp_at), 5.0)
			lantern.add_light(0.9, 1.5)
			add.call(lantern)
	# Signposts where the roads leave the village, pointing to what is near.
	var site_book: Structures = get_parent().get_node_or_null("Structures")
	var exits := 0
	for road: Array in _world.generator.roads_near(Vector2i((Vector2(center) / WorldGenerator.VILLAGE_REGION).floor())):
		var length: float = (road[0] as Vector2).distance_to(road[1])
		var t := -1.0
		if (road[0] as Vector2).distance_to(Vector2(center)) < 1.0:
			t = (WorldGenerator.VILLAGE_RADIUS + 3.0) / length
		elif (road[1] as Vector2).distance_to(Vector2(center)) < 1.0:
			t = 1.0 - (WorldGenerator.VILLAGE_RADIUS + 3.0) / length
		if t > 0.0:
			# Beside the road, on dry ground (never out in a stream).
			var spot := _dry_near(_beside_road(road, t))
			if spot != NO_CELL:
				add.call(Signpost.create(_at(spot), spot, site_book))
				exits += 1
	if exits == 0:
		var spot := _dry_near(center + Vector2i(3, 15))
		if spot != NO_CELL:
			add.call(Signpost.create(_at(spot), spot, site_book))
	add.call(Prop.create_decor(Prop.Decor.BANNER, _at(center + (L["banner"] as Vector2i)), 5.0))
	# The race post: a gold banner where the village's mount race starts.
	var post_at := _at(center + (L["race"] as Vector2i))
	var course_key := "race:%d,%d" % [center.x, center.y]
	var race_post := Prop.create_decor(Prop.Decor.BANNER, post_at, 5.0, "Race the village course", func(player: Player) -> void:
		var problem := RaceCourse.start(player, course_key, post_at, RaceCourse.plan(_world, center, post_at))
		if problem != "":
			DamageNumber.spawn_text(get_parent(), player.global_position + Vector2(0, -50), problem, UITheme.BAD, 13)
	)
	race_post.sprite().modulate = Color(1.0, 0.86, 0.45)
	race_post.set_meta("race_course", course_key)
	add.call(race_post)
	# The project board, and whatever the village has built with your help.
	var projects := _projects()
	var asking := projects.current(center) if projects else ""
	var project_board := Prop.create_decor(Prop.Decor.SIGNPOST, _at(center + (L["project"] as Vector2i)), 6.0,
		("Village project: %s" % VillageProjects.PROJECTS[asking]["name"]) if asking != "" else "Read the village's story", func(_player: Player) -> void:
			Events.project_board_opened.emit(center)
	)
	project_board.sprite().modulate = Color(0.8, 0.9, 1.0)
	add.call(project_board)
	# The museum's hall: a gilded pedestal on the square, where finds are
	# given to the Museum of the Wilds (one collection for every village).
	var taken_spots: Array = L.values().filter(func(value: Variant) -> bool: return value is Vector2i)
	for spot: Vector2i in [Vector2i(-6, -5), Vector2i(7, -4), Vector2i(-7, 4), Vector2i(4, -7), Vector2i(-4, 7), Vector2i(7, 3)]:
		if spot in taken_spots:
			continue
		var hall: Prop = decor.call(Prop.Decor.STONE_PEDESTAL, center + spot, 10.0)
		if hall == null:
			continue
		hall.prompt_text = "Visit the museum"
		hall.on_interact = func(_player: Player) -> void:
			Events.screen_requested.emit("museum")
		hall.sprite().modulate = Color(1.0, 0.88, 0.6)
		hall.add_to_group(Museum.HALL_GROUP)
		break
	# The oath stone, where promises are sworn before the village.
	var oath_stone := Prop.create_decor(Prop.Decor.RUNE_STELE, _at(center + (L["oath"] as Vector2i)), 8.0, "Swear at the oath stone", func(player: Player) -> void:
		var oaths: Node = player.get_parent().get_node_or_null("Oaths")
		if oaths:
			oaths.visit(center, player)
	)
	oath_stone.sprite().modulate = Color(1.0, 0.93, 0.78)
	oath_stone.add_light(0.5, 1.0, Color(1.0, 0.85, 0.5))
	add.call(oath_stone)

	# Houses in each quarter between the roads, each different, in the
	# people's own way of building; a capital has a second ring of them.
	var doors: Array[Vector2] = []
	var building := {"human": Prop.People.HUMAN, "elf": Prop.People.ELF, "dwarf": Prop.People.DWARF}[people] as int
	var variants: Array = range(Prop.HOUSE_VARIANTS)
	_shuffle(variants, random)
	var spots: Array[Vector2i] = []
	for quarter: Vector2i in [Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, -1), Vector2i(-1, -1)]:
		for house_index in random.randi_range(1, 2):
			spots.append(Vector2i(quarter.x * random.randi_range(8, 12), quarter.y * random.randi_range(3, 5) if house_index == 0 else quarter.y * random.randi_range(9, 12)))
		if capital:
			spots.append(Vector2i(quarter.x * random.randi_range(16, 19), quarter.y * random.randi_range(4, 6)))
			spots.append(Vector2i(quarter.x * random.randi_range(4, 6), quarter.y * random.randi_range(16, 19)))
			if quarter.y > 0 or not castle:
				spots.append(Vector2i(quarter.x * random.randi_range(14, 17), quarter.y * random.randi_range(13, 16)))
	# Ground each house's walls hold, so no two houses stand in each other
	# (a capital's outer ring could come down across an inner house).
	var house_ground := {}
	for spot: Vector2i in spots:
		if true:
			if absi(spot.x) <= 2 or absi(spot.y) <= 2:
				continue
			if castle and spot.x < -3 and spot.y < -13:
				continue
			# The walls and the rows the roof rises over (as `used` below).
			var clash := false
			for dy in range(-3, 1):
				for dx in range(-2, 3):
					if house_ground.has(spot + Vector2i(dx, dy)):
						clash = true
			if clash:
				continue
			for dy in range(-3, 1):
				for dx in range(-2, 3):
					house_ground[spot + Vector2i(dx, dy)] = true
			var house_key := "house:%d,%d" % [center.x + spot.x, center.y + spot.y]
			var variant: int = variants[doors.size() % variants.size()]
			var house := Prop.create_building(building, variant, _at(center + spot), 34.0, "Enter the house", func(_player: Player) -> void:
				var structures: Structures = get_parent().get_node_or_null("Structures")
				var instances: Instances = get_parent().get_node_or_null("Instances")
				if structures == null or instances == null:
					return
				instances.enter_dwelling("cottage", "A villager's house", _world.generator.enemy_level_at(center), hash(house_key), structures.used.has(house_key), func() -> void:
					structures.used[house_key] = true
					SaveGame.request_save()
				, "", people)
			)
			if people == "human":
				HouseStyles.dress(house, tile)
			else:
				house.sprite().material = Wind.roof
			# After the style: an igloo's door is not the house's.
			doors.append(house.door_spot())
			add.call(house)
			# Someone is home: smoke from the chimney.
			var chimney: Variant = HOUSE_ART.CHIMNEYS.get("%d,%d" % [building, variant])
			if chimney != null and random.randf() < 0.8 and house.sprite().texture == Prop.HOUSES:
				var smoke := ChimneySmoke.new()
				smoke.position = house.sprite().position + (chimney as Vector2)
				house.add_child(smoke)
			# The walls, the roof rising behind them, and the step.
			for k in range(-2, 3):
				for row in range(-3, 1):
					used[center + spot + Vector2i(k, row)] = true
			# A yard: a fence along its front with a gap at the door, a
			# garden or flowers to one side, barrels and crates to the other,
			# and a lamp at the gate.
			if people == "human":
				for k in [-3, -2, 2, 3]:
					decor.call(Prop.Decor.FENCE, center + spot + Vector2i(k, 2), 0.0)
				decor.call(Prop.Decor.FENCE, center + spot + Vector2i(-3, 1), 0.0)
				decor.call(Prop.Decor.FENCE, center + spot + Vector2i(3, 1), 0.0)
			elif people == "dwarf":
				decor.call(Prop.Decor.ANVIL if random.randf() < 0.4 else Prop.Decor.BARREL, center + spot + Vector2i(-3, 1), 8.0)
			match random.randi_range(0, 2):
				0:
					decor.call(Prop.Decor.FLOWER_BED, center + spot + Vector2i(-2, 1), 6.0)
				1:
					decor.call(Prop.Decor.SOIL, center + spot + Vector2i(-2, 1), 0.0)
					decor.call(Prop.Decor.SOIL, center + spot + Vector2i(-2, 0), 0.0)
				_:
					decor.call(Prop.Decor.PLANT_POT, center + spot + Vector2i(-2, 1), 6.0)
			decor.call(Prop.Decor.BARREL if random.randf() < 0.5 else Prop.Decor.CRATE, center + spot + Vector2i(2, 1), 8.0)
			if random.randf() < 0.5:
				decor.call(Prop.Decor.CRATE, center + spot + Vector2i(2, 0), 8.0)
			if random.randf() < 0.4:
				decor.call(Prop.Decor.BENCH, center + spot + Vector2i(-2, 3), 8.0)
			var lamp: Prop = decor.call(Prop.Decor.LANTERN, center + spot + Vector2i(1, 3), 5.0)
			if lamp:
				lamp.add_light(0.8, 1.3)

	# Villagers about the place, each with a name, a trade and a door.
	var folk := random.randi_range(9, 12) if capital else random.randi_range(5, 7)
	for i in folk:
		var person := VillagerLife.make(center, i, _world.generator.world_seed, people)
		var villager := Npc.create("villager", _at(center + Vector2i(random.randi_range(-6, 6), random.randi_range(-6, 6))))
		villager.lines = LINES
		# What happened near the village is on everyone's lips.
		var memory: WorldMemory = get_parent().get_node_or_null("WorldMemory")
		if memory:
			var said: Array[String] = LINES.duplicate()
			for rumour: String in memory.rumours(center):
				said.append_array([rumour, rumour])
			# And what the monsters are saying about the player.
			var factions: Factions = get_parent().get_node_or_null("Factions")
			if factions:
				for line: String in factions.rumours():
					said.append(line)
			villager.lines = said
		villager.villager_name = person["name"]
		villager.job = person["job"]
		villager.look = (person["look"] as Dictionary).duplicate()
		villager.villager_key = person["key"]
		# Those who inform for the Lull Court wear a small porcelain charm at
		# the throat (the pendant), and no one else does. While Saint Lull's
		# plan is under way they ask where you are going.
		if SaintLull.is_informer(person["key"]):
			var lull: SaintLull = get_parent().get_node_or_null("SaintLull")
			if lull == null or not person["key"] in lull.informers_caught:
				villager.look["neck"] = 4
				if lull and lull.stage >= 2 and lull.stage < 5:
					var probing: Array[String] = villager.lines.duplicate()
					probing.append_array(SaintLull.INFORMER_LINES)
					villager.lines = probing
		elif int(villager.look.get("neck", 0)) == 4:
			villager.look["neck"] = 1
		villager.square = _at(center)
		villager.door = doors[i % doors.size()] if not doors.is_empty() else Vector2.ZERO
		villager.home = villager.door + Vector2(0, 30) if villager.door != Vector2.ZERO else villager.position
		if person["job"] == "fisher" or person["job"] == "farmer":
			villager.home = _at(center + Vector2i(random.randi_range(-9, 9), random.randi_range(6, 11)))
		add.call(villager)
	# A capital keeps more guards, at its gates.
	if capital:
		var keeper: String = VillagerLife.KEEPERS.get(people, VillagerLife.KEEPERS["human"])[0]
		for k in 2:
			var gate: Vector2i = [Vector2i(2, 20), Vector2i(-2, -20)][k]
			add.call(_person(center, folk + k, people, keeper, _at(center + gate), doors))
	# The castle, its guards at the gate, and now and then the king himself
	# with his household, walking the village.
	if castle:
		var keep := Prop.create_castle(_at(center + CASTLE_SPOT))
		add.call(keep)
		for side: int in [-3, 3]:
			var royal_guard := _person(center, 40 + side, people, "royal_guard", _at(center + CASTLE_SPOT + Vector2i(side, 1)), doors)
			royal_guard.home = royal_guard.position
			add.call(royal_guard)
		for side: int in [-5, 5]:
			var torch := Prop.create_decor(Prop.Decor.LANTERN, _at(center + CASTLE_SPOT + Vector2i(side, 1)), 5.0)
			torch.add_light(1.0, 1.8)
			add.call(torch)
		if randf() < KING_CHANCE:
			var king := _person(center, 50, people, "king", _at(center + Vector2i(1, -2)), doors)
			king.home = _at(center + Vector2i(0, -4))
			add.call(king)
			for k in randi_range(1, 2):
				var royal := _person(center, 51 + k, people, "royal", _at(center + Vector2i(-1 - k, -2)), doors)
				royal.home = king.home
				add.call(royal)
			Events.announcement.emit("THE KING IS IN %s" % town_name.to_upper(), "His guards walk with him. Mind your manners.")
	# A festival: the village's colours out, and the Festival Keeper.
	var festivals: Festivals = get_parent().get_node_or_null("Festivals")
	var festival := festivals.current() if festivals else ""
	if festival != "":
		var colour: Color = Festivals.FESTIVALS[festival]["color"]
		for spot: Vector2i in [Vector2i(-1, -5), Vector2i(5, -1), Vector2i(-5, 1), Vector2i(1, 5)]:
			var flag := Prop.create_decor(Prop.Decor.BANNER, _at(center + spot), 5.0)
			flag.sprite().modulate = colour
			add.call(flag)
		for spot: Vector2i in [Vector2i(-3, 6), Vector2i(3, -7), Vector2i(7, 2)]:
			var lamp := Prop.create_decor(Prop.Decor.LANTERN, _at(center + spot), 5.0)
			lamp.add_light(0.9, 1.6, colour.lightened(0.3))
			add.call(lamp)
		var stall := Prop.create_decor(Prop.Decor.STALL, _at(center + Vector2i(0, -4)), 18.0)
		stall.sprite().modulate = colour.lightened(0.2)
		add.call(stall)
		var keeper := Npc.create("festival", _at(center + Vector2i(0, -3), Vector2(0, 16)))
		keeper.offer = {"festival": festival}
		keeper.title_text = "%s Keeper" % Festivals.FESTIVALS[festival]["name"]
		keeper.prompt_text = "Visit the %s" % Festivals.FESTIVALS[festival]["name"]
		keeper.tint = colour.lightened(0.3)
		keeper.home = _at(center + Vector2i(0, -3))
		add.call(keeper)
	# What the village has built with your help, each on the first free plot.
	if projects:
		var taken: Array[Vector2i] = []
		for project: String in projects.done(center):
			var plot := _free_plot(center, placed, taken)
			taken.append(plot)
			_plots[VillageProjects.key_of(center) + ":" + project] = plot
			_build_project(project, plot, center, add)
	PropSpacing.untangle(placed, {}, func(c: Vector2i) -> bool:
		return _world.generator.is_dry_land(c) and not _world.generator.tile_type_at(c) in [T.PATH, T.TRACK])
	Prop.join_runs(placed)
	for node: Node in placed:
		if node.get_parent() == null:
			add_child(node)
	return placed
