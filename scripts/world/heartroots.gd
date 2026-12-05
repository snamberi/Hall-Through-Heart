class_name Heartroots
extends Node2D
## The Heartroots: the dead god's veins under the land. Dormant root-nodes
## lie here and there in the wild as cracked ground with a faint red pulse.
## Each has a temper that decides what it craves; fed, it wakes. Two woken
## roots can be bound by carrying a root thread from one to the other, and
## a red vein grows across the ground between them.
##
## Land held by the network changes: monsters inside it strike softer, and
## crops sown there grow faster. Things that feed on the heart gnaw the
## veins: some mornings a vein is found cut, grey until it is mended with
## what its root craves.

const REGION := 48
const CHANCE := 0.5
## How far a thread may be carried, in tiles.
const LINK_REACH := 64.0
## How far round a bound root the network's hold reaches, in tiles.
const HOLD := 18.0
## Each morning, the chance a whole vein has been gnawed through.
const GNAW_CHANCE := 0.15
## What each temper craves: [item, how many].
const TEMPERS := {
	"warm": {"name": "Warm", "wants": [["ember_core", 1], ["emberbloom", 3]], "color": Color(1.0, 0.5, 0.3)},
	"cold": {"name": "Cold", "wants": [["frost_lily", 3], ["frost_pelt", 1]], "color": Color(0.6, 0.85, 1.0)},
	"hungry": {"name": "Hungry", "wants": [["bone", 5], ["hare_meat", 3]], "color": Color(0.95, 0.35, 0.35)},
	"sorrowful": {"name": "Sorrowful", "wants": [["essence", 2], ["heart_shard", 1]], "color": Color(0.75, 0.55, 1.0)},
}
const T := TerrainTiles.Type
## The root's own art: asleep, awake (tools/generate_heartroot.py).
const ART: Texture2D = preload("res://assets/sprites/heartroot.png")

signal changed

## Woken roots: cell key -> true.
var woken: Dictionary = {}
## Bound veins: [{"a": key, "b": key, "cut": bool}].
var links: Array = []
## The root a thread is being carried from ("" when none).
var thread_from := ""

var _world: World
var _player: Player
var _by_chunk: Dictionary = {}
var _props: Dictionary = {}
var _veins: Node2D
var _time := 0.0
var _redraw_left := 0.0


func _ready() -> void:
	add_to_group("heartroots")
	SaveGame.register("heartroots", self)


func setup(world: World, player: Player, day_night: DayNight) -> void:
	_world = world
	_player = player
	world.chunk_built.connect(_on_chunk_built)
	world.chunk_freed.connect(_on_chunk_freed)
	day_night.day_changed.connect(_on_new_day)
	_veins = Node2D.new()
	_veins.z_index = -7
	_veins.z_as_relative = false
	_veins.draw.connect(_draw_veins)
	add_child(_veins)


static func key_of(cell: Vector2i) -> String:
	return "%d,%d" % [cell.x, cell.y]


static func cell_from(key: String) -> Vector2i:
	var parts := key.split(",")
	return Vector2i(int(parts[0]), int(parts[1]))


## The root in a region, if one lies there: its cell, or null.
func root_in(region: Vector2i) -> Variant:
	var generator := _world.generator
	var random := RandomNumberGenerator.new()
	random.seed = hash(Vector3i(region.x, region.y, generator.world_seed + 6161))
	if random.randf() > CHANCE:
		return null
	var cell := region * REGION + Vector2i(random.randi_range(8, REGION - 8), random.randi_range(8, REGION - 8))
	if Vector2(cell).length() < 60.0 or not generator.is_dry_land(cell) or generator.village_near(cell) != null:
		return null
	# The god's roots run deep: they only break the ground far out, where the
	# land is near the level they open at (Unlocks).
	if generator.enemy_level_at(cell) < int(Unlocks.level_of("heartroots") * 0.85):
		return null
	if generator.tile_type_at(cell) in [T.PATH, T.TRACK] or generator.on_road(cell):
		return null
	# Not inside a structure's grounds, where it stood on ruins and shrines.
	var structures: Structures = get_parent().get_node_or_null("Structures") if is_inside_tree() else null
	if structures != null and structures.is_reserved(cell):
		return null
	return cell


func temper_of(key: String) -> String:
	var tempers: Array = TEMPERS.keys()
	return tempers[absi(hash(key + "temper")) % tempers.size()]


## What a root craves: [item, count], one of its temper's two wants.
func craving_of(key: String) -> Array:
	var wants: Array = TEMPERS[temper_of(key)]["wants"]
	return wants[absi(hash(key + "want")) % wants.size()]


func is_bound(key: String) -> bool:
	return links.any(func(l: Dictionary) -> bool: return (l["a"] == key or l["b"] == key) and not l["cut"])


## Whether a place lies in the network's hold: near a root with an unbroken
## vein.
func holds(at: Vector2) -> bool:
	var cell := _world.world_to_cell(at)
	for link: Dictionary in links:
		if link["cut"]:
			continue
		for end: String in [link["a"], link["b"]]:
			if Vector2(cell - cell_from(end)).length() <= HOLD:
				return true
	return false


func _on_chunk_built(chunk: Vector2i) -> void:
	var bounds := Rect2i(chunk * World.CHUNK_SIZE, Vector2i(World.CHUNK_SIZE, World.CHUNK_SIZE))
	var region := Vector2i((Vector2(bounds.get_center()) / REGION).floor())
	var placed: Array = []
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var cell: Variant = root_in(region + Vector2i(dx, dy))
			if cell == null or not bounds.has_point(cell):
				continue
			placed.append(_make_root(cell))
	if not placed.is_empty():
		_by_chunk[chunk] = placed


func _on_chunk_freed(chunk: Vector2i) -> void:
	for node: Variant in _by_chunk.get(chunk, []):
		if is_instance_valid(node):
			_props.erase((node as Node).get_meta("root_key", ""))
			node.queue_free()
	_by_chunk.erase(chunk)


func _make_root(cell: Vector2i) -> Prop:
	var key := key_of(cell)
	var root := Prop.create_decor(Prop.Decor.ROOT_HOLLOW, _world.cell_to_world(cell), 14.0)
	root.sprite().frame = 0
	root.sprite().texture = ART
	root.sprite().hframes = 2
	root.sprite().vframes = 1
	root.set_meta("root_key", key)
	var glow := RootGlow.new()
	glow.roots = self
	glow.key = key
	root.add_child(glow)
	root.on_interact = func(player: Player) -> void: _use(key, player)
	add_child(root)
	_props[key] = root
	_refresh(key)
	return root


## What the root offers now, by its state.
func _refresh(key: String) -> void:
	var root: Prop = _props.get(key)
	if root == null or not is_instance_valid(root):
		return
	var temper: Dictionary = TEMPERS[temper_of(key)]
	var want := craving_of(key)
	var item_name: String = ItemDB.ITEMS[want[0]]["name"]
	root.sprite().frame = 1 if woken.has(key) else 0
	if not woken.has(key):
		root.prompt_text = "Feed the %s root (%d %s)" % [str(temper["name"]).to_lower(), want[1], item_name]
	elif links.any(func(l: Dictionary) -> bool: return (l["a"] == key or l["b"] == key) and l["cut"]):
		root.prompt_text = "Mend the gnawed vein (%d %s)" % [want[1], item_name]
	elif thread_from == "":
		root.prompt_text = "Draw a root thread"
	elif thread_from == key:
		root.prompt_text = "Let the thread go"
	else:
		root.prompt_text = "Bind the thread here"


func _refresh_all() -> void:
	for key: String in _props:
		_refresh(key)
	changed.emit()
	_veins.queue_redraw()


func _use(key: String, player: Player) -> void:
	if not Unlocks.allow(player, "heartroots"):
		return
	var want := craving_of(key)
	var item_id: String = want[0]
	var count: int = want[1]
	var item_name: String = ItemDB.ITEMS[item_id]["name"]
	var cut := links.filter(func(l: Dictionary) -> bool: return (l["a"] == key or l["b"] == key) and l["cut"])
	if not woken.has(key) or not cut.is_empty():
		# Feeding: wakes a dormant root, or mends its gnawed veins.
		if player.inventory.count_of(item_id) < count:
			Events.announcement.emit("THE ROOT IS HUNGRY", "It craves %d %s." % [count, item_name])
			return
		player.inventory.take(item_id, count)
		if not woken.has(key):
			woken[key] = true
			Events.announcement.emit("A HEARTROOT WAKES", "Carry a root thread from it to another woken root to bind them.")
			Events.codex_event.emit("heartroots", 1)
		else:
			for link: Dictionary in cut:
				link["cut"] = false
			Events.announcement.emit("THE VEIN IS MENDED", "The heart's blood runs through it again.")
		player.professions.add_xp("herbalism", 12.0)
		RingBurst.spawn(get_parent(), _world.cell_to_world(cell_from(key)) + Vector2(0, -16), Color(0.9, 0.2, 0.25), 90.0)
	elif thread_from == "":
		thread_from = key
		Events.announcement.emit("A ROOT THREAD", "Carry it to another woken root within %d tiles." % int(LINK_REACH))
	elif thread_from == key:
		thread_from = ""
	else:
		var from := cell_from(thread_from)
		var to := cell_from(key)
		if Vector2(from - to).length() > LINK_REACH:
			Events.announcement.emit("THE THREAD WILL NOT REACH", "These roots lie too far apart.")
			return
		if links.any(func(l: Dictionary) -> bool: return (l["a"] == thread_from and l["b"] == key) or (l["a"] == key and l["b"] == thread_from)):
			Events.announcement.emit("", "These roots are already bound.")
			thread_from = ""
			_refresh_all()
			return
		links.append({"a": thread_from, "b": key, "cut": false})
		thread_from = ""
		player.leveling.add_xp(60 * maxi(player.leveling.level, 1), "explore")
		player.professions.add_xp("herbalism", 25.0)
		Events.announcement.emit("THE ROOTS ARE BOUND", "The land between them is held: crops grow faster, and monsters strike softer.")
	_refresh_all()
	SaveGame.request_save()


func _on_new_day(_day: int) -> void:
	var gnawed := 0
	for link: Dictionary in links:
		if not link["cut"] and randf() < GNAW_CHANCE:
			link["cut"] = true
			gnawed += 1
	if gnawed > 0:
		Events.announcement.emit("A VEIN IS GNAWED THROUGH", "Rot has bitten through %d of your veins. Feed a root at its end to mend it." % gnawed)
		_refresh_all()
		SaveGame.request_save()


func _process(delta: float) -> void:
	_time += delta
	_redraw_left -= delta
	if _redraw_left <= 0.0:
		_redraw_left = 0.1
		_veins.queue_redraw()


## The veins over the ground: a dark red line wandering between the two
## roots with bright pulses running along it (grey where gnawed), and the
## thread you carry trailing behind you.
func _draw_veins() -> void:
	if _player == null or _player.indoors:
		return
	var view := _player.global_position
	for link: Dictionary in links:
		var a := _world.cell_to_world(cell_from(link["a"]))
		var b := _world.cell_to_world(cell_from(link["b"]))
		var middle := (a + b) * 0.5
		if middle.distance_to(view) > a.distance_to(b) * 0.5 + 1400.0:
			continue
		_draw_vein(a, b, link["cut"], hash(str(link["a"]) + str(link["b"])))
	if thread_from != "":
		var from := _world.cell_to_world(cell_from(thread_from))
		_draw_vein(from, view, false, 77, true)


func _draw_vein(a: Vector2, b: Vector2, cut: bool, vein_seed: int, thread := false) -> void:
	var length := a.distance_to(b)
	var steps := maxi(int(length / 2.0), 2)
	var side := (b - a).normalized().orthogonal()
	var rim := Color(0.16, 0.08, 0.06, 0.8) if not cut else Color(0.15, 0.15, 0.15, 0.7)
	var flesh := Color(0.55, 0.08, 0.12, 0.95) if not cut else Color(0.42, 0.4, 0.4, 0.85)
	var bright := Color(1.0, 0.42, 0.38, 1.0)
	var pulse := fmod(_time * 0.3, 1.0)
	var view := _player.global_position
	for k in steps:
		var t := float(k) / steps
		var at := (a.lerp(b, t) + side * (sin(t * length / 37.0 + vein_seed) * 7.0 + sin(t * length / 13.0 + vein_seed * 0.3) * 2.0)).round()
		if at.distance_squared_to(view) > 900.0 * 900.0:
			continue
		@warning_ignore("integer_division")
		if thread and (k / 2) % 2 == 1:
			continue
		# A gnawed vein is broken in places.
		@warning_ignore("integer_division")
		if cut and (k / 3) % 4 == 0:
			continue
		_veins.draw_rect(Rect2(at - Vector2(1, 1), Vector2(4, 4)), rim)
		_veins.draw_rect(Rect2(at, Vector2(2, 2)), flesh)
		if not cut:
			var near := absf(t - pulse) * length
			if near < 10.0:
				_veins.draw_rect(Rect2(at - Vector2(1, 1), Vector2(4, 4)), Color(bright, 0.35 * (1.0 - near / 10.0)))
				_veins.draw_rect(Rect2(at, Vector2(2, 2)), bright)
			elif k % 3 == 0:
				_veins.draw_rect(Rect2(at, Vector2(1, 1)), Color(0.85, 0.25, 0.25, 0.9))
		# Small rootlets off to the sides.
		if k % 23 == 7 and not thread:
			@warning_ignore("integer_division")
			var out := side * (1.0 if (k / 23) % 2 == 0 else -1.0)
			for r in 4:
				_veins.draw_rect(Rect2((at + out * (2 + r * 2) + Vector2(r, 0)).round(), Vector2(2, 1)), rim)


func save_data() -> Dictionary:
	return {"woken": woken.keys(), "links": links.duplicate(true)}


func load_data(data: Dictionary) -> void:
	woken.clear()
	for key: Variant in data.get("woken", []):
		woken[str(key)] = true
	links.clear()
	for link: Variant in data.get("links", []):
		if link is Dictionary and link.has("a") and link.has("b"):
			links.append({"a": str(link["a"]), "b": str(link["b"]), "cut": bool(link.get("cut", false))})
	thread_from = ""
	if is_inside_tree():
		_refresh_all.call_deferred()


## The pulse round a root: cracks of red light in the ground that beat,
## faint while it sleeps, bright when it is awake and bound.
class RootGlow:
	extends Node2D
	var roots: Heartroots
	var key := ""
	var _t := randf() * 10.0
	var _left := 0.0

	func _ready() -> void:
		z_index = -2

	func _process(delta: float) -> void:
		_t += delta
		_left -= delta
		if _left <= 0.0:
			_left = 0.08
			queue_redraw()

	func _draw() -> void:
		var awake := roots.woken.has(key)
		var beat := pow(maxf(sin(_t * (2.6 if awake else 1.4)), 0.0), 6.0)
		var colour: Color = Heartroots.TEMPERS[roots.temper_of(key)]["color"] if awake else Color(0.7, 0.15, 0.15)
		var strength := (0.5 + 0.5 * beat) * (1.0 if awake else 0.4)
		for k in 7:
			var angle := TAU * k / 7.0 + float(absi(hash(key)) % 10)
			var reach := 14.0 + (k % 3) * 5.0
			for s in int(reach / 2.0):
				var at := (Vector2.from_angle(angle + sin(s * 0.7 + k) * 0.25) * s * 2.0 + Vector2(0, 4)).round()
				draw_rect(Rect2(at, Vector2(2, 1)), Color(colour, 0.55 * strength * (1.0 - s / reach * 1.5)))
