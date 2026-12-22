extends RefCounted
## Joined fences block along their rails, not only at their posts: the
## player can't slip between two pieces of a run, a gap left in a run is
## still a way through, and shots still pass over a fence.

const STEP := Prop.TILE_STEP

var _player: Player
var _arena: Node2D
var _saved_position: Vector2
var _was_processing := true
var _was_indoors := false


func _set_up(t: TestContext) -> void:
	var main := await t.game()
	_player = main.get_node("Player")
	_saved_position = _player.global_position
	_was_indoors = _player.indoors
	_was_processing = _player.is_physics_processing()
	_player.indoors = true
	_player.set_physics_process(false)
	_arena = Node2D.new()
	_arena.position = Room.ORIGIN
	main.add_child(_arena)


func _clean_up() -> void:
	_arena.queue_free()
	_player.global_position = _saved_position
	_player.indoors = _was_indoors
	_player.set_physics_process(_was_processing)


## A fence piece standing on tile `cell` of the arena, as one is built.
func _fence(cell: Vector2i, solid: float = float(Buildings.KINDS["fence"]["solid"])) -> Prop:
	var prop := Prop.create_decor(Prop.Decor.FENCE, Vector2(cell) * STEP + Vector2.ONE * STEP * 0.5, solid)
	_arena.add_child(prop)
	return prop


## Walks the player from `from` by `by` and says where they ended up.
func _walk(t: TestContext, from: Vector2, by: Vector2) -> Vector2:
	_player.global_position = _arena.to_global(from)
	await t.tree.physics_frame
	for i in 12:
		_player.move_and_collide(by / 12.0)
	return _arena.to_local(_player.global_position)


func test_the_player_cannot_slip_between_joined_fences(t: TestContext) -> void:
	# Built fences, and the thinner ones the world puts round the training
	# ring, graveyards and farms (their posts alone left a gap to walk).
	for solid: float in [float(Buildings.KINDS["fence"]["solid"]), 8.0]:
		await _cannot_slip(t, solid)


func _cannot_slip(t: TestContext, solid: float) -> void:
	await _set_up(t)
	# A run going east-west, and one going north-south.
	var across: Array = [_fence(Vector2i(0, 0), solid), _fence(Vector2i(1, 0), solid), _fence(Vector2i(2, 0), solid)]
	var down: Array = [_fence(Vector2i(6, 0), solid), _fence(Vector2i(6, 1), solid), _fence(Vector2i(6, 2), solid)]
	Prop.join_runs(across + down)
	await t.tree.physics_frame
	await t.tree.physics_frame
	for prop: Prop in across + down:
		t.check(prop.get_node_or_null("Rails") != null, "a joined fence has no rails to block with")
	# Straight down at the middle of a rail, between two posts.
	var between: Vector2 = (across[0].position + across[1].position) * 0.5
	var end := await _walk(t, between + Vector2(0, -60), Vector2(0, 120))
	t.check(end.y < between.y, "the player walked through an east-west fence between its posts (ended at %s)" % end)
	end = await _walk(t, between + Vector2(0, 60), Vector2(0, -120))
	t.check(end.y > between.y, "the player walked north through an east-west fence (ended at %s)" % end)
	# Straight across a north-south run, between its posts.
	between = (down[1].position + down[2].position) * 0.5
	end = await _walk(t, between + Vector2(-60, 0), Vector2(120, 0))
	t.check(end.x < between.x, "the player walked through a north-south fence between its posts (ended at %s)" % end)
	# At a slant, sliding along the rail.
	between = (across[1].position + across[2].position) * 0.5
	end = await _walk(t, between + Vector2(-20, -60), Vector2(30, 120))
	t.check(end.y < between.y, "the player slid through an east-west fence at a slant (ended at %s)" % end)
	_clean_up()


func test_a_gap_in_a_run_is_still_a_way_through(t: TestContext) -> void:
	await _set_up(t)
	var pieces: Array = [_fence(Vector2i(0, 0)), _fence(Vector2i(1, 0)), _fence(Vector2i(3, 0)), _fence(Vector2i(4, 0))]
	Prop.join_runs(pieces)
	await t.tree.physics_frame
	await t.tree.physics_frame
	var gap := Vector2(2, 0) * STEP + Vector2.ONE * STEP * 0.5
	var end := await _walk(t, gap + Vector2(0, -60), Vector2(0, 120))
	t.check(end.y > gap.y + 40.0, "the player could not walk through a gap left in a fence (ended at %s)" % end)
	# Taking a piece away opens the run there.
	var middle := pieces[1] as Prop
	pieces.erase(middle)
	middle.free()
	Prop.join_runs(pieces)
	await t.tree.physics_frame
	await t.tree.physics_frame
	t.check((pieces[0] as Prop).get_node_or_null("Rails") == null, "a fence left on its own keeps its rails")
	var opened := Vector2(1, 0) * STEP + Vector2.ONE * STEP * 0.5
	end = await _walk(t, opened + Vector2(0, -60), Vector2(0, 120))
	t.check(end.y > opened.y + 40.0, "the player could not walk where a fence was taken away (ended at %s)" % end)
	_clean_up()


func test_walk_through_fences_and_previews_stay_walk_through(t: TestContext) -> void:
	await _set_up(t)
	var pieces: Array = [_fence(Vector2i(0, 0), 0.0), _fence(Vector2i(1, 0), 0.0)]
	Prop.join_runs(pieces)
	for prop: Prop in pieces:
		t.check(prop.get_node_or_null("Rails") == null, "scenery fence got rails")
	# The builder's preview joins like a real piece and must not block.
	var probe := Prop.create_decor(Prop.Decor.FENCE, Vector2.ZERO)
	probe.set_join(Prop.Join.EAST | Prop.Join.WEST)
	probe.set_rails([Vector2(STEP, 0), Vector2(-STEP, 0)])
	t.check(probe.get_node_or_null("Rails") == null, "the preview fence got rails")
	probe.free()
	_clean_up()


func test_shots_pass_over_fences_but_not_palisades(t: TestContext) -> void:
	await _set_up(t)
	var fences: Array = [_fence(Vector2i(0, 0)), _fence(Vector2i(1, 0)), _fence(Vector2i(2, 0))]
	Prop.join_runs(fences)
	var stakes: Array = []
	for x in range(6, 9):
		var stake := Prop.create_decor(Prop.Decor.PALISADE, Vector2(x, 0) * STEP + Vector2.ONE * STEP * 0.5, float(Buildings.KINDS["palisade"]["solid"]))
		_arena.add_child(stake)
		stakes.append(stake)
	Prop.join_runs(stakes)
	await t.tree.physics_frame
	await t.tree.physics_frame
	var over: Vector2 = (fences[0].position + fences[1].position) * 0.5
	_player.global_position = _arena.to_global(over + Vector2(0, -80))
	t.check(_player.has_line_to(_arena.to_global(over + Vector2(0, 80))), "a fence's rails block the player's line of sight")
	var wall: Vector2 = (stakes[0].position + stakes[1].position) * 0.5
	_player.global_position = _arena.to_global(wall + Vector2(0, -80))
	t.check(not _player.has_line_to(_arena.to_global(wall + Vector2(0, 80))), "the player sees through a palisade")
	_clean_up()
