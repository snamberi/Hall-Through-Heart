class_name Enemy
extends CharacterBody2D
const PX := preload("res://scripts/effects/pixel_draw.gd")
## Any monster. What kind it is, how it attacks, and its buffs all come from
## its entry in EnemyDB; this script plays that entry out.
##
## Every attack has a wind-up the player can read: a red tint, and for area
## attacks a circle on the ground showing where it will land.

## Loaded by path, so a game whose script cache predates these still runs.
const SharedWorld := preload("res://scripts/net/net_world.gd")
const Look := preload("res://scripts/enemies/monster_look.gd")
const XP_MOTES := preload("res://scripts/effects/xp_motes.gd")
## Each attack's own look as it lands (see AbilityFX).
const FX := preload("res://scripts/effects/ability_fx.gd")
## What each kind of area attack looks like where it lands.
const BLAST_LOOKS := {"slam": "earth", "burrow": "earth", "explode": "flame", "cloud": "grave", "spin": "wind", "pounce": "roar"}

signal died(enemy: Enemy)

enum State { WANDER, CHASE, WINDUP, LUNGE, RECOVER, STAGGER, DEAD }
enum Rank { NORMAL, ELITE, CHAMPION, MINIBOSS, BOSS }

## How each rank changes an enemy. "xp" 3.75 makes an Elite Husk worth 30.
## "modifiers" is how many random modifiers the rank rolls.
const RANK_DATA := {
	Rank.NORMAL: {"id": "normal", "title": "", "health": 1.0, "damage": 1.0, "xp": 1.0, "size": 1.0, "tint": Color.WHITE, "modifiers": 0},
	Rank.ELITE: {"id": "elite", "title": "Elite ", "health": 3.2, "damage": 1.4, "xp": 3.0, "size": 1.3, "tint": Color(1.0, 0.8, 0.55), "modifiers": 1},
	Rank.CHAMPION: {"id": "champion", "title": "Champion ", "health": 6.0, "damage": 1.7, "xp": 6.0, "size": 1.5, "tint": Color(0.85, 0.65, 1.0), "modifiers": 2},
	Rank.MINIBOSS: {"id": "miniboss", "title": "Ancient ", "health": 14.0, "damage": 2.0, "xp": 5.0, "size": 1.9, "tint": Color(1.0, 0.72, 0.6), "modifiers": 2},
	Rank.BOSS: {"id": "boss", "title": "", "health": 35.0, "damage": 2.3, "xp": 12.0, "size": 1.0, "tint": Color.WHITE, "modifiers": 0},
}
## Random modifiers for Elites and Champions. Each changes how the enemy
## fights, not just its numbers, and each adds REWARD_PER_MODIFIER to its XP.
##   "traits"  standing buffs it gains (see EnemyDB.TRAITS)
##   "touch"   status its hits inflict
## Swift, Frozen Aura, Explosive, Poisonous, and Summoner have their own
## handling in this script.
const MODIFIERS := {
	"burning": {"name": "Burning", "color": Color(1.0, 0.55, 0.2), "touch": {"status": "burn", "duration": 3.0, "power": 0.3}},
	"frozen_aura": {"name": "Frozen", "color": Color(0.6, 0.9, 1.0)},
	"vampiric": {"name": "Vampiric", "color": Color(0.8, 0.2, 0.3), "traits": ["lifesteal"]},
	"armored": {"name": "Armored", "color": Color(0.7, 0.75, 0.8), "traits": ["armored"]},
	"swift": {"name": "Swift", "color": Color(0.6, 1.0, 0.6)},
	"explosive": {"name": "Explosive", "color": Color(1.0, 0.75, 0.3)},
	"poisonous": {"name": "Poisonous", "color": Color(0.6, 0.95, 0.4), "touch": {"status": "poison", "duration": 4.0, "power": 0.3}},
	"regenerating": {"name": "Regenerating", "color": Color(0.5, 0.9, 0.6), "traits": ["regen"]},
	"summoner": {"name": "Summoner", "color": Color(0.75, 0.55, 1.0)},
	"berserker": {"name": "Berserker", "color": Color(1.0, 0.3, 0.3), "traits": ["enrage"]},
	"shielded": {"name": "Shielded", "color": Color(0.55, 0.8, 1.0)},
	"thorns": {"name": "Thorned", "color": Color(0.75, 0.6, 0.35)},
	"evasive": {"name": "Evasive", "color": Color(0.85, 0.85, 0.95)},
	"giant": {"name": "Giant", "color": Color(0.9, 0.7, 0.5)},
	"splitting": {"name": "Splitting", "color": Color(0.5, 0.95, 0.7), "traits": ["split"]},
	"teleporting": {"name": "Phasing", "color": Color(0.65, 0.75, 1.0), "traits": ["blink"]},
	"molten": {"name": "Molten", "color": Color(1.0, 0.4, 0.15)},
	"bloodletter": {"name": "Bloodletter", "color": Color(0.9, 0.15, 0.2), "touch": {"status": "bleed", "duration": 4.0, "power": 0.35}},
}
## Shielded enemies carry a barrier worth this share of their health, which
## comes back after a while without being hit.
const SHIELD_SHARE := 0.35
const SHIELD_REGEN_DELAY := 5.0
const THORNS_SHARE := 0.15
const EVADE_CHANCE := 0.22
const REWARD_PER_MODIFIER := 0.25
## How much of a blow's shove each rank takes.
const POISE: Array[float] = [0.6, 0.35, 0.2, 0.08, 0.0]
const FROZEN_AURA_RADIUS := 170.0
const SUMMON_SECONDS := 8.0
const SUMMON_LIMIT := 3
## How much tougher monsters are than their listed health (wild animals
## keep theirs): a fair fight takes several blows, not one.
const TOUGHNESS := 2.5
## Extra health and damage per level above 1, as a share of the base value
## (then times the level band's share, Leveling.BANDS).
const HEALTH_PER_LEVEL := 0.25
## Past level 40 foes grow a little tougher still, so the climb keeps
## being felt as the player's bonuses pile up (x1.7 at 400).
const LATE_HEALTH := 0.002
const DAMAGE_PER_LEVEL := 0.12
## Experience grows with level to this power.
const XP_LEVEL_EXPONENT := 1.25
## Bosses give a third of the experience they did (they handed out levels
## too fast): a share of a level at their own level, divided by the
## slower pace too so the amount itself is a third.
const BOSS_LEVEL_SHARE := 0.5 / 3.0 / 1.25
const MINIBOSS_LEVEL_SHARE := 0.15 / 3.0 / 1.25
const AGGRO_RADIUS := 290.0
const LEASH_RADIUS := 560.0
## Seconds a monster takes, at the least, to heal from nothing to full.
const WOUNDS_LAST := 180.0

var enemy_id := "husk"
var display_name := "Husk"
var level := 1
var rank := Rank.NORMAL
var target: Player
## How far off this monster notices the player, as a share of AGGRO_RADIUS
## (more where magic still hums in the air; see WorldMemory).
var senses := 1.0
## Its faction (see Factions), "" for beasts and the factionless.
var faction := ""
## How its faction believes the player fights ("melee", "ranged", "magic"
## or ""): a blow of another kind catches it off guard (False Reputation).
var expected := ""
## Comes spread out and weaving (its faction knows the player shoots).
var spread := false
## Damage shrugged off, by element or "magic", 0 to 1 (its faction's lessons).
var wards: Dictionary = {}
## Running for its life to tell its faction what it saw.
var fleeing := false
## What it has learned of the player: {"styles": {style: n}, "elements": {element: n}}.
var _lessons := {"styles": {}, "elements": {}}
var _warned: Dictionary = {}
var _surprised := false
var _flee_checked := false
var state := State.WANDER
## Roughly how wide the enemy is; used for hits and for spacing from others.
var body_radius := 13.0
## Its own sounds (see Audio.play_creature): when it next calls out, how
## far it has walked since its last footfall, and a short gap between hurts.
var _call_in := randf_range(2.0, 9.0)
var _stride := 0.0
var _hurt_quiet := 0.0
## Shorter names for the animator.
var windup_time := 0.45
var lunge_time := 0.22
## Smaller copies made by the "split" trait do not split again.
var is_fragment := false
## Ids from MODIFIERS. Rolled for Elites and Champions unless set beforehand.
var modifiers: Array[String] = []
## Modifiers forced on by where the enemy is (a Heartdeep floor's affixes).
var extra_modifiers: Array[String] = []
## Mini-bosses guard a spot and walk back to it rather than chase forever.
var lair_home := Vector2.INF
var raid_goal := Vector2.INF
## Asleep behind a sealed door (see BossChamber): stands still, takes no
## notice, until woken.
var dormant := false
## Set before adding to the tree to make this a world boss (BossDB id).
var boss_id := ""
## Set before adding to the tree, with boss_id: a stronger, paler echo of
## that boss (EightEchoes), its harder moves from the start.
var echo := false
## A boss that does not rise for a second life (the Heart's echoes).
var no_revive := false
## A named miniboss (MinibossDB), or "".
var named_id := ""
## A name of its own (bounty marks), shown instead of its kind's.
var custom_name := ""
## Seconds left in which a hit is a finisher (after being parried).
var exposed_left := 0.0
var _nameplate: Label
var _plate_check := 0.0
var brain: BossBrain
## Asks whoever spawned this enemy for a minion (the Summoner modifier).
signal wants_minion(enemy: Enemy)

var _data: Dictionary
var _attack: Dictionary
var _traits: Array = []
var _state_time_left := 0.0
var _elite_heavy_left := 0.0
var _elite_retry_left := 0.0
var _direction := Vector2.ZERO
var _has_hit := false
var _flash_tween: Tween
var _damage := 0.0
## Seconds a boss rising for its second life cannot be hurt.
var revive_shield := 0.0
var _speed := 100.0
var _tint := Color.WHITE
var _last_weapon_type := ""
## Whether this boss has turned on the player yet (for the autosave).
var _engaged := false
var _since_hurt := 99.0
## Masked (the Lull Court): cracks the porcelain can take before it breaks,
## where the mask is looking, whether the last blow glanced off it, and how
## many deaths it has fed on.
var mask_left := 0
var _mask_facing := Vector2.LEFT
var _glanced := false
var _fed := 0
var _mask_said := 0.0
## Seconds left cowering from a released aura.
var cowed := 0.0
var _analysed := false
var _blink_left := 3.0
var _aura_left := 0.0
## Seconds until a hit can interrupt this enemy again.
var _stagger_cooldown := 0.0
## Bosses and minibosses: blows fill a stagger meter; full, the foe is
## broken for a few seconds (still, and it takes more damage), and the next
## break needs more. It drains when the foe is left alone.
var stagger_meter := 0.0
var stagger_need := 100.0
var broken_left := 0.0
const BROKEN_SECONDS := 2.5
const BROKEN_DAMAGE := 1.25
## Walkers slow down in water; the ground is checked a few times a second.
var _ground_speed := 1.0
var _ground_left := 0.0
var in_water := false
## Chasing but not getting anywhere: try a way round.
var _stuck_time := 0.0
var _detour := Vector2.ZERO
var _detour_left := 0.0
const ROUTE := preload("res://scripts/enemies/enemy_route.gd")
const CHASE_LOOK_AHEAD := 42.0
var _chase_think_left := 0.0
var _chase_target := 0
var _chase_goal := Vector2.ZERO
var _chase_waypoints: Array[Vector2] = []
var _route_goal := Vector2.INF
var _route_cooldown := 0.0
var _chase_heading := Vector2.ZERO
var _chase_push := Vector2.ZERO
var _chase_side := 1.0
var _holding_position := false
var _flanking := false
var _flank_side := 0.0
var _backing_up := false
## The Shielded modifier's barrier, used up before health.
var shield := 0.0
var shield_max := 0.0
## Abilities that hold a foe (see PatternRunner): sunk in quicksand it can
## neither dodge nor blink; possessed it fights for the player, walking where
## it is told.
var sunk_left := 0.0
var possessed_left := 0.0
var possess_velocity := Vector2.ZERO
var _aloft: Tween
var _molten_left := 0.0
var _summon_left := SUMMON_SECONDS
var _minions := 0
## Adds this one has called that still live (pruned as they fall).
var _adds: Array[Enemy] = []
## Called to a summoner's side: never calls more of its own.
var is_add := false
## Which enemy is calling an add right now, so the spawner can hand the
## new one back to it (see call_minion and EnemySpawner.spawn_at).
static var summoning: Enemy = null
var _weave := 0.0
## Swipes left in a combo; the pounce's start, end and progress; a charge
## that hit a wall.
var _combo_left := 0
var _pounce_from := Vector2.ZERO
var _pounce_to := Vector2.ZERO
var _pouncing := false
## status id -> {"time": seconds left, "power": float, "tick": seconds to next tick, "peer": source id}
var _statuses: Dictionary = {}

# --- the shared world (see NetWorld)
## Its id in the shared world (0 when playing alone).
var net_id := 0
## Only a copy: another player's game runs this monster, and this one
## shows it and passes on the blows it takes.
var net_puppet := false
## The player whose blow landed last (0: this game's own player).
var net_last_peer := 0
var boss_participant_count := 0
var practice_dummy := false
const ARMOR_REDUCTION := 0.35
const DAGGER_CHAIN_SECONDS := 2.5
const DAGGER_OPEN_SECONDS := 3.5
const DAGGER_ARMOR_PIERCE := 0.45
const RESIST_HIT_WINDOW := 4.0
const RESIST_PIERCE := 0.35
var _combat_clock := 0.0
var _dagger_openings: Dictionary = {}
var _resisted_hits: Dictionary = {}
## Where the copy is heading, and when it last heard.
var _net_goal := Vector2.INF
var _net_heard := 0.0
var _net_charge_left := 0.0
## Its rank's outline and the way it dies (MonsterLook).
var _look: ShaderMaterial

@onready var health: Health = $Health
@onready var _visual: Node2D = $Visual
@onready var _animator: EnemyAnimator = $Visual/Sprite


## Sets what this is. Call before adding the enemy to the scene.
## The boss being fought, if any: a boss fight is one against one, so the
## monsters already about keep out of it (those that come after, near the
## boss, are its own summons) and no new ones are spawned (EnemySpawner).
static var duel: Enemy = null
static var _duel_began := 0
var _born := 0


static func begin_duel(boss: Enemy) -> void:
	duel = boss
	_duel_began = Time.get_ticks_msec()


static func in_duel() -> bool:
	return duel != null and is_instance_valid(duel) and duel.state != State.DEAD and not duel.health.is_dead()


func _kept_out() -> bool:
	return rank < Rank.MINIBOSS and duel != self and _born < _duel_began and in_duel()


## A prime beast a Hunter's Quarry drew out: a wild animal that comes as an
## Elite, which animals otherwise never are.
var prime := false


func configure(p_level: int, p_rank: Rank = Rank.NORMAL, p_id: String = "husk") -> void:
	level = maxi(p_level, 1)
	rank = p_rank
	enemy_id = p_id if EnemyDB.ENEMIES.has(p_id) else "husk"


func _ready() -> void:
	_born = Time.get_ticks_msec()
	add_to_group("enemies")
	add_to_group("combat_targets")
	SunShadow.follow(_animator)
	if boss_id != "":
		rank = Rank.BOSS
		brain = BossBrain.new(self, boss_id)
		enemy_id = BossDB.BOSSES[boss_id]["monster"]
	if EnemyDB.ENEMIES.get(enemy_id, {}).has("wild"):
		# Animals are just animals: never Elites, never bosses (save the prime
		# beasts a Hunter draws out).
		rank = Rank.ELITE if prime else Rank.NORMAL
		modifiers.clear()
	if rank >= Rank.MINIBOSS:
		add_to_group("bosses")
	_data = EnemyDB.ENEMIES[enemy_id]
	_attack = _data["attack"]
	_traits = _data["traits"].duplicate() if boss_id == "" else []
	display_name = _data["name"] if boss_id == "" else BossDB.BOSSES[boss_id]["name"]
	if named_id != "":
		display_name = MinibossDB.NAMED[named_id]["name"]
	if custom_name != "":
		display_name = custom_name
	var rolls: int = RANK_DATA[rank]["modifiers"]
	if modifiers.is_empty() and rolls > 0 and not is_fragment:
		# A shield is its own, rarer roll (below), never one of these.
		var pool: Array = MODIFIERS.keys().filter(func(id: String) -> bool: return id != "shielded")
		pool.shuffle()
		for index in rolls:
			modifiers.append(pool[index])
	if not is_fragment and boss_id == "" and not EnemyDB.ENEMIES.get(enemy_id, {}).has("wild") and not "shielded" in modifiers \
			and randf() < shield_chance():
		modifiers.append("shielded")
	for extra in extra_modifiers:
		if not extra in modifiers and not EnemyDB.ENEMIES.get(enemy_id, {}).has("wild"):
			modifiers.append(extra)
	for modifier in modifiers:
		_traits.append_array(MODIFIERS[modifier].get("traits", []))
	windup_time = _attack["windup"] * (0.75 if "swift" in modifiers else 1.0)
	lunge_time = _attack.get("time", 0.25)
	var rank_data: Dictionary = RANK_DATA[rank]
	var giant: bool = "giant" in modifiers
	var size: float = rank_data["size"] * _data["size"] * (0.62 if is_fragment else 1.0) * (1.3 if giant else 1.0)
	if boss_id != "":
		size = BossDB.BOSSES[boss_id]["size"]
	elif named_id != "":
		size *= float(MinibossDB.NAMED[named_id]["size"])
	health.max_health = _data["health"] * rank_data["health"] * (1.0 + HEALTH_PER_LEVEL * (level - 1)) * (1.0 + LATE_HEALTH * maxi(level - 40, 0)) * Leveling.pace(level, Leveling.Pace.FOE_HEALTH) * (0.35 if is_fragment else 1.0) * Difficulty.value("health") * (1.6 if giant else 1.0)
	if not _data.has("wild"):
		health.max_health *= TOUGHNESS
	health.current = health.max_health
	_damage = _data["damage"] * rank_data["damage"] * (1.0 + DAMAGE_PER_LEVEL * (level - 1)) * Leveling.pace(level, Leveling.Pace.FOE_DAMAGE) * (0.6 if is_fragment else 1.0)
	_speed = _data["speed"] * (1.4 if "swift" in modifiers else 1.0) * (0.85 if giant else 1.0) * Difficulty.value("speed")
	if giant:
		_damage *= 1.3
	if "shielded" in modifiers:
		shield_max = health.max_health * SHIELD_SHARE
		shield = shield_max
	_tint = rank_data["tint"] if boss_id == "" else BossDB.BOSSES[boss_id]["tint"]
	if named_id != "":
		_tint = MinibossDB.NAMED[named_id]["tint"]
	if boss_id != "":
		health.max_health *= BossDB.BOSSES[boss_id]["health"]
		health.current = health.max_health
	if echo and brain:
		health.max_health *= EightEchoes.HEALTH
		health.current = health.max_health
		_damage *= EightEchoes.DAMAGE
		_tint = Color(_tint.r * EightEchoes.PALE.r, _tint.g * EightEchoes.PALE.g, _tint.b * EightEchoes.PALE.b, _tint.a)
		brain.make_echo()
	body_radius = _data["radius"] * size
	# Animals are drawn at their own size (tools/generate_animals.py): only a
	# rank or a giant's growth is added on top, and plain ones stay crisp.
	var shown := size / float(_data["size"]) if enemy_id in NATIVE_SIZE else size
	if DRAWN_SIZES.DRAWN.has(enemy_id):
		# Monsters too are drawn at their own size (tools/generate_animals.py).
		shown = size / float(DRAWN_SIZES.DRAWN[enemy_id])
	_visual.scale = Vector2(shown, shown)
	_visual.modulate = _tint
	_animator.sheet = EnemyDB.sheet(enemy_id)
	var art := str(BossDB.BOSSES[boss_id].get("art", "")) if boss_id != "" else ""
	if art != "":
		# A boss drawn at its own size (tools/bosses), never a monster blown up.
		_visual.scale = Vector2.ONE
		body_radius = float(BossDB.BOSSES[boss_id]["radius"])
		_animator.sheet = load("res://assets/sprites/bosses/%s.png" % art)
		_animator.boss_rows = BossDB.DRAWN_ROWS.get(boss_id, [])
		_animator.ground_row = int(BossDB.BOSSES[boss_id]["ground"])
	_animator.rebuild()
	_look = Look.dress(self, _animator)
	# Walkers are stopped by walls; fliers by nothing.
	# Flyers pass over cliffs and water, but never through walls: a bat in a
	# dungeon, a raid or a portal's arena stays inside it.
	collision_mask = TerrainTiles.WALL_COLLISION if _data.get("flying", false) else TerrainTiles.WALL_COLLISION | TerrainTiles.CLIFF_COLLISION
	_add_nameplate(rank_data, size)
	_status_fx = StatusFX.attach(self, func() -> Array: return _statuses.keys(), 40.0 * size, body_radius, true)
	health.died.connect(_on_died)
	if has_trait("masked"):
		var lull: Node = get_tree().get_first_node_in_group("saint_lull")
		mask_left = 2 if lull != null and lull.promise_known() else MASK_CRACKS
		Events.enemy_killed.connect(_on_death_nearby)
	_pick_wander()
	# Shared with the other players nearby (or shown, for a copy).
	if SharedWorld.current and not net_puppet:
		SharedWorld.current.adopt(self)


## How many of its adds may live at once: a boss keeps a small guard, not
## an army.
func minion_cap() -> int:
	match rank:
		Rank.BOSS:
			return 6
		Rank.CHAMPION:
			return 4
	return SUMMON_LIMIT


func living_adds() -> int:
	# filter() hands back an untyped Array, and a freed add cannot be passed
	# as an Enemy: check it untyped and assign back.
	_adds.assign(_adds.filter(func(add: Variant) -> bool: return is_instance_valid(add) and (add as Enemy).state != State.DEAD))
	return _adds.size()


## Calls one add to its side, if it has room for another. Returns whether
## it did.
func call_minion() -> bool:
	if is_add or living_adds() >= minion_cap():
		return false
	summoning = self
	wants_minion.emit(self)
	summoning = null
	return true


## Takes in an add the spawner made for it.
func adopt_add(add: Enemy) -> void:
	add.is_add = true
	add.modifiers.erase("summoner")
	add.extra_modifiers.erase("summoner")
	_adds.append(add)


## Woken by its chamber's door opening: it already knows you are there,
## and the moment is not announced twice.
func wake_from_dormancy() -> void:
	_engaged = true
	lock_boss_health()


## Dev test mode's readout: what this foe fights with.
func dev_stats() -> Dictionary:
	return {"damage": _damage, "speed": _speed, "windup": windup_time, "recover": float(_attack.get("recover", 0.0)),
		"attack": str(_attack.get("kind", "")), "range": float(_attack.get("range", 0.0)), "traits": _traits.duplicate()}


## Dev test mode: plays one of its animations; returns how long it shows.
func dev_preview(animation_name: String, seconds: float = 0.0) -> float:
	return _animator.preview(animation_name, seconds)


## Dev test mode: the animations its sheet has.
func dev_animations() -> PackedStringArray:
	if _animator.sprite_frames == null:
		return PackedStringArray()
	return _animator.sprite_frames.get_animation_names()


func lock_boss_health() -> void:
	if boss_participant_count != 0 or net_puppet or rank < Rank.MINIBOSS:
		return
	boss_participant_count = SharedWorld.current.boss_participants(self) if SharedWorld.current else 1
	var party_scale := 1.0 + (boss_participant_count - 1) * 0.55
	if party_scale > 1.0:
		health.max_health *= party_scale
		health.current *= party_scale
		shield_max *= party_scale
		shield *= party_scale
		health.changed.emit(health.current, health.max_health)


func _credit_damage(amount: float, peer: int) -> void:
	if SharedWorld.current and amount > 0.0 and not health.godmode:
		SharedWorld.current.credit_enemy(self, peer, "damage", minf(amount, health.current) / maxf(health.max_health, 1.0))


## The least a foe far below the player is worth, as a share of its experience.
const XP_GAP_FLOOR := 0.4


## Experience scaled by how far the foe's level is from yours. Below you it
## is worth 3% less for each of the first five levels (x0.85 at five below),
## then 1.5% less for each level after (x0.55 at 25 below), and never less
## than XP_GAP_FLOOR (reached at 35 below). Above you it is worth a little
## more (5% a level, at most half again).
static func level_gap_factor(foe_level: int, player_level: int) -> float:
	var gap := foe_level - player_level
	if gap < 0:
		var below := -gap
		var factor := 1.0 - 0.03 * below if below <= 5 else 0.85 - 0.015 * (below - 5)
		return maxf(XP_GAP_FLOOR, factor)
	return 1.0 + 0.05 * mini(gap, 10)


## Experience this enemy is worth at its level and rank.
func xp_value() -> int:
	var value: float = _data["xp"] * RANK_DATA[rank]["xp"] * pow(level, XP_LEVEL_EXPONENT) * (1.0 + REWARD_PER_MODIFIER * modifiers.size())
	# Bosses and ancients are worth a set share of a level at their own
	# level, so they matter as much early as late, and never hand out
	# several levels at once.
	if rank == Rank.BOSS:
		value = Leveling.xp_required(level) * BOSS_LEVEL_SHARE
	elif rank == Rank.MINIBOSS:
		value = Leveling.xp_required(level) * MINIBOSS_LEVEL_SHARE
	value *= level_gap_factor(level, target.leveling.level if is_instance_valid(target) and target.leveling else level)
	return maxi(roundi(value * (0.3 if is_fragment else 0.25 if is_add else 1.0) * Difficulty.value("xp") * (1.5 if DayNight.blood_moon else 1.0) * (1.5 if fleeing else 1.0)), 1)


## Calmer far-off monsters: one wandering off the screen, unhurt and with
## nothing to do, thinks every other frame (with the time of both), still
## moving every frame. On the screen, in a fight, hurt, fleeing, raiding,
## or a boss: every frame, as ever.
var _rest_delta := 0.0
## The sparks of its statuses (asleep while it has none).
var _status_fx: StatusFX


func _rests_this_frame() -> bool:
	if _rest_delta > 0.0:
		return false
	if state != State.WANDER or brain != null or rank >= Rank.BOSS or raid_goal != Vector2.INF or fleeing or cowed > 0.0 or _since_hurt < 5.0:
		return false
	return not PX.on_screen(self, 240.0)


func has_trait(id: String) -> bool:
	return id in _traits


## True while a wind-up will end in an area attack (for the ground marker).
func is_area_attack() -> bool:
	return _attack["kind"] in ["slam", "cloud", "explode", "spin", "burrow"]


func _physics_process(delta: float) -> void:
	if net_puppet:
		_puppet_step(delta)
		return
	if state == State.DEAD:
		return
	if dormant:
		velocity = Vector2.ZERO
		return
	sunk_left = maxf(sunk_left - delta, 0.0)
	if possessed_left > 0.0:
		possessed_left = maxf(possessed_left - delta, 0.0)
		_update_statuses(delta)
		velocity = possess_velocity
		move_and_slide()
		return
	if _rests_this_frame():
		# Wandering off the screen: it keeps walking as it was, and thinks
		# on the next frame with both frames' time.
		_rest_delta += delta
		move_and_slide()
		return
	delta += _rest_delta
	_rest_delta = 0.0
	_combat_clock += delta
	_state_time_left = maxf(_state_time_left - delta, 0.0)
	_elite_heavy_left = maxf(_elite_heavy_left - delta, 0.0)
	_elite_retry_left = maxf(_elite_retry_left - delta, 0.0)
	revive_shield = maxf(revive_shield - delta, 0.0)
	_since_hurt += delta
	_stagger_cooldown = maxf(_stagger_cooldown - delta, 0.0)
	if broken_left > 0.0:
		broken_left = maxf(broken_left - delta, 0.0)
	elif _since_hurt > 2.0 and stagger_meter > 0.0:
		stagger_meter = maxf(stagger_meter - 12.0 * delta, 0.0)
	_plate_check -= delta
	if _plate_check <= 0.0 and _nameplate:
		_plate_check = 0.15
		_update_nameplate()
	if exposed_left > 0.0:
		exposed_left = maxf(exposed_left - delta, 0.0)
		queue_redraw()
	_read_ground(delta)
	_update_statuses(delta)
	if state == State.DEAD:
		return
	_sound_life(delta)
	if shield_max > 0.0 and _since_hurt > SHIELD_REGEN_DELAY and shield < shield_max:
		shield = minf(shield + shield_max * 0.25 * delta, shield_max)
		queue_redraw()
	if has_trait("regen") and _since_hurt > 2.0:
		health.heal(health.max_health / WOUNDS_LAST * delta)
	if mask_left > 0 or has_trait("masked"):
		_turn_mask(delta)
	if not modifiers.is_empty():
		_update_modifiers(delta)
	if brain and state != State.STAGGER:
		brain.physics(delta)
		if absf(velocity.x) > 1.0:
			_visual.scale.x = absf(_visual.scale.x) * signf(velocity.x)
		move_and_slide()
		return
	var has_target: bool = target != null and not target.is_dead()
	var to_target := target.global_position - global_position if has_target else Vector2.ZERO
	var distance := to_target.length()
	if raid_goal != Vector2.INF and _since_hurt > 3.0 and not state in [State.WINDUP, State.LUNGE, State.RECOVER, State.STAGGER] and (not has_target or distance > 230.0):
		var approach := raid_goal - global_position
		velocity = approach.normalized() * _speed * _ground_speed if approach.length_squared() > 38.0 * 38.0 else Vector2.ZERO
		_avoid_getting_stuck(delta)
		move_and_slide()
		return
	if is_wild() and _wild_turn(delta, has_target, to_target, distance):
		if absf(velocity.x) > 1.0:
			_visual.scale.x = absf(_visual.scale.x) * signf(velocity.x)
		move_and_slide()
		return

	if fleeing:
		_flee(delta, to_target, distance)
		return
	if cowed > 0.0:
		_cower(delta, to_target, distance)
		return
	# Back above ground if a burrow was cut short.
	if state != State.WINDUP and _visual.modulate.a < 1.0 and _attack["kind"] == "burrow":
		_visual.modulate.a = 1.0
	match state:
		State.WANDER:
			velocity = _direction * _speed * 0.4 * _ground_speed
			_gave_up_left = maxf(_gave_up_left - delta, 0.0)
			_follow_trail(delta)
			if has_target and distance < AGGRO_RADIUS * senses * Atmosphere.cover() and (not Difficulty.monsters_passive() or _since_hurt < 30.0) and not target.buffs.has("night_veil") and not _at_peace() and not _kept_out() \
					and (_gave_up_left == 0.0 or _since_hurt < 0.5):
				state = State.CHASE
				_chase_time = 0.0
				if not _analysed:
					_analysed = true
					Voices.analyse(self)
				# A boss turning on you is a moment worth saving before.
				if rank >= Rank.BOSS and not _engaged:
					_engaged = true
					lock_boss_health()
					Events.boss_engaged.emit(self)
			elif _state_time_left == 0.0:
				_pick_wander()
		State.CHASE:
			if _kept_out():
				# A boss fight is not to be joined: it backs off.
				_pick_wander()
				_direction = -to_target.normalized() if distance > 0.0 else _direction
				_gave_up_left = 8.0
			elif not has_target or distance > LEASH_RADIUS:
				_pick_wander()
			elif lair_home != Vector2.INF and global_position.distance_to(lair_home) > 520.0:
				# Too far from the lair: give up the chase and head back, still wounded.
				_pick_wander()
				_direction = global_position.direction_to(lair_home)
				_state_time_left = 2.5
			else:
				_pursue(to_target, distance, delta)
		State.WINDUP:
			velocity = Vector2.ZERO
			if has_target:
				_direction = to_target.normalized()
			if _attack["kind"] == "burrow" and has_target:
				# Under the ground, sliding in beneath the player.
				velocity = to_target.normalized() * minf(_speed * 1.8, distance / maxf(_state_time_left, 0.05))
				_visual.modulate.a = 0.25
			if _attack["kind"] == "charge":
				# Pawing the ground before the rush.
				_visual.position.x = sin(Time.get_ticks_msec() / 30.0) * 1.5
			queue_redraw()
			if _state_time_left == 0.0:
				_visual.modulate = _tint
				_visual.position.x = 0.0
				_has_hit = false
				_strike(has_target)
		State.LUNGE:
			if _pouncing:
				# A leap in an arc onto where the player stood.
				var total: float = _attack.get("time", 0.4)
				var t := 1.0 - _state_time_left / total
				velocity = (_pounce_to - _pounce_from) / total
				_visual.position.y = -sin(t * PI) * 26.0
				if _state_time_left == 0.0:
					_pouncing = false
					_visual.position.y = 0.0
					_blast(_attack.get("radius", 48.0))
					_enter(State.RECOVER, _attack["recover"])
			else:
				velocity = _direction * _attack.get("speed", 400.0) * _speed_multiplier() * _ground_speed
				if has_target and not _has_hit and distance < body_radius + 13.0:
					_has_hit = true
					if _hit_target(_current_damage()) and _attack.has("knockback"):
						target.velocity = _direction * _attack["knockback"]
						target.shake_camera(5.0)
				if _attack["kind"] == "charge" and is_on_wall():
					# Ran headlong into a wall: dazed for a moment.
					HitSpark.spawn(get_parent(), global_position + Vector2(0, -16), Color(1, 1, 0.8), true)
					_enter(State.STAGGER, 1.4)
				elif _state_time_left == 0.0:
					if _attack["kind"] == "swoop":
						# Off and away again after the pass.
						velocity = -_direction * _attack.get("speed", 400.0) * 0.5
					_enter(State.RECOVER, _attack["recover"])
		State.RECOVER:
			velocity = velocity.move_toward(Vector2.ZERO, (500.0 if _attack["kind"] == "swoop" else 2000.0) * delta)
			if _state_time_left == 0.0:
				state = State.CHASE
		State.STAGGER:
			velocity = velocity.move_toward(Vector2.ZERO, 1600.0 * delta)
			if _state_time_left == 0.0:
				state = State.CHASE

	# Archers and spitters keep their eyes, and their bows, on what they
	# shoot at, even while stepping back from it.
	var shooter: bool = _attack["kind"] in ["shoot", "spit"] and has_target and state in [State.CHASE, State.WINDUP, State.LUNGE, State.RECOVER]
	if shooter and absf(to_target.x) > 2.0:
		_visual.scale.x = absf(_visual.scale.x) * signf(to_target.x)
	elif absf(velocity.x) > 1.0:
		_visual.scale.x = absf(_visual.scale.x) * signf(velocity.x)
	elif state == State.WINDUP and absf(_direction.x) > 0.1:
		_visual.scale.x = absf(_visual.scale.x) * signf(_direction.x)
	if _statuses.has("chill"):
		velocity *= 1.0 - _statuses["chill"]["power"]
	move_and_slide()


func _draw() -> void:
	if exposed_left > 0.0 and state != State.DEAD:
		# Open to a finisher: a golden mark over the head.
		var bob := sin(Time.get_ticks_msec() / 90.0) * 2.0
		var top := Vector2(0, -52.0 * _visual.scale.y - 18.0 + bob)
		PX.poly(self, PackedVector2Array([top + Vector2(-6, -12), top + Vector2(6, -12), top + Vector2(2, 2), top + Vector2(-2, 2)]), Color(1.0, 0.8, 0.3))
		PX.disc(self, top + Vector2(0, 6), 2.5, Color(1.0, 0.8, 0.3))
		draw_set_transform(Vector2(0, 2), 0.0, Vector2(1.0, 0.45))
		PX.arc(self, Vector2.ZERO, body_radius + 14.0, 0.0, TAU, 32, Color(1.0, 0.8, 0.3, 0.9), 2.5)
		draw_set_transform(Vector2.ZERO)
	if has_trait("masked") and state != State.DEAD:
		_draw_gaze()
	# A ring in each modifier's colour marks an Elite or Champion.
	if state != State.DEAD:
		for index in modifiers.size():
			var ring: Color = MODIFIERS[modifiers[index]]["color"]
			draw_set_transform(Vector2(0, 2), 0.0, Vector2(1.0, 0.45))
			PX.arc(self, Vector2.ZERO, body_radius + 9.0 + index * 5.0, 0.0, TAU, 28, Color(ring, 0.9), 2.0)
			if modifiers[index] == "shielded" and shield > 0.0:
				draw_set_transform(Vector2.ZERO)
				_draw_ward(ring)
			if modifiers[index] == "frozen_aura":
				PX.arc(self, Vector2.ZERO, FROZEN_AURA_RADIUS, 0.0, TAU, 48, Color(ring, 0.25), 1.5)
			draw_set_transform(Vector2.ZERO)
	if brain and state != State.DEAD:
		brain.draw()
		return
	if state == State.WINDUP:
		_draw_telegraph()


## The ward of a Shielded monster: a bubble round its body drawn pixel by
## pixel, its rim lit at the top-left, faint facets inside, cracks spreading
## as it weakens, and a bright flare for a moment when it takes a blow.
func _draw_ward(tint: Color) -> void:
	var strength := clampf(shield / maxf(shield_max, 1.0), 0.0, 1.0)
	var rx := roundf(body_radius + 13.0)
	var ry := roundf((body_radius + 13.0) * 1.12)
	var center := Vector2(0, -roundf(ry * 0.8))
	var struck := clampf(1.0 - _since_hurt / 0.25, 0.0, 1.0)
	var shimmer := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 260.0)
	# A faint fill, row by row.
	for y in range(-int(ry), int(ry) + 1):
		var half := floorf(rx * sqrt(maxf(1.0 - float(y * y) / (ry * ry), 0.0)))
		draw_rect(Rect2(center.x - half, center.y + y, half * 2.0, 1.0), Color(tint, 0.1 + 0.1 * struck))
	# The rim: brighter toward the light, dimmer behind.
	# Enough points that the rim is unbroken; two pixels thick.
	var steps := int(TAU * maxf(rx, ry) * 1.5)
	for k in steps:
		var angle := TAU * k / steps
		var lit := 0.5 + 0.5 * cos(angle - PI * 1.25)
		var alpha := (0.45 + 0.5 * lit) * (0.5 + 0.5 * strength) + struck * 0.4
		for inset: float in [0.0, 1.0]:
			var at := (center + Vector2(cos(angle) * (rx - inset), sin(angle) * (ry - inset))).round()
			draw_rect(Rect2(at, Vector2.ONE), Color(tint.lightened(0.35 * lit), minf(alpha * (1.0 if inset == 0.0 else 0.55), 1.0)))
	# A shine on the upper left.
	for k in 5:
		var angle := PI * 1.15 + k * 0.12
		var at := (center + Vector2(cos(angle) * (rx - 3.0), sin(angle) * (ry - 3.0))).round()
		draw_rect(Rect2(at, Vector2(1, 1)), Color(1, 1, 1, 0.55 + 0.3 * shimmer))
	# Facets: a few faint diagonal seams.
	for k in range(-2, 3):
		var from := center + Vector2(k * rx * 0.4 - rx * 0.2, -ry * 0.6)
		for t in range(0, int(ry * 1.2), 2):
			var at := (from + Vector2(t * 0.35, t)).round()
			if pow((at.x - center.x) / rx, 2) + pow((at.y - center.y) / ry, 2) < 0.85:
				draw_rect(Rect2(at, Vector2.ONE), Color(tint, 0.22 + 0.1 * struck))
	# Cracks once it is under half strength.
	if strength < 0.5:
		var crack := Color(1, 1, 1, 0.9)
		for start: Vector2 in [Vector2(rx * 0.35, -ry * 0.55), Vector2(-rx * 0.4, -ry * 0.2)]:
			var at := center + start
			for step in int((0.5 - strength) * 24.0) + 3:
				var next := at + Vector2(-2.0 if step % 3 == 0 else 1.0, 2.0)
				draw_rect(Rect2(at.round(), Vector2.ONE), crack)
				draw_rect(Rect2(((at + next) / 2.0).round(), Vector2.ONE), crack)
				at = next


## Every attack warns on the ground the same way while it winds up: a red
## shape where the blow will land, filling in as the wind-up runs out and
## edged brighter as it nears. Areas are rings, swipes cones, lunges and
## charges lanes, pounces a landing ring and shots an aiming line.
const TELEGRAPH := Color(1.0, 0.24, 0.2)


## The colour of attack warnings, told apart with colour blindness: amber
## for red-green (deuteranopia, protanopia), hot pink for blue-yellow.
static func telegraph_color() -> Color:
	match GameSettings.colorblind:
		"deuteranopia", "protanopia":
			return Color(1.0, 0.72, 0.0)
		"tritanopia":
			return Color(1.0, 0.18, 0.55)
	return TELEGRAPH


## The colour of a safe place inside a warning (green normally).
static func safe_color() -> Color:
	return Color(0.6, 1.0, 0.6) if GameSettings.colorblind == "off" else Color(0.75, 0.9, 1.0)
## Beasts whose sheets are drawn at the size they are shown.
const DRAWN_SIZES := preload("res://scripts/enemies/drawn_sizes.gd")
const NATIVE_SIZE: Array[String] = ["deer", "wild_hare", "wild_pig", "mountain_goat", "pheasant", "desert_lizard", "snow_fox",
	"shore_crab", "marsh_toad", "sheep", "cow", "chicken", "lamb", "calf", "chick", "bear", "grey_wolf", "giant_spider", "web_spider",
	"elk", "badger", "hedgehog", "moonstag", "snow_leopard", "musk_ox", "ice_bear", "frostmane", "camel", "sand_cat", "jackal", "sunscale_basilisk", "river_otter", "moss_tortoise", "swamp_boar", "sporeback_deer", "cinder_hound", "ember_salamander", "thornback_boar", "crimson_lynx", "void_prowler", "void_hare", "salt_antelope", "mountain_ram", "dawn_unicorn", "alpha_wolf",
	"wild_pony", "wild_horse", "wild_sand_strider", "wild_frost_elk"]


func _draw_telegraph() -> void:
	var progress := clampf(1.0 - _state_time_left / maxf(windup_time, 0.01), 0.0, 1.0)
	var now := Time.get_ticks_msec() / 1000.0
	# Hotter and brighter as the blow comes; a flash in the last moment.
	var hot := telegraph_color().lerp(Color(1.0, 0.86, 0.55) if GameSettings.colorblind == "off" else Color.WHITE, progress * 0.55)
	var flash := 1.0 if progress > 0.88 and fmod(now * 14.0, 1.0) < 0.5 else 0.0
	var facing := _direction if _direction != Vector2.ZERO else Vector2.RIGHT
	match _attack["kind"]:
		"slam", "cloud", "explode", "spin", "burrow":
			_tele_area(Vector2.ZERO, float(_attack["radius"]), progress, hot, flash, now)
		"swipe", "thrust", "combo":
			var reach: float = float(_attack.get("range", 60.0)) + 12.0
			var arc := deg_to_rad(float(_attack.get("arc", 100.0)))
			_tele_cone(facing, reach, arc, progress, hot, flash, now)
		"lunge", "charge", "swoop":
			var length := maxf(float(_attack.get("range", 0.0)), 70.0) * (2.2 if _attack["kind"] == "charge" else 1.3)
			_tele_lane(facing, length, body_radius, progress, hot, flash, now)
		"pounce":
			if is_instance_valid(target):
				var landing := to_local(global_position + (target.global_position - global_position).limit_length(float(_attack["range"]) * 1.15))
				# A dotted leap arc from here to where it will land.
				for k in 12:
					var t := (float(k) + fmod(now * 3.0, 1.0)) / 12.0
					var at := landing * t + Vector2(0, -sin(t * PI) * 26.0)
					draw_rect(Rect2(at.round() - Vector2(1, 1), Vector2(2, 2)), Color(hot, 0.5 + 0.4 * t))
				_tele_area(landing, float(_attack.get("radius", 40.0)), progress, hot, flash, now)
		"shoot", "spit":
			if is_instance_valid(target):
				var aim := global_position.direction_to(target.global_position)
				var length := float(_attack.get("range", 200.0))
				var shots: int = int(_attack.get("count", 1)) if _attack["kind"] == "spit" else 1
				var shot_spread := deg_to_rad(float(_attack.get("spread", 30.0))) if shots > 1 else 0.0
				for i in shots:
					var angle := -shot_spread / 2.0 + shot_spread * i / maxf(shots - 1, 1) if shots > 1 else 0.0
					_tele_shot(aim.rotated(angle), length, progress, hot, flash, now)


## The ground a blow will fall on, seen at the world's slant: a dark wash, a
## brighter fill growing toward the strike, a thick rim with an inner line,
## and short dashes turning slowly round it.
func _tele_area(center: Vector2, radius: float, progress: float, hot: Color, flash: float, now: float) -> void:
	draw_set_transform(center, 0.0, Vector2(1.0, 0.72))
	PX.disc(self, Vector2.ZERO, radius, Color(0.08, 0.0, 0.02, 0.22))
	PX.disc(self, Vector2.ZERO, radius * progress, Color(hot, 0.16 + 0.14 * progress + 0.2 * flash))
	PX.arc(self, Vector2.ZERO, radius * progress, 0.0, TAU, 40, Color(hot.lightened(0.3), 0.55), 1.0)
	PX.arc(self, Vector2.ZERO, radius, 0.0, TAU, 48, Color(0.12, 0.02, 0.04, 0.7), 5.0)
	PX.arc(self, Vector2.ZERO, radius, 0.0, TAU, 48, Color(hot, 0.75 + 0.25 * flash), 3.0)
	PX.arc(self, Vector2.ZERO, radius - 5.0, 0.0, TAU, 40, Color(hot, 0.3), 1.0)
	var spin := now * 0.8
	for k in 12:
		var a := spin + TAU * k / 12.0
		PX.arc(self, Vector2.ZERO, radius + 4.0, a, a + 0.22, 4, Color(hot, 0.6), 2.0)
	draw_set_transform(Vector2.ZERO)


## A sweep in front: the cone's dark wash, a brighter wedge sweeping out,
## a thick edge, and chevrons along its middle pointing the way.
func _tele_cone(facing: Vector2, reach: float, arc: float, progress: float, hot: Color, flash: float, now: float) -> void:
	var slant := Vector2(1.0, 0.72)
	var outer := PackedVector2Array([Vector2.ZERO])
	var inner := PackedVector2Array([Vector2.ZERO])
	for i in 17:
		var dir := Vector2.from_angle(facing.angle() - arc / 2.0 + arc * i / 16.0)
		outer.append(dir * reach * slant)
		inner.append(dir * reach * progress * slant)
	PX.poly(self, outer, Color(0.08, 0.0, 0.02, 0.22))
	PX.poly(self, inner, Color(hot, 0.18 + 0.14 * progress + 0.2 * flash))
	var rim := outer.slice(1)
	PX.polyline(self, rim, Color(0.12, 0.02, 0.04, 0.7), 5.0)
	PX.polyline(self, rim, Color(hot, 0.8 + 0.2 * flash), 3.0)
	PX.line(self, Vector2.ZERO, outer[1], Color(hot, 0.55), 2.0)
	PX.line(self, Vector2.ZERO, outer[outer.size() - 1], Color(hot, 0.55), 2.0)
	_chevrons(facing, reach * 0.85, hot, now)


## The lane a charge will run: dark wash, fill running forward, dashed
## edges, and chevrons marching along it.
func _tele_lane(facing: Vector2, length: float, half: float, progress: float, hot: Color, flash: float, now: float) -> void:
	var slant := Vector2(1.0, 0.72)
	var side := facing.orthogonal() * half
	var tip := facing * length * slant
	PX.poly(self, PackedVector2Array([side, side + tip, -side + tip, -side]), Color(0.08, 0.0, 0.02, 0.22))
	PX.poly(self, PackedVector2Array([side, side + tip * progress, -side + tip * progress, -side]), Color(hot, 0.18 + 0.14 * progress + 0.2 * flash))
	for edge: Vector2 in [side, -side]:
		var dashes := int(length / 12.0)
		for k in dashes:
			var a := edge + tip * (float(k) / dashes)
			var b := edge + tip * (float(k) + 0.6) / dashes
			PX.line(self, a, b, Color(hot, 0.85), 2.0)
	PX.line(self, side + tip, -side + tip, Color(hot, 0.9), 3.0)
	_chevrons(facing, length * 0.92, hot, now)


## Chevrons along a direction, drifting outward.
func _chevrons(facing: Vector2, length: float, hot: Color, now: float) -> void:
	var slant := Vector2(1.0, 0.72)
	var across := facing.orthogonal()
	var count := maxi(int(length / 22.0), 2)
	for k in count:
		var t := fmod(float(k) / count + now * 0.6, 1.0)
		var at := facing * length * t * slant
		var back := -facing * 5.0
		var alpha := 0.7 * sin(t * PI)
		PX.line(self, at + back + across * 5.0, at, Color(hot.lightened(0.25), alpha), 2.0)
		PX.line(self, at + back - across * 5.0, at, Color(hot.lightened(0.25), alpha), 2.0)


## A shot's line: dots marching to a reticle at its end.
func _tele_shot(direction: Vector2, length: float, progress: float, hot: Color, flash: float, now: float) -> void:
	var count := int(length / 10.0)
	for k in count:
		var t := (float(k) + fmod(now * 4.0, 1.0)) / count
		if t > progress + 0.15:
			continue
		var at := direction * length * t
		draw_rect(Rect2(at.round() - Vector2(1, 1), Vector2(3, 3)), Color(hot, 0.35 + 0.5 * t))
	var end := direction * length
	var size := 7.0 - 3.0 * progress
	PX.arc(self, end, size + 3.0, 0.0, TAU, 16, Color(0.12, 0.02, 0.04, 0.6), 4.0)
	PX.arc(self, end, size + 3.0, 0.0, TAU, 16, Color(hot, 0.7 + 0.3 * flash), 2.0)
	for dir: Vector2 in [Vector2.RIGHT, Vector2.LEFT, Vector2.UP, Vector2.DOWN]:
		PX.line(self, end + dir * (size + 5.0), end + dir * (size + 10.0), Color(hot, 0.8), 2.0)


## Whether this monster's faction is at peace with the player (and it has
## not been struck lately).
## Whether it could come for the player now: not asleep behind a sealed
## door or frozen by the dev panel, not peaceful (a Peaceful world, or a
## faction at peace with you) unless you hurt it lately. Only these keep
## the player from resting (Player.sleep_blockers).
func could_threaten() -> bool:
	if state == State.DEAD or dormant:
		return false
	if Difficulty.monsters_passive() and _since_hurt >= 30.0:
		return false
	return not _at_peace()


func _at_peace() -> bool:
	if faction == "" or _since_hurt < 30.0:
		return false
	var factions: Factions = get_tree().get_first_node_in_group("factions")
	return factions != null and factions.at_peace(faction)


## Cowering from an aura: backing away from it, head down, no blows.
func _cower(delta: float, to_target: Vector2, distance: float) -> void:
	cowed = maxf(cowed - delta, 0.0)
	if state == State.WINDUP or state == State.LUNGE:
		_pick_wander()
	velocity = (-to_target.normalized() * _speed * 0.8 if distance > 0.0 and distance < 340.0 else Vector2.ZERO) * _ground_speed
	velocity += _separation() * 0.3
	if absf(velocity.x) > 1.0:
		_visual.scale.x = absf(_visual.scale.x) * signf(velocity.x)
	move_and_slide()


## Returns the health actually removed, so callers can reward real damage only.
func take_damage(
	amount: float, knockback: Vector2, critical: bool = false, weapon_type: String = "", element: String = "", source_peer: int = 0,
	source_at: Vector2 = Vector2.INF, armor_pierce: float = 0.0
) -> float:
	if state == State.DEAD:
		return 0.0
	if net_puppet:
		# Someone else's game runs it: the blow goes to them.
		return SharedWorld.current.strike_copy(self, amount, knockback, critical, weapon_type, element, source_at, armor_pierce) if SharedWorld.current else 0.0
	# Striking one of a faction at peace ends the treaty.
	if faction != "" and element == "":
		var factions: Factions = get_tree().get_first_node_in_group("factions")
		if factions and factions.at_peace(faction):
			factions.break_treaty(faction)
	if revive_shield > 0.0:
		return 0.0
	if not dormant:
		lock_boss_health()
	var peer := source_peer if source_peer != 0 else Net.my_id()
	var other_player: bool = peer != Net.my_id()
	if element != "":
		# Elemental damage riding on a blow: its own coloured number, and no
		# extra shove, dodge, or thorns.
		amount *= _element_multiplier(element, peer) if amount > 0.0 else 0.0
		# The weather feeds or starves an element (rain and lightning...).
		amount *= Atmosphere.element_bonus(element)
		if _glanced:
			amount *= MASK_GLANCE
		_learn("elements", element)
		_warn(element, "%s! Scatter!" % element.capitalize())
		if shield > 0.0:
			var soaked := minf(shield, amount)
			shield -= soaked
			amount -= soaked
		if amount <= 0.0:
			return 0.0
		DamageNumber.spawn(get_parent(), global_position + Vector2(randf_range(-10, 10), -12), amount, Elements.color(element), critical, health.max_health, other_player)
		_since_hurt = 0.0
		_credit_damage(amount, peer)
		return health.take_damage(amount)
	var dagger: bool = weapon_type == "daggers" and source_at.distance_to(global_position) <= 100.0 + body_radius and has_trait("armored")
	if has_trait("armored"):
		var opening: Dictionary = _dagger_openings.get(peer, {})
		if dagger and float(opening.get("open_until", 0.0)) > _combat_clock:
			armor_pierce = maxf(armor_pierce, DAGGER_ARMOR_PIERCE)
		amount *= 1.0 - ARMOR_REDUCTION * (1.0 - clampf(armor_pierce, 0.0, 1.0))
	_glanced = false
	if has_trait("masked"):
		amount = _masked_blow(amount, knockback, critical)
	var style := Factions.style_of(weapon_type)
	if style != "":
		if style == "magic":
			amount *= 1.0 - float(wards.get("magic", 0.0))
		# False Reputation: ready for one way of fighting, met with another.
		if expected != "" and style != expected and not _surprised:
			_surprised = true
			amount *= Factions.SURPRISE
			DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -24), "Caught off guard!", Color(1.0, 0.85, 0.4), 13)
			Events.codex_event.emit("off_guard", 1)
		_learn("styles", style)
		match style:
			"ranged":
				_warn("ranged", "Archer! Spread out!")
			"magic":
				_warn("magic", "Sorcery! Ward yourselves!")
			_:
				if int(_lessons["styles"].get("melee", 0)) >= 2:
					_warn("melee", "Shields up!")
	if "evasive" in modifiers and state != State.WINDUP and sunk_left <= 0.0 and randf() < EVADE_CHANCE:
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -30), "Evaded", Color(0.85, 0.85, 0.95), 13)
		velocity = knockback.normalized().rotated(PI / 2.0 * (1 if randf() < 0.5 else -1)) * 260.0
		return 0.0
	if "thorns" in modifiers and target and not target.is_dead() and weapon_type not in ["bows", "staves"]:
		target.incoming_blow = {"kind": "claw", "claws": 2}
		target.take_damage(amount * THORNS_SHARE, global_position, level)
	if shield > 0.0:
		var absorbed := minf(shield, amount)
		shield -= absorbed
		amount -= absorbed
		_since_hurt = 0.0
		HitSpark.spawn(get_parent(), global_position + Vector2(0, -16), MODIFIERS["shielded"]["color"], shield <= 0.0)
		if shield <= 0.0:
			RingBurst.spawn(get_parent(), global_position + Vector2(0, -14), MODIFIERS["shielded"]["color"], 50.0)
		queue_redraw()
		if amount <= 0.0:
			DamageNumber.spawn(get_parent(), global_position, absorbed, MODIFIERS["shielded"]["color"], false, health.max_health, other_player)
			return 0.0
	if broken_left > 0.0:
		amount *= BROKEN_DAMAGE
	var color := Color(1.0, 0.8, 0.25) if critical else Color(0.95, 0.9, 0.75)
	DamageNumber.spawn(get_parent(), global_position, amount, color, critical, health.max_health, other_player)
	_last_weapon_type = weapon_type
	_since_hurt = 0.0
	Audio.play("hit", -4.0)
	HitSpark.spawn(get_parent(), global_position + Vector2(0, -16), Color(1.0, 0.85, 0.4) if critical else Color(1.0, 0.95, 0.85), critical)
	_credit_damage(amount, peer)
	var dealt := health.take_damage(amount)
	if dagger and dealt > 0.0 and not health.is_dead():
		_note_dagger_hit(peer, source_at)
	Gore.spray(get_parent(), global_position, enemy_id, knockback.normalized(), 9 if health.is_dead() else (6 if critical else 3), health.is_dead() or critical)
	_animator.flinch(knockback)
	if health.is_dead():
		return dealt
	_build_stagger(critical, weapon_type)
	_maybe_flee()
	if _hurt_quiet <= 0.0:
		_hurt_quiet = 0.18
		_voice("hurt", -4.0)
	# Poise: a blow only interrupts an enemy that is not mid-attack and has
	# not just been staggered, and big or armoured enemies shrug off most of
	# the shove. Without this, quick swings could lock an enemy in place.
	var resist: float = POISE[rank] * (0.5 if has_trait("armored") else 1.0)
	var shove := knockback * resist
	var attacking: bool = state == State.WINDUP or state == State.LUNGE
	if not attacking and _stagger_cooldown == 0.0 and shove.length() > 110.0:
		_enter(State.STAGGER, 0.18)
		_stagger_cooldown = 1.1
		_visual.modulate = _tint
		velocity = shove * 0.6
		queue_redraw()
	elif not attacking:
		velocity += shove * 0.15
	_flash()
	return dealt


func _note_dagger_hit(peer: int, source_at: Vector2) -> void:
	var heading := Vector2(signf(_visual.scale.x), 0.0)
	if has_trait("masked"):
		heading = _mask_facing
	elif state in [State.WINDUP, State.LUNGE] and _direction != Vector2.ZERO:
		heading = _direction
	elif velocity.length_squared() > 225.0:
		heading = velocity.normalized()
	if global_position.direction_to(source_at).dot(heading) > -0.6:
		return
	var current: Dictionary = _dagger_openings.get(peer, {})
	if float(current.get("open_until", 0.0)) > _combat_clock:
		return
	var hits := 1
	if float(current.get("expires", 0.0)) > _combat_clock:
		hits += int(current.get("hits", 0))
	if hits < 3:
		_dagger_openings[peer] = {"hits": hits, "expires": _combat_clock + DAGGER_CHAIN_SECONDS}
	else:
		_dagger_openings[peer] = {"open_until": _combat_clock + DAGGER_OPEN_SECONDS}
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -46), "Armor opened", UITheme.ON_WORLD_GOLD, 13)


func _element_multiplier(element: String, peer: int) -> float:
	var factor := Elements.multiplier(enemy_id, element) * (1.0 - float(wards.get(element, 0.0)))
	if factor > 0.6:
		return factor
	var key := "%d:%s" % [peer, element]
	var recent: Dictionary = _resisted_hits.get(key, {})
	var hits := int(recent.get("hits", 0)) if float(recent.get("expires", 0.0)) > _combat_clock else 0
	if hits >= 3:
		_resisted_hits.erase(key)
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -43), "Resistance pierced", Elements.color(element), 12)
		return lerpf(factor, 1.0, RESIST_PIERCE)
	_resisted_hits[key] = {"hits": hits + 1, "expires": _combat_clock + RESIST_HIT_WINDOW}
	return factor


## A blow on a boss or miniboss fills its stagger meter: heavy weapons and
## critical hits more. Full, the foe breaks.
func _build_stagger(critical: bool, weapon_type: String) -> void:
	if rank < Rank.MINIBOSS or broken_left > 0.0:
		return
	var heavy: float = {"greatswords": 1.6, "axes": 1.4, "spears": 1.1, "daggers": 0.7, "bows": 0.6, "staves": 0.7}.get(weapon_type, 1.0)
	stagger_meter += 7.0 * float(heavy) * (2.2 if critical else 1.0)
	if stagger_meter < stagger_need:
		return
	stagger_meter = 0.0
	stagger_need *= 1.3
	broken_left = BROKEN_SECONDS
	_enter(State.STAGGER, BROKEN_SECONDS)
	velocity = Vector2.ZERO
	_visual.modulate = _tint
	DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -60), "BROKEN!", Color(1.0, 0.85, 0.3), 18)
	RingBurst.spawn(get_parent(), global_position + Vector2(0, -20), Color(1.0, 0.85, 0.3), 90.0)
	Audio.play_note("hit", 0.5, 0.0)
	if target and target.has_method("shake_camera_toward"):
		target.shake_camera_toward(target.global_position.direction_to(global_position), 6.0)
		target.hit_stop(0.14, true)
	queue_redraw()


## Inflicts a status (see ItemDB.STATUSES), or refreshes it if stronger.
## For burn, poison, and bleed, `power` is damage per second.
func apply_status(id: String, duration: float, power: float, weapon_type: String = "", source_peer: int = 0) -> void:
	if state == State.DEAD:
		return
	if net_puppet:
		if SharedWorld.current:
			SharedWorld.current.forward(self, "status", {"s": id, "d": duration, "w": power, "t": weapon_type})
		return
	var current: Dictionary = _statuses.get(id, {})
	var current_power := float(current.get("power", 0.0))
	# The strongest application supplies the damage until the effect expires.
	var replaces_damage: bool = current.is_empty() or power > current_power or (power == current_power and duration >= float(current["time"]))
	_statuses[id] = {
		"time": maxf(duration, current.get("time", 0.0)),
		"power": maxf(power, current_power),
		"tick": current.get("tick", 0.5),
		"peer": source_peer if replaces_damage else current.get("peer", 0),
	}
	if weapon_type != "":
		_last_weapon_type = weapon_type
	_refresh_status_tint()
	if is_instance_valid(_status_fx):
		_status_fx.wake()


static var _tops: Dictionary = {}


## How far above the feet the top of a creature's art is (at size 1).
static func _art_top(sheet: Texture2D) -> float:
	if not _tops.has(sheet):
		var top := -52.0
		var image := sheet.get_image() if sheet else null
		if image:
			var cell := EnemyDB.frame_size(sheet)
			var used := image.get_region(Rect2i(0, 0, cell, cell)).get_used_rect()
			# The sprite's centre sits 23px above the feet.
			top = -23.0 + (used.position.y - cell / 2.0)
		_tops[sheet] = top
	return _tops[sheet]


## Names show for the strong, the recently hurt, and whatever the mouse is
## over; the rank and file stay unlabelled so a crowd is readable.
func _update_nameplate() -> void:
	var near_mouse: bool = get_global_mouse_position().distance_to(global_position + Vector2(0, -20)) < 36.0
	var show_bar: bool = rank > Rank.NORMAL or _since_hurt < 4.0 or near_mouse or custom_name != ""
	var target_alpha := 1.0 if show_bar else 0.0
	_nameplate.modulate.a = move_toward(_nameplate.modulate.a, target_alpha, 0.35)


## Camp goblins: the camp they belong to, where it stands, and whether the
## camp has been wronged (then they fight like any monster).
var camp := ""
var home_spot := Vector2.ZERO
var angered := false
## A wild mount being won over (WildMounts): treats it has eaten, and how
## long it stands eating the last one, unafraid.
var trust := 0
var calm_left := 0.0


## A wild animal rather than a monster.
func is_wild() -> bool:
	return _data.get("wild", "") != ""


## Struck in the last few seconds: a wild animal will not come near.
func frightened() -> bool:
	return _since_hurt < 5.0


## Stands still for a while, unafraid, facing `toward` (a treat being eaten).
func calm(seconds: float, toward: Vector2) -> void:
	calm_left = seconds
	_pick_wander()
	_direction = Vector2.ZERO
	velocity = Vector2.ZERO
	if absf(toward.x - global_position.x) > 4.0:
		_visual.scale.x = absf(_visual.scale.x) * signf(toward.x - global_position.x)


## Wild animals graze and wander, start at anything that comes close, and
## bolt when hurt; those that "defend" turn and fight once struck. Returns
## true when it has decided the animal's move this frame.
func _wild_turn(delta: float, has_target: bool, to_target: Vector2, distance: float) -> bool:
	var hurt: bool = _since_hurt < 5.0
	if hurt:
		# A blow undoes any trust won with treats.
		trust = 0
		calm_left = 0.0
	elif calm_left > 0.0:
		# Eating a treat: it stands where it is, whoever comes near.
		calm_left -= delta
		velocity = Vector2.ZERO
		if has_target and absf(to_target.x) > 4.0:
			_visual.scale.x = absf(_visual.scale.x) * signf(to_target.x)
		return true
	if _data["wild"] == "defend" and hurt:
		return false
	# Goblins of a camp: at peace until one of them is struck, then the
	# whole camp takes up arms (see GoblinCamps).
	if _data["wild"] == "neutral":
		if hurt and not angered:
			angered = true
			for node in get_tree().get_nodes_in_group("enemies"):
				var kin := node as Enemy
				if kin and kin != self and kin.camp != "" and kin.camp == camp:
					kin.angered = true
		if angered:
			return false
		if state != State.WANDER:
			_pick_wander()
		# Stays near its tents.
		if home_spot != Vector2.ZERO and global_position.distance_to(home_spot) > 150.0:
			_direction = (home_spot - global_position).normalized()
		velocity = _direction * _speed * 0.25 * _ground_speed
		if _state_time_left == 0.0:
			_pick_wander()
		return true
	if state in [State.STAGGER, State.DEAD]:
		return false
	# Each treat a wild mount has eaten lets you come that much closer at speed.
	var scared: bool = has_target and (hurt or (distance < 90.0 / (1.0 + trust) and target.velocity.length() > 160.0))
	if scared:
		state = State.CHASE
		velocity = -to_target.normalized() * _speed * (1.25 if hurt else 0.9) * _ground_speed
		_avoid_getting_stuck(delta)
		return true
	if state != State.WANDER:
		_pick_wander()
	velocity = _direction * _speed * 0.3 * _ground_speed
	if _state_time_left == 0.0:
		_pick_wander()
	return true


## Stops hunting the player and wanders off (the Night Veil relic).
func lose_track() -> void:
	if state in [State.CHASE, State.WINDUP, State.LUNGE, State.RECOVER]:
		_visual.modulate = _tint
		_pick_wander()


## Parried: reeling and open to a finisher for a moment.
func expose(seconds: float, source_peer: int = 0) -> void:
	if state == State.DEAD:
		return
	if net_puppet:
		exposed_left = seconds * (0.6 if rank >= Rank.MINIBOSS else 1.0)
		if SharedWorld.current:
			SharedWorld.current.forward(self, "expose", {"d": seconds})
		return
	exposed_left = seconds * (0.6 if rank >= Rank.MINIBOSS else 1.0)
	stun(seconds * 0.8, source_peer)
	queue_redraw()


## Freezes the enemy in place. Bosses shake it off sooner.
func stun(seconds: float, source_peer: int = 0) -> void:
	if state == State.DEAD:
		return
	if net_puppet:
		if SharedWorld.current:
			SharedWorld.current.forward(self, "stun", {"d": seconds})
		return
	var effective := seconds * (0.4 if rank >= Rank.MINIBOSS else 1.0)
	var extra := effective - (_state_time_left if state == State.STAGGER else 0.0)
	if SharedWorld.current and extra > 0.0:
		SharedWorld.current.credit_enemy(self, source_peer if source_peer != 0 else Net.my_id(), "control", minf(extra * 0.13, 0.26))
	_enter(State.STAGGER, effective)
	velocity = Vector2.ZERO
	_visual.modulate = Color(0.7, 0.9, 1.3)
	var tween := create_tween()
	tween.tween_interval(seconds)
	tween.tween_callback(func() -> void: _visual.modulate = _tint)


func has_status(id: String) -> bool:
	return _statuses.has(id)


## Takes an ailment off and says what it was ({} if it had none), for the
## reactions between ailments (PatternRunner.react).
func consume_status(id: String) -> Dictionary:
	var status: Dictionary = _statuses.get(id, {})
	if not status.is_empty():
		_statuses.erase(id)
		_refresh_status_tint()
	return status


## Knocked into the air: it hangs there, unable to act and open to harder
## blows, then drops. Bosses and the great are too heavy to lift.
func launch(seconds: float) -> void:
	if state == State.DEAD:
		return
	stun(seconds)
	if net_puppet or rank >= Rank.MINIBOSS:
		return
	broken_left = maxf(broken_left, seconds)
	if _aloft and _aloft.is_valid():
		_aloft.kill()
	_aloft = create_tween()
	_aloft.tween_property(_visual, "position:y", -30.0, seconds * 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_aloft.tween_property(_visual, "position:y", 0.0, seconds * 0.4).set_delay(seconds * 0.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)


## Held down in quicksand for a while.
func sink(seconds: float) -> void:
	sunk_left = maxf(sunk_left, seconds)


## Called when this enemy's attack has hurt the player.
func on_dealt_damage(amount: float) -> void:
	if has_trait("lifesteal") and state != State.DEAD:
		health.heal(amount * 0.5)


# --- attacks

func _in_attack_range(distance: float) -> bool:
	return distance < _attack["range"]


## Carries out the attack once the wind-up ends.
func _strike(has_target: bool) -> void:
	match _attack["kind"]:
		"lunge", "charge", "swoop":
			# Off it goes: dust kicked up behind, the air torn in front.
			var dust: Array[Color] = [Color(0.55, 0.48, 0.38), Color(0.42, 0.36, 0.28)]
			Debris.spawn(get_parent(), global_position - _direction * 10.0, dust, 6 if _attack["kind"] == "charge" else 3)
			FX.play(get_parent(), global_position + _direction * 14.0, "wind", "burst", _attack.get("color", Color(1.0, 0.95, 0.85)), 26.0)
			_enter(State.LUNGE, _attack.get("time", lunge_time))
		"swipe", "thrust":
			_swipe(_attack.get("arc", 110.0))
			_enter(State.RECOVER, _attack["recover"])
		"combo":
			# Several quick swipes, each with a short wind-up of its own.
			if _combo_left <= 0:
				_combo_left = int(_attack.get("count", 3))
			_combo_left -= 1
			_swipe(_attack.get("arc", 100.0))
			velocity = _direction * 120.0
			if _combo_left > 0:
				_enter(State.WINDUP, _attack.get("gap", 0.16))
				_visual.modulate = Color(1.5, 0.7, 0.6)
			else:
				_enter(State.RECOVER, _attack["recover"])
		"pounce":
			if has_target:
				_pounce_from = global_position
				var reach: float = _attack["range"] * 1.15
				_pounce_to = global_position + (target.global_position - global_position).limit_length(reach)
				_pouncing = true
			_enter(State.LUNGE, _attack.get("time", 0.4))
		"spit":
			if has_target:
				var shots: int = _attack.get("count", 3)
				var shot_spread := deg_to_rad(_attack.get("spread", 30.0))
				var aim := global_position.direction_to(target.global_position)
				for i in shots:
					var angle := -shot_spread / 2.0 + shot_spread * i / maxf(shots - 1, 1)
					EnemyProjectile.fire(self, target, _attack, _current_damage() * 0.7, aim.rotated(angle))
			_enter(State.RECOVER, _attack["recover"])
		"spin":
			_blast()
			# Whirling round: turned this way and that, a mirror at a time
			# (never rotated, so its pixels stay square).
			var spin := create_tween()
			for k in 4:
				spin.tween_callback(func() -> void: _visual.scale.x = -_visual.scale.x)
				spin.tween_interval(0.075)
			_enter(State.RECOVER, _attack["recover"])
		"burrow":
			_visual.modulate.a = 1.0
			_blast()
			if target and not target.is_dead() and target.global_position.distance_to(global_position) < _attack["radius"]:
				target.velocity = Vector2(0, -1).rotated(randf_range(-1.0, 1.0)) * 260.0
			_enter(State.RECOVER, _attack["recover"])
		"shoot":
			if has_target:
				EnemyProjectile.fire(self, target, _attack, _current_damage())
			_enter(State.RECOVER, _attack["recover"])
		"slam", "cloud":
			_blast()
			if _attack["kind"] == "cloud":
				_spawn_ground_hazard(global_position, _attack["radius"], _attack["linger"], _attack["color"], _attack["status"], _current_damage())
			_enter(State.RECOVER, _attack["recover"])
		"explode":
			_blast()
			health.take_damage(health.current)
	queue_redraw()


## A swipe in front: claw marks sweep across, and the player is hit if
## inside its reach and angle.
func _swipe(arc_degrees: float) -> void:
	var reach: float = _attack.get("reach", _attack["range"])
	var claws := 1 if _attack["kind"] == "thrust" else int(_attack.get("claws", 3))
	ClawSwipe.spawn(get_parent(), global_position, _direction, reach, arc_degrees, _attack.get("color", Color(1.0, 0.92, 0.8)), claws)
	Audio.play("swing", -10.0, 0.2)
	if SharedWorld.current:
		SharedWorld.current.share_strike(self, {"k": "swipe", "r": reach, "a": arc_degrees, "c": _attack.get("color", Color(1.0, 0.92, 0.8)), "cl": claws})
	if target == null or target.is_dead():
		return
	var offset := target.global_position - global_position
	if offset.length() > reach + 12.0:
		return
	if offset.length() > body_radius + 8.0 and absf(_direction.angle_to(offset)) > deg_to_rad(arc_degrees) / 2.0:
		return
	if _hit_target(_current_damage()) and _attack.has("knockback"):
		target.velocity = _direction * _attack["knockback"]


## An area attack centred on this enemy.
func _blast(radius: float = -1.0) -> void:
	if radius < 0.0:
		radius = _attack["radius"]
	var color: Color = _attack.get("color", Color(1.0, 0.6, 0.3))
	RingBurst.spawn(get_parent(), global_position, color, radius)
	FX.play(get_parent(), global_position, BLAST_LOOKS.get(_attack["kind"], "earth"), "burst", color, radius)
	HitSpark.spawn(get_parent(), global_position + Vector2(0, -10), color, true)
	if SharedWorld.current:
		SharedWorld.current.share_strike(self, {"k": "blast", "r": radius, "c": color})
	if target and not target.is_dead() and target.global_position.distance_to(global_position) < radius:
		if _hit_target(_current_damage()):
			target.shake_camera(7.0)
			if _attack.has("knockback"):
				target.velocity = global_position.direction_to(target.global_position) * _attack["knockback"]


## Damages the player and applies this enemy's on-hit status. Returns whether
## the blow landed (it may have been dodged).
func _hit_target(amount: float) -> bool:
	# Land held by the Heartroots: monsters strike softer there.
	var roots := get_tree().get_first_node_in_group("heartroots") as Heartroots
	if roots and roots.holds(global_position):
		amount *= 0.85
	target.incoming_blow = PlayerWounds.blow_from(self)
	if not target.take_damage(amount, global_position, level, Elements.attack_element(enemy_id)):
		return false
	on_dealt_damage(amount)
	var effects: Array = [_data.get("touch", {}), _attack.get("status", {}) if not _attack["kind"] in ["shoot", "spit"] else {}]
	for modifier in modifiers:
		effects.append(MODIFIERS[modifier].get("touch", {}))
	for effect: Dictionary in effects:
		if not effect.is_empty():
			var power: float = effect["power"] if effect["status"] == "chill" else effect["power"] * amount
			target.apply_status(effect["status"], effect["duration"], power)
	return true


# --- buffs

func _current_damage() -> float:
	var damage := _damage
	if has_trait("enrage") and health.current < health.max_health * 0.4:
		damage *= 1.3
	if has_trait("pack"):
		damage *= 1.0 + 0.08 * _allies_near(180.0, 3)
	return damage


func _speed_multiplier() -> float:
	var multiplier := 1.0
	if has_trait("enrage") and health.current < health.max_health * 0.4:
		multiplier *= 1.4
	if has_trait("pack"):
		multiplier *= 1.0 + 0.08 * _allies_near(180.0, 3)
	if _inspired():
		multiplier *= 1.25
	return multiplier


func _allies_near(reach: float, most: int) -> int:
	var count := 0
	for node: Enemy in _crowd_near(reach):
		if node != self and node.global_position.distance_to(global_position) < reach:
			count += 1
	return mini(count, most)


## Whether an ally with the "inspire" trait is close by.
func _inspired() -> bool:
	for node: Enemy in _crowd_near(220.0):
		var other := node
		if other and other != self and other.has_trait("inspire") and other.global_position.distance_to(global_position) < 220.0:
			return true
	return false


## Hunters that read the ground: they follow the player's prints in snow,
## sand, mud and ash when they come across a fresh trail.
const TRACKERS: Array[String] = ["rot_hound", "cinder_hound", "jackal", "grey_wolf", "alpha_wolf", "frost_wolf", "thorn_stalker", "void_stalker", "crimson_lynx", "bear", "ice_bear"]
const TRAIL_REACH := 240.0
var _trail_left := 0.0
var _trail_lead := Vector2.INF
var _trail_told := -100.0


## Wandering, a tracker that finds the player's fresh prints follows them,
## nose down, at a lope, until it catches the scent and gives chase.
func _follow_trail(delta: float) -> void:
	if not enemy_id in TRACKERS:
		return
	_trail_left -= delta
	if _trail_left <= 0.0:
		_trail_left = 0.5
		_trail_lead = Footsteps.trail_lead(global_position, TRAIL_REACH)
		if _trail_lead != Vector2.INF and _gave_up_left == 0.0:
			var now := Time.get_ticks_msec() / 1000.0
			if now - _trail_told > 20.0:
				_trail_told = now
				DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -16), "Picks up your trail", Color(0.9, 0.78, 0.55), 11)
	if _trail_lead == Vector2.INF or _gave_up_left > 0.0 or global_position.distance_to(_trail_lead) < 10.0:
		return
	_direction = global_position.direction_to(_trail_lead)
	velocity = _direction * _speed * 0.75 * _ground_speed
	_state_time_left = maxf(_state_time_left, 0.6)


func _pursue(to_target: Vector2, distance: float, delta: float) -> void:
	var shooter := _is_shooter()
	_chase_think_left -= delta
	_route_cooldown -= delta
	if _chase_target != target.get_instance_id():
		_reset_pursuit()
		_chase_target = target.get_instance_id()
		_chase_side = 1.0 if hash(get_instance_id()) % 2 == 0 else -1.0
	if _chase_think_left <= 0.0:
		_chase_think_left = 0.1 + float(get_instance_id() % 5) * 0.008
		_place_in_fight(to_target, distance, shooter)
	var close_enough := distance <= float(_attack["range"]) * 0.9 if shooter else _in_attack_range(distance)
	var mask := TerrainTiles.WALL_COLLISION if shooter else collision_mask
	if close_enough and not _backing_up and not _flanking and not _holding_position and _clear_line(global_position, target.global_position, mask):
		if _wait_for_elite_attack():
			velocity = Vector2.ZERO
			return
		_chase_time = 0.0
		_reset_pursuit()
		_enter(State.WINDUP, windup_time)
		velocity = Vector2.ZERO
		_visual.modulate = Color(1.8, 0.5, 0.5)
		# A glint over its head: the blow is coming.
		FeelFX.glint(global_position + Vector2(0, -34.0 * float(RANK_DATA[rank]["size"])), Color(1.0, 0.45, 0.35) if rank >= Rank.CHAMPION else Color(1.0, 0.9, 0.5))
		return
	if _tired_of_chasing(delta):
		_pick_wander()
		_direction = -to_target.normalized()
		_state_time_left = 2.0
		_gave_up_left = 8.0
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -14), "Gives up", Color(0.8, 0.8, 0.72), 11)
		return
	var heading := _chase_direction()
	if _chase_waypoints.is_empty() and not _holding_position and not _backing_up and (has_trait("erratic") or spread):
		_weave += delta * (7.0 if has_trait("erratic") else 4.5)
		heading = heading.rotated(sin(_weave) * (0.9 if has_trait("erratic") else 0.7))
	var pace := _speed * _speed_multiplier()
	var push := Vector2.ZERO if _holding_position else _chase_push.limit_length(pace * (0.4 if _chase_waypoints.is_empty() else 0.12))
	velocity = (heading * pace + push) * _ground_speed
	_try_blink(delta, to_target, distance)


func _is_elite_heavy() -> bool:
	return rank in [Rank.ELITE, Rank.CHAMPION] and (is_area_attack() or _attack["kind"] in ["charge", "spit", "pounce", "combo"])


func _wait_for_elite_attack() -> bool:
	if not _is_elite_heavy():
		return false
	if _elite_retry_left > 0.0:
		return true
	for other: Node in get_tree().get_nodes_in_group("enemies"):
		var ally := other as Enemy
		if ally == self or ally.target != target or not ally._is_elite_heavy() or ally.state == State.DEAD:
			continue
		if ally.global_position.distance_squared_to(global_position) > 330.0 * 330.0:
			continue
		if ally._elite_heavy_left > 0.0 or ally.state in [State.WINDUP, State.LUNGE]:
			_elite_retry_left = 0.18
			return true
	_elite_heavy_left = windup_time + 0.45
	return false


func incoming_charge_seconds(at: Vector2) -> float:
	if dormant or state in [State.DEAD, State.STAGGER]:
		return INF
	if brain:
		var left := _net_charge_left if net_puppet else brain.charge_left()
		return EnemyProjectile.approach_time(at - global_position, velocity, body_radius + 20.0, left)
	if _attack["kind"] == "charge" and state == State.LUNGE and not _has_hit:
		return EnemyProjectile.approach_time(at - global_position, velocity, body_radius + 13.0, _state_time_left)
	return INF


func _is_shooter() -> bool:
	return _attack["kind"] in ["shoot", "spit"]


func _place_in_fight(to_target: Vector2, distance: float, shooter: bool) -> void:
	var at := global_position
	var prey := target.global_position
	var radial := to_target.normalized() if distance > 1.0 else _direction
	var reach := float(_attack["range"])
	var was_flanking := _flanking
	_chase_goal = prey
	_holding_position = false
	_flanking = false
	_chase_push = Vector2.ZERO
	var lead: Enemy
	var lead_distance := distance * distance
	for node: Enemy in _crowd_near(maxf(body_radius + _crowd_widest + 64.0, 145.0)):
		var other := node
		if other == null or other == self or other.state == State.DEAD or other.dormant:
			continue
		var offset := at - other.global_position
		var spacing := body_radius + other.body_radius + (64.0 if spread and other.faction == faction else 8.0)
		var gap := offset.length_squared()
		if gap > 0.0001 and gap < spacing * spacing:
			var length := sqrt(gap)
			_chase_push += offset / length * (spacing - length) * 6.0
		if shooter or gap > 145.0 * 145.0 or other.target != target or other._is_shooter() or other.fleeing or other.cowed > 0.0:
			continue
		if not other.state in [State.CHASE, State.WINDUP, State.LUNGE, State.RECOVER] or (other.faction != faction and faction != "" and other.faction != ""):
			continue
		var from_prey := other.global_position.distance_squared_to(prey)
		if from_prey < lead_distance or (is_equal_approx(from_prey, lead_distance) and other.get_instance_id() < get_instance_id()):
			lead = other
			lead_distance = from_prey
	if shooter:
		# Keep backing up until there is room to stand and wind up a shot.
		_backing_up = distance < reach * (0.56 if _backing_up else 0.4)
		if _backing_up:
			var retreat := _open_step(-radial, [0.0, 0.65, 1.05], CHASE_LOOK_AHEAD)
			if retreat != Vector2.ZERO:
				_chase_goal = at + retreat * CHASE_LOOK_AHEAD
			else:
				# A cornered archer can still defend itself.
				_backing_up = false
	elif lead:
		var lead_side := prey.direction_to(lead.global_position)
		# Enemies already on different sides can go straight in.
		if was_flanking or lead_side.dot(-radial) > 0.84:
			var radius := maxf(reach * 0.78, body_radius + lead.body_radius + 12.0)
			var offset_side := lead_side.cross(at - lead.global_position)
			var preferred := signf(offset_side) if absf(offset_side) > 5.0 else _chase_side
			if was_flanking:
				preferred = _flank_side
			for side in [preferred, -preferred]:
				var spot := prey + lead_side.rotated(side * 0.9) * radius
				if ROUTE.clear(self, at, spot):
					_chase_goal = spot
					_flanking = at.distance_squared_to(spot) > 16.0 * 16.0
					_flank_side = side
					break
			if _chase_goal == prey and at.distance_to(lead.global_position) < body_radius + lead.body_radius + 18.0:
				_holding_position = true
	if _holding_position:
		_chase_waypoints.clear()
		_chase_heading = Vector2.ZERO
		return
	var probe := _chase_goal if not _chase_waypoints.is_empty() else at + (_chase_goal - at).limit_length(CHASE_LOOK_AHEAD)
	var direct := ROUTE.clear(self, at, probe)
	if direct or _route_goal.distance_squared_to(_chase_goal) > 88.0 * 88.0 or \
			(not _chase_waypoints.is_empty() and not ROUTE.clear(self, at, _chase_waypoints[0])):
		_chase_waypoints.clear()
	if not direct and _chase_waypoints.is_empty():
		if _route_cooldown <= 0.0 and ROUTE.take_search_slot():
			_chase_waypoints = ROUTE.find(self, _chase_goal)
			_route_goal = _chase_goal
			_route_cooldown = 0.45
		if _chase_waypoints.is_empty():
			var step := _open_step(at.direction_to(_chase_goal), [0.0, 0.65, 1.05, 1.57, 2.05], CHASE_LOOK_AHEAD)
			if step != Vector2.ZERO:
				_chase_waypoints.append(at + step * CHASE_LOOK_AHEAD)
				_route_goal = _chase_goal
	_chase_heading = at.direction_to(_chase_goal)


func _open_step(heading: Vector2, angles: Array, reach: float) -> Vector2:
	for angle: float in angles:
		var first := heading.rotated(angle * _chase_side)
		if ROUTE.clear(self, global_position, global_position + first * reach):
			return first
		if angle != 0.0:
			var second := heading.rotated(-angle * _chase_side)
			if ROUTE.clear(self, global_position, global_position + second * reach):
				return second
	return Vector2.ZERO


func _chase_direction() -> Vector2:
	while not _chase_waypoints.is_empty() and global_position.distance_squared_to(_chase_waypoints[0]) < 6.0 * 6.0:
		_chase_waypoints.pop_front()
	if not _chase_waypoints.is_empty():
		return global_position.direction_to(_chase_waypoints[0])
	return _chase_heading


func _reset_pursuit() -> void:
	_chase_target = 0
	_chase_think_left = 0.0
	_chase_waypoints.clear()
	_route_goal = Vector2.INF
	_route_cooldown = 0.0
	_chase_heading = Vector2.ZERO
	_holding_position = false
	_flanking = false
	_flank_side = 0.0
	_backing_up = false


func _try_blink(delta: float, to_target: Vector2, distance: float) -> void:
	if not has_trait("blink") or sunk_left > 0.0:
		return
	_blink_left -= delta
	if _blink_left > 0.0 or distance < 140.0:
		return
	_blink_left = randf_range(3.5, 5.5)
	var landing := target.global_position - to_target.normalized().rotated(randf_range(-1.2, 1.2)) * 150.0
	# Never through a wall: only to a spot in plain sight of both.
	if not _clear_line(global_position, landing) or not _clear_line(landing, target.global_position):
		return
	RingBurst.spawn(get_parent(), global_position + Vector2(0, -14), Color(0.7, 0.9, 1.0), 40.0)
	global_position = landing
	_reset_pursuit()
	RingBurst.spawn(get_parent(), global_position + Vector2(0, -14), Color(0.7, 0.9, 1.0), 40.0)


## Whether nothing solid (a wall) stands between two points.
func _clear_line(from: Vector2, to: Vector2, mask: int = TerrainTiles.WALL_COLLISION) -> bool:
	var query := PhysicsRayQueryParameters2D.create(from, to, mask)
	query.exclude = [get_rid()]
	return get_world_2d().direct_space_state.intersect_ray(query).is_empty()


## The modifiers that act on their own over time.
func _update_modifiers(delta: float) -> void:
	var has_target: bool = target != null and not target.is_dead()
	if "frozen_aura" in modifiers and has_target:
		_aura_left -= delta
		if _aura_left <= 0.0:
			_aura_left = 0.5
			if target.global_position.distance_to(global_position) < FROZEN_AURA_RADIUS:
				target.apply_status("chill", 1.0, 0.3)
	if "molten" in modifiers and has_target and velocity.length() > 20.0:
		_molten_left -= delta
		if _molten_left <= 0.0:
			_molten_left = 0.7
			_spawn_ground_hazard(global_position, 34.0, 3.0, MODIFIERS["molten"]["color"], {"status": "burn", "duration": 2.0, "power": 0.25}, _damage * 0.5, brain != null)
	if "summoner" in modifiers and has_target and state == State.CHASE:
		_summon_left -= delta
		if _summon_left <= 0.0 and _minions < SUMMON_LIMIT:
			_summon_left = SUMMON_SECONDS
			if call_minion():
				_minions += 1
				RingBurst.spawn(get_parent(), global_position, MODIFIERS["summoner"]["color"], 60.0)


## What some modifiers leave behind when the enemy dies.
## Plays one of this creature's own sounds where it stands. Bosses and the
## bigger ranks sound deeper.
func _voice(kind: String, volume_db: float) -> void:
	var deeper := 0.72 if boss_id != "" else (0.85 if rank >= Rank.CHAMPION else (0.93 if rank == Rank.ELITE else 1.0))
	Audio.play_creature(enemy_id, kind, global_position, volume_db + (3.0 if boss_id != "" else 0.0), deeper)


## Calls out now and then, and its feet fall as it walks, near the player
## only. On soft ground (snow, sand, mud, ash) it leaves prints.
func _sound_life(delta: float) -> void:
	_hurt_quiet = maxf(_hurt_quiet - delta, 0.0)
	var near: bool = target != null and is_instance_valid(target) and global_position.distance_squared_to(target.global_position) < 700.0 * 700.0
	if not near:
		return
	_call_in -= delta
	if _call_in <= 0.0:
		var wild: bool = has_trait("wild") or _data.has("wild")
		_call_in = randf_range(6.0, 14.0) if wild else randf_range(4.0, 10.0)
		_voice("idle", -9.0)
	var moved := velocity.length() * delta
	if moved > 0.4:
		_stride += moved
		var stride_length := 30.0 * maxf(_visual.scale.x, 0.6) * (1.6 if rank >= Rank.MINIBOSS else 1.0)
		if _stride >= stride_length:
			_stride = 0.0
			_voice("step", -17.0 if rank < Rank.MINIBOSS else -9.0)
			Footsteps.print_for(enemy_id, global_position, velocity)


func _spawn_ground_hazard(at: Vector2, radius: float, duration: float, color: Color, status: Dictionary, damage: float, share: bool = true) -> void:
	var zone := HazardZone.spawn(get_parent(), at, target, radius, duration, color, status, damage)
	if brain:
		brain.track_hazard(zone)
	if share and SharedWorld.current:
		SharedWorld.current.share_strike(self, {"k": "cloud", "p": at, "r": radius, "l": duration, "c": color,
			"st": status, "dmg": damage, "boss_source": net_id if brain else 0})


func _death_effects() -> void:
	if "explosive" in modifiers:
		var color: Color = MODIFIERS["explosive"]["color"]
		RingBurst.spawn(get_parent(), global_position, color, 110.0)
		HitSpark.spawn(get_parent(), global_position + Vector2(0, -10), color, true)
		if target and not target.is_dead() and target.global_position.distance_to(global_position) < 110.0:
			target.incoming_blow = {"kind": "burn"}
			target.take_damage(_damage * 1.5, global_position, level)
	if "poisonous" in modifiers and target:
		HazardZone.spawn(get_parent(), global_position, target, 100.0, 5.0, MODIFIERS["poisonous"]["color"], {"status": "poison", "duration": 3.0, "power": 0.3}, _damage)


## Water slows walkers to a wade; fliers do not care.
func _read_ground(delta: float) -> void:
	_ground_left -= delta
	if _ground_left > 0.0:
		return
	_ground_left = 0.25
	var world: World = get_tree().get_first_node_in_group("world")
	# Rooms off the map are far above the world; their ground is never water.
	if world == null or _data.get("flying", false) or Room.holds(global_position):
		_ground_speed = 1.0
		if in_water:
			_swim(false, false)
		in_water = false
		return
	var tile := world.tile_type_at_position(global_position)
	in_water = TerrainTiles.is_water(tile)
	_ground_speed = 0.55 if in_water else 1.0
	_swim(in_water, tile == TerrainTiles.Type.DEEP_WATER)


## Swims rather than walks on water: sunk to its middle with the body below
## the surface hidden, a wake round it.
var _wake: Node2D


func _swim(swimming: bool, deep: bool) -> void:
	var sink := Look.wade(_look, _animator.sheet, swimming, deep)
	_visual.position.y = roundf(sink * absf(_visual.scale.y))
	if swimming and _wake == null:
		_wake = Look.Wake.new()
		_wake.width = clampf(body_radius * 2.2, 14.0, 90.0)
		_wake.z_index = 1
		add_child(_wake)
	if _wake:
		_wake.visible = swimming


## If chasing has not moved the enemy for a while, it heads off sideways
## for a moment to get around whatever is in the way.
func _avoid_getting_stuck(delta: float) -> void:
	if _detour_left > 0.0:
		_detour_left -= delta
		velocity = _detour * _speed * _ground_speed
		return
	if velocity.length() > 20.0 and get_real_velocity().length() < 6.0:
		_stuck_time += delta
	else:
		_stuck_time = 0.0
	if _stuck_time > 0.5:
		_stuck_time = 0.0
		_detour = velocity.normalized().rotated(PI / 2.0 * (1.0 if randf() < 0.5 else -1.0))
		_detour_left = 0.7


# --- internals

func _update_statuses(delta: float) -> void:
	if _statuses.is_empty():
		return
	for id: String in _statuses.keys():
		var status: Dictionary = _statuses[id]
		status["time"] -= delta
		if id != "chill":
			status["tick"] -= delta
			if status["tick"] <= 0.0:
				status["tick"] += 0.5
				var amount: float = maxf(status["power"] * 0.5, 1.0)
				var peer := int(status.get("peer", 0))
				DamageNumber.spawn(get_parent(), global_position, amount, ItemDB.STATUSES[id]["color"], false, health.max_health, peer != 0 and peer != Net.my_id())
				_credit_damage(amount, peer if peer != 0 else Net.my_id())
				health.take_damage(amount)
				if health.is_dead():
					return
		if status["time"] <= 0.0:
			_statuses.erase(id)
	_refresh_status_tint()


## Tints the whole enemy toward the colour of the status it suffers.
func _refresh_status_tint() -> void:
	var tint := Color.WHITE
	for id: String in _statuses:
		tint = tint.lerp(ItemDB.STATUSES[id]["color"], 0.45)
	modulate = Color(tint, modulate.a)


func _enter(new_state: State, duration: float) -> void:
	state = new_state
	_state_time_left = duration


func _pick_wander() -> void:
	_reset_pursuit()
	_enter(State.WANDER, randf_range(1.2, 3.0))
	# Stand still about a third of the time.
	_direction = Vector2.ZERO if randf() < 0.35 else Vector2.from_angle(randf() * TAU)


## Small push away from nearby enemies so a pack does not stack on one spot.
## What a blow taught it.
func _learn(group: String, key: String) -> void:
	var seen: Dictionary = _lessons[group]
	seen[key] = int(seen.get(key, 0)) + 1


## Shouts what it learned to its kin nearby (now and then), who take it to
## heart and get ready for it.
func _warn(kind: String, words: String) -> void:
	if faction == "" or state == State.DEAD:
		return
	var now := Time.get_ticks_msec() / 1000.0
	if now - float(_warned.get(kind, -99.0)) < 6.0:
		return
	var heard := false
	for node in get_tree().get_nodes_in_group("enemies"):
		var other := node as Enemy
		if other and other != self and other.faction == faction and other.state != State.DEAD \
				and other.global_position.distance_to(global_position) < 340.0:
			other.hear_warning(kind, _lessons)
			heard = true
	if not heard:
		return
	_warned[kind] = now
	DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -14), words, Factions.LIST[faction]["color"], 12)


## Kin warned it: it learns what the warner learned and gets ready.
func hear_warning(kind: String, lessons: Dictionary) -> void:
	for group: String in lessons:
		for key: String in lessons[group]:
			var seen: Dictionary = _lessons[group]
			seen[key] = maxi(int(seen.get(key, 0)), 1)
	match kind:
		"ranged":
			spread = true
		"melee":
			if shield <= 0.0:
				shield_max = maxf(shield_max, health.max_health * 0.2)
				shield = shield_max
				if not "shielded" in modifiers:
					modifiers.append("shielded")
				RingBurst.spawn(get_parent(), global_position + Vector2(0, -14), MODIFIERS["shielded"]["color"], 36.0)
				queue_redraw()
		_:
			# Sorcery or an element: brace against it, and scatter.
			wards[kind] = maxf(float(wards.get(kind, 0.0)), 0.25)
			spread = true


## Allies who saw it die learn how it was killed.
func _witnessed() -> void:
	var style := Factions.style_of(_last_weapon_type)
	if faction == "" or style == "":
		return
	for node in get_tree().get_nodes_in_group("enemies"):
		var other := node as Enemy
		if other and other != self and other.faction == faction and other.global_position.distance_to(global_position) < 300.0:
			other._learn("styles", style)


## A badly hurt monster of a faction may run for it, to carry word home.
## Seconds a monster keeps running after you without landing or taking a
## blow, by rank; bosses and their like never tire.
const CHASE_PATIENCE := {Rank.NORMAL: 9.0, Rank.ELITE: 13.0, Rank.CHAMPION: 18.0}
var _chase_time := 0.0
## After giving up, a while before it takes up the chase again (a blow
## brings it straight back).
var _gave_up_left := 0.0


func _tired_of_chasing(delta: float) -> bool:
	if _since_hurt < 0.3:
		_chase_time = 0.0
	if not CHASE_PATIENCE.has(rank) or boss_id != "" or named_id != "" or lair_home != Vector2.INF or brain != null:
		return false
	_chase_time += delta
	return _chase_time > float(CHASE_PATIENCE[rank])


## How likely a monster is to come with a shield: one in twenty, a little
## more on Insane.
static func shield_chance() -> float:
	return 0.075 if Difficulty.current == "insane" else 0.05


func _maybe_flee() -> void:
	if _flee_checked or fleeing or faction == "" or rank >= Rank.MINIBOSS or boss_id != "" or is_fragment \
			or lair_home != Vector2.INF or health.current > health.max_health * 0.25:
		return
	_flee_checked = true
	# Only one in four turns tail when badly hurt.
	if randf() < 0.25:
		fleeing = true
		state = State.CHASE
		_visual.modulate = _tint
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -14), "Flees!", Color(0.9, 0.9, 0.75), 12)


func _flee(delta: float, to_target: Vector2, distance: float) -> void:
	velocity = -to_target.normalized() * _speed * 1.15 * _ground_speed if distance > 0.0 else Vector2.ZERO
	velocity += _separation() * 0.3
	if absf(velocity.x) > 1.0:
		_visual.scale.x = absf(_visual.scale.x) * signf(velocity.x)
	move_and_slide()
	_avoid_getting_stuck(delta)
	if distance > 620.0:
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -10), "Escaped", Color(0.8, 0.8, 0.7), 12)
		escape()
		queue_free()


## It got away alive: its faction hears all it learned.
func escape() -> void:
	if faction == "" or state == State.DEAD:
		return
	var told := false
	for group: String in _lessons:
		if not (_lessons[group] as Dictionary).is_empty():
			told = true
	if not told:
		return
	var factions: Factions = get_tree().get_first_node_in_group("factions")
	if factions:
		factions.report(faction, _lessons)
		_lessons = {"styles": {}, "elements": {}}


## Monsters sorted into square cells, rebuilt at most once a physics frame
## (or when monsters come or go), so each monster asks only the cells around
## it who is near instead of every monster there is: with 200 monsters that
## is a handful of checks each, not 40,000 in all.
const CROWD_CELL := 160.0
static var _crowd: Dictionary = {}
static var _crowd_frame := -1
static var _crowd_count := -1
## The widest monster in the cells, so spacing checks reach far enough.
static var _crowd_widest := 13.0


## The living monsters whose cells lie within `reach` of this one (self
## included; the caller checks the real distance).
func _crowd_near(reach: float) -> Array[Enemy]:
	var frame := Engine.get_physics_frames()
	var count := get_tree().get_node_count_in_group("enemies")
	if frame != _crowd_frame or count != _crowd_count:
		_crowd_frame = frame
		_crowd_count = count
		_crowd.clear()
		_crowd_widest = 13.0
		for node in get_tree().get_nodes_in_group("enemies"):
			var enemy := node as Enemy
			if enemy == null:
				continue
			var key := Vector2i((enemy.global_position / CROWD_CELL).floor())
			if not _crowd.has(key):
				_crowd[key] = []
			(_crowd[key] as Array).append(enemy)
			_crowd_widest = maxf(_crowd_widest, enemy.body_radius)
	var near: Array[Enemy] = []
	var span := ceili(reach / CROWD_CELL)
	var here := Vector2i((global_position / CROWD_CELL).floor())
	for x in range(here.x - span, here.x + span + 1):
		for y in range(here.y - span, here.y + span + 1):
			var cell: Variant = _crowd.get(Vector2i(x, y))
			if cell == null:
				continue
			# One freed since the cells were made is passed over.
			for enemy: Variant in cell:
				if is_instance_valid(enemy):
					near.append(enemy as Enemy)
	return near


func _separation() -> Vector2:
	var push := Vector2.ZERO
	for node: Enemy in _crowd_near(body_radius + _crowd_widest + 64.0):
		var other := node
		if other == null or other == self:
			continue
		var offset := global_position - other.global_position
		# Monsters who know the player shoots keep well apart.
		var spacing := body_radius + other.body_radius + (64.0 if spread and other.faction == faction else 8.0)
		if offset.length() < spacing and offset.length() > 0.01:
			push += offset.normalized() * (spacing - offset.length()) * 6.0
	return push


# --- the Lull Court's masks

const MASK_CRACKS := 3
## How much of a blow to the face gets through an unbroken mask.
const MASK_GLANCE := 0.2
## How fast the mask turns toward its prey (radians a second): slow enough
## to be got behind.
const MASK_TURN := 1.7
## The traits a noble can take from deaths it feeds on.
const FEEDING_TRAITS: Array[String] = ["regen", "lifesteal", "enrage", "blink"]


## The mask turns toward its prey, but not while it is mid-blow.
func _turn_mask(delta: float) -> void:
	_mask_said = maxf(_mask_said - delta, 0.0)
	if state == State.WINDUP or state == State.LUNGE or state == State.STAGGER:
		return
	var want := _mask_facing
	if target and state == State.CHASE:
		want = global_position.direction_to(target.global_position)
	elif _direction != Vector2.ZERO:
		want = _direction
	var turn := _mask_facing.angle_to(want)
	_mask_facing = _mask_facing.rotated(clampf(turn, -MASK_TURN * delta, MASK_TURN * delta))
	queue_redraw()


## A blow against a masked noble: from behind it lands double; to the face
## it glances off, unless it is hard enough to crack the porcelain.
func _masked_blow(amount: float, knockback: Vector2, critical: bool) -> float:
	var behind: bool = knockback != Vector2.ZERO and knockback.normalized().dot(_mask_facing) > 0.3
	if behind:
		if _mask_said <= 0.0:
			_mask_said = 3.0
			DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -34), "From behind!", Color(1.0, 0.85, 0.4), 13)
		return amount * 2.0
	if mask_left <= 0:
		# The bare face beneath: worse to look at, easier to hurt.
		return amount * 1.25
	if critical or knockback.length() > 380.0:
		crack_mask()
		return amount * 0.6
	_glanced = true
	if _mask_said <= 0.0:
		_mask_said = 3.0
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -34), "Glances off the mask", Color(0.92, 0.9, 0.86), 12)
	HitSpark.spawn(get_parent(), global_position + Vector2(0, -44), Color(0.95, 0.94, 0.9), false)
	return amount * MASK_GLANCE


## One crack in the mask; the last one breaks it.
func crack_mask() -> void:
	if mask_left <= 0:
		return
	mask_left -= 1
	Audio.play_note("hit", 1.8, -6.0)
	HitSpark.spawn(get_parent(), global_position + Vector2(0, -44), Color.WHITE, true)
	if mask_left > 0:
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -40), "Mask cracked (%d left)" % mask_left, Color(0.95, 0.94, 0.9), 13)
	else:
		break_mask()
	queue_redraw()


## The mask breaks (the last crack, or a finisher): white shards, a scream,
## and the face beneath takes blows a quarter harder.
func break_mask() -> void:
	mask_left = 0
	_glanced = false
	RingBurst.spawn(get_parent(), global_position + Vector2(0, -40), Color(0.96, 0.95, 0.92), 70.0)
	DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -48), "THE MASK SHATTERS", Color(1.0, 0.45, 0.45), 15, true)
	_voice("hurt", 2.0)
	_tint = _tint.lerp(Color(1.0, 0.75, 0.75), 0.4)
	_visual.modulate = _tint
	Events.codex_event.emit("masks_broken", 1)
	queue_redraw()


## A death close by: a masked noble breathes it in, heals, and grows a
## little worse (up to three times).
func _on_death_nearby(info: Dictionary) -> void:
	if state == State.DEAD or not is_inside_tree():
		return
	var at: Vector2 = info.get("position", Vector2.INF)
	if at.distance_to(global_position) > 320.0 or at.distance_to(global_position) < 1.0:
		return
	health.heal(health.max_health * 0.2)
	if _fed < 3:
		var options: Array[String] = []
		for id in FEEDING_TRAITS:
			if not id in _traits:
				options.append(id)
		if not options.is_empty():
			var gained: String = options.pick_random()
			_traits.append(gained)
			_fed += 1
			DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -52), "Feeds... (%s)" % gained.capitalize(), Color(0.95, 0.5, 0.55), 13)
			RingBurst.spawn(get_parent(), at + Vector2(0, -10), Color(0.95, 0.4, 0.45), 40.0)
	Events.codex_event.emit("noble_fed", 1)


## Where the mask looks: a faint pale wedge on the ground ahead of it, and
## the cracks it can still take as porcelain chips at the wedge's edge.
func _draw_gaze() -> void:
	var reach := body_radius + 30.0
	var shot_spread := deg_to_rad(55.0)
	var base := _mask_facing.angle()
	draw_set_transform(Vector2(0, 2), 0.0, Vector2(1.0, 0.5))
	var points := PackedVector2Array([Vector2.ZERO])
	for k in 9:
		points.append(Vector2.from_angle(base - shot_spread + shot_spread * 2.0 * k / 8.0) * reach)
	PX.poly(self, points, Color(0.96, 0.95, 0.9, 0.12 if mask_left > 0 else 0.05))
	for k in 9:
		var a := Vector2.from_angle(base - shot_spread + shot_spread * 2.0 * k / 8.0) * reach
		draw_rect(Rect2(a.round(), Vector2(2, 2)), Color(0.96, 0.95, 0.9, 0.35))
	for k in MASK_CRACKS:
		var chip := (Vector2.from_angle(base - 0.3 + 0.3 * k) * (reach + 7.0)).round()
		var whole: bool = k < mask_left
		draw_rect(Rect2(chip - Vector2(2, 2), Vector2(5, 5)), Color(0.08, 0.06, 0.1, 0.8))
		draw_rect(Rect2(chip - Vector2(1, 1), Vector2(3, 3)), Color(0.97, 0.96, 0.92) if whole else Color(0.55, 0.2, 0.25))
	draw_set_transform(Vector2.ZERO)


## Outlines it in flickering red for a few seconds, over its rank's own
## edge: it is what keeps the player from sleeping. Its own edge comes back
## after.
func warn_outline(seconds: float = 4.0) -> void:
	if _look == null or state == State.DEAD:
		return
	if _warn_saved.is_empty():
		_warn_saved = [_look.get_shader_parameter("edge"), _look.get_shader_parameter("glint"), _look.get_shader_parameter("pattern")]
	_look.set_shader_parameter("edge", Color(1.0, 0.22, 0.18, 1.0))
	_look.set_shader_parameter("glint", Color(1.0, 0.78, 0.62, 1.0))
	_look.set_shader_parameter("pattern", 2)
	_warn_token += 1
	get_tree().create_timer(seconds).timeout.connect(_end_warn.bind(_warn_token))


var _warn_saved: Array = []
var _warn_token := 0


func _end_warn(token: int) -> void:
	if token != _warn_token or _warn_saved.is_empty() or _look == null:
		return
	if state != State.DEAD:
		_look.set_shader_parameter("edge", _warn_saved[0] if _warn_saved[0] != null else Color(0, 0, 0, 0))
		_look.set_shader_parameter("glint", _warn_saved[1] if _warn_saved[1] != null else Color.WHITE)
		_look.set_shader_parameter("pattern", _warn_saved[2] if _warn_saved[2] != null else -1)
	_warn_saved = []


func _flash() -> void:
	if _flash_tween:
		_flash_tween.kill()
	var back := _visual.modulate if state == State.WINDUP else _tint
	_visual.modulate = Color(4.0, 4.0, 4.0)
	_flash_tween = create_tween()
	_flash_tween.tween_property(_visual, "modulate", back, 0.15)


## A boss's second life begins: it grows, takes a new colour and name, and
## fights harder.
func rise_again(tint: Color) -> void:
	_tint = tint
	_visual.modulate = Color(3.0, 3.0, 3.0)
	var tween := create_tween()
	tween.tween_property(_visual, "modulate", _tint, 1.2)
	tween.parallel().tween_property(_visual, "scale", _visual.scale * 1.15, 1.2)
	_damage *= 1.25
	if _nameplate:
		_nameplate.text = "Lv %d %s" % [level, display_name]
		_nameplate.position.x = -_nameplate.get_minimum_size().x / 4.0


func _on_died() -> void:
	if brain and brain.can_revive():
		brain.revive()
		return
	if brain and brain.revived:
		Events.codex_event.emit("risen_slain", 1)
	state = State.DEAD
	_statuses.clear()
	_refresh_status_tint()
	remove_from_group("enemies")
	remove_from_group("bosses")
	velocity = Vector2.ZERO
	queue_redraw()
	$Collision.set_deferred("disabled", true)
	_voice("death", -1.0)
	_death_effects()
	var xp := xp_value()
	var info := {
		"id": enemy_id,
		"name": display_name,
		"level": level,
		"rank": RANK_DATA[rank]["id"],
		"xp": xp,
		"xp_multiplier": RANK_DATA[rank]["xp"],
		"position": global_position,
		"weapon_type": _last_weapon_type,
		"fragment": is_fragment,
		"modifiers": modifiers.size(),
		"named": named_id,
		"boss_id": boss_id,
	}
	# In a shared world, the kill (its experience, its drops) belongs to
	# whoever struck last, in their own game.
	var ours := SharedWorld.current.enemy_fell(self, info) if SharedWorld.current and net_id != 0 else true
	if ours:
		# The experience streams to the killer as sparks of gold.
		XP_MOTES.burst(get_parent(), global_position, target if target else null, xp)
	died.emit(self)
	_witnessed()
	if fleeing:
		# Cut down before it could warn its faction.
		DamageNumber.spawn_text(get_parent(), global_position + Vector2(0, -16), "Silenced", Color(1.0, 0.85, 0.4), 13)
		Events.codex_event.emit("silenced", 1)
	if ours:
		Events.enemy_killed.emit(info)
	_fade_out()


## The collapse: a white flash, the death frames, a moment lying still,
## and gone.
func _fade_out() -> void:
	if _flash_tween:
		_flash_tween.kill()
	$HealthBar.visible = false
	# Each family meets its end its own way (MonsterLook).
	Look.fall(self, _animator, _look, _animator.death_seconds(), _tint, queue_free)


func _add_nameplate(rank_data: Dictionary, size: float) -> void:
	var label := Label.new()
	var prefix := ""
	for modifier in modifiers:
		prefix += MODIFIERS[modifier]["name"] + " "
	label.text = "Lv %d %s%s%s" % [level, prefix, rank_data["title"] if named_id == "" else "", display_name]
	label.add_theme_font_override("font", UITheme.get_theme().default_font)
	label.add_theme_font_size_override("font_size", 13)
	var plate_colors: Array[Color] = [Color(0.82, 0.8, 0.74), Color(1.0, 0.82, 0.4), Color(0.85, 0.6, 1.0), Color(1.0, 0.45, 0.4), Color(1.0, 0.3, 0.25)]
	label.add_theme_color_override("font_color", plate_colors[rank])
	label.add_theme_color_override("font_outline_color", Color.BLACK)
	label.add_theme_constant_override("outline_size", 4)
	# The camera zooms in 2x; shrink so the text stays small and sharp.
	label.scale = Vector2.ONE / 2.0
	var top := _art_top(EnemyDB.sheet(enemy_id)) * size - (8.0 if _data.get("flying", false) else 2.0)
	if _animator.ground_row >= 0:
		# A boss drawn at its own size: over the top of its own picture.
		top = _art_top(_animator.sheet) + _animator.offset.y - 4.0
	label.position = Vector2(-label.get_minimum_size().x / 4.0, top - 14.0)
	label.z_index = 10
	add_child(label)
	_nameplate = label
	$HealthBar.position.y = top


# --- the shared world: a copy of someone else's monster, and handing over

## What it is, for other games to make a copy of it.
func net_spec() -> Dictionary:
	var spec := {"e": enemy_id, "lv": level, "r": rank, "b": boss_id, "n": named_id, "c": custom_name, "ec": echo, "m": modifiers.duplicate(),
		"f": is_fragment, "fa": faction, "lh": null}
	if lair_home != Vector2.INF:
		spec["lh"] = lair_home
	return spec


## How it is now, in a line: [id, x, y, vx, vy, state, time left, health,
## most health, facing, shield, aim x, aim y].
func net_state() -> Array:
	return [net_id, snappedf(global_position.x, 0.1), snappedf(global_position.y, 0.1), roundf(velocity.x), roundf(velocity.y), int(state),
		snappedf(_state_time_left, 0.01), snappedf(health.current, 0.1), snappedf(health.max_health, 0.1), signf(_visual.scale.x),
		snappedf(shield, 0.1), snappedf(_direction.x, 0.01), snappedf(_direction.y, 0.01), snappedf(brain.charge_left(), 0.01) if brain else 0.0, boss_participant_count]


## Everything a game needs to take over running it.
func net_full() -> Dictionary:
	return {"spec": net_spec(), "s": net_state(), "fl": fleeing, "ml": mask_left, "ex": exposed_left, "sm": shield_max,
		"rv": brain.revived if brain else false, "ph": brain.phase if brain else 1}


## News of the real one, for a copy: glides there, wears its pose.
func hear_state(line: Array) -> void:
	if line.size() < 13 or state == State.DEAD:
		return
	var goal := Vector2(float(line[1]), float(line[2]))
	if _net_goal == Vector2.INF or goal.distance_to(global_position) > 320.0:
		global_position = goal
	_net_goal = goal
	velocity = Vector2(float(line[3]), float(line[4]))
	var news := int(line[5]) as State
	if news != state and news != State.DEAD:
		if news == State.WINDUP:
			_visual.modulate = Color(1.8, 0.5, 0.5)
		elif state == State.WINDUP:
			_visual.modulate = _tint
		state = news
	_state_time_left = float(line[6])
	health.max_health = maxf(float(line[8]), 1.0)
	var was := health.current
	health.current = clampf(float(line[7]), 0.0, health.max_health)
	if not is_equal_approx(was, health.current):
		health.changed.emit(health.current, health.max_health)
	if float(line[9]) != 0.0:
		_visual.scale.x = absf(_visual.scale.x) * float(line[9])
	shield = float(line[10])
	_direction = Vector2(float(line[11]), float(line[12]))
	_net_charge_left = float(line[13]) if line.size() > 13 else 0.0
	boss_participant_count = int(line[14]) if line.size() > 14 else boss_participant_count
	_net_heard = Time.get_ticks_msec() / 1000.0


func _puppet_step(delta: float) -> void:
	_net_charge_left = maxf(_net_charge_left - delta, 0.0)
	if state == State.DEAD:
		return
	_state_time_left = maxf(_state_time_left - delta, 0.0)
	_plate_check -= delta
	if _plate_check <= 0.0 and _nameplate:
		_plate_check = 0.15
		_update_nameplate()
	if exposed_left > 0.0:
		exposed_left = maxf(exposed_left - delta, 0.0)
	if state == State.WINDUP or exposed_left > 0.0 or shield_max > 0.0:
		queue_redraw()
	if _net_goal != Vector2.INF:
		# A little ahead of the last news, as it was moving.
		var goal := _net_goal + velocity * 0.05
		global_position = global_position.lerp(goal, 1.0 - exp(-14.0 * delta))


## Struck down in the game that runs it: the copy falls too.
func puppet_die() -> void:
	if state == State.DEAD:
		return
	state = State.DEAD
	health.current = 0.0
	remove_from_group("enemies")
	remove_from_group("bosses")
	velocity = Vector2.ZERO
	$Collision.set_deferred("disabled", true)
	_voice("death", -1.0)
	# Whatever this game hung on it (a lair's guard, a bounty, a slime's
	# split) still hears of its end; the kill itself is the striker's.
	died.emit(self)
	_fade_out()


## Handed to another player's game: from now on only a copy here.
func become_puppet() -> void:
	net_puppet = true
	target = null
	_net_goal = global_position
	_net_heard = Time.get_ticks_msec() / 1000.0


## Handed to this game: the copy becomes the real one, as it was.
func become_owned(full: Dictionary, player: Player) -> void:
	net_puppet = false
	_reset_pursuit()
	target = player
	var line: Array = full.get("s", [])
	if line.size() >= 13:
		global_position = Vector2(float(line[1]), float(line[2]))
		health.max_health = maxf(float(line[8]), 1.0)
		health.current = clampf(float(line[7]), 1.0, health.max_health)
		shield = float(line[10])
		boss_participant_count = int(line[14]) if line.size() > 14 else boss_participant_count
	fleeing = bool(full.get("fl", fleeing))
	mask_left = int(full.get("ml", mask_left))
	shield_max = maxf(shield_max, float(full.get("sm", shield_max)))
	if brain:
		brain.revived = bool(full.get("rv", false))
		brain.phase = int(full.get("ph", brain.phase))
	_visual.modulate = _tint
	_since_hurt = 0.0
	state = State.CHASE if target and not target.is_dead() else State.WANDER
	_state_time_left = 0.0
