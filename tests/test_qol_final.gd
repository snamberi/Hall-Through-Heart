extends RefCounted


func test_expiring_buff_icon(t: TestContext) -> void:
	t.equal(BuffBar.icon_opacity({"time": 10.0, "total": 30.0}), 1.0, "a fresh buff is fully visible")
	t.check(BuffBar.icon_opacity({"time": 0.5, "total": 30.0}) < BuffBar.icon_opacity({"time": 3.0, "total": 30.0}), "the icon fades as a timed effect expires")
	t.equal(BuffBar.icon_opacity({"time": 1.0, "total": 1.0, "lasting": true}), 1.0, "a lasting bond never fades")
	t.equal(BuffBar.icon_opacity({"time": 1.0, "total": 1.0}), 1.0, "a short buff still starts at full visibility")


func test_other_players_damage_filter(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var spawner: EnemySpawner = main.get_node("Enemies")
	var enemy := spawner.spawn_at(player.position + Vector2(160, 0), 10)
	enemy.modifiers.clear()
	enemy.shield = 0.0
	enemy.shield_max = 0.0
	var shared := NetWorld.new()
	shared._owned[1] = enemy
	var before := enemy.health.current
	var old_text := GameSettings.combat_text
	var old_other := GameSettings.show_other_player_damage
	GameSettings.combat_text = "all"
	GameSettings.show_other_player_damage = false
	var count_hits := func() -> int:
		return spawner.get_children().filter(func(node: Node) -> bool: return node is DamageNumber.PixelHit).size()
	var baseline: int = count_hits.call()
	shared._on_msg("hit", {"id": 1, "a": 4.0}, 7)
	t.check(enemy.health.current < before, "hiding a teammate's number still applies their hit")
	t.equal(count_hits.call(), baseline, "the relayed teammate hit stays hidden")
	shared._on_msg("status", {"id": 1, "s": "burn", "d": 3.0, "w": 2.0}, 7)
	enemy._update_statuses(0.6)
	t.equal(count_hits.call(), baseline, "the teammate's damage-over-time ticks stay hidden")
	enemy.take_damage(4.0, Vector2.ZERO)
	t.equal(count_hits.call(), baseline + 1, "local hits are still shown")
	GameSettings.show_other_player_damage = true
	shared._on_msg("hit", {"id": 1, "a": 4.0, "el": "fire"}, 7)
	t.equal(count_hits.call(), baseline + 2, "enabling other players' numbers shows their elemental damage")
	GameSettings.combat_text = old_text
	GameSettings.show_other_player_damage = old_other
	shared.free()
	enemy.queue_free()


func test_quest_notification_opens_the_latest_entry(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var book: QuestBook = main.get_node("QuestBook")
	var feed: PickupFeed = main.get_node("HUD/PickupFeed")
	var menus := main.get_node("Menus")
	var id := "main_first_step"
	book.tracked.assign([id])
	book._note_progress()
	book._note_entry("main_torchlight", "An older update")
	player.inventory.add(Item.create("oak_wood"))
	book._note_progress()
	t.equal(book.unread_entry, id, "the latest objective progress replaces the old notification")
	t.check(feed._quest_button.visible and feed._quest_button.tooltip_text.contains("The First Step"), "the notification offers to open the updated quest")
	var prior_touch := TouchControls.active
	TouchControls.active = true
	feed._process(0.0)
	t.check(feed.offset_bottom <= -290.0, "touch players can tap it above the combat buttons")
	TouchControls.active = prior_touch
	feed._process(0.0)
	book.read_entry("main_torchlight")
	t.equal(book.unread_entry, id, "reading an older entry leaves the latest one unread")
	feed._quest_button.pressed.emit()
	var journal: QuestBookMenu = menus.get_menu("journal")
	t.equal(menus.open_id(), "journal", "the notification opens the Quest Book")
	t.equal(journal._selected, id, "it selects the quest that advanced")
	t.equal(journal._title.text, "The First Step", "the opened quest's details are visible")
	t.check(book.unread_entry.is_empty() and not feed._quest_button.visible, "reading the entry clears the notification")
	menus.close()


func test_copy_host_join_address(t: TestContext) -> void:
	var page := MultiplayerPage.new()
	t.tree.root.add_child(page)
	var invite := page._host_invite
	invite.set_addresses(PackedStringArray(), Net.PORT)
	t.check(invite.disabled, "copy is unavailable without a LAN address")
	invite.set_addresses(PackedStringArray(["192.168.0.11"]), 24681)
	t.check(not invite.disabled, "the host screen offers Copy when it has an address")
	if DisplayServer.get_name() != "headless":
		var old_clipboard := DisplayServer.clipboard_get()
		invite.pressed.emit()
		t.equal(DisplayServer.clipboard_get(), "192.168.0.11:24681", "copy includes the host and actual port")
		invite.set_addresses(PackedStringArray(["192.168.0.11", "10.0.0.21"]), 24682)
		invite.pressed.emit()
		t.equal(invite._picker.item_count, 2, "hosts with two network addresses can choose one")
		invite._picker.id_pressed.emit(1)
		invite._picker.hide()
		t.equal(DisplayServer.clipboard_get(), "10.0.0.21:24682", "the chosen endpoint can be pasted into Join")
		DisplayServer.clipboard_set(old_clipboard)
	page.queue_free()
	t.close_game()


func test_quest_rewards_in_a_burst_share_one_card(t: TestContext) -> void:
	var lone: Array[Dictionary] = [{"heading": "QUEST COMPLETE", "title": "Four Walls", "xp": 40, "gold": 5, "items": []}]
	t.equal(RewardCard.merge(lone)["heading"], "QUEST COMPLETE", "a single payout keeps its own heading")
	var burst: Array[Dictionary] = []
	for index in 4:
		burst.append({"heading": "QUEST COMPLETE", "title": "Quest %d" % index, "xp": 10, "gold": 3, "items": [Item.create("oak_wood")]})
	var merged := RewardCard.merge(burst)
	t.equal(merged["heading"], "4 QUESTS COMPLETE", "a burst counts its quests in one heading")
	t.equal(merged["title"], "Quest 0, Quest 1 and 2 more", "a merged card names a few quests and counts the rest")
	t.equal(int(merged["xp"]), 40, "a merged card adds up the XP")
	t.equal(int(merged["gold"]), 12, "a merged card adds up the gold")
	t.equal((merged["items"] as Array).size(), 4, "a merged card keeps every item")
	burst.append({"heading": "JOB DONE", "title": "A job", "xp": 0, "gold": 1, "items": []})
	t.equal(RewardCard.merge(burst)["heading"], "5 REWARDS", "mixed payouts share a plain heading")
	t.equal(RewardCard.plural("CARAVAN BROUGHT IN"), "CARAVANS BROUGHT IN", "headings turn plural on their first word")
	var card := RewardCard.new()
	t.tree.root.add_child(card)
	var chimes := [0]
	card.shown.connect(func() -> void: chimes[0] += 1)
	for index in 3:
		card.show_reward("QUEST COMPLETE", "Quest %d" % index, 10, 0, [])
	await t.frames(2)
	t.equal(chimes[0], 1, "three quests finishing at once show one card with one chime")
	var heading: Label = card.get_child(0).get_child(0) as Label if card.get_child_count() > 0 else null
	t.check(heading != null and heading.text == "3 QUESTS COMPLETE", "the card shown counts all three")
	card.queue_free()
