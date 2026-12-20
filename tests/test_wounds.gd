extends RefCounted
## Injuries are seen on the player: what struck decides the kind of wound,
## the share of health it took decides its size, and healing closes them
## until full health clears them.


func test_monsters_wound_their_own_way(t: TestContext) -> void:
	t.equal(PlayerWounds.classify({"id": "grey_wolf", "attack": "pounce"}, "")["kind"], "bite", "a wolf bites")
	t.equal(PlayerWounds.classify({"id": "bear", "attack": "swipe"}, "")["kind"], "claw", "a bear rakes with its claws")
	t.equal(PlayerWounds.classify({"id": "goblin_raider", "attack": "swipe"}, "")["kind"], "slash", "a goblin's blade cuts")
	t.equal(PlayerWounds.classify({"id": "bone_archer", "attack": "shoot"}, "")["kind"], "stab", "an arrow pierces")
	t.equal(PlayerWounds.classify({"id": "crag_golem", "attack": "slam"}, "")["kind"], "blunt", "a golem bruises")
	t.equal(PlayerWounds.classify({"id": "cinder_imp", "attack": "shoot"}, "fire")["kind"], "burn", "fire bolts burn")
	t.equal(PlayerWounds.classify({"id": "bog_slime", "attack": "spit"}, "poison")["kind"], "acid", "slime spit eats the skin")
	t.equal(PlayerWounds.classify({"id": "rot_cultist", "attack": "shoot"}, "shadow")["kind"], "hex", "shadow magic leaves a hex")
	t.equal(PlayerWounds.classify({}, "storm")["kind"], "shock", "lightning scars")
	var spider := PlayerWounds.classify({"id": "giant_spider", "attack": "pounce"}, "poison")
	t.equal(spider["kind"], "bite", "a spider bites")
	t.equal(spider["taint"], "poison", "and its bite is rimmed in venom")


func test_size_follows_share_of_health(t: TestContext) -> void:
	t.equal(PlayerWounds._tier(0.01), 0, "a scratch")
	t.equal(PlayerWounds._tier(0.05), 1, "a small wound")
	t.equal(PlayerWounds._tier(0.12), 2, "a medium wound")
	t.equal(PlayerWounds._tier(0.2), 3, "a deep wound")
	t.equal(PlayerWounds._tier(0.4), 4, "a grievous wound")


func test_healing_closes_wounds(t: TestContext) -> void:
	var game := await t.game()
	var player := game.get_tree().get_first_node_in_group("player") as Player
	t.check(player.wounds != null, "the player carries wounds")
	if player.wounds == null:
		return
	player.health.heal_full()
	player.wounds.clear()
	player.dev_wound("slash", 0.2)
	player.dev_wound("bite", 0.1, -1)
	t.check(player.wounds.wounds.size() >= 1, "blows open wounds")
	var before := 0.0
	for wound: Dictionary in player.wounds.wounds:
		before += float(wound["amount"])
	t.check(not player.wounds.wounds[0]["pattern"].is_empty(), "a wound has pixels to draw")
	player.health.heal(player.health.max_health * 0.1)
	var after := 0.0
	for wound: Dictionary in player.wounds.wounds:
		after += float(wound["amount"])
	t.check(after < before, "healing shrinks them")
	player.health.heal_full()
	t.equal(player.wounds.wounds.size(), 0, "full health closes every wound")
