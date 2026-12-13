extends RefCounted
## The blood moon's hunt: the Crimson Host's three waves, then its Herald, a
## boss that comes with the red moon and nowhere else, and what they leave.


func _blood_day() -> int:
	var day := 3
	while not DayNight.blood_moon_on(day, 0.9) and day < 200:
		day += 1
	return day


func test_the_herald_answers_only_the_blood_moon(t: TestContext) -> void:
	var data: Dictionary = BossDB.BOSSES.get(BloodHunt.HERALD, {})
	t.check(not data.is_empty(), "the Red Herald is a boss")
	t.check(data.get("blood_moon", false), "it is marked as the blood moon's own")
	t.check((data.get("tiles", [0]) as Array).is_empty(), "it has no land of its own, so no arena")
	t.check(not BloodHunt.HERALD in BossDB.summonable(), "portals and gates never pull it through")
	for tile: int in TerrainTiles.Type.values():
		t.check(BossDB.for_site(tile, 1200, 7) != BloodHunt.HERALD, "no arena holds it")
	var ring: String = data.get("unique", "")
	t.check(ItemDB.ITEMS.get(ring, {}).has("unique"), "its ring is a unique")
	t.check(Uniques.TEXT.has(str(ItemDB.ITEMS.get(ring, {}).get("unique", ""))), "and the ring's power is described")
	for id: String in [ring, BloodHunt.SHARD]:
		t.check(ItemIcons.has(id), "%s has its own picture" % id)
	t.check(RecipeDB.all().any(func(r: Dictionary) -> bool: return r.get("equipment", "") == ring), "the ring can be set from shards")


func test_the_herald_leaves_shards_and_its_ring_the_first_time(t: TestContext) -> void:
	for level: int in [40, 600, 1200]:
		var hoard := BloodHunt.herald_hoard(level, null, true)
		var shards := 0
		var rings := 0
		for item: Item in hoard:
			if item.id == BloodHunt.SHARD:
				shards += item.count
			if item.id == BossDB.BOSSES[BloodHunt.HERALD]["unique"]:
				rings += 1
		t.check(shards >= BloodHunt.HERALD_SHARDS.x and shards <= BloodHunt.HERALD_SHARDS.y, "level %d: %d shards" % [level, shards])
		t.check(rings >= 1, "level %d: the first fall leaves the Red Eclipse" % level)
		t.check(hoard.any(func(item: Item) -> bool: return item.id == "boss_trophy"), "level %d: and a boss's trophy" % level)


func test_the_host_comes_in_waves_then_its_herald_and_melts_at_dawn(t: TestContext) -> void:
	var main := await t.game()
	var sky: DayNight = main.get_node("DayNight")
	var hunt: BloodHunt = main.get_node("BloodHunt")
	var player: Player = main.get_node("Player")
	var told: Array[String] = []
	var record := func(title: String, _detail: String) -> void: told.append(title)
	Events.announcement.connect(record)
	var day := _blood_day()
	player.indoors = false
	sky.indoors = false
	sky.day = day
	sky.time = 0.9
	sky._process(0.01)
	t.check(sky.blood_night(), "the blood moon is up")
	hunt._physics_process(1.0)
	t.equal(hunt.stage, "waiting", "the Host takes its time to gather")
	hunt._physics_process(BloodHunt.GATHER_SECONDS)
	t.equal(hunt.stage, "host", "then it comes")
	t.equal(hunt.hunted_night, BloodHunt.night_of(day, 0.9), "and tonight is spent on it")
	hunt._physics_process(5.0)
	for wave in range(1, BloodHunt.WAVES + 1):
		t.equal(hunt.wave, wave, "wave %d" % wave)
		t.equal(hunt.host.size(), 2 + wave + (1 if wave == BloodHunt.WAVES else 0), "wave %d's size" % wave)
		for enemy: Enemy in hunt.host:
			t.check(enemy.display_name.begins_with(BloodHunt.MOON_MAD), "the Host are moon-mad (%s)" % enemy.display_name)
			t.check(enemy.rank >= Enemy.Rank.ELITE, "and Elites or better")
		if wave == BloodHunt.WAVES:
			t.check(hunt.host.any(func(e: Enemy) -> bool: return e.rank == Enemy.Rank.CHAMPION), "the last wave is led by a Champion")
		for enemy: Enemy in hunt.host:
			enemy.queue_free()
		await t.frames(1)
		hunt._physics_process(BloodHunt.WAVE_GAP + 1.0)
	t.equal(hunt.stage, "herald", "the Host broken, its Herald follows")
	hunt._physics_process(BloodHunt.HERALD_GAP + 1.0)
	t.check(is_instance_valid(hunt.herald), "the Herald comes")
	if is_instance_valid(hunt.herald):
		t.equal(hunt.herald.boss_id, BloodHunt.HERALD, "it is the Red Herald")
		t.equal(hunt.herald.rank, Enemy.Rank.BOSS, "and a boss")
	sky.day = day + 1
	sky.time = 0.3
	sky._process(0.01)
	hunt._physics_process(0.1)
	t.check(not sky.blood_night(), "dawn sets the blood moon")
	t.check(told.has("THE CRIMSON HOST MELTS INTO THE DAWN"), "and the hunt melts away")
	t.check(hunt.herald == null, "the Herald with it")
	t.equal(hunt.stage, "waiting", "ready for another red night")
	sky.day = day
	sky.time = 0.9
	sky._process(0.01)
	hunt._physics_process(BloodHunt.GATHER_SECONDS + 1.0)
	t.equal(hunt.stage, "waiting", "the same night never hunts twice")
	Events.announcement.disconnect(record)
	t.close_game()
