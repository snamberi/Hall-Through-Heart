extends Node
## Saves and loads progression (autoload "SaveGame").
##
## Every world is its own save slot: a file in user://saves/ named by the
## slot id. Each system registers under a stable section name and provides
## save_data() -> Dictionary and load_data(data: Dictionary). Loading must
## tolerate missing keys, so old saves keep working as the game grows.
## The "meta" section describes the slot for the title screen.

const VERSION := 2
const AUTOSAVE_SECONDS := 30.0
## The shortest gap between two saves that were only asked for (a kill, a
## pickup): a burst of kills is written once, not once each.
const MIN_SAVE_GAP := 2.0
const DIRECTORY := "user://saves"
## Timestamped copies of each world, the newest few kept.
const BACKUPS := "user://saves/backups"
const BACKUP_EVERY := 600.0
const BACKUPS_KEPT := 5
## Where the single save lived before slots existed.
const OLD_PATH := "user://save.json"

## The game reached the disk (for the small saved tick in the corner).
signal saved

## Turn off to play without reading or writing a save file.
var enabled := true
## The file being played. Tests may point this anywhere.
var path := ""
var slot_id := ""
## Visiting another player's world (Net): only the character's own sections
## are read from and written to this save; the world sections are left as
## they were, so the guest's own world is waiting for them at home.
var guest := false
## What a character carries between worlds.
const CARRIED: Array[String] = ["character", "bonds", "trades", "leveling", "attributes", "talents", "abilities", "inventory", "equipment", "hotbar",
	"loadouts", "relics", "mastery", "styles", "professions", "ego", "codex", "chronicle", "echoes", "pact", "shadows",
	"dread_aura", "pets", "stable", "tutorial", "handbook", "quests", "quest_book", "eight_echoes", "heartdeep", "hunger", "tavern_dice", "buffs"]
## Parts of a carried section that belong to the world it was saved in (where
## a quest's place was found): a guest neither brings them into a friend's
## world nor takes the friend's home.
const HOME_ONLY_KEYS := {"quest_book": ["destinations"]}

## When the game last reached the disk (Unix seconds; 0 = not this session),
## and why the last try failed ("" when it worked).
var last_saved_at := 0.0
var last_error := ""
## The world's save could not be read when it was opened. The broken file is
## kept among the backups, and the newest backup that reads is played in its
## place ("" = nothing needed recovering); the game tells the player once.
var recovered_note := ""
var _data: Dictionary = {}
var _targets: Dictionary[String, Node] = {}
var _autosave_left := AUTOSAVE_SECONDS
var _dirty := false
var _since_save := MIN_SAVE_GAP
## Seconds of play until the next backup copy (the first save of a session
## makes one at once).
var _backup_left := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(DIRECTORY)
	DirAccess.make_dir_recursive_absolute(BACKUPS)
	_migrate_old_save()


## Every save slot, most recently played first: [{"id", "meta"}]. A slot
## whose save can't be read is listed too, with "unreadable": true, so its
## backups can be offered.
##
## Each world keeps a small summary beside its save (<id>.meta), so the list
## is read from those and not from every whole world.
func list_slots() -> Array[Dictionary]:
	_finish_write()
	var slots: Array[Dictionary] = []
	for file in DirAccess.get_files_at(DIRECTORY):
		if not file.ends_with(".json"):
			continue
		var id := file.get_basename()
		var summary: Variant = _read_summary(id)
		if summary is Dictionary:
			slots.append({"id": id, "meta": summary})
			continue
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(DIRECTORY.path_join(file)))
		if parsed is Dictionary:
			var meta: Variant = parsed.get("meta", {})
			var found: Dictionary = meta if meta is Dictionary else {}
			_write_summary(id, found)
			slots.append({"id": id, "meta": found})
		else:
			# An old summary still names the world, if there is one.
			var old: Variant = JSON.parse_string(FileAccess.get_file_as_string(_summary_path(id))) if FileAccess.file_exists(_summary_path(id)) else null
			slots.append({"id": id, "meta": old if old is Dictionary else {"name": id}, "unreadable": true})
	slots.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return float(a["meta"].get("played_at", 0)) > float(b["meta"].get("played_at", 0))
	)
	return slots


func has_slot(id: String) -> bool:
	return id != "" and FileAccess.file_exists(_slot_path(id))


## Makes a new, empty world and selects it.
func create_slot(world_name: String, difficulty: String, world_seed: int = 0, appearance: Dictionary = {}, class_id: String = "adventurer", hardcore: bool = false) -> String:
	var id := "world_%d_%d" % [int(Time.get_unix_time_from_system()), randi() % 10000]
	use_slot(id)
	_data = {"meta": {"name": world_name, "difficulty": "insane" if hardcore else difficulty, "hardcore": hardcore, "created_at": Time.get_unix_time_from_system(),
		"played_at": Time.get_unix_time_from_system(), "level": 1, "day": 1, "appearance": appearance.duplicate(), "class_id": class_id}}
	if world_seed != 0:
		_data["world"] = {"seed": world_seed}
	_write()
	return id


## Sets one thing in the current slot's meta and writes it.
func set_meta_value(key: String, value: Variant) -> void:
	if not _data.has("meta"):
		_data["meta"] = {}
	_data["meta"][key] = value
	_write()


## Selects a slot and reads it from disk.
func use_slot(id: String, as_guest: bool = false) -> void:
	_finish_write()
	guest = as_guest
	slot_id = id
	path = _slot_path(id)
	_targets.clear()
	GameSettings.set_value("last_slot", id)
	reload()


## Deletes a world with its summary and its backups.
func delete_slot(id: String) -> void:
	_finish_write()
	if id == "":
		return
	for leftover: String in [_slot_path(id), _summary_path(id), picture_path(id), _slot_path(id) + ".tmp", _slot_path(id) + ".old"]:
		if FileAccess.file_exists(leftover):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(leftover))
	for file in DirAccess.get_files_at(BACKUPS):
		if file.begins_with(id + "__"):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(BACKUPS.path_join(file)))
	if slot_id == id:
		slot_id = ""
		path = ""
		_data = {}


## Reads the save file from disk, replacing what is in memory. A save that
## can't be read is never written over: it is kept among the backups, and
## the newest backup that reads is loaded in its place.
func reload() -> void:
	_finish_write()
	_whole_next = true
	_data = {}
	recovered_note = ""
	if not enabled or path == "":
		return
	if not FileAccess.file_exists(path):
		# A save cut off between moving the old file aside and putting the
		# new one in place: whichever copy is whole is the world.
		for spare: String in [path + ".tmp", path + ".old"]:
			if FileAccess.file_exists(spare) and JSON.parse_string(FileAccess.get_file_as_string(spare)) is Dictionary:
				DirAccess.rename_absolute(ProjectSettings.globalize_path(spare), ProjectSettings.globalize_path(path))
				break
		if not FileAccess.file_exists(path):
			return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if parsed is Dictionary:
		_data = parsed
		return
	push_warning("Save file could not be read; it is kept as a backup.")
	if slot_id == "":
		return
	DirAccess.copy_absolute(ProjectSettings.globalize_path(path), ProjectSettings.globalize_path(BACKUPS.path_join("%s__%s.json" % [slot_id, _stamp() + "-unreadable"])))
	for backup: Dictionary in backups_for(slot_id):
		var copy: Variant = JSON.parse_string(FileAccess.get_file_as_string(BACKUPS.path_join(backup["file"])))
		if copy is Dictionary and not (copy as Dictionary).is_empty():
			_data = copy
			recovered_note = "Your save couldn't be read, so the backup from %s was loaded. The unreadable file is kept with the backups." % backup["when"]
			return
	recovered_note = "Your save couldn't be read and there was no backup, so the world starts fresh. The unreadable file is kept with the backups."


func has_save() -> bool:
	return not _data.is_empty()


## Seconds played in this world, saved and not yet saved.
var _unsaved_play := 0.0


func play_seconds() -> int:
	return int(get_section("meta").get("play_seconds", 0)) + int(_unsaved_play)


func get_section(section: String) -> Dictionary:
	var value: Variant = _data.get(section, {})
	return value if value is Dictionary else {}


## Registers a system and immediately hands it any saved data.
func register(section: String, target: Node) -> void:
	_targets[section] = target
	if guest and not section in CARRIED:
		# The world's own things, as its host shares them (what is built).
		var shared: Variant = Net.world.get("sections", {}).get(section) if Net.world.get("sections") is Dictionary else null
		if shared is Dictionary:
			target.load_data(shared)
		return
	if _data.has(section):
		var data := get_section(section)
		if guest and HOME_ONLY_KEYS.has(section):
			data = data.duplicate(true)
			for key: String in HOME_ONLY_KEYS[section]:
				data.erase(key)
		target.load_data(data)


## Saves soon. Safe to call many times in a row.
func request_save() -> void:
	_dirty = true


## How long the last save took, in milliseconds, and the longest since the
## count was cleared (shown in the dev panel's Perf tab).
var last_save_ms := 0.0
var worst_save_ms := 0.0


## Saves now, and waits until the file is on the disk (the pause menu's
## Save, quitting, closing the window).
func save_now() -> void:
	_timed_save(false)


## The saves that come by themselves while playing: the world is gathered
## up on this frame, but the file is written on a worker thread, so the
## game does not wait for the disk. Anything that reads or replaces the
## file first waits for that write to finish (_finish_write).
func _save_in_background() -> void:
	_timed_save(true)


func _timed_save(background: bool) -> void:
	var from := Time.get_ticks_usec()
	_save_now(background)
	if enabled and path != "":
		last_save_ms = (Time.get_ticks_usec() - from) / 1000.0
		worst_save_ms = maxf(worst_save_ms, last_save_ms)


func _save_now(background: bool) -> void:
	_finish_write()
	_dirty = false
	_autosave_left = AUTOSAVE_SECONDS
	_since_save = 0.0
	if not enabled or path == "":
		return
	_data["version"] = VERSION
	for section in _targets:
		if guest and not section in CARRIED:
			continue
		if is_instance_valid(_targets[section]):
			var fresh: Dictionary = _targets[section].save_data()
			if guest and HOME_ONLY_KEYS.has(section):
				# Keep what belongs to the guest's own world as it was at home.
				var home := get_section(section)
				for key: String in HOME_ONLY_KEYS[section]:
					if home.has(key):
						fresh[key] = home[key]
					else:
						fresh.erase(key)
			_data[section] = fresh
	# Keep the slot's summary up to date for the save list.
	var meta := get_section("meta")
	meta["played_at"] = Time.get_unix_time_from_system()
	meta["level"] = int(get_section("leveling").get("level", meta.get("level", 1)))
	if not guest:
		meta["day"] = int(get_section("world").get("day", meta.get("day", 1)))
	meta["class"] = str(get_section("character").get("class_id", "adventurer"))
	meta["play_seconds"] = int(meta.get("play_seconds", 0)) + int(_unsaved_play)
	_unsaved_play -= floorf(_unsaved_play)
	_data["meta"] = meta
	if background:
		_write_in_background()
		return
	_write()
	_backup_if_due()


## Every BACKUP_EVERY seconds, once a save has gone in whole.
func _backup_if_due() -> void:
	if _backup_left <= 0.0 and slot_id != "" and last_error == "":
		_backup_left = BACKUP_EVERY
		make_backup()


## Copies the world's save to a timestamped backup and keeps only the
## newest BACKUPS_KEPT of them.
func make_backup() -> void:
	_finish_write()
	if slot_id == "" or not FileAccess.file_exists(path):
		return
	var copy := BACKUPS.path_join("%s__%s.json" % [slot_id, _stamp()])
	DirAccess.copy_absolute(ProjectSettings.globalize_path(path), ProjectSettings.globalize_path(copy))
	var old := backups_for(slot_id)
	for index in range(BACKUPS_KEPT, old.size()):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(BACKUPS.path_join(old[index]["file"])))


## How many backups a world has, without reading them.
func backup_count(id: String) -> int:
	var count := 0
	for file in DirAccess.get_files_at(BACKUPS):
		if file.begins_with(id + "__") and file.ends_with(".json"):
			count += 1
	return count


## A world's backups, newest first: [{"file", "when", "level", "day",
## "unreadable"}]. "when" reads like "2026-12-19 14:30", with a note in
## brackets for a copy kept before a restore or a file that couldn't be read.
func backups_for(id: String) -> Array[Dictionary]:
	_finish_write()
	var out: Array[Dictionary] = []
	for file in DirAccess.get_files_at(BACKUPS):
		if not file.begins_with(id + "__") or not file.ends_with(".json"):
			continue
		var stamp := file.trim_prefix(id + "__").trim_suffix(".json")
		var meta := {}
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(BACKUPS.path_join(file)))
		if parsed is Dictionary and parsed.get("meta") is Dictionary:
			meta = parsed["meta"]
		out.append({"file": file, "when": backup_when(stamp), "stamp": stamp, "level": int(meta.get("level", 1)), "day": int(meta.get("day", 1)),
			"unreadable": not parsed is Dictionary})
	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return str(a["stamp"]) > str(b["stamp"]))
	return out


## Notes a backup's name can end with, and how they read.
const BACKUP_NOTES := {"-before-restore": "before restore", "-unreadable": "couldn't be read"}


## "2026-12-19_14-30-05-before-restore" -> "2026-12-19 14:30 (before restore)".
static func backup_when(stamp: String) -> String:
	var note := ""
	for ending: String in BACKUP_NOTES:
		if stamp.ends_with(ending):
			note = "  (%s)" % BACKUP_NOTES[ending]
			stamp = stamp.trim_suffix(ending)
	var date := stamp.get_slice("_", 0)
	var clock := stamp.get_slice("_", 1).replace("-", ":") if stamp.contains("_") else ""
	if clock.length() > 5:
		clock = clock.substr(0, 5)
	return ("%s %s" % [date, clock]).strip_edges() + note


## Puts a backup back in place of the world's save (the save being
## replaced is itself kept as a backup first).
func restore_backup(id: String, file: String) -> bool:
	_finish_write()
	var source := BACKUPS.path_join(file)
	if not FileAccess.file_exists(source):
		return false
	var restored: Variant = JSON.parse_string(FileAccess.get_file_as_string(source))
	if not restored is Dictionary:
		return false
	var target := _slot_path(id)
	if FileAccess.file_exists(target):
		DirAccess.copy_absolute(ProjectSettings.globalize_path(target), ProjectSettings.globalize_path(BACKUPS.path_join("%s__%s.json" % [id, _stamp() + "-before-restore"])))
	DirAccess.copy_absolute(ProjectSettings.globalize_path(source), ProjectSettings.globalize_path(target))
	var meta: Variant = (restored as Dictionary).get("meta", {})
	_write_summary(id, meta if meta is Dictionary else {})
	if slot_id == id:
		reload()
	return true


## Empties the current slot (used by tests and by starting over in place).
func delete_save() -> void:
	_finish_write()
	_data = {}
	_targets.clear()
	_dirty = false
	if path != "" and FileAccess.file_exists(path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	if slot_id != "" and FileAccess.file_exists(_summary_path(slot_id)):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(_summary_path(slot_id)))


func _process(delta: float) -> void:
	if _targets.is_empty():
		return
	if not get_tree().paused:
		_unsaved_play += delta
	_backup_left -= delta
	_autosave_left -= delta
	_since_save += delta
	if _write_task >= 0 and WorkerThreadPool.is_task_completed(_write_task):
		_finish_write()
	if (_dirty and _since_save >= MIN_SAVE_GAP) or _autosave_left <= 0.0:
		# The 30-second save writes every part afresh; the ones between reuse
		# the text of parts that have not changed.
		_whole_next = _whole_next or _autosave_left <= 0.0
		_save_in_background()


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST and not _targets.is_empty():
		save_now()
	elif what == NOTIFICATION_EXIT_TREE:
		# A write still under way finishes before the game closes.
		_finish_write()


## Writes the world to a spare file first and only then puts it in place of
## the old save, so a crash or a full disk mid-save leaves the old save whole.
func _write() -> void:
	_finish_write()
	_after_write(_write_file(path, JSON.stringify(_data, "", false), _summary_id(), get_section("meta").duplicate(true)))


## The same write, on a worker thread. The text is made here, from the
## world as it is this frame; only the disk work happens on the thread.
var _write_task := -1
var _write_result := ""


func _write_in_background() -> void:
	_finish_write()
	var target := path
	# Written compact and in the order the game keeps it: tabs and sorted
	# keys made the file much bigger and the save slower. Read back, the
	# data is the same.
	var text := _compose_text(_whole_next)
	_whole_next = false
	var summary_id := _summary_id()
	var meta := get_section("meta").duplicate(true)
	_write_result = ""
	_write_task = WorkerThreadPool.add_task(func() -> void:
		_write_result = _write_file(target, text, summary_id, meta), false, "Saving the world")


## Save only what changed: each part of the world (the bag, the buildings,
## the map...) is turned into text on its own, and a part whose contents
## are the same as at the last save (the same hash) reuses that text, so a
## save after picking up a stone does not write out every building again.
## Every 30 seconds the whole world is written afresh. Read back, the file
## is the same as one written in one go.
var _part_texts: Dictionary = {}
var _part_hashes: Dictionary = {}
var _whole_next := true


func _compose_text(whole: bool) -> String:
	if whole:
		_part_texts.clear()
		_part_hashes.clear()
	var pieces := PackedStringArray()
	for key: Variant in _data:
		var value: Variant = _data[key]
		var name := str(key)
		var fingerprint := hash(value)
		if not _part_texts.has(name) or int(_part_hashes[name]) != fingerprint:
			_part_texts[name] = JSON.stringify(value, "", false)
			_part_hashes[name] = fingerprint
		pieces.append(JSON.stringify(name) + ":" + str(_part_texts[name]))
	for name: Variant in _part_texts.keys():
		if not _data.has(name):
			_part_texts.erase(name)
			_part_hashes.erase(name)
	return "{" + ",".join(pieces) + "}"


## Waits for a write on the worker thread, if one is under way, and takes
## in how it went.
func _finish_write() -> void:
	if _write_task < 0:
		return
	WorkerThreadPool.wait_for_task_completion(_write_task)
	_write_task = -1
	_after_write(_write_result)
	_backup_if_due()


## The slot whose summary is written beside its save ("" for none).
func _summary_id() -> String:
	return slot_id if slot_id != "" and path == _slot_path(slot_id) else ""


func _after_write(problem: String) -> void:
	if problem != "":
		last_error = problem
		push_warning(last_error)
		return
	last_error = ""
	last_saved_at = Time.get_unix_time_from_system()
	saved.emit()


## The disk work of a save: safe on a worker thread (it touches nothing in
## the game). Returns what went wrong, or "".
func _write_file(target: String, text: String, summary_id: String, meta: Dictionary) -> String:
	var spare := target + ".tmp"
	var file := FileAccess.open(spare, FileAccess.WRITE)
	if file == null:
		return "Could not write the save file (%s)." % error_string(FileAccess.get_open_error())
	file.store_string(text)
	var problem := file.get_error()
	file.close()
	if problem != OK:
		DirAccess.remove_absolute(ProjectSettings.globalize_path(spare))
		return "Could not write the save file (%s)." % error_string(problem)
	var error := DirAccess.rename_absolute(ProjectSettings.globalize_path(spare), ProjectSettings.globalize_path(target))
	if error != OK and FileAccess.file_exists(target):
		# Where a file can't be renamed over another, set the old one aside
		# first and put it back if the new one still won't go in.
		var old := target + ".old"
		if FileAccess.file_exists(old):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(old))
		if DirAccess.rename_absolute(ProjectSettings.globalize_path(target), ProjectSettings.globalize_path(old)) == OK:
			error = DirAccess.rename_absolute(ProjectSettings.globalize_path(spare), ProjectSettings.globalize_path(target))
			if error == OK:
				DirAccess.remove_absolute(ProjectSettings.globalize_path(old))
			else:
				DirAccess.rename_absolute(ProjectSettings.globalize_path(old), ProjectSettings.globalize_path(target))
	if error != OK:
		return "Could not put the new save in place (%s)." % error_string(error)
	if summary_id != "":
		_write_summary(summary_id, meta)
	return ""


func _slot_path(id: String) -> String:
	return DIRECTORY.path_join(id + ".json")


## Where a world's picture for the save list is kept (WorldPicture).
func picture_path(id: String) -> String:
	return DIRECTORY.path_join(id + ".png")


func _summary_path(id: String) -> String:
	return DIRECTORY.path_join(id + ".meta")


## The world's summary, if it is there and no older than its save.
func _read_summary(id: String) -> Variant:
	var summary := _summary_path(id)
	if not FileAccess.file_exists(summary):
		return null
	if FileAccess.get_modified_time(_slot_path(id)) > FileAccess.get_modified_time(summary):
		return null
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(summary))
	return parsed if parsed is Dictionary else null


func _write_summary(id: String, meta: Dictionary) -> void:
	var file := FileAccess.open(_summary_path(id), FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(meta))


## Now, as a backup's name: 2026-12-19_14-30-05.
static func _stamp() -> String:
	return Time.get_datetime_string_from_system().replace(":", "-").replace("T", "_")


## Turns the save from before slots existed into the first slot.
func _migrate_old_save() -> void:
	if not FileAccess.file_exists(OLD_PATH):
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(OLD_PATH))
	if parsed is Dictionary and not parsed.is_empty():
		var data: Dictionary = parsed
		data["meta"] = {"name": "My World", "difficulty": "normal", "played_at": Time.get_unix_time_from_system(),
			"level": int(data.get("leveling", {}).get("level", 1))}
		var file := FileAccess.open(_slot_path("world_migrated"), FileAccess.WRITE)
		if file:
			file.store_string(JSON.stringify(data, "\t"))
			if GameSettings.last_slot == "":
				GameSettings.set_value("last_slot", "world_migrated")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(OLD_PATH))
