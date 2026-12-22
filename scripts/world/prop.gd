class_name Prop
extends Node2D
## A thing standing in the world: a pillar, a chest, an altar, a cave mouth.
## Some are only scenery; others do something when the player presses F.

const SHEET: Texture2D = preload("res://assets/sprites/props.png")
const FRAMES := 14
const REACH := 70.0
const DECOR: Texture2D = preload("res://assets/sprites/decor.png")
const DECOR_FRAMES := 94
const DECOR_LIT: Texture2D = preload("res://assets/sprites/decor_lit.png")
## Treasure chests by grade, closed and open (tools/generate_chests.py):
## weathered, iron-bound, gilded, voidbound.
const CHESTS: Texture2D = preload("res://assets/sprites/chests.png")
const CHEST_GRADES := 4
## Other views of pieces that can be turned (tools/generate_turned.py).
const TURNED: Texture2D = preload("res://assets/sprites/decor_turned.png")
enum Turned { FENCE_NS, FENCE_POST, PALISADE_NS, PALISADE_POST, BENCH_N, BENCH_E, CHAIR_N, CHAIR_E }
## Fences and palisades joined to their neighbours (tools/fence_joins.py):
## a row each (fence, palisade) of 16 frames, the frame being the mask of
## neighbours of the same kind (see Join). Rails only run between pieces
## that stand side by side; a piece with none is a lone post.
const FENCE_JOINS: Texture2D = preload("res://assets/sprites/fence_joins.png")
const JOIN_FRAMES := 16
## Neighbour bits of a join mask.
enum Join { NORTH = 1, EAST = 2, SOUTH = 4, WEST = 8 }
## The step to the neighbour of each bit, north, east, south, west.
const JOIN_STEPS: Array[Vector2i] = [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)]
## The pieces that join into runs.
const JOINED: Array[int] = [Decor.FENCE, Decor.PALISADE]
## Facings: the way a seat faces, or for a fence south/north = running
## east-west, east/west = running north-south.
enum Facing { SOUTH, EAST, NORTH, WEST }
const TURNABLE: Array[int] = [Decor.FENCE, Decor.PALISADE, Decor.BENCH, Decor.CHAIR]
enum Decor { FLOOR, RUBBLE, STATUE, BRAZIER, BANNER, BONES, CRATE, BARREL, WELL, FENCE, LANTERN, STALL, SIGNPOST,
	RUG, SHELF, PLANT_POT, TABLE, CHAIR, CANDLES, CAGE, TENT, OBELISK, PALISADE, SPIKE_TRAP, BALLISTA, SOIL, SCARECROW,
	TORCH, FIREPLACE, WAYSTONE, WAYSTONE_LIT, GRAVESTONE, RUINED_TOWER, CART,
	ROOT_CUTTER, ROOT_DELVER, ROOT_TENDER, ROOT_HOLLOW, FARMHOUSE, FURNACE, TROPHY_STAND,
	ANVIL, WEAPON_RACK, BENCH, HAY_BALE, FLOWER_BED, CUPBOARD, FOUNTAIN, STONE_PLANTER,
	STANDING_STONE, CARVED_PILLAR, RUNE_STELE, CHIME_STONE, STONE_PEDESTAL, STONE_SHARD,
	MANOR, IRON_GATE, CARRIAGE, HATCH, HORN_POST,
	WRITING_DESK, CAULDRON, HERB_RACK, JAR_SHELF, LOOM, SPINNING_WHEEL, GRAIN_SACKS, TOOL_RACK,
	PELT_RUG, ANTLER_MOUNT, STOOL, FIREWOOD, DRESSER, CRADLE, POTS_RACK, YARN_BASKET, MENHIR, LEVER, ANSWER_TABLET,
	WAYGATE,
	ELF_LAMP, ELF_HANGING, ELF_BASIN, DWARF_KEG, DWARF_TABLE, DWARF_TROPHY, GOBLIN_TOTEM, GOBLIN_SCRAP, GOBLIN_BED,
	WALL_TORCH, COBWEB, WALL_CARVING, CHAINS, IVY_WALL }
static var LIGHT: Texture2D = _make_light()
## Frame numbers in the sheet.
enum Art { PILLAR, WALL, CHEST, CHEST_OPEN, ALTAR, CAVE, PORTAL, LADDER, TABLE, BED, DOOR, CAMPFIRE, TOTEM, HOUSE }

## What the prompt says, e.g. "Open the chest". Empty for scenery.
var prompt_text := "":
	set(value):
		prompt_text = value
		# Anything given something to say can be used, whenever that is.
		if value != "" and not is_in_group("props"):
			add_to_group("props")
## Called with the player when they interact.
var on_interact: Callable
## How close the player must be to use it; big things reach further.
var reach := REACH
## Free text for whoever placed this (a structure key, a kind name).
var tag := ""
## The radius it blocks (0 for walk-through scenery).
var solid_radius := 0.0

var _sprite: Sprite2D
## Hits left before a crate or barrel breaks (0: it can't be broken).
var hits_left := 0
## Crates and barrels broken in the world, by where they stood; saved with
## the structures, so a broken one stays broken.
static var broken: Dictionary = {}


## `solid` is the radius of the collision circle, or 0 to walk through.
static func create(art: Art, at: Vector2, solid: float = 0.0, prompt: String = "", action: Callable = Callable()) -> Prop:
	var prop := Prop.new()
	prop.position = at
	prop.prompt_text = prompt
	prop.on_interact = action
	prop._sprite = Sprite2D.new()
	prop._sprite.texture = SHEET
	prop._sprite.hframes = FRAMES
	prop._sprite.frame = art
	prop._sprite.position.y = -22.0
	prop._sprite.add_to_group("occluders")
	prop.add_child(prop._sprite)
	prop.solid_radius = solid
	if solid > 0.0:
		var body := StaticBody2D.new()
		var shape := CollisionShape2D.new()
		var circle := CircleShape2D.new()
		circle.radius = solid
		shape.shape = circle
		body.add_child(shape)
		prop.add_child(body)
	if prompt != "":
		prop.add_to_group("props")
	return prop


## The peoples' buildings (tools/generate_houses.py): 256 x 256 frames drawn
## at the size they stand, one row each for human, elf and dwarf houses
## (15 apiece) and a fourth for goblin tents; and the castle, 256 x 224.
## Where each one's door, chimney and walls are is in house_art.gd.
const HOUSES: Texture2D = preload("res://assets/sprites/houses.png")
const CASTLE: Texture2D = preload("res://assets/sprites/castle.png")
enum People { HUMAN, ELF, DWARF, GOBLIN }
const HOUSE_VARIANTS := 15
const HOUSE_ART := preload("res://scripts/world/house_art.gd")


## A building of one of the peoples, standing with its base on `at`.
static func create_building(people: int, variant: int, at: Vector2, solid: float = 34.0, prompt: String = "", action: Callable = Callable()) -> Prop:
	var prop := create(Art.HOUSE, at, 0.0, prompt, action)
	prop._sprite.texture = HOUSES
	prop._sprite.hframes = HOUSE_VARIANTS
	prop._sprite.vframes = 4
	prop._sprite.frame = people * HOUSE_VARIANTS + posmod(variant, HOUSE_VARIANTS)
	prop._sprite.position.y = HOUSE_ART.SPRITE_Y
	prop.set_meta("building", people)
	var key := "%d,%d" % [people, posmod(variant, HOUSE_VARIANTS)]
	prop.set_meta("door", float(HOUSE_ART.DOORS.get(key, 0.0)))
	if solid > 0.0:
		prop.set_walls(HOUSE_ART.FOOTPRINTS.get(key, Rect2(-50, -10, 100, 24)))
	return prop


const STRUCTURES: Texture2D = preload("res://assets/sprites/structures.png")
const BANNERS: Texture2D = preload("res://assets/sprites/banners.png")
const STRUCTURE_ART := preload("res://scripts/world/structure_art.gd")


## One of the structures drawn at house scale (a market stall, a smithy, a
## merchant's pavilion, a ruined watchtower, a mausoleum, a crypt's way
## down, a shrine, a barn), its front's middle on `at`, solid over the
## ground it covers unless `solid` is false.
static func create_structure(kind: String, at: Vector2, solid: bool = true, prompt: String = "", action: Callable = Callable()) -> Prop:
	var prop := create(Art.HOUSE, at, 0.0, prompt, action)
	prop._sprite.texture = STRUCTURES
	prop._sprite.hframes = STRUCTURE_ART.FRAMES.size()
	prop._sprite.vframes = 1
	prop._sprite.frame = int(STRUCTURE_ART.FRAMES[kind])
	prop._sprite.position.y = STRUCTURE_ART.SPRITE_Y
	prop.set_meta("structure", kind)
	prop.set_meta("door", float(STRUCTURE_ART.DOORS.get(kind, 0.0)))
	if solid:
		prop.set_walls(STRUCTURE_ART.FOOTPRINTS[kind])
	else:
		prop.reach = maxf(prop.reach, 70.0)
	return prop


## Gives a building solid walls over the ground it stands on (a rectangle
## relative to its position), and the reach to use its door from anywhere
## along its front.
func set_walls(footprint: Rect2) -> void:
	for child in get_children():
		if child is StaticBody2D:
			remove_child(child)
			child.queue_free()
	var body := StaticBody2D.new()
	var shape := CollisionShape2D.new()
	var box := RectangleShape2D.new()
	box.size = footprint.size
	shape.shape = box
	shape.position = footprint.get_center()
	body.add_child(shape)
	add_child(body)
	solid_radius = maxf(footprint.size.x, footprint.size.y) * 0.5
	set_meta("footprint", footprint)
	reach = maxf(reach, footprint.size.x * 0.5 + 34.0)


## Where a building's door is (just before its step), beside its own
## position; its parent is set at the origin of the world.
func door_spot() -> Vector2:
	return position + Vector2(float(get_meta("door", 0.0)), 24.0)


## The castle of a village with a king: its gate on `at`. The art
## (tools/generate_houses.py, castle()) is 512 x 384 with the gate's middle
## at column 256 and the ground on row 376.
static func create_castle(at: Vector2) -> Prop:
	var prop := create(Art.HOUSE, at, 0.0)
	prop._sprite.texture = CASTLE
	prop._sprite.hframes = 1
	prop._sprite.frame = 0
	prop._sprite.position = Vector2(0.0, 10.0 - (376.0 - 192.0))
	prop.set_meta("building", -1)
	# The ground its walls stand on, for the worn earth and shadow round it
	# (not "footprint", which marks walls for plots and spacing).
	prop.set_meta("ground", Rect2(-170.0, -148.0, 340.0, 158.0))
	var body := StaticBody2D.new()
	# The walls and courtyard: the gate stands in the front wall's middle;
	# the curtain wall runs 140 either side and 150 back.
	for part: Array in [[Vector2(-92.0, 0.0), Vector2(148.0, 20.0)], [Vector2(92.0, 0.0), Vector2(148.0, 20.0)],
			[Vector2(0.0, -78.0), Vector2(340.0, 140.0)]]:
		var shape := CollisionShape2D.new()
		var box := RectangleShape2D.new()
		box.size = part[1]
		shape.shape = box
		shape.position = part[0]
		body.add_child(shape)
	prop.add_child(body)
	prop.reach = maxf(prop.reach, 260.0)
	return prop


## Whether a prop is a house (old or new) for keeping plots clear of it.
func is_house() -> bool:
	return has_meta("building") or has_meta("structure") or (_sprite != null and _sprite.texture == SHEET and _sprite.frame == Art.HOUSE)


## Things lying flat on the floor cast no shadow.
const FLAT_ART: Array[int] = [Art.CAVE, Art.LADDER, Art.DOOR, Art.PORTAL]
const NOT_FLAT: Array[int] = []
const FLAT_DECOR: Array[int] = [Decor.FLOOR, Decor.RUBBLE, Decor.BONES, Decor.RUG, Decor.SOIL, Decor.SPIKE_TRAP, Decor.PELT_RUG]


## Hangs on a wall (ivy, carvings, cobwebs, chains, wall torches): it
## shares the wall's tile on purpose.
func is_wall_dressing() -> bool:
	return _sprite != null and _sprite.texture == DECOR and _sprite.frame in [Decor.IVY_WALL, Decor.WALL_CARVING, Decor.COBWEB, Decor.CHAINS, Decor.WALL_TORCH]


## Turns a fence, palisade, bench or chair to face one of the four ways
## (see Facing), showing the view drawn for it. `post` shows a fence's or
## palisade's lone post (an end or a corner of a run).
func set_facing(facing: int, post: bool = false) -> void:
	if _sprite == null:
		return
	var art := base_decor()
	if not art in TURNABLE:
		return
	set_meta("facing", facing)
	var texture: Texture2D = DECOR
	var frame := art
	var mirrored := false
	match art:
		Decor.FENCE, Decor.PALISADE:
			if post:
				texture = TURNED
				frame = Turned.FENCE_POST if art == Decor.FENCE else Turned.PALISADE_POST
			elif facing in [Facing.EAST, Facing.WEST]:
				texture = TURNED
				frame = Turned.FENCE_NS if art == Decor.FENCE else Turned.PALISADE_NS
		Decor.BENCH, Decor.CHAIR:
			match facing:
				Facing.NORTH:
					texture = TURNED
					frame = Turned.BENCH_N if art == Decor.BENCH else Turned.CHAIR_N
				Facing.EAST, Facing.WEST:
					texture = TURNED
					frame = Turned.BENCH_E if art == Decor.BENCH else Turned.CHAIR_E
					mirrored = facing == Facing.WEST
	_sprite.texture = texture
	_sprite.vframes = 1
	_sprite.hframes = DECOR_FRAMES if texture == DECOR else Turned.size()
	_sprite.frame = frame
	_sprite.flip_h = mirrored
	_refresh_sun_shadow()


## Shows a fence or palisade joined to the neighbours in `mask` (see Join):
## its post, and rails toward each of them.
func set_join(mask: int) -> void:
	if _sprite == null:
		return
	var art := base_decor()
	if not art in JOINED:
		return
	set_meta("join", mask)
	var row: int = JOINED.find(art)
	_sprite.texture = FENCE_JOINS
	_sprite.vframes = JOINED.size()
	_sprite.hframes = JOIN_FRAMES
	_sprite.frame = row * JOIN_FRAMES + (mask & (JOIN_FRAMES - 1))
	_sprite.flip_h = false
	_refresh_sun_shadow()


## A still shadow (SunShadow.cast) is a copy of the picture it was cast
## from: when a piece changes its view after it stands (a fence joining a
## new neighbour), its shadow takes the new view too.
func _refresh_sun_shadow() -> void:
	if _sprite == null:
		return
	for child: Node in get_children():
		var shadow := child as Sprite2D
		if shadow == null or shadow == _sprite or shadow.z_index != -8:
			continue
		if not shadow.texture in [DECOR, TURNED, FENCE_JOINS]:
			continue
		shadow.texture = _sprite.texture
		shadow.vframes = _sprite.vframes
		shadow.hframes = _sprite.hframes
		shadow.frame = _sprite.frame
		shadow.flip_h = _sprite.flip_h


## The decor this prop was made as, whatever view it shows now.
func base_decor() -> int:
	if has_meta("decor"):
		return int(get_meta("decor"))
	return _sprite.frame if _sprite != null and _sprite.texture == DECOR else -1


## Joins fences and palisades among `props` into runs: each looks at its
## four neighbours and shows rails toward every one of the same kind, so
## straight runs, corners, T-junctions and crossings all join up, and a
## piece left on its own is a lone post. Call it again after one is placed
## or taken away; every piece is looked at afresh.
static func join_runs(props: Array) -> void:
	var cells := {}
	for node: Variant in props:
		var prop := node as Prop
		if prop and prop.base_decor() in JOINED:
			cells[join_cell(prop.position)] = prop
	for cell: Vector2i in cells:
		var prop: Prop = cells[cell]
		var kind := prop.base_decor()
		prop.set_join(join_mask(cell, kind, cells))
		var toward: Array[Vector2] = []
		for step: Vector2i in JOIN_STEPS:
			var other: Prop = cells.get(cell + step)
			if other and other.base_decor() == kind:
				toward.append(other.position - prop.position)
		prop.set_rails(toward)


## Gives a solid fence or palisade a wall along each of its rails, out to
## halfway toward each neighbour in `toward` (offsets to them), where the
## neighbour's own rail starts: a joined run blocks along its whole length,
## not just at its posts, and a gap left in a run stays a way through. A
## piece you walk through (solid 0) gets none.
func set_rails(toward: Array[Vector2]) -> void:
	var old := get_node_or_null("Rails")
	if old:
		remove_child(old)
		old.queue_free()
	if solid_radius <= 0.0 or toward.is_empty():
		return
	var body := StaticBody2D.new()
	body.name = "Rails"
	var thick := 2.0 * minf(solid_radius, RAIL_HALF_THICKNESS)
	for offset: Vector2 in toward:
		var length := offset.length() * 0.5
		if length <= 0.0:
			continue
		var rect := RectangleShape2D.new()
		rect.size = Vector2(length, thick)
		var shape := CollisionShape2D.new()
		shape.shape = rect
		shape.position = offset * 0.25
		shape.rotation = offset.angle()
		body.add_child(shape)
	add_child(body)


## The tile a piece stands on, for joining.
static func join_cell(at: Vector2) -> Vector2i:
	return Vector2i((at / TILE_STEP).floor())


## The neighbours of `cell` holding a piece of `kind` (a Decor), as a mask
## of Join bits. `cells` maps a tile to its Prop, or to the Decor it holds.
static func join_mask(cell: Vector2i, kind: int, cells: Dictionary) -> int:
	var mask := 0
	for i: int in JOIN_STEPS.size():
		var other: Variant = cells.get(cell + JOIN_STEPS[i])
		var other_kind := -1
		if other is Prop:
			other_kind = (other as Prop).base_decor()
		elif other is int:
			other_kind = int(other)
		if other_kind == kind:
			mask |= 1 << i
	return mask


const TILE_STEP := 44.0
## Half the thickness of the wall along a fence's rails (no more than the
## post's own radius).
const RAIL_HALF_THICKNESS := 8.0


## Lies flat on the ground (rugs, soil, rubble, bones, doors in the
## ground): walked over, never stood behind.
func is_flat() -> bool:
	if get_meta("flat", false):
		return true
	if _sprite == null:
		return false
	if _sprite.texture == DECOR:
		return _sprite.frame in FLAT_DECOR
	if _sprite.texture == SHEET:
		return _sprite.frame in FLAT_ART
	return false


func _ready() -> void:
	if hits_left > 0 and broken.has(break_key()):
		queue_free()
		return
	add_to_group("world_props")
	# Lamps, torches, candles and hearths always burn, with or without a
	# glow cast round them.
	_light_flames()
	# Flat things lie under everyone's feet: never sorted against people
	# standing on them and never faded as if something stood behind them.
	if is_flat():
		z_index = mini(z_index, -5)
		if _sprite:
			_sprite.remove_from_group("occluders")
	# A portal stone lies flat but its swirl still turns in it.
	if _sprite and _sprite.texture == SHEET and _sprite.frame == Art.PORTAL:
		var swirl := PortalFX.new()
		swirl.position = Vector2(0, -24)
		add_child(swirl)
	if z_index < 0 or _sprite == null:
		return
	var flat: Array[int] = FLAT_DECOR if _sprite.texture == DECOR else FLAT_ART if _sprite.texture == SHEET else NOT_FLAT
	if not _sprite.frame in flat:
		SunShadow.cast(_sprite)
		var ground: Variant = get_meta("ground") if has_meta("ground") else (get_meta("footprint") if has_meta("footprint") else null)
		if is_house() and ground is Rect2:
			# A building stands on worn ground in its own shadow.
			BuildingGround.under(self, ground as Rect2, float(get_meta("door", 0.0)))
		else:
			ContactShadow.under(_sprite)
		# Snow settles on it (unless it was given its own, like a roof's).
		if _sprite.material == null:
			_sprite.material = Wind.still
	if _sprite.texture == DECOR and _sprite.frame == Decor.BANNER:
		_sprite.material = Wind.material



## The ruins of the dead god (tools/generate_ruins.py): big pieces, each
## in a 160 x 144 cell standing on its bottom.
const RUINS: Texture2D = preload("res://assets/sprites/ruins.png")
enum Ruin { COLOSSUS_FACE, COLOSSUS_HAND, BROKEN_ARCH, ARCH_STUMPS, COLUMN_DRUM, FALLEN_STONES }


static func create_ruin(index: int, at: Vector2, solid: float = 0.0, prompt: String = "", action: Callable = Callable()) -> Prop:
	var prop := create(Art.PILLAR, at, solid, prompt, action)
	prop._sprite.texture = RUINS
	prop._sprite.hframes = 1
	prop._sprite.frame = 0
	prop._sprite.region_enabled = true
	prop._sprite.region_rect = Rect2(index * 160, 0, 160, 144)
	prop._sprite.position.y = -64.0
	prop.reach = 70.0
	return prop


## A prop drawn from the decor sheet (tools/generate_flora.py) instead.
static var _decor_icons: Dictionary = {}


## One decor frame as an inventory icon.
static func decor_icon(index: int) -> Texture2D:
	if not _decor_icons.has(index):
		var atlas := AtlasTexture.new()
		# Fire props are drawn unlit (a live flame burns on them in the
		# world); their icons come from the sheet with the fire painted in.
		atlas.atlas = DECOR_LIT if DECOR_FLAMES.has(index) else DECOR
		atlas.region = Rect2(index * 64 + 4, 4, 56, 56)
		_decor_icons[index] = atlas
	return _decor_icons[index]


static func create_decor(index: int, at: Vector2, solid: float = 0.0, prompt: String = "", action: Callable = Callable()) -> Prop:
	var prop := create(Art.PILLAR, at, solid, prompt, action)
	prop._sprite.texture = DECOR
	prop._sprite.hframes = DECOR_FRAMES
	prop._sprite.frame = index
	prop.set_meta("decor", index)
	# Flat things (soil, rugs, rubble, traps) are drawn centred on their
	# own tile and cover it, no more (tools/fit_one_tile.py); standing
	# things keep their foot near the tile's bottom as every prop does.
	if index in FLAT_DECOR:
		prop._sprite.position.y = 0.0
	# Banners and hangings stir in the wind, frame by frame.
	if index == Decor.BANNER or index == Decor.ELF_HANGING:
		prop._sprite.texture = BANNERS
		prop._sprite.hframes = ClothFlap.FRAMES
		prop._sprite.vframes = 2
		var flap := ClothFlap.new()
		flap.sprite = prop._sprite
		flap.row = 0 if index == Decor.BANNER else 1
		prop._sprite.frame = flap.row * ClothFlap.FRAMES
		prop.add_child(flap)
	# Crates and barrels found in the world can be smashed open.
	if index == Decor.CRATE or index == Decor.BARREL:
		prop.hits_left = 1 if index == Decor.CRATE else 2
		prop.add_to_group("breakables")
	return prop


func break_key() -> String:
	return "%d,%d" % [roundi(global_position.x), roundi(global_position.y)]


## Broken in another player's game: bursts here too, without spilling
## anything (what was in it went to whoever broke it).
func shatter_quietly() -> void:
	broken[break_key()] = true
	var wood: Array[Color] = [Color("8a6a48"), Color("6b4f36"), Color("a8875c"), Color("4a3626")]
	Debris.spawn(get_parent(), global_position + Vector2(0, -6), wood, 12)
	remove_from_group("breakables")
	queue_free()


## Takes a blow: a shake, and after enough of them the thing bursts into
## splinters and spills 1 to 3 things.
func take_hit(player: Player) -> void:
	if hits_left <= 0:
		return
	hits_left -= 1
	Audio.play("chop", -6.0, 0.15)
	if hits_left > 0:
		var shake := create_tween()
		for step: float in [3.0, -3.0, 2.0, 0.0]:
			shake.tween_property(_sprite, "position:x", step, 0.04)
		_sprite.modulate = Color(1.5, 1.4, 1.3)
		shake.tween_property(_sprite, "modulate", Color.WHITE, 0.12)
		return
	broken[break_key()] = true
	var wood: Array[Color] = [Color("8a6a48"), Color("6b4f36"), Color("a8875c"), Color("4a3626")]
	if _sprite.frame == Decor.BARREL:
		wood.append(Color("7a7680"))
	Debris.spawn(get_parent(), global_position + Vector2(0, -6), wood, 16)
	Audio.play("hit", -4.0, 0.2)
	var loot: Node = player.get_parent().get_node_or_null("Loot")
	if loot:
		for thing: Variant in roll_breakable(player.leveling.level, _sprite.frame == Decor.BARREL):
			var spot := global_position + Vector2(randf_range(-14.0, 14.0), randf_range(-6.0, 10.0))
			if thing is int:
				loot.drop_gold(thing, spot)
			else:
				loot.drop_item(thing, spot)
	remove_from_group("breakables")
	queue_free()


## What spills out: 1 to 3 things (an int is a pile of gold). Barrels lean
## to food and drink, crates to supplies.
static func roll_breakable(level: int, barrel: bool) -> Array:
	var table: Array = [["oak_wood", 3.0, 1, 3], ["torch", 2.0, 1, 2], ["bandage", 1.5, 1, 2], ["healing_herb", 2.0, 1, 2],
		["health_potion", 0.7, 1, 1], ["wheat_seeds", 1.0, 1, 3], ["leather", 0.8, 1, 2], ["gold", 3.0, 0, 0]]
	if barrel:
		table.append_array([["wild_berries", 3.0, 1, 4], ["bread", 2.0, 1, 2], ["hunters_brew", 1.0, 1, 1], ["carrot", 1.5, 1, 3]])
	var total := 0.0
	for entry: Array in table:
		total += entry[1]
	var result: Array = []
	for i in randi_range(1, 3):
		var roll := randf() * total
		for entry: Array in table:
			roll -= entry[1]
			if roll <= 0.0:
				if entry[0] == "gold":
					result.append(randi_range(2, 6) + level * 2)
				elif ItemDB.ITEMS.has(entry[0]):
					result.append(Item.create(entry[0], randi_range(entry[2], entry[3])))
				break
	return result


## Where the flames sit on things that burn: [where the flame's base
## stands, size, smoke, flame sheet] for each one (candles have several).
## Live flames, placed on the wicks, bowls and logs of the art (the art
## itself is drawn unlit, so fire is never painted twice): [base of the
## flame from the prop's foot, size, smoke, flame sheet]. A decor sprite's
## pixel (x, y) in its 64 x 64 frame is (x - 32, y - 53) here.
const ART_FLAMES := {Art.CAMPFIRE: [[Vector2(0, -5), 1.25, true, "campfire"]],
	Art.ALTAR: [[Vector2(0, -27), 0.6, false, "torch"]]}
const DECOR_FLAMES := {
	Decor.BRAZIER: [[Vector2(0, -26), 1.0, true, "brazier"], [Vector2(-7, -26), 0.5, false, "torch"], [Vector2(7, -26), 0.5, false, "torch"]],
	Decor.LANTERN: [[Vector2(0, -34), 0.35, false, "candle"]],
	Decor.CANDLES: [[Vector2(-8, -12), 0.3, false, "candle"], [Vector2(-1, -18), 0.3, false, "candle"], [Vector2(6, -10), 0.3, false, "candle"], [Vector2(-4, -8), 0.3, false, "candle"]],
	Decor.TORCH: [[Vector2(0, -34), 0.6, false, "torch"]],
	Decor.WALL_TORCH: [[Vector2(0, -40), 0.6, false, "torch"]],
	Decor.FIREPLACE: [[Vector2(0, 2), 1.2, true, "hearth"], [Vector2(-17, -41), 0.3, false, "candle"], [Vector2(19, -41), 0.3, false, "candle"]],
}


## Props that burn are drawn whole, frame by frame, with their fire in
## them (tools/generate_fire_props.py): decor frame -> row, and the same
## for the props sheet. Six frames to a row.
const FIRE_PROPS: Texture2D = preload("res://assets/sprites/fire_props.png")
const FIRE_FRAMES := 6
const FIRE_ROWS := 8
const DECOR_FIRE_ROWS := {Decor.BRAZIER: 0, Decor.LANTERN: 1, Decor.CANDLES: 2, Decor.TORCH: 3, Decor.WALL_TORCH: 4, Decor.FIREPLACE: 5}
const ART_FIRE_ROWS := {Art.CAMPFIRE: 6, Art.ALTAR: 7}


## Sets its fire burning, once.
func _light_flames() -> void:
	if _sprite == null or has_meta("flames_lit"):
		return
	set_meta("flames_lit", true)
	var rows: Dictionary = DECOR_FIRE_ROWS if _sprite.texture == DECOR else ART_FIRE_ROWS if _sprite.texture == SHEET else {}
	if rows.has(_sprite.frame):
		var row: int = rows[_sprite.frame]
		_sprite.frame = 0
		_sprite.texture = FIRE_PROPS
		_sprite.hframes = FIRE_FRAMES
		_sprite.vframes = FIRE_ROWS
		_sprite.frame = row * FIRE_FRAMES
		var loop := FireLoop.new()
		loop.sprite = _sprite
		loop.row = row
		add_child(loop)
		return
	var flames: Array = (DECOR_FLAMES if _sprite.texture == DECOR else ART_FLAMES if _sprite.texture == SHEET else {}).get(_sprite.frame, [])
	for entry: Array in flames:
		var flame := FlameFX.new()
		flame.position = entry[0]
		flame.size = entry[1]
		flame.smoke = entry[2]
		flame.kind = entry[3]
		add_child(flame)


## Adds a warm glow around the prop, for torches, braziers, and lanterns,
## and sets its fire burning.
func add_light(strength: float = 0.9, light_radius: float = 1.6, tint := Color(1.0, 0.82, 0.55)) -> void:
	_light_flames()
	# Simple lighting (graphics settings): the flame, but no glow round it.
	if GameSettings.lighting == 0:
		return
	if GameSettings.lighting >= 3:
		strength *= 1.12
		light_radius *= 1.15
	var light := FlickerLight.new()
	light.texture = LIGHT
	light.texture_scale = light_radius
	light.energy = strength
	light.base_energy = strength
	light.base_scale = light_radius
	light.color = tint
	light.position.y = -30.0
	add_child(light)


func set_art(art: Art) -> void:
	if chest_grade >= 0 and art in [Art.CHEST, Art.CHEST_OPEN]:
		_sprite.frame = chest_grade * 2 + (1 if art == Art.CHEST_OPEN else 0)
		return
	_sprite.frame = art


## Which grade of treasure chest this is (-1: the plain storage chest).
var chest_grade := -1


## Shows this chest as a treasure chest of `grade` (0 weathered .. 3
## voidbound), keeping whether it is open.
func set_chest_grade(grade: int) -> void:
	var opened: bool = _sprite.texture == SHEET and _sprite.frame == Art.CHEST_OPEN
	if chest_grade >= 0:
		opened = _sprite.frame % 2 == 1
	chest_grade = clampi(grade, 0, CHEST_GRADES - 1)
	_sprite.texture = CHESTS
	_sprite.hframes = CHEST_GRADES * 2
	set_art(Art.CHEST_OPEN if opened else Art.CHEST)


## The grade of chest that suits loot this rich: the better the hoard, the
## grander the box it is kept in.
static func grade_for(richness: float) -> int:
	if richness < 1.0:
		return 0
	if richness < 2.0:
		return 1
	if richness < 3.0:
		return 2
	return 3


func sprite() -> Sprite2D:
	return _sprite


## Stops this prop being something to interact with.
func disarm() -> void:
	prompt_text = ""
	remove_from_group("props")


func interact(player: Player) -> void:
	if on_interact.is_valid():
		on_interact.call(player)


static func _make_light() -> Texture2D:
	var gradient := Gradient.new()
	gradient.set_color(0, Color(1, 1, 1, 1))
	gradient.set_color(1, Color(1, 1, 1, 0))
	var texture := GradientTexture2D.new()
	texture.gradient = gradient
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	texture.width = 128
	texture.height = 128
	return texture


## Plays a burning prop's frames, each prop at its own pace and phase so a
## row of torches never flickers in step. In the "fires" group, so the
## world knows where fires burn.
class FireLoop:
	extends Node2D
	var sprite: Sprite2D
	var row := 0
	var _t := randf() * 10.0
	var _speed := randf_range(7.0, 9.5)
	var _shown := -1

	func _ready() -> void:
		add_to_group("fires")

	func _process(delta: float) -> void:
		_t += delta * _speed
		var frame := int(_t) % Prop.FIRE_FRAMES
		if frame != _shown and is_instance_valid(sprite):
			_shown = frame
			sprite.frame = row * Prop.FIRE_FRAMES + frame
