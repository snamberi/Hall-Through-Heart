class_name AbilityMastery
extends RefCounted
## Ability mastery: every ability has its own level, 1 to 100, raised by
## using it well in combat. It makes the ability stronger and cheaper, never
## changes how it works (that is its tier, see AbilityTiers), and it is
## kept through death, unequipping and tier or class-tier upgrades.
##
##   At 100: +30% damage, healing and effect, -15% cooldown, -20% cost,
##   and the ability gains its Perfected look.
##
## Experience per cast that did something (struck a foe, or a buff, veil or
## blink used with foes near): USE_XP, more for longer cooldowns; each foe it
## killed adds KILL_XP. The whole cast counts more against elites (x1.5),
## champions, mini-bosses (x2) and bosses (x3), and less against foes far
## below your level. A cast that hit nothing gives nothing; multi-hit
## abilities count once per cast, not per hit.

const MAX_LEVEL := 100
const MOST_POWER := 0.30
const MOST_COOLDOWN_CUT := 0.15
const MOST_COST_CUT := 0.20

const USE_XP := 5.0
const KILL_XP := 3.0
## Cooldowns longer than this give proportionally more experience per cast.
const XP_COOLDOWN := 6.0
## By the strongest foe the cast struck (Enemy.Rank: normal to boss).
const RANK_XP: Array[float] = [1.0, 1.5, 1.75, 2.0, 3.0]
## [levels below you, share kept]: foes this far under you count for less.
const UNDERLEVELED: Array[Array] = [[25, 0.2], [10, 0.5]]
## Buffs, veils and blinks count when a foe is this close.
const NEAR := 450.0

## [from level, rank name].
const RANKS: Array[Array] = [[1, "Novice"], [10, "Apprentice"], [25, "Adept"], [50, "Expert"], [75, "Master"], [100, "Perfected"]]


## Experience to go from a level to the next.
static func xp_to_next(level: int) -> int:
	return 20 + level * 5


static func rank_name(level: int) -> String:
	var name: String = RANKS[0][1]
	for entry: Array in RANKS:
		if level >= int(entry[0]):
			name = entry[1]
	return name


## How far along mastery is, 0 at level 1 to 1 at level 100.
static func share(level: int) -> float:
	return clampf((level - 1) / float(MAX_LEVEL - 1), 0.0, 1.0)


static func power(level: int) -> float:
	return MOST_POWER * share(level)


static func cooldown_cut(level: int) -> float:
	return MOST_COOLDOWN_CUT * share(level)


static func cost_cut(level: int) -> float:
	return MOST_COST_CUT * share(level)


static func perfected(level: int) -> bool:
	return level >= MAX_LEVEL


## An ability with its mastery's power: damage, healing, its boons and its
## status effects, all stronger.
static func empower(ability: Dictionary, level: int) -> Dictionary:
	var boost := 1.0 + power(level)
	if boost <= 1.0:
		return ability
	var a := ability
	if a.has("damage"):
		a["damage"] = float(a["damage"]) * boost
	if a.has("heal"):
		a["heal"] = float(a["heal"]) * boost
	if a.has("mods"):
		a["mods"] = AbilityTiers.scaled_mods(a["mods"], boost)
	if a.has("status"):
		var status: Dictionary = (a["status"] as Dictionary).duplicate()
		status["power"] = float(status["power"]) * boost
		a["status"] = status
	return a


## Experience a finished cast earns. `hits` is how many foes it struck,
## `kills` how many it killed, `strongest` the highest Enemy.Rank among them,
## `below` how many levels the highest-level foe struck was under you.
static func cast_xp(cooldown: float, hits: int, kills: int, strongest: int, below: int, effective: bool) -> float:
	if hits <= 0 and not effective:
		return 0.0
	var xp := USE_XP * maxf(1.0, cooldown / XP_COOLDOWN) + KILL_XP * kills
	if hits > 0:
		xp *= RANK_XP[clampi(strongest, 0, RANK_XP.size() - 1)]
		for entry: Array in UNDERLEVELED:
			if below >= int(entry[0]):
				xp *= float(entry[1])
				break
	return xp
