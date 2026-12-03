extends RefCounted
## Exercise real enemy movement and collision in a small combat room.

var _arena: Node2D
var _player: Player
var _saved_position: Vector2
var _was_indoors: bool
var _was_processing: bool
var _saved_invulnerability: float
var _world: World
var _was_streaming: bool


func test_husk_routes_around_a_corner(t: TestContext) -> void:
	await _set_up(t, Vector2(110, 0))
	_wall(Vector2.ZERO, Vector2(20, 150))
	_wall(Vector2(-45, -75), Vector2(90, 20))
	await t.tree.physics_frame
	var husk := _enemy("husk", Vector2(-120, 0))
	for step in 250:
		await t.tree.physics_frame
		if husk.state == Enemy.State.WINDUP:
			break
	t.equal(husk.state, Enemy.State.WINDUP, "husk navigates around the corner and reaches attack range")
	t.check(husk.position.x > 20.0, "husk must get around the wall before attacking")
	await _clean_up(t)


func test_husks_use_a_narrow_doorway(t: TestContext) -> void:
	await _set_up(t, Vector2(126, 45))
	_wall(Vector2(0, -76), Vector2(20, 208))
	_wall(Vector2(0, 176), Vector2(20, 208))
	await t.tree.physics_frame
	var front := _enemy("husk", Vector2(-79, 12))
	var rear := _enemy("husk", Vector2(-119, 42))
	var front_first := false
	for step in 250:
		await t.tree.physics_frame
		if front.position.x > 22.0 and rear.position.x < 0.0:
			front_first = true
		if rear.position.x > 22.0:
			break
	t.check(front_first and rear.position.x > 22.0, "both husks pass the doorway with the front enemy leading")
	await _clean_up(t)


func test_pack_spreads_and_archer_respects_cover(t: TestContext) -> void:
	await _set_up(t, Vector2(120, 0))
	_wall(Vector2.ZERO, Vector2(20, 144))
	await t.tree.physics_frame
	var archer := _enemy("bone_archer", Vector2(-108, 0))
	var shot_from_cover := false
	for step in 240:
		await t.tree.physics_frame
		if archer.state == Enemy.State.WINDUP:
			shot_from_cover = not archer._clear_line(archer.global_position, _player.global_position)
			break
	t.equal(archer.state, Enemy.State.WINDUP, "archer moves until it has a shot")
	t.check(not shot_from_cover, "archer does not wind up through a wall")
	_player.global_position = _arena.to_global(Vector2(160, 310))
	archer.position = Vector2(80, 310)
	archer.state = Enemy.State.CHASE
	archer._reset_pursuit()
	for step in 28:
		await t.tree.physics_frame
	t.check(archer.position.x < 55.0 and archer.state == Enemy.State.CHASE, "archer backs away from a player who closes in")
	archer.queue_free()
	await t.tree.physics_frame
	_player.global_position = _arena.to_global(Vector2(200, 350))
	var front := _enemy("husk", Vector2(105, 350))
	var top := _enemy("husk", Vector2(68, 339))
	var bottom := _enemy("husk", Vector2(68, 361))
	var outer_top := top.position.y
	var outer_bottom := bottom.position.y
	for step in 65:
		await t.tree.physics_frame
		outer_top = minf(outer_top, top.position.y)
		outer_bottom = maxf(outer_bottom, bottom.position.y)
	t.check(outer_top < 326.0 and outer_bottom > 374.0, "followers fan out on both sides in the open (%s, %s)" % [outer_top, outer_bottom])
	t.check(absf(front.position.y - 350.0) < 16.0, "lead enemy takes the direct approach")
	await _clean_up(t)


func _set_up(t: TestContext, player_at: Vector2) -> void:
	var main := await t.game()
	_player = main.get_node("Player")
	_world = main.get_node("World")
	_was_streaming = _world.is_processing()
	_world.set_process(false)
	_saved_position = _player.global_position
	_was_indoors = _player.indoors
	_was_processing = _player.is_physics_processing()
	_saved_invulnerability = _player._invulnerable_left
	_player.indoors = true
	_player.set_physics_process(false)
	_player.grant_invulnerability(20.0)
	_arena = Node2D.new()
	_arena.position = Room.ORIGIN
	main.add_child(_arena)
	_player.global_position = _arena.to_global(player_at)


func _clean_up(t: TestContext) -> void:
	_arena.queue_free()
	_player.global_position = _saved_position
	_player.indoors = _was_indoors
	_player._invulnerable_left = _saved_invulnerability
	_player.set_physics_process(_was_processing)
	_world.set_process(_was_streaming)
	await t.frames(2)


func _enemy(kind: String, at: Vector2) -> Enemy:
	var enemy: Enemy = preload("res://scenes/enemies/enemy.tscn").instantiate()
	enemy.target = _player
	enemy.position = at
	enemy.configure(1, Enemy.Rank.NORMAL, kind)
	_arena.add_child(enemy)
	enemy.state = Enemy.State.CHASE
	return enemy


func _wall(at: Vector2, size: Vector2) -> void:
	var body := StaticBody2D.new()
	body.collision_layer = TerrainTiles.WALL_COLLISION
	body.collision_mask = 0
	body.position = at
	var shape := RectangleShape2D.new()
	shape.size = size
	var collider := CollisionShape2D.new()
	collider.shape = shape
	body.add_child(collider)
	_arena.add_child(body)

