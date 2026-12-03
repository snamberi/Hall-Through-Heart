extends RefCounted
## Exercise the running player's movement during the actual skill coroutines.


func test_steering_during_skills(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var old_mask := player.collision_mask
	player.collision_mask = 0
	var start := player.global_position
	for shape: String in ["arc", "flurry", "spin", "slam", "shot", "chain", "summon"]:
		var id := _first(shape)
		player.global_position = start
		player.velocity = Vector2(100, 0)
		player.abilities._run(id, AbilityDB.ABILITIES[id])
		t.equal(player.state, Player.State.ABILITY, "%s is casting" % shape)
		t.check(player.velocity.x > 0, "%s does not stop movement at cast start" % shape)
		t.check(not player.abilities.use(id), "%s cannot overlap another cast" % shape)
		Input.action_press("move_right")
		await t.tree.create_timer(0.07, false).timeout
		t.check(player.global_position.x > start.x, "%s moves while casting" % shape)
		Input.action_release("move_right")
		Input.action_press("move_down")
		await t.tree.create_timer(0.08, false).timeout
		t.check(player.velocity.y > 0, "%s can steer during casting" % shape)
		await t.tree.create_timer(1.2, false).timeout
		t.equal(player.state, Player.State.MOVE, "%s finishes" % shape)
		t.check(player.velocity.y > 0, "%s keeps moving after recovery" % shape)
		Input.action_release("move_down")
	player.collision_mask = old_mask
	player.global_position = start
	player.velocity = Vector2.ZERO


func test_travelling_skills_keep_their_motion(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var old_mask := player.collision_mask
	player.collision_mask = 0
	var start := player.global_position
	for shape: String in ["dash", "leap"]:
		player.global_position = start
		var ability: Dictionary = AbilityDB.ABILITIES[_first(shape)]
		if shape == "dash":
			player.abilities._dash(ability, Vector2.RIGHT, 0.0)
		else:
			player.abilities._leap(ability, Vector2.RIGHT, 0.0)
		Input.action_press("move_down")
		await t.tree.create_timer(0.08, false).timeout
		t.check(player.global_position.x > start.x, "%s keeps its travel" % shape)
		t.check(absf(player.velocity.y) < 0.01, "%s is not redirected by walking" % shape)
		await t.tree.create_timer(0.3, false).timeout
		t.check(player.velocity.y > 0, "%s permits steering after landing" % shape)
		await t.tree.create_timer(0.3, false).timeout
		player.end_ability()
		Input.action_release("move_down")
	player.collision_mask = old_mask
	player.global_position = start
	player.velocity = Vector2.ZERO


func _first(shape: String) -> String:
	for id: String in AbilityDB.ABILITIES:
		if AbilityDB.ABILITIES[id]["shape"] == shape:
			return id
	return ""
