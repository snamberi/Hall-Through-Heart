class_name RecipeDB
extends RefCounted
## Every crafting recipe. Most are generated from the metal tiers, so adding
## a tier or a craftable base adds its recipes automatically.
##
## A recipe: {"id", "name", "profession", "level", "inputs": {item: count},
##   "xp", and either "item"/"count" or "equipment"/"item_level"}. A
##   "milestone" level keeps it hidden until the player reaches that level
##   (MilestoneRewards).
##   "also": {skill: level} asks a second skill too (joint crafting: a
##   Smith's piece finished by an Enchanter). "workshop"/"workshop_level"
##   asks a settler's house upgraded that far (see Workshops).

## Equipment a smith can forge: base id -> [ingots, wood].
const FORGEABLE := {
	"sword": [3, 0], "katana": [3, 0], "dagger": [2, 0], "axe": [3, 1], "greatsword": [5, 0],
	"spear": [2, 2], "halberd": [4, 2], "bow": [1, 3], "staff": [1, 3],
	"shield": [3, 1], "helmet": [2, 0], "chestplate": [5, 0], "greaves": [4, 0], "boots": [2, 0],
}
## Wood used alongside each tier's metal.
const TIER_WOOD := {1: "oak_wood", 10: "oak_wood", 20: "pine_wood", 30: "pine_wood", 40: "ancient_wood",
	50: "ancient_wood", 65: "ancient_wood", 80: "spiritwood", 100: "spiritwood"}
## Ore smelted into each ingot.
const ORES := {"copper_ingot": "copper_ore", "iron_ingot": "iron_ore", "silver_ingot": "silver_ore",
	"gold_ingot": "gold_ore", "mithril_ingot": "mithril_ore", "obsidian_ingot": "obsidian_ore",
	"adamantite_ingot": "adamantite_ore", "void_ingot": "void_crystal", "heartstone_ingot": "heartstone"}
## Tools above the worn starting set: [id prefix, smithing level, ingot, wood].
const TOOL_TIERS: Array[Array] = [
	["bronze", 5, "bronze_ingot", "oak_wood"], ["iron", 10, "iron_ingot", "oak_wood"],
	["mithril", 40, "mithril_ingot", "ancient_wood"], ["adamantite", 65, "adamantite_ingot", "ancient_wood"],
]
## Recipes that can be made with bare hands, away from a crafting table.
const NO_TABLE: Array[String] = ["crafting_table", "bandage", "torch", "wooden_club", "wooden_buckler", "bindle", "rope_belt", "bedroll"]
const HAND_WRITTEN: Array[Dictionary] = [
	{"id": "crafting_table", "profession": "building", "level": 1, "inputs": {"oak_wood": 6, "stone": 4}, "item": "crafting_table", "count": 1, "xp": 20.0},
	{"id": "bedroll", "profession": "building", "level": 1, "inputs": {"wool": 3, "leather": 1}, "item": "bedroll", "count": 1, "xp": 8.0},
	{"id": "bandage", "profession": "alchemy", "level": 1, "inputs": {"healing_herb": 1, "husk_fragment": 1}, "item": "bandage", "count": 2, "xp": 6.0},
	{"id": "torch", "profession": "building", "level": 1, "inputs": {"oak_wood": 1}, "item": "torch", "count": 3, "xp": 3.0},
	{"id": "wooden_club", "profession": "blacksmithing", "level": 1, "inputs": {"oak_wood": 4}, "equipment": "club", "item_level": 1, "xp": 8.0},
	{"id": "wooden_buckler", "profession": "blacksmithing", "level": 1, "inputs": {"oak_wood": 5}, "item": "wooden_buckler", "count": 1, "xp": 8.0},
	{"id": "bindle", "profession": "building", "level": 1, "inputs": {"oak_wood": 2, "healing_herb": 3}, "item": "bindle", "count": 1, "xp": 8.0},
	{"id": "berry_tart", "profession": "cooking", "level": 5, "inputs": {"wild_berries": 3, "healing_herb": 1}, "item": "berry_tart", "count": 1, "xp": 16.0},
	{"id": "frost_tea", "profession": "cooking", "level": 15, "inputs": {"frost_lily": 2}, "item": "frost_tea", "count": 1, "xp": 28.0},
	{"id": "thornberry_jam", "profession": "cooking", "level": 12, "inputs": {"thornberries": 3}, "item": "thornberry_jam", "count": 1, "xp": 24.0},
	{"id": "glowshroom_soup", "profession": "cooking", "level": 20, "inputs": {"glowshroom": 2, "minnow": 1}, "item": "glowshroom_soup", "count": 1, "xp": 34.0},
	{"id": "ember_stew", "profession": "cooking", "level": 30, "inputs": {"emberbloom": 1, "trout": 1, "saltweed": 1}, "item": "ember_stew", "count": 1, "xp": 52.0},
	{"id": "sweet_roll", "profession": "cooking", "level": 6, "inputs": {"wheat": 2, "wild_berries": 1}, "item": "sweet_roll", "count": 1, "xp": 14.0},
	{"id": "hunters_brew", "profession": "cooking", "level": 8, "inputs": {"wild_berries": 2, "wheat": 1}, "item": "hunters_brew", "count": 1, "xp": 16.0},
	{"id": "swiftfoot_tea", "profession": "cooking", "level": 14, "inputs": {"mana_flower": 1, "frost_lily": 1}, "item": "swiftfoot_tea", "count": 1, "xp": 26.0},
	{"id": "candied_frostberries", "profession": "cooking", "level": 16, "inputs": {"frostberry": 3, "wheat": 1}, "item": "candied_frostberries", "count": 1, "xp": 28.0},
	{"id": "ironbark_tonic", "profession": "cooking", "level": 18, "inputs": {"rare_root": 1, "healing_herb": 2}, "item": "ironbark_tonic", "count": 1, "xp": 32.0},
	{"id": "pumpkin_bread", "profession": "cooking", "level": 20, "inputs": {"pumpkin": 1, "wheat": 2}, "item": "pumpkin_bread", "count": 2, "xp": 34.0},
	{"id": "sages_infusion", "profession": "cooking", "level": 22, "inputs": {"mana_flower": 2, "glowshroom": 1}, "item": "sages_infusion", "count": 1, "xp": 38.0},
	{"id": "ember_ale", "profession": "cooking", "level": 28, "inputs": {"emberbloom": 1, "wheat": 2}, "item": "ember_ale", "count": 1, "xp": 48.0},
	{"id": "sunroot_cordial", "profession": "cooking", "level": 35, "inputs": {"sunroot": 1, "wild_berries": 2}, "item": "sunroot_cordial", "count": 1, "xp": 60.0},
	# Milestone rewards (MilestoneRewards): hidden until the player reaches the level.
	{"id": "grinders_feast", "profession": "cooking", "level": 30, "milestone": 400, "inputs": {"trout": 2, "pumpkin": 1, "wheat": 2, "sunroot": 1},
		"item": "grinders_feast", "count": 1, "xp": 90.0},
	{"id": "wardens_draught", "profession": "alchemy", "level": 35, "milestone": 500, "inputs": {"bloodcap": 2, "void_bloom": 1, "essence": 2},
		"item": "wardens_draught", "count": 1, "xp": 110.0},
	{"id": "aloe_salve", "profession": "alchemy", "level": 12, "inputs": {"desert_aloe": 2}, "item": "aloe_salve", "count": 1, "xp": 22.0},
	{"id": "bloodcap_draught", "profession": "alchemy", "level": 25, "inputs": {"bloodcap": 2, "venom_sac": 1}, "item": "bloodcap_draught", "count": 1, "xp": 44.0},
	{"id": "void_tonic", "profession": "alchemy", "level": 40, "inputs": {"void_bloom": 1, "essence": 1}, "item": "void_tonic", "count": 1, "xp": 70.0},
	{"id": "rug", "profession": "building", "level": 1, "inputs": {"husk_fragment": 4, "healing_herb": 2}, "item": "rug", "count": 1, "xp": 10.0},
	{"id": "bookshelf", "profession": "building", "level": 2, "inputs": {"oak_wood": 8}, "item": "bookshelf", "count": 1, "xp": 14.0},
	{"id": "potted_plant", "profession": "building", "level": 1, "inputs": {"stone": 2, "healing_herb": 1}, "item": "potted_plant", "count": 1, "xp": 10.0},
	{"id": "dining_table", "profession": "building", "level": 1, "inputs": {"oak_wood": 6}, "item": "dining_table", "count": 1, "xp": 10.0},
	{"id": "chair", "profession": "building", "level": 1, "inputs": {"oak_wood": 3}, "item": "chair", "count": 1, "xp": 10.0},
	{"id": "candles", "profession": "building", "level": 1, "inputs": {"oak_wood": 1, "husk_fragment": 1}, "item": "candles", "count": 1, "xp": 10.0},
	{"id": "clan_banner", "profession": "building", "level": 10, "inputs": {"oak_wood": 4, "leather": 2, "iron_ingot": 1}, "item": "clan_banner", "count": 1, "xp": 40.0},
	{"id": "wall_banner", "profession": "building", "level": 2, "inputs": {"oak_wood": 2, "husk_fragment": 3}, "item": "wall_banner", "count": 1, "xp": 14.0},
	{"id": "barrel", "profession": "building", "level": 1, "inputs": {"oak_wood": 5}, "item": "barrel", "count": 1, "xp": 10.0},
	{"id": "crate", "profession": "building", "level": 1, "inputs": {"oak_wood": 4}, "item": "crate", "count": 1, "xp": 10.0},
	{"id": "leather_collar", "profession": "building", "level": 3, "inputs": {"leather": 3, "copper_ingot": 1}, "item": "leather_collar", "count": 1, "xp": 14.0},
	{"id": "spiked_collar", "profession": "blacksmithing", "level": 15, "inputs": {"leather": 3, "iron_ingot": 3}, "item": "spiked_collar", "count": 1, "xp": 40.0},
	{"id": "silver_collar", "profession": "blacksmithing", "level": 25, "inputs": {"leather": 2, "silver_ingot": 4}, "item": "silver_collar", "count": 1, "xp": 60.0},
	{"id": "lucky_charm", "profession": "enchanting", "level": 10, "inputs": {"mana_flower": 3, "gold_ingot": 1}, "item": "lucky_charm", "count": 1, "xp": 40.0},
	{"id": "swift_charm", "profession": "enchanting", "level": 15, "inputs": {"frost_lily": 3, "silver_ingot": 1}, "item": "swift_charm", "count": 1, "xp": 50.0},
	{"id": "heart_charm", "profession": "enchanting", "level": 30, "inputs": {"bloodcap": 4, "gold_ingot": 2}, "item": "heart_charm", "count": 1, "xp": 80.0},
	# The blood moon's ring, for those who keep its shards (BloodHunt).
	{"id": "red_eclipse", "profession": "enchanting", "level": 30, "inputs": {"moonblood_shard": 15, "gold_ingot": 3}, "equipment": "red_eclipse", "item_level": 30, "xp": 400.0},
	{"id": "riding_saddle", "profession": "building", "level": 5, "inputs": {"leather": 4, "oak_wood": 4}, "item": "riding_saddle", "count": 1, "xp": 20.0},
	{"id": "racing_saddle", "profession": "building", "level": 20, "inputs": {"leather": 6, "pine_wood": 4, "silver_ingot": 2}, "item": "racing_saddle", "count": 1, "xp": 55.0},
	{"id": "heartwood_saddle", "profession": "building", "level": 45, "inputs": {"leather": 8, "ancient_wood": 6, "mithril_ingot": 3}, "item": "heartwood_saddle", "count": 1, "xp": 120.0},
	{"id": "padded_barding", "profession": "building", "level": 8, "inputs": {"leather": 4, "wool": 6}, "item": "padded_barding", "count": 1, "xp": 24.0},
	{"id": "iron_barding", "profession": "blacksmithing", "level": 15, "inputs": {"iron_ingot": 8, "leather": 4}, "item": "iron_barding", "count": 1, "xp": 60.0},
	{"id": "heartsteel_barding", "profession": "blacksmithing", "level": 50, "inputs": {"obsidian_ingot": 8, "leather": 6}, "item": "heartsteel_barding", "count": 1, "xp": 150.0},
	# The end of a long road: a bag with no bottom (see Inventory.satchel).
	{"id": "bottomless_satchel", "profession": "building", "level": 70, "inputs": {"heartstone_ingot": 6, "void_ingot": 6, "spiritwood": 20, "rift_shard": 30, "leather": 40, "heart_shard": 10},
		"item": "bottomless_satchel", "count": 1, "xp": 500.0},
	{"id": "sandstone_wall", "profession": "building", "level": 3, "inputs": {"stone": 2, "sand_sack": 1}, "item": "sandstone_wall", "count": 2, "xp": 6.0},
	{"id": "cobble_wall", "profession": "building", "level": 2, "inputs": {"stone": 3}, "item": "cobble_wall", "count": 2, "xp": 5.0},
	{"id": "dark_brick_wall", "profession": "building", "level": 9, "inputs": {"stone": 3, "coal": 2}, "item": "dark_brick_wall", "count": 2, "xp": 16.0},
	{"id": "ice_wall", "profession": "building", "level": 14, "inputs": {"stone": 2, "frost_lily": 1, "silver_ingot": 1}, "item": "ice_wall", "count": 2, "xp": 30.0},
	{"id": "obsidian_wall", "profession": "building", "level": 30, "inputs": {"obsidian_ingot": 1, "stone": 4}, "item": "obsidian_wall", "count": 2, "xp": 60.0},
	{"id": "packed_snow", "profession": "building", "level": 1, "inputs": {"stone": 1, "frost_lily": 1}, "item": "packed_snow", "count": 4, "xp": 2.0},
	{"id": "salt_flat", "profession": "building", "level": 1, "inputs": {"saltweed": 1, "stone": 1}, "item": "salt_flat", "count": 4, "xp": 2.0},
	{"id": "ash_heap", "profession": "building", "level": 1, "inputs": {"coal": 1}, "item": "ash_heap", "count": 4, "xp": 2.0},
	{"id": "clay_mud", "profession": "building", "level": 1, "inputs": {"stone": 1, "water_bucket": 1}, "item": "clay_mud", "count": 4, "xp": 2.0},
	{"id": "dry_grass_turf", "profession": "building", "level": 1, "inputs": {"wheat": 2}, "item": "dry_grass_turf", "count": 4, "xp": 2.0},
	{"id": "crimson_moss", "profession": "building", "level": 8, "inputs": {"bloodcap": 1, "grass_turf": 2}, "item": "crimson_moss", "count": 4, "xp": 6.0},
	{"id": "mushroom_turf", "profession": "building", "level": 8, "inputs": {"glowshroom": 1, "grass_turf": 2}, "item": "mushroom_turf", "count": 4, "xp": 6.0},
	{"id": "cinder_path", "profession": "building", "level": 3, "inputs": {"coal": 2, "stone": 1}, "item": "cinder_path", "count": 4, "xp": 3.0},
	{"id": "anvil", "profession": "blacksmithing", "level": 5, "inputs": {"iron_ingot": 4, "oak_wood": 2}, "item": "anvil", "count": 1, "xp": 20.0},
	{"id": "weapon_rack", "profession": "building", "level": 4, "inputs": {"oak_wood": 6, "copper_ingot": 2}, "item": "weapon_rack", "count": 1, "xp": 14.0},
	{"id": "bench", "profession": "building", "level": 1, "inputs": {"oak_wood": 4}, "item": "bench", "count": 1, "xp": 6.0},
	{"id": "hay_bale", "profession": "building", "level": 1, "inputs": {"wheat": 6}, "item": "hay_bale", "count": 1, "xp": 4.0},
	{"id": "flower_bed", "profession": "building", "level": 2, "inputs": {"oak_wood": 3, "healing_herb": 2, "mana_flower": 1}, "item": "flower_bed", "count": 1, "xp": 8.0},
	{"id": "cupboard", "profession": "building", "level": 6, "inputs": {"oak_wood": 10, "copper_ingot": 1}, "item": "cupboard", "count": 1, "xp": 16.0},
	{"id": "fountain", "profession": "building", "level": 15, "inputs": {"stone": 30, "water_bucket": 4, "silver_ingot": 2}, "item": "fountain", "count": 1, "xp": 50.0},
	{"id": "waygate", "profession": "building", "level": 12, "inputs": {"stone": 40, "iron_ingot": 6, "void_shard": 2, "essence": 2}, "item": "waygate", "count": 1, "xp": 60.0},
	{"id": "stone_planter", "profession": "building", "level": 3, "inputs": {"stone": 6, "healing_herb": 2}, "item": "stone_planter", "count": 1, "xp": 8.0},
	{"id": "trophy_stand", "profession": "building", "level": 6, "inputs": {"oak_wood": 12, "stone": 6, "leather": 2, "gold_ingot": 1}, "item": "trophy_stand", "count": 1, "xp": 30.0},
	{"id": "stone_statue", "profession": "building", "level": 4, "inputs": {"stone": 20}, "item": "stone_statue", "count": 1, "xp": 22.0},
	{"id": "brazier", "profession": "building", "level": 4, "inputs": {"iron_ingot": 3, "stone": 4}, "item": "brazier", "count": 1, "xp": 22.0},
	{"id": "fireplace", "profession": "building", "level": 6, "inputs": {"stone": 12, "oak_wood": 4, "iron_ingot": 1}, "item": "fireplace", "count": 1, "xp": 30.0},
	{"id": "fence", "profession": "building", "level": 1, "inputs": {"oak_wood": 2}, "item": "fence", "count": 1, "xp": 10.0},
	{"id": "lantern_post", "profession": "building", "level": 2, "inputs": {"oak_wood": 3, "copper_ingot": 1}, "item": "lantern_post", "count": 1, "xp": 14.0},
	{"id": "stone_path", "profession": "building", "level": 1, "inputs": {"stone": 1}, "item": "stone_path", "count": 4, "xp": 2.0},
	{"id": "wooden_decking", "profession": "building", "level": 2, "inputs": {"oak_wood": 1}, "item": "wooden_decking", "count": 3, "xp": 2.0},
	{"id": "flagstones", "profession": "building", "level": 3, "inputs": {"stone": 2}, "item": "flagstones", "count": 4, "xp": 2.0},
	{"id": "grass_turf", "profession": "building", "level": 2, "inputs": {"wheat_seeds": 1}, "item": "grass_turf", "count": 4, "xp": 2.0},
	{"id": "sand_sack", "profession": "building", "level": 2, "inputs": {"stone": 1}, "item": "sand_sack", "count": 3, "xp": 2.0},
	{"id": "water_bucket", "profession": "building", "level": 4, "inputs": {"oak_wood": 2}, "item": "water_bucket", "count": 2, "xp": 3.0},
	{"id": "wooden_wall", "profession": "building", "level": 2, "inputs": {"oak_wood": 2}, "item": "wooden_wall", "count": 2, "xp": 4.0},
	{"id": "stone_wall_block", "profession": "building", "level": 6, "inputs": {"stone": 3}, "item": "stone_wall_block", "count": 2, "xp": 6.0},
	{"id": "ruined_wall_block", "profession": "building", "level": 4, "inputs": {"stone": 2}, "item": "ruined_wall_block", "count": 2, "xp": 4.0},
	{"id": "floor_plank", "profession": "building", "level": 1, "inputs": {"oak_wood": 1}, "item": "floor_plank", "count": 4, "xp": 2.0},
	{"id": "floor_stone", "profession": "building", "level": 1, "inputs": {"stone": 2}, "item": "floor_stone", "count": 4, "xp": 2.0},
	{"id": "floor_cobble", "profession": "building", "level": 1, "inputs": {"stone": 1}, "item": "floor_cobble", "count": 4, "xp": 2.0},
	{"id": "floor_moss", "profession": "building", "level": 1, "inputs": {"stone": 1, "healing_herb": 1}, "item": "floor_moss", "count": 4, "xp": 2.0},
	{"id": "floor_sand", "profession": "building", "level": 1, "inputs": {"stone": 2}, "item": "floor_sand", "count": 4, "xp": 2.0},
	{"id": "floor_snow", "profession": "building", "level": 1, "inputs": {"stone": 2}, "item": "floor_snow", "count": 4, "xp": 2.0},
	{"id": "ruby_2", "profession": "blacksmithing", "level": 5, "inputs": {"ruby_1": 3}, "item": "ruby_2", "count": 1, "xp": 24.0},
	{"id": "ruby_3", "profession": "blacksmithing", "level": 15, "inputs": {"ruby_2": 3}, "item": "ruby_3", "count": 1, "xp": 54.0},
	{"id": "ruby_4", "profession": "blacksmithing", "level": 30, "inputs": {"ruby_3": 3}, "item": "ruby_4", "count": 1, "xp": 96.0},
	{"id": "ruby_5", "profession": "blacksmithing", "level": 45, "inputs": {"ruby_4": 3}, "item": "ruby_5", "count": 1, "xp": 150.0},
	{"id": "sapphire_2", "profession": "blacksmithing", "level": 5, "inputs": {"sapphire_1": 3}, "item": "sapphire_2", "count": 1, "xp": 24.0},
	{"id": "sapphire_3", "profession": "blacksmithing", "level": 15, "inputs": {"sapphire_2": 3}, "item": "sapphire_3", "count": 1, "xp": 54.0},
	{"id": "sapphire_4", "profession": "blacksmithing", "level": 30, "inputs": {"sapphire_3": 3}, "item": "sapphire_4", "count": 1, "xp": 96.0},
	{"id": "sapphire_5", "profession": "blacksmithing", "level": 45, "inputs": {"sapphire_4": 3}, "item": "sapphire_5", "count": 1, "xp": 150.0},
	{"id": "emerald_2", "profession": "blacksmithing", "level": 5, "inputs": {"emerald_1": 3}, "item": "emerald_2", "count": 1, "xp": 24.0},
	{"id": "emerald_3", "profession": "blacksmithing", "level": 15, "inputs": {"emerald_2": 3}, "item": "emerald_3", "count": 1, "xp": 54.0},
	{"id": "emerald_4", "profession": "blacksmithing", "level": 30, "inputs": {"emerald_3": 3}, "item": "emerald_4", "count": 1, "xp": 96.0},
	{"id": "emerald_5", "profession": "blacksmithing", "level": 45, "inputs": {"emerald_4": 3}, "item": "emerald_5", "count": 1, "xp": 150.0},
	{"id": "topaz_2", "profession": "blacksmithing", "level": 5, "inputs": {"topaz_1": 3}, "item": "topaz_2", "count": 1, "xp": 24.0},
	{"id": "topaz_3", "profession": "blacksmithing", "level": 15, "inputs": {"topaz_2": 3}, "item": "topaz_3", "count": 1, "xp": 54.0},
	{"id": "topaz_4", "profession": "blacksmithing", "level": 30, "inputs": {"topaz_3": 3}, "item": "topaz_4", "count": 1, "xp": 96.0},
	{"id": "topaz_5", "profession": "blacksmithing", "level": 45, "inputs": {"topaz_4": 3}, "item": "topaz_5", "count": 1, "xp": 150.0},
	{"id": "amethyst_2", "profession": "blacksmithing", "level": 5, "inputs": {"amethyst_1": 3}, "item": "amethyst_2", "count": 1, "xp": 24.0},
	{"id": "amethyst_3", "profession": "blacksmithing", "level": 15, "inputs": {"amethyst_2": 3}, "item": "amethyst_3", "count": 1, "xp": 54.0},
	{"id": "amethyst_4", "profession": "blacksmithing", "level": 30, "inputs": {"amethyst_3": 3}, "item": "amethyst_4", "count": 1, "xp": 96.0},
	{"id": "amethyst_5", "profession": "blacksmithing", "level": 45, "inputs": {"amethyst_4": 3}, "item": "amethyst_5", "count": 1, "xp": 150.0},
	{"id": "diamond_2", "profession": "blacksmithing", "level": 5, "inputs": {"diamond_1": 3}, "item": "diamond_2", "count": 1, "xp": 24.0},
	{"id": "diamond_3", "profession": "blacksmithing", "level": 15, "inputs": {"diamond_2": 3}, "item": "diamond_3", "count": 1, "xp": 54.0},
	{"id": "diamond_4", "profession": "blacksmithing", "level": 30, "inputs": {"diamond_3": 3}, "item": "diamond_4", "count": 1, "xp": 96.0},
	{"id": "diamond_5", "profession": "blacksmithing", "level": 45, "inputs": {"diamond_4": 3}, "item": "diamond_5", "count": 1, "xp": 150.0},
	{"id": "garnet_2", "profession": "blacksmithing", "level": 5, "inputs": {"garnet_1": 3}, "item": "garnet_2", "count": 1, "xp": 24.0},
	{"id": "garnet_3", "profession": "blacksmithing", "level": 15, "inputs": {"garnet_2": 3}, "item": "garnet_3", "count": 1, "xp": 54.0},
	{"id": "garnet_4", "profession": "blacksmithing", "level": 30, "inputs": {"garnet_3": 3}, "item": "garnet_4", "count": 1, "xp": 96.0},
	{"id": "garnet_5", "profession": "blacksmithing", "level": 45, "inputs": {"garnet_4": 3}, "item": "garnet_5", "count": 1, "xp": 150.0},
	{"id": "rowboat", "profession": "building", "level": 3, "inputs": {"oak_wood": 25, "copper_ingot": 2, "hound_pelt": 2}, "item": "rowboat", "count": 1, "xp": 60.0},
	{"id": "farm_plot", "profession": "building", "level": 1, "inputs": {"oak_wood": 2, "stone": 2}, "item": "farm_plot", "count": 1, "xp": 6.0},
	{"id": "scarecrow", "profession": "building", "level": 2, "inputs": {"oak_wood": 4, "wheat": 3}, "item": "scarecrow", "count": 1, "xp": 12.0},
	{"id": "palisade_wall", "profession": "building", "level": 2, "inputs": {"oak_wood": 6}, "item": "palisade_wall", "count": 2, "xp": 8.0},
	{"id": "spike_trap", "profession": "building", "level": 3, "inputs": {"oak_wood": 3, "copper_ingot": 1}, "item": "spike_trap", "count": 1, "xp": 14.0},
	{"id": "ballista", "profession": "building", "level": 5, "inputs": {"oak_wood": 12, "iron_ingot": 3, "hound_pelt": 2}, "item": "ballista", "count": 1, "xp": 40.0},
	{"id": "bread", "profession": "cooking", "level": 1, "inputs": {"wheat": 3}, "item": "bread", "count": 1, "xp": 8.0},
	{"id": "baked_potato", "profession": "cooking", "level": 1, "inputs": {"potato": 1}, "item": "baked_potato", "count": 1, "xp": 5.0},
	{"id": "carrot_stew", "profession": "cooking", "level": 8, "inputs": {"carrot": 2, "potato": 1}, "item": "carrot_stew", "count": 1, "xp": 18.0},
	{"id": "frostberry_tart", "profession": "cooking", "level": 15, "inputs": {"frostberry": 3, "wheat": 1}, "item": "frostberry_tart", "count": 1, "xp": 28.0},
	{"id": "pumpkin_pie", "profession": "cooking", "level": 20, "inputs": {"pumpkin": 1, "wheat": 2}, "item": "pumpkin_pie", "count": 1, "xp": 40.0},
	{"id": "sunroot_elixir", "profession": "alchemy", "level": 25, "inputs": {"sunroot": 1, "mana_flower": 1}, "item": "sunroot_elixir", "count": 1, "xp": 50.0},
	{"id": "taming_treat", "profession": "cooking", "level": 2, "inputs": {"wild_berries": 2, "bone": 1}, "item": "taming_treat", "count": 2, "xp": 10.0},
	{"id": "leather", "profession": "salvaging", "level": 1, "inputs": {"deer_hide": 2}, "item": "leather", "count": 1, "xp": 6.0},
	{"id": "leather_from_pig", "profession": "salvaging", "level": 1, "inputs": {"pig_hide": 2}, "item": "leather", "count": 1, "xp": 6.0},
	{"id": "leather_from_hare", "profession": "salvaging", "level": 1, "inputs": {"hare_pelt": 3}, "item": "leather", "count": 1, "xp": 6.0},
	{"id": "leather_from_cow", "profession": "salvaging", "level": 1, "inputs": {"cow_hide": 1}, "item": "leather", "count": 2, "xp": 8.0},
	{"id": "leather_from_bear", "profession": "salvaging", "level": 3, "inputs": {"bear_pelt": 1}, "item": "leather", "count": 3, "xp": 14.0},
	{"id": "rope_belt", "profession": "building", "level": 1, "inputs": {"healing_herb": 4, "oak_wood": 1}, "item": "rope_belt", "count": 1, "xp": 8.0},
	{"id": "leather_belt", "profession": "blacksmithing", "level": 6, "inputs": {"leather": 4, "iron_ingot": 1}, "item": "leather_belt", "count": 1, "xp": 30.0},
	{"id": "reliquary_belt", "profession": "blacksmithing", "level": 20, "inputs": {"leather": 8, "gold_ingot": 3, "boss_trophy": 1}, "item": "reliquary_belt", "count": 1, "xp": 120.0},
	{"id": "ninefold_blade", "profession": "blacksmithing", "level": 30, "inputs": {"pommel_hollow": 1, "guard_cinder": 1, "edge_frost": 1, "grip_pale": 1,
		"wrap_briar": 1, "fuller_dune": 1, "core_molten": 1, "gem_eye": 1, "heart_blade": 1, "gold_ingot": 5}, "equipment": "ninefold_blade", "item_level": 100, "xp": 2000.0},
	{"id": "heartsworn_helm", "profession": "blacksmithing", "level": 18, "inputs": {"crimson_plate": 3, "heartblood": 2, "iron_ingot": 2}, "equipment": "heartsworn_helm", "item_level": 22, "xp": 90.0},
	{"id": "heartsworn_cuirass", "profession": "blacksmithing", "level": 20, "inputs": {"crimson_plate": 6, "heartblood": 3, "iron_ingot": 4}, "equipment": "heartsworn_cuirass", "item_level": 24, "xp": 130.0},
	{"id": "heartsworn_greaves", "profession": "blacksmithing", "level": 19, "inputs": {"crimson_plate": 4, "heartblood": 2, "iron_ingot": 3}, "equipment": "heartsworn_greaves", "item_level": 23, "xp": 110.0},
	{"id": "heartsworn_sabatons", "profession": "blacksmithing", "level": 18, "inputs": {"crimson_plate": 2, "heartblood": 2, "leather": 2}, "equipment": "heartsworn_sabatons", "item_level": 22, "xp": 90.0},
	{"id": "pulsebrand", "profession": "blacksmithing", "level": 22, "inputs": {"crimson_plate": 5, "heartblood": 4, "silver_ingot": 3}, "equipment": "pulsebrand", "item_level": 26, "xp": 150.0},
	{"id": "heartpiercer", "profession": "blacksmithing", "level": 20, "inputs": {"crimson_plate": 3, "heartblood": 3, "pine_wood": 3}, "equipment": "heartpiercer", "item_level": 24, "xp": 120.0},
	{"id": "heartstring", "profession": "blacksmithing", "level": 20, "inputs": {"heartblood": 5, "pine_wood": 4, "fiend_horn": 1}, "equipment": "heartstring", "item_level": 24, "xp": 120.0},
	{"id": "brick_wall", "profession": "building", "level": 3, "inputs": {"stone": 3, "copper_ore": 1}, "item": "brick_wall", "count": 2, "xp": 10.0},
	{"id": "mossy_wall", "profession": "building", "level": 2, "inputs": {"stone": 3, "healing_herb": 1}, "item": "mossy_wall", "count": 2, "xp": 8.0},
	{"id": "timber_wall", "profession": "building", "level": 4, "inputs": {"oak_wood": 2, "stone": 1, "wool": 1}, "item": "timber_wall", "count": 2, "xp": 10.0},
	{"id": "marble_wall", "profession": "building", "level": 12, "inputs": {"stone": 6, "gold_ingot": 1}, "item": "marble_wall", "count": 2, "xp": 30.0},
	{"id": "rootwood_wall", "profession": "building", "level": 9, "inputs": {"ancient_wood": 2, "essence": 1}, "item": "rootwood_wall", "count": 2, "xp": 24.0},
	{"id": "glass_wall", "profession": "building", "level": 11, "inputs": {"stone": 3, "sand_sack": 3, "essence": 1}, "item": "glass_wall", "count": 2, "xp": 28.0},
	{"id": "heartstone_wall", "profession": "building", "level": 20, "inputs": {"stone": 6, "heartblood": 2, "crimson_plate": 1}, "item": "heartstone_wall", "count": 2, "xp": 50.0},
	{"id": "farmhouse_kit", "profession": "building", "level": 4, "inputs": {"oak_wood": 30, "stone": 12, "wheat": 6}, "item": "farmhouse_kit", "count": 1, "xp": 60.0},
	{"id": "herb_omelette", "profession": "cooking", "level": 4, "inputs": {"egg": 2, "healing_herb": 1}, "item": "herb_omelette", "count": 1, "xp": 14.0},
	{"id": "cheese", "profession": "cooking", "level": 10, "inputs": {"milk": 3}, "item": "cheese", "count": 1, "xp": 22.0},
	{"id": "custard_tart", "profession": "cooking", "level": 14, "inputs": {"egg": 1, "milk": 1, "wheat": 2}, "item": "custard_tart", "count": 1, "xp": 26.0},
	{"id": "root_hollow", "profession": "building", "level": 6, "inputs": {"ancient_wood": 6, "oak_wood": 20, "essence": 2}, "item": "root_hollow", "count": 1, "xp": 60.0},
	{"id": "rootling_woodcutter", "profession": "building", "level": 10, "inputs": {"heartwood": 2, "ancient_wood": 8, "essence": 4, "boar_tusk": 3}, "item": "rootling_woodcutter", "count": 1, "xp": 150.0},
	{"id": "rootling_delver", "profession": "building", "level": 14, "inputs": {"heartwood": 3, "ancient_wood": 8, "essence": 5, "iron_ingot": 6, "stone_heart": 1}, "item": "rootling_delver", "count": 1, "xp": 190.0},
	{"id": "rootling_tender", "profession": "building", "level": 8, "inputs": {"heartwood": 2, "oak_wood": 20, "essence": 3, "healing_herb": 10}, "item": "rootling_tender", "count": 1, "xp": 130.0},
	{"id": "satchel", "profession": "blacksmithing", "level": 2, "inputs": {"leather": 5}, "item": "satchel", "count": 1, "xp": 18.0},
	{"id": "backpack", "profession": "blacksmithing", "level": 8, "inputs": {"leather": 12, "iron_ingot": 2}, "item": "backpack", "count": 1, "xp": 40.0},
	{"id": "explorers_pack", "profession": "blacksmithing", "level": 16, "inputs": {"leather": 20, "silver_ingot": 4}, "item": "explorers_pack", "count": 1, "xp": 80.0},
	{"id": "leather_cap", "profession": "blacksmithing", "level": 2, "inputs": {"leather": 3}, "item": "leather_cap", "count": 1, "xp": 14.0},
	{"id": "leather_vest", "profession": "blacksmithing", "level": 3, "inputs": {"leather": 6}, "item": "leather_vest", "count": 1, "xp": 20.0},
	{"id": "leather_leggings", "profession": "blacksmithing", "level": 3, "inputs": {"leather": 5}, "item": "leather_leggings", "count": 1, "xp": 18.0},
	{"id": "leather_boots", "profession": "blacksmithing", "level": 2, "inputs": {"leather": 3}, "item": "leather_boots", "count": 1, "xp": 14.0},
	{"id": "fur_cloak", "profession": "blacksmithing", "level": 12, "inputs": {"fox_pelt": 3, "wool": 4, "leather": 2}, "item": "fur_cloak", "count": 1, "xp": 40.0},
	{"id": "roast_venison", "profession": "cooking", "level": 1, "inputs": {"venison": 1}, "item": "roast_venison", "count": 1, "xp": 8.0},
	{"id": "hare_stew", "profession": "cooking", "level": 4, "inputs": {"hare_meat": 1, "carrot": 1, "potato": 1}, "item": "hare_stew", "count": 1, "xp": 14.0},
	{"id": "grilled_pork", "profession": "cooking", "level": 1, "inputs": {"pork": 1}, "item": "grilled_pork", "count": 1, "xp": 6.0},
	{"id": "pork_pie", "profession": "cooking", "level": 10, "inputs": {"pork": 2, "wheat": 2}, "item": "pork_pie", "count": 1, "xp": 22.0},
	{"id": "goat_skewer", "profession": "cooking", "level": 6, "inputs": {"goat_meat": 2}, "item": "goat_skewer", "count": 1, "xp": 14.0},
	{"id": "roast_pheasant", "profession": "cooking", "level": 3, "inputs": {"pheasant_meat": 1}, "item": "roast_pheasant", "count": 1, "xp": 10.0},
	{"id": "roast_mutton", "profession": "cooking", "level": 1, "inputs": {"mutton": 1}, "item": "roast_mutton", "count": 1, "xp": 8.0},
	{"id": "beef_steak", "profession": "cooking", "level": 3, "inputs": {"beef": 1}, "item": "beef_steak", "count": 1, "xp": 10.0},
	{"id": "roast_chicken", "profession": "cooking", "level": 1, "inputs": {"chicken_meat": 1}, "item": "roast_chicken", "count": 1, "xp": 6.0},
	{"id": "omelette", "profession": "cooking", "level": 1, "inputs": {"egg": 2}, "item": "omelette", "count": 1, "xp": 5.0},
	{"id": "bear_stew", "profession": "cooking", "level": 10, "inputs": {"bear_meat": 2, "carrot": 1, "potato": 1}, "item": "bear_stew", "count": 1, "xp": 26.0},
	{"id": "fried_toad_legs", "profession": "cooking", "level": 5, "inputs": {"toad_legs": 2}, "item": "fried_toad_legs", "count": 1, "xp": 12.0},
	{"id": "spiced_lizard", "profession": "cooking", "level": 8, "inputs": {"lizard_meat": 1, "desert_aloe": 1}, "item": "spiced_lizard", "count": 1, "xp": 16.0},
	{"id": "crab_cakes", "profession": "cooking", "level": 12, "inputs": {"crab_meat": 2, "wheat": 1}, "item": "crab_cakes", "count": 1, "xp": 22.0},
	{"id": "jerky", "profession": "cooking", "level": 2, "inputs": {"venison": 1, "saltweed": 1}, "item": "jerky", "count": 3, "xp": 10.0},
	{"id": "hunters_feast", "profession": "cooking", "level": 25, "inputs": {"roast_venison": 1, "grilled_pork": 1, "bread": 1, "roast_pheasant": 1}, "item": "hunters_feast", "count": 1, "xp": 60.0},
	{"id": "salmon_steak", "profession": "cooking", "level": 18, "inputs": {"salmon": 1}, "item": "salmon_steak", "count": 1, "xp": 26.0},
	{"id": "pike_chowder", "profession": "cooking", "level": 14, "inputs": {"pike": 1, "potato": 1}, "item": "pike_chowder", "count": 1, "xp": 22.0},
	{"id": "glowfin_soup", "profession": "cooking", "level": 30, "inputs": {"glowfin": 1, "glowshroom": 1}, "item": "glowfin_soup", "count": 1, "xp": 45.0},
	{"id": "golden_platter", "profession": "cooking", "level": 45, "inputs": {"golden_carp": 1, "bread": 1}, "item": "golden_platter", "count": 1, "xp": 90.0},
	{"id": "garden_hoe", "profession": "building", "level": 1, "inputs": {"oak_wood": 3, "stone": 2}, "item": "garden_hoe", "count": 1, "xp": 8.0},
	{"id": "storage_chest", "profession": "building", "level": 1, "inputs": {"oak_wood": 8, "copper_ingot": 1}, "item": "storage_chest", "count": 1, "xp": 25.0},
	{"id": "bed", "profession": "building", "level": 1, "inputs": {"oak_wood": 10, "husk_fragment": 6}, "item": "bed", "count": 1, "xp": 30.0},
	{"id": "house_kit", "profession": "building", "level": 2, "inputs": {"oak_wood": 30, "stone": 20, "copper_ingot": 4}, "item": "house_kit", "count": 1, "xp": 120.0},
	{"id": "bronze_ingot", "profession": "blacksmithing", "level": 5, "inputs": {"copper_ingot": 2, "tin_ore": 1}, "item": "bronze_ingot", "count": 2, "xp": 14.0},
	{"id": "furnace", "profession": "building", "level": 1, "inputs": {"stone": 24, "oak_wood": 6}, "item": "furnace", "count": 1, "xp": 30.0},
	{"id": "charcoal", "profession": "building", "level": 1, "inputs": {"oak_wood": 3}, "item": "coal", "count": 1, "xp": 4.0},
	{"id": "health_potion", "profession": "alchemy", "level": 1, "inputs": {"healing_herb": 2}, "item": "health_potion", "count": 1, "xp": 10.0},
	{"id": "stamina_tonic", "profession": "alchemy", "level": 5, "inputs": {"healing_herb": 1, "poison_mushroom": 1}, "item": "stamina_tonic", "count": 1, "xp": 16.0},
	{"id": "mana_potion", "profession": "alchemy", "level": 10, "inputs": {"mana_flower": 2}, "item": "mana_potion", "count": 1, "xp": 22.0},
	{"id": "might_elixir", "profession": "alchemy", "level": 20, "inputs": {"claw": 1, "rare_root": 1, "healing_herb": 1}, "item": "might_elixir", "count": 1, "xp": 40.0},
	{"id": "grilled_minnow", "profession": "cooking", "level": 1, "inputs": {"minnow": 1}, "item": "grilled_minnow", "count": 1, "xp": 10.0},
	{"id": "trout_stew", "profession": "cooking", "level": 10, "inputs": {"trout": 1, "healing_herb": 1}, "item": "trout_stew", "count": 1, "xp": 24.0},
	{"id": "eel_pie", "profession": "cooking", "level": 25, "inputs": {"eel": 1, "rare_root": 1}, "item": "eel_pie", "count": 1, "xp": 48.0},
	{"id": "enchanted_dust", "profession": "enchanting", "level": 1, "inputs": {"essence": 1}, "item": "enchanted_dust", "count": 2, "xp": 12.0},
	# Known only to those whose trinkets have grown into Deep Lore or Masterwork.
	{"id": "lore_might_elixir", "profession": "alchemy", "level": 5, "inputs": {"mana_flower": 2, "healing_herb": 2}, "item": "might_elixir", "count": 2, "xp": 30.0, "power": "deep_lore"},
	{"id": "lore_void_tonic", "profession": "alchemy", "level": 10, "inputs": {"mana_flower": 3, "glowshroom": 1}, "item": "void_tonic", "count": 2, "xp": 40.0, "power": "deep_lore"},
	{"id": "lore_sunroot_elixir", "profession": "alchemy", "level": 15, "inputs": {"healing_herb": 4, "mana_flower": 2}, "item": "sunroot_elixir", "count": 1, "xp": 50.0, "power": "deep_lore"},
	{"id": "masterwork_chestplate", "profession": "blacksmithing", "level": 10, "inputs": {"iron_ingot": 6, "leather": 2}, "equipment": "chestplate", "item_level": 20, "xp": 70.0, "power": "masterwork", "quality_bonus": 0.25},
	{"id": "masterwork_sword", "profession": "blacksmithing", "level": 10, "inputs": {"iron_ingot": 5, "leather": 1}, "equipment": "sword", "item_level": 20, "xp": 70.0, "power": "masterwork", "quality_bonus": 0.25},
	# --- alchemy past level 30 (more potions, up to the mastery band)
	{"id": "swiftness_draught", "profession": "alchemy", "level": 30, "inputs": {"frost_lily": 2, "feather": 1}, "item": "swiftness_draught", "count": 1, "xp": 55.0},
	{"id": "fireward_potion", "profession": "alchemy", "level": 35, "inputs": {"ember_core": 1, "frost_lily": 1}, "item": "fireward_potion", "count": 2, "xp": 60.0},
	{"id": "frostward_potion", "profession": "alchemy", "level": 35, "inputs": {"desert_aloe": 1, "sunroot": 1}, "item": "frostward_potion", "count": 2, "xp": 60.0},
	{"id": "greater_health_potion", "profession": "alchemy", "level": 45, "inputs": {"healing_herb": 3, "bloodcap": 1}, "item": "greater_health_potion", "count": 1, "xp": 75.0},
	{"id": "greater_mana_potion", "profession": "alchemy", "level": 50, "inputs": {"mana_flower": 3, "glowshroom": 1}, "item": "greater_mana_potion", "count": 1, "xp": 80.0},
	{"id": "stoneskin_potion", "profession": "alchemy", "level": 55, "inputs": {"stone_heart": 1, "healing_herb": 2}, "item": "stoneskin_potion", "count": 2, "xp": 95.0},
	{"id": "hunters_draught", "profession": "alchemy", "level": 65, "inputs": {"claw": 2, "venom_sac": 1, "rare_root": 1}, "item": "hunters_draught", "count": 1, "xp": 115.0},
	{"id": "clarity_elixir", "profession": "alchemy", "level": 80, "inputs": {"void_bloom": 1, "mana_flower": 3, "essence": 1}, "item": "clarity_elixir", "count": 1, "xp": 145.0},
	{"id": "giants_draught", "profession": "alchemy", "level": 110, "inputs": {"troll_hide": 1, "bloodcap": 3, "heartblood": 1}, "item": "giants_draught", "count": 1, "xp": 220.0},
	{"id": "elixir_of_fortune", "profession": "alchemy", "level": 130, "inputs": {"sunroot": 2, "gold_ingot": 1, "essence": 2}, "item": "elixir_of_fortune", "count": 1, "xp": 270.0},
	{"id": "phoenix_potion", "profession": "alchemy", "level": 160, "inputs": {"ember_core": 2, "heartblood": 2, "sunroot": 1}, "item": "phoenix_potion", "count": 1, "xp": 340.0},
	{"id": "titans_tonic", "profession": "alchemy", "level": 200, "inputs": {"heart_shard": 1, "stone_heart": 2, "bloodcap": 3}, "item": "titans_tonic", "count": 1, "xp": 460.0},
	# --- enchanting: runes, charms and essence (runes used to come only from the land)
	{"id": "essence_from_void", "profession": "enchanting", "level": 40, "inputs": {"void_shard": 1}, "item": "essence", "count": 2, "xp": 55.0},
	{"id": "rune_ember", "profession": "enchanting", "level": 45, "inputs": {"ember_core": 1, "essence": 2, "stone": 3}, "item": "rune_ember", "count": 1, "xp": 90.0},
	{"id": "rune_rime", "profession": "enchanting", "level": 45, "inputs": {"frost_lily": 3, "essence": 2, "stone": 3}, "item": "rune_rime", "count": 1, "xp": 90.0},
	{"id": "rune_venom", "profession": "enchanting", "level": 50, "inputs": {"venom_sac": 2, "essence": 2, "stone": 3}, "item": "rune_venom", "count": 1, "xp": 100.0},
	{"id": "rune_gale", "profession": "enchanting", "level": 55, "inputs": {"feather": 4, "essence": 2, "stone": 3}, "item": "rune_gale", "count": 1, "xp": 110.0},
	{"id": "warding_charm", "profession": "enchanting", "level": 60, "inputs": {"troll_hide": 1, "mithril_ingot": 2}, "item": "warding_charm", "count": 1, "xp": 130.0},
	{"id": "rune_stone", "profession": "enchanting", "level": 60, "inputs": {"stone_heart": 1, "essence": 2}, "item": "rune_stone", "count": 1, "xp": 120.0},
	{"id": "rune_gloom", "profession": "enchanting", "level": 70, "inputs": {"void_shard": 2, "essence": 2}, "item": "rune_gloom", "count": 1, "xp": 140.0},
	{"id": "rune_dawn", "profession": "enchanting", "level": 80, "inputs": {"sunroot": 2, "essence": 3}, "item": "rune_dawn", "count": 1, "xp": 160.0},
	{"id": "gale_charm", "profession": "enchanting", "level": 90, "inputs": {"feather": 6, "void_crystal": 1, "silver_ingot": 2}, "item": "gale_charm", "count": 1, "xp": 190.0},
	{"id": "rune_blood", "profession": "enchanting", "level": 100, "inputs": {"heartblood": 2, "essence": 3}, "item": "rune_blood", "count": 1, "xp": 200.0},
	{"id": "bulk_enchanted_dust", "profession": "enchanting", "level": 120, "inputs": {"essence": 3}, "item": "enchanted_dust", "count": 8, "xp": 150.0},
	# --- salvaging: more of what monsters leave behind breaks down into use
	{"id": "leather_from_fox", "profession": "salvaging", "level": 5, "inputs": {"fox_pelt": 2}, "item": "leather", "count": 1, "xp": 9.0},
	{"id": "bone_from_tusk", "profession": "salvaging", "level": 8, "inputs": {"boar_tusk": 1}, "item": "bone", "count": 2, "xp": 10.0},
	{"id": "leather_from_hound", "profession": "salvaging", "level": 10, "inputs": {"hound_pelt": 2}, "item": "leather", "count": 2, "xp": 14.0},
	{"id": "leather_from_troll", "profession": "salvaging", "level": 15, "inputs": {"troll_hide": 1}, "item": "leather", "count": 4, "xp": 24.0},
	{"id": "wool_from_wraith", "profession": "salvaging", "level": 20, "inputs": {"wraith_cloth": 2}, "item": "wool", "count": 1, "xp": 26.0},
	{"id": "dust_from_bone", "profession": "salvaging", "level": 25, "inputs": {"bone": 5}, "item": "enchanted_dust", "count": 1, "xp": 30.0},
	{"id": "essence_from_husk", "profession": "salvaging", "level": 30, "inputs": {"husk_fragment": 6}, "item": "essence", "count": 1, "xp": 36.0},
	{"id": "gold_from_sigil", "profession": "salvaging", "level": 35, "inputs": {"cultist_sigil": 3}, "item": "gold_ingot", "count": 1, "xp": 42.0},
	{"id": "dust_from_stone_heart", "profession": "salvaging", "level": 45, "inputs": {"stone_heart": 1}, "item": "enchanted_dust", "count": 3, "xp": 55.0},
	{"id": "essence_from_horn", "profession": "salvaging", "level": 50, "inputs": {"fiend_horn": 1}, "item": "essence", "count": 2, "xp": 60.0},
	{"id": "void_crystal_from_shards", "profession": "salvaging", "level": 70, "inputs": {"void_shard": 4}, "item": "void_crystal", "count": 1, "xp": 90.0},
	{"id": "void_shards_from_rift", "profession": "salvaging", "level": 90, "inputs": {"rift_shard": 1}, "item": "void_shard", "count": 2, "xp": 115.0},
	{"id": "heartstone_from_shard", "profession": "salvaging", "level": 120, "inputs": {"heart_shard": 1}, "item": "heartstone", "count": 3, "xp": 170.0},
	# --- master crafts: only a profession followed that far can make these
	{"id": "philosophers_draught", "profession": "alchemy", "level": 150, "trade": "alchemist", "trade_level": 50, "inputs": {"void_crystal": 1, "sunroot": 2, "essence": 3, "heartblood": 1}, "item": "philosophers_draught", "count": 1, "xp": 320.0},
	{"id": "star_charm", "profession": "enchanting", "level": 175, "trade": "alchemist", "trade_level": 60, "inputs": {"heart_shard": 1, "void_crystal": 2, "gold_ingot": 3}, "item": "star_charm", "count": 1, "xp": 400.0},
	{"id": "elixir_of_life", "profession": "alchemy", "level": 225, "trade": "alchemist", "trade_level": 75, "inputs": {"heart_shard": 2, "heartblood": 3, "sunroot": 2, "void_bloom": 2}, "item": "elixir_of_life", "count": 1, "xp": 600.0},
	{"id": "ironhide_tonic", "profession": "alchemy", "level": 100, "trade": "guard", "trade_level": 50, "inputs": {"troll_hide": 1, "stone_heart": 1, "bloodcap": 2}, "item": "ironhide_tonic", "count": 1, "xp": 200.0},
	{"id": "verdant_elixir", "profession": "alchemy", "level": 120, "trade": "herbalist", "trade_level": 50, "inputs": {"healing_herb": 6, "sunroot": 1, "frost_lily": 2}, "item": "verdant_elixir", "count": 1, "xp": 230.0},
	{"id": "heroes_banquet", "profession": "cooking", "level": 150, "trade": "cook", "trade_level": 50, "inputs": {"eel": 2, "salmon": 2, "bread": 2, "pumpkin": 1}, "item": "heroes_banquet", "count": 1, "xp": 300.0},
	{"id": "anglers_feast", "profession": "cooking", "level": 120, "trade": "fisher", "trade_level": 50, "inputs": {"pike": 2, "eel": 2, "salmon": 2}, "item": "anglers_feast", "count": 1, "xp": 240.0},
	{"id": "farmers_feast", "profession": "cooking", "level": 100, "trade": "farmer", "trade_level": 50, "inputs": {"wheat": 4, "pumpkin": 2, "carrot": 2, "potato": 2}, "item": "farmers_feast", "count": 1, "xp": 210.0},
	{"id": "trophy_charm", "profession": "enchanting", "level": 90, "trade": "hunter", "trade_level": 50, "inputs": {"claw": 5, "boar_tusk": 3, "gold_ingot": 2}, "item": "trophy_charm", "count": 1, "xp": 200.0},
	{"id": "miners_smelt", "profession": "blacksmithing", "level": 100, "trade": "miner", "trade_level": 50, "inputs": {"heartstone": 1}, "item": "heartstone_ingot", "count": 2, "xp": 120.0},
	{"id": "spiritwood_from_heartwood", "profession": "building", "level": 80, "trade": "woodcutter", "trade_level": 50, "inputs": {"heartwood": 1}, "item": "spiritwood", "count": 4, "xp": 110.0},
	{"id": "fine_goods", "profession": "building", "level": 100, "trade": "merchant", "trade_level": 50, "inputs": {"gold_ingot": 1, "silver_ingot": 2, "spider_silk": 3, "wool": 3}, "item": "fine_goods", "count": 1, "xp": 200.0},
	{"id": "craftsmans_reclamation", "profession": "salvaging", "level": 150, "trade": "craftsman", "trade_level": 50, "inputs": {"rift_shard": 3, "enchanted_dust": 10}, "item": "heart_shard", "count": 1, "xp": 260.0},
	# --- connected crafts: one system's drops, more than one skill, and a
	# village workshop (see Workshops)
	{"id": "tempering_oil", "profession": "alchemy", "level": 150, "workshop": "lab", "workshop_level": 1, "inputs": {"glowfin": 1, "ember_core": 1, "essence": 2}, "item": "tempering_oil", "count": 2, "xp": 300.0},
	{"id": "stormfin_tonic", "profession": "alchemy", "level": 100, "workshop": "lab", "workshop_level": 1, "inputs": {"stormscale": 1, "rimefin": 1, "feather": 2}, "item": "stormfin_tonic", "count": 2, "xp": 200.0},
	{"id": "deepwater_draught", "profession": "alchemy", "level": 120, "workshop": "lab", "workshop_level": 1, "inputs": {"abyssal_angler": 1, "blindfish": 1, "mana_flower": 3}, "item": "deepwater_draught", "count": 2, "xp": 240.0},
	{"id": "moonblood_elixir", "profession": "alchemy", "level": 140, "workshop": "lab", "workshop_level": 2, "inputs": {"blood_koi": 1, "moonblood_shard": 2, "bloodcap": 2}, "item": "moonblood_elixir", "count": 2, "xp": 290.0},
	{"id": "moonblood_collar", "profession": "blacksmithing", "level": 170, "also": {"enchanting": 120}, "workshop": "stable", "workshop_level": 1, "inputs": {"moonblood_shard": 6, "leather": 10, "silver_ingot": 4}, "item": "moonblood_collar", "count": 1, "xp": 360.0},
	{"id": "tidecaller_charm", "profession": "enchanting", "level": 160, "also": {"alchemy": 100}, "workshop": "stable", "workshop_level": 2, "inputs": {"moonfish": 2, "abyssal_angler": 1, "essence": 4, "gold_ingot": 2}, "item": "tidecaller_charm", "count": 1, "xp": 360.0},
	{"id": "eclipse_saddle", "profession": "building", "level": 180, "also": {"enchanting": 100}, "workshop": "stable", "workshop_level": 2, "inputs": {"moonblood_shard": 10, "spiritwood": 8, "leather": 20, "heartwood": 1}, "item": "eclipse_saddle", "count": 1, "xp": 380.0},
	{"id": "heartforged_barding", "profession": "blacksmithing", "level": 220, "also": {"enchanting": 150}, "workshop": "stable", "workshop_level": 3, "inputs": {"heartstone_ingot": 10, "boss_trophy": 2, "moonblood_shard": 12, "leather": 20}, "item": "heartforged_barding", "count": 1, "xp": 520.0},
]

static var _recipes: Array[Dictionary] = []


static func all() -> Array[Dictionary]:
	if _recipes.is_empty():
		_build()
	return _recipes


static func for_profession(profession: String) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for recipe in all():
		if recipe["profession"] == profession:
			result.append(recipe)
	result.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a["level"] < b["level"])
	return result


static func find(id: String) -> Dictionary:
	for recipe in all():
		if recipe["id"] == id:
			return recipe
	return {}


## Name shown for a recipe: what it makes.
static func display_name(recipe: Dictionary) -> String:
	if recipe.has("prefix"):
		var plain := recipe.duplicate()
		plain.erase("prefix")
		return "%s %s" % [recipe["prefix"], display_name(plain)]
	if recipe.has("equipment"):
		var def: Dictionary = ItemDB.ITEMS[recipe["equipment"]]
		if def.has("set"):
			return "%s %s" % [ItemDB.ITEM_SETS[def["set"]]["name"], def["name"]]
		if not def.get("tiered", false):
			return def["name"]
		return "%s %s" % [ItemDB.tier_name(recipe["item_level"]), def["name"]]
	var name: String = ItemDB.ITEMS[recipe["item"]]["name"]
	return name if recipe["count"] == 1 else "%s x%d" % [name, recipe["count"]]


static func _build() -> void:
	for recipe in HAND_WRITTEN:
		_recipes.append(recipe)
	for tier_level: int in ItemDB.TIER_INGOTS:
		# Ingots are smelted in a furnace (see Furnace), one ore to one ingot.
		var ingot: String = ItemDB.TIER_INGOTS[tier_level]
		for base: String in FORGEABLE:
			var cost: Array = FORGEABLE[base]
			var gear_inputs := {ingot: cost[0]}
			if cost[1] > 0:
				gear_inputs[TIER_WOOD[tier_level]] = cost[1]
			_recipes.append({"id": "%s_%d" % [base, tier_level], "profession": "blacksmithing", "level": tier_level,
				"inputs": gear_inputs, "equipment": base, "item_level": tier_level, "xp": (20.0 + tier_level * 3.0) * cost[0] / 3.0})
	# Past level 100 a smith forges finer heartstone (anyone), and a master
	# Smith signs work of their own: the finest gear made by hand.
	for base: String in FORGEABLE:
		var cost: Array = FORGEABLE[base]
		var finest := {"heartstone_ingot": cost[0] + 1}
		if cost[1] > 0:
			finest["spiritwood"] = cost[1]
		var exquisite := finest.duplicate()
		exquisite["void_crystal"] = 1
		_recipes.append({"id": "fine_%s" % base, "profession": "blacksmithing", "level": 125, "inputs": finest,
			"equipment": base, "item_level": 100, "xp": (330.0 + 90.0) * cost[0] / 3.0, "quality_bonus": 0.1, "prefix": "Fine"})
		_recipes.append({"id": "exquisite_%s" % base, "profession": "blacksmithing", "level": 200, "inputs": exquisite,
			"equipment": base, "item_level": 100, "xp": (330.0 + 250.0) * cost[0] / 3.0, "quality_bonus": 0.2, "prefix": "Exquisite"})
		var signed := exquisite.duplicate()
		signed["heart_shard"] = 1
		_recipes.append({"id": "signed_%s" % base, "profession": "blacksmithing", "level": 160, "trade": "smith", "trade_level": 50,
			"inputs": signed, "equipment": base, "item_level": 100, "xp": (330.0 + 200.0) * cost[0] / 3.0, "quality_bonus": 0.35, "signed": true, "prefix": "Signed"})
		# Runeforged: a Smith's best work quenched in an Alchemist's oil and
		# finished with an Enchanter's rune, at a Heart Forge.
		var runeforged := {"heartstone_ingot": cost[0] + 2, "void_crystal": 1, "rune_blood": 1, "tempering_oil": 1, "boss_trophy": 1}
		if cost[1] > 0:
			runeforged["spiritwood"] = cost[1]
		_recipes.append({"id": "runeforged_%s" % base, "profession": "blacksmithing", "level": 220, "also": {"enchanting": 160},
			"workshop": "forge", "workshop_level": 3, "inputs": runeforged, "equipment": base, "item_level": 100,
			"xp": (330.0 + 320.0) * cost[0] / 3.0, "quality_bonus": 0.45, "signed": true, "prefix": "Runeforged"})
	for tool: Array in TOOL_TIERS:
		for kind: String in ["pickaxe", "hatchet"]:
			var id := "%s_%s" % [tool[0], kind]
			_recipes.append({"id": id, "profession": "blacksmithing", "level": tool[1],
				"inputs": {tool[2]: 3, tool[3]: 2, "stone": 1}, "item": id, "count": 1, "xp": 30.0 + tool[1] * 3.0})
