extends RefCounted
## Fishing: the rod is flicked once and the line does the rest. A bite has
## to be pulled in time, and the reel is a game of keeping the tension in
## the green while the fish runs.


func _cast(catch: String, seed_value: int) -> Fishing:
	var line := Fishing.new()
	line.start(1.0)
	line._rng.seed = seed_value
	line.catch = catch
	return line


## Runs the cast on to the bite, pulling nothing.
func _to_bite(line: Fishing) -> void:
	var guard := 0
	while line.phase != Fishing.Phase.BITE and guard < 2000:
		line.step(0.05, false, false)
		guard += 1


## Hooks the fish, then reels with `hold` deciding each step whether the
## button is held. Returns [how it ended, seconds of reeling].
func _reel(line: Fishing, hold: Callable) -> Array:
	line.step(0.05, false, true)
	var seconds := 0.0
	while seconds < 60.0:
		var result := line.step(0.05, hold.call(line), false)
		seconds += 0.05
		if result != "":
			return [result, seconds]
	return ["", seconds]


func test_a_bite_must_be_pulled_in_time(t: TestContext) -> void:
	var line := _cast("perch", 3)
	_to_bite(line)
	t.equal(line.phase, Fishing.Phase.BITE, "the float goes under after the wait")
	var result := ""
	for k in 40:
		result = line.step(0.05, false, false)
		if result != "":
			break
	t.equal(result, "got_away", "a bite left alone gets away")
	line.free()


func test_pulling_too_soon_scares_the_fish(t: TestContext) -> void:
	var line := _cast("perch", 4)
	for k in 12:
		line.step(0.05, false, false)
	t.equal(line.phase, Fishing.Phase.WAIT, "the float is out and waiting")
	var before := line._time_left
	line.step(0.05, false, true)
	t.equal(line.phase, Fishing.Phase.WAIT, "an early pull hooks nothing")
	t.check(line._time_left > before + Fishing.TOO_SOON - 0.01, "and the wait grows")
	line.free()


func test_holding_the_reel_snaps_the_line(t: TestContext) -> void:
	var line := _cast("trout", 5)
	_to_bite(line)
	var outcome := _reel(line, func(_l: Fishing) -> bool: return true)
	t.equal(outcome[0], "snapped", "reeling flat out snaps the line")
	t.check(not line.clean, "and it was no clean catch")
	line.free()


func test_a_slack_line_loses_the_fish(t: TestContext) -> void:
	var line := _cast("perch", 6)
	_to_bite(line)
	var outcome := _reel(line, func(_l: Fishing) -> bool: return false)
	t.equal(outcome[0], "slipped", "never reeling, it slips the hook")
	line.free()


func test_steady_reeling_lands_it_and_finer_fish_fight_longer(t: TestContext) -> void:
	var steady := func(l: Fishing) -> bool: return l.tension < 0.5
	var small := _cast("minnow", 7)
	_to_bite(small)
	var easy := _reel(small, steady)
	t.equal(easy[0], "caught", "keeping the line in the green lands a minnow")
	t.check(small.clean, "without going into the red: a clean catch")
	var big := _cast("golden_carp", 7)
	_to_bite(big)
	var hard := _reel(big, steady)
	t.equal(hard[0], "caught", "and a golden carp too, with patience")
	t.check(float(hard[1]) > float(easy[1]) * 1.5, "which fights a good deal longer")
	t.check(Fishing.difficulty_of("golden_carp") > Fishing.difficulty_of("minnow"), "finer fish are harder")
	small.free()
	big.free()


func test_fish_bite_best_about_dawn_and_dusk(t: TestContext) -> void:
	t.check(ResourceNode.golden_hour(6.0 / 24.0), "six in the morning is a good hour")
	t.check(ResourceNode.golden_hour(19.0 / 24.0), "so is seven in the evening")
	t.check(not ResourceNode.golden_hour(12.0 / 24.0), "noon is not")
	t.equal(GatherDB.fish_level("trout"), 10, "a trout needs fishing 10")
	t.equal(ResourceNode.FISH_IN_SPOT, 3, "a spot holds a few fish before it is fished out")
