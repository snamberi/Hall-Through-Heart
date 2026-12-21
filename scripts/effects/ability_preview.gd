class_name AbilityPreview
extends Node2D
## Holding the preview key (Ctrl) with an ability key shows that ability
## on the ground instead of using it: a dotted ring for how far it reaches,
## and the shape it would strike (a cone for swings, a ring for blasts, a
## lane for rushes and shots, a landing ring for leaps and blinks), aimed
## where the player aims right now. Let go of either key and it is gone.
##
## The shapes follow the same numbers the ability strikes with (see
## AbilityUser), at the tier and mastery the player has, so what is shown is
## what would be hit. They are drawn flat, as the hits are measured, in
## whole pixels in the ability's own colour with a darker rim of that colour
## (never black). Dimmer while the ability cannot be used yet (cooldown,
## cost, wrong weapon).
##
## Added to the player by AbilityUser; drawn under the player's sprite.

const PX := preload("res://scripts/effects/pixel_draw.gd")
## How far a veil makes foes lose the player (AbilityUser._veil).
const VEIL_REACH := 600.0
## Where a shot leaves the hand, ahead of the player (Projectile.fire).
const SHOT_START := 18.0

var _abilities: AbilityUser
var _shown := ""
var _shapes: Array[Dictionary] = []
var _tint := Color.WHITE
var _ready_now := true


func setup(abilities: AbilityUser) -> void:
	_abilities = abilities
	name = "AbilityPreview"


func _process(_delta: float) -> void:
	var id := _abilities.preview_id() if _abilities else ""
	if id == "":
		if _shown != "":
			_shown = ""
			_shapes.clear()
			queue_redraw()
		return
	var player: Player = _abilities.get_parent()
	var ability := _abilities.shaped(id)
	_shown = id
	_ready_now = _abilities.blocked_reason(id) == ""
	_tint = ability.get("color", player.weapon_color())
	var reach := float(player.equipment.weapon_profile().get("range", 60.0))
	var aim := float(RaceTraits.value(player.race(), "aim", 1.0))
	_shapes = shapes_for(ability, reach, player.aim_direction(), player.get_global_mouse_position() - player.global_position, aim)
	queue_redraw()


## What an ability would cover, around the player (who stands at the
## origin): a list of shapes, each a Dictionary with a "kind":
##   "range"  {radius}                  how far it reaches (dotted ring)
##   "disc"   {at, radius}              a blast or landing ring
##   "cone"   {dir, reach, arc}         a swing (arc in degrees)
##   "lane"   {from, dir, length, half} a rush or a shot's path
##   "path"   {from, to}                a leap's or blink's way there
##   "self"   {radius}                  a boon on the player alone
## `weapon_reach` is the range of the weapon in hand, `aim` the aimed
## direction, `pointer` the mouse relative to the player (for blinks), and
## `shot_scale` the race's shot range factor.
static func shapes_for(ability: Dictionary, weapon_reach: float, aim: Vector2, pointer: Vector2, shot_scale: float = 1.0) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var dir := aim.normalized() if aim.length() > 0.01 else Vector2.RIGHT
	var radius := float(ability.get("radius", 0.0))
	var distance := float(ability.get("distance", 0.0))
	match str(ability.get("shape", "")):
		"arc", "flurry":
			var swing := weapon_reach * float(ability.get("reach", 1.0))
			var far := swing
			out.append({"kind": "cone", "dir": dir, "reach": swing, "arc": float(ability.get("arc", 90.0))})
			if ability.has("wave"):
				# Tier IV: a cutting wave flies on three times as far.
				out.append({"kind": "lane", "from": dir * SHOT_START, "dir": dir, "length": swing * 3.0, "half": 22.0})
				far = SHOT_START + swing * 3.0
			out.push_front({"kind": "range", "radius": far})
		"spin":
			out.append({"kind": "range", "radius": radius * (1.3 if ability.has("finale") else 1.0)})
			out.append({"kind": "disc", "at": Vector2.ZERO, "radius": radius})
			if ability.has("finale"):
				out.append({"kind": "disc", "at": Vector2.ZERO, "radius": radius * 1.3, "faint": true})
		"slam":
			out.append({"kind": "range", "radius": distance + radius})
			out.append({"kind": "disc", "at": dir * distance, "radius": radius})
		"leap":
			out.append({"kind": "range", "radius": distance + radius})
			out.append({"kind": "path", "from": Vector2.ZERO, "to": dir * distance})
			out.append({"kind": "disc", "at": dir * distance, "radius": radius})
		"dash":
			var end_radius := radius
			if ability.has("end_blast"):
				end_radius = maxf(radius * 2.0, 70.0)
			out.append({"kind": "range", "radius": distance + end_radius})
			# Everything within its radius along the whole rush is struck.
			out.append({"kind": "lane", "from": Vector2.ZERO, "dir": dir, "length": distance, "half": maxf(radius, 6.0)})
			if ability.has("end_blast"):
				out.append({"kind": "disc", "at": dir * distance, "radius": end_radius})
		"shot":
			var shot: Dictionary = ability.get("projectile", {})
			var length := float(shot.get("range", 520.0)) * shot_scale
			out.append({"kind": "range", "radius": SHOT_START + length})
			var count := maxi(int(ability.get("count", 1)), 1)
			for i in count:
				var offset := 0.0 if count == 1 else lerpf(-0.5, 0.5, i / float(count - 1)) * deg_to_rad(float(ability.get("spread", 0.0)))
				var lane_dir := dir.rotated(offset)
				out.append({"kind": "lane", "from": lane_dir * SHOT_START, "dir": lane_dir, "length": length, "half": float(shot.get("radius", 10.0))})
				if float(shot.get("explode", 0.0)) > 0.0:
					out.append({"kind": "disc", "at": lane_dir * (SHOT_START + length), "radius": float(shot["explode"]), "faint": true})
		"chain":
			# The first foe is picked inside this ring; it leaps on from there.
			var chain_reach := float(ability.get("reach", 300.0))
			out.append({"kind": "range", "radius": chain_reach * 1.1})
			out.append({"kind": "disc", "at": dir * chain_reach * 0.5, "radius": chain_reach * 0.6})
		"blink":
			var landing := pointer.limit_length(distance)
			out.append({"kind": "range", "radius": distance})
			out.append({"kind": "path", "from": Vector2.ZERO, "to": landing})
			var strikes: bool = radius > 0.0 and float(ability.get("damage", 0.0)) > 0.0
			out.append({"kind": "disc", "at": landing, "radius": radius if strikes else 14.0, "faint": not strikes})
			if ability.has("origin_blast"):
				out.append({"kind": "disc", "at": Vector2.ZERO, "radius": maxf(radius, 70.0)})
		"veil":
			out.append({"kind": "range", "radius": VEIL_REACH})
			if radius > 0.0 and float(ability.get("damage", 0.0)) > 0.0:
				out.append({"kind": "disc", "at": Vector2.ZERO, "radius": radius})
			else:
				out.append({"kind": "self", "radius": 22.0})
		_:
			if AbilityPatterns.is_pattern(str(ability.get("shape", ""))):
				return AbilityPatterns.preview(ability, weapon_reach, dir, pointer)
			# Boons and summons work on the player, not on a place.
			out.append({"kind": "self", "radius": 22.0})
	return out


func _draw() -> void:
	if _shapes.is_empty():
		return
	var now := Time.get_ticks_msec() / 1000.0
	var pulse := 0.0 if GameSettings.reduce_flashes else 0.5 + 0.5 * sin(now * 4.0)
	var tint := _tint if _ready_now else _tint.lerp(Color(0.6, 0.6, 0.65), 0.6)
	var strength := 1.0 if _ready_now else 0.55
	# The ability's own colour, a darker rim of the same hue, and a pale edge.
	var fill := Color(tint, (0.16 + 0.06 * pulse) * strength)
	var rim := Color(tint, 0.9 * strength)
	var dark := Color(tint.darkened(0.55), 0.65 * strength)
	var pale := Color(tint.lightened(0.45), 0.55 * strength)
	for shape: Dictionary in _shapes:
		var faint: bool = shape.get("faint", false)
		var f := Color(fill, fill.a * (0.5 if faint else 1.0))
		match str(shape["kind"]):
			"range":
				_dotted_ring(float(shape["radius"]), pale, now)
			"disc":
				var at: Vector2 = shape["at"]
				var r := float(shape["radius"])
				PX.disc(self, at, r, f)
				PX.arc(self, at, r, 0.0, TAU, 48, dark, 4.0)
				PX.arc(self, at, r, 0.0, TAU, 48, Color(rim, rim.a * (0.6 if faint else 1.0)), 2.0)
			"cone":
				_cone(shape["dir"], float(shape["reach"]), deg_to_rad(float(shape["arc"])), f, rim, dark)
			"lane":
				_lane(shape["from"], shape["dir"], float(shape["length"]), float(shape["half"]), f, rim, dark)
			"path":
				_path(shape["from"], shape["to"], pale, now)
			"self":
				var r := float(shape["radius"])
				PX.arc(self, Vector2.ZERO, r, 0.0, TAU, 32, dark, 4.0)
				PX.arc(self, Vector2.ZERO, r, 0.0, TAU, 32, rim, 2.0)
				PX.disc(self, Vector2.ZERO, r * (0.6 + 0.3 * pulse), f)


## How far it reaches: a ring of dots turning slowly.
func _dotted_ring(radius: float, colour: Color, now: float) -> void:
	if radius <= 0.0:
		return
	var count := maxi(int(TAU * radius / 9.0), 12)
	var turn := fmod(now * 0.15, 1.0)
	for k in count:
		var angle := TAU * (float(k) + turn) / count
		var at := (Vector2.from_angle(angle) * radius).round()
		draw_rect(Rect2(at - Vector2(1, 1), Vector2(2, 2)), colour)


func _cone(dir: Vector2, reach: float, arc: float, fill: Color, rim: Color, dark: Color) -> void:
	if arc >= TAU * 0.83:
		# A swing nearly all the way round strikes all around.
		PX.disc(self, Vector2.ZERO, reach, fill)
		PX.arc(self, Vector2.ZERO, reach, 0.0, TAU, 48, dark, 4.0)
		PX.arc(self, Vector2.ZERO, reach, 0.0, TAU, 48, rim, 2.0)
		return
	var outline := PackedVector2Array([Vector2.ZERO])
	for i in 17:
		outline.append(Vector2.from_angle(dir.angle() - arc / 2.0 + arc * i / 16.0) * reach)
	PX.poly(self, outline, fill)
	var edge := outline.slice(1)
	PX.polyline(self, edge, dark, 4.0)
	PX.polyline(self, edge, rim, 2.0)
	PX.line(self, Vector2.ZERO, outline[1], Color(rim, rim.a * 0.6), 1.0)
	PX.line(self, Vector2.ZERO, outline[outline.size() - 1], Color(rim, rim.a * 0.6), 1.0)


func _lane(from: Vector2, dir: Vector2, length: float, half: float, fill: Color, rim: Color, dark: Color) -> void:
	var side := dir.orthogonal() * half
	var tip := dir * length
	PX.poly(self, PackedVector2Array([from + side, from + side + tip, from - side + tip, from - side]), fill)
	var dashes := maxi(int(length / 12.0), 1)
	for edge: Vector2 in [side, -side]:
		for k in dashes:
			PX.line(self, from + edge + tip * (float(k) / dashes), from + edge + tip * ((float(k) + 0.6) / dashes), rim, 1.0)
	PX.line(self, from + side + tip, from - side + tip, dark, 4.0)
	PX.line(self, from + side + tip, from - side + tip, rim, 2.0)


## The way to a landing: dots running from the player to it.
func _path(from: Vector2, to: Vector2, colour: Color, now: float) -> void:
	var count := maxi(int(from.distance_to(to) / 10.0), 2)
	for k in count:
		var t := (float(k) + fmod(now * 2.0, 1.0)) / count
		var at := from.lerp(to, t).round()
		draw_rect(Rect2(at - Vector2(1, 1), Vector2(2, 2)), colour)
