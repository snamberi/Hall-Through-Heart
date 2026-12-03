extends RefCounted


func test_cave_exit_guide(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var instances: Instances = main.get_node("Instances")
	var overlay: OverlayHUD = main.get_node("OverlayHUD")
	var old_arrows := GameSettings.quest_arrows
	GameSettings.quest_arrows = true
	instances.enter_cave(12345, 6, false, func() -> void: pass)
	var room := instances.room
	t.check(is_instance_valid(room.cave_exit), "the guide targets the cave's actual ladder")
	t.equal(overlay._hidden_cave_exit(), Vector2.INF, "the guide stays hidden by the entrance")
	player.global_position = room.cell_position(room.floor_by_distance()[0])
	player.reset_physics_interpolation()
	player.camera.reset_smoothing()
	await t.tree.physics_frame
	await t.tree.physics_frame
	t.equal(overlay._cave_exit, room.cave_exit.global_position, "moving deep into the cave points back to the exit")
	GameSettings.quest_arrows = false
	t.equal(overlay._hidden_cave_exit(), Vector2.INF, "the arrows preference applies to cave exits")
	GameSettings.quest_arrows = true
	instances.leave()
	t.equal(overlay._hidden_cave_exit(), Vector2.INF, "the guide disappears when you leave")
	GameSettings.quest_arrows = old_arrows


func test_sprint_feedback_and_potion_cooldown(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var hud := main.get_node("HUD")
	var prior_mode := GameSettings.sprint_mode
	var prior_sound := GameSettings.low_stamina_sound
	GameSettings.sprint_mode = "toggle"
	GameSettings.low_stamina_sound = false
	player.sprinting = false
	player.stamina.current = player.stamina.max_value * 0.16
	Input.action_press("sprint")
	for frame in 2:
		await t.tree.physics_frame
	t.equal(hud._sprint_notice.text, "Sprint", "the sprint toggle shows its mode beside stamina")
	t.check(hud._sprint_notice.visible, "the notice is displayed")
	Input.action_release("sprint")
	Input.action_press("move_right")
	player.stamina.current = player.stamina.max_value * 0.14
	for frame in 2:
		await t.tree.physics_frame
	t.check(not player._sprint_warned, "the quiet cue is optional")
	GameSettings.low_stamina_sound = true
	for frame in 2:
		await t.tree.physics_frame
	t.check(player._sprint_warned, "the cue fires once as sprint stamina runs low")
	Input.action_release("move_right")
	Input.action_press("sprint")
	for frame in 2:
		await t.tree.physics_frame
	t.equal(hud._sprint_notice.text, "Walk", "turning off sprint shows Walk")
	Input.action_release("sprint")
	player.stamina.fill()
	for frame in 2:
		await t.tree.physics_frame
	t.check(not player._sprint_warned, "recovering stamina re-arms the cue")
	GameSettings.sprint_mode = prior_mode
	GameSettings.low_stamina_sound = prior_sound

	player.potion_cooldown_left = 0.0
	var potion := Item.create("health_potion", 2)
	player.inventory.add(potion)
	player.hotbar.set_quick(potion)
	t.equal(player.hotbar.use_quick(), "", "the held quick-use potion can be used")
	t.check(player.hotbar.quick_cooldown_text().ends_with("s"), "the quick-use potion displays seconds remaining")
	player.potion_cooldown_left = 2.1
	t.equal(player.hotbar.quick_cooldown_text(), "3s", "the countdown rounds up while the potion is unavailable")
	player.hotbar.quick_id = ""
	t.equal(player.hotbar.quick_display_item().id, "health_potion", "an unassigned quick slot shows its fallback potion")
	t.equal(player.hotbar.quick_cooldown_text(), "3s", "the fallback uses the same timer")
	player.hotbar.quick_id = "bread"
	t.equal(player.hotbar.quick_cooldown_text(), "", "food without the potion timer stays ready")
	player.hotbar.quick_id = "health_potion"
	player.potion_cooldown_left = 0.0
	t.equal(player.hotbar.quick_cooldown_text(), "", "the countdown clears as soon as the potion is ready")
	t.close_game()
