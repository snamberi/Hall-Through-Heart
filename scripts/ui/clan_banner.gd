class_name ClanBanner
extends RefCounted
## A clan's banner, drawn pixel by pixel from its design: the cloth's shape,
## its colour and a second colour laid on in a division (halves, chevron,
## quarters, checks...), an emblem (assets/ui/clan_emblems.png, tinted),
## a trim along the edges, and the rod it hangs from with its finials. The
## cloth is shaded in folds and waves in four frames (whole-pixel steps).
## Every game draws the same banner from the same design.

const W := 36
const H := 54
const ROD_Y := 3
const TOP := 5
const LEFT := 4
const RIGHT := 31
const BODY_BOTTOM := 44
const FRAMES := 4

const SHAPES := {"straight": "Straight", "swallowtail": "Swallowtail", "point": "Pointed", "tongues": "Three tongues", "rounded": "Rounded", "tattered": "Battle-worn"}
const COLOURS := {
	"crimson": "b83a3a", "blood": "7a1a24", "ember": "e07a2a", "gold": "d8a43a", "cream": "e8dcc0", "snow": "f0f0ea",
	"ash": "8a8a90", "night": "2a2a30", "forest": "3a8a4a", "moss": "1e4a2a", "teal": "2a8a8a", "sky": "4a86c0",
	"navy": "223a64", "violet": "8a4ac0", "plum": "5a2a5a", "earth": "6a4628"}
const DIVISIONS := {"none": "Plain", "pale": "Halved down", "fess": "Halved across", "bend": "Diagonal", "quarterly": "Quartered",
	"chevron": "Chevron", "chief": "Chief (top band)", "bordure": "Border", "saltire": "Saltire", "cross": "Cross", "stripes": "Stripes", "checky": "Checks"}
const EMBLEMS: Array[String] = ["heart", "sword", "crossed_swords", "skull", "wolf", "tree", "crown", "moon", "sun", "flame", "shield",
	"star", "eye", "dragon", "axe", "key", "rose", "raven", "antlers", "tower", "anchor", "hammer", "wave", "mountain", "spiral", "bear",
	"lightning", "chalice"]
const TRIMS := {"gold": ["7a5418", "d8a43a", "fff0b0"], "silver": ["4a5260", "aab4c4", "f0f4fa"], "iron": ["1e1e24", "45454e", "7a7a84"], "none": []}
const FINIALS := {"spear": "Spear tips", "orb": "Orbs", "crescent": "Crescents", "cap": "Plain caps", "heart": "Hearts"}

const SHEET: Texture2D = preload("res://assets/ui/clan_emblems.png")

static var _cache: Dictionary = {}
static var _emblem_image: Image


## A full design from whatever is stored (old clans have only a colour).
static func normalize(spec: Variant) -> Dictionary:
	var source: Dictionary = spec if spec is Dictionary else {}
	if source.has("banner") and source["banner"] is Dictionary:
		source = source["banner"]
	var field := str(source.get("field", ""))
	if not COLOURS.has(field):
		# An old clan's single colour: the nearest cloth.
		field = _nearest(str(source.get("colour", "b83a3a")))
	var out := {
		"shape": str(source.get("shape", "swallowtail")), "field": field, "second": str(source.get("second", "gold")),
		"division": str(source.get("division", "none")), "emblem": str(source.get("emblem", "heart")),
		"emblem_colour": str(source.get("emblem_colour", "cream")), "trim": str(source.get("trim", "gold")), "finial": str(source.get("finial", "spear")),
	}
	if not SHAPES.has(out["shape"]): out["shape"] = "swallowtail"
	if not COLOURS.has(out["second"]): out["second"] = "gold"
	if not DIVISIONS.has(out["division"]): out["division"] = "none"
	if not out["emblem"] in EMBLEMS: out["emblem"] = "heart"
	if not COLOURS.has(out["emblem_colour"]): out["emblem_colour"] = "cream"
	if not TRIMS.has(out["trim"]): out["trim"] = "gold"
	if not FINIALS.has(out["finial"]): out["finial"] = "spear"
	return out


static func random_spec(random: RandomNumberGenerator = null) -> Dictionary:
	if random == null:
		random = RandomNumberGenerator.new()
		random.randomize()
	var colours := COLOURS.keys()
	var field: String = colours[random.randi() % colours.size()]
	var second: String = colours[random.randi() % colours.size()]
	while second == field:
		second = colours[random.randi() % colours.size()]
	var mark: String = colours[random.randi() % colours.size()]
	while mark == field:
		mark = colours[random.randi() % colours.size()]
	return {"shape": SHAPES.keys()[random.randi() % SHAPES.size()], "field": field, "second": second,
		"division": DIVISIONS.keys()[random.randi() % DIVISIONS.size()], "emblem": EMBLEMS[random.randi() % EMBLEMS.size()],
		"emblem_colour": mark, "trim": TRIMS.keys()[random.randi() % TRIMS.size()], "finial": FINIALS.keys()[random.randi() % FINIALS.size()]}


## The banner's frames (4, waving), drawn once per design.
static func frames(spec: Variant) -> Array:
	var design := normalize(spec)
	var key := var_to_str(design)
	if not _cache.has(key):
		var list: Array = []
		for frame in FRAMES:
			list.append(ImageTexture.create_from_image(draw(design, frame)))
		_cache[key] = list
	return _cache[key]


static func texture(spec: Variant, frame: int = 0) -> Texture2D:
	return frames(spec)[posmod(frame, FRAMES)]


# --- drawing ------------------------------------------------------------------

## The lowest row of cloth in a column (inclusive), by the shape.
static func bottom_of(shape: String, x: int) -> int:
	var cx := (LEFT + RIGHT) / 2.0
	match shape:
		"swallowtail":
			return 50 - maxi(0, 9 - roundi(absf(x - cx) * 1.0))
		"point":
			return roundi(52.0 - absf(x - cx) * 0.62)
		"tongues":
			var cut := maxi(0, 6 - roundi(absf(x - (cx - 4.7)) * 2.0)) + maxi(0, 6 - roundi(absf(x - (cx + 4.7)) * 2.0))
			return 50 - cut
		"rounded":
			var t := clampf((x - cx) / 14.5, -1.0, 1.0)
			return BODY_BOTTOM + roundi(sqrt(1.0 - t * t) * 6.0)
		"tattered":
			var tears := [0, 2, -1, 3, 1, -2, 2, 4, 0, -1, 3, 1, -3, 2, 0, 4, 1, -2, 3, 0, 2, -1, 4, 1, -2, 2, 0, 3]
			return 47 + int(tears[(x - LEFT) % tears.size()])
	return BODY_BOTTOM


## Whether a pixel of cloth takes the second colour, by the division.
static func _second_at(division: String, x: int, y: int) -> bool:
	var lx := x - LEFT
	var ly := y - TOP
	var w := RIGHT - LEFT + 1
	match division:
		"pale":
			@warning_ignore("integer_division")
			return lx >= w / 2
		"fess":
			return ly >= 20
		"bend":
			return lx - ly * 0.7 > 0
		"quarterly":
			@warning_ignore("integer_division")
			return (lx >= w / 2) != (ly >= 20)
		"chevron":
			var cx := w / 2.0 - 0.5
			var arm := 28.0 - absf(lx - cx) * 1.1
			return ly >= arm and ly < arm + 7.0
		"chief":
			return ly < 10
		"bordure":
			return lx < 3 or lx >= w - 3 or ly >= 36
		"saltire":
			var a := absf(lx * 1.5 - ly)
			var b := absf((w - 1 - lx) * 1.5 - ly)
			return a < 3.0 or b < 3.0
		"cross":
			return absf(lx - (w / 2.0 - 0.5)) < 2.5 or absf(ly - 18.0) < 2.5
		"stripes":
			@warning_ignore("integer_division")
			return (lx / 4) % 2 == 1
		"checky":
			@warning_ignore("integer_division")
			return ((lx / 4) + (ly / 4)) % 2 == 1
	return false


static func draw(design: Dictionary, frame: int = 0) -> Image:
	var image := Image.create(W, H, false, Image.FORMAT_RGBA8)
	var field := Color(COLOURS[design["field"]])
	var second := Color(COLOURS[design["second"]])
	var trim: Array = TRIMS[design["trim"]]
	var shape: String = design["shape"]
	var phase := TAU * frame / FRAMES
	var cloth := Image.create(W, H, false, Image.FORMAT_RGBA8)
	# The cloth, flat: colour, division, folds, trim and outline.
	for x in range(LEFT, RIGHT + 1):
		var bottom := bottom_of(shape, x)
		for y in range(TOP, bottom + 1):
			var colour := second if _second_at(design["division"], x, y) else field
			# Folds: soft vertical bands that move with the wave.
			var fold := sin(phase + (x - LEFT) * 0.55)
			if fold > 0.55:
				colour = colour.lightened(0.1)
			elif fold < -0.55:
				colour = colour.darkened(0.14)
			if x == LEFT + 1:
				colour = colour.lightened(0.16)
			elif x == RIGHT - 1:
				colour = colour.darkened(0.2)
			if y == TOP:
				colour = colour.darkened(0.3)
			var edge: bool = x == LEFT or x == RIGHT or y == bottom or (y >= bottom_of(shape, x - 1) and x > LEFT) or (y >= bottom_of(shape, x + 1) and x < RIGHT)
			if not trim.is_empty():
				var inner: bool = x <= LEFT + 1 or x >= RIGHT - 1 or y >= bottom - 1
				if inner and not edge:
					colour = Color(trim[1]) if (x + y) % 5 != 0 else Color(trim[2])
			if edge:
				colour = Color(trim[0]) if not trim.is_empty() else field.darkened(0.6)
			cloth.set_pixel(x, y, colour)
	# Holes in a battle-worn banner.
	if shape == "tattered":
		for hole: Vector2i in [Vector2i(9, 30), Vector2i(24, 38), Vector2i(14, 41), Vector2i(26, 14)]:
			cloth.set_pixel(hole.x, hole.y, Color(0, 0, 0, 0))
			cloth.set_pixel(hole.x + 1, hole.y, field.darkened(0.6))
			cloth.set_pixel(hole.x, hole.y + 1, field.darkened(0.6))
	_draw_emblem(cloth, design, field)
	# The wave: each column drops or lifts a pixel, more towards the bottom
	# (read back from where each pixel came, so none are left empty).
	for x in W:
		for y in H:
			var reach := clampf(float(y - TOP) / float(BODY_BOTTOM - TOP), 0.0, 1.2)
			var from := y - roundi(sin(phase + x * 0.42) * 1.4 * reach)
			if from < TOP or from >= H:
				continue
			var pixel := cloth.get_pixel(x, from)
			if pixel.a > 0.0:
				image.set_pixel(x, y, pixel)
	_draw_rod(image, design)
	return image


static func _draw_emblem(cloth: Image, design: Dictionary, _field: Color) -> void:
	if _emblem_image == null:
		_emblem_image = SHEET.get_image()
		if _emblem_image.is_compressed():
			_emblem_image.decompress()
	var index: int = EMBLEMS.find(design["emblem"])
	var tint := Color(COLOURS[design["emblem_colour"]])
	@warning_ignore("integer_division")
	var ox := (LEFT + RIGHT + 1) / 2 - 8
	var oy := 15
	var mask := {}
	for y in 16:
		for x in 16:
			var source := _emblem_image.get_pixel(index * 16 + x, y)
			if source.a < 0.5:
				continue
			mask[Vector2i(x, y)] = true
			var tone := source.r
			var colour := tint.lightened(0.4) if tone > 0.9 else tint.darkened(0.4) if tone < 0.6 else tint
			cloth.set_pixel(ox + x, oy + y, colour)
	# A dark edge round the emblem, so it reads on any cloth.
	for spot: Vector2i in mask:
		for step: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var next: Vector2i = spot + step
			if mask.has(next):
				continue
			var at := Vector2i(ox, oy) + next
			if at.x > LEFT and at.x < RIGHT and cloth.get_pixel(at.x, at.y).a > 0.0:
				cloth.set_pixel(at.x, at.y, cloth.get_pixel(at.x, at.y).darkened(0.45))


static func _draw_rod(image: Image, design: Dictionary) -> void:
	var wood := [Color("2a1a0e"), Color("6a4628"), Color("9a6e44")]
	var metal: Array = TRIMS[design["trim"]] if not (TRIMS[design["trim"]] as Array).is_empty() else TRIMS["iron"]
	for x in range(2, W - 2):
		_put(image, x, ROD_Y - 1, wood[0])
		_put(image, x, ROD_Y, wood[2] if x % 6 != 0 else wood[1])
		_put(image, x, ROD_Y + 1, wood[1])
		_put(image, x, ROD_Y + 2, wood[0])
	# The cords it hangs by.
	@warning_ignore("integer_division")
	for x: int in [LEFT + 2, (LEFT + RIGHT) / 2, RIGHT - 2]:
		_put(image, x, TOP - 1, Color(metal[1]))
	var dark := Color(metal[0])
	var mid := Color(metal[1])
	var light := Color(metal[2])
	for side: int in [0, 1]:
		var cx := 2 if side == 0 else W - 3
		var dir := -1 if side == 0 else 1
		match design["finial"]:
			"spear":
				for k in 3:
					_put(image, cx + dir * k, ROD_Y - 1, dark if k == 2 else mid)
					_put(image, cx + dir * k, ROD_Y, light if k < 2 else mid)
					_put(image, cx + dir * k, ROD_Y + 1, dark if k == 2 else mid)
				_put(image, cx + dir * 3, ROD_Y, dark)
			"orb":
				for dy in range(-1, 3):
					for dx in range(-1, 2):
						_put(image, clampi(cx + dx, 0, W - 1), ROD_Y + dy, light if dx == -1 and dy == -1 else mid if dy < 2 else dark)
			"crescent":
				for p: Vector2i in [Vector2i(0, -2), Vector2i(dir, -1), Vector2i(dir, 0), Vector2i(dir, 1), Vector2i(0, 2), Vector2i(0, -1), Vector2i(0, 1)]:
					_put(image, clampi(cx + p.x, 0, W - 1), ROD_Y + p.y, light if p.y < 0 else mid)
			"heart":
				for p: Vector2i in [Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 0), Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1)]:
					_put(image, clampi(cx + p.x, 0, W - 1), ROD_Y + p.y, Color("c83a3a") if p.y < 1 else Color("7a1a24"))
			_:
				for dy in range(-1, 3):
					_put(image, cx, ROD_Y + dy, mid if dy < 2 else dark)


static func _put(image: Image, x: int, y: int, colour: Color) -> void:
	if x >= 0 and y >= 0 and x < W and y < H:
		image.set_pixel(x, y, colour)


static func _nearest(hex: String) -> String:
	var want := Color(hex)
	var best := "crimson"
	var gap := INF
	for id: String in COLOURS:
		var c := Color(COLOURS[id])
		var d := absf(c.r - want.r) + absf(c.g - want.g) + absf(c.b - want.b)
		if d < gap:
			gap = d
			best = id
	return best
