class_name Instances
extends Node2D
## Takes the player into rooms off the world map (caves, void arenas, house
## interiors) and brings them back to where they were.

signal entered(room: Room)
signal left

const T := TerrainTiles.Type
const CAVE_SIZE := Vector2i(34, 24)
const CAVE_MONSTERS: Array[String] = ["carrion_bat", "bog_slime", "thorn_stalker", "rot_hound", "crag_golem", "bone_archer", "spore_shambler", "ash_wraith"]
## Each cave rolls a theme: who lives there, what the floor is, what lies
## about, how much ore, and who guards it when it is a lair.
const CAVE_THEMES := {
	"cavern": {"title": "Cavern", "floor": T.CAVE_FLOOR, "monsters": ["carrion_bat", "rot_hound", "crag_golem", "bone_archer", "husk", "giant_spider", "web_spider"], "boss": "crag_golem",
		"decor": [Prop.Decor.RUBBLE, Prop.Decor.BONES, Prop.Decor.CRATE], "ore": 1.0, "light": Color(1.0, 0.8, 0.55)},
	"roost": {"title": "Bat Roost", "floor": T.CAVE_FLOOR, "monsters": ["carrion_bat", "carrion_bat", "carrion_bat", "rot_hound"], "boss": "carrion_bat",
		"decor": [Prop.Decor.BONES, Prop.Decor.BONES, Prop.Decor.RUBBLE], "ore": 0.6, "light": Color(0.75, 0.7, 1.0), "count": 1.4},
	"grotto": {"title": "Fungal Grotto", "floor": T.FUNGAL, "monsters": ["spore_shambler", "bog_slime", "bog_lurker"], "boss": "spore_shambler",
		"decor": [Prop.Decor.RUBBLE, Prop.Decor.BONES], "ore": 0.6, "herbs": 10, "light": Color(0.55, 1.0, 0.75)},
	"mine": {"title": "Abandoned Mine", "floor": T.CAVE_FLOOR, "monsters": ["crag_golem", "husk", "bone_archer", "web_spider", "giant_spider"], "boss": "crag_golem",
		"decor": [Prop.Decor.CRATE, Prop.Decor.BARREL, Prop.Decor.LANTERN, Prop.Decor.FENCE], "ore": 2.0, "light": Color(1.0, 0.85, 0.5)},
	"ossuary": {"title": "Ossuary", "floor": T.ASH, "monsters": ["bone_archer", "husk", "rot_cultist", "ash_wraith", "dune_mummy"], "boss": "rot_cultist",
		"decor": [Prop.Decor.BONES, Prop.Decor.CANDLES, Prop.Decor.STATUE, Prop.Decor.BONES], "ore": 0.5, "light": Color(0.9, 0.95, 1.0)},
	"ember": {"title": "Ember Depths", "floor": T.CINDER, "monsters": ["ember_wisp", "magma_slime", "cinder_imp", "crag_golem"], "boss": "ember_wisp",
		"decor": [Prop.Decor.BRAZIER, Prop.Decor.RUBBLE, Prop.Decor.STONE_SHARD], "ore": 1.3, "light": Color(1.0, 0.5, 0.25)},
	"ice": {"title": "Ice Cavern", "floor": T.SNOW, "monsters": ["frost_wolf", "frost_wolf", "frost_troll"], "boss": "frost_troll",
		"decor": [Prop.Decor.RUBBLE, Prop.Decor.BONES, Prop.Decor.STANDING_STONE], "ore": 1.2, "light": Color(0.7, 0.9, 1.0)},
	"void": {"title": "Void Hollow", "floor": T.VOIDSCAR, "monsters": ["void_eye", "void_stalker", "ash_wraith"], "boss": "void_stalker",
		"decor": [Prop.Decor.STONE_SHARD, Prop.Decor.CANDLES, Prop.Decor.RUBBLE], "ore": 0.8, "light": Color(0.75, 0.5, 1.0)},
	"flooded": {"title": "Flooded Cave", "floor": T.CAVE_FLOOR, "water": true, "monsters": ["bog_slime", "rot_hound", "thorn_stalker"], "boss": "bog_slime",
		"decor": [Prop.Decor.RUBBLE, Prop.Decor.BARREL], "ore": 0.8, "light": Color(0.6, 0.85, 1.0)},
}
const VOID_MONSTERS: Array[String] = ["ash_wraith", "rot_cultist", "ember_wisp", "husk", "bone_archer"]
const ARENA_RADIUS := 8

const TENT_EXIT: Texture2D = preload("res://assets/sprites/tent_exit.png")
var room: Room

var _player: Player
var _world: World
var _spawner: EnemySpawner
var _loot: Node2D
var _return_position := Vector2.ZERO
## Void arena state.
var _waves_total := 0
var _wave := 0
var _next_wave_in := -1.0
var _arena_level := 1
var _on_cleared: Callable


func setup(player: Player, world: World, spawner: EnemySpawner, loot: Node2D) -> void:
	_player = player
	_world = world
	_spawner = spawner
	_loot = loot


func is_inside() -> bool:
	return room != null


## Where the player will stand again after leaving.
func return_position() -> Vector2:
	return _return_position


## Settles where the next room is built. Call before making one.
func _choose_origin() -> void:
	Room.choose_origin(_return_position if room != null else _player.global_position)


func prepare_room() -> void:
	_choose_origin()


## Moves the player into a built room.
func enter(new_room: Room) -> void:
	if room == null:
		_return_position = _player.global_position
	else:
		_discard_room()
	room = new_room
	add_child(room)
	_world.target = null
	_player.indoors = true
	var day_night := get_parent().get_node("DayNight") as DayNight
	day_night.indoors = true
	day_night.cave_dark = room.gloom
	_player.global_position = room.cell_position(room.entry)
	_player.velocity = Vector2.ZERO
	_player.reset_physics_interpolation()
	_player.camera.reset_smoothing()
	Events.announcement.emit(room.title, "")
	entered.emit(room)
	# Going in or coming out of a place always saves.
	SaveGame.request_save()


## Returns the player to the world. Pass a position to come out somewhere
## other than where they went in (after dying, say).
func leave(at: Variant = null) -> void:
	if room == null:
		return
	_discard_room()
	_waves_total = 0
	_player.indoors = false
	var day_night := get_parent().get_node("DayNight") as DayNight
	day_night.indoors = false
	day_night.cave_dark = 0.0
	_player.global_position = at if at != null else _return_position
	_player.velocity = Vector2.ZERO
	_world.target = _player
	_world.load_around_now(_player.global_position)
	_player.reset_physics_interpolation()
	_player.camera.reset_smoothing()
	left.emit()
	SaveGame.request_save()


# --- caves

## A cavern grown from a seed: winding floor, ore, monsters, and a chest at
## the far end. `lair` adds a mini-boss guarding the chest.
func enter_cave(cave_seed: int, level: int, lair: bool, on_chest: Callable, cache_key: String = "") -> void:
	var random := RandomNumberGenerator.new()
	random.seed = cave_seed
	var theme_ids: Array = CAVE_THEMES.keys()
	var theme_key: String = theme_ids[random.randi_range(0, theme_ids.size() - 1)]
	var theme: Dictionary = CAVE_THEMES[theme_key]
	_choose_origin()
	var cave := Room.new()
	cave.gloom = 0.92
	if theme_key == "void":
		cave.wall_style = "void"
	cave.title = theme["title"] + (" (Lair)" if lair else "")
	Events.codex_event.emit("caves", 1)
	Events.codex_event.emit("cave_" + theme_key, 1)
	var size := Vector2i(random.randi_range(30, 44), random.randi_range(20, 30))
	var open := _grow_cave(random, size, "galleries" if theme_key == "mine" else "")
	var water := {}
	if theme.get("water", false):
		for cell: Vector2i in open:
			if (sin(cell.x * 0.45 + cave_seed % 7) + cos(cell.y * 0.5 + cave_seed % 5)) > 1.15:
				water[cell] = true
	for y in range(-1, size.y + 1):
		for x in range(-1, size.x + 1):
			var cell := Vector2i(x, y)
			if not open.has(cell):
				cave.cells[cell] = T.WALL
			elif water.has(cell):
				cave.cells[cell] = T.SHALLOW_WATER
			else:
				# Patches of plain stone break up the theme's floor.
				cave.cells[cell] = theme["floor"] if theme["floor"] == T.CAVE_FLOOR or random.randf() < 0.94 else T.CAVE_FLOOR
	# Come in at the lowest, leftmost open cell.
	var floor_cells: Array = open.keys()
	floor_cells.sort_custom(func(a: Vector2i, b: Vector2i) -> bool: return a.y - a.x > b.y - b.x)
	cave.entry = floor_cells[0]
	cave.cells[cave.entry] = T.CAVE_FLOOR
	cave.build(_world.tile_set())
	enter(cave)
	cave.cave_exit = cave.add_prop(Prop.create(Prop.Art.LADDER, cave.cell_position(cave.entry) + Vector2(0, -30), 0.0, "Climb out", func(_p: Player) -> void: leave()))
	# Daylight falls in at the mouth, so the way out reads from across the
	# cave.
	var daylight := PointLight2D.new()
	daylight.texture = Prop.LIGHT
	daylight.texture_scale = 2.2
	daylight.energy = 0.7
	daylight.color = Color(1.0, 0.95, 0.8)
	daylight.position = cave.cell_position(cave.entry) - cave.position + Vector2(0, -12)
	cave.add_child(daylight)

	var far := cave.floor_by_distance().filter(func(cell: Vector2i) -> bool: return not water.has(cell))
	var used := {cave.entry: true}
	var free_cell := func() -> Vector2i:
		for attempt in 20:
			var cell: Vector2i = far[random.randi_range(0, far.size() - 1)]
			if not used.has(cell):
				used[cell] = true
				return cell
		return far[random.randi_range(0, far.size() - 1)]
	# Ore is richer underground than on the surface above.
	for i in roundi(random.randi_range(6, 9) * theme["ore"]):
		var cell: Vector2i = free_cell.call()
		var id := GatherDB.pick("ore", T.CAVE_FLOOR, level + 8, random)
		if id != "":
			cave.add_prop(ResourceNode.create(id, cell, cave.cell_position(cell)))
	for i in theme.get("herbs", 0):
		var cell: Vector2i = free_cell.call()
		var herb := "glowshroom" if level >= 18 else "poison_mushroom"
		if GatherDB.RESOURCES.has(herb):
			cave.add_prop(ResourceNode.create(herb, cell, cave.cell_position(cell)))
	# Scenery and glowing lights so each cave reads differently.
	var decor: Array = theme["decor"]
	for i in random.randi_range(10, 16):
		var cell: Vector2i = free_cell.call()
		var piece: int = decor[random.randi_range(0, decor.size() - 1)]
		var solid := 0.0 if piece in [Prop.Decor.BONES, Prop.Decor.RUBBLE, Prop.Decor.CANDLES] else 10.0
		var prop := Prop.create_decor(piece, cave.cell_position(cell) + Vector2(random.randf_range(-8, 8), random.randf_range(-8, 8)), solid)
		if piece in [Prop.Decor.LANTERN, Prop.Decor.CANDLES, Prop.Decor.BRAZIER]:
			prop.add_light(0.8, 1.3)
		cave.add_prop(prop)
	# The cave's walls: webs in the crannies, roots and ivy hanging from
	# above, chains in a lair; on the faces that look onto the floor.
	var faces: Array[Vector2i] = []
	for cell: Vector2i in cave.cells:
		if cave.cells[cell] == T.WALL and cave.cells.has(cell + Vector2i.DOWN) and cave.cells[cell + Vector2i.DOWN] != T.WALL \
				and not TerrainTiles.is_water(cave.cells[cell + Vector2i.DOWN]) and cell + Vector2i.DOWN != cave.entry:
			faces.append(cell)
	for i in mini(random.randi_range(5, 9), faces.size()):
		var at: Vector2i = faces.pop_at(random.randi_range(0, faces.size() - 1))
		var roll := random.randf()
		var piece: Prop.Decor = Prop.Decor.COBWEB if roll < 0.45 else Prop.Decor.CHAINS if lair and roll < 0.6 else Prop.Decor.IVY_WALL
		var hung := Prop.create_decor(piece, cave.cell_position(at + Vector2i.DOWN) + Vector2(0, -24), 0.0)
		hung.hits_left = 0
		hung.remove_from_group("breakables")
		cave.add_prop(hung)
	for i in random.randi_range(4, 7):
		var glow := PointLight2D.new()
		glow.texture = Prop.LIGHT
		glow.texture_scale = random.randf_range(1.4, 2.4)
		glow.energy = 0.55
		glow.color = theme["light"]
		glow.position = cave.cell_position(far[random.randi_range(0, far.size() - 1)]) - cave.position
		cave.add_child(glow)
	# Monsters: the theme's own, more in bigger caves, a few Elites.
	@warning_ignore("integer_division")
	var roomy := far.slice(0, far.size() * 2 / 3)
	var options: Array = (theme["monsters"] as Array).filter(func(id: String) -> bool: return EnemyDB.ENEMIES[id]["min_level"] <= level + 3)
	if options.is_empty():
		options = CAVE_MONSTERS.filter(func(id: String) -> bool: return EnemyDB.ENEMIES[id]["min_level"] <= level + 2)
	var count := roundi(random.randi_range(6, 9) * theme.get("count", 1.0) * (size.x * size.y) / 960.0)
	for i in count:
		var cell: Vector2i = roomy[random.randi_range(0, roomy.size() - 1)]
		var rank := Enemy.Rank.ELITE if random.randf() < 0.12 else Enemy.Rank.NORMAL
		cave.enemies.append(_spawner.spawn_at(cave.cell_position(cell), level, rank, options[random.randi_range(0, options.size() - 1)]))
	var chest_cell: Vector2i = far[0]
	_add_chest(cave, chest_cell, level, 2.0 if lair else 1.0, on_chest, cache_key)
	if lair:
		cave.enemies.append(_spawner.spawn_at(cave.cell_position(far[mini(3, far.size() - 1)]), level, Enemy.Rank.MINIBOSS, theme["boss"]))
	elif random.randf() < 0.3:
		# Some caves keep a Champion by their treasure instead.
		cave.enemies.append(_spawner.spawn_at(cave.cell_position(far[mini(2, far.size() - 1)]), level, Enemy.Rank.CHAMPION, options[random.randi_range(0, options.size() - 1)]))


## How a cave is laid out underground, rolled for each cave (a mine is
## always dug in galleries):
##   "chambers"  a few rounded chambers joined by winding tunnels
##   "winding"   one long passage snaking across, side passages off it
##               ending in pockets
##   "grand"     one great cavern, pillars of rock standing in it and
##               alcoves round its edge
##   "galleries" a dug mine: a straight main gallery, shafts off it each
##               ending in a small worked room
## Every cave comes in by a small mouth chamber low on the left.
const CAVE_LAYOUTS: Array[String] = ["chambers", "chambers", "winding", "grand"]


func _grow_cave(random: RandomNumberGenerator, size: Vector2i = CAVE_SIZE, layout: String = "") -> Dictionary:
	if layout == "":
		layout = CAVE_LAYOUTS[random.randi_range(0, CAVE_LAYOUTS.size() - 1)]
	var open: Dictionary = {}
	match layout:
		"winding":
			_carve_winding(open, random, size)
		"grand":
			_carve_grand(open, random, size)
		"galleries":
			_carve_galleries(open, random, size)
		_:
			_carve_chambers(open, random, size)
	# Worn rock, not a grid: the dug mine only chipped a little.
	_roughen(open, random, size, layout == "galleries")
	if layout == "grand":
		_raise_pillars(open, random, size)
	# Keep only the largest connected cavern so nothing is walled off.
	return _largest_region(open)


func _cave_inside(cell: Vector2i, size: Vector2i) -> bool:
	return cell.x >= 1 and cell.y >= 1 and cell.x < size.x - 1 and cell.y < size.y - 1


## Opens a rounded chamber: an ellipse whose edge wobbles in and out.
func _carve_blob(open: Dictionary, random: RandomNumberGenerator, size: Vector2i, center: Vector2, radius: Vector2) -> void:
	var wobble_a: float = random.randf_range(0.0, TAU)
	var wobble_b: float = random.randf_range(0.0, TAU)
	for y in range(floori(center.y - radius.y) - 2, ceili(center.y + radius.y) + 3):
		for x in range(floori(center.x - radius.x) - 2, ceili(center.x + radius.x) + 3):
			var cell := Vector2i(x, y)
			if not _cave_inside(cell, size):
				continue
			var off: Vector2 = (Vector2(cell) - center) / radius
			var angle: float = off.angle()
			var edge: float = 1.0 + 0.18 * sin(angle * 3.0 + wobble_a) + 0.1 * sin(angle * 5.0 + wobble_b)
			if off.length() <= edge:
				open[cell] = true


## Opens a square of floor `width` cells across at a cell.
func _cave_brush(open: Dictionary, size: Vector2i, cell: Vector2i, width: int) -> void:
	for dy in width:
		for dx in width:
			var at := cell + Vector2i(dx, dy)
			if _cave_inside(at, size):
				open[at] = true


## Opens a tunnel from one point to another, wandering off the straight
## line as it goes but always making way. At least two cells wide, so it
## stays joined through every turn.
func _carve_tunnel(open: Dictionary, random: RandomNumberGenerator, size: Vector2i, from: Vector2, to: Vector2, width: int) -> void:
	var at: Vector2 = from
	var steps := 0
	var limit: int = int(from.distance_to(to) * 3.0) + 20
	while at.distance_to(to) > 1.0 and steps < limit:
		var toward: Vector2 = (to - at).normalized()
		at += toward.rotated(random.randf_range(-0.9, 0.9))
		_cave_brush(open, size, Vector2i(at.round()), maxi(width, 2))
		steps += 1
	_cave_brush(open, size, Vector2i(to.round()), maxi(width, 2))


## Opens a rectangle of floor (a gallery, a shaft, a worked room).
func _cave_rect(open: Dictionary, size: Vector2i, rect: Rect2i) -> void:
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			var cell := Vector2i(x, y)
			if _cave_inside(cell, size):
				open[cell] = true


## Where every cave comes in: low on the left.
func _cave_mouth(size: Vector2i) -> Vector2:
	return Vector2(4.0, float(size.y) - 4.0)


func _carve_chambers(open: Dictionary, random: RandomNumberGenerator, size: Vector2i) -> void:
	var count: int = clampi(int(float(size.x * size.y) / 220.0), 3, 6)
	var centers: Array[Vector2] = [_cave_mouth(size)]
	var tries := 0
	while centers.size() < count and tries < 200:
		tries += 1
		var spot := Vector2(random.randf_range(6.0, float(size.x) - 6.0), random.randf_range(5.0, float(size.y) - 5.0))
		var apart := true
		for other: Vector2 in centers:
			if other.distance_to(spot) < 9.0:
				apart = false
				break
		if apart:
			centers.append(spot)
	for i in centers.size():
		var radius := Vector2(random.randf_range(3.0, 5.5), random.randf_range(2.5, 4.5))
		if i == 0:
			radius = Vector2(3.0, 2.5)
		_carve_blob(open, random, size, centers[i], radius)
	# Each chamber joins the nearest one already joined, and the last loops
	# back to the second, so there is more than one way round.
	var joined: Array[Vector2] = [centers[0]]
	for i in range(1, centers.size()):
		var best: Vector2 = joined[0]
		for other: Vector2 in joined:
			if other.distance_to(centers[i]) < best.distance_to(centers[i]):
				best = other
		_carve_tunnel(open, random, size, best, centers[i], 2)
		joined.append(centers[i])
	if centers.size() > 3:
		_carve_tunnel(open, random, size, centers[centers.size() - 1], centers[1], 2)


func _carve_winding(open: Dictionary, random: RandomNumberGenerator, size: Vector2i) -> void:
	var segments := 5
	var phase: float = random.randf_range(0.0, TAU)
	var points: Array[Vector2] = [_cave_mouth(size)]
	for i in range(1, segments + 1):
		var x: float = lerpf(4.0, float(size.x) - 5.0, float(i) / segments)
		var y: float = float(size.y) * 0.5 + sin(float(i) * 1.3 + phase) * float(size.y) * 0.3
		points.append(Vector2(x, clampf(y, 3.0, float(size.y) - 4.0)))
	_carve_blob(open, random, size, points[0], Vector2(3.0, 2.5))
	for i in segments:
		_carve_tunnel(open, random, size, points[i], points[i + 1], 3)
	# Wider bends here and there.
	for k in 2:
		_carve_blob(open, random, size, points[random.randi_range(1, segments)], Vector2(3.5, 3.0))
	# Side passages off it, each ending in a pocket.
	for k in random.randi_range(2, 4):
		var from: Vector2 = points[random.randi_range(1, segments - 1)]
		var to := Vector2(clampf(from.x + random.randf_range(-8.0, 8.0), 4.0, float(size.x) - 5.0), clampf(from.y + (8.0 if random.randf() < 0.5 else -8.0), 3.0, float(size.y) - 4.0))
		_carve_tunnel(open, random, size, from, to, 2)
		_carve_blob(open, random, size, to, Vector2(random.randf_range(2.0, 3.5), random.randf_range(2.0, 3.0)))


func _carve_grand(open: Dictionary, random: RandomNumberGenerator, size: Vector2i) -> void:
	var middle: Vector2 = Vector2(size) / 2.0
	_carve_blob(open, random, size, middle, Vector2(float(size.x) * 0.36, float(size.y) * 0.34))
	# Alcoves round its edge.
	for k in random.randi_range(3, 5):
		var angle: float = random.randf() * TAU
		var spot: Vector2 = middle + Vector2(cos(angle) * float(size.x) * 0.38, sin(angle) * float(size.y) * 0.36)
		_carve_blob(open, random, size, spot, Vector2(random.randf_range(2.0, 3.5), random.randf_range(2.0, 3.0)))
	# The mouth, and a short passage from it into the cavern.
	var mouth: Vector2 = _cave_mouth(size)
	_carve_blob(open, random, size, mouth, Vector2(3.0, 2.5))
	_carve_tunnel(open, random, size, mouth, middle, 2)


func _carve_galleries(open: Dictionary, random: RandomNumberGenerator, size: Vector2i) -> void:
	var row: int = int(float(size.y) * 0.55)
	# The main gallery, straight across.
	_cave_rect(open, size, Rect2i(2, row - 1, size.x - 4, 3))
	# Shafts up and down off it, each ending in a small worked room.
	var x: int = random.randi_range(6, 9)
	while x < size.x - 6:
		var up: bool = random.randf() < 0.5
		var length: int = random.randi_range(4, 8)
		var end_y: int = maxi(row - 1 - length, 2) if up else mini(row + 1 + length, size.y - 4)
		_cave_rect(open, size, Rect2i(x, mini(end_y, row), 2, absi(row - end_y) + 1))
		_cave_rect(open, size, Rect2i(x - 2, end_y - 1, 6, 4))
		x += random.randi_range(6, 9)
	# The way in: a drift up from the mouth.
	var mouth := Vector2i(_cave_mouth(size).round())
	_cave_rect(open, size, Rect2i(mouth.x - 2, mini(row, mouth.y - 1), 4, absi(mouth.y - row) + 2))


## Chips at the walls, then smooths them, so they read as worn rock and
## not as a grid. `light`: only a few chips (a mine's walls were dug).
func _roughen(open: Dictionary, random: RandomNumberGenerator, size: Vector2i, light: bool) -> void:
	var edge: Array[Vector2i] = []
	for cell: Vector2i in open:
		for step: Vector2i in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
			var near: Vector2i = cell + step
			if not open.has(near) and _cave_inside(near, size):
				edge.append(near)
	for near: Vector2i in edge:
		if random.randf() < (0.12 if light else 0.35):
			open[near] = true
	if light:
		return
	for pass_index in 2:
		var next: Dictionary = {}
		for y in size.y:
			for x in size.x:
				var cell := Vector2i(x, y)
				if not _cave_inside(cell, size):
					continue
				var walls := 0
				for dy in range(-1, 2):
					for dx in range(-1, 2):
						if not open.has(cell + Vector2i(dx, dy)):
							walls += 1
				if (open.has(cell) and walls < 6) or (not open.has(cell) and walls < 4):
					next[cell] = true
		open.clear()
		open.merge(next)


## Pillars of rock standing in a great cavern, one or two cells across.
func _raise_pillars(open: Dictionary, random: RandomNumberGenerator, size: Vector2i) -> void:
	var middle: Vector2 = Vector2(size) / 2.0
	for k in random.randi_range(3, 6):
		var spot: Vector2 = middle + Vector2(random.randf_range(-0.25, 0.25) * float(size.x), random.randf_range(-0.22, 0.22) * float(size.y))
		var cell := Vector2i(spot.round())
		var across: int = 2 if random.randf() < 0.4 else 1
		for dy in across:
			for dx in across:
				open.erase(cell + Vector2i(dx, dy))


func _largest_region(open: Dictionary) -> Dictionary:
	var best := {}
	var seen := {}
	for start: Vector2i in open:
		if seen.has(start):
			continue
		var region := {}
		var queue: Array[Vector2i] = [start]
		seen[start] = true
		while not queue.is_empty():
			var cell: Vector2i = queue.pop_back()
			region[cell] = true
			for step: Vector2i in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
				var near := cell + step
				if open.has(near) and not seen.has(near):
					seen[near] = true
					queue.append(near)
		if region.size() > best.size():
			best = region
	return best


# --- dungeons

const DUNGEON_ROOM := Vector2i(13, 11)
const DUNGEON_BOSS_ROOM := Vector2i(19, 15)
const DUNGEON_SPACING := 24


## A crypt of rooms joined by corridors. Each room's monsters must fall to
## earn a key; each corridor has a locked door. Traps line the rooms, and
## a world boss waits in the last, largest room.
func enter_dungeon(dungeon_seed: int, level: int, boss_id: String, on_cleared: Callable) -> void:
	if not Unlocks.allow(_player, "dungeons"):
		return
	var random := RandomNumberGenerator.new()
	random.seed = dungeon_seed
	_choose_origin()
	var crypt := Room.new()
	crypt.wall_style = "stone"
	crypt.gloom = 0.85
	crypt.title = "Crypt of %s" % (BossDB.BOSSES[boss_id]["name"] as String).trim_prefix("The ")
	# A wandering line of rooms on a grid.
	var count := random.randi_range(4, 6)
	var grid: Array[Vector2i] = [Vector2i.ZERO]
	var steps: Array[Vector2i] = [Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN, Vector2i.RIGHT]
	while grid.size() < count:
		var next: Vector2i = grid[-1] + steps[random.randi_range(0, steps.size() - 1)]
		if not next in grid:
			grid.append(next)
	var rects: Array[Rect2i] = []
	for index in grid.size():
		var size := DUNGEON_BOSS_ROOM if index == grid.size() - 1 else DUNGEON_ROOM
		var center := grid[index] * DUNGEON_SPACING
		@warning_ignore("integer_division")
		rects.append(Rect2i(center - size / 2, size))
	var floor_cells := {}
	for rect in rects:
		for y in range(rect.position.y, rect.end.y):
			for x in range(rect.position.x, rect.end.x):
				floor_cells[Vector2i(x, y)] = T.CAVE_FLOOR
	# Corridors, three wide, from room centre to room centre.
	var corridors: Array = []
	for index in grid.size() - 1:
		var a := rects[index].get_center()
		var b := rects[index + 1].get_center()
		var path: Array[Vector2i] = []
		var at := a
		while at != b:
			at += Vector2i(signi(b.x - at.x), 0) if at.x != b.x else Vector2i(0, signi(b.y - at.y))
			path.append(at)
		var outside: Array[Vector2i] = []
		for cell in path:
			for k in range(-1, 2):
				var wide := cell + (Vector2i(0, k) if b.x != a.x else Vector2i(k, 0))
				if not floor_cells.has(wide):
					floor_cells[wide] = T.PATH
					outside.append(wide)
		corridors.append(outside)
	# Every room between the first and the last takes a shape of its own.
	for index in range(1, rects.size() - 1):
		RoomEvents.shape(floor_cells, rects[index], random, T.CAVE_FLOOR)
	for cell: Vector2i in floor_cells.keys():
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				var near := cell + Vector2i(dx, dy)
				if not floor_cells.has(near):
					crypt.cells[near] = T.WALL
	for cell: Vector2i in floor_cells:
		crypt.cells[cell] = floor_cells[cell]
	crypt.entry = rects[0].get_center() + Vector2i(0, 3)
	# Lock each corridor at its middle.
	var door_cells: Array = []
	for outside: Array in corridors:
		var middle: Array[Vector2i] = []
		if not outside.is_empty():
			@warning_ignore("integer_division")
			var mid: Vector2i = outside[outside.size() / 2]
			for cell: Vector2i in outside:
				if (cell - mid).length() <= 1.5:
					middle.append(cell)
					crypt.cells[cell] = T.WALL
		door_cells.append(middle)
	crypt.build(_world.tile_set())
	enter(crypt)
	crypt.add_prop(Prop.create(Prop.Art.LADDER, crypt.cell_position(crypt.entry) + Vector2(0, -30), 0.0, "Climb out", func(_p: Player) -> void: leave()))
	var dungeon := Dungeon.new()
	dungeon.setup(crypt, _player, self)
	dungeon.boss_id = boss_id
	dungeon.level = level
	dungeon.on_cleared = on_cleared
	crypt.add_child(dungeon)
	for index in door_cells.size():
		var cells: Array = door_cells[index]
		if cells.is_empty():
			continue
		var middle := Vector2.ZERO
		for cell: Vector2i in cells:
			middle += crypt.cell_position(cell)
		middle /= cells.size()
		var door := Prop.create(Prop.Art.DOOR, middle + Vector2(0, 10), 0.0, "Unlock the door (uses a Dungeon Key)", dungeon.try_door.bind(index))
		door.reach = 90.0
		crypt.add_prop(door)
		dungeon.doors.append({"cells": cells, "prop": door, "open": false})
	# Rooms: monsters, traps, scenery.
	var options := CAVE_MONSTERS.filter(func(id: String) -> bool: return EnemyDB.ENEMIES[id]["min_level"] <= level + 3)
	var trap_damage := 6.0 + level * 1.6
	for index in rects.size():
		var rect := rects[index]
		var info := {"rect": rect, "enemies": [], "cleared": false}
		var last := index == rects.size() - 1
		var inner := Rect2i(rect.position + Vector2i(2, 2), rect.size - Vector2i(4, 4))
		var spot := func() -> Vector2i:
			# Never in a pillar, a heap of rubble or the black water.
			var cell := inner.position + Vector2i(random.randi_range(0, inner.size.x - 1), random.randi_range(0, inner.size.y - 1))
			for attempt in 10:
				if crypt.is_floor(cell) and crypt.cells[cell] != T.DEEP_WATER:
					break
				cell = inner.position + Vector2i(random.randi_range(0, inner.size.x - 1), random.randi_range(0, inner.size.y - 1))
			return cell
		if last:
			var boss: Enemy = _spawner.enemy_scene.instantiate()
			boss.boss_id = boss_id
			boss.position = crypt.cell_position(rect.get_center() + Vector2i(0, -2))
			boss.target = _player
			boss.configure(level + 2, Enemy.Rank.BOSS, BossDB.BOSSES[boss_id]["monster"])
			boss.wants_minion.connect(func(from: Enemy) -> void:
				var add := _spawner.spawn_at(from.global_position + Vector2.from_angle(randf() * TAU) * 70.0, from.level, Enemy.Rank.NORMAL, from.enemy_id)
				crypt.enemies.append(add)
			)
			_spawner.add_child(boss)
			info["enemies"].append(boss)
			crypt.enemies.append(boss)
			BossChamber.seal(crypt, rect, boss, _player, BossDB.BOSSES[boss_id]["color"])
			for corner: Vector2i in [Vector2i(1, 1), Vector2i(rect.size.x - 2, 1), Vector2i(1, rect.size.y - 2), Vector2i(rect.size.x - 2, rect.size.y - 2)]:
				var brazier := Prop.create_decor(Prop.Decor.BRAZIER, crypt.cell_position(rect.position + corner), 10.0)
				brazier.add_light(1.0, 2.0)
				crypt.add_prop(brazier)
		elif index > 0:
			for i in random.randi_range(4, 6):
				var rank := Enemy.Rank.ELITE if random.randf() < 0.15 else Enemy.Rank.NORMAL
				var enemy := _spawner.spawn_at(crypt.cell_position(spot.call()), level, rank, options[random.randi_range(0, options.size() - 1)])
				info["enemies"].append(enemy)
				crypt.enemies.append(enemy)
			RoomEvents.dress(self, crypt, rect, info["enemies"], level, random, _spawner, _player)
			for i in random.randi_range(2, 4):
				var kind: String = ["spikes", "spikes", "flame"][random.randi_range(0, 2)]
				crypt.add_child(_trap(kind, crypt.cell_position(spot.call()) - crypt.position, trap_damage, level))
			if random.randf() < 0.6:
				var arrow := _trap("arrows", crypt.cell_position(Vector2i(rect.position.x, rect.get_center().y + random.randi_range(-3, 3))) - crypt.position, trap_damage, level)
				arrow.direction = Vector2.RIGHT
				arrow.reach = rect.size.x * TerrainTiles.TILE_SIZE
				crypt.add_child(arrow)
		else:
			# The first room is quiet: a key waits on a pedestal.
			var pedestal := Prop.create_decor(Prop.Decor.STONE_PEDESTAL, crypt.cell_position(rect.get_center() + Vector2i(0, -3)), 10.0, "Take the old key", func(p: Player) -> void:
				if not info["cleared"]:
					info["cleared"] = true
					p.inventory.add(Item.create("dungeon_key"))
					Events.announcement.emit("A DUNGEON KEY", "It will open the first door")
			)
			crypt.add_prop(pedestal)
		for i in random.randi_range(3, 6):
			var piece: int = [Prop.Decor.BONES, Prop.Decor.RUBBLE, Prop.Decor.CANDLES, Prop.Decor.STATUE, Prop.Decor.BANNER][random.randi_range(0, 4)]
			var decor := Prop.create_decor(piece, crypt.cell_position(rect.position + Vector2i(random.randi_range(1, rect.size.x - 2), 1 if random.randf() < 0.5 else rect.size.y - 2)), 0.0 if piece in [Prop.Decor.BONES, Prop.Decor.RUBBLE, Prop.Decor.CANDLES] else 10.0)
			if piece == Prop.Decor.CANDLES:
				decor.add_light(0.7, 1.2)
			crypt.add_prop(decor)
		if not last and index > 0 and random.randf() < 0.5:
			_add_chest(crypt, rect.position + Vector2i(rect.size.x - 2, 1), level, 1.5, func() -> void: pass)
		_dress_crypt_room(crypt, rect, random)
		dungeon.rooms.append(info)


## A Heart Rift: the dungeon's line of rooms, but open (no keys or doors),
## more crowded, every monster carrying the week's affixes, and the week's
## boss in the last room. A RiftRun keeps the clock.
func enter_rift(rift_seed: int, level: int, boss_id: String, affixes: Array[String], rifts: HeartRift) -> void:
	if not Unlocks.allow(_player, "heart_rift"):
		return
	var random := RandomNumberGenerator.new()
	random.seed = rift_seed
	_choose_origin()
	var rift := Room.new()
	rift.wall_style = "stone"
	rift.gloom = 0.9
	rift.title = "Heart Rift, depth %d" % rifts.depth
	var count := random.randi_range(4, 5)
	var grid: Array[Vector2i] = [Vector2i.ZERO]
	var steps: Array[Vector2i] = [Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN, Vector2i.RIGHT]
	while grid.size() < count:
		var next: Vector2i = grid[-1] + steps[random.randi_range(0, steps.size() - 1)]
		if not next in grid:
			grid.append(next)
	var rects: Array[Rect2i] = []
	for index in grid.size():
		var size := DUNGEON_BOSS_ROOM if index == grid.size() - 1 else DUNGEON_ROOM
		@warning_ignore("integer_division")
		rects.append(Rect2i(grid[index] * DUNGEON_SPACING - size / 2, size))
	var floor_cells := {}
	for rect in rects:
		for y in range(rect.position.y, rect.end.y):
			for x in range(rect.position.x, rect.end.x):
				floor_cells[Vector2i(x, y)] = T.VOIDSCAR if random.randf() < 0.12 else T.CAVE_FLOOR
	for index in grid.size() - 1:
		var a := rects[index].get_center()
		var b := rects[index + 1].get_center()
		var at := a
		while at != b:
			at += Vector2i(signi(b.x - at.x), 0) if at.x != b.x else Vector2i(0, signi(b.y - at.y))
			for k in range(-1, 2):
				var wide := at + (Vector2i(0, k) if b.x != a.x else Vector2i(k, 0))
				if not floor_cells.has(wide):
					floor_cells[wide] = T.PATH
	for index in range(1, rects.size() - 1):
		RoomEvents.shape(floor_cells, rects[index], random, T.CAVE_FLOOR)
	for cell: Vector2i in floor_cells.keys():
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				if not floor_cells.has(cell + Vector2i(dx, dy)):
					rift.cells[cell + Vector2i(dx, dy)] = T.WALL
	for cell: Vector2i in floor_cells:
		rift.cells[cell] = floor_cells[cell]
	rift.entry = rects[0].get_center() + Vector2i(0, 3)
	rift.build(_world.tile_set())
	enter(rift)
	rift.add_prop(Prop.create(Prop.Art.PORTAL, rift.cell_position(rift.entry) + Vector2(0, -30), 0.0, "Give up and leave the rift", func(_p: Player) -> void: leave()))
	var monsters: Array[String] = []
	for affix in affixes:
		if not HeartRift.PLAYER_AFFIXES.has(affix):
			monsters.append(affix)
	_spawner.forced_modifiers = monsters
	var run := RiftRun.new()
	run.setup(rift, _player, self, rifts)
	run.level = level
	run.boss_id = boss_id
	run.affixes = affixes
	run.limit = HeartRift.time_limit(rects.size())
	var options := CAVE_MONSTERS.filter(func(id: String) -> bool: return EnemyDB.ENEMIES[id]["min_level"] <= level + 3)
	for index in rects.size():
		var rect := rects[index]
		var info := {"rect": rect, "enemies": []}
		var inner := Rect2i(rect.position + Vector2i(2, 2), rect.size - Vector2i(4, 4))
		if index == rects.size() - 1:
			var boss: Enemy = _spawner.enemy_scene.instantiate()
			boss.boss_id = boss_id
			boss.position = rift.cell_position(rect.get_center() + Vector2i(0, -2))
			boss.target = _player
			boss.extra_modifiers = monsters.duplicate()
			boss.configure(level + 2, Enemy.Rank.BOSS, BossDB.BOSSES[boss_id]["monster"])
			_spawner.add_child(boss)
			info["enemies"].append(boss)
			rift.enemies.append(boss)
			run.boss = boss
			BossChamber.seal(rift, rect, boss, _player, BossDB.BOSSES[boss_id]["color"])
		elif index > 0:
			for i in random.randi_range(6, 8):
				var cell := inner.position + Vector2i(random.randi_range(0, inner.size.x - 1), random.randi_range(0, inner.size.y - 1))
				for attempt in 10:
					if rift.is_floor(cell) and rift.cells[cell] != T.DEEP_WATER:
						break
					cell = inner.position + Vector2i(random.randi_range(0, inner.size.x - 1), random.randi_range(0, inner.size.y - 1))
				var rank := Enemy.Rank.ELITE if random.randf() < 0.25 else Enemy.Rank.NORMAL
				var enemy := _spawner.spawn_at(rift.cell_position(cell), level, rank, options[random.randi_range(0, options.size() - 1)])
				info["enemies"].append(enemy)
				rift.enemies.append(enemy)
			RoomEvents.dress(self, rift, rect, info["enemies"], level, random, _spawner, _player)
		for i in random.randi_range(2, 4):
			var crystal := Prop.create_decor(Prop.Decor.STONE_SHARD, rift.cell_position(rect.position + Vector2i(random.randi_range(1, rect.size.x - 2), 1 if random.randf() < 0.5 else rect.size.y - 2)), 10.0)
			crystal.sprite().modulate = Color(0.9, 0.72, 0.74)
			crystal.add_light(0.7, 1.3, Color(1.0, 0.35, 0.45))
			rift.add_prop(crystal)
		run.rooms.append(info)
	rift.add_child(run)
	Events.announcement.emit("HEART RIFT", "Depth %d  ·  %s  ·  %s to close it" % [rifts.depth, ", ".join(affixes.map(func(a: String) -> String: return HeartRift.affix_name(a))), RaceCourse.clock_text(run.limit)])


## A floor of the Heartdeep: a line of open rooms in the floor's own land
## (a cave theme that changes every few floors), crowded with that land's
## monsters, more and stronger the deeper it is. Every fifth floor a
## guardian waits in the last room; every tenth, a world boss fills it.
## A DeepRun watches the floor and opens the stairs down when it is clear.
func enter_deep(at_floor: int, run_seed: int, level: int, deep: HeartDeep) -> void:
	var random := RandomNumberGenerator.new()
	random.seed = hash([run_seed, at_floor])
	_choose_origin()
	var theme_key := HeartDeep.theme(run_seed, at_floor)
	var land: Dictionary = CAVE_THEMES[theme_key]
	var boss_floor := HeartDeep.is_boss_floor(at_floor)
	var guardian_floor := HeartDeep.is_guardian_floor(at_floor)
	var deep_room := Room.new()
	deep_room.wall_style = "void" if theme_key == "void" else "rock"
	deep_room.gloom = minf(0.9 + 0.002 * at_floor, 0.97)
	deep_room.title = "The Heartdeep, floor %d" % at_floor
	# More rooms further down; a boss floor is the landing and the throne.
	@warning_ignore("integer_division")
	var count := 2 if boss_floor else mini(3 + at_floor / 15, 5)
	var grid: Array[Vector2i] = [Vector2i.ZERO]
	var steps: Array[Vector2i] = [Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN, Vector2i.RIGHT]
	while grid.size() < count:
		var next: Vector2i = grid[-1] + steps[random.randi_range(0, steps.size() - 1)]
		if not next in grid:
			grid.append(next)
	var rects: Array[Rect2i] = []
	for index in grid.size():
		var big := index == grid.size() - 1 and (boss_floor or guardian_floor)
		var size := DUNGEON_BOSS_ROOM if big else DUNGEON_ROOM
		@warning_ignore("integer_division")
		rects.append(Rect2i(grid[index] * DUNGEON_SPACING - size / 2, size))
	var ground: int = land["floor"]
	var floor_cells := {}
	for rect in rects:
		for y in range(rect.position.y, rect.end.y):
			for x in range(rect.position.x, rect.end.x):
				floor_cells[Vector2i(x, y)] = ground if ground == T.CAVE_FLOOR or random.randf() < 0.9 else T.CAVE_FLOOR
	for index in grid.size() - 1:
		var a := rects[index].get_center()
		var b := rects[index + 1].get_center()
		var at := a
		while at != b:
			at += Vector2i(signi(b.x - at.x), 0) if at.x != b.x else Vector2i(0, signi(b.y - at.y))
			for k in range(-1, 2):
				var wide := at + (Vector2i(0, k) if b.x != a.x else Vector2i(k, 0))
				if not floor_cells.has(wide):
					floor_cells[wide] = T.CAVE_FLOOR
	for index in range(1, rects.size() - 1):
		RoomEvents.shape(floor_cells, rects[index], random, ground)
	for cell: Vector2i in floor_cells.keys():
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				if not floor_cells.has(cell + Vector2i(dx, dy)):
					deep_room.cells[cell + Vector2i(dx, dy)] = T.WALL
	for cell: Vector2i in floor_cells:
		deep_room.cells[cell] = floor_cells[cell]
	deep_room.entry = rects[0].get_center() + Vector2i(0, 3)
	deep_room.build(_world.tile_set())
	enter(deep_room)
	deep_room.add_prop(Prop.create(Prop.Art.PORTAL, deep_room.cell_position(deep_room.entry) + Vector2(0, -30), 0.0, "Climb out of the Heartdeep", func(_p: Player) -> void: leave()))
	var affixes := HeartDeep.affixes(run_seed, at_floor)
	var run := DeepRun.new()
	run.setup(deep_room, _player, deep)
	run.at_floor = at_floor
	run.level = level
	# The land's own monsters, and the deep's cave dwellers under them.
	var options: Array = (land["monsters"] as Array).filter(func(id: String) -> bool: return EnemyDB.ENEMIES.has(id))
	for id: String in CAVE_MONSTERS:
		if EnemyDB.ENEMIES.has(id) and int(EnemyDB.ENEMIES[id]["min_level"]) <= level + 3 and not id in options:
			options.append(id)
	var elite_chance := minf(0.2 + 0.01 * at_floor, 0.6)
	var champion_chance := minf(0.05 + 0.005 * at_floor, 0.25) if at_floor >= 10 else 0.0
	for index in rects.size():
		var rect := rects[index]
		var info := {"rect": rect, "enemies": []}
		var inner := Rect2i(rect.position + Vector2i(2, 2), rect.size - Vector2i(4, 4))
		var last := index == rects.size() - 1
		if last and boss_floor:
			var boss_id := HeartDeep.boss_of(run_seed, at_floor)
			var boss: Enemy = _spawner.enemy_scene.instantiate()
			boss.boss_id = boss_id
			boss.position = deep_room.cell_position(rect.get_center() + Vector2i(0, -2))
			boss.target = _player
			boss.extra_modifiers = affixes.duplicate()
			boss.configure(level + 4, Enemy.Rank.BOSS, BossDB.BOSSES[boss_id]["monster"])
			_spawner.add_child(boss)
			info["enemies"].append(boss)
			deep_room.enemies.append(boss)
			run.boss = boss
			run.boss_id = boss_id
			BossChamber.seal(deep_room, rect, boss, _player, BossDB.BOSSES[boss_id]["color"])
		elif index > 0:
			@warning_ignore("integer_division")
			var crowd := mini(6 + at_floor / 4, 14)
			for i in random.randi_range(crowd - 1, crowd + 1):
				var cell := inner.position + Vector2i(random.randi_range(0, inner.size.x - 1), random.randi_range(0, inner.size.y - 1))
				for attempt in 10:
					if deep_room.is_floor(cell) and deep_room.cells[cell] != T.DEEP_WATER:
						break
					cell = inner.position + Vector2i(random.randi_range(0, inner.size.x - 1), random.randi_range(0, inner.size.y - 1))
				var roll := random.randf()
				var rank: Enemy.Rank = Enemy.Rank.NORMAL
				if roll < champion_chance:
					rank = Enemy.Rank.CHAMPION
				elif roll < champion_chance + elite_chance:
					rank = Enemy.Rank.ELITE
				var enemy := _spawner.spawn_at(deep_room.cell_position(cell), level, rank, options[random.randi_range(0, options.size() - 1)])
				info["enemies"].append(enemy)
				deep_room.enemies.append(enemy)
			if last and guardian_floor:
				# The guardian: the land's own champion, grown huge.
				var guardian := _spawner.spawn_at(deep_room.cell_position(rect.get_center() + Vector2i(0, -2)), level + 2, Enemy.Rank.MINIBOSS, str(land["boss"]))
				info["enemies"].append(guardian)
				deep_room.enemies.append(guardian)
			else:
				RoomEvents.dress(self, deep_room, rect, info["enemies"], level, random, _spawner, _player)
		for i in random.randi_range(2, 4):
			var crystal := Prop.create_decor(Prop.Decor.STONE_SHARD, deep_room.cell_position(rect.position + Vector2i(random.randi_range(1, rect.size.x - 2), 1 if random.randf() < 0.5 else rect.size.y - 2)), 10.0)
			crystal.sprite().modulate = Color(0.9, 0.72, 0.74)
			crystal.add_light(0.7, 1.3, land["light"])
			deep_room.add_prop(crystal)
		run.rooms.append(info)
	deep_room.add_child(run)
	var below := "%s  ·  monster level %d" % [land["title"], level]
	if not affixes.is_empty():
		below += "  ·  " + ", ".join(affixes.map(func(a: String) -> String: return HeartRift.affix_name(a)))
	if boss_floor:
		below += "  ·  %s waits" % BossDB.BOSSES[run.boss_id]["name"]
	elif guardian_floor:
		below += "  ·  a guardian waits"
	Events.announcement.emit("THE HEARTDEEP, FLOOR %d" % at_floor, below)


func _trap(kind: String, at: Vector2, damage: float, level: int) -> Trap:
	return Trap.create(kind, at, _player, damage, level)


# --- void arenas

## One round room and a number of waves. `on_cleared` runs when the last
## wave falls, and the way out opens.
func enter_arena(arena_seed: int, level: int, on_cleared: Callable) -> void:
	if not Unlocks.allow(_player, "dungeons"):
		return
	var random := RandomNumberGenerator.new()
	random.seed = arena_seed
	_choose_origin()
	var arena := Room.new()
	arena.wall_style = "void"
	arena.gloom = 0.45
	arena.title = "The Void"
	for y in range(-ARENA_RADIUS - 1, ARENA_RADIUS + 2):
		for x in range(-ARENA_RADIUS - 1, ARENA_RADIUS + 2):
			var distance := Vector2(x, y).length()
			if distance <= ARENA_RADIUS + 1.5:
				arena.cells[Vector2i(x, y)] = T.VOIDSCAR if distance <= ARENA_RADIUS else T.WALL
	arena.entry = Vector2i(0, ARENA_RADIUS - 2)
	arena.build(_world.tile_set())
	enter(arena)
	_waves_total = random.randi_range(2, 6)
	_wave = 0
	_arena_level = level
	_next_wave_in = 2.0
	_on_cleared = on_cleared


func _physics_process(delta: float) -> void:
	if room == null or _waves_total == 0 or _player.is_dead():
		return
	if _next_wave_in >= 0.0:
		_next_wave_in -= delta
		if _next_wave_in < 0.0:
			_start_wave()
		return
	if room.living_enemies() > 0:
		return
	if _wave < _waves_total:
		_next_wave_in = 2.5
		return
	# Every wave is down: pay out and open the way back.
	_waves_total = 0
	Events.announcement.emit("THE VOID IS QUIET", "A way out has opened")
	_add_chest(room, Vector2i.ZERO, _arena_level, 2.5, Callable())
	room.add_prop(Prop.create(Prop.Art.PORTAL, room.cell_position(room.entry), 0.0, "Step back through", func(_p: Player) -> void: leave()))
	if _on_cleared.is_valid():
		_on_cleared.call()
		Events.codex_event.emit("portals", 1)


func _start_wave() -> void:
	_wave += 1
	Events.announcement.emit("WAVE %d OF %d" % [_wave, _waves_total], "")
	var options := VOID_MONSTERS.filter(func(id: String) -> bool: return EnemyDB.ENEMIES[id]["min_level"] <= _arena_level + 3)
	var count := 3 + _wave
	for i in count:
		var spot := Vector2.from_angle(TAU * i / count + _wave) * (ARENA_RADIUS - 2) * TerrainTiles.TILE_SIZE
		# The last wave is led by an Elite.
		var rank := Enemy.Rank.ELITE if _wave == _waves_total and i == 0 else Enemy.Rank.NORMAL
		var enemy := _spawner.spawn_at(Room.ORIGIN + spot + Vector2(22, 22), _arena_level, rank, options.pick_random())
		RingBurst.spawn(room, enemy.global_position, Color(0.75, 0.55, 1.0), 50.0)
		room.enemies.append(enemy)
	if _wave == _waves_total:
		_spawn_wave_boss()


## The last wave of a void portal is led by one of the world's bosses,
## pulled through the tear. Its treasure joins the arena's chest.
func _spawn_wave_boss() -> void:
	var ids: Array = BossDB.summonable()
	var boss_id: String = ids[randi() % ids.size()]
	var data: Dictionary = BossDB.BOSSES[boss_id]
	var boss: Enemy = _spawner.enemy_scene.instantiate()
	boss.boss_id = boss_id
	boss.position = Room.ORIGIN + Vector2(22, 22 - 3.0 * TerrainTiles.TILE_SIZE)
	boss.target = _player
	boss.configure(_arena_level + 2, Enemy.Rank.BOSS, data["monster"])
	boss.wants_minion.connect(func(from: Enemy) -> void:
		if room:
			room.enemies.append(_spawner.spawn_at(from.global_position + Vector2.from_angle(randf() * TAU) * 70.0, from.level, Enemy.Rank.NORMAL, from.enemy_id))
	)
	_spawner.add_child(boss)
	room.enemies.append(boss)
	RingBurst.spawn(room, boss.global_position, data["color"], 120.0)
	LightPillar.spawn(room, boss.global_position, data["color"])
	Events.announcement.emit("%s COMES THROUGH" % (data["name"] as String).to_upper(), "The last wave")
	var level := _arena_level
	boss.died.connect(func(_enemy: Enemy) -> void:
		if room == null:
			return
		Events.boss_defeated.emit(boss_id)
		var recipient := _enemy.net_last_peer if _enemy.net_last_peer != 0 else Net.my_id()
		for saved: Dictionary in BossDB.drops(boss_id, level + 2, _player):
			var item := Item.from_dict(saved)
			if item:
				_loot.drop_item(item, _enemy.global_position + Vector2(randf_range(-40, 40), randf_range(-30, 30)), recipient)
	)


## The walls of a crypt room: torches in iron sconces along the far wall,
## webs sagging in its corners, and a carved relief or hanging chains.
func _dress_crypt_room(crypt: Room, rect: Rect2i, random: RandomNumberGenerator) -> void:
	var on_wall := func(decor: Prop.Decor, x: int) -> Prop:
		var piece := Prop.create_decor(decor, crypt.cell_position(Vector2i(x, rect.position.y)) + Vector2(0, -24), 0.0)
		piece.hits_left = 0
		piece.remove_from_group("breakables")
		crypt.add_prop(piece)
		return piece
	for x in range(rect.position.x + 2, rect.end.x - 1, 4):
		if x == rect.get_center().x:
			continue
		on_wall.call(Prop.Decor.WALL_TORCH, x).add_light(0.8, 1.7)
	on_wall.call(Prop.Decor.COBWEB, rect.position.x)
	if random.randf() < 0.6:
		on_wall.call(Prop.Decor.COBWEB, rect.end.x - 1)
	var roll := random.randf()
	if roll < 0.45:
		on_wall.call(Prop.Decor.WALL_CARVING, rect.get_center().x)
	elif roll < 0.75:
		on_wall.call(Prop.Decor.CHAINS, rect.get_center().x)
	else:
		on_wall.call(Prop.Decor.IVY_WALL, rect.get_center().x)


# --- boss arenas

## Steps into a world boss's colosseum (BossArena) and wakes its master
## there: one against one. `on_won` is called with the arena when it falls.
func enter_boss_arena(boss_id: String, level: int, on_won: Callable) -> BossArena:
	_choose_origin()
	var data: Dictionary = BossDB.BOSSES[boss_id]
	var boss: Enemy = _spawner.enemy_scene.instantiate()
	boss.boss_id = boss_id
	boss.target = _player
	boss.configure(level, Enemy.Rank.BOSS, data["monster"])
	var arena := BossArena.make(self, boss_id, boss, _player, _world.tile_set())
	enter(arena.room)
	boss.wants_minion.connect(func(from: Enemy) -> void:
		if room:
			room.enemies.append(_spawner.spawn_at(from.global_position + Vector2.from_angle(randf() * TAU) * 70.0, from.level, Enemy.Rank.NORMAL, from.enemy_id))
	)
	_spawner.add_child(boss)
	room.enemies.append(boss)
	if on_won.is_valid():
		arena.won.connect(func() -> void: on_won.call(arena))
	return arena


## Down to the Heart: its chamber (a BossArena built for it) and the last
## fight, run by HeartChamber.
func enter_heart_chamber(player: Player) -> HeartChamber:
	_choose_origin()
	var level := maxi(player.leveling.level, HeartChamber.LEVEL) + 3
	var heart: Enemy = _spawner.enemy_scene.instantiate()
	heart.boss_id = "the_heart"
	heart.target = _player
	heart.configure(level, Enemy.Rank.BOSS, BossDB.BOSSES["the_heart"]["monster"])
	var arena := BossArena.make(self, "the_heart", heart, _player, _world.tile_set())
	arena.room.title = "The Heart Chamber"
	enter(arena.room)
	_spawner.add_child(heart)
	room.enemies.append(heart)
	var fight := HeartChamber.new()
	fight.setup(self, arena, heart, _player, level)
	arena.room.add_child(fight)
	return fight


## A fresh enemy, not yet in the world: set it up, then add_room_enemy.
func make_enemy() -> Enemy:
	return _spawner.enemy_scene.instantiate()


## Puts a made enemy into the room the player is in.
func add_room_enemy(enemy: Enemy) -> void:
	_spawner.add_child(enemy)
	if room:
		room.enemies.append(enemy)


## Spawns an ordinary enemy in the room the player is in.
func spawn_in_room(at: Vector2, level: int, rank: Enemy.Rank, enemy_id: String, fragment := false, custom_name := "") -> Enemy:
	var enemy := _spawner.spawn_at(at, level, rank, enemy_id, fragment, custom_name)
	if enemy and room:
		room.enemies.append(enemy)
	return enemy


# --- dwellings

## Steps into a small furnished interior: a "tent" (canvas walls, a
## bedroll, candles, a crate and a chest) or a "cottage" (wooden walls,
## a bed, a fire in the hearth, a table and chairs, shelves and a
## cupboard). Its chest or cupboard has loot only while `looted` is false;
## `on_loot` is called when it is first opened.
## Who lives in a house, and what that fills it with: [title, pieces],
## each piece [decor, cell, solid radius, lit, offset]. The room is 7 x 5
## tiles; the bed is always in the far left corner, the hearth in the middle
## of the far wall, the cupboard by the door on the left, and the way from
## the door kept clear.
const HOUSEHOLDS := {
	"family": ["A family's house", [
		[Prop.Decor.CRADLE, Vector2i(1, 0), 12.0, false, Vector2.ZERO], [Prop.Decor.POTS_RACK, Vector2i(4, 0), 0.0, false, Vector2(0, -18)],
		[Prop.Decor.DRESSER, Vector2i(5, 0), 12.0, false, Vector2.ZERO], [Prop.Decor.CANDLES, Vector2i(6, 0), 0.0, true, Vector2.ZERO],
		[Prop.Decor.RUG, Vector2i(2, 2), 0.0, false, Vector2.ZERO], [Prop.Decor.TABLE, Vector2i(5, 2), 14.0, false, Vector2.ZERO],
		[Prop.Decor.CHAIR, Vector2i(4, 2), 0.0, false, Vector2.ZERO], [Prop.Decor.STOOL, Vector2i(6, 2), 0.0, false, Vector2.ZERO],
		[Prop.Decor.PLANT_POT, Vector2i(6, 3), 8.0, false, Vector2.ZERO], [Prop.Decor.BARREL, Vector2i(0, 2), 10.0, false, Vector2.ZERO]]],
	"scholar": ["The scholar's house", [
		[Prop.Decor.SHELF, Vector2i(1, 0), 12.0, false, Vector2.ZERO], [Prop.Decor.SHELF, Vector2i(5, 0), 12.0, false, Vector2.ZERO],
		[Prop.Decor.CANDLES, Vector2i(6, 0), 0.0, true, Vector2.ZERO], [Prop.Decor.WRITING_DESK, Vector2i(5, 2), 14.0, false, Vector2.ZERO],
		[Prop.Decor.CHAIR, Vector2i(4, 2), 0.0, false, Vector2.ZERO], [Prop.Decor.RUG, Vector2i(2, 2), 0.0, false, Vector2.ZERO],
		[Prop.Decor.CRATE, Vector2i(6, 3), 10.0, false, Vector2.ZERO], [Prop.Decor.CANDLES, Vector2i(0, 2), 0.0, true, Vector2.ZERO],
		[Prop.Decor.PLANT_POT, Vector2i(6, 1), 8.0, false, Vector2.ZERO]]],
	"herbalist": ["The herbalist's house", [
		[Prop.Decor.JAR_SHELF, Vector2i(1, 0), 12.0, false, Vector2.ZERO], [Prop.Decor.HERB_RACK, Vector2i(5, 0), 10.0, false, Vector2.ZERO],
		[Prop.Decor.CAULDRON, Vector2i(4, 1), 14.0, true, Vector2.ZERO], [Prop.Decor.TABLE, Vector2i(6, 2), 14.0, false, Vector2.ZERO],
		[Prop.Decor.STOOL, Vector2i(5, 2), 0.0, false, Vector2.ZERO], [Prop.Decor.PLANT_POT, Vector2i(0, 2), 8.0, false, Vector2.ZERO],
		[Prop.Decor.PLANT_POT, Vector2i(6, 3), 8.0, false, Vector2.ZERO], [Prop.Decor.CANDLES, Vector2i(6, 0), 0.0, true, Vector2.ZERO],
		[Prop.Decor.RUG, Vector2i(2, 2), 0.0, false, Vector2.ZERO]]],
	"weaver": ["The weaver's house", [
		[Prop.Decor.SHELF, Vector2i(1, 0), 12.0, false, Vector2.ZERO], [Prop.Decor.LOOM, Vector2i(5, 0), 14.0, false, Vector2.ZERO],
		[Prop.Decor.SPINNING_WHEEL, Vector2i(4, 2), 12.0, false, Vector2.ZERO], [Prop.Decor.YARN_BASKET, Vector2i(5, 2), 8.0, false, Vector2.ZERO],
		[Prop.Decor.STOOL, Vector2i(6, 2), 0.0, false, Vector2.ZERO], [Prop.Decor.RUG, Vector2i(2, 2), 0.0, false, Vector2.ZERO],
		[Prop.Decor.CANDLES, Vector2i(6, 0), 0.0, true, Vector2.ZERO], [Prop.Decor.CRATE, Vector2i(6, 3), 10.0, false, Vector2.ZERO],
		[Prop.Decor.YARN_BASKET, Vector2i(0, 2), 8.0, false, Vector2.ZERO]]],
	"hunter": ["The hunter's lodge", [
		[Prop.Decor.ANTLER_MOUNT, Vector2i(1, 0), 0.0, false, Vector2(0, -20)], [Prop.Decor.WEAPON_RACK, Vector2i(5, 0), 10.0, false, Vector2.ZERO],
		[Prop.Decor.FIREWOOD, Vector2i(6, 0), 10.0, false, Vector2.ZERO], [Prop.Decor.PELT_RUG, Vector2i(3, 2), 0.0, false, Vector2.ZERO],
		[Prop.Decor.TABLE, Vector2i(5, 2), 14.0, false, Vector2.ZERO], [Prop.Decor.STOOL, Vector2i(6, 2), 0.0, false, Vector2.ZERO],
		[Prop.Decor.BARREL, Vector2i(6, 3), 10.0, false, Vector2.ZERO], [Prop.Decor.CANDLES, Vector2i(0, 2), 0.0, true, Vector2.ZERO]]],
	"farmer": ["The farmer's house", [
		[Prop.Decor.FIREWOOD, Vector2i(1, 0), 10.0, false, Vector2.ZERO], [Prop.Decor.GRAIN_SACKS, Vector2i(5, 0), 12.0, false, Vector2.ZERO],
		[Prop.Decor.TOOL_RACK, Vector2i(6, 0), 0.0, false, Vector2(0, -16)], [Prop.Decor.TABLE, Vector2i(4, 2), 14.0, false, Vector2.ZERO],
		[Prop.Decor.CHAIR, Vector2i(5, 2), 0.0, false, Vector2.ZERO], [Prop.Decor.BARREL, Vector2i(6, 2), 10.0, false, Vector2.ZERO],
		[Prop.Decor.CRATE, Vector2i(6, 3), 10.0, false, Vector2.ZERO], [Prop.Decor.CANDLES, Vector2i(0, 2), 0.0, true, Vector2.ZERO],
		[Prop.Decor.RUG, Vector2i(2, 2), 0.0, false, Vector2.ZERO]]],
}


## A piece of a people's own hung or set at a spot, theirs and not to smash.
func place_offset_piece(home: Room, decor: Prop.Decor, cell: Vector2i, offset: Vector2) -> void:
	var prop := Prop.create_decor(decor, home.cell_position(cell) + offset, 0.0)
	prop.hits_left = 0
	prop.remove_from_group("breakables")
	if decor == Prop.Decor.ELF_LAMP:
		prop.add_light(0.9, 1.4)
	home.add_prop(prop)


## Who lives in the house with this seed.
static func household_for(dwelling_seed: int) -> String:
	var kinds := HOUSEHOLDS.keys()
	return kinds[posmod(dwelling_seed, kinds.size())]


## How each people furnish a home: the walls and floor, the pieces swapped
## for their own, and what hangs on the far wall beside the hearth.
const PEOPLE_HOMES := {
	"elf": {"walls": "wood", "floor": TerrainTiles.Type.PLANK, "swap": {Prop.Decor.CANDLES: Prop.Decor.ELF_LAMP, Prop.Decor.PLANT_POT: Prop.Decor.ELF_BASIN},
		"wall_piece": Prop.Decor.ELF_HANGING},
	"dwarf": {"walls": "stone", "floor": TerrainTiles.Type.FLAGSTONE, "swap": {Prop.Decor.TABLE: Prop.Decor.DWARF_TABLE, Prop.Decor.BARREL: Prop.Decor.DWARF_KEG},
		"wall_piece": Prop.Decor.DWARF_TROPHY},
	"goblin": {"walls": "rock", "floor": TerrainTiles.Type.CAVE_FLOOR, "swap": {Prop.Decor.RUG: Prop.Decor.PELT_RUG, Prop.Decor.CRATE: Prop.Decor.GOBLIN_SCRAP,
		Prop.Decor.CHAIR: Prop.Decor.STOOL, Prop.Decor.PLANT_POT: Prop.Decor.GOBLIN_TOTEM}, "wall_piece": Prop.Decor.GOBLIN_TOTEM, "bed": Prop.Decor.GOBLIN_BED},
}


func enter_dwelling(kind: String, title: String, level: int, dwelling_seed: int, looted: bool, on_loot: Callable, household: String = "", people: String = "human") -> void:
	var home_style: Dictionary = PEOPLE_HOMES.get(people, {})
	prepare_room()
	var random := RandomNumberGenerator.new()
	random.seed = dwelling_seed
	var tent := kind == "tent"
	if not tent and household == "":
		household = household_for(dwelling_seed)
	if not tent and title == "A villager's house":
		title = HOUSEHOLDS[household][0]
	var size := Vector2i(5, 4) if tent else Vector2i(7, 5)
	var home := Room.new()
	home.wall_style = "cloth" if tent else str(home_style.get("walls", "wood"))
	home.title = title
	home.gloom = 0.25 if tent else 0.1
	for y in range(-1, size.y + 1):
		for x in range(-1, size.x + 1):
			var wall := x < 0 or y < 0 or x >= size.x or y >= size.y
			home.cells[Vector2i(x, y)] = T.WALL if wall else (T.PATH if tent else int(home_style.get("floor", T.PLANK)))
	@warning_ignore("integer_division")
	home.entry = Vector2i(size.x / 2, size.y - 1)
	home.build(_world.tile_set())
	enter(home)
	@warning_ignore("integer_division")
	var way_out := home.cell_position(Vector2i(size.x / 2, size.y)) + Vector2(0, 6)
	if tent:
		# The tent's own way out: its canvas parted and tied back, the day
		# showing through (tools/generate_tent_exit.py), where a door would be.
		var flap := Prop.create(Prop.Art.DOOR, way_out, 0.0, "Leave the tent", func(_p: Player) -> void: leave())
		flap.sprite().frame = 0
		flap.sprite().texture = TENT_EXIT
		flap.sprite().hframes = 1
		home.add_prop(flap)
	else:
		home.add_prop(Prop.create(Prop.Art.DOOR, way_out, 0.0, "Leave the house", func(_p: Player) -> void: leave()))
	var place := func(decor: Prop.Decor, cell: Vector2i, solid: float = 0.0, lit: bool = false) -> void:
		var prop := Prop.create_decor(decor, home.cell_position(cell), solid)
		# Furniture indoors is someone's, not loot to smash.
		prop.hits_left = 0
		prop.remove_from_group("breakables")
		if lit:
			prop.add_light(0.9, 1.4)
		home.add_prop(prop)
	var contents: Array = []
	if tent:
		place.call(Prop.Decor.RUG, Vector2i(1, 1))
		place.call(Prop.Decor.CANDLES, Vector2i(0, 0), 0.0, true)
		place.call(Prop.Decor.CRATE, Vector2i(size.x - 1, 0), 10.0)
		place.call(Prop.Decor.BARREL if random.randf() < 0.5 else Prop.Decor.BONES, Vector2i(size.x - 1, 2), 10.0)
		if not looted:
			contents = Structures.roll_chest(level, 0.9)
	else:
		if home_style.has("bed"):
			var bed := Prop.create_decor(home_style["bed"], home.cell_position(Vector2i(0, 0)), 13.0)
			bed.hits_left = 0
			bed.remove_from_group("breakables")
			home.add_prop(bed)
		else:
			home.add_prop(Prop.create(Prop.Art.BED, home.cell_position(Vector2i(0, 0)), 13.0))
		if home_style.has("wall_piece"):
			place_offset_piece(home, home_style["wall_piece"], Vector2i(2, 0), Vector2(0, -18))
		@warning_ignore("integer_division")
		place.call(Prop.Decor.FIREPLACE, Vector2i(size.x / 2, 0), 20.0, true)
		# What the household keeps: theirs, not loot to smash.
		var swaps: Dictionary = home_style.get("swap", {})
		for piece: Array in HOUSEHOLDS[household][1]:
			var prop := Prop.create_decor(swaps.get(piece[0], piece[0]), home.cell_position(piece[1]) + (piece[4] as Vector2), piece[2])
			prop.hits_left = 0
			prop.remove_from_group("breakables")
			if piece[3]:
				prop.add_light(0.9, 1.4)
			home.add_prop(prop)
		if not looted:
			for id: String in ["bread", "wild_berries", "health_potion", "torch", "bandage"]:
				if random.randf() < 0.6:
					contents.append(Item.create(id, random.randi_range(1, 3)).to_dict())
	# The chest (or cupboard) keeps its contents for this visit; once opened
	# the dwelling counts as looted.
	var chest := Prop.create(Prop.Art.CHEST_OPEN if looted else Prop.Art.CHEST, home.cell_position(Vector2i(size.x - 2, 0) if tent else Vector2i(1, size.y - 2)), 12.0, "Open the chest" if tent else "Open the cupboard")
	chest.on_interact = func(_p: Player) -> void:
		if not chest.get_meta("opened", false):
			chest.set_meta("opened", true)
			if not looted and on_loot.is_valid():
				on_loot.call()
		chest.set_art(Prop.Art.CHEST_OPEN)
		Events.loot_opened.emit({"items": contents, "title": "Chest" if tent else "Cupboard", "take_only": true})
	home.add_prop(chest)


# --- shared

## A chest that scatters its loot when opened. `richness` scales it.
## A chest in a room, for room events (RoomEvents).
func add_room_chest(in_room: Room, cell: Vector2i, level: int, richness: float) -> void:
	_add_chest(in_room, cell, level, richness, func() -> void: pass)


## A chest in a room whose contents are rolled once and kept under a key
## (Structures.chests), so it is still open, with what was left, next time.
func add_kept_chest(in_room: Room, cell: Vector2i, level: int, richness: float, cache_key: String) -> void:
	_add_chest(in_room, cell, level, richness, Callable(), cache_key)


func _add_chest(in_room: Room, cell: Vector2i, level: int, richness: float, on_open: Callable, cache_key: String = "") -> void:
	var structures: Structures = get_parent().get_node_or_null("Structures")
	var persistent := structures != null and cache_key != ""
	var opened := persistent and structures.chests.has(cache_key)
	var contents: Array = structures.chests[cache_key] if opened else []
	# Made first, then given its action: a lambda captures variables when it
	# is made, so one written inside create() would only ever see null.
	var chest := Prop.create(Prop.Art.CHEST, in_room.cell_position(cell), 12.0, "Open the chest")
	chest.set_chest_grade(Prop.grade_for(richness))
	chest.set_meta("rolled", opened)
	if opened:
		chest.set_art(Prop.Art.CHEST_OPEN)
	chest.on_interact = func(_p: Player) -> void:
		if not chest.get_meta("rolled", false):
			contents.append_array(Structures.roll_chest(level, richness))
			chest.set_meta("rolled", true)
			if persistent:
				structures.chests[cache_key] = contents
				SaveGame.request_save()
			if on_open.is_valid():
				on_open.call()
		chest.set_art(Prop.Art.CHEST_OPEN)
		Events.loot_opened.emit({"items": contents, "title": "Chest", "take_only": true})
	in_room.add_prop(chest)


func _discard_room() -> void:
	room.clear_enemies()
	# Loose loot belongs to the room too.
	for pickup in get_tree().get_nodes_in_group("pickups"):
		if pickup.global_position.distance_to(Room.ORIGIN) < 20000.0:
			pickup.queue_free()
	room.queue_free()
	room = null
