class_name Oaths
extends Node
## Oaths: promises sworn out loud at a village's oath stone, before the
## village as witness. Each is a challenge with a deadline counted in
## nights. Kept, it pays Oath Marks, gold and a lasting bonus that grows
## with every oath of its kind you keep; broken, it brands you an
## Oathbreaker for some days: merchants charge you more and the brand
## glows on your skin. Swearing again while branded is penance: keep that
## oath and the brand is lifted.
##
## Oaths come in a chain: every three kept raise your oath rank, and the
## oaths offered grow harder and pay more.

## The kinds of oath: what is promised, its theme (for the lasting bonus)
## and how it is kept.
const KINDS := {
	"slay": {"theme": "courage", "text": "I will slay %d monsters before the %s night."},
	"elite": {"theme": "courage", "text": "I will slay %d champions of the wild before the %s night."},
	"unbroken": {"theme": "endurance", "text": "I will not fall for %d days."},
	"raw": {"theme": "hunger", "text": "I will eat nothing cooked for %d days."},
	"pilgrim": {"theme": "journey", "text": "I will walk to %s before the %s night."},
}
## The lasting bonus for each oath of a theme kept (up to MOST_KEPT each).
const THEMES := {
	"courage": {"name": "Courage", "stat": "physical_damage", "kind": "percent", "each": 0.01},
	"endurance": {"name": "Endurance", "stat": "max_health", "kind": "percent", "each": 0.01},
	"hunger": {"name": "Hunger", "stat": "health_regen", "kind": "flat", "each": 0.25},
	"journey": {"name": "the Road", "stat": "move_speed", "kind": "percent", "each": 0.006},
}
const MOST_KEPT := 10
## Days the Oathbreaker brand lasts, and how much more merchants ask.
const BRAND_DAYS := 3
const BRAND_PRICE := 0.2
const ORDINALS := ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth"]

signal changed

## The oath sworn now, or {}: {"kind", "text", "need", "have", "until" (a
## day), "village" [x, y], "target" [x, y] (pilgrim), "penance": bool}.
var sworn: Dictionary = {}
## Oath Marks earned.
var marks := 0
## Oaths kept, by theme.
var kept: Dictionary = {}
var broken := 0
## The day the brand fades (0 when unbranded).
var brand_until := 0
## Every oath sworn: [{"text", "result"}], newest last.
var history: Array = []

var _player: Player
var _day_night: DayNight
var _world: World
var _check_left := 0.0


func _ready() -> void:
	SaveGame.register("oaths", self)


func setup(world: World, player: Player, day_night: DayNight) -> void:
	_world = world
	_player = player
	_day_night = day_night
	day_night.day_changed.connect(_on_new_day)
	Events.enemy_killed.connect(_on_kill)
	Events.player_died.connect(func(_xp: int) -> void:
		if sworn.get("kind", "") == "unbroken":
			_break("You fell before the days were through."))
	Events.codex_event.connect(func(stat: String, _amount: int) -> void:
		if stat == "meals" and sworn.get("kind", "") == "raw":
			_break("You ate a cooked meal."))
	_apply()


func rank() -> int:
	@warning_ignore("integer_division")
	return 1 + total_kept() / 3


func total_kept() -> int:
	var total := 0
	for theme: String in kept:
		total += int(kept[theme])
	return total


func branded() -> bool:
	return brand_until > 0 and _day_night and _day_night.day < brand_until


## The price factor merchants set for you (above 1 while branded).
func price_factor() -> float:
	return 1.0 + BRAND_PRICE if branded() else 1.0


## The oath stone in a village was touched.
func visit(village: Vector2i, player: Player) -> void:
	if not Unlocks.allow(player, "oaths"):
		return
	if not sworn.is_empty():
		DialogueMenu.talk(player, "The Oath Stone", [
			"Your oath is cut into the stone: \"%s\"" % sworn["text"],
			"%s. It ends at the dawn of day %d." % [progress_text(), int(sworn["until"])],
		], [["Leave it be", func() -> void: pass],
			["Forswear it (you will be branded)", func() -> void: _break("You forswore it at the stone.")]])
		return
	var offers := _offers(village)
	var lines: Array = ["The oath stone is cut with names, and beside each, a promise.",
		"Oath rank %d. Kept %d, broken %d. Oath Marks: %d." % [rank(), total_kept(), broken, marks]]
	if branded():
		lines.append("The brand on your skin burns near the stone. Swear again and keep it as penance, and the brand will be lifted.")
	else:
		lines.append("The village gathers to witness. What will you swear?")
	var choices: Array = []
	for offer: Dictionary in offers:
		choices.append(["\"%s\"" % offer["text"], func() -> void: _swear(offer)])
	choices.append(["Swear nothing", func() -> void: pass])
	DialogueMenu.talk(player, "The Oath Stone", lines, choices)


## Three oaths to choose from, the same at one stone on one day.
func _offers(village: Vector2i) -> Array:
	var random := RandomNumberGenerator.new()
	random.seed = hash(Vector3i(village.x, village.y, _day_night.day))
	var r := rank()
	var day := _day_night.day
	var pool: Array = ["slay", "unbroken", "raw", "pilgrim"]
	if r >= 2:
		pool.append("elite")
	_shuffle(pool, random)
	var result: Array = []
	for kind: String in pool.slice(0, 3):
		var offer := {"kind": kind, "have": 0, "village": [village.x, village.y], "penance": branded()}
		match kind:
			"slay":
				var nights := 2 + random.randi_range(0, 1)
				offer["need"] = 10 + 6 * r + random.randi_range(0, 4)
				offer["until"] = day + nights
				offer["text"] = KINDS[kind]["text"] % [offer["need"], _ordinal(nights)]
			"elite":
				var nights := 3
				@warning_ignore("integer_division")
				offer["need"] = 1 + r / 2
				offer["until"] = day + nights
				offer["text"] = KINDS[kind]["text"] % [offer["need"], _ordinal(nights)]
			"unbroken":
				offer["need"] = 2 + mini(r, 4)
				offer["until"] = day + int(offer["need"])
				offer["text"] = KINDS[kind]["text"] % offer["need"]
			"raw":
				offer["need"] = 2 + mini(r, 3)
				offer["until"] = day + int(offer["need"])
				offer["text"] = KINDS[kind]["text"] % offer["need"]
			"pilgrim":
				var target: Variant = _far_village(village, random)
				if target == null:
					continue
				var nights := 2 + int(Vector2(target - village).length() / 220.0)
				offer["need"] = 1
				offer["target"] = [target.x, target.y]
				offer["until"] = day + nights
				offer["text"] = KINDS[kind]["text"] % [_place_name(target), _ordinal(nights)]
		result.append(offer)
	return result


## Another village some way off: the pilgrim's goal.
func _far_village(from: Vector2i, random: RandomNumberGenerator) -> Variant:
	var generator := _world.generator
	var region := Vector2i((Vector2(from) / WorldGenerator.VILLAGE_REGION).floor())
	var found: Array = []
	for dy in range(-3, 4):
		for dx in range(-3, 4):
			var center: Variant = generator.village_center(region + Vector2i(dx, dy))
			if center != null and center != from and Vector2(center - from).length() > 90.0:
				found.append(center)
	return found[random.randi() % found.size()] if not found.is_empty() else null


func _place_name(village: Vector2i) -> String:
	return _world.generator.village_name(village)


func _player_cell() -> Vector2i:
	return _world.world_to_cell(_player.global_position)


func _swear(offer: Dictionary) -> void:
	sworn = offer.duplicate(true)
	history.append({"text": sworn["text"], "result": "sworn"})
	Events.announcement.emit("AN OATH IS SWORN", sworn["text"])
	RingBurst.spawn(_player.get_parent(), _player.global_position + Vector2(0, -14), Color(1.0, 0.85, 0.4), 70.0)
	changed.emit()
	SaveGame.request_save()


func _on_kill(info: Dictionary) -> void:
	var kind: String = sworn.get("kind", "")
	if kind == "slay" or (kind == "elite" and int(info.get("rank", 0)) >= Enemy.Rank.ELITE):
		sworn["have"] = int(sworn["have"]) + 1
		changed.emit()
		if int(sworn["have"]) >= int(sworn["need"]):
			_keep()


func _process(delta: float) -> void:
	_check_left -= delta
	if _check_left > 0.0 or sworn.get("kind", "") != "pilgrim" or _player == null or _player.indoors:
		return
	_check_left = 1.0
	var target := Vector2i(int(sworn["target"][0]), int(sworn["target"][1]))
	if Vector2(_player_cell() - target).length() < 10.0:
		sworn["have"] = 1
		_keep()


func _on_new_day(day: int) -> void:
	if not sworn.is_empty() and day >= int(sworn["until"]):
		if sworn["kind"] in ["unbroken", "raw"]:
			_keep()
		else:
			_break("The deadline passed and the oath was not kept.")
	if brand_until > 0 and day >= brand_until:
		brand_until = 0
		Events.announcement.emit("THE BRAND FADES", "The Oathbreaker's mark has faded from your skin.")
		_apply()
	changed.emit()


func _keep() -> void:
	var theme: String = KINDS[sworn["kind"]]["theme"]
	kept[theme] = mini(int(kept.get(theme, 0)) + 1, 999)
	var gain := rank()
	marks += gain
	@warning_ignore("integer_division")
	var gold := 40 * gain * maxi(_player.leveling.level / 5, 1)
	_player.inventory.add_gold(gold)
	_player.leveling.add_xp(80 * maxi(_player.leveling.level, 1), "quest")
	var lifted := ""
	if sworn.get("penance", false) and brand_until > 0:
		brand_until = 0
		lifted = " The brand is lifted."
	history.append({"text": sworn["text"], "result": "kept"})
	Events.rewards_given.emit("OATH KEPT", sworn["text"], 0, gold, [])
	Events.announcement.emit("OATHKEPT", "+%d Oath Marks. Your %s grows.%s" % [gain, THEMES[theme]["name"], lifted])
	Events.codex_event.emit("oaths_kept", 1)
	LightPillar.spawn(_player.get_parent(), _player.global_position, Color(1.0, 0.85, 0.4))
	sworn = {}
	_apply()
	changed.emit()
	SaveGame.request_save()


func _break(why: String) -> void:
	if sworn.is_empty():
		return
	broken += 1
	brand_until = _day_night.day + BRAND_DAYS + (2 if Difficulty.hardcore else 0)
	history.append({"text": sworn["text"], "result": "broken"})
	Events.announcement.emit("OATHBREAKER", "%s The brand burns on your skin for %d days." % [why, BRAND_DAYS])
	Events.codex_event.emit("oaths_broken", 1)
	sworn = {}
	_apply()
	changed.emit()
	SaveGame.request_save()


## The lasting bonuses of oaths kept, and the brand while it lasts.
func _apply() -> void:
	if _player == null:
		return
	var mods := {}
	for theme: String in kept:
		var info: Dictionary = THEMES[theme]
		var amount := float(info["each"]) * mini(int(kept[theme]), MOST_KEPT)
		mods[info["stat"]] = {info["kind"]: amount}
	_player.stats.set_modifiers("oaths", mods)
	if branded():
		_player.buffs.bind("oathbreaker", "Oathbreaker", {}, "A broken oath: merchants ask %d%% more until the brand fades." % int(BRAND_PRICE * 100), null, "Brand")
		if _player.get_node_or_null("OathBrand") == null:
			var mark := OathBrand.new()
			mark.name = "OathBrand"
			mark.oaths = self
			_player.add_child(mark)
	else:
		_player.buffs.remove("oathbreaker")
		var mark := _player.get_node_or_null("OathBrand")
		if mark:
			mark.queue_free()


## What the HUD ribbon shows: [title, [[step, have, need]]] or [].
func ribbon() -> Array:
	if sworn.is_empty() or _day_night == null:
		return []
	var left := int(sworn["until"]) - _day_night.day
	var when := "ends tonight" if left <= 1 else "%d days left" % left
	return ["Oath (%s)" % when, [[sworn["text"], int(sworn["have"]), int(sworn["need"])]], true]


func progress_text() -> String:
	match sworn.get("kind", ""):
		"slay", "elite":
			return "%d of %d slain" % [int(sworn["have"]), int(sworn["need"])]
		"pilgrim":
			return "The road is still ahead"
	return "Held so far"


func _ordinal(nights: int) -> String:
	return ORDINALS[clampi(nights - 1, 0, ORDINALS.size() - 1)]


static func _shuffle(list: Array, random: RandomNumberGenerator) -> void:
	for index in range(list.size() - 1, 0, -1):
		var other := random.randi_range(0, index)
		var held: Variant = list[index]
		list[index] = list[other]
		list[other] = held


func save_data() -> Dictionary:
	return {"sworn": sworn, "marks": marks, "kept": kept, "broken": broken, "brand_until": brand_until, "history": history.slice(-40)}


func load_data(data: Dictionary) -> void:
	sworn = data.get("sworn", {})
	marks = int(data.get("marks", 0))
	kept = data.get("kept", {})
	broken = int(data.get("broken", 0))
	brand_until = int(data.get("brand_until", 0))
	history = data.get("history", [])
	_apply()
	changed.emit()


## The Oathbreaker's brand: a red scar that glows and fades on the
## player's cheek while it lasts.
class OathBrand:
	extends Node2D
	var oaths: Oaths
	var _t := 0.0
	var _left := 0.0

	func _ready() -> void:
		z_index = 3
		position = Vector2(2, -27)

	func _process(delta: float) -> void:
		_t += delta
		_left -= delta
		if _left <= 0.0:
			_left = 0.1
			queue_redraw()

	func _draw() -> void:
		var glow := 0.55 + 0.45 * sin(_t * 2.2)
		draw_rect(Rect2(-1, -1, 4, 4), Color(1.0, 0.2, 0.1, 0.18 * glow))
		draw_rect(Rect2(0, 0, 1, 1), Color(1.0, 0.35, 0.2, 0.9 * glow))
		draw_rect(Rect2(1, 1, 1, 1), Color(1.0, 0.35, 0.2, 0.9 * glow))
		draw_rect(Rect2(0, 2, 1, 1), Color(1.0, 0.5, 0.3, 0.7 * glow))
