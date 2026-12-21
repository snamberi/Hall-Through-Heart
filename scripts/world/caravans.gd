class_name Caravans
extends Node2D
## Wayfarers' caravans: covered wagons drawn by a pony, trading between
## villages along the roads. Each road has its caravans on a timetable
## (which day one sets out, from which end, at what hour), so they are on
## the road whether or not you are there to see them; near you they appear
## and roll along it.
##
## Stop one to talk to its driver:
## - Sponsor: buy a share of its goods. If it reaches the next village you
##   are paid back with profit when it arrives; if the road takes it (and
##   blood-moon nights take more), the share is lost.
## - Escort: walk beside it. It only rolls on while you keep near, and the
##   area's own monsters ambush it on the way; fight them off before they
##   wreck the wagon. Bringing it in safe earns pay and Road Standing with
##   both villages.
## Road Standing makes the merchants of a village kinder: 1% off their
## prices for each point, up to 10%.

## The chance a road has a caravan out on a day.
const CHANCE := 0.6
## How fast a caravan rolls, in tiles a second.
const SPEED := 2.4
## How near you must keep to an escorted caravan for it to roll on.
const ESCORT_REACH := 9.0
## The share a sponsor buys, by player level, and what it pays back.
const SHARE := 40
const PROFIT := 1.6
const LOSS_CHANCE := 0.18
const MOST_STANDING := 10
const WAGON: Texture2D = preload("res://assets/sprites/caravan.png")

signal changed

## Road Standing by village: "x,y" -> points.
var standing: Dictionary = {}
## Shares bought: [{"key", "paid", "arrive" (seconds of game time), "to" [x, y]}].
var shares: Array = []
## The caravan being escorted: {"key", "t", "health", "ambushes": [t...], "fighting": bool} or {}.
var escort: Dictionary = {}
## Caravans that have been seen through, wrecked or brought in: key -> true.
var done: Dictionary = {}

var _world: World
var _player: Player
var _day_night: DayNight
var _spawner: EnemySpawner
var _live: Dictionary = {}
var _scan_left := 0.0
var _ambushers: Array = []


func _ready() -> void:
	SaveGame.register("caravans", self)


func setup(world: World, player: Player, day_night: DayNight, spawner: EnemySpawner) -> void:
	_world = world
	_player = player
	_day_night = day_night
	_spawner = spawner


## Game time in seconds since the first dawn.
func now() -> float:
	return (_day_night.day + _day_night.time) * DayNight.DAY_SECONDS


static func village_key(cell: Vector2i) -> String:
	return "%d,%d" % [cell.x, cell.y]


## A road's caravan on a day, or {}: {"key", "road", "from", "to", "start", "length"}.
## `road` runs from `from` to `to` (it may be the road turned round).
func caravan_on(road: Array, day: int) -> Dictionary:
	var a: Vector2 = road[0]
	var b: Vector2 = road[1]
	var random := RandomNumberGenerator.new()
	random.seed = hash([int(a.x), int(a.y), int(b.x), int(b.y), day, _world.generator.world_seed])
	if random.randf() > CHANCE:
		return {}
	var forward: bool = random.randf() < 0.5
	var start := (day + random.randf_range(0.22, 0.55)) * DayNight.DAY_SECONDS
	var turned: Array = road if forward else [b, a, road[2]]
	var length := a.distance_to(b)
	return {"key": "%d,%d>%d,%d@%d" % [int(turned[0].x), int(turned[0].y), int(turned[1].x), int(turned[1].y), day],
		"road": turned, "forward": forward, "from": Vector2i(turned[0]), "to": Vector2i(turned[1]), "start": start,
		"length": length, "duration": length / SPEED}


## How far along its road a caravan is now (0 to 1), or -1 if not on it.
func progress_of(caravan: Dictionary) -> float:
	if escort.get("key", "") == caravan["key"]:
		return float(escort["t"])
	if done.has(caravan["key"]):
		return -1.0
	var t := (now() - float(caravan["start"])) / float(caravan["duration"])
	return t if t >= 0.0 and t <= 1.0 else -1.0


## Where on the road a caravan is at a point of its way, in world pixels.
func position_at(caravan: Dictionary, t: float) -> Vector2:
	var road: Array = caravan["road"]
	# road_point bends the right way only along the road as first laid.
	var along := t if caravan["forward"] else 1.0 - t
	var original: Array = road if caravan["forward"] else [road[1], road[0], road[2]]
	return WorldGenerator.road_point(original, along) * TerrainTiles.TILE_SIZE + Vector2.ONE * TerrainTiles.TILE_SIZE * 0.5


## The caravans on the roads round a place now (and yesterday's still
## travelling): [[caravan, t]].
func caravans_near(cell: Vector2i) -> Array:
	var region := Vector2i((Vector2(cell) / WorldGenerator.VILLAGE_REGION).floor())
	var result: Array = []
	var seen := {}
	for road: Array in _world.generator.roads_near(region):
		for day: int in [_day_night.day - 1, _day_night.day]:
			var caravan := caravan_on(road, day)
			if caravan.is_empty() or seen.has(caravan["key"]):
				continue
			seen[caravan["key"]] = true
			var t := progress_of(caravan)
			if t >= 0.0:
				result.append([caravan, t])
	return result


func _process(delta: float) -> void:
	if _player == null or _day_night == null:
		return
	_scan_left -= delta
	if _scan_left <= 0.0:
		_scan_left = 0.5
		_scan()
		_settle_shares()
	if not escort.is_empty():
		_run_escort(delta)
	for key: String in _live:
		var wagon: Wagon = _live[key]
		if not is_instance_valid(wagon):
			continue
		var t := float(escort["t"]) if escort.get("key", "") == key else progress_of(wagon.caravan)
		if t < 0.0:
			continue
		var at := position_at(wagon.caravan, t)
		wagon.rolling = at.distance_to(wagon.position) > 0.05
		var dx := at.x - wagon.position.x
		if absf(dx) > 0.02:
			wagon.face(dx)
		wagon.position = at


## Puts caravans near you on the road and takes away those gone from it.
func _scan() -> void:
	if _player.indoors:
		for key: String in _live.keys():
			_drop(key)
		return
	var here := _player.global_position
	var wanted := {}
	for pair: Array in caravans_near(_world.world_to_cell(here)):
		var caravan: Dictionary = pair[0]
		var at := position_at(caravan, pair[1])
		if at.distance_to(here) < 900.0 or escort.get("key", "") == caravan["key"]:
			wanted[caravan["key"]] = true
			if not _live.has(caravan["key"]):
				_add(caravan, at)
	for key: String in _live.keys():
		if not wanted.has(key):
			_drop(key)


func _add(caravan: Dictionary, at: Vector2) -> void:
	var wagon := Wagon.new()
	wagon.caravan = caravan
	wagon.position = at
	wagon.prompt_text = "Hail the caravan to %s" % _world.generator.village_name(caravan["to"])
	wagon.on_interact = func(player: Player) -> void: _hail(caravan, player)
	add_child(wagon)
	_live[caravan["key"]] = wagon


func _drop(key: String) -> void:
	var wagon: Variant = _live.get(key)
	if wagon != null and is_instance_valid(wagon):
		wagon.queue_free()
	_live.erase(key)


## The driver's word: where it goes, and what you can do.
func _hail(caravan: Dictionary, player: Player) -> void:
	if not Unlocks.allow(player, "caravans"):
		return
	var to_name: String = _world.generator.village_name(caravan["to"])
	var from_name: String = _world.generator.village_name(caravan["from"])
	var price := share_price()
	var lines: Array = ["\"Wayfarers out of %s, bound for %s. The road's long and the woods have teeth.\"" % [from_name, to_name],
		"Road Standing: %s %d, %s %d." % [from_name, standing_of(caravan["from"]), to_name, standing_of(caravan["to"])]]
	var choices: Array = []
	if escort.get("key", "") == caravan["key"]:
		lines.append("\"Keep close, friend. We roll when you're beside us.\"")
		choices.append(["Leave the caravan (it will wait no longer)", func() -> void: _abandon()])
	elif escort.is_empty():
		choices.append(["\"I'll walk with you to %s.\" (escort)" % to_name, func() -> void: _start_escort(caravan)])
	if not shares.any(func(s: Dictionary) -> bool: return s["key"] == caravan["key"]):
		choices.append(["Buy a share of the goods (%d gold, paid back %d%% if it arrives)" % [price, roundi(PROFIT * 100)], func() -> void: _sponsor(caravan, player)])
	choices.append(["\"Safe roads.\"", func() -> void: pass])
	DialogueMenu.talk(player, "The Caravan Driver", lines, choices)


func share_price() -> int:
	@warning_ignore("integer_division")
	return SHARE * maxi(_player.leveling.level / 4, 1)


func standing_of(village: Vector2i) -> int:
	return int(standing.get(village_key(village), 0))


## The merchants' discount in the village you are in (0 to 0.1).
func discount_here() -> float:
	if _player == null or _world == null:
		return 0.0
	var cell := _world.world_to_cell(_player.global_position)
	var village: Variant = _world.generator.village_near(cell)
	if village == null:
		return 0.0
	return 0.01 * mini(standing_of(village), MOST_STANDING)


func _raise_standing(village: Vector2i, amount: int) -> void:
	var key := village_key(village)
	standing[key] = clampi(int(standing.get(key, 0)) + amount, -MOST_STANDING, MOST_STANDING)


func _sponsor(caravan: Dictionary, player: Player) -> void:
	var price := share_price()
	if player.inventory.gold < price:
		Events.announcement.emit("NOT ENOUGH GOLD", "A share costs %d gold." % price)
		return
	player.inventory.add_gold(-price)
	shares.append({"key": caravan["key"], "paid": price, "arrive": float(caravan["start"]) + float(caravan["duration"]),
		"to": [caravan["to"].x, caravan["to"].y], "from": [caravan["from"].x, caravan["from"].y]})
	Events.announcement.emit("A SHARE IN THE CARAVAN", "If it reaches %s you'll be paid %d gold." % [_world.generator.village_name(caravan["to"]), roundi(price * PROFIT)])
	changed.emit()
	SaveGame.request_save()


## Shares come good (or come to nothing) when their caravan is due in.
func _settle_shares() -> void:
	var time := now()
	for share: Dictionary in shares.duplicate():
		var key: String = share["key"]
		if escort.get("key", "") == key:
			continue
		var lost: bool = str(done.get(key, "")) == "lost"
		if time < float(share["arrive"]) and not lost:
			continue
		shares.erase(share)
		var to := Vector2i(int(share["to"][0]), int(share["to"][1]))
		var arrived: bool = str(done.get(key, "")) == "arrived"
		if not arrived and not lost:
			var odds := LOSS_CHANCE * (2.0 if DayNight.blood_moon else 1.0)
			lost = absf(float(hash(key + "fate") % 1000)) / 1000.0 < odds
		if lost:
			Events.announcement.emit("A CARAVAN LOST", "The caravan to %s never arrived. Your share is gone." % _world.generator.village_name(to))
		else:
			var paid := roundi(float(share["paid"]) * PROFIT)
			_player.inventory.add_gold(paid)
			_player.trade.note_earned(paid - int(share["paid"]))
			Events.rewards_given.emit("CARAVAN ARRIVED", "Your share from %s" % _world.generator.village_name(to), 0, paid, [])
		changed.emit()
		SaveGame.request_save()


func _start_escort(caravan: Dictionary) -> void:
	var random := RandomNumberGenerator.new()
	random.seed = hash(caravan["key"] + "ambush")
	var ambushes: Array = [random.randf_range(0.2, 0.45)]
	if caravan["length"] > 160.0 or random.randf() < 0.5:
		ambushes.append(random.randf_range(0.55, 0.85))
	var t := maxf(progress_of(caravan), 0.0)
	escort = {"key": caravan["key"], "caravan": caravan, "t": t, "health": 100.0,
		"ambushes": ambushes.filter(func(a: float) -> bool: return a > t + 0.03), "fighting": false}
	Events.announcement.emit("ESCORT", "Keep close to the wagon until it reaches %s." % _world.generator.village_name(caravan["to"]))
	changed.emit()


func _abandon() -> void:
	if escort.is_empty():
		return
	var caravan: Dictionary = escort["caravan"]
	_raise_standing(caravan["from"], -1)
	done[caravan["key"]] = "abandoned"
	escort = {}
	Events.announcement.emit("YOU LEAVE THE CARAVAN", "The wayfarers will remember it.")
	changed.emit()
	SaveGame.request_save()


func _run_escort(delta: float) -> void:
	var caravan: Dictionary = escort["caravan"]
	var at := position_at(caravan, float(escort["t"]))
	var near: bool = _player.global_position.distance_to(at) < ESCORT_REACH * TerrainTiles.TILE_SIZE
	var wagon: Wagon = _live.get(caravan["key"])
	if escort["fighting"]:
		_ambushers = _ambushers.filter(func(e: Variant) -> bool: return is_instance_valid(e) and not (e as Enemy).health.is_dead())
		# Ambushers at the wagon tear at it.
		for enemy: Enemy in _ambushers:
			if enemy.global_position.distance_to(at) < 56.0:
				escort["health"] = float(escort["health"]) - 3.5 * delta
		if wagon:
			wagon.health = float(escort["health"]) / 100.0
		if float(escort["health"]) <= 0.0:
			_wrecked()
			return
		if _ambushers.is_empty():
			escort["fighting"] = false
			Events.announcement.emit("THE AMBUSH IS BEATEN", "\"On we go!\"")
		return
	if wagon:
		wagon.waiting = not near
	if not near:
		return
	escort["t"] = minf(float(escort["t"]) + delta * SPEED / float(caravan["length"]), 1.0)
	var ambushes: Array = escort["ambushes"]
	if not ambushes.is_empty() and float(escort["t"]) >= float(ambushes[0]):
		ambushes.pop_front()
		_ambush(at)
	if float(escort["t"]) >= 1.0:
		_arrived()


## The area's own monsters fall on the wagon from the roadside.
func _ambush(at: Vector2) -> void:
	escort["fighting"] = true
	var cell := _world.world_to_cell(at)
	var level := maxi(_world.generator.enemy_level_at(cell), 1)
	var night := _day_night.is_night()
	var count := 3 + randi() % 3 + (2 if DayNight.blood_moon else 0)
	_ambushers.clear()
	for k in count:
		var enemy_id := ""
		for tries in 6:
			var picked := EnemyDB.pick(_world.generator.tile_type_at(cell), level, night)
			if picked != "" and EnemyDB.ENEMIES[picked].get("wild", "") == "":
				enemy_id = picked
				break
		if enemy_id == "":
			enemy_id = "husk"
		var spot := at + Vector2.from_angle(TAU * k / count + randf() * 0.4) * randf_range(110.0, 160.0)
		var enemy := _spawner.spawn_at(spot, level, Enemy.Rank.ELITE if k == 0 else Enemy.Rank.NORMAL, enemy_id)
		if enemy:
			_ambushers.append(enemy)
	if _ambushers.is_empty():
		escort["fighting"] = false
		return
	Events.announcement.emit("AMBUSH!", "Drive them off before they wreck the wagon.")


func _arrived() -> void:
	var caravan: Dictionary = escort["caravan"]
	done[caravan["key"]] = "arrived"
	@warning_ignore("integer_division")
	var pay := 30 * maxi(_player.leveling.level / 3, 1)
	_player.inventory.add_gold(pay)
	_player.leveling.add_xp(50 * maxi(_player.leveling.level, 1), "quest")
	_raise_standing(caravan["from"], 1)
	_raise_standing(caravan["to"], 1)
	if _player.trades:
		_player.trades.practice("merchant", 20.0)
	Events.rewards_given.emit("CARAVAN BROUGHT IN", "Safe to %s. Road Standing +1 with both villages." % _world.generator.village_name(caravan["to"]), 0, pay, [])
	Events.codex_event.emit("escorts", 1)
	escort = {}
	changed.emit()
	SaveGame.request_save()


func _wrecked() -> void:
	var caravan: Dictionary = escort["caravan"]
	done[caravan["key"]] = "lost"
	escort = {}
	_ambushers.clear()
	_raise_standing(caravan["to"], -1)
	Events.announcement.emit("THE WAGON IS WRECKED", "The caravan to %s is lost." % _world.generator.village_name(caravan["to"]))
	_drop(caravan["key"])
	changed.emit()
	SaveGame.request_save()


## What the HUD ribbon shows while escorting.
func ribbon() -> Array:
	if escort.is_empty():
		return []
	var caravan: Dictionary = escort["caravan"]
	var step := "Fight off the ambush" if escort["fighting"] else "Keep close to the wagon"
	return ["Escort to %s" % _world.generator.village_name(caravan["to"]),
		[[step, roundi(float(escort["t"]) * 100.0), 100], ["Wagon", roundi(float(escort["health"])), 100]], true]


func save_data() -> Dictionary:
	var kept_done := {}
	for key: String in done:
		# Only this week's caravans matter.
		if int(key.get_slice("@", 1)) >= _day_night.day - 7:
			kept_done[key] = done[key]
	return {"standing": standing, "shares": shares, "done": kept_done}


func load_data(data: Dictionary) -> void:
	standing = data.get("standing", {})
	shares = data.get("shares", [])
	done = data.get("done", {})
	escort = {}
	changed.emit()


## A caravan on the road: the wagon with its driver, and the pony in the
## shafts. It turns to face the way it rolls, sways a little, and shows a
## bar when ambushed.
class Wagon:
	extends Prop
	var caravan: Dictionary = {}
	var rolling := false
	var waiting := false
	var health := 1.0
	var _body: Node2D
	var _wagon: Sprite2D
	var _pony: AnimatedSprite2D
	var _roll := 0.0

	func _init() -> void:
		_body = Node2D.new()
		add_child(_body)
		_wagon = Sprite2D.new()
		_wagon.texture = Caravans.WAGON
		_wagon.hframes = 4
		_wagon.vframes = 2
		_wagon.position = Vector2(12, -23)
		_wagon.add_to_group("occluders")
		_body.add_child(_wagon)
		_pony = AnimatedSprite2D.new()
		_pony.sprite_frames = SheetAnimations.build(load("res://assets/sprites/mounts/pony.png"), 96, Mount.ROWS)
		_pony.position = Vector2(58, -23)
		_pony.play("idle")
		_body.add_child(_pony)
		_sprite = _wagon
		reach = 80.0
		add_to_group("props")

	func face(dx: float) -> void:
		_body.scale.x = 1.0 if dx > 0.0 else -1.0

	func _process(delta: float) -> void:
		if rolling:
			_roll += delta * 7.0
			_wagon.frame = int(_roll) % 4
			if _pony.animation != "walk":
				_pony.play("walk")
		else:
			_wagon.frame = 4
			if _pony.animation != "idle":
				_pony.play("idle")
		queue_redraw()

	func _draw() -> void:
		var middle := 22.0 * _body.scale.x
		if health < 1.0:
			draw_rect(Rect2(middle - 28, -58, 56, 5), Color(0, 0, 0, 0.7))
			draw_rect(Rect2(middle - 27, -57, 54.0 * maxf(health, 0.0), 3), Color(0.95, 0.75, 0.3))
		if waiting:
			var font := ThemeDB.fallback_font
			draw_string_outline(font, Vector2(middle - 40, -62), "Waiting for you", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, 3, Color(0, 0, 0, 0.8))
			draw_string(font, Vector2(middle - 40, -62), "Waiting for you", HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color(1.0, 0.9, 0.6))
