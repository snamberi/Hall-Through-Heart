class_name ClanLedger
extends RefCounted
## The clans of one world (or server): who founded each, who belongs, how
## much experience each member has given it, its level and the upgrades
## bought with its levels. Kept by whoever runs the world: the host's game,
## a dedicated server, or a lone player's own game. Membership is by name
## and stays until the member leaves or the founder casts them out, even
## while they are away from the world.

const MAX_LEVEL := 50
const MAX_MEMBERS := 30
const TAG_LETTERS := "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
const COLOURS: Array[String] = ["b83a3a", "c8902e", "4a86c0", "3a8a4a", "8a4ac0", "d0d0c8", "2a2a30", "e07a2a"]
## What a clan's levels buy: each rank costs one upgrade point.
## stat, kind of modifier, per rank, most ranks.
const UPGRADES := {
	"might": {"name": "Might", "text": "+2% damage per rank", "stat": "physical_damage", "kind": "percent", "per": 0.02, "max": 10},
	"vigor": {"name": "Vigour", "text": "+2% maximum HP per rank", "stat": "max_health", "kind": "percent", "per": 0.02, "max": 10},
	"fortune": {"name": "Fortune", "text": "+4% gold found per rank", "stat": "gold_find", "kind": "flat", "per": 0.04, "max": 10},
	"wisdom": {"name": "Wisdom", "text": "+2% experience per rank", "stat": "xp_gain", "kind": "flat", "per": 0.02, "max": 10},
	"warding": {"name": "Warding", "text": "+3% armour per rank", "stat": "armor", "kind": "percent", "per": 0.03, "max": 10},
	"plunder": {"name": "Plunder", "text": "+2% magic find per rank", "stat": "magic_find", "kind": "flat", "per": 0.02, "max": 10},
	"swiftness": {"name": "Swiftness", "text": "+1% movement speed per rank", "stat": "move_speed", "kind": "percent", "per": 0.01, "max": 5},
	"arcana": {"name": "Arcana", "text": "+2% magic power per rank", "stat": "magic_power", "kind": "percent", "per": 0.02, "max": 10},
}

## id -> {"id", "name", "tag", "motto", "colour", "leader", "founded", "level",
## "xp", "upgrades": {id: rank}, "members": {name: {"power", "given", "level", "joined"}}}
var clans: Dictionary = {}
var _next := 1


func load_data(data: Dictionary) -> void:
	clans = (data.get("clans", {}) as Dictionary).duplicate(true) if data.get("clans") is Dictionary else {}
	_next = int(data.get("next", 1))
	for id: String in clans:
		_next = maxi(_next, int(id) + 1)


func save_data() -> Dictionary:
	return {"clans": clans.duplicate(true), "next": _next}


static func xp_required(level: int) -> int:
	return roundi(400.0 * pow(level, 1.5))


## The clan a name belongs to ("" if none).
func clan_of(who: String) -> String:
	for id: String in clans:
		if (clans[id]["members"] as Dictionary).has(who):
			return id
	return ""


## Upgrade points a clan has to spend: one a level, less what is bought.
static func points_left(clan: Dictionary) -> int:
	var spent := 0
	for id: String in clan.get("upgrades", {}):
		spent += int(clan["upgrades"][id])
	return int(clan.get("level", 1)) - 1 - spent


## Everyone's power together.
static func power_of(clan: Dictionary) -> int:
	var total := 0
	for who: String in clan.get("members", {}):
		total += int(clan["members"][who].get("power", 0))
	return total


## Clans by power, strongest first: [{"id", "power"}].
func rankings() -> Array:
	var list: Array = []
	for id: String in clans:
		list.append({"id": id, "power": power_of(clans[id])})
	list.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a["power"]) > int(b["power"]))
	return list


## The stat modifiers a clan's upgrades give its members.
static func modifiers(clan: Dictionary) -> Dictionary:
	var mods := {}
	for id: String in clan.get("upgrades", {}):
		if not UPGRADES.has(id):
			continue
		var up: Dictionary = UPGRADES[id]
		mods[up["stat"]] = {up["kind"]: float(up["per"]) * int(clan["upgrades"][id])}
	return mods


## Carries out a request from `who`. Returns "" when done, else why not.
func handle(op: Dictionary, who: String, day: int = 1) -> String:
	var mine := clan_of(who)
	match str(op.get("op", "")):
		"create":
			if mine != "":
				return "You already belong to a clan."
			var name := str(op.get("name", "")).strip_edges().left(24)
			var tag := str(op.get("tag", "")).strip_edges().to_upper().left(4)
			if name.length() < 3:
				return "A clan's name needs at least 3 letters."
			if tag.length() < 2 or not _is_tag(tag):
				return "A tag is 2 to 4 letters or numbers."
			for id: String in clans:
				if str(clans[id]["name"]).to_lower() == name.to_lower():
					return "There is already a clan called %s." % name
				if str(clans[id]["tag"]) == tag:
					return "The tag [%s] is taken." % tag
			var colour := str(op.get("colour", COLOURS[0]))
			if not colour in COLOURS:
				colour = COLOURS[0]
			var id := str(_next)
			_next += 1
			clans[id] = {"id": id, "name": name, "tag": tag, "motto": str(op.get("motto", "")).left(60), "colour": colour,
				"banner": ClanBanner.normalize(op.get("banner", {"colour": colour})),
				"leader": who, "founded": day, "level": 1, "xp": 0, "upgrades": {}, "members": {}}
			_add_member(id, who, op, day)
			return ""
		"join":
			var id := str(op.get("id", ""))
			if mine != "":
				return "Leave your clan first."
			if not clans.has(id):
				return "That clan is gone."
			if (clans[id]["members"] as Dictionary).size() >= MAX_MEMBERS:
				return "That clan is full."
			_add_member(id, who, op, day)
			return ""
		"leave":
			if mine == "":
				return "You are not in a clan."
			_remove_member(mine, who)
			return ""
		"kick":
			var target := str(op.get("name", ""))
			if mine == "" or clans[mine]["leader"] != who:
				return "Only the clan's founder can cast someone out."
			if target == who or not (clans[mine]["members"] as Dictionary).has(target):
				return "They are not in your clan."
			_remove_member(mine, target)
			return ""
		"xp":
			if mine == "":
				return ""
			var amount := clampi(int(op.get("n", 0)), 0, 100000)
			var clan: Dictionary = clans[mine]
			clan["members"][who]["given"] = int(clan["members"][who].get("given", 0)) + amount
			clan["xp"] = int(clan["xp"]) + amount
			while int(clan["level"]) < MAX_LEVEL and int(clan["xp"]) >= xp_required(int(clan["level"])):
				clan["xp"] = int(clan["xp"]) - xp_required(int(clan["level"]))
				clan["level"] = int(clan["level"]) + 1
			if int(clan["level"]) >= MAX_LEVEL:
				clan["xp"] = 0
			return ""
		"power":
			if mine == "":
				return ""
			var member: Dictionary = clans[mine]["members"][who]
			member["power"] = maxi(int(op.get("power", 0)), 0)
			member["level"] = maxi(int(op.get("level", 1)), 1)
			member["title"] = str(op.get("title", "")).left(32)
			return ""
		"upgrade":
			var up := str(op.get("u", ""))
			if mine == "" or clans[mine]["leader"] != who:
				return "Only the clan's founder spends its upgrade points."
			if not UPGRADES.has(up):
				return "No such upgrade."
			var clan: Dictionary = clans[mine]
			if points_left(clan) <= 0:
				return "No upgrade points left: the clan earns one each level."
			var rank := int(clan["upgrades"].get(up, 0))
			if rank >= int(UPGRADES[up]["max"]):
				return "%s is at its highest rank." % UPGRADES[up]["name"]
			clan["upgrades"][up] = rank + 1
			return ""
		"banner":
			if mine == "" or clans[mine]["leader"] != who:
				return "Only the founder can change the banner."
			clans[mine]["banner"] = ClanBanner.normalize(op.get("banner", {}))
			clans[mine]["colour"] = ClanBanner.COLOURS[clans[mine]["banner"]["field"]]
			return ""
		"motto":
			if mine == "" or clans[mine]["leader"] != who:
				return "Only the founder can change the motto."
			clans[mine]["motto"] = str(op.get("motto", "")).left(60)
			return ""
	return "Unknown request."


func _add_member(id: String, who: String, op: Dictionary, day: int) -> void:
	clans[id]["members"][who] = {"power": maxi(int(op.get("power", 0)), 0), "level": maxi(int(op.get("level", 1)), 1),
		"given": 0, "joined": day, "title": str(op.get("title", "")).left(32)}


## Takes a member out. A founder who leaves hands the clan to the member who
## gave it most; a clan left empty is gone.
func _remove_member(id: String, who: String) -> void:
	var clan: Dictionary = clans[id]
	(clan["members"] as Dictionary).erase(who)
	if (clan["members"] as Dictionary).is_empty():
		clans.erase(id)
		return
	if clan["leader"] == who:
		var best := ""
		for other: String in clan["members"]:
			if best == "" or int(clan["members"][other].get("given", 0)) > int(clan["members"][best].get("given", 0)):
				best = other
		clan["leader"] = best


static func _is_tag(tag: String) -> bool:
	for letter in tag:
		if not letter in TAG_LETTERS:
			return false
	return true
