class_name Settlers
extends Node
## Villagers who have moved to the player's home. Each lives in a house of
## their own that the player built (with a bed inside), and each brings a
## trade: a blacksmith and an alchemist sell their wares, a trader buys and
## sells, a farmer waters your plots each morning and gathers what is ripe,
## a guard shoots at monsters that come near, a trainer drills you once a
## day, and an elder sets you a line of tasks (in the Quest Book) for
## growing your home into a village.
##
## Settlers come two ways: invited from a village for gold, or, once
## settlers are open, by themselves: each morning one newcomer moves into
## an empty house that has a bed.
##
## Saves from before houses kept settlers round the home bed; they move
## into a free house as soon as there is one, and wait by your home until
## then.

const ROLES := {
	"blacksmith": {"title": "Blacksmith", "text": "Sells weapons and armour forged for your level.", "tint": Color(0.75, 0.75, 0.85), "stock": "smith"},
	"alchemist": {"title": "Alchemist", "text": "Sells potions, elixirs and the odd gem.", "tint": Color(0.75, 1.0, 0.75), "stock": "alchemy"},
	"trader": {"title": "Trader", "text": "Buys and sells like any village merchant, right at your door.", "tint": Color(1.0, 0.9, 0.65), "stock": "general"},
	"farmer": {"title": "Farmer", "text": "Waters your plots every morning and gathers ripe crops into a basket for you.", "tint": Color(0.9, 0.8, 0.55), "stock": ""},
	"guard": {"title": "Guard", "text": "Watches over your home and shoots at any monster that comes close.", "tint": Color(0.7, 0.8, 1.0), "stock": ""},
	"trainer": {"title": "Trainer", "text": "Drills you once a day: mastery for the weapon in your hand, and sharper blows for a while after.", "tint": Color(1.0, 0.72, 0.6), "stock": ""},
	"elder": {"title": "Elder", "text": "Knows how a village grows, and sets you a line of tasks to make your home one (see the Quest Book).", "tint": Color(0.85, 0.75, 1.0), "stock": ""},
}
## The trades villages offered before trainers and elders came: a village
## keeps offering the same person it did.
const FIRST_ROLES: Array[String] = ["blacksmith", "alchemist", "trader", "farmer", "guard"]
## Share of villages that offer a trainer or an elder instead.
const NEW_ROLE_SHARE := 0.3
const NAMES: Array[String] = ["Edda", "Bram", "Wil", "Senna", "Oswin", "Mara", "Tobin", "Hild", "Corin", "Ysolde", "Garr", "Petra",
	"Alda", "Fenn", "Rook", "Isolde", "Dunstan", "Wren", "Tamsin", "Hale"]
const BASE_COST := 150
const GUARD_REACH := 280.0
const SPAWN_DISTANCE := 1500.0
## Where a settler stands, from the middle of their house's front.
const DOORSTEP := Vector2(0, 46)
## How near the home bed's spot a house's front must be to be the
## player's own house.
const OWN_HOUSE_REACH := 220.0
## The trainer's daily drill: a share of a mastery level for the weapon in
## hand, and a buff.
const DRILL_LEVEL_SHARE := 0.5
const DRILL_SECONDS := 900.0
const DRILL_BUFF := {"physical_damage": {"percent": 0.08}, "attack_speed": {"percent": 0.05}}

## [{"id", "role", "name", "house"}]: "house" is the id of the house
## record they live in, or missing while they wait for one.
var settlers: Array = []
## The farmer's basket: saved item dicts.
var basket: Array = []
## The day the trainer last drilled you.
var drilled_day := 0

var _player: Player
var _buildings: Buildings
var _npcs: Dictionary = {}
var _check_left := 0.0
## Houses by id, and the ids of houses with a bed in them: made once a
## frame, since the records can run to thousands (every floor tile).
var _house_by_id: Dictionary = {}
var _bedded: Dictionary = {}
var _index_frame := -1


func _ready() -> void:
	SaveGame.register("settlers", self)


func setup(player: Player, buildings: Buildings) -> void:
	_player = player
	_buildings = buildings


## Where the home is: by the player's home bed, or their first house.
func home_point() -> Variant:
	if not _buildings.home.is_empty():
		return Vector2(_buildings.home["position"][0], _buildings.home["position"][1])
	for record in _buildings.records:
		if record["kind"] == "house" and record["where"] == "world":
			return Vector2(record["x"], record["y"]) + Vector2(0, 90)
	return null


func beds() -> int:
	return _buildings.records.filter(func(r: Dictionary) -> bool: return r["kind"] == "bed").size()


func cost() -> int:
	return BASE_COST * (settlers.size() + 1)


func has_settler(id: String) -> bool:
	return settlers.any(func(s: Dictionary) -> bool: return s["id"] == id)


func settler(id: String) -> Dictionary:
	for info: Dictionary in settlers:
		if info["id"] == id:
			return info
	return {}


# --- houses

func _index() -> void:
	if _index_frame == Engine.get_process_frames():
		return
	_index_frame = Engine.get_process_frames()
	_house_by_id.clear()
	_bedded.clear()
	for record: Dictionary in _buildings.records:
		if record["kind"] == "house" and record["where"] == "world":
			_house_by_id[int(record["id"])] = record
		elif record["kind"] == "bed" and str(record["where"]).begins_with("house:"):
			_bedded[int(str(record["where"]).trim_prefix("house:"))] = true


## Forgets the index, after a change made this frame.
func reindex() -> void:
	_index_frame = -1


## Every house the player has built out in the world.
func houses() -> Array:
	_index()
	return _house_by_id.values()


func _house(id: int) -> Dictionary:
	_index()
	return _house_by_id.get(id, {})


## The house a settler lives in, or {} while they wait for one.
func house_of(info: Dictionary) -> Dictionary:
	if not info.has("house"):
		return {}
	return _house(int(info["house"]))


## Who lives in a house, or {}.
func resident_of(house_id: int) -> Dictionary:
	for info: Dictionary in settlers:
		if info.has("house") and int(info["house"]) == house_id:
			return info
	return {}


func has_bed(house_id: int) -> bool:
	_index()
	return _bedded.has(house_id)


## The player's own house: the one whose bed is their home.
func own_house_id() -> int:
	if _buildings.home.is_empty():
		return -1
	var home := Vector2(_buildings.home["position"][0], _buildings.home["position"][1])
	for record: Dictionary in houses():
		if has_bed(int(record["id"])) and Vector2(record["x"], record["y"]).distance_to(home) < OWN_HOUSE_REACH:
			return int(record["id"])
	return -1


## A house someone could move into: built, with a bed, empty, and not the
## player's own. Returns its id, or -1.
func free_house() -> int:
	var own := own_house_id()
	for record: Dictionary in houses():
		var id := int(record["id"])
		if id != own and has_bed(id) and resident_of(id).is_empty():
			return id
	return -1


func free_houses() -> int:
	var own := own_house_id()
	var count := 0
	for record: Dictionary in houses():
		var id := int(record["id"])
		if id != own and has_bed(id) and resident_of(id).is_empty():
			count += 1
	return count


## Settlers living in a house of their own.
func housed() -> int:
	return settlers.filter(func(s: Dictionary) -> bool: return not house_of(s).is_empty()).size()


## Where a settler stands: before their door, or by the home while they
## wait for a house.
func spot_of(info: Dictionary) -> Variant:
	var house := house_of(info)
	if not house.is_empty():
		return Vector2(house["x"], house["y"]) + DOORSTEP
	var home: Variant = home_point()
	if home == null:
		return null
	var waiting := settlers.filter(func(s: Dictionary) -> bool: return house_of(s).is_empty())
	var index := maxi(waiting.find(info), 0)
	return (home as Vector2) + Vector2.from_angle(TAU * index / maxf(waiting.size(), 1.0) + 0.6) * 70.0


## Moves anyone without a house (or whose house was taken down) into a
## free one. Returns how many moved.
func settle_homeless(announce: bool = true) -> int:
	var moved := 0
	for info: Dictionary in settlers:
		if not house_of(info).is_empty():
			continue
		var had_house := info.has("house")
		info.erase("house")
		var free := free_house()
		if free < 0:
			if had_house and announce:
				Events.announcement.emit("%s HAS NO HOUSE" % (info["name"] as String).to_upper(), "Build a house with a bed in it and they will move in")
			continue
		info["house"] = free
		moved += 1
		_drop_npc(info)
		if announce:
			Events.announcement.emit("%s MOVED IN" % (info["name"] as String).to_upper(), "Your %s has a house of their own now" % (ROLES[info["role"]]["title"] as String).to_lower())
	if moved > 0:
		SaveGame.request_save()
	return moved


## Shows a settler's new title after their workshop grew.
func refresh_npc(info: Dictionary) -> void:
	var npc: Variant = _npcs.get(info["id"])
	if is_instance_valid(npc):
		(npc as Npc).set_title(title_of(info))


## "Edda the Blacksmith", and the workshop their house has become.
func title_of(info: Dictionary) -> String:
	var text := "%s the %s" % [info["name"], ROLES[info["role"]]["title"]]
	var kind := Workshops.kind_of_role(str(info["role"]))
	if kind != "" and Workshops.level_of(info) > 0:
		text += " · %s" % Workshops.name_of(kind, Workshops.level_of(info))
	return text


func _drop_npc(info: Dictionary) -> void:
	var npc: Variant = _npcs.get(info["id"])
	if is_instance_valid(npc):
		npc.queue_free()
	_npcs.erase(info["id"])


# --- coming to live here

## Why this person cannot come yet, or "".
func recruit_problem(id: String) -> String:
	if has_settler(id):
		return "Already living with you."
	if houses().is_empty():
		return "You need a house for them first: build one and put a bed inside."
	if free_house() < 0:
		return "Every settler needs a house of their own with a bed inside (not yours). Build another house, or put a bed in an empty one."
	if _player.inventory.gold < cost():
		return "Moving costs %d gold." % cost()
	return ""


func recruit(offer: Dictionary) -> String:
	var problem := recruit_problem(offer["id"])
	if problem != "":
		return problem
	_player.inventory.gold -= cost()
	_player.inventory.changed.emit()
	_move_in(offer.duplicate(), free_house())
	return ""


func _move_in(info: Dictionary, house_id: int) -> void:
	info["house"] = house_id
	settlers.append(info)
	Events.codex_event.emit("settlers", 1)
	Events.announcement.emit("%s IS MOVING IN" % (info["name"] as String).to_upper(),
		"Your new %s will live in the house you built" % (ROLES[info["role"]]["title"] as String).to_lower())
	SaveGame.request_save()


## The settler a village offers, if any (one per village, by its seed).
static func offer_for(village: Vector2i, world_seed: int) -> Dictionary:
	var random := RandomNumberGenerator.new()
	random.seed = hash(Vector3i(village.x, village.y, world_seed + 515))
	var role: String = FIRST_ROLES[random.randi_range(0, FIRST_ROLES.size() - 1)]
	var person: String = NAMES[random.randi_range(0, 11)]
	var newer := RandomNumberGenerator.new()
	newer.seed = hash(Vector3i(village.x, village.y, world_seed + 516))
	if newer.randf() < NEW_ROLE_SHARE:
		role = "trainer" if newer.randi_range(0, 1) == 0 else "elder"
	return {"id": "%d,%d" % [village.x, village.y], "role": role, "name": person}


## Someone who moves in by themselves: the trade you have fewest of (one
## you have none of first), by the day.
func newcomer(day: int) -> Dictionary:
	var random := RandomNumberGenerator.new()
	random.seed = hash(Vector2i(day, settlers.size() + 77))
	var fewest := 1 << 20
	var picks: Array[String] = []
	for role: String in ROLES:
		var count := settlers.filter(func(s: Dictionary) -> bool: return s["role"] == role).size()
		if count < fewest:
			fewest = count
			picks.clear()
			picks.append(role)
		elif count == fewest:
			picks.append(role)
	var taken := settlers.map(func(s: Dictionary) -> String: return s["name"])
	var names := NAMES.filter(func(n: String) -> bool: return not n in taken)
	if names.is_empty():
		names = NAMES.duplicate()
	return {"id": "newcomer:%d:%d" % [day, settlers.size()], "role": picks[random.randi_range(0, picks.size() - 1)],
		"name": names[random.randi_range(0, names.size() - 1)]}


## Each morning, once settlers are open, one newcomer moves into an empty
## house with a bed. Returns them, or {}.
func welcome_newcomer(day: int) -> Dictionary:
	if not Unlocks.is_open(_player, "settlers"):
		return {}
	var house := free_house()
	if house < 0:
		return {}
	var info := newcomer(day)
	_move_in(info, house)
	return info


func _physics_process(delta: float) -> void:
	if _player == null:
		return
	_check_left -= delta
	if _check_left > 0.0:
		return
	_check_left = 1.0
	settle_homeless()
	var any_near := false
	for info: Dictionary in settlers:
		var npc: Variant = _npcs.get(info["id"])
		var spot: Variant = spot_of(info)
		var near: bool = spot != null and not _player.indoors and (spot as Vector2).distance_to(_player.global_position) < SPAWN_DISTANCE
		any_near = any_near or near
		if near and not is_instance_valid(npc):
			npc = make_npc(info, spot)
			_player.get_parent().add_child(npc)
			_npcs[info["id"]] = npc
		elif not near and is_instance_valid(npc):
			_drop_npc(info)
	if any_near:
		_guard()


## Builds the person as an Npc.
func make_npc(info: Dictionary, at: Vector2) -> Npc:
	var npc := Npc.create("settler", at)
	npc.role = info["role"]
	npc.title_text = title_of(info)
	npc.prompt_text = "Talk to %s" % info["name"]
	npc.stock_kind = ROLES[info["role"]]["stock"]
	npc.offer = {"settler_id": info["id"]}
	npc.tint = ROLES[info["role"]]["tint"]
	npc.home = at
	return npc


func _guard() -> void:
	for info: Dictionary in settlers:
		if info["role"] != "guard":
			continue
		var npc: Variant = _npcs.get(info["id"])
		if not is_instance_valid(npc):
			continue
		var target: Enemy = null
		var best := GUARD_REACH
		for node in get_tree().get_nodes_in_group("enemies"):
			var enemy := node as Enemy
			if enemy and not enemy.health.is_dead() and enemy.global_position.distance_to(npc.global_position) < best:
				best = enemy.global_position.distance_to(npc.global_position)
				target = enemy
		if target:
			Uniques._bolt(_player, npc.global_position + Vector2(0, -10), target.global_position, Color(0.8, 0.9, 1.0))
			target.take_damage(10.0 + _player.leveling.level * 3.0, (target.global_position - npc.global_position).normalized() * 160.0)


## Morning chores: the farmer waters every plot and gathers ripe crops.
func morning() -> void:
	if not settlers.any(func(s: Dictionary) -> bool: return s["role"] == "farmer"):
		return
	for record in _buildings.records:
		if record["kind"] != "plot" or record.get("crop", "") == "":
			continue
		if float(record.get("growth", 0.0)) >= 1.0:
			var data: Dictionary = Crops.CROPS[record["crop"]]
			basket.append(Item.create(data["item"], randi_range(data["yield"][0], data["yield"][1])).to_dict())
			Events.codex_event.emit("harvests", 1)
			Events.codex_event.emit("harvest_" + record["crop"], 1)
			basket.append(Item.create(data["seed"], 1).to_dict())
			record["crop"] = ""
			record["growth"] = 0.0
		else:
			record["watered"] = true
	SaveGame.request_save()


func talk(npc: Npc) -> void:
	match npc.role:
		"farmer":
			Events.loot_opened.emit({"items": basket, "title": "%s's basket" % npc.title_text.get_slice(" ", 0), "take_only": true})
		"guard":
			Events.announcement.emit("", "\"All quiet. I'll shout if anything comes.\"")
		"trainer":
			var said := drill(_day())
			Events.announcement.emit("DRILLED" if said == "" else "", said if said != "" else
				"%s mastery rises, and your blows are sharper for a while" % WeaponMastery.display_name(_player.mastery_key()))
		"elder":
			Events.announcement.emit("", "\"%s\"" % elder_advice())


func _day() -> int:
	var sky: DayNight = get_parent().get_node_or_null("DayNight")
	return sky.day if sky else 1


## The trainer's drill, once a day. Returns "" or what they say instead.
func drill(day: int) -> String:
	if drilled_day == day:
		return "\"Enough for today. Rest those arms and come back tomorrow.\""
	drilled_day = day
	var key := _player.mastery_key()
	_player.mastery.add_xp(key, WeaponMastery.xp_required(_player.mastery.level_of(key)) * DRILL_LEVEL_SHARE)
	_player.buffs.add("drilled", "Drilled", DRILL_SECONDS, DRILL_BUFF)
	SaveGame.request_save()
	return ""


## The elder's next task for the village: the first of their quest line
## not yet done, which is also tracked in the Quest Book.
func elder_advice() -> String:
	var book: QuestBook = get_parent().get_node_or_null("QuestBook")
	for id: String in QuestBookDB.VILLAGE_LINE:
		if book and book.is_done(id):
			continue
		var quest := QuestBookDB.find(id)
		var marked := ""
		if book and book.is_open(id):
			if not id in book.tracked:
				book.toggle_track(id)
			marked = " I've marked it in your quest book."
		return "A village needs more than one roof. %s%s" % [quest.get("text", ""), marked]
	return "Look at it: a real village, and you built it. I've nothing left to teach you."


func save_data() -> Dictionary:
	return {"settlers": settlers.duplicate(true), "basket": basket.duplicate(true), "drilled_day": drilled_day}


func load_data(data: Dictionary) -> void:
	for id: Variant in _npcs:
		if is_instance_valid(_npcs[id]):
			_npcs[id].queue_free()
	_npcs.clear()
	settlers.clear()
	for saved: Variant in data.get("settlers", []):
		if saved is Dictionary and ROLES.has(str(saved.get("role", ""))):
			settlers.append(saved)
	var saved_basket: Variant = data.get("basket", [])
	basket = saved_basket if saved_basket is Array else []
	drilled_day = int(data.get("drilled_day", 0))
