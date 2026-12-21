extends RefCounted
## Eating is seen: the near hand brings the food up, two bites with crumbs,
## and down again, once, whenever food is eaten (by a key or by itself).


func _row(name: String) -> Dictionary:
	for row: Dictionary in PlayerAnimator.ROWS:
		if row["name"] == name:
			return row
	return {}


func test_eating_row_plays_once(t: TestContext) -> void:
	var row := _row("eat")
	t.check(not row.is_empty(), "the sheets have an eating row")
	t.check(not bool(row.get("loop", true)), "eating never loops")
	t.equal(EatingFx.EAT_HANDS.FOOD.size(), int(row.get("frames", 0)), "the food has a place in each frame of eating")
	var sheet := load("res://assets/sprites/player_sheet.png") as Texture2D
	t.check(sheet.get_height() >= (int(row["row"]) + 1) * PlayerAnimator.FRAME_SIZE, "the body sheet is drawn down to the eating row")
	# The menus share these frames; nothing may switch eating to looping.
	var frames := BodyFit.body(Appearance.DEFAULT)
	t.check(not frames.get_animation_loop("eat"), "the shared body frames do not loop eating")


func test_food_is_bitten_twice(t: TestContext) -> void:
	var pictures := EatingFx._pictures_of(Item.create("bread"))
	t.equal(pictures.size(), 3, "bread is held whole, bitten once, bitten twice")
	if pictures.size() < 3:
		return
	var solid: Array[int] = []
	for picture: Texture2D in pictures:
		var image := picture.get_image()
		var count := 0
		for y in image.get_height():
			for x in image.get_width():
				if image.get_pixel(x, y).a > 0.0:
					count += 1
		solid.append(count)
	t.check(solid[0] > 0, "the bread is drawn")
	t.check(solid[1] < solid[0] and solid[2] < solid[1], "each bite takes some of it away")


func test_eating_plays_and_ends(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	for node in main.get_tree().get_nodes_in_group("enemies"):
		node.queue_free()
	await t.frames(2)
	var animator: PlayerAnimator = player.get_node("Visual/Sprite")
	player.hunger.fullness = 0.1
	player.inventory.add(Item.create("bread", 2), false)
	var bread: Item = null
	for item: Item in player.inventory.items:
		if item.id == "bread":
			bread = item
	# The game is shared with the tests before: start from a player standing
	# still, with no swing or dash of theirs still under way.
	player.state = Player.State.MOVE
	player.velocity = Vector2.ZERO
	animator._busy = ""
	player.use_item(bread)
	await t.frames(2)
	t.equal(String(animator.animation), "eat", "eating bread plays the eating animation")
	t.check(animator._meal != null and is_instance_valid(animator._meal), "the bread is held in the hand")
	t.check(animator._layers["weapon"].self_modulate.a < 0.5, "the weapon is put away while eating")
	# Long enough for the meal and the safeguard: it must be over by then.
	await t.tree.create_timer(PlayerAnimator.EAT_SECONDS + PlayerAnimator.BUSY_GRACE + 0.3).timeout
	t.check(String(animator.animation) != "eat", "eating ends by itself")
	t.check(animator._layers["weapon"].self_modulate.a > 0.5, "the weapon is back in hand")
	await t.tree.create_timer(EatingFx.LIE + 1.0).timeout
	t.check(not is_instance_valid(animator._meal), "the meal and its crumbs are gone")
