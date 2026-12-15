extends RefCounted
## The heightmap terrain (hills, valleys, slopes instead of steps cut into
## the banks) and the cave layouts. Pure functions of a seed: no game needed.

const SEED := 424242


func test_home_ground_stays_level(t: TestContext) -> void:
	var generator := WorldGenerator.new(SEED)
	var raised := 0
	for y in range(-55, 56, 5):
		for x in range(-55, 56, 5):
			if Vector2(x, y).length() <= WorldGenerator.HOME_FLAT - 2.0 and generator.height_at(Vector2i(x, y)) > 0:
				raised += 1
	t.equal(raised, 0, "the Sanctuary and the first homes round it stand on level ground")


func test_the_land_rolls_in_hills(t: TestContext) -> void:
	var generator := WorldGenerator.new(SEED)
	var counts: Dictionary = {}
	var highest := 0
	for y in range(-1600, 1601, 23):
		for x in range(-1600, 1601, 23):
			var cell := Vector2i(x, y)
			if Vector2(cell).length() < WorldGenerator.HOME_HILLS_FULL or not generator.is_dry_land(cell):
				continue
			var height: int = floori(generator.hill_value(cell))
			counts[height] = int(counts.get(height, 0)) + 1
			highest = maxi(highest, height)
	t.check(int(counts.get(0, 0)) > 0, "there are valleys and level lowland")
	t.check(int(counts.get(1, 0)) > 0 and int(counts.get(2, 0)) > 0, "the land rises in hills of more than one step")
	t.check(highest <= WorldGenerator.MAX_LAND_STEPS, "hills never stand higher than the heightmap allows")


func test_most_rises_are_slopes(t: TestContext) -> void:
	var generator := WorldGenerator.new(SEED)
	var slopes := 0
	var banks := 0
	var road_banks := 0
	for y in range(-1500, 1501, 3):
		for x in range(-1500, 1501, 7):
			var cell := Vector2i(x, y)
			if not generator.is_cliff_base(cell):
				continue
			var upper := generator.tile_type_at(cell + Vector2i.UP)
			# Mountains stand in rock faces: only open country counts here.
			if CliffFaces.level(upper) > 0 or generator.height_at(cell + Vector2i.UP) - generator.height_at(cell) != 1:
				continue
			if generator.is_slope(cell):
				slopes += 1
			else:
				banks += 1
				if upper in WorldGenerator.ROAD_GROUND or generator.tile_type_at(cell) in WorldGenerator.ROAD_GROUND:
					road_banks += 1
	t.check(slopes + banks > 0, "the sampled land has rises in it")
	t.check(slopes > banks * 2, "most one-step rises are slopes to walk up (%d slopes, %d banks)" % [slopes, banks])
	t.equal(road_banks, 0, "a road always climbs a rise in a slope")


func test_villages_stand_level(t: TestContext) -> void:
	var generator := WorldGenerator.new(SEED)
	var center := generator.first_village()
	var radius := int(generator.village_radius(center))
	var height := generator.height_at(center)
	var uneven := 0
	for y in range(-radius, radius + 1, 2):
		for x in range(-radius, radius + 1, 2):
			if Vector2(x, y).length() <= radius and generator.height_at(center + Vector2i(x, y)) != height:
				uneven += 1
	t.equal(uneven, 0, "a village sits level on its own step of ground")


func test_cave_layouts(t: TestContext) -> void:
	var instances := Instances.new()
	for layout: String in ["chambers", "winding", "grand", "galleries", ""]:
		for cave_seed in [1, 77, 4040]:
			var random := RandomNumberGenerator.new()
			random.seed = cave_seed
			var size := Vector2i(36, 24)
			var open: Dictionary = instances._grow_cave(random, size, layout)
			var label := layout if layout != "" else "rolled"
			t.check(open.size() >= 120, "a %s cave has room to explore (%d cells)" % [label, open.size()])
			var inside := true
			for cell: Vector2i in open:
				if cell.x < 1 or cell.y < 1 or cell.x >= size.x - 1 or cell.y >= size.y - 1:
					inside = false
			t.check(inside, "a %s cave keeps a wall of rock all round" % label)
			# Everything open joins up: the largest region is all of it.
			t.equal(instances._largest_region(open).size(), open.size(), "every part of a %s cave can be walked to" % label)
	instances.free()
