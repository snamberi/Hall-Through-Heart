class_name Flora
extends RefCounted
## What grows where: trees, bushes, ground cover, and wildlife for each kind
## of terrain, and the sprite sheets they come from (tools/generate_flora.py).

const T := TerrainTiles.Type
const TALL: Texture2D = preload("res://assets/sprites/flora_tall.png")
const SMALL: Texture2D = preload("res://assets/sprites/flora_small.png")
const TALL_SIZE := Vector2(64, 96)
## The grand trees (tools/generate_trees.py): larger, on a sheet of their own.
const GRAND: Texture2D = preload("res://assets/sprites/flora_grand.png")
const GRAND_SIZE := Vector2(96, 128)
const SMALL_SIZE := Vector2(32, 32)
## Tall sheet indices.
enum Tall { OAK, OAK_2, DEAD, PINE, SNOW_PINE, THORN, CRIMSON, MUSHROOM, BONE, CHARRED, CRYSTAL, SALT, WILLOW, CACTUS,
	BUSH, BERRY_BUSH, SNOW_BUSH, THORN_BUSH, DRY_SHRUB, FUNGAL_BUSH,
	BROAD_OAK, TALL_OAK, SLENDER_PINE, SLENDER_SNOW_PINE, SQUAT_PINE, AUTUMN_OAK, CHERRY, RED_MAPLE,
	GREAT_OAK, BIRCH, APPLE, BEECH, GREAT_WILLOW, CYPRESS, GREAT_FIR, GREAT_SNOW_FIR, MOUNTAIN_PINE, PALM,
	BLOODWOOD, THORNWOOD, SPORE_TREE, ASH_HUSK, FALLEN_LOG,
	DUSK_FIR, DUSK_TALL_FIR, DUSK_LEAFY, DUSK_CRIMSON, DUSK_OLD_CRIMSON, DUSK_GNARL, DUSK_GNARL_RIGHT,
	DUSK_GNARL_SMALL, DUSK_GNARL_TALL, DUSK_STUMP, DUSK_OLD_STUMP, DUSK_MOSSY_STUMP, DUSK_STONE, DUSK_FLAT_STONE,
	DUSK_PILLAR }
## The dusk forest pictures (assets/sprites/dusk/, drawn by hand in Pixelorama to
## match docs/style/target.png), each a picture of its own rather than a sheet cell,
## standing on its bottom edge. They do not sway (no sway frames) and give no wood.
const DUSK := {
	Tall.DUSK_FIR: preload("res://assets/sprites/dusk/fir_a.png"),
	Tall.DUSK_TALL_FIR: preload("res://assets/sprites/dusk/fir_b.png"),
	Tall.DUSK_LEAFY: preload("res://assets/sprites/dusk/leafy.png"),
	Tall.DUSK_CRIMSON: preload("res://assets/sprites/dusk/crimson_r.png"),
	Tall.DUSK_OLD_CRIMSON: preload("res://assets/sprites/dusk/crimson_l.png"),
	Tall.DUSK_GNARL: preload("res://assets/sprites/dusk/gnarl_l.png"),
	Tall.DUSK_GNARL_RIGHT: preload("res://assets/sprites/dusk/gnarl_r.png"),
	Tall.DUSK_GNARL_SMALL: preload("res://assets/sprites/dusk/gnarl_s1.png"),
	Tall.DUSK_GNARL_TALL: preload("res://assets/sprites/dusk/gnarl_s2.png"),
	Tall.DUSK_STUMP: preload("res://assets/sprites/dusk/stump_a.png"),
	Tall.DUSK_OLD_STUMP: preload("res://assets/sprites/dusk/stump_b.png"),
	Tall.DUSK_MOSSY_STUMP: preload("res://assets/sprites/dusk/stump_plant.png"),
	Tall.DUSK_STONE: preload("res://assets/sprites/dusk/stone_a.png"),
	Tall.DUSK_FLAT_STONE: preload("res://assets/sprites/dusk/stone_b.png"),
	Tall.DUSK_PILLAR: preload("res://assets/sprites/dusk/stone_pillar.png"),
}
## Rows of grass and roots under a dusk picture's foot, below where it stands.
const DUSK_FOOT := 3
## The first index on the grand sheet.
const FIRST_GRAND := Tall.GREAT_OAK
## Tall things that are not trees at all (a bone, a cactus, a crystal, a
## salt pillar, a giant mushroom): they stand still in the wind, are never
## taken for trees and leave no stump.
const NOT_TREES: Array[int] = [Tall.MUSHROOM, Tall.BONE, Tall.CRYSTAL, Tall.SALT, Tall.CACTUS,
	Tall.DUSK_STUMP, Tall.DUSK_OLD_STUMP, Tall.DUSK_MOSSY_STUMP, Tall.DUSK_STONE, Tall.DUSK_FLAT_STONE, Tall.DUSK_PILLAR]
## Trees that give wood when chopped; the rest are scenery.
const WOODEN: Array[int] = [Tall.OAK, Tall.OAK_2, Tall.DEAD, Tall.PINE, Tall.SNOW_PINE, Tall.THORN, Tall.CRIMSON, Tall.CHARRED, Tall.WILLOW,
	Tall.BROAD_OAK, Tall.TALL_OAK, Tall.SLENDER_PINE, Tall.SLENDER_SNOW_PINE, Tall.SQUAT_PINE, Tall.AUTUMN_OAK, Tall.CHERRY, Tall.RED_MAPLE,
	Tall.GREAT_OAK, Tall.BIRCH, Tall.APPLE, Tall.BEECH, Tall.GREAT_WILLOW, Tall.CYPRESS, Tall.GREAT_FIR, Tall.GREAT_SNOW_FIR,
	Tall.MOUNTAIN_PINE, Tall.PALM, Tall.BLOODWOOD, Tall.THORNWOOD, Tall.ASH_HUSK]

## Per terrain:
##   "trees"   tall sheet indices for trees, picked at random
##   "bushes"  tall sheet indices for bushes
##   "ground"  small sheet indices for ground cover
##   "forest"  how thick woods grow where the forest noise allows (0 = never)
##   "cover"   how much ground cover per tile
##   "critters" kinds of wildlife (see Critter)
##   "logs"    fallen trunks lie about in its woods
const BIOMES := {
	T.DEAD_GRASS: {"logs": true, "decals": [42, 46, 51, 45], "trees": [Tall.OAK, Tall.OAK_2, Tall.DEAD, Tall.BROAD_OAK, Tall.AUTUMN_OAK, Tall.AUTUMN_OAK, Tall.RED_MAPLE, Tall.GREAT_OAK, Tall.APPLE, Tall.BIRCH, Tall.DUSK_GNARL, Tall.DUSK_GNARL_SMALL, Tall.DUSK_GNARL_TALL], "bushes": [Tall.BUSH, Tall.BERRY_BUSH, Tall.DRY_SHRUB, Tall.DUSK_STUMP, Tall.DUSK_OLD_STUMP], "ground": [0, 4, 6, 7, 9, 9, 13, 34, 35, 40, 52, 57, 56], "forest": 0.32, "cover": 0.55, "critters": ["rabbit", "bird", "butterfly"]},
	T.DARK_GRASS: {"logs": true, "decals": [44, 45, 45, 50, 43], "trees": [Tall.OAK, Tall.OAK_2, Tall.OAK, Tall.BROAD_OAK, Tall.TALL_OAK, Tall.TALL_OAK, Tall.CHERRY, Tall.AUTUMN_OAK, Tall.GREAT_OAK, Tall.GREAT_OAK, Tall.BEECH, Tall.BIRCH, Tall.APPLE, Tall.DUSK_FIR, Tall.DUSK_FIR, Tall.DUSK_TALL_FIR, Tall.DUSK_TALL_FIR, Tall.DUSK_LEAFY, Tall.DUSK_LEAFY, Tall.DUSK_CRIMSON, Tall.DUSK_OLD_CRIMSON, Tall.DUSK_GNARL, Tall.DUSK_GNARL_RIGHT, Tall.DUSK_GNARL_SMALL, Tall.DUSK_GNARL_TALL], "bushes": [Tall.BUSH, Tall.BERRY_BUSH, Tall.BUSH, Tall.DUSK_STUMP, Tall.DUSK_OLD_STUMP, Tall.DUSK_MOSSY_STUMP, Tall.DUSK_STONE, Tall.DUSK_FLAT_STONE, Tall.DUSK_PILLAR], "ground": [0, 1, 2, 3, 6, 7, 8, 11, 31, 32, 33, 35, 36, 52, 52, 55, 56, 58], "forest": 0.55, "cover": 0.7, "critters": ["rabbit", "bird", "butterfly"]},
	T.BOG: {"logs": true, "decals": [43, 43, 50, 44], "trees": [Tall.WILLOW, Tall.DEAD, Tall.GREAT_WILLOW, Tall.CYPRESS, Tall.CYPRESS], "bushes": [Tall.BUSH], "ground": [8, 8, 11, 6, 2, 39, 39, 54, 54, 52], "forest": 0.3, "cover": 0.55, "critters": ["frog", "bird"]},
	T.MUD: {"decals": [43, 51, 42, 46], "trees": [Tall.DEAD, Tall.CYPRESS], "bushes": [Tall.DRY_SHRUB], "ground": [13, 9, 8], "forest": 0.08, "cover": 0.3, "critters": ["frog"]},
	T.ASH: {"decals": [49, 49, 42, 46], "trees": [Tall.CHARRED, Tall.DEAD, Tall.ASH_HUSK, Tall.ASH_HUSK], "bushes": [Tall.DRY_SHRUB], "ground": [13, 13, 17, 9, 14], "forest": 0.12, "cover": 0.3, "critters": []},
	T.SNOW: {"decals": [48, 48, 51, 46], "trees": [Tall.SNOW_PINE, Tall.SLENDER_SNOW_PINE, Tall.GREAT_SNOW_FIR, Tall.GREAT_SNOW_FIR], "bushes": [Tall.SNOW_BUSH], "ground": [10, 10, 13, 24, 37, 53], "forest": 0.2, "cover": 0.3, "critters": ["rabbit"]},
	T.FROSTPINE: {"logs": true, "decals": [48, 45, 44], "trees": [Tall.SNOW_PINE, Tall.PINE, Tall.SLENDER_PINE, Tall.SLENDER_SNOW_PINE, Tall.SQUAT_PINE, Tall.GREAT_FIR, Tall.GREAT_SNOW_FIR, Tall.GREAT_FIR], "bushes": [Tall.SNOW_BUSH], "ground": [10, 6, 13, 24, 37, 36, 53, 53], "forest": 0.6, "cover": 0.45, "critters": ["rabbit", "bird"]},
	T.SALT: {"decals": [42, 42, 46], "trees": [Tall.SALT], "bushes": [Tall.DRY_SHRUB], "ground": [16, 16, 13, 30], "forest": 0.06, "cover": 0.35, "critters": []},
	T.THORN: {"decals": [44, 42, 45], "trees": [Tall.THORN, Tall.DEAD, Tall.THORNWOOD, Tall.THORNWOOD], "bushes": [Tall.THORN_BUSH, Tall.THORN_BUSH], "ground": [18, 18, 9, 4, 5, 32, 57, 58], "forest": 0.38, "cover": 0.55, "critters": ["bird", "butterfly"]},
	T.CRIMSON: {"decals": [42, 44, 49], "trees": [Tall.CRIMSON, Tall.BLOODWOOD, Tall.BLOODWOOD, Tall.THORNWOOD, Tall.DUSK_CRIMSON, Tall.DUSK_OLD_CRIMSON, Tall.DUSK_CRIMSON], "bushes": [Tall.BUSH, Tall.THORN_BUSH], "ground": [19, 19, 5, 25, 1, 38, 35, 56], "forest": 0.4, "cover": 0.6, "critters": ["bird"]},
	T.FUNGAL: {"decals": [50, 43, 44], "trees": [Tall.MUSHROOM, Tall.SPORE_TREE, Tall.SPORE_TREE], "bushes": [Tall.FUNGAL_BUSH], "ground": [11, 12, 12, 26, 3, 33], "forest": 0.45, "cover": 0.65, "critters": ["frog"]},
	T.TAR: {"decals": [43, 49, 42], "trees": [Tall.DEAD, Tall.CHARRED, Tall.ASH_HUSK], "bushes": [Tall.DRY_SHRUB], "ground": [13, 17, 8], "forest": 0.1, "cover": 0.25, "critters": []},
	T.SAND: {"decals": [47, 47, 46, 51], "trees": [Tall.CACTUS, Tall.BONE, Tall.PALM, Tall.PALM], "bushes": [Tall.DRY_SHRUB], "ground": [9, 13, 17, 27, 40], "forest": 0.05, "cover": 0.25, "critters": ["rabbit"]},
	T.CINDER: {"decals": [49, 42, 46], "trees": [Tall.CHARRED, Tall.ASH_HUSK, Tall.ASH_HUSK], "bushes": [Tall.DRY_SHRUB], "ground": [14, 14, 13, 28, 41], "forest": 0.1, "cover": 0.35, "critters": []},
	T.VOIDSCAR: {"decals": [42, 49], "trees": [Tall.CRYSTAL], "bushes": [], "ground": [15, 15, 29, 13, 38], "forest": 0.12, "cover": 0.4, "critters": []},
	T.ROCK: {"decals": [46, 46, 42, 50], "trees": [Tall.PINE, Tall.SLENDER_PINE, Tall.SQUAT_PINE, Tall.MOUNTAIN_PINE, Tall.MOUNTAIN_PINE, Tall.GREAT_FIR], "bushes": [Tall.DRY_SHRUB], "ground": [13, 13, 6, 36, 33, 52], "forest": 0.18, "cover": 0.3, "critters": ["bird"]},
	T.PEAK: {"decals": [48, 46, 42], "trees": [Tall.SNOW_PINE, Tall.SLENDER_SNOW_PINE, Tall.MOUNTAIN_PINE, Tall.GREAT_SNOW_FIR], "bushes": [], "ground": [13, 10], "forest": 0.06, "cover": 0.25, "critters": []},
	T.SHALLOW_WATER: {"trees": [], "bushes": [], "ground": [8], "forest": 0.0, "cover": 0.06, "critters": []},
}


## Small sheet indices by what they are, for placing them in patterns:
## flowers grow in colonies, stones gather under cliffs, bones lie about
## ruins, mushrooms ring the trees.
const FLOWERS: Array[int] = [0, 1, 2, 3, 4, 5, 20, 21, 24, 25, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41]
const MUSHROOMS: Array[int] = [11, 12, 22, 26]
const STONES: Array[int] = [13, 14]
const BONES := 17
## Decal sheet indices: scattered pebbles, and a stain of old bones' dust.
const PEBBLE_DECAL := 46
const DUST_DECAL := 42


## How each wooden tree comes down (tools/generate_felling.py): a row per
## tree in WOODEN order, cells of FELL_SIZE with the foot at FELL_FOOT.
## Frames: FELL_TILT (three, leaning further), FELL_LYING, FELL_LOG and
## FELL_STUMP.
const FELL: Texture2D = preload("res://assets/sprites/flora_fell.png")
const FELL_SIZE := Vector2(192, 176)
const FELL_FOOT := Vector2(40, 122)
const FELL_TILT := 0
const FELL_LYING := 3
const FELL_LOG := 4
const FELL_STUMP := 5


static func fell_region(look: int, frame: int) -> Rect2:
	return Rect2(Vector2(frame, WOODEN.find(look)) * FELL_SIZE, FELL_SIZE)


## A sprite showing one felling frame of a tree, its foot at the origin
## (mirrored when the tree falls to the left).
static func fell_sprite(look: int, frame: int, mirrored: bool) -> Sprite2D:
	var sprite := Sprite2D.new()
	sprite.texture = FELL
	sprite.region_enabled = true
	sprite.region_rect = fell_region(look, frame)
	sprite.centered = false
	sprite.flip_h = mirrored
	sprite.offset = Vector2(-(FELL_SIZE.x - FELL_FOOT.x) if mirrored else -FELL_FOOT.x, -FELL_FOOT.y)
	return sprite


static func is_dusk(index: int) -> bool:
	return DUSK.has(index)


static func tall_region(index: int) -> Rect2:
	if DUSK.has(index):
		return Rect2(Vector2.ZERO, (DUSK[index] as Texture2D).get_size())
	if index >= FIRST_GRAND:
		return Rect2(Vector2((index - FIRST_GRAND) * GRAND_SIZE.x, 0), GRAND_SIZE)
	return Rect2(Vector2(index * TALL_SIZE.x, 0), TALL_SIZE)


## The sheet a tall picture is on.
static func tall_texture(index: int) -> Texture2D:
	if DUSK.has(index):
		return DUSK[index]
	return GRAND if index >= FIRST_GRAND else TALL


## How far above its spot a tall picture sits, so its foot stands there.
static func tall_offset(index: int) -> float:
	if DUSK.has(index):
		return -roundf((DUSK[index] as Texture2D).get_height() / 2.0) + DUSK_FOOT
	return -58.0 if index >= FIRST_GRAND else -42.0


static func small_region(index: int) -> Rect2:
	return Rect2(Vector2(index * SMALL_SIZE.x, 0), SMALL_SIZE)


## A small sheet picture as a texture of its own (item icons use these).
static func small_texture(index: int) -> AtlasTexture:
	var atlas := AtlasTexture.new()
	atlas.atlas = SMALL
	atlas.region = small_region(index)
	return atlas


## The tree that grows on a tile, for a choppable tree's look.
static func tree_for(tile: int, random: RandomNumberGenerator) -> int:
	var options: Array = BIOMES.get(tile, BIOMES[T.DEAD_GRASS])["trees"]
	var wooden := options.filter(func(index: int) -> bool: return index in WOODEN)
	return wooden[random.randi_range(0, wooden.size() - 1)] if not wooden.is_empty() else Tall.OAK
