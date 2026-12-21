class_name FeelFX
extends Node2D
const PX := preload("res://scripts/effects/pixel_draw.gd")
## Small effects that make moments feel like something happened:
##  - soul motes stream out of a defeated foe and home in on the player,
##    more of them, and richer in colour, the stronger the foe;
##  - a level up strikes a beam of light down from the sky onto the
##    player: it lands with a flash, throws rays across the ground, holds
##    a shimmering moment with flecks rising inside it, then narrows band
##    by band and draws back up into the sky (see `_draw_beam`);
##  - a real heal (not regeneration ticking) blooms green motes;
##  - a critical hit flashes a white four-point star where it lands;
##  - every other blow that lands sparks there: a bright core and cross,
##    an X of spikes, a broken ring, then flecks thrown away from the
##    striker, four whole-pixel frames in a seventh of a second.
## Everything is drawn here in world space, from plain lists.

static var instance: FeelFX

const RANK_MOTES := {"normal": 3, "elite": 6, "champion": 9, "miniboss": 14, "boss": 24}
const RANK_COLOR := {"normal": Color(0.75, 0.9, 1.0), "elite": Color(1.0, 0.85, 0.4), "champion": Color(0.85, 0.6, 1.0),
	"miniboss": Color(1.0, 0.6, 0.45), "boss": Color(1.0, 0.35, 0.4)}

var _player: Player
var _motes: Array[Dictionary] = []
var _stars: Array[Dictionary] = []
var _impacts: Array[Dictionary] = []
const IMPACT_SECONDS := 0.14
var _blooms: Array[Dictionary] = []
## Level-up beams, and the light one casts on the world round it.
var _beams: Array[Dictionary] = []
var _beam_light: PointLight2D
var _beam_tween: Tween
const BEAM_SECONDS := 1.3
## How far up the beam reaches: off the top of the screen at any zoom.
const BEAM_TOP := 420.0
## Its phases, as fractions of BEAM_SECONDS: the strike down, the flash
## at the feet, and where it starts to narrow and draw back up.
const BEAM_STRIKE := 0.08
const BEAM_FLASH := 0.2
const BEAM_NARROW := 0.65
const BEAM_RETRACT := 0.78
## Its four colours: white and three tones of the palette's gold ramp
## (base, light, shine). The beam's bands sit side by side, never over
## each other, so each band stays one clean colour.
const BEAM_CORE := Color(1.0, 1.0, 1.0)
const BEAM_SHINE := Color(1.0, 0.941, 0.627)
const BEAM_LIGHT := Color(0.949, 0.757, 0.306)
const BEAM_BASE := Color(0.784, 0.565, 0.18)
var _last_health := -1.0
## A foe's last blow: a white burst, a broken ring and shards.
var _pops: Array[Dictionary] = []
const POP_SECONDS := 0.32
## A glint over a foe that is about to strike.
var _glints: Array[Dictionary] = []
## Whether the last redraw had anything on it.
var _drew_any := true
const GLINT_SECONDS := 0.3


func setup(player: Player) -> void:
	instance = self
	_player = player
	z_index = 60
	Events.enemy_killed.connect(_on_kill)
	Events.level_up.connect(func(_level: int) -> void: level_up())
	player.health.changed.connect(_on_health)


func _on_kill(info: Dictionary) -> void:
	if info.get("fragment", false):
		return
	var rank := str(info.get("rank", "normal"))
	var color: Color = RANK_COLOR.get(rank, RANK_COLOR["normal"])
	var at: Vector2 = info.get("position", Vector2.ZERO) + Vector2(0, -16)
	for i in RANK_MOTES.get(rank, 3):
		_motes.append({"pos": at, "vel": Vector2.from_angle(randf() * TAU) * randf_range(60.0, 170.0) + Vector2(0, -60), "color": color,
			"age": 0.0, "delay": randf_range(0.25, 0.55), "trail": PackedVector2Array(), "size": randf_range(1.6, 2.6)})


func level_up() -> void:
	# Several levels at once share one beam: it flashes again rather than
	# stacking a second beam on the first.
	if _beams.is_empty():
		_beams.append({"age": 0.0, "seed": randi()})
	else:
		_beams[0]["age"] = BEAM_SECONDS * BEAM_STRIKE
	# A few sparks still spiral up round the beam's foot.
	for i in 12:
		_motes.append({"pos": _player.global_position + Vector2.from_angle(TAU * i / 12.0) * 16.0, "vel": Vector2(0, -randf_range(50.0, 130.0)),
			"color": BEAM_LIGHT, "age": 0.0, "delay": 99.0, "life": randf_range(0.7, 1.2), "spin": i, "trail": PackedVector2Array(), "size": 1.0})
	_light_beam()


## The beam lights the ground round it, brightest as it lands.
func _light_beam() -> void:
	if not is_instance_valid(_beam_light):
		_beam_light = PointLight2D.new()
		_beam_light.texture = Prop.LIGHT
		_beam_light.texture_scale = 6.0
		_beam_light.color = Color(1.0, 0.9, 0.6)
		add_child(_beam_light)
	_beam_light.energy = 0.0
	_beam_light.global_position = _player.global_position + Vector2(0, -12)
	if _beam_tween and _beam_tween.is_valid():
		_beam_tween.kill()
	var tween := _beam_light.create_tween()
	_beam_tween = tween
	tween.tween_interval(BEAM_SECONDS * BEAM_STRIKE)
	tween.tween_property(_beam_light, "energy", 2.2, BEAM_SECONDS * 0.06)
	tween.tween_property(_beam_light, "energy", 1.1, BEAM_SECONDS * (BEAM_NARROW - BEAM_STRIKE - 0.06))
	tween.tween_property(_beam_light, "energy", 0.0, BEAM_SECONDS * (1.0 - BEAM_NARROW))


func _on_health(current: float, maximum: float) -> void:
	if _last_health >= 0.0 and current - _last_health >= maximum * 0.04:
		for i in 12:
			_blooms.append({"pos": Vector2(randf_range(-18.0, 18.0), randf_range(-36.0, 0.0)), "age": -randf() * 0.3, "life": randf_range(0.7, 1.1)})
	_last_health = current


## A white star at a critical hit.
static func crit(at: Vector2) -> void:
	if instance:
		instance._stars.append({"pos": at + Vector2(0, -18), "age": 0.0, "angle": randf() * 0.6})


## Sparks where a blow lands: `away` is the way it was struck (from the
## striker toward the struck), `tint` the colour of its rim.
static func impact(at: Vector2, away: Vector2, tint: Color = Color(1.0, 0.82, 0.45)) -> void:
	if instance:
		instance._impacts.append({"pos": at.floor(), "away": away.normalized() if away != Vector2.ZERO else Vector2.RIGHT, "age": 0.0, "tint": tint})


## The pop of a felled foe, bigger for stronger ranks.
static func kill_pop(at: Vector2, rank: String = "normal", away: Vector2 = Vector2.RIGHT) -> void:
	if instance:
		var big: float = {"normal": 1.0, "elite": 1.3, "champion": 1.5, "miniboss": 1.9, "boss": 2.4}.get(rank, 1.0)
		instance._pops.append({"pos": (at + Vector2(0, -16)).floor(), "age": 0.0, "big": big, "away": away.normalized() if away != Vector2.ZERO else Vector2.RIGHT,
			"color": RANK_COLOR.get(rank, RANK_COLOR["normal"])})


## A glint over a foe winding up a blow: a sharp warning that reads at a glance.
static func glint(at: Vector2, tint: Color = Color(1.0, 0.9, 0.5)) -> void:
	if instance:
		instance._glints.append({"pos": at.floor(), "age": 0.0, "tint": tint})


func _process(delta: float) -> void:
	if _player == null:
		return
	for pop in _pops:
		pop["age"] += delta
	_pops = _pops.filter(func(pop: Dictionary) -> bool: return pop["age"] < POP_SECONDS)
	for glint_mark in _glints:
		glint_mark["age"] += delta
	_glints = _glints.filter(func(glint_mark: Dictionary) -> bool: return glint_mark["age"] < GLINT_SECONDS)
	for spark in _impacts:
		spark["age"] += delta
	_impacts = _impacts.filter(func(spark: Dictionary) -> bool: return spark["age"] < IMPACT_SECONDS)
	var home := _player.global_position + Vector2(0, -20)
	for mote in _motes:
		mote["age"] += delta
		var pos: Vector2 = mote["pos"]
		var vel: Vector2 = mote["vel"]
		var age: float = mote["age"]
		var delay: float = mote["delay"]
		if age > delay:
			# Homing: steer harder the longer it flies.
			var want: Vector2 = (home - pos).normalized() * (260.0 + 500.0 * (age - delay))
			vel = vel.lerp(want, minf(delta * 6.0, 1.0))
		elif mote.has("spin"):
			vel = vel.rotated(delta * 3.0) * 0.98
			pos += (home + Vector2(0, 20) - pos).orthogonal().normalized() * delta * 30.0
		else:
			vel *= 0.9
		pos += vel * delta
		mote["pos"] = pos
		mote["vel"] = vel
		var trail: PackedVector2Array = mote["trail"]
		trail.append(pos)
		if trail.size() > 7:
			trail.remove_at(0)
		mote["trail"] = trail
	_motes = _motes.filter(func(mote: Dictionary) -> bool:
		if mote.has("life"):
			return mote["age"] < mote["life"]
		var arrived: bool = mote["age"] > mote["delay"] and (mote["pos"] as Vector2).distance_to(home) < 14.0
		return not arrived and mote["age"] < 3.0
	)
	for star in _stars:
		star["age"] += delta
	_stars = _stars.filter(func(star: Dictionary) -> bool: return star["age"] < 0.28)
	for bloom in _blooms:
		bloom["age"] += delta
	_blooms = _blooms.filter(func(bloom: Dictionary) -> bool: return bloom["age"] < bloom["life"])
	for beam in _beams:
		beam["age"] += delta
	_beams = _beams.filter(func(beam: Dictionary) -> bool: return beam["age"] < BEAM_SECONDS)
	if is_instance_valid(_beam_light):
		_beam_light.global_position = _player.global_position + Vector2(0, -12)
	# Redrawn while anything is showing, and once more to clear the last.
	var busy: bool = not (_beams.is_empty() and _motes.is_empty() and _blooms.is_empty() and _impacts.is_empty() and _pops.is_empty() and _glints.is_empty() and _stars.is_empty())
	if busy or _drew_any:
		queue_redraw()
	_drew_any = busy


func _draw() -> void:
	if _player == null:
		return
	var feet := _player.global_position
	for beam in _beams:
		_draw_beam(beam, feet.floor())
	for mote in _motes:
		var color: Color = mote["color"]
		var trail: PackedVector2Array = mote["trail"]
		for i in range(1, trail.size()):
			PX.line(self, trail[i - 1], trail[i], Color(color, 0.12 + 0.5 * i / trail.size()), mote["size"] * (0.5 + 0.5 * i / trail.size()))
		PX.disc(self, mote["pos"], mote["size"] + 2.0, Color(color, 0.25))
		PX.disc(self, mote["pos"], mote["size"], color.lightened(0.4))
	for bloom in _blooms:
		if bloom["age"] < 0.0:
			continue
		var t: float = bloom["age"] / bloom["life"]
		var at: Vector2 = feet + bloom["pos"] + Vector2(0, -30.0 * t)
		var color := Color(0.55, 1.0, 0.6, 1.0 - t)
		draw_rect(Rect2(at + Vector2(-3, -1), Vector2(6, 2)), color)
		draw_rect(Rect2(at + Vector2(-1, -3), Vector2(2, 6)), color)
	for spark in _impacts:
		_draw_impact(spark)
	for pop in _pops:
		_draw_pop(pop)
	for glint_mark in _glints:
		_draw_glint(glint_mark)
	for star in _stars:
		var t: float = star["age"] / 0.28
		var size := 10.0 + 22.0 * t
		var color := Color(1, 1, 1, 1.0 - t)
		var center: Vector2 = star["pos"]
		for k in 4:
			var dir := Vector2.from_angle(star["angle"] + k * PI / 2.0)
			var side := dir.orthogonal() * size * 0.16
			PX.poly(self, PackedVector2Array([center + side, center + dir * size, center - side]), color)
		PX.disc(self, center, size * 0.25, Color(1.0, 0.95, 0.7, 1.0 - t))


## One impact spark, by its frame (0 to 3).
func _draw_impact(spark: Dictionary) -> void:
	var frame := mini(int(float(spark["age"]) / IMPACT_SECONDS * 4.0), 3)
	var c: Vector2 = spark["pos"]
	var away: Vector2 = spark["away"]
	var tint: Color = spark["tint"]
	var core := Color(1.0, 0.98, 0.88)
	match frame:
		0:
			draw_rect(Rect2(c - Vector2(1, 1), Vector2(3, 3)), core)
			for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
				draw_rect(Rect2(c + way * 2, Vector2.ONE), core)
				draw_rect(Rect2(c + way * 3, Vector2.ONE), tint)
		1:
			draw_rect(Rect2(c, Vector2.ONE), core)
			for k in range(2, 5):
				for way: Vector2 in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
					draw_rect(Rect2(c + way * k, Vector2.ONE), core if k < 4 else tint)
			for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
				draw_rect(Rect2(c + way * 3, Vector2.ONE), tint)
		2:
			for k in 8:
				if k % 3 == 1:
					continue
				var p := (c + Vector2.from_angle(k * TAU / 8.0) * 5.0).floor()
				draw_rect(Rect2(p, Vector2.ONE), Color(tint, 0.9))
		3:
			# Flecks thrown on past the blow.
			for k in 4:
				var spread := away.rotated((k - 1.5) * 0.45)
				var p := (c + spread * (6.0 + (k % 2) * 2.0)).floor()
				draw_rect(Rect2(p, Vector2.ONE), Color(tint, 0.7))



## A kill pop: a white flash, a ring that opens and breaks, and shards
## flung on past the blow, all in whole pixels.
func _draw_pop(pop: Dictionary) -> void:
	var t: float = pop["age"] / POP_SECONDS
	var c: Vector2 = pop["pos"]
	var big: float = pop["big"]
	var color: Color = pop["color"]
	if t < 0.25:
		var r := roundf((4.0 + 8.0 * t / 0.25) * big)
		PX.disc(self, c, r, Color(1.0, 1.0, 0.95, 0.9 - t * 2.0))
	var ring := roundf((8.0 + 26.0 * t) * big)
	var gaps := 10
	for k in gaps:
		if k % 3 == 2:
			continue
		var a := k * TAU / gaps + t
		PX.arc(self, c, ring, a, a + TAU / gaps * 0.7, 6, Color(color.lightened(0.3), 1.0 - t), 2.0)
	var away: Vector2 = pop["away"]
	for k in 8:
		var dir := away.rotated((k - 3.5) * 0.42)
		var p := (c + dir * (6.0 + 30.0 * t * big) + Vector2(0, 40.0 * t * t)).floor()
		draw_rect(Rect2(p, Vector2(2, 2)), Color(color, 1.0 - t))


## A glint: a four-point star that snaps open and shuts, over the head.
func _draw_glint(mark: Dictionary) -> void:
	var t: float = mark["age"] / GLINT_SECONDS
	var c: Vector2 = mark["pos"]
	var size := roundf(2.0 + 8.0 * sin(t * PI))
	var tint: Color = mark["tint"]
	for way: Vector2 in [Vector2.LEFT, Vector2.RIGHT, Vector2.UP, Vector2.DOWN]:
		for k in int(size):
			draw_rect(Rect2(c + way * k, Vector2.ONE), Color(1, 1, 1) if k < 2 else tint)
	draw_rect(Rect2(c - Vector2(1, 1), Vector2(3, 3)), Color(1, 1, 1))


## A level-up beam at the player's feet, in whole pixels: a white core, a
## band of shine either side and an outer band of light, a pool of light
## on the ground and rays thrown across it. No outline (it is light).
func _draw_beam(beam: Dictionary, feet: Vector2) -> void:
	var t: float = beam["age"] / BEAM_SECONDS
	var seed_value: int = beam["seed"]
	var age: float = beam["age"]
	var bottom := feet.y - 2.0
	var top := bottom - BEAM_TOP
	# Strike: a thin white bolt drops from the sky, a block of shine at its head.
	if t < BEAM_STRIKE:
		var head := lerpf(top, bottom, t / BEAM_STRIKE)
		draw_rect(Rect2(feet.x - 1, top, 3, head - top), BEAM_CORE)
		draw_rect(Rect2(feet.x - 2, head - 4, 5, 5), BEAM_SHINE)
		return
	# Widths of the three bands (half widths, in whole pixels). The beam
	# opens wide on landing, settles, narrows from the outside in, then the
	# core thins to a line that draws back up into the sky.
	var core := 2
	var inner := 5
	var outer := 9
	if t < BEAM_FLASH:
		outer = 12
		inner = 7
	elif t >= BEAM_RETRACT:
		outer = 0
		inner = 0
		core = 1
		var up := (t - BEAM_RETRACT) / (1.0 - BEAM_RETRACT)
		bottom = roundf(lerpf(bottom, top, up * up))
	elif t >= BEAM_NARROW:
		var n := (t - BEAM_NARROW) / (BEAM_RETRACT - BEAM_NARROW)
		outer = 0 if n > 0.5 else 6
		inner = 3 if n > 0.5 else 4
	# The pool of light on the ground and the rays, while the beam stands.
	if t < BEAM_RETRACT:
		var spread := clampf((t - BEAM_STRIKE) / (BEAM_FLASH - BEAM_STRIKE), 0.0, 1.0)
		var shrink := clampf((t - BEAM_NARROW) / (BEAM_RETRACT - BEAM_NARROW), 0.0, 1.0)
		var pool := roundf((10.0 + 8.0 * spread) * (1.0 - 0.6 * shrink))
		_ground_ellipse(feet, pool, Color(BEAM_BASE, 0.4))
		_ground_ellipse(feet, roundf(pool * 0.55), Color(BEAM_LIGHT, 0.5))
		_draw_rays(feet, seed_value, spread * (1.0 - shrink), age)
	# The beam itself, four rows at a time, its edges shimmering by a pixel.
	var y := top
	while y < bottom:
		var rows := minf(4.0, bottom - y)
		var row := int((y - top) / 4.0)
		var wobble := 1 if sin(row * 0.9 + age * 18.0 + seed_value % 7) > 0.6 else 0
		# The last rows flare out where the light meets the ground.
		var flare := 2 if bottom - y <= 8.0 and t < BEAM_NARROW else 0
		var o := outer + wobble + flare if outer > 0 else 0
		var i := inner + flare if inner > 0 else 0
		var c := core
		if c > 0:
			draw_rect(Rect2(feet.x - c + 1, y, c * 2 - 1, rows), Color(BEAM_CORE, 0.8))
		if i > c:
			draw_rect(Rect2(feet.x - i + 1, y, i - c, rows), Color(BEAM_SHINE, 0.6))
			draw_rect(Rect2(feet.x + c, y, i - c, rows), Color(BEAM_SHINE, 0.6))
		if o > i:
			draw_rect(Rect2(feet.x - o + 1, y, o - i, rows), Color(BEAM_LIGHT, 0.3))
			draw_rect(Rect2(feet.x + i, y, o - i, rows), Color(BEAM_LIGHT, 0.3))
		y += rows
	# Flecks of shine rising inside the beam.
	if t < BEAM_RETRACT:
		var height := bottom - top
		for k in 7:
			var speed := 160.0 + float((seed_value >> k) % 5) * 40.0
			var rise := fposmod(age * speed + k * 61.0, height * 0.5)
			var x := feet.x + float((seed_value >> (k + 3)) % 9) - 4.0
			draw_rect(Rect2(x, bottom - 6.0 - rise, 1, 2), BEAM_SHINE)
	# The flash where it lands.
	if t < BEAM_FLASH:
		var f := (t - BEAM_STRIKE) / (BEAM_FLASH - BEAM_STRIKE)
		PX.disc(self, feet + Vector2(0, -6), roundf(5.0 + 7.0 * f), Color(BEAM_CORE, 0.9 * (1.0 - f)))
		PX.arc(self, feet + Vector2(0, -6), roundf(8.0 + 14.0 * f), 0.0, TAU, 0, Color(BEAM_SHINE, 1.0 - f), 1.0)


## Rays of light thrown out along the ground from the beam's foot, squashed
## to lie flat (the ground is seen from above at a slant).
func _draw_rays(feet: Vector2, seed_value: int, reach: float, age: float) -> void:
	if reach <= 0.0:
		return
	for k in 8:
		var way := Vector2.from_angle(k * TAU / 8.0 + float(seed_value % 8) * 0.05)
		var length := (14.0 + float((seed_value >> k) % 4) * 4.0) * reach
		# Each ray pulses, its tip a pixel or two longer, then shorter.
		length += 2.0 if sin(age * 14.0 + k) > 0.0 else 0.0
		var steps := int(length)
		for s in range(6, steps):
			var p := (feet + Vector2(way.x, way.y * 0.5) * s).floor()
			draw_rect(Rect2(p, Vector2.ONE), BEAM_LIGHT if s < steps - 3 else BEAM_BASE)


## A flat ellipse of light on the ground, twice as wide as it is tall.
func _ground_ellipse(centre: Vector2, half_width: float, colour: Color) -> void:
	if half_width < 1.0:
		return
	var half_height := maxf(roundf(half_width * 0.5), 1.0)
	for dy in range(-int(half_height), int(half_height) + 1):
		var span := 1.0 - float(dy * dy) / (half_height * half_height)
		if span < 0.0:
			continue
		var half := floori(half_width * sqrt(span))
		draw_rect(Rect2(centre.x - half, centre.y + dy, half * 2 + 1, 1), colour)
