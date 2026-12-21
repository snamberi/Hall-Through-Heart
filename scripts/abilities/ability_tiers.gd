class_name AbilityTiers
extends RefCounted
## Ability tiers (I-IV): how an ability works, never how strong it is (that
## is mastery, see AbilityMastery). Every ability keeps its purpose; each
## tier adds to it, by the kind of move it is ("shape"):
##   Tier I    the base ability
##   Tier II   more of what it does (wider, longer, one more)
##   Tier III  a new mechanic (an echo, an aftershock, piercing shots...)
##   Tier IV   its unique finishing mechanic (a wave, a finale, a blast...)
##
## Where the tier comes from (see AbilityUser.tier):
##   weapon and style moves   that weapon's mastery level
##   universal abilities, spells   character level
##   class abilities          the class tier (HeroClasses.class_tier)
## Upgrading a tier keeps the ability's mastery level and experience.

const MAX_TIER := 4
const NAMES: Array[String] = ["", "I", "II", "III", "IV"]
## For levelled abilities: share of the way from where it unlocks to the
## top level at which each tier comes.
const TIER_AT: Array[float] = [0.0, 0.0, 0.15, 0.4, 0.75]

## What each tier adds, by shape (index = tier).
const TEXT := {
	"arc": ["", "", "Wider, heavier swing.", "An echo swing follows at half strength.", "Sends a cutting wave on ahead."],
	"flurry": ["", "", "One more strike.", "The last strike lands twice as hard.", "Every strike leaves its mark: foes bleed."],
	"spin": ["", "", "Wider circle.", "One more turn, and the first one drags foes in.", "Ends in a bursting finale around you."],
	"slam": ["", "", "Wider blast.", "An aftershock follows.", "Stuns everything it catches."],
	"leap": ["", "", "Wider landing.", "An aftershock follows the landing.", "You land guarded: much less harm for 3 seconds."],
	"dash": ["", "", "Rush further.", "A blast where the rush ends.", "Striking a foe gives back half the cooldown."],
	"shot": ["", "", "One more shot.", "Shots pierce through foes.", "Shots burst where they strike."],
	"chain": ["", "", "Leaps to two more foes.", "Chills everything it strikes.", "The last foe struck bursts."],
	"buff": ["", "", "Lasts a quarter longer.", "Its boons are a third stronger.", "Also heals a tenth of your health."],
	"blink": ["", "", "Untouchable for longer.", "A blast where you left.", "You step out quickened for 3 seconds."],
	"veil": ["", "", "Lasts longer.", "Bursts out around you as you vanish.", "Also heals you as you vanish."],
	"summon": ["", "", "Calls one more.", "Two more may stand at once.", "Calls a third, and one more may stand."],
}


## An ability as it works at a tier: a copy with its tier's changes.
static func apply(base: Dictionary, tier: int) -> Dictionary:
	var a := base.duplicate(true)
	a["tier"] = tier
	if tier < 2:
		return a
	match str(a.get("shape", "")):
		"arc":
			a["arc"] = minf(float(a["arc"]) * 1.2, 300.0)
			a["knockback"] = float(a["knockback"]) * 1.2
			if tier >= 3:
				a["echo"] = 0.5
			if tier >= 4:
				a["wave"] = 0.8
		"flurry":
			a["hits"] = int(a["hits"]) + 1
			if tier >= 3:
				a["finisher"] = 2.0
			if tier >= 4 and not a.has("status"):
				a["status"] = {"status": "bleed", "duration": 4.0, "power": 0.25}
		"spin":
			a["radius"] = float(a["radius"]) * 1.15
			if tier >= 3:
				a["hits"] = int(a["hits"]) + 1
				a["pull"] = true
			if tier >= 4:
				a["finale"] = 1.5
		"slam":
			a["radius"] = float(a["radius"]) * 1.15
			if tier >= 3:
				a["echo"] = 0.6
			if tier >= 4:
				a["stun"] = maxf(float(a.get("stun", 0.0)), 0.8)
		"leap":
			a["radius"] = float(a["radius"]) * 1.15
			if tier >= 3:
				a["echo"] = 0.5
			if tier >= 4:
				a["landing_guard"] = 3.0
		"dash":
			a["distance"] = float(a["distance"]) * 1.2
			if tier >= 3:
				a["end_blast"] = 0.7
			if tier >= 4:
				a["refund"] = 0.5
		"shot":
			a["count"] = int(a["count"]) + 1
			a["spread"] = maxf(float(a.get("spread", 0.0)), 10.0)
			var shot: Dictionary = a["projectile"]
			if tier >= 3:
				shot["pierce"] = true
			if tier >= 4:
				shot["explode"] = maxf(float(shot.get("explode", 0.0)), 56.0)
		"chain":
			a["targets"] = int(a["targets"]) + 2
			if tier >= 3 and not a.has("status"):
				a["status"] = {"status": "chill", "duration": 2.0, "power": 0.35}
			if tier >= 4:
				a["last_blast"] = 1.0
		"buff":
			a["duration"] = float(a["duration"]) * 1.25
			if tier >= 3:
				a["mods"] = scaled_mods(a.get("mods", {}), 1.3)
			if tier >= 4:
				a["heal"] = float(a.get("heal", 0.0)) + 0.1
		"blink":
			a["guard"] = 0.8
			if tier >= 3:
				a["origin_blast"] = 0.8
			if tier >= 4:
				a["haste"] = 3.0
		"veil":
			a["duration"] = float(a["duration"]) * 1.3
			if tier >= 3 and float(a.get("damage", 0.0)) <= 0.0:
				a["damage"] = 0.8
				a["radius"] = 90.0
				a["knockback"] = 300.0
			if tier >= 4:
				a["heal"] = float(a.get("heal", 0.0)) + 0.15
		"summon":
			var spec: Dictionary = a["summon"]
			spec["count"] = int(spec.get("count", 1)) + 1
			if tier >= 3:
				spec["limit"] = int(spec.get("limit", 3)) + 2
			if tier >= 4:
				spec["count"] = int(spec["count"]) + 1
				spec["limit"] = int(spec["limit"]) + 1
		_:
			# The forty newer shapes keep their tiers with them.
			AbilityPatterns.apply_tier(a, tier)
	return a


## Stat modifiers made stronger by `factor`. A cut to damage taken never
## goes past MOST_GUARD (no one becomes untouchable).
const MOST_GUARD := -0.8


static func scaled_mods(mods: Dictionary, factor: float) -> Dictionary:
	var out := {}
	for stat: String in mods:
		var mod: Dictionary = (mods[stat] as Dictionary).duplicate()
		for key: String in mod:
			mod[key] = float(mod[key]) * factor
		if stat == "damage_taken" and mod.has("percent"):
			mod["percent"] = maxf(float(mod["percent"]), MOST_GUARD)
		out[stat] = mod
	return out


## The tier of a levelled ability: 0 while locked, then I to IV as `level`
## climbs from `unlock` towards `top`.
static func tier_for(level: int, unlock: int, top: int) -> int:
	if level < unlock:
		return 0
	var span := maxf(float(top - unlock), 1.0)
	var tier := 1
	for t in range(2, MAX_TIER + 1):
		if level >= unlock + roundi(span * TIER_AT[t]):
			tier = t
	return tier


## The level a levelled ability reaches a tier at.
static func level_for(tier: int, unlock: int, top: int) -> int:
	return unlock + roundi(maxf(float(top - unlock), 1.0) * TIER_AT[clampi(tier, 1, MAX_TIER)])


## What a tier adds to an ability (empty for Tier I).
static func text(ability: Dictionary, tier: int) -> String:
	var shape := str(ability.get("shape", ""))
	if AbilityPatterns.is_pattern(shape):
		return AbilityPatterns.tier_text(shape, tier)
	var lines: Array = TEXT.get(shape, [])
	return str(lines[tier]) if tier < lines.size() else ""
