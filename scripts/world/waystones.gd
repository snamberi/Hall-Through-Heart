class_name Waystones
extends Node
## Waystones: old standing stones in villages, at the Sanctuary, and out in
## the wilds. Touch one to wake it; from any waking stone you can travel to
## any other for a little gold.

## key -> {"name", "cell": [x, y]}
var known: Dictionary = {}
## The stone the player is using right now, for the travel screen.
var current := ""
## Stones the player has starred, shown first on the travel screen.
var favourites: Dictionary = {}
## The stones last travelled to or touched, newest first.
var recent: Array = []
const RECENT_KEPT := 4

var _world: World
var _player: Player

## The cold light of a woken stone's runes.
const GLOW := Color(0.55, 0.9, 1.0)
## Where the Sanctuary's stone stands (it moved a tile left; older saves
## are set right on load).
const SANCTUARY_CELL := Vector2i(2, 4)


func _ready() -> void:
	SaveGame.register("waystones", self)


func setup(world: World, player: Player) -> void:
	_world = world
	_player = player
	# The Sanctuary's stone is always awake.
	if not known.has("sanctuary"):
		known["sanctuary"] = {"name": "The Sanctuary", "cell": [SANCTUARY_CELL.x, SANCTUARY_CELL.y]}


## Builds the stone as a prop at a cell.
func make_stone(key: String, place_name: String, cell: Vector2i) -> Prop:
	var awake := known.has(key)
	var stone := Prop.create_decor(Prop.Decor.WAYSTONE_LIT if awake else Prop.Decor.WAYSTONE, _world.cell_to_world(cell), 10.0, "Touch the waystone", func(_p: Player) -> void: use(key, place_name, cell))
	if awake:
		stone.add_light(0.5, 1.2, GLOW)
		stone.add_child(WaystoneGlow.new())
	stone.set_meta("waystone", key)
	return stone


func use(key: String, place_name: String, cell: Vector2i) -> void:
	if not known.has(key):
		known[key] = {"name": place_name, "cell": [cell.x, cell.y]}
		Events.announcement.emit("WAYSTONE AWAKENED", place_name)
		Events.codex_event.emit("waystones", 1)
		Audio.play("level_up", -6.0, 0.0)
		for node in get_tree().get_nodes_in_group("props"):
			if node.get_meta("waystone", "") == key:
				node.sprite().frame = Prop.Decor.WAYSTONE_LIT
				node.add_light(0.5, 1.2, GLOW)
				node.add_child(WaystoneGlow.new())
		SaveGame.request_save()
	current = key
	_note_recent(key)
	Events.screen_requested.emit("waystones")


## Puts a stone at the front of the recent list.
func _note_recent(key: String) -> void:
	recent.erase(key)
	recent.push_front(key)
	while recent.size() > RECENT_KEPT:
		recent.pop_back()


## Stars a stone, or takes its star away.
func toggle_favourite(key: String) -> void:
	if favourites.has(key):
		favourites.erase(key)
	elif known.has(key):
		favourites[key] = true
	SaveGame.request_save()


func cell_of(key: String) -> Vector2i:
	return Vector2i(int(known[key]["cell"][0]), int(known[key]["cell"][1]))


## Between two of your own waygates the way is free.
func is_waygate(key: String) -> bool:
	return key.begins_with("gate:")


func fee(key: String) -> int:
	if is_waygate(key) and is_waygate(current):
		return 0
	var from := _world.world_to_cell(_player.global_position)
	return fare_for_distance(Vector2(cell_of(key) - from).length())


static func fare_for_distance(distance: float) -> int:
	const FULL_RATE_DISTANCE := 250.0
	var beyond := maxf(distance - FULL_RATE_DISTANCE, 0.0)
	return 5 + roundi(minf(distance, FULL_RATE_DISTANCE) / 25.0 + beyond / 55.0)


func travel(key: String) -> String:
	if not known.has(key):
		return "You have not woken that stone."
	var cost := fee(key)
	if _player.inventory.gold < cost:
		return "The journey costs %d gold." % cost
	_player.inventory.gold -= cost
	_player.inventory.changed.emit()
	RingBurst.spawn(_player.get_parent(), _player.global_position + Vector2(0, -14), Color(0.6, 0.9, 1.0), 80.0)
	var at := _world.cell_to_world(cell_of(key) + Vector2i(0, 2))
	_player.boating = false
	_player.global_position = at
	_world.load_around_now(at)
	_player.reset_physics_interpolation()
	_player.camera.reset_smoothing()
	RingBurst.spawn(_player.get_parent(), at + Vector2(0, -14), Color(0.6, 0.9, 1.0), 80.0)
	Events.announcement.emit(known[key]["name"].to_upper(), "")
	_note_recent(key)
	SaveGame.request_save()
	return ""


func save_data() -> Dictionary:
	return {"known": known.duplicate(true), "favourites": favourites.keys(), "recent": recent.duplicate()}


func load_data(data: Dictionary) -> void:
	var saved: Variant = data.get("known", {})
	known = saved if saved is Dictionary else {}
	if known.get("sanctuary") is Dictionary:
		(known["sanctuary"] as Dictionary)["cell"] = [SANCTUARY_CELL.x, SANCTUARY_CELL.y]
	favourites = {}
	var starred: Variant = data.get("favourites", [])
	if starred is Array:
		for key: Variant in starred:
			favourites[str(key)] = true
	recent = []
	var last: Variant = data.get("recent", [])
	if last is Array:
		for key: Variant in last:
			if recent.size() < RECENT_KEPT and not recent.has(str(key)):
				recent.append(str(key))
