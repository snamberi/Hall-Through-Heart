extends RefCounted
## Run with a renderer (no --headless), TESTS_ONLY=wind.
## Compare real shader output with an ordinary sprite, including tint and alpha.


func test_wind_preserves_texture_colour(t: TestContext) -> void:
	if DisplayServer.get_name() == "headless":
		print("SKIP wind pixel comparison: requires a renderer")
		return
	var view := SubViewport.new()
	view.size = Vector2i(32, 32)
	view.transparent_bg = true
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	t.tree.root.add_child(view)
	var sprite := Sprite2D.new()
	var pixels := Image.create(8, 8, false, Image.FORMAT_RGBA8)
	pixels.fill(Color(0.4, 0.7, 0.25, 0.75))
	sprite.texture = ImageTexture.create_from_image(pixels)
	sprite.position = Vector2(16, 16)
	sprite.modulate = Color(0.8, 0.9, 0.7, 0.8)
	view.add_child(sprite)
	for frame in 3:
		await RenderingServer.frame_post_draw
	var expected := view.get_texture().get_image().get_pixel(16, 16)
	for code: String in [Wind.SHADER, Wind.LEAFY_SHADER]:
		var shader := Shader.new()
		shader.code = code
		var material := ShaderMaterial.new()
		material.shader = shader
		material.set_shader_parameter("strength", 0.0)
		material.set_shader_parameter("gust_power", 0.0)
		material.set_shader_parameter("modes", Vector4.ZERO)
		material.set_shader_parameter("canopy_line", 1.0)
		sprite.material = material
		for frame in 3:
			await RenderingServer.frame_post_draw
		var actual := view.get_texture().get_image().get_pixel(16, 16)
		for channel in 4:
			t.check(absf(actual[channel] - expected[channel]) < 0.015,
				"wind shader must apply texture/tint/alpha once: channel %d expected %s got %s" % [channel, expected, actual])
	view.queue_free()
	await t.frames(2)
