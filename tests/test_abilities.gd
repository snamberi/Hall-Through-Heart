extends RefCounted
## Abilities, spells and their icons.

## The first twelve shapes and the forty newer ones (AbilityPatterns).
var SHAPES: Array[String] = AbilityPatterns.all_shapes()


func test_abilities_are_complete(t: TestContext) -> void:
	for id: String in AbilityDB.ABILITIES:
		var ability: Dictionary = AbilityDB.ABILITIES[id]
		t.check(ability.get("name", "") != "", "%s has no name" % id)
		t.check(ability.get("text", "") != "", "%s has no description" % id)
		t.check(ability.has("cooldown"), "%s has no cooldown" % id)
		t.check(ability.get("shape", "") in SHAPES, "%s has unknown shape %s" % [id, ability.get("shape", "")])
		t.check(ability.has("weapon") or ability.has("class") or ability.has("school") or ability.has("style") or ability.get("universal", false),
			"%s belongs to no weapon, style, class, school or the universal set" % id)


func test_every_ability_has_its_own_icon(t: TestContext) -> void:
	var sheet := AbilityDB.ICON_SHEET
	var seen := {}
	for id: String in AbilityDB.ABILITIES:
		var icon := AbilityDB.icon(id) as AtlasTexture
		t.check(icon != null, "%s has no icon" % id)
		# Weapon, style and universal moves borrow a drawn ability's picture.
		if icon == null or not AbilityDB.BASE_ABILITIES.has(id):
			continue
		var region := icon.region
		t.check(region.end.x <= sheet.get_width() and region.end.y <= sheet.get_height(), "%s icon lies outside the sheet" % id)
		t.check(not seen.has(region), "%s shares an icon with %s" % [id, seen.get(region, "")])
		seen[region] = id
		var image := sheet.get_image().get_region(Rect2i(region))
		t.check(not image.is_invisible(), "%s icon is blank" % id)


func test_magic_schools_have_four_spells(t: TestContext) -> void:
	for school: String in MagicDB.SCHOOLS:
		var spells: Array = MagicDB.spells(school)
		t.equal(spells.size(), 4, "spells in %s" % school)
		for spell: String in spells:
			t.check(AbilityDB.ABILITIES.has(spell), "%s lists unknown spell %s" % [school, spell])
			t.equal(MagicDB.school_of(spell), school, "school of %s" % spell)


func test_every_effect_has_an_icon(t: TestContext) -> void:
	t.equal(Buffs.EFFECT_SHEET.get_width(), Buffs.EFFECT_ICONS.size() * 24, "effect sheet width")
	for id: String in ["torchlight", "heart", "bloodthirst", "blessing", "henge", "perfect_dodge", "chill", "burn", "poison", "bleed"]:
		t.check(Buffs.icon_for(id) != null, "%s has no icon" % id)
	for id: String in AbilityDB.ABILITIES:
		t.equal(Buffs.icon_for(id), AbilityDB.icon(id), "%s buff icon" % id)
	t.check(Buffs.icon_for("something_new", "", {"armor": {"flat": -5.0}}) == Buffs.icon_for("debuff"), "a buff that only hurts shows the down arrow")


func test_every_weapon_and_style_has_four_moves(t: TestContext) -> void:
	for id: String in ItemDB.ITEMS:
		if ItemDB.ITEMS[id].get("slot", "") == "main_hand":
			t.equal(AbilityDB.moves_for(id).size(), 4, "moves of %s" % id)
	for style: String in CombatStyles.STYLES:
		t.equal(AbilityDB.style_moves(style).size(), 4, "moves of the %s style" % style)
		for key: String in CombatStyles.STYLES[style].get("cost", {}):
			t.check(key == "gold" or ItemDB.ITEMS.has(key), "%s costs unknown %s" % [style, key])
	var universal := AbilityDB.ABILITIES.keys().filter(func(id: String) -> bool: return AbilityDB.ABILITIES[id].get("universal", false))
	t.check(universal.size() >= 6, "only %d universal abilities" % universal.size())


func test_every_ability_works_at_every_tier(t: TestContext) -> void:
	for id: String in AbilityDB.ABILITIES:
		var base: Dictionary = AbilityDB.ABILITIES[id].duplicate(true)
		for tier in range(1, AbilityTiers.MAX_TIER + 1):
			var shaped := AbilityDB.shaped(id, tier, AbilityMastery.MAX_LEVEL)
			t.equal(shaped["shape"], base["shape"], "%s keeps its shape at tier %d" % [id, tier])
			t.equal(shaped["cooldown"], base["cooldown"], "%s's tier %d changed its cooldown" % [id, tier])
			if shaped.has("mods") and (shaped["mods"] as Dictionary).has("damage_taken"):
				t.check(float(shaped["mods"]["damage_taken"].get("percent", 0.0)) >= AbilityTiers.MOST_GUARD, "%s makes you untouchable" % id)
			if tier >= 2:
				t.check(AbilityTiers.text(base, tier) != "", "%s's tier %d says nothing" % [id, tier])
		t.equal(AbilityDB.ABILITIES[id], base, "shaping %s changed the original" % id)


func test_tiers_come_with_progress(t: TestContext) -> void:
	t.equal(AbilityTiers.tier_for(0, 10, 600), 0, "locked below its unlock")
	t.equal(AbilityTiers.tier_for(10, 10, 600), 1, "tier I as it opens")
	t.equal(AbilityTiers.tier_for(600, 10, 600), 4, "tier IV at the top")
	for tier in range(1, 5):
		t.equal(AbilityTiers.tier_for(AbilityTiers.level_for(tier, 25, 600), 25, 600), tier, "tier %d starts where level_for says" % tier)
	t.equal(HeroClasses.class_tier(1), 1, "class tier I at class level 1")
	t.equal(HeroClasses.class_tier(HeroClasses.MAX_CLASS_LEVEL), 4, "class tier IV at the top class level")


func test_mastery_numbers_follow_the_design(t: TestContext) -> void:
	t.equal(AbilityMastery.xp_to_next(1), 25, "20 + level x 5")
	t.equal(AbilityMastery.xp_to_next(50), 270, "20 + level x 5 at 50")
	t.equal(AbilityMastery.rank_name(1), "Novice", "level 1")
	t.equal(AbilityMastery.rank_name(10), "Apprentice", "level 10")
	t.equal(AbilityMastery.rank_name(49), "Adept", "level 49")
	t.equal(AbilityMastery.rank_name(75), "Master", "level 75")
	t.equal(AbilityMastery.rank_name(100), "Perfected", "level 100")
	t.check(absf(AbilityMastery.power(100) - 0.3) < 0.001, "+30% at 100")
	t.check(absf(AbilityMastery.cooldown_cut(100) - 0.15) < 0.001, "-15% cooldown at 100")
	t.check(absf(AbilityMastery.cost_cut(100) - 0.2) < 0.001, "-20% cost at 100")
	t.equal(AbilityMastery.power(1), 0.0, "nothing at level 1")
	t.equal(AbilityMastery.cast_xp(4.0, 0, 0, 0, 0, false), 0.0, "a cast that hit nothing gives nothing")
	t.equal(AbilityMastery.cast_xp(4.0, 3, 0, 0, 0, false), 5.0, "a cast that hit gives 5 however many it hit")
	t.equal(AbilityMastery.cast_xp(4.0, 1, 1, 0, 0, false), 8.0, "a kill adds 3")
	t.equal(AbilityMastery.cast_xp(4.0, 1, 0, Enemy.Rank.BOSS, 0, false), 15.0, "bosses count three times")
	t.equal(AbilityMastery.cast_xp(4.0, 1, 0, Enemy.Rank.ELITE, 0, false), 7.5, "elites count one and a half times")
	t.check(AbilityMastery.cast_xp(24.0, 1, 0, 0, 0, false) > AbilityMastery.cast_xp(4.0, 1, 0, 0, 0, false), "longer cooldowns give more")
	t.check(AbilityMastery.cast_xp(4.0, 1, 0, 0, 30, false) < 5.0, "far weaker foes give less")
	t.equal(AbilityMastery.cast_xp(30.0, 0, 0, 0, 0, true), 25.0, "a buff used in a fight counts")


func test_mastery_levels_and_is_kept(t: TestContext) -> void:
	var main: Node = await t.game()
	var player: Player = main.get_node("Player")
	var abilities := player.abilities
	var id := "u_flash_step"
	var cooldown := abilities.cooldown_of(id)
	var cost := abilities.stamina_cost(id)
	abilities.mastery.erase(id)
	abilities.gain_mastery(id, 25.0)
	t.equal(abilities.mastery_level(id), 2, "25 xp takes level 1 to 2")
	abilities.gain_mastery(id, 1000000.0)
	t.equal(abilities.mastery_level(id), AbilityMastery.MAX_LEVEL, "mastery stops at 100")
	t.check(abilities.cooldown_of(id) < cooldown, "mastery did not shorten the cooldown")
	t.check(abilities.stamina_cost(id) < cost, "mastery did not lower the cost")
	t.check(float(abilities.shaped(id)["damage"]) > float(AbilityDB.ABILITIES[id]["damage"]), "mastery did not raise damage")
	var saved := abilities.save_data()
	abilities.mastery.clear()
	abilities.load_data(saved)
	t.equal(abilities.mastery_level(id), AbilityMastery.MAX_LEVEL, "mastery survives a save")
	abilities.mastery.erase(id)


func test_every_ability_has_a_range_preview(t: TestContext) -> void:
	var kinds := ["range", "disc", "cone", "lane", "path", "self"]
	for id: String in AbilityDB.ABILITIES:
		for tier in range(1, AbilityTiers.MAX_TIER + 1):
			var shapes := AbilityPreview.shapes_for(AbilityDB.shaped(id, tier), 60.0, Vector2.RIGHT, Vector2(120, 40))
			t.check(not shapes.is_empty(), "%s tier %d shows nothing" % [id, tier])
			for shape: Dictionary in shapes:
				t.check(shape.get("kind", "") in kinds, "%s tier %d shows an unknown shape" % [id, tier])
				for size: String in ["radius", "reach", "length", "half"]:
					if shape.has(size):
						t.check(float(shape[size]) > 0.0, "%s tier %d shows a %s of %s" % [id, tier, size, shape[size]])


func test_range_preview_matches_the_strike(t: TestContext) -> void:
	# A slam lands its blast `distance` ahead, as AbilityUser._slam strikes.
	var slam := {"shape": "slam", "distance": 80.0, "radius": 50.0}
	var shapes := AbilityPreview.shapes_for(slam, 60.0, Vector2.DOWN, Vector2.ZERO)
	var blast: Dictionary = shapes.filter(func(s: Dictionary) -> bool: return s["kind"] == "disc")[0]
	t.equal(blast["at"], Vector2(0, 80), "slam blast centre")
	t.equal(float(blast["radius"]), 50.0, "slam blast radius")
	# A swing reaches the weapon's range times the move's reach.
	var arc := {"shape": "arc", "reach": 1.5, "arc": 120.0}
	var cone: Dictionary = AbilityPreview.shapes_for(arc, 60.0, Vector2.RIGHT, Vector2.ZERO).filter(func(s: Dictionary) -> bool: return s["kind"] == "cone")[0]
	t.equal(float(cone["reach"]), 90.0, "swing reach")
	# A blink lands no further than its distance.
	var blink := {"shape": "blink", "distance": 200.0, "radius": 30.0, "damage": 0.5}
	var landing: Dictionary = AbilityPreview.shapes_for(blink, 60.0, Vector2.RIGHT, Vector2(900, 0)).filter(func(s: Dictionary) -> bool: return s["kind"] == "disc")[0]
	t.check((landing["at"] as Vector2).is_equal_approx(Vector2(200, 0)), "a blink lands at most its distance away, not at %s" % landing["at"])


func test_ctrl_previews_abilities(t: TestContext) -> void:
	t.equal(GameSettings.EXTRA_ACTIONS.get("ability_preview", KEY_NONE), KEY_CTRL, "preview key")
	t.check(InputMap.has_action("ability_preview"), "the preview action exists")
	t.check(GameSettings.REBINDABLE.any(func(entry: Array) -> bool: return entry[0] == "ability_preview"), "the preview key can be rebound")


func test_tab_follows_the_chosen_set_order(t: TestContext) -> void:
	var main := await t.game()
	var player: Player = main.get_node("Player")
	var abilities: AbilityUser = player.abilities
	var saved_order := GameSettings.ability_set_order
	var saved_hidden := GameSettings.ability_sets_hidden
	var saved_skip := GameSettings.ability_skip_empty
	player.class_id = "necromancer"
	GameSettings.ability_skip_empty = false
	GameSettings.ability_sets_hidden = ""
	GameSettings.ability_set_order = "class,weapon,universal"
	abilities.active_set = 0
	abilities.switch_set()
	t.equal(abilities.active_set, 1, "after Weapon comes Universal")
	abilities.switch_set()
	t.equal(abilities.active_set, 2, "then round to Class, first in the order")
	abilities.switch_set()
	t.equal(abilities.active_set, 0, "then Weapon again")
	abilities.switch_set_back()
	t.equal(abilities.active_set, 2, "the switch-back key goes the other way")
	GameSettings.ability_sets_hidden = "universal"
	abilities.active_set = 0
	abilities.switch_set()
	t.equal(abilities.active_set, 2, "a set taken out of the cycle is passed by")
	GameSettings.ability_set_order = "nonsense"
	t.equal(GameSettings.ability_set_order_list().size(), 3, "a broken order still lists all three sets")
	GameSettings.ability_set_order = saved_order
	GameSettings.ability_sets_hidden = saved_hidden
	GameSettings.ability_skip_empty = saved_skip
