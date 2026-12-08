class_name AbilityUser
extends Node
## The player's abilities: which are known, the three sets of four on the
## bar (weapon, universal, class; switched with a key), and using them with
## keys 1-4.
##
## Weapon abilities are known through mastery and only work with that kind
## of weapon in hand; class abilities are learned in the class tree. With a
## magic weapon in the magic slot in hand, the keys cast the four spells of
## the player's school of magic instead (see MagicDB).
## Cooldowns are tracked per ability, so they keep running while unequipped.

signal changed

## ability id -> seconds left
var cooldowns: Dictionary[String, float] = {}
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

@onready var _player: Player = get_parent()


func _ready() -> void:
	loadout.resize(AbilityDB.SLOTS)
	loadout.fill("")
	class_loadout.resize(AbilityDB.SLOTS)
	class_loadout.fill("")
	SaveGame.register("abilities", self)
	Events.mastery_level_up.connect(func(_type: String, _level: int) -> void:
		_fill_empty_slots()
		changed.emit()
	)
	changed.connect(_fill_empty_slots)


func _physics_process(delta: float) -> void:
	_cost_warning_left = maxf(0.0, _cost_warning_left - delta)
	for id: String in cooldowns.keys():
		cooldowns[id] -= delta
		if cooldowns[id] <= 0.0:
			cooldowns.erase(id)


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
	for id: String in HeroClasses.second_abilities(_player.second_class):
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
	var next := (from + 1) % AbilityDB.SETS
	if next == 2 and not has_class_set():
		next = 0
	return next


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


## Tab: weapon, universal, class, and round again.
func switch_set() -> void:
	active_set = _next_set(active_set)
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


func rank(id: String) -> int:
	if not AbilityDB.ABILITIES.has(id):
		return 0
	var ability: Dictionary = AbilityDB.ABILITIES[id]
	if ability.has("school"):
		if ability["school"] != _player.magic_school:
			return 0
		return AbilityDB.rank(id, _player.leveling.level)
	if ability.has("class"):
		if _player.second_class != "" and ability["class"] == _player.second_class and id in HeroClasses.second_abilities(_player.second_class):
			# Lent by the second class, growing with your class level.
			@warning_ignore("integer_division")
			return mini(1 + _player.class_level / 8, AbilityDB.MAX_RANK)
		var opens := HeroClasses.ability_level(_player.class_id, id)
		if ability["class"] != _player.class_id or opens <= 0 or _player.class_level < opens:
			return 0
		# A rank more every four class levels past where it opened.
		@warning_ignore("integer_division")
		return mini(1 + (_player.class_level - opens) / 4, AbilityDB.MAX_RANK)
	if ability.get("universal", false):
		return AbilityDB.rank(id, _player.leveling.level)
	if ability.has("style"):
		if _player.styles == null or not ability["style"] in _player.styles.learned:
			return 0
		return AbilityDB.rank(id, _player.mastery.level_of("unarmed"))
	return AbilityDB.rank(id, _player.mastery.level_of(ability.get("weapon_item", ability["weapon"])))


func stamina_cost(id: String) -> float:
	return AbilityDB.ABILITIES[id].get("stamina", 0.0) * _player.stats.get_stat("stamina_cost_multiplier") * _player.stats.get_stat("ability_stamina_cost")


## How long an ability rests after use, after cooldown bonuses (Ego).
func cooldown_of(id: String) -> float:
	return float(AbilityDB.ABILITIES[id]["cooldown"]) * _player.stats.get_stat("cooldown_multiplier")


func mana_cost(id: String) -> float:
	return AbilityDB.ABILITIES[id].get("mana", 0.0)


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
	if cooldowns.has(id):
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
		switch_set()
		return false
	var ids := slots()
	for index in ids.size():
		var action := "ability_%d" % (index + 1)
		if InputMap.has_action(action) and Input.is_action_just_pressed(action):
			return use(ids[index], index)
	return false


## The resource colour briefly shown when a press cannot pay the cost.
func cost_warning(index: int, id: String) -> Color:
	if index != _cost_warning_slot or id != _cost_warning_id or _cost_warning_left <= 0.0:
		return Color.TRANSPARENT
	var tint := Color(0.55, 0.75, 1.0) if _cost_warning_reason == "mana" else Color(1.0, 0.83, 0.38)
	var strength := 0.55 if GameSettings.reduce_flashes else 0.4 + 0.6 * _cost_warning_left / COST_WARNING_SECONDS
	return Color(tint, strength)


func save_data() -> Dictionary:
	return {"loadout": loadout.duplicate(), "class_loadout": class_loadout.duplicate(), "active_set": active_set}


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
	var ability: Dictionary = AbilityDB.ABILITIES[id]
	var mana_price := mana_cost(id)
	_windup_spell = id if mana_price > 0.0 and ability["shape"] in WINDUP_SHAPES else ""
	_windup_mana = mana_price
	_windup_interrupted = false
	_practice_cast = _player.is_practicing()
	_player.stamina.spend(stamina_cost(id))
	_player.mana.spend(mana_price)
	cooldowns[id] = cooldown_of(id)
	changed.emit()
	if _windup_spell == "":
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
		_record_use(AbilityDB.ABILITIES[id])
	return true


func _run(id: String, ability: Dictionary) -> void:
	_style = FX.style_for(id, ability)
	var direction := _player.aim_direction()
	var damage := AbilityDB.damage(id, rank(id))
	if ability.get("magic", false):
		damage *= _player.stats.get_stat("magic_power")
	var weapon := _player.equipment.weapon_profile()
	_player.face(direction)
	if ability.has("crit"):
		_player.stats.set_modifiers("ability_crit", {"critical_chance": {"flat": float(ability["crit"])}})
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
	if ability.has("crit"):
		_player.stats.set_modifiers("ability_crit", {})
	_player.end_ability()


func _arc(ability: Dictionary, direction: Vector2, damage: float, weapon: Dictionary) -> void:
	_player.begin_ability()
	_player.play_attack_animation(0.4, true)
	if not await _release_after(0.18):
		return
	var reach: float = weapon["range"] * ability["reach"]
	_player.show_slash(direction, reach, ability["arc"], 0.32, _color(ability))
	var hit: Array = []
	if _player.strike_arc(direction, reach, ability["arc"], damage, ability["knockback"], hit, ability.get("weapon", "") == "spears") > 0:
		_player.shake_camera(5.0)
	_apply_status(ability, hit, damage)
	await _wait(0.2)


func _flurry(ability: Dictionary, direction: Vector2, damage: float, weapon: Dictionary) -> void:
	_player.begin_ability()
	var reach: float = weapon["range"] * ability["reach"]
	for i: int in ability["hits"]:
		_player.play_attack_animation(0.1)
		# Fan the swings a little so the flurry reads as separate strikes.
		var swing := direction.rotated(deg_to_rad(randf_range(-18.0, 18.0)))
		_player.show_slash(swing, reach, ability["arc"] * 0.6, 0.12)
		_player.strike_arc(direction, reach, ability["arc"], damage, ability["knockback"])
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
		_player.strike_circle(_player.global_position, ability["radius"], damage, ability["knockback"], hit)
		_apply_status(ability, hit, damage)
		if not await _wait(0.2):
			return
	await _wait(0.08)


func _slam(ability: Dictionary, direction: Vector2, damage: float) -> void:
	_player.begin_ability()
	_player.play_attack_animation(0.55, true)
	if not await _release_after(0.3):
		return
	_blast(_player.global_position + direction * ability["distance"], ability, damage)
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
	for i in count:
		var offset := 0.0 if count == 1 else lerpf(-0.5, 0.5, i / float(count - 1)) * deg_to_rad(ability["spread"])
		Projectile.fire(_player, direction.rotated(offset), config, damage)
	await _wait(0.16)


## Vanish and step out where the player points (within reach and line of
## sight), striking everything near the landing if the move hits at all.
func _blink(ability: Dictionary, damage: float) -> void:
	_player.begin_ability(0.2)
	var from := _player.global_position
	var offset := (_player.get_global_mouse_position() - from).limit_length(float(ability["distance"]))
	var landing := from + offset
	if not _player.has_line_to(landing):
		landing = from + offset * 0.5
		if not _player.has_line_to(landing):
			landing = from
	FX.play(_player.get_parent(), from, _style, "aura", _color(ability), 36.0)
	_spawn_trail()
	_player.global_position = landing
	_player.grant_invulnerability(0.3)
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
		if enemy and enemy.rank < Enemy.Rank.BOSS and enemy.global_position.distance_to(at) < 600.0:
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
	return ability.get("color", _player.weapon_color())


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
		for enemy: Enemy in enemies:
			if is_instance_valid(enemy):
				enemy.stun(float(ability["stun"]))
	if not ability.has("status"):
		return
	var effect: Dictionary = ability["status"]
	var hit_damage := _player.stats.get_stat("physical_damage") * damage
	for enemy: Enemy in enemies:
		if is_instance_valid(enemy):
			var power: float = effect["power"] if effect["status"] == "chill" else effect["power"] * hit_damage
			enemy.apply_status(effect["status"], effect["duration"], power, _player.weapon_type)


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
