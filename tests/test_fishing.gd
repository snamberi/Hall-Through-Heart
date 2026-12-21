extends RefCounted


func test_open_water_waits_for_a_bite_and_can_be_fished_again(t: TestContext) -> void:
	t.close_game()
	var game := await t.game()
	var player: Player = game.get_node("Player")
	var world: World = game.get_node("World")
	var bank := world.world_to_cell(player.global_position) + Vector2i(0, -4)
	player.global_position = world.cell_to_world(bank)
	player.face(Vector2.RIGHT)
	player.hover_node = null
	player.hover_record = {}
	var used_pad := GameSettings.using_pad
	GameSettings.using_pad = true
	for x in range(4):
		world.generator.overrides[bank + Vector2i(x, 0)] = TerrainTiles.Type.DARK_GRASS
	t.equal(player.fishing_target(), Vector2.INF, "dry ground offers no cast")
	world.generator.overrides[bank + Vector2i(4, 0)] = TerrainTiles.Type.DEEP_WATER
	t.equal(player.fishing_target(), Vector2.INF, "water outside casting range offers no cast")
	world.generator.overrides[bank + Vector2i(1, 0)] = TerrainTiles.Type.SHALLOW_WATER
	var belt_rod := player.equipment.equipped.get("tool_rod") as Item
	var bag := player.inventory.items.duplicate()
	player.equipment.equipped.erase("tool_rod")
	player.inventory.items = bag.filter(func(item: Item) -> bool: return item.definition().get("tool", {}).get("kind", "") != "rod")
	t.equal(player.fishing_target(), Vector2.INF, "a cast still requires a fishing rod")
	player.inventory.items = bag
	if belt_rod:
		player.equipment.equipped["tool_rod"] = belt_rod
	var landing := player.fishing_target()
	t.check(landing != Vector2.INF and player.fishing_terrain_at(landing) == TerrainTiles.Type.SHALLOW_WATER, "a directional cast finds reachable shallows")
	t.check(player.fishing_spot_at(landing) == null, "the test water has no fishing spot")
	t.check(player._try_work(), "the normal gather input casts into open water")
	t.equal(player.state, Player.State.GATHER, "fishing holds the player in the gather state")
	t.check(is_instance_valid(player.fishing_cast), "open water creates a bobber")
	t.check(player.is_fishing(), "the animator sees a line out and holds the rod still")
	if not is_instance_valid(player.fishing_cast):
		GameSettings.using_pad = used_pad
		t.close_game()
		return
	t.equal(player.fishing_cast.global_position, landing, "the bobber lands in the selected water")
	t.check(player.gather_target == null, "open water does not create a resource node")
	var practiced: Array[float] = []
	player.professions.practised.connect(func(id: String, amount: float) -> void:
		if id == "fishing":
			practiced.append(amount)
	)

	player._process_gather(FishingCast.CAST_TIME + 0.05)
	t.equal(player.fishing_cast.bite_left(), 0.0, "casting gives way to a wait")
	Input.action_press("interact")
	player._process_gather(0.0)
	Input.action_release("interact")
	t.equal(player.state, Player.State.MOVE, "an early reel ends the attempt")

	player._try_work()
	player._process_gather(FishingCast.CAST_TIME + player.gather_seconds * 1.05 + FishingCast.BITE_TIME)
	t.equal(player.state, Player.State.MOVE, "an ignored bite expires")
	t.check(practiced.is_empty(), "misses yield no catch experience")

	player._try_work()
	player.fishing_cast.advance(player.fishing_cast._bite_at + 0.05)
	t.check(player.fishing_cast.perfect(), "the start of the bite window rewards quick timing")
	Input.action_press("move_left")
	player._process_gather(0.0)
	Input.action_release("move_left")
	t.equal(player.state, Player.State.MOVE, "movement cancels the cast")
	t.check(player.fishing_cast == null and player.equipment.working_tool == null, "canceling clears the bobber and rod")
	t.check(practiced.is_empty(), "moving away yields no catch experience")

	player._try_work()
	player.fishing_cast.advance(player.fishing_cast._bite_at + FishingCast.PERFECT_TIME + 0.05)
	t.check(player.fishing_cast.bite_left() > 0.0, "a bite is still catchable after the perfect window")
	Input.action_press("interact")
	player._process_gather(0.0)
	Input.action_release("interact")
	t.check(is_instance_valid(player.fishing_cast) and player.fishing_cast.reeling(), "pulling on the bite hooks the fish")
	t.check(practiced.is_empty(), "hooking alone gives no catch experience")
	_reel_in(player)
	t.equal(practiced.size(), 1, "reeling in a hooked fish awards fishing experience exactly once")
	t.equal(player.state, Player.State.MOVE, "success ends fishing")
	t.check(player.fishing_cast == null and player.equipment.working_tool == null, "success clears the bobber and rod")
	t.check(player._try_work(), "the same open water can be fished again after a catch")
	player._stop_gathering()

	world.generator.overrides[bank + Vector2i(1, 0)] = TerrainTiles.Type.DEEP_WATER
	landing = player.fishing_target()
	t.check(landing != Vector2.INF and player.fishing_terrain_at(landing) == TerrainTiles.Type.DEEP_WATER, "a cast from shore reaches deep water")
	if landing == Vector2.INF:
		GameSettings.using_pad = used_pad
		t.close_game()
		return
	var spot := ResourceNode.create("fishing_spot", world.world_to_cell(landing), landing)
	game.add_child(spot)
	spot.rich = true
	t.equal(player.fishing_spot_at(landing), spot, "a nearby shoal is available as a bonus")
	t.equal(player.fishing_spot_at(landing + Vector2(30, 0)), null, "water away from the shoal has ordinary odds")
	t.check(GatherDB.FISH_TREASURE_CHANCE[spot.fishing_water()] > GatherDB.FISH_TREASURE_CHANCE[GatherDB.FishingWater.OPEN], "a shoal has better treasure odds")
	player._try_work()
	t.equal(player.gather_target, spot, "casting at a shoal applies its bonus")
	if is_instance_valid(player.fishing_cast):
		player.fishing_cast.advance(player.fishing_cast._bite_at + 0.05)
		Input.action_press("interact")
		player._process_gather(0.0)
		Input.action_release("interact")
		t.check(not spot.is_queued_for_deletion(), "a hooked shoal fish is not landed until reeled in")
		_reel_in(player)
	t.check(spot.is_queued_for_deletion(), "landing a shoal catch uses up the local bonus")
	t.check(player._try_work() and player.gather_target == null, "water stays fishable after a shoal is used")
	player._stop_gathering()
	GameSettings.using_pad = used_pad
	t.close_game()


func test_the_float_nibbles_before_a_bite_and_goes_under_on_it(t: TestContext) -> void:
	var cast := FishingCast.new()
	cast.setup(Vector2(-30, -20), 3.0)
	for at: float in cast._nibbles:
		t.check(at > FishingCast.CAST_TIME and at < cast._bite_at - 0.3, "a nibble comes during the wait, never on the bite")
	cast.advance(FishingCast.CAST_TIME * 0.5)
	t.check(cast._float_at().y < -5.0, "mid-cast the float is up in the air")
	cast.advance(cast._bite_at)
	t.check(cast._float_at().y > 1.0, "on a bite the float is dragged under")
	t.check(not cast._drops.is_empty(), "and the water splashes")
	t.check(cast.perfect(), "the first moments of a bite are a perfect hook")
	cast.free()


## Reels in a hooked fish the careful way: holding while the line is loose
## and letting go before it gets tight.
func _reel_in(player: Player) -> void:
	for step in 2000:
		if not is_instance_valid(player.fishing_cast):
			break
		var hold: bool = player.fishing_cast.tension < 0.5
		if hold:
			Input.action_press("interact")
		player._process_gather(0.05)
		Input.action_release("interact")


func test_the_reel_lands_snaps_or_slips(t: TestContext) -> void:
	var cast := FishingCast.new()
	cast.setup(Vector2(-30, -20), 1.0)
	cast.hook("treasure", 0)
	t.check(cast.reeling() and not cast.escaped() and cast.bite_left() == 0.0, "a hooked fish stays on and the bite no longer runs out")
	var result := ""
	for step in 2000:
		result = cast.reel_step(0.05, cast.tension < 0.5)
		if result != "":
			break
	t.equal(result, "caught", "keeping the line in the green brings the catch in")
	t.check(cast.clean, "a reel that never went into the red is clean")

	cast.hook("treasure", 0)
	result = ""
	for step in 400:
		result = cast.reel_step(0.05, true)
		if result != "":
			break
	t.equal(result, "snapped", "holding on and on snaps the line")
	t.check(not cast.clean, "and that reel went into the red")

	cast.hook("treasure", 0)
	result = ""
	for step in 400:
		result = cast.reel_step(0.05, false)
		if result != "":
			break
	t.equal(result, "slipped", "a line left slack lets the fish slip the hook")

	cast.hook("treasure", 1)
	var perfect_start := cast.progress
	cast.hook("treasure", 0)
	t.check(perfect_start > cast.progress, "a perfect hook starts the reel further along")
	t.check(FishingCast.difficulty_of("treasure") > 0.0 and FishingCast.difficulty_of("treasure") < 1.0, "treasure fights middling hard")
	cast.free()
