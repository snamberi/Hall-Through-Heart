class_name EightEchoes
extends Node
## The Eight Echoes (Unlocks "eight_echoes", level 1175). The eight great
## bosses whose pieces made the Ninefold Blade (BossDB.PIECES) each left an
## echo of itself in its own land. Stand in that land a while and its echo
## rises: the same boss, stronger, paler, with its harder moves from the
## start (Enemy.echo, BossBrain.make_echo). Each echo falls once and leaves
## its key; with all eight keys the Heart's chamber opens to you at 1200
## (`all_keys()`, asked by the chamber's door). Nothing is ever taken back:
## a key once won stays won, even if its item is lost.

## The eight, in the order of the blade's pieces.
const ECHOES := ["hollow_king", "cinderlord", "frostwarden", "pale_matron", "briar_queen", "dune_tyrant", "molten_heart", "unblinking_eye"]
## Each echo's key (an item, ItemDB).
const KEYS := {
	"hollow_king": "echo_key_hollow", "cinderlord": "echo_key_cinder", "frostwarden": "echo_key_frost", "pale_matron": "echo_key_pale",
	"briar_queen": "echo_key_briar", "dune_tyrant": "echo_key_dune", "molten_heart": "echo_key_molten", "unblinking_eye": "echo_key_eye",
}
## Seconds in an echo's land before it rises.
const STIR_SECONDS := 40.0
## Seconds after an echo fades (or you flee it) before another may stir.
const REST_SECONDS := 60.0
## Levels above the land's own.
const LEVEL_BONUS := 8
## On top of the boss's own health and damage.
const HEALTH := 1.6
const DAMAGE := 1.25
## How far it rises from you, and how far you may run before it fades.
const RISE_DISTANCE := 300.0
const FADE_DISTANCE := 1500.0
## Heart Shards an echo leaves on top of a boss's hoard.
const SHARDS := 5
const PALE := Color(0.75, 0.85, 1.25)

## Keys won: boss id -> true.
var keys: Dictionary = {}
var echo: Enemy = null
var echo_id := ""

var _player: Player
var _spawner: EnemySpawner
var _world: World
var _loot: Node
## The echo whose land you stand in, and how long you have stood there.
var _land := ""
var _stir := 0.0
var _rest := 0.0


func _ready() -> void:
	add_to_group("eight_echoes")
	SaveGame.register("eight_echoes", self)


func setup(player: Player, spawner: EnemySpawner, world: World, loot: Node) -> void:
	_player = player
	_spawner = spawner
	_world = world
	_loot = loot


## The echo's name: "Echo of the Hollow King", "Echo of Mother of Rot".
static func echo_name(id: String) -> String:
	var title := str(BossDB.BOSSES[id]["name"])
	return "Echo of the " + title.substr(4) if title.begins_with("The ") else "Echo of " + title


## Whether every key is won: the Heart's chamber asks this.
func all_keys() -> bool:
	return ECHOES.all(func(id: String) -> bool: return keys.has(id))


func key_count() -> int:
	return ECHOES.filter(func(id: String) -> bool: return keys.has(id)).size()


## The echo still waiting in this land (a tile type), or "".
func waiting_in(tile: int) -> String:
	for id: String in ECHOES:
		if not keys.has(id) and tile in BossDB.BOSSES[id]["tiles"]:
			return id
	return ""


func _physics_process(delta: float) -> void:
	if _player == null or _world == null or _player.is_dead() or _player.indoors:
		return
	if not Unlocks.is_open(_player, "eight_echoes"):
		return
	if echo != null:
		if not is_instance_valid(echo):
			echo = null
		elif not echo.health.is_dead() and echo.global_position.distance_to(_player.global_position) > FADE_DISTANCE:
			_fade()
		return
	_rest = maxf(_rest - delta, 0.0)
	if _rest > 0.0 or Enemy.in_duel() or _hunt_under_way():
		return
	var id := waiting_in(_world.generator.tile_type_at(_world.world_to_cell(_player.global_position)))
	if id != _land:
		_land = id
		_stir = 0.0
		if id != "":
			Events.announcement.emit("AN ECHO STIRS", "%s waits in this land" % echo_name(id))
	if id == "":
		return
	_stir += delta
	if _stir >= STIR_SECONDS:
		rise(id)


func _hunt_under_way() -> bool:
	var hunt := get_node_or_null("../BloodHunt") as BloodHunt
	return hunt != null and hunt.active()


## The echo rises near you.
func rise(id: String) -> Enemy:
	var data: Dictionary = BossDB.BOSSES[id]
	var away := Vector2.from_angle(randf() * TAU)
	var cell := _world.generator.find_walkable_near(_world.world_to_cell(_player.global_position + away * RISE_DISTANCE), 6)
	var at := _world.cell_to_world(cell)
	var level := _world.generator.enemy_level_at(_world.world_to_cell(_player.global_position)) + LEVEL_BONUS
	var boss: Enemy = _spawner.enemy_scene.instantiate()
	boss.boss_id = id
	boss.echo = true
	boss.custom_name = echo_name(id)
	boss.position = at
	boss.target = _player
	boss.configure(maxi(level, _player.leveling.level), Enemy.Rank.BOSS, data["monster"])
	boss.wants_minion.connect(_on_echo_calls)
	boss.died.connect(_on_echo_fallen)
	_spawner.add_child(boss)
	echo = boss
	echo_id = id
	_land = ""
	_stir = 0.0
	RingBurst.spawn(_spawner.get_parent(), at + Vector2(0, -20), PALE, 200.0)
	LightPillar.spawn(_spawner.get_parent(), at, PALE)
	_player.shake_camera(9.0)
	Events.announcement.emit("%s RISES" % echo_name(id).to_upper(), "Beat it and take its key (%d of 8 won)" % key_count())
	return boss


## The echo calls one of its own kind to its side, pale as it is.
func _on_echo_calls(from: Enemy) -> void:
	var cell := _world.world_to_cell(from.global_position + Vector2.from_angle(randf() * TAU) * 70.0)
	_spawner.spawn_at(_world.cell_to_world(cell), from.level, Enemy.Rank.NORMAL, str(BossDB.BOSSES[echo_id]["monster"]), false)


func _on_echo_fallen(boss: Enemy) -> void:
	var id := boss.boss_id
	echo = null
	echo_id = ""
	_rest = REST_SECONDS
	keys[id] = true
	for item: Item in hoard(id, boss.level, _player):
		_drop(item, boss.global_position)
	LightPillar.spawn(_spawner.get_parent(), boss.global_position, PALE)
	Events.boss_defeated.emit(id)
	if all_keys():
		Events.announcement.emit("THE EIGHT KEYS ARE YOURS", "At level 1200 the Heart's chamber opens to you")
	else:
		Events.announcement.emit("%s FADES" % echo_name(id).to_upper(), "Its key lies where it fell (%d of 8)" % key_count())
	SaveGame.request_save()


## What an echo leaves: a boss's hoard (BossDB.drops), more Heart Shards,
## and its key.
static func hoard(id: String, level: int, player: Player = null) -> Array[Item]:
	var items: Array[Item] = []
	for saved: Dictionary in BossDB.drops(id, level, player):
		items.append(Item.from_dict(saved))
	items.append(Item.create("heart_shard", SHARDS))
	items.append(Item.create(KEYS[id]))
	return items


## Run far enough and the echo sinks back into its land, to rise again.
func _fade() -> void:
	if is_instance_valid(echo):
		echo.queue_free()
	Events.announcement.emit("%s FADES BACK INTO THE LAND" % echo_name(echo_id).to_upper(), "It will rise again when you return")
	echo = null
	echo_id = ""
	_rest = REST_SECONDS


func _drop(item: Item, at: Vector2) -> void:
	if _loot != null and _loot.has_method("drop_item"):
		_loot.drop_item(item, at)
	elif _player != null:
		_player.inventory.add(item)


func save_data() -> Dictionary:
	return {"keys": keys.keys()}


func load_data(data: Dictionary) -> void:
	keys.clear()
	for id: Variant in data.get("keys", []):
		if str(id) in ECHOES:
			keys[str(id)] = true
