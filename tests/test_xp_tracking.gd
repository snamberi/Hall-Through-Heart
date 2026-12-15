extends RefCounted
## Experience gained, paid into a level and really lost are kept apart:
## levelling up empties the bar but never counts as losing experience.


func test_levelling_up_is_not_a_loss(t: TestContext) -> void:
	var old_mode := Difficulty.current
	Difficulty.current = "normal"
	var leveling := Leveling.new()
	var spent: Array = []
	var lost: Array = []
	leveling.xp_spent.connect(func(amount: int, new_level: int) -> void: spent.append([amount, new_level]))
	leveling.xp_lost.connect(func(amount: int, reason: String) -> void: lost.append([amount, reason]))
	var global_lost: Array = []
	var on_lost := func(amount: int, reason: String) -> void: global_lost.append([amount, reason])
	Events.xp_lost.connect(on_lost)
	var first: int = Leveling.xp_required(1)
	var second: int = Leveling.xp_required(2)
	leveling.add_xp(first + second + 5)
	t.equal(leveling.level, 3, "enough for two levels makes two levels")
	t.equal(leveling.xp, 5, "and the rest stays on the bar")
	t.equal(spent, [[first, 2], [second, 3]], "each level reports what it cost")
	t.check(lost.is_empty() and global_lost.is_empty(), "levelling up loses nothing")
	t.equal(leveling.total_gained, first + second + 5, "gained counts everything earned")
	t.equal(leveling.total_spent, first + second, "spent counts what the levels cost")
	t.equal(leveling.total_lost, 0, "and lost stays at nothing")
	leveling.xp = 100
	var taken := leveling.apply_death_penalty()
	t.equal(taken, 25, "dying on Normal takes a quarter of the bar")
	t.equal(leveling.xp, 75, "and leaves the rest")
	t.equal(lost, [[25, "death"]], "the death penalty is reported as a loss")
	t.equal(global_lost, [[25, "death"]], "for the whole game too")
	t.equal(leveling.total_lost, 25, "and counted as lost")
	Difficulty.current = "peaceful"
	lost.clear()
	t.equal(leveling.apply_death_penalty(), 0, "dying on Peaceful takes nothing")
	t.check(lost.is_empty(), "so no loss is reported")
	var data := leveling.save_data()
	var copy := Leveling.new()
	copy.load_data(data)
	t.check(copy.total_gained == leveling.total_gained and copy.total_spent == leveling.total_spent and copy.total_lost == leveling.total_lost, "the totals are saved")
	copy.load_data({"level": 4, "xp": 10})
	t.equal(copy.total_lost, 0, "an old save starts its totals at nothing")
	Events.xp_lost.disconnect(on_lost)
	leveling.free()
	copy.free()
	Difficulty.current = old_mode
