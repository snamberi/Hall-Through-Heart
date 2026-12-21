class_name AbilityDB
extends RefCounted
## Every weapon ability. Ids are stable; names and numbers are free to change.
##
## A weapon ability has "weapon" and "mastery": it sits on slots 1-2 while
## that weapon type is in hand and unlocks at that mastery level.
## A class ability has "class" and "level": it sits on slots 3-4 for that
## class and unlocks at that character level.
## Costs are "stamina" and/or "mana". "magic": true scales with magic damage.
## "shape" picks how it plays out (see AbilityUser):
##   shot    fires "count" projectiles spread over "spread" degrees
##   buff    a timed bonus: "duration" seconds of "mods"
##   chain   lightning that jumps between up to "targets" enemies
##   arc     one heavy swing in a cone
##   spin    hits everything around the player
##   slam    delayed blast on the ground in front
##   dash    rush forward, hitting what is passed through
##   leap    dash, then a blast where the player lands
##   flurry  several quick swings
## "damage" multiplies the player's physical damage per hit.

## How abilities grow: each has a tier (I-IV, how it works; AbilityTiers)
## and its own mastery (1-100, how strong and cheap it is; AbilityMastery).

const BASE_ABILITIES := {
	# --- swords
	"heavy_slash": {
		"name": "Heavy Slash", "weapon": "swords", "mastery": 10, "icon": 26, "shape": "arc",
		"damage": 2.2, "stamina": 20.0, "cooldown": 4.0, "reach": 1.3, "arc": 160.0, "knockback": 620.0,
		"text": "A wide, heavy swing that throws enemies back.",
	},
	"whirlwind": {
		"name": "Whirlwind", "weapon": "swords", "mastery": 50, "icon": 27, "shape": "spin",
		"damage": 1.3, "stamina": 30.0, "cooldown": 8.0, "radius": 96.0, "hits": 3, "knockback": 260.0,
		"text": "Spin three times, cutting everything around you.",
	},
	# --- greatswords
	"ground_breaker": {
		"name": "Ground Breaker", "weapon": "greatswords", "mastery": 10, "icon": 28, "shape": "slam",
		"damage": 2.8, "stamina": 30.0, "cooldown": 6.0, "radius": 100.0, "distance": 70.0, "knockback": 700.0,
		"text": "Smash the ground ahead, blasting everything nearby.",
	},
	"cleaving_storm": {
		"name": "Cleaving Storm", "weapon": "greatswords", "mastery": 50, "icon": 27, "shape": "spin",
		"damage": 2.0, "stamina": 40.0, "cooldown": 10.0, "radius": 120.0, "hits": 2, "knockback": 480.0,
		"text": "Two great sweeping circles that clear the space around you.",
	},
	# --- axes
	"rend": {
		"name": "Rend", "weapon": "axes", "mastery": 10, "icon": 26, "shape": "arc",
		"damage": 1.8, "stamina": 20.0, "cooldown": 5.0, "reach": 1.2, "arc": 140.0, "knockback": 400.0,
		"status": {"status": "bleed", "duration": 5.0, "power": 0.35},
		"text": "A tearing chop that leaves enemies bleeding.",
	},
	"leap_slam": {
		"name": "Leap Slam", "weapon": "axes", "mastery": 50, "icon": 28, "shape": "leap",
		"damage": 2.4, "stamina": 35.0, "cooldown": 9.0, "radius": 95.0, "distance": 190.0, "knockback": 600.0,
		"text": "Leap forward and crash down where you land.",
	},
	# --- daggers
	"shadow_dash": {
		"name": "Shadow Dash", "weapon": "daggers", "mastery": 10, "icon": 29, "shape": "dash",
		"damage": 1.8, "stamina": 20.0, "cooldown": 4.0, "distance": 230.0, "radius": 46.0, "knockback": 120.0,
		"text": "Dart through enemies, cutting each one you pass. You cannot be hurt mid-dash.",
	},
	"blade_flurry": {
		"name": "Blade Flurry", "weapon": "daggers", "mastery": 50, "icon": 31, "shape": "flurry",
		"damage": 0.7, "stamina": 30.0, "cooldown": 7.0, "hits": 6, "reach": 1.2, "arc": 100.0, "knockback": 60.0,
		"text": "Six stabs faster than the eye can follow.",
	},
	# --- spears
	"piercing_thrust": {
		"name": "Piercing Thrust", "weapon": "spears", "mastery": 10, "icon": 30, "shape": "arc",
		"damage": 2.4, "stamina": 20.0, "cooldown": 4.0, "reach": 1.7, "arc": 26.0, "knockback": 560.0,
		"text": "A long thrust that runs through every enemy in a line.",
	},
	"sweeping_arc": {
		"name": "Sweeping Arc", "weapon": "spears", "mastery": 50, "icon": 27, "shape": "spin",
		"damage": 1.7, "stamina": 30.0, "cooldown": 8.0, "radius": 130.0, "hits": 1, "knockback": 520.0,
		"text": "Swing the shaft in a full circle, knocking everything away.",
	},
	# --- unarmed
	"palm_strike": {
		"name": "Palm Strike", "weapon": "unarmed", "mastery": 10, "icon": 30, "shape": "arc",
		"damage": 2.0, "stamina": 15.0, "cooldown": 3.0, "reach": 1.3, "arc": 70.0, "knockback": 800.0,
		"text": "An open-handed blow that sends one enemy flying.",
	},
	"rapid_blows": {
		"name": "Rapid Blows", "weapon": "unarmed", "mastery": 50, "icon": 31, "shape": "flurry",
		"damage": 0.8, "stamina": 25.0, "cooldown": 6.0, "hits": 5, "reach": 1.2, "arc": 100.0, "knockback": 80.0,
		"text": "Five punches in the time of one.",
	},
	# --- bows
	"piercing_arrow": {
		"name": "Piercing Arrow", "weapon": "bows", "mastery": 10, "icon": 30, "shape": "shot",
		"damage": 2.2, "stamina": 20.0, "cooldown": 5.0, "count": 1, "spread": 0.0,
		"projectile": {"sprite": 0, "speed": 950.0, "radius": 13.0, "range": 680.0, "pierce": true, "knockback": 300.0},
		"text": "A heavy arrow that passes through every enemy in its path.",
	},
	"rapid_volley": {
		"name": "Rapid Volley", "weapon": "bows", "mastery": 50, "icon": 31, "shape": "shot",
		"damage": 0.9, "stamina": 30.0, "cooldown": 8.0, "count": 5, "spread": 40.0,
		"projectile": {"sprite": 0, "speed": 780.0, "radius": 10.0, "range": 520.0, "knockback": 160.0},
		"text": "Loose five arrows in a fan.",
	},
	# --- staves
	"arcane_barrage": {
		"name": "Arcane Barrage", "weapon": "staves", "mastery": 10, "icon": 30, "shape": "shot", "magic": true,
		"damage": 1.3, "mana": 15.0, "cooldown": 5.0, "count": 3, "spread": 24.0,
		"projectile": {"sprite": 1, "speed": 620.0, "radius": 12.0, "range": 520.0, "knockback": 200.0, "color": Color(0.75, 0.55, 1.0)},
		"text": "Three bolts of raw magic.",
	},
	"frost_nova": {
		"name": "Frost Nova", "weapon": "staves", "mastery": 50, "icon": 27, "shape": "spin", "magic": true,
		"damage": 1.8, "mana": 25.0, "cooldown": 10.0, "radius": 150.0, "hits": 1, "knockback": 300.0,
		"status": {"status": "chill", "duration": 4.0, "power": 0.5}, "color": Color(0.6, 0.9, 1.0),
		"text": "A burst of cold that damages and slows everything around you.",
	},
	# --- third abilities, at mastery 200
	"blade_dance": {
		"name": "Blade Dance", "weapon": "swords", "mastery": 200, "icon": 31, "shape": "flurry",
		"damage": 1.0, "stamina": 35.0, "cooldown": 12.0, "hits": 5, "reach": 1.3, "arc": 140.0, "knockback": 120.0,
		"text": "Five sweeping cuts in a blur.",
	},
	"earthshatter": {
		"name": "Earthshatter", "weapon": "greatswords", "mastery": 200, "icon": 28, "shape": "slam",
		"damage": 3.8, "stamina": 45.0, "cooldown": 14.0, "radius": 150.0, "distance": 90.0, "knockback": 820.0,
		"text": "A blow that cracks the ground across a huge area.",
	},
	"bloodbath": {
		"name": "Bloodbath", "weapon": "axes", "mastery": 200, "icon": 27, "shape": "spin",
		"damage": 1.6, "stamina": 40.0, "cooldown": 12.0, "radius": 110.0, "hits": 2, "knockback": 300.0,
		"status": {"status": "bleed", "duration": 5.0, "power": 0.3},
		"text": "Two wild circles that leave everything nearby bleeding.",
	},
	"fan_of_knives": {
		"name": "Fan of Knives", "weapon": "daggers", "mastery": 200, "icon": 31, "shape": "shot",
		"damage": 1.1, "stamina": 30.0, "cooldown": 9.0, "count": 7, "spread": 110.0,
		"projectile": {"sprite": 0, "speed": 820.0, "radius": 10.0, "range": 360.0, "knockback": 140.0},
		"text": "Throw seven blades in a wide fan.",
	},
	"impale": {
		"name": "Impale", "weapon": "spears", "mastery": 200, "icon": 29, "shape": "dash",
		"damage": 2.8, "stamina": 35.0, "cooldown": 10.0, "distance": 280.0, "radius": 50.0, "knockback": 500.0,
		"text": "Charge spear-first through everything in your way.",
	},
	"explosive_arrow": {
		"name": "Explosive Arrow", "weapon": "bows", "mastery": 200, "icon": 28, "shape": "shot",
		"damage": 2.6, "stamina": 35.0, "cooldown": 10.0, "count": 1, "spread": 0.0,
		"projectile": {"sprite": 0, "speed": 820.0, "radius": 12.0, "range": 600.0, "explode": 110.0, "knockback": 420.0,
			"status": {"status": "burn", "duration": 3.0, "power": 0.2}, "color": Color(1.0, 0.6, 0.2)},
		"text": "An arrow that bursts into flame where it lands.",
	},
	"meteor": {
		"name": "Meteor", "weapon": "staves", "mastery": 200, "icon": 28, "shape": "slam", "magic": true,
		"damage": 3.6, "mana": 40.0, "cooldown": 14.0, "radius": 140.0, "distance": 190.0, "knockback": 700.0,
		"status": {"status": "burn", "duration": 4.0, "power": 0.25}, "color": Color(1.0, 0.55, 0.2),
		"text": "Call down fire on a spot ahead of you.",
	},
	"dragon_kick": {
		"name": "Dragon Kick", "weapon": "unarmed", "mastery": 200, "icon": 29, "shape": "leap",
		"damage": 3.0, "stamina": 35.0, "cooldown": 10.0, "radius": 90.0, "distance": 220.0, "knockback": 760.0,
		"text": "A flying kick that bowls enemies over.",
	},
	# --- class abilities
	"battle_cry": {
		"name": "Battle Cry", "class": "warrior", "level": 10, "icon": 28, "shape": "buff",
		"stamina": 20.0, "cooldown": 20.0, "duration": 8.0, "mods": {"physical_damage": {"percent": 0.25}},
		"color": Color(1.0, 0.5, 0.3), "text": "Roar, dealing 25% more damage for 8 seconds.",
	},
	"crushing_leap": {
		"name": "Crushing Leap", "class": "warrior", "level": 25, "icon": 28, "shape": "leap",
		"damage": 2.6, "stamina": 30.0, "cooldown": 10.0, "radius": 100.0, "distance": 200.0, "knockback": 620.0,
		"text": "Leap at your enemies and land with a crushing blow.",
	},
	"shield_bash": {
		"name": "Shield Bash", "class": "guardian", "level": 10, "icon": 26, "shape": "riposte",
		"damage": 2.2, "stamina": 20.0, "cooldown": 7.0, "duration": 1.6, "reach": 1.2, "arc": 120.0, "knockback": 820.0, "stun": 0.8,
		"text": "Raise the shield: the next blow on you is caught and answered with a bash that leaves them reeling.",
	},
	"iron_skin": {
		"name": "Iron Skin", "class": "guardian", "level": 25, "icon": 5, "shape": "buff",
		"stamina": 20.0, "cooldown": 20.0, "duration": 6.0, "mods": {"damage_taken": {"percent": -0.4}},
		"color": Color(0.7, 0.8, 0.9), "text": "Take 40% less damage for 6 seconds.",
	},
	"hunters_mark": {
		"name": "Hunter's Mark", "class": "ranger", "level": 10, "icon": 40, "shape": "pack",
		"damage": 0.9, "stamina": 15.0, "cooldown": 24.0, "duration": 10.0, "wolves": 2, "marks": 3,
		"color": Color(0.6, 1.0, 0.5), "text": "Mark up to three foes: spirit wolves hunt only them for 10 seconds.",
	},
	"shadow_step": {
		"name": "Shadow Step", "class": "ranger", "level": 25, "icon": 29, "shape": "slide",
		"damage": 0.9, "stamina": 18.0, "cooldown": 6.0, "charges": 2, "distance": 260.0, "radius": 40.0, "stun": 0.9, "knockback": 60.0,
		"text": "A long, low slide under arrows that knocks foes off their feet. Holds two uses.",
	},
	"backstab": {
		"name": "Backstab", "class": "assassin", "level": 10, "icon": 3, "shape": "vault",
		"damage": 2.4, "stamina": 20.0, "cooldown": 6.0, "charges": 2, "distance": 230.0, "radius": 60.0, "knockback": 200.0, "backstab": 3.0,
		"text": "Vault over a foe and land behind it: your next blow is a sure, brutal critical hit. Holds two uses.",
	},
	"execution": {
		"name": "Execution", "class": "assassin", "level": 25, "icon": 15, "shape": "reaper",
		"damage": 4.0, "stamina": 35.0, "cooldown": 14.0, "reach": 1.1, "arc": 60.0, "knockback": 300.0, "window": 3.0,
		"text": "A killing blow. If it kills, you may strike again at once.",
	},
	"fireball": {
		"name": "Fireball", "class": "mage", "level": 10, "icon": 18, "shape": "shot", "magic": true,
		"damage": 2.4, "mana": 20.0, "cooldown": 5.0, "count": 1, "spread": 0.0,
		"projectile": {"sprite": 2, "speed": 520.0, "radius": 14.0, "range": 520.0, "explode": 90.0, "knockback": 360.0,
			"status": {"status": "burn", "duration": 3.0, "power": 0.25}, "color": Color(1.0, 0.6, 0.2)},
		"text": "A ball of fire that explodes and sets enemies alight.",
	},
	"lightning_chain": {
		"name": "Lightning Chain", "class": "mage", "level": 25, "icon": 37, "shape": "chain", "magic": true,
		"damage": 1.6, "mana": 25.0, "cooldown": 8.0, "targets": 5, "reach": 340.0, "jump": 180.0,
		"color": Color(0.7, 0.85, 1.0), "text": "Lightning that leaps between up to five enemies.",
	},
	"enchanted_strike": {
		"name": "Enchanted Strike", "class": "spellblade", "level": 10, "icon": 19, "shape": "mix", "magic": true,
		"damage": 1.8, "stamina": 10.0, "mana": 10.0, "cooldown": 6.0, "reach": 1.4, "arc": 120.0, "knockback": 300.0, "mix": ["burn", "chill"],
		"color": Color(1.0, 0.75, 0.5), "text": "A swing of fire and frost at once: the two meet in a blinding burst of steam.",
	},
	"elemental_burst": {
		"name": "Elemental Burst", "class": "spellblade", "level": 25, "icon": 27, "shape": "spin", "magic": true,
		"damage": 2.0, "mana": 25.0, "cooldown": 10.0, "radius": 130.0, "hits": 1, "knockback": 400.0,
		"status": {"status": "chill", "duration": 3.0, "power": 0.4}, "color": Color(0.6, 0.9, 1.0),
		"text": "Release stored magic in a freezing ring.",
	},
	# --- class abilities learned deeper in each class tree
	"war_stomp": {
		"name": "War Stomp", "class": "warrior", "level": 30, "icon": 28, "shape": "slam",
		"damage": 2.6, "stamina": 30.0, "cooldown": 9.0, "radius": 130.0, "distance": 0.0, "knockback": 700.0,
		"status": {"status": "chill", "duration": 2.0, "power": 0.6}, "text": "Stamp the ground, battering and staggering everything nearby.",
	},
	"blade_storm": {
		"name": "Unyielding", "class": "warrior", "level": 45, "icon": 27, "shape": "last_stand",
		"stamina": 35.0, "cooldown": 50.0, "duration": 5.0, "leech": 0.04,
		"color": Color(1.0, 0.5, 0.4), "text": "For 5 seconds you cannot fall, and every blow you land heals you.",
	},
	"guardian_charge": {
		"name": "Guardian Charge", "class": "guardian", "level": 30, "icon": 29, "shape": "dash",
		"damage": 2.0, "stamina": 25.0, "cooldown": 8.0, "distance": 260.0, "radius": 50.0, "knockback": 700.0,
		"text": "Charge forward, flattening anything in the way.",
	},
	"bastion": {
		"name": "Bastion", "class": "guardian", "level": 45, "icon": 5, "shape": "soak",
		"damage": 1.0, "stamina": 30.0, "cooldown": 26.0, "duration": 4.0, "most": 0.45, "radius": 150.0, "knockback": 700.0,
		"color": Color(0.9, 0.85, 0.5), "text": "Plant your feet: for 4 seconds the harm you take is stored, then let out as a blast around you.",
	},
	"multishot": {
		"name": "Multishot", "class": "ranger", "level": 30, "icon": 31, "shape": "shot",
		"damage": 1.3, "stamina": 25.0, "cooldown": 6.0, "count": 3, "spread": 18.0,
		"projectile": {"sprite": 0, "speed": 880.0, "radius": 11.0, "range": 600.0, "pierce": true, "knockback": 200.0},
		"text": "Three piercing arrows at once.",
	},
	"rain_of_arrows": {
		"name": "Rain of Arrows", "class": "ranger", "level": 45, "icon": 31, "shape": "slam",
		"damage": 3.0, "stamina": 40.0, "cooldown": 14.0, "radius": 150.0, "distance": 220.0, "knockback": 200.0,
		"text": "Darken the sky over a spot ahead of you.",
	},
	"smoke_bomb": {
		"name": "Smoke Bomb", "class": "assassin", "level": 30, "icon": 29, "shape": "buff",
		"stamina": 20.0, "cooldown": 18.0, "duration": 6.0, "mods": {"dodge_efficiency": {"percent": 0.6}, "move_speed": {"percent": 0.25}, "critical_chance": {"flat": 0.15}},
		"color": Color(0.6, 0.6, 0.65), "text": "Vanish in smoke: faster, slipperier, and deadlier for 6 seconds.",
	},
	"death_mark": {
		"name": "Death Mark", "class": "assassin", "level": 45, "icon": 15, "shape": "detonate",
		"damage": 2.4, "stamina": 30.0, "cooldown": 22.0, "targets": 4, "reach": 360.0, "window": 8.0, "radius": 70.0, "knockback": 300.0,
		"color": Color(0.8, 0.2, 0.25), "text": "Mark up to four foes for death; cast again and every mark bursts.",
	},
	"arcane_missiles": {
		"name": "Arcane Missiles", "class": "mage", "level": 30, "icon": 30, "shape": "orbit", "magic": true,
		"damage": 1.2, "mana": 25.0, "cooldown": 16.0, "blades": 4, "duration": 10.0, "radius": 46.0, "knockback": 160.0,
		"color": Color(0.75, 0.55, 1.0), "text": "Four missiles circle you, stopping shots and cutting what comes near; cast again to send one off.",
	},
	"blizzard": {
		"name": "Blizzard", "class": "mage", "level": 45, "icon": 27, "shape": "bubble", "magic": true,
		"damage": 0.6, "mana": 40.0, "cooldown": 22.0, "radius": 180.0, "duration": 6.0, "slow": 0.6, "haste": 0.2,
		"status": {"status": "chill", "duration": 3.0, "power": 0.4}, "color": Color(0.7, 0.9, 1.0),
		"text": "A dome of howling ice where time freezes: foes and their shots crawl, and you strike faster.",
	},
	"arcane_dash": {
		"name": "Arcane Dash", "class": "spellblade", "level": 30, "icon": 29, "shape": "rewind", "magic": true,
		"damage": 1.2, "mana": 15.0, "cooldown": 12.0, "window": 4.0, "radius": 90.0, "knockback": 420.0, "color": Color(0.75, 0.55, 1.0),
		"text": "Leave a rune where you stand; cast again within 4 seconds to snap back to it and win back the health you lost.",
	},
	"storm_blade": {
		"name": "Storm Blade", "class": "spellblade", "level": 45, "icon": 37, "shape": "chain", "magic": true,
		"damage": 2.2, "stamina": 15.0, "mana": 25.0, "cooldown": 10.0, "targets": 6, "reach": 300.0, "jump": 200.0,
		"color": Color(0.7, 0.85, 1.0), "text": "Lightning leaps from your blade through six enemies.",
	},
	# --- spells of the schools of magic (see MagicDB). "school" marks them;
	# "level" is the character level each unlocks at. "heal" restores that
	# share of health when cast.
	"spell_fire_bolt": {
		"name": "Fire Bolt", "school": "fire", "level": 1, "icon": 34, "shape": "shot", "magic": true,
		"damage": 1.6, "mana": 10.0, "cooldown": 1.5, "count": 1, "spread": 0.0, "color": Color(1.0, 0.6, 0.2),
		"projectile": {"sprite": 2, "speed": 600.0, "radius": 12.0, "range": 520.0, "explode": 60.0, "knockback": 260.0,
			"status": {"status": "burn", "duration": 3.0, "power": 0.25}, "color": Color(1.0, 0.6, 0.2)},
		"text": "A bolt of fire that bursts and sets enemies alight.",
	},
	"spell_flame_ring": {
		"name": "Ring of Fire", "school": "fire", "level": 8, "icon": 27, "shape": "spin", "magic": true,
		"damage": 1.8, "mana": 20.0, "cooldown": 7.0, "radius": 130.0, "hits": 1, "knockback": 380.0,
		"status": {"status": "burn", "duration": 4.0, "power": 0.3}, "color": Color(1.0, 0.5, 0.15),
		"text": "Flame bursts out all around you and leaves everything near burning.",
	},
	"spell_meteor": {
		"name": "Falling Star", "school": "fire", "level": 16, "icon": 28, "shape": "slam", "magic": true,
		"damage": 3.2, "mana": 35.0, "cooldown": 12.0, "radius": 110.0, "distance": 160.0, "knockback": 650.0,
		"status": {"status": "burn", "duration": 5.0, "power": 0.35}, "color": Color(1.0, 0.45, 0.15),
		"text": "Call down a burning star on the ground ahead.",
	},
	"spell_inferno_cloak": {
		"name": "Inferno Cloak", "school": "fire", "level": 24, "icon": 38, "shape": "thorns", "magic": true,
		"damage": 1.0, "mana": 30.0, "cooldown": 30.0, "duration": 10.0, "share": 0.5, "radius": 100.0, "knockback": 300.0,
		"status": {"status": "burn", "duration": 3.0, "power": 0.4}, "color": Color(1.0, 0.5, 0.2),
		"text": "Wrap yourself in fire: whoever strikes you for 10 seconds is burned and takes half of it back.",
	},
	"spell_spark": {
		"name": "Spark", "school": "lightning", "level": 1, "icon": 30, "shape": "ricochet", "magic": true,
		"damage": 1.3, "mana": 8.0, "cooldown": 1.6, "count": 1, "spread": 0.0,
		"projectile": {"sprite": 1, "speed": 640.0, "radius": 11.0, "range": 900.0, "bounces": 3, "speedup": 1.2, "knockback": 120.0, "color": Color(0.7, 0.85, 1.0)},
		"color": Color(0.7, 0.85, 1.0), "text": "A spark that bounces from foe to foe and off the walls, quicker each time.",
	},
	"spell_chain_lightning": {
		"name": "Forked Lightning", "school": "lightning", "level": 8, "icon": 37, "shape": "chain", "magic": true,
		"damage": 1.5, "mana": 22.0, "cooldown": 6.0, "targets": 6, "reach": 360.0, "jump": 190.0, "color": Color(0.7, 0.85, 1.0),
		"text": "Lightning that leaps between up to six enemies.",
	},
	"spell_thunderclap": {
		"name": "Thunderclap", "school": "lightning", "level": 16, "icon": 28, "shape": "slam", "magic": true,
		"damage": 2.2, "mana": 28.0, "cooldown": 10.0, "radius": 145.0, "distance": 0.0, "knockback": 720.0,
		"status": {"status": "chill", "duration": 2.5, "power": 0.7}, "color": Color(0.7, 0.9, 1.0),
		"text": "A crack of thunder around you that hurls enemies back and leaves them dazed.",
	},
	"spell_storm_rush": {
		"name": "Storm Rush", "school": "lightning", "level": 24, "icon": 9, "shape": "rebound", "magic": true,
		"damage": 1.8, "mana": 18.0, "cooldown": 7.0, "distance": 260.0, "radius": 46.0, "bounces": 2, "knockback": 300.0, "stun": 0.3,
		"color": Color(0.7, 0.85, 1.0), "text": "Become lightning: rush ahead, and walls throw you back through the crowd, harder each time.",
	},
	"spell_shadow_bolt": {
		"name": "Shadow Bolt", "school": "dark", "level": 1, "icon": 20, "shape": "shot", "magic": true,
		"damage": 1.7, "mana": 12.0, "cooldown": 2.0, "count": 1, "spread": 0.0, "color": Color(0.62, 0.4, 0.95),
		"projectile": {"sprite": 1, "speed": 560.0, "radius": 13.0, "range": 520.0, "knockback": 180.0,
			"status": {"status": "poison", "duration": 4.0, "power": 0.3}, "color": Color(0.62, 0.4, 0.95)},
		"text": "A bolt of shadow that rots what it touches.",
	},
	"spell_umbral_burst": {
		"name": "Umbral Well", "school": "dark", "level": 8, "icon": 27, "shape": "well", "magic": true,
		"damage": 1.8, "mana": 24.0, "cooldown": 12.0, "radius": 140.0, "distance": 160.0, "duration": 2.5, "pull": 240.0, "knockback": 400.0,
		"color": Color(0.6, 0.4, 0.9), "text": "Open a well of the dark that drags the living to its heart, then bursts.",
	},
	"spell_void_rift": {
		"name": "Void Rift", "school": "dark", "level": 16, "icon": 28, "shape": "slam", "magic": true,
		"damage": 2.8, "mana": 30.0, "cooldown": 12.0, "radius": 120.0, "distance": 150.0, "knockback": -260.0,
		"status": {"status": "chill", "duration": 3.0, "power": 0.6}, "color": Color(0.6, 0.35, 1.0),
		"text": "Tear open the void ahead: it drags enemies in and holds them slow.",
	},
	"spell_dark_pact": {
		"name": "Dark Pact", "school": "dark", "level": 24, "icon": 12, "shape": "twincast", "magic": true,
		"mana": 20.0, "cooldown": 24.0, "window": 8.0, "health_cost": 0.1, "share": 0.8,
		"color": Color(0.55, 0.3, 0.75), "text": "Pay in blood: your next spell is cast twice.",
	},
	"spell_holy_lance": {
		"name": "Holy Lance", "school": "light", "level": 1, "icon": 63, "shape": "beam", "magic": true,
		"damage": 1.6, "mana": 14.0, "cooldown": 6.0, "duration": 1.6, "length": 440.0, "half": 14.0, "heat": 0.25,
		"color": Color(1.0, 0.92, 0.6), "text": "Hold to pour out a lance of light you can steer; it burns hotter the longer it rests on one foe.",
	},
	"spell_radiant_burst": {
		"name": "Radiant Burst", "school": "light", "level": 8, "icon": 27, "shape": "spin", "magic": true,
		"damage": 1.4, "mana": 24.0, "cooldown": 9.0, "radius": 135.0, "hits": 1, "knockback": 340.0, "heal": 0.12, "color": Color(1.0, 0.9, 0.55),
		"text": "Light bursts from you, burning enemies and healing you for 12% of your health.",
	},
	"spell_smite": {
		"name": "Smite", "school": "light", "level": 16, "icon": 28, "shape": "slam", "magic": true,
		"damage": 3.0, "mana": 30.0, "cooldown": 10.0, "radius": 100.0, "distance": 130.0, "knockback": 560.0, "color": Color(1.0, 0.95, 0.7),
		"text": "Judgement falls from the sky on the ground ahead.",
	},
	"spell_blessing": {
		"name": "Blessing", "school": "light", "level": 24, "icon": 35, "shape": "buff", "magic": true,
		"mana": 30.0, "cooldown": 35.0, "duration": 20.0, "heal": 0.25, "color": Color(1.0, 0.92, 0.6),
		"mods": {"health_regen": {"flat": 4.0}, "armor": {"percent": 0.2}, "damage_taken": {"percent": -0.1}},
		"text": "Heal 25% at once, then +4 health a second, +20% armor and 10% less damage taken for 20 seconds.",
	},
	"spell_ice_shard": {
		"name": "Ice Shards", "school": "frost", "level": 1, "icon": 19, "shape": "shot", "magic": true,
		"damage": 0.9, "mana": 10.0, "cooldown": 2.0, "count": 3, "spread": 28.0, "color": Color(0.7, 0.92, 1.0),
		"projectile": {"sprite": 1, "speed": 700.0, "radius": 10.0, "range": 480.0, "knockback": 140.0,
			"status": {"status": "chill", "duration": 2.5, "power": 0.35}, "color": Color(0.7, 0.92, 1.0)},
		"text": "Three shards of ice that slow what they hit.",
	},
	"spell_frost_ring": {
		"name": "Frost Ring", "school": "frost", "level": 8, "icon": 27, "shape": "spin", "magic": true,
		"damage": 1.5, "mana": 20.0, "cooldown": 8.0, "radius": 140.0, "hits": 1, "knockback": 300.0,
		"status": {"status": "chill", "duration": 4.0, "power": 0.5}, "color": Color(0.6, 0.9, 1.0),
		"text": "A burst of cold around you that slows everything it touches.",
	},
	"spell_glacial_spike": {
		"name": "Glacial Spike", "school": "frost", "level": 16, "icon": 28, "shape": "launch", "magic": true,
		"damage": 2.8, "mana": 28.0, "cooldown": 12.0, "reach": 2.2, "arc": 70.0, "knockback": 0.0, "air": 1.4,
		"status": {"status": "chill", "duration": 3.0, "power": 0.5}, "color": Color(0.7, 0.9, 1.0),
		"text": "A spike of ice bursts up under your foes and throws them into the air.",
	},
	"spell_ice_armor": {
		"name": "Ice Armour", "school": "frost", "level": 24, "icon": 59, "shape": "soak", "magic": true,
		"damage": 1.2, "mana": 30.0, "cooldown": 28.0, "duration": 5.0, "most": 0.4, "radius": 140.0, "knockback": 500.0,
		"status": {"status": "chill", "duration": 3.0, "power": 0.6}, "color": Color(0.7, 0.9, 1.0),
		"text": "Armour of ice soaks up the harm you take, then shatters outward and chills all near.",
	},	# --- class abilities added with class levels (see HeroClasses.TREES)
	"rallying_roar": {
		"name": "Rallying Roar", "class": "warrior", "level": 10, "shape": "buff", "heal": 0.2,
		"stamina": 25.0, "cooldown": 35.0, "duration": 10.0, "mods": {"physical_damage": {"percent": 0.15}, "attack_speed": {"percent": 0.12}},
		"color": Color(1.0, 0.6, 0.35), "text": "A roar that heals a fifth of your health; then 15% more damage and 12% faster blows for 10 seconds.",
	},
	"titan_cleave": {
		"name": "Titan Cleave", "class": "warrior", "level": 21, "shape": "three_step",
		"damage": 3.0, "stamina": 40.0, "cooldown": 14.0, "reach": 1.7, "arc": 200.0, "knockback": 700.0, "window": 1.5,
		"status": {"status": "bleed", "duration": 5.0, "power": 0.45}, "color": Color(1.0, 0.75, 0.55),
		"text": "A titan's form in three steps: thrust, sweep, launch. Press again quickly for each step.",
	},
	"shield_wall": {
		"name": "Shield Wall", "class": "guardian", "level": 10, "shape": "mirror",
		"damage": 1.2, "stamina": 25.0, "cooldown": 18.0, "duration": 6.0, "length": 180.0, "distance": 60.0, "knockback": 300.0,
		"color": Color(0.75, 0.85, 1.0), "text": "Raise a wall of shields ahead that throws arrows and spells back at whoever sent them.",
	},
	"earthshaker": {
		"name": "Earthshaker", "class": "guardian", "level": 21, "shape": "quicksand",
		"damage": 1.6, "stamina": 30.0, "cooldown": 16.0, "radius": 150.0, "distance": 120.0, "duration": 5.0, "slow": 0.8, "swallow": 1.6,
		"color": Color(0.9, 0.8, 0.6), "text": "Shake the ground loose: foes sink, crawl and cannot dodge, then it swallows them in a crushing heave.",
	},
	"piercing_shot": {
		"name": "Piercing Shot", "class": "ranger", "level": 10, "shape": "charged",
		"damage": 2.4, "stamina": 20.0, "cooldown": 7.0, "charge": 1.2, "most": 3.0,
		"projectile": {"sprite": 0, "speed": 1200.0, "radius": 12.0, "range": 820.0, "pierce": true, "knockback": 420.0}, "color": Color(0.95, 0.95, 0.8),
		"text": "Hold to draw a shot that passes through every foe in a long line; let go on a heartbeat for a sure critical hit.",
	},
	"snare_trap": {
		"name": "Snare Trap", "class": "ranger", "level": 21, "shape": "decoy",
		"damage": 1.6, "stamina": 20.0, "cooldown": 18.0, "distance": 150.0, "duration": 5.0, "radius": 120.0, "knockback": -200.0,
		"status": {"status": "chill", "duration": 5.0, "power": 0.9}, "color": Color(0.7, 0.9, 0.5),
		"text": "Set a lure ahead: foes leave you for it, and when it springs it drags them together and all but roots them.",
	},
	"knife_storm": {
		"name": "Knife Storm", "class": "assassin", "level": 10, "shape": "ricochet",
		"damage": 1.1, "stamina": 25.0, "cooldown": 9.0, "count": 3, "spread": 60.0,
		"projectile": {"sprite": 0, "speed": 620.0, "radius": 10.0, "range": 900.0, "bounces": 4, "speedup": 1.15, "knockback": 160.0}, "status": {"status": "bleed", "duration": 4.0, "power": 0.3},
		"color": Color(0.85, 0.85, 0.9), "text": "Three knives that bounce from foe to foe and off the walls, each leaving a bleeding cut.",
	},
	"shadow_dance": {
		"name": "Shadow Dance", "class": "assassin", "level": 21, "shape": "clone",
		"damage": 1.5, "stamina": 30.0, "cooldown": 30.0, "echoes": 3, "duration": 8.0, "share": 0.7,
		"color": Color(0.55, 0.45, 0.8), "text": "A shadow of you dances beside you and answers your next three moves with its own.",
	},
	"glacial_nova": {
		"name": "Glacial Nova", "class": "mage", "level": 10, "shape": "spin", "magic": true,
		"damage": 1.8, "mana": 25.0, "cooldown": 10.0, "radius": 160.0, "hits": 1, "knockback": 350.0,
		"status": {"status": "chill", "duration": 4.0, "power": 0.85}, "color": Color(0.7, 0.92, 1.0),
		"text": "A ring of frost bursts out from you and all but freezes everything it touches.",
	},
	"meteor_swarm": {
		"name": "Meteor Swarm", "class": "mage", "level": 21, "shape": "slam", "magic": true,
		"damage": 4.8, "mana": 55.0, "cooldown": 22.0, "radius": 190.0, "distance": 220.0, "knockback": 700.0,
		"status": {"status": "burn", "duration": 5.0, "power": 0.6}, "color": Color(1.0, 0.5, 0.2),
		"text": "Call a swarm of burning stars down on the ground ahead.",
	},
	"runic_ward": {
		"name": "Runic Ward", "class": "spellblade", "level": 10, "shape": "twincast", "magic": true,
		"mana": 25.0, "cooldown": 30.0, "window": 8.0, "health_cost": 0.08, "share": 0.7,
		"color": Color(0.6, 0.8, 1.0), "text": "Runes double your next ability: it fires twice, for a little of your health.",
	},
	"spellsunder": {
		"name": "Spellsunder", "class": "spellblade", "level": 21, "shape": "steal", "magic": true,
		"stamina": 20.0, "mana": 20.0, "cooldown": 16.0, "reach": 240.0, "duration": 10.0, "heal": 0.05,
		"color": Color(0.75, 0.6, 1.0), "text": "Cut the spell off a foe and wear it: take its shield and its strength for 10 seconds.",
	},
	"raise_dead": {
		"name": "Raise Dead", "class": "necromancer", "level": 1, "shape": "summon", "magic": true,
		"mana": 25.0, "cooldown": 14.0, "summon": {"kind": "zombie", "count": 2, "limit": 3},
		"color": Color(0.55, 0.85, 0.5), "text": "Two weak zombies claw their way out of the ground to fight for you. They crumble after three minutes.",
	},
	"bone_spear": {
		"name": "Bone Spear", "class": "necromancer", "level": 3, "shape": "shot", "magic": true,
		"damage": 2.4, "mana": 15.0, "cooldown": 4.0, "count": 1, "spread": 0.0,
		"projectile": {"sprite": 0, "speed": 900.0, "radius": 12.0, "range": 600.0, "pierce": true, "knockback": 260.0, "color": Color(0.95, 0.92, 0.85)},
		"color": Color(0.95, 0.92, 0.85), "text": "A spear of bone that passes through every enemy in its way.",
	},
	"corpse_bloom": {
		"name": "Corpse Bloom", "class": "necromancer", "level": 6, "shape": "seeds", "magic": true,
		"damage": 2.2, "mana": 22.0, "cooldown": 10.0, "count": 3, "spread": 36.0, "window": 6.0, "bloom": 80.0, "knockback": 300.0,
		"status": {"status": "poison", "duration": 6.0, "power": 0.45}, "color": Color(0.6, 0.8, 0.3),
		"text": "Fling rot that takes root in foes; cast again and every root bursts in a sickly bloom.",
	},
	"grave_chill": {
		"name": "Grave Command", "class": "necromancer", "level": 10, "shape": "possess", "magic": true,
		"damage": 1.6, "mana": 22.0, "cooldown": 18.0, "reach": 260.0, "duration": 8.0,
		"status": {"status": "chill", "duration": 3.0, "power": 0.5}, "color": Color(0.55, 0.75, 0.85),
		"text": "Take hold of a weak foe with the cold of the grave: for 8 seconds it fights its friends for you.",
	},
	"bone_archers": {
		"name": "Bone Archers", "class": "necromancer", "level": 15, "shape": "summon", "magic": true,
		"mana": 35.0, "cooldown": 25.0, "summon": {"kind": "skeleton_archer", "count": 2, "limit": 2},
		"color": Color(0.9, 0.88, 0.8), "text": "Two skeleton archers rise and shoot at what comes near. They crumble after three minutes.",
	},
	"army_of_the_dead": {
		"name": "Army of the Dead", "class": "necromancer", "level": 21, "shape": "summon", "magic": true,
		"mana": 60.0, "cooldown": 90.0, "summon": {"kind": "zombie", "count": 6, "limit": 9},
		"color": Color(0.5, 0.95, 0.55), "text": "Six of the dead rise at once, beyond your usual limit.",
	},
	"arcane_bolt": {
		"name": "Arcane Bolt", "class": "spellcaster", "level": 1, "shape": "shot", "magic": true,
		"damage": 1.8, "mana": 8.0, "cooldown": 1.2, "count": 1, "spread": 0.0,
		"projectile": {"sprite": 1, "speed": 760.0, "radius": 11.0, "range": 560.0, "knockback": 160.0, "color": Color(0.75, 0.6, 1.0)},
		"color": Color(0.75, 0.6, 1.0), "text": "A quick, cheap bolt of raw arcana.",
	},
	"hex": {
		"name": "Hex", "class": "spellcaster", "level": 3, "shape": "weak_point", "magic": true,
		"mana": 14.0, "cooldown": 12.0, "reach": 380.0, "duration": 8.0, "hits": 4, "stun": 1.0,
		"color": Color(0.85, 0.4, 0.75), "text": "Curse a weak spot into a foe: each of your next four blows there stuns it.",
	},
	"warding_sigil": {
		"name": "Warding Sigil", "class": "spellcaster", "level": 6, "shape": "catch", "magic": true, "heal": 0.15,
		"damage": 1.6, "mana": 30.0, "cooldown": 22.0, "duration": 3.0, "radius": 80.0, "heal": 0.1,
		"color": Color(0.6, 0.85, 1.0), "text": "A sigil that heals you a little and snatches spells and arrows out of the air, throwing them back at their makers.",
	},
	"conjure_familiar": {
		"name": "Conjure Familiar", "class": "spellcaster", "level": 10, "shape": "summon", "magic": true,
		"mana": 30.0, "cooldown": 20.0, "summon": {"kind": "familiar", "count": 1, "limit": 2},
		"color": Color(0.75, 0.6, 1.0), "text": "A small wisp of arcana that floats by you and shoots at your foes, for three minutes.",
	},
	"mana_storm": {
		"name": "Mana Stream", "class": "spellcaster", "level": 15, "shape": "beam", "magic": true,
		"damage": 1.6, "mana": 30.0, "cooldown": 12.0, "duration": 2.4, "length": 420.0, "half": 16.0, "heat": 0.3,
		"color": Color(0.7, 0.6, 1.0), "text": "Hold to pour out a stream of arcana you can steer; it burns hotter the longer it stays on one foe.",
	},
	"astral_prison": {
		"name": "Astral Prison", "class": "spellcaster", "level": 21, "shape": "well", "magic": true,
		"damage": 3.0, "mana": 45.0, "cooldown": 20.0, "radius": 160.0, "distance": 170.0, "duration": 3.0, "pull": 260.0, "knockback": 200.0, "stun": 1.0,
		"status": {"status": "chill", "duration": 3.0, "power": 0.8}, "color": Color(0.8, 0.75, 1.0),
		"text": "A well of starlight ahead drags enemies to its heart, then closes on them like a cage.",
	},

}

## Number of ability slots on the bar.
## Abilities on the bar: two sets of SET_SIZE, switched with a key.
## Every ability's own icon, in the order of ABILITIES (drawn by
## tools/generate_ability_icons.py).
const ICON_SHEET: Texture2D = preload("res://assets/icons/abilities.png")
const ICON_SIZE := 24
const ICON_COLUMNS := 8
static var _icons: Dictionary = {}


static func icon(id: String) -> Texture2D:
	# Generated moves borrow the picture of the ability they grew from.
	if ABILITIES.has(id) and ABILITIES[id].has("icon_from"):
		return icon(ABILITIES[id]["icon_from"])
	if not _icons.has(id):
		var index := BASE_ABILITIES.keys().find(id)
		if index < 0:
			return ItemDB.icon(0)
		var atlas := AtlasTexture.new()
		atlas.atlas = ICON_SHEET
		@warning_ignore("integer_division")
		atlas.region = Rect2(index % ICON_COLUMNS * ICON_SIZE, index / ICON_COLUMNS * ICON_SIZE, ICON_SIZE, ICON_SIZE)
		_icons[id] = atlas
	return _icons[id]


## Three sets on the bar, switched with Tab: 0 is the moves of whatever is
## in hand (the weapon's own, the combat style's, or the magic school's
## spells), 1 is the universal abilities, 2 the class's own abilities, both
## chosen in the Abilities screen.
const SET_SIZE := 4
const SETS := 3
const SET_NAMES: Array[String] = ["Weapon", "Universal", "Class"]
const SLOTS := SET_SIZE

## Abilities anyone can use with or without a weapon, unlocked by level
## ("u_<id>"). Class abilities join them for their class.
const UNIVERSAL := {
	"flash_step": {"name": "Flash Step", "shape": "dash", "icon_from": "arcane_dash", "level": 1, "damage": 0.6, "stamina": 15.0, "cooldown": 6.0, "charges": 2,
		"distance": 200.0, "radius": 30.0, "knockback": 100.0, "color": Color(0.85, 0.95, 1.0), "text": "A blink-quick step you cannot be hit during. Holds two uses."},
	"second_wind": {"name": "Second Wind", "shape": "buff", "icon_from": "iron_skin", "level": 3, "heal": 0.25, "stamina": 0.0, "cooldown": 60.0,
		"duration": 6.0, "mods": {"health_regen": {"flat": 3.0}}, "color": Color(0.6, 1.0, 0.6), "text": "Catch your breath: heal a quarter of your health and more over 6 seconds."},
	"aegis": {"name": "Aegis", "shape": "buff", "icon_from": "bastion", "level": 6, "stamina": 20.0, "cooldown": 30.0, "duration": 4.0,
		"mods": {"damage_taken": {"percent": -0.6}}, "color": Color(0.8, 0.9, 1.0), "text": "A shield of force: for 4 seconds take 60% less damage."},
	"blink": {"name": "Blink", "shape": "blink", "icon_from": "shadow_step", "level": 10, "damage": 0.0, "mana": 15.0, "cooldown": 12.0, "charges": 2,
		"distance": 260.0, "radius": 0.0, "knockback": 0.0, "color": Color(0.75, 0.6, 1.0), "text": "Vanish and reappear where you point. Holds two uses."},
	"haste": {"name": "Haste", "shape": "buff", "icon_from": "hunters_mark", "level": 15, "stamina": 15.0, "cooldown": 40.0, "duration": 8.0,
		"mods": {"move_speed": {"percent": 0.3}, "attack_speed": {"percent": 0.15}}, "color": Color(0.9, 1.0, 0.6), "text": "For 8 seconds move 30% and strike 15% faster."},
	"shockwave": {"name": "Shockwave", "shape": "magnet", "icon_from": "war_stomp", "level": 20, "damage": 1.2, "stamina": 25.0, "cooldown": 14.0,
		"radius": 220.0, "pull_time": 0.45, "knockback": 800.0, "color": Color(0.9, 0.85, 0.7),
		"text": "Draw loot, shots and small foes in around you, then throw them all back with a burst of force."},
	"smoke_veil": {"name": "Smoke Veil", "shape": "veil", "icon_from": "smoke_bomb", "level": 28, "damage": 0.0, "stamina": 20.0, "cooldown": 45.0,
		"radius": 0.0, "duration": 5.0, "knockback": 0.0, "mods": {"move_speed": {"percent": 0.25}}, "color": Color(0.6, 0.6, 0.7),
		"text": "Vanish in smoke: foes lose you, and you move faster for 5 seconds."},
	"war_cry": {"name": "War Cry", "shape": "buff", "icon_from": "battle_cry", "level": 35, "stamina": 20.0, "cooldown": 50.0, "duration": 10.0,
		"mods": {"physical_damage": {"percent": 0.2}, "critical_chance": {"flat": 0.05}}, "color": Color(1.0, 0.55, 0.35), "text": "For 10 seconds hit 20% harder and crit more."},
	# --- further along the road: one every so often up to level 1000
	"ground_breaker": {"name": "Ground Breaker", "shape": "leap", "icon_from": "crushing_leap", "level": 45, "damage": 2.4, "stamina": 30.0, "cooldown": 12.0,
		"radius": 110.0, "distance": 220.0, "knockback": 650.0, "color": Color(0.85, 0.75, 0.55), "text": "Leap to where you point and crack the ground on landing."},
	"iron_resolve": {"name": "Iron Resolve", "shape": "buff", "icon_from": "iron_skin", "level": 60, "stamina": 20.0, "cooldown": 55.0, "duration": 10.0,
		"mods": {"armor": {"percent": 0.4}, "knockback_resistance": {"flat": 0.6}}, "color": Color(0.75, 0.8, 0.9), "text": "For 10 seconds +40% armour, and blows barely move you."},
	"arc_lash": {"name": "Arc Lash", "shape": "chain", "icon_from": "lightning_chain", "level": 80, "damage": 1.8, "mana": 25.0, "cooldown": 10.0,
		"targets": 6, "reach": 340.0, "jump": 190.0, "magic": true, "color": Color(0.7, 0.85, 1.0), "text": "A lash of lightning that leaps between up to six foes."},
	"volley": {"name": "Volley", "shape": "shot", "icon_from": "multishot", "level": 100, "damage": 1.4, "stamina": 25.0, "cooldown": 8.0, "count": 5, "spread": 26.0,
		"projectile": {"sprite": 0, "speed": 860.0, "radius": 11.0, "range": 620.0, "pierce": true, "knockback": 220.0}, "text": "Five piercing bolts in a fan."},
	"whirlwind": {"name": "Whirlwind", "shape": "spin", "icon_from": "blade_storm", "level": 130, "damage": 1.0, "stamina": 30.0, "cooldown": 12.0,
		"radius": 120.0, "hits": 4, "knockback": 300.0, "color": Color(0.9, 0.9, 0.95), "text": "Spin, striking everything around you four times."},
	"sanctuary_ward": {"name": "Sanctuary Ward", "shape": "buff", "icon_from": "bastion", "level": 170, "heal": 0.3, "stamina": 0.0, "cooldown": 90.0, "duration": 8.0,
		"mods": {"damage_taken": {"percent": -0.4}, "health_regen": {"flat": 6.0}}, "color": Color(1.0, 0.95, 0.7), "text": "Heal 30%, then take 40% less damage and heal more for 8 seconds."},
	"meteor": {"name": "Meteor", "shape": "slam", "icon_from": "spell_meteor", "level": 220, "damage": 4.2, "mana": 50.0, "cooldown": 18.0, "radius": 160.0,
		"distance": 240.0, "knockback": 500.0, "magic": true, "status": {"status": "burn", "duration": 4.0, "power": 0.5}, "color": Color(1.0, 0.55, 0.25),
		"text": "Call down a burning star where you point."},
	"phase_walk": {"name": "Phase Walk", "shape": "veil", "icon_from": "smoke_bomb", "level": 300, "damage": 0.0, "mana": 25.0, "cooldown": 40.0, "radius": 0.0,
		"duration": 6.0, "knockback": 0.0, "mods": {"move_speed": {"percent": 0.4}, "dodge_efficiency": {"percent": 0.5}}, "color": Color(0.7, 0.6, 1.0),
		"text": "Slip half out of the world: foes lose you, and you move 40% faster for 6 seconds."},
	"heartbeat_surge": {"name": "Heartbeat Surge", "shape": "buff", "icon_from": "battle_cry", "level": 400, "stamina": 25.0, "cooldown": 60.0, "duration": 12.0,
		"mods": {"physical_damage": {"percent": 0.25}, "magic_power": {"percent": 0.25}, "attack_speed": {"percent": 0.12}}, "color": Color(1.0, 0.4, 0.45),
		"text": "Your heart races: +25% damage and magic and 12% faster blows for 12 seconds."},
	"rift_step": {"name": "Rift Step", "shape": "blink", "icon_from": "shadow_step", "level": 500, "damage": 0.0, "mana": 12.0, "cooldown": 6.0, "charges": 3,
		"distance": 340.0, "radius": 0.0, "knockback": 0.0, "color": Color(1.0, 0.45, 0.55), "text": "Tear a short rift and step through it, far and often. Holds three uses."},
	"cataclysm": {"name": "Cataclysm", "shape": "slam", "icon_from": "blizzard", "level": 650, "damage": 6.0, "stamina": 50.0, "cooldown": 25.0, "radius": 210.0,
		"distance": 0.0, "knockback": 900.0, "status": {"status": "chill", "duration": 3.0, "power": 0.7}, "color": Color(0.8, 0.85, 1.0),
		"text": "Bring the sky down around you: a huge blow, and everything near is chilled."},
	"thousand_cuts": {"name": "Thousand Cuts", "shape": "spin", "icon_from": "elemental_burst", "level": 800, "damage": 0.9, "stamina": 40.0, "cooldown": 20.0,
		"radius": 150.0, "hits": 8, "knockback": 120.0, "color": Color(1.0, 0.9, 0.7), "text": "A storm of blows: everything near you is struck eight times."},
	# --- the newer shapes, for anyone (see AbilityPatterns)
	"grapple_line": {"name": "Grapple Line", "shape": "grapple", "icon_from": "guardian_charge", "level": 50, "damage": 1.2, "stamina": 18.0, "cooldown": 9.0,
		"reach": 340.0, "stun": 0.5, "color": Color(0.85, 0.8, 0.7), "text": "Throw a line: tap to pull yourself to a foe or a wall, hold to drag the foe to you."},
	"straw_double": {"name": "Straw Double", "shape": "decoy", "icon_from": "smoke_bomb", "level": 140, "damage": 1.6, "stamina": 20.0, "cooldown": 24.0,
		"distance": 90.0, "duration": 5.0, "radius": 120.0, "knockback": 600.0, "color": Color(0.9, 0.8, 0.55),
		"text": "Leave a straw double that draws foes off you, then bursts when it breaks."},
	"rune_circle": {"name": "Rune Circle", "shape": "rune_loop", "icon_from": "elemental_burst", "level": 250, "damage": 3.2, "mana": 30.0, "cooldown": 18.0,
		"window": 4.5, "magic": true, "color": Color(0.95, 0.85, 0.5), "text": "Run a circle round your foes; closing it makes the ground inside erupt."},
	"echo_of_will": {"name": "Echo of Will", "shape": "twincast", "icon_from": "battle_cry", "level": 700, "stamina": 0.0, "mana": 20.0, "cooldown": 40.0,
		"window": 10.0, "health_cost": 0.06, "share": 0.8, "color": Color(1.0, 0.6, 0.65), "text": "Your will echoes: your next ability fires twice, for a little of your health."},
	"ninefold_echo": {"name": "Ninefold Echo", "shape": "chain", "icon_from": "storm_blade", "level": 1000, "damage": 3.0, "mana": 40.0, "cooldown": 18.0,
		"targets": 9, "reach": 420.0, "jump": 240.0, "magic": true, "color": Color(1.0, 0.95, 0.75), "text": "Nine echoes of a blade that is not yet forged, each finding a foe."},
}

## Every ability: the hand-written ones, each weapon's and each combat
## style's own moves (WeaponMoves, CombatStyles), and the universal ones.
static var ABILITIES: Dictionary = _all()


static func _all() -> Dictionary:
	var all: Dictionary = BASE_ABILITIES.duplicate(true)
	# The old weapon abilities are only templates now: each weapon's own moves
	# copy them (WeaponMoves), so they are not abilities on their own.
	for id: String in BASE_ABILITIES:
		if BASE_ABILITIES[id].has("weapon"):
			all.erase(id)
	for weapon_id: String in WeaponMoves.MOVES:
		var type: String = ItemDB.ITEMS[weapon_id]["weapon"]["type"]
		var moves: Array = WeaponMoves.MOVES[weapon_id]
		for index in moves.size():
			var move := _move(moves[index])
			move["weapon_item"] = weapon_id
			move["weapon"] = type
			move["mastery"] = WeaponMoves.UNLOCK[index]
			all["wm_%s_%d" % [weapon_id, index]] = move
	for style: String in CombatStyles.STYLES:
		var moves: Array = CombatStyles.STYLES[style]["moves"]
		for index in moves.size():
			var move := _move(moves[index])
			move.erase("weapon")
			move["style"] = style
			move["mastery"] = 1
			all["st_%s_%d" % [style, index]] = move
	for id: String in UNIVERSAL:
		var move: Dictionary = UNIVERSAL[id].duplicate(true)
		move["universal"] = true
		all["u_" + id] = move
	# Abilities of the newer shapes take that shape's numbers for any they
	# leave out (see AbilityPatterns.DEFAULTS).
	for id: String in all:
		var ability: Dictionary = all[id]
		var defaults: Dictionary = AbilityPatterns.DEFAULTS.get(str(ability.get("shape", "")), {})
		for key: String in defaults:
			if not ability.has(key):
				ability[key] = defaults[key].duplicate(true) if defaults[key] is Dictionary or defaults[key] is Array else defaults[key]
	return all


## A move given as an ability id becomes a copy of it that borrows its icon.
static func _move(entry: Variant) -> Dictionary:
	if entry is String:
		var copy: Dictionary = BASE_ABILITIES[entry].duplicate(true)
		copy["icon_from"] = entry
		copy.erase("class")
		copy.erase("level")
		return copy
	return (entry as Dictionary).duplicate(true)


## The four moves of a weapon (by item id), or of a combat style.
static func moves_for(weapon_id: String) -> Array[String]:
	var ids: Array[String] = []
	for index in WeaponMoves.MOVES.get(weapon_id, []).size():
		ids.append("wm_%s_%d" % [weapon_id, index])
	return ids


static func style_moves(style: String) -> Array[String]:
	var ids: Array[String] = []
	for index in CombatStyles.STYLES.get(style, {}).get("moves", []).size():
		ids.append("st_%s_%d" % [style, index])
	return ids


## Universal abilities: what the second set can hold.
static func is_universal(id: String) -> bool:
	return ABILITIES.has(id) and ABILITIES[id].get("universal", false)


## Class abilities: what the third set can hold.
static func is_class_ability(id: String) -> bool:
	return ABILITIES.has(id) and ABILITIES[id].has("class")


## Level an ability unlocks at: a mastery level for weapon abilities, a
## character level for class abilities.
static func unlock_level(id: String) -> int:
	return ABILITIES[id].get("mastery", ABILITIES[id].get("level", 1))


## Tier at a mastery (or character) level climbing to `top`: 0 while
## locked, then I to IV (see AbilityTiers).
static func rank(id: String, level: int, top: int = WeaponMastery.MAX_LEVEL) -> int:
	return AbilityTiers.tier_for(level, unlock_level(id), top)


## An ability as it works at a tier and mastery level.
static func shaped(id: String, tier: int, mastery_level: int = 1) -> Dictionary:
	return AbilityMastery.empower(AbilityTiers.apply(ABILITIES[id], maxi(tier, 1)), mastery_level)


## Damage multiplier of an ability at a tier and mastery level.
static func damage(id: String, tier: int, mastery_level: int = 1) -> float:
	return float(shaped(id, tier, mastery_level).get("damage", 0.0))
