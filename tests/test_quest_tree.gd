extends RefCounted
## The Quest Book's tree: its categories and pages, and how each page is laid out.


func test_every_quest_is_on_one_page(t: TestContext) -> void:
	var seen := {}
	for entry in QuestBookDB.pages():
		var category: String = entry["category"]
		t.check(QuestBookDB.category_name(category) != category, "page %s sits in a named category" % entry["id"])
		for id: String in entry["quests"]:
			t.check(not seen.has(id), "%s is on only one page" % id)
			seen[id] = true
			t.equal(QuestBookDB.page_of(id), entry["id"], "%s knows its page" % id)
	t.equal(seen.size(), QuestBookDB.all().size(), "every quest in the book is on a page")


func test_the_main_story_has_a_page_per_part(t: TestContext) -> void:
	var parts := 0
	for entry in QuestBookDB.pages():
		if entry["chapter"] == "main":
			parts += 1
	t.equal(parts, QuestBookDB.STORY.size(), "each part of the Main Story is its own chapter")
	t.equal(QuestBookDB.page_of("main_first_step"), "main_part_0", "the story opens on its first part")


func test_paths_run_rightwards_and_quests_never_overlap(t: TestContext) -> void:
	var menu := QuestBookMenu.new()
	for entry in QuestBookDB.pages():
		var layout: Dictionary = menu._layout(entry["id"])
		var pos: Dictionary = layout["pos"]
		var parents: Dictionary = layout["parents"]
		t.equal(pos.size(), (entry["quests"] as Array).size(), "every quest on %s has a place" % entry["id"])
		var taken := {}
		for id: String in pos:
			var at: Vector2 = pos[id]
			t.check(not taken.has(at), "%s has a place of its own" % id)
			taken[at] = true
			for need: String in parents[id]:
				t.check((pos[need] as Vector2).x < at.x, "%s stands right of %s, which it needs" % [id, need])
	menu.free()
