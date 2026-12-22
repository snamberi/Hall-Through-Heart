class_name PatternArt
extends Node2D
## The look of the forty newer ability kinds (AbilityPatterns), drawn in
## whole pixels like the rest of the game's effects (AbilityFX):
##   - each kind has its own palette of four shades and a coloured outline
##     (never black), five colours at most, nudged by the ability's own tint
##   - small pixel sprites for what stands in the world or flies (a totem, a
##     turret, a straw decoy, spirit wolves, a boomerang, seeds, orbiting
##     blades, a hook, the marks over foes, the ten rune glyphs)
##   - a cast flourish of its own for every kind (cast())
##   - a picture of its own for each reaction between ailments (reaction())
##   - the Unbound flare and the rune flash on a cast
## A sprite is rows of characters: "." empty, "o" outline, "1"-"4" the
## shades light to dark, "w" a white glint.

const PX := preload("res://scripts/effects/pixel_draw.gd")

## kind -> [light, mid, dark, deep, outline]
const LOOKS := {
	"grapple": ["e8dcc0", "b89a6a", "7a6040", "4a3624", "5a3a20"],
	"rebound": ["fff6a8", "ffc840", "d87a20", "8a4210", "a04a18"],
	"rewind": ["e0f0ff", "9ac8ff", "5a7ad8", "2a3a8a", "3a3a9a"],
	"slide": ["f0e6d0", "c8b088", "8a7250", "54442e", "6a5434"],
	"vault": ["ffffff", "d8f0ff", "8ab8e0", "4a6a9a", "4a5a9a"],
	"tether": ["ffe0e0", "e88a8a", "a84a5a", "5a2032", "7a2a3a"],
	"ember_trail": ["fff2a0", "ffb030", "e8501e", "8a2414", "a03018"],
	"well": ["e8c8ff", "9a5ae8", "4a2490", "1a0c3a", "5a2aa0"],
	"mirror": ["ffffff", "e0f4ff", "a0d0f0", "5a8ab8", "4a7aaa"],
	"quicksand": ["f0dca0", "d0aa60", "9a7a3a", "5a4420", "7a5a28"],
	"bubble": ["ffffff", "c8f0ff", "7ac8e8", "3a7aa8", "3a6a9a"],
	"rune_loop": ["fff8d0", "f0d070", "c09030", "7a5418", "9a6a1a"],
	"totem": ["d8f4ff", "7ad0ff", "6a5440", "3a2c20", "2a4a7a"],
	"boomerang": ["f8f0e0", "d0b080", "9a7048", "5a3e24", "6a4a2a"],
	"ricochet": ["ffffff", "c8b0ff", "8a6ae8", "4a3aa0", "5a4ab0"],
	"charged": ["ffffff", "fff0a0", "f0b840", "a06a18", "b07a20"],
	"seeds": ["e8ffc8", "9ae870", "4ab040", "2a6a24", "3a7a2a"],
	"beam": ["ffffff", "fff8c8", "ffd060", "d08a20", "e09a30"],
	"orbit": ["ffffff", "d0e0ff", "8aa0e8", "4a58a8", "5a68b8"],
	"decoy": ["f0e0a0", "d0b060", "a07a38", "5a4020", "7a5428"],
	"clone": ["e8d8ff", "a88ae8", "6a4ab0", "2a1a5a", "4a2a8a"],
	"turret": ["e8d8b8", "b09068", "7a5a3a", "3e2e1e", "5a3a1e"],
	"possess": ["e0fff0", "8af0c0", "3aa880", "1a5a44", "2a7a5a"],
	"pack": ["ffffff", "d0f8e8", "7ad8c0", "3a8a7a", "3a7a8a"],
	"rhythm": ["ffe0e8", "ff7a9a", "d82a5a", "7a1030", "a01a40"],
	"charge_bank": ["e8fbff", "8ae0ff", "3a9ad8", "1a4a8a", "2a5aa0"],
	"reaper": ["f0f0f0", "b8b8c8", "6a5a7a", "2a1e32", "5a1a2a"],
	"mix": ["ffffff", "ffb070", "70c8ff", "6a4a8a", "6a3a7a"],
	"three_step": ["ffffff", "ffe8b0", "e0a050", "8a5020", "9a5a20"],
	"launch": ["ffffff", "f0e8d0", "c0a878", "6a5a3a", "8a6a3a"],
	"riposte": ["ffffff", "e8f0ff", "a8b8d0", "5a6a88", "6a7a9a"],
	"soak": ["e8fff8", "8af0d8", "3ab8a0", "1a6a5a", "2a7a6a"],
	"thorns": ["e8ffb0", "a8d860", "5a8a2a", "2a4a18", "6a2a1a"],
	"last_stand": ["fff0c0", "ff9a4a", "d83a2a", "6a1414", "9a2010"],
	"catch": ["ffffff", "f0e0c8", "c8a888", "7a5a48", "8a5a4a"],
	"magnet": ["ffffff", "ff8a8a", "d83a3a", "5a6a8a", "7a2a2a"],
	"detonate": ["fff0d0", "ff9a5a", "d83a2a", "5a1a14", "8a1a10"],
	"steal": ["fff8d0", "f0d060", "8a6ad8", "3a2a7a", "5a3a9a"],
	"weak_point": ["ffffff", "fff07a", "f0a020", "8a4a10", "a05a10"],
	"twincast": ["ffffff", "ffd0e8", "c88ae8", "5a3aa0", "7a3aa0"],
	# The swords' own twists (SwordTwists, TwistArt).
	"searing_wake": ["fff4b0", "ffb040", "f0581e", "8a2010", "b03414"],
	"rime_freeze": ["ffffff", "d0f4ff", "8ad4f4", "3a8ac8", "3a7ab8"],
	"night_cut": ["f0e0ff", "b48aff", "6a3ac8", "241048", "4a2490"],
	"thunder_call": ["ffffff", "fff6a0", "8ad8ff", "3a6ad8", "3a5ac0"],
	"iaido": ["ffffff", "f0f4ff", "c0c8e0", "6a7090", "5a6088"],
	"nine_cuts": ["fffbe8", "ffe08a", "e0a040", "8a5a20", "9a6a24"],
	"moon": ["ffffff", "e8eeff", "b8c4e8", "6a78a8", "5a68a0"],
	"kingsfall": ["fff8d8", "ffd860", "d89a2a", "7a4a14", "8a5a18"],
	"petals": ["fff0f6", "ffb0cc", "f07aa0", "a0405a", "b0486a"],
	"kings_beat": ["fffbe8", "ffd0e0", "c890f0", "6a40a0", "7a4ab0"],
	"pulse": ["ffd8dc", "ff6a7a", "d01a3a", "5a0a1a", "8a1428"],
	"storm_nodes": ["ffffff", "f4fca0", "7ad4ff", "2a5ad0", "3a4ab8"],
	"oath_echo": ["ffffff", "fff0b0", "e8c060", "8a6a2a", "9a7a2a"],
	"fuse": ["fff2a0", "ffb030", "e8501e", "5a8a2a", "8a2414"],
	"shatter_dance": ["ffffff", "c0f0ff", "6ac0f0", "2a6aa8", "2a5a9a"],
	"sentence": ["f8f0f0", "c8b8c0", "7a5a6a", "2a1420", "6a1a28"],
	"pyre": ["fff8c0", "ffd040", "ff7a1e", "a02a10", "c03a14"],
}

## The reactions between ailments, each its own picture.
const REACTION_LOOKS := {
	"Steam": ["ffffff", "e8eef4", "b8c4d0", "7a8898", "6a7a8a"],
	"Combust": ["fff2a0", "ffb030", "e8501e", "6a3a8a", "8a2414"],
	"Shatter": ["ffffff", "b8f0ff", "5ab8e8", "2a6aa8", "2a5a9a"],
	"Fester": ["e8ffb0", "a8e050", "6a9a2a", "8a1a2a", "4a5a14"],
	"Brittle": ["ffffff", "d0e0f0", "8aa0b8", "4a5a6a", "3a5a7a"],
	"Cauterize": ["fff0c0", "ffa040", "d8402a", "5a1a14", "7a2a14"],
}

## Glyphs of the ten runes, and their colours.
const RUNE_LOOKS := {
	"pull": ["e0f0ff", "9ab8ff", "5a6ad8", "2a2a8a", "3a3a9a"],
	"ember": ["fff2a0", "ffb030", "e8501e", "8a2414", "a03018"],
	"frost": ["ffffff", "b8f0ff", "5ab8e8", "2a6aa8", "2a5a9a"],
	"venom": ["e0ffc0", "8af06a", "3aa83a", "1a5a20", "2a6a2a"],
	"thunder": ["ffffff", "fff27a", "7ad0ff", "3a6ad0", "4a5ab0"],
	"spark": ["ffffff", "fff8c0", "f0d060", "a07a20", "b08a20"],
	"leech": ["ffd0d8", "ff6a7a", "c01a3a", "5a0a1a", "8a1428"],
	"trail": ["fff2a0", "f0a040", "a05a20", "5a2a10", "7a3a14"],
	"haste": ["ffffff", "d8fff0", "7ae8c0", "2a8a6a", "3a7a6a"],
	"echo": ["f0e0ff", "c8a8ff", "8a6ae8", "3a2a8a", "5a3aa0"],
}

const SPRITES := {
	"hook": [
		"..ooo..",
		"..o1o..",
		"..o2o..",
		"o.o2o..",
		"oo.o2o.",
		"o2o.o2o",
		".o23w3o",
		"..oooo.",
	],
	"totem": [
		"...ooo...",
		"..o1w1o..",
		".o11w11o.",
		"..o111o..",
		"...ooo...",
		"..o333o..",
		".o3w3w3o.",
		".o33333o.",
		".oo434oo.",
		"..o333o..",
		"..o343o..",
		".o33333o.",
		".o3w3w3o.",
		".o34443o.",
		"..o333o..",
		"..o343o..",
		"..o333o..",
		".o44444o.",
		"ooooooooo",
	],
	"turret": [
		"o...........o",
		"o1oooooooo..o",
		".o1222222wo1o",
		"..o333333oo1o",
		"...ooo3ooo.o.",
		"....o3o......",
		"...o343o.....",
		"..o3o.o3o....",
		".o3o...o3o...",
		"ooo.....ooo..",
	],
	"decoy": [
		"....ooo....",
		"...o121o...",
		"...o1w1o...",
		"...o111o...",
		"....o2o....",
		"oooo222oooo",
		"o11122211o.",
		"oooo222oooo",
		"...o222o...",
		"...o232o...",
		"...o222o...",
		"...o232o...",
		"....o3o....",
		"....o4o....",
		"....o4o....",
		"...o444o...",
		"..ooooooo..",
	],
	"wolf_a": [
		"........oo..",
		"o......o12o.",
		"oo.oooo1w1o.",
		".oo1111111oo",
		"..o222222oo.",
		"..o2o..o2o..",
		".o2o....o2o.",
		".oo......oo.",
	],
	"wolf_b": [
		"........oo..",
		".......o12o.",
		"o..oooo1w1o.",
		"oo11111111oo",
		".o222222oo..",
		"..o2oo2o....",
		"...o22o.....",
		"...oooo.....",
	],
	"boomerang": [
		"ooo......",
		"o1wo.....",
		"o12o.....",
		".o12o....",
		".o123o...",
		"..o2233oo",
		"...o3322o",
		"....oo1wo",
		"......ooo",
	],
	"seed": [
		"...o...",
		"..o1o..",
		".oo2oo.",
		"o12w21o",
		"o12221o",
		"o13331o",
		".o333o.",
		"..ooo..",
	],
	"blade": [
		"..ooo..",
		".o1wo..",
		"o12o...",
		"o23o...",
		"o23o...",
		".o32o..",
		"..ooo..",
	],
	"heart": [
		".oo.oo.",
		"o1woo1o",
		"o12221o",
		"o22223o",
		".o233o.",
		"..o3o..",
		"...o...",
	],
	"eye": [
		"...ooooo...",
		".oo11111oo.",
		"o112ooo211o",
		"o12o3w3o21o",
		"o112ooo211o",
		".oo11111oo.",
		"...ooooo...",
	],
	"hourglass": [
		"ooooooo",
		"o11111o",
		".o222o.",
		"..o3o..",
		"..o1o..",
		".o232o.",
		"o33333o",
		"ooooooo",
	],
	"hand": [
		"...o.o...",
		"..o1o1o..",
		".oo1o1oo.",
		"o1o1o1o1o",
		"o1111111o",
		"o1222221o",
		".o22222o.",
		"..o333o..",
		"..o333o..",
		"..ooooo..",
	],
	"magnet": [
		"ooo...ooo",
		"o1o...o4o",
		"o1o...o4o",
		"o2o...o3o",
		"o2oooo3o.",
		".o22333o.",
		"..ooooo..",
	],
	"scythe": [
		"....oooooo..",
		"..oo11111woo",
		".o1122oooo..",
		"o12oo..oo...",
		"o2o...o4o...",
		"oo...o4o....",
		"....o4o.....",
		"...o4o......",
		"..o4o.......",
		".o4o........",
		"oo..........",
	],
	"shield": [
		"...ooooo...",
		"..o11111o..",
		".o1w1111o..",
		"o11122111o.",
		"o12222221o.",
		"o12233221o.",
		".o123321o..",
		"..o1221o...",
		"...o11o....",
		"....oo.....",
	],
	"banner": [
		"o......",
		"oooooo.",
		"o1w11o.",
		"o1221o.",
		"o1221o.",
		"o1331o.",
		"o1oo1o.",
		"oo..oo.",
		"o......",
		"o......",
		"o......",
		"oo.....",
	],
	"crosshair": [
		"...o...",
		"..o1o..",
		".o2.2o.",
		"o1.w.1o",
		".o2.2o.",
		"..o1o..",
		"...o...",
	],
	"paw": [
		"o.o.o",
		".....",
		".ooo.",
		"o121o",
		".ooo.",
	],
	"thorn": [
		"..o..",
		".o1o.",
		".o2o.",
		"o232o",
		"o333o",
	],
	"mirror_shard": [
		".ooo.",
		"o1w1o",
		"o122o",
		".o3o.",
		"..o..",
	],
	"pip": [
		".o.",
		"o1o",
		".o.",
	],
	"numeral_1": ["o", "1", "1", "1", "o"],
	"numeral_2": ["o.o", "1.1", "1.1", "1.1", "o.o"],
	"numeral_3": ["o.o.o", "1.1.1", "1.1.1", "1.1.1", "o.o.o"],
	"arrow_up": [
		"...o...",
		"..o1o..",
		".o1w1o.",
		"o11211o",
		"..o2o..",
		"..o2o..",
		"..ooo..",
	],
	# --- marks over foes
	"mark_primed": [
		"..ooo..",
		".o1w1o.",
		"o1o.o1o",
		"o1...1o",
		"o1o.o1o",
		".o111o.",
		"..ooo..",
	],
	"mark_detonate": [
		"...o...",
		"..o1o..",
		".o121o.",
		"o12w21o",
		".o121o.",
		"..o1o..",
		"...o...",
	],
	"mark_hunt": [
		"o..o..o",
		"o1.o1.o",
		".o1.o1o",
		".o2.o2.",
		"..o2.o2",
		"..o.o.o",
	],
	"mark_seed": [
		"..o.o..",
		".o1o1o.",
		"..o2o..",
		".o232o.",
		".o333o.",
		"..ooo..",
	],
	"mark_exposed": [
		"o.....o",
		".o1.1o.",
		"..o2o..",
		".o1.1o.",
		"o.....o",
	],
	"mark_aloft": [
		"...o...",
		"..o1o..",
		".o1w1o.",
		"o12221o",
		"..o2o..",
	],
	# --- runes
	"rune_pull": [
		"o.....o",
		".o1..o.",
		"..o1o..",
		"...w...",
		"..o1o..",
		".o1..o.",
		"o.....o",
	],
	"rune_ember": [
		"...o...",
		"..o1o..",
		"..o1o.o",
		".o121o.",
		"o12w21o",
		"o12321o",
		".ooooo.",
	],
	"rune_frost": [
		"o..o..o",
		".o.1.o.",
		"..o1o..",
		"o11w11o",
		"..o1o..",
		".o.1.o.",
		"o..o..o",
	],
	"rune_venom": [
		"...o...",
		"..o1o..",
		".o121o.",
		"o12221o",
		"o12w21o",
		".o232o.",
		"..ooo..",
	],
	"rune_thunder": [
		"..ooo..",
		"..o1o..",
		".o1o...",
		"o1w1oo.",
		".oo21o.",
		"...o1..",
		"...o...",
	],
	"rune_spark": [
		"...o...",
		"..o1o..",
		"oo121oo",
		"o12w21o",
		"oo121oo",
		"..o1o..",
		"...o...",
	],
	"rune_leech": [
		"o.....o",
		"o1...1o",
		"o12.21o",
		".o2.2o.",
		"..o.o..",
		"..o3o..",
		"...o...",
	],
	"rune_trail": [
		".oo....",
		"o12o...",
		".oo..oo",
		"....o12",
		".oo..oo",
		"o12o...",
		".oo....",
	],
	"rune_haste": [
		"o..o...",
		".o1.o..",
		"..o1.o.",
		"...o1wo",
		"..o1.o.",
		".o1.o..",
		"o..o...",
	],
	"rune_echo": [
		"..ooo..",
		".o...o.",
		"o.o1o.o",
		"o.1w1.o",
		"o.o1o.o",
		".o...o.",
		"..ooo..",
	],
	# The swords' own twists (TwistArt).
	"petal": [
		"..oo.",
		".o1wo",
		"o122o",
		"o23o.",
		".oo..",
	],
	"mark_crown": [
		"o..o..o",
		"oo1o1oo",
		"o12w21o",
		"o12221o",
		"o33333o",
		"ooooooo",
	],
	"king_blade": [
		"..ooo..",
		"..o1o..",
		"..ooo..",
		"..o4o..",
		"..o4o..",
		"ooooooo",
		"o12w21o",
		"ooooooo",
		".o1w2o.",
		".o122o.",
		".o122o.",
		".o1w2o.",
		".o123o.",
		".o123o.",
		".o233o.",
		"..o3o..",
		"..o3o..",
		"...o...",
	],
	"guillotine": [
		"ooooooooooo",
		"o4o44444o4o",
		"ooooooooooo",
		"o12222223oo",
		"o1222223o..",
		"o122223o...",
		"o1w23o.....",
		"oooo.......",
	],
}


## The five colours of a kind (four shades and an outline), a little of
## the ability's own tint laid over the shades.
static func palette(kind: String, tint: Color = Color.TRANSPARENT) -> Array[Color]:
	var hexes: Array = LOOKS.get(kind, REACTION_LOOKS.get(kind, RUNE_LOOKS.get(kind, LOOKS["orbit"])))
	var out: Array[Color] = []
	for i in hexes.size():
		var c := Color(str(hexes[i]))
		if tint.a > 0.0 and i < 4:
			c = c.lerp(tint, 0.12)
		out.append(c)
	return out


static func _shade(pal: Array[Color], ch: String) -> Color:
	match ch:
		"o":
			return pal[4]
		"1":
			return pal[0]
		"2":
			return pal[1]
		"3":
			return pal[2]
		"4":
			return pal[3]
		"w":
			return Color.WHITE
	return Color.TRANSPARENT


## Draws a sprite centred on `at` (or standing on it, `stand`), flipped
## left-right if asked, `size` world pixels to each of its pixels.
static func sprite(ci: CanvasItem, name: String, at: Vector2, pal: Array[Color], alpha: float = 1.0, flip: bool = false, stand: bool = false, size: int = 1) -> void:
	var rows: Array = SPRITES.get(name, [])
	if rows.is_empty():
		return
	var tall := rows.size()
	var wide := str(rows[0]).length()
	var origin := (at - Vector2(wide * size * 0.5, tall * size if stand else tall * size * 0.5)).floor()
	for y in tall:
		var row := str(rows[y])
		for x in row.length():
			var c := _shade(pal, row[x])
			if c.a <= 0.0:
				continue
			var col := wide - 1 - x if flip else x
			ci.draw_rect(Rect2(origin + Vector2(col * size, y * size), Vector2(size, size)), Color(c, c.a * alpha))


## The same sprite turned to `angle`, still in whole pixels: every pixel
## of the turned box looks back at the sprite for its colour, so there are
## no gaps.
static func sprite_turned(ci: CanvasItem, name: String, at: Vector2, pal: Array[Color], angle: float, alpha: float = 1.0) -> void:
	var rows: Array = SPRITES.get(name, [])
	if rows.is_empty():
		return
	var tall := rows.size()
	var wide := str(rows[0]).length()
	var half := Vector2(wide, tall) * 0.5
	var reach := ceili(half.length())
	var centre := at.floor()
	var back := Transform2D(-angle, Vector2.ZERO)
	for y in range(-reach, reach + 1):
		for x in range(-reach, reach + 1):
			var source := back * Vector2(x + 0.5, y + 0.5) + half
			var sx := floori(source.x)
			var sy := floori(source.y)
			if sx < 0 or sy < 0 or sx >= wide or sy >= tall:
				continue
			var c := _shade(pal, str(rows[sy])[sx])
			if c.a > 0.0:
				ci.draw_rect(Rect2(centre + Vector2(x, y), Vector2.ONE), Color(c, c.a * alpha))


## A sprite as a texture, for the screens (a rune in the Abilities screen).
static var _textures: Dictionary = {}


static func texture(name: String, kind: String) -> Texture2D:
	var key := name + "/" + kind
	if _textures.has(key):
		return _textures[key]
	var rows: Array = SPRITES.get(name, [])
	if rows.is_empty():
		return null
	var pal := palette(kind)
	var image := Image.create(str(rows[0]).length(), rows.size(), false, Image.FORMAT_RGBA8)
	for y in rows.size():
		var row := str(rows[y])
		for x in row.length():
			image.set_pixel(x, y, _shade(pal, row[x]))
	# Three screen pixels to each of its own, so it stays crisp in a menu.
	image.resize(image.get_width() * 3, image.get_height() * 3, Image.INTERPOLATE_NEAREST)
	var made := ImageTexture.create_from_image(image)
	_textures[key] = made
	return made


## A line of whole pixels in two shades (a core and an edge), for ropes,
## chains and beams.
static func rope(ci: CanvasItem, from: Vector2, to: Vector2, pal: Array[Color], links: bool = false, alpha: float = 1.0) -> void:
	var length := from.distance_to(to)
	if length < 1.0:
		return
	var dir := (to - from) / length
	var side := dir.orthogonal().round()
	var steps := int(length)
	for k in steps:
		var p := (from + dir * k).floor()
		if links and k % 6 >= 4:
			ci.draw_rect(Rect2(p + side, Vector2.ONE), Color(pal[4], alpha))
			ci.draw_rect(Rect2(p - side, Vector2.ONE), Color(pal[4], alpha))
			continue
		ci.draw_rect(Rect2(p, Vector2.ONE), Color(pal[1] if k % 4 < 2 else pal[2], alpha))
		ci.draw_rect(Rect2(p + side, Vector2.ONE), Color(pal[4], alpha * 0.8))


# ---------------------------------------------------------- one effect

var kind := ""
## "cast", "reaction", "rune", "unbound" or "hit"
var role := "cast"
var pal: Array[Color] = []
var aim := Vector2.RIGHT
var radius := 40.0
var life := 0.6
var follow: Node2D
var _time := 0.0
var _bits: Array[Vector4] = []


## A kind's flourish as it is cast, at the caster (following them).
static func cast(parent: Node, at: Vector2, p_kind: String, tint: Color, p_aim: Vector2, follow_node: Node2D = null, reach: float = 40.0) -> void:
	_spawn(parent, at, p_kind, "cast", palette(p_kind, tint), p_aim, follow_node, reach, 0.6)


## A reaction between ailments, at the foe.
static func reaction(parent: Node, at: Vector2, name: String) -> void:
	_spawn(parent, at, name, "reaction", palette(name), Vector2.RIGHT, null, 50.0, 0.8)


## A rune's glyph flaring over the caster as the ability goes off.
static func rune(parent: Node, follow_node: Node2D, rune_id: String) -> void:
	_spawn(parent, follow_node.global_position, rune_id, "rune", palette(rune_id), Vector2.UP, follow_node, 20.0, 0.7)


## The Unbound flare: a crown of red-gold fire about the caster.
static func unbound(parent: Node, follow_node: Node2D) -> void:
	var colors: Array[Color] = [Color("fff2c0"), Color("ffc040"), Color("e8401e"), Color("6a1010"), Color("8a2010")]
	_spawn(parent, follow_node.global_position, "unbound", "unbound", colors, Vector2.UP, follow_node, 26.0, 0.7)


## A kind's mark where it strikes (its own impact).
static func hit(parent: Node, at: Vector2, p_kind: String, tint: Color, p_aim: Vector2 = Vector2.RIGHT, reach: float = 24.0) -> void:
	_spawn(parent, at, p_kind, "hit", palette(p_kind, tint), p_aim, null, reach, 0.35)


static func _spawn(parent: Node, at: Vector2, p_kind: String, p_role: String, colors: Array[Color], p_aim: Vector2, follow_node: Node2D, reach: float, seconds: float) -> void:
	if parent == null:
		return
	var fx := PatternArt.new()
	fx.kind = p_kind
	fx.role = p_role
	fx.pal = colors
	fx.aim = p_aim.normalized() if p_aim.length() > 0.01 else Vector2.RIGHT
	fx.follow = follow_node
	fx.radius = clampf(reach, 10.0, 200.0)
	fx.life = seconds
	fx.position = at.round()
	fx.z_index = 56
	parent.add_child(fx)


func _ready() -> void:
	for i in 18:
		_bits.append(Vector4(randf() * TAU, randf(), randf_range(0.6, 1.0), randf()))


func _process(delta: float) -> void:
	_time += delta
	if _time >= life:
		queue_free()
		return
	if follow and is_instance_valid(follow):
		global_position = follow.global_position.round()
	queue_redraw()


func _c(i: int, alpha: float = 1.0) -> Color:
	return Color(pal[clampi(i, 0, pal.size() - 1)], alpha)


func _p(at: Vector2, c: Color, size: int = 1) -> void:
	draw_rect(Rect2(at.floor(), Vector2(size, size)), c)


func _draw() -> void:
	var t := _time / life
	var fade := 1.0 - t * t
	match role:
		"reaction":
			call("_react_" + kind.to_lower(), t, fade)
		"rune":
			var lift := Vector2(0, -52 - 10.0 * t)
			sprite(self, "rune_" + kind, lift, pal, fade, false, false, 2)
			PX.arc(self, lift, 10.0 + 6.0 * t, 0.0, TAU, 0, _c(1, fade * 0.6), 1.0)
		"unbound":
			_unbound(t, fade)
		"hit":
			_hit(t, fade)
		_:
			if has_method("_cast_" + kind):
				call("_cast_" + kind, t, fade)


## Where a kind strikes: a small burst in its own colours and shape.
func _hit(t: float, fade: float) -> void:
	var r := radius * (0.4 + 0.6 * t)
	for i in 8:
		var a := TAU * i / 8.0 + _bits[i].x * 0.2
		var d := Vector2(cos(a), sin(a) * 0.7)
		_p(d * r, _c(0 if i % 2 == 0 else 1, fade))
		_p(d * (r - 2.0), _c(2, fade * 0.8))
	_p(Vector2(-1, -1), _c(0, fade), 3)


func _unbound(t: float, fade: float) -> void:
	# A crown of flame tongues round the feet and a ring that climbs.
	for i in 14:
		var a := TAU * i / 14.0
		var base := Vector2(cos(a) * 16.0, sin(a) * 6.0)
		var tall := int((6.0 + 6.0 * _bits[i].y) * fade * (1.0 + 0.3 * sin(_time * 22.0 + i)))
		for k in tall:
			var shade := 0 if k > tall - 2 else (1 if k > tall / 2.0 else 2)
			_p(base + Vector2(roundf(sin(_time * 16.0 + i + k)), -k), _c(shade, fade))
		_p(base + Vector2(0, 1), _c(4, fade))
	PX.arc(self, Vector2(0, -30.0 * t), 12.0 + 4.0 * t, 0.0, TAU, 0, _c(1, fade * 0.7), 1.0)
	_p(Vector2(-1, -48 - 8.0 * t), _c(0, fade), 3)


# ------------------------------------------------- casts, one per kind

func _cast_grapple(t: float, fade: float) -> void:
	var reach := 60.0 * minf(t * 2.0, 1.0)
	var tip := aim * reach + Vector2(0, -14)
	rope(self, Vector2(0, -14), tip, pal, true, fade)
	sprite_turned(self, "hook", tip, pal, aim.angle() + PI / 2.0, fade)


func _cast_rebound(t: float, fade: float) -> void:
	# Chevrons zig-zagging out, as off walls.
	var side := aim.orthogonal()
	for k in 5:
		var along := aim * (8.0 + k * 10.0 * minf(t * 2.0, 1.0)) + side * (6.0 if k % 2 == 0 else -6.0) + Vector2(0, -12)
		PX.line(self, along - aim * 4.0 + side * 3.0, along, _c(1, fade), 1.0)
		PX.line(self, along - aim * 4.0 - side * 3.0, along, _c(2, fade), 1.0)


func _cast_rewind(_t: float, fade: float) -> void:
	sprite(self, "hourglass", Vector2(0, -44), pal, fade)
	for i in 3:
		var a := -_time * 8.0 - TAU * i / 3.0
		PX.arc(self, Vector2(0, -14), 18.0, a, a + 1.4, 0, _c(i + 1, fade), 2.0)
		_p(Vector2.from_angle(a) * 18.0 + Vector2(0, -14), _c(0, fade), 2)


func _cast_slide(t: float, fade: float) -> void:
	# Dust kicked up low behind, in streaks.
	for i in 10:
		var b := _bits[i]
		var p := -aim * (6.0 + 30.0 * t * b.z) + aim.orthogonal() * (b.y - 0.5) * 14.0 + Vector2(0, 4.0 - 6.0 * t * b.y)
		_p(p, _c(1 if b.w > 0.5 else 2, fade), 2)
		_p(p - aim * 3.0, _c(3, fade * 0.6))


func _cast_vault(t: float, fade: float) -> void:
	# A curve of feathers over where you leap.
	for i in 9:
		var share := float(i) / 8.0
		if share > t * 1.6:
			break
		var p := aim * (share * 60.0) + Vector2(0, -14 - sin(share * PI) * 26.0)
		_p(p, _c(0, fade), 2)
		_p(p + Vector2(1, 2), _c(2, fade))


func _cast_tether(_t: float, fade: float) -> void:
	for i in 12:
		var a := TAU * i / 12.0 + _time * 4.0
		var p := Vector2(cos(a) * 22.0, sin(a) * 9.0)
		_p(p, _c(1 if i % 2 == 0 else 3, fade), 2)
		_p(p + Vector2(0, 2), _c(4, fade))


func _cast_ember_trail(_t: float, fade: float) -> void:
	for i in 4:
		var foot := -aim * (i * 9.0) + aim.orthogonal() * (3.0 if i % 2 == 0 else -3.0)
		for k in int(5.0 * fade + 1.0):
			_p(foot + Vector2(roundf(sin(_time * 20.0 + i + k)), -k), _c(0 if k > 3 else (1 if k > 1 else 2), fade))


func _cast_well(t: float, fade: float) -> void:
	# Spiral arms drawn in to a dark point.
	for arm in 3:
		for k in 16:
			var share := float(k) / 16.0
			var a := TAU * arm / 3.0 + share * 4.0 - _time * 9.0
			_p(Vector2(cos(a), sin(a) * 0.6) * (radius * 0.6 * (1.0 - share) * (1.0 - t * 0.5)), _c(1 + int(share * 3.0), fade))
	_p(Vector2(-2, -2), _c(3, fade), 4)


func _cast_mirror(t: float, fade: float) -> void:
	var side := aim.orthogonal()
	for i in 6:
		var goal := aim * 30.0 + side * (i - 2.5) * 8.0 + Vector2(0, -12)
		var start := goal + Vector2.from_angle(_bits[i].x) * 30.0
		sprite(self, "mirror_shard", start.lerp(goal, minf(t * 2.2, 1.0)), pal, fade)


func _cast_quicksand(t: float, fade: float) -> void:
	for b in _bits:
		var a := b.x + _time * (3.0 + b.z * 3.0)
		var r := radius * 0.5 * b.y * (1.0 - t * 0.4)
		_p(Vector2(cos(a), sin(a) * 0.55) * r + aim * 30.0, _c(1 + int(b.w * 3.0), fade))


func _cast_bubble(t: float, fade: float) -> void:
	# A clock face: ticks round a ring and a hand sweeping back.
	var r := 16.0 + 10.0 * t
	var centre := Vector2(0, -16)
	PX.arc(self, centre, r, 0.0, TAU, 0, _c(2, fade), 1.0)
	for i in 12:
		var d := Vector2.from_angle(TAU * i / 12.0)
		_p(centre + d * (r - 2.0), _c(0 if i % 3 == 0 else 1, fade), 2 if i % 3 == 0 else 1)
	PX.line(self, centre, centre + Vector2.from_angle(-_time * 10.0) * (r - 5.0), _c(3, fade), 1.0)


func _cast_rune_loop(t: float, fade: float) -> void:
	var glyphs := ["rune_spark", "rune_echo", "rune_pull", "rune_frost"]
	for i in 4:
		var a := TAU * i / 4.0 + _time * 2.0
		sprite(self, glyphs[i], Vector2(cos(a) * 22.0, sin(a) * 9.0 - 4.0), pal, fade * minf(t * 4.0, 1.0))


func _cast_totem(t: float, fade: float) -> void:
	# The totem's spirit climbs from the ground: a pillar of light.
	var tall := int(36.0 * minf(t * 2.0, 1.0))
	for k in tall:
		_p(aim * 40.0 + Vector2(-1, -k), _c(0 if k > tall - 3 else 1, fade), 2)
	PX.arc(self, aim * 40.0, 8.0, 0.0, TAU, 0, _c(2, fade), 1.0)


func _cast_boomerang(t: float, fade: float) -> void:
	PX.arc(self, Vector2(0, -14), 20.0, aim.angle() - 1.6, aim.angle() - 1.6 + PI * 1.4 * minf(t * 2.0, 1.0), 0, _c(1, fade), 2.0)
	sprite_turned(self, "boomerang", Vector2(0, -14) + aim * 14.0, pal, _time * 18.0, fade)


func _cast_ricochet(_t: float, fade: float) -> void:
	var p := Vector2(0, -14)
	var dir := aim
	for k in 4:
		var next := p + dir * 12.0
		PX.line(self, p, next, _c(k % 3, fade * (1.0 - k * 0.2)), 1.0)
		p = next
		dir = dir.rotated(1.4 if k % 2 == 0 else -1.4)
	_p(p - Vector2.ONE, _c(0, fade), 3)


func _cast_charged(t: float, fade: float) -> void:
	# Motes drawn in to a growing star at the hand.
	var hand := aim * 10.0 + Vector2(0, -16)
	for b in _bits:
		var r := 30.0 * b.y * (1.0 - t)
		_p(hand + Vector2.from_angle(b.x + _time * 3.0) * r, _c(0 if b.w > 0.6 else 1, fade))
	var star := 2.0 + 4.0 * t
	PX.line(self, hand - Vector2(star, 0), hand + Vector2(star, 0), _c(0, fade), 1.0)
	PX.line(self, hand - Vector2(0, star), hand + Vector2(0, star), _c(0, fade), 1.0)
	_p(hand - Vector2.ONE, Color.WHITE, 2)


func _cast_seeds(t: float, fade: float) -> void:
	for i in 3:
		var p := aim.rotated((i - 1) * 0.4) * (10.0 + 24.0 * t) + Vector2(0, -12 - sin(t * PI) * 10.0)
		sprite(self, "seed", p, pal, fade)


func _cast_beam(t: float, fade: float) -> void:
	# A lens of light gathers before the ray.
	var hand := aim * 12.0 + Vector2(0, -16)
	PX.disc(self, hand, 3.0 + 4.0 * t, _c(1, fade))
	PX.arc(self, hand, 6.0 + 6.0 * t, 0.0, TAU, 0, _c(2, fade * 0.7), 1.0)
	_p(hand - Vector2.ONE, Color.WHITE, 2)


func _cast_orbit(t: float, fade: float) -> void:
	for i in 4:
		var a := TAU * i / 4.0 + _time * 6.0
		sprite_turned(self, "blade", Vector2(cos(a), sin(a)) * (10.0 + 24.0 * minf(t * 2.0, 1.0)) + Vector2(0, -12), pal, a, fade)


func _cast_decoy(t: float, fade: float) -> void:
	# A puff of straw where the double stands.
	for b in _bits:
		var p := aim * 40.0 + Vector2.from_angle(b.x) * 22.0 * t * b.z + Vector2(0, -10.0 * t * b.y)
		_p(p, _c(0 if b.w > 0.5 else 1, fade))
		_p(p + Vector2(1, 0), _c(2, fade))


func _cast_clone(t: float, fade: float) -> void:
	# Two outlines split apart.
	for side: float in [-1.0, 1.0]:
		var at := Vector2(side * 10.0 * t, -16)
		PX.arc(self, at, 8.0, PI, TAU, 0, _c(1, fade), 1.0)
		PX.line(self, at + Vector2(-8, 0), at + Vector2(-6, 16), _c(2, fade), 1.0)
		PX.line(self, at + Vector2(8, 0), at + Vector2(6, 16), _c(2, fade), 1.0)


func _cast_turret(t: float, fade: float) -> void:
	sprite(self, "turret", aim.orthogonal() * 28.0 + Vector2(0, 4.0 - 6.0 * (1.0 - minf(t * 3.0, 1.0))), pal, minf(t * 3.0, 1.0) * fade, aim.x < 0.0, true)


func _cast_possess(t: float, fade: float) -> void:
	# A ghostly hand reaching out along the aim.
	sprite_turned(self, "hand", aim * (10.0 + 30.0 * t) + Vector2(0, -16), pal, aim.angle() + PI / 2.0, fade * 0.85)
	for i in 6:
		_p(aim * (6.0 * i * t) + Vector2(sin(_time * 12.0 + i) * 2.0, -16), _c(2, fade * 0.6))


func _cast_pack(t: float, fade: float) -> void:
	# A howl: rings rising, and paw prints running out.
	for k in 2:
		PX.arc(self, Vector2(0, -24), 6.0 + 16.0 * fmod(t + k * 0.5, 1.0), PI * 1.15, PI * 1.85, 0, _c(1, fade), 1.0)
	for i in 3:
		sprite(self, "paw", aim * (8.0 + 12.0 * i) + aim.orthogonal() * (4.0 if i % 2 == 0 else -4.0), pal, fade * minf(t * 3.0 - i * 0.5, 1.0))


func _cast_rhythm(t: float, fade: float) -> void:
	var beat := 1 + int(fmod(_time * 8.0, 2.0))
	sprite(self, "heart", Vector2(0, -50), pal, fade, false, false, beat)
	PX.arc(self, Vector2(0, -14), 10.0 + 16.0 * t, 0.0, TAU, 0, _c(1, fade * 0.6), 1.0)


func _cast_charge_bank(t: float, fade: float) -> void:
	# Stored charges leap up from the shoulders and burst.
	for i in 6:
		var a := -PI / 2.0 + (i - 2.5) * 0.4
		var p := Vector2.from_angle(a) * (8.0 + 26.0 * t) + Vector2(0, -24)
		sprite(self, "pip", p, pal, fade)


func _cast_reaper(t: float, fade: float) -> void:
	sprite_turned(self, "scythe", Vector2(0, -20) + aim * 6.0, pal, aim.angle() - 1.0 + 2.0 * t, fade)


func _cast_mix(t: float, fade: float) -> void:
	# Two colours swirling into each other.
	for k in 20:
		var share := float(k) / 20.0
		var a := share * TAU + _time * 8.0
		var r := 4.0 + 18.0 * share * (0.6 + 0.4 * t)
		_p(aim * 16.0 + Vector2(cos(a), sin(a) * 0.6) * r + Vector2(0, -14), _c(1, fade))
		_p(aim * 16.0 + Vector2(cos(a + PI), sin(a + PI) * 0.6) * r + Vector2(0, -14), _c(2, fade))


func _cast_three_step(t: float, fade: float) -> void:
	var names := ["numeral_1", "numeral_2", "numeral_3"]
	var step := clampi(int(t * 3.0), 0, 2)
	sprite(self, names[step], Vector2(0, -50), pal, fade, false, false, 2)
	PX.line(self, Vector2(0, -14), Vector2(0, -14) + aim * 18.0 * t, _c(2, fade), 2.0)


func _cast_launch(t: float, fade: float) -> void:
	# A column of dust and chevrons thrown upward ahead.
	for k in 3:
		sprite(self, "arrow_up", aim * 24.0 + Vector2(0, -10 - 14.0 * k - 18.0 * t), pal, fade * (1.0 - k * 0.25))
	for b in _bits:
		_p(aim * 24.0 + Vector2((b.y - 0.5) * 16.0, -30.0 * t * b.z), _c(2, fade))


func _cast_riposte(t: float, fade: float) -> void:
	# Two blades crossing in a guard, with a glint at the cross.
	var centre := Vector2(0, -20)
	PX.line(self, centre + Vector2(-10, 8), centre + Vector2(10, -8), _c(1, fade), 2.0)
	PX.line(self, centre + Vector2(10, 8), centre + Vector2(-10, -8), _c(2, fade), 2.0)
	var glint := 2.0 + 3.0 * (1.0 - t)
	PX.line(self, centre - Vector2(glint, 0), centre + Vector2(glint, 0), Color.WHITE, 1.0)
	PX.line(self, centre - Vector2(0, glint), centre + Vector2(0, glint), Color.WHITE, 1.0)


func _cast_soak(t: float, fade: float) -> void:
	sprite(self, "shield", Vector2(0, -22), pal, fade * minf(t * 4.0, 1.0), false, false, 2)


func _cast_thorns(t: float, fade: float) -> void:
	for i in 10:
		var a := TAU * i / 10.0
		var p := Vector2(cos(a) * 18.0, sin(a) * 8.0) + Vector2(0, 2.0 - 4.0 * minf(t * 3.0, 1.0))
		sprite(self, "thorn", p, pal, fade, false, true)


func _cast_last_stand(t: float, fade: float) -> void:
	sprite(self, "banner", Vector2(10, -4), pal, fade, false, true, 2)
	for k in 6:
		_p(Vector2(sin(_time * 10.0 + k) * 8.0, -8.0 - k * 6.0 - 10.0 * t), _c(1, fade))


func _cast_catch(t: float, fade: float) -> void:
	sprite(self, "hand", aim * 14.0 + Vector2(0, -24), pal, fade, aim.x < 0.0, false, 1)
	PX.arc(self, Vector2(0, -16), 14.0 + 8.0 * t, 0.0, TAU, 0, _c(2, fade * 0.6), 1.0)


func _cast_magnet(t: float, fade: float) -> void:
	sprite(self, "magnet", Vector2(0, -40), pal, fade, false, false, 2)
	for b in _bits:
		var r := 50.0 * b.y * (1.0 - t)
		var p := Vector2.from_angle(b.x) * r
		PX.line(self, p, p * 0.8, _c(1 if b.w > 0.5 else 2, fade), 1.0)


func _cast_detonate(t: float, fade: float) -> void:
	sprite(self, "crosshair", aim * 30.0 + Vector2(0, -14), pal, fade, false, false, 2)
	PX.arc(self, aim * 30.0 + Vector2(0, -14), 12.0 - 6.0 * t, 0.0, TAU, 0, _c(2, fade), 1.0)


func _cast_steal(t: float, fade: float) -> void:
	sprite_turned(self, "hand", aim * (36.0 - 28.0 * t) + Vector2(0, -16), pal, aim.angle() - PI / 2.0, fade)
	for i in 4:
		_p(aim * (36.0 - 28.0 * t) + Vector2.from_angle(_time * 9.0 + i * PI / 2.0) * 7.0 + Vector2(0, -16), _c(0, fade))


func _cast_weak_point(t: float, fade: float) -> void:
	var open := minf(t * 3.0, 1.0)
	sprite(self, "eye", aim * 26.0 + Vector2(0, -26), pal, fade * open, false, false, 2)


func _cast_twincast(t: float, fade: float) -> void:
	PX.arc(self, Vector2(-6.0 * t, -16), 12.0, 0.0, TAU, 0, _c(1, fade), 1.0)
	PX.arc(self, Vector2(6.0 * t, -16), 12.0, 0.0, TAU, 0, _c(2, fade), 1.0)
	_p(Vector2(-1, -17), Color.WHITE, 2)


# --------------------------------------------- reactions, one picture each

func _react_steam(t: float, fade: float) -> void:
	# Puffs of white rising and swelling.
	for i in 7:
		var b := _bits[i]
		var p := Vector2((b.y - 0.5) * 30.0, -10.0 - 34.0 * t * b.z)
		PX.disc(self, p, 3.0 + 6.0 * t * b.z, _c(1 if i % 2 == 0 else 2, fade * 0.8))
		PX.arc(self, p, 3.0 + 6.0 * t * b.z, PI, TAU, 0, _c(0, fade), 1.0)


func _react_combust(t: float, fade: float) -> void:
	# A starburst of fire with a green-black heart and debris.
	var r := 10.0 + 30.0 * t
	for i in 12:
		var d := Vector2.from_angle(TAU * i / 12.0 + _bits[i].x * 0.1)
		PX.line(self, d * r * 0.4 + Vector2(0, -12), d * r + Vector2(0, -12), _c(i % 3, fade), 2.0)
	PX.disc(self, Vector2(0, -12), 5.0 * fade, _c(3, fade))
	for b in _bits:
		_p(Vector2.from_angle(b.x) * r * b.z + Vector2(0, -12 + 20.0 * t * t), _c(4, fade))


func _react_shatter(t: float, fade: float) -> void:
	# Shards of ice flying out, turning.
	for i in 10:
		var b := _bits[i]
		var p := Vector2.from_angle(b.x) * (6.0 + 36.0 * t * b.z) + Vector2(0, -14)
		sprite_turned(self, "mirror_shard", p, pal, b.w * TAU + _time * 10.0, fade)


func _react_fester(t: float, fade: float) -> void:
	# Green bubbles swelling and popping, a red rim.
	for i in 6:
		var b := _bits[i]
		var p := Vector2((b.y - 0.5) * 26.0, -6.0 - 20.0 * b.z)
		var r := 2.0 + 5.0 * fmod(t * 2.0 + b.w, 1.0)
		PX.arc(self, p, r, 0.0, TAU, 0, _c(1, fade), 1.0)
		_p(p + Vector2(-1, -1), _c(0, fade))
	PX.arc(self, Vector2(0, -12), 14.0, 0.0, TAU, 0, _c(3, fade * 0.7), 1.0)


func _react_brittle(t: float, fade: float) -> void:
	# Cracks running across the foe.
	for i in 5:
		var p := Vector2(0, -14)
		var dir := Vector2.from_angle(_bits[i].x)
		for k in int(8.0 * minf(t * 3.0, 1.0)):
			var next := p + dir * 3.0
			PX.line(self, p, next, _c(3, fade), 1.0)
			_p(next, _c(0, fade))
			p = next
			dir = dir.rotated((_bits[(i + k) % _bits.size()].y - 0.5) * 1.2)


func _react_cauterize(t: float, fade: float) -> void:
	# A burning stitch closing the wound, smoke above.
	var centre := Vector2(0, -14)
	for k in 5:
		var x := (k - 2) * 5.0
		PX.line(self, centre + Vector2(x - 2, -3), centre + Vector2(x + 2, 3), _c(1, fade), 2.0)
	PX.line(self, centre + Vector2(-12, 0), centre + Vector2(12, 0), _c(2, fade), 1.0)
	for b in _bits:
		_p(centre + Vector2((b.y - 0.5) * 20.0, -6.0 - 24.0 * t * b.z), _c(3, fade * 0.6))


## A shot of one of the newer kinds in flight, drawn in its own colours: a
## spinning boomerang, a bouncing orb, a charged star-arrow, a seed pod, an
## orbit blade, a crossbow bolt, a thrown-back shard.
class Shot extends Node2D:
	var art := ""
	var pal: Array[Color] = []
	var direction := Vector2.RIGHT
	var _time := 0.0
	var _trail: Array[Vector2] = []

	func _ready() -> void:
		z_index = 1

	func point(new_direction: Vector2) -> void:
		direction = new_direction

	func _process(delta: float) -> void:
		_time += delta
		_trail.push_front(global_position)
		if _trail.size() > 6:
			_trail.pop_back()
		queue_redraw()

	func _c(i: int, alpha: float = 1.0) -> Color:
		return Color(pal[clampi(i, 0, pal.size() - 1)], alpha)

	func _draw() -> void:
		# A short trail behind it, fading.
		for k in range(1, _trail.size()):
			var at := (_trail[k] - global_position).floor()
			draw_rect(Rect2(at, Vector2.ONE * (2 if k < 3 else 1)), _c(2, 0.6 - k * 0.09))
		match art:
			"boomerang":
				PatternArt.sprite_turned(self, "boomerang", Vector2.ZERO, pal, _time * 22.0)
			"ricochet":
				PX.disc(self, Vector2.ZERO, 4.0, _c(1))
				PX.arc(self, Vector2.ZERO, 5.0, 0.0, TAU, 0, _c(4), 1.0)
				draw_rect(Rect2(Vector2(-2, -2), Vector2(2, 2)), Color.WHITE)
				var spin := _time * 14.0
				draw_rect(Rect2((Vector2.from_angle(spin) * 7.0).floor(), Vector2.ONE), _c(0))
				draw_rect(Rect2((Vector2.from_angle(spin + PI) * 7.0).floor(), Vector2.ONE), _c(0))
			"charged":
				var tail := -direction * 12.0
				PX.line(self, tail, Vector2.ZERO, _c(2), 2.0)
				PX.line(self, tail * 0.5, Vector2.ZERO, _c(1), 1.0)
				var star := 3.0 + sin(_time * 30.0)
				PX.line(self, Vector2(-star, 0), Vector2(star, 0), _c(0), 1.0)
				PX.line(self, Vector2(0, -star), Vector2(0, star), _c(0), 1.0)
				draw_rect(Rect2(Vector2(-1, -1), Vector2(2, 2)), Color.WHITE)
			"seeds":
				PatternArt.sprite_turned(self, "seed", Vector2.ZERO, pal, sin(_time * 8.0) * 0.6)
			"blade":
				PatternArt.sprite_turned(self, "blade", Vector2.ZERO, pal, _time * 26.0)
			"crescent":
				# Moon Form: a silver crescent, its horns trailing.
				var facing := direction.angle()
				PX.arc(self, -direction * 5.0, 11.0, facing - 1.25, facing + 1.25, 0, _c(1), 3.0)
				PX.arc(self, -direction * 5.0, 12.0, facing - 0.9, facing + 0.9, 0, _c(0), 1.0)
				draw_rect(Rect2((direction * 6.0).floor(), Vector2.ONE * 2), Color.WHITE)
			"petal":
				PatternArt.sprite_turned(self, "petal", Vector2.ZERO, pal, _time * 7.0)
			"bolt":
				PX.line(self, -direction * 8.0, direction * 2.0, _c(3), 2.0)
				PX.line(self, -direction * 8.0, -direction * 5.0 + direction.orthogonal() * 2.0, _c(1), 1.0)
				draw_rect(Rect2((direction * 2.0).floor(), Vector2.ONE * 2), _c(0))
			_:
				PatternArt.sprite_turned(self, "mirror_shard", Vector2.ZERO, pal, _time * 12.0)


## A line between two points for a while, in whole pixels: a rope with a
## hook, a chain, a crackling zap or a beam of light. The owner may move
## its ends each frame (a beam) and free it, or let it fade by itself.
class Line extends Node2D:
	var style := "rope"
	var pal: Array[Color] = []
	var to := Vector2.ZERO
	var life := 0.3
	var width := 6.0
	## Held open by its owner (a beam) until freed.
	var held := false
	var _time := 0.0

	static func make(parent: Node, p_style: String, from: Vector2, p_to: Vector2, colors: Array[Color], seconds: float = 0.3) -> Line:
		var line := Line.new()
		line.style = p_style
		line.pal = colors
		line.life = seconds
		line.z_index = 58
		parent.add_child(line)
		line.global_position = from.floor()
		line.to = p_to
		return line

	func set_ends(from: Vector2, p_to: Vector2) -> void:
		global_position = from.floor()
		to = p_to

	func _process(delta: float) -> void:
		_time += delta
		if not held and _time >= life:
			queue_free()
			return
		queue_redraw()

	func _draw() -> void:
		var fade := 1.0 if held else clampf(1.0 - _time / life, 0.0, 1.0)
		var end := to - global_position
		match style:
			"chain":
				PatternArt.rope(self, Vector2.ZERO, end, pal, true, fade)
			"zap":
				var p := Vector2.ZERO
				var steps := maxi(int(end.length() / 8.0), 2)
				for k in steps:
					var next := end * float(k + 1) / steps
					if k < steps - 1:
						next += end.orthogonal().normalized() * float(((k * 7 + int(_time * 30.0)) % 5) - 2) * 2.0
					PX.line(self, p, next, Color(pal[1], fade), 2.0)
					PX.line(self, p, next, Color(pal[0], fade), 1.0)
					p = next
			"beam":
				var length := end.length()
				if length < 1.0:
					return
				var dir := end / length
				var side := dir.orthogonal()
				var half := maxf(width * 0.5 + (1.0 if int(_time * 24.0) % 2 == 0 else 0.0), 2.0)
				for k in int(length):
					var at := (dir * k).floor()
					for w in range(-int(half), int(half) + 1):
						var edge := absf(w) / half
						var shade := 0 if edge < 0.3 else (1 if edge < 0.65 else (2 if edge < 0.9 else 4))
						draw_rect(Rect2(at + (side * w).round(), Vector2.ONE), Color(pal[shade], fade))
				PX.disc(self, end, half + 2.0, Color(pal[1], fade))
				PX.disc(self, end, half * 0.6, Color(pal[0], fade))
			_:
				PatternArt.rope(self, Vector2.ZERO, end, pal, false, fade)
