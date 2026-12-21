class_name Buildings
extends Node2D
## Everything the player has built: crafting tables, chests, beds, houses.
##
## Each is a saved record: {"id", "kind", "where", "x", "y", "items"}.
## "where" is "world" (x, y are a world position) or "house:<id>" (x, y are
## a cell inside that house). Chests keep their contents in "items".

const KINDS := {
	"table": {"item": "crafting_table", "art": Prop.Art.TABLE, "solid": 13.0, "prompt": "Use the crafting table"},
	"chest": {"item": "storage_chest", "art": Prop.Art.CHEST, "solid": 12.0, "prompt": "Open storage"},
	"bed": {"item": "bed", "art": Prop.Art.BED, "solid": 13.0, "prompt": "Sleep here and make this home"},
	"house": {"item": "house_kit", "art": Prop.Art.HOUSE, "solid": 34.0, "prompt": "Enter your house"},
	"torch": {"item": "torch", "decor": Prop.Decor.TORCH, "solid": 0.0, "prompt": "", "light": true},
	"rug": {"item": "rug", "decor": Prop.Decor.RUG, "solid": 0.0, "flat": true},
	"bookshelf": {"item": "bookshelf", "decor": Prop.Decor.SHELF, "solid": 12.0},
	"potted_plant": {"item": "potted_plant", "decor": Prop.Decor.PLANT_POT, "solid": 8.0},
	"dining_table": {"item": "dining_table", "decor": Prop.Decor.TABLE, "solid": 14.0},
	"chair": {"item": "chair", "decor": Prop.Decor.CHAIR, "solid": 0.0},
	"candles": {"item": "candles", "decor": Prop.Decor.CANDLES, "solid": 0.0, "light": true},
	"wall_banner": {"item": "wall_banner", "decor": Prop.Decor.BANNER, "solid": 6.0},
	"clan_banner": {"item": "clan_banner", "decor": Prop.Decor.BANNER, "solid": 6.0},
	"barrel": {"item": "barrel", "decor": Prop.Decor.BARREL, "solid": 10.0},
	"crate": {"item": "crate", "decor": Prop.Decor.CRATE, "solid": 10.0},
	"stone_statue": {"item": "stone_statue", "decor": Prop.Decor.STATUE, "solid": 14.0},
	"brazier": {"item": "brazier", "decor": Prop.Decor.BRAZIER, "solid": 10.0, "light": true},
	"fireplace": {"item": "fireplace", "decor": Prop.Decor.FIREPLACE, "solid": 20.0, "light": true},
	"fence": {"item": "fence", "decor": Prop.Decor.FENCE, "solid": 12.0},
	"lantern_post": {"item": "lantern_post", "decor": Prop.Decor.LANTERN, "solid": 6.0, "light": true},
	"plot": {"item": "farm_plot", "decor": Prop.Decor.SOIL, "solid": 0.0, "flat": true, "outdoors": true},
	"scarecrow": {"item": "scarecrow", "decor": Prop.Decor.SCARECROW, "solid": 6.0, "outdoors": true},
	"palisade": {"item": "palisade_wall", "decor": Prop.Decor.PALISADE, "solid": 24.0, "outdoors": true},
	"spikes": {"item": "spike_trap", "decor": Prop.Decor.SPIKE_TRAP, "solid": 0.0, "flat": true, "outdoors": true},
	"ballista": {"item": "ballista", "decor": Prop.Decor.BALLISTA, "solid": 14.0, "outdoors": true},
	## Root-tech: living stumps that gather for you (see RootMachine), and
	## the hollow stump they store the harvest in.
	"root_cutter": {"item": "rootling_woodcutter", "decor": Prop.Decor.ROOT_CUTTER, "solid": 14.0, "outdoors": true, "machine": "cutter"},
	"root_delver": {"item": "rootling_delver", "decor": Prop.Decor.ROOT_DELVER, "solid": 14.0, "outdoors": true, "machine": "delver"},
	"root_tender": {"item": "rootling_tender", "decor": Prop.Decor.ROOT_TENDER, "solid": 14.0, "outdoors": true, "machine": "tender"},
	"root_hollow": {"item": "root_hollow", "decor": Prop.Decor.ROOT_HOLLOW, "solid": 22.0, "outdoors": true},
	## Smelts ore into ingots over time, burning coal (see Furnace).
	"furnace": {"item": "furnace", "decor": Prop.Decor.FURNACE, "solid": 20.0},
	## Where your farm animals live and leave their produce (see Livestock).
	"farmhouse": {"item": "farmhouse_kit", "decor": Prop.Decor.FARMHOUSE, "solid": 30.0, "outdoors": true},
	## A stand in a house for a boss's trophy (see Trophies); the record
	## keeps the boss id in "trophy".
	"trophy_stand": {"item": "trophy_stand", "decor": Prop.Decor.TROPHY_STAND, "solid": 12.0, "indoors": true},
	"anvil": {"item": "anvil", "decor": Prop.Decor.ANVIL, "solid": 12.0},
	"weapon_rack": {"item": "weapon_rack", "decor": Prop.Decor.WEAPON_RACK, "solid": 12.0},
	"bench": {"item": "bench", "decor": Prop.Decor.BENCH, "solid": 10.0},
	"hay_bale": {"item": "hay_bale", "decor": Prop.Decor.HAY_BALE, "solid": 12.0},
	"flower_bed": {"item": "flower_bed", "decor": Prop.Decor.FLOWER_BED, "solid": 8.0},
	"cupboard": {"item": "cupboard", "decor": Prop.Decor.CUPBOARD, "solid": 12.0},
	"fountain": {"item": "fountain", "decor": Prop.Decor.FOUNTAIN, "solid": 22.0, "outdoors": true},
	"stone_planter": {"item": "stone_planter", "decor": Prop.Decor.STONE_PLANTER, "solid": 12.0},
	## A waygate: joins the waystones (see Waystones), so you can travel to
	## and from your own base.
	"waygate": {"item": "waygate", "decor": Prop.Decor.WAYGATE, "solid": 12.0, "outdoors": true},
	## One tile of floor inside a house; the record keeps the item and tile.
	"floor": {"item": "", "solid": 0.0, "flat": true},
	## One tile of laid ground outdoors (path, decking, turf, pond...); the
	## record keeps the item and the terrain it lays.
	"ground": {"item": "", "solid": 0.0, "flat": true, "outdoors": true},
	## One tile of wall outdoors, joined to the walls beside it; the record
	## keeps the item and its style.
	"wall": {"item": "", "solid": 0.0, "outdoors": true},
}
## Inside of a house by tier, in tiles, not counting the walls.
const HOUSE_SIZES := {1: Vector2i(9, 6), 2: Vector2i(13, 8), 3: Vector2i(17, 11)}
const MAX_TIER := 3
## What it takes to raise a house to each tier.
const UPGRADE_COSTS := {
	2: {"oak_wood": 40, "stone": 40, "iron_ingot": 6},
	3: {"oak_wood": 80, "stone": 80, "silver_ingot": 8},
}
## How big the house looks from outside at each tier.
## Whole-number sizes only, so the pixels stay square.
## Which human house (row frame) each tier of the player's house is.
const HOUSE_ART := {1: 0, 2: 2, 3: 14}
const CHEST_SLOTS := 250
## Seconds between uses of the recall home.
const RECALL_COOLDOWN := 300.0

var records: Array[Dictionary] = []
## Where the player's home is: {"position": [x, y], "name"}; empty until they sleep in a bed.
var home: Dictionary = {}
var recall_left := 0.0

var _player: Player
var _instances: Instances
var _props: Dictionary = {}
var _next_id := 1
## Furniture props standing in the room the player is in.
var _room_props: Array = []
## Outdoor walls: cell -> the StoneWall piece drawn there.
var _wall_nodes: Dictionary = {}


func _ready() -> void:
	SaveGame.register("buildings", self)


func setup(player: Player, instances: Instances) -> void:
	_player = player
	_instances = instances
	instances.left.connect(func() -> void: _room_props.clear())
	apply_trophies()
	var laid: Array = []
	for record in records:
		if record["kind"] == "ground":
			_world().generator.overrides[Vector2i(int(record["x"]), int(record["y"]))] = int(record["tile"])
			laid.append(Vector2i(int(record["x"]), int(record["y"])))
	if not laid.is_empty():
		_world().refresh_cells(laid)
	for record in records:
		if record["where"] == "world":
			_spawn(record)


var _tick_left := 0.0
var _ballista_left: Dictionary = {}
var _undo_record: Dictionary = {}
var _undo_snapshot: Dictionary = {}
var _undo_replaced: Dictionary = {}
var _undo_until := 0


func _physics_process(delta: float) -> void:
	recall_left = maxf(recall_left - delta, 0.0)
	_tick_left -= delta
	if _tick_left > 0.0:
		return
	_tick_left = 0.5
	_grow_crops(0.5)
	_defend(0.5)


## Crops grow wherever they are, watered or not, faster near a scarecrow.
func _grow_crops(seconds: float) -> void:
	var raining: bool = Atmosphere.weather in ["Rain", "Thunderstorm"]
	var scarecrows: Array = records.filter(func(r: Dictionary) -> bool: return r["kind"] == "scarecrow")
	# Land held by the Heartroots grows faster.
	var roots := get_tree().get_first_node_in_group("heartroots") as Heartroots
	for record in records:
		if record["kind"] != "plot" or record.get("crop", "") == "" or not Crops.in_season(record["crop"], _day()):
			continue
		if raining:
			record["watered"] = true
		var rate := 1.0 / float(Crops.CROPS[record["crop"]]["days"])
		if record.get("watered", false):
			rate *= Crops.WATERED
		var at := Vector2(record["x"], record["y"])
		if scarecrows.any(func(r: Dictionary) -> bool: return Vector2(r["x"], r["y"]).distance_to(at) < Crops.SCARECROW_REACH):
			rate *= Crops.SCARECROW
		if roots and roots.holds(at):
			rate *= 1.5
		# A Farmer's Green Thumb.
		if _player and _player.trades and _player.trades.has_power("green_thumb"):
			rate *= 1.25
		record["growth"] = minf(float(record.get("growth", 0.0)) + seconds / DayNight.DAY_SECONDS * rate, 1.0)
		var prop: Variant = _props.get(record["id"])
		if is_instance_valid(prop):
			prop.prompt_text = _plot_prompt(record)


## Spike traps hurt monsters that cross them; ballistas shoot what comes near.
func _defend(seconds: float) -> void:
	var power := 8.0 + _player.leveling.level * 2.5
	for record in records:
		if record["where"] != "world" or not record["kind"] in ["spikes", "ballista"]:
			continue
		var at := Vector2(record["x"], record["y"])
		if at.distance_to(_player.global_position) > 1400.0:
			continue
		if record["kind"] == "spikes":
			for node in get_tree().get_nodes_in_group("enemies"):
				var enemy := node as Enemy
				if enemy and not enemy.has_trait("flying") and not EnemyDB.ENEMIES[enemy.enemy_id].get("flying", false) and enemy.global_position.distance_to(at) < 30.0:
					enemy.take_damage(power * 0.6, Vector2.ZERO)
					enemy.apply_status("bleed", 3.0, power * 0.1)
			continue
		var left: float = _ballista_left.get(record["id"], 0.0) - seconds
		_ballista_left[record["id"]] = left
		if left > 0.0:
			continue
		var target: Enemy = null
		var best := 340.0
		for node in get_tree().get_nodes_in_group("enemies"):
			var enemy := node as Enemy
			if enemy and not enemy.health.is_dead() and enemy.global_position.distance_to(at) < best:
				best = enemy.global_position.distance_to(at)
				target = enemy
		if target:
			_ballista_left[record["id"]] = 1.5
			Uniques._bolt(_player, at + Vector2(0, -20), target.global_position, Color(0.85, 0.75, 0.55))
			target.take_damage(power * 1.4, (target.global_position - at).normalized() * 200.0)


func _plot_prompt(record: Dictionary) -> String:
	var crop: String = record.get("crop", "")
	if crop == "":
		return "Sow seeds in the plot"
	var crop_name: String = Crops.CROPS[crop]["name"]
	var growth: float = record.get("growth", 0.0)
	if growth >= 1.0:
		return "Harvest the %s%s" % [crop_name.to_lower(), " · last day" if record.has("harvest_until") else ""]
	if not record.get("watered", false):
		return "Water the %s  (%d%% grown)" % [crop_name.to_lower(), roundi(growth * 100.0)]
	# Watered: about how long until it can be picked, in days or hours.
	var days := (1.0 - growth) * float(Crops.CROPS[crop]["days"]) / Crops.WATERED
	var left := "%.1f days" % days if days >= 1.0 else "%d hours" % maxi(1, roundi(days * 24.0))
	return "%s growing  (%d%%, ripe in about %s)" % [crop_name, roundi(growth * 100.0), left]


## Sows, waters, or harvests a plot.
func tend_plot(player: Player, record: Dictionary, seed_id: String = "", replant: bool = false) -> String:
	var crop: String = record.get("crop", "")
	if crop == "":
		var day := _day()
		if seed_id == "":
			var has_seeds := false
			for item in player.inventory.items:
				if item == null:
					continue
				var available := Crops.by_seed(item.id)
				if available == "":
					continue
				has_seeds = true
				if Crops.in_season(available, day):
					seed_id = item.id
					break
			if seed_id == "":
				for id: String in Crops.CROPS:
					var required_seed: String = Crops.CROPS[id]["seed"]
					if player.inventory.satchel_count_of(required_seed) <= 0:
						continue
					has_seeds = true
					if Crops.in_season(id, day):
						seed_id = required_seed
						break
			if seed_id == "":
				return "None of your seeds are in season." if has_seeds else "You have no seeds."
		var planting := Crops.by_seed(seed_id)
		if planting == "":
			return "You have no seeds."
		if not Crops.in_season(planting, day):
			return "%s are out of season." % Crops.CROPS[planting]["name"]
		if not player.inventory.take(seed_id, 1):
			return "You have no seeds."
		record["crop"] = planting
		record.erase("harvest_until")
		record["growth"] = 0.0
		record["watered"] = false
		player.professions.add_xp("cooking", 3.0)
	elif float(record.get("growth", 0.0)) >= 1.0:
		var data: Dictionary = Crops.CROPS[crop]
		var count := randi_range(data["yield"][0], data["yield"][1])
		# A Farmer brings in more.
		if player.trades:
			var extra: float = player.trades.bonus("harvest") * count
			count += int(extra) + (1 if randf() < extra - int(extra) else 0)
			# Seed Saver: one harvest in four brings in a second crop.
			if player.trades.has_power("seed_saver") and randf() < 0.25:
				count *= 2
		var harvest := Item.create(data["item"], count)
		# Everbearing: a ripe crop in season replants itself, no seeds needed.
		var everbearing: bool = player.trades != null and player.trades.has_power("everbearing") and Crops.in_season(crop, _day())
		if everbearing:
			replant = true
			if not player.inventory.has_room_for(harvest):
				return "Make room in your bag for the harvest."
		elif replant:
			if not Crops.in_season(crop, _day()):
				return "Harvest it by hand. It is out of season for replanting."
			var replant_seed: String = data["seed"]
			if player.inventory.count_of(replant_seed) == 0:
				return "You need %s to replant." % ItemDB.ITEMS[replant_seed]["name"].to_lower()
			if not player.inventory.has_room_after_spending_one(harvest, replant_seed):
				return "Make room in your bag for the harvest."
			if not player.inventory.take(replant_seed, 1):
				return "You need %s to replant." % ItemDB.ITEMS[replant_seed]["name"].to_lower()
		elif not player.inventory.has_room_for(harvest):
			return "Make room in your bag for the harvest."
		player.inventory.add(harvest)
		var saver: bool = player.trades != null and player.trades.has_power("seed_saver")
		if saver or randf() < 0.6:
			player.inventory.add(Item.create(data["seed"], randi_range(1, 2)))
		DamageNumber.spawn_text(get_parent(), player.global_position + Vector2(0, -36), "%s x%d" % [ItemDB.ITEMS[data["item"]]["name"], count], Color(0.9, 0.85, 0.5), 13)
		record["crop"] = crop if replant else ""
		record["growth"] = 0.0
		record["watered"] = false
		record.erase("harvest_until")
		player.professions.add_xp("cooking", 12.0 * data["days"])
		Events.codex_event.emit("harvests", 1)
		Events.codex_event.emit("harvest_" + crop, 1)
	elif not record.get("watered", false):
		record["watered"] = true
		Events.splash.emit(Vector2(record["x"], record["y"]))
	else:
		return "It is growing. Come back later."
	_forfeit_undo(record)
	var prop: Variant = _props.get(record["id"])
	if is_instance_valid(prop):
		prop.prompt_text = _plot_prompt(record)
	SaveGame.request_save()
	return ""


func hoe_plot(player: Player) -> String:
	var best: Dictionary = {}
	var reach := 90.0
	for record in records:
		if record["kind"] != "plot" or record["where"] != current_place() or float(record.get("growth", 0.0)) < 1.0:
			continue
		var distance := record_position(record).distance_to(player.global_position)
		if distance < reach:
			best = record
			reach = distance
	if best.is_empty():
		return "Stand by a ripe crop to use the hoe."
	return tend_plot(player, best, "", true)


func _day() -> int:
	var sky: DayNight = get_parent().get_node_or_null("DayNight")
	return sky.day if sky else 1


## New seasons leave a ripe crop through the first morning and day.
func dry_plots(day: int = -1) -> void:
	if day < 0:
		day = _day()
	for record in records:
		if record["kind"] != "plot":
			continue
		record["watered"] = false
		var crop: String = record.get("crop", "")
		if crop == "" or Crops.in_season(crop, day):
			record.erase("harvest_until")
			continue
		if float(record.get("growth", 0.0)) >= 1.0 and not record.has("harvest_until"):
			record["harvest_until"] = day + 1
		if day >= int(record.get("harvest_until", day)):
			record["crop"] = ""
			record["growth"] = 0.0
			record.erase("harvest_until")
		var prop: Prop = _props.get(record["id"])
		if is_instance_valid(prop):
			prop.prompt_text = _plot_prompt(record)
	SaveGame.request_save()


## Which house the player is inside ("house:3"), or "world".
func current_place() -> String:
	if _instances.is_inside() and _instances.room.has_meta("house"):
		return "house:%d" % _instances.room.get_meta("house")
	return "world"


func _world() -> World:
	return get_parent().get_node("World")


## The outdoor wall or laid ground record on a cell, if any.
var _wall_index: Dictionary = {}
var _wall_index_frame := -1


func _cell_record(kind: String, cell: Vector2i) -> Dictionary:
	for record in records:
		if record["kind"] == kind and record["where"] == "world" and int(record["x"]) == cell.x and int(record["y"]) == cell.y:
			return record
	return {}


## Why a kind of building cannot go at a world position, or "".
## Which feature (Unlocks) a kind of building belongs to; the crafting
## stations a beginner needs stand open from the first level.
static func feature_of(kind: String) -> String:
	if kind in ["table", "furnace", "anvil", "torch"]:
		return ""
	if kind in ["plot", "scarecrow"]:
		return "farming"
	if kind == "farmhouse":
		return "animal_farming"
	if kind.begins_with("root_"):
		return "root_tech"
	if kind == "waygate":
		return "waystones"
	return "building"


## What the builder has in hand, or "".
func _held_item() -> String:
	var builder := get_tree().get_first_node_in_group("builder") as Builder
	return builder.held_id() if builder else ""


func placement_problem(kind: String, at: Vector2, moving: Dictionary = {}) -> String:
	var feature := feature_of(kind)
	if feature != "" and _player and not Unlocks.is_open(_player, feature):
		return "%s opens at level %d" % [Unlocks.feature(feature)["name"], Unlocks.level_of(feature)]
	# A floor tile set down outdoors is laid like ground: a path, a patio.
	var outdoor_floor: bool = kind == "floor" and not _instances.is_inside()
	if kind in ["ground", "wall"] or outdoor_floor:
		if _instances.is_inside():
			return "This belongs outdoors"
		if at.distance_to(_player.global_position) > 6.0 * TerrainTiles.TILE_SIZE:
			return "Too far away"
		var cell := _world().world_to_cell(at)
		var type := _world().generator.tile_type_at(cell)
		if TerrainTiles.is_solid(type) or type == TerrainTiles.Type.DEEP_WATER or type in TerrainTiles.HIGH:
			return "Not on this ground"
		if Vector2(cell).length() < 6.0:
			return "Not on the temple's ground"
		if kind != "wall":
			# Dragging over a tile laid with the same thing leaves it be.
			var laid := _cell_record("ground", cell)
			if not laid.is_empty() and str(laid.get("item", "")) == _held_item():
				return "Already laid here"
		if outdoor_floor and TerrainTiles.is_water(type):
			return "Not in water"
		if kind == "wall":
			if not _cell_record("wall", cell).is_empty():
				return "There is a wall here already"
			if TerrainTiles.is_water(type):
				return "Not in water"
			if at.distance_to(_player.global_position) < 30.0:
				return "You are standing there"
			# Not on top of anything: a wall used to go down over chests,
			# beds, the front of a house or a structure's pillars.
			var blocked := _wall_blocked(cell)
			if blocked != "":
				return blocked
		return ""
	if at.distance_to(_player.global_position) > 5.0 * TerrainTiles.TILE_SIZE:
		return "Too far away"
	var place_id := current_place()
	if _instances.is_inside():
		if place_id == "world":
			return "Not here"
		if kind == "house" or KINDS[kind].get("outdoors", false):
			return "This belongs outdoors"
		if not _instances.room.is_floor(_room_cell(at)):
			return "Needs open floor"
		if kind == "floor":
			if at.distance_to(_player.global_position) > 5.0 * TerrainTiles.TILE_SIZE:
				return "Too far away"
			var cell := _room_cell(at)
			for old in records:
				if old["kind"] == "floor" and old["where"] == place_id and int(old["x"]) == cell.x and int(old["y"]) == cell.y and str(old.get("item", "")) == _held_item():
					return "Already laid here"
			return ""
	elif KINDS[kind].get("indoors", false):
		return "This goes inside a house"
	else:
		var world: World = get_parent().get_node("World")
		var reach := 2 if kind == "house" else 0
		for y in range(-reach, reach + 1):
			for x in range(-reach, reach + 1):
				if not world.generator.is_dry_land(world.world_to_cell(at) + Vector2i(x, y)):
					return "Needs dry, open ground"
	var taken := _tile_taken(kind, at, place_id, moving)
	if taken != "":
		return taken
	var gap := 120.0 if kind == "house" else 30.0 if _instances.is_inside() else 40.0
	if not KINDS[kind].get("flat", false):
		for group: String in ["props", "npcs", "resource_nodes", "crafting_tables"]:
			for node in get_tree().get_nodes_in_group(group):
				if not moving.is_empty() and node == _props.get(moving["id"]):
					continue
				if node.global_position.distance_to(at) < gap and not (node is Prop and node.get_meta("flat", false)):
					return "Something is in the way"
	if kind == "house" and Rect2(at + Vector2(-80, -40), Vector2(160, 62)).has_point(_player.global_position):
		return "You are standing there"
	if at.distance_to(_player.global_position) < 30.0 and KINDS[kind]["solid"] > 0.0:
		return "You are standing there"
	return ""


## One thing to a tile: a second chest, fence or bed on a tile that holds
## one already is refused, and so is anything standing on a wall. Flat
## things (rugs, soil, spikes) only clash with other flat things, so a
## chair may stand on a rug. Scenery the world placed counts too.
func _tile_taken(kind: String, at: Vector2, place_id: String, moving: Dictionary = {}) -> String:
	var flat: bool = KINDS[kind].get("flat", false)
	var half := TerrainTiles.TILE_SIZE * 0.5
	for record in records:
		if is_same(record, moving) or record["where"] != place_id or record["kind"] in ["ground", "wall"]:
			continue
		var other_flat: bool = KINDS.get(record["kind"], {}).get("flat", false)
		if other_flat != flat:
			continue
		var spot := record_position(record)
		if absf(spot.x - at.x) < half and absf(spot.y - at.y) < half:
			return "Something is already here"
	if place_id == "world":
		var cell := _world().world_to_cell(at)
		if not flat and not _cell_record("wall", cell).is_empty():
			return "There is a wall here"
		# A house holds its whole front.
		if kind == "house":
			for record in records:
				if record["where"] == "world" and record["kind"] == "wall":
					var wall := Vector2i(int(record["x"]), int(record["y"]))
					if absi(wall.x - cell.x) <= 1 and wall.y - cell.y in [-2, -1, 0]:
						return "A wall is in the way"
		for node in get_tree().get_nodes_in_group("world_props"):
			var prop := node as Prop
			if prop == null or prop.is_flat() != flat or prop.is_wall_dressing() or (not moving.is_empty() and prop == _props.get(moving["id"])):
				continue
			var there := prop.global_position
			if absf(there.x - at.x) < half and absf(there.y - at.y) < half:
				return "Something is already here"
	return ""


## What stands on a world tile a wall would take, or "".
func _wall_blocked(cell: Vector2i) -> String:
	var size := float(TerrainTiles.TILE_SIZE)
	for record in records:
		if record["where"] != "world" or record["kind"] in ["ground", "wall"]:
			continue
		if KINDS.get(record["kind"], {}).get("flat", false):
			continue
		var spot := _world().world_to_cell(Vector2(float(record["x"]), float(record["y"])))
		if record["kind"] == "house":
			# A house holds its whole front.
			if absi(cell.x - spot.x) <= 1 and cell.y - spot.y in [-2, -1, 0]:
				return "A house is in the way"
		elif spot == cell:
			return "Something is already here"
	for node in get_tree().get_nodes_in_group("world_props"):
		var prop := node as Prop
		if prop == null or prop.is_flat() or prop.is_wall_dressing():
			continue
		if Vector2i((prop.global_position / size).floor()) == cell:
			return "Something is already here"
	return ""


## Sets a building down. The caller has already checked placement_problem.
## `flip` mirrors it left to right.
func place(kind: String, at: Vector2, item_id: String = "", flip: bool = false, facing: int = 0) -> void:
	if not kind in ["ground", "wall"]:
		Events.codex_event.emit("built", 1)
	var where := current_place()
	var record := {"id": _new_id(), "kind": kind, "where": where, "x": at.x, "y": at.y, "items": []}
	if Net.online():
		record["owner"] = str(Net.me.get("name", ""))
	if kind == "waygate":
		var count := records.filter(func(r: Dictionary) -> bool: return r["kind"] == "waygate").size()
		record["name"] = "Your Waygate" if count == 0 else "Your Waygate %d" % (count + 1)
	if flip:
		record["flip"] = true
	if facing != 0:
		record["facing"] = facing
	if kind in ["ground", "wall"]:
		_place_tile(kind, _world().world_to_cell(at), item_id)
		return
	if kind == "floor" and where == "world":
		# Outdoors a floor tile is laid ground: it changes the land under it
		# and is no room of any house.
		_place_tile("ground", _world().world_to_cell(at), item_id)
		return
	if kind == "house":
		record["tier"] = 1
	if kind == "floor":
		var cell := _room_cell(at)
		var previous: Dictionary = {}
		# A new floor replaces the one already there, and hands it back.
		for old in records.duplicate():
			if old["kind"] == "floor" and old["where"] == where and int(old["x"]) == cell.x and int(old["y"]) == cell.y:
				previous = old
				_share("unbuild", {"id": old["id"]})
				records.erase(old)
				_player.inventory.add(Item.create(old["item"]))
		record["item"] = item_id
		record["tile"] = ItemDB.ITEMS[item_id]["floor"]
		record["x"] = cell.x
		record["y"] = cell.y
		_next_id += 1
		records.append(record)
		_instances.room.set_tile(cell, record["tile"])
		_remember_placement(record, previous)
		_player.professions.add_xp("building", 2.0)
		_share("build", record)
		SaveGame.request_save()
		return
	if where != "world":
		var cell := _room_cell(at)
		record["x"] = cell.x
		record["y"] = cell.y
	_next_id += 1
	records.append(record)
	_spawn(record)
	_remember_placement(record)
	_share("build", record)
	_player.professions.add_xp("building", 15.0 if kind != "house" else 80.0)
	if kind == "house":
		Events.codex_event.emit("houses", 1)
	SaveGame.request_save()


## Lays ground or raises a wall on one outdoor cell.
func _place_tile(kind: String, cell: Vector2i, item_id: String) -> void:
	var record := {"id": _new_id(), "kind": kind, "where": "world", "x": cell.x, "y": cell.y, "items": [], "item": item_id}
	_next_id += 1
	var previous: Dictionary = {}
	if kind == "ground":
		# New ground replaces what was laid there, and hands it back.
		var old := _cell_record("ground", cell)
		if not old.is_empty():
			previous = old
			_share("unbuild", {"id": old["id"]})
			records.erase(old)
			_player.inventory.add(Item.create(old["item"]))
		var made: Dictionary = ItemDB.ITEMS[item_id]
		record["tile"] = int(made["ground"] if made.has("ground") else made["floor"])
		records.append(record)
		_world().generator.overrides[cell] = record["tile"]
		_world().refresh_cells([cell])
		_player.professions.add_xp("building", 2.0)
	else:
		record["style"] = str(ItemDB.ITEMS[item_id]["wall"])
		records.append(record)
		_rebuild_walls(cell)
		_player.professions.add_xp("building", 4.0)
	_remember_placement(record, previous)
	Events.codex_event.emit("built_tiles", 1)
	_share("build", record)
	SaveGame.request_save()


func record_position(record: Dictionary) -> Vector2:
	var cell := Vector2i(int(record["x"]), int(record["y"]))
	if record["where"] == "world":
		return _world().cell_to_world(cell) if record["kind"] in ["ground", "wall"] else Vector2(record["x"], record["y"])
	return _instances.room.cell_position(cell) if _instances.is_inside() else Vector2.INF


func can_begin_chest_move(record: Dictionary) -> bool:
	if missing_chest(record):
		return false
	var who := str(Net.me.get("name", ""))
	return owns_record(record, who) and record["where"] == current_place() and record_position(record).distance_to(_player.global_position) <= 120.0


func missing_chest(record: Dictionary) -> bool:
	return record.get("kind", "") != "chest" or record.is_empty() or not is_same(_record_by_id(int(record.get("id", 0))), record)


static func owns_record(record: Dictionary, who: String) -> bool:
	var owner_name := str(record.get("owner", ""))
	if owner_name == "" and Net.online():
		owner_name = Net.name_of(1)
	return owner_name == "" or owner_name == who


static func valid_chest_destination(record: Dictionary, move: Dictionary) -> bool:
	if record.get("kind", "") != "chest" or move.get("where", "") != record["where"]:
		return false
	var destination := Vector2(float(move.get("x", INF)), float(move.get("y", INF)))
	var origin := Vector2(record["x"], record["y"])
	var reach := (4.0 * TerrainTiles.TILE_SIZE) if record["where"] == "world" else 4.0
	return destination.is_finite() and origin.distance_to(destination) <= reach


func chest_move_problem(record: Dictionary, at: Vector2) -> String:
	if not can_begin_chest_move(record):
		return "Stay near your chest to move it."
	var original := record_position(record)
	if original.distance_to(at) < 1.0:
		return "Choose a new spot."
	if original.distance_to(at) > 4.0 * TerrainTiles.TILE_SIZE:
		return "Move it up to four tiles."
	return placement_problem("chest", at, record)


func move_chest(record: Dictionary, at: Vector2) -> String:
	var problem := chest_move_problem(record, at)
	if problem != "":
		return problem
	var target := at if record["where"] == "world" else Vector2(_room_cell(at))
	var move := {"id": record["id"], "where": record["where"], "x": target.x, "y": target.y}
	_relocate_chest(record, move)
	_share("move_chest", move)
	return ""


func _relocate_chest(record: Dictionary, move: Dictionary) -> void:
	if not valid_chest_destination(record, move):
		return
	_forfeit_undo(record)
	record["x"] = move["x"]
	record["y"] = move["y"]
	var prop: Prop = _props.get(record["id"])
	if is_instance_valid(prop):
		prop.global_position = record_position(record)
		prop.reset_physics_interpolation()
	SaveGame.request_save()


func _remember_placement(record: Dictionary, previous: Dictionary = {}) -> void:
	_undo_record = record
	_undo_snapshot = record.duplicate(true)
	_undo_replaced = previous
	_undo_until = Time.get_ticks_msec() + 12000


func _forfeit_undo(record: Dictionary) -> void:
	if is_same(record, _undo_record):
		_undo_until = 0


func undo_problem() -> String:
	if _undo_record.is_empty() or Time.get_ticks_msec() >= _undo_until:
		return "There is no recent placement to undo."
	if not is_same(_record_by_id(_undo_record["id"]), _undo_record) or _undo_record != _undo_snapshot:
		return "The piece has already been changed."
	if _undo_record["where"] != current_place() or record_position(_undo_record).distance_to(_player.global_position) > 6.0 * TerrainTiles.TILE_SIZE:
		return "Stay near the placed piece."
	if not _undo_replaced.is_empty() and _player.inventory.count_of(_item_of(_undo_replaced)) == 0:
		return "The replaced piece must still be in your bag."
	return take_down_problem(_undo_record)


func undo_placement() -> String:
	var problem := undo_problem()
	if problem != "":
		return problem
	var previous := _undo_replaced
	problem = take_down(_undo_record)
	if problem == "" and not previous.is_empty():
		_player.inventory.take(_item_of(previous), 1)
		apply_remote({"op": "build", "record": previous})
		_share("build", previous)
	return problem


## Redraws the outdoor wall pieces on and around a cell, each joined to
## the walls beside it.
##
## The outdoor walls by cell are looked up from an index made in one pass
## over the records (it was five passes for each of five cells, which made
## loading a walled base slow); `fresh` makes it again after a change.
func _rebuild_walls(cell: Vector2i, fresh := true) -> void:
	if fresh or _wall_index_frame != Engine.get_process_frames():
		_wall_index.clear()
		for record: Dictionary in records:
			if record["kind"] == "wall" and record["where"] == "world":
				_wall_index[Vector2i(int(record["x"]), int(record["y"]))] = record
		_wall_index_frame = Engine.get_process_frames()
	for offset: Vector2i in [Vector2i.ZERO, Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
		var here: Vector2i = cell + offset
		if is_instance_valid(_wall_nodes.get(here)):
			(_wall_nodes[here] as Node).queue_free()
		_wall_nodes.erase(here)
		var record: Dictionary = _wall_index.get(here, {})
		if record.is_empty():
			continue
		var piece := StoneWall.new()
		piece.style = str(record.get("style", "wood"))
		piece.north = _wall_index.has(here + Vector2i.UP)
		piece.south = _wall_index.has(here + Vector2i.DOWN)
		piece.east = _wall_index.has(here + Vector2i.RIGHT)
		piece.west = _wall_index.has(here + Vector2i.LEFT)
		piece.variation = absi(hash(here * 31 + Vector2i(7, 3)))
		piece.position = _world().cell_to_world(here) + Vector2(0, StoneWall.THICK / 2.0)
		add_child(piece)
		_wall_nodes[here] = piece


## Takes down the player's nearest building and hands the item back.
## Returns "" or why it could not be done.
func dismantle_nearest() -> String:
	var best: Dictionary = {}
	var best_distance := INF
	for record in records:
		var prop: Variant = _props.get(record["id"])
		if not is_instance_valid(prop):
			continue
		var distance: float = prop.global_position.distance_to(_player.global_position)
		if distance < prop.reach and distance < best_distance:
			best_distance = distance
			best = record
	if best.is_empty():
		return "Nothing of yours within reach."
	return take_down(best)


## The placed thing under a point (the mouse), if the player standing at
## `from` can reach it. {} if there is none.
## record_at runs every frame the mouse is over the world, and a big base
## holds hundreds of records: the ones whose things stand near the player
## are gathered now and then, with room to spare, and the frame's question
## looks only at those (each still checked for reach). Gathered afresh when
## the player moves too far, anything is built or taken down, or after a
## moment (in case something was moved).
const HOVER_SLACK := 160.0
var _hover_near: Array[Dictionary] = []
var _hover_from := Vector2.INF
var _hover_at := -1000000
var _hover_sizes := Vector2i(-1, -1)
var _hover_records: Array[Dictionary] = []


func _hover_candidates(from: Vector2) -> Array[Dictionary]:
	var now := Time.get_ticks_msec()
	var sizes := Vector2i(records.size(), _props.size())
	if sizes == _hover_sizes and is_same(records, _hover_records) and now - _hover_at <= 400 and from.distance_to(_hover_from) <= HOVER_SLACK:
		return _hover_near
	_hover_sizes = sizes
	_hover_records = records
	_hover_at = now
	_hover_from = from
	_hover_near = []
	for record in records:
		var prop: Variant = _props.get(record["id"])
		if not is_instance_valid(prop):
			continue
		if (prop.global_position as Vector2).distance_to(from) <= maxf(prop.reach, 80.0) + HOVER_SLACK:
			_hover_near.append(record)
	return _hover_near


func record_at(point: Vector2, from: Vector2) -> Dictionary:
	# Walls and laid ground: whatever is on the tile under the point.
	if not _instances.is_inside() and point.distance_to(from) < 4.0 * TerrainTiles.TILE_SIZE:
		var cell := _world().world_to_cell(point)
		var wall := _cell_record("wall", cell)
		if wall.is_empty():
			wall = _cell_record("wall", _world().world_to_cell(point + Vector2(0, 18)))
		if not wall.is_empty():
			return wall
	var best: Dictionary = {}
	var best_distance := 34.0
	for record in _hover_candidates(from):
		var prop: Variant = _props.get(record["id"])
		if not is_instance_valid(prop):
			continue
		var here: Vector2 = prop.global_position
		if here.distance_to(from) > maxf(prop.reach, 80.0):
			continue
		# Houses and other big things can be pointed at anywhere on them.
		var size := 60.0 if record["kind"] == "house" else 30.0
		var distance := minf(here.distance_to(point), (here + Vector2(0, -24)).distance_to(point))
		if distance < maxf(best_distance, size) and (best.is_empty() or distance < best_distance):
			best_distance = distance
			best = record
	return best


## Why something placed cannot be taken down now, or "".
func take_down_problem(record: Dictionary) -> String:
	if not (record["items"] as Array).is_empty():
		return "Empty it first." if record["kind"] != "chest" else "Empty the chest first."
	if not (record.get("animals", []) as Array).is_empty():
		return "Your animals live here."
	if record["kind"] == "house" and not records.filter(func(r: Dictionary) -> bool: return r["where"] == "house:%d" % record["id"] and r["kind"] != "floor").is_empty():
		return "Clear out the house first."
	if not _player.inventory.has_room_for(Item.create(_item_of(record))):
		return "Inventory is full."
	return ""


## The item a placed thing came from (walls and ground keep their own).
func _item_of(record: Dictionary) -> String:
	return str(record.get("item", "")) if record.has("item") and str(record.get("item", "")) != "" else KINDS[record["kind"]]["item"]


## Takes up the laid ground on a cell (the land returns to what it was).
func take_up_ground(cell: Vector2i) -> String:
	var record := _cell_record("ground", cell)
	if record.is_empty():
		return "Nothing laid here."
	return take_down(record)


## Packs up something placed and hands its item back. Returns "" or why not.
func take_down(record: Dictionary) -> String:
	var problem := take_down_problem(record)
	if problem != "":
		return problem
	_forfeit_undo(record)
	_share("unbuild", {"id": record["id"]})
	if record["kind"] == "house":
		# Floors and upgrades are lost with the house.
		records = records.filter(func(r: Dictionary) -> bool: return r["where"] != "house:%d" % record["id"])
	_player.inventory.add(Item.create(_item_of(record)))
	if record["kind"] == "ground":
		var cell := Vector2i(int(record["x"]), int(record["y"]))
		records.erase(record)
		_world().generator.overrides.erase(cell)
		_world().generator.forget(cell)
		_world().refresh_cells([cell])
		SaveGame.request_save()
		return ""
	if record["kind"] == "wall":
		var cell := Vector2i(int(record["x"]), int(record["y"]))
		records.erase(record)
		_rebuild_walls(cell)
		Audio.play("pickup", -6.0, 0.1)
		SaveGame.request_save()
		return ""
	if record["kind"] == "floor" and _instances.is_inside() and current_place() == record["where"]:
		_instances.room.set_tile(Vector2i(int(record["x"]), int(record["y"])), TerrainTiles.Type.PLANK)
	if is_instance_valid(_props.get(record["id"])):
		_props[record["id"]].queue_free()
	_props.erase(record["id"])
	records.erase(record)
	if record["kind"] in ["fence", "palisade"]:
		rejoin_runs()
	if record["kind"] == "trophy_stand":
		apply_trophies()
	if record["kind"] == "waygate":
		var stones: Waystones = get_parent().get_node_or_null("Waystones")
		if stones:
			stones.known.erase("gate:%d" % int(record["id"]))
	Audio.play("pickup", -6.0, 0.1)
	SaveGame.request_save()
	return ""


## Boss ids on trophy stands, in the order they were set up.
func shown_trophies() -> Array:
	var shown: Array = []
	for record in records:
		if record["kind"] == "trophy_stand" and record.get("trophy", "") != "":
			shown.append(record["trophy"])
	return shown


## Sets (or with "", clears) the trophy on a stand. A trophy already shown on
## another stand moves here.
func set_trophy(record: Dictionary, boss_id: String) -> void:
	if boss_id != "":
		for other in records:
			if other != record and other["kind"] == "trophy_stand" and other.get("trophy", "") == boss_id:
				other["trophy"] = ""
	record["trophy"] = boss_id
	get_tree().call_group("trophy_views", "refresh")
	apply_trophies()
	if boss_id != "":
		Events.codex_event.emit("trophies_shown", 1)
	SaveGame.request_save()


## Gives the player the bonuses of every trophy on show.
func apply_trophies() -> void:
	if _player:
		_player.stats.set_modifiers("trophies", Trophies.bonus(shown_trophies()))


## Sends the player home after a short wait, if the cooldown allows.
## Returns "" or why not.
func recall_problem() -> String:
	if Gates.sealed:
		return "The red gate holds you. Defeat its master first."
	if home.is_empty():
		return "Sleep in a bed first to make a home."
	if recall_left > 0.0:
		@warning_ignore("integer_division")
		return "Recall ready in %d:%02d" % [int(recall_left) / 60, int(recall_left) % 60]
	if _player.state != Player.State.MOVE or _player.swimming:
		return "You cannot recall right now."
	return ""


func recall() -> void:
	recall_left = RECALL_COOLDOWN
	var at := Vector2(home["position"][0], home["position"][1])
	RingBurst.spawn(_player.get_parent(), _player.global_position + Vector2(0, -14), Color(0.6, 0.85, 1.0), 80.0)
	if _instances.is_inside():
		_instances.leave(at)
	else:
		_player.global_position = at
		var world: World = get_parent().get_node("World")
		world.load_around_now(at)
		_player.camera.reset_smoothing()
	RingBurst.spawn(_player.get_parent(), at + Vector2(0, -14), Color(0.6, 0.85, 1.0), 80.0)
	Events.announcement.emit("HOME", "")
	SaveGame.request_save()


func save_data() -> Dictionary:
	return {"records": records.duplicate(true), "next_id": _next_id, "home": home.duplicate(true), "recall_left": recall_left}


func load_data(data: Dictionary) -> void:
	records.clear()
	_next_id = maxi(int(data.get("next_id", 1)), 1)
	if not SaveGame.guest:
		# A guest keeps no home in someone else's world.
		recall_left = maxf(float(data.get("recall_left", 0.0)), 0.0)
		var saved_home: Variant = data.get("home", {})
		home = saved_home if saved_home is Dictionary else {}
	for saved: Variant in data.get("records", []):
		if saved is Dictionary and KINDS.has(saved.get("kind", "")):
			var record: Dictionary = saved
			record["id"] = int(record["id"])
			if not record.get("items") is Array:
				record["items"] = []
			records.append(record)
			_next_id = maxi(_next_id, record["id"] + 1)
	apply_trophies()


## Builds a house's inside and takes the player in.
func enter_house(record: Dictionary) -> void:
	var tier: int = clampi(int(record.get("tier", 1)), 1, MAX_TIER)
	var size: Vector2i = HOUSE_SIZES[tier]
	_instances.prepare_room()
	var house := Room.new()
	house.wall_style = "wood"
	var size_name: String = ["Cottage", "House", "Manor"][tier - 1]
	house.title = "Home  -  %s" % size_name
	# A settler's house bears their name.
	var settlers: Settlers = get_parent().get_node_or_null("Settlers")
	var resident: Dictionary = settlers.resident_of(int(record["id"])) if settlers else {}
	if not resident.is_empty():
		house.title = "%s's %s" % [resident["name"], size_name]
	house.set_meta("house", record["id"])
	var house_id := "house:%d" % record["id"]
	for y in range(-1, size.y + 1):
		for x in range(-1, size.x + 1):
			var wall: bool = x < 0 or y < 0 or x >= size.x or y >= size.y
			house.cells[Vector2i(x, y)] = TerrainTiles.Type.WALL if wall else TerrainTiles.Type.PLANK
	for floor_record in records:
		if floor_record["where"] == house_id and floor_record["kind"] == "floor":
			var cell := Vector2i(int(floor_record["x"]), int(floor_record["y"]))
			if house.is_floor(cell):
				house.cells[cell] = int(floor_record["tile"])
	@warning_ignore("integer_division")
	house.entry = Vector2i(size.x / 2, size.y - 1)
	house.build((get_parent().get_node("World") as World).tile_set())
	_room_props.clear()
	_instances.enter(house)
	@warning_ignore("integer_division")
	house.add_prop(Prop.create(Prop.Art.DOOR, house.cell_position(Vector2i(size.x / 2, size.y)) + Vector2(0, 6), 0.0, "Leave the house", func(_p: Player) -> void: _instances.leave()))
	# The house plans by the door: what the next tier needs.
	@warning_ignore("integer_division")
	var plans := Prop.create_decor(Prop.Decor.SIGNPOST, house.cell_position(Vector2i(size.x / 2 - 2, size.y - 1)), 0.0, upgrade_prompt(record), func(_p: Player) -> void:
		var problem := upgrade_house(record)
		if problem != "":
			Events.announcement.emit("CANNOT UPGRADE", problem)
	)
	house.add_prop(plans)
	for inside in records:
		if inside["where"] == house_id and inside["kind"] != "floor":
			_spawn(inside)


func upgrade_prompt(record: Dictionary) -> String:
	var tier := int(record.get("tier", 1))
	if tier >= MAX_TIER:
		return "A manor: as large as a house can grow"
	var parts: PackedStringArray = []
	for id: String in UPGRADE_COSTS[tier + 1]:
		if UPGRADE_COSTS[tier + 1][id] > 0:
			parts.append("%d %s" % [UPGRADE_COSTS[tier + 1][id], ItemDB.ITEMS[id]["name"]])
	return "Enlarge the house (%s)" % ", ".join(parts)


## Raises a house one tier, taking the materials. Returns "" or why not.
func upgrade_house(record: Dictionary) -> String:
	var tier := int(record.get("tier", 1))
	if tier >= MAX_TIER:
		return "This house is as large as it can be."
	var cost: Dictionary = UPGRADE_COSTS[tier + 1]
	var missing: PackedStringArray = []
	for id: String in cost:
		if _player.inventory.count_of(id) < cost[id]:
			missing.append("%d %s" % [cost[id] - _player.inventory.count_of(id), ItemDB.ITEMS[id]["name"]])
	if not missing.is_empty():
		return "Still need " + ", ".join(missing)
	for id: String in cost:
		if cost[id] > 0:
			_player.inventory.take(id, cost[id])
	record["tier"] = tier + 1
	if record["tier"] >= MAX_TIER:
		Events.codex_event.emit("manors", 1)
	_player.professions.add_xp("building", 150.0 * tier)
	SaveGame.request_save()
	if is_instance_valid(_props.get(record["id"])):
		_props[record["id"]].queue_free()
	_props.erase(record["id"])
	# The bigger house outside.
	_spawn(record)
	if current_place() == "house:%d" % record["id"]:
		enter_house(record)
	Events.announcement.emit("HOUSE ENLARGED", ["", "Cottage", "House", "Manor"][record["tier"]])
	return ""


func _room_cell(at: Vector2) -> Vector2i:
	return Vector2i(((at - Room.ORIGIN) / TerrainTiles.TILE_SIZE).floor())


## Makes the prop for a record, in the world or in the room being shown.
func _spawn(record: Dictionary) -> void:
	var kind: Dictionary = KINDS[record["kind"]]
	if record["kind"] in ["floor", "ground"]:
		return
	if record["kind"] == "wall":
		var object_cell := Vector2i(int(record["x"]), int(record["y"]))
		# The index made this frame serves a whole load; a wall new since
		# then has it made again.
		_rebuild_walls(object_cell, _wall_index_frame != Engine.get_process_frames() or _wall_index.get(object_cell) != record)
		return
	var in_room: bool = record["where"] != "world"
	if in_room and (not _instances.is_inside() or current_place() != record["where"]):
		return
	var at := _instances.room.cell_position(Vector2i(int(record["x"]), int(record["y"]))) if in_room else Vector2(record["x"], record["y"])
	var prop: Prop
	if kind.has("decor"):
		prop = Prop.create_decor(kind["decor"], at, kind["solid"])
		# The player's own crates and barrels are furniture, not loot.
		prop.hits_left = 0
		prop.remove_from_group("breakables")
		if record["kind"] == "plot":
			prop.prompt_text = _plot_prompt(record)
			prop.on_interact = func(player: Player) -> void:
				_forfeit_undo(record)
				var problem := tend_plot(player, record)
				if problem != "":
					DamageNumber.spawn_text(get_parent(), player.global_position + Vector2(0, -36), problem, UITheme.DIM, 12)
			var view := CropView.new()
			view.record = record
			prop.add_child(view)
		if kind.has("machine"):
			var machine := RootMachine.new()
			machine.kind = kind["machine"]
			machine.record = record
			machine.buildings = self
			prop.add_child(machine)
			prop.add_light(0.5, 0.6, machine.data()["color"])
			prop.prompt_text = machine.prompt()
			prop.on_interact = func(_interactor: Player) -> void:
				record["take_only"] = true
				Events.storage_opened.emit(record)
			var refresh_prompt := func() -> void: prop.prompt_text = machine.prompt()
			var timer := Timer.new()
			timer.wait_time = 1.0
			timer.autostart = true
			timer.timeout.connect(refresh_prompt)
			prop.add_child(timer)
		if record["kind"] == "farmhouse":
			_spawn_farm(prop, record)
		if record["kind"] == "furnace":
			var worker := Furnace.new()
			worker.record = record
			prop.add_child(worker)
			prop.add_light(0.55, 0.7, Color(1.0, 0.6, 0.3))
			prop.prompt_text = "Use the furnace"
			prop.on_interact = func(_interactor: Player) -> void: Events.furnace_opened.emit(record)
		if record["kind"] == "trophy_stand":
			var view := TrophyView.new()
			view.record = record
			view.position = prop.sprite().position + Vector2(0, -2)
			prop.add_child(view)
			var name_of := func() -> String:
				var shown: String = record.get("trophy", "")
				return "Change the trophy (%s)" % Trophies.TROPHIES[shown]["name"] if Trophies.TROPHIES.has(shown) else "Set a trophy here"
			prop.prompt_text = name_of.call()
			prop.on_interact = func(_interactor: Player) -> void:
				Events.trophy_stand_opened.emit(record)
			view.changed.connect(func() -> void: prop.prompt_text = name_of.call())
		if record["kind"] == "waygate" and not in_room:
			_spawn_waygate(prop, record)
		if record["kind"] == "clan_banner":
			_spawn_clan_banner(prop, record)
		if record["kind"] == "root_hollow":
			prop.prompt_text = "Open the root hollow"
			prop.on_interact = func(_interactor: Player) -> void: Events.storage_opened.emit(record)
			prop.set_meta("record", record)
			prop.add_to_group("root_hollows")
			prop.add_light(0.35, 0.5, Color(0.7, 1.0, 0.6))
		if kind.get("light", false):
			prop.add_light()
		if kind.get("flat", false):
			prop.set_meta("flat", true)
			prop.z_index = -5
		# Your own scenery still counts as yours for taking down.
		prop.add_to_group("my_buildings")
	else:
		prop = Prop.create(kind["art"], at, kind["solid"], kind["prompt"], _use.bind(record))
	if record["kind"] == "house":
		var tier: int = clampi(int(record.get("tier", 1)), 1, MAX_TIER)
		# Drawn full size (tools/generate_houses.py): a cottage, a house of
		# two storeys, and a towered manor.
		var art := prop.sprite()
		art.texture = Prop.HOUSES
		art.hframes = Prop.HOUSE_VARIANTS
		art.vframes = 4
		art.frame = Prop.People.HUMAN * Prop.HOUSE_VARIANTS + int(HOUSE_ART[tier])
		art.scale = Vector2.ONE
		art.position.y = Prop.HOUSE_ART.SPRITE_Y
		prop.set_meta("building", Prop.People.HUMAN)
		var key := "%d,%d" % [Prop.People.HUMAN, int(HOUSE_ART[tier])]
		prop.set_meta("door", float(Prop.HOUSE_ART.DOORS.get(key, 0.0)))
		prop.set_walls(Prop.HOUSE_ART.FOOTPRINTS.get(key, Rect2(-50, -10, 100, 24)))
		if not in_room:
			var world: World = get_parent().get_node("World")
			HouseStyles.dress(prop, world.tile_type_at_position(at), str(record.get("style", "")))
		prop.reach = maxf(prop.reach, 110.0 + 20.0 * (int(record.get("tier", 1)) - 1))
	if record["kind"] == "table":
		prop.add_to_group("crafting_tables")
	if record["kind"] == "chest":
		_props[record["id"]] = prop
		label_chest(record)
	if record.get("flip", false) and prop.sprite():
		prop.sprite().flip_h = true
		# A house turned round: its walls and door are mirrored too.
		if prop.has_meta("footprint"):
			var walls: Rect2 = prop.get_meta("footprint")
			prop.set_walls(Rect2(-walls.end.x, walls.position.y, walls.size.x, walls.size.y))
			prop.set_meta("door", -float(prop.get_meta("door", 0.0)))
	# Turned when placed (R), and fences joined to their neighbours.
	if record.has("facing"):
		prop.set_facing(int(record["facing"]))
	_props[record["id"]] = prop
	if in_room:
		_instances.room.add_prop(prop)
		_room_props.append(prop)
	else:
		add_child(prop)
	if record["kind"] in ["fence", "palisade"]:
		rejoin_runs()


## Joins the player's own fences and palisades into runs again (after one
## is placed or taken down), each place (outdoors, each house) on its own,
## so a fence in a house never joins one outside that happens to share
## its numbers.
func rejoin_runs() -> void:
	var runs: Dictionary = {}
	for record in records:
		if record["kind"] in ["fence", "palisade"] and is_instance_valid(_props.get(record["id"])):
			var where := str(record["where"])
			if not runs.has(where):
				runs[where] = []
			(runs[where] as Array).append(_props[record["id"]])
	for where: String in runs:
		Prop.join_runs(runs[where])


## How a fence or palisade set down at `at` here would join the ones
## already standing round it (a mask of Prop.Join bits), for the preview.
func join_preview(kind: String, at: Vector2) -> int:
	var info: Dictionary = KINDS.get(kind, {})
	var decor: int = int(info.get("decor", -1))
	var where := current_place()
	var cells: Dictionary = {}
	for record in records:
		if record["kind"] == kind and record["where"] == where:
			cells[Prop.join_cell(Vector2(float(record["x"]), float(record["y"])))] = decor
	return Prop.join_mask(Prop.join_cell(at), decor, cells)


## A waygate joins the waystones as a stone already awake, named for the
## player's base, and travels like one.
## A clan banner on its pole: raised with the placer's clan's design.
func _spawn_clan_banner(prop: Prop, record: Dictionary) -> void:
	if not record.has("banner") and Clans.current and not Clans.current.my_clan().is_empty():
		record["banner"] = ClanBanner.normalize(Clans.current.my_clan())
		record["tag"] = Clans.current.my_clan()["tag"]
	prop.sprite().visible = false
	var stand := ClanBannerStand.new()
	stand.record = record
	prop.add_child(stand)
	var prompt := func() -> String:
		return "Raise your clan's banner here" + ((" ([%s] now)" % record["tag"]) if record.has("tag") else "")
	prop.prompt_text = prompt.call()
	prop.on_interact = func(_interactor: Player) -> void:
		var clan: Dictionary = Clans.current.my_clan() if Clans.current else {}
		if clan.is_empty():
			Events.announcement.emit("", "Join or found a clan to raise its banner.")
			return
		record["banner"] = ClanBanner.normalize(clan)
		record["tag"] = clan["tag"]
		stand.show_design()
		prop.prompt_text = prompt.call()
		Audio.play("level_up", -12.0)
		SaveGame.request_save()


func _spawn_waygate(prop: Prop, record: Dictionary) -> void:
	var stones: Waystones = get_parent().get_node_or_null("Waystones")
	if stones == null:
		return
	var key := "gate:%d" % int(record["id"])
	var cell := _world().world_to_cell(Vector2(record["x"], record["y"]))
	var name_of := str(record.get("name", "Your Waygate"))
	if not stones.known.has(key):
		stones.known[key] = {"name": name_of, "cell": [cell.x, cell.y], "built": true}
	prop.prompt_text = "Use the waygate"
	prop.on_interact = func(_interactor: Player) -> void: stones.use(key, name_of, cell)
	prop.set_meta("waystone", key)
	prop.add_light(0.5, 1.1, Waystones.GLOW)
	prop.add_child(WaystoneGlow.new())


## Shows a chest's name above it (or none, unnamed).
func label_chest(record: Dictionary) -> void:
	var prop: Variant = _props.get(record.get("id", -1))
	if not is_instance_valid(prop):
		return
	var label: Label = (prop as Node).get_node_or_null("ChestName")
	var text := str(record.get("name", ""))
	if text == "":
		if label:
			label.queue_free()
		return
	if label == null:
		label = Label.new()
		label.name = "ChestName"
		label.add_theme_font_override("font", UITheme.body_bold())
		label.add_theme_font_size_override("font_size", 8)
		label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
		label.add_theme_constant_override("outline_size", 3)
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.size = Vector2(120, 12)
		label.position = Vector2(-60, -44)
		label.z_index = 30
		(prop as Node).add_child(label)
	label.text = text


## A farmhouse: bigger than other furniture, its produce kept like a
## chest's, and its animals brought out to wander round it.
func _spawn_farm(prop: Prop, record: Dictionary) -> void:
	prop.sprite().scale = Vector2(2.0, 2.0)
	prop.sprite().position.y *= 2.0
	if not record.has("animals"):
		record["animals"] = []
	Livestock.catch_up(record)
	prop.set_meta("record", record)
	prop.add_to_group("farmhouses")
	prop.reach = 110.0
	var refresh := func() -> void:
		var produce := 0
		for saved: Dictionary in record["items"]:
			produce += int(saved.get("count", 1))
		prop.prompt_text = "Farmhouse: %d animal%s  -  %s" % [(record["animals"] as Array).size(), "" if (record["animals"] as Array).size() == 1 else "s",
			"collect %d produce" % produce if produce > 0 else "open"]
	refresh.call()
	var timer := Timer.new()
	timer.wait_time = 1.0
	timer.autostart = true
	timer.timeout.connect(refresh)
	prop.add_child(timer)
	prop.on_interact = func(_interactor: Player) -> void: Events.storage_opened.emit(record)
	for animal: Dictionary in record["animals"]:
		if not Livestock.SPECIES.has(animal.get("species", "")):
			continue
		var beast := Livestock.new().setup(animal["species"], animal, record)
		beast.position = Vector2(animal.get("x", prop.position.x), animal.get("y", prop.position.y + 90.0))
		add_child.call_deferred(beast)


func _use(player: Player, record: Dictionary) -> void:
	if player.is_dead():
		return
	_forfeit_undo(record)
	match record["kind"]:
		"table":
			Events.screen_requested.emit("crafting_table")
		"chest":
			Events.storage_opened.emit(record)
		"house":
			enter_house(record)
		"bed":
			# Home is the bed, or the door of the house it stands in.
			var at := player.global_position
			if record["where"] != "world":
				at = _instances.return_position()
			home = {"position": [at.x, at.y], "name": "home"}
			var day_night: DayNight = get_parent().get_node("DayNight")
			Events.checkpoint_set.emit(at, "home")
			# A monster at the bedside: home is set, but there is no rest or
			# healing until it is dealt with (it is outlined in red).
			var blockers := player.sleep_blockers()
			if not blockers.is_empty():
				Events.announcement.emit("HOME SET, BUT NO REST", player.warn_sleep_blockers(blockers))
				SaveGame.request_save()
				return
			player.health.heal_full()
			player.stamina.fill()
			player.mana.fill()
			# Home comfort: what is round the bed makes the rest better.
			var comfort := comfort_of(record)
			Rest.well_rested(player, "bed", 1.0, 240.0 * comfort)
			if comfort > 0:
				player.buffs.add("home_comfort", "Comfort %d" % comfort, 1800.0, {"xp_gain": {"flat": 0.03 * comfort},
					"health_regen": {"flat": 0.6 * comfort}, "max_health": {"percent": 0.02 * comfort}})
			var home_words := "Comfort: %s%s  -  press H to recall here" % [comfort_label(comfort),
				"" if comfort >= COMFORT_MAX else "  (furnish round the bed for more)"]
			if day_night.is_night_outside():
				# By night the bed sleeps you to dawn (in a friend's world
				# the host keeps the clock, and the night goes on).
				day_night.skip_to(DayNight.WAKE_TIME)
				Events.announcement.emit("HOME SET", home_words + ("  (the night goes on in this world)" if Rest.night_goes_on() else ""))
			else:
				Events.announcement.emit("HOME SET", home_words)
				# By day: rest until dusk, or through to dawn.
				Events.screen_requested.emit("bed")
			SaveGame.request_save()


## Home comfort: furnishings near a bed, each kind counted once (two
## chairs), make a home: two points a level, up to COMFORT_MAX.
const COMFORT := {"rug": 1.0, "bookshelf": 1.0, "potted_plant": 1.0, "dining_table": 1.0, "chair": 1.0, "candles": 1.0,
	"wall_banner": 1.0, "clan_banner": 1.0, "stone_statue": 1.0, "brazier": 1.0, "fireplace": 2.0, "cupboard": 1.0, "flower_bed": 1.0, "bench": 1.0,
	"fountain": 2.0, "trophy_stand": 1.0, "stone_planter": 1.0, "torch": 0.5, "lantern_post": 1.0, "chest": 0.5, "table": 0.5}
const COMFORT_MAX := 5
const COMFORT_REACH := 7.0
## What each comfort level is called, from a bare bed to a full home.
const COMFORT_NAMES: Array[String] = ["Bare", "Plain", "Snug", "Cosy", "Homely", "Hearthful"]


func comfort_of(bed: Dictionary) -> int:
	return comfort_level(_comfort_points(bed))


## Comfort points (half a level each) a bed has from what is round it, and
## with one more piece of furniture of a kind at a spot (as the record
## would keep it: a cell in a room, a position outdoors), if one is given.
func _comfort_points(bed: Dictionary, extra_kind: String = "", extra_at: Vector2 = Vector2.INF) -> float:
	var points := 0.0
	var counted := {}
	var bed_at := Vector2(float(bed["x"]), float(bed["y"]))
	# Rooms keep cells; the world keeps positions.
	var reach := COMFORT_REACH if bed["where"] != "world" else COMFORT_REACH * TerrainTiles.TILE_SIZE
	var pieces: Array[Dictionary] = []
	for record: Dictionary in records:
		if record != bed and record["where"] == bed["where"]:
			pieces.append(record)
	if extra_kind != "":
		pieces.append({"kind": extra_kind, "x": extra_at.x, "y": extra_at.y})
	for record: Dictionary in pieces:
		var kind: String = record["kind"]
		if not COMFORT.has(kind):
			continue
		if Vector2(float(record["x"]), float(record["y"])).distance_to(bed_at) > reach:
			continue
		var seen := int(counted.get(kind, 0))
		if seen >= (2 if kind == "chair" else 1):
			continue
		counted[kind] = seen + 1
		points += float(COMFORT[kind])
	return points


static func comfort_level(points: float) -> int:
	return mini(floori(points / 2.0), COMFORT_MAX)


static func comfort_label(level: int) -> String:
	return "%s %d/%d" % [COMFORT_NAMES[clampi(level, 0, COMFORT_MAX)], level, COMFORT_MAX]


## While building: what setting a piece of this kind down at a spot does
## for the comfort of the nearest bed in this place (a new bed: the comfort
## it would have there). One line, or "" where it changes no bed.
func comfort_preview(kind: String, at: Vector2) -> String:
	var where := current_place()
	var spot := Vector2(_room_cell(at)) if where != "world" else at
	if kind == "bed":
		var bed := {"kind": "bed", "where": where, "x": spot.x, "y": spot.y}
		return "Home comfort here: %s" % comfort_label(comfort_of(bed))
	if not COMFORT.has(kind):
		return ""
	var reach := COMFORT_REACH if where != "world" else COMFORT_REACH * TerrainTiles.TILE_SIZE
	var nearest: Dictionary = {}
	var best := INF
	for record: Dictionary in records:
		if record["kind"] != "bed" or record["where"] != where:
			continue
		var far := Vector2(float(record["x"]), float(record["y"])).distance_to(spot)
		if far <= reach and far < best:
			best = far
			nearest = record
	if nearest.is_empty():
		return ""
	var before := _comfort_points(nearest)
	var after := _comfort_points(nearest, kind, spot)
	var now := comfort_level(before)
	var then := comfort_level(after)
	if now >= COMFORT_MAX:
		return "Home comfort: %s (full)" % comfort_label(now)
	if after <= before:
		return "Home comfort: %s  ·  already counted here" % comfort_label(now)
	if then > now:
		return "Home comfort: %s  ->  %s" % [comfort_label(now), comfort_label(then)]
	return "Home comfort: %s  ·  closer to %d" % [comfort_label(now), now + 1]


# --- a shared world (Net): what is built is built for everyone

## A record's id: counted up alone; in a shared world, drawn at random from
## a range of its own, so two players never give the same one.
func _new_id() -> int:
	if Net.online():
		return (1 << 40) + randi() % (1 << 30) * 1024 + randi() % 1024
	return _next_id


## Tells the world's host what was built or taken down here.
func _share(op: String, record: Dictionary) -> void:
	if Net.online():
		var mine := record.duplicate(true)
		mine["owner"] = str(Net.me.get("name", ""))
		Net.world_op({"op": op, "record": mine})


func _record_by_id(id: int) -> Dictionary:
	for record in records:
		if int(record["id"]) == id:
			return record
	return {}


## Something someone else built or took down, as the host has agreed it:
## built or taken down here too (no items change hands).
func apply_remote(op: Dictionary) -> void:
	var record: Dictionary = op.get("record", {})
	if record.is_empty() or not KINDS.has(str(record.get("kind", ""))) and op.get("op") == "build":
		return
	var id := int(record.get("id", 0))
	match str(op.get("op", "")):
		"move_chest":
			_relocate_chest(_record_by_id(id), record)
		"build":
			if not _record_by_id(id).is_empty():
				return
			var made := record.duplicate(true)
			made["id"] = id
			if not made.get("items") is Array:
				made["items"] = []
			records.append(made)
			match str(made["kind"]):
				"ground":
					var cell := Vector2i(int(made["x"]), int(made["y"]))
					_world().generator.overrides[cell] = int(made["tile"])
					_world().refresh_cells([cell])
				"wall":
					_rebuild_walls(Vector2i(int(made["x"]), int(made["y"])))
				"floor":
					if _instances.room and current_place() == str(made["where"]):
						_instances.room.set_tile(Vector2i(int(made["x"]), int(made["y"])), int(made["tile"]))
				_:
					if made["where"] == "world" or current_place() == str(made["where"]):
						_spawn(made)
		"unbuild":
			var gone := _record_by_id(id)
			if gone.is_empty():
				return
			if gone["kind"] == "house":
				records = records.filter(func(r: Dictionary) -> bool: return r["where"] != "house:%d" % id)
			records.erase(gone)
			match str(gone["kind"]):
				"ground":
					var cell := Vector2i(int(gone["x"]), int(gone["y"]))
					_world().generator.overrides.erase(cell)
					_world().generator.forget(cell)
					_world().refresh_cells([cell])
				"wall":
					_rebuild_walls(Vector2i(int(gone["x"]), int(gone["y"])))
				"floor":
					if _instances.is_inside() and current_place() == gone["where"]:
						_instances.room.set_tile(Vector2i(int(gone["x"]), int(gone["y"])), TerrainTiles.Type.PLANK)
				_:
					if is_instance_valid(_props.get(id)):
						(_props[id] as Node).queue_free()
					_props.erase(id)
