class_name CropView
extends Node2D
## Draws what is growing in a farm plot: rows of sprouts, then leaves, then
## the crop itself, with a dark patch of wet earth when it is watered. A
## ripe crop glints, small gold crosses winking in turn over it, like a rich
## ore node, so a field ready to harvest shows from a way off.

var record: Dictionary

## Where the glints of a ripe crop wink, over its tile.
const GLINT_SPOTS := [Vector2(-12, -18), Vector2(11, -12), Vector2(0, -4)]


func _ready() -> void:
	z_index = 1


var _left := randf() * 0.15


## Crops sway slowly: redrawn a few times a second, and only while on
## screen (a field of plots redrawn every frame cost real time).
func _process(delta: float) -> void:
	_left -= delta
	if _left > 0.0:
		return
	# A ripe plot glints, so it is redrawn more often than one still growing.
	_left = 0.05 if Crops.stage(record.get("growth", 0.0)) == 3 and record.get("crop", "") != "" else 0.15
	var view := get_viewport_rect().grow(64.0)
	if view.has_point(get_global_transform_with_canvas().origin):
		queue_redraw()


func _draw() -> void:
	var crop: String = record.get("crop", "")
	if record.get("watered", false):
		# Over the plot's own tile, no further (its soil fills the tile).
		draw_rect(Rect2(-21, -21, 42, 42), Color(0.1, 0.06, 0.04, 0.35))
	if crop == "":
		return
	var data: Dictionary = Crops.CROPS[crop]
	var growth: float = record.get("growth", 0.0)
	var stage := Crops.stage(growth)
	var stalk: Color = data["stalk"]
	var fruit: Color = data["fruit"]
	var sway := sin(Time.get_ticks_msec() / 600.0 + position.x) * 1.0
	for row in 3:
		for column in 3:
			# Three rows of three across the plot's tile.
			var base := Vector2(-14 + column * 14, -8 + row * 12)
			match stage:
				0:
					draw_line(base, base + Vector2(0, -3), stalk, 1.0)
					draw_rect(Rect2(base + Vector2(-1, -4), Vector2(2, 1)), stalk.lightened(0.3))
				1:
					draw_line(base, base + Vector2(sway, -7), stalk, 1.5)
					draw_circle(base + Vector2(-2 + sway, -6), 1.8, stalk)
					draw_circle(base + Vector2(2 + sway, -7), 1.8, stalk.lightened(0.15))
				_:
					var tall := 12.0 if crop in ["wheat", "sunroot"] else 8.0
					draw_line(base, base + Vector2(sway, -tall), stalk.darkened(0.1), 1.5)
					draw_circle(base + Vector2(-3 + sway, -tall * 0.6), 2.4, stalk)
					draw_circle(base + Vector2(3 + sway, -tall * 0.7), 2.4, stalk.lightened(0.15))
					if stage == 3:
						match crop:
							"wheat", "sunroot":
								draw_rect(Rect2(base + Vector2(-1.5 + sway, -tall - 5), Vector2(3, 6)), fruit)
								draw_rect(Rect2(base + Vector2(-0.5 + sway, -tall - 6), Vector2(1, 1)), fruit.lightened(0.4))
							"pumpkin":
								if column != 1:
									draw_circle(base + Vector2(0, -2), 5.0, fruit.darkened(0.3))
									draw_circle(base + Vector2(0, -2.5), 4.2, fruit)
									draw_line(base + Vector2(0, -6), base + Vector2(1, -8), stalk.darkened(0.3), 1.5)
							"carrot", "potato":
								draw_circle(base + Vector2(0, 0), 2.6, fruit)
								draw_circle(base + Vector2(-0.6, -0.6), 1.0, fruit.lightened(0.4))
							_:
								for k in 3:
									draw_circle(base + Vector2(-3 + k * 3 + sway, -tall * 0.6 - k % 2 * 3), 1.8, fruit)
	if stage == 3:
		_draw_glint()
		var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 250.0)
		draw_string_outline(UITheme.get_theme().default_font, Vector2(-30, -26), "Ripe", HORIZONTAL_ALIGNMENT_CENTER, 60, 13, 3, Color.BLACK)
		draw_string(UITheme.get_theme().default_font, Vector2(-30, -26), "Ripe", HORIZONTAL_ALIGNMENT_CENTER, 60, 13, Color(1.0, 0.9, 0.5, 0.6 + 0.4 * pulse))


## Three small crosses that wink in turn over the ripe crop.
func _draw_glint() -> void:
	var clock := Time.get_ticks_msec() / 1000.0 + position.x * 0.013
	for index in GLINT_SPOTS.size():
		var phase := fposmod(clock * 0.7 + index * 0.37, 1.0)
		if phase > 0.35:
			continue
		var size := roundf(sin(phase / 0.35 * PI) * 3.0)
		var at: Vector2 = GLINT_SPOTS[index]
		var glow := Color(1.0, 0.86, 0.4, 0.95)
		draw_rect(Rect2(at.x - size, at.y, size * 2.0 + 1.0, 1.0), glow)
		draw_rect(Rect2(at.x, at.y - size, 1.0, size * 2.0 + 1.0), glow)
		draw_rect(Rect2(at.x, at.y, 1.0, 1.0), Color.WHITE)
