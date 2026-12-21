class_name Rest
extends RefCounted
## One rest system: a bed, a bedroll and a campfire follow the same rules,
## and only how good the rest is differs. The bed is the best of the three.
##
##   - A monster near keeps you up, wherever you lie (it is outlined in red).
##   - By night you sleep through to dawn and wake healed by the spot's
##     share of your health, with stamina and mana full, and if you fall
##     you wake where you slept.
##   - By day you only rest a while: no healing, but you get up Well Rested
##     for half the spot's time. (The bed also offers to rest until dusk or
##     dawn, and making it home heals you fully, as before.)
##   - Well Rested gives more experience and faster healing; a better rest
##     is never cut short by a worse one.
##
##            healed  Well Rested     XP    health/s
##   bed       100%   10 min (+comfort)  +10%   +2
##   bedroll    75%    7 min          +7%   +1.5
##   campfire   50%    5 min          +5%   +1   (and Warmed, against the cold)
##   inn       100%   20 min          +10%   +2   (any hour; the clock does not move)

const SPOTS := {
	"bed": {"name": "your bed", "heal": 1.0, "seconds": 600.0, "xp": 0.10, "regen": 2.0},
	"bedroll": {"name": "your bedroll", "heal": 0.75, "seconds": 420.0, "xp": 0.07, "regen": 1.5},
	"campfire": {"name": "the fire", "heal": 0.5, "seconds": 300.0, "xp": 0.05, "regen": 1.0},
	# A village inn: a room for the night or the day, healed in full and
	# Well Rested for 20 minutes (a home at comfort 3 or more rests longer).
	"inn": {"name": "the inn", "heal": 1.0, "seconds": 1200.0, "xp": 0.10, "regen": 2.0},
}


## Why you cannot rest here now ("" when you can). Monsters near are
## outlined in red.
static func blocked(player: Player) -> String:
	if player == null or player.is_dead():
		return "You cannot rest now."
	var blockers := player.sleep_blockers()
	if not blockers.is_empty():
		return player.warn_sleep_blockers(blockers)
	return ""


## Sleeps through to dawn at a spot ("bed", "bedroll", "campfire"):
## heals by the spot's share, fills stamina and mana, Well Rested, and the
## wake point is set here. Returns "" or why not. `extra_seconds` lengthens
## Well Rested (a bed's comfort).
static func sleep(player: Player, spot: String, extra_seconds: float = 0.0, set_wake_point: bool = true) -> String:
	var why := blocked(player)
	if why != "":
		return why
	var day_night := day_night_of(player)
	if day_night == null:
		return "You cannot sleep here."
	if player.mount_id != "":
		player.dismount()
	day_night.skip_to(DayNight.WAKE_TIME)
	var info: Dictionary = SPOTS[spot]
	if float(info["heal"]) >= 1.0:
		player.health.heal_full()
	else:
		player.health.heal(player.health.max_health * float(info["heal"]), false)
	player.stamina.fill()
	player.mana.fill()
	well_rested(player, spot, 1.0, extra_seconds)
	if set_wake_point:
		Events.checkpoint_set.emit(player.global_position, str(info["name"]))
	SaveGame.request_save()
	return ""


## A rest by day: Well Rested for half the spot's time, nothing else.
static func rest_a_while(player: Player, spot: String, extra_seconds: float = 0.0) -> String:
	var why := blocked(player)
	if why != "":
		return why
	well_rested(player, spot, 0.5, extra_seconds)
	return ""


## Gives Well Rested at a spot's strength, unless a better rest still has
## more than a minute to run.
static func well_rested(player: Player, spot: String, share: float = 1.0, extra_seconds: float = 0.0) -> void:
	var info: Dictionary = SPOTS[spot]
	var xp := float(info["xp"])
	var current: Dictionary = player.buffs.active.get("well_rested", {})
	if not current.is_empty():
		var had := float(current.get("mods", {}).get("xp_gain", {}).get("flat", 0.0))
		if had > xp + 0.001 and float(current.get("time", 0.0)) > 60.0:
			return
	var seconds := (float(info["seconds"]) + extra_seconds) * share
	if not current.is_empty() and is_equal_approx(float(current.get("mods", {}).get("xp_gain", {}).get("flat", 0.0)), xp):
		seconds = maxf(seconds, float(current.get("time", 0.0)))
	player.buffs.add("well_rested", "Well Rested", seconds, {"xp_gain": {"flat": xp}, "health_regen": {"flat": float(info["regen"])}})


## How a spot's rest reads, for tooltips and the Handbook.
static func describe(spot: String) -> String:
	var info: Dictionary = SPOTS[spot]
	return "Sleep there at night to wake at dawn with %d%% health and Well Rested for %d minutes (+%d%% experience). By day, a rest gives half of that, without healing." % [
		roundi(float(info["heal"]) * 100.0), roundi(float(info["seconds"]) / 60.0), roundi(float(info["xp"]) * 100.0)]


## In a friend's world the host keeps the clock, so a guest sleeps and wakes
## rested but the night goes on (DayNight.skip_to leaves it be).
static func night_goes_on() -> bool:
	return Net.is_guest()


static func day_night_of(player: Player) -> DayNight:
	return player.get_parent().get_node_or_null("DayNight") as DayNight


## A room at a village inn, at any hour: healed in full, stamina and mana
## filled and Well Rested, unless a monster near keeps you up. A longer or
## better rest already running is never cut short. Returns "" or why not.
static func rest_at_inn(player: Player) -> String:
	var why := blocked(player)
	if why != "":
		return why
	player.health.heal_full()
	player.stamina.fill()
	player.mana.fill()
	well_rested(player, "inn")
	SaveGame.request_save()
	return ""

