class_name HiddenShrines
extends Node
## Hidden shrines: ruins the shrine-keepers sank under moss and paving,
## found as a slab that rings hollow (Structures, "hidden_shrine"). Below
## each is one puzzle hall built from the pieces the keepers trusted:
##
## * stone blocks, pushed a tile at a time away from whoever shoves them,
## * pressure plates, held down by a block or by the player standing on one,
## * sun lenses that throw a beam of light in a straight line,
## * bronze mirrors that turn the beam a quarter (use one to flip it),
## * clear crystals the light must reach, and violet ward-stones it must not.
##
## When every plate is held, every crystal lit and every ward-stone dark at
## the same moment, the gate to the keepers' vault opens for good. The vault
## holds a relic, a chest and one of the keepers' tablets (Lore). There is a
## shrine design for each band of levels, harder the further out it stands;
## the rewards climb with it. Every design here is solvable (each one's
## moves are in tests/test_hidden_shrines.gd).
##
## A layout's characters: # wall, . floor, @ the way in, B a block, P a
## plate, Q a block already on a plate, > < ^ v a sun lens facing that way,
## / and \ mirrors, C a crystal, X a ward-stone, G the vault gate, R the
## relic altar, T the tablet, $ the vault chest.

const T := TerrainTiles.Type
const LORE_BOOK := preload("res://scripts/progression/lore.gd")
const TILE := TerrainTiles.TILE_SIZE
## Where a standing piece's foot sits below its cell's middle, and how high
## the beam runs above the floor (the lenses and mirrors are at that height).
const FOOT := 12.0
const BEAM_HEIGHT := 16.0
const PLATE_LIFT := 21.0
## The shrine designs, easiest first; each stands from its level outward.
const SHRINES: Array[Dictionary] = [
	{"id": "mossy_steps", "name": "The Mossy Steps", "level": 15,
		"hint": "Every plate must be pressed at once. Stone is heavy; so are you.",
		"rows": [
			"#############",
			"####.RT$.####",
			"####.....####",
			"#####GGG#####",
			"#...........#",
			"#...B...B...#",
			"#...........#",
			"#..P..P..P..#",
			"#...........#",
			"#.....@.....#",
			"#############"]},
	{"id": "sun_lens", "name": "The Hall of the Sun Lens", "level": 120,
		"hint": "The lens still holds the sun. Turn the mirrors and bring its light to the crystal.",
		"rows": [
			"###############",
			"#####.RT$.#####",
			"#####.....#####",
			"######GGG######",
			"#.............#",
			"#>.....B..../.#",
			"#.............#",
			"#.............#",
			"#.C.........\\.#",
			"#......@......#",
			"###############"]},
	{"id": "weighted_light", "name": "The Weighted Light", "level": 300,
		"hint": "Clear the light's path, then weigh the plates down.",
		"rows": [
			"###############",
			"#####.RT$.#####",
			"#####.....#####",
			"######GGG######",
			"#.v...#......C#",
			"#.....#.......#",
			"#.B...#...P...#",
			"#.............#",
			"#.....P.......#",
			"#./..........\\#",
			"#......@......#",
			"###############"]},
	{"id": "two_suns", "name": "The Shrine of Two Suns", "level": 550,
		"hint": "Two lenses, two crystals. Each light needs its own way home.",
		"rows": [
			"#################",
			"######.RT$.######",
			"######.....######",
			"#######GGG#######",
			"#C..../.......C.#",
			"#...............#",
			"#.....B.........#",
			"#.............B.#",
			"#>....\\.........#",
			"#...............#",
			"#....P.....P....#",
			"#...............#",
			"#.......@.....^.#",
			"#################"]},
	{"id": "warded_hall", "name": "The Warded Hall", "level": 800,
		"hint": "Light the clear crystal; leave the violet ward-stone dark. A plate in the light's path can only take your weight.",
		"rows": [
			"#################",
			"######.RT$.######",
			"######.....######",
			"#######GGG#######",
			"#C...../.......X#",
			"#...............#",
			"#..B.......#....#",
			"#....#.......B..#",
			"#...............#",
			"#..P...P.....P..#",
			"#...........#...#",
			"#......^..B.....#",
			"#.......@.......#",
			"#################"]},
	{"id": "heart_lattice", "name": "The Heart Lattice", "level": 1000,
		"hint": "Two lights and a ward-stone between them. Neither light may touch it.",
		"rows": [
			"###################",
			"#######.RT$.#######",
			"#######.....#######",
			"########GGG########",
			"#C.../...X...\\...C#",
			"#.................#",
			"#...#....B....#...#",
			"#.P.....#.#.....P.#",
			"#....B.......B....#",
			"#....P............#",
			"#........#........#",
			"#>...\\.......\\...<#",
			"#........@........#",
			"###################"]},

]
## The relic's rarity in each design's vault (capped by what the player's
## level allows), and how rich its chest is.
const RELIC_RARITY: Array[int] = [1, 2, 2, 3, 4, 5]
const CHEST_RICHNESS: Array[float] = [1.5, 1.8, 2.1, 2.4, 2.8, 3.2]

var active := false

var _player: Player
var _instances: Instances
var _world: World
var _room: Room
var _puzzle: Puzzle
var _site: Dictionary = {}
var _key := ""
var _design := 0
var _blocks: Dictionary = {}
var _mirrors: Dictionary = {}
var _plates: Dictionary = {}
var _lights: Dictionary = {}
var _gate: Array = []
var _beams: BeamLines
var _last_cell := Vector2i(2147483647, 2147483647)


func setup(player: Player, instances: Instances, world: World) -> void:
	_player = player
	_instances = instances
	_world = world
	_instances.left.connect(_on_left)


## The design that stands at a level: the hardest whose level it has reached.
static func design_for(level: int) -> int:
	var best := 0
	for index in SHRINES.size():
		if level >= int(SHRINES[index]["level"]):
			best = index
	return best


static func solved_key(key: String) -> String:
	return key + ":solved"


func _structures() -> Structures:
	return get_parent().get_node_or_null("Structures") as Structures


## Goes down into the shrine of a site ({"key", "level", ...}).
func enter(player: Player, site: Dictionary) -> void:
	var structures := _structures()
	if structures == null:
		return
	_player = player
	_site = site
	_key = str(site["key"])
	_design = design_for(int(site["level"]))
	var shrine: Dictionary = SHRINES[_design]
	_puzzle = Puzzle.new(shrine["rows"])
	_puzzle.gate_open = structures.used.has(solved_key(_key))
	_blocks.clear()
	_mirrors.clear()
	_plates.clear()
	_lights.clear()
	_gate.clear()
	_last_cell = Vector2i(2147483647, 2147483647)
	_instances.prepare_room()
	var room := Room.new()
	room.title = str(shrine["name"])
	room.wall_style = "stone"
	room.gloom = 0.45
	var rows: Array = shrine["rows"]
	for y in rows.size():
		var row: String = rows[y]
		for x in row.length():
			room.cells[Vector2i(x, y)] = T.WALL if row[x] == "#" else T.FLAGSTONE
	room.entry = _puzzle.entry
	room.build(_world.tile_set())
	_instances.enter(room)
	_room = room
	active = true
	_build()
	_changed()
	if _puzzle.gate_open:
		Events.announcement.emit(room.title.to_upper(), "The vault stands open, as you left it.")
	else:
		Events.announcement.emit(room.title.to_upper(), str(shrine["hint"]))


func _at(cell: Vector2i) -> Vector2:
	return _room.cell_position(cell)


## A standing piece of the puzzle: a prop for the player to use, drawn by a
## ShrinePiece in place of a sprite.
func _piece(kind: String, cell: Vector2i, solid: float, prompt: String = "", action: Callable = Callable()) -> Prop:
	# The prop (and its collision) sits on the cell's middle; the drawing is
	# let down to the cell's foot.
	var prop := Prop.create(Prop.Art.PILLAR, _at(cell), solid, prompt, action)
	prop.sprite().visible = false
	var art := ShrinePiece.new()
	art.kind = kind
	art.position = Vector2(0, FOOT)
	prop.add_child(art)
	prop.set_meta("art", art)
	prop.set_meta("cell", cell)
	_room.add_prop(prop)
	return prop


func _build() -> void:
	# The beams sit at the room's top-left corner, so they sort behind
	# everything standing in the hall and draw over its floor.
	_beams = BeamLines.new()
	_beams.position = Room.ORIGIN
	_room.add_prop(_beams)
	for cell: Vector2i in _puzzle.plates:
		var plate := ShrinePiece.new()
		plate.kind = "plate"
		# Placed at its cell's top edge so anything standing on it sorts in
		# front; it draws itself back down onto the cell.
		plate.position = _at(cell) + Vector2(0, -PLATE_LIFT)
		_room.add_prop(plate)
		_plates[cell] = plate
	for cell: Vector2i in _puzzle.blocks:
		var block := _piece("block", cell, 17.0, "Push the stone block")
		block.on_interact = func(_p: Player) -> void: _push(block)
		_blocks[cell] = block
	for cell: Vector2i in _puzzle.mirrors:
		var mirror := _piece("mirror", cell, 13.0, "Turn the mirror")
		mirror.on_interact = func(_p: Player) -> void: _turn(mirror)
		(mirror.get_meta("art") as ShrinePiece).slant = _puzzle.mirrors[cell]
		_mirrors[cell] = mirror
	for emitter: Array in _puzzle.emitters:
		var lens := _piece("lens", emitter[0], 13.0)
		(lens.get_meta("art") as ShrinePiece).facing = emitter[1]
		lens.add_light(0.7, 1.2, Color("ffc860"))
	for cell: Vector2i in _puzzle.crystals:
		_lights[cell] = _piece("crystal", cell, 11.0)
	for cell: Vector2i in _puzzle.wards:
		_lights[cell] = _piece("ward", cell, 11.0)
	if not _puzzle.gate_open:
		for cell: Vector2i in _puzzle.gate:
			var stone := Prop.create(Prop.Art.WALL, _at(cell), 22.0)
			stone.sprite().modulate = Color("cac6c8")
			_room.add_prop(stone)
			_gate.append(stone)
	_build_vault()
	# The way out, and a lever that sets every stone and mirror back.
	_room.add_prop(Prop.create(Prop.Art.LADDER, _at(_puzzle.entry) + Vector2(0, -30), 0.0, "Climb out", func(_p: Player) -> void: _instances.leave()))
	var lever := Prop.create_decor(Prop.Decor.LEVER, _at(_puzzle.entry + Vector2i(-2, 0)), 0.0, "Pull the lever: set the stones back")
	lever.on_interact = func(_p: Player) -> void: _reset()
	_room.add_prop(lever)


func _build_vault() -> void:
	var structures := _structures()
	var level := int(_site["level"])
	var shrine: Dictionary = SHRINES[_design]
	if _puzzle.fixtures.has("R"):
		var altar := Prop.create(Prop.Art.ALTAR, _at(_puzzle.fixtures["R"]), 14.0, "Take the keepers' relic")
		altar.add_light(0.6, 1.3, Color("f2c14e"))
		altar.on_interact = func(player: Player) -> void: _open_altar(player, altar)
		_room.add_prop(altar)
	if _puzzle.fixtures.has("T"):
		var tablet := Prop.create_decor(Prop.Decor.RUNE_STELE, _at(_puzzle.fixtures["T"]), 10.0, "Read the keepers' tablet")
		tablet.on_interact = func(_p: Player) -> void: _read_tablet(str(shrine["id"]))
		_room.add_prop(tablet)
	if _puzzle.fixtures.has("$") and structures:
		_instances.add_kept_chest(_room, _puzzle.fixtures["$"], level, CHEST_RICHNESS[_design], _key + ":vault")


## The relic and what lies with it, rolled once and kept like a chest's.
func _open_altar(player: Player, altar: Prop) -> void:
	var structures := _structures()
	if structures == null:
		return
	var store := _key + ":relic"
	if not structures.chests.has(store):
		structures.chests[store] = altar_hoard(_design, int(_site["level"]), int(player.leveling.level))
		SaveGame.request_save()
		RingBurst.spawn(_player.get_parent(), altar.global_position + Vector2(0, -24), Color("f2c14e"), 60.0)
		if not Unlocks.is_open(player, "relics"):
			Events.announcement.emit("A KEEPERS' RELIC", "Its power sleeps until the relic bag opens at level %d. Keep it until then." % Unlocks.level_of("relics"))
	Events.loot_opened.emit({"items": structures.chests[store], "title": "The keepers' relic", "take_only": true})


## What a vault's altar holds: a relic (rarer in harder shrines, never above
## what the player's level allows), heart shards and a little gold.
static func altar_hoard(design: int, site_level: int, player_level: int) -> Array:
	var rarity := mini(RELIC_RARITY[clampi(design, 0, RELIC_RARITY.size() - 1)], maxi(Unlocks.rarity_cap(player_level), 1))
	var items: Array = [RelicDB.make("", rarity).to_dict()]
	items.append(Item.create("heart_shard", 1 + design).to_dict())
	items.append({"id": "gold_coins", "count": roundi(25.0 * pow(maxf(site_level, 1.0), 0.9) * (1.0 + design * 0.5))})
	return items


func _read_tablet(id: String) -> void:
	var tablet: Dictionary = LORE_BOOK.shrine_tablet(id)
	if tablet.is_empty():
		return
	Events.announcement.emit(str(tablet["title"]).to_upper(), str(tablet["text"]))
	Events.codex_event.emit("lore:tablet_" + id, 1)


# --- moving the pieces

func _push(block: Prop) -> void:
	if not active or _puzzle == null:
		return
	var cell: Vector2i = block.get_meta("cell")
	var away := _at(cell) - _player.global_position
	var dir := Vector2i(int(signf(away.x)), 0) if absf(away.x) >= absf(away.y) else Vector2i(0, int(signf(away.y)))
	# It will not slide into the player (shoved from the far side, say).
	if dir == Vector2i.ZERO or cell + dir == _player_cell() or not _puzzle.push(cell, dir):
		Audio.play("hit", -14.0)
		DamageNumber.spawn_text(_player.get_parent(), block.global_position + Vector2(0, -50), "It will not move", UITheme.ON_WORLD_DIM, 12)
		return
	_blocks.erase(cell)
	_blocks[cell + dir] = block
	block.set_meta("cell", cell + dir)
	var tween := block.create_tween()
	tween.tween_property(block, "position", _at(cell + dir) - _room.position, 0.22).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	Audio.play("rumble", -10.0)
	_changed()


func _turn(mirror: Prop) -> void:
	if not active or _puzzle == null:
		return
	var cell: Vector2i = mirror.get_meta("cell")
	if not _puzzle.turn(cell):
		return
	(mirror.get_meta("art") as ShrinePiece).slant = _puzzle.mirrors[cell]
	Audio.play("ui_click", -6.0)
	_changed()


func _reset() -> void:
	if not active or _puzzle == null:
		return
	if _puzzle.gate_open:
		Events.announcement.emit("", "The vault is open. The stones can rest.")
		return
	_puzzle.reset()
	var props: Array = _blocks.values()
	_blocks.clear()
	for index in props.size():
		var block: Prop = props[index]
		var home: Vector2i = _puzzle.start_blocks[index] if index < _puzzle.start_blocks.size() else block.get_meta("cell")
		block.set_meta("cell", home)
		block.position = _at(home) - _room.position
		_blocks[home] = block
	for cell: Vector2i in _mirrors:
		((_mirrors[cell] as Prop).get_meta("art") as ShrinePiece).slant = _puzzle.mirrors[cell]
	Audio.play("rumble", -6.0)
	Events.announcement.emit("", "Stone grinds on stone. Everything is as the keepers left it.")
	_changed()


## After anything moves: the beams, the crystals and the plates again.
func _changed() -> void:
	if _room == null or not is_instance_valid(_room):
		return
	var traced := _puzzle.trace()
	var lit: Dictionary = traced["lit"]
	for cell: Vector2i in _lights:
		((_lights[cell] as Prop).get_meta("art") as ShrinePiece).lit = lit.has(cell)
	_beams.beams = traced["beams"]
	_beams.queue_redraw()
	_update_plates()
	_check_solved()


func _player_cell() -> Vector2i:
	return Vector2i(((_player.global_position - Room.ORIGIN) / TILE).floor())


func _update_plates() -> void:
	var here := _player_cell()
	for cell: Vector2i in _plates:
		(_plates[cell] as ShrinePiece).lit = _puzzle.blocks.has(cell) or cell == here


func _check_solved() -> void:
	if _puzzle.gate_open or not _puzzle.solved(_player_cell()):
		return
	_puzzle.gate_open = true
	var structures := _structures()
	if structures:
		structures.used[solved_key(_key)] = true
	for stone: Variant in _gate:
		if is_instance_valid(stone):
			RingBurst.spawn(_player.get_parent(), (stone as Node2D).global_position, Color("fff4c0"), 34.0)
			(stone as Node).queue_free()
	_gate.clear()
	if _puzzle.fixtures.has("R"):
		LightPillar.spawn(_player.get_parent(), _at(_puzzle.fixtures["R"]), Color("fff0a0"))
	Audio.play("level_up", -4.0)
	_player.leveling.add_xp((40 + 20 * _design) * Structures.level_xp(int(_site["level"])), "explore")
	Events.codex_event.emit("shrines", 1)
	Events.announcement.emit("THE SHRINE OPENS", "The light and the stones agree. The keepers' vault is open.")
	SaveGame.request_save()


func _physics_process(_delta: float) -> void:
	if not active or _player == null or _room == null or not is_instance_valid(_room):
		return
	var here := _player_cell()
	if here != _last_cell:
		_last_cell = here
		_update_plates()
		_check_solved()


func _on_left() -> void:
	active = false
	_room = null


## The puzzle itself, without anything drawn: where every piece is, what a
## push or a turn does, where the light goes and whether it is solved. Kept
## apart so the tests can play a shrine through.
class Puzzle:
	extends RefCounted

	const DIRS := {">": Vector2i.RIGHT, "<": Vector2i.LEFT, "^": Vector2i.UP, "v": Vector2i.DOWN}

	var walls: Dictionary = {}
	var blocks: Dictionary = {}
	var start_blocks: Array[Vector2i] = []
	var mirrors: Dictionary = {}
	var start_mirrors: Dictionary = {}
	var plates: Array[Vector2i] = []
	var emitters: Array = []
	var crystals: Array[Vector2i] = []
	var wards: Array[Vector2i] = []
	var gate: Array[Vector2i] = []
	## "R", "T" and "$": the vault's altar, tablet and chest.
	var fixtures: Dictionary = {}
	var entry := Vector2i.ZERO
	var gate_open := false

	func _init(rows: Array) -> void:
		for y in rows.size():
			var row: String = rows[y]
			for x in row.length():
				var cell := Vector2i(x, y)
				var c := row[x]
				match c:
					"#": walls[cell] = true
					"B": blocks[cell] = true
					"Q":
						blocks[cell] = true
						plates.append(cell)
					"P": plates.append(cell)
					"/", "\\": mirrors[cell] = c
					">", "<", "^", "v": emitters.append([cell, DIRS[c]])
					"C": crystals.append(cell)
					"X": wards.append(cell)
					"G": gate.append(cell)
					"R", "T", "$": fixtures[c] = cell
					"@": entry = cell
		for cell: Vector2i in blocks:
			start_blocks.append(cell)
		start_mirrors = mirrors.duplicate()

	func _is_emitter(cell: Vector2i) -> bool:
		for emitter: Array in emitters:
			if emitter[0] == cell:
				return true
		return false

	## Whether light stops in a cell (crystals and ward-stones catch it).
	func stops_light(cell: Vector2i) -> bool:
		return walls.has(cell) or (not gate_open and cell in gate) or blocks.has(cell) or _is_emitter(cell) or fixtures.values().has(cell)

	## Whether nothing can stand or be pushed into a cell.
	func is_solid(cell: Vector2i) -> bool:
		return stops_light(cell) or mirrors.has(cell) or cell in crystals or cell in wards

	func can_push(block: Vector2i, dir: Vector2i) -> bool:
		return blocks.has(block) and not is_solid(block + dir)

	func push(block: Vector2i, dir: Vector2i) -> bool:
		if not can_push(block, dir):
			return false
		blocks.erase(block)
		blocks[block + dir] = true
		return true

	func turn(cell: Vector2i) -> bool:
		if not mirrors.has(cell):
			return false
		mirrors[cell] = "\\" if mirrors[cell] == "/" else "/"
		return true

	func reset() -> void:
		blocks.clear()
		for cell: Vector2i in start_blocks:
			blocks[cell] = true
		mirrors = start_mirrors.duplicate()

	## Where every beam goes: {"lit": crystals and ward-stones it reaches
	## (cell -> true), "beams": one list of points per lens, in cells (a
	## cell's middle is its coordinates + 0.5)}.
	func trace() -> Dictionary:
		var lit := {}
		var beams: Array = []
		for emitter: Array in emitters:
			var at: Vector2i = emitter[0]
			var dir: Vector2i = emitter[1]
			var points: Array[Vector2] = [Vector2(at) + Vector2(0.5, 0.5)]
			for step in 400:
				var next := at + dir
				if next in crystals or next in wards:
					lit[next] = true
					points.append(Vector2(next) + Vector2(0.5, 0.5))
					break
				if mirrors.has(next):
					points.append(Vector2(next) + Vector2(0.5, 0.5))
					dir = Vector2i(-dir.y, -dir.x) if mirrors[next] == "/" else Vector2i(dir.y, dir.x)
					at = next
					continue
				if stops_light(next) or step == 399:
					points.append(Vector2(at) + Vector2(0.5, 0.5) + Vector2(dir) * 0.5)
					break
				at = next
			beams.append(points)
		return {"lit": lit, "beams": beams}

	## Floor the player can walk to from a cell.
	func reach(from: Vector2i) -> Dictionary:
		var seen := {from: true}
		var open: Array[Vector2i] = [from]
		while not open.is_empty():
			var cell: Vector2i = open.pop_back()
			for dir: Vector2i in DIRS.values():
				var next: Vector2i = cell + dir
				if not seen.has(next) and not is_solid(next) and (next.x >= 0 and next.y >= 0):
					seen[next] = true
					open.append(next)
		return seen

	## Every plate held (by a block, or by the player standing on it), every
	## crystal lit and every ward-stone dark.
	func solved(player_cell: Vector2i) -> bool:
		for cell: Vector2i in plates:
			if not blocks.has(cell) and cell != player_cell:
				return false
		var lit: Dictionary = trace()["lit"]
		for cell: Vector2i in crystals:
			if not lit.has(cell):
				return false
		for cell: Vector2i in wards:
			if lit.has(cell):
				return false
		return true


## The beams of light, drawn over the floor and under everything standing.
class BeamLines:
	extends Node2D

	var beams: Array = []
	var _time := 0.0

	func _process(delta: float) -> void:
		_time += delta
		queue_redraw()

	func _draw() -> void:
		var lift := Vector2(0, -HiddenShrines.BEAM_HEIGHT)
		var flicker := 0.85 + 0.15 * sin(_time * 7.0)
		for points: Array in beams:
			for index in range(points.size() - 1):
				var a: Vector2 = (points[index] as Vector2) * TerrainTiles.TILE_SIZE + lift
				var b: Vector2 = (points[index + 1] as Vector2) * TerrainTiles.TILE_SIZE + lift
				draw_line(a, b, Color(1.0, 0.78, 0.38, 0.22 * flicker), 9.0)
				draw_line(a, b, Color("ffc860"), 3.0)
				draw_line(a, b, Color("fff4c0"), 1.0)


## A puzzle piece drawn in the game's pixel style: a stone block, a bronze
## mirror on a plinth, a sun lens, a crystal, a ward-stone or a plate. Lit
## from the upper left; outlines in each material's own deepest tone.
class ShrinePiece:
	extends Node2D

	const STONE: Array[Color] = [Color("3a3640"), Color("5a5662"), Color("7e7a84"), Color("a4a0a8"), Color("cac6c8")]
	const GOLD: Array[Color] = [Color("4a2e10"), Color("8a5a1c"), Color("c8902e"), Color("f2c14e"), Color("fff0a0")]
	const GLASS: Array[Color] = [Color("1a3a6a"), Color("2a5a9a"), Color("4a9ad8"), Color("9adcf4"), Color("e8f8ff")]
	const VOID: Array[Color] = [Color("0e0a18"), Color("2a2040"), Color("4e3a7a"), Color("9a6cf0"), Color("d8c4ff")]
	const MOSS: Array[Color] = [Color("3e6a30"), Color("5a923e"), Color("7cb44c")]

	var kind := "block"
	var slant := "/":
		set(value):
			slant = value
			queue_redraw()
	var facing := Vector2i.RIGHT
	var lit := false:
		set(value):
			if lit != value:
				lit = value
				queue_redraw()
	var _time := 0.0

	func _process(delta: float) -> void:
		if kind in ["crystal", "ward"] and lit:
			_time += delta
			queue_redraw()

	func _box(x: int, y: int, w: int, h: int, colour: Color) -> void:
		draw_rect(Rect2(x, y, w, h), colour)

	func _shadow(width: float) -> void:
		draw_set_transform(Vector2(0, -1), 0.0, Vector2(1.0, 0.35))
		draw_circle(Vector2.ZERO, width, Color(0, 0, 0, 0.32))
		draw_set_transform(Vector2.ZERO)

	func _draw() -> void:
		match kind:
			"plate": _draw_plate()
			"block": _draw_block()
			"mirror": _draw_mirror()
			"lens": _draw_lens()
			"crystal": _draw_crystal(GLASS)
			"ward": _draw_crystal(VOID)

	func _draw_plate() -> void:
		# A square slab sunk in the floor; its rune glows while it is held.
		draw_set_transform(Vector2(0, HiddenShrines.PLATE_LIFT))
		_box(-16, -12, 32, 24, STONE[0])
		_box(-15, -11, 30, 22, STONE[1])
		_box(-15, -11, 30, 3, STONE[2])
		_box(-15, -11, 3, 22, STONE[2])
		var rune := GOLD[3] if lit else STONE[0]
		_box(-2, -7, 4, 14, rune)
		_box(-7, -2, 14, 4, rune)
		if lit:
			_box(-1, -6, 2, 12, GOLD[4])
			draw_rect(Rect2(-17, -13, 34, 26), Color(GOLD[3], 0.25), false, 2.0)
		draw_set_transform(Vector2.ZERO)

	func _draw_block() -> void:
		# A cut stone block about 34 px wide: a lit top face, a front face,
		# moss on its crown and a crack down its shade side.
		_shadow(20.0)
		_box(-17, -30, 34, 32, STONE[0])
		_box(-16, -29, 32, 10, STONE[3])
		_box(-16, -19, 32, 20, STONE[2])
		_box(4, -19, 12, 20, STONE[1])
		_box(-16, -29, 14, 3, STONE[4])
		_box(-16, -19, 32, 2, STONE[1])
		_box(8, -15, 2, 6, STONE[0])
		_box(6, -9, 2, 5, STONE[0])
		_box(-13, -31, 9, 3, MOSS[1])
		_box(-12, -32, 5, 2, MOSS[2])
		_box(-16, -6, 4, 2, STONE[3])

	func _draw_plinth() -> void:
		_shadow(15.0)
		_box(-11, -12, 22, 13, STONE[0])
		_box(-10, -11, 20, 4, STONE[3])
		_box(-10, -7, 20, 7, STONE[2])
		_box(3, -7, 7, 7, STONE[1])

	func _draw_mirror() -> void:
		# A bronze disc set slantwise on a plinth: "/" or "\" seen from above.
		_draw_plinth()
		var h := -HiddenShrines.BEAM_HEIGHT - HiddenShrines.FOOT
		var tilt := 1.0 if slant == "/" else -1.0
		var points := PackedVector2Array()
		for i in 8:
			var a := TAU * i / 8.0
			points.append((Vector2(cos(a) * 12.0, sin(a) * 4.0).rotated(-0.75 * tilt) + Vector2(0, h)).round())
		draw_colored_polygon(points, GOLD[2])
		points.append(points[0])
		draw_polyline(points, GOLD[0], 1.0)
		_box(-5, int(h) - 2, 4, 2, GOLD[4])
		_box(-1, int(h) + 2, 2, 10, GOLD[1])

	func _draw_lens() -> void:
		# A stone housing with a gold-rimmed lens turned the way it shines.
		_draw_plinth()
		var h := -HiddenShrines.BEAM_HEIGHT - HiddenShrines.FOOT
		_box(-8, int(h) - 8, 16, 16, STONE[0])
		_box(-7, int(h) - 7, 14, 14, STONE[2])
		_box(-7, int(h) - 7, 14, 3, STONE[3])
		var eye := Vector2(0, h) + Vector2(facing) * 5.0
		draw_circle(eye.round(), 5.0, GOLD[1])
		draw_circle(eye.round(), 4.0, Color("ffc860"))
		draw_circle((eye + Vector2(-1, -1)).round(), 2.0, Color("fff4c0"))

	func _draw_crystal(ramp: Array[Color]) -> void:
		# A faceted crystal on a stone base; lit, it glows and pulses.
		_shadow(12.0)
		_box(-9, -6, 18, 7, STONE[0])
		_box(-8, -5, 16, 3, STONE[3])
		_box(-8, -2, 16, 3, STONE[2])
		var glow := 1.0 if lit else 0.0
		var tone := 3 if lit else 1
		var top := -34.0 - (1.5 * sin(_time * 3.0) if lit else 0.0)
		var outline := PackedVector2Array([Vector2(0, top), Vector2(8, top + 12), Vector2(6, -6), Vector2(-6, -6), Vector2(-8, top + 12)])
		draw_colored_polygon(outline, ramp[tone - 1])
		draw_colored_polygon(PackedVector2Array([Vector2(0, top), Vector2(-8, top + 12), Vector2(-6, -6), Vector2(0, -6)]), ramp[tone])
		draw_colored_polygon(PackedVector2Array([Vector2(0, top + 2), Vector2(-5, top + 11), Vector2(-1, top + 11)]), ramp[tone + 1])
		outline.append(outline[0])
		draw_polyline(outline, ramp[0], 1.0)
		if glow > 0.0:
			draw_circle(Vector2(0, top + 14), 14.0 + 2.0 * sin(_time * 4.0), Color(ramp[3], 0.18))
