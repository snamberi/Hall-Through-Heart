class_name AbilityPatterns
extends RefCounted
## The forty newer ways an ability can play (its "shape"), beside the twelve
## first ones (arc, spin, slam, shot, buff, dash, leap, flurry, chain, blink,
## veil, summon). Each shape here has a group, its defaults, how its tiers
## grow it, and how its range preview is drawn; PatternRunner plays them out.
##
## Also kept here, since every shape shares them:
##   branches   at tier III each ability takes one of two ways (AbilityUser.branches)
##   runes      one small add-on per ability, swapped in the Abilities screen
##   pairs      "setup" moves leave foes Primed; "payoff" moves hit Primed foes harder
##   unbound    with a full Ego bar every ability plays as a bigger form
##   charges    "charges": n lets an ability be held n times over

const GROUPS := {
	"movement": "Movement", "zone": "Zone", "shot": "Shot", "summon": "Summon",
	"combo": "Combo", "defense": "Defense", "trick": "Trick", "classic": "Classic",
}

## shape -> {name, group, pair ("setup", "payoff" or ""), text (one line on
## how it plays), tiers [II, III, IV]}
const SHAPES := {
	# --- movement
	"grapple": {"name": "Grapple", "group": "movement", "pair": "setup", "text": "Tap to pull yourself to a foe or wall; hold to drag the foe to you.",
		"tiers": ["Reaches further.", "Arriving bursts around you.", "Whatever you drag in is stunned for longer."]},
	"rebound": {"name": "Rebound", "group": "movement", "pair": "", "text": "Dash; walls and trees throw you back the other way, each bounce harder.",
		"tiers": ["One more bounce.", "Each bounce bursts.", "Bounces stun what they strike."]},
	"rewind": {"name": "Rewind", "group": "movement", "pair": "", "text": "Drop a mark; cast again within a few seconds to snap back and win back lost health.",
		"tiers": ["The mark lasts longer.", "Snapping back bursts and stuns where you land.", "Snapping back clears your ailments and keeps you safe a moment."]},
	"slide": {"name": "Slide", "group": "movement", "pair": "setup", "text": "A low slide under shots that knocks foes off their feet.",
		"tiers": ["Slides further.", "Ends with a kick that throws one foe up.", "You get up quickened."]},
	"vault": {"name": "Vault", "group": "movement", "pair": "setup", "text": "Leap over a foe and land behind it: your next blow is a backstab.",
		"tiers": ["Wider landing.", "Foes near the landing lose sight of you.", "The backstab hits far harder."]},
	"tether": {"name": "Tether", "group": "movement", "pair": "", "text": "Latch onto a foe and circle it, striking as you go.",
		"tiers": ["Circles longer.", "Cuts every foe you pass.", "Ends in a burst where you let go."]},
	# --- zones
	"ember_trail": {"name": "Trail", "group": "zone", "pair": "setup", "text": "The ground you run over burns for a while.",
		"tiers": ["Lasts longer.", "The burning ground lingers.", "When it ends, every burning patch flares up."]},
	"well": {"name": "Gravity Well", "group": "zone", "pair": "setup", "text": "A well that slowly drags foes to its middle, then pops.",
		"tiers": ["Wider pull.", "The pop stuns.", "It crushes what it holds as it pulls."]},
	"mirror": {"name": "Mirror", "group": "zone", "pair": "", "text": "A line of light that throws enemy shots back at them.",
		"tiers": ["A longer wall.", "Foes who cross it are cut and thrown back.", "It ends by breaking forward as a wave."]},
	"quicksand": {"name": "Quicksand", "group": "zone", "pair": "setup", "text": "Sinking ground: foes in it barely move and cannot dodge.",
		"tiers": ["Wider.", "The sand is poisoned.", "When it ends it swallows them: a stun and a crushing blow."]},
	"bubble": {"name": "Time Bubble", "group": "zone", "pair": "setup", "text": "A dome where foes and their shots crawl and you strike faster.",
		"tiers": ["Lasts longer.", "Enemy shots inside stop dead.", "When it ends, everything inside is stunned."]},
	"rune_loop": {"name": "Rune Loop", "group": "zone", "pair": "payoff", "text": "Run a circle round your foes; closing the loop makes it erupt.",
		"tiers": ["More time to close it.", "The eruption stuns.", "It erupts twice."]},
	"totem": {"name": "Totem", "group": "zone", "pair": "", "text": "Plant a totem that strikes the nearest foe every second.",
		"tiers": ["Stands longer.", "Each strike leaps to a second foe.", "It ends in a blast."]},
	# --- shots that play differently
	"boomerang": {"name": "Boomerang", "group": "shot", "pair": "", "text": "Hits going out and coming back; catch it to cut its cooldown.",
		"tiers": ["Flies further.", "It cuts deep: foes bleed.", "Throws two."]},
	"ricochet": {"name": "Ricochet", "group": "shot", "pair": "", "text": "Bounces off walls and foes, faster each time.",
		"tiers": ["Two more bounces.", "Bursts on every bounce.", "Throws two."]},
	"charged": {"name": "Charged Shot", "group": "shot", "pair": "payoff", "text": "Hold to charge; let go on a heartbeat for a critical hit.",
		"tiers": ["Charges harder.", "A full charge pierces and bursts.", "Letting go on the beat gives back half the cooldown."]},
	"seeds": {"name": "Seed and Bloom", "group": "shot", "pair": "setup", "text": "Hits plant seeds; cast again and every seed bursts.",
		"tiers": ["One more seed.", "Blooms spread poison.", "Wider blooms that stun."]},
	"beam": {"name": "Beam", "group": "shot", "pair": "", "text": "Hold to pour out a ray you steer; it burns hotter the longer it stays on one foe.",
		"tiers": ["A longer ray.", "It sets foes alight.", "Letting go bursts at its end."]},
	"orbit": {"name": "Orbit", "group": "shot", "pair": "", "text": "Blades circle you and block hits; cast again to fire one off.",
		"tiers": ["One more blade.", "Fired blades fly back to you.", "Blades burst where they strike."]},
	# --- summons
	"decoy": {"name": "Decoy", "group": "summon", "pair": "setup", "text": "A dummy that draws foes off you and explodes when it breaks.",
		"tiers": ["Lasts longer.", "Foes near it are chilled.", "A far bigger blast that stuns."]},
	"clone": {"name": "Shadow Clone", "group": "summon", "pair": "", "text": "A copy of you answers your next few abilities with its own.",
		"tiers": ["Answers one more.", "The clone hits nearly as hard as you.", "It bursts when it fades."]},
	"turret": {"name": "Turret", "group": "summon", "pair": "", "text": "Set down a crossbow that shoots wherever you aim.",
		"tiers": ["Stands longer.", "Its bolts pierce.", "Fires two bolts at a time."]},
	"possess": {"name": "Possess", "group": "summon", "pair": "", "text": "Take over a weak foe and turn it on its friends.",
		"tiers": ["Holds it longer.", "It hits harder and draws blood.", "It bursts when you let go."]},
	"pack": {"name": "Hunt Pack", "group": "summon", "pair": "payoff", "text": "Spirit wolves that only hunt the foes you have marked.",
		"tiers": ["One more wolf.", "Bites bleed.", "The first bite on each foe stuns."]},
	# --- combos and timing
	"rhythm": {"name": "Rhythm", "group": "combo", "pair": "", "text": "Strike on the heartbeat: each hit on the beat is stronger, up to five.",
		"tiers": ["A wider swing.", "At five beats the swing sends out a shockwave.", "Missing the beat only loses one."]},
	"charge_bank": {"name": "Charge Bank", "group": "combo", "pair": "payoff", "text": "Your plain hits store charges; this spends them all at once.",
		"tiers": ["Holds two more.", "Each charge widens the blast.", "Spending six or more is free to cast again."]},
	"reaper": {"name": "Reaper", "group": "combo", "pair": "payoff", "text": "A kill with it lets you cast it again at once.",
		"tiers": ["A wider swing.", "Each kill heals you a little.", "The free cast hits twice as hard."]},
	"mix": {"name": "Element Mix", "group": "combo", "pair": "setup", "text": "Lays two ailments at once, so they react on the spot.",
		"tiers": ["A wider spray.", "Stronger reactions.", "Reactions spread to foes nearby."]},
	"three_step": {"name": "Three-Step", "group": "combo", "pair": "", "text": "Thrust, sweep, launch: press again quickly for the next step.",
		"tiers": ["Reaches further.", "The launch holds them up longer.", "A fourth step: a crushing slam."]},
	"launch": {"name": "Launch", "group": "combo", "pair": "setup", "text": "Knock a foe into the air: it cannot act and takes more.",
		"tiers": ["Up for longer.", "They take more while aloft.", "They crash down hard."]},
	# --- defense
	"riposte": {"name": "Riposte", "group": "defense", "pair": "payoff", "text": "Hold a stance: the next blow on you is cancelled and answered.",
		"tiers": ["Held longer.", "The answer stuns.", "The answer cuts all around you."]},
	"soak": {"name": "Soak Shield", "group": "defense", "pair": "", "text": "A shield that stores the harm it takes and lets it out as a blast.",
		"tiers": ["Holds more.", "Heals you by part of what it held.", "The blast stuns."]},
	"thorns": {"name": "Thorns", "group": "defense", "pair": "", "text": "Foes that hit you take part of it back.",
		"tiers": ["Returns more.", "Returned blows bleed.", "It bursts when it ends."]},
	"last_stand": {"name": "Last Stand", "group": "defense", "pair": "", "text": "You cannot fall for a few seconds, and your hits heal you.",
		"tiers": ["Lasts longer.", "You hit harder while it holds.", "Ends with a strong heal."]},
	"catch": {"name": "Catch", "group": "defense", "pair": "", "text": "Grab shots out of the air and throw them back at who sent them.",
		"tiers": ["Held longer.", "Thrown-back shots pierce.", "Thrown-back shots burst."]},
	# --- tricks
	"magnet": {"name": "Magnet", "group": "trick", "pair": "setup", "text": "Pull in loot, shots and small foes, then shove them all away.",
		"tiers": ["Wider pull.", "Pulled foes are stunned.", "The shove chills."]},
	"detonate": {"name": "Mark and Detonate", "group": "trick", "pair": "setup", "text": "Mark several foes; cast again to set every mark off.",
		"tiers": ["Marks two more.", "Marked foes take more from everything.", "Each blast catches the foes around it."]},
	"steal": {"name": "Steal", "group": "trick", "pair": "", "text": "Take a foe's shield or strength for yourself.",
		"tiers": ["Keeps it longer.", "Also heals you.", "Steals from every foe nearby."]},
	"weak_point": {"name": "Weak Point", "group": "trick", "pair": "setup", "text": "Shows a glowing spot on a foe; hitting it stuns.",
		"tiers": ["One more strike on the spot.", "Hitting it leaves the foe open to a finisher.", "Hits on the spot always crit."]},
	"twincast": {"name": "Twincast", "group": "trick", "pair": "", "text": "Your next ability fires twice, for a price in health.",
		"tiers": ["Costs less health.", "The second cast is at full strength.", "A twinned spell gives its mana back."]},
}

## The first twelve shapes, for the group and the pairing.
const CLASSIC := {
	"arc": "payoff", "flurry": "", "spin": "", "slam": "payoff", "shot": "", "chain": "", "buff": "", "dash": "",
	"leap": "payoff", "blink": "", "veil": "", "summon": "",
}

## Numbers every ability of a shape starts with (a move overrides any).
const DEFAULTS := {
	"grapple": {"reach": 360.0, "radius": 56.0, "knockback": 220.0, "stun": 0.5},
	"rebound": {"distance": 260.0, "radius": 44.0, "bounces": 2, "knockback": 260.0, "growth": 0.35},
	"rewind": {"window": 4.0, "radius": 90.0, "knockback": 420.0},
	"slide": {"distance": 220.0, "radius": 40.0, "stun": 0.9, "knockback": 60.0},
	"vault": {"distance": 230.0, "radius": 60.0, "knockback": 200.0, "backstab": 3.0},
	"tether": {"reach": 320.0, "duration": 1.6, "radius": 70.0, "hits": 8, "knockback": 0.0},
	"ember_trail": {"duration": 5.0, "radius": 26.0, "knockback": 0.0, "patch_life": 3.0, "status": {"status": "burn", "duration": 3.0, "power": 0.35}, "color": Color(1.0, 0.55, 0.2)},
	"well": {"distance": 200.0, "radius": 150.0, "duration": 2.5, "pull": 230.0, "knockback": 420.0},
	"mirror": {"distance": 70.0, "length": 160.0, "duration": 5.0, "knockback": 250.0, "color": Color(0.85, 0.95, 1.0)},
	"quicksand": {"distance": 170.0, "radius": 120.0, "duration": 5.0, "slow": 0.75, "knockback": 0.0, "color": Color(0.85, 0.72, 0.45)},
	"bubble": {"radius": 160.0, "duration": 5.0, "slow": 0.5, "haste": 0.2, "knockback": 0.0, "color": Color(0.7, 0.85, 1.0)},
	"rune_loop": {"window": 4.0, "min_path": 260.0, "knockback": 500.0, "color": Color(0.95, 0.85, 0.5)},
	"totem": {"distance": 50.0, "duration": 8.0, "interval": 1.0, "reach": 230.0, "targets": 1, "knockback": 120.0, "color": Color(0.75, 0.9, 1.0)},
	"boomerang": {"count": 1, "spread": 0.0, "catch_refund": 0.5, "projectile": {"sprite": 0, "speed": 620.0, "radius": 15.0, "range": 340.0, "pierce": true, "returns": true, "knockback": 180.0}},
	"ricochet": {"count": 1, "spread": 0.0, "projectile": {"sprite": 1, "speed": 520.0, "radius": 13.0, "range": 1100.0, "bounces": 4, "speedup": 1.15, "knockback": 160.0}},
	"charged": {"count": 1, "spread": 0.0, "charge": 1.2, "most": 3.0, "projectile": {"sprite": 0, "speed": 1000.0, "radius": 14.0, "range": 720.0, "knockback": 400.0}},
	"seeds": {"count": 3, "spread": 30.0, "window": 6.0, "bloom": 70.0, "knockback": 260.0, "projectile": {"sprite": 1, "speed": 700.0, "radius": 11.0, "range": 480.0, "seed": true, "knockback": 80.0}, "color": Color(0.55, 0.95, 0.45)},
	"beam": {"duration": 2.0, "length": 380.0, "half": 16.0, "heat": 0.25, "knockback": 0.0},
	"orbit": {"blades": 3, "duration": 10.0, "radius": 46.0, "knockback": 200.0},
	"decoy": {"distance": 110.0, "duration": 5.0, "radius": 110.0, "knockback": 520.0},
	"clone": {"echoes": 3, "duration": 8.0, "share": 0.6, "radius": 70.0, "knockback": 200.0},
	"turret": {"duration": 8.0, "interval": 0.6, "count": 1, "projectile": {"sprite": 0, "speed": 900.0, "radius": 10.0, "range": 560.0, "knockback": 120.0}},
	"possess": {"reach": 260.0, "duration": 8.0, "interval": 0.7, "radius": 60.0, "knockback": 200.0},
	"pack": {"wolves": 2, "duration": 10.0, "interval": 0.55, "marks": 3, "reach": 320.0, "knockback": 160.0},
	"rhythm": {"reach": 1.2, "arc": 110.0, "knockback": 260.0, "stacks": 5, "per_stack": 0.25},
	"charge_bank": {"most": 8, "per_charge": 0.5, "radius": 110.0, "knockback": 600.0},
	"reaper": {"reach": 1.3, "arc": 90.0, "knockback": 300.0, "window": 3.0},
	"mix": {"reach": 1.7, "arc": 70.0, "knockback": 200.0, "mix": ["burn", "chill"], "combo_power": 1.0},
	"three_step": {"reach": 1.4, "arc": 120.0, "knockback": 300.0, "window": 1.4, "air": 1.0},
	"launch": {"reach": 1.2, "arc": 80.0, "knockback": 0.0, "air": 1.2},
	"riposte": {"duration": 1.5, "reach": 1.6, "arc": 160.0, "knockback": 500.0},
	"soak": {"duration": 4.0, "most": 0.35, "radius": 140.0, "knockback": 600.0},
	"thorns": {"duration": 8.0, "share": 0.4, "radius": 90.0, "knockback": 300.0},
	"last_stand": {"duration": 4.0, "leech": 0.03},
	"catch": {"duration": 2.0, "radius": 72.0, "knockback": 260.0},
	"magnet": {"radius": 260.0, "pull_time": 0.5, "knockback": 900.0},
	"detonate": {"targets": 5, "reach": 360.0, "window": 8.0, "radius": 80.0, "knockback": 400.0},
	"steal": {"reach": 220.0, "duration": 8.0},
	"weak_point": {"reach": 340.0, "duration": 6.0, "hits": 3, "stun": 1.2},
	"twincast": {"health_cost": 0.08, "window": 8.0, "share": 0.7},
}


static func is_pattern(shape: String) -> bool:
	return SHAPES.has(shape)


static func all_shapes() -> Array[String]:
	var out: Array[String] = []
	for shape: String in CLASSIC:
		out.append(shape)
	for shape: String in SHAPES:
		out.append(shape)
	return out


## A move of a newer shape, with that shape's numbers under the move's own.
## Stamina comes from its damage unless `extra` names a cost.
static func move(shape: String, name: String, icon_from: String, damage: float, cooldown: float, text: String, extra: Dictionary = {}) -> Dictionary:
	var a: Dictionary = (DEFAULTS.get(shape, {}) as Dictionary).duplicate(true)
	a["name"] = name
	a["shape"] = shape
	a["icon_from"] = icon_from
	a["damage"] = damage
	# Moves made to be pressed on every heartbeat cost little each time.
	a["stamina"] = roundf(4.0 + damage * 2.0) if shape == "rhythm" else roundf(12.0 + damage * 5.0)
	a["cooldown"] = cooldown
	a["text"] = text
	for key: String in extra:
		if key == "projectile" and a.has("projectile"):
			(a["projectile"] as Dictionary).merge(extra[key], true)
		else:
			a[key] = extra[key]
	return a


## The same, as a spell: paid in mana and growing with magic power.
static func spell(shape: String, name: String, icon_from: String, damage: float, cooldown: float, mana: float, text: String, extra: Dictionary = {}) -> Dictionary:
	var with_cost := {"mana": mana, "stamina": 0.0, "magic": true}
	with_cost.merge(extra, true)
	return move(shape, name, icon_from, damage, cooldown, text, with_cost)


static func group_of(shape: String) -> String:
	if SHAPES.has(shape):
		return str(SHAPES[shape]["group"])
	return "classic"


static func pair_of(ability: Dictionary) -> String:
	if ability.has("pair"):
		return str(ability["pair"])
	var shape := str(ability.get("shape", ""))
	if SHAPES.has(shape):
		return str(SHAPES[shape]["pair"])
	return str(CLASSIC.get(shape, ""))


## What a tier of a newer shape adds (empty for tier I or an old shape).
static func tier_text(shape: String, tier: int) -> String:
	if not SHAPES.has(shape) or tier < 2:
		return ""
	var lines: Array = SHAPES[shape]["tiers"]
	return str(lines[tier - 2]) if tier - 2 < lines.size() else ""


## Tiers II-IV of a newer shape: more, then a new mechanic, then its last word.
## Never touches the cooldown (that is mastery's).
static func apply_tier(a: Dictionary, tier: int) -> void:
	var shape := str(a.get("shape", ""))
	var t3: bool = tier >= 3
	var t4: bool = tier >= 4
	match shape:
		"grapple":
			a["reach"] = float(a["reach"]) * 1.2
			if t3:
				a["arrive_blast"] = 0.6
			if t4:
				a["stun"] = maxf(float(a.get("stun", 0.0)), 1.2)
		"rebound":
			a["bounces"] = int(a["bounces"]) + 1
			if t3:
				a["bounce_blast"] = 0.6
			if t4:
				a["bounce_stun"] = 0.6
		"rewind":
			a["window"] = float(a["window"]) + 1.5
			if t3:
				a["stun"] = maxf(float(a.get("stun", 0.0)), 0.6)
				a["return_blast"] = true
			if t4:
				a["cleanse"] = true
		"slide":
			a["distance"] = float(a["distance"]) * 1.2
			if t3:
				a["kick_up"] = 0.8
			if t4:
				a["haste"] = 3.0
		"vault":
			a["radius"] = float(a["radius"]) * 1.2
			if t3:
				a["vanish"] = true
			if t4:
				a["backstab_power"] = 0.75
		"tether":
			a["duration"] = float(a["duration"]) * 1.25
			a["hits"] = int(a["hits"]) + 2
			if t3:
				a["sweep"] = true
			if t4:
				a["finish_blast"] = 1.0
		"ember_trail":
			a["duration"] = float(a["duration"]) * 1.3
			if t3:
				a["patch_life"] = float(a["patch_life"]) + 2.0
			if t4:
				a["flare"] = 0.8
		"well":
			a["radius"] = float(a["radius"]) * 1.15
			if t3:
				a["stun"] = maxf(float(a.get("stun", 0.0)), 0.8)
			if t4:
				a["crush"] = 0.15
		"mirror":
			a["length"] = float(a["length"]) * 1.3
			if t3:
				a["cuts"] = 0.4
			if t4:
				a["wave"] = 1.0
		"quicksand":
			a["radius"] = float(a["radius"]) * 1.15
			if t3 and not a.has("status"):
				a["status"] = {"status": "poison", "duration": 3.0, "power": 0.25}
			if t4:
				a["swallow"] = 1.5
		"bubble":
			a["duration"] = float(a["duration"]) * 1.3
			if t3:
				a["stop_shots"] = true
			if t4:
				a["end_stun"] = 1.0
		"rune_loop":
			a["window"] = float(a["window"]) + 1.5
			if t3:
				a["stun"] = maxf(float(a.get("stun", 0.0)), 1.0)
			if t4:
				a["twice"] = true
		"totem":
			a["duration"] = float(a["duration"]) * 1.3
			if t3:
				a["targets"] = int(a["targets"]) + 1
			if t4:
				a["end_blast"] = 1.2
		"boomerang":
			var shot: Dictionary = a["projectile"]
			shot["range"] = float(shot["range"]) * 1.2
			if t3 and not a.has("status"):
				a["status"] = {"status": "bleed", "duration": 4.0, "power": 0.25}
			if t4:
				a["count"] = int(a["count"]) + 1
				a["spread"] = maxf(float(a.get("spread", 0.0)), 24.0)
		"ricochet":
			var shot: Dictionary = a["projectile"]
			shot["bounces"] = int(shot.get("bounces", 3)) + 2
			if t3:
				shot["bounce_burst"] = 46.0
			if t4:
				a["count"] = int(a["count"]) + 1
				a["spread"] = maxf(float(a.get("spread", 0.0)), 30.0)
		"charged":
			a["most"] = float(a["most"]) + 0.5
			if t3:
				a["full_pierce"] = true
			if t4:
				a["beat_refund"] = 0.5
		"seeds":
			a["count"] = int(a["count"]) + 1
			if t3:
				a["bloom_poison"] = true
			if t4:
				a["bloom"] = float(a["bloom"]) * 1.5
				a["stun"] = maxf(float(a.get("stun", 0.0)), 0.5)
		"beam":
			a["length"] = float(a["length"]) * 1.2
			if t3 and not a.has("status"):
				a["status"] = {"status": "burn", "duration": 2.0, "power": 0.2}
			if t4:
				a["end_blast"] = 1.0
		"orbit":
			a["blades"] = int(a["blades"]) + 1
			if t3:
				a["blades_return"] = true
			if t4:
				a["blade_burst"] = 50.0
		"decoy":
			a["duration"] = float(a["duration"]) * 1.3
			if t3:
				a["decoy_chill"] = true
			if t4:
				a["radius"] = float(a["radius"]) * 1.4
				a["stun"] = maxf(float(a.get("stun", 0.0)), 1.0)
		"clone":
			a["echoes"] = int(a["echoes"]) + 1
			if t3:
				a["share"] = 0.85
			if t4:
				a["fade_blast"] = 1.0
		"turret":
			a["duration"] = float(a["duration"]) * 1.3
			if t3:
				(a["projectile"] as Dictionary)["pierce"] = true
			if t4:
				a["count"] = int(a.get("count", 1)) + 1
		"possess":
			a["duration"] = float(a["duration"]) * 1.25
			if t3:
				a["fury"] = 1.5
			if t4:
				a["release_blast"] = 1.2
		"pack":
			a["wolves"] = int(a["wolves"]) + 1
			if t3 and not a.has("status"):
				a["status"] = {"status": "bleed", "duration": 4.0, "power": 0.2}
			if t4:
				a["howl"] = 0.8
		"rhythm":
			a["arc"] = minf(float(a["arc"]) * 1.2, 300.0)
			if t3:
				a["shockwave"] = 1.0
			if t4:
				a["forgiving"] = true
		"charge_bank":
			a["most"] = int(a["most"]) + 2
			if t3:
				a["grow"] = 8.0
			if t4:
				a["bank_refund"] = 6
		"reaper":
			a["arc"] = minf(float(a["arc"]) * 1.2, 300.0)
			if t3:
				a["kill_heal"] = 0.05
			if t4:
				a["free_power"] = 2.0
		"mix":
			a["arc"] = minf(float(a["arc"]) * 1.25, 300.0)
			if t3:
				a["combo_power"] = 1.5
			if t4:
				a["spread_combo"] = 100.0
		"three_step":
			a["reach"] = float(a["reach"]) * 1.2
			if t3:
				a["air"] = float(a["air"]) + 0.6
			if t4:
				a["fourth"] = 1.8
		"launch":
			a["air"] = float(a["air"]) + 0.4
			if t3:
				a["aloft_power"] = true
			if t4:
				a["crash"] = 0.8
		"riposte":
			a["duration"] = float(a["duration"]) * 1.3
			if t3:
				a["stun"] = maxf(float(a.get("stun", 0.0)), 1.0)
			if t4:
				a["all_round"] = true
		"soak":
			a["most"] = float(a["most"]) * 1.3
			if t3:
				a["soak_heal"] = 0.3
			if t4:
				a["stun"] = maxf(float(a.get("stun", 0.0)), 0.8)
		"thorns":
			a["share"] = float(a["share"]) * 1.3
			if t3 and not a.has("status"):
				a["status"] = {"status": "bleed", "duration": 4.0, "power": 0.3}
			if t4:
				a["end_blast"] = 1.2
		"last_stand":
			a["duration"] = float(a["duration"]) * 1.25
			if t3:
				a["mods"] = {"physical_damage": {"percent": 0.2}, "magic_power": {"percent": 0.2}}
			if t4:
				a["end_heal"] = 0.2
		"catch":
			a["duration"] = float(a["duration"]) * 1.3
			if t3:
				a["throw_pierce"] = true
			if t4:
				a["throw_burst"] = 50.0
		"magnet":
			a["radius"] = float(a["radius"]) * 1.2
			if t3:
				a["stun"] = maxf(float(a.get("stun", 0.0)), 0.6)
			if t4 and not a.has("status"):
				a["status"] = {"status": "chill", "duration": 3.0, "power": 0.5}
		"detonate":
			a["targets"] = int(a["targets"]) + 2
			if t3:
				a["exposed"] = true
			if t4:
				a["radius"] = float(a["radius"]) * 1.5
		"steal":
			a["duration"] = float(a["duration"]) * 1.3
			if t3:
				a["heal"] = float(a.get("heal", 0.0)) + 0.1
			if t4:
				a["steal_all"] = true
		"weak_point":
			a["hits"] = int(a["hits"]) + 1
			if t3:
				a["opens"] = true
			if t4:
				a["sure_crit"] = true
		"twincast":
			a["health_cost"] = float(a["health_cost"]) * 0.6
			if t3:
				a["share"] = 1.0
			if t4:
				a["mana_back"] = true


# ----------------------------------------------------------- branches

## At tier III every ability takes one of two ways. Which pair it is offered
## depends on what it is: a damaging move, a defensive or boon move, or one
## that leaves something in the world (zones and summons).
const BRANCHES := {
	"attack": [
		{"id": "ruin", "name": "Ruin", "text": "Hits 30% harder, and leaves foes burning if it would leave nothing."},
		{"id": "command", "name": "Command", "text": "Stuns what it strikes and throws it 40% further."},
	],
	"guard": [
		{"id": "endure", "name": "Endure", "text": "Lasts 40% longer and holds 30% more."},
		{"id": "swift", "name": "Swift", "text": "Costs half as much, and heals a little when cast."},
	],
	"field": [
		{"id": "many", "name": "Many", "text": "Wider, and one more of whatever it calls or throws."},
		{"id": "long", "name": "Long", "text": "Stays half as long again."},
	],
}


static func branch_kind(ability: Dictionary) -> String:
	var group := group_of(str(ability.get("shape", "")))
	if group in ["zone", "summon"] or str(ability.get("shape", "")) == "summon":
		return "field"
	if float(ability.get("damage", 0.0)) <= 0.0 or group == "defense" or str(ability.get("shape", "")) in ["buff", "veil"]:
		return "guard"
	return "attack"


static func branch_options(ability: Dictionary) -> Array:
	return BRANCHES[branch_kind(ability)]


static func branch_name(ability: Dictionary, branch: String) -> String:
	for option: Dictionary in branch_options(ability):
		if option["id"] == branch:
			return str(option["name"])
	return ""


static func _apply_branch(a: Dictionary, branch: String) -> void:
	match branch:
		"ruin":
			a["damage"] = float(a.get("damage", 0.0)) * 1.3
			if not a.has("status") and not a.has("mix"):
				a["status"] = {"status": "burn", "duration": 3.0, "power": 0.25}
		"command":
			a["stun"] = maxf(float(a.get("stun", 0.0)), 0.6)
			a["knockback"] = float(a.get("knockback", 0.0)) * 1.4
			if a.has("projectile"):
				var shot: Dictionary = a["projectile"]
				shot["knockback"] = float(shot.get("knockback", 200.0)) * 1.4
		"endure":
			for key: String in ["duration", "window"]:
				if a.has(key):
					a[key] = float(a[key]) * 1.4
			for key: String in ["most", "share"]:
				if a.has(key) and a[key] is float:
					a[key] = float(a[key]) * 1.3
			if a.has("mods"):
				a["mods"] = AbilityTiers.scaled_mods(a["mods"], 1.3)
		"swift":
			a["cost_cut"] = 0.5
			a["heal"] = float(a.get("heal", 0.0)) + 0.05
		"many":
			for key: String in ["radius", "length", "reach"]:
				if a.has(key) and float(a[key]) > 2.0:
					a[key] = float(a[key]) * 1.2
			for key: String in ["count", "wolves", "blades", "echoes", "targets"]:
				if a.has(key):
					a[key] = int(a[key]) + 1
			if a.has("summon"):
				var spec: Dictionary = a["summon"]
				spec["count"] = int(spec.get("count", 1)) + 1
		"long":
			for key: String in ["duration", "window"]:
				if a.has(key):
					a[key] = float(a[key]) * 1.5
			if a.has("summon"):
				var spec: Dictionary = a["summon"]
				spec["limit"] = int(spec.get("limit", 3)) + 1


# --------------------------------------------------------------- runes

## One rune per ability, from tier II. Each opens at a character level.
const RUNES := {
	"pull": {"name": "Rune of Pulling", "level": 20, "text": "Foes it strikes are drawn toward you."},
	"ember": {"name": "Rune of Embers", "level": 40, "text": "Foes it strikes burn."},
	"frost": {"name": "Rune of Frost", "level": 60, "text": "Foes it strikes are chilled."},
	"venom": {"name": "Rune of Venom", "level": 90, "text": "Foes it strikes are poisoned."},
	"thunder": {"name": "Rune of Thunder", "level": 120, "text": "Foes it strikes are stunned a moment."},
	"spark": {"name": "Rune of Sparks", "level": 160, "text": "Lightning leaps from what it strikes to one more foe."},
	"leech": {"name": "Rune of Leeching", "level": 200, "text": "Heals you for each foe it strikes."},
	"trail": {"name": "Rune of Trails", "level": 260, "text": "Leaves burning ground where you cast it."},
	"haste": {"name": "Rune of Haste", "level": 330, "text": "You move faster for a moment after casting it."},
	"echo": {"name": "Rune of Echoes", "level": 420, "text": "A faint second burst follows where it struck."},
}


static func runes_open(level: int) -> Array[String]:
	var out: Array[String] = []
	for id: String in RUNES:
		if level >= int(RUNES[id]["level"]):
			out.append(id)
	return out


static func _apply_rune(a: Dictionary, rune: String) -> void:
	match rune:
		"pull":
			a["rune_pull"] = true
		"ember":
			if not a.has("status"):
				a["status"] = {"status": "burn", "duration": 3.0, "power": 0.25}
			else:
				a["rune_status"] = {"status": "burn", "duration": 3.0, "power": 0.25}
		"frost":
			if not a.has("status"):
				a["status"] = {"status": "chill", "duration": 2.5, "power": 0.4}
			else:
				a["rune_status"] = {"status": "chill", "duration": 2.5, "power": 0.4}
		"venom":
			if not a.has("status"):
				a["status"] = {"status": "poison", "duration": 4.0, "power": 0.25}
			else:
				a["rune_status"] = {"status": "poison", "duration": 4.0, "power": 0.25}
		"thunder":
			a["stun"] = maxf(float(a.get("stun", 0.0)), 0.3)
		"spark":
			a["rune_spark"] = 0.5
		"leech":
			a["rune_leech"] = 0.01
		"trail":
			a["rune_trail"] = true
		"haste":
			a["rune_haste"] = 2.5
		"echo":
			a["rune_echo"] = 0.35
	a["rune"] = rune


# ------------------------------------------------------------- unbound

## With the Ego bar full (Unbound) every ability plays as a bigger form.
const UNBOUND_TEXT := "Unbound: hits 40% harder and reaches further, with one more of whatever it throws or calls."


static func _apply_unbound(a: Dictionary) -> void:
	a["unbound"] = true
	a["damage"] = float(a.get("damage", 0.0)) * 1.4
	for key: String in ["radius", "length", "arc"]:
		if a.has(key) and float(a[key]) > 2.0:
			a[key] = minf(float(a[key]) * 1.25, 330.0) if key == "arc" else float(a[key]) * 1.25
	for key: String in ["duration"]:
		if a.has(key):
			a[key] = float(a[key]) * 1.3
	for key: String in ["count", "wolves", "blades", "echoes", "targets", "hits"]:
		if a.has(key):
			a[key] = int(a[key]) + 1
	if a.has("mods"):
		a["mods"] = AbilityTiers.scaled_mods(a["mods"], 1.25)


## An ability with its branch, rune and Unbound form laid on top.
static func finish(a: Dictionary, branch: String, rune: String, unbound: bool) -> Dictionary:
	if branch != "" and int(a.get("tier", 1)) >= 3:
		_apply_branch(a, branch)
		a["branch"] = branch
	if rune != "" and int(a.get("tier", 1)) >= 2:
		_apply_rune(a, rune)
	if unbound:
		_apply_unbound(a)
	return a


# ------------------------------------------------------------- preview

const SHOT_START := 18.0


## The range preview of a newer shape (see AbilityPreview.shapes_for).
static func preview(ability: Dictionary, weapon_reach: float, dir: Vector2, _pointer: Vector2) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var shape := str(ability.get("shape", ""))
	var radius := maxf(float(ability.get("radius", 0.0)), 1.0)
	var distance := float(ability.get("distance", 0.0))
	match shape:
		"grapple", "tether", "possess", "steal", "weak_point", "detonate":
			var reach := maxf(float(ability.get("reach", 300.0)), 1.0)
			out.append({"kind": "range", "radius": reach})
			out.append({"kind": "lane", "from": Vector2.ZERO, "dir": dir, "length": reach, "half": 10.0})
		"rebound", "slide":
			out.append({"kind": "range", "radius": maxf(distance + radius, 1.0)})
			out.append({"kind": "lane", "from": Vector2.ZERO, "dir": dir, "length": maxf(distance, 1.0), "half": maxf(radius, 6.0)})
		"vault":
			out.append({"kind": "range", "radius": maxf(distance + radius, 1.0)})
			out.append({"kind": "path", "from": Vector2.ZERO, "to": dir * maxf(distance, 1.0)})
			out.append({"kind": "disc", "at": dir * distance, "radius": radius})
		"well", "quicksand", "decoy", "totem":
			out.append({"kind": "range", "radius": maxf(distance + radius, 1.0)})
			out.append({"kind": "disc", "at": dir * distance, "radius": radius})
		"mirror":
			var length := maxf(float(ability.get("length", 160.0)), 1.0)
			var side := dir.orthogonal()
			out.append({"kind": "range", "radius": maxf(distance, 1.0) + length * 0.5})
			out.append({"kind": "lane", "from": dir * distance - side * length * 0.5, "dir": side, "length": length, "half": 6.0})
		"bubble", "magnet", "soak", "charge_bank", "thorns", "catch", "rewind":
			out.append({"kind": "range", "radius": radius})
			out.append({"kind": "disc", "at": Vector2.ZERO, "radius": radius})
		"boomerang", "ricochet", "charged", "seeds", "turret":
			var shot: Dictionary = ability.get("projectile", {})
			var length := maxf(float(shot.get("range", 500.0)), 1.0)
			if shape == "ricochet":
				length = minf(length, 600.0)
			out.append({"kind": "range", "radius": SHOT_START + length})
			var count := maxi(int(ability.get("count", 1)), 1)
			for i in count:
				var offset := 0.0 if count == 1 else lerpf(-0.5, 0.5, i / float(count - 1)) * deg_to_rad(float(ability.get("spread", 0.0)))
				var lane_dir := dir.rotated(offset)
				out.append({"kind": "lane", "from": lane_dir * SHOT_START, "dir": lane_dir, "length": length, "half": maxf(float(shot.get("radius", 10.0)), 1.0)})
		"beam":
			var length := maxf(float(ability.get("length", 380.0)), 1.0)
			out.append({"kind": "range", "radius": length})
			out.append({"kind": "lane", "from": Vector2.ZERO, "dir": dir, "length": length, "half": maxf(float(ability.get("half", 16.0)), 1.0)})
		"rhythm", "reaper", "mix", "three_step", "launch", "riposte":
			var swing := maxf(weapon_reach * float(ability.get("reach", 1.0)), 1.0)
			if str(ability.get("twist", "")) == "pulse":
				# Pulse beats a ring all round you (SwordTwists).
				out.append({"kind": "range", "radius": swing})
				out.append({"kind": "disc", "at": Vector2.ZERO, "radius": swing})
				return out
			out.append({"kind": "range", "radius": swing})
			out.append({"kind": "cone", "dir": dir, "reach": swing, "arc": float(ability.get("arc", 90.0))})
		_:
			out.append({"kind": "self", "radius": 22.0})
	return out
