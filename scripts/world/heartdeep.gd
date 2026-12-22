class_name HeartDeep
extends Node
## The Heartdeep: an endless descent below the Sanctuary (from its waystone),
## dropping toward the heart. Opens at level 1125.
##
## A run goes floor by floor. Clear a floor's monsters and the stairs down
## open, with the way out beside them; there is no clock and no way back up
## mid-run, so you leave with what you carry or go deeper. Every floor is
## harder than the last (monster level, numbers, elites and champions), a
## monster affix is added every fifth floor, a guardian waits on every
## fifth floor and a world boss on every tenth, and the land below changes
## every five floors. Every fifth floor also leaves a hoard, richer the
## deeper you are, where mythic gear, uniques, Heart Shards and the Orb of
## Awakening can turn up.
##
## This node keeps the record (deepest floor, runs, floors cleared) and the
## run in progress; each floor is built by Instances.enter_deep and watched
## by a DeepRun.

signal changed

## Monster levels added per floor.
const LEVELS_PER_FLOOR := 3
## A monster affix is added every this many floors, up to MAX_AFFIXES.
const AFFIX_EVERY := 5
const MAX_AFFIXES := 5
## Every GUARDIAN_EVERY floors a guardian, every BOSS_EVERY a world boss.
const GUARDIAN_EVERY := 5
const BOSS_EVERY := 10
## The land below changes every this many floors.
const BAND := 5
## Affixes a floor's monsters may carry: ids from Enemy.MODIFIERS.
const MONSTER_AFFIXES: Array[String] = ["swift", "vampiric", "armored", "explosive", "regenerating", "shielded", "thorns", "burning",
	"poisonous", "bloodletter", "teleporting", "molten"]
## World bosses that may hold a tenth floor (not the Sword Keeper, whose
## fight is its own story).
const BOSSES: Array[String] = ["weeping_shade", "hollow_king", "rot_mother", "cinderlord", "frostwarden", "pale_matron", "sunless_prophet",
	"briar_queen", "dune_tyrant", "rime_colossus", "molten_heart", "mire_leviathan", "elder_grove", "unblinking_eye"]

var best_floor := 0
var runs := 0
var floors_cleared := 0

## The floor the run is on (0 when not in the Heartdeep), and its seed.
var current_floor := 0
var run_seed := 0

var _player: Player
var _instances: Instances
var _spawner: EnemySpawner


func _ready() -> void:
	SaveGame.register("heartdeep", self)


func setup(player: Player, instances: Instances, spawner: EnemySpawner) -> void:
	_player = player
	_instances = instances
	_spawner = spawner
	_instances.left.connect(_on_left)


func in_run() -> bool:
	return current_floor > 0


## The monster level on a floor.
func level_at(at_floor: int) -> int:
	var base := maxi(_player.leveling.level, 5) if _player else 1125
	return base + (at_floor - 1) * LEVELS_PER_FLOOR


static func is_boss_floor(at_floor: int) -> bool:
	return at_floor % BOSS_EVERY == 0


static func is_guardian_floor(at_floor: int) -> bool:
	return at_floor % GUARDIAN_EVERY == 0 and not is_boss_floor(at_floor)


## Every fifth floor leaves a hoard (guardian and boss floors).
static func is_hoard_floor(at_floor: int) -> bool:
	return at_floor % GUARDIAN_EVERY == 0


static func affix_count(at_floor: int) -> int:
	@warning_ignore("integer_division")
	return mini(at_floor / AFFIX_EVERY, MAX_AFFIXES)


## The monster affixes on a floor of a run: the run's own order, more of
## them the deeper it goes.
static func affixes(for_seed: int, at_floor: int) -> Array[String]:
	var random := RandomNumberGenerator.new()
	random.seed = hash(["heartdeep_affixes", for_seed])
	var pool := MONSTER_AFFIXES.duplicate()
	var result: Array[String] = []
	for index in affix_count(at_floor):
		var pick: String = pool[random.randi_range(0, pool.size() - 1)]
		pool.erase(pick)
		result.append(pick)
	return result


## The cave theme (Instances.CAVE_THEMES) of a floor: the run's own order,
## changing every BAND floors.
static func theme(for_seed: int, at_floor: int) -> String:
	var ids: Array = Instances.CAVE_THEMES.keys()
	var random := RandomNumberGenerator.new()
	random.seed = hash(["heartdeep_land", for_seed])
	var order := ids.duplicate()
	for index in range(order.size() - 1, 0, -1):
		var other := random.randi_range(0, index)
		var held: Variant = order[index]
		order[index] = order[other]
		order[other] = held
	@warning_ignore("integer_division")
	return order[((at_floor - 1) / BAND) % order.size()]


## The world boss waiting on a tenth floor.
static func boss_of(for_seed: int, at_floor: int) -> String:
	var random := RandomNumberGenerator.new()
	random.seed = hash(["heartdeep_boss", for_seed, at_floor])
	return BOSSES[random.randi_range(0, BOSSES.size() - 1)]


## The floors a run may start from: the top, and the floor after the
## deepest tenth floor cleared.
func start_floors() -> Array[int]:
	var floors: Array[int] = [1]
	@warning_ignore("integer_division")
	var landing := (best_floor / BOSS_EVERY) * BOSS_EVERY + 1
	if landing > 1:
		floors.append(landing)
	return floors


## Starts a run at a floor (1, or a landing below a cleared boss).
func start(from_floor: int) -> void:
	if not Unlocks.allow(_player, "heartdeep") or _player.is_dead() or _player.indoors:
		return
	if not from_floor in start_floors():
		from_floor = 1
	runs += 1
	run_seed = hash([Time.get_unix_time_from_system(), runs, best_floor])
	current_floor = from_floor
	Events.codex_event.emit("heartdeep_runs", 1)
	changed.emit()
	_enter_floor()


## Goes down to the next floor.
func descend() -> void:
	if not in_run():
		return
	current_floor += 1
	changed.emit()
	_enter_floor()


func _enter_floor() -> void:
	_spawner.forced_modifiers = affixes(run_seed, current_floor)
	_instances.enter_deep(current_floor, run_seed, level_at(current_floor), self)


## A floor's monsters are all down. Returns true for a new deepest floor.
func floor_cleared(at_floor: int) -> bool:
	floors_cleared += 1
	Events.codex_event.emit("heartdeep_floors", 1)
	var record: bool = at_floor > best_floor
	if record:
		# The Codex keeps the deepest floor as a count, for its feats.
		Events.codex_event.emit("heartdeep", at_floor - best_floor)
		best_floor = at_floor
		_note_record()
	changed.emit()
	SaveGame.request_save()
	return record


## Leaving the Heartdeep, by the way out or by falling, ends the run; what
## was found and the record are kept.
func _on_left() -> void:
	if not in_run():
		return
	var reached := current_floor
	current_floor = 0
	_spawner.forced_modifiers.clear()
	changed.emit()
	SaveGame.request_save()
	if _player and not _player.is_dead():
		Events.announcement.emit("OUT OF THE HEARTDEEP", "Down to floor %d  ·  deepest %d" % [reached, best_floor])


## Puts the deepest floor on the records board (DeepRecords).
func _note_record() -> void:
	if best_floor <= 0:
		return
	var me := DeepRecords.me()
	DeepRecords.note(me[0], me[1], best_floor, _player.leveling.level if _player else 0)


func save_data() -> Dictionary:
	return {"best": best_floor, "runs": runs, "cleared": floors_cleared}


func load_data(data: Dictionary) -> void:
	best_floor = maxi(int(data.get("best", 0)), 0)
	runs = int(data.get("runs", 0))
	floors_cleared = int(data.get("cleared", 0))
	current_floor = 0
	# A record made before the board existed goes up on it too.
	_note_record.call_deferred()
