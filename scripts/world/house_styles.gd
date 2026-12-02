class_name HouseStyles
extends RefCounted
## Houses take after the land they stand on: snow-bound igloos, sandstone
## in the desert, black timber in the ash, and plain wood elsewhere.

const T := TerrainTiles.Type
## style id -> [name, roof tint, wall tint]
const STYLES := {
	"wood": ["Timber House", Color.WHITE, Color.WHITE],
	"igloo": ["Igloo", Color(0.92, 0.96, 1.0), Color(0.95, 0.98, 1.0)],
	"sandstone": ["Sandstone House", Color(0.95, 0.75, 0.45), Color(1.15, 1.0, 0.75)],
	"blackwood": ["Blackwood House", Color(0.6, 0.35, 0.3), Color(0.55, 0.5, 0.5)],
	"mushroom": ["Mushroom House", Color(1.2, 0.6, 1.0), Color(1.0, 0.95, 0.85)],
	"crystal": ["Crystal House", Color(0.8, 0.6, 1.3), Color(0.75, 0.7, 1.0)],
}


static func style_for(tile: int) -> String:
	match tile:
		T.SNOW, T.FROSTPINE, T.PEAK, T.SALT:
			return "igloo"
		T.SAND:
			return "sandstone"
		T.ASH, T.CINDER, T.TAR:
			return "blackwood"
		T.FUNGAL:
			return "mushroom"
		T.VOIDSCAR:
			return "crystal"
	return "wood"


## Repaints a house prop for the ground it stands on.
static func dress(house: Prop, tile: int, style: String = "") -> void:
	if style == "":
		style = style_for(tile)
	var colours: Array = STYLES[style]
	house.sprite().modulate = colours[2]
	# Snow settles on the roof and icicles hang from the eaves.
	house.sprite().material = Wind.roof
	if style == "igloo":
		house.sprite().texture = IGLOO
		house.sprite().hframes = 1
		house.sprite().vframes = 1
		house.sprite().frame = 0
		# Drawn at the world's own pixel size (it was a small picture
		# blown up three times, its pixels three times as coarse as the
		# houses beside it), its foot on the house's ground line.
		house.sprite().scale = Vector2.ONE
		house.sprite().position.y = -IGLOO_H / 2.0 + IGLOO_FOOT_GAP
		# Its door is the tunnel in the middle, not the house's door.
		house.set_meta("door", 0.0)
		house.set_walls(Rect2(-IGLOO_W / 2.0 + 10.0, -12.0, IGLOO_W - 20.0, 24.0))


const IGLOO_W := 176
const IGLOO_H := 120
## Rows of empty picture under the igloo's foot (its ground shadow).
const IGLOO_FOOT_GAP := 6.0
static var IGLOO: Texture2D = _draw_igloo()


## A dome of snow blocks, lit from the upper left, in courses that narrow
## toward the top, with an entrance tunnel at the front, a dark doorway,
## a lip of drifted snow round its foot and its shadow on the ground.
static func _draw_igloo() -> Texture2D:
	var w := IGLOO_W
	var h := IGLOO_H
	var foot := h - int(IGLOO_FOOT_GAP) - 1
	var image := Image.create(w, h, false, Image.FORMAT_RGBA8)
	var outline := Color("1c2430")
	var tones: Array[Color] = [Color("8fa2b8"), Color("b4c4d4"), Color("d4dee8"), Color("eaf0f6"), Color("fbfdff")]
	var joint := Color("9aaabd")
	# The shadow on the snow under it.
	for y in range(foot - 4, h):
		for x in w:
			var u := (x - w / 2.0) / (w * 0.5)
			var v := (y - foot) / 5.0
			if u * u + v * v <= 1.0:
				image.set_pixel(x, y, Color(0.05, 0.08, 0.14, 0.28))
	# The dome.
	var cx := w / 2.0
	var rx := w / 2.0 - 8.0
	var ry := float(foot) - 8.0
	for y in range(0, foot + 1):
		for x in w:
			var dx := (x + 0.5 - cx) / rx
			var dy := (y + 0.5 - foot) / ry
			if dx * dx + dy * dy > 1.0:
				continue
			# Light from the upper left on a dome.
			var dz := sqrt(maxf(0.0, 1.0 - dx * dx - dy * dy))
			var lit := -dx * 0.55 - dy * 0.45 + dz * 0.6
			var i := 0 if lit < 0.15 else 1 if lit < 0.45 else 2 if lit < 0.75 else 3 if lit < 0.98 else 4
			var c: Color = tones[i]
			# Courses of blocks, narrower toward the top.
			var height := (foot - y) / ry
			var course := floori(height * 9.0)
			var in_course := height * 9.0 - course
			var across := asin(clampf(dx / sqrt(maxf(0.0001, 1.0 - dy * dy)), -1.0, 1.0))
			var blocks := maxf(3.0, 12.0 - course * 1.1)
			var along := across / PI * blocks + (0.5 if course % 2 == 1 else 0.0)
			if in_course < 0.09:
				c = joint if i > 0 else tones[0].darkened(0.1)
			elif absf(along - roundf(along)) < 0.06 / maxf(0.35, cos(across)):
				c = joint if i > 0 else tones[0].darkened(0.1)
			elif in_course > 0.82 and i < 4:
				# Each block's lower edge catches a little light.
				c = tones[i + 1]
			image.set_pixel(x, y, c)
	# The entrance tunnel: a small half-dome out in front, its doorway dark.
	var trx := 24.0
	var tr_y := 30.0
	for y in range(int(foot - tr_y), foot + 1):
		for x in range(int(cx - trx - 1), int(cx + trx + 1)):
			var dx := (x + 0.5 - cx) / trx
			var dy := (y + 0.5 - foot) / tr_y
			if dx * dx + dy * dy > 1.0:
				continue
			var lit := -dx * 0.6 - dy * 0.3
			var c: Color = tones[1] if lit < 0.0 else tones[2] if lit < 0.4 else tones[3]
			if absf(dx * dx + dy * dy - 0.98) < 0.03:
				c = joint
			image.set_pixel(x, y, c)
	for y in range(int(foot - 20), foot + 1):
		for x in range(int(cx - 13), int(cx + 13)):
			var dx := (x + 0.5 - cx) / 12.0
			var dy := (y + 0.5 - foot) / 20.0
			if dx * dx + dy * dy <= 1.0:
				image.set_pixel(x, y, Color("141a26") if dy > -0.8 or absf(dx) < 0.6 else Color("26303e"))
	# Drifted snow round the foot.
	for x in range(8, w - 8):
		var bump := int(1.5 + 1.5 * sin(x * 0.37) + sin(x * 0.11))
		for k in range(bump + 1):
			var y := foot - k
			if image.get_pixel(x, y).a > 0.0 and absf(x - cx) > 14.0:
				image.set_pixel(x, y, tones[4] if k == bump else tones[3])
	# A dark outline round it all (not round the shadow).
	var solid := func(x: int, y: int) -> bool:
		return x >= 0 and y >= 0 and x < w and y < h and image.get_pixel(x, y).a > 0.5
	var edge: Array[Vector2i] = []
	for y in h:
		for x in w:
			if solid.call(x, y):
				continue
			for step: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				if solid.call(x + step.x, y + step.y):
					edge.append(Vector2i(x, y))
					break
	for at: Vector2i in edge:
		image.set_pixelv(at, outline)
	return ImageTexture.create_from_image(image)
