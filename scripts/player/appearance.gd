class_name Appearance
extends RefCounted
## How the player looks. A character is a dictionary of choices:
##
##   race                         who they are: sets a starting look and a few gifts
##   skin, clothes, trousers      colours, recoloured on the body sheet by a palette-swap shader
##   hair_style, hair, beard      shape and colour of hair (separate layers over a bald body)
##   eyes, ears, horns, tail, wings, mark    features, each its own layer
##   height, build                how tall and how broad
##   look                         a whole outfit unlocked through achievements
##
## Every list here is one row of choices in the character creator and the
## wardrobe; indices are saved, so only ever add to the ends.

## The body sheet's own colours, in the order the shader swaps them.
const SOURCE: Array[String] = [
	"e8c4a0", "c99c7c", "9c7460", "b98a6c",   # skin x3, shade
	"6e4a33", "523625", "38241a",             # hair x3 (unused: hair is a layer)
	"b9ad92", "968a72", "6e6454", "7d7260",   # tunic x3, fold
	"4c4a5e", "383648", "272633",             # trousers x3
	"553f34", "3c372e", "1f1e29",             # outlines of the skin, clothes and trousers
]
## How much darker than its darkest tone each outline is drawn (skin,
## clothes, trousers: trousers are dark already).
const OUTLINE_DARKEN: Array[float] = [0.45, 0.45, 0.2]
const SKIN_TONES: Array[Array] = [
	["e8c4a0", "c99c7c", "9c7460", "b98a6c"], ["f6dcc6", "dcb89c", "ac8a70", "cca488"], ["d0a078", "a87a56", "7a5236", "9a6a48"],
	["9a6644", "7a4c30", "54321e", "6a402a"], ["6a4430", "4e3020", "321e14", "422a1c"], ["e2e0e8", "c4c0cc", "96909e", "b2aebc"],
	["9cc878", "74a054", "4e7438", "608a44"], ["a4ae72", "808a54", "5a643c", "6e7848"], ["8ff0c8", "5fd0a0", "3a9a78", "4ab48c"],
	["eeeadc", "cfcab8", "9c9888", "b8b4a2"], ["e87060", "bc4c42", "84302c", "a03c36"], ["a83a44", "802a32", "581a20", "6c222a"],
	["5ab4a2", "3e8c7c", "2a6458", "34786a"], ["7ab8e8", "5690c4", "3a6894", "487cac"], ["a8a8b6", "848490", "5c5c68", "70707c"],
	["b890e0", "9068b8", "664888", "7a58a0"], ["f0e4e8", "d4c0c8", "a4909a", "bca8b0"], ["e4b470", "bc8c4c", "8a6030", "a47440"],
	["c89068", "a06c48", "70482e", "88583a"], ["f0c8b8", "d0a494", "a07868", "bc8e7e"], ["5a3428", "42241a", "2c1610", "361c14"]
]
const SKIN_NAMES: Array[String] = ["Fair", "Pale", "Tan", "Brown", "Dark", "Ashen", "Goblin green", "Olive", "Slime", "Bone", "Ember red", "Crimson",
	"Scale teal", "Sea blue", "Stone", "Violet", "Moonlit", "Golden", "Bronze", "Rosy", "Umber"]
const HAIR: Array[Array] = [
	["8a6044", "523625", "38241a"], ["3a3238", "1c181c", "100c10"], ["f0d078", "c8a050", "907034"], ["d05a34", "963820", "6a2414"],
	["f0eef2", "bcbac2", "8a8892"], ["7a8ab0", "4c5a7a", "343e56"], ["fff4d8", "e0d0a8", "b0a078"], ["f090b8", "c06088", "8a3c5c"],
	["78c860", "4c9838", "306a22"], ["50c8c0", "2c9890", "1a6a64"], ["a070e0", "7448b0", "4c2c80"], ["f09040", "c46820", "8c4410"],
	["4a5a9a", "303c70", "1e264c"], ["a89080", "7c6858", "544438"],
	["c8b8a8", "9c8c7c", "706252"], ["e05050", "a83030", "701c1c"], ["4060c0", "283c8c", "18245c"], ["f8f0a0", "d8c868", "a09038"],
	["202830", "141a20", "0a0e12"], ["e8a0d8", "b870a8", "804c74"]
]
const HAIR_NAMES: Array[String] = ["Brown", "Black", "Blond", "Red", "White", "Steel blue", "Platinum", "Rose", "Moss", "Teal", "Violet", "Copper", "Midnight", "Ash", "Silver", "Scarlet", "Cobalt", "Straw", "Raven", "Orchid"]
const EYES: Array[Array] = [
	["2a2228", "1a1418", "0c080c"], ["5ab0ff", "3a80d0", "2458a0"], ["6ad070", "40a048", "246c2c"], ["f0b040", "c08020", "8a5810"], ["ff5050", "d02828", "901414"],
	["c080ff", "9050d8", "6030a0"], ["c0c8d0", "909aa4", "646e78"], ["ffe060", "e0b830", "a88410"], ["80fff0", "40d8c8", "1ca090"], ["ffffff", "e0e0e8", "b0b0bc"],
	["8a5a30", "6a4020", "482a14"], ["ff80c0", "d05090", "903060"], ["a0ff60", "70d030", "409018"]
]
const EYE_NAMES: Array[String] = ["Dark", "Blue", "Green", "Amber", "Red", "Violet", "Grey", "Gold", "Glowing cyan", "White", "Hazel", "Pink", "Lime"]
const CLOTHES: Array[Array] = [
	["b9ad92", "968a72", "6e6454", "7d7260"], ["b03a3a", "862a2c", "5a1a1e", "6e2226"], ["4e8a4a", "386a36", "264a24", "2e5a2c"],
	["3e5a92", "2c4472", "1e2e50", "26385e"], ["3a3440", "28242e", "18161e", "201c26"], ["7a4a9a", "5c3678", "3e2452", "4a2c62"],
	["e8e2d4", "c4bcaa", "948c7a", "aca492"], ["c08a3a", "966a2a", "6a4a1c", "7c5822"], ["3a8a8a", "2a6a6c", "1c4a4e", "225a5c"],
	["c86a8a", "9c4a6a", "6e2e48", "843a58"], ["8a5a3a", "6a4028", "462a1a", "583420"], ["5a6a3a", "44522a", "2e3a1c", "384622"],
	["d0a030", "a87c20", "785814", "8c6618"], ["5a8ac8", "4068a0", "2c4874", "345484"], ["a03a6a", "7c2a52", "561c38", "662044"],
	["6a6a74", "50505a", "38383e", "424248"], ["e07a30", "b45a20", "7e3e14", "924818"], ["8ac0a0", "68987e", "48705a", "548268"]
]
const CLOTHES_NAMES: Array[String] = ["Undyed", "Red", "Green", "Blue", "Black", "Purple", "White", "Ochre", "Teal", "Rose", "Leather", "Moss", "Saffron", "Sky", "Plum", "Ash grey", "Rust", "Sage"]
const TROUSERS: Array[Array] = [
	["4c4a5e", "383648", "272633"], ["6a5040", "4e3a2e", "34261e"], ["2a2a30", "1c1c22", "121216"], ["3a4a6a", "2a3650", "1c2438"],
	["8a8070", "6a6254", "4a443a"], ["5a3a3a", "422828", "2c1a1a"], ["3a5a44", "2a4432", "1c2e22"], ["c8c0b0", "a09888", "746c60"],
	["8a6a3a", "6a5028", "48361a"], ["5a5a8a", "44446a", "2e2e4a"], ["6a2a2a", "4e1e1e", "341414"], ["3a3a3a", "2a2a2a", "1c1c1c"]
]
const TROUSER_NAMES: Array[String] = ["Slate", "Brown", "Black", "Blue", "Linen", "Oxblood", "Forest", "White", "Tan", "Indigo", "Maroon", "Charcoal"]
## Feature lists: "sheet" is a file in assets/sprites/looks ("" for none).
const HAIR_STYLES: Array[Dictionary] = [
	{"name": "Tousled", "sheet": "hair_0"}, {"name": "Cropped", "sheet": "hair_1"}, {"name": "Long", "sheet": "hair_2"}, {"name": "Ponytail", "sheet": "hair_3"},
	{"name": "Mohawk", "sheet": "hair_4"}, {"name": "Topknot", "sheet": "hair_5"}, {"name": "Spiky", "sheet": "hair_6"}, {"name": "Bob", "sheet": "hair_7"},
	{"name": "Braids", "sheet": "hair_8"}, {"name": "Wild mane", "sheet": "hair_9"}, {"name": "Side sweep", "sheet": "hair_10"}, {"name": "Curls", "sheet": "hair_11"},
	{"name": "Curtains", "sheet": "hair_12"}, {"name": "Bald", "sheet": ""},
	{"name": "Buzz cut", "sheet": "hair_13"}, {"name": "Twin tails", "sheet": "hair_14"}, {"name": "Long braid", "sheet": "hair_15"}, {"name": "Cloud", "sheet": "hair_16"},
	{"name": "Undercut", "sheet": "hair_17"}, {"name": "Messy bun", "sheet": "hair_18"}, {"name": "Slicked back", "sheet": "hair_19"}, {"name": "Shaggy", "sheet": "hair_20"},
	# What only some races grow (see RACE_STYLES): a slime's goo in its own
	# skin colour, the rest in the chosen hair colour.
	{"name": "Goo crest", "sheet": "hair_22", "tint": "skin"}, {"name": "Bubbles", "sheet": "hair_23", "tint": "skin"},
	{"name": "Drip locks", "sheet": "hair_24", "tint": "skin"}, {"name": "Grave wisps", "sheet": "hair_25"}, {"name": "Ghost flame", "sheet": "hair_26"},
	{"name": "Frill", "sheet": "hair_27"}, {"name": "Spine crest", "sheet": "hair_28"}, {"name": "Moss cap", "sheet": "hair_29"},
	{"name": "Crystals", "sheet": "hair_30"}, {"name": "Ruff mane", "sheet": "hair_31"}, {"name": "Seaweed locks", "sheet": "hair_32"},
	{"name": "Fin crest", "sheet": "hair_33"}, {"name": "Flame hair", "sheet": "hair_34"}, {"name": "Petal locks", "sheet": "hair_35"},
	{"name": "Widow's peak", "sheet": "hair_36"}, {"name": "War braids", "sheet": "hair_37"}, {"name": "Scalp lock", "sheet": "hair_38"},
	{"name": "Crown spikes", "sheet": "hair_39"}, {"name": "Grass tuft", "sheet": "hair_40"},
]
const BEARDS: Array[Dictionary] = [
	{"name": "Clean shaven", "sheet": ""}, {"name": "Moustache", "sheet": "beard_1"}, {"name": "Goatee", "sheet": "beard_2"}, {"name": "Short beard", "sheet": "beard_3"},
	{"name": "Long beard", "sheet": "beard_4"}, {"name": "Forked beard", "sheet": "beard_5"},
	{"name": "Chin strap", "sheet": "beard_6"}, {"name": "Mutton chops", "sheet": "beard_7"}, {"name": "Braided beard", "sheet": "beard_8"},
	{"name": "Great beard", "sheet": "beard_9"}, {"name": "Twin braids", "sheet": "beard_10"}, {"name": "Chin tuft", "sheet": "beard_11"},
	{"name": "Cheek ruffs", "sheet": "beard_12"}, {"name": "Whiskers", "sheet": "beard_13"}, {"name": "Barbels", "sheet": "beard_14", "tint": "skin"},
	{"name": "Rot beard", "sheet": "beard_15"}, {"name": "Curled moustache", "sheet": "beard_16"},
]
const EARS: Array[Dictionary] = [
	{"name": "Round", "sheet": ""}, {"name": "Pointed", "sheet": "ears_1"}, {"name": "Long", "sheet": "ears_2"}, {"name": "Beast", "sheet": "ears_3", "tint": "hair"},
	{"name": "Fins", "sheet": "ears_4"},
]
const HORNS: Array[Dictionary] = [
	{"name": "None", "sheet": ""}, {"name": "Nubs", "sheet": "horns_1"}, {"name": "Ram", "sheet": "horns_2"}, {"name": "Devil", "sheet": "horns_3"},
	{"name": "Antlers", "sheet": "horns_4"}, {"name": "Crystal crown", "sheet": "horns_5"}, {"name": "Unicorn", "sheet": "horns_6"},
]
const TAILS: Array[Dictionary] = [
	{"name": "None", "sheet": ""}, {"name": "Devil", "sheet": "tail_1", "tint": "skin"}, {"name": "Brush", "sheet": "tail_2", "tint": "hair"}, {"name": "Lizard", "sheet": "tail_3", "tint": "skin"},
]
const WINGS: Array[Dictionary] = [
	{"name": "None", "sheet": ""}, {"name": "Fairy", "sheet": "wings_1", "color": Color(0.75, 0.95, 1.0)}, {"name": "Bat", "sheet": "wings_2", "tint": "skin"},
]
const MARKS: Array[Dictionary] = [
	{"name": "None", "sheet": ""}, {"name": "Scar", "sheet": "mark_1"}, {"name": "War paint", "sheet": "mark_2"}, {"name": "Freckles", "sheet": "mark_3"},
	{"name": "Blush", "sheet": "mark_4"}, {"name": "Brow gem", "sheet": "mark_5"}, {"name": "Tattoo", "sheet": "mark_6"}, {"name": "Tusks", "sheet": "mark_7"},
	{"name": "Fangs", "sheet": "mark_8"},
	{"name": "Woad", "sheet": "mark_9", "color": Color.WHITE}, {"name": "Star", "sheet": "mark_10", "color": Color.WHITE},
	{"name": "Gold paint", "sheet": "mark_11", "color": Color.WHITE}, {"name": "Third eye", "sheet": "mark_12", "color": Color.WHITE},
	{"name": "Warts", "sheet": "mark_13", "tint": "skin"}, {"name": "Stitches", "sheet": "mark_14"}, {"name": "Glowing cracks", "sheet": "mark_15"},
	{"name": "Runes", "sheet": "mark_16"}, {"name": "Stripes", "sheet": "mark_17", "tint": "skin"}, {"name": "Scales", "sheet": "mark_18", "tint": "skin"},
	{"name": "Pollen", "sheet": "mark_19"}, {"name": "Blood drop", "sheet": "mark_20"}, {"name": "Ember lines", "sheet": "mark_21"},
	{"name": "Glowing core", "sheet": "mark_22"}, {"name": "Tribal scars", "sheet": "mark_23", "tint": "skin"},
]
## Garments over the body, in the clothes colour (the plain tunic is the body's own).
const OUTFITS: Array[Dictionary] = [
	{"name": "Tunic", "sheet": ""}, {"name": "Robe", "sheet": "outfit_1"}, {"name": "Open vest", "sheet": "outfit_2"},
	{"name": "Long coat", "sheet": "outfit_3"}, {"name": "Jerkin", "sheet": "outfit_4"}, {"name": "Dress", "sheet": "outfit_5"},
	{"name": "Rags", "sheet": "outfit_6"},
]
## What each race may wear on its head and face, as indices into
## HAIR_STYLES, BEARDS and MARKS (the first is what it falls back to). A
## slime grows goo, a skull wisps, a lizard frills and spines, a stone head
## moss and crystals; elves, fairies, slimes and stoneborn grow no beard.
## "hair_colour": false hides the hair colour (a slime's goo is its skin).
const RACE_STYLES := {
	"human": {"hair_style": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21], "beard": [0, 1, 2, 3, 4, 5, 6, 7, 8],
		"mark": [0, 1, 2, 3, 4, 5, 6, 9, 10, 11]},
	"elf": {"hair_style": [2, 16, 3, 10, 5, 7, 12, 15, 17, 19, 20, 1], "beard": [0], "mark": [0, 1, 3, 5, 9, 10, 11, 12]},
	"dwarf": {"hair_style": [8, 14, 1, 13, 4, 5, 18, 21, 0], "beard": [4, 9, 10, 3, 5, 8, 1, 7, 0], "mark": [0, 1, 2, 6, 9, 11]},
	"orc": {"hair_style": [4, 37, 38, 13, 18, 5, 14, 9], "beard": [0, 11, 2], "mark": [0, 23, 1, 2, 6, 9]},
	"goblin": {"hair_style": [13, 38, 4, 6, 14, 21], "beard": [0, 11], "mark": [0, 13, 1, 2, 6]},
	"slime": {"hair_style": [13, 22, 23, 24], "beard": [0], "mark": [0, 22, 4], "hair_colour": false},
	"undead": {"hair_style": [13, 25, 26, 2, 12, 21], "beard": [0, 15], "mark": [0, 14, 1, 12, 2]},
	"demonkin": {"hair_style": [1, 34, 6, 18, 2, 20, 4, 13], "beard": [0, 2, 1], "mark": [0, 21, 1, 2, 6, 12]},
	"beastkin": {"hair_style": [9, 31, 21, 0, 15, 3, 6, 11], "beard": [0, 12, 13], "mark": [0, 17, 1, 2, 9]},
	"lizardfolk": {"hair_style": [27, 28, 39, 13], "beard": [0, 14], "mark": [0, 18, 1, 2, 11]},
	"fairy": {"hair_style": [35, 5, 15, 17, 7, 19, 11, 2], "beard": [0], "mark": [0, 19, 3, 4, 10, 5]},
	"stoneborn": {"hair_style": [29, 30, 40, 13], "beard": [0], "mark": [0, 15, 16, 11]},
	"vampire": {"hair_style": [12, 36, 20, 2, 10, 16, 3], "beard": [0, 16, 2], "mark": [0, 20, 5, 12, 1]},
	"merfolk": {"hair_style": [32, 2, 33, 16, 9, 21, 12], "beard": [0, 14], "mark": [0, 18, 3, 10, 11]},
}
## Given by the race and not chosen: its ears, horns, tail, wings, height and build.
const RACE_FIXED: Array[String] = ["ears", "horns", "tail", "wings", "height", "build"]
## Things worn: "dyed" ones take the chosen dye colour, the rest keep their own.
const HATS: Array[Dictionary] = [
	{"name": "None", "sheet": ""}, {"name": "Hood", "sheet": "hat_1", "dyed": true}, {"name": "Bandana", "sheet": "hat_2", "dyed": true},
	{"name": "Straw hat", "sheet": "hat_3"}, {"name": "Wizard hat", "sheet": "hat_4", "dyed": true}, {"name": "Flower crown", "sheet": "hat_5"},
	{"name": "Circlet", "sheet": "hat_6"}, {"name": "Feathered cap", "sheet": "hat_7", "dyed": true}, {"name": "Headband", "sheet": "hat_8", "dyed": true},
	{"name": "Woolly hat", "sheet": "hat_9", "dyed": true}, {"name": "Tricorn", "sheet": "hat_10", "dyed": true},
]
const ACCESSORIES: Array[Dictionary] = [
	{"name": "None", "sheet": ""}, {"name": "Spectacles", "sheet": "acc_1"}, {"name": "Eyepatch", "sheet": "acc_2"}, {"name": "Monocle", "sheet": "acc_3"},
	{"name": "Earrings", "sheet": "acc_4"}, {"name": "Nose ring", "sheet": "acc_5"}, {"name": "Face cloth", "sheet": "acc_6", "dyed": true},
]
const NECKWEAR: Array[Dictionary] = [
	{"name": "None", "sheet": ""}, {"name": "Scarf", "sheet": "neck_1", "dyed": true}, {"name": "Fur collar", "sheet": "neck_2"}, {"name": "Shawl", "sheet": "neck_3", "dyed": true},
	{"name": "Pendant", "sheet": "neck_4"}, {"name": "Bandolier", "sheet": "neck_5"},
]
const CAPES: Array[Dictionary] = [
	{"name": "None", "sheet": ""}, {"name": "Short cape", "sheet": "cape_1", "dyed": true}, {"name": "Long cloak", "sheet": "cape_2", "dyed": true},
	{"name": "Tattered cloak", "sheet": "cape_3", "dyed": true}, {"name": "Feather mantle", "sheet": "cape_4"},
]
## The dye for hats, scarves and capes.
const DYES: Array[Array] = [
	["a83030", "7c2020", "541414"], ["2e5a9a", "20427a", "142c54"], ["3e7a3a", "2c5a2a", "1c3c1c"], ["2a2830", "1c1a20", "121014"], ["e8e2d4", "c4bcaa", "948c7a"],
	["7a4a9a", "5c3678", "3e2452"], ["c8962e", "9c7020", "6c4c14"], ["3a8a8a", "2a6a6c", "1c4a4e"], ["c86a8a", "9c4a6a", "6e2e48"], ["8a5a3a", "6a4028", "462a1a"],
	["d06a2a", "a44e1c", "723410"], ["6a7a8a", "4e5c6a", "36404a"],
]
const DYE_NAMES: Array[String] = ["Crimson", "Royal blue", "Forest", "Black", "Bone white", "Purple", "Gold", "Teal", "Rose", "Leather", "Amber", "Slate"]
const HEIGHTS: Array[Dictionary] = [
	{"name": "Small", "scale": 0.88}, {"name": "Short", "scale": 0.94}, {"name": "Average", "scale": 1.0}, {"name": "Tall", "scale": 1.06}, {"name": "Towering", "scale": 1.12},
]
const BUILDS: Array[Dictionary] = [{"name": "Slight", "scale": 0.92}, {"name": "Average", "scale": 1.0}, {"name": "Broad", "scale": 1.09}]
## Who the character is. "look" is the starting appearance; "mods" are the
## race's gifts, kept for life.
const RACES := {
	"human": {"name": "Human", "text": "Stubborn and quick to learn. No gift is theirs alone, so they take a little of each.",
		"look": {"skin": 0}, "mods": {"max_health": {"percent": 0.08}, "physical_damage": {"percent": 0.06}, "xp_gain": {"flat": 0.15}, "magic_find": {"flat": 0.08}}},
	"elf": {"name": "Elf", "text": "Long-lived and sharp-eyed, at home with bow and spell.",
		"look": {"skin": 1, "ears": 1, "height": 3, "build": 0, "hair_style": 2, "hair": 6, "eyes": 2}, "mods": {"magic_power": {"percent": 0.18}, "critical_chance": {"flat": 0.08}, "max_mana": {"percent": 0.2}, "max_health": {"percent": -0.15}, "armor": {"percent": -0.1}}},
	"dwarf": {"name": "Dwarf", "text": "Short, broad and hard as the rock they mine.",
		"look": {"skin": 2, "height": 0, "build": 2, "beard": 4, "hair_style": 8, "hair": 3}, "mods": {"armor": {"percent": 0.25}, "max_health": {"percent": 0.2}, "mining_efficiency": {"percent": 0.25}, "move_speed": {"percent": -0.12}, "magic_power": {"percent": -0.1}}},
	"orc": {"name": "Orc", "text": "Big, loud and happiest in a fight.",
		"look": {"skin": 7, "height": 4, "build": 2, "hair_style": 4, "hair": 1, "ears": 1}, "mods": {"physical_damage": {"percent": 0.2}, "max_health": {"percent": 0.25}, "attack_speed": {"percent": -0.1}, "magic_power": {"percent": -0.2}}},
	"goblin": {"name": "Goblin", "text": "Small, quick and never without a coin that used to be someone else's.",
		"look": {"skin": 6, "height": 0, "build": 0, "ears": 2, "hair_style": 13, "eyes": 7}, "mods": {"move_speed": {"percent": 0.14}, "gold_find": {"flat": 0.35}, "dodge_efficiency": {"flat": 0.18}, "max_health": {"percent": -0.15}, "physical_damage": {"percent": -0.1}}},
	"slime": {"name": "Slime", "text": "A person-shaped puddle that learned to walk. Poison is a drink to it, and it mends itself.",
		"look": {"skin": 8, "hair_style": 13, "eyes": 8, "height": 1}, "alpha": 0.82,
		"mods": {"poison_resist": {"flat": 0.9}, "health_regen": {"flat": 3.0}, "max_health": {"percent": 0.15}, "armor": {"percent": -0.25}, "fire_resist": {"flat": -0.25}}},
	"undead": {"name": "Undead", "text": "Died once already and did not care for it. Shadow holds no fear for the dead.",
		"look": {"skin": 9, "hair_style": 13, "eyes": 8, "build": 0}, "mods": {"shadow_resist": {"flat": 0.5}, "life_steal": {"flat": 0.05}, "poison_resist": {"flat": 0.6}, "holy_resist": {"flat": -0.4}, "health_regen": {"flat": -0.5}}},
	"demonkin": {"name": "Demonkin", "text": "Horned children of the ember fields. Fire is in their blood.",
		"look": {"skin": 10, "horns": 3, "tail": 1, "hair": 1, "hair_style": 1, "eyes": 3}, "mods": {"fire_damage": {"flat": 5.0}, "fire_resist": {"flat": 0.6}, "physical_damage": {"percent": 0.1}, "frost_resist": {"flat": -0.3}, "holy_resist": {"flat": -0.2}}},
	"beastkin": {"name": "Beastkin", "text": "Ears that hear a twig snap a field away, and legs to match.",
		"look": {"skin": 17, "ears": 3, "tail": 2, "hair_style": 9, "hair": 11, "eyes": 3}, "mods": {"attack_speed": {"percent": 0.12}, "move_speed": {"percent": 0.15}, "critical_chance": {"flat": 0.05}, "armor": {"percent": -0.12}, "max_mana": {"percent": -0.1}}},
	"lizardfolk": {"name": "Lizardfolk", "text": "Cold-blooded, thick-scaled and patient.",
		"look": {"skin": 12, "tail": 3, "hair_style": 13, "eyes": 7, "horns": 1}, "mods": {"armor": {"percent": 0.15}, "poison_resist": {"flat": 0.4}, "health_regen": {"flat": 1.5}, "frost_resist": {"flat": -0.3}}},
	"fairy": {"name": "Fairy", "text": "Tiny, bright and far more dangerous than it looks.",
		"look": {"skin": 1, "wings": 1, "height": 0, "build": 0, "ears": 1, "hair_style": 5, "hair": 7, "eyes": 5}, "mods": {"max_mana": {"percent": 0.3}, "magic_power": {"percent": 0.2}, "dodge_efficiency": {"flat": 0.25}, "max_health": {"percent": -0.25}}},
	"stoneborn": {"name": "Stoneborn", "text": "Carved from the mountain and woken by accident. Slow, and very hard to break.",
		"look": {"skin": 14, "horns": 5, "hair_style": 13, "height": 3, "build": 2, "eyes": 8}, "mods": {"armor": {"percent": 0.3}, "damage_taken": {"percent": -0.12}, "max_health": {"percent": 0.2}, "move_speed": {"percent": -0.2}, "dodge_efficiency": {"flat": -0.2}}},
	"vampire": {"name": "Vampire", "text": "Pale, polite and always a little hungry.",
		"look": {"skin": 16, "hair": 1, "hair_style": 36, "eyes": 4, "ears": 1}, "mods": {"life_steal": {"flat": 0.08}, "shadow_damage": {"flat": 5.0}, "critical_damage": {"flat": 0.15}, "holy_resist": {"flat": -0.3}}},
	"merfolk": {"name": "Merfolk", "text": "Born of the deep water, walking the land out of curiosity.",
		"look": {"skin": 13, "ears": 4, "hair": 9, "hair_style": 2, "eyes": 8}, "mods": {"frost_resist": {"flat": 0.35}, "max_mana": {"percent": 0.15}, "health_regen": {"flat": 1.5}, "move_speed": {"percent": -0.08}}},
}
## Skin tones people really have, the only ones a human may choose from:
## Fair, Pale, Tan, Brown, Dark, Bronze, Rosy, Umber.
const REAL_SKIN: Array[int] = [0, 1, 2, 3, 4, 18, 19, 20]
## Each race's ten designs are drawn from these: what its people are born
## with (skin, eyes, ears, horns, tail, wings, height, build) and how they
## tend to wear their hair. Only the hair, beard, face, clothes and a few
## things worn are then the player's to change.
const DESIGN_POOLS := {
	"human": {"skin": [0, 1, 2, 3, 4, 18, 19, 20], "eyes": [0, 1, 2, 6, 10], "height": [2, 1, 3], "build": [1, 0, 2], "hair": [0, 1, 2, 3, 13, 11], "hair_style": [0, 1, 2, 3, 7, 11]},
	"elf": {"skin": [1, 0, 16, 19, 5], "eyes": [2, 1, 6, 9], "ears": [1, 2], "height": [3, 2], "build": [0, 1], "hair": [6, 2, 14, 1, 4], "hair_style": [2, 16, 3, 10]},
	"dwarf": {"skin": [2, 0, 3, 18, 19], "eyes": [0, 1, 3, 10], "height": [0], "build": [2, 1], "hair": [3, 11, 0, 1, 13], "hair_style": [8, 14, 1, 13]},
	"orc": {"skin": [7, 6, 3, 14], "eyes": [3, 4, 0, 7], "ears": [1, 2], "height": [4, 3], "build": [2], "hair": [1, 0, 13, 18], "hair_style": [4, 37, 38, 18]},
	"goblin": {"skin": [6, 7, 12, 3], "eyes": [7, 3, 4, 11], "ears": [2, 1], "height": [0], "build": [0], "hair": [1, 0, 13], "hair_style": [38, 13, 4, 6]},
	"slime": {"skin": [8, 12, 13, 15, 10], "eyes": [8, 9, 4, 5], "height": [1, 2], "build": [1, 0], "hair_style": [22, 23, 24, 13]},
	"undead": {"skin": [9, 5, 14, 16], "eyes": [8, 4, 9, 6], "height": [2, 3], "build": [0, 1], "hair": [4, 13, 9, 14], "hair_style": [25, 26, 13, 2]},
	"demonkin": {"skin": [10, 11, 15, 4], "eyes": [3, 4, 7, 9], "horns": [3, 2, 4], "tail": [1], "height": [2, 3], "build": [1, 2], "hair": [1, 15, 12, 4], "hair_style": [34, 1, 6, 18]},
	"beastkin": {"skin": [17, 2, 3, 0, 18], "eyes": [3, 7, 2, 10], "ears": [3], "tail": [2], "height": [2, 1, 3], "build": [0, 1], "hair": [11, 3, 0, 4, 2], "hair_style": [9, 31, 21, 0]},
	"lizardfolk": {"skin": [12, 6, 7, 13, 17], "eyes": [7, 3, 11, 4], "horns": [1, 0], "tail": [3], "height": [2, 3], "build": [1, 2], "hair": [15, 11, 2, 9, 10], "hair_style": [27, 28, 39, 13]},
	"fairy": {"skin": [1, 0, 19, 16, 15], "eyes": [5, 1, 9, 11], "ears": [1], "wings": [1], "height": [0], "build": [0], "hair": [7, 2, 9, 19, 6], "hair_style": [35, 5, 15, 17]},
	"stoneborn": {"skin": [14, 5, 9, 17], "eyes": [8, 3, 7, 9], "horns": [5, 4, 1], "height": [3, 4], "build": [2], "hair": [8, 9, 5, 10, 14], "hair_style": [29, 30, 40, 13]},
	"vampire": {"skin": [16, 5, 1, 0], "eyes": [4, 5, 7, 6], "ears": [1], "height": [2, 3], "build": [0, 1], "hair": [1, 4, 12, 15, 18], "hair_style": [36, 12, 20, 2]},
	"merfolk": {"skin": [13, 12, 8, 15], "eyes": [8, 1, 9, 2], "ears": [4], "height": [2, 3], "build": [0, 1], "hair": [9, 5, 16, 14, 7], "hair_style": [32, 2, 33, 16]},
}
const DESIGNS_PER_RACE := 10
## What a design fixes (a choice no longer once it is picked).
const DESIGN_KEYS: Array[String] = ["skin", "eyes", "ears", "horns", "tail", "wings", "height", "build"]

static var _designs := {}


## A race's ten designs: each a different mix from its pools, named by its
## skin and eyes ("Moonlit, red eyes").
static func designs(race: String) -> Array:
	if _designs.has(race):
		return _designs[race]
	var pools: Dictionary = DESIGN_POOLS.get(race, DESIGN_POOLS["human"])
	var born: Dictionary = RACES.get(race, RACES["human"])["look"]
	var out: Array = []
	var seen := {}
	var steps := {"skin": 1, "eyes": 3, "ears": 1, "horns": 2, "tail": 1, "wings": 1, "height": 1, "build": 2, "hair": 3, "hair_style": 1}
	var d := 0
	while out.size() < DESIGNS_PER_RACE and d < 200:
		var design := {}
		for key: String in steps:
			var pool: Array = pools.get(key, [born.get(key, DEFAULT.get(key, 0))])
			@warning_ignore("integer_division")
			design[key] = pool[(d * int(steps[key]) + d / pool.size()) % pool.size()]
		var sig := var_to_str(design)
		d += 1
		if seen.has(sig):
			continue
		seen[sig] = true
		design["name"] = "%s, %s eyes" % [SKIN_NAMES[int(design["skin"])], EYE_NAMES[int(design["eyes"])].to_lower()]
		out.append(design)
	_designs[race] = out
	return out


## Rows of choices, in the order the creator shows them:
## [key, title, list, kind] where kind is "colour" (swatches) or "shape" (named buttons).
const OPTIONS: Array[Array] = [
	["skin", "Skin", "SKIN_TONES", "colour"], ["height", "Height", "HEIGHTS", "shape"], ["build", "Build", "BUILDS", "shape"],
	["hair_style", "Hair", "HAIR_STYLES", "shape"], ["hair", "Hair colour", "HAIR", "colour"], ["beard", "Beard", "BEARDS", "shape"],
	["eyes", "Eyes", "EYES", "colour"], ["mark", "Face", "MARKS", "shape"], ["ears", "Ears", "EARS", "shape"], ["horns", "Horns", "HORNS", "shape"],
	["tail", "Tail", "TAILS", "shape"], ["wings", "Wings", "WINGS", "shape"],
	["outfit", "Outfit", "OUTFITS", "shape"], ["clothes", "Clothes", "CLOTHES", "colour"], ["trousers", "Trousers", "TROUSERS", "colour"],
	["hat", "Hat", "HATS", "shape"], ["accessory", "Accessory", "ACCESSORIES", "shape"], ["neck", "Neck", "NECKWEAR", "shape"],
	["cape", "Cape", "CAPES", "shape"], ["dye", "Dye", "DYES", "colour"],
]
## Looks unlocked by achievements and the grind's milestones. Each fixes the colours ("skin", "hair",
## "clothes", "trousers" as option indices) and may add a hood.
const LOOKS := {
	"wanderer": {"name": "Wanderer", "text": "Your own colours."},
	"reaper": {"name": "Reaper", "text": "A pale face under a black cowl. From the achievement Death's Hand.",
		"skin": 5, "hair": 1, "clothes": 4, "trousers": 2, "hood": Color(0.12, 0.1, 0.14)},
	"ashen": {"name": "Ashen", "text": "Grey as the burned fields. From the achievement The Butcher.",
		"skin": 5, "hair": 4, "clothes": 4, "trousers": 4, "hood": Color(0.42, 0.4, 0.42)},
	"verdant": {"name": "Verdant", "text": "Dressed for the deep woods. From the achievement Wayfarer.",
		"hair": 3, "clothes": 2, "trousers": 1},
	"dawn_knight": {"name": "Knight of Dawn", "text": "White and gold. From the achievement Dawnbringer.",
		"hair": 2, "clothes": 6, "trousers": 4},
	# Rewards for the grind's milestones (MilestoneRewards): no skin of
	# their own, so the race shows through.
	"ironbound": {"name": "Ironbound", "text": "Ash and charcoal under a steel hood. A reward for reaching level 350.",
		"hair": 13, "clothes": 15, "trousers": 11, "hood": Color(0.36, 0.38, 0.43)},
	"grave_warden": {"name": "Grave Warden", "text": "Plum and black under a dusk-violet hood. A reward for reaching level 550.",
		"hair": 1, "clothes": 14, "trousers": 2, "hood": Color(0.24, 0.16, 0.3)},
	"heartforged": {"name": "Heartforged", "text": "Crimson and maroon under a deep red hood. A reward for reaching level 600.",
		"hair": 15, "clothes": 1, "trousers": 10, "hood": Color(0.42, 0.08, 0.1)},
}
const DEFAULT := {"race": "human", "skin": 0, "hair": 0, "hair_style": 0, "beard": 0, "eyes": 0, "ears": 0, "horns": 0, "tail": 0, "wings": 0, "mark": 0,
	"height": 2, "build": 1, "clothes": 0, "trousers": 0, "look": "wanderer", "hat": 0, "accessory": 0, "neck": 0, "cape": 0, "dye": 0, "outfit": 0}
## Slots for feature layers, back to front: [slot, appearance key, list, drawn behind the body].
const FEATURES: Array[Array] = [
	["tail", "tail", "TAILS", true], ["wings", "wings", "WINGS", true], ["cape", "cape", "CAPES", true], ["ears", "ears", "EARS", false], ["eyes", "eyes", "", false],
	["outfit", "outfit", "OUTFITS", false],
	["mark", "mark", "MARKS", false], ["neck", "neck", "NECKWEAR", false], ["face", "accessory", "ACCESSORIES", false], ["beard", "beard", "BEARDS", false],
	["hair", "hair_style", "HAIR_STYLES", false], ["horns", "horns", "HORNS", false], ["hat", "hat", "HATS", false],
]
## Every look layer in drawing order, back to front: [slot, behind body].
const LAYER_ORDER: Array[Array] = [["tail", true], ["wings", true], ["cape", true], ["ears", false], ["outfit", false], ["eyes", false], ["mark", false],
	["neck", false], ["face", false], ["beard", false], ["hair", false], ["horns", false], ["hat", false]]

const SHADER := """
shader_type canvas_item;
uniform vec3 source[17];
uniform vec3 target[17];
// Below this line (in the sprite's own pixels) the body is under water.
uniform float water_line = 9999.0;
varying float local_y;
// The sprite's modulate on its own: in fragment() COLOR already holds the
// texture's colour too, and multiplying by that again would darken every
// recoloured pixel (each colour squared).
varying vec4 modulate;
void vertex() {
	local_y = VERTEX.y;
	modulate = COLOR;
}
void fragment() {
	if (local_y > water_line) {
		discard;
	}
	vec4 pixel = texture(TEXTURE, UV);
	vec3 result = pixel.rgb;
	for (int i = 0; i < 17; i++) {
		if (distance(pixel.rgb, source[i]) < 0.02) {
			result = target[i];
		}
	}
	COLOR = vec4(result, pixel.a) * modulate;
	COLOR.rgb = mix(COLOR.rgb, vec3(0.75, 0.88, 0.95), step(water_line - 1.5, local_y) * 0.55);
}
"""

static var _shader: Shader


static func _color(hex: String) -> Vector3:
	var c := Color(hex)
	return Vector3(c.r, c.g, c.b)


## The list behind an option row, by its constant's name.
static func list(list_name: String) -> Array:
	match list_name:
		"SKIN_TONES": return SKIN_TONES
		"HAIR": return HAIR
		"EYES": return EYES
		"CLOTHES": return CLOTHES
		"TROUSERS": return TROUSERS
		"HATS": return HATS
		"ACCESSORIES": return ACCESSORIES
		"NECKWEAR": return NECKWEAR
		"CAPES": return CAPES
		"DYES": return DYES
		"HAIR_STYLES": return HAIR_STYLES
		"BEARDS": return BEARDS
		"EARS": return EARS
		"HORNS": return HORNS
		"TAILS": return TAILS
		"WINGS": return WINGS
		"MARKS": return MARKS
		"HEIGHTS": return HEIGHTS
		"BUILDS": return BUILDS
		"OUTFITS": return OUTFITS
	return []


## The name of one choice, for labels.
static func option_name(list_name: String, index: int) -> String:
	match list_name:
		"SKIN_TONES": return SKIN_NAMES[index]
		"HAIR": return HAIR_NAMES[index]
		"EYES": return EYE_NAMES[index]
		"CLOTHES": return CLOTHES_NAMES[index]
		"TROUSERS": return TROUSER_NAMES[index]
		"DYES": return DYE_NAMES[index]
	return str(list(list_name)[index]["name"])


## How many separate choices the creator offers, races included.
## How many choices the creator offers: the races, their designs, and the
## rows a player may still change (hair, beard, face, clothes, a few things
## worn, and a human's real skin tones).
static func option_count() -> int:
	var total := RACES.size() * (1 + DESIGNS_PER_RACE) + REAL_SKIN.size()
	for race: String in RACE_STYLES:
		for key: String in ["hair_style", "beard", "mark"]:
			total += styles(race, key).size()
	for key: String in ["hair", "outfit", "clothes", "trousers"]:
		for row in OPTIONS:
			if row[0] == key:
				total += list(row[2]).size()
	return total + 7 + 4 + 4


## The choices actually worn, after a look's overrides, each kept in range.
static func resolved(appearance: Dictionary) -> Dictionary:
	var result := DEFAULT.duplicate()
	result.merge(appearance, true)
	var look: Dictionary = LOOKS.get(result["look"], LOOKS["wanderer"])
	for key: String in ["skin", "hair", "clothes", "trousers"]:
		if look.has(key):
			result[key] = look[key]
	if not RACES.has(result["race"]):
		result["race"] = "human"
	if appearance.has("design"):
		# A chosen design fixes what the race is born with; a human's skin
		# is theirs to pick, from real skin tones only.
		var all := designs(result["race"])
		var design: Dictionary = all[clampi(int(appearance["design"]), 0, all.size() - 1)]
		var own_skin := int(result["skin"])
		for key: String in DESIGN_KEYS:
			result[key] = design.get(key, DEFAULT.get(key, 0))
		if result["race"] == "human" and appearance.has("skin") and own_skin in REAL_SKIN:
			result["skin"] = own_skin
	else:
		# Older characters: what the race is born with is not a choice.
		var born: Dictionary = RACES[result["race"]]["look"]
		for key: String in RACE_FIXED:
			result[key] = born.get(key, DEFAULT[key])
	# An evolution's look is laid over everything, the design included:
	# the path changes what the race was born with.
	var evolved: Variant = appearance.get("evolved", {})
	if evolved is Dictionary:
		for key: String in evolved:
			if result.has(key):
				result[key] = evolved[key]
	for row in OPTIONS:
		result[row[0]] = clampi(int(result[row[0]]), 0, list(row[2]).size() - 1)
	# Only what the race can grow: anything else falls back to its first.
	for key: String in ["hair_style", "beard", "mark"]:
		var allowed := styles(result["race"], key)
		if not int(result[key]) in allowed:
			result[key] = allowed[0]
	return result


## The choices a race has for "hair_style", "beard" or "mark".
static func styles(race: String, key: String) -> Array:
	return RACE_STYLES.get(race, RACE_STYLES["human"]).get(key, [0])


## Whether the race's hair colour is a choice (a slime's goo is not).
static func has_hair_colour(race: String) -> bool:
	return bool(RACE_STYLES.get(race, RACE_STYLES["human"]).get("hair_colour", true))


## A fresh character of a race: the race's own look over the defaults.
static func for_race(race: String, design: int = 0) -> Dictionary:
	var result := DEFAULT.duplicate()
	result["race"] = race
	result.merge(RACES[race]["look"], true)
	var chosen: Dictionary = designs(race)[clampi(design, 0, DESIGNS_PER_RACE - 1)]
	result["design"] = design
	for key: String in ["hair", "hair_style"]:
		if chosen.has(key):
			result[key] = chosen[key]
	for key: String in DESIGN_KEYS:
		result[key] = chosen[key]
	return result


## A character rolled from nothing.
static func random() -> Dictionary:
	var races: Array = RACES.keys()
	var result := for_race(races[randi() % races.size()], randi() % DESIGNS_PER_RACE)
	for key: String in ["hair", "clothes", "trousers", "eyes"]:
		for row in OPTIONS:
			if row[0] == key:
				result[key] = randi() % list(row[2]).size()
	var race: String = result["race"]
	if randf() < 0.7:
		result["hair_style"] = styles(race, "hair_style").pick_random()
	if randf() < 0.25:
		result["beard"] = styles(race, "beard").pick_random()
	if randf() < 0.3:
		result["mark"] = styles(race, "mark").pick_random()
	result["height"] = clampi(int(result["height"]) + randi_range(-1, 1), 0, HEIGHTS.size() - 1)
	# Now and then something worn: a hat, a scarf, a cloak, spectacles.
	for entry: Array in [["hat", HATS, 0.3], ["neck", NECKWEAR, 0.25], ["cape", CAPES, 0.2], ["accessory", ACCESSORIES, 0.12]]:
		if randf() < entry[2]:
			result[entry[0]] = randi_range(1, (entry[1] as Array).size() - 1)
	result["dye"] = randi() % DYES.size()
	return result


## Indices of every hair style that has hair.
static func hair_styles_with_hair() -> Array[int]:
	var result: Array[int] = []
	for index in HAIR_STYLES.size():
		if HAIR_STYLES[index]["sheet"] != "":
			result.append(index)
	return result


## Kept for old callers: height and build are drawn into the body's own
## sheets now (see BodyFit), so nothing is stretched.
static func body_scale(_appearance: Dictionary) -> Vector2:
	return Vector2.ONE


## How solid the body is drawn (slimes are see-through).
static func alpha(appearance: Dictionary) -> float:
	return float(RACES[resolved(appearance)["race"]].get("alpha", 1.0))


## The race's stat modifiers.
static func race_mods(appearance: Dictionary) -> Dictionary:
	return RACES[resolved(appearance)["race"]]["mods"]


## The feature layers to draw: slot -> {"sheet", "tint"}; a slot with
## nothing to show is left out.
static func layers(appearance: Dictionary) -> Dictionary:
	var worn := resolved(appearance)
	var result := {}
	for feature in FEATURES:
		var slot: String = feature[0]
		if slot == "eyes":
			if worn["eyes"] > 0:
				result[slot] = {"sheet": "eyes", "tint": Color(EYES[worn["eyes"]][0]), "ramp": EYES[worn["eyes"]]}
			continue
		var choice: Dictionary = list(feature[2])[worn[feature[1]]]
		if choice["sheet"] == "":
			continue
		var tint := Color.WHITE
		var ramp: Array = []
		if choice.get("dyed", false):
			ramp = DYES[worn["dye"]]
		elif slot == "outfit":
			ramp = CLOTHES[worn["clothes"]]
		elif choice.get("tint", "") == "skin":
			ramp = SKIN_TONES[worn["skin"]]
		elif slot in ["hair", "beard"] or choice.get("tint", "") == "hair":
			ramp = HAIR[worn["hair"]]
		elif slot == "ears":
			ramp = SKIN_TONES[worn["skin"]]
		elif choice.has("color"):
			tint = choice["color"]
		if not ramp.is_empty():
			tint = Color(ramp[0])
		result[slot] = {"sheet": choice["sheet"], "tint": tint, "ramp": ramp.slice(0, 3)}
	# The wings of flight, won in the Trial of Panic, over any the race has.
	if appearance.get("flight_wings", false):
		result["wings"] = {"sheet": "wings_3", "tint": Color.WHITE}
	# Each race's own shape (tusks, snouts, hooves, gills...) is drawn into
	# its body sheet (BodyFit.body_path), not laid over it.
	return result


## Colours a look layer: with a ramp, its greys take that colour's own
## three tones exactly; otherwise it is simply tinted.
static func apply_tint(material: ShaderMaterial, feature: Dictionary) -> void:
	material.set_shader_parameter("tint", feature["tint"])
	var ramp: Array = feature.get("ramp", [])
	if ramp.size() >= 3:
		material.set_shader_parameter("tint_mid", Color(ramp[1]))
		material.set_shader_parameter("tint_dark", Color(ramp[2]))
		material.set_shader_parameter("use_ramp", 1.0)
	else:
		material.set_shader_parameter("use_ramp", 0.0)


static func make_material(appearance: Dictionary) -> ShaderMaterial:
	if _shader == null:
		_shader = Shader.new()
		_shader.code = SHADER
	var material := ShaderMaterial.new()
	material.shader = _shader
	update_material(material, appearance)
	return material


## What each of the body sheet's SOURCE colours becomes for this look: the
## skin, hair, clothes and trouser tones, then the outlines, each a darker
## shade of the tone it edges (so no outline is ever black).
static func swap_targets(appearance: Dictionary) -> Array[Color]:
	var worn := resolved(appearance)
	var out: Array[Color] = []
	for list: Array in [SKIN_TONES[worn["skin"]], HAIR[worn["hair"]], CLOTHES[worn["clothes"]], TROUSERS[worn["trousers"]]]:
		for hex: String in list:
			out.append(Color(hex))
	var darkest: Array[String] = [SKIN_TONES[worn["skin"]][2], CLOTHES[worn["clothes"]][2], TROUSERS[worn["trousers"]][2]]
	for index in darkest.size():
		out.append(Color(darkest[index]).darkened(OUTLINE_DARKEN[index]))
	return out


static func update_material(material: ShaderMaterial, appearance: Dictionary) -> void:
	var sources := PackedVector3Array()
	for hex in SOURCE:
		sources.append(_color(hex))
	var targets := PackedVector3Array()
	for colour in swap_targets(appearance):
		targets.append(Vector3(colour.r, colour.g, colour.b))
	material.set_shader_parameter("source", sources)
	material.set_shader_parameter("target", targets)


## The hood colour of a look, or transparent if it has none.
static func hood(appearance: Dictionary) -> Color:
	var look: Dictionary = LOOKS.get(resolved(appearance)["look"], {})
	return look.get("hood", Color.TRANSPARENT)
