extends RefCounted
## Characters and creatures, drawn and shown: people seen from every side
## and each class at rest, tools in villagers' hands and gear on others,
## monsters' hit frames, rank outlines and deaths, summoned allies drawn for
## themselves, pets at their ease, and riders' legs on their mounts.


func test_people_are_drawn_from_every_side(t: TestContext) -> void:
	var rows := PlayerAnimator.ROWS.map(func(row: Dictionary) -> String: return row["name"])
	for name: String in ["idle_back", "walk_back", "run_back", "idle_side", "walk_side", "run_side"]:
		t.check(name in rows, "the sheets have %s" % name)
	var deepest := 0
	for row: Dictionary in PlayerAnimator.ROWS:
		deepest = maxi(deepest, int(row.get("row", PlayerAnimator.ROWS.find(row))))
		deepest = maxi(deepest, int(row.get("wrap_row", 0)))
	for path: String in ["res://assets/sprites/player_sheet.png", "res://assets/sprites/looks/hair_0.png", "res://assets/sprites/layers/chest_plate_1.png"]:
		var sheet: Texture2D = load(path)
		t.check(sheet.get_height() >= (deepest + 1) * PlayerAnimator.FRAME_SIZE, "%s holds every row" % path.get_file())
	t.equal(PlayerAnimator.view_of(Vector2(0, -100)), "front", "going up, still seen from the front")
	t.equal(PlayerAnimator.view_of(Vector2(100, 10)), "front", "going sideways, seen from the front")
	t.equal(PlayerAnimator.view_of(Vector2(0, 100)), "front", "coming down, from the front")
	var frames := BodyFit.frames("people/body_h2_b1")
	t.check(frames.has_animation("walk_side") and frames.get_frame_count("walk_side") == 12, "the profile walk has its twelve frames")
	# Frames past the eighth carry on in the walk's own wrap row.
	var ninth := frames.get_frame_texture("walk_side", 8) as AtlasTexture
	t.equal(int(ninth.region.position.y), 56 * PlayerAnimator.FRAME_SIZE, "the ninth step is on the wrap row")


func test_each_class_has_its_own_stance(t: TestContext) -> void:
	var frames := BodyFit.frames("people/body_h2_b1")
	for id: String in ["warrior", "guardian", "ranger", "assassin", "mage", "spellblade", "necromancer", "spellcaster"]:
		t.check(frames.has_animation("idle_" + id), "%s stands its own way" % id)
	# Two stances share a row: the second starts four frames in.
	var guardian := frames.get_frame_texture("idle_guardian", 0) as AtlasTexture
	t.equal(int(guardian.region.position.x), 4 * PlayerAnimator.FRAME_SIZE, "packed two to a row")


func test_villagers_hold_tools_at_their_own_size(t: TestContext) -> void:
	var figure := PersonFigure.new()
	figure.dress(Appearance.DEFAULT)
	t.check(figure.hold_tool("worn_hatchet"), "a woodcutter's hatchet is drawn to be held")
	var held: Sprite2D = figure._held
	t.equal(held.scale, Vector2.ONE, "at its own size, not a shrunken icon")
	t.check(not figure.hold_tool("no_such_tool"), "anything else falls back to its icon")
	figure.wear([{"l": "helmet", "s": "layers/helmet_plate_1", "t": Color.WHITE}, {"l": "chest", "s": "layers/chest_plate_1", "t": Color.WHITE}])
	t.check(figure._gear.has("helmet") and (figure._gear["helmet"] as CanvasItem).visible, "and wears armour over the body")
	figure.free()
	t.check(not (VillagerLife.JOBS["guard"].get("wears", []) as Array).is_empty(), "guards are armoured")


func test_monsters_show_their_rank_and_die_their_own_way(t: TestContext) -> void:
	t.equal(MonsterLook.death_of("husk"), "crumble", "husks crumble")
	t.equal(MonsterLook.death_of("bog_slime"), "splat", "slimes splat")
	t.equal(MonsterLook.death_of("ember_wisp"), "fade", "wisps fade")
	t.equal(MonsterLook.death_of("grey_wolf"), "fall", "beasts fall")
	var main := await t.game()
	var spawner: EnemySpawner = main.get_node("Enemies")
	var elite := spawner.spawn_at(Vector2(2000, 2000), 3, Enemy.Rank.ELITE, "husk")
	await t.frames(2)
	var look := elite._animator.material as ShaderMaterial
	t.check(look != null and int(look.get_shader_parameter("pattern")) == 0, "an Elite wears its gold outline")
	# (An Elite may have rolled a dodge or a shield, which would eat the blow.)
	elite.modifiers.erase("evasive")
	elite.shield = 0.0
	elite.take_damage(1.0, Vector2(60, 0))
	t.check(elite._animator._flinch_left > 0.0, "a blow shows the drawn hurt frames")
	t.equal(elite._animator.scale, Vector2.ONE, "and nothing is stretched")
	elite.queue_free()


func test_allies_and_pets_are_drawn_for_themselves(t: TestContext) -> void:
	for kind: String in Summons.KINDS:
		var species: String = Summons.KINDS[kind]["species"]
		t.check(ResourceLoader.exists("res://assets/sprites/enemies/%s.png" % species), "%s has its own sheet" % kind)
		t.equal(Summons.KINDS[kind]["tint"], Color.WHITE, "%s is not a tinted monster" % kind)
	var wolf: Texture2D = load("res://assets/sprites/enemies/grey_wolf.png")
	t.check(wolf.get_height() >= 96 * 9, "monster sheets carry a pet's resting rows")
	var critters: Texture2D = Critter.SHEET
	t.equal(critters.get_width(), Critter.KINDS.size() * Critter.FRAMES * Critter.SIZE, "critters have their fidget frames")


func test_riders_legs_are_drawn_on_their_mounts(t: TestContext) -> void:
	# The seated leg is drawn into the body sheet's ride row (row 9), so it
	# fits every mount; the mounts carry no painted leg of their own.
	var image := (load("res://assets/sprites/player_sheet.png") as Texture2D).get_image()
	if image.is_compressed():
		image.decompress()
	for frame in 4:
		var found := false
		for y in range(9 * 96 + 40, 9 * 96 + 96):
			for x in range(frame * 96, frame * 96 + 96):
				if image.get_pixel(x, y).to_html(false) in ["4c4a5e", "383648", "272633"]:
					found = true
					break
			if found:
				break
		t.check(found, "ride frame %d draws the rider's leg" % frame)
	for id: String in Mount.MOUNTS:
		t.check(ResourceLoader.exists("res://assets/sprites/mounts/%s_front.png" % Mount.MOUNTS[id]["sheet"]), "%s has its front layer" % id)


func test_creatures_swim_and_keep_their_distance(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	# Summons are bodies: raised on one spot, they step apart.
	var summons: Summons = player.get_node("Summons")
	summons.dismiss_all()
	await t.frames(1)
	summons.summon({"kind": "zombie", "count": 4, "limit": 4}, Color.WHITE)
	var raised: Array = summons.minions.filter(func(m: Variant) -> bool: return is_instance_valid(m))
	for minion: Summons.Minion in raised:
		minion.global_position = player.global_position + Vector2(80, 0) + Vector2(randf(), randf())
		minion._rise = 1.0
	for step in 40:
		await t.tree.physics_frame
	var closest := INF
	for a: Summons.Minion in raised:
		for b: Summons.Minion in raised:
			if a != b:
				closest = minf(closest, a.global_position.distance_to(b.global_position))
	t.check(closest > 12.0, "no two summons stand in one place (closest %.0f)" % closest)
	t.check((raised[0] as Summons.Minion).collision_mask & TerrainTiles.WALL_COLLISION != 0, "and walls stop them")
	summons.dismiss_all()
	# Monsters swim: sunk to the middle, the body below the surface cut away.
	var spawner: EnemySpawner = main.get_node("Enemies")
	var husk := spawner.spawn_at(player.global_position + Vector2(300, 300), 3, Enemy.Rank.NORMAL, "husk")
	await t.frames(2)
	husk._swim(true, true)
	var line: float = (husk._look as ShaderMaterial).get_shader_parameter("water_line")
	t.check(line < 9000.0 and husk._visual.position.y > 0.0, "a monster in deep water is half under it")
	husk._swim(false, false)
	t.equal(husk._visual.position.y, 0.0, "and climbs out whole")
	husk.queue_free()
	# Chases end, flight is rare, shields are rarer.
	t.check(Enemy.shield_chance() <= 0.075, "one monster in twenty comes shielded (%.3f)" % Enemy.shield_chance())
	t.check(Enemy.CHASE_PATIENCE[Enemy.Rank.NORMAL] < 15.0, "a common monster soon tires of a chase")


func test_new_beasts_and_wolf_packs(t: TestContext) -> void:
	var beasts := ["elk", "badger", "hedgehog", "moonstag", "snow_leopard", "musk_ox", "ice_bear", "frostmane", "camel", "sand_cat",
		"jackal", "sunscale_basilisk", "river_otter", "moss_tortoise", "swamp_boar", "sporeback_deer", "cinder_hound", "ember_salamander",
		"thornback_boar", "crimson_lynx", "void_prowler", "void_hare", "salt_antelope", "mountain_ram", "dawn_unicorn"]
	t.equal(beasts.size(), 25, "twenty-five new creatures")
	for id: String in beasts:
		t.check(EnemyDB.ENEMIES.has(id), "%s lives in the world" % id)
		t.check(ResourceLoader.exists("res://assets/sprites/enemies/%s.png" % id), "%s has its own art" % id)
		t.check(ItemDB.LOOT_TABLES.has(id), "%s leaves something behind" % id)
	var main := await t.game()
	var spawner = main.get_node("Enemies")
	# On dry ground near the player, whatever this world's rivers and seas.
	var world = main.get_node("World")
	var player: Player = main.get_node("Player")
	var at := player.global_position + Vector2(160, 0)
	for step in 64:
		var spot := player.global_position + Vector2(160, 0).rotated(step * 0.7) * (1.0 + step / 16.0)
		if world.generator.is_dry_land(world.world_to_cell(spot)):
			at = spot
			break
	spawner.spawn_at(at, 3, Enemy.Rank.NORMAL, "grey_wolf")
	spawner._spawn_pack("grey_wolf", at, 3)
	await main.get_tree().process_frame
	var wolves := main.get_tree().get_nodes_in_group("enemies").filter(func(e: Node) -> bool: return (e as Enemy).enemy_id in ["grey_wolf", "alpha_wolf"])
	t.check(wolves.size() >= 2 and wolves.size() <= 6, "wolves come as a pack of up to six (%d)" % wolves.size())
	t.check(wolves.any(func(e: Node) -> bool: return (e as Enemy).enemy_id == "alpha_wolf"), "led by an alpha")


func test_wild_mounts_are_tamed_with_treats(t: TestContext) -> void:
	for id: String in ["wild_pony", "wild_horse", "wild_sand_strider", "wild_frost_elk"]:
		t.check(EnemyDB.ENEMIES.has(id), "%s runs in the wild" % id)
		var mount := WildMounts.mount_of(id)
		t.check(Mount.MOUNTS.has(mount), "%s becomes a mount" % id)
		t.check(ItemDB.ITEMS.has(mount + "_whistle"), "%s is called with a whistle once tamed" % id)
		t.check(ResourceLoader.exists(EnemyDB.ENEMIES[id]["sheet"]), "%s is drawn bare of tack" % id)
		t.check(WildMounts.treats_needed(id) >= 2, "%s takes more than one treat" % id)
	t.check(not EnemyDB.ENEMIES.has("wild_nightmare"), "the nightmare never runs wild")
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var spawner = main.get_node("Enemies")
	player.inventory.add(Item.create("taming_treat", 6), false)
	var pony: Enemy = spawner.spawn_at(player.global_position + Vector2(70, 0), 1, Enemy.Rank.NORMAL, "wild_pony")
	await main.get_tree().physics_frame
<<<<<<< HEAD
	# The test run opens every feature; close them to check the riding level.
=======
	# The runner opens every feature; this check is about riding's level.
	var was_open := Unlocks.everything_open
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
	Unlocks.everything_open = false
	player.leveling.level = Unlocks.level_of("mounts") - 1
	t.check(player.offer_treat(pony) != "", "before riding opens, a wild pony shies away")
	t.equal(player.inventory.count_of("taming_treat"), 6, "and the treat is kept")
	player.leveling.level = Unlocks.level_of("mounts")
<<<<<<< HEAD
	t.check(Unlocks.is_open(player, "mounts"), "riding opens at its level")
	Unlocks.everything_open = true
=======
	Unlocks.everything_open = was_open
>>>>>>> 00c120582ebf8dcdda72de33cdab0f11b51eb55d
	t.equal(WildMounts.nearest(player), pony, "the pony is within reach")
	t.equal(player.offer_treat(pony), "", "it eats the first treat")
	t.equal(pony.trust, 1, "one treat builds a little trust")
	t.check(pony.calm_left > 0.0, "it stands still to eat")
	t.equal(player.inventory.count_of("taming_treat"), 5, "the treat is eaten")
	t.check(player.inventory.count_of("pony_whistle") == 0, "one treat is not enough")
	t.equal(player.offer_treat(pony), "", "it eats the second")
	t.equal(player.inventory.count_of("pony_whistle"), 1, "won over: its whistle is yours")
	await main.get_tree().process_frame
	t.check(not is_instance_valid(pony) or not pony.is_in_group("enemies"), "the wild pony leaves the herd")
	# A second pony: already owning one, it is left to run free.
	var other: Enemy = spawner.spawn_at(player.global_position + Vector2(70, 0), 1, Enemy.Rank.NORMAL, "wild_pony")
	await main.get_tree().physics_frame
	t.check(player.offer_treat(other) != "", "one pony is enough")
	# A blow undoes the trust won.
	var horse: Enemy = spawner.spawn_at(player.global_position + Vector2(-70, 0), 3, Enemy.Rank.NORMAL, "wild_horse")
	await main.get_tree().physics_frame
	t.equal(player.offer_treat(horse), "", "the horse eats a treat")
	horse.take_damage(1.0, Vector2.ZERO)
	await main.get_tree().physics_frame
	t.check(player.offer_treat(horse) != "", "struck, it will not come near for a while")
	t.equal(horse.trust, 0, "and it forgets the treats")
	t.check(player.ride("pony") == "", "the tamed pony can be ridden")
	t.check(player.offer_treat(horse) != "", "it will not come near a rider")
	player.dismount()


func test_every_rabbit_can_be_hunted(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var spawner: EnemySpawner = main.get_node("Enemies")
	for node in main.get_tree().get_nodes_in_group("enemies"):
		node.queue_free()
	for node in main.get_tree().get_nodes_in_group("critters"):
		node.queue_free()
	await t.frames(2)
	var random := RandomNumberGenerator.new()
	random.seed = 7
	var hare: Enemy = spawner.spawn_wild_rabbit(player.global_position + Vector2(60, 0), 1, random)
	await t.frames(1)
	t.check(hare != null, "the land places a rabbit")
	if hare == null:
		return
	t.check(hare.is_in_group("combat_targets"), "a rabbit of the land can be struck")
	t.equal(hare.enemy_id, "wild_hare", "it is a wild hare, with the hare's meat and pelt")
	t.equal(spawner.alive_count(), 0, "it does not use up the room for monsters")
	# A treat still makes it the rabbit pet.
	var pets := player.pets
	pets.pets.clear()
	pets.active = -1
	t.equal(pets.tame(player), "", "a rabbit still comes to a treat")
	t.equal(pets.pets[0]["species"], "rabbit", "and becomes the rabbit pet")
	t.equal(pets.pets[0]["kind"], "critter", "the same small companion as before")
	# Another one is hunted.
	var second: Enemy = spawner.spawn_wild_rabbit(player.global_position + Vector2(60, 0), 1, random)
	await t.frames(1)
	t.check(second != null, "another rabbit is placed")
	if second:
		second.health.take_damage(second.health.max_health * 10.0)
		t.check(second.health.is_dead(), "a rabbit can be killed")
