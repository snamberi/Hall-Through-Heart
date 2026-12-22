class_name AbilityUser
extends Node
## The player's abilities: which are known, the three sets of four on the
## bar (weapon, universal, class; switched with a key), and using them with
## keys 1-4. Holding the preview key (Ctrl) with an ability key shows where
## that ability reaches and what it would strike instead (AbilityPreview).
##
## Weapon abilities are known through mastery and only work with that kind
## of weapon in hand; class abilities are learned in the class tree. With a
## magic weapon in the magic slot in hand, the keys cast the four spells of
## the player's school of magic instead (see MagicDB).
## Cooldowns are tracked per ability, so they keep running while unequipped.

signal changed

signal mastery_up(id: String, level: int)

## ability id -> seconds left
var cooldowns: Dictionary[String, float] = {}
## ability id -> [mastery level, experience into it] (AbilityMastery)
var mastery: Dictionary = {}
## The ability being cast now, and the casts waiting to be counted.
var _casting := ""
var _casts: Dictionary = {}
## Whether the ability being cast is Perfected (its gilded look).
var _gilded := false
## Each ability's own look (see AbilityFX), and the style of the one being used.
const FX := preload("res://scripts/effects/ability_fx.gd")
var _style := "arcane"
## What sits in each universal slot ("" for empty).
var loadout: Array[String] = []
## What sits in each class slot ("" for empty).
var class_loadout: Array[String] = []
## Which set of four the keys use: 0 weapon, 1 universal, 2 class.
var active_set := 0
const COST_WARNING_SECONDS := 0.4
const INTERRUPTED_MANA_REFUND := 0.60
const INTERRUPTED_COOLDOWN := 0.75
const WINDUP_SHAPES := ["arc", "slam", "shot", "chain"]
var _windup_spell := ""
var _windup_mana := 0.0
var _windup_interrupted := false
var _practice_cast := false
var _cost_warning_left := 0.0
var _cost_warning_slot := -1
var _cost_warning_id := ""
var _cost_warning_reason := ""
## The newer shapes (AbilityPatterns) are played out by the runner.
var runner: PatternRunner
## ability id -> seconds left to cast it again for free (a Rewind's return,
## a Three-Step's next step, a Seed's bloom, a Reaper's kill...).
var recast: Dictionary[String, float] = {}
## Whether the cast under way is such a free one.
var recasting := false
## The key that started the cast under way (for hold-to-charge moves).
var held_action := ""
## ability id -> uses stored, for abilities with "charges".
var charges_left: Dictionary[String, int] = {}
## ability id -> the way it took at tier III (AbilityPatterns.BRANCHES).
var branches: Dictionary[String, String] = {}
## ability id -> the rune set in it (AbilityPatterns.RUNES).
var runes: Dictionary[String, String] = {}
## The ability being cast now, as it works (for the blows it lands).
var _current: Dictionary = {}

@onready var _player: Player = get_parent()


func _ready() -> void:
	loadout.resize(AbilityDB.SLOTS)
	loadout.fill("")
	class_loadout.resize(AbilityDB.SLOTS)
	class_loadout.fill("")
	runner = PatternRunner.new()
	runner.name = "Patterns"
	runner.setup(self, _player)
	add_child(runner)
	SaveGame.register("abilities", self)
	Events.mastery_level_up.connect(func(_type: String, _level: int) -> void:
		_fill_empty_slots()
		changed.emit()
	)
	changed.connect(_fill_empty_slots)
	# The Tab order is a setting (GameSettings.ability_set_order).
	GameSettings.changed.connect(_on_settings_changed)
	if _player != null:
		var preview := AbilityPreview.new()
		preview.setup(self)
		_player.add_child.call_deferred(preview)
		# Under the player's sprite, on the ground.
		_player.move_child.call_deferred(preview, 0)


func _physics_process(delta: float) -> void:
	_cost_warning_left = maxf(0.0, _cost_warning_left - delta)
	for id: String in cooldowns.keys():
		cooldowns[id] -= delta
		if cooldowns[id] <= 0.0:
			cooldowns.erase(id)
			# A move with charges gets one back, and rests again if not full.
			if charges_left.has(id):
				charges_left[id] = mini(charges_left[id] + 1, charges_of(id))
				if charges_left[id] < charges_of(id):
					cooldowns[id] = cooldown_of(id)
				changed.emit()
	for id: String in charges_left.keys():
		# Short of uses with nothing resting (cooldowns cleared): rest again.
		if charges_left[id] < charges_of(id) and not cooldowns.has(id):
			cooldowns[id] = cooldown_of(id)
	for id: String in recast.keys():
		recast[id] -= delta
		if recast[id] <= 0.0:
			recast.erase(id)
			changed.emit()


## How many uses an ability can store (1 for most).
func charges_of(id: String) -> int:
	return maxi(int(AbilityDB.ABILITIES.get(id, {}).get("charges", 1)), 1)


## Uses stored now (for the bar).
func charges_ready(id: String) -> int:
	return charges_left.get(id, charges_of(id))


## Lets an ability be cast again, free, for a few seconds.
func open_recast(id: String, seconds: float) -> void:
	if id == "":
		return
	recast[id] = seconds
	changed.emit()


func close_recast(id: String) -> void:
	if recast.erase(id):
		changed.emit()


## Every ability the player can use somewhere: the moves of every weapon
## they carry, of the styles they know and their school of magic, and the
## universal abilities their level (and class) has opened.
func known() -> Array[String]:
	var ids: Array[String] = []
	for id: String in arms():
		if rank(id) > 0:
			ids.append(id)
	ids.append_array(known_universal())
	return ids


## Universal abilities the player has, for the second set.
func known_universal() -> Array[String]:
	var ids: Array[String] = []
	for id: String in AbilityDB.ABILITIES:
		if AbilityDB.is_universal(id) and rank(id) > 0:
			ids.append(id)
	return ids


## Class abilities the player has opened, for the third set, in tree order.
func known_class() -> Array[String]:
	var ids: Array[String] = []
	for entry: Array in HeroClasses.TREES.get(_player.class_id, {}).get("abilities", []):
		if rank(entry[0]) > 0:
			ids.append(entry[0])
	# The second class's first abilities follow your own.
	for id: String in HeroClasses.second_abilities(_player.second_class, _player.leveling.level):
		if rank(id) > 0 and not id in ids:
			ids.append(id)
	return ids


## Whether the class set has anything to offer (a class with a tree).
func has_class_set() -> bool:
	return _player != null and HeroClasses.TREES.has(_player.class_id)


## The moves of what is in hand: the magic school's spells, the combat
## style's moves, or the weapon's own; nothing for a tool.
func arms() -> Array[String]:
	var none: Array[String] = []
	if _player == null or _player.equipment == null:
		return none
	if casting():
		var spells: Array[String] = []
		for id: String in MagicDB.spells(_player.magic_school):
			spells.append(id)
		return spells
	if _player.equipment.active_slot == "combat":
		return AbilityDB.style_moves(_player.styles.equipped if _player.styles else "fist")
	var weapon := _player.equipment.weapon()
	if weapon == null:
		return none
	return AbilityDB.moves_for(weapon.id)


## The four abilities the keys use right now.
func slots() -> Array[String]:
	return _set_ids(active_set)


## The four of the next set, shown small beside the bar.
func other_slots() -> Array[String]:
	return _set_ids(_next_set(active_set))


func _next_set(from: int) -> int:
	return _step_set(from, 1)


## The set `step` places on (1 the next, -1 the one before) in the order
## chosen in the settings, past hidden sets, the Class set without a class,
## and (if asked) empty universal and class sets.
func _step_set(from: int, step: int) -> int:
	var cycle := GameSettings.ability_set_cycle()
	var at := cycle.find(from)
	if at == -1:
		# From a hidden set: forward lands on the first, back on the last.
		at = -1 if step > 0 else cycle.size()
	for offset: int in range(1, cycle.size() + 1):
		var candidate: int = cycle[posmod(at + offset * step, cycle.size())]
		if _set_usable(candidate):
			return candidate
	# Nothing in the cycle can be used now: the weapon set always can.
	return 0


## Whether Tab may land on a set.
func _set_usable(index: int) -> bool:
	if index == 2 and not has_class_set():
		return false
	if index != 0 and GameSettings.ability_skip_empty:
		for id: String in _set_ids(index):
			if id != "":
				return true
		return false
	return true


func _on_settings_changed() -> void:
	# The set in use was taken out of the cycle: move on to the next one.
	if not active_set in GameSettings.ability_set_cycle():
		active_set = _step_set(active_set, 1)
		changed.emit()


func _set_ids(index: int) -> Array[String]:
	if index == 1 or index == 2:
		var chosen: Array[String] = []
		chosen.assign(loadout if index == 1 else class_loadout)
		return chosen
	var ids := arms()
	while ids.size() < AbilityDB.SET_SIZE:
		ids.append("")
	return ids


## Whether the keys cast spells: a school taken up and magic in hand.
func casting() -> bool:
	return _player != null and _player.magic_school != "" and _player.holding_magic()


## Tab: weapon, universal, class, and round again (or the order chosen in
## the settings).
func switch_set() -> void:
	active_set = _next_set(active_set)
	changed.emit()


## The switch-back key: the set before, in the same order.
func switch_set_back() -> void:
	active_set = _step_set(active_set, -1)
	changed.emit()


## Puts a class ability in one of the four class slots.
func assign_class(slot: int, id: String) -> void:
	if slot < 0 or slot >= class_loadout.size() or not AbilityDB.is_class_ability(id):
		return
	var previous := class_loadout.find(id)
	if previous != -1:
		class_loadout[previous] = class_loadout[slot]
	class_loadout[slot] = id
	changed.emit()
	SaveGame.request_save()


func clear_class_slot(slot: int) -> void:
	if slot >= 0 and slot < class_loadout.size():
		class_loadout[slot] = ""
		changed.emit()
		SaveGame.request_save()


## Puts a universal ability in one of the four universal slots.
func assign(slot: int, id: String) -> void:
	if slot < 0 or slot >= loadout.size():
		return
	var previous := loadout.find(id)
	if previous != -1:
		loadout[previous] = loadout[slot]
	loadout[slot] = id
	changed.emit()
	SaveGame.request_save()


func clear_slot(slot: int) -> void:
	if slot >= 0 and slot < loadout.size():
		loadout[slot] = ""
		changed.emit()
		SaveGame.request_save()


## An ability's tier (I-IV, see AbilityTiers), 0 while it is not open.
func rank(id: String) -> int:
	return tier(id)


func tier(id: String) -> int:
	if not AbilityDB.ABILITIES.has(id):
		return 0
	var ability: Dictionary = AbilityDB.ABILITIES[id]
	if ability.has("school"):
		if ability["school"] != _player.magic_school:
			return 0
		return AbilityDB.rank(id, _player.leveling.level, Leveling.MAX_LEVEL)
	if ability.has("class"):
		if _player.second_class != "" and ability["class"] == _player.second_class and id in HeroClasses.second_abilities(_player.second_class, _player.leveling.level):
			# Lent by the second class, at your class tier.
			return HeroClasses.class_tier(_player.class_level)
		var opens := HeroClasses.ability_level(_player.class_id, id)
		if ability["class"] != _player.class_id or opens <= 0 or _player.class_level < opens:
			return 0
		return HeroClasses.class_tier(_player.class_level)
	if ability.get("universal", false):
		return AbilityDB.rank(id, _player.leveling.level, Leveling.MAX_LEVEL)
	if ability.has("style"):
		if _player.styles == null or not ability["style"] in _player.styles.learned:
			return 0
		return AbilityDB.rank(id, _player.mastery.level_of("unarmed"))
	return AbilityDB.rank(id, _player.mastery.level_of(ability.get("weapon_item", ability["weapon"])))


func stamina_cost(id: String) -> float:
	return AbilityDB.ABILITIES[id].get("stamina", 0.0) * _player.stats.get_stat("stamina_cost_multiplier") * _player.stats.get_stat("ability_stamina_cost") \
		* (1.0 - AbilityMastery.cost_cut(mastery_level(id))) * _branch_price(id)


## The Swift way (tier III) halves a move's cost.
func _branch_price(id: String) -> float:
	return 0.5 if branches.get(id, "") == "swift" and tier(id) >= 3 else 1.0


## How long an ability rests after use, after its mastery and cooldown
## bonuses (Ego).
func cooldown_of(id: String) -> float:
	return float(AbilityDB.ABILITIES[id]["cooldown"]) * _player.stats.get_stat("cooldown_multiplier") * (1.0 - AbilityMastery.cooldown_cut(mastery_level(id)))


func mana_cost(id: String) -> float:
	return AbilityDB.ABILITIES[id].get("mana", 0.0) * (1.0 - AbilityMastery.cost_cut(mastery_level(id))) * _branch_price(id)


## The ability as it works for you now: its tier's mechanics, its
## mastery's power, the way it took at tier III, its rune, and its bigger
## form while the Ego bar is full.
func shaped(id: String) -> Dictionary:
	return AbilityPatterns.finish(AbilityDB.shaped(id, tier(id), mastery_level(id)), branches.get(id, ""), runes.get(id, ""), _unbound())


func _unbound() -> bool:
	return _player != null and _player.ego != null and _player.ego.unbound_left > 0.0


## Picks the way an ability takes at tier III (one of its two branches).
func choose_branch(id: String, branch: String) -> bool:
	if not AbilityDB.ABILITIES.has(id) or tier(id) < 3:
		return false
	for option: Dictionary in AbilityPatterns.branch_options(AbilityDB.ABILITIES[id]):
		if option["id"] == branch:
			branches[id] = branch
			changed.emit()
			return true
	return false


## Runes the player may set: those their level has opened.
func open_runes() -> Array[String]:
	return AbilityPatterns.runes_open(_player.leveling.level if _player else 1)


## Sets a rune in an ability ("" takes it out). From tier II.
func set_rune(id: String, rune: String) -> bool:
	if not AbilityDB.ABILITIES.has(id) or tier(id) < 2:
		return false
	if rune == "":
		runes.erase(id)
	elif rune in open_runes():
		runes[id] = rune
	else:
		return false
	changed.emit()
	return true


# --------------------------------------------------------------- mastery

func mastery_level(id: String) -> int:
	return int(mastery.get(id, [1, 0.0])[0])


func mastery_xp(id: String) -> float:
	return float(mastery.get(id, [1, 0.0])[1])


## Adds mastery experience to an ability, levelling it as far as it goes.
func gain_mastery(id: String, amount: float) -> void:
	if amount <= 0.0 or not AbilityDB.ABILITIES.has(id):
		return
	var level := mastery_level(id)
	if level >= AbilityMastery.MAX_LEVEL:
		return
	var xp := mastery_xp(id) + amount
	var before := AbilityMastery.rank_name(level)
	while level < AbilityMastery.MAX_LEVEL and xp >= AbilityMastery.xp_to_next(level):
		xp -= AbilityMastery.xp_to_next(level)
		level += 1
	if level >= AbilityMastery.MAX_LEVEL:
		xp = 0.0
	var risen: bool = level > mastery_level(id)
	mastery[id] = [level, xp]
	if risen:
		mastery_up.emit(id, level)
		var name := str(AbilityDB.ABILITIES[id]["name"])
		var now := AbilityMastery.rank_name(level)
		if now != before:
			Events.announcement.emit("%s: %s" % [name.to_upper(), now.to_upper()], "Mastery %d. %s" % [level, mastery_text(id)])
		elif is_instance_valid(_player) and _player.is_inside_tree():
			DamageNumber.spawn_text(_player.get_parent(), _player.global_position + Vector2(0, -70), "%s mastery %d" % [name, level], UITheme.GOLD, 13)


## How the next tier of an ability is reached, or "" at Tier IV.
func next_tier_words(id: String) -> String:
	var now := tier(id)
	if now >= AbilityTiers.MAX_TIER or now == 0:
		return ""
	var ability: Dictionary = AbilityDB.ABILITIES[id]
	if ability.has("class"):
		return "class level %d" % HeroClasses.CLASS_TIERS[now]
	var unlock := AbilityDB.unlock_level(id)
	if ability.has("school") or ability.get("universal", false):
		return "level %d" % AbilityTiers.level_for(now + 1, unlock, Leveling.MAX_LEVEL)
	var weapon := "unarmed" if ability.has("style") else str(ability.get("weapon_item", ability.get("weapon", "")))
	return "%s mastery %d" % [WeaponMastery.display_name(weapon), AbilityTiers.level_for(now + 1, unlock, WeaponMastery.MAX_LEVEL)]


## What an ability's mastery gives now, in a line.
func mastery_text(id: String) -> String:
	var level := mastery_level(id)
	return "+%d%% power, -%d%% cooldown, -%d%% cost" % [roundi(AbilityMastery.power(level) * 100.0), roundi(AbilityMastery.cooldown_cut(level) * 100.0),
		roundi(AbilityMastery.cost_cut(level) * 100.0)]


## A blow from an ability struck a foe (Player.hit_enemy). Projectiles carry
## the id of the ability that fired them, since they land after the cast.
func note_hit(enemy: Enemy, killed: bool, projectile: Dictionary = {}) -> void:
	# A shot counts for the ability that fired it; a blow for the one being cast.
	var from_id := str(projectile.get("ability_id", "")) if not projectile.is_empty() else _casting
	var record: Dictionary = _casts.get(from_id, {})
	if record.is_empty() or enemy == null or enemy.practice_dummy:
		return
	if not enemy in record["hit"]:
		(record["hit"] as Array).append(enemy)
		record["strongest"] = maxi(int(record["strongest"]), int(enemy.rank))
		record["top_level"] = maxi(int(record["top_level"]), int(enemy.level))
	if killed:
		record["kills"] = int(record["kills"]) + 1


func _begin_cast(id: String, ability: Dictionary) -> void:
	if _casts.has(id):
		# The last cast of it is still waiting on its shots: count it now.
		_award(id, _casts[id])
	_casting = id
	var near := false
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy and not enemy.practice_dummy and not enemy.health.is_dead() and enemy.global_position.distance_to(_player.global_position) < AbilityMastery.NEAR:
			near = true
			break
	_casts[id] = {"hit": [], "kills": 0, "strongest": 0, "top_level": 0, "near": near, "cooldown": float(ability["cooldown"]),
		"practice": _practice_cast, "damaging": float(ability.get("damage", 0.0)) > 0.0}


## Once a cast is over (and its shots have had time to land), its mastery.
func _settle_cast(id: String) -> void:
	if _casting == id:
		_casting = ""
	var record: Dictionary = _casts.get(id, {})
	if record.is_empty():
		return
	await get_tree().create_timer(1.2, false).timeout
	if _casts.get(id) != record:
		# Cast again meanwhile, which already counted this one.
		return
	_award(id, record)


func _award(id: String, record: Dictionary) -> void:
	_casts.erase(id)
	if record["practice"]:
		return
	var hits: int = (record["hit"] as Array).size()
	var effective: bool = record["near"] and not record["damaging"]
	var below := _player.leveling.level - int(record["top_level"]) if hits > 0 else 0
	gain_mastery(id, AbilityMastery.cast_xp(record["cooldown"], hits, record["kills"], record["strongest"], below, effective))


## Why an ability cannot be used right now, or "" if it can.
func blocked_reason(id: String) -> String:
	if id == "":
		return "empty"
	if rank(id) == 0:
		return "locked"
	var ability: Dictionary = AbilityDB.ABILITIES[id]
	if ability.has("weapon_item"):
		var held := _player.equipment.weapon()
		if held == null or held.id != ability["weapon_item"]:
			return "weapon"
	elif ability.has("style"):
		if _player.equipment.active_slot != "combat" or _player.styles.equipped != ability["style"]:
			return "weapon"
	elif ability.has("weapon") and ability["weapon"] != _player.weapon_type:
		return "weapon"
	if ability.has("school") and not _player.holding_magic():
		return "weapon"
	if recast.has(id):
		# Cast again for free while its window is open.
		return ""
	if cooldowns.has(id) and charges_ready(id) <= 0:
		return "cooldown"
	if _player.stamina.current < stamina_cost(id):
		return "stamina"
	if _player.mana.current < mana_cost(id):
		return "mana"
	return ""


## Called by the player each frame while free to act. Uses the ability whose
## key was just pressed, or switches set; returns whether one started.
func try_use_pressed() -> bool:
	if Input.is_action_just_pressed("ability_swap"):
		# The right stick in: a tap switches set when let go, a hold locks on (LockOn).
		if GameSettings.using_pad and Input.is_joy_button_pressed(0, LockOn.PAD_BUTTON):
			return false
		switch_set()
		return false
	if InputMap.has_action("ability_swap_back") and Input.is_action_just_pressed("ability_swap_back"):
		switch_set_back()
		return false
	if previewing():
		# Ctrl and an ability key only show it (AbilityPreview).
		return false
	var ids := slots()
	for index in ids.size():
		var action := "ability_%d" % (index + 1)
		if InputMap.has_action(action) and Input.is_action_just_pressed(action):
			return use(ids[index], index)
	return false


## Whether the preview key (Ctrl) is held, so ability keys show their
## ability instead of using it. Keyboard only: touch controls use theirs.
func previewing() -> bool:
	return InputMap.has_action("ability_preview") and Input.is_action_pressed("ability_preview") \
		and not TouchControls.active and not ChatBox.typing


## The ability to show on the ground now: the one whose key is held with
## the preview key, while the player is free to act; "" for none.
func preview_id() -> String:
	if _player == null or _player.state != Player.State.MOVE or _player.placing or _player.is_dead() or not previewing():
		return ""
	var menus: Node = _player.get_parent().get_node_or_null("Menus")
	if menus != null and menus.is_open():
		return ""
	var ids := slots()
	for index in ids.size():
		var action := "ability_%d" % (index + 1)
		if ids[index] != "" and rank(ids[index]) > 0 and InputMap.has_action(action) and Input.is_action_pressed(action):
			return ids[index]
	return ""


## The resource colour briefly shown when a press cannot pay the cost.
func cost_warning(index: int, id: String) -> Color:
	if index != _cost_warning_slot or id != _cost_warning_id or _cost_warning_left <= 0.0:
		return Color.TRANSPARENT
	var tint := Color(0.55, 0.75, 1.0) if _cost_warning_reason == "mana" else Color(1.0, 0.83, 0.38)
	var strength := 0.55 if GameSettings.reduce_flashes else 0.4 + 0.6 * _cost_warning_left / COST_WARNING_SECONDS
	return Color(tint, strength)


func save_data() -> Dictionary:
	return {"loadout": loadout.duplicate(), "class_loadout": class_loadout.duplicate(), "active_set": active_set, "mastery": mastery.duplicate(true),
		"branches": branches.duplicate(), "runes": runes.duplicate()}


func load_data(data: Dictionary) -> void:
	loadout.fill("")
	var saved: Variant = data.get("loadout", [])
	if saved is Array:
		# Older saves had eight mixed slots: keep the universal ones.
		var next := 0
		for entry: Variant in saved:
			var id := str(entry)
			if next < AbilityDB.SLOTS and AbilityDB.is_universal(id) and not id in loadout:
				loadout[next] = id
				next += 1
	class_loadout.fill("")
	var saved_class: Variant = data.get("class_loadout", [])
	if saved_class is Array:
		for index in mini((saved_class as Array).size(), AbilityDB.SLOTS):
			var id := str(saved_class[index])
			if AbilityDB.is_class_ability(id):
				class_loadout[index] = id
	active_set = clampi(int(data.get("active_set", 0)), 0, AbilityDB.SETS - 1)
	if not active_set in GameSettings.ability_set_cycle():
		active_set = GameSettings.ability_set_cycle()[0]
	mastery.clear()
	var saved_mastery: Variant = data.get("mastery", {})
	if saved_mastery is Dictionary:
		for id: Variant in saved_mastery:
			var entry: Variant = saved_mastery[id]
			if AbilityDB.ABILITIES.has(str(id)) and entry is Array and (entry as Array).size() >= 2:
				mastery[str(id)] = [clampi(int(entry[0]), 1, AbilityMastery.MAX_LEVEL), maxf(float(entry[1]), 0.0)]
	# Older saves have neither: every ability starts with no branch and no rune.
	branches.clear()
	var saved_branches: Variant = data.get("branches", {})
	if saved_branches is Dictionary:
		for id: Variant in saved_branches:
			if AbilityDB.ABILITIES.has(str(id)):
				branches[str(id)] = str(saved_branches[id])
	runes.clear()
	var saved_runes: Variant = data.get("runes", {})
	if saved_runes is Dictionary:
		for id: Variant in saved_runes:
			if AbilityDB.ABILITIES.has(str(id)) and AbilityPatterns.RUNES.has(str(saved_runes[id])):
				runes[str(id)] = str(saved_runes[id])
	charges_left.clear()
	recast.clear()


## New abilities go into the first free slots by themselves.
func _fill_empty_slots() -> void:
	if loadout.is_empty() or _player == null or not _player.is_node_ready():
		return
	for id in known_universal():
		if id in loadout:
			continue
		var free := loadout.find("")
		if free == -1:
			break
		loadout[free] = id
	if class_loadout.is_empty():
		return
	for id in known_class():
		if id in class_loadout:
			continue
		var free := class_loadout.find("")
		if free == -1:
			return
		class_loadout[free] = id


func use(id: String, slot: int = -1) -> bool:
	if id == "" or _player.state != Player.State.MOVE:
		return false
	var reason := blocked_reason(id)
	if reason != "":
		if slot >= 0 and reason in ["mana", "stamina"]:
			_cost_warning_slot = slot
			_cost_warning_id = id
			_cost_warning_reason = reason
			_cost_warning_left = COST_WARNING_SECONDS
		return false
	var ability := shaped(id)
	held_action = "ability_%d" % (slot + 1) if slot >= 0 else ""
	recasting = recast.has(id)
	if recasting:
		# A free cast: no price, and the cooldown already runs.
		recast.erase(id)
		_windup_spell = ""
		_windup_mana = 0.0
		_windup_interrupted = false
		_practice_cast = _player.is_practicing()
		changed.emit()
		_begin_cast(id, ability)
		_run(id, ability)
		return true
	var mana_price := mana_cost(id)
	_windup_spell = id if mana_price > 0.0 and ability["shape"] in WINDUP_SHAPES else ""
	_windup_mana = mana_price
	_windup_interrupted = false
	_practice_cast = _player.is_practicing()
	_player.stamina.spend(stamina_cost(id))
	_player.mana.spend(mana_price)
	if charges_of(id) > 1:
		charges_left[id] = maxi(charges_ready(id) - 1, 0)
		if not cooldowns.has(id):
			cooldowns[id] = cooldown_of(id)
	else:
		cooldowns[id] = cooldown_of(id)
	changed.emit()
	_begin_cast(id, ability)
	if _windup_spell == "":
		_record_use(ability)
	_run(id, ability)
	return true


## Dev test mode: casts any ability whatever is in hand, learned or not,
## for free and with no cooldown, mastery or XP (like a practice cast).
## Its tier is the one you have, or `tier_override` (1-4). Its way at tier
## III is its own (`way` -1), none (0) or the first or second (1, 2); its
## rune is its own ("?"), none ("") or the one named. False while busy.
func dev_cast(id: String, tier_override: int = 0, way: int = -1, rune: String = "?") -> bool:
	if not AbilityDB.ABILITIES.has(id) or _player.state != Player.State.MOVE:
		return false
	var at_tier := tier_override if tier_override > 0 else maxi(tier(id), 1)
	var branch := str(branches.get(id, ""))
	if way == 0:
		branch = ""
	elif way > 0:
		var options: Array = AbilityPatterns.branch_options(AbilityDB.ABILITIES[id])
		branch = str(options[clampi(way - 1, 0, options.size() - 1)]["id"])
	var with_rune := str(runes.get(id, "")) if rune == "?" else rune
	var ability := AbilityPatterns.finish(AbilityDB.shaped(id, at_tier, mastery_level(id)), branch, with_rune, _unbound())
	held_action = ""
	recasting = recast.has(id)
	recast.erase(id)
	_windup_spell = ""
	_windup_mana = 0.0
	_windup_interrupted = false
	_practice_cast = true
	_begin_cast(id, ability)
	_record_use(ability)
	_run(id, ability)
	return true


func interrupt_windup() -> void:
	if _windup_spell == "" or _windup_interrupted:
		return
	_windup_interrupted = true
	var pool := _player.mana
	pool.current = minf(pool.max_value, pool.current + _windup_mana * INTERRUPTED_MANA_REFUND)
	pool.changed.emit(pool.current, pool.max_value)
	cooldowns[_windup_spell] = minf(cooldowns.get(_windup_spell, INTERRUPTED_COOLDOWN), INTERRUPTED_COOLDOWN)
	changed.emit()
	DamageNumber.spawn_text(_player.get_parent(), _player.global_position + Vector2(0, -54), "Cast interrupted", UITheme.ON_WORLD_INFO, 13)


func _record_use(ability: Dictionary) -> void:
	if not _practice_cast:
		Events.codex_event.emit("abilities_used", 1)
		_player.gain_class_xp(HeroClasses.XP_CLASS_ABILITY if ability.has("class") else HeroClasses.XP_ABILITY)
		if ability.has("school"):
			Events.codex_event.emit("spells_cast", 1)
	if ability.has("heal"):
		var amount := _player.health.max_health * float(ability["heal"])
		_player.health.heal(amount)
		if not _practice_cast:
			var shared: Node = _player.get_parent().get_node_or_null("NetWorld")
			if shared and Net.online():
				shared.share_healing(amount * 0.65)
		FX.play(_player.get_parent(), _player.global_position, "life", "aura", Color(0.6, 1.0, 0.6), 50.0, _player)


func _release_after(seconds: float) -> bool:
	var wait_finished := await _wait(seconds)
	var id := _windup_spell
	_windup_spell = ""
	if not wait_finished or _windup_interrupted:
		return false
	if id != "":
		_record_use(shaped(id))
	return true


func _run(id: String, ability: Dictionary) -> void:
	_style = FX.style_for(id, ability)
	var direction := _player.aim_direction()
	var damage := float(ability.get("damage", 0.0))
	_gilded = AbilityMastery.perfected(mastery_level(id))
	if _gilded:
		_perfected_flourish(ability)
	if ability.get("magic", false):
		damage *= _player.stats.get_stat("magic_power")
	var weapon := _player.equipment.weapon_profile()
	_player.face(direction)
	if ability.has("crit"):
		_player.stats.set_modifiers("ability_crit", {"critical_chance": {"flat": float(ability["crit"])}})
	_current = ability
	if ability.get("rune_trail", false):
		var trail := {"radius": 26.0, "patch_life": 3.0, "status": {"status": "burn", "duration": 3.0, "power": 0.25}, "color": Color(1.0, 0.55, 0.2)}
		AbilityField.spawn(runner, "patches", _player.global_position, trail, maxf(damage, 0.6), 3.4, {"follow": 0.4})
	if float(ability.get("rune_haste", 0.0)) > 0.0:
		_player.buffs.add("rune_haste", "Rune of Haste", float(ability["rune_haste"]), {"move_speed": {"percent": 0.3}})
	if ability.get("unbound", false):
		# The bigger form: a crown of red-gold fire about you.
		PatternArt.unbound(_player.get_parent(), _player)
	if ability.has("rune"):
		# The rune set in it flares over you as it goes off.
		PatternArt.rune(_player.get_parent(), _player, str(ability["rune"]))
	match ability["shape"]:
		"arc":
			await _arc(ability, direction, damage, weapon)
		"flurry":
			await _flurry(ability, direction, damage, weapon)
		"spin":
			await _spin(ability, damage)
		"slam":
			await _slam(ability, direction, damage)
		"dash":
			await _dash(ability, direction, damage)
		"leap":
			await _leap(ability, direction, damage)
		"shot":
			await _shot(ability, direction, damage)
		"chain":
			await _chain(ability, direction, damage)
		"buff":
			_buff(id, ability)
		"blink":
			await _blink(ability, damage)
		"veil":
			_veil(id, ability, damage)
		"summon":
			await _summon(ability)
		_:
			await runner.run(id, ability, direction, damage)
	if ability.has("crit"):
		_player.stats.set_modifiers("ability_crit", {})
	_gilded = false
	_current = {}
	if not is_instance_valid(_player):
		return
	_player.end_ability()
	if ability.get("replay", false):
		return
	_settle_cast(id)
	runner.after_cast(id, ability, direction, damage)


## A Twincast's second firing: the same ability again, at no price.
func replay(id: String, ability: Dictionary) -> void:
	if _player.state != Player.State.MOVE and _player.state != Player.State.ABILITY:
		return
	recasting = false
	held_action = ""
	_run(id, ability)


# ------------------------------------------------------ blows and harm

## A blow of the player's is about to land: how much harder it hits.
func blow_bonus(enemy: Enemy, projectile: Dictionary) -> float:
	return runner.blow_bonus(enemy, _blow_source(projectile))


func forces_crit(enemy: Enemy, projectile: Dictionary) -> bool:
	return runner.forces_crit(enemy, projectile)


## A blow of the player's has landed.
func after_blow(enemy: Enemy, killed: bool, projectile: Dictionary) -> void:
	runner.after_blow(enemy, killed, _blow_source(projectile))


func _blow_source(projectile: Dictionary) -> Dictionary:
	if not projectile.is_empty():
		return projectile.get("ability_ref", {})
	return _current


## A blow is about to land on the player: what is left of it after any
## stance (riposte, soak, thorns, last stand).
func guard_blow(amount: float, source: Vector2) -> float:
	return runner.guard_blow(amount, source)


func caught_shot(config: Dictionary) -> void:
	runner.caught_shot(config)


func projectile_hit(enemy: Enemy, config: Dictionary, multiplier: float) -> void:
	runner.projectile_hit(enemy, config, multiplier)


func _arc(ability: Dictionary, direction: Vector2, damage: float, weapon: Dictionary) -> void:
	_player.begin_ability()
	_player.play_attack_animation(0.4, true)
	if not await _release_after(0.18):
		return
	var reach: float = weapon["range"] * ability["reach"]
	# A sword's own twist (SwordTwists): some play the whole swing their way.
	var twist := SwordTwists.of(ability)
	if twist in SwordTwists.TAKES_OVER:
		await SwordTwists.arc_swing(runner, ability, direction, damage, reach)
		return
	var before := SwordTwists.before_arc(runner, ability, direction, reach)
	_player.show_slash(direction, reach, ability["arc"], 0.32, _color(ability))
	var hit: Array = []
	if _player.strike_arc(direction, reach, ability["arc"], damage, ability["knockback"], hit, ability.get("weapon", "") == "spears") > 0:
		_player.shake_camera(5.0)
	_apply_status(ability, hit, damage)
	if twist != "":
		SwordTwists.after_arc(runner, ability, direction, reach, hit, damage, before)
	if ability.has("wave"):
		# Tier IV: a cutting wave flies on ahead of the swing.
		Projectile.fire(_player, direction, {"sprite": 0, "speed": 700.0, "radius": 22.0, "range": reach * 3.0, "pierce": true,
			"knockback": 200.0, "color": _color(ability), "ability_id": _casting}, damage * float(ability["wave"]))
	if ability.has("echo"):
		# Tier III: the swing comes round again, fainter.
		if not await _wait(0.16):
			return
		_player.play_attack_animation(0.2)
		_player.show_slash(direction.rotated(0.2), reach, ability["arc"], 0.24, Color(_color(ability), 0.7))
		var again: Array = []
		_player.strike_arc(direction, reach, ability["arc"], damage * float(ability["echo"]), float(ability["knockback"]) * 0.5, again)
		_apply_status(ability, again, damage * float(ability["echo"]))
	await _wait(0.2)


func _flurry(ability: Dictionary, direction: Vector2, damage: float, weapon: Dictionary) -> void:
	_player.begin_ability()
	var reach: float = weapon["range"] * ability["reach"]
	for i: int in ability["hits"]:
		_player.play_attack_animation(0.1)
		# Fan the swings a little so the flurry reads as separate strikes.
		var swing := direction.rotated(deg_to_rad(randf_range(-18.0, 18.0)))
		var last: bool = i == int(ability["hits"]) - 1
		var power := damage * (float(ability.get("finisher", 1.0)) if last else 1.0)
		_player.show_slash(swing, reach, ability["arc"] * (0.9 if last and ability.has("finisher") else 0.6), 0.12, _color(ability) if _gilded else Color.TRANSPARENT)
		var hit: Array = []
		_player.strike_arc(direction, reach, ability["arc"], power, float(ability["knockback"]) * (2.0 if last and ability.has("finisher") else 1.0), hit)
		_apply_status(ability, hit, power)
		if not await _wait(0.085):
			return


func _spin(ability: Dictionary, damage: float) -> void:
	_player.begin_ability()
	var hits: int = ability["hits"]
	for i in hits:
		_player.play_attack_animation(0.22)
		_player.show_slash(Vector2.RIGHT.rotated(i * 2.1), ability["radius"], 340.0, 0.24, _color(ability))
		if i == 0:
			FX.play(_player.get_parent(), _player.global_position, _style, "burst", _color(ability), ability["radius"], _player)
		else:
			RingBurst.spawn(_player.get_parent(), _player.global_position + Vector2(0, -14), _color(ability), ability["radius"])
		var hit: Array = []
		# Tier III: the first turn drags foes in instead of throwing them out.
		var push: float = -absf(float(ability["knockback"])) if i == 0 and ability.get("pull", false) else float(ability["knockback"])
		_player.strike_circle(_player.global_position, ability["radius"], damage, push, hit)
		_apply_status(ability, hit, damage)
		if not await _wait(0.2):
			return
	if ability.has("finale"):
		# Tier IV: it ends in a burst.
		var wide: Dictionary = ability.duplicate()
		wide["radius"] = float(ability["radius"]) * 1.3
		_blast(_player.global_position, wide, damage * float(ability["finale"]))
	await _wait(0.08)


func _slam(ability: Dictionary, direction: Vector2, damage: float) -> void:
	_player.begin_ability()
	_player.play_attack_animation(0.55, true)
	if not await _release_after(0.3):
		return
	var center: Vector2 = _player.global_position + direction * ability["distance"]
	_blast(center, ability, damage)
	if SwordTwists.of(ability) == "pyre":
		SwordTwists.pyre(runner, ability, center, direction, damage)
	await _aftershock(center, ability, damage)
	await _wait(0.25)


func _dash(ability: Dictionary, direction: Vector2, damage: float) -> void:
	var duration := 0.18
	_player.begin_ability(duration + 0.05, true)
	_player.play_attack_animation(duration)
	var hit: Array = []
	var elapsed := 0.0
	while elapsed < duration:
		_player.velocity = direction * ability["distance"] / duration
		_player.strike_circle(_player.global_position, ability["radius"], damage, ability["knockback"], hit)
		_spawn_trail()
		if not await _wait(0.03):
			return
		elapsed += 0.03
	_player.end_ability_motion()
	_apply_status(ability, hit, damage)
	if ability.has("end_blast"):
		var small: Dictionary = ability.duplicate()
		small["radius"] = maxf(float(ability["radius"]) * 2.0, 70.0)
		_blast(_player.global_position, small, damage * float(ability["end_blast"]))
	if ability.has("refund") and not hit.is_empty() and cooldowns.has(_casting):
		cooldowns[_casting] *= 1.0 - float(ability["refund"])
	await _wait(0.06)


func _leap(ability: Dictionary, direction: Vector2, damage: float) -> void:
	var duration := 0.3
	_player.begin_ability(duration, true)
	_player.play_attack_animation(duration + 0.2, true)
	var elapsed := 0.0
	while elapsed < duration:
		_player.velocity = direction * ability["distance"] / duration
		_spawn_trail()
		if not await _wait(0.03):
			return
		elapsed += 0.03
	_player.end_ability_motion()
	_blast(_player.global_position, ability, damage)
	if ability.has("landing_guard"):
		_player.buffs.add("landing_guard", "Guarded Landing", float(ability["landing_guard"]), {"damage_taken": {"percent": -0.4}})
	await _aftershock(_player.global_position, ability, damage)
	await _wait(0.22)


func _shot(ability: Dictionary, direction: Vector2, damage: float) -> void:
	_player.begin_ability()
	_player.play_attack_animation(0.3)
	if not await _release_after(0.12):
		return
	var count: int = ability["count"]
	var config: Dictionary = (ability["projectile"] as Dictionary).duplicate()
	# A move's status and colour ride on its shots.
	if ability.has("status") and not config.has("status"):
		config["status"] = ability["status"]
	if ability.has("color") and not config.has("color"):
		config["color"] = ability["color"]
	if _gilded:
		config["color"] = _color(ability)
	config["ability_id"] = _casting
	for i in count:
		var offset := 0.0 if count == 1 else lerpf(-0.5, 0.5, i / float(count - 1)) * deg_to_rad(ability["spread"])
		Projectile.fire(_player, direction.rotated(offset), config, damage)
	await _wait(0.16)


## Vanish and step out where the player points (within reach and line of
## sight), striking everything near the landing if the move hits at all.
func _blink(ability: Dictionary, damage: float) -> void:
	_player.begin_ability(0.2)
	var from := _player.global_position
	# Where you aim: the mouse, the stick, or the foe you are locked on to.
	var offset := (_player.aim_point(float(ability["distance"])) - from).limit_length(float(ability["distance"]))
	var landing := from + offset
	if not _player.has_line_to(landing):
		landing = from + offset * 0.5
		if not _player.has_line_to(landing):
			landing = from
	FX.play(_player.get_parent(), from, _style, "aura", _color(ability), 36.0)
	_spawn_trail()
	if ability.has("origin_blast"):
		var left: Dictionary = ability.duplicate()
		left["radius"] = maxf(float(ability.get("radius", 0.0)), 70.0)
		left["knockback"] = maxf(float(ability.get("knockback", 0.0)), 250.0)
		_blast(from, left, maxf(damage, 0.6) * float(ability["origin_blast"]))
	_player.global_position = landing
	_player.grant_invulnerability(float(ability.get("guard", 0.3)))
	if ability.has("haste"):
		_player.buffs.add("blink_haste", "Quickened", float(ability["haste"]), {"move_speed": {"percent": 0.3}})
	FX.play(_player.get_parent(), landing, _style, "burst", _color(ability), 50.0)
	if float(ability.get("radius", 0.0)) > 0.0 and float(ability.get("damage", 0.0)) > 0.0:
		# Landing hard enough to hurt cracks the ground.
		FightMarks.leave(get_tree(), FightMarks.for_blast(str(ability.get("status", "")), _color(ability)), landing)
		var hit: Array = []
		_player.strike_circle(landing, ability["radius"], damage, ability["knockback"], hit)
		_apply_status(ability, hit, damage)
	await _wait(0.12)


## Darkness or smoke: foes nearby lose the player, and a short boon.
func _veil(id: String, ability: Dictionary, damage: float) -> void:
	var at := _player.global_position
	FX.play(_player.get_parent(), at, _style, "aura", _color(ability), 90.0)
	if float(ability.get("radius", 0.0)) > 0.0 and float(ability.get("damage", 0.0)) > 0.0:
		_player.strike_circle(at, ability["radius"], damage, ability["knockback"])
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy and enemy.rank < Enemy.Rank.BOSS and enemy.global_position.distance_to(at) < AbilityPreview.VEIL_REACH:
			enemy.lose_track()
	if ability.has("mods"):
		_player.buffs.add(id, ability["name"], ability["duration"], ability["mods"])


## Calls minions up out of the ground (see Summons).
func _summon(ability: Dictionary) -> void:
	_player.begin_ability(0.4)
	_player.play_attack_animation(0.45, true)
	FX.play(_player.get_parent(), _player.global_position + _player.aim_direction() * 24.0, "grave", "burst", _color(ability), 50.0)
	var summons: Summons = _player.get_node_or_null("Summons")
	if summons:
		summons.summon(ability["summon"], _color(ability))
	await _wait(0.35)


func _chain(ability: Dictionary, direction: Vector2, damage: float) -> void:
	_player.begin_ability()
	_player.play_attack_animation(0.3)
	if not await _release_after(0.12):
		return
	var from := _player.global_position + Vector2(0, -14)
	var search: Vector2 = _player.global_position + direction * ability["reach"] * 0.5
	var reach: float = ability["reach"] * 0.6
	var struck: Array = []
	var points := PackedVector2Array([from])
	for i: int in ability["targets"]:
		var next := _nearest_enemy(search, reach, struck)
		if next == null:
			break
		struck.append(next)
		points.append(next.global_position + Vector2(0, -14))
		search = next.global_position
		reach = ability["jump"]
	if struck.is_empty():
		points.append(from + direction * ability["reach"] * 0.5)
	_draw_lightning(points, _color(ability))
	for enemy: Enemy in struck:
		_player.hit_enemy(enemy, damage, Vector2.ZERO)
		HitSpark.spawn(_player.get_parent(), enemy.global_position + Vector2(0, -14), _color(ability))
	_apply_status(ability, struck, damage)
	if ability.has("last_blast") and not struck.is_empty():
		var last: Enemy = struck[-1]
		if is_instance_valid(last):
			var burst: Dictionary = ability.duplicate()
			burst["radius"] = 80.0
			burst["knockback"] = 250.0
			burst.erase("status")
			_blast(last.global_position, burst, damage * float(ability["last_blast"]))
	await _wait(0.2)


func _buff(id: String, ability: Dictionary) -> void:
	_player.buffs.add(id, ability["name"], ability["duration"], ability["mods"])
	FX.play(_player.get_parent(), _player.global_position, _style, "aura", _color(ability), 70.0, _player)


func _nearest_enemy(point: Vector2, reach: float, excluding: Array) -> Enemy:
	var best: Enemy = null
	var best_distance := reach
	for node in get_tree().get_nodes_in_group("combat_targets"):
		var enemy := node as Enemy
		if enemy == null or enemy in excluding:
			continue
		var distance := enemy.global_position.distance_to(point)
		if distance < best_distance:
			best_distance = distance
			best = enemy
	return best


## A jagged bolt through the given points that flickers out.
func _draw_lightning(points: PackedVector2Array, color: Color) -> void:
	var line := Line2D.new()
	line.width = 4.0
	line.default_color = color
	line.z_index = 60
	for i in points.size() - 1:
		line.add_point(points[i])
		for step in 3:
			var along := points[i].lerp(points[i + 1], (step + 1) / 4.0)
			line.add_point(along + Vector2(randf_range(-9, 9), randf_range(-9, 9)))
	line.add_point(points[-1])
	_player.get_parent().add_child(line)
	var tween := line.create_tween()
	tween.tween_property(line, "width", 1.0, 0.22)
	tween.parallel().tween_property(line, "modulate:a", 0.0, 0.22)
	tween.tween_callback(line.queue_free)


func _color(ability: Dictionary) -> Color:
	var colour: Color = ability.get("color", _player.weapon_color())
	return colour.lerp(PERFECTED_GOLD, 0.35) if _gilded else colour


## A Perfected ability's look: gold threaded through its colours, and a
## crown of gold motes as it begins.
const PERFECTED_GOLD := Color(1.0, 0.86, 0.42)


func _perfected_flourish(ability: Dictionary) -> void:
	var at := _player.global_position
	RingBurst.spawn(_player.get_parent(), at + Vector2(0, -14), PERFECTED_GOLD, 46.0)
	for i in 5:
		var angle := TAU * i / 5.0 + randf() * 0.4
		HitSpark.spawn(_player.get_parent(), at + Vector2(0, -30) + Vector2.from_angle(angle) * 16.0, PERFECTED_GOLD.lerp(_color(ability), 0.3))


## Tier III of a slam or a leap: a second, weaker blast on the same spot.
func _aftershock(center: Vector2, ability: Dictionary, damage: float) -> void:
	if not ability.has("echo"):
		return
	if not await _wait(0.3):
		return
	var faint: Dictionary = ability.duplicate()
	faint["knockback"] = float(ability["knockback"]) * 0.5
	faint.erase("stun")
	_blast(center, faint, damage * float(ability["echo"]))


## A ground blast: ring, shake, and damage around a point.
func _blast(center: Vector2, ability: Dictionary, damage: float) -> void:
	FightMarks.leave(get_tree(), FightMarks.for_blast(str(ability.get("status", "")), _color(ability)), center + Vector2(0, 14))
	RingBurst.spawn(_player.get_parent(), center, _color(ability), ability["radius"])
	FX.play(_player.get_parent(), center, _style, "burst", _color(ability), ability["radius"])
	HitSpark.spawn(_player.get_parent(), center, _color(ability), true)
	_player.shake_camera(9.0)
	var hit: Array = []
	_player.strike_circle(center, ability["radius"], damage, ability["knockback"], hit)
	_apply_status(ability, hit, damage)


func _apply_status(ability: Dictionary, enemies: Array, damage: float) -> void:
	if ability.has("stun"):
		for enemy: Variant in enemies:
			if is_instance_valid(enemy):
				(enemy as Enemy).stun(float(ability["stun"]))
	if not ability.has("status") or (ability["status"] as Dictionary).is_empty():
		runner.after_statuses(ability, enemies, damage)
		return
	var effect: Dictionary = ability["status"]
	var hit_damage := _player.stats.get_stat("physical_damage") * damage
	for enemy: Variant in enemies:
		if is_instance_valid(enemy):
			var power: float = effect["power"] if effect["status"] == "chill" else effect["power"] * hit_damage
			(enemy as Enemy).apply_status(effect["status"], effect["duration"], power, _player.weapon_type)
	runner.after_statuses(ability, enemies, damage)


func _spawn_trail() -> void:
	var sprite: AnimatedSprite2D = _player.get_node("Visual/Sprite")
	var ghost := Sprite2D.new()
	ghost.texture = sprite.sprite_frames.get_frame_texture(sprite.animation, sprite.frame)
	ghost.global_position = sprite.global_position
	ghost.scale = sprite.global_scale
	ghost.modulate = Color(_player.weapon_color(), 0.45)
	_player.get_parent().add_child(ghost)
	var tween := ghost.create_tween()
	tween.tween_property(ghost, "modulate:a", 0.0, 0.25)
	tween.tween_callback(ghost.queue_free)


## Waits, then reports whether the ability should carry on (false if the
## player died or was otherwise pulled out of it).
func _wait(seconds: float) -> bool:
	await get_tree().create_timer(seconds, false, true).timeout
	return _player.state == Player.State.ABILITY
