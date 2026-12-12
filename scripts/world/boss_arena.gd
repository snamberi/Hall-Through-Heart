class_name BossArena
extends Node2D
## A world boss's colosseum from inside, and the fight in it.
##
##   waiting  you come in through the gate; the master waits at the far end,
##            asleep in its entrance pose.
##   intro    a few steps onto the sand and the portcullis drops behind you;
##            the camera goes to the master, which rises (its own intro).
##   fight    one against one: nothing else is let in. Most gates stay shut
##            until the master falls; the easier masters' arenas have a lever
##            by the gate that raises it, and you may flee.
##   won      the master is dead; the gate rises for good.
##
## The portcullis is drawn here in whole pixels. The podium wall round the
## sand, the walkway on it and the tiers of seats are one picture
## (tools/bosses/arena_inside.py) laid by Stands over the room's wall cells,
## which only stop you and are not drawn.

signal won

const T := TerrainTiles.Type
const TILE := float(TerrainTiles.TILE_SIZE)
## The sand's half-width and half-depth, in tiles.
const RX := 11
const RY := 8
## Where the podium wall meets the sand, from the middle of the sand.
const FOOT := Vector2((RX + 0.5) * TILE, (RY + 0.5) * TILE)
const INTRO_SECONDS := 3.4
const DROP_SECONDS := 0.22
const RISE_SECONDS := 1.4

var room: Room
var boss: Enemy
var instances: Instances
var colour := Color(0.8, 0.6, 1.0)
## Whether a lever by the gate lets you flee.
var escape := false
## The passage cells the portcullis closes.
var gate: Array[Vector2i] = []
var gate_type := T.PATH

var _player: Player
var _state := "waiting"
var _shut := 0.0
var _lever: Prop
var _time := 0.0


## Builds the arena room for `boss_id` (its floor, wall, stands and dress),
## puts its master to sleep at the far end and returns the arena. Call
## Instances.enter with `arena.room` after.
static func make(p_instances: Instances, boss_id: String, p_boss: Enemy, player: Player, tile_set: TileSet) -> BossArena:
	var data: Dictionary = BossDB.BOSSES[boss_id]
	var theme: Dictionary = data.get("arena", {})
	var floor_type := int(theme.get("floor", T.SAND))
	var ring_type := int(theme.get("ring", T.PATH))
	var arena_room := Room.new()
	arena_room.wall_style = "hidden"
	arena_room.gloom = 0.35
	arena_room.title = "%s's Arena" % str(data["name"])
	for y in range(-RY - 4, RY + 6):
		for x in range(-RX - 4, RX + 5):
			# Sand wherever a cell's middle is inside the podium's foot (the
			# drawn wall stands on the ellipse through the outer edges of
			# the middle row and column).
			var e := pow(x * TILE / FOOT.x, 2.0) + pow(y * TILE / FOOT.y, 2.0)
			var outer := pow(x / (RX + 2.6), 2.0) + pow(y / (RY + 2.6), 2.0)
			if e <= 1.0:
				arena_room.cells[Vector2i(x, y)] = floor_type
			elif outer <= 1.0:
				arena_room.cells[Vector2i(x, y)] = T.WALL
	# The gate: a passage south through the wall, walled at its end.
	var arena := BossArena.new()
	arena.gate_type = ring_type
	for y in range(RY + 1, RY + 5):
		for x in range(-2, 3):
			var cell := Vector2i(x, y)
			if absi(x) == 2 or y == RY + 4:
				arena_room.cells[cell] = T.WALL
			else:
				arena_room.cells[cell] = ring_type
				if y == RY + 1:
					arena.gate.append(cell)
	arena_room.entry = Vector2i(0, RY + 2)
	arena_room.build(tile_set)
	# The wall cells only stop you; under the drawn podium they are sand, so
	# none of their dark tops shows where they reach inside its foot.
	var under := TileMapLayer.new()
	under.tile_set = tile_set
	under.material = TerrainTiles.ground_material()
	under.collision_enabled = false
	under.z_index = -10
	for cell in arena_room.cells:
		if arena_room.cells[cell] == T.WALL:
			under.set_cell(cell, TerrainTiles.TERRAIN_SOURCE, TerrainTiles.atlas_coords(floor_type, TerrainTiles.pick_variant(hash(cell))))
	arena_room.add_child(under)
	arena.room = arena_room
	arena.boss = p_boss
	arena.instances = p_instances
	arena._player = player
	arena.colour = data["color"]
	arena.escape = bool(data.get("escape", false))
	arena.position = arena_room.cell_position(Vector2i(0, RY + 1)) + Vector2(0, TILE / 2.0) - arena_room.position
	arena_room.add_child(arena)
	var stands := Stands.new()
	stands.room = arena_room
	stands.colour = arena.colour
	stands.ghosts = boss_id == "hollow_king"
	arena_room.add_child(stands)
	arena._dress(theme)
	# The master waits at the far end, asleep in its entrance pose.
	p_boss.position = arena_room.cell_position(Vector2i(0, -RY + 3))
	p_boss.dormant = true
	p_boss.lair_home = p_boss.position
	p_boss.died.connect(func(_e: Enemy) -> void: arena._on_won())
	# A cold light where the master waits, in its colour.
	var glow := PointLight2D.new()
	glow.texture = Prop.LIGHT
	glow.color = arena.colour
	glow.energy = 0.8
	glow.texture_scale = 2.4
	glow.position = p_boss.position - arena_room.position + Vector2(0, -40)
	arena_room.add_child(glow)
	return arena


## Braziers round the sand, statues flanking the master and bones in the
## sand (the banners are part of the stands).
func _dress(theme: Dictionary) -> void:
	var light: Color = theme.get("light", Color(1.0, 0.8, 0.55))
	for k in 10:
		var angle := -PI / 2.0 + TAU * (k + 0.5) / 10.0
		var spot := Vector2(cos(angle) * RX * 0.86, sin(angle) * RY * 0.86)
		# Keep the way in clear.
		if spot.y > RY * 0.6 and absf(spot.x) < 3.5:
			continue
		var brazier := Prop.create_decor(Prop.Decor.BRAZIER, room.cell_position(Vector2i(spot.round())), 10.0)
		brazier.add_light(1.0, 2.2, light)
		room.add_prop(brazier)
	for side: int in [-1, 1]:
		room.add_prop(Prop.create_decor(Prop.Decor.STATUE, room.cell_position(Vector2i(side * 4, -RY + 2)), 12.0))
	var random := RandomNumberGenerator.new()
	random.seed = hash(room.title)
	for i in 7:
		var cell := Vector2i(random.randi_range(-RX + 3, RX - 3), random.randi_range(-RY + 3, RY - 3))
		if cell.y > RY - 4 and absi(cell.x) < 3:
			continue
		room.add_prop(Prop.create_decor(Prop.Decor.BONES, room.cell_position(cell), 0.0))
	# The lever that raises the gate, where an arena has one.
	if escape:
		_lever = Prop.create_decor(Prop.Decor.LEVER, room.cell_position(Vector2i(-2, RY)), 0.0, "Pull the lever: raise the gate and flee", func(_p: Player) -> void: _flee())
		_lever.reach = 80.0
		room.add_prop(_lever)
	# Before the fight, the way back out is the passage itself.
	var out := Prop.create(Prop.Art.DOOR, room.cell_position(Vector2i(0, RY + 3)), 0.0, "Leave the arena", func(_p: Player) -> void:
		if _state in ["waiting", "won"]:
			instances.leave())
	out.reach = 70.0
	out.sprite().visible = false
	room.add_prop(out)


func _process(delta: float) -> void:
	_time += delta
	match _state:
		"waiting":
			if is_instance_valid(boss) and boss.brain:
				boss.brain.hold("intro")
			# A few steps onto the sand and the gate drops.
			if _player and (_player.global_position - Room.ORIGIN).y / TILE < RY - 1.0:
				_begin()
		"intro", "fight":
			_shut = minf(_shut + delta / DROP_SECONDS, 1.0)
		"won", "fled":
			_shut = maxf(_shut - delta / RISE_SECONDS, 0.0)
	queue_redraw()


func _begin() -> void:
	_state = "intro"
	for cell in gate:
		room.set_tile(cell, T.WALL)
	Audio.play("hit", 0.0, 0.0)
	_player.shake_camera(8.0)
	if not is_instance_valid(boss):
		return
	boss.wake_from_dormancy()
	if boss.brain:
		boss.brain.play_intro(INTRO_SECONDS * 0.7)
	Events.boss_engaged.emit(boss)
	await get_tree().create_timer(INTRO_SECONDS, true, false, true).timeout
	if not is_instance_valid(boss) or _state != "intro":
		return
	boss.dormant = false
	_state = "fight"
	if escape:
		Events.announcement.emit("THE GATE IS SHUT", "A lever beside it can raise it again")


func _on_won() -> void:
	_state = "won"
	for cell in gate:
		room.set_tile(cell, gate_type)
	_crumble_court()
	won.emit()


## With the master dead, whatever he called up falls with him.
func _crumble_court() -> void:
	var centre := room.cell_position(Vector2i.ZERO)
	var reach := (RX + 3.0) * TILE
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy == null or enemy == boss or enemy.is_queued_for_deletion():
			continue
		if enemy.global_position.distance_to(centre) > reach or enemy.health.is_dead():
			continue
		enemy.health.take_damage(enemy.health.max_health * 10.0)


## Raising the gate mid-fight: you get away, and the master is whole again
## next time.
func _flee() -> void:
	if _state != "fight":
		Events.announcement.emit("THE LEVER WILL NOT MOVE", "Not until the gate has fallen")
		return
	_state = "fled"
	for cell in gate:
		room.set_tile(cell, gate_type)
	Audio.play("hit", -4.0, 0.0)
	Events.announcement.emit("YOU FLEE THE ARENA", "%s will wait for you" % boss.display_name)
	await get_tree().create_timer(0.4).timeout
	instances.leave()


## The portcullis in the passage: iron bars between two stone posts under
## a lintel, sliding down out of the lintel when it drops.
func _draw() -> void:
	var width := 3.0 * TILE
	var tall := 78.0
	var left := -width / 2.0
	var stone := Color(0.42, 0.41, 0.46)
	var stone_light := Color(0.58, 0.57, 0.62)
	var stone_dark := Color(0.24, 0.23, 0.28)
	var line := Color(0.13, 0.12, 0.16)
	var iron := Color(0.36, 0.37, 0.42)
	var iron_light := Color(0.58, 0.59, 0.66)
	var iron_dark := Color(0.2, 0.2, 0.24)
	# The bars, as far down as they have come.
	var drop := roundf(tall * _shut)
	if drop > 0.0:
		var top := -tall
		for x in range(int(left) + 5, int(-left) - 3, 8):
			draw_rect(Rect2(x - 1, top, 5, drop), line)
			draw_rect(Rect2(x, top, 3, drop), iron)
			draw_rect(Rect2(x, top, 1, drop), iron_light)
			draw_rect(Rect2(x + 2, top, 1, drop), iron_dark)
			# The spikes at the foot.
			draw_rect(Rect2(x, top + drop, 3, 2), iron_dark)
			draw_rect(Rect2(x + 1, top + drop + 2, 1, 2), iron_dark)
		for y in range(int(top) + 12, int(top + drop) - 2, 16):
			draw_rect(Rect2(left + 2, y - 1, width - 4, 5), line)
			draw_rect(Rect2(left + 3, y, width - 6, 3), iron)
			draw_rect(Rect2(left + 3, y, width - 6, 1), iron_light)
	# The posts and the lintel, with the master's colour on its keystone.
	for side: float in [-1.0, 1.0]:
		var x := (left - 12.0) if side < 0.0 else (-left)
		draw_rect(Rect2(x - 1, -tall - 1, 14, tall + 1), line)
		draw_rect(Rect2(x, -tall, 12, tall), stone)
		draw_rect(Rect2(x, -tall, 3, tall), stone_light)
		draw_rect(Rect2(x + 9, -tall, 3, tall), stone_dark)
		for y in range(int(-tall) + 12, 0, 14):
			draw_rect(Rect2(x, y, 12, 1), stone_dark)
	draw_rect(Rect2(left - 13, -tall - 16, width + 26, 16), line)
	draw_rect(Rect2(left - 12, -tall - 15, width + 24, 14), stone)
	draw_rect(Rect2(left - 12, -tall - 15, width + 24, 3), stone_light)
	draw_rect(Rect2(left - 12, -tall - 3, width + 24, 2), stone_dark)
	draw_rect(Rect2(-7, -tall - 19, 14, 19), line)
	draw_rect(Rect2(-6, -tall - 18, 12, 17), stone_light)
	var pulse := 0.65 + 0.35 * sin(_time * 3.0)
	draw_rect(Rect2(-3, -tall - 14, 6, 8), Color(colour, pulse))


## The colosseum round the sand: the podium wall with its beast gates, the
## walkway, the tiers of seats and the attic, drawn as one picture centred
## on the middle of the sand; banners in the master's colour and, for the
## Hollow King, his dead court watching from the seats.
class Stands:
	extends Node2D

	const ART := "res://assets/sprites/bosses/arena_%s.png"
	## Where the middle of the sand is in those pictures
	## (CX, CY in tools/bosses/arena_inside.py).
	const CENTRE := Vector2(760, 860)
	var room: Room
	var colour := Color.WHITE
	var ghosts := false

	func _ready() -> void:
		# Over the room's floor and its (undrawn) wall cells, under everyone.
		z_index = -9
		position = room.cell_position(Vector2i.ZERO) - room.position
		_layer("inside", Color.WHITE)
		_layer("banners", colour.lerp(Color.WHITE, 0.35))
		if ghosts:
			_layer("court", Color.WHITE)

	func _layer(part: String, tint: Color) -> void:
		var sprite := Sprite2D.new()
		sprite.texture = load(ART % part)
		sprite.centered = false
		sprite.offset = -CENTRE
		sprite.modulate = tint
		add_child(sprite)
