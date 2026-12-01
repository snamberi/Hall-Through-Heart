class_name EvolutionPowers
extends RefCounted
## What each evolution path makes of you besides numbers: a mark you can
## see, a trait from the second stage (half again as strong from the
## third) and a signature from the fourth. Read by PathPowers (the effects)
## and PathMark (the look). The same table is set out in words in
## docs/EVOLUTIONS.md.
##
## "mark": [parts in the order they appear (one more each stage), colour]
##   parts: eyes, motes, trail, halo, crown, horns, wings, orbit, aura,
##          runes, mist, sparks
## A power: {"name", "text", "on": what wakes it, then what it does}
##   on:   kill, hit, low (health under a third, then a wait), dodge,
##         night, day, road, water, still (standing still), pulse (every
##         few seconds while foes are near), gather, always
##   does: "mods" while the condition holds, or for "secs" as a buff;
##         "heal"/"mana" (shares of the most); "status" [id, secs, power]
##         and "chance" on a hit; "burst" [radius, share of your damage];
##         "loot" (chance of one more on a gather); "cooldown" seconds.

const PATHS := {
	"human": [
		{"mark": [["trail", "motes", "orbit", "aura"], Color("d8c08a")],
			"trait": {"name": "Road-worn", "text": "On roads and tracks you move a fifth faster and sprinting costs nothing.", "on": "road", "mods": {"move_speed": {"percent": 0.2}, "stamina_cost_multiplier": {"percent": -0.9}}},
			"sign": {"name": "Paragon's Luck", "text": "Every gathering has a one-in-four chance of yielding twice.", "on": "gather", "loot": 0.25}},
		{"mark": [["eyes", "halo", "wings", "aura"], Color("f0e0a0")],
			"trait": {"name": "Oathbound", "text": "Under a third of your health, a ward of holy light takes half the harm for 6 seconds (once a minute).", "on": "low", "secs": 6.0, "mods": {"damage_taken": {"percent": -0.5}}, "cooldown": 60.0},
			"sign": {"name": "Lord Paladin's Judgement", "text": "Every 8 seconds in a fight, holy fire bursts round you for your full damage.", "on": "pulse", "cooldown": 8.0, "burst": [120.0, 1.0], "color": Color("f8e8a0")}},
		{"mark": [["eyes", "motes", "halo", "wings"], Color("c8e0ff")],
			"trait": {"name": "Chosen Blood", "text": "Each foe you fell restores 4% of your health and mana.", "on": "kill", "heal": 0.04, "mana": 0.04},
			"sign": {"name": "Ascension", "text": "By day you are a quarter stronger in all things.", "on": "day", "mods": {"physical_damage": {"percent": 0.25}, "magic_power": {"percent": 0.25}, "max_health": {"percent": 0.1}}}},
	],
	"elf": [
		{"mark": [["eyes", "motes", "trail", "orbit"], Color("8ad070")],
			"trait": {"name": "Greenwarden's Eye", "text": "Hits have a one-in-five chance to bleed the foe.", "on": "hit", "chance": 0.2, "status": ["bleed", 4.0, 0.25]},
			"sign": {"name": "Sylvan Step", "text": "A dodge leaves you a third faster and sure-handed for 4 seconds.", "on": "dodge", "secs": 4.0, "mods": {"move_speed": {"percent": 0.33}, "critical_chance": {"flat": 0.1}}}},
		{"mark": [["eyes", "runes", "halo", "orbit"], Color("a8c8ff")],
			"trait": {"name": "Spellwright", "text": "Standing still, your mana flows back three times as fast.", "on": "still", "mods": {"mana_regen": {"percent": 2.0}}},
			"sign": {"name": "Starborn", "text": "At night your magic is half again as strong.", "on": "night", "mods": {"magic_power": {"percent": 0.5}}}},
		{"mark": [["eyes", "mist", "horns", "aura"], Color("8a6ab8")],
			"trait": {"name": "Drow Venom", "text": "Hits have a one-in-four chance to poison.", "on": "hit", "chance": 0.25, "status": ["poison", 5.0, 0.3]},
			"sign": {"name": "Shadow Sovereign", "text": "At night foes find you hard to strike: a fifth less harm, a fifth more speed.", "on": "night", "mods": {"damage_taken": {"percent": -0.2}, "move_speed": {"percent": 0.2}}}},
	],
	"dwarf": [
		{"mark": [["sparks", "motes", "trail", "orbit"], Color("e8b860")],
			"trait": {"name": "Prospector's Nose", "text": "Mining and chopping have a one-in-six chance of yielding twice.", "on": "gather", "loot": 0.16},
			"sign": {"name": "Lode-lord", "text": "Every ore and log you gather heals you a little.", "on": "gather", "heal": 0.03}},
		{"mark": [["eyes", "orbit", "crown", "aura"], Color("b8c0d0")],
			"trait": {"name": "Hold's Gate", "text": "Standing your ground (still), you take a quarter less harm.", "on": "still", "mods": {"damage_taken": {"percent": -0.25}, "knockback_resistance": {"flat": 0.5}}},
			"sign": {"name": "Mountain King", "text": "Under a third of your health, you become stone for 5 seconds: harm cut by four-fifths (once a minute).", "on": "low", "secs": 5.0, "mods": {"damage_taken": {"percent": -0.8}}, "cooldown": 60.0}},
		{"mark": [["runes", "sparks", "orbit", "aura"], Color("ff9a4a")],
			"trait": {"name": "Rune-burn", "text": "Hits have a one-in-five chance to set the foe burning.", "on": "hit", "chance": 0.2, "status": ["burn", 4.0, 0.3]},
			"sign": {"name": "Runelord's Ward", "text": "Every 10 seconds in a fight, your runes flare: fire bursts round you for 1.4 times your damage.", "on": "pulse", "cooldown": 10.0, "burst": [110.0, 1.4], "color": Color("ff9a4a")}},
	],
	"orc": [
		{"mark": [["trail", "sparks", "horns", "mist"], Color("c8a060")],
			"trait": {"name": "Raider's Rush", "text": "Each kill sends you on a third faster for 3 seconds.", "on": "kill", "secs": 3.0, "mods": {"move_speed": {"percent": 0.33}, "attack_speed": {"percent": 0.1}}},
			"sign": {"name": "Storm of the Steppe", "text": "On a dodge, you strike everything near you for your damage.", "on": "dodge", "burst": [90.0, 1.0], "color": Color("e0d0a0")}},
		{"mark": [["eyes", "horns", "crown", "aura"], Color("a0c060")],
			"trait": {"name": "Warcry", "text": "Each kill makes you a tenth stronger for 6 seconds.", "on": "kill", "secs": 6.0, "mods": {"physical_damage": {"percent": 0.1}}},
			"sign": {"name": "Warchief's Roar", "text": "Under a third of your health, you roar: health back by a quarter and a fifth more damage for 8 seconds (once a minute).", "on": "low", "heal": 0.25, "secs": 8.0, "mods": {"physical_damage": {"percent": 0.2}}, "cooldown": 60.0}},
		{"mark": [["eyes", "mist", "horns", "aura"], Color("c83a3a")],
			"trait": {"name": "Blood-sworn", "text": "Hits drink: each kill heals 6% of your health.", "on": "kill", "heal": 0.06},
			"sign": {"name": "Blood Tyrant", "text": "Every hit has a one-in-three chance to make the foe bleed deep.", "on": "hit", "chance": 0.33, "status": ["bleed", 5.0, 0.45]}},
	],
	"goblin": [
		{"mark": [["eyes", "trail", "mist", "motes"], Color("8a9a6a")],
			"trait": {"name": "Cutpurse", "text": "A dodge makes you hard to see and sure-handed: crits for 3 seconds.", "on": "dodge", "secs": 3.0, "mods": {"critical_chance": {"flat": 0.15}}},
			"sign": {"name": "Ghost of the Market", "text": "Kills have a one-in-five chance of a coin of luck: more gold and finds for a minute.", "on": "kill", "chance": 0.2, "secs": 60.0, "mods": {"gold_find": {"flat": 0.5}, "magic_find": {"flat": 0.2}}}},
		{"mark": [["sparks", "orbit", "runes", "aura"], Color("e0c050")],
			"trait": {"name": "Scrounger", "text": "Anything gathered has a one-in-five chance of something extra.", "on": "gather", "loot": 0.2},
			"sign": {"name": "Goblin Genius", "text": "Every 9 seconds in a fight, a gadget goes off round you for your damage.", "on": "pulse", "cooldown": 9.0, "burst": [100.0, 1.1], "color": Color("f0d060")}},
		{"mark": [["eyes", "horns", "crown", "aura"], Color("7a9a4a")],
			"trait": {"name": "Big and Mean", "text": "Each kill makes you a tenth tougher for 6 seconds.", "on": "kill", "secs": 6.0, "mods": {"damage_taken": {"percent": -0.1}}},
			"sign": {"name": "Goblin King", "text": "Always: the crown makes others fear you; you deal a fifth more to the wounded and take a tenth less.", "on": "always", "mods": {"physical_damage": {"percent": 0.12}, "damage_taken": {"percent": -0.1}}}},
	],
	"slime": [
		{"mark": [["trail", "motes", "orbit", "mist"], Color("6ad0e0")],
			"trait": {"name": "Slick", "text": "In water you move freely and quickly.", "on": "water", "mods": {"move_speed": {"percent": 0.35}}},
			"sign": {"name": "Living Torrent", "text": "A dodge washes over everything near for your damage.", "on": "dodge", "burst": [80.0, 0.9], "color": Color("8ae0f0")}},
		{"mark": [["motes", "mist", "trail", "aura"], Color("9ae050")],
			"trait": {"name": "Acid Touch", "text": "Hits have a one-in-four chance to melt the foe with acid.", "on": "hit", "chance": 0.25, "status": ["poison", 5.0, 0.35]},
			"sign": {"name": "Devouring Ooze", "text": "Each kill heals you and makes you a little bigger and tougher for 10 seconds.", "on": "kill", "heal": 0.05, "secs": 10.0, "mods": {"max_health": {"percent": 0.1}, "damage_taken": {"percent": -0.1}}}},
		{"mark": [["motes", "crown", "orbit", "aura"], Color("e080c8")],
			"trait": {"name": "Royal Wobble", "text": "Standing still, you mend quickly.", "on": "still", "mods": {"health_regen": {"percent": 2.0}}},
			"sign": {"name": "Slime Monarch", "text": "Under a third of your health, you split off your hurts: a third of your health back (once a minute).", "on": "low", "heal": 0.33, "cooldown": 60.0}},
	],
	"undead": [
		{"mark": [["eyes", "trail", "mist", "motes"], Color("9ab08a")],
			"trait": {"name": "Hunger", "text": "Each kill heals 5% of your health.", "on": "kill", "heal": 0.05},
			"sign": {"name": "Hunger Unending", "text": "At night you never tire: sprinting is free and you run a fifth faster.", "on": "night", "mods": {"stamina_cost_multiplier": {"percent": -0.9}, "move_speed": {"percent": 0.2}}}},
		{"mark": [["eyes", "mist", "crown", "aura"], Color("70c0c0")],
			"trait": {"name": "Revenant's Purpose", "text": "Under a third of your health, death will not take you yet: harm halved for 6 seconds (once a minute).", "on": "low", "secs": 6.0, "mods": {"damage_taken": {"percent": -0.5}}, "cooldown": 60.0},
			"sign": {"name": "Death Knight", "text": "Hits have a one-in-four chance to chill the foe to the bone.", "on": "hit", "chance": 0.25, "status": ["chill", 3.0, 0.4]}},
		{"mark": [["eyes", "runes", "mist", "crown"], Color("8ae0a0")],
			"trait": {"name": "Bonecaller", "text": "Each kill restores 6% of your mana.", "on": "kill", "mana": 0.06},
			"sign": {"name": "Archlich", "text": "Every 9 seconds in a fight, death bursts out of you for 1.3 times your damage.", "on": "pulse", "cooldown": 9.0, "burst": [120.0, 1.3], "color": Color("8ae0a0")}},
	],
	"demonkin": [
		{"mark": [["sparks", "trail", "motes", "horns"], Color("ffb050")],
			"trait": {"name": "Firefly", "text": "Hits have a one-in-five chance to set the foe alight.", "on": "hit", "chance": 0.2, "status": ["burn", 3.0, 0.3]},
			"sign": {"name": "Wildfire", "text": "A dodge leaves a burst of fire behind you for your damage.", "on": "dodge", "burst": [80.0, 1.0], "color": Color("ff8a3a")}},
		{"mark": [["eyes", "horns", "sparks", "aura"], Color("ff6a3a")],
			"trait": {"name": "Flamecaller", "text": "By day the ember fields' heat is in you: a fifth more fire and damage.", "on": "day", "mods": {"fire_damage": {"flat": 4.0}, "physical_damage": {"percent": 0.15}}},
			"sign": {"name": "Infernal Duke", "text": "Every 8 seconds in a fight, hellfire bursts round you for 1.2 times your damage.", "on": "pulse", "cooldown": 8.0, "burst": [130.0, 1.2], "color": Color("ff5a2a")}},
		{"mark": [["eyes", "horns", "wings", "aura"], Color("c82a4a")],
			"trait": {"name": "Greater Hunger", "text": "Each kill makes you a seventh stronger for 6 seconds.", "on": "kill", "secs": 6.0, "mods": {"physical_damage": {"percent": 0.14}, "magic_power": {"percent": 0.14}}},
			"sign": {"name": "Archfiend", "text": "Under a third of your health, the fiend wakes: half your health back and a third more damage for 8 seconds (once a minute).", "on": "low", "heal": 0.5, "secs": 8.0, "mods": {"physical_damage": {"percent": 0.33}}, "cooldown": 60.0}},
	],
	"beastkin": [
		{"mark": [["trail", "motes", "eyes", "mist"], Color("d8b080")],
			"trait": {"name": "Runner", "text": "On open ground off the roads you run a sixth faster.", "on": "always", "mods": {"move_speed": {"percent": 0.16}}},
			"sign": {"name": "Gale-born", "text": "A dodge carries you on the wind: half again as fast for 3 seconds.", "on": "dodge", "secs": 3.0, "mods": {"move_speed": {"percent": 0.5}}}},
		{"mark": [["eyes", "orbit", "motes", "aura"], Color("a0d0a0")],
			"trait": {"name": "Packrunner", "text": "Each kill makes you a tenth faster at everything for 5 seconds.", "on": "kill", "secs": 5.0, "mods": {"attack_speed": {"percent": 0.1}, "move_speed": {"percent": 0.1}}},
			"sign": {"name": "Spirit of the Wild", "text": "Standing still among the wild, you mend and steady: health back fast, harm cut by a fifth.", "on": "still", "mods": {"health_regen": {"percent": 3.0}, "damage_taken": {"percent": -0.2}}}},
		{"mark": [["eyes", "horns", "mist", "aura"], Color("e07a3a")],
			"trait": {"name": "Feral", "text": "Hits have a one-in-five chance to rend the foe.", "on": "hit", "chance": 0.2, "status": ["bleed", 4.0, 0.35]},
			"sign": {"name": "Alpha", "text": "At night the beast is loose: a quarter more damage and crits.", "on": "night", "mods": {"physical_damage": {"percent": 0.25}, "critical_chance": {"flat": 0.08}}}},
	],
	"lizardfolk": [
		{"mark": [["trail", "motes", "mist", "orbit"], Color("6ac890")],
			"trait": {"name": "Quickscale", "text": "In and by water you move a third faster.", "on": "water", "mods": {"move_speed": {"percent": 0.33}}},
			"sign": {"name": "Shimmerscale", "text": "A dodge turns your scales to mirrors: harm cut by two-thirds for 2 seconds.", "on": "dodge", "secs": 2.0, "mods": {"damage_taken": {"percent": -0.66}}}},
		{"mark": [["eyes", "orbit", "runes", "aura"], Color("70a070")],
			"trait": {"name": "Shellback", "text": "Standing still, your scales close: a third less harm.", "on": "still", "mods": {"damage_taken": {"percent": -0.33}}},
			"sign": {"name": "Ancient Scale", "text": "Always: scales like plate, a fifth less harm from everything.", "on": "always", "mods": {"damage_taken": {"percent": -0.2}, "armor": {"percent": 0.2}}}},
		{"mark": [["eyes", "horns", "wings", "sparks"], Color("e05a3a")],
			"trait": {"name": "Drake-blood", "text": "Hits have a one-in-five chance to scorch the foe.", "on": "hit", "chance": 0.2, "status": ["burn", 4.0, 0.35]},
			"sign": {"name": "Dragon's Breath", "text": "Every 9 seconds in a fight, dragonfire roars round you for 1.4 times your damage.", "on": "pulse", "cooldown": 9.0, "burst": [130.0, 1.4], "color": Color("ff7a3a")}},
	],
	"fairy": [
		{"mark": [["sparks", "motes", "wings", "trail"], Color("f0b0e0")],
			"trait": {"name": "Flitter", "text": "A dodge makes you near impossible to hit for 2 seconds.", "on": "dodge", "secs": 2.0, "mods": {"damage_taken": {"percent": -0.5}, "move_speed": {"percent": 0.2}}},
			"sign": {"name": "Starlight Trickster", "text": "At night you shimmer: a fifth faster and much harder to pin down.", "on": "night", "mods": {"move_speed": {"percent": 0.2}, "dodge_efficiency": {"percent": 0.3}}}},
		{"mark": [["sparks", "crown", "wings", "orbit"], Color("ffd890")],
			"trait": {"name": "Courtly Glamour", "text": "Each kill charms your luck: more finds for 20 seconds.", "on": "kill", "secs": 20.0, "mods": {"magic_find": {"flat": 0.15}, "gold_find": {"flat": 0.15}}},
			"sign": {"name": "Summer Lord", "text": "By day the summer is in you: a fifth more magic and health.", "on": "day", "mods": {"magic_power": {"percent": 0.2}, "max_health": {"percent": 0.15}}}},
		{"mark": [["eyes", "runes", "wings", "crown"], Color("a0e0c0")],
			"trait": {"name": "Old Bargains", "text": "Hits have a one-in-five chance to bind the foe in frost and thorn.", "on": "hit", "chance": 0.2, "status": ["chill", 3.0, 0.35]},
			"sign": {"name": "Archfey", "text": "Every 10 seconds in a fight, the old wild breaks out round you for 1.3 times your damage.", "on": "pulse", "cooldown": 10.0, "burst": [140.0, 1.3], "color": Color("a0f0c0")}},
	],
	"stoneborn": [
		{"mark": [["trail", "motes", "orbit", "mist"], Color("b0a890")],
			"trait": {"name": "Rolling Stone", "text": "Each kill sends you rolling on a fifth faster for 4 seconds.", "on": "kill", "secs": 4.0, "mods": {"move_speed": {"percent": 0.2}}},
			"sign": {"name": "Landslide", "text": "A dodge brings the ground down round you for 1.2 times your damage.", "on": "dodge", "burst": [90.0, 1.2], "color": Color("c8b890")}},
		{"mark": [["eyes", "orbit", "runes", "aura"], Color("a0a0b0")],
			"trait": {"name": "Graniteheart", "text": "Standing still, you are a wall: two-fifths less harm.", "on": "still", "mods": {"damage_taken": {"percent": -0.4}, "knockback_resistance": {"flat": 0.8}}},
			"sign": {"name": "Living Fortress", "text": "Under a third of your health, you set like stone: harm cut by nine-tenths for 4 seconds (once a minute).", "on": "low", "secs": 4.0, "mods": {"damage_taken": {"percent": -0.9}}, "cooldown": 60.0}},
		{"mark": [["eyes", "motes", "crown", "aura"], Color("8a8070")],
			"trait": {"name": "Titan-stone", "text": "Always: a mountain's weight, a fifth more health.", "on": "always", "mods": {"max_health": {"percent": 0.2}}},
			"sign": {"name": "Mountain Walking", "text": "Every 10 seconds in a fight, the ground quakes round you for 1.5 times your damage.", "on": "pulse", "cooldown": 10.0, "burst": [150.0, 1.5], "color": Color("b0a080")}},
	],
	"vampire": [
		{"mark": [["eyes", "mist", "trail", "wings"], Color("a03050")],
			"trait": {"name": "Nightstalker", "text": "At night you move a fifth faster.", "on": "night", "mods": {"move_speed": {"percent": 0.2}}},
			"sign": {"name": "Shadow of Night", "text": "A dodge turns you to bats: harm halved and a third faster for 3 seconds.", "on": "dodge", "secs": 3.0, "mods": {"damage_taken": {"percent": -0.5}, "move_speed": {"percent": 0.33}}}},
		{"mark": [["eyes", "crown", "mist", "aura"], Color("c05070")],
			"trait": {"name": "Courtly Thirst", "text": "Each kill heals 5% of your health.", "on": "kill", "heal": 0.05},
			"sign": {"name": "Elder of the Court", "text": "Hits have a one-in-four chance to drain: they bleed, and you mend.", "on": "hit", "chance": 0.25, "status": ["bleed", 4.0, 0.3], "heal": 0.02}},
		{"mark": [["eyes", "wings", "mist", "crown"], Color("e02a4a")],
			"trait": {"name": "Blood-drinker", "text": "Each kill heals 7% of your health.", "on": "kill", "heal": 0.07},
			"sign": {"name": "Lord of the Night", "text": "At night: a third more damage and harm cut by a fifth.", "on": "night", "mods": {"physical_damage": {"percent": 0.33}, "damage_taken": {"percent": -0.2}}}},
	],
	"merfolk": [
		{"mark": [["trail", "motes", "orbit", "mist"], Color("5ab0e0")],
			"trait": {"name": "Wave-rider", "text": "In and by water you move two-fifths faster.", "on": "water", "mods": {"move_speed": {"percent": 0.4}}},
			"sign": {"name": "Riptide", "text": "A dodge throws a wave round you for your damage.", "on": "dodge", "burst": [90.0, 1.0], "color": Color("7ac8f0")}},
		{"mark": [["eyes", "orbit", "runes", "aura"], Color("70c8d0")],
			"trait": {"name": "Tide-singer", "text": "Each kill restores 6% of your mana.", "on": "kill", "mana": 0.06},
			"sign": {"name": "Voice of the Deep", "text": "Every 9 seconds in a fight, the tide crashes round you for 1.3 times your damage.", "on": "pulse", "cooldown": 9.0, "burst": [130.0, 1.3], "color": Color("6ad0f0")}},
		{"mark": [["eyes", "mist", "crown", "aura"], Color("3a6ab0")],
			"trait": {"name": "Abyssal", "text": "In water you are stronger: a fifth more damage, a fifth less harm.", "on": "water", "mods": {"physical_damage": {"percent": 0.2}, "damage_taken": {"percent": -0.2}}},
			"sign": {"name": "Leviathan", "text": "Under a third of your health, the deep rises in you: two-fifths of your health back (once a minute).", "on": "low", "heal": 0.4, "cooldown": 60.0}},
	],
}


## A path's powers, or {}.
static func of(race: String, path: int) -> Dictionary:
	var list: Array = PATHS.get(race, PATHS["human"])
	return list[path] if path >= 0 and path < list.size() else {}
