class_name Hunger
extends Node
## How full the player is: a meal fills it, the days empty it (from full
## to empty in about two and a half days). When it runs low the stomach
## growls now and then and a "Peckish" mark shows among the buffs, before
## anything happens; empty, the player is Hungry: a little less stamina
## and strength until they eat. Peaceful worlds never go hungry. Saved.
##
## Eating by itself (Settings > Comfort, on by default): once Peckish, and
## with no foe near, the food set in hotbar slot 0 is eaten without a key
## press. Nothing else in the bag is ever eaten this way; with slot 0
## empty, a quiet line says once how to set it up.

## Seconds from full to empty: two and a half game days, however long the
## days and nights are made.
const EMPTY_AFTER := 2.5 * DayNight.DAY_SECONDS
const LOW := 0.2
## How much of the stomach a meal fills.
const MEAL := 0.6

## How far around the player a foe stops a meal being eaten by itself.
const AUTO_EAT_CLEAR := 260.0

var fullness := 1.0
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
	var was_low := fullness < LOW
	fullness = minf(fullness + amount, 1.0)
	_hungry_told = false
	_player.buffs.remove("hungry")
	if fullness >= LOW:
		_player.buffs.remove("peckish")
	if was_low and fullness >= LOW:
		Events.announcement.emit("", "That settles your stomach.")


func _process(delta: float) -> void:
	if _player == null or _player.is_dead() or Difficulty.monsters_passive():
		return
	fullness = maxf(fullness - delta / EMPTY_AFTER, 0.0)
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
	return {"fullness": fullness}


func load_data(data: Dictionary) -> void:
	fullness = clampf(float(data.get("fullness", 1.0)), 0.0, 1.0)
	_hungry_told = fullness <= 0.0
