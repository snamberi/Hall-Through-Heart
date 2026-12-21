extends RefCounted
## The forty newer ability shapes (AbilityPatterns, PatternRunner) and what
## every ability shares: branches, runes, pairs, Unbound forms and charges.


func test_there_are_forty_new_shapes_each_complete(t: TestContext) -> void:
	t.equal(AbilityPatterns.SHAPES.size(), 40, "newer shapes")
	for shape: String in AbilityPatterns.SHAPES:
		var info: Dictionary = AbilityPatterns.SHAPES[shape]
		t.check(AbilityPatterns.GROUPS.has(info["group"]), "%s is in no group" % shape)
		t.equal((info["tiers"] as Array).size(), 3, "%s tier lines" % shape)
		t.check(AbilityPatterns.DEFAULTS.has(shape), "%s has no defaults" % shape)
		t.check(not shape in AbilityPatterns.CLASSIC, "%s is also an old shape" % shape)


func test_every_new_shape_is_used_by_some_ability(t: TestContext) -> void:
	var used := {}
	for id: String in AbilityDB.ABILITIES:
		used[str(AbilityDB.ABILITIES[id]["shape"])] = true
	for shape: String in AbilityPatterns.SHAPES:
		t.check(used.has(shape), "no ability plays as %s" % shape)


func test_moves_are_no_longer_mostly_the_same_shapes(t: TestContext) -> void:
	var old := 0
	var total := 0
	for id: String in AbilityDB.ABILITIES:
		total += 1
		if str(AbilityDB.ABILITIES[id]["shape"]) in ["arc", "spin", "slam", "shot", "buff"]:
			old += 1
	t.check(old < total * 0.6, "%d of %d abilities are still swings, spins, slams, shots or boons" % [old, total])
	for weapon_id: String in WeaponMoves.MOVES:
		var shapes := {}
		for id: String in AbilityDB.moves_for(weapon_id):
			shapes[AbilityDB.ABILITIES[id]["shape"]] = true
		t.check(shapes.size() >= 3, "%s has only %d kinds of move" % [weapon_id, shapes.size()])


func test_new_shapes_keep_their_numbers_at_every_tier(t: TestContext) -> void:
	for id: String in AbilityDB.ABILITIES:
		var base: Dictionary = AbilityDB.ABILITIES[id]
		var shape := str(base["shape"])
		if not AbilityPatterns.is_pattern(shape):
			continue
		for key: String in AbilityPatterns.DEFAULTS[shape]:
			t.check(base.has(key), "%s lacks %s" % [id, key])
		for tier in range(1, AbilityTiers.MAX_TIER + 1):
			var shaped := AbilityDB.shaped(id, tier, AbilityMastery.MAX_LEVEL)
			var shapes := AbilityPreview.shapes_for(shaped, 60.0, Vector2.RIGHT, Vector2(120, 40))
			t.check(not shapes.is_empty(), "%s tier %d previews nothing" % [id, tier])


func test_branches_runes_and_unbound_change_an_ability(t: TestContext) -> void:
	var id := "wm_sword_3"
	t.equal(AbilityDB.ABILITIES[id]["shape"], "reaper", "the sword's fourth move")
	var plain := AbilityDB.shaped(id, 3)
	var ruin := AbilityPatterns.finish(AbilityDB.shaped(id, 3), "ruin", "", false)
	t.check(float(ruin["damage"]) > float(plain["damage"]), "Ruin hits harder")
	t.check(ruin.has("status"), "Ruin sets alight")
	var command := AbilityPatterns.finish(AbilityDB.shaped(id, 3), "command", "", false)
	t.check(float(command.get("stun", 0.0)) > 0.0, "Command stuns")
	var early := AbilityPatterns.finish(AbilityDB.shaped(id, 2), "ruin", "", false)
	t.equal(float(early["damage"]), float(AbilityDB.shaped(id, 2)["damage"]), "no branch before tier III")
	var frosted := AbilityPatterns.finish(AbilityDB.shaped(id, 2), "", "frost", false)
	t.equal(frosted["status"]["status"], "chill", "the Rune of Frost chills")
	var bigger := AbilityPatterns.finish(AbilityDB.shaped(id, 1), "", "", true)
	t.check(float(bigger["damage"]) > float(AbilityDB.shaped(id, 1)["damage"]), "Unbound hits harder")
	for kind: String in AbilityPatterns.BRANCHES:
		t.equal((AbilityPatterns.BRANCHES[kind] as Array).size(), 2, "two ways for %s" % kind)


func test_pairs_cover_setups_and_payoffs(t: TestContext) -> void:
	var setups := 0
	var payoffs := 0
	for id: String in AbilityDB.ABILITIES:
		match AbilityPatterns.pair_of(AbilityDB.ABILITIES[id]):
			"setup":
				setups += 1
			"payoff":
				payoffs += 1
	t.check(setups >= 20, "only %d setup moves" % setups)
	t.check(payoffs >= 20, "only %d payoff moves" % payoffs)


func test_charges_recasts_branches_and_runes_in_play(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var abilities := player.abilities
	var id := "u_flash_step"
	t.equal(abilities.charges_of(id), 2, "Flash Step holds two")
	abilities.cooldowns.clear()
	abilities.charges_left.erase(id)
	player.stamina.current = player.stamina.max_value
	t.check(abilities.use(id), "first use")
	await t.frames(30)
	t.equal(abilities.blocked_reason(id), "", "a second use is stored")
	abilities.open_recast("u_blink", 2.0)
	t.equal(abilities.blocked_reason("u_blink") if abilities.rank("u_blink") > 0 else "", "", "a recast is free")
	abilities.close_recast("u_blink")
	abilities.branches["wm_sword_3"] = "ruin"
	abilities.runes["wm_sword_3"] = "ember"
	var saved := abilities.save_data()
	abilities.branches.clear()
	abilities.runes.clear()
	abilities.load_data(saved)
	t.equal(abilities.branches.get("wm_sword_3", ""), "ruin", "branch kept in the save")
	t.equal(abilities.runes.get("wm_sword_3", ""), "ember", "rune kept in the save")
	abilities.branches.erase("wm_sword_3")
	abilities.runes.erase("wm_sword_3")
	var old := abilities.save_data()
	old.erase("branches")
	old.erase("runes")
	abilities.load_data(old)
	t.check(abilities.branches.is_empty() and abilities.runes.is_empty(), "an older save loads with no branches or runes")


func test_two_ailments_react(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var runner := player.abilities.runner
	var foe: Enemy = null
	for node in main.get_tree().get_nodes_in_group("enemies"):
		if node is Enemy and not (node as Enemy).health.is_dead():
			foe = node
			break
	if foe == null:
		return
	foe.apply_status("burn", 3.0, 2.0)
	foe.apply_status("poison", 3.0, 2.0)
	if foe.has_meta("reacted_at"):
		foe.remove_meta("reacted_at")
	runner.react(foe)
	t.check(not foe.has_status("poison"), "burn and poison combust, using up the poison")


func test_every_new_shape_has_its_own_look(t: TestContext) -> void:
	var art := PatternArt.new()
	for shape: String in AbilityPatterns.SHAPES:
		t.check(PatternArt.LOOKS.has(shape), "%s has no palette" % shape)
		t.equal(PatternArt.palette(shape).size(), 5, "%s: four shades and an outline" % shape)
		t.check(art.has_method("_cast_" + shape), "%s has no cast of its own" % shape)
		t.check(PatternRunner.POSES.has(shape), "%s has no pose of its own" % shape)
	for name: String in PatternRunner.REACTIONS.values():
		t.check(art.has_method("_react_" + name.to_lower()), "the %s reaction has no picture" % name)
	for rune: String in AbilityPatterns.RUNES:
		t.check(PatternArt.SPRITES.has("rune_" + rune), "the rune %s has no glyph" % rune)
		t.check(PatternArt.texture("rune_" + rune, rune) != null, "the rune %s has no icon" % rune)
	art.free()


func test_pattern_sprites_keep_to_the_art_rules(t: TestContext) -> void:
	for name: String in PatternArt.SPRITES:
		var rows: Array = PatternArt.SPRITES[name]
		var colours := {}
		for row: String in rows:
			t.equal(row.length(), str(rows[0]).length(), "%s rows are one width" % name)
			for ch in row:
				if ch != ".":
					colours[ch] = true
		t.check(colours.size() <= 8, "%s uses more than 8 colours" % name)
	for kind: String in PatternArt.LOOKS:
		var pal := PatternArt.palette(kind)
		t.check(pal[4] != Color.BLACK, "%s's outline is coloured, not black" % kind)
