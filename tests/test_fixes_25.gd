extends RefCounted
## The 25 fixes of December 20, kept fixed: saves that wait between writes
## and never overwrite an unreadable world, backups that read as dates,
## what a guest takes home, sleeping across midnight, hunger told once,
## the max level, bulk selling and slow motion that is never cut short.


func test_backup_dates_read_as_dates(t: TestContext) -> void:
	t.equal(SaveGame.backup_when("2026-12-19_14-30-05"), "2026-12-19 14:30", "a backup reads as a date and a time")
	t.equal(SaveGame.backup_when("2026-12-19_14-30-05-before-restore"), "2026-12-19 14:30  (before restore)", "and says when it was kept before a restore")
	t.equal(SaveGame.backup_when("2026-12-19_14-30-05-unreadable"), "2026-12-19 14:30  (couldn't be read)", "or that it couldn't be read")


func test_saves_wait_between_writes(t: TestContext) -> void:
	t.check(SaveGame.MIN_SAVE_GAP >= 1.0, "asked-for saves wait a moment between writes")


func test_a_guest_takes_progress_home(t: TestContext) -> void:
	for section: String in ["quests", "quest_book", "eight_echoes", "heartdeep", "hunger", "tavern_dice"]:
		t.check(section in SaveGame.CARRIED, "%s comes home from a friend's world" % section)
	t.check("destinations" in SaveGame.HOME_ONLY_KEYS["quest_book"], "but where a quest's place was found stays with its world")


func test_unreadable_save_is_kept_and_recovered(t: TestContext) -> void:
	var id := "world_test_unreadable_%d" % randi()
	var last_slot := GameSettings.last_slot
	SaveGame.use_slot(id)
	SaveGame._data = {"meta": {"name": "Broken"}, "leveling": {"level": 7}}
	SaveGame._write()
	SaveGame.make_backup()
	var file := FileAccess.open(SaveGame._slot_path(id), FileAccess.WRITE)
	file.store_string("{ not json")
	file.close()
	SaveGame.reload()
	t.equal(int(SaveGame.get_section("leveling").get("level", 0)), 7, "the newest backup is loaded in its place")
	t.check(SaveGame.recovered_note != "", "and the player is told")
	t.check(SaveGame.backups_for(id).any(func(b: Dictionary) -> bool: return b["unreadable"]), "the unreadable file is kept among the backups")
	SaveGame.delete_slot(id)
	t.equal(SaveGame.backup_count(id), 0, "deleting the world deletes its backups")
	SaveGame.recovered_note = ""
	GameSettings.set_value("last_slot", last_slot)


func test_sleep_before_midnight_starts_a_new_day(t: TestContext) -> void:
	var main := await t.game()
	var day_night: DayNight = main.get_node("DayNight")
	day_night.time = 0.9
	var day := day_night.day
	day_night.skip_to(DayNight.WAKE_TIME)
	t.equal(day_night.day, day + 1, "before midnight, sleep wakes you on the next day")
	day_night.time = 0.1
	day = day_night.day
	day_night.skip_to(DayNight.WAKE_TIME)
	t.equal(day_night.day, day, "after midnight the day has already turned")
	t.close_game()


func test_hungry_is_told_once(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var told := [0]
	var count := func(title: String, _detail: String) -> void:
		if title == "HUNGRY":
			told[0] += 1
	Events.announcement.connect(count)
	player.hunger.fullness = 0.0
	player.hunger._process(0.1)
	player.buffs.remove("hungry")
	player.hunger._process(0.1)
	t.equal(told[0], 1, "losing the Hungry mark (a death) doesn't bring the pop-up back")
	Events.announcement.disconnect(count)
	t.check(absf(Hunger.EMPTY_AFTER - DayNight.DAY_SECONDS) < DayNight.DAY_SECONDS * 0.25, "a full stomach lasts about a day, as the Handbook says")
	t.close_game()


func test_max_level_bar_is_full(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	player.leveling.level = Leveling.MAX_LEVEL
	player.leveling.xp = 0
	var hud := main.get_node("HUD")
	hud._refresh()
	t.equal(hud._xp_line.tooltip_text, "Max level reached", "the experience line says the top is reached")
	t.close_game()


func test_worked_gear_counts_as_worked(t: TestContext) -> void:
	var plain := Item.create("rusty_sword")
	t.check(not ShopMenu._worked(plain), "plain gear sells without a second press")
	plain.upgrade = 1
	t.check(ShopMenu._worked(plain), "upgraded gear asks first")


func test_slow_motion_is_not_cut_short(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	player.slow_motion(0.06, 0.05)
	Engine.time_scale = 0.12
	await t.tree.create_timer(0.15, true, false, true).timeout
	t.check(is_equal_approx(Engine.time_scale, 0.12), "a hit-stop ending leaves a cinematic's slow motion alone")
	Engine.time_scale = 1.0
	t.close_game()
