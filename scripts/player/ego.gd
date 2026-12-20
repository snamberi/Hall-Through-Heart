class_name Ego
extends Node
## Ego: power born from pride. It climbs as you fight well and makes you
## stronger at every fifth of the bar, but each step also costs something,
## and the costs pile up while the gains grow.
##
## Gained by: killing foes (more for stronger ones, much more for elites,
## champions and bosses), chaining kills into a streak, and perfect dodges
## (slipping a blow in the middle of a dodge).
## Lost by: taking a heavy blow, dying (all of it), and staying out of
## combat for a long time (it slowly cools).
## Unbound (a full bar) is a 20-second burst; when it runs out the bar drops
## back to Bold.
##
## Its bonuses go in as the "ego" modifier source, so they stack with
## class, race and everything else like any other bonus.

signal changed

const MAX := 100.0
## [from this much ego, name], humble to unbound. A tier's bonuses and
## costs apply from its threshold up.
const TIERS: Array[Array] = [[0.0, "Humble"], [20.0, "Proud"], [40.0, "Bold"], [60.0, "Arrogant"], [80.0, "Vainglorious"], [100.0, "Unbound"]]
## Bonuses by tier (index into TIERS): more damage (physical and magic),
## faster movement, shorter ability cooldowns, more critical hits.
const DAMAGE: Array[float] = [0.0, 0.05, 0.10, 0.20, 0.30, 0.50]
const SPEED: Array[float] = [0.0, 0.02, 0.04, 0.06, 0.08, 0.10]
const COOLDOWN: Array[float] = [0.0, 0.02, 0.04, 0.06, 0.10, 0.15]
const CRIT: Array[float] = [0.0, 0.01, 0.02, 0.04, 0.06, 0.10]
## Costs, each from its tier up: [tier, stat, percent change, label].
const PENALTIES: Array[Array] = [
	[1, "stamina_regen", -0.10, "stamina regeneration"],
	[2, "healing_received", -0.25, "healing received"],
	[3, "dodge_cooldown", 0.30, "dodge cooldown"],
	[4, "damage_taken", 0.15, "damage taken"],
	[5, "ability_stamina_cost", 0.20, "ability stamina cost"],
]

## Ego for a kill of a normal foe at your own level.
const KILL := 0.5
## Kills count more by rank.
const RANK_WEIGHT := {"normal": 1.0, "elite": 4.0, "champion": 6.0, "miniboss": 12.0, "boss": 30.0}
## Each level the foe is above you adds this share (and below you takes it
## away); foes this many levels under you give nothing.
const PER_LEVEL := 0.1
const TOO_WEAK := 10
const MOST_PER_KILL := 30.0
## Kills this close together make a streak; each kill past the first adds
## STREAK_BONUS for every kill already in it, up to STREAK_MOST.
const STREAK_WINDOW := 5.0
const STREAK_BONUS := 0.25
const STREAK_MOST := 2.0
## A perfect dodge, at most once every PERFECT_DODGE_GAP seconds.
const PERFECT_DODGE := 1.0
const PERFECT_DODGE_GAP := 1.5
## A single blow worth at least HEAVY of your health costs its share of
## your health times HEAVY_LOSS.
const HEAVY := 0.12
const HEAVY_LOSS := 25.0
## After this many seconds without fighting it cools by COOL_RATE a second.
const IDLE_AFTER := 90.0
const COOL_RATE := 0.25
## Unbound is a burst, not a place to stay: a full bar burns for this many
## seconds, then the pride gutters back down to the start of Bold.
const UNBOUND_TIME := 20.0
const UNBOUND_FALL := 40.0

var value := 0.0
var _player: Player
var _tier := -1
var _shown := -1
## Seconds since last dealing or taking damage, or killing.
var since_fight := 0.0
var streak := 0
var _streak_left := 0.0
var _dodge_wait := 0.0
## Seconds of Unbound left (0 when not Unbound).
var unbound_left := 0.0


func _ready() -> void:
	_player = get_parent()
	SaveGame.register("ego", self)
	Events.enemy_killed.connect(_on_kill)
	Events.damage_dealt.connect(func(_weapon: String, _amount: float) -> void: since_fight = 0.0)
	if _player:
		_player.dodged_attack.connect(_on_dodged)
		_player.died.connect(func(_xp: int) -> void: lose(value))
		_player.health.damaged.connect(_on_hurt)
	_apply()


func _process(delta: float) -> void:
	since_fight += delta
	_dodge_wait = maxf(_dodge_wait - delta, 0.0)
	if _streak_left > 0.0:
		_streak_left -= delta
		if _streak_left <= 0.0:
			streak = 0
	if unbound_left > 0.0:
		unbound_left -= delta
		if unbound_left <= 0.0:
			unbound_left = 0.0
			_change(UNBOUND_FALL, false)
			Events.announcement.emit("UNBOUND FADES", "The burst is spent. Ego falls back to Bold.")
		return
	if since_fight > IDLE_AFTER and value > 0.0:
		_change(value - COOL_RATE * delta, false)


static func index_of(amount: float) -> int:
	for index in range(TIERS.size() - 1, -1, -1):
		if amount >= float(TIERS[index][0]):
			return index
	return 0


## 0 (Humble) to 5 (Unbound).
func tier_index() -> int:
	return index_of(value)


func tier() -> String:
	return TIERS[tier_index()][1]


## How full the bar is, 0 to 1 (for colours and effects).
func heat() -> float:
	return clampf(value / MAX, 0.0, 1.0)


func kill_ego(info: Dictionary) -> float:
	var gap := int(info.get("level", 1)) - (_player.leveling.level if _player else 1)
	if gap <= -TOO_WEAK or info.get("fragment", false):
		return 0.0
	var rank_weight: float = RANK_WEIGHT.get(str(info.get("rank", "normal")), 1.0)
	var levels := clampf(1.0 + gap * PER_LEVEL, 0.0, 3.0)
	return minf(KILL * rank_weight * levels, MOST_PER_KILL)


func _on_kill(info: Dictionary) -> void:
	since_fight = 0.0
	streak = streak + 1 if _streak_left > 0.0 else 1
	_streak_left = STREAK_WINDOW
	add(kill_ego(info) + minf(STREAK_BONUS * (streak - 1), STREAK_MOST))


func _on_dodged() -> void:
	since_fight = 0.0
	if _dodge_wait > 0.0 or _player.state != Player.State.DODGE:
		return
	_dodge_wait = PERFECT_DODGE_GAP
	add(PERFECT_DODGE)


func _on_hurt(amount: float) -> void:
	since_fight = 0.0
	var share := amount / maxf(_player.health.max_health, 1.0)
	if share >= HEAVY:
		lose(share * HEAVY_LOSS)


## Adds pride. Nothing until ego has woken (Unlocks).
func add(amount: float) -> void:
	if amount <= 0.0 or (_player and not Unlocks.is_open(_player, "ego")):
		return
	_change(value + amount)


func lose(amount: float) -> void:
	if amount > 0.0 and value > 0.0:
		_change(value - amount)


func _change(amount: float, announce: bool = true) -> void:
	var before := _tier
	value = clampf(amount, 0.0, MAX)
	# Reaching a full bar lights the burst; dropping out of it (a heavy blow,
	# dying) puts it out early.
	if value >= MAX and unbound_left <= 0.0:
		unbound_left = UNBOUND_TIME
	elif value < MAX:
		unbound_left = 0.0
	_apply()
	if announce and _tier != before and before >= 0:
		Events.announcement.emit("EGO: %s" % tier().to_upper(), describe())


## The bonuses and costs at a tier, as stat modifiers.
static func modifiers_at(index: int) -> Dictionary:
	if index <= 0:
		return {}
	var mods := {
		"physical_damage": {"percent": DAMAGE[index]},
		"magic_power": {"percent": DAMAGE[index]},
		"move_speed": {"percent": SPEED[index]},
		"cooldown_multiplier": {"percent": -COOLDOWN[index]},
		"critical_chance": {"flat": CRIT[index]},
	}
	for penalty: Array in PENALTIES:
		if index >= int(penalty[0]):
			mods[penalty[1]] = {"percent": float(penalty[2])}
	return mods


## What the current tier gives and costs, in a line or two.
func describe() -> String:
	var index := tier_index()
	if index == 0:
		return "No bonus yet. Kill foes (stronger ones count more), chain kills and dodge perfectly to raise it; heavy blows, dying and long rests lower it."
	var text := "%s\n%s" % [gains_text(index), costs_text(index)]
	if index >= TIERS.size() - 1:
		text += "\nUnbound burns for %d more seconds, then falls back to Bold." % ceili(unbound_left)
	return text


static func gains_text(index: int) -> String:
	return "+%d%% damage, +%d%% speed, -%d%% cooldowns, +%d%% crit" % [
		roundi(DAMAGE[index] * 100.0), roundi(SPEED[index] * 100.0), roundi(COOLDOWN[index] * 100.0), roundi(CRIT[index] * 100.0)]


static func costs_text(index: int) -> String:
	var parts: Array[String] = []
	for penalty: Array in PENALTIES:
		if index >= int(penalty[0]):
			parts.append("%+d%% %s" % [roundi(float(penalty[2]) * 100.0), penalty[3]])
	return ", ".join(parts)


func _apply() -> void:
	var index := tier_index()
	if _player != null and _player.stats != null and index != _tier:
		_player.stats.set_modifiers("ego", modifiers_at(index))
	_tier = index
	var whole := roundi(value)
	if whole != _shown:
		_shown = whole
		changed.emit()


func save_data() -> Dictionary:
	return {"value": value, "unbound_left": unbound_left}


func load_data(data: Dictionary) -> void:
	value = clampf(float(data.get("value", 0.0)), 0.0, MAX)
	unbound_left = clampf(float(data.get("unbound_left", UNBOUND_TIME if value >= MAX else 0.0)), 0.0, UNBOUND_TIME)
	if value < MAX:
		unbound_left = 0.0
	_tier = -1
	_shown = -1
	_apply()
