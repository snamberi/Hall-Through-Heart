extends RefCounted
## Home comfort: furniture round a bed gives it a comfort level (each kind
## counted once), and the build preview tells what a piece would add.


func test_comfort_counts_each_kind_once(t: TestContext) -> void:
	var buildings := Buildings.new()
	var tile := float(TerrainTiles.TILE_SIZE)
	var bed := {"id": 1, "kind": "bed", "where": "world", "x": 0.0, "y": 0.0}
	buildings.records = [bed]
	t.equal(buildings.comfort_of(bed), 0, "a bare bed has no comfort")
	buildings.records.append({"id": 2, "kind": "rug", "where": "world", "x": tile, "y": 0.0})
	buildings.records.append({"id": 3, "kind": "rug", "where": "world", "x": 2.0 * tile, "y": 0.0})
	t.equal(buildings.comfort_of(bed), 0, "a second rug adds nothing")
	buildings.records.append({"id": 4, "kind": "bookshelf", "where": "world", "x": 0.0, "y": tile})
	t.equal(buildings.comfort_of(bed), 1, "two kinds make one level")
	buildings.records.append({"id": 5, "kind": "fireplace", "where": "world", "x": 0.0, "y": 30.0 * tile})
	t.equal(buildings.comfort_of(bed), 1, "furniture far from the bed does not count")
	buildings.records.append({"id": 6, "kind": "fireplace", "where": "house:1", "x": 0.0, "y": 0.0})
	t.equal(buildings.comfort_of(bed), 1, "furniture in another place does not count")
	var with_fire := buildings._comfort_points(bed, "fireplace", Vector2(tile, tile))
	t.equal(Buildings.comfort_level(with_fire), 2, "a fireplace counts double")
	for kind: String in Buildings.COMFORT:
		buildings.records.append({"id": 100 + buildings.records.size(), "kind": kind, "where": "world", "x": tile, "y": tile})
	t.equal(buildings.comfort_of(bed), Buildings.COMFORT_MAX, "comfort stops at its top level")
	buildings.free()


func test_comfort_levels_are_named(t: TestContext) -> void:
	t.equal(Buildings.COMFORT_NAMES.size(), Buildings.COMFORT_MAX + 1, "every comfort level has a name")
	t.equal(Buildings.comfort_label(3), "Cosy 3/5", "a label gives the name and the level")
	for kind: String in Buildings.COMFORT:
		t.check(Buildings.KINDS.has(kind), "%s, which gives comfort, can be built" % kind)
	t.check(not Handbook.page("home_comfort").is_empty(), "the Handbook explains home comfort")
