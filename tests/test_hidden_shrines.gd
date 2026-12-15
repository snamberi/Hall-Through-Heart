extends RefCounted
## Hidden shrines: every design is solvable with the pieces' own rules,
## nothing is solved before the work is done, and the designs stand by
## level band.

## Each design's moves, step by step: ["push", block cell, direction] or
## ["turn", mirror cell]. The last entry is where the player stands at the
## end (one plate may be held by the player).
const SOLUTIONS := {
	"mossy_steps": [["push", Vector2i(4, 5), Vector2i.LEFT], ["push", Vector2i(8, 5), Vector2i.RIGHT], ["push", Vector2i(9, 5), Vector2i.DOWN],
		["push", Vector2i(9, 6), Vector2i.DOWN], ["push", Vector2i(3, 5), Vector2i.DOWN], ["push", Vector2i(3, 6), Vector2i.DOWN], Vector2i(6, 7)],
	"sun_lens": [["push", Vector2i(7, 5), Vector2i.UP], ["turn", Vector2i(12, 5)], ["turn", Vector2i(12, 8)], null],
	"weighted_light": [["push", Vector2i(2, 6), Vector2i.RIGHT], ["push", Vector2i(3, 6), Vector2i.RIGHT], ["push", Vector2i(4, 6), Vector2i.RIGHT],
		["push", Vector2i(5, 6), Vector2i.DOWN], ["push", Vector2i(5, 7), Vector2i.DOWN], ["push", Vector2i(5, 8), Vector2i.RIGHT],
		["turn", Vector2i(2, 9)], ["turn", Vector2i(13, 9)], Vector2i(10, 6)],
	"two_suns": [["push", Vector2i(6, 6), Vector2i.LEFT], ["push", Vector2i(14, 7), Vector2i.RIGHT], ["push", Vector2i(5, 6), Vector2i.DOWN],
		["push", Vector2i(5, 7), Vector2i.DOWN], ["push", Vector2i(5, 8), Vector2i.DOWN], ["push", Vector2i(5, 9), Vector2i.DOWN],
		["turn", Vector2i(6, 4)], ["turn", Vector2i(6, 8)], Vector2i(11, 10)],
	"warded_hall": [["push", Vector2i(13, 7), Vector2i.DOWN], ["push", Vector2i(13, 8), Vector2i.DOWN], ["push", Vector2i(3, 6), Vector2i.DOWN],
		["push", Vector2i(3, 7), Vector2i.DOWN], ["push", Vector2i(3, 8), Vector2i.DOWN], ["turn", Vector2i(7, 4)], Vector2i(7, 9)],
	"heart_lattice": [["push", Vector2i(13, 8), Vector2i.RIGHT], ["push", Vector2i(14, 8), Vector2i.RIGHT], ["push", Vector2i(15, 8), Vector2i.RIGHT],
		["push", Vector2i(16, 8), Vector2i.UP], ["push", Vector2i(5, 8), Vector2i.LEFT], ["push", Vector2i(4, 8), Vector2i.LEFT],
		["push", Vector2i(3, 8), Vector2i.LEFT], ["push", Vector2i(2, 8), Vector2i.UP], ["turn", Vector2i(5, 4)], ["turn", Vector2i(5, 11)],
		["turn", Vector2i(13, 4)], Vector2i(5, 9)],
}
const NOWHERE := Vector2i(-99, -99)


func test_every_design_is_solvable(t: TestContext) -> void:
	t.equal(SOLUTIONS.size(), HiddenShrines.SHRINES.size(), "every design has a tested solution")
	for shrine: Dictionary in HiddenShrines.SHRINES:
		var id: String = shrine["id"]
		var puzzle := HiddenShrines.Puzzle.new(shrine["rows"])
		t.check(not puzzle.solved(puzzle.entry), "%s is not solved from the start" % id)
		var moves: Array = SOLUTIONS[id]
		var stand: Variant = moves[moves.size() - 1]
		for index in range(moves.size() - 1):
			var move: Array = moves[index]
			# Nothing opens partway (the player standing at the way in).
			t.check(not puzzle.solved(NOWHERE), "%s is not solved before move %d" % [id, index + 1])
			if move[0] == "push":
				var block: Vector2i = move[1]
				var dir: Vector2i = move[2]
				t.check(puzzle.reach(puzzle.entry).has(block - dir), "%s move %d: the player can reach the far side of the block" % [id, index + 1])
				t.check(puzzle.push(block, dir), "%s move %d: the block at %s moves" % [id, index + 1, block])
			else:
				t.check(puzzle.turn(move[1]), "%s move %d: the mirror at %s turns" % [id, index + 1, move[1]])
		var at: Vector2i = stand if stand != null else puzzle.entry
		if stand != null:
			t.check(puzzle.reach(puzzle.entry).has(at), "%s: the player can walk to the last plate" % id)
		t.check(puzzle.solved(at), "%s is solved by its moves" % id)
		puzzle.reset()
		t.check(not puzzle.solved(at), "%s is unsolved again after the lever" % id)


func test_pieces_follow_their_rules(t: TestContext) -> void:
	var puzzle := HiddenShrines.Puzzle.new(["#######", "#>../.#", "#...C.#", "#.BX..#", "#.@...#", "#######"])
	t.check(not puzzle.can_push(Vector2i(2, 3), Vector2i.RIGHT), "a block will not go into a ward-stone")
	t.check(not puzzle.trace()["lit"].has(Vector2i(4, 2)), "'/' turns the beam up into the roof, away from the crystal")
	t.check(puzzle.turn(Vector2i(4, 1)), "the mirror turns")
	t.check(puzzle.trace()["lit"].has(Vector2i(4, 2)), "turned to '\\' it sends the beam down onto the crystal")
	t.check(puzzle.push(Vector2i(2, 3), Vector2i.LEFT), "a block moves onto open floor")
	t.check(not puzzle.push(Vector2i(1, 3), Vector2i.LEFT), "but not into a wall")
	t.check(puzzle.solved(NOWHERE), "with its one crystal lit and no plates, the little hall is solved")


func test_designs_stand_by_level(t: TestContext) -> void:
	var last := 0
	for index in HiddenShrines.SHRINES.size():
		var level := int(HiddenShrines.SHRINES[index]["level"])
		t.check(level > last, "the designs grow harder outward")
		last = level
		t.equal(HiddenShrines.design_for(level), index, "level %d stands the %s" % [level, HiddenShrines.SHRINES[index]["id"]])
		t.check(not HiddenShrines.LORE_BOOK.shrine_tablet(HiddenShrines.SHRINES[index]["id"]).is_empty(), "each design's vault has a tablet")
	t.equal(HiddenShrines.design_for(1), 0, "below the first band, the first design")
	t.equal(HiddenShrines.design_for(1200), HiddenShrines.SHRINES.size() - 1, "far out, the hardest")
	t.check(Structures.MIN_LEVEL.get("hidden_shrine", 1) >= int(HiddenShrines.SHRINES[0]["level"]), "no shrine stands before its first design")
	var hoard := HiddenShrines.altar_hoard(5, 1000, 1000)
	t.check(str(hoard[0]["id"]).begins_with("relic_"), "the altar holds a relic")
	var early := HiddenShrines.altar_hoard(5, 20, 20)
	t.check(int(early[0].get("rarity", 0)) <= maxi(Unlocks.rarity_cap(20), 1), "never rarer than the player's level allows")
