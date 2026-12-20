class_name DeepRecords
extends RefCounted
## The Heartdeep records board: the deepest floor each hero has reached,
## best first. The game has no online server, so the board lives on this
## computer: it keeps every character in every world played here, and the
## friends met in shared games (each brings their own deepest floor when
## they join, and takes yours home on theirs).

const PATH := "user://heartdeep_records.json"
## Entries kept, deepest first.
const KEEP := 30

static var _cache: Array = []
static var _loaded := false


## Every entry, deepest first: {"who", "world", "floor", "level", "at", "friend"}.
static func all() -> Array:
	if not _loaded:
		_loaded = true
		_cache = []
		if FileAccess.file_exists(PATH):
			var file := FileAccess.open(PATH, FileAccess.READ)
			if file:
				var parsed: Variant = JSON.parse_string(file.get_as_text())
				if parsed is Array:
					for entry: Variant in parsed:
						if entry is Dictionary and int(entry.get("floor", 0)) > 0:
							_cache.append(entry)
		_sort()
	return _cache


## Notes a hero's depth; keeps only their best per world. Returns true when
## it is a new best for them there.
static func note(who: String, world: String, reached: int, level: int = 0, friend: bool = false) -> bool:
	who = who.strip_edges().left(20)
	if who == "" or reached <= 0:
		return false
	var entries := all()
	for entry: Dictionary in entries:
		if str(entry.get("who", "")) == who and str(entry.get("world", "")) == world:
			if reached <= int(entry.get("floor", 0)):
				return false
			entry["floor"] = reached
			entry["level"] = maxi(level, int(entry.get("level", 0)))
			entry["at"] = int(Time.get_unix_time_from_system())
			_save()
			return true
	entries.append({"who": who, "world": world, "floor": reached, "level": level, "at": int(Time.get_unix_time_from_system()), "friend": friend})
	_save()
	return true


## A hero's deepest floor anywhere on this board (0 if never below).
static func best_of(who: String) -> int:
	var best := 0
	for entry: Dictionary in all():
		if str(entry.get("who", "")) == who.strip_edges().left(20):
			best = maxi(best, int(entry.get("floor", 0)))
	return best


## Where a depth would stand on the board (1 is the top).
static func place_of(reached: int) -> int:
	var place := 1
	for entry: Dictionary in all():
		if int(entry.get("floor", 0)) > reached:
			place += 1
	return place


## The name the board knows this character by, and its world's name.
static func me() -> Array[String]:
	var meta := SaveGame.get_section("meta")
	var who := str(meta.get("hero_name", "")).strip_edges()
	if who == "":
		who = str(GameSettings.player_name).strip_edges()
	if who == "":
		who = "You"
	var pair: Array[String] = [who, str(meta.get("name", "This world"))]
	return pair


static func _sort() -> void:
	_cache.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		if int(a.get("floor", 0)) != int(b.get("floor", 0)):
			return int(a.get("floor", 0)) > int(b.get("floor", 0))
		return int(a.get("at", 0)) < int(b.get("at", 0)))


static func _save() -> void:
	_sort()
	if _cache.size() > KEEP:
		_cache.resize(KEEP)
	var file := FileAccess.open(PATH, FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(_cache))
