extends RefCounted


func test_defense_keeps_a_combo_and_shield_cost_scales(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	player._combo_count = 2
	player._combo_left = 0.2
	player._parried(player.global_position + Vector2.RIGHT * 20)
	t.equal(player._combo_count, 2, "a parry preserves the count")
	t.check(player._combo_left > 0.2, "a parry allows time to resume the combo")
	player._combo_left = 0.2
	player._dodged()
	t.equal(player._combo_left, Player.COMBO_DEFENSE_GRACE, "evading an actual hit preserves the combo")
	player._combo_left = 0.0
	player._keep_combo()
	t.equal(player._combo_left, 0.0, "defense cannot revive a spent combo")
	var shield := LootGenerator.make_equipment(1, 0, "shield")
	player.inventory.add(shield)
	t.equal(player.equipment.equip(shield, "off_hand"), "", "equip a shield")
	player.stamina.fill()
	player._start_block()
	player.parry_left = 0.0
	player.block_direction = Vector2.RIGHT
	var source := player.global_position + Vector2.RIGHT * 40
	var maximum := player.stamina.max_value
	t.check(not player.take_damage(player.health.max_health * 0.10, source), "a light hit can be blocked")
	var light := maximum - player.stamina.current
	t.check(light <= maximum * 0.05, "a light attack spends little stamina")
	var before := player.stamina.current
	t.check(not player.take_damage(player.health.max_health * 0.60, source), "a heavy attack can be blocked with a healthy stamina pool")
	t.check(before - player.stamina.current > light * 4.0, "heavy pressure takes much more stamina")
	Engine.time_scale = 1.0
	t.close_game()


func test_parry_needs_aim_and_timing(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	player.health.heal_full()
	player.stamina.fill()
	player._invulnerable_left = 0.0
	player._start_parry()
	player.parry_direction = Vector2.RIGHT
	var health := player.health.current
	t.check(player.take_damage(20.0, player.global_position + Vector2(-60, 0)), "a blow from behind gets past a parry")
	t.check(player.health.current < health, "and hurts")
	player._invulnerable_left = 0.0
	t.check(not player.take_damage(20.0, player.global_position + Vector2(60, 0)), "a blow from the way you parry is turned aside")
	t.equal(player.off_balance_left, 0.0, "a caught parry leaves you steady")
	t.check(player._parry_cooldown > 0.2, "a second parry needs its own timing")
	player._parry_cooldown = 0.0
	player._invulnerable_left = 0.0
	player.stamina.fill()
	player._start_parry()
	for frame in 90:
		if player.off_balance_left > 0.0:
			break
		await main.get_tree().physics_frame
	t.check(player.off_balance_left > 0.0, "a parry that catches nothing leaves you off balance")
	player.health.heal_full()
	player._invulnerable_left = 0.0
	var steady_hit := player.health.current
	player.off_balance_left = 0.0
	player.take_damage(20.0, player.global_position + Vector2(60, 0))
	steady_hit -= player.health.current
	player.health.heal_full()
	player._invulnerable_left = 0.0
	player.off_balance_left = Player.PARRY_MISS_SECONDS
	var shaky_hit := player.health.current
	player.take_damage(20.0, player.global_position + Vector2(60, 0))
	shaky_hit -= player.health.current
	t.check(shaky_hit > steady_hit, "blows land harder while off balance")
	Engine.time_scale = 1.0
	t.close_game()


func test_thrusts_draws_and_resisted_hits(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var spawner: EnemySpawner = main.get_node("Enemies")
	var enemy := spawner.spawn_at(player.global_position + Vector2(56, 0), 10)
	enemy.set_physics_process(false)
	enemy.health.max_health = 1000.0
	enemy.health.heal_full()
	enemy.shield = 0.0
	enemy.modifiers.clear()
	enemy._traits.clear()
	player.stats.set_modifiers("no_test_crits", {"critical_chance": {"flat": -1.0}})
	var before := enemy.health.current
	player.strike_arc(Vector2.RIGHT, 106.0, 50.0, 1.0, 0.0, null, true)
	var shaft := before - enemy.health.current
	enemy.global_position = player.global_position + Vector2(enemy.body_radius + 90.0, 0)
	before = enemy.health.current
	player.strike_arc(Vector2.RIGHT, 106.0, 50.0, 1.0, 0.0, null, true)
	t.check(shaft > 0.0 and is_equal_approx(before - enemy.health.current, shaft * Player.SPEAR_TIP_DAMAGE), "spear tip contact gets the spacing bonus")

	enemy._traits = ["armored"]
	enemy.velocity = Vector2.ZERO
	enemy._visual.scale.x = 1.0
	var front := enemy.global_position + Vector2.RIGHT * 35
	var rear := enemy.global_position + Vector2.LEFT * 35
	for hit in 3:
		enemy.take_damage(20.0, Vector2.ZERO, false, "daggers", "", 0, front)
	t.check(enemy._dagger_openings.is_empty(), "front hits do not open armor")
	for hit in 3:
		enemy.take_damage(20.0, Vector2.ZERO, false, "daggers", "", 0, rear)
	var dagger_damage := enemy.take_damage(20.0, Vector2.ZERO, false, "daggers", "", 0, front)
	var plain_arrow := enemy.take_damage(20.0, Vector2.ZERO, false, "bows")
	var drawn_arrow := enemy.take_damage(20.0, Vector2.ZERO, false, "bows", "", 0, Vector2.INF, Player.BOW_ARMOR_PIERCE)
	t.check(dagger_damage > plain_arrow, "three rear hits make subsequent daggers pierce armor")
	t.check(drawn_arrow > plain_arrow, "a drawn arrow pierces part of monster armor")
	enemy._combat_clock += Enemy.DAGGER_OPEN_SECONDS + 0.1
	t.equal(enemy.take_damage(20.0, Vector2.ZERO, false, "daggers", "", 0, front), plain_arrow, "the dagger opening expires")

	enemy.enemy_id = "giant_spider"
	var poison := enemy.take_damage(20.0, Vector2.ZERO, false, "daggers", "poison")
	for hit in 2:
		t.equal(enemy.take_damage(20.0, Vector2.ZERO, false, "daggers", "poison"), poison, "the resistance still applies before a breakthrough")
	t.check(enemy.take_damage(20.0, Vector2.ZERO, false, "daggers", "poison", 7) <= poison, "a teammate cannot consume your breakthrough")
	t.check(enemy.take_damage(20.0, Vector2.ZERO, false, "daggers", "poison") > poison, "the fourth resisted hit pierces some resistance")
	t.equal(enemy.take_damage(20.0, Vector2.ZERO, false, "daggers", "poison"), poison, "the breakthrough is spent on one hit")
	t.close_game()


func test_bow_inputs_and_spell_interruption(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var bow := Item.create("bow")
	player.attributes.points["agility"] = 10
	player.inventory.add(bow)
	t.equal(player.equipment.equip(bow, "weapon_2"), "", "equip a bow in the active hand")
	player.equipment.active_slot = "weapon_2"
	player.equipment.changed.emit()
	var prior_pad := GameSettings.using_pad
	GameSettings.using_pad = true
	player.face(Vector2.RIGHT)
	var shots := func() -> Array:
		return main.get_children().filter(func(node: Node) -> bool: return node is Projectile)
	Input.action_press("attack")
	for frame in 3:
		await t.tree.physics_frame
	t.check(player.bow_draw_share() > 0.0 and player.bow_draw_share() < 1.0, "a quick press starts a short draw")
	Input.action_release("attack")
	for frame in 3:
		await t.tree.physics_frame
	var arrows: Array = shots.call()
	t.check(not arrows.is_empty() and not arrows.back()._config.has("armor_pierce"), "quick release fires a normal arrow")
	await t.tree.create_timer(0.62, false).timeout
	Input.action_press("attack")
	await t.tree.create_timer(Player.BOW_DRAW_SECONDS + 0.13, false).timeout
	t.equal(player.bow_draw_share(), 1.0, "holding fills the draw meter")
	Input.action_release("attack")
	for frame in 3:
		await t.tree.physics_frame
	arrows = shots.call()
	t.check(not arrows.is_empty() and arrows.back()._config.get("armor_pierce", 0.0) == Player.BOW_ARMOR_PIERCE, "full release fires a piercing arrow")
	GameSettings.using_pad = prior_pad

	player.equipment.active_slot = "weapon_1"
	player.magic_school = "fire"
	player.state = Player.State.MOVE
	player.mana.fill()
	var spell := "spell_fire_bolt"
	var cost := player.abilities.mana_cost(spell)
	var original := player.mana.current
	t.check(player.abilities.use(spell), "a spell enters its windup")
	player._invulnerable_left = 0.0
	player.take_damage(3.0, player.global_position + Vector2.RIGHT * 32.0)
	t.check(is_equal_approx(player.mana.current, original - cost * (1.0 - AbilityUser.INTERRUPTED_MANA_REFUND)), "a real hit refunds part of the reserved mana")
	t.check(player.abilities.cooldowns.get(spell, INF) <= AbilityUser.INTERRUPTED_COOLDOWN, "an interrupted spell has a short retry cooldown")
	var count: int = shots.call().size()
	await t.tree.create_timer(0.16, false).timeout
	t.equal(player.state, Player.State.MOVE, "the interrupted spell exits recovery")
	t.check(shots.call().size() <= count, "the interrupted cast never releases")
	player.abilities.cooldowns.erase(spell)
	player.mana.fill()
	t.check(player.abilities.use(spell), "the spell can be cast again")
	await t.tree.create_timer(0.16, false).timeout
	var spent_mana := player.mana.current
	player._invulnerable_left = 0.0
	player.take_damage(3.0, player.global_position + Vector2.RIGHT * 32.0)
	t.equal(player.mana.current, spent_mana, "a hit after release does not refund mana")
	t.close_game()


func test_sanctuary_practice_and_summon_collision(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var dummy := t.tree.get_first_node_in_group("practice_dummies") as Enemy
	t.check(is_instance_valid(dummy), "the Sanctuary builds a practice target")
	t.equal(t.tree.get_nodes_in_group("practice_dummies").size(), 3, "three practice dummies stand in the training ring")
	if not is_instance_valid(dummy):
		return
	t.check(not dummy.is_in_group("enemies") and dummy.is_in_group("combat_targets"), "the dummy is hittable without affecting the enemy population")
	player.global_position = dummy.global_position - Vector2(35, 0)
	player.mana.current = 1.0
	var stand := player.nearest_prop()
	t.check(is_instance_valid(stand) and stand.global_position == dummy.global_position, "the training prop and target share a world position")
	if is_instance_valid(stand):
		stand.interact(player)
	t.check(player.is_practicing() and player.mana.current == player.mana.max_value, "interacting starts practice and refills mana")
	var hits: Array[float] = []
	var watch := func(_kind: String, damage: float) -> void: hits.append(damage)
	Events.damage_dealt.connect(watch)
	player.hit_enemy(dummy, 1.0, Vector2.ZERO)
	var numbers := dummy.get_parent().get_children().filter(func(node: Node) -> bool: return node is DamageNumber.PixelHit)
	t.check(numbers.any(func(node: Node2D) -> bool: return absf(node.global_position.x - dummy.global_position.x) < 12.0),
		"damage feedback appears at the target")
	for attack in 18:
		player.hit_enemy(dummy, 1.0, Vector2.ZERO)
	t.check(dummy.broken_left > 0.0 and not dummy.health.is_dead(), "the dummy can stagger and never dies")
	t.check(hits.is_empty(), "practice damage never grants mastery credit")
	Events.damage_dealt.disconnect(watch)
	var class_xp := player.class_xp
	t.check(player.abilities.use("u_flash_step"), "a practice skill can still run")
	t.equal(player.class_xp, class_xp, "practice skills give no class XP")
	var summons: Summons = player.get_node("Summons")
	summons.summon({"kind": "zombie", "count": 1}, Color.WHITE)
	t.check(not summons.minions.is_empty(), "the test uses a live summon")
	if not summons.minions.is_empty():
		var minion: CharacterBody2D = summons.minions[0]
		t.equal(player.collision_mask & minion.collision_layer, 0, "the player passes through summons")
		t.equal(minion.collision_mask & player.collision_layer, 0, "summons do not block the player from their side")
	t.close_game()
