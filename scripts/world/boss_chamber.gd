class_name BossChamber
extends Node2D
## The last room of a crypt, a rift or a gate: its doorway sealed by a
## great door, the master asleep beyond it until the door is opened.
##
##   sealed   the door stands shut; walk up to it and push.
##   opening  it grinds apart (dust, a shake); then the camera goes to the
##            master, its name on a card, and it wakes.
##   waiting  the doorway stands open until you step into the chamber...
##   shut     ...when the door slams behind you: no way back out until the
##            master falls. The master cannot leave its chamber either.
##   free     the master is dead and the door opens for good.
##
## The door is drawn here in whole pixels: a stone frame and two leaves of
## dark iron-bound wood with a seal of the master's colour across them; seen
## from the front when the way in runs north-south, as a heavy gate between
## stone posts when it runs east-west.

const TILE := float(TerrainTiles.TILE_SIZE)
const OPEN_SECONDS := 1.3
const SHUT_SECONDS := 0.25

var room: Room
var boss: Enemy
## The doorway's cells: wall while the door is shut.
var doorway: Array[Vector2i] = []
## The chamber itself, in cells.
var chamber: Rect2i
var colour := Color(0.85, 0.3, 0.3)
var floor_type := TerrainTiles.Type.CAVE_FLOOR

var _player: Player
var _state := "sealed"
var _open := 0.0
var _front := true
var _span := 3
var _prompt: Prop
var _dust: Array = []
var _time := 0.0


## Cells outside `rect` but beside it that are floor: the way in.
static func doorway_of(cells: Dictionary, rect: Rect2i) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for cell: Vector2i in cells:
		if rect.has_point(cell) or TerrainTiles.is_solid(int(cells[cell])):
			continue
		for step: Vector2i in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
			if rect.has_point(cell + step):
				out.append(cell)
				break
	return out


## Seals the chamber of `rect` in `p_room` and puts `p_boss` to sleep in it.
## Returns the chamber, or null when there is no single way in to seal.
static func seal(p_room: Room, rect: Rect2i, p_boss: Enemy, player: Player, p_colour: Color) -> BossChamber:
	var way := doorway_of(p_room.cells, rect)
	if way.is_empty() or p_boss == null:
		return null
	var chamber_node := BossChamber.new()
	chamber_node.room = p_room
	chamber_node.boss = p_boss
	chamber_node.chamber = rect
	chamber_node.doorway = way
	chamber_node.colour = p_colour
	chamber_node.floor_type = int(p_room.cells[way[0]]) as TerrainTiles.Type
	chamber_node._player = player
	p_room.add_child(chamber_node)
	chamber_node._place()
	return chamber_node


func _place() -> void:
	var middle := Vector2.ZERO
	var xs := {}
	for cell in doorway:
		middle += room.cell_position(cell)
		xs[cell.x] = true
	middle /= doorway.size()
	# A row of cells (several x) is crossed going north or south: the door
	# is seen from the front. A column is crossed going east or west.
	_front = xs.size() > 1
	_span = xs.size() if _front else doorway.size()
	global_position = middle.round()
	z_index = 1
	for cell in doorway:
		room.set_tile(cell, TerrainTiles.Type.WALL)
	boss.dormant = true
	boss.lair_home = room.cell_position(chamber.get_center())
	boss.died.connect(func(_e: Enemy) -> void: _free())
	# Something to press: an invisible prop on the door, with its words.
	_prompt = Prop.create(Prop.Art.DOOR, global_position + Vector2(0, 30 if _front else 0), 0.0, "Push open the great door", func(_p: Player) -> void: _begin())
	_prompt.reach = 110.0
	_prompt.sprite().visible = false
	room.add_prop(_prompt)
	queue_redraw()


func _begin() -> void:
	if _state != "sealed":
		return
	_state = "opening"
	if is_instance_valid(_prompt):
		_prompt.queue_free()
	Audio.play("hit", -2.0, 0.0)
	if _player:
		_player.shake_camera(5.0)


func _process(delta: float) -> void:
	_time += delta
	match _state:
		"opening":
			_open = minf(_open + delta / OPEN_SECONDS, 1.0)
			if randf() < delta * 30.0:
				_add_dust()
			if _open >= 1.0:
				for cell in doorway:
					room.set_tile(cell, floor_type)
				_state = "waiting"
				_wake()
		"waiting":
			# Through the door and into the chamber: it slams behind.
			if _player and chamber.grow(-1).has_point(Vector2i(((_player.global_position - Room.ORIGIN) / TILE).floor())):
				_state = "shut"
				for cell in doorway:
					room.set_tile(cell, TerrainTiles.Type.WALL)
				Audio.play("hit", 0.0, 0.0)
				_player.shake_camera(8.0)
				for k in 8:
					_add_dust()
		"shut":
			_open = maxf(_open - delta / SHUT_SECONDS, 0.0)
		"free":
			_open = minf(_open + delta / OPEN_SECONDS, 1.0)
	for speck: Array in _dust:
		speck[0] = (speck[0] as Vector2) + (speck[1] as Vector2) * delta
		speck[2] = float(speck[2]) - delta
	_dust = _dust.filter(func(s: Array) -> bool: return float(s[2]) > 0.0)
	queue_redraw()


## The camera goes to the master and its name is read out; it wakes when
## the card has gone.
func _wake() -> void:
	if not is_instance_valid(boss):
		return
	boss.wake_from_dormancy()
	Events.boss_engaged.emit(boss)
	await get_tree().create_timer(2.6, true, false, true).timeout
	if is_instance_valid(boss):
		boss.dormant = false


func _free() -> void:
	_state = "free"
	for cell in doorway:
		room.set_tile(cell, floor_type)


func _add_dust() -> void:
	var half := _span * TILE * 0.5
	var spot := Vector2(randf_range(-half, half), randf_range(-4.0, 4.0)) if _front else Vector2(randf_range(-6.0, 6.0), randf_range(-half, half))
	_dust.append([spot, Vector2(randf_range(-12.0, 12.0), randf_range(-26.0, -8.0)), randf_range(0.5, 1.1)])


func _draw() -> void:
	if _front:
		_draw_front()
	else:
		_draw_side()
	for speck: Array in _dust:
		var at: Vector2 = (speck[0] as Vector2).round()
		draw_rect(Rect2(at, Vector2(2, 2)), Color(0.6, 0.56, 0.5, clampf(float(speck[2]), 0.0, 1.0) * 0.8))


## The door from the front: an arch of stone blocks, two leaves of dark
## wood bound in iron that slide apart into the frame, the seal across them.
func _draw_front() -> void:
	var width := roundf(_span * TILE)
	var tall := 104.0
	var foot := 22.0
	var left := -width / 2.0
	var stone := Color(0.42, 0.41, 0.46)
	var stone_light := Color(0.56, 0.55, 0.6)
	var stone_dark := Color(0.24, 0.23, 0.28)
	var outline := Color(0.07, 0.06, 0.08)
	# The frame: posts either side and a lintel with a keystone.
	for side: float in [-1.0, 1.0]:
		var x := (left - 12.0) if side < 0.0 else (-left)
		draw_rect(Rect2(x - 1, foot - tall - 1, 14, tall + 1), outline)
		draw_rect(Rect2(x, foot - tall, 12, tall), stone)
		draw_rect(Rect2(x, foot - tall, 3, tall), stone_light)
		draw_rect(Rect2(x + 9, foot - tall, 3, tall), stone_dark)
		for y in range(int(foot - tall) + 12, int(foot), 14):
			draw_rect(Rect2(x, y, 12, 1), stone_dark)
	draw_rect(Rect2(left - 13, foot - tall - 15, width + 26, 15), outline)
	draw_rect(Rect2(left - 12, foot - tall - 14, width + 24, 13), stone)
	draw_rect(Rect2(left - 12, foot - tall - 14, width + 24, 3), stone_light)
	draw_rect(Rect2(-7, foot - tall - 18, 14, 18), outline)
	draw_rect(Rect2(-6, foot - tall - 17, 12, 16), stone_light)
	draw_rect(Rect2(-3, foot - tall - 13, 6, 8), Color(colour, 0.9))
	# The dark beyond, seen as the leaves part.
	draw_rect(Rect2(left, foot - tall, width, tall), Color(0.04, 0.03, 0.05))
	# The two leaves.
	var gap := roundf(_open * width / 2.0)
	var leaf := width / 2.0 - gap
	if leaf > 0.0:
		for side: float in [-1.0, 1.0]:
			var x := left if side < 0.0 else roundf(gap)
			var wood := Color(0.27, 0.17, 0.11)
			draw_rect(Rect2(x, foot - tall, leaf, tall), wood)
			# Planks.
			for px in range(int(x) + 6, int(x + leaf), 9):
				draw_rect(Rect2(px, foot - tall, 1, tall), Color(0.18, 0.11, 0.07))
			# Iron bands with rivets.
			for y: float in [foot - tall + 14.0, foot - tall / 2.0, foot - 16.0]:
				draw_rect(Rect2(x, y, leaf, 5), Color(0.3, 0.3, 0.34))
				draw_rect(Rect2(x, y, leaf, 1), Color(0.52, 0.52, 0.58))
				for px in range(int(x) + 3, int(x + leaf) - 1, 8):
					draw_rect(Rect2(px, y + 2, 1, 1), Color(0.75, 0.75, 0.8))
			# The ring handle.
			if leaf > 10.0:
				var hx := (x + leaf - 8.0) if side < 0.0 else (x + 6.0)
				draw_rect(Rect2(hx, foot - tall / 2.0 + 10.0, 3, 6), Color(0.6, 0.55, 0.4))
		# The seal across the meeting of the leaves, until they part.
		if _open < 0.05:
			var pulse := 0.6 + 0.4 * sin(_time * 3.0)
			draw_rect(Rect2(-10, foot - tall / 2.0 - 10.0, 20, 20), outline)
			draw_rect(Rect2(-9, foot - tall / 2.0 - 9.0, 18, 18), Color(colour.darkened(0.3), 1.0))
			draw_rect(Rect2(-5, foot - tall / 2.0 - 5.0, 10, 10), Color(colour.lightened(0.3), pulse))
			draw_rect(Rect2(-1, foot - tall / 2.0 - 8.0, 2, 16), Color(1, 1, 1, 0.5 * pulse))
	# The threshold stone.
	draw_rect(Rect2(left - 12, foot - 3, width + 24, 4), stone_dark)


## The door side-on, in a wall that runs north-south: a thick slab of dark
## wood bound in iron between two stone posts, its top lit, the seal on
## its face; it sinks into the floor as it opens.
func _draw_side() -> void:
	var length := roundf(_span * TILE)
	var top := -length / 2.0
	var bottom := length / 2.0
	var rise := 46.0
	var outline := Color(0.07, 0.06, 0.08)
	var stone := Color(0.42, 0.41, 0.46)
	# The posts at either end: tall blocks, lit on top.
	for y: float in [top - 10.0, bottom - 6.0]:
		draw_rect(Rect2(-11, y - rise - 1, 22, rise + 18), outline)
		draw_rect(Rect2(-10, y - rise, 20, rise + 16), stone)
		draw_rect(Rect2(-10, y - rise, 20, 4), Color(0.6, 0.59, 0.64))
		draw_rect(Rect2(6, y - rise + 4, 4, rise + 12), Color(0.28, 0.27, 0.32))
		draw_rect(Rect2(-4, y - rise + 8, 8, 6), Color(colour, 0.85))
	var shown := 1.0 - _open
	if shown <= 0.0:
		return
	# The slab, sinking: its top comes down as it opens.
	var height := roundf((length + rise) * shown)
	var slab_top := bottom - height
	draw_rect(Rect2(-8, slab_top - 1, 16, height + 1), outline)
	draw_rect(Rect2(-7, slab_top, 14, height), Color(0.27, 0.17, 0.11))
	draw_rect(Rect2(-7, slab_top, 14, 4), Color(0.42, 0.29, 0.19))
	draw_rect(Rect2(3, slab_top + 4, 4, height - 4), Color(0.18, 0.11, 0.07))
	# Iron bands across it with rivets.
	var y := slab_top + 12.0
	while y < bottom - 6.0:
		draw_rect(Rect2(-7, y, 14, 4), Color(0.3, 0.3, 0.34))
		draw_rect(Rect2(-7, y, 14, 1), Color(0.52, 0.52, 0.58))
		draw_rect(Rect2(-4, y + 2, 1, 1), Color(0.75, 0.75, 0.8))
		draw_rect(Rect2(3, y + 2, 1, 1), Color(0.75, 0.75, 0.8))
		y += 22.0
	# The seal, while it stands whole.
	if _open < 0.05:
		var pulse := 0.6 + 0.4 * sin(_time * 3.0)
		var middle := roundf((slab_top + bottom) / 2.0)
		draw_rect(Rect2(-9, middle - 9, 18, 18), outline)
		draw_rect(Rect2(-8, middle - 8, 16, 16), colour.darkened(0.3))
		draw_rect(Rect2(-4, middle - 4, 8, 8), Color(colour.lightened(0.3), pulse))
