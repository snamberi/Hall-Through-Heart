extends RefCounted
## The swords' own twists (SwordTwists, TwistArt): sword moves that once
## played alike each play their own way now, with a look of their own.

const SWORDS := ["sword", "flame_sword", "frost_sword", "dark_sword", "katana", "stormcaller", "ninefold_blade", "greatsword", "executioner", "pulsebrand"]


func _twisted() -> Array[String]:
	var ids: Array[String] = []
	for id: String in AbilityDB.ABILITIES:
		if str(AbilityDB.ABILITIES[id].get("twist", "")) != "":
			ids.append(id)
	ids.sort()
	return ids


func test_every_twist_has_its_own_look(t: TestContext) -> void:
	var art := TwistArt.new()
	var ids := _twisted()
	t.check(ids.size() >= 15, "only %d sword moves have a twist" % ids.size())
	var seen := {}
	for id in ids:
		var twist := str(AbilityDB.ABILITIES[id]["twist"])
		t.check(not seen.has(twist), "the %s twist is on two moves" % twist)
		seen[twist] = true
		t.check(PatternArt.LOOKS.has(twist), "%s has no palette" % twist)
		t.check(TwistArt.has_cast(twist) and art.has_method("_cast_" + twist), "%s has no flourish of its own" % twist)
	for kind: String in ["fire_crescent", "ice_block", "slash", "wisp", "sky_bolt", "iaido_line", "nine_star", "full_moon", "king_blade",
			"petal_storm", "blood_ring", "storm_node", "streak", "guillotine", "fuse", "pyre_pillar"]:
		t.check(art.has_method("_fx_" + kind), "no picture for %s" % kind)
	for name: String in ["petal", "mark_crown", "king_blade", "guillotine"]:
		t.check(PatternArt.SPRITES.has(name), "no %s sprite" % name)
	art.free()


func test_no_two_swords_share_a_move_that_plays_alike(t: TestContext) -> void:
	var seen := {}
	for weapon: String in SWORDS:
		for id: String in AbilityDB.moves_for(weapon):
			var a: Dictionary = AbilityDB.ABILITIES[id]
			var shape := str(a["shape"])
			if shape == "arc" and str(a.get("twist", "")) == "" and weapon != "sword":
				# A plain coloured cut: the sword's own is the only one left.
				t.check(weapon in ["executioner", "pulsebrand"], "%s's %s is still a plain cut" % [weapon, a["name"]])
				continue
			if shape == "arc":
				continue
			if shape in ["slam", "spin", "leap", "dash", "shot", "chain", "flurry"] and str(a.get("twist", "")) == "":
				shape += ":" + str(a.get("icon_from", ""))
			var kind := shape + "/" + str(a.get("twist", ""))
			t.check(not seen.has(kind), "%s plays like %s" % [a["name"], seen.get(kind, "")])
			seen[kind] = a["name"]


func test_every_twist_plays_out_in_the_world(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var lab: DevLab = main.get_node("DevLab")
	var pad := GameSettings.using_pad
	GameSettings.using_pad = true
	var home := player.global_position
	player.health.godmode = true
	var only := OS.get_environment("TWIST_ONLY")
	for id in _twisted():
		if only != "" and not id.contains(only):
			continue
		var a: Dictionary = AbilityDB.ABILITIES[id]
		var twist := str(a["twist"])
		lab._clear_spawned()
		await t.frames(2)
		# Each from the same open spot, whatever the last one did.
		player.global_position = home
		player.facing = Vector2.RIGHT
		player.health.current = player.health.max_health
		var foes := lab.spawn_monsters("husk", 30, 0, 5, true)
		var spots := [Vector2(34, 0), Vector2(56, -22), Vector2(56, 22), Vector2(-40, 0), Vector2(150, 0)]
		for i in foes.size():
			foes[i].global_position = player.global_position + (spots[i] as Vector2)
			if twist == "rime_freeze":
				foes[i].apply_status("chill", 4.0, 0.5)
		if twist == "sentence":
			foes[0].health.current = 1.0
		await t.frames(2)
		for foe in foes:
			# Plain foes, so every blow shows: no shields or tricks.
			foe.modifiers.clear()
			foe.shield = 0.0
			foe.shield_max = 0.0
			foe.revive_shield = 0.0
			foe.faction = ""
		var before := 0.0
		for foe in foes:
			before += foe.health.current
		var casts := 3 if str(a["shape"]) == "three_step" else 1
		for k in casts:
			for wait in 60:
				if player.state == Player.State.MOVE:
					break
				await t.frames(1)
			player.facing = Vector2.RIGHT
			t.check(player.abilities.dev_cast(id), "%s casts (%d)" % [id, k + 1])
			if k == 0:
				var drawn := false
				for frame in 50:
					await main.get_tree().create_timer(0.02).timeout
					for node in main.get_children():
						if node is TwistArt:
							drawn = true
					if drawn:
						break
				t.check(drawn, "%s (%s) draws its twist" % [a["name"], twist])
			await main.get_tree().create_timer(0.35).timeout
		# Long enough for what lingers (fire on the ground, the pyre, a fuse).
		await main.get_tree().create_timer(3.3).timeout
		var after := 0.0
		for foe in foes:
			if is_instance_valid(foe):
				after += maxf(foe.health.current, 0.0)
		t.check(after < before, "%s (%s) harms the foes" % [a["name"], twist])
	GameSettings.using_pad = pad
	player.health.godmode = false
	lab._clear_spawned()
