class_name PlayerWounds
extends Node2D
## Injuries you can see on the player, and their healing.
##
## Every blow that takes health leaves a mark on the body where it landed,
## drawn a whole pixel at a time over the body sheet (and clipped to it):
## which monster struck decides what kind of wound it is (a sword cut, a
## beast's claws, a bite, an arrow's hole, a bruise, a burn, frostbite, acid,
## a shadow hex or a lightning scar) and roughly where it lands (small
## things bite the legs, fliers go for the head and shoulders, the attacker's
## side takes the hit); how big a share of the maximum health it took decides
## how big it is. Melee blows that carry an element are edged in it (a
## spider's bite rimmed in venom green).
##
## Healing closes them: every point of health restored (regeneration, food,
## potions, life steal, resting) shrinks every wound by the same share, so
## they visibly knit (open, then scabbed or fading, then a pink scar) with
## soft motes of light rising off them while they heal, and the last of them
## vanish when health is full.
##
## Lives under the player's body sprite (PlayerAnimator), so it moves, turns
## and mirrors with it. Wounds are positions on an average body (the 18 x 29
## grid of the body sheet's standing frame), mapped every frame onto the
## body actually shown.

const MAX_WOUNDS := 10
## The average body, in its own pixels: its width and height, and the
## column of the middle of its head.
const BODY_W := 18
const BODY_H := 29
const BODY_MID := Vector2(9.0, 14.5)
## Places on the body, in that grid (as seen from the front, unmirrored):
## [first column, last column, first row, last row].
const REGIONS := {
	"head": [5, 12, 3, 9],
	"shoulder_l": [2, 4, 12, 13], "shoulder_r": [13, 15, 12, 13],
	"torso": [5, 12, 13, 19],
	"arm_l": [0, 2, 13, 18], "arm_r": [15, 17, 13, 18],
	"leg_l": [4, 7, 21, 27], "leg_r": [10, 13, 21, 27],
}

## Wounds that bleed.
const BLOOD_KINDS: Array[String] = ["slash", "claw", "bite", "stab"]
## How each attack shape wounds, when the monster has no wound of its own.
const ATTACK_WOUND := {
	"swipe": "slash", "combo": "slash", "spin": "slash", "pounce": "bite", "lunge": "bite",
	"burrow": "bite", "charge": "blunt", "slam": "blunt", "thrust": "stab", "shoot": "stab",
	"spit": "acid", "cloud": "acid", "explode": "burn", "swoop": "claw",
}
## Attacks that reach from afar or over an area: their element is the wound.
const RANGED: Array[String] = ["shoot", "spit", "cloud", "explode"]
const ELEMENT_WOUND := {"fire": "burn", "frost": "frost", "poison": "acid", "shadow": "hex", "holy": "burn", "storm": "shock"}
## Monsters whose blows wound in their own way.
const BY_MONSTER := {
	# Claws and nails, not blades.
	"husk": "claw", "rotten_corpse": "claw", "dune_mummy": "claw", "void_stalker": "claw",
	"bear": "claw", "ice_bear": "claw", "badger": "claw", "jackal": "claw", "ember_salamander": "claw",
	# Beaks, spines, stings and horns pierce.
	"chicken": "stab", "pheasant": "stab", "hedgehog": "stab", "dawn_unicorn": "stab",
	"thorn_stalker": "stab", "web_spider": "stab", "sand_scorpion": "stab",
	# Tusks gore.
	"wild_pig": "stab", "dire_boar": "stab", "swamp_boar": "stab", "thornback_boar": "stab",
	# Hooves and heads kick and butt.
	"deer": "blunt", "elk": "blunt", "cow": "blunt", "sheep": "blunt", "camel": "blunt", "moonstag": "blunt",
	"wild_pony": "blunt", "wild_horse": "blunt", "wild_sand_strider": "blunt", "wild_frost_elk": "blunt",
	"salt_antelope": "blunt", "sporeback_deer": "blunt", "marsh_toad": "blunt",
	# Pincers cut; the ghost's touch is cold.
	"shore_crab": "slash", "ghost": "frost",
}
## Small, low monsters bite at the legs.
const LOW_SIZE := 0.92
## Big ones strike high.
const BIG_SIZE := 1.3

## Colours, darkest first (tools/style/palette.py ramps).
const COLOURS := {
	"blood": ["3a0a12", "7a1424", "b4283c", "e2505e"],
	"scab": ["2a0810", "4a1018", "5a2418", "7a3a2a"],
	"bruise": ["2a2040", "4e3a7a", "33508a", "6a4a8a"],
	"bruise_old": ["5a4420", "5a923e", "a2a050", "c8b070"],
	"burn": ["2a1e18", "b8401a", "e2505e", "f08a2e"],
	"burn_old": ["5e3c30", "9a3a32", "e2505e", "c8444a"],
	"frost": ["6a7e98", "9ab0c8", "e6ecf2", "ffffff"],
	"frost_old": ["9c4a52", "c8444a", "e8746a", "e6ecf2"],
	"acid": ["3e6a30", "7cb44c", "a2d260", "d2ee8c"],
	"acid_old": ["4e3428", "5a923e", "9c7460", "a2d260"],
	"hex": ["0e0a18", "2a2040", "4e3a7a", "9a6cf0"],
	"hex_old": ["2a2040", "4e3a7a", "6a5a8a", "9a6cf0"],
	"shock": ["2a1e18", "5e4232", "9adcf4", "e8f8ff"],
	"shock_old": ["5e3c30", "9a3a32", "e2505e", "e8746a"],
	"scar": ["c8444a", "e2505e", "e8746a", "ff9aa4"],
}
## A melee blow's element, rimming the wound.
const TAINT_COLOURS := {
	"poison": "7cb44c", "shadow": "4e3a7a", "fire": "b8401a", "holy": "ffc860",
	"frost": "9ab0c8", "storm": "9adcf4", "bleed": "7a1424",
}
const MOTE_COLOURS: Array[String] = ["fff0a0", "d2ee8c", "f8e0c4"]
const HEAL_TINT := Color("d2ee8c")
const KNIT_TINT := Color("fff0a0")

## Pictures of the body sheets (by the atlas), and where the body is in
## each frame (by atlas and region).
static var _images: Dictionary = {}
static var _frames: Dictionary = {}

var wounds: Array[Dictionary] = []

var _player: Player
var _body: PlayerAnimator
var _rng := RandomNumberGenerator.new()
var _last_health := -1.0
## Flying motes and drops: {"p", "v", "life", "max", "c", "g"} (local pixels).
var _bits: Array[Dictionary] = []
var _drawn_key := 0
var _flicker := 0.0
var _time := 0.0


func setup(player: Player, body: PlayerAnimator) -> void:
	_player = player
	_body = body
	_rng.randomize()
	_last_health = player.health.current
	player.health.changed.connect(_on_health_changed)


# --- taking wounds

## What struck, for the player's take_damage: a monster's id, attack shape,
## claws, size and whether it flies.
static func blow_from(enemy: Enemy, attack_kind: String = "") -> Dictionary:
	if enemy == null or not is_instance_valid(enemy):
		return {"attack": attack_kind}
	var data: Dictionary = enemy._data if enemy._data else {}
	var attack: Dictionary = enemy._attack if enemy._attack else {}
	var size := float(data.get("size", 1.0)) * float(Enemy.RANK_DATA[enemy.rank].get("size", 1.0))
	if enemy.boss_id != "":
		size = maxf(size, 2.0)
	return {
		"id": enemy.enemy_id,
		"attack": attack_kind if attack_kind != "" else str(attack.get("kind", "")),
		"claws": int(attack.get("claws", 3)),
		"size": size,
		"flying": bool(data.get("flying", false)),
	}


## Decides the wound's kind and its element rim.
static func classify(blow: Dictionary, element: String) -> Dictionary:
	var attack := str(blow.get("attack", ""))
	var id := str(blow.get("id", ""))
	var kind := ""
	if blow.has("kind"):
		kind = str(blow["kind"])
	elif BY_MONSTER.has(id):
		kind = BY_MONSTER[id]
	elif element != "" and (attack in RANGED or attack == ""):
		kind = ELEMENT_WOUND.get(element, "")
	if kind == "":
		kind = ATTACK_WOUND.get(attack, "blunt" if element == "" else ELEMENT_WOUND.get(element, "blunt"))
	var taint := ""
	if element != "" and ELEMENT_WOUND.get(element, "") != kind:
		taint = element
	return {"kind": kind, "taint": taint}


## A blow landed for `dealt` health: opens a wound (or two, for a blast)
## where it struck.
func add_hit(dealt: float, maximum: float, blow: Dictionary, source: Vector2, element: String) -> void:
	if dealt <= 0.0 or maximum <= 0.0 or _body == null:
		return
	if blow.is_empty() and element == "":
		blow = _guess_blow(source)
	var info := classify(blow, element)
	var attack := str(blow.get("attack", ""))
	var share := dealt / maximum
	var pieces := 1
	if attack in ["explode", "cloud"] and share > 0.06:
		pieces = 3 if share > 0.18 else 2
	var side := _side_of(source)
	for i in pieces:
		var region := _pick_region(info["kind"], attack, float(blow.get("size", 1.0)), bool(blow.get("flying", false)), side)
		_open(info["kind"], info["taint"], region, dealt / pieces, maximum, int(blow.get("claws", 3)), source)


## A tick of bleeding, burning or poison deepens the wounds.
func on_status_tick(id: String, amount: float, maximum: float) -> void:
	if amount <= 0.0 or maximum <= 0.0:
		return
	match id:
		"bleed":
			var cut := _biggest(BLOOD_KINDS)
			if cut.is_empty():
				_open("slash", "", "torso", amount, maximum, 3, Vector2.INF)
			else:
				_deepen(cut, amount, maximum)
				_drip(cut)
		"burn":
			var burn := _smallest(["burn"])
			if burn.is_empty() or _tier(float(burn["amount"]) / maximum) >= 3:
				_open("burn", "", ["torso", "arm_l", "arm_r", "leg_l", "leg_r"][_rng.randi() % 5], amount, maximum, 3, Vector2.INF)
			else:
				_deepen(burn, amount, maximum)
		"poison":
			var sore := _biggest(["acid"])
			if sore.is_empty():
				sore = _biggest([])
				if not sore.is_empty() and sore["kind"] in BLOOD_KINDS:
					sore["taint"] = "poison"
					sore["pattern"] = _shape(sore)
			if sore.is_empty():
				_open("acid", "", ["torso", "arm_l", "arm_r"][_rng.randi() % 3], amount, maximum, 3, Vector2.INF)
			else:
				_deepen(sore, amount, maximum)
	queue_redraw()


func _open(kind: String, taint: String, region: String, amount: float, maximum: float, claws: int, source: Vector2) -> void:
	var box: Array = REGIONS[region]
	var col := _rng.randi_range(int(box[0]), int(box[1]))
	var row := _rng.randi_range(int(box[2]), int(box[3]))
	# A fresh blow on the same spot opens the old wound wider.
	for wound in wounds:
		if wound["kind"] == kind and wound["region"] == region and absi(int(wound["col"]) - col) <= 3 and absi(int(wound["row"]) - row) <= 3:
			_deepen(wound, amount, maximum)
			wound["fresh"] = 0.25
			_splash(wound, source)
			return
	if wounds.size() >= MAX_WOUNDS:
		# Too many to show: the nearest one grows instead.
		var nearest: Dictionary = wounds[0]
		var best := INF
		for wound in wounds:
			var gap := Vector2(int(wound["col"]) - col, int(wound["row"]) - row).length()
			if gap < best:
				best = gap
				nearest = wound
		_deepen(nearest, amount, maximum)
		return
	# Cuts and claw marks run on a slant; holes and bites sit level.
	var slope := 1 if _rng.randf() < 0.5 else -1
	var angle := deg_to_rad(_rng.randf_range(20.0, 50.0)) * slope
	if kind == "stab" or kind == "bite":
		angle = deg_to_rad(_rng.randf_range(-12.0, 12.0))
	var opened := {
		"kind": kind, "taint": taint, "region": region, "col": col, "row": row,
		"amount": amount, "peak": amount, "seed": _rng.randi(), "angle": angle,
		"claws": clampi(claws, 2, 4), "tier": -1, "stage": -1, "pattern": [],
		"glow": 0.0, "knit": 0.0, "fresh": 0.3, "drip": _rng.randf_range(0.4, 1.4), "budget": 0.0,
	}
	_refresh(opened, maximum)
	wounds.append(opened)
	_splash(opened, source)
	queue_redraw()


func _deepen(wound: Dictionary, amount: float, maximum: float) -> void:
	wound["amount"] = float(wound["amount"]) + amount
	wound["peak"] = maxf(float(wound["peak"]), float(wound["amount"]))
	_refresh(wound, maximum)


## Size tier by the share of maximum health: a scratch (under 3%), small,
## medium, deep, grievous (a quarter or more).
static func _tier(share: float) -> int:
	if share < 0.03:
		return 0
	if share < 0.08:
		return 1
	if share < 0.16:
		return 2
	if share < 0.26:
		return 3
	return 4


## How far it has healed: open, closing (scabbed, fading), knitting (a scar).
static func _stage(wound: Dictionary) -> int:
	var left := float(wound["amount"]) / maxf(float(wound["peak"]), 0.0001)
	if left > 0.62:
		return 0
	if left > 0.3:
		return 1
	return 2


## Redraws its pattern when its size or healing stage changes.
func _refresh(wound: Dictionary, maximum: float) -> void:
	var tier := _tier(float(wound["amount"]) / maxf(maximum, 1.0))
	var stage := _stage(wound)
	if tier != int(wound["tier"]) or stage != int(wound["stage"]):
		if int(wound["tier"]) >= 0 and (tier < int(wound["tier"]) or stage > int(wound["stage"])):
			wound["knit"] = 0.25
		wound["tier"] = tier
		wound["stage"] = stage
		wound["pattern"] = _shape(wound)


func _side_of(source: Vector2) -> int:
	if _player == null or not source.is_finite():
		return 0
	var dx := source.x - _player.global_position.x
	if absf(dx) < 3.0:
		return 0
	return 1 if dx > 0.0 else -1


## Where a blow lands, by what struck and from which side.
func _pick_region(kind: String, attack: String, size: float, flying: bool, side: int) -> String:
	var weights := {"head": 0.15, "shoulder": 0.15, "torso": 0.35, "arm": 0.25, "leg": 0.1}
	if flying or attack == "swoop":
		weights = {"head": 0.4, "shoulder": 0.35, "torso": 0.05, "arm": 0.2, "leg": 0.0}
	elif size <= LOW_SIZE and attack in ["lunge", "pounce", "burrow", "charge"]:
		weights = {"head": 0.0, "shoulder": 0.0, "torso": 0.1, "arm": 0.15, "leg": 0.75}
	elif attack == "pounce":
		weights = {"head": 0.1, "shoulder": 0.3, "torso": 0.2, "arm": 0.3, "leg": 0.1}
	elif attack == "charge":
		weights = {"head": 0.0, "shoulder": 0.1, "torso": 0.4, "arm": 0.15, "leg": 0.35}
	elif attack in ["explode", "cloud", "spit"]:
		weights = {"head": 0.15, "shoulder": 0.1, "torso": 0.35, "arm": 0.2, "leg": 0.2}
	elif attack == "burrow":
		weights = {"head": 0.0, "shoulder": 0.0, "torso": 0.1, "arm": 0.0, "leg": 0.9}
	elif size >= BIG_SIZE:
		weights = {"head": 0.2, "shoulder": 0.3, "torso": 0.35, "arm": 0.15, "leg": 0.0}
	if kind == "slash" and weights["leg"] > 0.0:
		weights["leg"] *= 0.6
	var total := 0.0
	for weight: float in weights.values():
		total += weight
	var roll := _rng.randf() * total
	var part := "torso"
	for key: String in weights:
		roll -= float(weights[key])
		if roll <= 0.0:
			part = key
			break
	if part == "head" or part == "torso":
		return part
	# The near side takes it: the attacker's side of the screen, mirrored
	# back into the sheet's own left and right when the body faces left.
	var right := side > 0 if side != 0 else _rng.randf() < 0.5
	if side != 0 and _rng.randf() < 0.25:
		right = not right
	if _body and _body.flip_h:
		right = not right
	return part + ("_r" if right else "_l")


## A blow with no attacker named: the monster nearest where it came from.
func _guess_blow(source: Vector2) -> Dictionary:
	if not source.is_finite() or not is_inside_tree():
		return {}
	var best := 90.0
	var found: Enemy = null
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy == null:
			continue
		var gap := enemy.global_position.distance_to(source)
		if gap < best:
			best = gap
			found = enemy
	return blow_from(found) if found else {}


func _biggest(kinds: Array) -> Dictionary:
	var best: Dictionary = {}
	for wound in wounds:
		if (kinds.is_empty() or wound["kind"] in kinds) and (best.is_empty() or float(wound["amount"]) > float(best["amount"])):
			best = wound
	return best


func _smallest(kinds: Array) -> Dictionary:
	var best: Dictionary = {}
	for wound in wounds:
		if wound["kind"] in kinds and (best.is_empty() or float(wound["amount"]) < float(best["amount"])):
			best = wound
	return best


# --- healing

func _on_health_changed(current: float, maximum: float) -> void:
	var before := _last_health
	_last_health = current
	if before < 0.0 or current <= before or wounds.is_empty():
		return
	if current >= maximum - maxf(maximum * 0.002, 0.01):
		heal_all()
		return
	var missing_before := maximum - before
	if missing_before <= 0.0:
		return
	# Every wound closes by the share of the missing health restored, so they
	# all shrink together and are gone when health is full.
	var keep := clampf((maximum - current) / missing_before, 0.0, 1.0)
	var big_heal: bool = (current - before) >= maximum * 0.05
	var closed: Array[Dictionary] = []
	for wound in wounds:
		var old := float(wound["amount"])
		var now := old * keep
		wound["amount"] = now
		wound["budget"] = float(wound["budget"]) + (old - now) / maximum * 150.0
		var count := mini(int(wound["budget"]), 6)
		if count > 0:
			wound["budget"] = float(wound["budget"]) - count
			_motes(wound, count)
		wound["glow"] = 1.0 if big_heal else maxf(float(wound["glow"]), 0.7)
		if now / maximum < 0.004:
			closed.append(wound)
		else:
			_refresh(wound, maximum)
	for wound in closed:
		_motes(wound, 3)
		wounds.erase(wound)
	queue_redraw()


## Full health: every wound closes in a little burst of light.
func heal_all() -> void:
	for wound in wounds:
		_motes(wound, 4 + int(wound["tier"]) * 2)
	wounds.clear()
	if _player:
		_last_health = _player.health.current
	queue_redraw()


## Clears without a show (a new character, a load).
func clear() -> void:
	wounds.clear()
	_bits.clear()
	if _player:
		_last_health = _player.health.current
	queue_redraw()


# --- shapes

## The wound's pixels: [offset, role], role 0 deep, 1 base, 2 light,
## 3 shine or glow, 4 the element rim.
func _shape(wound: Dictionary) -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(wound["seed"])
	var tier := int(wound["tier"])
	# A scar is thinner than the wound it was.
	if int(wound["stage"]) >= 2:
		tier = maxi(tier - 1, 0)
	var px: Dictionary = {}
	var along := Vector2.from_angle(float(wound["angle"]))
	match str(wound["kind"]):
		"slash":
			var half: int = [1, 1, 2, 3, 4][tier]
			for i in range(-half, half + 1):
				var at := Vector2i((along * i).round())
				px[at] = 0 if absi(i) < half and tier >= 2 else 1
				if tier >= 2 and absi(i) < half:
					px[at + Vector2i(0, -1)] = 2
				if tier >= 3 and absi(i) < half - 1:
					px[at + Vector2i(0, 1)] = 1
			if tier >= 2:
				var low := Vector2i((along * rng.randi_range(-half + 1, half - 1)).round())
				for d in tier - 1:
					px[low + Vector2i(0, 2 + d)] = 1
		"claw":
			var marks := 2 if tier == 0 else int(wound["claws"])
			var length: int = [1, 1, 2, 2, 3][tier]
			var across := Vector2(-along.y, along.x)
			for m in marks:
				var shift := across * (2.0 * (m - (marks - 1) / 2.0))
				for i in range(-length, length + 1):
					var at := Vector2i((shift + along * i).round())
					px[at] = 0 if tier >= 2 and absi(i) < length else 1
					if tier >= 3 and i == 0:
						px[at + Vector2i(0, 1)] = 1
		"bite":
			var teeth: int = [2, 2, 3, 3, 4][tier]
			var gap: int = [1, 1, 1, 2, 2][tier]
			for j in teeth:
				var x := (j - (teeth - 1) / 2.0) * 2.0
				var bend := 1 if absf(x) > teeth - 1.5 and teeth > 2 else 0
				var top := Vector2i(roundi(x), -gap + bend)
				var bottom := Vector2i(roundi(x), gap - bend)
				px[top] = 0
				px[bottom] = 0
				if tier >= 1:
					px[bottom + Vector2i(0, 1)] = 1
				if tier >= 3:
					px[top + Vector2i(0, 1)] = 1
			if tier >= 4:
				px[Vector2i(0, 0)] = 1
		"stab":
			px[Vector2i.ZERO] = 0
			if tier >= 3:
				for at: Vector2i in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
					px[at] = 0
			if tier >= 1:
				for at: Vector2i in [Vector2i(-1, 0), Vector2i(0, -1)]:
					if not px.has(at):
						px[at] = 1
			if tier >= 2:
				px[Vector2i(-1, -1)] = 2
			var drop: int = [0, 1, 2, 3, 4][tier]
			for d in drop:
				px[Vector2i(0, (2 if tier >= 3 else 1) + d)] = 1 if d < drop - 1 else 0
		"blunt":
			_blob(px, rng, [0.8, 1.3, 1.8, 2.4, 3.0][tier], 0.55, 1.15)
			if tier >= 2:
				px[Vector2i(-1, -1)] = 2
		"burn":
			_blob(px, rng, [0.8, 1.4, 2.0, 2.6, 3.3][tier], 0.5, 1.0)
			var cells: Array = px.keys()
			for e in mini(tier, 3):
				px[cells[rng.randi() % cells.size()]] = 3
			if tier >= 3:
				var edge: float = [2.6, 3.3][tier - 3]
				px[Vector2i(roundi(edge), -1)] = 2
		"frost":
			var size: float = [0.8, 1.3, 1.8, 2.3, 2.9][tier]
			_blob(px, rng, size, 0.45, 1.0, true)
			for s in mini(tier + 1, 4):
				var way := Vector2.from_angle(rng.randf() * TAU)
				for i in range(1, tier + 2):
					px[Vector2i((way * (size + i)).round())] = 3 if i == tier + 1 else 2
		"acid":
			_blob(px, rng, [0.8, 1.3, 1.8, 2.3, 2.9][tier], 0.5, 1.0)
			var cells: Array = px.keys()
			for e in mini(tier, 3):
				px[cells[rng.randi() % cells.size()]] = 3
			var lowest := 0
			for at: Vector2i in px:
				lowest = maxi(lowest, at.y)
			for d in tier:
				px[Vector2i(rng.randi_range(-1, 1) if d == 0 else 0, lowest + 1 + d)] = 1
		"hex", "shock":
			var length: int = [2, 3, 4, 6, 8][tier]
			var arms := 2 if tier < 2 else 3
			px[Vector2i.ZERO] = 3 if wound["kind"] == "hex" else 2
			for a in arms:
				var at := Vector2.ZERO
				var way := Vector2.from_angle(rng.randf() * TAU + a * TAU / arms)
				for i in length:
					way = way.rotated(rng.randf_range(-0.9, 0.9) if wound["kind"] == "shock" else rng.randf_range(-0.45, 0.45))
					at += way
					var cell := Vector2i(at.round())
					if not px.has(cell):
						px[cell] = 0 if i >= length - 2 or wound["kind"] == "shock" else 1
				if wound["kind"] == "shock" and tier >= 1:
					px[Vector2i((at * 0.5).round())] = 3
	# A melee blow's element rims it.
	if str(wound["taint"]) != "" and int(wound["stage"]) < 2:
		var rim: Dictionary = {}
		for at: Vector2i in px:
			for step: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				if not px.has(at + step) and rng.randf() < 0.45:
					rim[at + step] = 4
		px.merge(rim)
	var out: Array = []
	for at: Vector2i in px:
		out.append([at, int(px[at])])
	return out


## A roundish patch: the middle deep, the rest base.
static func _blob(px: Dictionary, rng: RandomNumberGenerator, radius: float, core: float, squash: float, light_core: bool = false) -> void:
	var reach := ceili(radius + 0.6)
	for y in range(-reach, reach + 1):
		for x in range(-reach, reach + 1):
			var d := Vector2(x, y * squash).length() + rng.randf_range(-0.35, 0.35)
			if d <= radius:
				px[Vector2i(x, y)] = (2 if light_core else 0) if d <= radius * core else 1


# --- colour

func _colour(wound: Dictionary, role: int) -> Color:
	var kind := str(wound["kind"])
	var stage := int(wound["stage"])
	var look := "blood"
	match kind:
		"slash", "claw", "bite", "stab":
			look = "blood" if stage == 0 else "scab"
		"blunt":
			look = "bruise" if stage == 0 else "bruise_old"
		_:
			look = kind if stage == 0 else kind + "_old"
	if stage >= 2:
		look = "scar" if kind != "blunt" else "bruise_old"
	var ramp: Array = COLOURS[look]
	var colour: Color
	if role == 4:
		colour = Color(str(TAINT_COLOURS.get(str(wound["taint"]), "7a1424")))
	else:
		colour = Color(str(ramp[clampi(role, 0, 3)]))
	# A burn's embers and a lightning scar's glints flicker.
	if role == 3 and stage == 0 and (kind == "burn" or kind == "shock"):
		if fmod(_flicker + float(int(wound["seed"]) % 7) * 0.13, 1.0) < 0.5:
			colour = Color(str(ramp[1]))
	if stage >= 2:
		var left := float(wound["amount"]) / maxf(float(wound["peak"]), 0.0001)
		colour.a = clampf(0.35 + left * 2.0, 0.35, 0.95)
	var glow := float(wound["glow"])
	if glow > 0.0:
		var pulse := 0.6 + 0.4 * sin(_time * 7.0 + float(int(wound["seed"]) % 11))
		colour = colour.lerp(Color(HEAL_TINT, colour.a), glow * 0.32 * pulse)
	var knit := float(wound["knit"])
	if knit > 0.0:
		colour = colour.lerp(Color(KNIT_TINT, colour.a), knit / 0.25 * 0.7)
	var fresh := float(wound["fresh"])
	if fresh > 0.0 and kind in BLOOD_KINDS and role <= 1:
		colour = colour.lerp(Color(str(COLOURS["blood"][3])), fresh / 0.3 * 0.6)
	return colour


# --- placing on the body

## Where the body is in the frame shown: top and bottom rows, the head's
## middle column, the whole box, and the frame's picture.
func _anatomy() -> Dictionary:
	if _body == null or _body.sprite_frames == null or not _body.sprite_frames.has_animation(_body.animation):
		return {}
	var texture := _body.sprite_frames.get_frame_texture(_body.animation, _body.frame) as AtlasTexture
	if texture == null or texture.atlas == null:
		return {}
	var key := "%d:%s" % [texture.atlas.get_instance_id(), texture.region]
	if _frames.has(key):
		return _frames[key]
	var image: Image = _images.get(texture.atlas.get_instance_id())
	if image == null:
		image = texture.atlas.get_image()
		if image == null:
			return {}
		if image.is_compressed():
			image.decompress()
		_images[texture.atlas.get_instance_id()] = image
	var region := Rect2i(texture.region)
	var top := -1
	var bottom := -1
	var left := region.size.x
	var right := -1
	for y in region.size.y:
		for x in region.size.x:
			if image.get_pixel(region.position.x + x, region.position.y + y).a > 0.5:
				if top < 0:
					top = y
				bottom = y
				left = mini(left, x)
				right = maxi(right, x)
	if top < 0:
		_frames[key] = {}
		return {}
	var head_left := region.size.x
	var head_right := -1
	for y in range(top, mini(top + 6, bottom + 1)):
		for x in region.size.x:
			if image.get_pixel(region.position.x + x, region.position.y + y).a > 0.5:
				head_left = mini(head_left, x)
				head_right = maxi(head_right, x)
	var found := {
		"top": top, "bottom": bottom, "mid": (head_left + head_right + 1) / 2.0,
		"box": Rect2i(left, top, right - left + 1, bottom - top + 1),
		"image": image, "region": region,
	}
	_frames[key] = found
	return found


func _solid(frame: Dictionary, at: Vector2i) -> bool:
	var region: Rect2i = frame["region"]
	if at.x < 0 or at.y < 0 or at.x >= region.size.x or at.y >= region.size.y:
		return false
	return (frame["image"] as Image).get_pixel(region.position.x + at.x, region.position.y + at.y).a > 0.5


func _turns() -> int:
	var turns: Array = BodyFrames.TURNS.get(String(_body.animation), [])
	return int(turns[_body.frame]) if _body.frame < turns.size() else 0


static func _turn(at: Vector2i, turns: int) -> Vector2i:
	var out := at
	for i in posmod(turns, 4):
		out = Vector2i(-out.y, out.x)
	return out


## The wound's middle in the frame's own pixels, on the body (or nothing).
func _anchor(wound: Dictionary, frame: Dictionary, turns: int) -> Variant:
	var at: Vector2i
	if turns == 0:
		var stretch := float(int(frame["bottom"]) - int(frame["top"]) + 1) / BODY_H
		at = Vector2i(floori(float(frame["mid"]) - BODY_MID.x + int(wound["col"])), floori(int(frame["top"]) + (int(wound["row"]) + 0.5) * stretch))
	else:
		var box: Rect2i = frame["box"]
		var centre := Vector2(box.position) + Vector2(box.size) / 2.0
		var off := Vector2(int(wound["col"]) + 0.5, int(wound["row"]) + 0.5) - BODY_MID
		at = Vector2i((centre + Vector2(_turn(Vector2i(off.round()), turns))).floor())
	if _solid(frame, at):
		return at
	for reach in range(1, 4):
		for y in range(-reach, reach + 1):
			for x in range(-reach, reach + 1):
				if maxi(absi(x), absi(y)) == reach and _solid(frame, at + Vector2i(x, y)):
					return at + Vector2i(x, y)
	return null


## A pixel of the frame, in this node's own space (the sprite's).
func _to_local(at: Vector2i, frame: Dictionary) -> Vector2:
	var region: Rect2i = frame["region"]
	var size := Vector2(region.size)
	var origin := _body.offset - size / 2.0 if _body.centered else _body.offset
	if _body.flip_h:
		return Vector2(origin.x + size.x - 1 - at.x, origin.y + at.y)
	return origin + Vector2(at)


func _hidden(wound: Dictionary) -> bool:
	if _player == null:
		return false
	if str(wound["region"]).begins_with("leg") and (_player.mount_id != "" or _player.boating):
		return true
	return false


## Where a wound is now, in this node's space, if it shows.
func _where(wound: Dictionary) -> Variant:
	var frame := _anatomy()
	if frame.is_empty():
		return null
	var at: Variant = _anchor(wound, frame, _turns())
	if at == null:
		return null
	return _to_local(at, frame) + Vector2(0.5, 0.5)


# --- motes, drips and splashes

func _motes(wound: Dictionary, count: int) -> void:
	var at: Variant = _where(wound)
	if at == null:
		return
	var from: Vector2 = at
	for i in GameSettings.particle_amount(count):
		var life := _rng.randf_range(0.6, 1.1)
		_bits.append({
			"p": from + Vector2(_rng.randf_range(-2.0, 2.0), _rng.randf_range(-1.0, 1.0)),
			"v": Vector2(_rng.randf_range(-4.0, 4.0), -_rng.randf_range(9.0, 16.0)),
			"life": life, "max": life, "g": 0.0, "wobble": _rng.randf() * TAU,
			"c": Color(MOTE_COLOURS[_rng.randi() % MOTE_COLOURS.size()]),
		})


func _drip(wound: Dictionary) -> void:
	var at: Variant = _where(wound)
	if at == null:
		return
	var from: Vector2 = at
	var life := _rng.randf_range(0.35, 0.6)
	_bits.append({"p": from + Vector2(_rng.randi_range(-1, 1), 1), "v": Vector2(0.0, 6.0),
		"life": life, "max": life, "g": 40.0, "wobble": -1.0, "c": Color(str(COLOURS["blood"][1]))})


func _splash(wound: Dictionary, source: Vector2) -> void:
	var kind := str(wound["kind"])
	if not kind in BLOOD_KINDS or int(wound["tier"]) < 1:
		return
	var at: Variant = _where(wound)
	if at == null:
		return
	var away := Vector2(-1.0 if _side_of(source) > 0 else 1.0, -0.6)
	if _side_of(source) == 0:
		away = Vector2(_rng.randf_range(-1.0, 1.0), -0.8)
	for i in GameSettings.particle_amount(1 + int(wound["tier"])):
		var life := _rng.randf_range(0.25, 0.45)
		_bits.append({"p": at, "v": (away.normalized().rotated(_rng.randf_range(-0.6, 0.6))) * _rng.randf_range(30.0, 60.0),
			"life": life, "max": life, "g": 160.0, "wobble": -1.0, "c": Color(str(COLOURS["blood"][_rng.randi_range(1, 2)]))})


func _process(delta: float) -> void:
	if _body == null:
		return
	_time += delta
	var dirty := false
	var key := hash([_body.animation, _body.frame, _body.flip_h, _body.offset, _body._water_line, wounds.size(), _player.mount_id if _player else ""])
	if key != _drawn_key:
		_drawn_key = key
		dirty = true
	var flickers := false
	for wound in wounds:
		for timer: String in ["fresh", "knit"]:
			if float(wound[timer]) > 0.0:
				wound[timer] = maxf(float(wound[timer]) - delta, 0.0)
				dirty = true
		if float(wound["glow"]) > 0.0:
			wound["glow"] = maxf(float(wound["glow"]) - delta * 1.2, 0.0)
			dirty = true
		var open: bool = int(wound["stage"]) == 0
		if open and (wound["kind"] == "burn" or wound["kind"] == "shock"):
			flickers = true
		# Deep cuts and bites bleed while they are open; so does any cut while
		# the bleeding lasts.
		var bleeding: bool = _player != null and _player._afflictions.has("bleed")
		if wound["kind"] in BLOOD_KINDS and open and (int(wound["tier"]) >= 3 or bleeding):
			wound["drip"] = float(wound["drip"]) - delta
			if float(wound["drip"]) <= 0.0:
				wound["drip"] = _rng.randf_range(0.8, 2.2) / (1.6 if bleeding else 1.0)
				_drip(wound)
	if flickers:
		var before := _flicker
		_flicker = fmod(_flicker + delta * 1.6, 1.0)
		if floori(before * 2.0) != floori(_flicker * 2.0):
			dirty = true
	if not _bits.is_empty():
		dirty = true
		for bit in _bits:
			bit["life"] = float(bit["life"]) - delta
			var velocity: Vector2 = bit["v"]
			velocity.y += float(bit["g"]) * delta
			if float(bit["wobble"]) >= 0.0:
				velocity.x = sin(_time * 6.0 + float(bit["wobble"])) * 5.0
			bit["v"] = velocity
			var spot: Vector2 = bit["p"]
			bit["p"] = spot + velocity * delta
		for i in range(_bits.size() - 1, -1, -1):
			if float(_bits[i]["life"]) <= 0.0:
				_bits.remove_at(i)
	if dirty:
		queue_redraw()


func _draw() -> void:
	if _body == null:
		return
	var water: float = _body._water_line
	if not wounds.is_empty():
		var frame := _anatomy()
		if not frame.is_empty():
			var turns := _turns()
			for wound in wounds:
				if _hidden(wound):
					continue
				var anchor: Variant = _anchor(wound, frame, turns)
				if anchor == null:
					continue
				for cell: Array in wound["pattern"]:
					var base: Vector2i = anchor
					var at: Vector2i = base + _turn(cell[0], turns)
					if not _solid(frame, at):
						continue
					var local := _to_local(at, frame)
					if local.y >= water:
						continue
					draw_rect(Rect2(local, Vector2.ONE), _colour(wound, int(cell[1])))
	for bit in _bits:
		var colour: Color = bit["c"]
		colour.a *= clampf(float(bit["life"]) / (float(bit["max"]) * 0.4), 0.0, 1.0)
		var spot: Vector2 = bit["p"]
		var at := spot.floor()
		if at.y >= water:
			continue
		draw_rect(Rect2(at, Vector2.ONE), colour)
