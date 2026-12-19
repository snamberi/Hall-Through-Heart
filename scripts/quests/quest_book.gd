class_name QuestBook
extends Node
## Tracks the Quest Book: which quests are done, which are open, and how far
## along each objective is. Progress is read from the game itself (the
## Codex's counts, the bag, levels and so on), so quests can never fall out
## of step with what the player has done. A quest that is open and has all
## its objectives met completes at once and pays its reward.

signal changed
signal completed(id: String)
signal entry_updated(id: String, summary: String)
signal entry_read
## A quest has paid out: what it gave, for the reward card.
signal rewarded(quest: Dictionary, items: Array[Item])

const MAX_TRACKED := 3

var done: Dictionary = {}
var tracked: Array[String] = []
var unread_entry := ""
## Previously located quest markers, stored as world tile coordinates.
var _destinations: Dictionary = {}

var _player: Player
var _check_left := 2.0


func _ready() -> void:
	SaveGame.register("quest_book", self)


func setup(player: Player) -> void:
	_player = player


func is_done(id: String) -> bool:
	return done.has(id)


func is_open(id: String) -> bool:
	return requirements_met(id) and level_reached(id)


## Whether the quests a quest follows are done.
func requirements_met(id: String) -> bool:
	if done.has(id):
		return false
	for need: String in QuestBookDB.find(id).get("requires", []):
		if not done.has(need):
			return false
	return true


## The level a quest opens at (from the features it needs).
static func level_of(id: String) -> int:
	return int(QuestBookDB.find(id).get("level", 1))


func level_reached(id: String) -> bool:
	return Unlocks.everything_open or _player == null or _player.leveling.level >= level_of(id)


## "done", "open", "waiting" (only the level is missing) or "locked".
func state(id: String) -> String:
	if done.has(id):
		return "done"
	if requirements_met(id):
		return "open" if level_reached(id) else "waiting"
	return "locked"


func count_done(chapter: String = "") -> int:
	var total := 0
	for quest in QuestBookDB.all():
		if done.has(quest["id"]) and (chapter == "" or quest["chapter"] == chapter):
			total += 1
	return total


func count_all(chapter: String = "") -> int:
	if chapter == "":
		return QuestBookDB.all().size()
	return QuestBookDB.all().filter(func(q: Dictionary) -> bool: return q["chapter"] == chapter).size()


func toggle_track(id: String) -> void:
	if id in tracked:
		tracked.erase(id)
	else:
		tracked.append(id)
		while tracked.size() > MAX_TRACKED:
			tracked.pop_front()
	changed.emit()
	SaveGame.request_save()


func _physics_process(delta: float) -> void:
	if _player == null:
		return
	_check_left -= delta
	if _check_left > 0.0:
		return
	_check_left = 1.0
	_follow_lessons()
	_note_progress()
	var finished: Array[Dictionary] = []
	# Quests can open each other in one pass, so repeat until nothing moves.
	for pass_index in 4:
		var any := false
		for quest in QuestBookDB.all():
			if is_open(quest["id"]) and objectives_met(quest):
				done[quest["id"]] = true
				finished.append(quest)
				any = true
		if not any:
			break
	if finished.is_empty():
		return
	for quest in finished:
		_reward(quest)
		tracked.erase(quest["id"])
		_destinations.erase(quest["id"])
		completed.emit(quest["id"])
		_note_entry(quest["id"], "%s complete" % quest["title"])
	# A burst of several shares one reward card that counts them (RewardCard).
	Events.codex_event.emit("quests", finished.size())
	changed.emit()
	SaveGame.request_save()


## A lesson is tracked as soon as its feature opens, at the front.
var _lessons_seen: Dictionary = {}


func _follow_lessons() -> void:
	for quest in QuestBookDB.all():
		if not quest.get("lesson", false) or _lessons_seen.has(quest["id"]) or not is_open(quest["id"]):
			continue
		_lessons_seen[quest["id"]] = true
		if not quest["id"] in tracked:
			tracked.push_front(quest["id"])
			while tracked.size() > MAX_TRACKED:
				tracked.pop_back()
			changed.emit()


## When a tracked quest's step moves on, a line says so (and the tracker
## lights it up).
var _last_progress: Dictionary = {}
var flashed: Dictionary = {}


func _note_progress() -> void:
	for id: String in tracked:
		var quest := QuestBookDB.find(id)
		if quest.is_empty():
			continue
		for index in (quest["objectives"] as Array).size():
			var objective: Dictionary = quest["objectives"][index]
			var key := "%s:%d" % [id, index]
			var now := progress(objective)
			var before: int = _last_progress.get(key, -1)
			_last_progress[key] = now
			if before >= 0 and now > before:
				flashed[key] = Time.get_ticks_msec()
				_note_entry(id, "%s  %d/%d" % [describe(objective), now, goal(objective)])


func _note_entry(id: String, summary: String) -> void:
	unread_entry = id
	entry_updated.emit(id, summary)


func read_entry(id: String) -> void:
	if not id.is_empty() and unread_entry == id:
		unread_entry = ""
		entry_read.emit()


## Where to go for a quest: the nearest place of its kind known to the
## world, or the way out to land of its level. Returns a world position
## (and sets the map's waypoint), or null.
func show_on_map(id: String) -> Variant:
	var quest := QuestBookDB.find(id)
	var kind: String = quest.get("place", "")
	if kind == "" or _player == null:
		return null
	var parent := _player.get_parent()
	var world: World = parent.get_node("World")
	var generator := world.generator
	var here := world.world_to_cell(_player.global_position)
	var target: Variant = null
	var approximate := false
	match kind:
		"altar":
			target = generator.magic_altar_cell()
		"sky_shrine":
			target = generator.sky_shrine_cell()
		"heart_chamber":
			target = generator.heart_chamber_cell()
		"orphanage":
			target = generator.lull_house_cell()
		"village":
			var best := INF
			var region := Vector2i((Vector2(here) / WorldGenerator.VILLAGE_REGION).floor())
			for dy in range(-2, 3):
				for dx in range(-2, 3):
					var center: Variant = generator.village_center(region + Vector2i(dx, dy))
					if center != null and Vector2(center - here).length() < best:
						best = Vector2(center - here).length()
						target = center
		_:
			var structures: Node = parent.get_node_or_null("Structures")
			var chunk := Vector2i((Vector2(here) / World.CHUNK_SIZE).floor())
			for radius in 48:
				for y in range(-radius, radius + 1):
					for x in range(-radius, radius + 1):
						if target == null and maxi(absi(x), absi(y)) == radius and structures:
							var site: Dictionary = structures.site_for(chunk + Vector2i(x, y))
							if not site.is_empty() and site["kind"] == kind:
								target = site["cell"]
				if target != null:
					break
			if target == null:
				# Not near: point the way out to land of the quest's level.
				var out := Vector2(here) if Vector2(here).length() > 1.0 else Vector2.RIGHT
				target = Vector2i(out.normalized() * WorldGenerator.distance_for_level(level_of(id)))
				approximate = true
	if target == null:
		return null
	var at := world.cell_to_world(target)
	MapMenu.waypoint = at
	if not approximate:
		_destinations[id] = [target.x, target.y]
		SaveGame.request_save()
	return at


## Distance is available for fixed landmarks and destinations the player located.
## Reading it from the HUD never performs a search or replaces the waypoint.
func tracked_distance(id: String) -> int:
	if _player == null or _player.indoors:
		return -1
	var main := _player.get_parent()
	var world: World = main.get_node("World")
	var saved: Variant = _destinations.get(id)
	var tile: Vector2i
	if saved is Array and saved.size() == 2:
		tile = Vector2i(int(saved[0]), int(saved[1]))
	else:
		var kind := str(QuestBookDB.find(id).get("place", ""))
		match kind:
			"": return -1
			"altar": tile = world.generator.magic_altar_cell()
			"sky_shrine": tile = world.generator.sky_shrine_cell()
			"heart_chamber": tile = world.generator.heart_chamber_cell()
			"orphanage": tile = world.generator.lull_house_cell()
			_:
				var exploration: Exploration = main.get_node("Exploration")
				var here := world.world_to_cell(_player.global_position)
				var known: Variant
				if kind == "village":
					known = _known_village(world.generator, here, exploration)
				else:
					var structures: Structures = main.get_node("Structures")
					known = structures.known_site_near(here, kind, exploration)
				if known == null:
					return -1
				tile = known
	return roundi(_player.global_position.distance_to(world.cell_to_world(tile)) / TerrainTiles.TILE_SIZE)


func _known_village(generator: WorldGenerator, here: Vector2i, exploration: Exploration) -> Variant:
	var region := Vector2i((Vector2(here) / WorldGenerator.VILLAGE_REGION).floor())
	var best: Variant = null
	var distance := INF
	for y in range(-1, 2):
		for x in range(-1, 2):
			var village: Variant = generator.village_center(region + Vector2i(x, y))
			if village == null or not exploration.is_tile_seen(village):
				continue
			var gap := Vector2(village - here).length_squared()
			if gap < distance:
				best = village
				distance = gap
	return best


func objectives_met(quest: Dictionary) -> bool:
	for objective: Dictionary in quest["objectives"]:
		if progress(objective) < goal(objective):
			return false
	return true


func goal(objective: Dictionary) -> int:
	match objective["type"]:
		"level":
			return objective["level"]
		"mastery", "profession", "upgrade", "gear_level":
			return objective["level"]
		"biome", "class", "home", "settler", "own", "own_any", "own_set", "equip_slot", "equip_rarity", "style", "second_class", "pact", "flight", "trinket":
			return 1
		"ego":
			return int(objective["value"])
		"side_trade", "mastery_any":
			return int(objective["level"])
	return int(objective.get("count", 1))


## How far along an objective is, capped at its goal.
func progress(objective: Dictionary) -> int:
	return mini(_raw(objective), goal(objective))


func _raw(objective: Dictionary) -> int:
	var parent := _player.get_parent()
	var codex: Codex = parent.get_node("Codex")
	match objective["type"]:
		"stat":
			return int(codex.stats.get(objective["stat"], 0))
		"kill":
			return codex.kills_of(objective["monster"])
		"kill_wild":
			var total := 0
			for id: String in EnemyDB.ENEMIES:
				if EnemyDB.ENEMIES[id].has("wild"):
					total += codex.kills_of(id)
			return total
		"boss":
			return int(codex.boss_kills.get(objective["boss"], 0))
		"gather":
			return int(codex.gathered.get(objective["resource"], 0))
		"caught":
			return int(codex.caught.get(objective["item"], 0))
		"craft":
			return int(codex.crafted.get(objective["item"], 0))
		"craft_any":
			var total := 0
			for item: String in objective["items"]:
				total += int(codex.crafted.get(item, 0))
			return total
		"have":
			return _player.inventory.count_of(objective["item"])
		"own":
			return 1 if _owns(objective["item"]) else 0
		"own_any":
			for item: String in objective["items"]:
				if _owns(item):
					return 1
			return 0
		"own_set":
			for item in _all_items():
				if item.set_id == objective["set"]:
					return 1
			return 0
		"level":
			return _player.leveling.level
		"mastery":
			return _player.mastery.level_of(objective["weapon"])
		"profession":
			return _player.professions.level(objective["profession"])
		"biome":
			return 1 if objective["name"] in codex.biomes else 0
		"class":
			return 1 if _player.class_id != "adventurer" else 0
		"class_nodes":
			var total := 0
			for id: String in _player.class_ranks:
				total += int(_player.class_ranks[id])
			return total
		"talents":
			return _player.talents.spent_points()
		"attribute":
			return int(_player.attributes.points.get(objective["attribute"], 0))
		"abilities_known":
			return _player.abilities.known().size()
		"equip_slot":
			return 1 if _player.equipment.get_item(objective["slot"]) != null else 0
		"equip_rarity":
			for item: Item in _player.equipment.counted():
				if item.rarity >= objective["rarity"]:
					return 1
			return 0
		"gear_level":
			var best := 0
			for item: Item in _player.equipment.counted():
				best = maxi(best, item.level)
			return best
		"upgrade":
			var best := 0
			for item in _all_items():
				best = maxi(best, item.upgrade)
			return best
		"set_worn":
			var best := 0
			for count: int in _player.equipment.named_set_counts().values():
				best = maxi(best, count)
			return best
		"house_tier":
			var best := 0
			for record in (parent.get_node("Buildings") as Buildings).records:
				if record["kind"] == "house":
					best = maxi(best, int(record.get("tier", 1)))
			return best
		"place":
			return (parent.get_node("Buildings") as Buildings).records.filter(func(r: Dictionary) -> bool: return r["kind"] == objective["kind"]).size()
		"home":
			return 0 if (parent.get_node("Buildings") as Buildings).home.is_empty() else 1
		"settler":
			var settlers: Settlers = parent.get_node("Settlers")
			return 1 if settlers.settlers.any(func(s: Dictionary) -> bool: return s["role"] == objective["role"]) else 0
		"settlers_housed":
			return (parent.get_node("Settlers") as Settlers).housed()
		"pet_level":
			var best := 0
			for pet: Dictionary in _player.pets.pets:
				best = maxi(best, int(pet["level"]))
			return best
		"gold":
			return _player.inventory.gold
		"styles":
			return _player.styles.learned.size()
		"style":
			return 1 if objective["style"] in _player.styles.learned else 0
		"universal":
			return _player.abilities.known_universal().size()
		"wardens":
			return _player.quests.completed.filter(func(id: String) -> bool: return not QuestDB.STORY.has(id)).size()
		"achievements":
			return codex.done.size()
		"second_class":
			return 1 if _player.second_class != "" else 0
		"ego":
			return int(_player.ego.value) if _player.ego else 0
		"pact":
			var pact: Node = parent.get_node_or_null("ThePact")
			return 1 if pact and pact.get("awakened") else 0
		"flight":
			return 1 if _player.flight_unlocked else 0
		"echo_keys":
			var echoes := parent.get_node_or_null("EightEchoes") as EightEchoes
			return echoes.key_count() if echoes else 0
		"trinket":
			return 1 if _player.trinkets and not _player.trinkets.worn().is_empty() else 0
		"side_trade":
			var best := 0
			if _player.trades:
				for id: String in _player.trades.sides:
					best = maxi(best, int(_player.trades.level(id)))
			return best
		"mastery_any":
			var top := 0
			if _player.mastery:
				for key: String in _player.mastery.levels:
					top = maxi(top, int(_player.mastery.levels[key]))
			return top
	return 0


func _all_items() -> Array[Item]:
	var items: Array[Item] = []
	for item in _player.inventory.items:
		if item:
			items.append(item)
	for item: Item in _player.equipment.counted():
		items.append(item)
	return items


func _owns(item_id: String) -> bool:
	for item in _all_items():
		if item.id == item_id:
			return true
	return false


## Words for an objective, like "Defeat 10 of the Frost Wolf".
func describe(objective: Dictionary) -> String:
	if objective.has("label"):
		return objective["label"]
	match objective["type"]:
		"kill":
			return "Defeat %s" % EnemyDB.ENEMIES[objective["monster"]]["name"]
		"kill_wild":
			return "Hunt wild animals"
		"boss":
			return "Defeat %s" % BossDB.BOSSES[objective["boss"]]["name"]
		"gather":
			return "Gather %s" % GatherDB.display_name(objective["resource"])
		"caught":
			return "Catch %s" % ItemDB.ITEMS[objective["item"]]["name"]
		"craft":
			var recipe := RecipeDB.find(objective["item"])
			var made: String = recipe.get("item", recipe.get("equipment", objective["item"]))
			return "Craft %s" % ItemDB.ITEMS.get(made, {}).get("name", made.capitalize())
		"have":
			return "Gather %s" % ItemDB.ITEMS[objective["item"]]["name"]
		"own":
			return "Own %s" % ItemDB.ITEMS[objective["item"]]["name"]
		"own_set":
			return "Find a %s piece" % ItemDB.ITEM_SETS[objective["set"]]["name"]
		"level":
			return "Reach level %d" % objective["level"]
		"mastery":
			return "%s mastery" % WeaponMastery.NAMES[objective["weapon"]]
		"profession":
			return "%s level" % Professions.NAMES[objective["profession"]]
		"biome":
			return "Discover %s" % objective["name"]
		"class":
			return "Choose a class"
		"class_nodes":
			return "Learn class ranks"
		"talents":
			return "Spend talent points"
		"attribute":
			return Attributes.NAMES[objective["attribute"]]
		"abilities_known":
			return "Know abilities"
		"equip_slot":
			return "Wear %s" % ItemDB.SLOT_NAMES[objective["slot"]].to_lower()
		"equip_rarity":
			return "Wear %s gear" % ItemDB.RARITIES[objective["rarity"]]["name"].to_lower()
		"gear_level":
			return "Item level of gear worn"
		"upgrade":
			return "Upgrade level"
		"set_worn":
			return "Pieces of one set worn"
		"house_tier":
			return "House tier"
		"place":
			return "Place %s" % Buildings.KINDS[objective["kind"]].get("item", objective["kind"]).replace("_", " ")
		"home":
			return "Sleep in a bed to make a home"
		"settler":
			return "%s at home" % Settlers.ROLES[objective["role"]]["title"]
		"settlers_housed":
			return "Settlers in houses of their own"
		"pet_level":
			return "Pet level"
		"gold":
			return "Gold held"
		"wardens":
			return "Warden jobs done"
		"styles":
			return "Fighting styles known"
		"style":
			return "Learn %s" % CombatStyles.STYLES[objective["style"]]["name"]
		"universal":
			return "Universal abilities known"
		"achievements":
			return "Achievements earned"
		"second_class":
			return "Choose a second class"
		"ego":
			return "Ego"
		"pact":
			return "Take the Pact"
		"flight":
			return "Win your wings"
		"echo_keys":
			return "Echo keys won"
		"trinket":
			return "Wear a trinket"
		"side_trade":
			return "Side profession level"
		"mastery_any":
			return "Mastery of one weapon"
	return objective["type"]


static func describe_rewards(rewards: Dictionary) -> String:
	var parts: PackedStringArray = ["%d XP" % rewards["xp"], "%d gold" % rewards["gold"]]
	for entry: Array in rewards.get("items", []):
		parts.append(reward_name(entry))
	return ", ".join(parts)


## "Health Potion x2", or "Rare gear" for a piece rolled when won.
static func reward_name(entry: Array) -> String:
	if entry[0] == QuestBookDB.GEAR:
		return "%s gear" % ItemDB.RARITIES[int(entry[1])]["name"]
	return "%s x%d" % [ItemDB.ITEMS[entry[0]]["name"], entry[1]]


func _reward(quest: Dictionary) -> void:
	var rewards: Dictionary = quest["rewards"]
	_player.leveling.add_xp(int(rewards["xp"]), "quest")
	_player.inventory.add_gold(int(rewards["gold"]))
	var given: Array[Item] = []
	for entry: Array in rewards.get("items", []):
		var item: Item
		if entry[0] == QuestBookDB.GEAR:
			item = LootGenerator.make_equipment(_player.leveling.level, int(entry[1]))
		else:
			item = Item.create(entry[0], entry[1])
		given.append(item)
		if not _player.inventory.add(item):
			_player.get_parent().get_node("Loot").drop_item(item, _player.global_position)
	rewarded.emit(quest, given)
	Events.rewards_given.emit("QUEST COMPLETE", quest["title"], int(rewards["xp"]), int(rewards["gold"]), given)


func save_data() -> Dictionary:
	return {"done": done.keys(), "tracked": tracked.duplicate(), "lessons_seen": _lessons_seen.keys(), "destinations": _destinations.duplicate(true)}


func load_data(data: Dictionary) -> void:
	var destinations: Variant = data.get("destinations", {})
	_destinations = destinations.duplicate(true) if destinations is Dictionary else {}
	done.clear()
	for id: Variant in data.get("done", []):
		done[str(id)] = true
	tracked.clear()
	for id: Variant in data.get("tracked", []):
		# A quest taken out of the game (the old Heart Rift lesson) is let go.
		if not QuestBookDB.find(str(id)).is_empty():
			tracked.append(str(id))
	_lessons_seen.clear()
	for id: Variant in data.get("lessons_seen", []):
		_lessons_seen[str(id)] = true
