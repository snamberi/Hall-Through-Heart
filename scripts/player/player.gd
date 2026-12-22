class_name Player
extends CharacterBody2D
## The player character: movement, attacking, dodging, and taking damage.
##
## Progression lives in the child modules (Leveling, Attributes, Mastery,
## Stats); this script only reads the numbers they produce.

## Loaded by path, so a game whose script cache predates these still runs.
const SharedWorld := preload("res://scripts/net/net_world.gd")

signal died(xp_lost: int)
## How full the player is (scripts/player/hunger.gd).
var hunger: Hunger
## The rebirth animation has ended and the player can move again.
signal rebirth_finished
signal class_changed
signal sprint_toggled(active: bool)
## A blow landed on a foe (for evolution powers and the like).
signal struck(enemy: Enemy, damage: float)
## An attack slipped by dodging.
signal dodged_attack

enum State { MOVE, ATTACK, DODGE, DEAD, REVIVING, ABILITY, GATHER }

@export_group("Movement")
## How quickly the player reaches full speed and stops, in pixels/second².
@export var acceleration := 2200.0

@export_group("Attack")
## How long the player is committed to a swing. Reach, arc, speed, and
## knockback come from the weapon in hand (see ItemDB).
@export var attack_duration := 0.16

@export_group("Dodge")
@export var dodge_speed := 560.0
## The player cannot be hurt for the length of the dodge.
@export var dodge_duration := 0.22
@export var dodge_cooldown := 0.6
@export var dodge_stamina_cost := 25.0

@export_group("Defence")
## Seconds of safety after being hit, so one enemy cannot chain hits.
@export var hurt_invulnerability := 0.6

## Stable id of the current class. Everyone starts as an Adventurer.
var class_id := "adventurer"
## The school of magic taken up at the Altar of Magic ("" for none), and
## every school the player has learned there (they may switch among these
## at the altar).
var magic_school := ""
var magic_schools: Array[String] = []
## Race evolution (EvolutionDB): the path chosen (-1 for none yet) and the
## stage reached on it (0-4).
var evolution_path := -1
var evolution_stage := 0
## Weapon category in hand; decides which mastery is trained.
var weapon_type: String:
	get:
		return equipment.weapon_profile()["type"]
## Whether a worn helmet is drawn on the character.
var show_helmet := true:
	set(value):
		show_helmet = value
		if is_node_ready():
			_on_equipment_changed()
			SaveGame.request_save()
## Last direction the player moved or attacked in.
var facing := Vector2.DOWN
var state := State.MOVE

var _state_time_left := 0.0
var _attack_cooldown_left := 0.0
var _dodge_cooldown_left := 0.0
var _invulnerable_left := 0.0
## Speed of a relic surge while it lasts (0 for an ordinary dodge).
var _surge_speed := 0.0
var _dodge_direction := Vector2.ZERO
## The level the class was chosen at, and ranks learned in its tree.
var class_chosen_at := 10
## The second class, taken up at HeroClasses.SECOND_CLASS_LEVEL ("" until then).
var second_class := ""
## Passive ranks bought in the second class's tree (at half strength).
var second_ranks: Dictionary = {}
## Passive ranks bought in the class tree (abilities open by class level).
var class_ranks: Dictionary = {}
## Class level and the experience toward the next (see HeroClasses).
var class_level := 0
var class_xp := 0
## Seconds until another potion can be drunk.
var potion_cooldown_left := 0.0
## The node being gathered from, how long it takes, and how far along.
var gather_target: ResourceNode
var gather_seconds := 0.0
var gather_progress := 0.0
var fishing_cast: FishingCast
## True while in deep water: slow, and unable to fight or gather.
var swimming := false
## The trinkets worn and what they have grown into (scripts/player/trinkets.gd).
const TRINKETS_SCRIPT := preload("res://scripts/player/trinkets.gd")
var trinkets: Node
## The professions followed (scripts/progression/trades.gd).
var trades: Node
## True while choosing where to set something down; clicks place it
## instead of attacking.
var placing := false
var _take_down_note_left := 0.0
## The view pulls back a little in build mode (1 is normal).
var view_zoom := 1.0
## True in deep water: slower still.
var deep_water := false
## Seconds since the player was last hurt; health returns by itself after 5.
var since_hurt := 99.0
## Injuries drawn on the body (PlayerWounds), opened by blows and closed by healing.
var wounds: PlayerWounds
## What is about to strike (PlayerWounds.blow_from), set by a monster or
## trap just before it calls take_damage; read and cleared there.
var incoming_blow: Dictionary = {}
var _height_zoom := 2.0
var _unstick_left := 0.0
## True inside a house, cave, or other place off the world map.
var indoors := false
## Share of normal speed the ground underfoot allows.
var _ground_speed := 1.0
## Which way is uphill underfoot (zero on level ground): walking up a slope
## is a little slower, walking down it a little quicker.
var _uphill := Vector2.ZERO
var _on_road := false
## Won for good in the Trial of Panic (FlightTrial). While flying the
## player rides the air above the land: faster, over water and cliffs and
## everything that stands on the ground.
var flight_unlocked := false
var flying := false
## Falling through the Trial of Panic: steered only left and right.
var falling := false
const FLIGHT_SPEED := 1.5
const FALL_SPEED := 300.0
var _world: World
## Consecutive basic attacks, for the mastery combo finisher.
var _combo_count := 0
var _combo_left := 0.0
const COMBO_DEFENSE_GRACE := 1.0
const SPEAR_TIP_START := 0.72
const SPEAR_TIP_DAMAGE := 1.20
const BOW_DRAW_SECONDS := 0.55
const BOW_ARMOR_PIERCE := 0.30
var _bow_draw_weapon: Item
var _bow_draw_time := 0.0
var _bow_release_aim := Vector2.ZERO
var _practice_dummy: Enemy
## status id -> {"time", "power", "tick"} for damage over time on the player.
var _afflictions: Dictionary = {}
var _hazard_statuses: Dictionary = {}
var boss_rewards := BossRewards.new()
## Seconds until the Unbreakable talent can save the player again.
var _unbreakable_left := 0.0
## Parry: a short window in which a blow from the way you aim is turned
## aside and its attacker left open to a finisher. Blows from the side or
## behind go through, and a parry that catches nothing leaves you off
## balance: slowed, and hurt harder, until you find your feet.
const PARRY_WINDOW := 0.18
const PARRY_COOLDOWN := 1.1
const PARRY_STAMINA := 12.0
## How far off your aim a parry still reaches (0.5 is 60 degrees either side).
const PARRY_ARC := 0.5
## The wait after a parry that caught a blow, so a second blow needs its own timing.
const PARRY_CHAIN_COOLDOWN := 0.3
const PARRY_MISS_SECONDS := 0.6
const PARRY_MISS_DAMAGE := 1.25
const EXPOSE_SECONDS := 2.0
const FINISHER_DAMAGE := 3.0
var parry_left := 0.0
var parry_direction := Vector2.DOWN
var _parry_cooldown := 0.0
## Whether the open window is a bare parry, so a miss leaves you off balance
## (a raised shield keeps guarding, so its parry costs nothing to miss).
var _parry_armed := false
var off_balance_left := 0.0
## Holding a shield up (right mouse held with a shield on): blows from the
## way it faces are stopped, for stamina. See ShieldGuard.
var blocking := false
var block_direction := Vector2.DOWN
var _block_cooldown := 0.0
var _guard: ShieldGuard
## How wide the shield covers: blows from within this angle of the way it
## faces are blocked (cosine of 75 degrees).
const BLOCK_ARC := 0.26
## How fast you move behind a raised shield.
const BLOCK_SPEED := 0.45
## Share of a blocked blow paid in stamina instead.

@onready var health: Health = $Health
@onready var stamina: ResourcePool = $Stamina
@onready var mana: ResourcePool = $Mana
@onready var leveling: Leveling = $Leveling
@onready var attributes: Attributes = $Attributes
@onready var mastery: WeaponMastery = $Mastery
@onready var stats: CharacterStats = $Stats
@onready var inventory: Inventory = $Inventory
@onready var equipment: Equipment = $Equipment
@onready var abilities: AbilityUser = $Abilities
@onready var buffs: Buffs = $Buffs
## Pride from fighting well: power that comes with costs (see Ego).
var ego: Ego
## Aim held on a boss or elite (LockOn).
var lock_on: LockOn
## The relic bag and the relics worn (see Relics).
var relics: Relics
## Combat styles known and the one in use (see StyleBook).
var styles: StyleBook
## Saved sets of gear, abilities and relics (see Loadouts).
var loadouts: Loadouts
## The recipe pinned to the HUD with what it still needs (RecipeDB id, or "").
var pinned_recipe := "":
	set(value):
		pinned_recipe = value
		pinned_changed.emit()
signal pinned_changed
var early_respec_used := false
var favorite_recipes: Array[String] = []
var recipe_sources: Dictionary = {}
var _meal_confirm := ""
var _meal_confirm_until := 0
## Standing with merchants (see Trade).
var trade: Trade
## Saddle, barding and race records (see Stable).
var stable: Stable
## The timing bar over a rich node being worked (see GatherMeter).
var _gather_meter: GatherMeter
var hotbar: Hotbar
## Skin tone, hair, clothes, trousers and look (see Appearance).
var appearance: Dictionary = Appearance.DEFAULT.duplicate()
## The mount being ridden (Mount.MOUNTS id), or "".
var mount_id := ""
## What last hurt the player: an element, a status, or "blow". Shapes the
## words on the death screen.
var last_harm := "blow"
## The blows taken lately, for the death recap: [time, what struck, amount, element].
var harm_log: Array = []
## The sprint key toggles between walking and sprinting (or, with the
## "hold" setting, sprints while held); sprinting burns stamina.
var sprinting := false
var _sprint_warned := false
const SPRINT_SPEED := 1.4
const SPRINT_STAMINA := 7.0
var _mount: Mount
var pets: Pets
## Sailing a rowboat: water is crossed quickly and dry.
var boating := false
const BOAT_SPEED := 1.35
@onready var talents: Talents = $Talents
@onready var professions: Professions = $Professions
@onready var quests: QuestLog = $Quests
@onready var camera: Camera2D = $Camera
@onready var _visual: Node2D = $Visual
@onready var _animator: PlayerAnimator = $Visual/Sprite
@onready var _slash: SlashEffect = $Slash


func _ready() -> void:
	SaveGame.register("character", self)
	inventory.item_added.connect(boss_rewards.remember_piece)
	health.healed.connect(_show_healing)
	wounds = PlayerWounds.new()
	wounds.name = "Wounds"
	_animator.add_child(wounds)
	# Over the body and what is worn, under the shield and the weapon in hand.
	if _animator._layers.has("shield"):
		_animator.move_child(wounds, _animator._layers["shield"].get_index())
	wounds.setup(self, _animator)
	if not SaveGame.get_section("character").has("appearance"):
		# A new world: the look and the class chosen when it was made.
		var meta := SaveGame.get_section("meta")
		var chosen: Variant = meta.get("appearance", {})
		if chosen is Dictionary:
			appearance.merge(chosen, true)
		var chosen_class := str(meta.get("class_id", "adventurer"))
		if HeroClasses.CLASSES.has(chosen_class) and chosen_class != "adventurer":
			class_id = chosen_class
			class_chosen_at = 1
			class_level = 1
	apply_look()
	GameSettings.changed.connect(_on_settings_changed)
	_make_nameplate()
	stats.setup(attributes, mastery)
	stats.set_modifiers_quietly("race", Appearance.race_mods(appearance))
	stats.set_modifiers_quietly("evolution", EvolutionDB.mods(race(), evolution_path, evolution_stage))
	buffs.setup(stats)
	# Timed buffs come back with the save (Well Rested, Sated, a meal...).
	SaveGame.register("buffs", buffs)
	StatusFX.attach(self, active_statuses, 44.0, 12.0)
	var uniques := Uniques.new()
	uniques.name = "Uniques"
	add_child(uniques)
	uniques.setup(self)
	ego = Ego.new()
	ego.name = "Ego"
	add_child(ego)
	ego.changed.connect(refresh_nameplate)
	lock_on = LockOn.new()
	lock_on.name = "LockOn"
	add_child(lock_on)
	lock_on.setup(self)
	relics = Relics.new()
	relics.name = "Relics"
	add_child(relics)
	styles = StyleBook.new()
	styles.name = "Styles"
	add_child(styles)
	styles.changed.connect(_on_equipment_changed)
	loadouts = Loadouts.new()
	loadouts.name = "Loadouts"
	add_child(loadouts)
	trade = Trade.new()
	trade.name = "Trade"
	add_child(trade)
	stable = Stable.new()
	stable.name = "Stable"
	add_child(stable)
	var hands := HandFX.new()
	hands.setup(self)
	add_child(hands)
	var aura := EgoAura.new()
	aura.setup(self)
	add_child(aura)
	# An evolution path's powers, and its mark on you.
	var powers := PathPowers.new()
	powers.name = "PathPowers"
	add_child(powers)
	powers.setup(self)
	var mark := PathMark.new()
	mark.setup(self)
	add_child(mark)
	_mount = Mount.new()
	_mount.name = "Mount"
	add_child(_mount)
	_mount.setup(self)
	SunShadow.follow(_mount)
	SunShadow.follow(_animator)
	var fader := OcclusionFader.new()
	add_child(fader)
	fader.setup(self)
	var boat := Boat.new()
	boat.name = "Boat"
	add_child(boat)
	boat.setup(self)
	hotbar = Hotbar.new()
	hotbar.name = "Hotbar"
	add_child(hotbar)
	talents.setup(leveling, stats)
	_apply_class()
	equipment.setup(inventory, leveling, attributes)
	trinkets = TRINKETS_SCRIPT.new()
	trinkets.name = "Trinkets"
	add_child(trinkets)
	trinkets.setup(self)
	trinkets.changed.connect(_update_ground_mask)
	_update_ground_mask()
	if not inventory.starter_given:
		# A new character starts with its class's kit: the weapon it trains
		# with in hand, a piece or two of armour on, and supplies in the bag.
		inventory.starter_given = true
		give_starter_kit()
	if not inventory.tools_given:
		# Older saves get the gathering tools too.
		inventory.tools_given = true
		for tool_id: String in ["worn_pickaxe", "worn_hatchet", "fishing_rod"]:
			inventory.add(Item.create(tool_id))
		equipment.stow_loose_tools()
	mastery.changed.connect(_apply_mastery_passive)
	equipment.changed.connect(_on_equipment_changed)
	stats.changed.connect(_apply_stats)
	leveling.leveled_up.connect(_on_leveled_up)
	Events.enemy_killed.connect(_on_kill_class_xp)
	_on_equipment_changed()
	_apply_stats()
	_restore_all()


func _physics_process(delta: float) -> void:
	if _sprint_warned and stamina.current >= stamina.max_value * 0.25:
		_sprint_warned = false
	if state == State.DEAD or state == State.REVIVING:
		return
	_attack_cooldown_left = maxf(_attack_cooldown_left - delta, 0.0)
	_dodge_cooldown_left = maxf(_dodge_cooldown_left - delta, 0.0)
	_confirm_break_left = maxf(_confirm_break_left - delta, 0.0)
	_take_down_note_left = maxf(_take_down_note_left - delta, 0.0)
	_invulnerable_left = maxf(_invulnerable_left - delta, 0.0)
	_state_time_left = maxf(_state_time_left - delta, 0.0)
	_unbreakable_left = maxf(_unbreakable_left - delta, 0.0)
	if parry_left > 0.0:
		parry_left = maxf(parry_left - delta, 0.0)
		if parry_left == 0.0 and _parry_armed:
			_parry_missed()
	off_balance_left = maxf(off_balance_left - delta, 0.0)
	_parry_cooldown = maxf(_parry_cooldown - delta, 0.0)
	_block_cooldown = maxf(_block_cooldown - delta, 0.0)
	if blocking:
		_hold_block()
	var potion_was := potion_cooldown_left
	potion_cooldown_left = maxf(potion_cooldown_left - delta, 0.0)
	# A soft chime when the next potion can be drunk (only after one was).
	if potion_was > 0.0 and potion_cooldown_left <= 0.0 and not is_dead():
		Audio.play("pickup", -14.0, 0.0)
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -52), "Potion ready", Color(0.85, 0.5, 0.55), 11)
	_combo_left = maxf(_combo_left - delta, 0.0)
	_read_ground()
	since_hurt += delta
	# Natural healing starts once the player has gone 5 seconds unhurt.
	var undying := talents.has("undying")
	if since_hurt > (2.0 if undying else 5.0):
		health.heal((health.max_health * (0.04 if undying else 0.02) + stats.get_stat("health_regen")) * delta, false)
	if state == State.MOVE or state == State.ATTACK:
		# Whole-number zoom only, so every art pixel is a square of screen
		# pixels (2x in the world, 1x in build mode). The window itself
		# stretches the 1280 x 720 view by its own size (1.25 at 1600 x 900,
		# 1.2 at 1536 x 864), so the camera makes up the difference: art
		# pixels land on a whole number of screen pixels at any window
		# size, not 2.4 or 2.5, which smeared and shimmered as things moved.
		var zoom := pixel_zoom(_height_zoom * view_zoom)
		camera.zoom = camera.zoom.lerp(Vector2(zoom, zoom), 1.5 * delta)
		# Settle exactly on the target: at these zooms tile and chunk edges
		# land on whole pixels, so no seams show between chunks.
		if absf(camera.zoom.x - zoom) < 0.01:
			camera.zoom = Vector2(zoom, zoom)
	_unstick(delta)
	if not _afflictions.is_empty():
		_process_afflictions(delta)
		if state == State.DEAD:
			return

	match state:
		State.MOVE:
			_process_move(delta)
		State.ATTACK:
			velocity = velocity.move_toward(Vector2.ZERO, acceleration * delta)
			if _state_time_left == 0.0:
				state = State.MOVE
		State.DODGE:
			velocity = _dodge_direction * (_surge_speed if _surge_speed > 0.0 else dodge_speed * stats.get_stat("dodge_distance"))
			if _state_time_left == 0.0:
				state = State.MOVE
				_surge_speed = 0.0
		State.ABILITY:
			if not _ability_controls_movement:
				_process_move(delta, false)
		State.GATHER:
			_process_gather(delta)

	if _bow_draw_weapon != null and (state != State.MOVE or deep_water or weapon_type != "bows"):
		cancel_bow_draw()
	if _practice_dummy != null and not is_practicing():
		_practice_dummy = null
	if flying:
		# Hovering: lifted off the ground, bobbing gently.
		_visual.position.y = -14.0 + sin(Time.get_ticks_msec() / 260.0) * 1.5
	_show_invulnerable(delta)
	move_and_slide()


## True while dead and while rising again; enemies ignore the player.
func is_dead() -> bool:
	return state == State.DEAD or state == State.REVIVING


func is_practicing() -> bool:
	return not indoors and is_instance_valid(_practice_dummy) and global_position.distance_to(_practice_dummy.global_position) <= 280.0


func practice_at(dummy: Enemy) -> void:
	if _foe_within(250.0):
		DamageNumber.spawn_text(get_parent(), global_position, "Finish the fight before practising", UITheme.ON_WORLD_BAD, 13)
		return
	_practice_dummy = dummy
	mana.fill()
	stamina.fill()
	DamageNumber.spawn_text(get_parent(), global_position, "Practice · no XP", UITheme.ON_WORLD_INFO, 13)


## Swings at everything in an arc in front of the player.
func attack(direction: Vector2, fully_drawn: bool = false) -> void:
	facing = direction
	_face_visual(direction.x)
	state = State.ATTACK
	_state_time_left = attack_duration
	var weapon := equipment.weapon_profile()
	_attack_cooldown_left = weapon["cooldown"] / stats.get_stat("attack_speed")
	velocity = direction * 130.0
	# The swing animation fills the gap until the next swing is ready.
	_animator.play_attack(clampf(_attack_cooldown_left, attack_duration, 0.4))
	Audio.play("swing", -6.0)
	# With enough mastery, every third attack in a row is a finisher.
	var multiplier := 1.0
	var reach: float = weapon["range"]
	if mastery.has_combo(mastery_key()):
		_combo_count = _combo_count + 1 if _combo_left > 0.0 else 1
		_combo_left = _attack_cooldown_left + 0.6
		if _combo_count >= 3:
			_combo_count = 0
			multiplier = WeaponMastery.COMBO_DAMAGE
			reach *= 1.25
			shake_camera(4.0)
	if holding_magic() and not mana.spend(MagicDB.BOLT_MANA):
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -50), "Out of mana", Color(0.5, 0.7, 1.0), 12)
		return
	if fighting_bare():
		_style_strike(direction, reach, multiplier)
		return
	if weapon.has("projectile"):
		var config: Dictionary = weapon["projectile"].duplicate()
		config["knockback"] = weapon["knockback"]
		if fully_drawn and weapon["type"] == "bows":
			config["armor_pierce"] = BOW_ARMOR_PIERCE
		Projectile.fire(self, direction, config, _weapon_multiplier() * multiplier)
		var extra := Uniques.extra_projectiles(self)
		for index in extra:
			@warning_ignore("integer_division")
			var spread := deg_to_rad(12.0) * (1 if index % 2 == 0 else -1) * (index / 2 + 1)
			Projectile.fire(self, direction.rotated(spread), config, _weapon_multiplier() * multiplier * 0.6)
		return
	# Each kind of weapon swings in its own way, trailing its element.
	_slash.play_weapon(str(weapon["type"]), SlashEffect.element_of(equipment.weapon()), direction, reach,
		deg_to_rad(weapon["arc"] * (1.2 if multiplier > 1.0 else 1.0)), 0.24, weapon_color(),
		equipment.weapon().rarity if equipment.weapon() else 0)
	strike_arc(direction, reach, weapon["arc"], multiplier, weapon["knockback"], null, weapon["type"] == "spears")


## Damages every enemy in a cone in front of the player. `multiplier` scales
## the player's physical damage. Returns how many enemies were hit.
func strike_arc(
	direction: Vector2, reach: float, arc_degrees: float, multiplier: float, knockback: float,
	already_hit: Variant = null, spear_tip: bool = false
) -> int:
	# Pass an array to collect who was hit and to skip anyone already in it.
	if already_hit == null:
		already_hit = []
	var half_arc := deg_to_rad(arc_degrees) / 2.0
	var hits := 0
	for node in get_tree().get_nodes_in_group("combat_targets"):
		var enemy := node as Enemy
		if enemy == null or enemy in already_hit:
			continue
		var offset := enemy.global_position - global_position
		if offset.length() > reach + enemy.body_radius:
			continue
		# Enemies standing right on top of the player are hit from any side.
		if offset.length() > enemy.body_radius and absf(direction.angle_to(offset)) > half_arc:
			continue
		# No hitting through walls.
		if not has_line_to(enemy.global_position):
			continue
		var scale_damage := SPEAR_TIP_DAMAGE if spear_tip and offset.length() - enemy.body_radius >= reach * SPEAR_TIP_START else 1.0
		hit_enemy(enemy, multiplier * scale_damage, direction * knockback)
		already_hit.append(enemy)
		hits += 1
	# With fighting between players allowed, rivals in the swing are hit.
	for node in get_tree().get_nodes_in_group("rivals"):
		var rival := node as RemotePlayer
		if rival == null or rival.dead or not rival.visible or rival in already_hit:
			continue
		var to_rival := rival.global_position - global_position
		if to_rival.length() > reach + 12.0 or (to_rival.length() > 12.0 and absf(direction.angle_to(to_rival)) > half_arc):
			continue
		if has_line_to(rival.global_position):
			var scale_damage := SPEAR_TIP_DAMAGE if spear_tip and to_rival.length() - 12.0 >= reach * SPEAR_TIP_START else 1.0
			hit_rival(rival, multiplier * scale_damage)
			already_hit.append(rival)
			hits += 1
	# Crates and barrels in the swing break open.
	for node in get_tree().get_nodes_in_group("breakables"):
		var prop := node as Prop
		if prop == null:
			continue
		var to_prop := prop.global_position - global_position
		if to_prop.length() > reach + 14.0:
			continue
		if to_prop.length() > 14.0 and absf(direction.angle_to(to_prop)) > half_arc:
			continue
		if not has_line_to(prop.global_position):
			continue
		prop.take_hit(self)
	return hits


## Whether a straight line from the player to `point` is clear of walls:
## terrain walls, stone walls, palisades and buildings block it; small
## props on the same physics layer (crates, chests, statues) do not.
func has_line_to(point: Vector2) -> bool:
	var space := get_world_2d().direct_space_state
	var query := PhysicsRayQueryParameters2D.create(global_position, point, TerrainTiles.WALL_COLLISION)
	var skip: Array[RID] = []
	for attempt in 6:
		query.exclude = skip
		var hit := space.intersect_ray(query)
		if hit.is_empty():
			return true
		var collider := hit["collider"] as Node
		# A fence's rails are low: shots and sight pass over them (a
		# palisade's stakes do not).
		if collider is StaticBody2D and collider.name == "Rails" and collider.get_parent() is Prop \
				and (collider.get_parent() as Prop).base_decor() == Prop.Decor.FENCE:
			skip.append(hit["rid"])
			continue
		if collider is StaticBody2D and collider.get_parent() is Prop and collider.get_child_count() > 0:
			var shape := (collider.get_child(0) as CollisionShape2D).shape as CircleShape2D
			if shape != null and shape.radius < 20.0:
				skip.append(hit["rid"])
				continue
		return false
	return true


## Damages every enemy within `radius` of a point, pushing them away from it.
func strike_circle(
	center: Vector2, radius: float, multiplier: float, knockback: float, already_hit: Variant = null
) -> int:
	if already_hit == null:
		already_hit = []
	var hits := 0
	for node in get_tree().get_nodes_in_group("combat_targets"):
		var enemy := node as Enemy
		if enemy == null or enemy in already_hit:
			continue
		var offset := enemy.global_position - center
		if offset.length() > radius + enemy.body_radius:
			continue
		var push := offset.normalized() if offset.length() > 1.0 else facing
		hit_enemy(enemy, multiplier, push * knockback)
		already_hit.append(enemy)
		hits += 1
	for node in get_tree().get_nodes_in_group("rivals"):
		var rival := node as RemotePlayer
		if rival and not rival.dead and rival.visible and rival.global_position.distance_to(center) < radius + 12.0:
			hit_rival(rival, multiplier)
			hits += 1
	return hits


## A blow on another player, where fighting between players is allowed:
## their own game takes it (and their armour, dodges and blocks count).
func hit_rival(rival: RemotePlayer, multiplier: float) -> void:
	if SharedWorld.current == null:
		return
	var critical: bool = randf() < stats.get_stat("critical_chance")
	var damage := stats.get_stat("physical_damage") * multiplier * (stats.get_stat("critical_damage") if critical else 1.0)
	SharedWorld.current.strike_rival(rival, damage, critical, weapon_type)


func show_slash(
	direction: Vector2, reach: float, arc_degrees: float, duration: float = 0.24,
	color: Color = Color.TRANSPARENT
) -> void:
	_slash.play(direction, reach, deg_to_rad(arc_degrees), duration, color if color.a > 0.0 else weapon_color())


## Tint of the weapon in hand, for swings and ability effects.
func weapon_color() -> Color:
	var weapon := equipment.get_item("main_hand")
	return weapon.definition().get("slash", Color(0.95, 0.9, 0.8)) if weapon else Color(0.95, 0.9, 0.8)


## Short camera jolt for heavy impacts.
func shake_camera(strength: float = 6.0) -> void:
	if not GameSettings.screen_shake or GameSettings.shake_strength <= 0.01:
		return
	strength *= GameSettings.shake_strength
	# Shakes run in real time (not dragged out by slow motion), and a new
	# one takes over from the last rather than both pulling at the camera.
	var tween := _new_shake()
	for i in 5:
		var offset := Vector2(randf_range(-1, 1), randf_range(-1, 1)) * strength * (1.0 - i / 5.0)
		tween.tween_property(camera, "offset", offset, 0.035)
	tween.tween_property(camera, "offset", Vector2.ZERO, 0.035)


## Only travelling skills (dash/leap) take control of movement.
var _ability_controls_movement := false


## Locks other actions during a skill, but allows normal steering by default.
func begin_ability(invulnerable_for: float = 0.0, controls_movement: bool = false) -> void:
	state = State.ABILITY
	_ability_controls_movement = controls_movement
	if controls_movement:
		velocity = Vector2.ZERO
	_invulnerable_left = maxf(_invulnerable_left, invulnerable_for)


## A travelling skill has landed; let the player steer during its recovery.
func end_ability_motion() -> void:
	_ability_controls_movement = false
	velocity = Vector2.ZERO


func end_ability() -> void:
	if state == State.ABILITY:
		state = State.MOVE
		if _ability_controls_movement:
			velocity = Vector2.ZERO
	_ability_controls_movement = false


## Direction from the player to the mouse, or the facing if the mouse is on them.
func aim_direction() -> Vector2:
	if lock_on != null and lock_on.is_locked():
		var at := lock_on.target.global_position - global_position
		if at.length() > 1.0:
			return at.normalized()
	if TouchControls.active:
		return TouchControls.aim_for(self)
	if GameSettings.using_pad:
		# The right stick aims; let go and you aim the way you face.
		var stick := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
		return stick.normalized() if stick.length() > 0.35 else facing
	var aim := get_global_mouse_position() - global_position
	return aim.normalized() if aim.length() > 1.0 else facing


## Where a far-reaching move lands or looks (a blink, a shadow swap): the
## locked foe while locked on, the mouse, or with a gamepad or touch a spot
## `reach` ahead in the aimed direction.
func aim_point(reach: float) -> Vector2:
	if lock_on != null and lock_on.is_locked():
		return lock_on.target.global_position
	if GameSettings.using_pad or TouchControls.active:
		return global_position + aim_direction() * reach
	return get_global_mouse_position()


## Where the player points: the mouse, or with a gamepad a spot a step
## ahead in the aimed direction (for gathering, placing and blinking).
func pointer() -> Vector2:
	if GameSettings.using_pad or TouchControls.active:
		return global_position + aim_direction() * 46.0 + Vector2(0, -8)
	return get_global_mouse_position()


func face(direction: Vector2) -> void:
	facing = direction
	_face_visual(direction.x)


## Dev test mode: plays one row of the player's sheet; returns how long.
func dev_preview_animation(animation_name: String, seconds: float = 0.0) -> float:
	return _animator.preview(animation_name, seconds)


## Dev test mode: a dash or a parry, as if their keys were pressed.
func dev_dash() -> bool:
	if state != State.MOVE or is_dead():
		return false
	face(aim_direction())
	_try_dodge()
	return state == State.DODGE


func dev_parry() -> bool:
	if state != State.MOVE or is_dead():
		return false
	_start_parry()
	return parry_left > 0.0


## Dev test mode: the hurt flinch and a meal, without the harm or the food.
func dev_flinch() -> void:
	_animator.play_hurt()
	shake_camera(5.0)


## Dev test mode: a blow of one wound kind for `share` of maximum health,
## from the side of the screen given (-1 left, 1 right).
func dev_wound(kind: String, share: float, side: int = 1, element: String = "") -> void:
	if is_dead():
		return
	var dealt := health.take_damage(health.max_health * share)
	if dealt > 0.0:
		since_hurt = 0.0
		wounds.add_hit(dealt, health.max_health, {"kind": kind}, global_position + Vector2(40.0 * side, -10.0), element)
		_animator.play_hurt()
	if health.is_dead():
		_die()


func dev_eat(item: Item) -> void:
	_animator.play_eat(item)


func play_attack_animation(duration: float, heavy: bool = false) -> void:
	_animator.play_attack(duration, heavy)


## A cast of one of the newer ability kinds: its own body row and motion
## (PlayerAnimator.play_cast).
func play_cast_animation(row: String, motion: String, duration: float) -> void:
	_animator.play_cast(row, motion, duration)


## One blow against one enemy: rolls a critical, deals the damage, and
## applies the weapon's effects, life steal, and mastery credit.
func hit_enemy(enemy: Enemy, multiplier: float, knockback: Vector2, projectile: Dictionary = {}) -> void:
	var critical: bool = randf() < stats.get_stat("critical_chance")
	if abilities:
		# Primed, exposed or aloft foes take more; a weak point or a shot
		# loosed on the heartbeat is sure to crit.
		multiplier *= abilities.blow_bonus(enemy, projectile)
		if not critical and abilities.forces_crit(enemy, projectile):
			critical = true
	if enemy.exposed_left > 0.0:
		# A finisher on a reeling foe: a sure, crushing blow, and the end of
		# anything ordinary that is already badly hurt.
		enemy.exposed_left = 0.0
		critical = true
		multiplier *= FINISHER_DAMAGE
		# Finishers break a Court mask outright.
		if enemy.mask_left > 0:
			enemy.break_mask()
		if enemy.rank < Enemy.Rank.MINIBOSS and enemy.health.current < enemy.health.max_health * 0.3:
			multiplier = maxf(multiplier, enemy.health.current / maxf(stats.get_stat("physical_damage"), 1.0) * 2.0)
		DamageNumber.spawn_text(get_parent(), enemy.global_position + Vector2(0, -60), "FINISHER", Color(1.0, 0.6, 0.3), 17)
		Events.codex_event.emit("finishers", 1)
		HitSpark.spawn(get_parent(), enemy.global_position + Vector2(0, -16), Color(1.0, 0.7, 0.3), true)
		RingBurst.spawn(get_parent(), enemy.global_position + Vector2(0, -14), Color(1.0, 0.6, 0.3), 70.0)
		shake_camera(9.0)
		slow_motion(0.25, 0.1)
	var damage := stats.get_stat("physical_damage") * multiplier
	var codex_node: Node = get_parent().get_node_or_null("Codex")
	if codex_node and not enemy.practice_dummy:
		# The Hunter's Mark: well-studied prey takes a little more.
		damage *= codex_node.damage_bonus(enemy.enemy_id)
	if critical:
		damage *= stats.get_stat("critical_damage")
	if talents.has("berserker") and health.current < health.max_health * 0.35:
		damage *= 1.4
	if talents.has("executioner") and enemy.health.current < enemy.health.max_health * 0.3:
		damage *= 1.4
	var type := str(projectile.get("weapon_type", weapon_type))
	var origin := global_position if projectile.is_empty() else Vector2.INF
	var pierce := float(projectile.get("armor_pierce", 0.0))
	if trades:
		damage *= trades.damage_against(enemy, type)
		pierce = maxf(pierce, trades.armor_pierce())
	var dealt := enemy.take_damage(damage, knockback, critical, type, "", 0, origin, pierce)
	if dealt <= 0.0:
		return
	if not enemy.practice_dummy:
		struck.emit(enemy, dealt)
	# Elemental damage rides on top of the blow, against the monster's
	# weaknesses and resistances.
	for element in Elements.LIST:
		var extra := stats.get_stat(element + "_damage")
		if extra <= 0.0 or enemy.health.is_dead():
			continue
		extra *= multiplier * (stats.get_stat("critical_damage") if critical else 1.0)
		dealt += enemy.take_damage(extra, Vector2.ZERO, critical, type, element)
	if enemy.practice_dummy:
		_apply_weapon_status(enemy, damage, type)
		return
	Uniques.on_hit(self, enemy, damage)
	# The weight of the blow: hit-stop, a shove of the camera along the
	# blow, dust where it lands and a deeper sound, all scaled by how heavy
	# the weapon is, how hard the blow was, and whether it was the last.
	var weight: float = WEAPON_WEIGHT.get(type, 1.0)
	var away := global_position.direction_to(enemy.global_position)
	var killed := enemy.health.is_dead()
	if abilities:
		# Ability mastery counts the foes an ability struck and killed.
		abilities.note_hit(enemy, killed, projectile)
		abilities.after_blow(enemy, killed, projectile)
	var big_foe: bool = enemy.rank >= Enemy.Rank.MINIBOSS
	if critical:
		FeelFX.crit(enemy.global_position)
	else:
		# Sparks on the side it was struck from, at chest height.
		FeelFX.impact(enemy.global_position - away * 6.0 + Vector2(0, -16), away)
	if killed:
		FeelFX.kill_pop(enemy.global_position, str(Enemy.RANK_DATA[enemy.rank]["id"]), away)
		hit_stop(0.09 + (0.06 if big_foe else 0.0), true)
		shake_camera_toward(away, 2.5 * weight + (4.0 if big_foe else 0.0))
		Audio.play_note("hit", randf_range(0.58, 0.66), -2.0)
	elif critical or multiplier >= 1.5:
		hit_stop(0.065 * weight)
		shake_camera_toward(away, 2.0 * weight)
		Audio.play_note("hit", randf_range(0.74, 0.82), -3.0)
	elif state == State.ATTACK:
		hit_stop(0.028 * weight)
		if weight >= 1.3:
			shake_camera_toward(away, 1.2)
	if weight >= 1.3 or critical or killed:
		Gore.spray(get_parent(), enemy.global_position + Vector2(0, 10), "_dust", away, 4 if killed else 3, false)
	Events.damage_dealt.emit(mastery_key(), dealt)
	_apply_weapon_status(enemy, damage, type)
	var weapon := equipment.get_item("main_hand")
	var life_steal: float = stats.get_stat("life_steal") + (weapon.definition().get("life_steal", 0.0) if weapon else 0.0)
	if life_steal > 0.0:
		# Capped so one enormous hit cannot refill the health bar.
		health.heal(minf(dealt * life_steal, health.max_health * 0.05))


func _apply_weapon_status(enemy: Enemy, damage: float, type: String) -> void:
	var weapon := equipment.get_item("main_hand")
	var def: Dictionary = weapon.definition() if weapon else {}
	if weapon == null and fighting_bare() and styles.data().has("on_hit"):
		def = {"on_hit": styles.data()["on_hit"]}
	if def.has("on_hit"):
		var effect: Dictionary = def["on_hit"]
		var power: float = effect["power"] if effect["status"] == "chill" else effect["power"] * damage
		enemy.apply_status(effect["status"], effect["duration"], power, type)


## Uses a consumable from the bag. Returns "" on success or why it failed.
## The feature (Unlocks) an item's use belongs to, or "".
static func item_feature(item: Item) -> String:
	var definition := item.definition()
	var use: Dictionary = definition.get("use", {})
	if use.has("orb"):
		return "trinkets"
	if use.has("gate_key"):
		return "gates"
	if definition.has("boat"):
		return "boats"
	if definition.has("mount"):
		return "mounts"
	if item.id == "taming_treat":
		return "pets"
	if Crops.by_seed(item.id) != "" or item.id == "garden_hoe":
		return "farming"
	if definition.has("treasure_map"):
		return "treasure_maps"
	return ""


func remember_recipe_source(item_id: String, source: String) -> void:
	if not ItemDB.ITEMS.has(item_id) or source == "":
		return
	var known: Array = recipe_sources.get_or_add(item_id, [])
	if source in known or known.size() >= 3:
		return
	known.append(source)
	SaveGame.request_save()


func meal_replacement(item: Item) -> String:
	var course := ItemDB.course_of(item.id)
	if course == "":
		return ""
	var active: Dictionary = buffs.active.get("food_" + course, {})
	if active.is_empty() or active.get("item", "") == item.id:
		return ""
	var current_name := str(active.get("item_name", active["name"]))
	var current_effects := _short_food_effects(active.get("mods", {}))
	return "%s · Current: %s (%s) → New: %s (%s)" % [ItemDB.COURSE_NAMES[course], current_name,
		current_effects, item.display_name(), _short_food_effects(item.definition()["use"]["mods"], food_potency())]


static func _short_food_effects(mods: Dictionary, effect_scale: float = 1.0) -> String:
	var words: PackedStringArray = []
	for stat: String in mods:
		for kind: String in mods[stat]:
			words.append(ItemDB.describe_modifier({"stat": stat, "kind": kind, "value": float(mods[stat][kind]) * effect_scale}))
	return ", ".join(words) if not words.is_empty() else "no bonus"


func use_item(item: Item) -> String:
	var feature := item_feature(item)
	if feature != "" and not Unlocks.is_open(self, feature):
		return "%s opens at level %d." % [Unlocks.feature(feature)["name"], Unlocks.level_of(feature)]
	if item.id == "bedroll" and item in inventory.items:
		return sleep_rough()
	if item.definition().get("use", {}).has("orb") and item in inventory.items:
		# The least awakened trinket worn takes it.
		var lowest: Item = null
		for worn: Item in trinkets.worn().values():
			if worn.trinket_level < 3 and (lowest == null or worn.trinket_level < lowest.trinket_level):
				lowest = worn
		return trinkets.awaken(lowest) if lowest else "Wear a trinket that is not yet fully awakened."
	if item.definition().get("use", {}).has("gate_key") and item in inventory.items:
		var gates: Gates = get_parent().get_node_or_null("Gates")
		var problem := gates.use_key(str(item.definition()["use"]["gate_key"])) if gates else "Nothing happens."
		if problem == "":
			inventory.take(item.id, 1)
		return problem
	if item.definition().has("satchel") and item in inventory.items:
		return inventory.bind_satchel(item)
	if item.definition().has("boat") and item in inventory.items:
		return board_boat()
	if item.definition().has("mount") and item in inventory.items:
		if mount_id == item.definition()["mount"]:
			dismount()
			return ""
		return ride(item.definition()["mount"])
	if item.id == "taming_treat" and item in inventory.items and WildMounts.nearest(self):
		# A wild pony, horse, strider or elk close by: won over a treat at a time.
		return offer_treat(WildMounts.nearest(self))
	if item.id == "taming_treat" and item in inventory.items and pets:
		var problem := pets.tame(self)
		if problem == "":
			inventory.take(item.id, 1)
		return problem
	if item.id == "garden_hoe" and item in inventory.items and not is_dead():
		return get_parent().get_node("Buildings").hoe_plot(self)
	if Crops.by_seed(item.id) != "" and item in inventory.items:
		# Sow the nearest empty plot.
		var buildings: Buildings = get_parent().get_node("Buildings")
		var best: Dictionary = {}
		var best_distance := 90.0
		for record in buildings.records:
			if record["kind"] == "plot" and record.get("crop", "") == "" and record["where"] == "world":
				var distance := Vector2(record["x"], record["y"]).distance_to(global_position)
				if distance < best_distance:
					best_distance = distance
					best = record
		if best.is_empty():
			return "Stand by an empty farm plot to sow."
		return buildings.tend_plot(self, best, item.id)
	if item.definition().has("treasure_map") and item in inventory.items:
		var hunts: Node = get_parent().get_node_or_null("TreasureMaps")
		if hunts == null:
			return "This cannot be used here."
		var problem: String = hunts.read_map(self)
		if problem == "":
			inventory.take(item.id, 1)
		return problem
	if not is_dead() and item.is_placeable() and item in inventory.items:
		if swimming:
			return "You cannot build while swimming."
		Events.placement_requested.emit(item)
		return ""
	if is_dead() or not item.is_consumable() or not item in inventory.items:
		return "This cannot be used."
	var use: Dictionary = item.definition()["use"]
	var comparison := meal_replacement(item)
	if comparison != "":
		var key := item.id + comparison
		if _meal_confirm != key or Time.get_ticks_msec() > _meal_confirm_until:
			_meal_confirm = key
			_meal_confirm_until = Time.get_ticks_msec() + 5000
			return comparison + " · Use again to replace."
	_meal_confirm = ""
	if ItemDB.uses_potion_cooldown(item.id):
		if potion_cooldown_left > 0.0:
			return "Wait %.0fs before another potion." % ceilf(potion_cooldown_left)
		# The Alchemist's Bandolier, grown, has the next ready sooner.
		var wait := 5.0 if trades and trades.has_power("quick_draught") else 8.0
		potion_cooldown_left = wait * (0.67 if trinkets and trinkets.has_gift("alchemists_bandolier") else 1.0)
	var remedy: bool = _is_potion(item.id) or item.id.contains("salve") or item.id.contains("bandage")
	if use.has("heal"):
		var heal_share := float(use["heal"]) * (1.25 if remedy and trades and trades.has_power("living_remedy") else 1.0)
		health.heal(health.max_health * heal_share)
	if use.has("mana"):
		mana.current = minf(mana.current + mana.max_value * use["mana"], mana.max_value)
		mana.changed.emit(mana.current, mana.max_value)
	if use.has("stamina"):
		stamina.current = minf(stamina.current + stamina.max_value * use["stamina"], stamina.max_value)
		stamina.changed.emit(stamina.current, stamina.max_value)
	if use.has("buff"):
		var buff_id: String = use["buff"]
		var mods: Dictionary = use["mods"]
		var duration: float = use["duration"]
		var course := ItemDB.course_of(item.id)
		if course != "":
			# Food: one buff per course, made stronger and longer by the
			# eater's own cooking skill.
			buff_id = "food_" + course
			var skill := food_potency()
			duration *= 1.0 + (skill - 1.0) * 0.8
			var scaled := {}
			for stat: String in mods:
				scaled[stat] = {}
				for kind: String in mods[stat]:
					scaled[stat][kind] = float(mods[stat][kind]) * skill
			mods = scaled
			if trades and trades.has_power("feast_of_heroes"):
				duration *= 2.0
		if course == "" and trades:
			# An Alchemist's potions last longer, and a master's hit harder.
			duration *= 1.0 + trades.bonus("potion")
			if trades.has_power("elixir_mastery"):
				var stronger := {}
				for stat: String in mods:
					stronger[stat] = {}
					for kind: String in mods[stat]:
						stronger[stat][kind] = float(mods[stat][kind]) * 1.25
				mods = stronger
		buffs.add(buff_id, use["name"], duration, mods, item.icon(), course if course != "" else "potion")
		# Its picture, for putting it back after a load.
		buffs.active[buff_id]["icon_item"] = item.id
		if course != "":
			buffs.active[buff_id]["item"] = item.id
			buffs.active[buff_id]["item_name"] = item.display_name()
	# Food fills the stomach: a meal well, a handful of berries a little.
	# (Meal quality: raw food fills a little, a feast fills you up and keeps
	# you Sated; see Hunger.QUALITY.)
	if hunger:
		var quality := Hunger.quality_of(item)
		if quality != "":
			hunger.eat_meal(quality)
	# Food is seen being eaten: brought up to the mouth, two bites, lowered
	# (only when standing free; the meal counts either way).
	if Hotbar.is_food(item.id):
		_animator.play_eat(item)
	Events.codex_event.emit("meals" if int(item.definition().get("icon", 0)) == 48 else "potions", 1)
	# Leftovers and Double Dose now and then leave it in the bag.
	var spared := false
	if trades and ItemDB.course_of(item.id) != "" and trades.has_power("leftovers") and randf() < 0.2:
		spared = true
	elif trades and ItemDB.course_of(item.id) == "" and _is_potion(item.id) and trades.has_power("double_dose") and randf() < 1.0 / 6.0:
		spared = true
	if spared:
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -40), "Not used up", UITheme.GOOD, 12)
	else:
		inventory.take(item.id, 1)
	RingBurst.spawn(get_parent(), global_position + Vector2(0, -14), item.tint(), 50.0)
	return ""


## Potions, draughts, tonics and elixirs (for an Alchemist's Double Dose).
static func _is_potion(item_id: String) -> bool:
	for word: String in ["potion", "draught", "tonic", "elixir"]:
		if item_id.contains(word):
			return true
	return false


## How much more a meal does in this player's hands: +0.4% per level of
## cooking up to 100 (+40%), and less for each level past it (+64% at 250).
func food_potency() -> float:
	return 1.0 + Professions.effective(professions.level("cooking")) * 0.004 + (trades.bonus("potency") if trades else 0.0)


## Drinks a health potion if there is one (the quick-use key).
func quick_potion() -> void:
	for item in inventory.items:
		if item.id == Hotbar.QUICK_POTION:
			use_item(item)
			return


## Looks at the tile underfoot: how fast it lets the player go, and whether
## they are swimming.
func _read_ground() -> void:
	_on_road = false
	_uphill = Vector2.ZERO
	if _world == null:
		_world = get_parent().get_node_or_null("World")
	if flying and indoors:
		land()
	if flying:
		_ground_speed = FLIGHT_SPEED
		swimming = false
		deep_water = false
		return
	if _world == null or _world.generator == null or indoors:
		_ground_speed = 1.0
		swimming = false
		return
	var tile := _world.tile_type_at_position(global_position)
	_uphill = _world.generator.uphill_at(_world.world_to_cell(global_position))
	_on_road = tile in [TerrainTiles.Type.PATH, TerrainTiles.Type.TRACK, TerrainTiles.Type.FLAGSTONE] or (tile == TerrainTiles.Type.PLANK and _world.generator.on_road(_world.world_to_cell(global_position)))
	_ground_speed = TerrainTiles.speed(tile)
	if Atmosphere.weather in ["Rain", "Thunderstorm"] and tile in [TerrainTiles.Type.MUD, TerrainTiles.Type.BOG, TerrainTiles.Type.TAR, TerrainTiles.Type.DEAD_GRASS]:
		# Rain turns soft ground to mire.
		_ground_speed *= 0.8
	if mount_id != "":
		var steed: Dictionary = Mount.MOUNTS[mount_id]
		if TerrainTiles.is_water(tile) or indoors:
			dismount()
		else:
			if (steed.get("snow", false) and tile in [TerrainTiles.Type.SNOW, TerrainTiles.Type.FROSTPINE, TerrainTiles.Type.PEAK]) \
					or (steed.get("sand", false) and tile in [TerrainTiles.Type.SAND, TerrainTiles.Type.SALT]):
				_ground_speed = maxf(_ground_speed, 1.0)
			_ground_speed *= steed["speed"] * (1.0 + stable.speed_bonus())
	if boating:
		if TerrainTiles.is_water(tile):
			_ground_speed = BOAT_SPEED
			swimming = false
			deep_water = false
			return
		# Run aground: step out, and the boat goes back in the pack.
		boating = false
		Events.splash.emit(global_position)
	var was_swimming := swimming
	swimming = TerrainTiles.is_water(tile)
	# Winter: the water is ice underfoot, a little slippery-slow.
	if swimming and Seasons.frozen():
		swimming = false
		deep_water = false
		_ground_speed = 0.9
		return
	# Spring: the fords run high with snowmelt.
	if tile == TerrainTiles.Type.SHALLOW_WATER and Seasons.flooding():
		_ground_speed *= 0.75
	# The Tide Charm's Waterwalker: water is ground underfoot.
	if swimming and trinkets and trinkets.has_power("waterwalker"):
		swimming = false
		deep_water = false
		if not was_swimming:
			return
		Events.splash.emit(global_position)
		return
	deep_water = tile == TerrainTiles.Type.DEEP_WATER
	# Some races swim far better (or worse) than others; the cold-blooded
	# slow on snow.
	if swimming:
		_ground_speed *= float(RaceTraits.value(race(), "water", 1.0))
	elif tile in [TerrainTiles.Type.SNOW, TerrainTiles.Type.FROSTPINE, TerrainTiles.Type.PEAK]:
		_ground_speed *= float(RaceTraits.value(race(), "cold", 1.0))
	if swimming and trinkets and trinkets.has_gift("tide_charm"):
		_ground_speed = maxf(_ground_speed, 0.85)
	if swimming and buffs.has("tidestride"):
		# The Tidewalker's relic: water is no slower than land.
		_ground_speed = maxf(_ground_speed, 1.0)
	if swimming != was_swimming:
		Events.splash.emit(global_position)
	# The view stays at 2x on high ground too: a fractional zoom out
	# stretched the pixels unevenly.
	_height_zoom = 2.0


## How a slope underfoot changes the pace: up to 15% slower walking
## straight up it, up to 8% quicker walking straight down.
func _slope_pace(direction: Vector2) -> float:
	if _uphill == Vector2.ZERO or direction == Vector2.ZERO:
		return 1.0
	var along: float = direction.normalized().dot(_uphill)
	return 1.0 - 0.15 * along if along > 0.0 else 1.0 - 0.08 * along


## A safety net: if the player ever ends up inside a wall (a cave edge,
## say), put them on the nearest open floor.
func _unstick(delta: float) -> void:
	_unstick_left -= delta
	if _unstick_left > 0.0 or not indoors:
		return
	_unstick_left = 0.25
	var instances: Instances = get_parent().get_node_or_null("Instances")
	if instances == null or not instances.is_inside():
		return
	var room := instances.room
	var cell := Vector2i(((global_position - Room.ORIGIN) / TerrainTiles.TILE_SIZE).floor())
	if room.is_floor(cell):
		return
	var best := room.entry
	for candidate in room.cells:
		if room.is_floor(candidate) and (candidate - cell).length_squared() < (best - cell).length_squared():
			best = candidate
	global_position = room.cell_position(best)
	velocity = Vector2.ZERO


## The gatherable node closest to the player and in reach, or null.
func nearest_resource() -> ResourceNode:
	var best: ResourceNode = null
	var best_distance := ResourceNode.REACH
	for found: Variant in Nearby.around(get_tree(), &"resource_nodes", global_position, HOVER_GATHER):
		if not is_instance_valid(found):
			continue
		var node := found as ResourceNode
		if node == null or node.kind() == "fish" or node.is_queued_for_deletion():
			continue
		var distance: float = node.global_position.distance_to(global_position)
		if distance < best_distance:
			best_distance = distance
			best = node
	return best


## Chooses a class, for good. Returns "" on success or why it was refused.
func choose_class(id: String) -> String:
	if not HeroClasses.CLASSES.has(id) or id == "adventurer":
		return "Unknown class."
	if leveling.level < HeroClasses.CHOICE_LEVEL:
		return "Requires level %d." % HeroClasses.CHOICE_LEVEL
	if class_id != "adventurer":
		return "Your path is already chosen."
	class_id = id
	class_chosen_at = leveling.level
	class_level = maxi(class_level, 1)
	_apply_class()
	_on_equipment_changed()
	class_changed.emit()
	abilities.changed.emit()
	SaveGame.request_save()
	return ""


## Takes up a second class, for good. "" on success, or why not.
func choose_second_class(id: String) -> String:
	if class_id == "adventurer":
		return "Choose your first class first."
	if second_class != "":
		return "Your second path is already chosen."
	if leveling.level < HeroClasses.SECOND_CLASS_LEVEL:
		return "Requires level %d." % HeroClasses.SECOND_CLASS_LEVEL
	if not id in HeroClasses.CHOICES or id == class_id:
		return "Choose a class other than your own."
	second_class = id
	second_ranks.clear()
	_apply_class()
	_on_equipment_changed()
	Events.announcement.emit("SECOND CLASS: %s" % str(HeroClasses.CLASSES[id]["name"]).to_upper(), "Half its strengths, its weapons, its first abilities on your Class set, and a point for its tree.")
	class_changed.emit()
	abilities.changed.emit()
	SaveGame.request_save()
	return ""


## Class points earned so far: one per class level.
func class_points_total() -> int:
	if class_id == "adventurer":
		return 0
	return class_level


## Class experience, from abilities used and enemies defeated; class levels
## open the class's abilities and give a point for its passives.
func gain_class_xp(amount: int) -> void:
	if class_id == "adventurer" or class_level >= HeroClasses.MAX_CLASS_LEVEL or amount <= 0:
		return
	class_xp += amount
	var grew := false
	while class_level < HeroClasses.MAX_CLASS_LEVEL and class_xp >= HeroClasses.xp_to_next(class_level):
		class_xp -= HeroClasses.xp_to_next(class_level)
		class_level += 1
		grew = true
		var opened: PackedStringArray = []
		for entry: Array in HeroClasses.TREES.get(class_id, {}).get("abilities", []):
			if int(entry[1]) == class_level:
				opened.append(str(AbilityDB.ABILITIES[entry[0]]["name"]))
		Events.announcement.emit("CLASS LEVEL %d" % class_level, ("New class ability: %s" % ", ".join(opened)) if not opened.is_empty() else "+1 class point")
		RingBurst.spawn(get_parent(), global_position + Vector2(0, -14), Color(1.0, 0.8, 0.4), 70.0)
		Events.codex_event.emit("class_levels", 1)
	if class_level >= HeroClasses.MAX_CLASS_LEVEL:
		class_xp = 0
	if grew:
		_apply_class()
		abilities.changed.emit()
		class_changed.emit()
	SaveGame.request_save()


func _on_kill_class_xp(info: Dictionary) -> void:
	var rank_index: int = maxi(["normal", "elite", "champion", "miniboss", "boss"].find(str(info.get("rank", "normal"))), 0)
	gain_class_xp(HeroClasses.XP_KILL[rank_index])


## The kit of a new character's class: its weapon (in hand), armour (worn)
## and supplies. Kit entries: [item id, count, wear it].
func give_starter_kit() -> void:
	for entry: Array in HeroClasses.CLASSES.get(class_id, {}).get("kit", []):
		var id: String = entry[0]
		if not ItemDB.ITEMS.has(id):
			continue
		var data: Dictionary = ItemDB.ITEMS[id]
		var item: Item = LootGenerator.make_equipment(1, 0, id) if data.has("slot") else Item.create(id, int(entry[1]))
		var wear: bool = entry.size() > 2 and bool(entry[2])
		if wear and data.has("slot"):
			equipment.equip_directly(item)
		else:
			inventory.add(item)
	inventory.add(Item.create("bandage", 3))
	inventory.add(Item.create("torch", 4))


func class_points_free() -> int:
	var spent := 0
	for id: String in class_ranks:
		spent += class_ranks[id]
	return class_points_total() - spent


## Whether a class ability is open (by class level) or a passive learned.
func has_class_node(id: String) -> bool:
	var opens := HeroClasses.ability_level(class_id, id)
	if opens > 0:
		return class_level >= opens
	return class_ranks.get(id, 0) > 0


## Why a class tree node cannot be learned now, or "".
func class_node_problem(id: String) -> String:
	if class_id == "adventurer":
		return "Choose a class first."
	var tree: Dictionary = HeroClasses.TREES[class_id]
	for column: String in ["abilities", "passives"]:
		var entries: Array = tree[column]
		for index in entries.size():
			var entry: Array = entries[index]
			if entry[0] != id:
				continue
			if column == "abilities":
				return "Unlocked." if class_level >= int(entry[1]) else "Opens at class level %d." % int(entry[1])
			var max_rank: int = entry[2]
			if class_ranks.get(id, 0) >= max_rank:
				return "Fully learned."
			if index > 0 and not has_class_node(entries[index - 1][0]):
				return "Learn the one above first."
			if class_points_free() <= 0:
				return "No class points."
			return ""
	return "Not part of your class."


func learn_class_node(id: String) -> bool:
	if class_node_problem(id) != "":
		return false
	class_ranks[id] = class_ranks.get(id, 0) + 1
	_apply_class()
	abilities.changed.emit()
	class_changed.emit()
	SaveGame.request_save()
	return true


## Points for the second class's tree not yet spent: one when it is taken
## up and one more every HeroClasses.SECOND_POINT_LEVELS levels.
func second_points_free() -> int:
	if second_class == "":
		return 0
	var spent := 0
	for id: String in second_ranks:
		spent += int(second_ranks[id])
	return HeroClasses.second_points(leveling.level) - spent


## Why a passive of the second class's tree cannot be learned now, or "".
func second_node_problem(id: String) -> String:
	if second_class == "":
		return "Take up a second class first."
	var entries: Array = HeroClasses.TREES.get(second_class, {}).get("passives", [])
	for index in entries.size():
		var entry: Array = entries[index]
		if entry[0] != id:
			continue
		if int(second_ranks.get(id, 0)) >= int(entry[2]):
			return "Fully learned."
		if index > 0 and int(second_ranks.get(entries[index - 1][0], 0)) <= 0:
			return "Learn the one above first."
		if second_points_free() <= 0:
			return "No second class points. The next comes at level %d." % HeroClasses.next_second_point_level(leveling.level)
		return ""
	return "Not part of your second class."


func learn_second_node(id: String) -> bool:
	if second_node_problem(id) != "":
		return false
	second_ranks[id] = int(second_ranks.get(id, 0)) + 1
	_apply_class()
	class_changed.emit()
	SaveGame.request_save()
	return true


## A second class grows with your level: more of its abilities open on
## their schedule (its points are counted from the level, see above).
func _second_class_grew(level: int) -> void:
	if second_class == "":
		return
	var opened: PackedStringArray = []
	for id: String in HeroClasses.second_abilities(second_class, level):
		if HeroClasses.second_ability_level(second_class, id) == level and level > HeroClasses.SECOND_CLASS_LEVEL:
			opened.append(str(AbilityDB.ABILITIES[id]["name"]))
	if opened.is_empty():
		return
	Events.announcement.emit("SECOND CLASS: %s" % str(HeroClasses.CLASSES[second_class]["name"]).to_upper(), "New ability on your Class set: %s" % ", ".join(opened))
	abilities.changed.emit()
	class_changed.emit()


## Hurts the player. Returns whether the blow landed (false if it was
## dodged or the player cannot be hurt right now).
func take_damage(amount: float, source_position: Vector2, attacker_level: int = 1, element: String = "") -> bool:
	var blow := incoming_blow
	incoming_blow = {}
	if is_dead():
		return false
	# Struck while auto-running: stop, so you are never carried into a fight.
	auto_running = false
	if parry_left > 0.0 and _parry_covers(source_position):
		_parried(source_position)
		if SharedWorld.current:
			SharedWorld.current.credit_guard(source_position, amount)
		return false
	if blocking and _shield_covers(source_position) and _invulnerable_left <= 0.0:
		if _blocked(amount, source_position):
			if SharedWorld.current:
				SharedWorld.current.credit_guard(source_position, amount)
			return false
		# The guard broke under it: half the blow gets through.
		amount *= 0.5
	if _invulnerable_left > 0.0:
		if state == State.DODGE:
			_dodged()
			if talents.has("perfect_dodge"):
				buffs.add("perfect_dodge", "Perfect Dodge", 5.0, {"critical_chance": {"flat": 0.1}})
		return false
	if off_balance_left > 0.0:
		amount *= PARRY_MISS_DAMAGE
	if element != "":
		# Part of the blow is the attacker's element; resistance turns it away.
		amount *= 1.0 - Elements.ATTACK_SHARE * Elements.resistance(stats, element)
	amount = maxf(amount * (1.0 - stats.damage_reduction(attacker_level)) * stats.get_stat("damage_taken") * Difficulty.damage_to_player(), 1.0)
	amount = Uniques.on_hurt(self, amount)
	if abilities:
		# A stance may take the blow (Riposte, Soak Shield, Thorns, Last Stand).
		amount = abilities.guard_blow(amount, source_position)
		if amount <= 0.0:
			return false
	if talents.has("last_stand") and health.current < health.max_health * 0.3:
		amount *= 0.7
	since_hurt = 0.0
	if amount >= health.current and talents.has("unbreakable") and _unbreakable_left == 0.0:
		# The killing blow is turned into a near miss.
		_unbreakable_left = 120.0
		amount = health.current - 1.0
		_invulnerable_left = 2.0
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -40), "Unbreakable", UITheme.GOLD, 14)
	if trades:
		amount = trades.on_hurt(amount)
	var health_before := health.current
	HitSpark.spawn(get_parent(), global_position + Vector2(0, -16), Color(0.95, 0.3, 0.3))
	last_harm = element if element != "" else "blow"
	_log_harm(source_position, amount, element)
	var harmed := health.take_damage(amount)
	DamageNumber.spawn(get_parent(), global_position, amount, Color(0.95, 0.3, 0.3), false, health.max_health)
	if harmed > 0.0 and wounds:
		wounds.add_hit(harmed, health.max_health, blow, source_position, element)
	if health.is_dead():
		_die()
		return true
	if trades:
		trades.after_hurt(health_before)
	if harmed > 0.0:
		cancel_bow_draw()
		abilities.interrupt_windup()
		_practice_dummy = null
	_invulnerable_left = maxf(_invulnerable_left, hurt_invulnerability)
	if mount_id != "" and not Mount.MOUNTS[mount_id].get("steady", false) and not stable.steady():
		dismount()
	if state == State.GATHER:
		_stop_gathering()
	if state == State.MOVE:
		_animator.play_hurt()
	var resistance := stats.get_stat("knockback_resistance")
	velocity = source_position.direction_to(global_position) * 300.0 * (1.0 - resistance)
	return true


## Clears every ailment on the player (a Rewind's tier IV).
func cleanse() -> void:
	for id: String in _afflictions.keys():
		buffs.remove(id)
	_afflictions.clear()
	buffs.remove("chill")


## Statuses on the player now, for the effects drawn around them.
func active_statuses() -> Array:
	var ids: Array = _afflictions.keys()
	if buffs.active.has("chill"):
		ids.append("chill")
	return ids


## Inflicts a status on the player. Burn, poison, and bleed deal `power`
## damage per second; chill slows movement by `power` (0 to 1).
func apply_status(id: String, duration: float, power: float) -> void:
	if is_dead():
		return
	var info: Dictionary = ItemDB.STATUSES[id]
	if id == "chill":
		buffs.add("chill", "Chilled", duration, {"move_speed": {"percent": -minf(power, 0.8)}})
		return
	var current: Dictionary = _afflictions.get(id, {})
	_afflictions[id] = {"time": maxf(duration, current.get("time", 0.0)), "power": maxf(power, current.get("power", 0.0)), "tick": current.get("tick", 0.5)}
	buffs.add(id, info["name"], duration, {})


func _die() -> void:
	cancel_bow_draw()
	_practice_dummy = null
	if state == State.GATHER:
		_stop_gathering()
	state = State.DEAD
	velocity = Vector2.ZERO
	land()
	falling = false
	camera.offset = Vector2.ZERO
	_afflictions.clear()
	_hazard_statuses.clear()
	buffs.clear_all()
	_visual.modulate.a = 1.0
	_animator.play_death()
	var xp_lost := leveling.apply_death_penalty()
	died.emit(xp_lost)
	Events.player_died.emit(xp_lost)


## Burn, poison, and bleed tick here; they ignore armour and dodging.
func offer_hazard_status(id: String, duration: float, power: float) -> void:
	var current: Vector2 = _hazard_statuses.get(id, Vector2.ZERO)
	if power > current.x or (is_equal_approx(power, current.x) and duration > current.y):
		_hazard_statuses[id] = Vector2(power, duration)


func _process_afflictions(delta: float) -> void:
	for id: String in _hazard_statuses:
		var effect: Vector2 = _hazard_statuses[id]
		if effect.x >= float(_afflictions.get(id, {}).get("power", 0.0)):
			apply_status(id, effect.y, effect.x)
	_hazard_statuses.clear()
	for id: String in _afflictions.keys():
		var affliction: Dictionary = _afflictions[id]
		affliction["time"] -= delta
		affliction["tick"] -= delta
		if affliction["tick"] <= 0.0:
			affliction["tick"] += 0.5
			var amount: float = maxf(affliction["power"] * 0.5, 1.0)
			DamageNumber.spawn(get_parent(), global_position, amount, ItemDB.STATUSES[id]["color"], false, health.max_health)
			last_harm = id
			var ticked := health.take_damage(amount)
			if wounds:
				wounds.on_status_tick(id, ticked, health.max_health)
			since_hurt = 0.0
			if health.is_dead():
				_die()
				return
		if affliction["time"] <= 0.0:
			_afflictions.erase(id)


## Mounts a steed: `id` from Mount.MOUNTS, or "" for the best whistle in the bag.
func ride(id: String) -> String:
	if id == "":
		var best := 0.0
		for item in inventory.items:
			if item and item.definition().has("mount"):
				var speed: float = Mount.MOUNTS[item.definition()["mount"]]["speed"]
				if speed > best:
					best = speed
					id = item.definition()["mount"]
		if id == "":
			return "You have no mount. Buy a whistle from a merchant."
	if indoors or swimming or boating or is_dead() or state != State.MOVE:
		return "You cannot ride here."
	mount_id = id
	_mount.ride(id)
	stable.apply_riding(true)
	_visual.position.y = -Mount.seat(id, BodyFit.height_of(appearance))
	RingBurst.spawn(get_parent(), global_position, Color(0.9, 0.85, 0.7), 40.0)
	Events.codex_event.emit("mounts", 1)
	return ""


func dismount() -> void:
	if mount_id == "":
		return
	mount_id = ""
	_mount.put_away()
	stable.apply_riding(false)
	_visual.position.y = 0.0


## Puts the rowboat in the water beside the player and climbs in.
func board_boat() -> String:
	if boating:
		return "You are already afloat."
	if indoors or _world == null or is_dead() or state != State.MOVE:
		return "You cannot launch a boat here."
	var here := _world.world_to_cell(global_position)
	var best := Vector2i(999999, 0)
	for dy in range(-2, 3):
		for dx in range(-2, 3):
			var cell := here + Vector2i(dx, dy)
			if TerrainTiles.is_water(_world.generator.tile_type_at(cell)) and Vector2(cell - here).length() < Vector2(best - here).length():
				best = cell
	if best.x == 999999:
		return "Stand at the water's edge to launch the boat."
	global_position = _world.cell_to_world(best)
	boating = true
	swimming = false
	Events.splash.emit(global_position)
	Events.codex_event.emit("boats", 1)
	return ""


## Starts rising from the ground at full health. Call after moving the
## player to where they wake; rebirth_finished fires when they can move.
func begin_rebirth() -> void:
	state = State.REVIVING
	_restore_all()
	velocity = Vector2.ZERO
	_visual.modulate.a = 1.0
	_animator.play_rebirth()
	await _animator.rebirth_finished
	state = State.MOVE
	_invulnerable_left = 1.5
	rebirth_finished.emit()


## Whether the school of magic is what the hand holds.
func holding_magic() -> bool:
	return equipment.active_slot == "weapon_1" and magic_school != "" and equipment.working_tool == null


## Whether the hand fights with the combat style.
func fighting_bare() -> bool:
	return equipment.active_slot == "combat" and equipment.working_tool == null


## Brief immunity, for moves that vanish or step out of harm's way.
func _show_healing(amount: float) -> void:
	DamageNumber.spawn_heal(get_parent(), global_position, amount)


var _pickup_warning_until := 0


func pickup_full_feedback() -> void:
	var now := Time.get_ticks_msec()
	if now < _pickup_warning_until:
		return
	_pickup_warning_until = now + 1500
	Audio.play_note("ui_click", 0.65, -19.0)
	DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -20), "Inventory full", UITheme.BAD, 12)


func grant_invulnerability(seconds: float) -> void:
	_invulnerable_left = maxf(_invulnerable_left, seconds)


func race() -> String:
	return str(appearance.get("race", "human"))


## Why the next stage of a race path cannot be taken now, or "".
func evolution_blocked(path: int) -> String:
	if evolution_path != -1 and path != evolution_path:
		return "You have already taken another path."
	if evolution_stage >= 4:
		return "You have gone as far as this path goes."
	if not Unlocks.is_open(self, "evolution"):
		return "Defeat your first boss: a crypt's master or a world boss."
	var need := EvolutionDB.cost(race(), path, evolution_stage + 1)
	if leveling.level < int(need["level"]):
		return "Reach level %d." % need["level"]
	var codex: Node = get_parent().get_node_or_null("Codex")
	var bosses: int = int(codex.stats.get("bosses", 0)) if codex else 0
	if bosses < int(need["bosses"]):
		return "Beat %d world boss%s (%d so far)." % [need["bosses"], "" if int(need["bosses"]) == 1 else "es", bosses]
	for id: String in need["items"]:
		if inventory.count_of(id) < int(need["items"][id]):
			return "Bring %d %s." % [need["items"][id], ItemDB.ITEMS[id]["name"]]
	return ""


## Takes the next stage of a race path: gives up the offering, changes for
## good, and takes the new gifts. Returns "" or why not.
func evolve(path: int) -> String:
	var problem := evolution_blocked(path)
	if problem != "":
		return problem
	var need := EvolutionDB.cost(race(), path, evolution_stage + 1)
	for id: String in need["items"]:
		inventory.take(id, int(need["items"][id]))
	evolution_path = path
	evolution_stage += 1
	_apply_evolution()
	var data: Dictionary = EvolutionDB.paths(race())[path]
	# From the second stage the path may change how the character looks.
	if evolution_stage >= 2 and data.has("look"):
		set_appearance({"evolved": (data["look"] as Dictionary).duplicate()})
	Events.codex_event.emit("evolutions", 1)
	SaveGame.request_save()
	return ""


func _apply_evolution() -> void:
	stats.set_modifiers("evolution", EvolutionDB.mods(race(), evolution_path, evolution_stage))


## Takes up a school of magic (at the altar). Returns "" or why not.
func take_up_magic(school: String) -> String:
	if not MagicDB.SCHOOLS.has(school):
		return "No such magic."
	if not school in magic_schools:
		magic_schools.append(school)
	magic_school = school
	_on_equipment_changed()
	abilities.changed.emit()
	Events.codex_event.emit("magic", 1)
	SaveGame.request_save()
	return ""


func save_data() -> Dictionary:
	return {"evolution_path": evolution_path, "evolution_stage": evolution_stage, "magic_school": magic_school, "magic_schools": magic_schools.duplicate(), "class_id": class_id, "second_class": second_class, "second_ranks": second_ranks.duplicate(), "show_helmet": show_helmet, "class_chosen_at": class_chosen_at, "class_ranks": class_ranks.duplicate(), "class_level": class_level, "class_xp": class_xp, "appearance": appearance.duplicate(), "flight_unlocked": flight_unlocked, "pinned_recipe": pinned_recipe, "boss_rewards": boss_rewards.save_data(), "early_respec_used": early_respec_used, "favorite_recipes": favorite_recipes.duplicate(), "recipe_sources": recipe_sources.duplicate(true)}


## Lies down on a bedroll (the shared rest rules, Rest): by night you
## sleep till morning, wake with three quarters of your health and Well
## Rested, and this spot is where you wake if you fall; by day you rest a
## while. A monster near keeps you up.
func sleep_rough() -> String:
	var day_night := Rest.day_night_of(self)
	if day_night == null:
		return "You cannot sleep here."
	if indoors and not get_parent().get_node("Instances").room.has_meta("house"):
		return "Not here: it is too dangerous to sleep."
	if not day_night.is_night_outside():
		var why := Rest.rest_a_while(self, "bedroll")
		if why == "":
			Events.announcement.emit("RESTED", "You lie down a while on your bedroll and get up Well Rested. At night it sleeps you till morning.")
		return why
	var problem := Rest.sleep(self, "bedroll")
	if problem == "" and Rest.night_goes_on():
		Events.announcement.emit("RESTED", "You sleep a while and wake rested, but the night goes on in this world. If you fall, you wake here.")
	elif problem == "":
		Events.announcement.emit("MORNING", "You sleep under the stars and wake rested. If you fall, you wake here.")
	return problem


## How near a monster keeps you from sleeping.
const SLEEP_CLEAR := 560.0


## The monsters near enough to keep you awake, nearest first: only those
## that could come for you (Enemy.could_threaten).
func sleep_blockers() -> Array[Enemy]:
	var near: Array[Enemy] = []
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy and not enemy.is_wild() and enemy.could_threaten() and enemy.global_position.distance_to(global_position) < SLEEP_CLEAR:
			near.append(enemy)
	near.sort_custom(func(a: Enemy, b: Enemy) -> bool: return a.global_position.distance_squared_to(global_position) < b.global_position.distance_squared_to(global_position))
	return near


## Outlines the monsters keeping you awake in red, with a word over each,
## and says why you cannot sleep.
func warn_sleep_blockers(blockers: Array[Enemy]) -> String:
	for enemy: Enemy in blockers:
		enemy.warn_outline(4.0)
		DamageNumber.spawn_text(get_parent(), enemy.global_position + Vector2(0, -56), "Keeping you awake", UITheme.ON_WORLD_BAD, 12)
	var nearest := blockers[0]
	var tiles := roundi(nearest.global_position.distance_to(global_position) / TerrainTiles.TILE_SIZE)
	var way := MagicMenu._compass(nearest.global_position - global_position)
	if blockers.size() == 1:
		return "You cannot sleep with a monster near: the %s outlined in red, %d tiles to the %s." % [nearest.display_name, tiles, way]
	return "You cannot sleep with monsters near: %d of them, outlined in red. The nearest is %d tiles to the %s." % [blockers.size(), tiles, way]


## Notes a blow for the death recap: who struck it (the monster nearest
## to where it came from), how hard, and with what.
func _log_harm(source_position: Vector2, amount: float, element: String) -> void:
	var who := "Something unseen"
	var best := 90.0
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy == null:
			continue
		var distance := enemy.global_position.distance_to(source_position)
		if distance < best:
			best = distance
			who = ("Lv %d %s%s" % [enemy.level, Enemy.RANK_DATA[enemy.rank]["title"], enemy.display_name])
	if best >= 90.0 and element != "":
		who = element.capitalize()
	harm_log.append([Time.get_ticks_msec() / 1000.0, who, amount, element])
	if harm_log.size() > 12:
		harm_log.pop_front()


## How the player died, in a few lines: the last blows, who dealt the most
## in the last ten seconds and how much was taken in all.
func death_recap() -> String:
	if harm_log.is_empty():
		return ""
	var now: float = harm_log.back()[0]
	var recent := harm_log.filter(func(entry: Array) -> bool: return now - float(entry[0]) <= 10.0)
	var total := 0.0
	var by_who := {}
	for entry: Array in recent:
		total += float(entry[2])
		by_who[entry[1]] = float(by_who.get(entry[1], 0.0)) + float(entry[2])
	var worst := ""
	for who: String in by_who:
		if worst == "" or float(by_who[who]) > float(by_who[worst]):
			worst = who
	var blows: PackedStringArray = []
	for entry: Array in harm_log.slice(maxi(harm_log.size() - 4, 0)):
		blows.append("%s %d%s" % [entry[1], roundi(float(entry[2])), " (%s)" % entry[3] if str(entry[3]) != "" else ""])
	var last: Array = harm_log.back()
	return "Slain by %s.  %d damage taken in the last 10 s, most of it from %s.\nLast blows: %s" % [last[1], roundi(total), worst, ",  ".join(blows)]


## What stops the player on foot: walls, and cliff faces unless a
## Wayfarer's Anklet has made a Mountain Goat of them.
func _update_ground_mask() -> void:
	if flying:
		return
	collision_mask = TerrainTiles.WALL_COLLISION | (0 if trinkets and trinkets.has_power("mountain_goat") else TerrainTiles.CLIFF_COLLISION)


## Takes to the air, or lands. Flight is won in the Trial of Panic.
func toggle_flight() -> void:
	if not flight_unlocked:
		return
	if flying:
		land()
		return
	if indoors or is_dead():
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -50), "No room to fly here", UITheme.BAD, 13)
		return
	if mount_id != "":
		dismount()
	flying = true
	# Over the land: nothing on the ground stops you.
	collision_mask = 0
	Audio.play("flutter", -4.0)
	RingBurst.spawn(get_parent(), global_position, Color(0.95, 0.92, 0.8), 36.0)
	apply_look()


func land() -> void:
	if not flying:
		return
	flying = false
	_update_ground_mask()
	_visual.position.y = -Mount.seat(mount_id, BodyFit.height_of(appearance)) if mount_id != "" else 0.0
	Audio.play("flutter", -8.0)
	apply_look()


## Whether the wings of flight show now (a setting: only while flying,
## always, or never).
func wings_shown() -> bool:
	if not flight_unlocked:
		return false
	match GameSettings.wing_display:
		"always":
			return true
		"never":
			return false
	return flying


## Redraws the player in their appearance, with the wings of flight when shown.
## Wings shown or hidden by the settings.
## The name chosen at creation, over the player's head like a villager's
## (Settings can hide it). Older worlds have none until one is given.
var hero_name := ""
var _nameplate: Label
## The worn title (Codex.title), over the name in its tier's colour
## (Settings can hide it too).
var _titleplate: Label


func _make_nameplate() -> void:
	hero_name = str(SaveGame.get_section("meta").get("hero_name", ""))
	_nameplate = Label.new()
	_nameplate.name = "Nameplate"
	_nameplate.add_theme_font_override("font", UITheme.bold())
	_nameplate.add_theme_font_size_override("font_size", 15)
	_nameplate.add_theme_color_override("font_color", Color("f4ead0"))
	_nameplate.add_theme_color_override("font_outline_color", Color(0.02, 0.02, 0.05))
	_nameplate.add_theme_constant_override("outline_size", 4)
	_nameplate.scale = Vector2.ONE / 2.0
	_nameplate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# On the player, not the figure: the figure is mirrored to face left.
	_nameplate.z_index = 6
	add_child(_nameplate)
	_titleplate = Label.new()
	_titleplate.name = "Titleplate"
	_titleplate.add_theme_font_override("font", UITheme.bold())
	_titleplate.add_theme_font_size_override("font_size", 13)
	_titleplate.add_theme_constant_override("outline_size", 4)
	_titleplate.scale = Vector2.ONE / 2.0
	_titleplate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_titleplate.z_index = 6
	add_child(_titleplate)
	refresh_nameplate()


func set_hero_name(new_name: String) -> void:
	hero_name = new_name.strip_edges().left(24)
	SaveGame.set_meta_value("hero_name", hero_name)
	refresh_nameplate()


## How high the name floats: over the ego crown when there is one.
func _name_height() -> float:
	if ego != null and ego.tier_index() >= 1:
		return 64.0 + ego.value * 0.18
	return 60.0


func refresh_nameplate() -> void:
	if _nameplate == null:
		return
	_nameplate.text = hero_name
	_nameplate.visible = hero_name != "" and GameSettings.show_own_name
	_nameplate.reset_size()
	_nameplate.position = Vector2(roundf(-_nameplate.size.x / 4.0), -_name_height())
	if _titleplate == null:
		return
	var worn := worn_title()
	_titleplate.text = worn
	_titleplate.visible = worn != "" and GameSettings.show_own_title
	if not _titleplate.visible:
		return
	# The tier's colour, as on the hub, with an outline of the same colour gone dark.
	var tint := TitleBook.tier_color(int(TitleBook.find(worn).get("tier", 0))).lerp(Color.WHITE, 0.25)
	_titleplate.add_theme_color_override("font_color", tint)
	_titleplate.add_theme_color_override("font_outline_color", tint.darkened(0.85))
	_titleplate.reset_size()
	# Just over the name, or in its place when the name is hidden.
	var top := -_name_height()
	if _nameplate.visible:
		top = roundf(_nameplate.position.y - _titleplate.size.y / 2.0 + 2.0)
	_titleplate.position = Vector2(roundf(-_titleplate.size.x / 4.0), top)


## The title worn now ("" for none).
func worn_title() -> String:
	var codex: Node = get_parent().get_node_or_null("Codex") if get_parent() else null
	return str(codex.title).strip_edges() if codex else ""


func _on_settings_changed() -> void:
	refresh_nameplate()
	if flight_unlocked:
		apply_look()


func apply_look() -> void:
	var look := appearance.duplicate()
	look["flight_wings"] = wings_shown()
	_animator.apply_appearance(look)


## Changes how the player looks and redraws them.
func set_appearance(changes: Dictionary) -> void:
	appearance.merge(changes, true)
	apply_look()
	stats.set_modifiers("race", Appearance.race_mods(appearance))
	SaveGame.request_save()


func load_data(data: Dictionary) -> void:
	boss_rewards.load_data(data.get("boss_rewards", {}))
	early_respec_used = bool(data.get("early_respec_used", false))
	favorite_recipes.clear()
	for favorite: Variant in data.get("favorite_recipes", []):
		if not RecipeDB.find(str(favorite)).is_empty() and not str(favorite) in favorite_recipes and favorite_recipes.size() < 8:
			favorite_recipes.append(str(favorite))
	recipe_sources = data.get("recipe_sources", {}).duplicate(true)
	flight_unlocked = bool(data.get("flight_unlocked", false))
	pinned_recipe = str(data.get("pinned_recipe", ""))
	class_id = str(data.get("class_id", class_id))
	second_class = str(data.get("second_class", ""))
	# Ranks in the second class's tree; anything not in it is dropped.
	second_ranks.clear()
	var saved_second: Variant = data.get("second_ranks", {})
	if saved_second is Dictionary and HeroClasses.TREES.has(second_class):
		for entry: Array in HeroClasses.TREES[second_class]["passives"]:
			var rank := int(saved_second.get(entry[0], 0))
			if rank > 0:
				second_ranks[entry[0]] = mini(rank, int(entry[2]))
	magic_school = str(data.get("magic_school", ""))
	if not MagicDB.SCHOOLS.has(magic_school):
		magic_school = ""
	magic_schools.clear()
	for school: Variant in data.get("magic_schools", []):
		if MagicDB.SCHOOLS.has(str(school)):
			magic_schools.append(str(school))
	evolution_path = clampi(int(data.get("evolution_path", -1)), -1, 2)
	evolution_stage = clampi(int(data.get("evolution_stage", 0)), 0, 4) if evolution_path != -1 else 0
	class_chosen_at = int(data.get("class_chosen_at", HeroClasses.CHOICE_LEVEL))
	var saved_ranks: Variant = data.get("class_ranks", {})
	class_ranks.clear()
	if saved_ranks is Dictionary:
		for id: String in saved_ranks:
			class_ranks[id] = int(saved_ranks[id])
	# Abilities now open by class level: points once spent on them come back.
	for id: String in class_ranks.keys():
		if HeroClasses.ability_level(class_id, id) > 0 or AbilityDB.is_class_ability(id):
			class_ranks.erase(id)
	class_level = int(data.get("class_level", 0))
	class_xp = int(data.get("class_xp", 0))
	if class_id != "adventurer" and class_level <= 0:
		# Chosen before class levels: a class level for every few levels since.
		var now := leveling.level if leveling != null else class_chosen_at
		@warning_ignore("integer_division")
		class_level = clampi(1 + maxi(now - class_chosen_at, 0) / 3, 1, HeroClasses.MAX_CLASS_LEVEL)
	show_helmet = bool(data.get("show_helmet", true))
	var saved_look: Variant = data.get("appearance", SaveGame.get_section("meta").get("appearance", {}))
	if saved_look is Dictionary:
		appearance = Appearance.DEFAULT.duplicate()
		appearance.merge(saved_look, true)
	# Saves from before evolution looks were kept apart: the path's look
	# is put back on, where the race's design can no longer hide it.
	if evolution_path >= 0 and evolution_stage >= 2 and not appearance.has("evolved"):
		var all_paths := EvolutionDB.paths(race())
		if evolution_path < all_paths.size() and (all_paths[evolution_path] as Dictionary).has("look"):
			appearance["evolved"] = (all_paths[evolution_path]["look"] as Dictionary).duplicate()
	if is_node_ready():
		apply_look()
		stats.set_modifiers("race", Appearance.race_mods(appearance))
		_apply_evolution()


## Walking on by itself (the auto-run key).
var auto_running := false


func _process_move(delta: float, allow_actions: bool = true) -> void:
	if ChatBox.typing:
		# Words, not steps: the keys are typing a message.
		velocity = velocity.move_toward(Vector2.ZERO, acceleration * delta)
		cancel_bow_draw()
		return
	var input := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	# Auto-run: on with its key, it keeps you walking the way you last
	# faced; any steering, a menu, or the key again stops it.
	if InputMap.has_action("auto_run") and Input.is_action_just_pressed("auto_run"):
		auto_running = not auto_running and facing != Vector2.ZERO
	if auto_running:
		if input != Vector2.ZERO or is_dead() or get_tree().paused:
			auto_running = false
		else:
			input = facing.normalized()
	if falling:
		# The Trial of Panic: the fall carries you down; you can only lean.
		velocity = Vector2(input.x * 260.0, FALL_SPEED)
		return
	if allow_actions and Input.is_action_just_pressed("toggle_flight"):
		toggle_flight()
	if input != Vector2.ZERO and allow_actions:
		facing = input.normalized()
		_face_visual(input.x)
	if GameSettings.sprint_mode == "hold":
		# Hold to sprint: only while the key is down.
		sprinting = Input.is_action_pressed("sprint") and stamina.current >= 1.0
	elif Input.is_action_just_pressed("sprint"):
		sprinting = not sprinting
		sprint_toggled.emit(sprinting)
	var pace := 1.0
	if sprinting and input != Vector2.ZERO and not swimming and mount_id == "" and parry_left == 0.0:
		# Out of breath: drop back to a walk until stamina returns.
		if stamina.current < 1.0:
			sprinting = false
			if GameSettings.sprint_mode == "toggle":
				sprint_toggled.emit(false)
		else:
			stamina.spend(SPRINT_STAMINA * stats.get_stat("stamina_cost_multiplier") * (0.8 if _on_road else 1.0) * delta)
			if GameSettings.low_stamina_sound and not _sprint_warned and stamina.current <= stamina.max_value * 0.15:
				_sprint_warned = true
				Audio.play_note("ui_click", 0.8, -18.0)
			pace = SPRINT_SPEED
	if blocking:
		pace = BLOCK_SPEED
		sprinting = false
	velocity = velocity.move_toward(input * stats.get_stat("move_speed") * _ground_speed * pace * _slope_pace(input), acceleration * delta)
	if deep_water:
		# Both hands are busy keeping afloat.
		return

	if parry_left > 0.0:
		velocity *= 0.3
	elif off_balance_left > 0.0:
		velocity *= 0.5
	if not allow_actions:
		return
	# Ctrl with an ability key only shows the ability, so it keeps you mounted.
	var ability_pressed: bool = Input.is_action_just_pressed("ability_1") or Input.is_action_just_pressed("ability_2") \
			or Input.is_action_just_pressed("ability_3") or Input.is_action_just_pressed("ability_4")
	# The click that set something down is the builder's alone.
	var click_free := _click_free()
	if mount_id != "" and ((click_free and (Input.is_action_just_pressed("attack") or Input.is_action_just_pressed("interact") or Input.is_action_just_pressed("parry"))) \
			or (ability_pressed and not abilities.previewing())):
		dismount()
	if Input.is_action_just_pressed("mount"):
		if mount_id != "":
			dismount()
		else:
			var problem := ride("")
			if problem != "":
				DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -50), problem, UITheme.BAD, 13)
	_update_hover()
	_clear_stale_hud_hover()
	if Input.is_action_just_pressed("dodge") and _dodge_cooldown_left == 0.0 and (not swimming or buffs.has("tidestride")):
		_try_dodge()
	elif abilities.try_use_pressed():
		pass
	elif Input.is_action_just_pressed("quick_use"):
		var problem := hotbar.use_quick()
		if problem != "":
			DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -50), problem, UITheme.BAD, 13)
	elif Input.is_action_just_pressed("interact") and click_free and _try_interact(not Input.is_action_just_pressed("parry")):
		pass
	elif Input.is_action_just_pressed("parry") and click_free and not placing and not swimming and held_shield() != null and mount_id == "" and _block_cooldown == 0.0:
		_start_block()
	elif Input.is_action_just_pressed("parry") and click_free and _parry_cooldown == 0.0 and not placing and not swimming and held_shield() == null:
		_start_parry()
	elif Input.is_action_just_pressed("recall_home"):
		Events.recall_requested.emit()
	elif Input.is_action_just_pressed("attack") and click_free and not placing and (TouchControls.active or not HudMenuButton.hovered) and _try_work():
		cancel_bow_draw()
	elif weapon_type == "bows" and click_free:
		_bow_input(delta)
	elif Input.is_action_pressed("attack") and click_free and _attack_cooldown_left == 0.0 and not placing and (TouchControls.active or not HudMenuButton.hovered) and not blocking:
		attack(aim_direction())


func _notification(what: int) -> void:
	if what == NOTIFICATION_PAUSED or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		cancel_bow_draw()
		Input.action_release("attack")


func cancel_bow_draw() -> void:
	_bow_draw_weapon = null
	_bow_draw_time = 0.0
	_bow_release_aim = Vector2.ZERO


func keep_bow_release_aim(direction: Vector2) -> void:
	if _bow_draw_weapon != null:
		_bow_release_aim = direction.normalized()


func bow_draw_share() -> float:
	return clampf(_bow_draw_time / BOW_DRAW_SECONDS, 0.0, 1.0)


func _bow_input(delta: float) -> void:
	var weapon := equipment.weapon()
	if weapon == null or placing or blocking or parry_left > 0.0 or (not TouchControls.active and HudMenuButton.hovered):
		cancel_bow_draw()
		return
	if _bow_draw_weapon != null and weapon != _bow_draw_weapon:
		cancel_bow_draw()
	if _bow_draw_weapon != null and not Input.is_action_pressed("attack"):
		var fully_drawn: bool = bow_draw_share() >= 1.0
		var direction := _bow_release_aim if _bow_release_aim != Vector2.ZERO else aim_direction()
		cancel_bow_draw()
		attack(direction, fully_drawn)
	elif _bow_draw_weapon != null:
		_bow_draw_time = minf(BOW_DRAW_SECONDS, _bow_draw_time + delta)
		face(aim_direction())
	elif _attack_cooldown_left == 0.0 and Input.is_action_just_pressed("attack"):
		_bow_draw_weapon = weapon
		_bow_draw_time = delta


## The shield worn in the off hand, if any (not while both hands hold a
## weapon).
func held_shield() -> Item:
	var item := equipment.get_item("off_hand")
	if item == null or not item.definition().has("armor"):
		return null
	var weapon := equipment.in_hand()
	if weapon and weapon.definition().get("two_handed", false):
		return null
	return item


## Raises the shield toward the mouse. Its first moment is a parry.
func _start_block() -> void:
	blocking = true
	block_direction = aim_direction()
	if _parry_cooldown == 0.0:
		parry_left = PARRY_WINDOW * 0.8
		_parry_armed = false
		_parry_cooldown = PARRY_COOLDOWN
	if _guard == null:
		_guard = ShieldGuard.new()
		add_child(_guard)
	_guard.dress(held_shield())
	_guard.direction = block_direction
	_guard.visible = true
	_animator.set_guarding(true)
	Audio.play("swing", -12.0, 0.1)


## Keeps the shield up and turned toward the mouse while the button is
## held, and lowers it when it is let go or anything else takes over.
func _hold_block() -> void:
	if not Input.is_action_pressed("parry") or state != State.MOVE or held_shield() == null or mount_id != "" or swimming or is_dead():
		_end_block()
		return
	block_direction = aim_direction()
	_guard.direction = block_direction
	if absf(block_direction.x) > 0.1:
		_face_visual(block_direction.x)


func _end_block() -> void:
	blocking = false
	if _guard:
		_guard.visible = false
	_animator.set_guarding(false)


## Whether a blow from this place meets the raised shield.
func _shield_covers(source_position: Vector2) -> bool:
	var toward := global_position.direction_to(source_position)
	return toward == Vector2.ZERO or toward.dot(block_direction) >= BLOCK_ARC


## A blow on the raised shield: it stops it for stamina. Returns false if
## the stamina ran out and the guard broke instead.
func _blocked(amount: float, source_position: Vector2) -> bool:
	var pressure := clampf(amount * Difficulty.damage_to_player() / maxf(health.max_health, 1.0), 0.0, 1.25)
	var cost := maxf(2.0, stamina.max_value * pressure * (0.17 + 0.28 * pressure)) * stats.get_stat("stamina_cost_multiplier")
	if not stamina.spend(cost):
		_end_block()
		_block_cooldown = 1.2
		stamina.current = 0.0
		stamina.changed.emit(stamina.current, stamina.max_value)
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -46), "Guard broken", UITheme.BAD, 14)
		Audio.play("hit", -2.0, 0.05)
		shake_camera(5.0)
		return false
	_guard.flash()
	HitSpark.spawn(get_parent(), global_position + block_direction * 14.0 + Vector2(0, -16), Color(0.85, 0.92, 1.0), false)
	DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -44), "Blocked", Color(0.8, 0.9, 1.0), 12)
	Audio.play("mine", -4.0, 0.12)
	velocity += source_position.direction_to(global_position) * 90.0
	shake_camera(1.5)
	Events.codex_event.emit("blocks", 1)
	return true


func _start_parry() -> void:
	if not stamina.spend(PARRY_STAMINA * stats.get_stat("stamina_cost_multiplier")):
		return
	parry_left = PARRY_WINDOW
	_parry_armed = true
	_parry_cooldown = PARRY_COOLDOWN
	var direction := aim_direction()
	parry_direction = direction
	face(direction)
	_animator.play_attack(0.22, false)
	show_slash(direction, 38.0, 150.0, 0.2, Color(1.0, 0.95, 0.7))


## Whether a blow from this place meets the parry: a raised shield's way,
## or the way the parry was aimed.
func _parry_covers(source_position: Vector2) -> bool:
	var toward := global_position.direction_to(source_position)
	var way := block_direction if blocking else parry_direction
	return toward == Vector2.ZERO or toward.dot(way) >= PARRY_ARC


## A bare parry that caught nothing: you stumble, slowed and open.
func _parry_missed() -> void:
	_parry_armed = false
	off_balance_left = PARRY_MISS_SECONDS
	DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -46), "Off balance", UITheme.DIM, 12)


## A blow caught in the parry window: no damage, and the attacker reels.
func _parried(source_position: Vector2) -> void:
	parry_left = 0.0
	_parry_armed = false
	_keep_combo()
	_parry_cooldown = PARRY_CHAIN_COOLDOWN
	stamina.current = minf(stamina.current + PARRY_STAMINA, stamina.max_value)
	var attacker: Enemy = null
	var best := 170.0
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy and not enemy.health.is_dead():
			var distance := enemy.global_position.distance_to(source_position) + enemy.global_position.distance_to(global_position) * 0.5
			if distance < best:
				best = distance
				attacker = enemy
	if attacker:
		attacker.expose(EXPOSE_SECONDS)
	HitSpark.spawn(get_parent(), global_position + facing * 16.0 + Vector2(0, -16), Color(1.0, 0.95, 0.6), true)
	RingBurst.spawn(get_parent(), global_position + Vector2(0, -14), Color(1.0, 0.9, 0.5), 50.0)
	DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -46), "Parry!", UITheme.GOLD, 15)
	Events.codex_event.emit("parries", 1)
	Audio.play("hit", -2.0, 0.0)
	shake_camera(4.0)
	slow_motion(0.35, 0.12)


var _hit_stop_ready := 0.0
## How heavy each kind of weapon feels when it lands (hit-stop and shake).
const WEAPON_WEIGHT := {"greatswords": 1.45, "axes": 1.3, "spears": 1.1, "swords": 1.0, "unarmed": 0.85, "daggers": 0.75, "bows": 0.6, "staves": 0.6}


## A very short freeze of the whole game when a blow lands. Light blows
## wait their turn; `force` (a kill) always lands.
func hit_stop(seconds: float, force: bool = false) -> void:
	var now := Time.get_ticks_msec() / 1000.0
	if (now < _hit_stop_ready and not force) or Engine.time_scale < 1.0 or time_held:
		return
	_hit_stop_ready = now + 0.08
	slow_motion(0.06, clampf(seconds, 0.015, 0.16))


## The camera shoved along a blow and settling back, sharply then softly
## (quadratic decay), with a little sideways jitter.
func shake_camera_toward(direction: Vector2, strength: float) -> void:
	if not GameSettings.screen_shake or GameSettings.shake_strength <= 0.01 or direction == Vector2.ZERO:
		return
	strength = minf(strength * GameSettings.shake_strength, 8.0)
	var tween := _new_shake()
	var side := direction.orthogonal()
	for i in 6:
		var fall := pow(1.0 - i / 6.0, 2.0)
		var push := direction * strength * fall * (1.0 if i % 2 == 0 else -0.45) + side * randf_range(-0.4, 0.4) * strength * fall
		tween.tween_property(camera, "offset", push.round(), 0.03)
	tween.tween_property(camera, "offset", Vector2.ZERO, 0.04)


## The camera's one shake: a new shake stops the one before it.
var _shake_tween: Tween


func _new_shake() -> Tween:
	if _shake_tween and _shake_tween.is_valid():
		_shake_tween.kill()
	_shake_tween = create_tween().set_ignore_time_scale(true)
	return _shake_tween


## The newest slow-down; only it may set time back to normal.
var _slow_token := 0
## A cinematic (a death, a boss's entrance or fall) is running time at its
## own pace: hit-stops and slow-downs leave the clock to it.
static var time_held := false


## Briefly slows the whole game for weight on a big moment. When it ends,
## time goes back to normal only if nothing else has changed it meanwhile
## (a boss's killing-blow slow motion is never cut short by a hit-stop).
func slow_motion(time_scale: float, seconds: float) -> void:
	_slow_token += 1
	var token := _slow_token
	Engine.time_scale = time_scale
	get_tree().create_timer(seconds, true, false, true).timeout.connect(func() -> void:
		if token == _slow_token and is_equal_approx(Engine.time_scale, time_scale) and not time_held:
			Engine.time_scale = 1.0)


func _try_dodge() -> void:
	var cost := dodge_stamina_cost * stats.get_stat("stamina_cost_multiplier")
	if not stamina.spend(cost):
		return
	_dodge_direction = facing
	var start := global_position
	Gore.spray(get_parent(), global_position + Vector2(0, 14), "_dust", -facing, 7, false)
	get_tree().create_timer(dodge_duration).timeout.connect(func() -> void:
		if is_instance_valid(self):
			Uniques.on_dodge(self, start, global_position)
	)
	state = State.DODGE
	_state_time_left = dodge_duration
	_dodge_cooldown_left = dodge_cooldown * stats.get_stat("dodge_cooldown") / stats.get_stat("dodge_efficiency")
	# Quickstep Spurs' Phase Step: untouchable twice as long.
	_invulnerable_left = maxf(_invulnerable_left, dodge_duration * (2.0 if trinkets and trinkets.has_power("phase_step") else 1.0))
	Events.codex_event.emit("dashes", 1)


## Feedback for a blow that a dodge's untouchable moment turned away: a
## pale "Dodged" over the player (at most once a second), a white flash and
## a short ring, so a well-timed roll reads as clearly as a hit.
var _dodged_shown_at := -10.0
var _dodge_flash := 0.0


func _dodged() -> void:
	_keep_combo()
	_dodge_flash = 0.18
	dodged_attack.emit()
	var now := Time.get_ticks_msec() / 1000.0
	if now - _dodged_shown_at < 1.0:
		return
	_dodged_shown_at = now
	DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -44), "Dodged", Color(0.75, 0.9, 1.0), 13)
	HitSpark.spawn(get_parent(), global_position + Vector2(0, -16), Color(0.7, 0.88, 1.0))
	Audio.play("swing", -10.0, 0.25)


func _keep_combo() -> void:
	if _combo_count > 0 and _combo_left > 0.0:
		_combo_left = maxf(_combo_left, COMBO_DEFENSE_GRACE)


## While the player cannot be hurt they are see-through; during a dodge
## they also take a cool tint so the safe window can be read at a glance,
## and they flash white the moment a dodge turns a blow away.
func _show_invulnerable(delta: float) -> void:
	_dodge_flash = maxf(_dodge_flash - delta, 0.0)
	if _dodge_flash > 0.0:
		_visual.modulate = Color(2.2, 2.2, 2.4, 0.9)
	elif _invulnerable_left > 0.0:
		_visual.modulate = Color(0.78, 0.9, 1.25, 0.55) if state == State.DODGE else Color(1, 1, 1, 0.45)
	else:
		_visual.modulate = Color.WHITE


## A rush in a direction that cannot be hit, for relic powers.
func surge(direction: Vector2, speed: float, seconds: float) -> void:
	if is_dead():
		return
	_dodge_direction = direction.normalized() if direction != Vector2.ZERO else Vector2.RIGHT
	state = State.DODGE
	_state_time_left = seconds
	_invulnerable_left = maxf(_invulnerable_left, seconds)
	velocity = _dodge_direction * speed
	_surge_speed = speed


func _apply_stats() -> void:
	health.set_max_health(stats.get_stat("max_health"))
	stamina.set_max(stats.get_stat("max_stamina"))
	stamina.regen_per_second = stats.get_stat("stamina_regen")
	health.heal_multiplier = stats.get_stat("healing_received")
	mana.set_max(stats.get_stat("max_mana"))
	mana.regen_per_second = stats.get_stat("mana_regen")


func _on_equipment_changed() -> void:
	equipment.set_hand(styles.equipped if styles else "fist", magic_school)
	# A combat style's bonuses count only while fighting with it.
	if styles and fighting_bare():
		stats.set_modifiers_quietly("combat_style", styles.data().get("mods", {}))
	else:
		stats.set_modifiers_quietly("combat_style", {})
	_animator.update_equipment(equipment, show_helmet)
	stats.weapon_type = weapon_type
	mastery.seed_weapon(mastery_key())
	stats.mastery_key = mastery_key()
	stats.set_modifiers_quietly("mastery_passive", mastery.passive_modifiers(mastery_key()))
	stats.set_modifiers("equipment", equipment.modifiers())
	# A class hits harder with the weapon types it favours, and handles any
	# other weapon clumsily: less damage and slower blows, worse on harder
	# difficulties (fists, combat styles and tools are anyone's).
	stats.set_modifiers("class_weapon", class_weapon_mods())
	abilities.changed.emit()


## What the class makes of the weapon in hand: a bonus for its own kind,
## a penalty for anything else it does not train with.
func class_weapon_mods() -> Dictionary:
	var favoured: Array = HeroClasses.CLASSES.get(class_id, {}).get("weapons", []).duplicate()
	favoured.append_array(HeroClasses.CLASSES.get(second_class, {}).get("weapons", []))
	if weapon_type in favoured:
		return {"physical_damage": {"percent": HeroClasses.WEAPON_BONUS}}
	if favoured.is_empty() or equipment == null or equipment.weapon() == null or fighting_bare():
		return {}
	if not WeaponMastery.NAMES.has(weapon_type) or weapon_type == "unarmed":
		return {}
	var penalty := HeroClasses.off_class_penalty(Difficulty.current)
	var lost := 1.0 - float(penalty[0])
	return {"physical_damage": {"percent": -lost}, "magic_power": {"percent": -lost}, "attack_speed": {"percent": -float(penalty[1])}}


## Whether the weapon in hand is one the class does not train with.
func off_class_weapon() -> bool:
	var mods := class_weapon_mods()
	return mods.has("attack_speed")


## Bonuses earned through mastery of the weapon in hand.
func _apply_mastery_passive() -> void:
	stats.mastery_key = mastery_key()
	stats.set_modifiers_quietly("mastery_passive", mastery.passive_modifiers(mastery_key()))


## Which mastery the hand trains now: the weapon's item id, "magic" for the
## magic hand, or "unarmed" for fists and combat styles.
func mastery_key() -> String:
	var held := equipment.weapon()
	if held:
		return held.id
	if equipment.active_slot == "weapon_1" and magic_school != "":
		return "magic"
	return "unarmed"


## The person closest to the player and in reach, or null.
func nearest_npc() -> Npc:
	var best: Npc = null
	var best_distance := Npc.REACH
	for node in get_tree().get_nodes_in_group("npcs"):
		if not node.visible:
			continue
		var distance: float = node.global_position.distance_to(global_position)
		if distance < best_distance:
			best_distance = distance
			best = node
	return best


## A farm animal (wild or your own) close enough to feed, or null.
func nearest_farm_animal() -> Node2D:
	var best: Node2D = null
	var best_distance := 70.0
	for node in get_tree().get_nodes_in_group("livestock") + get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy and (not Livestock.is_farm_animal(enemy.enemy_id) or enemy.state == Enemy.State.DEAD):
			continue
		var species: String = enemy.enemy_id if enemy else (node as Livestock).species
		if not (Livestock.SPECIES[species]["food"] as Array).any(func(food: String) -> bool: return inventory.count_of(food) > 0):
			continue
		var distance: float = node.global_position.distance_to(global_position)
		if distance < best_distance:
			best_distance = distance
			best = node
	return best


## Holds out a taming treat to a wild mount (WildMounts). Returns "" when it
## ate one, or why not.
func offer_treat(steed: Enemy) -> String:
	if inventory.count_of("taming_treat") <= 0:
		return "You have no taming treats."
	var refused := WildMounts.offer(self, steed)
	if refused == "":
		inventory.take("taming_treat", 1)
	return refused


## Feeds a farm animal; a wild one is won over and becomes livestock.
func feed_animal(animal: Node2D) -> String:
	var tame := animal as Livestock
	if tame == null:
		var wild := animal as Enemy
		var food_ok := false
		for id: String in Livestock.SPECIES[wild.enemy_id]["food"]:
			food_ok = food_ok or inventory.count_of(id) > 0
		if not food_ok:
			return "It wants %s." % ItemDB.ITEMS[Livestock.SPECIES[wild.enemy_id]["food"][0]]["name"].to_lower()
		tame = Livestock.new().setup(wild.enemy_id, {"baby": false, "age": 0.0})
		tame.position = wild.global_position
		get_parent().get_node("Buildings").add_child(tame)
		wild.queue_free()
	return tame.feed(self)


## Whether a crafting table is close enough to work at.
func near_crafting_table() -> bool:
	for table in get_tree().get_nodes_in_group("crafting_tables"):
		if table.global_position.distance_to(global_position) < 150.0:
			return true
	return false


## The usable prop closest to the player and in reach, or null.
func nearest_prop() -> Prop:
	var best: Prop = null
	var best_distance := INF
	for node: Variant in Nearby.around(get_tree(), &"props", global_position, 0.0, &"reach"):
		if not is_instance_valid(node) or not (node as Node).is_in_group(&"props"):
			continue
		var distance: float = node.global_position.distance_to(global_position)
		if distance < node.reach and distance < best_distance:
			best_distance = distance
			best = node
	return best


## How near the mouse must be to a thing to count as pointing at it.
const POINT_RADIUS := 30.0
## How far round the player gatherable nodes are looked for: further than
## any of the hover and reach checks below ever look (reach, plus the 14
## for a pointer and the 10 a touch gives for facing it).
const HOVER_GATHER := ResourceNode.REACH + 24.0
const CAST_REACH := 112.0
const SHOAL_REACH := 22.0

## The resource node the mouse is on (and the player can reach), lit up so
## it is clear what a click will do.
var hover_node: ResourceNode
## One of the player's own placed things under the mouse, for breaking.
var hover_record: Dictionary = {}
## The placed thing being broken down, while state is GATHER.
var break_record: Dictionary = {}
var _swing_left := 0.0
var _confirm_break_id := -1
var _confirm_break_left := 0.0
## Set when a mouse click went to setting something down or putting it
## away. The builder ends placing on that same click, so without this the
## click also reached the player: the last thing set down was broken
## straight back up with the hatchet, and a right-click cancel parried.
var _click_spent := false


## The builder used this click; until the mouse is let go it is not the
## player's to act on.
func spend_click() -> void:
	_click_spent = true


## Whether a mouse click is the player's to act on: not while the click
## that set something down (or put it away) is still held.
func _click_free() -> bool:
	if _click_spent and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and not Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		_click_spent = false
	return not _click_spent


## Finds what the mouse is pointing at, each frame the player is free.
## By touch there is no pointer: the nearest thing in reach is lit instead,
## unless a foe is close (then the attack button fights).
func _update_hover() -> void:
	if TouchControls.active:
		_update_touch_hover()
		return
	var mouse := pointer()
	var found: ResourceNode = null
	var best := POINT_RADIUS
	for candidate: Variant in Nearby.around(get_tree(), &"resource_nodes", global_position, HOVER_GATHER):
		if not is_instance_valid(candidate):
			continue
		var node := candidate as ResourceNode
		if node == null or node.global_position.distance_to(global_position) > ResourceNode.REACH + 14.0:
			continue
		# Trees are tall: point anywhere on the trunk or crown.
		var distance := minf(node.global_position.distance_to(mouse), (node.global_position + Vector2(0, -36)).distance_to(mouse) if node.is_tall() else INF)
		if distance < best:
			best = distance
			found = node
	if found != hover_node:
		if is_instance_valid(hover_node):
			hover_node.set_lit(false)
		hover_node = found
		if found:
			found.set_lit(true)
	hover_record = {}
	if found == null:
		var buildings: Buildings = get_parent().get_node_or_null("Buildings")
		if buildings:
			hover_record = buildings.record_at(mouse, global_position)


func _update_touch_hover() -> void:
	var found: ResourceNode = null
	var foe_near := false
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy and enemy.state != Enemy.State.DEAD and not enemy.is_wild() and not enemy._at_peace() \
				and enemy.global_position.distance_to(global_position) < 150.0:
			foe_near = true
			break
	if not foe_near:
		var best := ResourceNode.REACH + 14.0
		for candidate: Variant in Nearby.around(get_tree(), &"resource_nodes", global_position, HOVER_GATHER):
			if not is_instance_valid(candidate):
				continue
			var node := candidate as ResourceNode
			if node == null or node.kind() == "fish":
				continue
			# Nearer counts for more, and more again in front.
			var offset := node.global_position - global_position
			var distance := offset.length() - maxf(facing.dot(offset.normalized()), 0.0) * 10.0
			if distance < best:
				best = distance
				found = node
	if found != hover_node:
		if is_instance_valid(hover_node):
			hover_node.set_lit(false)
		hover_node = found
		if found:
			found.set_lit(true)
	hover_record = {}


## The HUD says the mouse is over it only while a visible control really
## is under the pointer: a bar hidden or moved under a resting mouse never
## sends mouse_exited, and the stuck flag used to block every attack.
func _clear_stale_hud_hover() -> void:
	if not HudMenuButton.hovered or TouchControls.active:
		return
	var under := get_viewport().gui_get_hovered_control()
	if under == null or not under.is_visible_in_tree():
		HudMenuButton.hovered = false


func _foe_within(distance: float) -> bool:
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy and enemy.state != Enemy.State.DEAD and not enemy.is_wild() and not enemy._at_peace() \
				and enemy.global_position.distance_to(global_position) < distance:
			return true
	return false


## Left click on something to work on: gather a node, or break down
## something of the player's own. Returns whether work began.
func _try_work() -> bool:
	# In a fight a click is always a swing: a tree or rock behind the foe
	# used to steal the click and start chopping while being hit.
	if _foe_within(160.0):
		return false
	if is_instance_valid(hover_node) and hover_node.kind() != "fish" and not hover_node.is_queued_for_deletion():
		_start_gathering(hover_node)
		return true
	if not hover_record.is_empty():
		var buildings: Buildings = get_parent().get_node("Buildings")
		var problem := buildings.take_down_problem(hover_record)
		if problem != "":
			# Say why once in a while, and swing anyway: a click that does
			# nothing at all feels like a broken attack.
			if _take_down_note_left <= 0.0:
				DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -40), problem, UITheme.BAD, 12)
				_take_down_note_left = 2.0
			return false
		# A house is not knocked down by one stray click.
		if hover_record["kind"] == "house" and (_confirm_break_id != hover_record["id"] or _confirm_break_left <= 0.0):
			_confirm_break_id = hover_record["id"]
			_confirm_break_left = 4.0
			Events.announcement.emit("TAKE DOWN YOUR HOUSE?", "Click it again to pack it up. Floors and upgrades are lost.")
			return true
		break_record = hover_record
		gather_target = null
		gather_seconds = 1.6 if hover_record["kind"] == "house" else 0.7
		gather_progress = 0.0
		_swing_left = 0.0
		state = State.GATHER
		velocity = Vector2.ZERO
		_take_tool("hatchet")
		return true
	return _try_cast(fishing_target())


## Right click (or the interact key): talk, open, use. With the mouse it is
## whatever is pointed at; with the key, whatever is nearest. Returns
## whether there was something to do.
func _try_interact(by_key: bool) -> bool:
	var npc := nearest_npc()
	var prop := nearest_prop()
	if not by_key:
		var mouse := pointer()
		if npc and (npc.global_position + Vector2(0, -20)).distance_to(mouse) > 46.0:
			npc = null
		if prop and (prop.global_position + Vector2(0, -20)).distance_to(mouse) > maxf(46.0, prop.reach * 0.6):
			prop = null
	if npc:
		velocity = Vector2.ZERO
		Events.npc_interacted.emit(npc)
		return true
	var animal := nearest_farm_animal()
	# Feeding wins only with food in the bag, and over a building only when
	# the animal is the nearer of the two.
	if animal and prop and prop.global_position.distance_to(global_position) < animal.global_position.distance_to(global_position):
		animal = null
	if animal and (by_key or (animal.global_position + Vector2(0, -16)).distance_to(pointer()) < 40.0):
		DamageNumber.spawn_text(get_parent(), animal.global_position + Vector2(0, -56), feed_animal(animal), Color(1.0, 0.85, 0.9), 12)
		return true
	# A wild mount, with a taming treat in the bag: hold one out to it.
	var steed: Enemy = WildMounts.nearest(self) if inventory.count_of("taming_treat") > 0 and Unlocks.is_open(self, "pets") else null
	if steed and prop and prop.global_position.distance_to(global_position) < steed.global_position.distance_to(global_position):
		steed = null
	if steed and (by_key or (steed.global_position + Vector2(0, -20)).distance_to(pointer()) < 46.0):
		var at := steed.global_position + Vector2(0, -56)
		var refused := offer_treat(steed)
		if refused != "":
			DamageNumber.spawn_text(get_parent(), at, refused, Color(1.0, 0.85, 0.9), 12)
		return true
	if prop:
		velocity = Vector2.ZERO
		prop.interact(self)
		return true
	if by_key:
		if not _foe_within(160.0) and _try_cast(fishing_target(true)):
			return true
		var node := nearest_resource()
		if node:
			_start_gathering(node)
			return true
	return false


## The water under the mouse, or ahead when using a button without a pointer.
## Whether a line is out at a fishing spot (the animator holds the rod still).
func is_fishing() -> bool:
	return state == State.GATHER and is_instance_valid(fishing_cast)


func fishing_target(allow_facing := false) -> Vector2:
	if deep_water or flying or falling or placing or equipment.tool("rod") == null:
		return Vector2.INF
	var directional: bool = GameSettings.using_pad or TouchControls.active
	if not directional:
		var at := get_global_mouse_position()
		if global_position.distance_squared_to(at) <= CAST_REACH * CAST_REACH and TerrainTiles.is_water(fishing_terrain_at(at)):
			return at
		if not allow_facing:
			return Vector2.INF
	var direction := aim_direction() if directional else facing
	# Aim a couple of tiles out, with shorter and longer casts for narrow
	# water and banks that extend farther than the usual landing point.
	for distance: float in [64.0, 48.0, 80.0, 32.0, 96.0, 16.0, CAST_REACH]:
		var at := global_position + direction * distance
		if TerrainTiles.is_water(fishing_terrain_at(at)):
			return at
	return Vector2.INF


func fishing_terrain_at(at: Vector2) -> int:
	if indoors:
		var instances: Instances = get_parent().get_node_or_null("Instances")
		if instances == null or not instances.is_inside():
			return -1
		var cell := Vector2i(((at - Room.ORIGIN) / TerrainTiles.TILE_SIZE).floor())
		return instances.room.cells.get(cell, -1)
	return _world.tile_type_at_position(at) if _world and _world.generator else -1


func fishing_spot_at(at: Vector2) -> ResourceNode:
	if indoors:
		return null
	var spot: ResourceNode
	var nearest := SHOAL_REACH * SHOAL_REACH
	for candidate: ResourceNode in get_tree().get_nodes_in_group("fishing_spots"):
		var distance := candidate.global_position.distance_squared_to(at)
		if distance <= nearest and not candidate.is_queued_for_deletion():
			spot = candidate
			nearest = distance
	return spot


func _try_cast(at: Vector2) -> bool:
	if at == Vector2.INF:
		return false
	gather_target = fishing_spot_at(at)
	var water := gather_target.fishing_water() if gather_target else GatherDB.FishingWater.OPEN
	gather_seconds = FishingCast.wait_seconds(self, water)
	state = State.GATHER
	velocity = Vector2.ZERO
	var direction := global_position.direction_to(at)
	_face_visual(direction.x)
	_take_tool("rod")
	fishing_cast = FishingCast.new()
	fishing_cast.top_level = true
	add_child(fishing_cast)
	fishing_cast.global_position = at
	# The line is tied to the rod's own tip, wherever the pose puts it.
	fishing_cast.rod = _animator.rod_tip
	fishing_cast.setup(_animator.rod_tip(), gather_seconds * randf_range(0.65, 1.05))
	# One flick of the rod; the animator then holds it still at the line.
	_animator.play_flick(FishingCast.CAST_TIME)
	Audio.play("swing", -12.0, 0.15)
	return true


func _start_gathering(node: ResourceNode) -> void:
	var reason := node.blocked_reason(self)
	if reason != "":
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -30), reason, UITheme.BAD, 12)
		return
	break_record = {}
	gather_target = node
	gather_seconds = node.gather_seconds(self)
	# Work already done on it (the notch cut, the cracks) carries on.
	gather_progress = node.worked * gather_seconds
	if node.rich:
		_gather_meter = GatherMeter.new()
		_gather_meter.position = Vector2(0, -96.0 if node.is_tall() else -50.0)
		node.add_child(_gather_meter)
	_swing_left = 0.0
	state = State.GATHER
	velocity = Vector2.ZERO
	_face_visual(node.global_position.x - global_position.x)
	_take_tool(node.tool_kind())


## Shows the right tool in hand for a job; "" for bare hands.
func _take_tool(kind: String) -> void:
	equipment.working_tool = equipment.tool(kind) if kind != "" else null
	_animator.update_equipment(equipment, show_helmet)


func _process_gather(delta: float) -> void:
	velocity = Vector2.ZERO
	var moving: bool = Input.get_vector("move_left", "move_right", "move_up", "move_down") != Vector2.ZERO
	var fishing := is_instance_valid(fishing_cast)
	if moving or (fishing and global_position.distance_squared_to(fishing_cast.global_position) > CAST_REACH * CAST_REACH):
		_stop_gathering()
		return
	# A foe at arm's length, or a click while one is near, ends the work
	# so the next click is a swing and not one more blow of the axe.
	if _foe_within(70.0) or (Input.is_action_just_pressed("attack") and not is_instance_valid(_gather_meter) and _foe_within(160.0)):
		_stop_gathering()
		return
	if fishing:
		_process_fishing(delta)
		return
	if break_record.is_empty() and (not is_instance_valid(gather_target) or gather_target.is_queued_for_deletion()):
		_stop_gathering()
		return
	# On a rich node, striking on the beat of the timing bar.
	if is_instance_valid(_gather_meter) and (Input.is_action_just_pressed("attack") or Input.is_action_just_pressed("interact")):
		match _gather_meter.strike():
			1:
				gather_progress += gather_seconds * 0.12
				DamageNumber.spawn_text(get_parent(), gather_target.global_position + Vector2(0, -70), "Perfect!", UITheme.GOLD, 13)
				Audio.play("level_up", -16.0, 0.3)
				shake_camera(2.0)
			0:
				gather_progress = maxf(gather_progress - 0.3, 0.0)
				DamageNumber.spawn_text(get_parent(), gather_target.global_position + Vector2(0, -70), "Miss", UITheme.DIM, 11)
	# Swing the tool: each blow lands with a sound and a spray of chips.
	_swing_left -= delta
	if _swing_left <= 0.0:
		_swing_left = 0.5
		_animator.play_attack(0.38, false)
		get_tree().create_timer(0.2).timeout.connect(_work_blow)
	gather_progress += delta
	if gather_progress >= gather_seconds:
		if not break_record.is_empty():
			var record := break_record
			_stop_gathering()
			var problem: String = (get_parent().get_node("Buildings") as Buildings).take_down(record)
			if problem != "":
				DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -40), problem, UITheme.BAD, 12)
			return
		var node := gather_target
		var perfects: int = _gather_meter.perfects if is_instance_valid(_gather_meter) else 0
		var worked_kind := node.kind()
		_stop_gathering()
		if node.harvest(self, perfects):
			_keep_gathering(node, worked_kind)


func _process_fishing(delta: float) -> void:
	var reel: bool = Input.is_action_just_pressed("interact") or (Input.is_action_just_pressed("attack") and (TouchControls.active or not HudMenuButton.hovered))
	var at := fishing_cast.global_position
	var spot := gather_target if is_instance_valid(gather_target) and not gather_target.is_queued_for_deletion() else null
	if fishing_cast.reeling():
		_process_reel(delta, at, spot)
		return
	# Resolve input against the cue the player has already seen: pulling on
	# the bite hooks the fish, and the reel begins.
	if reel and fishing_cast.bite_left() > 0.0:
		var perfect_hook := fishing_cast.perfect()
		var perfects := (2 if spot and spot.rich else 1) if perfect_hook else 0
		var caught := spot.roll_catch(self, perfects) if spot else FishingCast.roll_catch(self, GatherDB.FishingWater.OPEN, perfects)
		fishing_cast.hook(caught, perfects)
		if trades and trades.has_power("steady_reel"):
			fishing_cast.difficulty *= 0.7
		Audio.play("step_water", -5.0, 0.1)
		_animator.play_flick(0.2)
		DamageNumber.spawn_text(get_parent(), at + Vector2(0, -28), "Perfect hook! Hold to reel" if perfect_hook else "Hooked! Hold to reel", UITheme.ON_WORLD_GOLD if perfect_hook else UITheme.ON_WORLD_DIM, 13)
		return
	if reel and not fishing_cast.casting():
		_stop_gathering()
		FishLeap.escape(get_parent(), at)
		DamageNumber.spawn_text(get_parent(), at + Vector2(0, -28), "Too early", UITheme.ON_WORLD_DIM, 13)
		return
	fishing_cast.advance(delta)
	if fishing_cast.escaped():
		_stop_gathering()
		FishLeap.escape(get_parent(), at)
		DamageNumber.spawn_text(get_parent(), at + Vector2(0, -28), "The fish got away", UITheme.ON_WORLD_DIM, 13)


## Reeling in a hooked fish: hold to reel, let go to ease the line.
func _process_reel(delta: float, at: Vector2, spot: ResourceNode) -> void:
	var holding: bool = Input.is_action_pressed("interact") or (Input.is_action_pressed("attack") and (TouchControls.active or not HudMenuButton.hovered))
	var result := fishing_cast.reel_step(delta, holding)
	fishing_cast.advance(delta)
	match result:
		"caught":
			var caught := fishing_cast.catch
			var perfects := fishing_cast.perfects
			var clean := fishing_cast.clean
			_stop_gathering()
			var landed := spot.catch_fish(self, caught, perfects, clean) if spot else FishingCast.land_hooked(self, at, GatherDB.FishingWater.OPEN, caught, perfects, clean)
			if landed:
				Audio.play("step_water", -5.0, 0.1)
				# A yank of the rod, and the catch leaps out to the player.
				_animator.play_flick(0.3)
				FishLeap.leap(get_parent(), at, global_position, FishingCast.last_catch)
				if clean:
					DamageNumber.spawn_text(get_parent(), at + Vector2(0, -28), "Clean catch!", UITheme.ON_WORLD_GOLD, 14)
				elif perfects > 0:
					DamageNumber.spawn_text(get_parent(), at + Vector2(0, -28), "Perfect catch!", UITheme.ON_WORLD_GOLD, 14)
		"snapped":
			_stop_gathering()
			Audio.play("step_water", -4.0, 0.2)
			FishLeap.escape(get_parent(), at)
			DamageNumber.spawn_text(get_parent(), at + Vector2(0, -28), "The line snapped!", UITheme.ON_WORLD_DIM, 13)
		"slipped":
			_stop_gathering()
			FishLeap.escape(get_parent(), at)
			DamageNumber.spawn_text(get_parent(), at + Vector2(0, -28), "It slipped the hook", UITheme.ON_WORLD_DIM, 13)


## Keep gathering (Settings > Comfort): with the button still held when a
## tree falls or a vein is worked out, the next one of the same kind within
## reach is started, so a grove comes down without a click a tree. One
## left standing (a trade's luck) is simply worked again.
func _keep_gathering(done: ResourceNode, worked_kind: String) -> void:
	if not GameSettings.keep_gathering or state != State.MOVE or worked_kind == "fish":
		return
	if not (Input.is_action_pressed("attack") or Input.is_action_pressed("interact")) or _foe_within(160.0):
		return
	var next := done if is_instance_valid(done) and not done.is_queued_for_deletion() else next_to_gather(worked_kind, done)
	if next:
		_start_gathering(next)


## The nearest tree, rock or plant of a kind in reach that can be gathered
## now (not `skip`), or null.
func next_to_gather(worked_kind: String, skip: ResourceNode = null) -> ResourceNode:
	var best: ResourceNode = null
	var best_distance := ResourceNode.REACH + 14.0
	for candidate: Variant in Nearby.around(get_tree(), &"resource_nodes", global_position, HOVER_GATHER):
		if not is_instance_valid(candidate):
			continue
		var node := candidate as ResourceNode
		if node == null or node == skip or node.is_queued_for_deletion() or node.kind() != worked_kind:
			continue
		var distance := node.global_position.distance_to(global_position)
		if distance < best_distance and node.blocked_reason(self) == "":
			best_distance = distance
			best = node
	return best


## One blow of the tool landing on what is being worked.
func _work_blow() -> void:
	if state != State.GATHER or is_instance_valid(fishing_cast):
		return
	if not break_record.is_empty():
		Audio.play("chop", -6.0, 0.15)
		Gore.spray(get_parent(), Vector2(break_record["x"], break_record["y"]) if break_record["where"] == "world" else global_position + facing * 20.0, "_dust", Vector2.UP, 5, false)
		return
	if not is_instance_valid(gather_target):
		return
	match gather_target.kind():
		"tree":
			Audio.play("chop", -5.0, 0.15)
		"ore":
			Audio.play("mine", -7.0, 0.12)
		_:
			Audio.play("pickup", -14.0, 0.2)
	gather_target.take_blow(global_position, gather_progress / maxf(gather_seconds, 0.01))


func _stop_gathering() -> void:
	if is_instance_valid(fishing_cast):
		fishing_cast.queue_free()
	fishing_cast = null
	if is_instance_valid(_gather_meter):
		_gather_meter.queue_free()
	_gather_meter = null
	gather_target = null
	break_record = {}
	gather_progress = 0.0
	if equipment.working_tool:
		equipment.working_tool = null
		_animator.update_equipment(equipment, show_helmet)
	if state == State.GATHER:
		state = State.MOVE


func _apply_class() -> void:
	if not HeroClasses.CLASSES.has(class_id):
		class_id = "adventurer"
	stats.set_modifiers("class", HeroClasses.CLASSES[class_id]["mods"])
	stats.set_modifiers("second_class", HeroClasses.second_mods(second_class) if second_class != "" else {})
	# Passives learned in the class tree, and in the second class's at half strength.
	stats.set_modifiers("class_tree", HeroClasses.tree_mods(class_id, class_ranks))
	stats.set_modifiers("second_tree", HeroClasses.tree_mods(second_class, second_ranks, HeroClasses.SECOND_SHARE) if second_class != "" else {})


## Extra scaling for the weapon in hand: magic weapons use magic damage.
func _weapon_multiplier() -> float:
	var weapon := equipment.get_item("main_hand")
	if (weapon and weapon.definition().get("magic", false)) or holding_magic():
		return stats.get_stat("magic_power")
	return 1.0


## A plain attack with the combat style: each style lands its blows its own
## way (quick jabs, wide palms that push, a blink to the side, slow heavy
## blows that shake the ground, darting kicks, sweeping turns).
func _style_strike(direction: Vector2, reach: float, multiplier: float) -> void:
	var info := styles.data()
	var profile: Dictionary = info["profile"]
	var color: Color = info["color"]
	var arc: float = profile["arc"]
	var knockback: float = profile["knockback"]
	var element: String = info.get("element", "")
	match str(info.get("strike", "jab")):
		"palm":
			reach *= 1.1
			RingBurst.spawn(get_parent(), global_position + direction * reach * 0.6 + Vector2(0, -14), color, 26.0)
		"blink":
			# Step a little way through the dark before the blow lands.
			var hop := direction * 34.0
			if has_line_to(global_position + hop):
				global_position += hop
				HitSpark.spawn(get_parent(), global_position + Vector2(0, -16), color)
		"heavy":
			multiplier *= 1.15
			shake_camera(2.5)
			RingBurst.spawn(get_parent(), global_position + direction * reach * 0.7, color, 34.0)
		"kick":
			reach *= 1.15
			velocity = direction * 220.0
		"sweep":
			arc = minf(arc + 40.0, 340.0)
	_slash.play_weapon("unarmed", element, direction, reach, deg_to_rad(arc), 0.2, color)
	strike_arc(direction, reach, arc, multiplier, knockback)


func _restore_all() -> void:
	health.heal_full()
	stamina.fill()
	mana.fill()


func _on_leveled_up(level: int) -> void:
	attributes.grant_points(Leveling.STAT_POINTS_PER_LEVEL)
	_second_class_grew(level)
	if not is_dead():
		_restore_all()
	RingBurst.spawn(get_parent(), global_position + Vector2(0, -16), Color(1.0, 0.82, 0.3))


func _face_visual(x: float) -> void:
	if absf(x) > 0.1:
		_visual.scale.x = signf(x)


## The camera zoom nearest `wanted` at which one art pixel covers a whole
## number of screen pixels, given how far the window stretches the view.
func pixel_zoom(wanted: float) -> float:
	var base := Vector2(ProjectSettings.get_setting("display/window/size/viewport_width", 1280), ProjectSettings.get_setting("display/window/size/viewport_height", 720))
	var size := Vector2(get_window().size)
	var stretch := minf(size.x / base.x, size.y / base.y) if base.x > 0.0 and base.y > 0.0 else 1.0
	if stretch <= 0.0:
		return roundf(wanted)
	return maxf(1.0, roundf(wanted * stretch)) / stretch
