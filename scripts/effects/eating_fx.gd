class_name EatingFx
extends Node2D
## The meal in the hand while the player's "eat" animation plays: the
## food's own small picture (Item.icon_small, 16 x 16) held where the hand
## is in each frame (EAT_HANDS, written with the body's sheets), a bite
## taken out of it each time the head dips in, and a few crumbs falling to
## the ground. A child of the body sprite, so it turns and mirrors with it.
##
## The food goes the moment the animation stops for any reason (it ends,
## the player walks off, swings, is hit); crumbs already falling land and
## fade, then the whole thing frees itself. Nothing here loops.

const EAT_HANDS := preload("res://scripts/effects/eat_hands.gd")
## The one outline colour (tools/style/palette.py INK): the bitten edge.
const INK := Color("0c0a10")
const SIZE := 16
## Gravity on a crumb, in pixels/second², and how long one lies on the
## ground before it is gone.
const GRAVITY := 420.0
const LIE := 0.6

## The food's picture with 0, 1 and 2 bites taken, by item id.
static var _pictures: Dictionary = {}

var _animator: AnimatedSprite2D
var _feet: Node2D
var _bites: Array = []
var _tint := Color.WHITE
var _colours: Array[Color] = []
var _bitten := 0
var _last_frame := -1
var _held := true
## Crumbs, in world space: {"p", "v", "ground", "lie", "c"}.
var _crumbs: Array[Dictionary] = []
var _crumb_layer: Node2D


## Puts `item` in the hand of `animator` (the player's body sprite) for one
## meal. `feet` is the node whose position is the ground under the eater.
static func hold(animator: AnimatedSprite2D, feet: Node2D, item: Item) -> EatingFx:
	var pictures := _pictures_of(item)
	if pictures.is_empty():
		return null
	var fx := EatingFx.new()
	fx._animator = animator
	fx._feet = feet
	fx._bites = pictures
	fx._tint = item.icon_tint()
	fx._colours = _crumb_colours(pictures[0], fx._tint)
	animator.add_child(fx)
	return fx


func _ready() -> void:
	_crumb_layer = Node2D.new()
	_crumb_layer.top_level = true
	_crumb_layer.draw.connect(_draw_crumbs)
	add_child(_crumb_layer)


func _process(delta: float) -> void:
	if _held and (not is_instance_valid(_animator) or _animator.animation != &"eat"):
		_held = false
		queue_redraw()
	if _held and _animator.frame != _last_frame:
		var at := _animator.frame
		if at > _last_frame and at in EAT_HANDS.BITES and _bitten < _bites.size() - 1:
			_bitten += 1
			_drop_crumbs(at)
		_last_frame = at
		queue_redraw()
	if not _crumbs.is_empty():
		_fall(delta)
	elif not _held:
		queue_free()


func _draw() -> void:
	if not _held:
		return
	draw_texture(_bites[_bitten], _food_centre(_last_frame) - Vector2(SIZE, SIZE) * 0.5, _tint)


## The middle of the food in this frame, in the body sprite's own space:
## the table's pixel in the centred 96 x 96 frame, moved as a held layer is
## moved to fit the figure's height and build.
func _food_centre(at: int) -> Vector2:
	var table: Array[Vector2i] = EAT_HANDS.FOOD
	var pixel: Vector2i = table[clampi(at, 0, table.size() - 1)]
	var frame_size := float(PlayerAnimator.FRAME_SIZE)
	var shift := Vector2.ZERO
	if _animator.has_method("hand_shift"):
		shift = _animator.hand_shift()
	return Vector2(pixel) - Vector2(frame_size, frame_size) * 0.5 + _animator.offset + shift


## A few crumbs off the bitten side, falling to the ground at the feet.
func _drop_crumbs(at: int) -> void:
	if _colours.is_empty():
		return
	var ground := _feet.global_position.y if is_instance_valid(_feet) else global_position.y + 23.0
	var mouth := global_transform * (_food_centre(at) + Vector2(-5.0, 1.0))
	for k in randi_range(3, 5):
		_crumbs.append({
			"p": mouth + Vector2(randf_range(-1.5, 1.5), randf_range(-1.0, 1.0)),
			"v": Vector2(randf_range(-16.0, 16.0), randf_range(-14.0, 4.0)),
			"ground": ground + randf_range(-2.0, 3.0),
			"lie": 0.0,
			"c": _colours[randi() % _colours.size()],
		})


func _fall(delta: float) -> void:
	for k in range(_crumbs.size() - 1, -1, -1):
		var crumb: Dictionary = _crumbs[k]
		var at: Vector2 = crumb["p"]
<<<<<<< HEAD
		# Landing is remembered, not re-tested: the position is stored in
		# single precision and the ground in double, so a crumb snapped to
		# the ground could read as a hair above it and fall for ever.
		if not crumb.get("landed", false):
=======
		# A small allowance: the position is kept in 32-bit floats and can
		# sit a hair above the ground forever otherwise.
		if at.y < float(crumb["ground"]) - 0.01:
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
			crumb["v"] = Vector2(crumb["v"].x * 0.96, crumb["v"].y + GRAVITY * delta)
			at += crumb["v"] * delta
			if at.y >= float(crumb["ground"]):
				at.y = crumb["ground"]
				crumb["landed"] = true
			crumb["p"] = at
		else:
			crumb["lie"] = float(crumb["lie"]) + delta
			if crumb["lie"] >= LIE:
				_crumbs.remove_at(k)
	_crumb_layer.queue_redraw()


func _draw_crumbs() -> void:
	for crumb: Dictionary in _crumbs:
		var colour: Color = crumb["c"]
		var fade := 1.0 - float(crumb["lie"]) / LIE
		_crumb_layer.draw_rect(Rect2((crumb["p"] as Vector2).floor(), Vector2.ONE), Color(colour, colour.a * fade))


## The food's picture with no bite, one and two (cached by item).
static func _pictures_of(item: Item) -> Array:
	if _pictures.has(item.id):
		return _pictures[item.id]
	var image := _picture(item)
	var out: Array = []
	if image != null:
		for n in 3:
			out.append(ImageTexture.create_from_image(_bite(image, n)))
	_pictures[item.id] = out
	return out


## The item's small picture as a 16 x 16 image (a larger one is halved,
## keeping one pixel of each square, never blended).
static func _picture(item: Item) -> Image:
	var texture := item.icon_small()
	if texture == null:
		return null
	var image: Image
	if texture is AtlasTexture:
		var atlas := texture as AtlasTexture
		if atlas.atlas == null:
			return null
		image = atlas.atlas.get_image()
		if image == null:
			return null
		if image.is_compressed():
			image.decompress()
		image = image.get_region(Rect2i(atlas.region))
	else:
		image = texture.get_image()
		if image == null:
			return null
		if image.is_compressed():
			image.decompress()
	image.convert(Image.FORMAT_RGBA8)
	if image.get_width() != SIZE or image.get_height() != SIZE:
		image.resize(SIZE, SIZE, Image.INTERPOLATE_NEAREST)
	return image


## `image` with `n` bites out of its near side (toward the mouth, the left
## of the picture: the figure is drawn facing right), the new edge inked.
static func _bite(image: Image, n: int) -> Image:
	var out := image.duplicate() as Image
	var used := out.get_used_rect()
	if n <= 0 or used.size.x <= 0:
		return out
	var radius := maxf(used.size.x * 0.3, 2.0)
	var centres: Array[Vector2] = [
		Vector2(used.position.x - 0.5, used.position.y + used.size.y * 0.3),
		Vector2(used.position.x + 0.5, used.position.y + used.size.y * 0.68),
	]
	var gone := {}
	for y in out.get_height():
		for x in out.get_width():
			if out.get_pixel(x, y).a <= 0.0:
				continue
			for k in mini(n, centres.size()):
				if (Vector2(x, y) + Vector2(0.5, 0.5)).distance_squared_to(centres[k]) <= radius * radius:
					gone[Vector2i(x, y)] = true
					break
	for at: Vector2i in gone:
		out.set_pixelv(at, Color(0, 0, 0, 0))
	for y in out.get_height():
		for x in out.get_width():
			if out.get_pixel(x, y).a <= 0.0:
				continue
			for d: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				if gone.has(Vector2i(x, y) + d):
					out.set_pixel(x, y, INK)
					break
	return out


## The food's own colours for its crumbs (its outline left out), tinted as
## the picture is drawn.
static func _crumb_colours(texture: Texture2D, tint: Color) -> Array[Color]:
	var out: Array[Color] = []
	var image := texture.get_image()
	if image == null:
		return out
	for y in image.get_height():
		for x in image.get_width():
			var colour := image.get_pixel(x, y)
			if colour.a < 0.9 or colour.get_luminance() < 0.15:
				continue
			colour = Color(colour.r * tint.r, colour.g * tint.g, colour.b * tint.b, 1.0)
			if not out.has(colour):
				out.append(colour)
	return out
