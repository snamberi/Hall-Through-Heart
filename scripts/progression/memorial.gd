class_name Memorial
extends RefCounted
## The hardcore memorial: when a hardcore hero falls, their world ends with
## them, but their name goes on a wall on the title screen (under Your
## Worlds): who they were, how far they got, and what killed them. Kept on
## this computer, newest first.

const PATH := "user://memorial.json"
const KEEP := 100


## Every fallen hero, newest first: {"name", "world", "level", "day",
## "race", "class", "killer", "recap", "at"}.
static func all() -> Array:
	if not FileAccess.file_exists(PATH):
		return []
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(PATH))
	var found: Array = []
	if parsed is Array:
		for entry: Variant in parsed:
			if entry is Dictionary:
				found.append(entry)
	return found


## Carves a fallen hardcore hero into the wall.
static func remember(player: Player, day: int) -> void:
	var meta := SaveGame.get_section("meta")
	var hero := str(meta.get("hero_name", "")).strip_edges()
	if hero == "":
		hero = str(GameSettings.player_name).strip_edges()
	if hero == "":
		hero = "A nameless hero"
	var killer := "something unseen"
	if not player.harm_log.is_empty():
		killer = str(player.harm_log.back()[1])
	elif player.last_harm != "" and player.last_harm != "blow":
		killer = player.last_harm
	var entry := {"name": hero.left(20), "world": str(meta.get("name", "a world")), "level": player.leveling.level, "day": day,
		"race": str(Appearance.RACES.get(player.race(), Appearance.RACES["human"])["name"]),
		"class": str(HeroClasses.CLASSES.get(player.class_id, HeroClasses.CLASSES["adventurer"])["name"]),
		"killer": killer, "recap": player.death_recap(), "at": int(Time.get_unix_time_from_system())}
	var entries := all()
	entries.push_front(entry)
	if entries.size() > KEEP:
		entries.resize(KEEP)
	var file := FileAccess.open(PATH, FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify(entries))


## One line for a fallen hero on the wall.
static func line_for(entry: Dictionary) -> String:
	var when := Time.get_date_string_from_unix_time(int(entry.get("at", 0)))
	return "%s, %s %s, level %d  ·  fell on day %d of %s to %s  ·  %s" % [entry.get("name", "?"), entry.get("race", ""), entry.get("class", ""),
		int(entry.get("level", 1)), int(entry.get("day", 1)), entry.get("world", "a world"), entry.get("killer", "something unseen"), when]
