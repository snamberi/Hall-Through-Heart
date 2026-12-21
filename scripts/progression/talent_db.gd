class_name TalentDB
extends RefCounted
## The talent tree: one connected web. It starts at the Awakened Heart in
## the middle; five branches reach outward (Offense, Mobility, Defense,
## Survival, Fortune) and rings join neighbouring branches, so a build can
## wander from one to the next.
##
## A talent can be learned when one of its neighbours has a rank. Milestone
## talents (big, gold-rimmed) also need a number of points already spent in
## the tree: the first point, then every 10th, opens something major.
## Ids are stable; saves store ranks by id.

## Branch name, angle on screen, and colour.
const BRANCHES := {
	"offense": ["Offense", -PI / 2.0, Color("e0605a")],
	"mobility": ["Mobility", -PI / 2.0 + TAU / 5.0, Color("8fd66a")],
	"defense": ["Defense", -PI / 2.0 + TAU * 2.0 / 5.0, Color("7aa8e0")],
	"survival": ["Survival", -PI / 2.0 + TAU * 3.0 / 5.0, Color("e09ad0")],
	"fortune": ["Fortune", -PI / 2.0 + TAU * 4.0 / 5.0, Color("f0cf6a")],
}
const STEP := 92.0
## The crown: opened by any keystone, drawn with no line to it.
const CROWN := "heartsong"

## Each node: name, branch, ring (distance out), side (angle offset), kind,
## max ranks, mods per rank, optional "text", optional "milestone" (points
## that must already be spent), icon.
const BASE_NODES := {
	"awakened_heart": {"name": "Awakened Heart", "branch": "", "ring": 0, "side": 0.0, "kind": "milestone", "max": 1, "milestone": 0, "icon": 35,
		"mods": {"physical_damage": {"percent": 0.08}, "max_health": {"percent": 0.08}, "move_speed": {"percent": 0.05}},
		"text": "The first beat. The start of every path."},
	# --- offense
	"sharpened_edge": {"name": "Sharpened Edge", "branch": "offense", "ring": 1, "side": 0.0, "kind": "minor", "max": 3, "icon": 0, "mods": {"physical_damage": {"percent": 0.03}}},
	"quick_hands": {"name": "Quick Hands", "branch": "offense", "ring": 2, "side": 0.0, "kind": "minor", "max": 3, "icon": 3, "mods": {"attack_speed": {"percent": 0.025}}},
	"bloodlust": {"name": "Bloodlust", "branch": "offense", "ring": 3, "side": 0.0, "kind": "milestone", "max": 1, "milestone": 10, "icon": 1,
		"mods": {"physical_damage": {"percent": 0.15}, "attack_speed": {"percent": 0.05}}},
	"cruelty": {"name": "Cruelty", "branch": "offense", "ring": 4, "side": 0.0, "kind": "minor", "max": 3, "icon": 15, "mods": {"critical_damage": {"flat": 0.1}}},
	"keen_strikes": {"name": "Keen Strikes", "branch": "offense", "ring": 4, "side": 0.2, "kind": "minor", "max": 3, "icon": 40, "mods": {"critical_chance": {"flat": 0.015}}},
	"executioner": {"name": "Executioner", "branch": "offense", "ring": 5, "side": 0.0, "kind": "milestone", "max": 1, "milestone": 20, "icon": 22, "mods": {},
		"text": "Deal 40% more damage to enemies below 30% health."},
	"killing_rhythm": {"name": "Killing Rhythm", "branch": "offense", "ring": 6, "side": 0.0, "kind": "major", "max": 1, "icon": 31,
		"mods": {"physical_damage": {"percent": 0.08}, "attack_speed": {"percent": 0.06}}},
	"berserker": {"name": "Berserker", "branch": "offense", "ring": 7, "side": -0.12, "kind": "keystone", "max": 1, "milestone": 30, "icon": 2,
		"mods": {"damage_taken": {"percent": 0.15}}, "text": "Deal 40% more damage while below 35% health."},
	"glass_cannon": {"name": "Glass Cannon", "branch": "offense", "ring": 7, "side": 0.12, "kind": "keystone", "max": 1, "milestone": 30, "icon": 18,
		"mods": {"physical_damage": {"percent": 0.3}, "max_health": {"percent": -0.25}}},
	# --- mobility
	"fleet_foot": {"name": "Fleet Foot", "branch": "mobility", "ring": 1, "side": 0.0, "kind": "minor", "max": 3, "icon": 9, "mods": {"move_speed": {"percent": 0.025}}},
	"second_wind": {"name": "Second Wind", "branch": "mobility", "ring": 2, "side": 0.0, "kind": "minor", "max": 3, "icon": 37, "mods": {"stamina_regen": {"percent": 0.08}}},
	"wind_runner": {"name": "Wind Runner", "branch": "mobility", "ring": 3, "side": 0.0, "kind": "milestone", "max": 1, "milestone": 10, "icon": 39,
		"mods": {"move_speed": {"percent": 0.12}, "dodge_distance": {"percent": 0.2}}},
	"tumbler": {"name": "Tumbler", "branch": "mobility", "ring": 4, "side": 0.0, "kind": "minor", "max": 3, "icon": 29, "mods": {"dodge_efficiency": {"percent": 0.05}}},
	"light_step": {"name": "Light Step", "branch": "mobility", "ring": 4, "side": 0.2, "kind": "minor", "max": 3, "icon": 9, "mods": {"max_stamina": {"flat": 10.0}}},
	"phantom_step": {"name": "Phantom Step", "branch": "mobility", "ring": 5, "side": 0.0, "kind": "milestone", "max": 1, "milestone": 20, "icon": 29,
		"mods": {"dodge_efficiency": {"percent": 0.3}, "stamina_cost_multiplier": {"percent": -0.3}}},
	"swift_blade": {"name": "Swift Blade", "branch": "mobility", "ring": 6, "side": 0.0, "kind": "major", "max": 1, "icon": 3, "mods": {"attack_speed": {"percent": 0.08}, "move_speed": {"percent": 0.05}}},
	"perfect_dodge": {"name": "Perfect Dodge", "branch": "mobility", "ring": 7, "side": 0.0, "kind": "keystone", "max": 1, "milestone": 30, "icon": 29, "mods": {},
		"text": "Dodging through an attack grants +10% critical-hit chance for 5 seconds."},
	# --- defense
	"toughness": {"name": "Toughness", "branch": "defense", "ring": 1, "side": 0.0, "kind": "minor", "max": 3, "icon": 35, "mods": {"max_health": {"percent": 0.04}}},
	"thick_hide": {"name": "Thick Hide", "branch": "defense", "ring": 2, "side": 0.0, "kind": "minor", "max": 3, "icon": 7, "mods": {"armor": {"flat": 4.0, "percent": 0.05}}},
	"bulwark": {"name": "Bulwark", "branch": "defense", "ring": 3, "side": 0.0, "kind": "milestone", "max": 1, "milestone": 10, "icon": 5,
		"mods": {"damage_taken": {"percent": -0.1}, "armor": {"percent": 0.15}}},
	"iron_will": {"name": "Iron Will", "branch": "defense", "ring": 4, "side": 0.0, "kind": "minor", "max": 3, "icon": 6, "mods": {"knockback_resistance": {"flat": 0.1}, "max_health": {"flat": 15.0}}},
	"plated": {"name": "Plated", "branch": "defense", "ring": 4, "side": 0.2, "kind": "minor", "max": 3, "icon": 7, "mods": {"armor": {"flat": 6.0}}},
	"last_stand": {"name": "Last Stand", "branch": "defense", "ring": 5, "side": 0.0, "kind": "milestone", "max": 1, "milestone": 20, "icon": 5, "mods": {},
		"text": "Below 30% health, take 30% less damage."},
	"fortress": {"name": "Fortress", "branch": "defense", "ring": 6, "side": 0.0, "kind": "major", "max": 1, "icon": 5, "mods": {"max_health": {"percent": 0.12}, "armor": {"percent": 0.2}}},
	"unbreakable": {"name": "Unbreakable", "branch": "defense", "ring": 7, "side": 0.0, "kind": "keystone", "max": 1, "milestone": 30, "icon": 6, "mods": {},
		"text": "A blow that would kill you leaves you at 1 health instead. Once every 2 minutes."},
	# --- survival
	"field_medic": {"name": "Field Medic", "branch": "survival", "ring": 1, "side": 0.0, "kind": "minor", "max": 3, "icon": 16, "mods": {"health_regen": {"flat": 0.5}}},
	"hardy": {"name": "Hardy", "branch": "survival", "ring": 2, "side": 0.0, "kind": "minor", "max": 3, "icon": 37, "mods": {"max_stamina": {"percent": 0.05}}},
	"second_heart": {"name": "Second Heart", "branch": "survival", "ring": 3, "side": 0.0, "kind": "milestone", "max": 1, "milestone": 10, "icon": 35,
		"mods": {"max_health": {"percent": 0.15}, "health_regen": {"flat": 1.5}}},
	"deep_breath": {"name": "Deep Breath", "branch": "survival", "ring": 4, "side": 0.0, "kind": "minor", "max": 3, "icon": 36, "mods": {"max_mana": {"percent": 0.06}, "mana_regen": {"percent": 0.08}}},
	"forager": {"name": "Forager", "branch": "survival", "ring": 4, "side": 0.2, "kind": "minor", "max": 3, "icon": 44, "mods": {"gather_speed": {"percent": 0.08}}},
	"vampiric_strike": {"name": "Vampiric Strike", "branch": "survival", "ring": 5, "side": 0.0, "kind": "milestone", "max": 1, "milestone": 20, "icon": 20,
		"mods": {"life_steal": {"flat": 0.03}}, "text": "No single hit heals more than 5% of your maximum health."},
	"survivor": {"name": "Survivor", "branch": "survival", "ring": 6, "side": 0.0, "kind": "major", "max": 1, "icon": 13, "mods": {"max_health": {"percent": 0.1}, "health_regen": {"flat": 1.0}}},
	"undying": {"name": "Undying", "branch": "survival", "ring": 7, "side": 0.0, "kind": "keystone", "max": 1, "milestone": 30, "icon": 35, "mods": {},
		"text": "Health starts returning 2 seconds after a hit instead of 5, and twice as fast."},
	# --- fortune
	"keen_eye": {"name": "Keen Eye", "branch": "fortune", "ring": 1, "side": 0.0, "kind": "minor", "max": 3, "icon": 12, "mods": {"magic_find": {"flat": 0.03}}},
	"prospector": {"name": "Prospector", "branch": "fortune", "ring": 2, "side": 0.0, "kind": "minor", "max": 3, "icon": 17, "mods": {"gold_find": {"percent": 0.06}}},
	"golden_touch": {"name": "Golden Touch", "branch": "fortune", "ring": 3, "side": 0.0, "kind": "milestone", "max": 1, "milestone": 10, "icon": 17,
		"mods": {"gold_find": {"percent": 0.25}, "magic_find": {"flat": 0.15}}},
	"lucky_strikes": {"name": "Lucky Strikes", "branch": "fortune", "ring": 4, "side": 0.0, "kind": "minor", "max": 3, "icon": 40, "mods": {"critical_chance": {"flat": 0.012}}},
	"scavenger": {"name": "Scavenger", "branch": "fortune", "ring": 4, "side": 0.2, "kind": "minor", "max": 3, "icon": 13, "mods": {"magic_find": {"flat": 0.03}}},
	"lucky_star": {"name": "Lucky Star", "branch": "fortune", "ring": 5, "side": 0.0, "kind": "milestone", "max": 1, "milestone": 20, "icon": 40,
		"mods": {"critical_chance": {"flat": 0.08}, "critical_damage": {"flat": 0.25}}},
	"windfall": {"name": "Windfall", "branch": "fortune", "ring": 6, "side": 0.0, "kind": "major", "max": 1, "icon": 11, "mods": {"magic_find": {"flat": 0.1}, "gold_find": {"percent": 0.15}}},
	"treasure_hunter": {"name": "Treasure Hunter", "branch": "fortune", "ring": 7, "side": 0.0, "kind": "keystone", "max": 1, "milestone": 30, "icon": 10,
		"mods": {"magic_find": {"flat": 0.25}, "gold_find": {"percent": 0.25}, "physical_damage": {"percent": -0.08}}},
	# --- the crown: at the far end of the web
	"heartsong": {"name": "Heartsong", "branch": "", "ring": 0, "side": 0.0, "kind": "milestone", "max": 1, "milestone": 40, "icon": 35,
		"mods": {"physical_damage": {"percent": 0.12}, "max_health": {"percent": 0.12}, "attack_speed": {"percent": 0.06}, "magic_power": {"percent": 0.12}},
		"text": "Every branch hums together. Reached from any keystone."},
}

const BRANCH_ORDER: Array[String] = ["offense", "mobility", "defense", "survival", "fortune"]

## Two wings flank every branch: chains of talents at half-rings that
## leave the branch at ring 2 and run outward beside it, ending in a major
## talent. Each entry: [name, icon, max ranks, mods per rank].
const WINGS := {
	"offense": [
		[["Honed Steel", 0, 3, {"physical_damage": {"flat": 1.5}}], ["Heavy Hand", 1, 3, {"physical_damage": {"percent": 0.02}}],
			["Flurry", 3, 3, {"attack_speed": {"percent": 0.02}}], ["Rend", 15, 3, {"critical_damage": {"flat": 0.06}}],
			["Warpath", 2, 1, {"physical_damage": {"percent": 0.1}, "critical_chance": {"flat": 0.03}}]],
		[["Kindling", 18, 3, {"fire_damage": {"flat": 1.5}}], ["Rime", 19, 3, {"frost_damage": {"flat": 1.5}}],
			["Venom Edge", 63, 3, {"poison_damage": {"flat": 1.5}}], ["Night Edge", 20, 3, {"shadow_damage": {"flat": 1.5}}],
			["Elemental Fury", 33, 1, {"fire_damage": {"percent": 0.15}, "frost_damage": {"percent": 0.15}, "poison_damage": {"percent": 0.15}, "shadow_damage": {"percent": 0.15}}]],
	],
	"mobility": [
		[["Quick Feet", 9, 3, {"move_speed": {"percent": 0.02}}], ["Rolling", 29, 3, {"dodge_distance": {"percent": 0.05}}],
			["Light Breath", 37, 3, {"stamina_regen": {"percent": 0.06}}], ["Sidestep", 29, 3, {"dodge_efficiency": {"percent": 0.04}}],
			["Windwalker", 39, 1, {"move_speed": {"percent": 0.06}, "attack_speed": {"percent": 0.04}}]],
		[["Eagle Eye", 40, 3, {"critical_chance": {"flat": 0.008}}], ["Pursuit", 9, 3, {"move_speed": {"flat": 4.0}}],
			["Steady Aim", 32, 3, {"physical_damage": {"percent": 0.02}}], ["Tireless", 37, 3, {"max_stamina": {"flat": 8.0}}],
			["Apex Hunter", 92, 1, {"critical_chance": {"flat": 0.04}, "critical_damage": {"flat": 0.15}}]],
	],
	"defense": [
		[["Riveted", 7, 3, {"armor": {"flat": 5.0}}], ["Braced", 6, 3, {"knockback_resistance": {"flat": 0.06}}],
			["Steel Skin", 7, 3, {"armor": {"percent": 0.04}}], ["Hold the Line", 5, 3, {"damage_taken": {"percent": -0.02}}],
			["Iron Bastion", 5, 1, {"armor": {"percent": 0.12}, "max_health": {"percent": 0.06}}]],
		[["Fireward", 18, 3, {"fire_resist": {"flat": 0.04}}], ["Frostward", 19, 3, {"frost_resist": {"flat": 0.04}}],
			["Venomward", 63, 3, {"poison_resist": {"flat": 0.04}}], ["Shadeward", 20, 3, {"shadow_resist": {"flat": 0.04}, "holy_resist": {"flat": 0.02}}],
			["Warded Soul", 12, 1, {"elemental_resistance": {"flat": 0.1}}]],
	],
	"survival": [
		[["Thick Blood", 35, 3, {"max_health": {"flat": 12.0}}], ["Mending", 16, 3, {"health_regen": {"flat": 0.4}}],
			["Bloodletting", 20, 3, {"life_steal": {"flat": 0.006}}], ["Iron Lungs", 37, 3, {"max_stamina": {"percent": 0.04}}],
			["Heartbeat", 35, 1, {"max_health": {"percent": 0.1}, "health_regen": {"flat": 1.0}}]],
		[["Clear Mind", 36, 3, {"max_mana": {"percent": 0.05}}], ["Flowing Mana", 36, 3, {"mana_regen": {"percent": 0.06}}],
			["Spellblood", 33, 3, {"magic_power": {"percent": 0.03}}], ["Holy Light", 65, 3, {"holy_damage": {"flat": 1.5}}],
			["Archmind", 27, 1, {"magic_power": {"percent": 0.12}, "max_mana": {"percent": 0.1}}]],
	],
	"fortune": [
		[["Lucky Pick", 49, 3, {"mining_efficiency": {"percent": 0.05}}], ["Green Thumb", 44, 3, {"gather_speed": {"percent": 0.05}}],
			["Haggler", 17, 3, {"gold_find": {"percent": 0.04}}], ["Collector", 13, 3, {"magic_find": {"flat": 0.02}}],
			["Hoarder", 17, 1, {"gold_find": {"percent": 0.12}, "magic_find": {"flat": 0.06}}]],
		[["Lucky Charm", 40, 3, {"critical_chance": {"flat": 0.006}}], ["Fortune's Edge", 15, 3, {"critical_damage": {"flat": 0.05}}],
			["Dodgy Luck", 29, 3, {"dodge_efficiency": {"percent": 0.03}}], ["Windfall Blades", 0, 3, {"physical_damage": {"percent": 0.015}}],
			["Jackpot", 11, 1, {"critical_chance": {"flat": 0.03}, "magic_find": {"flat": 0.06}}]],
	],
}
## Past each branch's keystones: an Ascendant talent of five ranks, then a
## Paragon. [name, icon, mods per rank] for each.
const ASCENDANT := {
	"offense": [["Ascendant Might", 1, {"physical_damage": {"percent": 0.03}}], ["Paragon of War", 2, {"physical_damage": {"percent": 0.15}, "critical_damage": {"flat": 0.25}}]],
	"mobility": [["Ascendant Grace", 39, {"attack_speed": {"percent": 0.02}, "move_speed": {"percent": 0.01}}], ["Paragon of Wind", 29, {"move_speed": {"percent": 0.1}, "dodge_efficiency": {"percent": 0.2}}]],
	"defense": [["Ascendant Bulwark", 5, {"armor": {"percent": 0.04}, "max_health": {"percent": 0.02}}], ["Paragon of Stone", 6, {"damage_taken": {"percent": -0.1}, "armor": {"percent": 0.15}}]],
	"survival": [["Ascendant Vigor", 35, {"max_health": {"percent": 0.03}, "health_regen": {"flat": 0.3}}], ["Paragon of Life", 13, {"max_health": {"percent": 0.15}, "life_steal": {"flat": 0.02}}]],
	"fortune": [["Ascendant Luck", 12, {"magic_find": {"flat": 0.03}, "gold_find": {"percent": 0.04}}], ["Paragon of Fortune", 10, {"magic_find": {"flat": 0.2}, "critical_chance": {"flat": 0.03}}]],
}

## Outer wings: two more chains per branch, leaving its ring-5 milestone and
## running far outward in a lane between the spine and the inner wings. Small, steady gains (many of 1% a
## rank, five ranks each), ending in a major talent.
## Each entry: [name, icon, max ranks, mods per rank].
const OUTER_WINGS := {
	"offense": [
		[["Whetstone", 0, 5, {"physical_damage": {"percent": 0.01}}], ["Follow Through", 3, 5, {"attack_speed": {"percent": 0.01}}],
			["Weak Spot", 40, 5, {"critical_chance": {"flat": 0.005}}], ["Deep Cuts", 15, 5, {"critical_damage": {"flat": 0.02}}],
			["Battle Hunger", 1, 5, {"physical_damage": {"percent": 0.01}, "life_steal": {"flat": 0.001}}],
			["Warlord", 2, 1, {"physical_damage": {"percent": 0.08}, "attack_speed": {"percent": 0.04}, "critical_damage": {"flat": 0.1}}]],
		[["Ember Touch", 18, 5, {"fire_damage": {"percent": 0.02}}], ["Frost Touch", 19, 5, {"frost_damage": {"percent": 0.02}}],
			["Toxin Touch", 63, 5, {"poison_damage": {"percent": 0.02}}], ["Shade Touch", 20, 5, {"shadow_damage": {"percent": 0.02}}],
			["Dawn Touch", 65, 5, {"holy_damage": {"percent": 0.02}}],
			["Storm of Edges", 33, 1, {"fire_damage": {"flat": 4.0}, "frost_damage": {"flat": 4.0}, "physical_damage": {"percent": 0.05}}]],
	],
	"mobility": [
		[["Long Stride", 9, 5, {"move_speed": {"percent": 0.01}}], ["Easy Breath", 37, 5, {"stamina_regen": {"percent": 0.02}}],
			["Slip Away", 29, 5, {"dodge_efficiency": {"percent": 0.01}}], ["Far Roll", 29, 5, {"dodge_distance": {"percent": 0.02}}],
			["Light Load", 37, 5, {"stamina_cost_multiplier": {"percent": -0.01}}],
			["Gale Dancer", 39, 1, {"move_speed": {"percent": 0.05}, "dodge_efficiency": {"percent": 0.08}, "attack_speed": {"percent": 0.03}}]],
		[["Quick Draw", 3, 5, {"attack_speed": {"percent": 0.008}}], ["Trail Sense", 9, 5, {"move_speed": {"flat": 2.0}}],
			["Second Breath", 37, 5, {"max_stamina": {"flat": 4.0}}], ["Hunter's Pace", 32, 5, {"critical_chance": {"flat": 0.004}}],
			["Wayfarer", 39, 5, {"gather_speed": {"percent": 0.01}, "move_speed": {"percent": 0.005}}],
			["Ghost Step", 29, 1, {"dodge_distance": {"percent": 0.15}, "stamina_regen": {"percent": 0.15}}]],
	],
	"defense": [
		[["Rivets", 7, 5, {"armor": {"percent": 0.01}}], ["Thick Plates", 7, 5, {"armor": {"flat": 2.0}}],
			["Stubborn", 6, 5, {"knockback_resistance": {"flat": 0.02}}], ["Endure", 5, 5, {"damage_taken": {"percent": -0.01}}],
			["Stout Heart", 35, 5, {"max_health": {"percent": 0.01}}],
			["Living Wall", 5, 1, {"armor": {"percent": 0.08}, "damage_taken": {"percent": -0.04}, "max_health": {"percent": 0.04}}]],
		[["Ember Skin", 18, 5, {"fire_resist": {"flat": 0.01}}], ["Frost Skin", 19, 5, {"frost_resist": {"flat": 0.01}}],
			["Venom Skin", 63, 5, {"poison_resist": {"flat": 0.01}}], ["Shade Skin", 20, 5, {"shadow_resist": {"flat": 0.01}}],
			["Dawn Skin", 65, 5, {"holy_resist": {"flat": 0.01}}],
			["Unbowed", 12, 1, {"elemental_resistance": {"flat": 0.06}, "armor": {"percent": 0.05}}]],
	],
	"survival": [
		[["Steady Pulse", 35, 5, {"max_health": {"percent": 0.01}}], ["Knitting Flesh", 16, 5, {"health_regen": {"flat": 0.2}}],
			["Thirst", 20, 5, {"life_steal": {"flat": 0.002}}], ["Deep Lungs", 37, 5, {"max_stamina": {"percent": 0.01}}],
			["Will to Live", 13, 5, {"max_health": {"flat": 5.0}}],
			["Evergreen", 35, 1, {"max_health": {"percent": 0.06}, "health_regen": {"flat": 1.5}}]],
		[["Calm Mind", 36, 5, {"max_mana": {"percent": 0.01}}], ["Trickle", 36, 5, {"mana_regen": {"percent": 0.02}}],
			["Spell Thread", 33, 5, {"magic_power": {"percent": 0.01}}], ["Focus", 27, 5, {"magic_power": {"percent": 0.01}, "max_mana": {"flat": 2.0}}],
			["Kindred", 65, 5, {"holy_damage": {"percent": 0.02}}],
			["Wellspring", 27, 1, {"magic_power": {"percent": 0.08}, "mana_regen": {"percent": 0.15}}]],
	],
	"fortune": [
		[["Sharp Eyes", 12, 5, {"magic_find": {"flat": 0.01}}], ["Coin Sense", 17, 5, {"gold_find": {"percent": 0.01}}],
			["Prospecting", 49, 5, {"mining_efficiency": {"percent": 0.01}}], ["Nimble Fingers", 44, 5, {"gather_speed": {"percent": 0.01}}],
			["Lucky Find", 13, 5, {"magic_find": {"flat": 0.01}, "gold_find": {"percent": 0.01}}],
			["Midas", 17, 1, {"gold_find": {"percent": 0.1}, "magic_find": {"flat": 0.05}}]],
		[["Fickle Fate", 40, 5, {"critical_chance": {"flat": 0.004}}], ["Gambler", 15, 5, {"critical_damage": {"flat": 0.02}}],
			["Close Call", 29, 5, {"dodge_efficiency": {"percent": 0.01}}], ["Charmed", 11, 5, {"physical_damage": {"percent": 0.008}}],
			["Four Leaves", 40, 5, {"critical_chance": {"flat": 0.003}, "magic_find": {"flat": 0.005}}],
			["Fortune Favours", 11, 1, {"critical_chance": {"flat": 0.03}, "critical_damage": {"flat": 0.12}}]],
	],
}
## Bridges between neighbouring branches, far out past the Paragons: nine
## small talents on an arc (1% a rank, five ranks) with a Confluence in
## the middle. Key: "branch|next branch"; value: [Confluence name, icon,
## its mods, [stat, kind, amount per rank] cycled along the arc].
const BRIDGES := {
	"offense|mobility": ["Confluence of the Hunt", 92, {"attack_speed": {"percent": 0.06}, "move_speed": {"percent": 0.04}, "critical_chance": {"flat": 0.02}},
		[["attack_speed", "percent", 0.01], ["move_speed", "percent", 0.01], ["physical_damage", "percent", 0.01]]],
	"mobility|defense": ["Confluence of the Shield-Runner", 5, {"dodge_efficiency": {"percent": 0.08}, "armor": {"percent": 0.06}},
		[["dodge_efficiency", "percent", 0.01], ["armor", "percent", 0.01], ["max_stamina", "percent", 0.01]]],
	"defense|survival": ["Confluence of the Unyielding", 35, {"max_health": {"percent": 0.08}, "damage_taken": {"percent": -0.04}},
		[["max_health", "percent", 0.01], ["armor", "percent", 0.01], ["health_regen", "flat", 0.1]]],
	"survival|fortune": ["Confluence of Plenty", 13, {"magic_find": {"flat": 0.06}, "health_regen": {"flat": 1.0}, "gold_find": {"percent": 0.06}},
		[["magic_find", "flat", 0.01], ["max_health", "percent", 0.01], ["gold_find", "percent", 0.01]]],
	"fortune|offense": ["Confluence of the Gambler's Edge", 40, {"critical_chance": {"flat": 0.03}, "critical_damage": {"flat": 0.2}},
		[["critical_damage", "flat", 0.02], ["physical_damage", "percent", 0.01], ["critical_chance", "flat", 0.003]]],
}
## How many small talents each bridge's arc holds (the Confluence is the middle one).
const BRIDGE_LENGTH := 9

## Every talent: the hand-placed ones above, plus the wings, the Ascendant
## tier, the outer wings and the bridges built from the tables.
static var NODES: Dictionary = _all_nodes()

static var _edges: Array = []
static var _positions: Dictionary = {}


static func _all_nodes() -> Dictionary:
	var nodes: Dictionary = BASE_NODES.duplicate(true)
	for branch: String in WINGS:
		for wing in 2:
			var side := -1.0 if wing == 0 else 1.0
			var previous := _base_at_ring(branch, 2)
			var entries: Array = WINGS[branch][wing]
			for index in entries.size():
				var entry: Array = entries[index]
				var ring := 2.5 + index
				var id := "%s_%s" % [branch, (entry[0] as String).to_snake_case().replace("'", "")]
				var last: bool = index == entries.size() - 1
				nodes[id] = {"name": entry[0], "branch": branch, "ring": ring, "side": side * (0.25 / ring + 0.36),
					"kind": "major" if last else "minor", "max": entry[2], "icon": entry[1], "mods": entry[3], "links": [previous]}
				if last:
					nodes[id]["milestone"] = 15
				previous = id
		var keystones: Array = []
		for id: String in BASE_NODES:
			if BASE_NODES[id]["branch"] == branch and BASE_NODES[id]["kind"] == "keystone":
				keystones.append(id)
		var ascendant: Array = ASCENDANT[branch]
		var first := "%s_ascendant" % branch
		nodes[first] = {"name": ascendant[0][0], "branch": branch, "ring": 8, "side": 0.0, "kind": "minor", "max": 5, "milestone": 35,
			"icon": ascendant[0][1], "mods": ascendant[0][2], "links": keystones}
		nodes["%s_paragon" % branch] = {"name": ascendant[1][0], "branch": branch, "ring": 9, "side": 0.0, "kind": "keystone", "max": 1, "milestone": 50,
			"icon": ascendant[1][1], "mods": ascendant[1][2], "links": [first]}
		# The outer wings, from the ring-5 milestone.
		for wing in 2:
			var side := -1.0 if wing == 0 else 1.0
			var previous := _base_at_ring(branch, 5)
			var entries: Array = OUTER_WINGS[branch][wing]
			for index in entries.size():
				var entry: Array = entries[index]
				var ring := 5.7 + index
				var id := "%s_outer_%s" % [branch, (entry[0] as String).to_snake_case().replace("'", "")]
				var last: bool = index == entries.size() - 1
				nodes[id] = {"name": entry[0], "branch": branch, "ring": ring, "side": side * 0.22,
					"kind": "major" if last else "minor", "max": entry[2], "icon": entry[1], "mods": entry[3], "links": [previous]}
				if last:
					nodes[id]["milestone"] = 45
				previous = id
	# The bridges between neighbours, from Paragon to Paragon.
	for index in BRANCH_ORDER.size():
		var here := BRANCH_ORDER[index]
		var next := BRANCH_ORDER[(index + 1) % BRANCH_ORDER.size()]
		var bridge: Array = BRIDGES["%s|%s" % [here, next]]
		var span := TAU / BRANCH_ORDER.size()
		var start := "%s_bridge_out" % here
		nodes[start] = {"name": "Far Road", "branch": here, "ring": 10.2, "side": 0.12, "kind": "minor", "max": 1, "milestone": 55,
			"icon": 39, "mods": {"move_speed": {"percent": 0.01}}, "links": ["%s_paragon" % here]}
		var previous := start
		var cycle: Array = bridge[3]
		for step in BRIDGE_LENGTH:
			var share := (step + 1.0) / (BRIDGE_LENGTH + 1.0)
			var side := 0.12 + (span - 0.24) * share
			@warning_ignore("integer_division")
			var middle: bool = step == BRIDGE_LENGTH / 2
			var id := "%s_%s_bridge_%d" % [here, next, step]
			if middle:
				nodes[id] = {"name": bridge[0], "branch": here, "ring": 11.4, "side": side, "kind": "major", "max": 1, "milestone": 60,
					"icon": bridge[1], "mods": bridge[2], "links": [previous]}
			else:
				var stat: Array = cycle[step % cycle.size()]
				nodes[id] = {"name": "Wanderer's %s" % ["Grit", "Spark", "Ease", "Edge", "Ward", "Luck", "Pulse", "Way", "Pace"][step], "branch": here,
					"ring": 11.4, "side": side, "kind": "minor", "max": 5, "icon": bridge[1], "mods": {stat[0]: {stat[1]: stat[2]}}, "links": [previous]}
			previous = id
		var end := "%s_bridge_in" % next
		nodes[end] = {"name": "Far Road", "branch": next, "ring": 10.2, "side": -0.12, "kind": "minor", "max": 1, "milestone": 55,
			"icon": 39, "mods": {"move_speed": {"percent": 0.01}}, "links": [previous, "%s_paragon" % next]}
	return nodes


static func _base_at_ring(branch: String, ring: int) -> String:
	for id: String in BASE_NODES:
		var node: Dictionary = BASE_NODES[id]
		if node["branch"] == branch and node["ring"] == ring and node["side"] == 0.0:
			return id
	return ""


## Where a node sits on the tree's canvas, the Heart at the origin.
static func position(id: String) -> Vector2:
	if _positions.is_empty():
		for node_id: String in NODES:
			var node: Dictionary = NODES[node_id]
			if node["branch"] == "":
				_positions[node_id] = Vector2.ZERO if node_id == "awakened_heart" else Vector2(0, 0)
			else:
				var angle: float = BRANCHES[node["branch"]][1] + node["side"]
				_positions[node_id] = Vector2.from_angle(angle) * STEP * node["ring"]
		# The crown floats in the gap between Defense and Survival.
		_positions[CROWN] = Vector2(0, STEP * 7.6)
	return _positions[id]


## Pairs of node ids that are joined.
static func edges() -> Array:
	if not _edges.is_empty():
		return _edges
	for branch in BRANCH_ORDER:
		var chain := _chain(branch)
		_edges.append(["awakened_heart", chain[0]])
		for index in chain.size() - 1:
			_edges.append([chain[index], chain[index + 1]])
		# Side nodes hang off ring 4; keystones off ring 6.
		for id: String in NODES:
			var node: Dictionary = NODES[id]
			if node["branch"] == branch and node["side"] != 0.0 and not node.has("links"):
				var ring: int = node["ring"]
				_edges.append([_at_ring(branch, ring if node["kind"] != "keystone" else ring - 1), id])
	# Wings and the Ascendant tier name what they grow from.
	for id: String in NODES:
		for other: String in NODES[id].get("links", []):
			_edges.append([other, id])
	# A ring joining each branch to the next, at ring 2. Nothing else runs
	# across: every path keeps to its own lane, so no line crosses another.
	for index in BRANCH_ORDER.size():
		var here := BRANCH_ORDER[index]
		var next := BRANCH_ORDER[(index + 1) % BRANCH_ORDER.size()]
		_edges.append([_at_ring(here, 2), _at_ring(next, 2)])
	return _edges


## The keystones the crown opens from. No line is drawn to it: it floats
## in the gap below the Heart, and any one of them opens it.
static func crown_keys() -> Array[String]:
	var result: Array[String] = []
	for id: String in BASE_NODES:
		if BASE_NODES[id]["kind"] == "keystone":
			result.append(id)
	return result


static func neighbours(id: String) -> Array[String]:
	var result: Array[String] = []
	if id == CROWN:
		return crown_keys()
	if id in crown_keys():
		result.append(CROWN)
	for edge: Array in edges():
		if edge[0] == id:
			result.append(edge[1])
		elif edge[1] == id:
			result.append(edge[0])
	return result


## Lines describing what `ranks` ranks of a node give.
static func describe(id: String, ranks: int) -> PackedStringArray:
	var lines: PackedStringArray = []
	var mods: Dictionary = NODES[id]["mods"]
	for stat: String in mods:
		for kind: String in mods[stat]:
			var amount: float = mods[stat][kind] * ranks
			var text := ItemDB.describe_modifier({"stat": stat, "kind": kind, "value": absf(amount)})
			lines.append(text if amount >= 0.0 else "-" + text.substr(1))
	if NODES[id].has("text"):
		lines.append(NODES[id]["text"])
	return lines


static func _chain(branch: String) -> Array[String]:
	var ids: Array[String] = []
	for ring in range(1, 8):
		var id := _at_ring(branch, ring)
		if id != "":
			ids.append(id)
	return ids


static func _at_ring(branch: String, ring: int) -> String:
	return _base_at_ring(branch, ring)
