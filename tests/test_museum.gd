extends RefCounted
## The Museum of the Wilds: four wings of first finds, one collection for
## every village's hall, a reward for each finished wing, and Heartline
## points for every gift.


func test_wings_match_their_achievements(t: TestContext) -> void:
	for entry: Dictionary in Museum.WINGS:
		var id: String = entry["id"]
		var list := Museum.exhibits(id)
		t.check(not list.is_empty(), "the %s wing has exhibits" % id)
		var found := false
		for achievement: Dictionary in Codex.ACHIEVEMENTS:
			if achievement["id"] == Museum.achievement_id(id):
				found = true
				t.equal(int(achievement["goal"]), list.size(), "the %s wing's achievement asks for every exhibit" % id)
				t.equal(achievement["stat"], "museum_" + id, "and counts the wing")
		t.check(found, "the %s wing pays an achievement" % id)
	t.equal(Museum.exhibits("fish").size(), FishJournal.all_fish().size(), "the Aquarium holds every journal fish")
	for relic: String in Museum.exhibits("relics"):
		t.check(ItemDB.ITEMS.has(relic), "%s is a real item" % relic)
	for gem: String in Museum.exhibits("gems"):
		t.check(ItemDB.ITEMS.has(Museum.icon_item("gems", gem)), "%s has a picture" % gem)
	for source: String in ["museum_exhibits", "museum_wings"]:
		t.check(Heartline.SOURCES.has(source), "the Heartline counts %s" % source)


func test_donations_take_one_and_fill_a_wing(t: TestContext) -> void:
	var main := await t.game()
	var museum: Museum = main.get_node("Museum")
	var codex: Codex = main.get_node("Codex")
	var player: Player = main.get_node("Player")
	var saved_stats := codex.stats.duplicate()
	var saved_done := codex.done.duplicate()
	# Away from any hall nothing is taken.
	player.inventory.add(Item.create("ruby_2"))
	if not museum.at_hall():
		t.check(museum.donate("gems", "ruby") != "", "away from a hall the museum takes nothing")
	# Stand at a hall of our own.
	var hall := Node2D.new()
	hall.add_to_group(Museum.HALL_GROUP)
	main.add_child(hall)
	hall.global_position = player.global_position
	var before := player.inventory.count_of("ruby_2")
	t.equal(museum.donate("gems", "ruby"), "", "a ruby is given at the hall")
	t.equal(player.inventory.count_of("ruby_2"), before - 1, "one ruby is taken")
	t.check(museum.is_donated("gems", "ruby"), "and is on show")
	t.check(museum.donate("gems", "ruby") != "", "the same kind is not taken twice")
	for kind: String in Gems.KINDS:
		if not museum.is_donated("gems", kind):
			player.inventory.add(Item.create(kind + "_1"))
			t.equal(museum.donate("gems", kind), "", "%s is given" % kind)
	t.check(museum.is_full("gems"), "the Gem Gallery is full")
	t.check(codex.is_done("museum_gems"), "and its achievement is paid")
	t.check(int(codex.stats.get("museum_wings", 0)) >= 1, "a finished wing is counted for the Heartline")
	hall.queue_free()
	codex.stats = saved_stats
	codex.done = saved_done
	codex.count("museum_exhibits", 0)
