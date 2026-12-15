class_name ContactShadow
extends Node2D
## A thin contact shadow right where something meets the ground, so props,
## structures and plants look set down rather than pasted on. It hugs the
## base (no wider than the sprite's own footprint, the widest solid row
## near its base, and only a few pixels deep) instead of spreading into a
## blob that makes the thing look lifted off the ground; the long shadow is
## the sprite's own sun shadow. Drawn in whole pixels, darkest at the
## middle of the foot.

## Half-width and half-height of the shadow.
var radius := Vector2(10, 3)

static var _footprints: Dictionary = {}
static var _images: Dictionary = {}


func _ready() -> void:
	z_as_relative = false
	z_index = -8


func _draw() -> void:
	# A flat pixel ellipse in rows, tucked behind the foot line so only two
	# rows (y 0 and 1) show in front of it, as the art rules ask (1-2 px).
	var rows := maxi(1, roundi(radius.y))
	var top := 2 - rows * 2
	var middle := float(top + rows)
	for y in range(top, 2):
		var v := (float(y) + 0.5 - middle) / float(rows)
		var half := floorf(radius.x * sqrt(maxf(0.0, 1.0 - v * v)))
		if half < 1.0:
			continue
		draw_rect(Rect2(-half, float(y), half * 2.0, 1.0), Color(0.02, 0.02, 0.06, 0.18))
		var core := floorf(half * 0.7)
		if core >= 1.0:
			draw_rect(Rect2(-core, float(y), core * 2.0, 1.0), Color(0.02, 0.02, 0.06, 0.14))


## Puts a contact shadow under a still sprite (one whose parent's origin is
## its foot), unless its art already has one drawn in.
static func under(sprite: Sprite2D) -> ContactShadow:
	var region := sprite.region_rect if sprite.region_enabled else Rect2(Vector2.ZERO, sprite.texture.get_size() / Vector2(sprite.hframes, sprite.vframes))
	if not sprite.region_enabled and (sprite.hframes > 1 or sprite.vframes > 1):
		@warning_ignore("integer_division")
		region.position = Vector2(sprite.frame % sprite.hframes, sprite.frame / sprite.hframes) * region.size
	var width := footprint(sprite.texture, Rect2i(region)) * absf(sprite.scale.x)
	if width <= 0.0:
		return null
	var shadow := ContactShadow.new()
	shadow.radius = Vector2(clampf(width * 0.5 + 1.0, 4.0, 40.0), clampf(width * 0.08, 1.0, 3.0))
	shadow.position = Vector2(sprite.position.x, 0.0)
	sprite.get_parent().add_child(shadow)
	return shadow


## The width of a picture's base: its widest fully solid row among the
## bottom few. 0 when the picture already has a shadow baked in below it.
static func footprint(texture: Texture2D, region: Rect2i) -> float:
	var key := "%d:%s" % [texture.get_rid().get_id(), region]
	if _footprints.has(key):
		return _footprints[key]
	if not _images.has(texture):
		_images[texture] = texture.get_image()
	var image: Image = _images[texture]
	var result := 0.0
	if image != null:
		if image.is_compressed():
			image.decompress()
		var bottom := -1
		var baked := 0
		for y in range(region.end.y - 1, region.position.y - 1, -1):
			for x in range(region.position.x, region.end.x):
				var pixel := image.get_pixel(x, y)
				if pixel.a > 0.85:
					bottom = y
					break
				if pixel.a > 0.15 and pixel.v < 0.12:
					baked += 1
			if bottom >= 0:
				break
		# A row or more of dark see-through pixels under the art is a shadow
		# already drawn in.
		if bottom >= 0 and baked < 6:
			for y in range(bottom, maxi(bottom - 6, region.position.y - 1), -1):
				var left := -1
				var right := -1
				for x in range(region.position.x, region.end.x):
					if image.get_pixel(x, y).a > 0.85:
						if left < 0:
							left = x
						right = x
				if left >= 0:
					result = maxf(result, float(right - left + 1))
	_footprints[key] = result
	return result
