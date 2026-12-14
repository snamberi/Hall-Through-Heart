class_name TitleBook
extends RefCounted
## Every title a character can earn and wear: the ones achievements give
## (Codex), and titles for levels and the grind's milestones, power,
## mastering a profession or a skill, founding or raising a clan, and
## fighting beside a party. Each has a tier (common .. mythic, by how hard
## it is to earn) and a small bonus while it is worn, of a kind that fits
## how it was won. One is worn at a time (Codex.title); it shows beside the
## name on the hub and the HUD, and over the player's head.

## The bonus each kind of title gives per tier (tier 0 gives 1x, 5 gives 6x).
const BONUS := {
	"combat": ["physical_damage", "percent", 0.01],
	"hardy": ["max_health", "percent", 0.01],
	"road": ["move_speed", "percent", 0.008],
	"craft": ["gold_find", "flat", 0.02],
	"lore": ["magic_power", "percent", 0.01],
	"sharp": ["critical_chance", "flat", 0.004],
	"lucky": ["magic_find", "flat", 0.02],
	"guard": ["armor", "percent", 0.015],
}
const KIND_NAMES := {"combat": "damage", "hardy": "maximum HP", "road": "movement speed", "craft": "gold found",
	"lore": "magic power", "sharp": "critical chance", "lucky": "magic find", "guard": "armour"}
## Which bonus an achievement title gives, by the counter it watches.
const STAT_KINDS := {
	"kills": "combat", "champions": "combat", "bosses": "combat", "boss_kinds": "combat", "named": "sharp", "parries": "guard",
	"silenced": "sharp", "off_guard": "sharp", "gates": "combat", "monarchs": "combat", "dungeons": "guard", "bounties": "sharp",
	"raids": "guard", "biomes": "road", "escorts": "road", "heartroots": "lore", "oaths_kept": "hardy", "evolutions": "hardy",
	"devoured": "lore", "names_given": "lore", "citizens": "lore", "awakened": "lore", "job_changed": "lore", "treaties": "lucky",
	"fish": "lucky", "crafted": "craft", "manors": "craft", "harvests": "craft", "level": "hardy", "foundlings_saved": "road",
	"promise_known": "lore", "heartdeep": "combat",
}
const LEVELS := [[50, "the Blooded", 0], [100, "the Seasoned", 1], [250, "the Tested", 1], [475, "the Warden", 2],
	[725, "the Awakened", 3], [975, "the Heartbound", 4], [1200, "the Last Beat", 5]]
## The "Master Miner"-style title comes at this profession level (the old
## cap); the "of Renown" one at the profession's own cap.
const TRADE_MASTER := 30
const POWERS := [[1000, "the Mighty", 1], [3000, "the Formidable", 2], [8000, "the Heroic", 3], [20000, "the Legendary", 4], [50000, "the Mythic", 5]]

static var _all: Array = []


## Every title: {"id", "title", "source", "text", "tier", "kind", "check": [what, value...]}.
static func all() -> Array:
	if not _all.is_empty():
		return _all
	var seen := {}
	for achievement: Dictionary in Codex.ACHIEVEMENTS:
		if not achievement.has("title") or seen.has(achievement["title"]):
			continue
		seen[achievement["title"]] = true
		var gold := int(achievement.get("gold", 100))
		var tier := 0 if gold < 200 else 1 if gold < 400 else 2 if gold < 800 else 3 if gold < 1500 else 4 if gold < 3000 else 5
		_all.append({"id": "a_" + str(achievement["id"]), "title": achievement["title"], "source": "Achievement: " + str(achievement["name"]),
			"text": achievement["text"], "tier": tier, "kind": STAT_KINDS.get(achievement.get("stat", ""), "lucky"),
			"check": ["achievement", achievement["title"], achievement]})
	for entry: Array in LEVELS:
		_all.append({"id": "lv_%d" % entry[0], "title": entry[1], "source": "Level", "text": "Reach level %d." % entry[0],
			"tier": entry[2], "kind": "hardy", "check": ["level", entry[0]]})
	# A title at each of the grind's milestones (MilestoneRewards, 300-600).
	for reward: Dictionary in MilestoneRewards.of_kind("title"):
		_all.append({"id": "ms_%d" % int(reward["level"]), "title": reward["key"], "source": "Milestone",
			"text": "Reach level %d." % int(reward["level"]), "tier": int(reward["tier"]), "kind": reward["bonus"], "check": ["level", int(reward["level"])]})
	for entry: Array in POWERS:
		_all.append({"id": "pw_%d" % entry[0], "title": entry[1], "source": "Power", "text": "Reach a power rating of %s." % _thousands(entry[0]),
			"tier": entry[2], "kind": "sharp", "check": ["power", entry[0]]})
	var trades: Dictionary = load("res://scripts/progression/trades.gd").LIST
	for id: String in trades:
		_all.append({"id": "tr_" + id, "title": "Master " + str(trades[id]["name"]), "source": "Profession",
			"text": "Raise the %s profession to level %d (as your main one)." % [trades[id]["name"], TRADE_MASTER], "tier": 3, "kind": "craft", "check": ["trade", id, TRADE_MASTER]})
		_all.append({"id": "trg_" + id, "title": "%s of Renown" % trades[id]["name"], "source": "Profession",
			"text": "Master the %s profession (as your main one)." % trades[id]["name"], "tier": 5, "kind": "craft", "check": ["trade", id]})
	for id: String in Professions.TITLES:
		_all.append({"id": "sk_" + id, "title": Professions.TITLES[id], "source": "Skill",
			"text": "Raise %s to level %d." % [Professions.NAMES[id], Professions.MASTERY_START], "tier": 4, "kind": "craft", "check": ["skill", id, Professions.MASTERY_START]})
		_all.append({"id": "skg_" + id, "title": Professions.GRAND_TITLES[id], "source": "Skill",
			"text": "Raise %s to level %d." % [Professions.NAMES[id], Professions.MAX_LEVEL], "tier": 5, "kind": "craft", "check": ["skill", id, Professions.MAX_LEVEL]})
	_all.append({"id": "clan_founder", "title": "Clan Founder", "source": "Clan", "text": "Found a clan.", "tier": 1, "kind": "guard", "check": ["clan_founder"]})
	_all.append({"id": "clan_sworn", "title": "Sworn of the Clan", "source": "Clan", "text": "Belong to a clan of level 10 or more.", "tier": 2, "kind": "guard", "check": ["clan_level", 10]})
	_all.append({"id": "clan_pillar", "title": "Pillar of the Clan", "source": "Clan", "text": "Give your clan 5,000 experience.", "tier": 3, "kind": "guard", "check": ["clan_given", 5000]})
	_all.append({"id": "companion", "title": "the Companion", "source": "Party", "text": "Defeat 100 monsters while in a party.", "tier": 1, "kind": "hardy", "check": ["codex", "party_kills", 100]})
	_all.append({"id": "shieldmate", "title": "Shieldmate", "source": "Party", "text": "Defeat 5 bosses while in a party.", "tier": 3, "kind": "guard", "check": ["codex", "party_bosses", 5]})
	return _all


static func find(title: String) -> Dictionary:
	for entry: Dictionary in all():
		if entry["title"] == title:
			return entry
	return {}


## [have, need] towards a title for this player.
static func progress(entry: Dictionary, player: Node) -> Array:
	var check: Array = entry["check"]
	var main := player.get_parent() if player else null
	var codex: Codex = main.get_node_or_null("Codex") if main else null
	match check[0]:
		"achievement":
			var achievement: Dictionary = check[2]
			var goal := int(achievement.get("goal", 1))
			if codex and str(check[1]) in codex.titles():
				return [goal, goal]
			return [mini(codex.progress(achievement), goal) if codex else 0, goal]
		"level":
			return [mini(player.leveling.level, int(check[1])), int(check[1])]
		"power":
			return [mini(PowerRating.total(player), int(check[1])), int(check[1])]
		"trade":
			var trades: Node = player.get("trades")
			if trades == null or trades.main != check[1]:
				return [0, 1]
			var goal := int(check[2]) if check.size() > 2 else int(trades.max_level(check[1]))
			return [mini(int(trades.level(check[1])), goal), goal]
		"skill":
			var professions: Professions = player.get("professions")
			var need := int(check[2]) if check.size() > 2 else Professions.MAX_LEVEL
			return [mini(professions.level(check[1]), need) if professions else 0, need]
		"clan_founder", "clan_level", "clan_given":
			var clans: Node = main.get_node_or_null("Clans") if main else null
			if clans == null:
				return [0, 1]
			match check[0]:
				"clan_founder":
					return [1 if clans.founded_one() else 0, 1]
				"clan_level":
					return [mini(clans.my_clan_level(), int(check[1])), int(check[1])]
				_:
					return [mini(clans.my_given(), int(check[1])), int(check[1])]
		"codex":
			return [mini(int(codex.stats.get(check[1], 0)) if codex else 0, int(check[2])), int(check[2])]
	return [0, 1]


static func earned(entry: Dictionary, player: Node) -> bool:
	var have: Array = progress(entry, player)
	return int(have[0]) >= int(have[1])


## The titles this player has earned.
static func earned_titles(player: Node) -> Array:
	return all().filter(func(entry: Dictionary) -> bool: return earned(entry, player))


## The stat bonus a title gives while worn: {stat: {kind: value}}.
static func bonus(entry: Dictionary) -> Dictionary:
	if entry.is_empty():
		return {}
	var spec: Array = BONUS[entry["kind"]]
	return {spec[0]: {spec[1]: float(spec[2]) * (int(entry["tier"]) + 1)}}


## "+3% damage" for a title.
static func bonus_text(entry: Dictionary) -> String:
	var spec: Array = BONUS[entry["kind"]]
	var value := float(spec[2]) * (int(entry["tier"]) + 1)
	return "+%s%% %s" % [str(snappedf(value * 100.0, 0.1)).trim_suffix(".0"), KIND_NAMES[entry["kind"]]]


## Puts the worn title's bonus on the player (none if it is not earned).
static func apply(player: Node) -> void:
	if player == null or player.get("stats") == null:
		return
	var codex: Codex = player.get_parent().get_node_or_null("Codex")
	var entry := find(codex.title) if codex else {}
	if not entry.is_empty() and not earned(entry, player):
		entry = {}
	(player.stats as CharacterStats).set_modifiers("title", bonus(entry))
	# And over their head.
	if player.has_method("refresh_nameplate"):
		player.call("refresh_nameplate")


## Wears a title ("" takes it off).
static func wear(player: Node, title: String) -> bool:
	var codex: Codex = player.get_parent().get_node_or_null("Codex")
	if codex == null:
		return false
	if title != "" and not earned(find(title), player):
		return false
	codex.title = title
	apply(player)
	codex.changed.emit()
	SaveGame.request_save()
	return true


static func tier_color(tier: int) -> Color:
	return ItemDB.RARITIES[clampi(tier, 0, 5)]["color"]


static func _thousands(value: int) -> String:
	var text := str(value)
	var out := ""
	while text.length() > 3:
		out = "," + text.right(3) + out
		text = text.left(text.length() - 3)
	return text + out
