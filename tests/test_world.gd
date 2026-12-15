extends RefCounted
## World sites, props, fire and the running game.


func test_every_site_kind_is_built_and_mapped(t: TestContext) -> void:
	var kinds: Array = Structures.CHANCES.map(func(entry: Array) -> String: return entry[0])
	kinds.append_array(["altar", "shipwreck"])
	var structures := Structures.new()
	for kind: String in kinds:
		t.check(structures.has_method("_build_" + kind), "no builder for site %s" % kind)
		t.check(kind in MapIcons.KINDS, "no map icon for site %s" % kind)
	structures.free()
	var icons := MapIcons.SHEET
	t.check(icons.get_width() >= MapIcons.KINDS.size() * MapIcons.CELL, "map icon sheet is short of icons")


func test_flames_name_real_sheets(t: TestContext) -> void:
	for table: Dictionary in [Prop.DECOR_FLAMES, Prop.ART_FLAMES]:
		for frame: int in table:
			for entry: Array in table[frame]:
				t.equal(entry.size(), 4, "flame entry on frame %d" % frame)
				t.check(FlameFX.SHEETS.has(entry[3]), "flame on frame %d uses unknown sheet %s" % [frame, entry[3]])
	for kind: String in FlameFX.SHEETS:
		var sheet: Texture2D = FlameFX.SHEETS[kind][0]
		t.check(sheet.get_width() % int(FlameFX.SHEETS[kind][1]) == 0, "%s flame sheet does not split into its frames" % kind)


func test_decor_sheet_has_every_frame(t: TestContext) -> void:
	t.equal(Prop.Decor.size(), Prop.DECOR_FRAMES, "decor enum and frame count")
	t.equal(Prop.DECOR.get_width(), Prop.DECOR_FRAMES * 64, "decor sheet width")


func test_game_starts(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	t.check(player != null, "no player")
	t.check(player.health.current > 0.0, "player starts dead")
	t.check(main.get_node("World").get_child_count() > 0, "the world built nothing")


func test_sites_are_the_same_every_time(t: TestContext) -> void:
	var main: Node = await t.game()
	var structures: Structures = main.get_node("Structures")
	var first := structures.site_for(Vector2i(3, -2))
	structures._sites.clear()
	t.equal(structures.site_for(Vector2i(3, -2)), first, "site in chunk 3,-2 after forgetting it")


func test_new_sites_build(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var world: World = main.get_node("World")
	var structures: Structures = main.get_node("Structures")
	var wanted := ["watchtower", "graveyard", "henge", "farmstead", "library"]
	var found := {}
	for r in range(1, 30):
		for cy in range(-r, r + 1):
			for cx in range(-r, r + 1):
				if maxi(absi(cx), absi(cy)) == r:
					var site := structures.site_for(Vector2i(cx, cy))
					if not site.is_empty() and site["kind"] in wanted and not found.has(site["kind"]):
						found[site["kind"]] = site["cell"]
		if found.size() == wanted.size():
			break
	for kind: String in wanted:
		t.check(found.has(kind), "no %s within 30 chunks of the start" % kind)
	for kind: String in found:
		var cell: Vector2i = found[kind]
		player.global_position = world.cell_to_world(cell + Vector2i(0, 6))
		world.load_around_now(player.global_position)
		await t.frames(3)
		var chunk := Vector2i((Vector2(cell) / World.CHUNK_SIZE).floor())
		var placed: Array = structures._by_chunk.get(chunk, [])
		t.check(placed.size() >= 3, "%s placed only %d things" % [kind, placed.size()])
	player.global_position = Vector2.ZERO
	world.load_around_now(Vector2.ZERO)
	await t.frames(3)


func test_build_mode_hides_the_hud(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var hud: Node = main.get_node("HUD")
	player.inventory.add(Item.create("torch", 3))
	var palette: BuildPalette = hud._palette
	palette.set_active(true)
	await t.frames(3)
	t.check(BuildPalette.on, "build mode did not turn on")
	t.check(not hud._ability_bar.visible, "ability bar still shows in build mode")
	t.check(player.view_zoom < 1.0, "camera did not pull back")
	palette.set_active(false)
	await t.frames(3)
	t.check(not BuildPalette.on, "build mode did not turn off")
	t.check(hud._ability_bar.visible, "ability bar did not come back")
	t.equal(player.view_zoom, 1.0, "camera zoom after build mode")


func test_crates_and_barrels_break_open(t: TestContext) -> void:
	for i in 30:
		var spill := Prop.roll_breakable(5, i % 2 == 0)
		t.check(spill.size() >= 1 and spill.size() <= 3, "a broken crate spilled %d things" % spill.size())
	var crate := Prop.create_decor(Prop.Decor.CRATE, Vector2.ZERO)
	t.check(crate.is_in_group("breakables") and crate.hits_left == 1, "a found crate can't be broken")
	var barrel := Prop.create_decor(Prop.Decor.BARREL, Vector2.ZERO)
	t.equal(barrel.hits_left, 2, "hits to break a barrel")
	var chair := Prop.create_decor(Prop.Decor.CHAIR, Vector2.ZERO)
	t.check(not chair.is_in_group("breakables"), "a chair can be smashed")
	for prop: Prop in [crate, barrel, chair]:
		prop.free()


func test_every_enemy_attack_is_handled(t: TestContext) -> void:
	var kinds := ["lunge", "charge", "swoop", "swipe", "thrust", "combo", "pounce", "spit", "spin", "burrow", "shoot", "slam", "cloud", "explode"]
	var used := {}
	for id: String in EnemyDB.ENEMIES:
		var attack: Dictionary = EnemyDB.ENEMIES[id]["attack"]
		t.check(attack["kind"] in kinds, "%s attacks with unknown kind %s" % [id, attack["kind"]])
		t.check(attack.has("range") and attack.has("windup") and attack.has("recover"), "%s's attack lacks range, windup or recover" % id)
		if attack["kind"] in ["slam", "cloud", "explode", "spin", "burrow"]:
			t.check(attack.has("radius"), "%s's area attack has no radius" % id)
		if attack["kind"] in ["shoot", "spit"]:
			t.check(attack.has("sprite") and attack.has("speed"), "%s's shot has no sprite or speed" % id)
		if float(attack["range"]) > 0.0:
			used[attack["kind"]] = true
	t.check(used.size() >= 10, "only %d kinds of attack among the monsters" % used.size())


func test_every_monster_has_a_sheet_and_loot(t: TestContext) -> void:
	for id: String in EnemyDB.ENEMIES:
		var data: Dictionary = EnemyDB.ENEMIES[id]
		var sheet: String = data.get("sheet", EnemyDB.SHEETS % id)
		t.check(ResourceLoader.exists(sheet), "%s has no sprite sheet" % id)
		t.check(ItemDB.LOOT_TABLES.has(id), "%s has no loot table" % id)
		for drop: Dictionary in ItemDB.LOOT_TABLES.get(id, {}).get("materials", []):
			t.check(ItemDB.ITEMS.has(drop["id"]), "%s drops unknown %s" % [id, drop["id"]])
	for id: String in ["sheep", "cow", "chicken", "bear", "grey_wolf", "giant_spider", "web_spider"]:
		t.check(EnemyDB.ENEMIES.has(id), "no %s" % id)


func test_tents_and_houses_can_be_entered(t: TestContext) -> void:
	var main: Node = await t.game()
	var instances: Instances = main.get_node("Instances")
	for kind: String in ["tent", "cottage"]:
		var looted := [false]
		instances.enter_dwelling(kind, "Test " + kind, 5, 42, false, func() -> void: looted[0] = true)
		await t.frames(3)
		t.check(instances.is_inside(), "could not enter a %s" % kind)
		var chest: Prop = null
		for node in t.tree.get_nodes_in_group("props"):
			if node is Prop and (node.prompt_text == "Open the chest" or node.prompt_text == "Open the cupboard"):
				chest = node
		t.check(chest != null, "no chest or cupboard in the %s" % kind)
		if chest:
			chest.interact(main.get_node("Player"))
			await t.frames(2)
			t.check(looted[0], "opening the %s's chest did not count as looting it" % kind)
			main.get_node("Menus").close()
		instances.leave()
		await t.frames(3)
		t.check(not instances.is_inside(), "could not leave the %s" % kind)


func test_ego_tiers_give_and_cost(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var stats := player.stats
	player.ego.load_data({"value": 0.0})
	var damage := stats.get_stat("physical_damage")
	var crit := stats.get_stat("critical_chance")
	var regen := stats.get_stat("stamina_regen")
	player.ego.load_data({"value": 20.0})
	t.equal(player.ego.tier(), "Proud", "20% ego is Proud")
	t.check(stats.get_stat("physical_damage") > damage, "Proud did not raise damage")
	t.check(stats.get_stat("stamina_regen") < regen, "Proud did not cost stamina regeneration")
	t.equal(stats.get_stat("healing_received"), 1.0, "Proud already cut healing")
	player.ego.load_data({"value": 100.0})
	t.equal(player.ego.tier(), "Unbound", "a full bar is Unbound")
	t.check(absf(stats.get_stat("critical_chance") - crit - 0.10) < 0.001, "Unbound gives +10% crit")
	t.check(stats.get_stat("cooldown_multiplier") < 1.0, "Unbound did not shorten cooldowns")
	t.check(stats.get_stat("healing_received") < 1.0, "Unbound did not cut healing")
	t.check(stats.get_stat("dodge_cooldown") > 1.0, "Unbound did not lengthen the dodge cooldown")
	t.check(stats.get_stat("damage_taken") > 1.0, "Unbound did not raise damage taken")
	t.check(stats.get_stat("ability_stamina_cost") > 1.0, "Unbound did not raise ability stamina cost")
	player.ego.lose(player.ego.value)
	t.equal(stats.get_stat("physical_damage"), damage, "damage with no ego")


func test_root_tech_farms_and_walls_are_whole(t: TestContext) -> void:
	for kind: String in RootMachine.KINDS:
		t.check(Buildings.KINDS.values().any(func(data: Dictionary) -> bool: return data.get("machine", "") == kind), "root machine %s cannot be built" % kind)
	for species: String in Livestock.SPECIES:
		var data: Dictionary = Livestock.SPECIES[species]
		for sheet: String in [species, data["baby"]]:
			t.check(ResourceLoader.exists(EnemyDB.SHEETS % sheet), "%s has no sprite sheet" % sheet)
		t.check(ItemDB.ITEMS.has(data["produce"]), "%s produces unknown %s" % [species, data["produce"]])
		for food: String in data["food"]:
			t.check(ItemDB.ITEMS.has(food), "%s eats unknown %s" % [species, food])
	for id: String in ItemDB.ITEMS:
		var style: String = ItemDB.ITEMS[id].get("wall", "")
		if style != "":
			t.check(StoneWall.STYLES.has(style), "%s builds unknown wall style %s" % [id, style])


func test_root_machines_and_farms_work(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var buildings: Buildings = main.get_node("Buildings")
	var at := player.global_position + Vector2(400, 300)
	buildings.place("farmhouse", at)
	await t.frames(3)
	var farm: Dictionary = buildings.records[buildings.records.size() - 1]
	t.equal(farm["kind"], "farmhouse", "the farmhouse was placed")
	var sheep := Livestock.new().setup("sheep", {"baby": false, "age": 0.0}, farm)
	(farm["animals"] as Array).append(sheep.state)
	sheep.position = at + Vector2(0, 80)
	buildings.add_child(sheep)
	sheep.state["next"] = 0.0
	await t.frames(3)
	t.check((farm["items"] as Array).any(func(saved: Dictionary) -> bool: return saved["id"] == "wool"), "the sheep left no wool")
	t.check(buildings.take_down_problem(farm) != "", "a farmhouse with animals can be packed up")
	farm["last"] = Time.get_unix_time_from_system() - 7200.0
	var before: int = (farm["items"] as Array)[0]["count"]
	Livestock.catch_up(farm)
	t.check(int((farm["items"] as Array)[0]["count"]) > before, "nothing was made while away")
	sheep.queue_free()
	(farm["animals"] as Array).clear()
	(farm["items"] as Array).clear()
	t.equal(buildings.take_down(farm), "", "packing up the empty farmhouse")


func test_dungeon_doors_open_with_a_key(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var instances: Instances = main.get_node("Instances")
	instances.enter_dungeon(13, 5, "hollow_king", func() -> void: pass)
	await t.frames(5)
	var doors: Array = instances.room.find_children("*", "Prop", true, false).filter(func(prop: Prop) -> bool: return prop.prompt_text.begins_with("Unlock the door"))
	t.check(not doors.is_empty(), "the dungeon has no doors")
	player.inventory.add(Item.create("dungeon_key"))
	(doors[0] as Prop).interact(player)
	await t.frames(2)
	t.equal(player.inventory.count_of("dungeon_key"), 0, "the key was used on the door")
	instances.leave()
	await t.frames(3)
	t.check(not instances.is_inside(), "could not leave the dungeon")


func test_props_given_a_prompt_later_can_be_used(t: TestContext) -> void:
	var prop := Prop.create_decor(Prop.Decor.BARREL, Vector2.ZERO, 0.0)
	t.check(not prop.is_in_group("props"), "a prop with nothing to say is usable")
	prop.prompt_text = "Open it"
	t.check(prop.is_in_group("props"), "a prop given a prompt later is not usable")
	prop.free()


func test_roads_lead_out_of_the_sanctuary(t: TestContext) -> void:
	var main := await t.game()
	var world: World = main.get_node("World")
	var generator := world.generator
	var first := generator.first_village()
	var roads := generator.roads_near(Vector2i((Vector2(first) / WorldGenerator.VILLAGE_REGION).floor()))
	var home: Array = roads.filter(func(r: Array) -> bool: return (r[0] as Vector2).length() < 20.0)
	t.equal(home.size(), 1, "one road runs from the Sanctuary to the first village")
	var on := 0
	for i in 40:
		var point := WorldGenerator.road_point(home[0], (i + 0.5) / 40.0)
		if generator.on_road(Vector2i(point.round())):
			on += 1
	t.check(on >= 38, "the road is unbroken (%d of 40 points on it)" % on)
	var structures: Structures = main.get_node("Structures")
	var sites := structures.nearest_sites(Vector2i(20, 20), 3, 6, [], 14.0)
	t.check(sites.size() >= 1 and sites.size() <= 3, "a sign finds one to three places")
	for site: Dictionary in sites:
		t.check(float(site["distance"]) > 14.0, "a sign does not point at what stands beside it")
	t.equal(Structures.compass(Vector2(0, -5)), "north", "north is up the map")
	t.equal(Structures.compass(Vector2(5, 5)), "south-east", "south-east is down and right")


func test_heart_rift_turns_weekly(t: TestContext) -> void:
	var week := HeartRift.week()
	var affixes := HeartRift.affixes(week)
	t.equal(affixes.size(), 3, "three affixes a week")
	t.equal(affixes, HeartRift.affixes(week), "the same all week")
	t.check(HeartRift.PLAYER_AFFIXES.has(affixes[2]), "the last is on the player")
	for affix in affixes.slice(0, 2):
		t.check(Enemy.MODIFIERS.has(affix), "%s is a real monster modifier" % affix)
	t.check(BossDB.BOSSES.has(HeartRift.boss(week)), "the week's boss is real")
	var differs := false
	for other in range(week + 1, week + 6):
		if HeartRift.affixes(other) != affixes:
			differs = true
	t.check(differs, "the affixes change from week to week")


func test_heart_rift_run(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var rifts: HeartRift = main.get_node("HeartRift")
	var instances: Instances = main.get_node("Instances")
	rifts.depth = 1
	var week := HeartRift.week()
	instances.enter_rift(1234, 10, HeartRift.boss(week), HeartRift.affixes(week), rifts)
	await t.frames(3)
	t.check(instances.is_inside(), "the rift is entered")
	var run: RiftRun = instances.room.find_children("*", "RiftRun", true, false)[0]
	t.check(run != null and run.boss != null, "a run with a boss")
	var monster_affix: String = HeartRift.affixes(week)[0]
	var marked := 0
	for info: Dictionary in run.rooms:
		for enemy: Enemy in info["enemies"]:
			if monster_affix in enemy.modifiers:
				marked += 1
	t.check(marked > 3, "monsters carry the week's affix (%d)" % marked)
	t.check(player.stats._modifiers.has("rift"), "the affix on the player holds inside")
	run.boss.health.take_damage(run.boss.health.max_health * 2.0)
	await t.frames(3)
	t.equal(rifts.depth, 2, "a timed clear goes a depth deeper")
	t.check(player.inventory.count_of("rift_shard") == 0, "shards wait in the hoard")
	instances.leave()
	await t.frames(2)
	t.check(not player.stats._modifiers.has("rift"), "the affix lifts on leaving")
	t.check((main.get_node("Enemies") as EnemySpawner).forced_modifiers.is_empty(), "monsters outside are plain again")
	t.equal(rifts.depth, 2, "leaving after a clear keeps the depth")
	rifts.fall_back()
	t.equal(rifts.depth, 1, "a failed rift drops a depth")
	rifts.fall_back()
	t.equal(rifts.depth, 1, "never below the first")


func test_heartdeep_floors(t: TestContext) -> void:
	t.equal(Unlocks.level_of("heartdeep"), 1125, "the Heartdeep opens at 1125")
	t.check(HeartDeep.affixes(77, 4).is_empty(), "no affixes in the first four floors")
	t.equal(HeartDeep.affixes(77, 5).size(), 1, "one affix from floor 5")
	t.equal(HeartDeep.affixes(77, 12).size(), 2, "two from floor 10")
	t.equal(HeartDeep.affixes(77, 200).size(), HeartDeep.MAX_AFFIXES, "never more than the cap")
	t.equal(HeartDeep.affixes(77, 12).slice(0, 1), HeartDeep.affixes(77, 5), "a run keeps its affixes and adds to them")
	for affix in HeartDeep.affixes(77, 200):
		t.check(Enemy.MODIFIERS.has(affix), "%s is a real monster modifier" % affix)
	t.check(HeartDeep.is_guardian_floor(5) and not HeartDeep.is_guardian_floor(10), "guardians on fifth floors, not tenth")
	t.check(HeartDeep.is_boss_floor(10) and HeartDeep.is_boss_floor(20) and not HeartDeep.is_boss_floor(15), "bosses on tenth floors")
	t.check(HeartDeep.is_hoard_floor(5) and HeartDeep.is_hoard_floor(10) and not HeartDeep.is_hoard_floor(7), "a hoard every fifth floor")
	t.check(BossDB.BOSSES.has(HeartDeep.boss_of(77, 10)), "the boss of a tenth floor is real")
	t.equal(HeartDeep.theme(77, 1), HeartDeep.theme(77, 5), "the land holds for five floors")
	t.check(Instances.CAVE_THEMES.has(HeartDeep.theme(77, 6)), "and the next land is a real one")


func test_heartdeep_run(t: TestContext) -> void:
	var main: Node = await t.game()
	var deep: HeartDeep = main.get_node("HeartDeep")
	var instances: Instances = main.get_node("Instances")
	deep.best_floor = 0
	t.equal(deep.start_floors().size(), 1, "a first run starts at the top")
	deep.start(1)
	await t.frames(3)
	t.check(instances.is_inside() and deep.in_run(), "the Heartdeep is entered")
	var run: DeepRun = instances.room.find_children("*", "DeepRun", true, false)[0]
	t.check(run != null and run.rooms.size() >= 3, "a floor of rooms")
	var count := 0
	for info: Dictionary in run.rooms:
		for enemy: Variant in info["enemies"]:
			if is_instance_valid(enemy):
				count += 1
				enemy.health.take_damage(enemy.health.max_health * 3.0)
	t.check(count > 6, "the floor is crowded (%d)" % count)
	await t.frames(3)
	t.equal(deep.best_floor, 1, "clearing a floor sets the record")
	var stairs := instances.room.find_children("*", "Prop", true, false).filter(func(p: Variant) -> bool: return str(p.prompt_text).begins_with("Go down"))
	t.equal(stairs.size(), 1, "the stairs down open")
	var level_one := deep.level_at(1)
	deep.descend()
	await t.frames(3)
	t.equal(deep.current_floor, 2, "down to floor 2")
	t.check(instances.is_inside(), "still inside")
	t.equal(deep.level_at(2), level_one + HeartDeep.LEVELS_PER_FLOOR, "the floor below is stronger")
	# Jump to a boss floor.
	deep.current_floor = 9
	deep.descend()
	await t.frames(3)
	var boss_run: DeepRun = instances.room.find_children("*", "DeepRun", true, false)[0]
	t.check(boss_run.boss != null and boss_run.boss_id != "", "a world boss holds floor 10")
	t.equal((main.get_node("Enemies") as EnemySpawner).forced_modifiers.size(), 2, "two affixes at floor 10")
	instances.leave()
	await t.frames(2)
	t.check(not deep.in_run(), "leaving ends the run")
	t.check((main.get_node("Enemies") as EnemySpawner).forced_modifiers.is_empty(), "monsters outside are plain again")
	t.equal(deep.best_floor, 1, "the record is kept")
	deep.best_floor = 23
	t.equal(deep.start_floors()[-1], 21, "past a boss floor, a run may start just below it")


func test_village_projects(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var projects: VillageProjects = main.get_node("VillageProjects")
	var center := Vector2i(190, 0)
	var first := projects.current(center)
	t.check(first != "", "a village asks for something")
	t.equal(projects.tier_name(center), "Hamlet", "it starts a hamlet")
	var data: Dictionary = VillageProjects.PROJECTS[first]
	for item_id: String in data["needs"]:
		player.inventory.add(Item.create(item_id, int(data["needs"][item_id])))
	player.inventory.add_gold(int(data["gold"]) + 50)
	for item_id: String in data["needs"]:
		t.equal(projects.give(center, player, item_id), int(data["needs"][item_id]), "%s is given" % item_id)
	t.check(not projects.has(center, first), "not built until the gold is in")
	t.equal(projects.give_gold(center, player), int(data["gold"]), "the gold is given")
	t.check(projects.has(center, first), "the %s is built" % first)
	t.equal(projects.tier_name(center), "Village", "the hamlet grows")
	t.check(projects.current(center) != first and projects.current(center) != "", "the next project is asked for")
	t.equal(projects.give(center, player, "nothing_at_all"), 0, "nothing to give, nothing given")
	var herbs := projects.harvest_garden(center, player, 7)
	t.check(not herbs.is_empty(), "a garden gives herbs")
	t.check(projects.harvest_garden(center, player, 7).is_empty(), "but only once a day")
	# Well rested: more experience.
	var xp := player.leveling.xp
	var level := player.leveling.level
	player.buffs.add("well_rested", "Well Rested", 60.0, {"xp_gain": {"flat": 0.1}})
	player.leveling.add_xp(10)
	t.check(player.stats.get_stat("xp_gain") >= 0.1 and (player.leveling.level > level or player.leveling.xp - xp == roundi(10.0 * (1.0 + player.stats.get_stat("xp_gain")))), "well rested gives a tenth more experience")


func test_every_creature_has_its_own_sounds(t: TestContext) -> void:
	for id: String in EnemyDB.ENEMIES:
		for kind: String in ["idle", "hurt", "death", "step"]:
			t.check(Audio.creature_stream(id, kind) != null, "%s has a %s sound" % [id, kind])
		t.check(Footsteps.CREATURE_FEET.has(id), "%s's feet are known" % id)
	t.check(Audio.creature_stream("husk", "idle") != Audio.creature_stream("rotten_corpse", "idle"), "kin sound different")


func test_graphics_presets_and_the_active_area(t: TestContext) -> void:
	var was := GameSettings.graphics_preset
	GameSettings.apply_preset("low")
	t.equal(GameSettings.shaders, "off", "low turns shaders off")
	t.equal(GameSettings.load_radius(), 1, "low loads a short way")
	t.check(GameSettings.particle_amount(40) == 10, "low draws a quarter of the particles")
	t.check(TerrainTiles.ground_material() == null, "no ground shader with shaders off")
	GameSettings.set_value("lighting", 3)
	t.equal(GameSettings.graphics_preset, "custom", "changing one value alone makes the preset custom")
	GameSettings.apply_preset("ultra")
	t.equal(GameSettings.load_radius(), 4, "ultra loads furthest")
	t.check(GameSettings.particle_amount(40) == 60, "ultra draws half again as many particles")
	# Far things sleep, near things wake.
	var area := ActiveArea.new()
	var player := Node2D.new()
	var near := Node2D.new()
	var far := Node2D.new()
	t.tree.root.add_child(player)
	t.tree.root.add_child(near)
	t.tree.root.add_child(far)
	t.tree.root.add_child(area)
	near.add_to_group("critters")
	far.add_to_group("critters")
	near.global_position = Vector2(200, 0)
	far.global_position = Vector2(9000, 0)
	area.setup(player)
	area.refresh()
	t.equal(far.process_mode, Node.PROCESS_MODE_DISABLED, "a far creature stops thinking")
	t.equal(near.process_mode, Node.PROCESS_MODE_INHERIT, "a near one keeps on")
	far.global_position = Vector2(300, 0)
	area.refresh()
	t.equal(far.process_mode, Node.PROCESS_MODE_INHERIT, "and wakes when the player comes near")
	for node: Node in [area, player, near, far]:
		node.queue_free()
	GameSettings.apply_preset(was if was in GameSettings.PRESETS else "high")


func test_flight_is_won_in_the_trial_of_panic(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var trial: FlightTrial = main.get_node("FlightTrial")
	var instances: Instances = main.get_node("Instances")
	var shrine: Vector2i = (main.get_node("World") as World).generator.sky_shrine_cell()
	t.check(Vector2(shrine).length() > 700.0, "the Sky Shrine stands far out (%s)" % shrine)
	trial.enter(player)
	await t.frames(3)
	t.check(instances.is_inside() and instances.room.title == "Puzzlementson", "the shrine opens on Puzzlementson")
	t.equal(trial._chambers[2]["lamps"].size(), 3, "all three puzzle lamps are built")
	t.equal(trial._chambers[3]["orbs"].size(), 4, "all four chime indicators are built")
	t.equal(trial._chambers[6]["fires"].size(), 4, "all four brazier indicators are built")
	t.equal(trial._chambers[8]["orbs"].size(), 4, "all four echo indicators are built")
	t.equal(trial._chambers[9]["orbs"].size(), 4, "all four colour indicators are built")
	t.equal(trial.solved, 0, "no puzzle solved yet")
	# Out of order does nothing; dying loses the way.
	trial._solve(3)
	t.equal(trial.solved, 0, "puzzles are solved in order")
	for k in 3:
		trial._solve(k)
	t.equal(trial.solved, 3, "three solved")
	instances.leave()
	await t.frames(2)
	t.equal(trial.solved, 0, "leaving (or dying) starts the trial over")
	t.check(not player.flight_unlocked, "no wings yet")
	# All ten, the Edge, the fall.
	trial.enter(player)
	await t.frames(3)
	for k in 10:
		trial._solve(k)
	t.equal(trial.solved, 10, "all ten puzzles solved")
	trial._start_fall()
	await t.frames(3)
	t.check(player.falling, "the player falls")
	t.check(instances.room.title == "The Trial of Panic", "into the Trial of Panic")
	player.global_position = Vector2(player.global_position.x, trial._fall_end + 4.0)
	await t.frames(4)
	t.check(player.flight_unlocked, "surviving the fall awakens flight")
	t.check(player.flying and not instances.is_inside(), "and the player rises into the open sky")
	t.check(Appearance.layers({"race": "human", "flight_wings": true}).get("wings", {}).get("sheet", "") == "wings_3", "with the wings of flight")
	player.toggle_flight()
	t.check(not player.flying and player.collision_mask & TerrainTiles.WALL_COLLISION != 0, "T lands again")
	t.check(player.save_data().get("flight_unlocked", false), "flight is kept in the save")
	t.close_game()


func test_the_world_remembers(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var world: World = main.get_node("World")
	var memory: WorldMemory = main.get_node("WorldMemory")
	var here := world.world_to_cell(player.global_position)
	# Felling: stumps, then a clearing.
	for i in WorldMemory.CLEARING:
		memory.note(here, "chops")
	t.equal(memory.count(here, "chops"), WorldMemory.CLEARING, "felled trees are counted for the area")
	var spawner: ResourceSpawner = main.get_node("Resources")
	var stump := spawner._stump(player.global_position)
	t.check(stump is ResourceSpawner.Stump, "a felled tree leaves a stump")
	stump.queue_free()
	# Footsteps wear a trail.
	var tile := here + Vector2i(3, 0)
	memory.trails["%d,%d" % [tile.x, tile.y]] = WorldMemory.TRAIL
	t.equal(memory.wear(tile), 2, "a well-walked tile is a dirt trail")
	t.equal(memory.wear(tile + Vector2i(9, 9)), 0, "an unwalked one is not")
	# Death three times in a place grows a Sorrow Bloom; a boss leaves a scar.
	for i in WorldMemory.SORROW:
		memory.note(here, "deaths")
	memory.boss_fell("hollow_king")
	memory._show_near(player.global_position)
	var blooms := memory.get_children().filter(func(n: Node) -> bool: return n is WorldMemory.SorrowBloom)
	var scars := memory.get_children().filter(func(n: Node) -> bool: return n is WorldMemory.BossScar)
	t.equal(blooms.size(), 1, "a Sorrow Bloom grows where the player fell again and again")
	t.equal(scars.size(), 1, "the ground stays scarred where a boss fell")
	(blooms[0] as WorldMemory.SorrowBloom)._kneel(player)
	t.check(player.buffs.has("sorrows_lesson"), "kneeling at the bloom teaches Sorrow's Lesson")
	# Villagers have heard about it all.
	var talk := memory.rumours(here)
	t.check(talk.size() >= 2, "villagers speak of what happened nearby (%d rumours)" % talk.size())
	# Blood draws monsters; magic sharpens their senses.
	for i in 120:
		memory.note(here, "kills")
	for i in 60:
		memory.note(here, "magic")
	t.check(memory.violence(here) > 1.2, "more monsters stir where much blood was spilled")
	t.check(memory.harmonics(here) > 1.4, "monsters hear further where magic was cast")
	# Abandoned camps count their days.
	t.equal(memory.days_abandoned("camp:test", 3), 0, "a camp's first day empty")
	t.equal(memory.days_abandoned("camp:test", 8), 5, "and five days later")
	var saved := memory.save_data()
	t.check(saved["scars"].size() == 1 and saved["areas"].size() >= 1, "the memory is kept in the save")
	# Resonance: the song from the inscription opens the hidden chamber.
	var structures: Structures = main.get_node("Structures")
	var placed: Array = []
	structures._resonance(here + Vector2i(20, 0), "ruin:test", 5, placed)
	var stones := placed.filter(func(n: Node) -> bool: return n is Prop and (n as Prop).prompt_text.begins_with("Strike the"))
	t.equal(stones.size(), 4, "a ruin with four chime stones")
	for node: Node in placed:
		structures.add_child(node)
	var song := RandomNumberGenerator.new()
	song.seed = hash("ruin:test:song")
	for i in 5:
		var index := song.randi_range(0, 3)
		(stones[index] as Prop).on_interact.call(player)
	t.check(structures.used.has("ruin:test:resonance"), "the song struck in order wakes the ruin")
	t.check(placed.any(func(n: Node) -> bool: return n is Prop and (n as Prop).prompt_text == "Descend into the hidden chamber"), "and a stair opens to a hidden chamber")
	for node: Node in placed:
		node.queue_free()
	t.close_game()


func test_factions_learn_how_you_fight(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var spawner: EnemySpawner = main.get_node("Enemies")
	var factions: Factions = main.get_node("Factions")
	var at := player.global_position + Vector2(400, 0)
	t.equal(Factions.of("husk"), "hollow", "husks are of the Hollow Host")
	t.equal(Factions.of("deer"), "", "deer belong to no faction")
	# One shot with a bow, and it gets away: the Host hears of an archer.
	var scout := spawner.spawn_at(at, 1, Enemy.Rank.NORMAL, "husk")
	scout.take_damage(1.0, Vector2.ZERO, false, "bows")
	scout.escape()
	t.check(factions.knows("hollow", "styles", "ranged") > 0.0, "an escaped husk tells of the bow")
	t.equal(factions.knows("feral", "styles", "ranged"), 0.0, "other factions know nothing of it")
	scout.queue_free()
	factions.report("hollow", {"styles": {"ranged": 9}})
	t.equal(factions.belief("hollow"), "ranged", "the Hollow Host now believe you an archer")
	# Their next come ready for arrows (spread out), not for blades.
	var spread := 0
	var fresh: Array[Enemy] = []
	for i in 8:
		var husk := spawner.spawn_at(at + Vector2(i * 70, 200), 1, Enemy.Rank.NORMAL, "husk")
		fresh.append(husk)
		if husk.spread:
			spread += 1
	t.check(spread >= 3, "most come spread out (%d of 8)" % spread)
	t.equal(fresh[0].expected, "ranged", "and expect a bow")
	# False Reputation: a sword catches them off guard.
	# (Leave aside a dodge or a shield it may have rolled.)
	fresh[0].modifiers.erase("evasive")
	fresh[0].shield = 0.0
	var before := fresh[0].health.current
	fresh[0].take_damage(10.0, Vector2.ZERO, false, "swords")
	t.check(is_equal_approx(before - fresh[0].health.current, 10.0 * Factions.SURPRISE), "the first sword blow lands harder (%.1f)" % (before - fresh[0].health.current))
	before = fresh[0].health.current
	fresh[0].take_damage(10.0, Vector2.ZERO, false, "swords")
	t.check(is_equal_approx(before - fresh[0].health.current, 10.0), "only the first")
	# Warnings: fire makes kin brace; blades make them raise shields.
	var a := spawner.spawn_at(at + Vector2(0, 400), 1, Enemy.Rank.NORMAL, "husk")
	var b := spawner.spawn_at(at + Vector2(60, 400), 1, Enemy.Rank.NORMAL, "husk")
	a.take_damage(2.0, Vector2.ZERO, false, "", "fire")
	t.check(float(b.wards.get("fire", 0.0)) > 0.0 and b.spread, "a husk burned shouts a warning: its kin brace against fire")
	a.take_damage(1.0, Vector2.ZERO, false, "axes")
	a.take_damage(1.0, Vector2.ZERO, false, "axes")
	t.check(b.shield > 0.0, "struck twice up close, it calls shields up")
	# Knowledge fades while the player keeps away.
	var sure := factions.knows("hollow", "styles", "ranged")
	(factions.known["hollow"] as Dictionary)["day"] = int((factions.known["hollow"] as Dictionary)["day"]) - 3
	t.check(factions.knows("hollow", "styles", "ranged") < sure * 0.5, "three days away and they forget much of it")
	t.check(not factions.rumours().is_empty() or factions.belief("hollow") == "", "villagers repeat what the monsters say")
	t.check(factions.save_data()["known"].has("hollow"), "faction knowledge is kept in the save")
	for enemy: Enemy in fresh + [a, b]:
		enemy.queue_free()
	t.close_game()


func test_map_pins_recap_bedroll_and_the_log(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var map: MapMenu = main.get_node("Menus").get_menu("map")
	# Pins are kept in the save with their names, looks and arrows.
	MapMenu.pins = [{"tile": [10, -4], "name": "Ore vein", "style": 3, "tracked": true}]
	var saved := map.save_data()
	MapMenu.pins = []
	map.load_data(saved)
	t.equal(MapMenu.pins.size(), 1, "a pin survives saving")
	t.equal(MapMenu.tracked_pin(), 0, "and keeps its arrow")
	t.equal(MapMenu.pin_at(Vector2i(10, -4)), 0, "found by its tile")
	var overlay: OverlayHUD = main.get_node("OverlayHUD")
	t.check(overlay._targets().any(func(target: Array) -> bool: return target[2] == "Ore vein"), "the tracked pin gets an arrow")
	MapMenu.pins = []
	# The death recap names what struck.
	var husk := (main.get_node("Enemies") as EnemySpawner).spawn_at(player.global_position + Vector2(40, 0), 1, Enemy.Rank.NORMAL, "husk")
	player.harm_log.clear()
	player._log_harm(husk.global_position, 12.0, "")
	player._log_harm(husk.global_position, 8.0, "fire")
	t.check(player.death_recap().contains("Husk"), "the recap names the husk (%s)" % player.death_recap())
	husk.queue_free()
	await t.frames(1)
	# A bedroll sleeps through the night when nothing is near.
	var day_night: DayNight = main.get_node("DayNight")
	day_night.time = 0.9
	var day := day_night.day
	t.check(day_night.is_night(), "it is night")
	t.equal(player.sleep_rough(), "", "the bedroll sleeps")
	t.check(day_night.day == day + 1 and not day_night.is_night(), "and it is morning")
	t.check(player.buffs.has("well_rested"), "the player wakes Well Rested")
	t.check(player.sleep_rough() != "", "but not by day")
	# The loot filter leaves lesser gear on the ground.
	GameSettings.loot_filter = 2
	var common := Pickup.create(player, LootGenerator.make_equipment(1, 0, "sword"))
	t.check(common.filtered(), "common gear stays on the ground with Rare+ chosen")
	GameSettings.loot_filter = 0
	t.check(not common.filtered(), "and is picked up with All")
	common.free()
	# Colour-blind warning colours.
	GameSettings.colorblind = "deuteranopia"
	t.check(Enemy.telegraph_color() != Enemy.TELEGRAPH, "warnings change colour for red-green colour blindness")
	GameSettings.colorblind = "off"
	# The log keeps what was said.
	var chronicle: Chronicle = main.get_node("Chronicle")
	Chronicle.say(main.get_tree(), "speech", "Mira", "The well's gone sour again.")
	t.check(chronicle.entries.back()[4] == "The well's gone sour again." and chronicle.entries.back()[3] == "Mira", "speech goes into the log")
	t.check(chronicle.save_data()["entries"].size() > 0, "the log is kept in the save")
	t.close_game()


func test_heartroots_wake_bind_gnaw_and_mend(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var roots: Heartroots = main.get_node("Heartroots")
	# Roots only break the ground far out, where the land is old.
	var far := int(WorldGenerator.distance_for_level(Unlocks.level_of("heartroots")) / Heartroots.REGION)
	var found: Array = []
	for ry in range(-6, 7):
		for rx in range(-6, 7):
			var c: Variant = roots.root_in(Vector2i(far + rx, ry))
			if c != null:
				found.append(c)
	t.check(found.size() > 10, "roots lie about the land far out (%d)" % found.size())
	t.check(roots.root_in(Vector2i(2, 2)) == null, "and none near the Sanctuary")
	var pair: Array = []
	for a: Vector2i in found:
		for b: Vector2i in found:
			if pair.is_empty() and a != b and Vector2(a - b).length() <= Heartroots.LINK_REACH:
				pair = [Heartroots.key_of(a), Heartroots.key_of(b)]
	t.check(not pair.is_empty(), "two roots near enough to bind")
	for key: String in pair:
		var candidate_craving: Array = roots.craving_of(key)
		player.inventory.add(Item.create(candidate_craving[0], candidate_craving[1]))
		roots._use(key, player)
		t.check(roots.woken.has(key), "fed what it craves, the root wakes")
	roots._use(pair[0], player)
	t.equal(roots.thread_from, pair[0], "a thread is drawn from the first root")
	roots._use(pair[1], player)
	t.equal(roots.links.size(), 1, "bound to the second")
	var at: Vector2 = (main.get_node("World") as World).cell_to_world(Heartroots.cell_from(pair[0]))
	t.check(roots.holds(at), "the land round a bound root is held")
	roots.links[0]["cut"] = true
	t.check(not roots.holds(at), "a gnawed vein holds nothing")
	var want: Array = roots.craving_of(pair[0])
	player.inventory.add(Item.create(want[0], want[1]))
	roots._use(pair[0], player)
	t.check(not roots.links[0]["cut"], "fed again, the root mends its vein")
	var saved := roots.save_data()
	roots.load_data(saved)
	t.equal(roots.links.size(), 1, "veins are saved")
	t.close_game()


func test_oaths_are_sworn_kept_and_broken(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var oaths: Oaths = main.get_node("Oaths")
	var offers: Array = oaths._offers(Vector2i(0, 0))
	t.equal(offers.size(), 3, "three oaths are offered at a stone")
	oaths._swear({"kind": "slay", "text": "test", "need": 2, "have": 0, "until": 99, "village": [0, 0], "penance": false})
	t.check(not oaths.ribbon().is_empty(), "the oath shows on the tracker")
	var gold := player.inventory.gold
	oaths._on_kill({"rank": 0})
	oaths._on_kill({"rank": 0})
	t.check(oaths.sworn.is_empty() and oaths.total_kept() == 1, "slaying enough keeps it")
	t.check(player.inventory.gold > gold and oaths.marks > 0, "kept, it pays gold and Oath Marks")
	var before := player.trade.buy_price(100)
	oaths._swear({"kind": "unbroken", "text": "test", "need": 2, "have": 0, "until": 99, "village": [0, 0], "penance": false})
	Events.player_died.emit(0)
	t.check(oaths.branded(), "falling breaks it and brands you")
	t.check(player.trade.buy_price(100) > before, "an Oathbreaker pays more (%d)" % player.trade.buy_price(100))
	t.close_game()


func test_caravans_roll_the_roads_and_pay_their_sponsors(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var caravans: Caravans = main.get_node("Caravans")
	var night: DayNight = main.get_node("DayNight")
	var world: World = main.get_node("World")
	var village := Vector2i.ZERO
	for ry in range(-2, 3):
		for rx in range(-2, 3):
			var c: Variant = world.generator.village_center(Vector2i(rx, ry))
			if c != null and not world.generator.roads_near(Vector2i(rx, ry)).is_empty():
				village = c
	var found: Array = []
	for day in range(1, 8):
		night.day = day
		for time in [0.3, 0.45, 0.6]:
			night.time = time
			found = caravans.caravans_near(village)
			if not found.is_empty():
				break
		if not found.is_empty():
			break
	t.check(not found.is_empty(), "caravans are out on the roads")
	var caravan: Dictionary = found[0][0]
	var a := caravans.position_at(caravan, 0.0)
	var b := caravans.position_at(caravan, 1.0)
	t.check(world.world_to_cell(a).distance_to(caravan["from"]) < 4.0 and world.world_to_cell(b).distance_to(caravan["to"]) < 4.0, "they run from one village to the other")
	player.inventory.add_gold(100000)
	var gold := player.inventory.gold
	caravans._sponsor(caravan, player)
	t.equal(player.inventory.gold, gold - caravans.share_price(), "a share is bought")
	caravans.done[caravan["key"]] = "arrived"
	night.day += 2
	caravans._settle_shares()
	t.check(caravans.shares.is_empty() and player.inventory.gold > gold, "arrived, it pays back more")
	caravans._start_escort(caravan)
	caravans.escort["ambushes"] = []
	caravans.escort["t"] = 1.0
	caravans._arrived()
	t.equal(caravans.standing_of(caravan["to"]), 1, "an escort earns Road Standing")
	t.close_game()


## Nothing stands on another thing's tile: no prop on a wall, no two props
## on one tile, at the Sanctuary and in every site near the start.
func test_one_thing_to_a_tile(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var world: World = main.get_node("World")
	var structures: Structures = main.get_node("Structures")
	var chunks: Array[Vector2i] = [Vector2i.ZERO]
	for cy in range(-6, 7):
		for cx in range(-6, 7):
			if not structures.site_for(Vector2i(cx, cy)).is_empty():
				chunks.append(Vector2i(cx, cy))
	for chunk: Vector2i in chunks:
		@warning_ignore("integer_division")
		player.global_position = world.cell_to_world(chunk * World.CHUNK_SIZE + Vector2i.ONE * (World.CHUNK_SIZE / 2))
		world.load_around_now(player.global_position)
		await t.frames(2)
		var holder := {}
		for node: Variant in structures._by_chunk.get(chunk, []):
			if not is_instance_valid(node):
				continue
			var blocks: bool = node is StoneWall or (node is Prop and (node as Prop).z_index >= 0 and not (node as Prop).is_wall_dressing())
			if not blocks:
				continue
			var cell := Vector2i(((node as Node2D).position / PropSpacing.TILE).floor())
			t.check(not holder.has(cell), "chunk %s: %s and %s share tile %s" % [chunk, holder.get(cell, ""), (node as Node).name, cell])
			holder[cell] = (node as Node).name
	player.global_position = Vector2.ZERO
	world.load_around_now(Vector2.ZERO)
	await t.frames(2)


## Every terrain has its own row in each tile sheet, a name and a map colour.
func test_every_terrain_has_its_own_tiles(t: TestContext) -> void:
	var count := TerrainTiles.Type.size()
	t.equal(TerrainTiles.NAMES.size(), count, "terrain names")
	t.equal(TerrainTiles.COLORS.size(), count, "terrain map colours")
	t.equal(TerrainTiles.OVERLAP_ORDER.size(), count, "terrain overlap order")
	for sheet: Texture2D in [TerrainTiles.ATLAS, TerrainTiles.FRINGES, TerrainTiles.SHORES]:
		t.equal(sheet.get_height(), count * TerrainTiles.TILE_SIZE, "rows in %s" % sheet.resource_path)


## The hand-drawn dusk forest pictures stand on their own textures: each is
## found, drawn whole, stands on its foot, keeps still in the wind and grows
## somewhere (Gloomwood, the Withered Fields or the Crimson Moor).
func test_dusk_flora_stands_whole(t: TestContext) -> void:
	var grown := {}
	for biome: Dictionary in Flora.BIOMES.values():
		for look: int in biome["trees"] + biome["bushes"]:
			grown[look] = true
	for look: int in Flora.DUSK:
		var picture: Texture2D = Flora.tall_texture(look)
		t.check(picture != null, "dusk picture %d loads" % look)
		t.equal(Flora.tall_region(look).size, picture.get_size(), "dusk picture %d drawn whole" % look)
		t.check(Flora.tall_offset(look) + picture.get_height() / 2.0 > 0.0, "dusk picture %d stands on its foot" % look)
		t.check(Seasons.material_for(look) == Wind.still, "dusk picture %d keeps still" % look)
		t.check(not look in Flora.WOODEN, "dusk picture %d gives no wood" % look)
		t.check(grown.has(look), "dusk picture %d grows somewhere" % look)
