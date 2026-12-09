extends Node2D
## Every wooden tree as the game shows it, through its own season material:
## standing, falling (first lean), lying, its log, and its stump, in each
## season. For checking tree art by eye. Saves trees_<season>_<half>.png
## into SHOTS_OUT. Run under a display, e.g.:
##   xvfb-run -a godot --path . --rendering-driver opengl3 --resolution 3000x880 res://tools/screens/trees.tscn
## (2560 x 1440 shows the 1280 x 720 view at twice its size.)

## In the project's 1280 x 720 view (the window scales it up).
const GAP := 125.0
const PER_SHOT := 10
const ROWS := [110.0, 240.0, 370.0, 500.0, 640.0]

var out := ""


func _ready() -> void:
	out = OS.get_environment("SHOTS_OUT")
	if out == "":
		out = OS.get_user_data_dir()
	if not out.ends_with("/"):
		out += "/"
	RenderingServer.set_default_clear_color(Color8(96, 136, 74))
	_run.call_deferred()


func _run() -> void:
	var looks: Array = Flora.WOODEN.duplicate()
	for season in 4:
		for half in ceili(looks.size() / float(PER_SHOT)):
			for child in get_children():
				child.queue_free()
			await get_tree().process_frame
			var part: Array = looks.slice(half * PER_SHOT, (half + 1) * PER_SHOT)
			for i in part.size():
				_column(part[i], 30.0 + i * GAP, season)
			for k in 4:
				await get_tree().process_frame
			await RenderingServer.frame_post_draw
			var name := "trees_%d_%d" % [season, half]
			get_viewport().get_texture().get_image().save_png(out + name + ".png")
			print("saved ", name)
	get_tree().quit()


func _material(look: int, season: int, still: bool) -> Material:
	var base := Seasons.material_for(look)
	var material := base.duplicate() as ShaderMaterial
	material.set_shader_parameter("season_a", season)
	material.set_shader_parameter("season_b", (season + 1) % 4)
	material.set_shader_parameter("season_blend", 0.0)
	material.set_shader_parameter("strength", 0.0)
	material.set_shader_parameter("gust_power", 0.0)
	if still:
		material.set_shader_parameter("sway_frames", -1)
	return material


func _column(look: int, x: float, season: int) -> void:
	var tree := Sprite2D.new()
	tree.texture = Flora.tall_texture(look)
	tree.region_enabled = true
	tree.region_rect = Flora.tall_region(look)
	tree.position = Vector2(x, ROWS[0] + Flora.tall_offset(look))
	tree.material = _material(look, season, false)
	add_child(tree)
	var frames := [Flora.FELL_TILT + 1, Flora.FELL_LYING, Flora.FELL_LOG, Flora.FELL_STUMP]
	for k in frames.size():
		var sprite := Flora.fell_sprite(look, frames[k], false)
		# As the game places it: where the standing picture sits, so the
		# shader takes it for the same tree.
		sprite.position = Vector2(x, ROWS[0] + Flora.tall_offset(look))
		sprite.offset.y += ROWS[k + 1] - ROWS[0] - Flora.tall_offset(look)
		if frames[k] != Flora.FELL_STUMP:
			sprite.material = _material(look, season, true)
		add_child(sprite)
