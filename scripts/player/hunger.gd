class_name Hunger
extends Node
## How full the player is: a meal fills it (by its quality: raw food a
## little, a feast right up and Sated for most of a day), the days empty it (from full
## to empty in about one game day). When it runs low the stomach
## growls now and then and a "Peckish" mark shows among the buffs, before
## anything happens; empty, the player is Hungry: a little less stamina
## and strength until they eat. Peaceful worlds never go hungry. Saved.
##
## Eating by itself (Settings > Comfort, on by default): once Peckish, and
## with no foe near, the food set in hotbar slot 0 is eaten without a key
## press. Nothing else in the bag is ever eaten this way; with slot 0
## empty, a quiet line says once how to set it up.

## Seconds from full to empty: about one game day (25 minutes).
const EMPTY_AFTER := 1500.0
const LOW := 0.2
## How much of the stomach a meal fills.
const MEAL := 0.6

## Meal quality: how much a bite fills and how long it keeps you full.
## Raw food (berries, raw meat, a carrot) fills little; a plain cooked meal
## about half; a hearty or fine one more, and it keeps you Sated for a
## while (the stomach empties at half speed); a feast fills you right up
## and keeps you Sated for most of a day.
##   quality -> [name, share of the stomach filled, seconds Sated]
const QUALITY := {
	"raw": ["Raw", 0.12, 0.0],
	"drink": ["Drink", 0.15, 0.0],
	"snack": ["Snack", 0.3, 0.0],
	"plain": ["Plain meal", 0.45, 0.0],
	"hearty": ["Hearty meal", 0.6, 0.15 * DayNight.DAY_SECONDS],
	"fine": ["Fine meal", 0.75, 0.3 * DayNight.DAY_SECONDS],
	"feast": ["Feast", 1.0, 0.75 * DayNight.DAY_SECONDS],
}
## While Sated, the stomach empties this much slower.
const SATED_DRAIN := 0.5

## How far around the player a foe stops a meal being eaten by itself.
const AUTO_EAT_CLEAR := 260.0

var fullness := 1.0
## Seconds left Sated (a good meal or a feast: the stomach empties slower).
var sated_left := 0.0
var _player: Player
var _growl_left := 6.0
## Seconds until the next look at eating by itself.
var _auto_eat_left := 2.0
## Whether the "put food in slot 0" hint has been shown this session.
var _auto_eat_hinted := false
## Whether the player has been told they are Hungry since they last ate: a
## death clears the buff, and it comes back without the pop-up.
var _hungry_told := false


func setup(player: Player) -> void:
	_player = player
	SaveGame.register("hunger", self)


## Something eaten: food fills; a feast or a full course fills more.
func eat(amount: float = MEAL) -> void:
	var was_low: bool = fullness < LOW
	fullness = minf(fullness + amount, 1.0)
	_hungry_told = false
	_player.buffs.remove("hungry")
	if fullness >= LOW:
		_player.buffs.remove("peckish")
	if was_low and fullness >= LOW:
		Events.announcement.emit("", "That settles your stomach.")


## The quality of a food item ("raw" .. "feast"), or "" if it is not food.
static func quality_of(item: Item) -> String:
	if item == null or not Hotbar.is_food(item.id):
		return ""
	var definition := item.definition()
	var use: Dictionary = definition.get("use", {})
	match ItemDB.course_of(item.id):
		"":
			# Food that only heals: raw if it heals little, else simple cooking.
			return "raw" if float(use.get("heal", 0.0)) < 0.15 or str(definition.get("name", "")).begins_with("Raw ") else "snack"
		"drink":
			return "drink"
		"treat":
			return "snack" if int(definition.get("material_rarity", 0)) < 2 else "hearty"
	if str(use.get("name", "")) == "Feast" or int(definition.get("material_rarity", 0)) >= 3:
		return "feast"
	var kinds: Array[String] = ["plain", "hearty", "fine"]
	return kinds[clampi(int(definition.get("material_rarity", 0)), 0, 2)]


## A line for a food's tooltip: its quality and what it does to hunger.
static func quality_text(item: Item) -> String:
	var quality := quality_of(item)
	if quality == "":
		return ""
	var info: Array = QUALITY[quality]
	var text := "%s: fills %d%% of your stomach" % [info[0], roundi(float(info[1]) * 100.0)]
	if float(info[2]) > 0.0:
		text += ", and keeps you Sated (hunger slower) for %s" % _hours(float(info[2]))
	return text + "."


## Game time as hours of the in-game day ("6 hours").
static func _hours(seconds: float) -> String:
	var hours := roundi(seconds / DayNight.DAY_SECONDS * 24.0)
	return "%d hour%s" % [hours, "" if hours == 1 else "s"]


## Eats a food of a quality (QUALITY): fills by it, and a good meal or a
## feast keeps you Sated a while.
func eat_meal(quality: String) -> void:
	var info: Array = QUALITY.get(quality, QUALITY["plain"])
	eat(float(info[1]))
	if float(info[2]) > sated_left:
		sated_left = float(info[2])
		_player.buffs.add("sated", "Sated", sated_left, {})
		DamageNumber.spawn_text(_player.get_parent(), _player.global_position + Vector2(0, -58), "%s: Sated for %s" % [info[0], _hours(sated_left)], UITheme.ON_WORLD_DIM, 12)


func _process(delta: float) -> void:
	if _player == null or _player.is_dead() or Difficulty.monsters_passive():
		return
	var drain := delta / EMPTY_AFTER
	# Sated lasts as long as its mark: a death (which clears every buff) or
	# anything else that takes the mark away ends the slower hunger too.
	if sated_left > 0.0 and not _player.buffs.has("sated"):
		sated_left = 0.0
	if sated_left > 0.0:
		sated_left = maxf(sated_left - delta, 0.0)
		drain *= SATED_DRAIN
	fullness = maxf(fullness - drain, 0.0)
	if fullness <= 0.0:
		_player.buffs.remove("peckish")
		if not _player.buffs.has("hungry"):
			_player.buffs.add("hungry", "Hungry", 99999.0, {"max_stamina": {"percent": -0.15}, "physical_damage": {"percent": -0.05}})
			if not _hungry_told:
				_hungry_told = true
				Events.announcement.emit("HUNGRY", "Your stomach aches. Eat something: less stamina and strength until you do.")
	elif fullness < LOW and not _player.buffs.has("peckish"):
		_player.buffs.add("peckish", "Peckish", 99999.0, {})
	if fullness < LOW:
		_auto_eat_left -= delta
		if _auto_eat_left <= 0.0:
			_auto_eat_left = 2.0
			try_auto_eat()
	if fullness < LOW:
		# The stomach growls now and then, more often the emptier it is.
		_growl_left -= delta
		if _growl_left <= 0.0:
			_growl_left = randf_range(18.0, 34.0) * (0.5 + fullness / LOW * 0.5)
			Audio.play("rumble", -6.0, 0.12)


## Eats the food in hotbar slot 0 if the setting is on, the stomach is
## low, and nothing hostile is near. Returns whether something was eaten.
func try_auto_eat() -> bool:
	if not GameSettings.auto_eat or fullness >= LOW or _player.is_dead() or _player.swimming:
		return false
	if _player._foe_within(AUTO_EAT_CLEAR):
		return false
	var hotbar := _player.hotbar
	if hotbar == null:
		return false
	if hotbar.id_in(Hotbar.FOOD_SLOT) == "" or hotbar.item_in(Hotbar.FOOD_SLOT) == null:
		if not _auto_eat_hinted:
			_auto_eat_hinted = true
			var why := "Put food in hotbar slot 0 and you will eat it by yourself when peckish." if hotbar.id_in(Hotbar.FOOD_SLOT) == "" else "Slot 0's food has run out: cook or buy more to eat by yourself."
			DamageNumber.spawn_text(_player.get_parent(), _player.global_position + Vector2(0, -46), why, UITheme.ON_WORLD_DIM, 12)
		return false
	var meal := hotbar.item_in(Hotbar.FOOD_SLOT).display_name()
	var problem := hotbar.activate(Hotbar.FOOD_SLOT)
	if problem != "":
		return false
	_auto_eat_hinted = false
	DamageNumber.spawn_text(_player.get_parent(), _player.global_position + Vector2(0, -46), "Ate %s" % meal, UITheme.ON_WORLD_DIM, 12)
	return true


func save_data() -> Dictionary:
	return {"fullness": fullness, "sated": sated_left}


func load_data(data: Dictionary) -> void:
	fullness = clampf(float(data.get("fullness", 1.0)), 0.0, 1.0)
	sated_left = maxf(float(data.get("sated", 0.0)), 0.0)
	_hungry_told = fullness <= 0.0
