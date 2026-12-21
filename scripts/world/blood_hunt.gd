class_name BloodHunt
extends Node
## The blood moon's own hunt. A while after the red moon rises, wherever the
## player is out under it, the Crimson Host comes for them out of the dark:
## three waves of Moon-Mad Elites, the last led by a Champion. Put the Host
## down and its Herald follows, The Red Herald (BossDB "blood_herald"), a
## boss that walks nowhere else. The Host's fallen leave Moonblood Shards;
## the Herald leaves a boss's hoard, more shards and, now and then (always
## the first time), the Red Eclipse ring. At dawn whatever is left of the
## hunt melts away. Once a night; it waits out a raid on the player's home.
##
## Before world bosses open (Unlocks "world_bosses") the Host comes without
## its Herald, and paying it off is its own reward.

const WAVES := 3
## Seconds after the blood moon rises before the Host comes.
const GATHER_SECONDS := 75.0
## Seconds between one wave falling and the next.
const WAVE_GAP := 6.0
## Seconds between the last wave falling and the Herald's arrival.
const HERALD_GAP := 5.0
## The player's level before the Host hunts them at all.
const MIN_PLAYER_LEVEL := 10
## Levels above the land's own for the Host and for its Herald.
const HOST_LEVEL_BONUS := 1
const HERALD_LEVEL_BONUS := 3
const HERALD := "blood_herald"
const SHARD := "moonblood_shard"
## Chance a Moon-Mad Elite leaves a shard; a Champion always leaves this many.
const ELITE_SHARD_CHANCE := 0.4
const CHAMPION_SHARDS := 2
## Shards the Herald leaves, from and to.
const HERALD_SHARDS := Vector2i(4, 6)
const MOON_MAD := "Moon-Mad "
const CRIMSON := Color(0.95, 0.22, 0.26)

## "waiting" for the Host to gather, "host" while its waves come, "herald"
## while the Herald comes or fights, "done" for the rest of the night.
var stage := "waiting"
var wave := 0
## The night (the day it fell on) of the last hunt, so it comes once a night.
var hunted_night := -99
## How many times the Herald has fallen (its first fall always leaves its ring).
var heralds_beaten := 0
var host: Array = []
var herald: Enemy = null
## Whether tonight's Herald has been called (it may since have fallen or gone).
var herald_called := false

var _player: Player
var _spawner: EnemySpawner
var _world: World
var _day_night: DayNight
var _raids: Raids
var _loot: Node
var _gathering := 0.0
var _next_in := 0.0
var _approach := Vector2.RIGHT


func _ready() -> void:
	SaveGame.register("blood_hunt", self)


func setup(player: Player, spawner: EnemySpawner, world: World, day_night: DayNight, raids: Raids, loot: Node) -> void:
	_player = player
	_spawner = spawner
	_world = world
	_day_night = day_night
	_raids = raids
	_loot = loot


## The night a moment belongs to: the day the evening fell on.
static func night_of(day: int, time: float) -> int:
	return day if time > 0.5 else day - 1


func active() -> bool:
	return stage == "host" or stage == "herald"


func _physics_process(delta: float) -> void:
	if _player == null or _day_night == null:
		return
	if not _day_night.blood_night():
		if active():
			_melt_away()
		stage = "waiting"
		_gathering = 0.0
		return
	if _player.is_dead() or _player.indoors:
		return
	match stage:
		"waiting":
			if _ready_to_hunt():
				_gathering += delta
				if _gathering >= GATHER_SECONDS:
					begin()
		"host":
			host = host.filter(func(e: Variant) -> bool: return is_instance_valid(e) and not (e as Enemy).health.is_dead())
			if host.is_empty():
				_next_in -= delta
				if _next_in <= 0.0:
					if wave < WAVES:
						_start_wave()
					elif Unlocks.is_open(_player, "world_bosses"):
						stage = "herald"
						_next_in = HERALD_GAP
						Events.announcement.emit("THE MOON TURNS ITS EYE ON YOU", "Something follows the Host out of the dark")
					else:
						_host_broken()
		"herald":
			if not herald_called:
				_next_in -= delta
				if _next_in <= 0.0:
					_summon_herald()
			elif not is_instance_valid(herald):
				# Left behind and lost (its chunk unloaded): the night is spent.
				herald = null
				stage = "done"


## Whether the Host may gather now: once a night, for a seasoned player,
## out in the open, with no raid at home and no other boss fight under way.
func _ready_to_hunt() -> bool:
	if hunted_night == night_of(_day_night.day, _day_night.time):
		return false
	if _player.leveling.level < MIN_PLAYER_LEVEL and not Unlocks.everything_open:
		return false
	if _raids != null and _raids.active:
		return false
	return not Enemy.in_duel()


func begin() -> void:
	stage = "host"
	wave = 0
	herald_called = false
	herald = null
	hunted_night = night_of(_day_night.day, _day_night.time)
	_next_in = 3.0
	_approach = Vector2.from_angle(randf() * TAU)
	Events.announcement.emit("THE CRIMSON HOST GATHERS", "%d waves of the moon-mad are coming for you" % WAVES)
	Audio.play("level_up", -2.0, 0.0)
	SaveGame.request_save()


## The land's level where the player stands.
func _land_level() -> int:
	return _world.generator.enemy_level_at(_world.world_to_cell(_player.global_position))


func _start_wave() -> void:
	wave += 1
	_next_in = WAVE_GAP
	var level := _land_level() + HOST_LEVEL_BONUS
	var elites := 2 + wave
	var count := elites + (1 if wave == WAVES else 0)
	for i in count:
		var champion: bool = wave == WAVES and i == 0
		var angle := _approach.angle() + randf_range(-0.9, 0.9)
		var cell := _world.world_to_cell(_player.global_position + Vector2.from_angle(angle) * randf_range(430.0, 560.0))
		cell = _world.generator.find_walkable_near(cell, 6)
		var id := EnemyDB.pick(_world.generator.tile_type_at(cell), level, true, false)
		if id == "":
			id = "husk"
		var kind := str(EnemyDB.ENEMIES[id]["name"])
		var rank := Enemy.Rank.CHAMPION if champion else Enemy.Rank.ELITE
		var enemy := _spawner.spawn_at(_world.cell_to_world(cell), level, rank, id, false, MOON_MAD + kind)
		enemy.state = Enemy.State.CHASE
		enemy.died.connect(_on_host_fallen)
		RingBurst.spawn(_spawner.get_parent(), enemy.global_position + Vector2(0, -12), CRIMSON, 46.0)
		host.append(enemy)
	var lead := " led by a Champion" if wave == WAVES else ""
	Events.announcement.emit("WAVE %d OF %d" % [wave, WAVES], "%d Moon-Mad Elites%s" % [count, lead])


## A fallen of the Host: a shard now and then, two from its Champion.
func _on_host_fallen(enemy: Enemy) -> void:
	var shards := CHAMPION_SHARDS if enemy.rank == Enemy.Rank.CHAMPION else (1 if randf() < ELITE_SHARD_CHANCE else 0)
	if shards > 0:
		_drop(Item.create(SHARD, shards), enemy.global_position)


func _summon_herald() -> void:
	var cell := _world.world_to_cell(_player.global_position + _approach * 260.0)
	cell = _world.generator.find_walkable_near(cell, 6)
	var at := _world.cell_to_world(cell)
	var boss: Enemy = _spawner.enemy_scene.instantiate()
	boss.boss_id = HERALD
	boss.position = at
	boss.target = _player
	boss.configure(_land_level() + HERALD_LEVEL_BONUS, Enemy.Rank.BOSS, BossDB.BOSSES[HERALD]["monster"])
	boss.wants_minion.connect(_on_herald_calls)
	boss.died.connect(_on_herald_fallen)
	_spawner.add_child(boss)
	herald = boss
	herald_called = true
	RingBurst.spawn(_spawner.get_parent(), at + Vector2(0, -20), CRIMSON, 200.0)
	LightPillar.spawn(_spawner.get_parent(), at, CRIMSON)
	_player.shake_camera(9.0)
	Events.announcement.emit("THE RED HERALD COMES", str(BossDB.BOSSES[HERALD]["epithet"]))


## The Herald calls one of the moon-mad of this land to its side.
func _on_herald_calls(from: Enemy) -> void:
	var cell := _world.world_to_cell(from.global_position + Vector2.from_angle(randf() * TAU) * 70.0)
	var id := EnemyDB.pick(_world.generator.tile_type_at(cell), from.level, true, false)
	if id == "":
		id = "husk"
	_spawner.spawn_at(_world.cell_to_world(cell), from.level, Enemy.Rank.NORMAL, id, false, MOON_MAD + str(EnemyDB.ENEMIES[id]["name"]))


func _on_herald_fallen(boss: Enemy) -> void:
	herald = null
	stage = "done"
	heralds_beaten += 1
	for item: Item in herald_hoard(boss.level, _player, heralds_beaten == 1):
		_drop(item, boss.global_position)
	if _heartline_shard() > 0:
		_drop(Item.create(SHARD, _heartline_shard()), boss.global_position)
	LightPillar.spawn(_spawner.get_parent(), boss.global_position, CRIMSON)
	Events.announcement.emit("THE RED HERALD FALLS", "Its hoard lies where it fell")
	Events.boss_defeated.emit(HERALD)
	Events.codex_event.emit("blood_heralds", 1)
	SaveGame.request_save()


## What the Herald leaves on top of any boss's drops: a world boss's hoard
## (BossDB.drops), its Moonblood Shards, and its ring on the first fall
## (else as often as any boss leaves its unique).
static func herald_hoard(level: int, player: Player = null, first: bool = false) -> Array[Item]:
	var items: Array[Item] = []
	var has_ring := false
	for saved: Dictionary in BossDB.drops(HERALD, level, player):
		var item := Item.from_dict(saved)
		has_ring = has_ring or item.id == BossDB.BOSSES[HERALD]["unique"]
		items.append(item)
	items.append(Item.create(SHARD, randi_range(HERALD_SHARDS.x, HERALD_SHARDS.y)))
	if first and not has_ring:
		items.append(LootGenerator.make_unique(level, BossDB.BOSSES[HERALD]["unique"]))
	return items


## A Heartline of rank 5 adds one shard to each hunt won.
func _heartline_shard() -> int:
	var line: Heartline = get_parent().get_node_or_null("Heartline") if get_parent() else null
	return 1 if line and line.has_perk("moonblood") else 0


## The Host is beaten where no Herald comes yet: gold, experience, shards.
func _host_broken() -> void:
	stage = "done"
	var level := _player.leveling.level
	var gold := roundi(40.0 * pow(level, 0.9))
	_player.inventory.add_gold(gold)
	_player.leveling.add_xp(roundi(60.0 * pow(level, 1.2)), "blood_hunt")
	var shards := randi_range(2, 3) + _heartline_shard()
	_player.inventory.add(Item.create(SHARD, shards))
	Events.announcement.emit("THE CRIMSON HOST IS BROKEN", "%d gold and %d Moonblood Shards" % [gold, shards])
	SaveGame.request_save()


## Dawn, and the hunt is over: what is left of it goes back into the dark.
func _melt_away() -> void:
	for enemy: Variant in host:
		if is_instance_valid(enemy) and not (enemy as Enemy).health.is_dead():
			(enemy as Enemy).queue_free()
	host.clear()
	if herald_called and is_instance_valid(herald) and not herald.health.is_dead():
		herald.queue_free()
	herald = null
	Events.announcement.emit("THE CRIMSON HOST MELTS INTO THE DAWN", "")


func _drop(item: Item, at: Vector2) -> void:
	if _loot != null and _loot.has_method("drop_item"):
		_loot.drop_item(item, at)
	elif _player != null:
		_player.inventory.add(item)


func save_data() -> Dictionary:
	return {"night": hunted_night, "heralds": heralds_beaten}


func load_data(data: Dictionary) -> void:
	hunted_night = int(data.get("night", -99))
	heralds_beaten = int(data.get("heralds", 0))
