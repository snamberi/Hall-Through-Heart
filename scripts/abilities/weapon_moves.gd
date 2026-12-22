class_name WeaponMoves
extends RefCounted
## Every weapon's own four moves (see AbilityDB, which turns each into an
## ability "wm_<weapon>_<n>"). A move is either a copy of a shared ability
## (its id) or a move of its own. The first two are ready as soon as the
## weapon is in hand; the third opens at mastery 10 and the fourth at 25
## with that kind of weapon.

const UNLOCK: Array[int] = [1, 1, 10, 25]

const FIRE := Color(1.0, 0.55, 0.2)
const FROST := Color(0.6, 0.9, 1.0)
const DARK := Color(0.7, 0.45, 1.0)
const STORM := Color(0.75, 0.9, 1.0)
const HOLY := Color(1.0, 0.92, 0.6)
const BLOOD := Color(1.0, 0.3, 0.4)
const POISON := Color(0.55, 0.95, 0.4)

static var MOVES: Dictionary = _moves()


static func arc(name: String, icon_from: String, damage: float, cooldown: float, degrees: float, reach: float, knockback: float, text: String, extra: Dictionary = {}) -> Dictionary:
	var move := {"name": name, "shape": "arc", "icon_from": icon_from, "damage": damage, "stamina": 12.0 + damage * 5.0, "cooldown": cooldown,
		"arc": degrees, "reach": reach, "knockback": knockback, "text": text}
	move.merge(extra, true)
	return move


static func spin(name: String, icon_from: String, damage: float, cooldown: float, radius: float, hits: int, text: String, extra: Dictionary = {}) -> Dictionary:
	var move := {"name": name, "shape": "spin", "icon_from": icon_from, "damage": damage, "stamina": 18.0 + hits * 4.0, "cooldown": cooldown,
		"radius": radius, "hits": hits, "knockback": 280.0, "text": text}
	move.merge(extra, true)
	return move


static func slam(name: String, icon_from: String, damage: float, cooldown: float, radius: float, distance: float, text: String, extra: Dictionary = {}) -> Dictionary:
	var move := {"name": name, "shape": "slam", "icon_from": icon_from, "damage": damage, "stamina": 24.0, "cooldown": cooldown,
		"radius": radius, "distance": distance, "knockback": 600.0, "text": text}
	move.merge(extra, true)
	return move


static func dash(name: String, icon_from: String, damage: float, cooldown: float, distance: float, text: String, extra: Dictionary = {}) -> Dictionary:
	var move := {"name": name, "shape": "dash", "icon_from": icon_from, "damage": damage, "stamina": 18.0, "cooldown": cooldown,
		"distance": distance, "radius": 46.0, "knockback": 160.0, "text": text}
	move.merge(extra, true)
	return move


static func leap(name: String, icon_from: String, damage: float, cooldown: float, radius: float, distance: float, text: String, extra: Dictionary = {}) -> Dictionary:
	var move := {"name": name, "shape": "leap", "icon_from": icon_from, "damage": damage, "stamina": 28.0, "cooldown": cooldown,
		"radius": radius, "distance": distance, "knockback": 560.0, "text": text}
	move.merge(extra, true)
	return move


static func flurry(name: String, icon_from: String, damage: float, cooldown: float, hits: int, text: String, extra: Dictionary = {}) -> Dictionary:
	var move := {"name": name, "shape": "flurry", "icon_from": icon_from, "damage": damage, "stamina": 16.0 + hits * 2.0, "cooldown": cooldown,
		"hits": hits, "reach": 1.15, "arc": 100.0, "knockback": 80.0, "text": text}
	move.merge(extra, true)
	return move


static func shot(name: String, icon_from: String, damage: float, cooldown: float, count: int, spread: float, text: String, projectile: Dictionary = {}, extra: Dictionary = {}) -> Dictionary:
	var config := {"sprite": 0, "speed": 820.0, "radius": 11.0, "range": 620.0, "knockback": 220.0}
	config.merge(projectile, true)
	var move := {"name": name, "shape": "shot", "icon_from": icon_from, "damage": damage, "stamina": 14.0 + count * 3.0, "cooldown": cooldown,
		"count": count, "spread": spread, "projectile": config, "text": text}
	move.merge(extra, true)
	return move


static func buff(name: String, icon_from: String, cooldown: float, duration: float, mods: Dictionary, color: Color, text: String) -> Dictionary:
	return {"name": name, "shape": "buff", "icon_from": icon_from, "stamina": 18.0, "cooldown": cooldown, "duration": duration, "mods": mods,
		"color": color, "text": text}


## A move of one of the newer shapes (AbilityPatterns), paid in stamina.
static func p(shape: String, name: String, icon_from: String, damage: float, cooldown: float, text: String, extra: Dictionary = {}) -> Dictionary:
	return AbilityPatterns.move(shape, name, icon_from, damage, cooldown, text, extra)


## The same, as magic: paid in mana, growing with magic power.
static func sp(shape: String, name: String, icon_from: String, damage: float, cooldown: float, mana: float, text: String, extra: Dictionary = {}) -> Dictionary:
	return AbilityPatterns.spell(shape, name, icon_from, damage, cooldown, mana, text, extra)


static func burn(power: float = 0.3) -> Dictionary:
	return {"status": {"status": "burn", "duration": 3.0, "power": power}, "color": FIRE}


static func chill(power: float = 0.5) -> Dictionary:
	return {"status": {"status": "chill", "duration": 3.0, "power": power}, "color": FROST}


static func bleed(power: float = 0.25) -> Dictionary:
	return {"status": {"status": "bleed", "duration": 4.0, "power": power}, "color": BLOOD}


## A move's extras with more laid over them.
static func _with(base: Dictionary, more: Dictionary) -> Dictionary:
	var out := base.duplicate(true)
	out.merge(more, true)
	return out


static func poison(power: float = 0.3) -> Dictionary:
	return {"status": {"status": "poison", "duration": 4.0, "power": power}, "color": POISON}


static func _moves() -> Dictionary:
	var magic := {"mana": 18.0, "stamina": 0.0, "magic": true}
	# Each weapon keeps one or two of its plain old moves and plays the rest
	# as one of the newer shapes (AbilityPatterns), so no two weapons fight
	# quite alike.
	return {
		"ninefold_blade": [arc("Nine Cuts", "blade_dance", 1.2, 4.0, 160.0, 1.3, 400.0, "Nine cuts from nine sides in one breath, each in a fallen king's colour; the ninth lands hardest.", {"color": Color(1.0, 0.95, 0.8), "twist": "nine_cuts"}),
			p("rebound", "Oathstride", "shadow_dash", 2.2, 6.0, "Cross the field in a flash; walls and trees throw you back, harder each time, and a beat later an echo of you runs every leg again.", {"color": Color(1.0, 0.9, 0.6), "twist": "oath_echo"}),
			p("rhythm", "Ninefold Beat", "cleaving_storm", 1.6, 0.9, "Strike on the heartbeat: for every beat in time another fallen king swings beside you, each from a new side.", {"color": Color(0.9, 0.8, 1.0), "status": {"status": "burn", "duration": 3.0, "power": 0.3}, "twist": "kings_beat"}),
			p("three_step", "Kingsfall", "earthshatter", 2.6, 12.0, "Thrust, sweep and launch: each step crowns the foes it strikes, and the last brings a king's blade down on every crown.", {"color": Color(1.0, 0.85, 0.5), "stun": 0.4, "twist": "kingsfall"})],
		"club": [arc("Skull Knock", "palm_strike", 2.2, 4.0, 80.0, 1.1, 700.0, "A crack on the head that leaves the foe dazed.", {"stun": 1.2}),
			p("launch", "Uppercut Swing", "dragon_kick", 1.8, 7.0, "Swing up under the chin and send them into the air."),
			p("charge_bank", "Pound Away", "rapid_blows", 1.4, 8.0, "Every plain swing builds a charge; bring them all down at once.", {"stun": 0.5}),
			slam("Pound", "ground_breaker", 2.4, 8.0, 80.0, 50.0, "Bring the club down so hard the ground jumps.", {"stun": 0.6})],
		"sword": ["heavy_slash",
			p("riposte", "Riposte", "heavy_slash", 2.2, 6.0, "Hold your guard: the next blow on you is turned aside and answered with a cut."),
			p("three_step", "Sword Form", "piercing_thrust", 1.5, 7.0, "Thrust, sweep, launch: press again quickly for each step."),
			p("reaper", "Final Cut", "execution", 2.2, 8.0, "A cut that, if it kills, lets you swing again at once.")],
		"flame_sword": [arc("Searing Cut", "heavy_slash", 2.0, 3.5, 130.0, 1.25, 400.0, "A wide cut that sets what it touches alight and leaves a crescent of fire burning on the ground.", _with(burn(), {"twist": "searing_wake"})),
			p("ember_trail", "Flame Trail", "shadow_dash", 0.9, 12.0, "Run, and the ground behind you burns."),
			p("mix", "Combust Cut", "frost_nova", 1.6, 9.0, "A cut that lights a fuse in every foe it touches; a moment later each bursts and lights the foes round it.", {"mix": ["burn", "poison"], "color": FIRE, "twist": "fuse"}),
			slam("Pyre", "meteor", 3.2, 12.0, 120.0, 80.0, "Plunge the blade down and raise a pillar of flame that stands, scorching all round it, then falls in a last burst.", _with(burn(0.5), {"twist": "pyre"}))],
		"frost_sword": [arc("Rime Slash", "heavy_slash", 1.9, 3.5, 120.0, 1.25, 350.0, "A cold cut that slows; foes already chilled freeze solid in a block of ice.", _with(chill(), {"twist": "rime_freeze"})),
			p("boomerang", "Frost Boomerang", "piercing_arrow", 1.5, 6.0, "Fling a curved shard of frost that cuts going out and coming back. Catch it to throw it sooner.", chill(0.5)),
			p("bubble", "Frozen Moment", "frost_nova", 0.5, 22.0, "A dome of frost: foes and their shots crawl, and you strike faster.", {"color": FROST}),
			p("mix", "Shatter Dance", "blade_dance", 1.4, 10.0, "Three turning cuts that lay frost; the last draws blood and shatters every frozen foe into flying ice.", {"mix": ["chill", "bleed"], "color": FROST, "twist": "shatter_dance"})],
		"dark_sword": [arc("Night Cut", "backstab", 2.1, 3.5, 100.0, 1.2, 300.0, "A cut your shadow answers behind you; every foe either strikes gives up a wisp of life that flies back to you.", {"color": DARK, "drain": 0.015, "twist": "night_cut"}),
			p("clone", "Shadow Self", "shadow_step", 1.0, 25.0, "Leave a shadow of yourself that answers your next three moves with its own.", {"color": DARK}),
			p("possess", "Night Whisper", "whirlwind", 1.2, 20.0, "Whisper to a weak foe in the dark: it turns on its friends.", {"color": DARK}),
			p("well", "Black Hole", "spell_void_rift", 2.2, 14.0, "Tear open a hole that drags every foe to its heart, then bursts.", {"color": DARK})],
		"katana": [arc("Iaido", "execution", 2.6, 4.0, 60.0, 1.4, 250.0, "Hold to keep the blade sheathed, let go to draw: you flash forward and, a breath later, all you passed is cut. Wait the full draw for a perfect cut.", {"twist": "iaido"}),
			p("rhythm", "Petal Rhythm", "blade_flurry", 1.3, 0.8, "Cut on the heartbeat: each cut in time throws petals that drift out and cut; at five beats a storm of petals whirls round you.", {"twist": "petals"}),
			p("vault", "Wind Step", "shadow_dash", 1.6, 6.0, "Leap over a foe and land behind it: your next cut is a backstab.", {"charges": 2}),
			p("three_step", "Moon Form", "heavy_slash", 2.0, 10.0, "Three steps of a silver moon: a crescent flies from the thrust, two from the sweep, and the rising cut rings you with a full moon that lifts every foe.", {"twist": "moon"})],
		"stormcaller": [arc("Thunder Cut", "storm_blade", 2.0, 3.5, 110.0, 1.2, 400.0, "A cut the sky answers: a moment later a bolt falls on each foe it struck and leaps to one more.", {"color": STORM, "twist": "thunder_call"}),
			{"name": "Chain Spark", "shape": "chain", "icon_from": "lightning_chain", "damage": 1.4, "mana": 16.0, "cooldown": 6.0, "targets": 4, "reach": 320.0, "jump": 170.0, "color": STORM, "magic": true, "text": "Lightning leaps from the blade between four foes."},
			p("totem", "Storm Spike", "spell_thunderclap", 1.0, 14.0, "Plant a spike of the storm that strikes the nearest foe every second.", {"color": STORM}),
			p("rebound", "Storm Rush", "spell_storm_rush", 1.8, 6.0, "Ride the lightning: each bounce off a wall plants a storm node, and when you stop, lightning joins them all.", {"color": STORM, "stun": 0.3, "twist": "storm_nodes"})],
		"greatsword": ["ground_breaker",
			p("charge_bank", "Overhead", "heavy_slash", 1.6, 8.0, "Each plain swing builds a charge; the overhead spends them all."),
			p("launch", "Uplift", "cleaving_storm", 2.0, 8.0, "Heave a foe into the air on the flat of the blade.", {"arc": 110.0}),
			p("soak", "Brace", "iron_skin", 1.0, 22.0, "Brace behind the blade: it stores the harm you take and lets it out as a blast.")],
		"executioner": [arc("Sentence", "execution", 3.4, 6.0, 70.0, 1.3, 600.0, "A headsman's blow, heaviest of all.", bleed(0.3)),
			p("reaper", "Sentence Carried", "earthshatter", 2.6, 9.0, "If the blow kills, the sentence carries: you leap on the next foe and bring the blade down, harder each time, up to three.", _with(bleed(), {"twist": "sentence"})),
			p("last_stand", "Grim Resolve", "battle_cry", 0.0, 45.0, "For a few seconds you cannot fall, and every blow heals you.", {"color": BLOOD}),
			p("weak_point", "Headsman's Eye", "bloodbath", 0.0, 16.0, "Find where the neck is weakest: blows there stun.", {"color": BLOOD})],
		"pulsebrand": [arc("Heartbeat Cleave", "heavy_slash", 2.6, 4.5, 140.0, 1.3, 600.0, "A cleave that pulses with stolen life.", {"color": BLOOD, "heal": 0.04}),
			p("rhythm", "Pulse", "frost_nova", 1.4, 0.8, "Beat on your heartbeat: each swing is a ring of blood all round you, wider each beat in time, and it heals you.", _with(bleed(), {"twist": "pulse", "arc": 360.0, "reach": 1.3})),
			p("seeds", "Blood Seeds", "earthshatter", 1.4, 10.0, "Bolts of blood take root in foes; cast again and each one bursts.", {"color": BLOOD}),
			p("rewind", "Second Heart", "iron_skin", 1.0, 18.0, "Mark a heartbeat; cast again to return to it and win back the health you lost.", {"color": BLOOD})],
		"axe": ["rend",
			p("three_step", "Woodsman's Form", "rend", 1.8, 8.0, "Chop, sweep, heave: press again quickly for each step."),
			p("boomerang", "Throwing Axe", "whirlwind", 1.8, 5.0, "Throw the axe spinning; it cuts on the way back too. Catch it to throw again sooner."),
			"leap_slam"],
		"reaver": [arc("Gash", "rend", 2.0, 3.5, 110.0, 1.2, 380.0, "A ragged cut that bleeds freely.", bleed(0.35)),
			p("grapple", "Hook Chain", "leap_slam", 1.6, 7.0, "Throw a hooked chain: tap to pull yourself in, hold to drag them to you.", bleed()),
			p("charge_bank", "Butcher's Count", "rapid_blows", 1.4, 9.0, "Count every plain hack; spend the count in one savage burst.", bleed(0.2)),
			"bloodbath"],
		"bloodthirst": [arc("Thirsting Cut", "rend", 2.2, 3.5, 110.0, 1.2, 400.0, "A cut that heals you a little.", {"heal": 0.04, "color": BLOOD}),
			p("reaper", "Blood Harvest", "bloodbath", 2.0, 8.0, "A reaping cut: a kill lets you reap again at once.", {"heal": 0.04, "color": BLOOD}),
			leap("Frenzy Leap", "leap_slam", 2.4, 8.0, 100.0, 200.0, "Leap upon the nearest victim.", bleed()),
			p("thorns", "Blood Thorns", "battle_cry", 0.6, 30.0, "For a while, whoever strikes you bleeds for it.", bleed())],
		"dagger": ["shadow_dash", flurry("Quick Stabs", "blade_flurry", 0.6, 4.0, 4, "Four quick stabs."),
			p("vault", "Backstab", "backstab", 2.0, 6.0, "Vault over a foe and land behind it: your next stab is sure to crit.", {"charges": 2}),
			p("ricochet", "Ricochet Knife", "fan_of_knives", 1.3, 5.0, "A thrown knife that bounces from foe to foe, faster each time.", {"projectile": {"sprite": 0}})],
		"fang": [arc("Venom Bite", "backstab", 1.8, 3.0, 70.0, 1.0, 120.0, "A stab that leaves venom in the wound.", poison(0.35)),
			p("seeds", "Venom Seeds", "fan_of_knives", 1.2, 9.0, "Flick darts that plant venom; cast again and every dart bursts.", poison()),
			p("slide", "Serpent Slide", "shadow_dash", 1.3, 6.0, "Slide low under their blows, biting ankles and knocking them flat.", poison()),
			p("mix", "Festering Fangs", "blade_flurry", 1.2, 9.0, "Bites that leave venom and bleeding together, so the wounds fester.", {"mix": ["poison", "bleed"], "color": POISON})],
		"frostbite": [arc("Frost Prick", "backstab", 1.8, 3.0, 70.0, 1.0, 120.0, "A cold stab that slows.", chill(0.6)),
			p("ricochet", "Bouncing Ice", "fan_of_knives", 1.1, 5.0, "A shard of ice that bounces between foes, chilling each.", chill()),
			dash("Cold Snap", "shadow_dash", 1.6, 5.0, 210.0, "Flash past foes, freezing them in place.", {"stun": 1.0, "color": FROST}),
			p("quicksand", "Black Ice", "frost_nova", 0.5, 16.0, "Ice underfoot: foes slip, crawl and cannot dodge.", {"color": FROST, "status": {"status": "chill", "duration": 1.0, "power": 0.4}})],
		"spear": ["piercing_thrust",
			p("three_step", "Spear Form", "piercing_thrust", 1.5, 6.0, "Thrust, sweep, launch, with the long reach of the spear.", {"reach": 1.6}),
			p("tether", "Circling Spear", "sweeping_arc", 0.5, 10.0, "Plant the point in a foe and circle it, striking as you go."),
			"impale"],
		"halberd": [p("grapple", "Hook and Haul", "piercing_thrust", 1.8, 7.0, "Hook a foe and haul it in (hold), or pull yourself to it (tap).", {"stun": 0.8}),
			spin("Pole Sweep", "sweeping_arc", 1.5, 7.0, 125.0, 1, "A long sweep that keeps the crowd back."),
			p("launch", "Heave", "ground_breaker", 2.2, 8.0, "Get the blade under them and heave them into the air."),
			"impale"],
		"sunfang": [arc("Dawn Thrust", "piercing_thrust", 2.2, 3.5, 50.0, 1.5, 350.0, "A thrust of burning light.", {"color": HOLY}),
			p("beam", "Sunbeam", "spell_holy_lance", 1.4, 10.0, "Hold to pour out a ray of sunlight you can steer.", {"color": HOLY}),
			p("mirror", "Sun Mirror", "spell_radiant_burst", 1.0, 18.0, "A wall of sunlight that throws enemy shots back at them.", {"color": HOLY}),
			slam("Noonfall", "spell_smite", 3.2, 12.0, 120.0, 100.0, "Bring the noon sun down on them.", {"color": HOLY})],
		"heartpiercer": [arc("Heart Thrust", "piercing_thrust", 2.4, 3.5, 40.0, 1.6, 300.0, "Aim for the heart.", bleed(0.3)),
			p("tether", "Heart Tether", "impale", 0.6, 9.0, "Pin a foe on a line of blood and circle it, striking as you go.", bleed()),
			p("weak_point", "Find the Heart", "sweeping_arc", 0.0, 16.0, "Show where the heart beats: blows there stun.", {"color": BLOOD}),
			buff("Pulse of War", "battle_cry", 30.0, 8.0, {"attack_speed": {"percent": 0.2}, "life_steal": {"flat": 0.05}}, BLOOD, "For 8 seconds strike faster and heal from every wound.")],
		"bow": ["piercing_arrow",
			p("charged", "Drawn Shot", "rapid_volley", 1.4, 4.0, "Hold to draw; let go on a heartbeat for a sure critical hit."),
			"rapid_volley",
			p("turret", "Crossbow Stand", "explosive_arrow", 0.6, 22.0, "Set down a crossbow that shoots wherever you aim.")],
		"splitshot": [shot("Splitting Arrow", "rapid_volley", 1.0, 3.5, 3, 30.0, "One arrow that splits in three."),
			p("ricochet", "Bank Shot", "multishot", 1.2, 6.0, "An arrow that glances off walls and foes, faster each time.", {"projectile": {"sprite": 0}}),
			p("charged", "Long Shot", "piercing_arrow", 1.8, 6.0, "Hold to draw a long, slow shot that flies far and true.", {"projectile": {"range": 900.0, "pierce": true}}),
			"rain_of_arrows"],
		"heartstring": [shot("Heartseeker", "piercing_arrow", 2.2, 4.0, 1, 0.0, "An arrow that bleeds what it strikes.", {"pierce": true}, bleed(0.3)),
			p("pack", "Blood Hounds", "rapid_volley", 0.8, 25.0, "Mark the nearest foes: hounds of blood hunt only them.", bleed()),
			p("catch", "Catch and Return", "explosive_arrow", 1.4, 14.0, "Snatch shots out of the air and send them back at their archers."),
			buff("Steady Pulse", "hunters_mark", 30.0, 10.0, {"critical_chance": {"flat": 0.15}, "attack_speed": {"percent": 0.15}}, BLOOD, "For 10 seconds your aim is sure and your hand quick.")],
		"staff": [shot("Arcane Bolt", "arcane_barrage", 1.4, 2.5, 1, 0.0, "A bolt of raw magic.", {"sprite": 2, "speed": 700.0}, magic),
			"arcane_barrage",
			sp("magnet", "Force Pull", "frost_nova", 1.2, 12.0, 20.0, "Pull everything near in, loot and small foes alike, then blast them away."),
			"meteor"],
		"altar_staff": [shot("Altar Light", "spell_holy_lance", 1.6, 2.5, 1, 0.0, "A bolt of the altar's light.", {"sprite": 2, "pierce": true}, magic),
			sp("orbit", "Prayer Lights", "arcane_missiles", 1.2, 18.0, 20.0, "Small lights circle you, stopping shots; cast again to send one off.", {"color": HOLY}),
			spin("Hallowed Ground", "spell_radiant_burst", 1.4, 9.0, 130.0, 1, "Light bursts round you and heals you.", {"heal": 0.08, "mana": 22.0, "stamina": 0.0, "magic": true, "color": HOLY}),
			sp("rune_loop", "Holy Circle", "meteor", 2.6, 14.0, 28.0, "Draw a holy circle round your foes by running; closing it brings down the light.", {"color": HOLY})],
		"ember_staff": [shot("Ember Bolt", "spell_fire_bolt", 1.5, 2.5, 1, 0.0, "A spitting bolt of fire.", {"sprite": 2, "speed": 680.0}, {"mana": 14.0, "stamina": 0.0, "magic": true, "color": FIRE}),
			spin("Flame Ring", "spell_flame_ring", 1.4, 8.0, 120.0, 1, "Fire rushes out round you.", {"mana": 20.0, "stamina": 0.0, "magic": true, "color": FIRE, "status": {"status": "burn", "duration": 3.0, "power": 0.3}}),
			sp("beam", "Flame Beam", "spell_meteor", 1.3, 10.0, 24.0, "Hold to pour out a stream of fire you can steer.", {"color": FIRE, "status": {"status": "burn", "duration": 3.0, "power": 0.3}}),
			sp("mix", "Steam Burst", "meteor", 1.4, 9.0, 22.0, "A spray of fire and frost at once: the steam blinds them.", {"mix": ["burn", "chill"], "color": Color(0.95, 0.9, 0.85)})],
		"wispkeeper": [shot("Wisp Bolt", "arcane_missiles", 1.3, 2.5, 2, 12.0, "Two little wisps dart out.", {"sprite": 2}, magic),
			{"name": "Wisp Chain", "shape": "chain", "icon_from": "lightning_chain", "damage": 1.3, "mana": 18.0, "cooldown": 6.0, "targets": 5, "reach": 320.0, "jump": 170.0, "color": Color(0.6, 1.0, 0.9), "magic": true, "text": "A wisp jumps between five foes."},
			sp("totem", "Wisp Watch", "iron_skin", 0.8, 16.0, 22.0, "Leave a wisp on watch that strikes the nearest foe every second.", {"color": Color(0.6, 1.0, 0.9)}),
			sp("steal", "Wisp Thief", "frost_nova", 0.0, 20.0, 18.0, "A wisp steals a foe's shield or strength and brings it to you.", {"color": Color(0.6, 1.0, 0.9)})],
	}
