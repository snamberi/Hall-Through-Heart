class_name Hunger
extends Node
## How full the player is: a meal fills it, the days empty it (from full
## to empty in about two and a half days). When it runs low the stomach
## growls now and then and a "Peckish" mark shows among the buffs, before
## anything happens; empty, the player is Hungry: a little less stamina
## and strength until they eat. Peaceful worlds never go hungry. Saved.

## Seconds from full to empty.
const EMPTY_AFTER := 1500.0
const LOW := 0.2
## How much of the stomach a meal fills.
const MEAL := 0.6

var fullness := 1.0
var _player: Player
var _growl_left := 6.0


func setup(player: Player) -> void:
	_player = player
	SaveGame.register("hunger", self)


## Something eaten: food fills; a feast or a full course fills more.
func eat(amount: float = MEAL) -> void:
	var was_low := fullness < LOW
	fullness = minf(fullness + amount, 1.0)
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
			Events.announcement.emit("HUNGRY", "Your stomach aches. Eat something: less stamina and strength until you do.")
	elif fullness < LOW and not _player.buffs.has("peckish"):
		_player.buffs.add("peckish", "Peckish", 99999.0, {})
	if fullness < LOW:
		# The stomach growls now and then, more often the emptier it is.
		_growl_left -= delta
		if _growl_left <= 0.0:
			_growl_left = randf_range(18.0, 34.0) * (0.5 + fullness / LOW * 0.5)
			Audio.play("rumble", -6.0, 0.12)


func save_data() -> Dictionary:
	return {"fullness": fullness}


func load_data(data: Dictionary) -> void:
	fullness = clampf(float(data.get("fullness", 1.0)), 0.0, 1.0)
