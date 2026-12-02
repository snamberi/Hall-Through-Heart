extends RefCounted
## The world colour filter must cover its CanvasLayer's viewport.


func test_colour_grade_covers_the_viewport(t: TestContext) -> void:
	var layer := CanvasLayer.new()
	t.tree.root.add_child(layer)
	var grade = load("res://scripts/effects/color_grade.gd").new()
	layer.add_child(grade)
	await t.frames(2)
	t.check(grade.size.x > 0.0 and grade.size.y > 0.0, "colour filter must have a drawable area")
	t.equal(grade.size, t.tree.root.get_visible_rect().size, "colour filter covers the whole viewport")
	grade.apply(0.5, 1.0, "", false)
	t.check(grade.visible, "daylight colour filter is visible")
	t.check(float(grade.material.get_shader_parameter("daylight_lift")) > 0.0, "daylight lifts midtones")
	grade.apply(0.0, 1.0, "", false)
	t.equal(float(grade.material.get_shader_parameter("daylight_lift")), 0.0, "midnight gets no daylight lift")
	grade.apply(0.5, 0.0, "", false)
	t.check(not grade.visible, "disabled shaders hide the filter")
	layer.queue_free()
	await t.frames(2)
