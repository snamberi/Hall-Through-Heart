extends RefCounted
## Hearth Dice with villagers: hands rank right, tougher players further
## out, small stakes, real prizes, and a game at the table pays as it should.


func _hand(faces: Array) -> Array[int]:
	var result: Array[int] = []
	for face: int in faces:
		result.append(face)
	return result


func test_hands_rank_in_order(t: TestContext) -> void:
	var ladder := [[3, 3, 3, 3, 3], [6, 6, 6, 6, 1], [2, 2, 2, 5, 5], [2, 3, 4, 5, 6], [1, 2, 3, 4, 5],
		[6, 6, 6, 1, 2], [5, 5, 4, 4, 1], [6, 6, 1, 2, 3], [1, 2, 3, 4, 6]]
	for i in ladder.size() - 1:
		var better := TavernDice.score(_hand(ladder[i]))
		var worse := TavernDice.score(_hand(ladder[i + 1]))
		t.equal(TavernDice.compare(better, worse), 1, "%s beats %s" % [str(ladder[i]), str(ladder[i + 1])])
		t.equal(TavernDice.compare(worse, better), -1, "%s loses to %s" % [str(ladder[i + 1]), str(ladder[i])])
	t.equal(TavernDice.hand_name(_hand([4, 2, 4, 2, 4])), "A full house", "three and a pair is a full house")
	t.equal(TavernDice.hand_name(_hand([5, 1, 3, 2, 4])), "A straight", "five in a row in any order is a straight")
	t.equal(TavernDice.hand_name(_hand([1, 2, 3, 4, 6])), "Nothing", "a gap is not a straight")
	t.equal(TavernDice.compare(TavernDice.score(_hand([4, 4, 1, 2, 3])), TavernDice.score(_hand([3, 2, 4, 1, 4]))), 0, "the same dice draw")
	t.equal(TavernDice.compare(TavernDice.score(_hand([4, 4, 1, 2, 6])), TavernDice.score(_hand([4, 4, 1, 2, 5]))), 1, "equal pairs go to the higher dice left")


func test_keeps_and_turns_make_sense(t: TestContext) -> void:
	t.equal(TavernDice.good_keeps(_hand([5, 5, 2, 2, 6])).size(), 4, "both pairs of two pairs are kept")
	t.equal(TavernDice.good_keeps(_hand([2, 3, 4, 5, 1])).size(), 5, "a straight is kept whole")
	t.equal(TavernDice.good_keeps(_hand([2, 3, 4, 5, 5])).size(), 2, "a pair is kept over a broken run")
	t.equal(TavernDice.good_keeps(_hand([1, 3, 4, 5, 6])).size(), 4, "four in a row chases a straight")
	var random := RandomNumberGenerator.new()
	random.seed = 7
	var nothing := TavernDice.score(_hand([1, 2, 3, 4, 6]))
	for tier in TavernDice.TIERS.size():
		for i in 30:
			var turn := TavernDice.villager_turn(tier, nothing, random)
			var hand: Array[int] = turn["hand"]
			t.equal(hand.size(), TavernDice.DICE, "a villager's hand has five dice")
			t.check(hand.min() >= 1 and hand.max() <= 6, "a villager's dice show 1 to 6")
			t.check(int(turn["rolls"]) <= int(TavernDice.TIERS[tier]["rerolls"]) + 1, "a villager rolls again no more than they may")


func test_later_villages_play_harder(t: TestContext) -> void:
	t.equal(TavernDice.tier_for(1), 0, "a village near the start plays for fun")
	t.equal(TavernDice.tier_for(1200), TavernDice.TIERS.size() - 1, "the last villages have the old hands")
	var last := 0
	for level in [1, 100, 200, 500, 900, 1200]:
		var tier := TavernDice.tier_for(level)
		t.check(tier >= last, "players do not get easier further out (level %d)" % level)
		last = tier
	# Played sensibly, the near tables are kind and the far ones are not.
	var random := RandomNumberGenerator.new()
	random.seed = 11
	var rates: Array[float] = []
	for tier in TavernDice.TIERS.size():
		var won := 0
		var lost := 0
		for game in 3000:
			var mine := TavernDice.roll(TavernDice.DICE, random)
			mine = TavernDice.reroll(mine, TavernDice.good_keeps(mine), random)
			var turn := TavernDice.villager_turn(tier, TavernDice.score(mine), random)
			var outcome := TavernDice.compare(TavernDice.score(mine), TavernDice.score(turn["hand"]))
			won += int(outcome > 0)
			lost += int(outcome < 0)
		rates.append(float(won - lost) / 3000.0)
	t.check(rates[0] > 0.0, "an easygoing table can be beaten more often than not (%.2f)" % rates[0])
	for i in rates.size() - 1:
		t.check(rates[i + 1] < rates[i], "each kind of player is harder than the last (%.2f then %.2f)" % [rates[i], rates[i + 1]])


func test_stakes_stay_small_and_prizes_are_real(t: TestContext) -> void:
	for level: int in [1, 50, 300, 700, 1200]:
		var stakes := TavernDice.stakes(level)
		t.equal(stakes.size(), 3, "three stakes at level %d" % level)
		t.check(stakes[0] >= 5 and stakes[0] < stakes[1] and stakes[1] < stakes[2], "stakes rise at level %d" % level)
		var errand_pay := 8 * level + 20
		t.check(stakes[2] * TavernDice.GAMES_A_DAY < errand_pay * 2, "a day at the highest stake is small beside errands at level %d" % level)
		if level >= 50:
			t.check(stakes[2] * TavernDice.GAMES_A_DAY < errand_pay, "a day at the top stake is less than one errand at level %d" % level)
	for tier: Dictionary in TavernDice.TIERS:
		for prize: Array in tier["prizes"]:
			t.check(ItemDB.ITEMS.has(prize[0]), "%s tables give an unknown prize %s" % [tier["name"], prize[0]])
			t.check(int(prize[1]) >= 1, "%s's prize %s comes in a real count" % [tier["name"], prize[0]])
	t.check(not Handbook.page("tavern_dice").is_empty(), "the Handbook explains Hearth Dice")


func test_a_game_at_the_table(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var menus: Node = main.get_node("Menus")
	var table := menus.call("get_menu", "dice") as DiceMenu
	t.check(table != null, "the dice table is a screen")
	if table == null:
		return
	var npc := Npc.create("villager", player.global_position + Vector2(30, 0))
	var person := VillagerLife.make(Vector2i(5, 5), 4, 1, "human", "baker")
	npc.villager_name = person["name"]
	npc.job = person["job"]
	npc.look = person["look"]
	npc.villager_key = person["key"]
	main.add_child(npc)
	var child := Npc.create("villager", player.global_position + Vector2(-30, 0))
	child.villager_name = "Pip"
	child.job = "child"
	child.villager_key = "test:child"
	t.check(DiceMenu.plays_now(child, player) != "", "children do not play dice")
	child.free()
	await t.frames(2)
	player.inventory.add_gold(1000)
	table.npc = npc
	table.games.erase(npc.villager_key)
	menus.call("open", "dice")
	var before := player.inventory.gold
	var stake: int = TavernDice.stakes(table._world_level())[0]
	table._start(stake)
	t.equal(player.inventory.gold, before - stake, "the stake goes into the pot")
	t.equal(table.games_left(npc), TavernDice.GAMES_A_DAY - 1, "a game is counted")
	table._finish()
	var change := player.inventory.gold - before
	t.check(change == stake or change == 0 or change == -stake, "the pot pays out whole (%d)" % change)
	for i in TavernDice.GAMES_A_DAY:
		table._start(stake)
		table._finish()
	t.equal(table.games_left(npc), 0, "a villager plays only so many games a day")
	var spent := player.inventory.gold
	table._start(stake)
	t.equal(player.inventory.gold, spent, "no more games once they have had enough")
	var saved := table.save_data()
	table.load_data(saved)
	t.equal(table.games_left(npc), 0, "the day's games are kept in the save")
	menus.call("close")
	npc.queue_free()
