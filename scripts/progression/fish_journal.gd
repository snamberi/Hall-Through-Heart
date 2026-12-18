class_name FishJournal
extends RefCounted
## The Fishing Journal: every fish there is, on pages, kept in the Codex.
## The everyday fish come from GatherDB.FISH by skill; the rare ones below
## only bite in their own weather, at their own hour, or in their own kind
## of water. Catching every fish on a page earns that page's reward (an
## achievement "journal_<page>" in Codex.ACHIEVEMENTS, whose goal is the
## page's size).

## The pages, in order. "fish" lists item ids.
const PAGES: Array[Dictionary] = [
	{"id": "common", "name": "Common Catches", "text": "Everyday fish of the shallows, lakes and rivers.",
		"fish": ["minnow", "perch", "trout", "pike", "salmon"]},
	{"id": "prized", "name": "Prized Catches", "text": "Fish worth the long wait at the water.",
		"fish": ["eel", "catfish", "glowfin", "golden_carp"]},
	{"id": "weather", "name": "Fair and Foul", "text": "Fish that only rise in certain weather.",
		"fish": ["rain_loach", "rimefin", "stormscale", "cinder_gar"]},
	{"id": "hours", "name": "By the Hour", "text": "Fish that keep their own hours.",
		"fish": ["dawn_dace", "sunfish", "moonfish", "blood_koi"]},
	{"id": "waters", "name": "Strange Waters", "text": "Fish found only in one kind of water.",
		"fish": ["riverrunner", "bog_gulper", "blindfish", "abyssal_angler"]},
]

## The rare fish and when they bite. Any of the listed values is enough:
##   level     fishing level needed      weather   Atmosphere weathers
##   phase     DayNight phases           blood_moon  only under a blood moon
##   river     only in a river            deep      only in deep, still water
##   cave      only in water underground  shore     land types beside the water
##   hint      the journal's word on where to look
const RARE := {
	"rain_loach": {"level": 5, "weather": ["Rain", "Thunderstorm"], "hint": "Rises when it rains."},
	"rimefin": {"level": 15, "weather": ["Snowfall", "Blizzard"], "hint": "Bites while snow is falling."},
	"stormscale": {"level": 20, "weather": ["Thunderstorm"], "hint": "Only comes up in a thunderstorm."},
	"cinder_gar": {"level": 25, "weather": ["Ashfall", "Ash storm"], "hint": "Bites when ash falls on the water."},
	"dawn_dace": {"level": 8, "phase": ["Dawn"], "hint": "Feeds at dawn."},
	"sunfish": {"level": 12, "phase": ["Midday"], "hint": "Basks near the top at midday."},
	"moonfish": {"level": 22, "phase": ["Night"], "hint": "Only bites at night."},
	"blood_koi": {"level": 30, "blood_moon": true, "hint": "Rises under a blood moon."},
	"riverrunner": {"level": 10, "river": true, "hint": "Lives only in running rivers."},
	"bog_gulper": {"level": 18, "shore": [TerrainTiles.Type.BOG, TerrainTiles.Type.TAR], "hint": "Lurks in water beside a bog or tar pits."},
	"blindfish": {"level": 28, "cave": true, "hint": "Found only in water underground."},
	"abyssal_angler": {"level": 40, "deep": true, "hint": "Waits in deep lakes and the open sea, not in rivers."},
}
## The chance a bite is one of the rare fish when one could bite here, more
## for each perfect hook and on a teeming shoal.
const RARE_CHANCE := 0.12
const RARE_PERFECT := 0.04
const RARE_TEEMING := 0.06
## How far around the float the bank is looked at, in tiles.
const SHORE_REACH := 3


## Every fish in the journal, page by page.
static func all_fish() -> Array[String]:
	var result: Array[String] = []
	for page: Dictionary in PAGES:
		for id: String in page["fish"]:
			result.append(id)
	return result


static func page(id: String) -> Dictionary:
	for entry: Dictionary in PAGES:
		if entry["id"] == id:
			return entry
	return {}


## The achievement that pays for a finished page.
static func achievement_id(page_id: String) -> String:
	return "journal_" + page_id


## The page a fish is on ("" if none).
static func page_of(fish_id: String) -> String:
	for entry: Dictionary in PAGES:
		if fish_id in entry["fish"]:
			return entry["id"]
	return ""


static func is_rare(fish_id: String) -> bool:
	return RARE.has(fish_id)


## The fishing level a fish needs.
static func level_of(fish_id: String) -> int:
	if RARE.has(fish_id):
		return int(RARE[fish_id]["level"])
	for fish: Array in GatherDB.FISH:
		if fish[0] == fish_id:
			return int(fish[1])
	return 1


## Where to look for a fish, for the journal.
static func hint(fish_id: String) -> String:
	if RARE.has(fish_id):
		return RARE[fish_id]["hint"]
	if fish_id == "golden_carp":
		return "Bites anywhere, very rarely. Shoals and perfect hooks help."
	return "Bites in any water once you are skilled enough."


## How many of a page's fish have been caught.
static func caught_on(page_id: String, caught: Dictionary) -> int:
	var count := 0
	for id: String in page(page_id).get("fish", []):
		if int(caught.get(id, 0)) > 0:
			count += 1
	return count


## What the water at `at` is like, for the rare fish: the weather and hour
## where the player stands, and the water itself.
static func place_at(player: Player, at: Vector2) -> Dictionary:
	var place := {"weather": Atmosphere.weather, "phase": "", "blood_moon": false, "river": false, "deep": false, "cave": player.indoors, "shore": {}}
	var terrain := player.fishing_terrain_at(at)
	place["deep"] = terrain == TerrainTiles.Type.DEEP_WATER
	if player.indoors:
		place["weather"] = ""
		return place
	var day_night: DayNight = player.get_parent().get_node_or_null("DayNight")
	if day_night:
		place["phase"] = day_night.phase()
		place["blood_moon"] = DayNight.blood_moon and day_night.is_night()
	var world: World = player.get_parent().get_node_or_null("World")
	if world == null or world.generator == null:
		return place
	var cell := world.world_to_cell(at)
	place["river"] = world.generator.is_river(cell)
	var shore := {}
	for dy in range(-SHORE_REACH, SHORE_REACH + 1):
		for dx in range(-SHORE_REACH, SHORE_REACH + 1):
			var tile := world.generator.tile_type_at(cell + Vector2i(dx, dy))
			if not TerrainTiles.is_water(tile):
				shore[tile] = true
	place["shore"] = shore
	return place


## Whether a rare fish could bite in a place (its level aside).
static func bites_here(fish_id: String, place: Dictionary) -> bool:
	var data: Dictionary = RARE[fish_id]
	if data.has("weather") and not place.get("weather", "") in data["weather"]:
		return false
	if data.has("phase") and not place.get("phase", "") in data["phase"]:
		return false
	if data.get("blood_moon", false) and not place.get("blood_moon", false):
		return false
	if data.get("river", false) and not place.get("river", false):
		return false
	if data.get("deep", false) and (not place.get("deep", false) or place.get("river", false) or place.get("cave", false)):
		return false
	if data.get("cave", false) and not place.get("cave", false):
		return false
	if data.has("shore"):
		var shore: Dictionary = place.get("shore", {})
		if not (data["shore"] as Array).any(func(tile: int) -> bool: return shore.has(tile)):
			return false
	return true


## The weather and hour where the player stands, without the water: what
## the heads-up looks at to say which rare fish are biting now.
static func sky_at(player: Player) -> Dictionary:
	var place := {"weather": Atmosphere.weather, "phase": "", "blood_moon": false, "river": false, "deep": false, "cave": player.indoors, "shore": {}}
	if player.indoors:
		place["weather"] = ""
		return place
	var day_night: DayNight = player.get_parent().get_node_or_null("DayNight") if player.get_parent() else null
	if day_night:
		place["phase"] = day_night.phase()
		place["blood_moon"] = DayNight.blood_moon and day_night.is_night()
	return place


## Whether a rare fish keeps to a time (weather, hour or blood moon) rather
## than to one kind of water.
static func is_timed(fish_id: String) -> bool:
	var data: Dictionary = RARE.get(fish_id, {})
	return data.has("weather") or data.has("phase") or data.get("blood_moon", false)


## The timed rare fish biting now, in any water, for this much skill.
static func timed_now(place: Dictionary, skill: int) -> Array[String]:
	var result: Array[String] = []
	for id: String in rare_here(place, skill):
		if is_timed(id):
			result.append(id)
	return result


## "Stormscale", "Rain Loach and Rimefin", "A, B and C".
static func names_of(ids: Array) -> String:
	var names: PackedStringArray = []
	for id: String in ids:
		names.append(str(ItemDB.ITEMS.get(id, {}).get("name", id)))
	if names.size() <= 1:
		return "".join(names)
	return ", ".join(names.slice(0, names.size() - 1)) + " and " + names[names.size() - 1]


## The rare fish that could take the hook here for this much skill.
static func rare_here(place: Dictionary, skill: int) -> Array[String]:
	var result: Array[String] = []
	for id: String in RARE:
		if skill >= int(RARE[id]["level"]) and bites_here(id, place):
			result.append(id)
	return result


## A rare fish for this bite, or "" for an ordinary one.
static func roll_rare(place: Dictionary, skill: int, perfects: int, teeming: bool) -> String:
	var options := rare_here(place, skill)
	if options.is_empty():
		return ""
	if randf() >= RARE_CHANCE + RARE_PERFECT * perfects + (RARE_TEEMING if teeming else 0.0):
		return ""
	return options[randi() % options.size()]
