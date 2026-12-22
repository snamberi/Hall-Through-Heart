class_name TwistArt
extends Node2D
## The look of the swords' own twists (SwordTwists): what each reworked
## sword move leaves in the world, drawn in whole pixels like the rest of
## the ability effects (PatternArt), in its own palette (PatternArt.LOOKS,
## keyed by the twist's name) and never with a black outline.
##
##   cast   a flourish over the caster as the move goes off (_cast_<twist>)
##   fx     something that stays for a while: a crescent of fire, a block of
##          ice, a bolt from the sky, a king's blade falling... (_fx_<kind>)

const PX := preload("res://scripts/effects/pixel_draw.gd")

## The nine fallen kings' colours (the Ninefold Blade), light to deep.
const KING_HEX := ["ffe08a", "ff7a5a", "8ae0ff", "b88aff", "8aff9a", "ff8ad0", "fff6d8", "ffb040", "7ab0ff"]

var kind := ""
## "cast" or "fx"
var role := "fx"
var pal: Array[Color] = []
var aim := Vector2.RIGHT
var radius := 40.0
var life := 0.6
var follow: Node2D
## What a kind needs besides: points, an end, when it strikes, a tint...
var data: Dictionary = {}
var _time := 0.0
var _bits: Array[Vector4] = []
var _trail: Array[Vector2] = []
var _had_follow := false


static func king(i: int) -> Color:
	return Color(str(KING_HEX[posmod(i, KING_HEX.size())]))


## A twist's flourish over the caster as it goes off.
static func cast(parent: Node, follow_node: Node2D, p_kind: String, tint: Color, p_aim: Vector2, reach: float = 40.0) -> void:
	if follow_node == null:
		return
	var made := spawn(parent, follow_node.global_position, p_kind, "cast", PatternArt.palette(p_kind, tint), p_aim, 0.55, {}, follow_node)
	if made:
		made.radius = clampf(reach, 12.0, 200.0)


## The twists with a flourish of their own (_cast_<twist> below).
const CASTS := ["searing_wake", "rime_freeze", "night_cut", "thunder_call", "iaido", "nine_cuts", "moon", "kingsfall", "petals",
	"kings_beat", "pulse", "storm_nodes", "oath_echo", "fuse", "shatter_dance", "sentence", "pyre"]


## Whether a twist has a flourish of its own.
static func has_cast(p_kind: String) -> bool:
	return p_kind in CASTS


## Something a twist leaves in the world for `seconds`, in the twist's own
## palette (`look`), optionally following a node.
static func fx(parent: Node, at: Vector2, p_kind: String, look: String, tint: Color, p_aim: Vector2, seconds: float, extra: Dictionary = {}, follow_node: Node2D = null) -> TwistArt:
	return spawn(parent, at, p_kind, "fx", PatternArt.palette(look, tint), p_aim, seconds, extra, follow_node)


static func spawn(parent: Node, at: Vector2, p_kind: String, p_role: String, colors: Array[Color], p_aim: Vector2, seconds: float, extra: Dictionary, follow_node: Node2D) -> TwistArt:
	if parent == null or not is_instance_valid(parent):
		return null
	var art := TwistArt.new()
	art.kind = p_kind
	art.role = p_role
	art.pal = colors
	art.aim = p_aim.normalized() if p_aim.length() > 0.01 else Vector2.RIGHT
	art.life = maxf(seconds, 0.05)
	art.data = extra
	art.follow = follow_node
	art._had_follow = follow_node != null
	art.radius = float(extra.get("radius", 40.0))
	art.position = at.round()
	art.z_index = int(extra.get("z", 56))
	parent.add_child(art)
	return art


func _ready() -> void:
	for i in 24:
		_bits.append(Vector4(randf() * TAU, randf(), randf_range(0.6, 1.0), randf()))


func _process(delta: float) -> void:
	_time += delta
	if _time >= life:
		queue_free()
		return
	if kind == "wisp":
		# A wisp of life flies home to whoever it follows.
		_trail.push_front(global_position)
		if _trail.size() > 6:
			_trail.pop_back()
		if is_instance_valid(follow):
			var home := follow.global_position + Vector2(0, -16)
			global_position = global_position.lerp(home, minf(delta * 9.0, 1.0))
	elif is_instance_valid(follow):
		global_position = follow.global_position.round()
	elif _had_follow and kind == "ice_block":
		# The frozen foe is gone: so is its ice.
		queue_free()
		return
	queue_redraw()


func _c(i: int, alpha: float = 1.0) -> Color:
	return Color(pal[clampi(i, 0, pal.size() - 1)], clampf(alpha, 0.0, 1.0))


func _p(at: Vector2, c: Color, size: int = 1) -> void:
	draw_rect(Rect2(at.floor(), Vector2(size, size)), c)


func _draw() -> void:
	var t := _time / life
	var fade := 1.0 - t * t
	var method := ("_cast_" if role == "cast" else "_fx_") + kind
	if has_method(method):
		call(method, t, fade)


# ------------------------------------------------------- lasting things

## Searing Cut: a crescent of fire left burning on the ground: tall
## tongues of flame on a line of scorched earth, embers lifting off.
func _fx_fire_crescent(t: float, _fade: float) -> void:
	var points: Array = data.get("points", [])
	var ending := clampf((1.0 - t) * 4.0, 0.0, 1.0)
	for i in points.size():
		var at: Vector2 = points[i]
		# Scorched earth joining each flame to the next.
		if i + 1 < points.size():
			var next: Vector2 = points[i + 1]
			PX.line(self, at + Vector2(0, 1), next + Vector2(0, 1), _c(3, 0.45 * ending), 3.0)
			PX.line(self, at, next, _c(2, 0.5 * ending), 1.0)
		for k in 4:
			var b := _bits[(i * 4 + k) % _bits.size()]
			var base := at + Vector2((k - 1.5) * 3.0, 0)
			var tall := int((10.0 + 12.0 * b.y) * ending * (0.7 + 0.3 * sin(_time * 13.0 + b.x * 3.0)))
			for h in tall:
				var share := float(h) / maxf(tall, 1.0)
				var shade := 0 if share > 0.75 else (1 if share > 0.35 else 2)
				var sway := roundf(sin(_time * 10.0 + h * 0.6 + b.x) * share * 2.0)
				_p(base + Vector2(sway, -h), _c(shade, ending), 2 if share < 0.6 else 1)
			_p(base + Vector2(0, 1), _c(4, ending))
		# Embers lifting off.
		for e in 2:
			var b2 := _bits[(i * 2 + e + 7) % _bits.size()]
			var rise := fmod(_time * (0.8 + b2.z) + b2.w, 1.0)
			_p(at + Vector2((b2.y - 0.5) * 12.0, -10.0 - 26.0 * rise), _c(0, (1.0 - rise) * ending))


## Rime Slash: a foe frozen solid in a block of ice.
func _fx_ice_block(t: float, _fade: float) -> void:
	var half := float(data.get("size", 12.0)) + 3.0
	var top := -half * 2.0 - 4.0
	var grow := minf(t * 8.0, 1.0)
	var cracking := t > 0.8
	var box := PackedVector2Array([
		Vector2(-half, 2), Vector2(-half - 2, top * 0.5 * grow), Vector2(-half * 0.4, top * grow), Vector2(half * 0.5, top * grow - 2),
		Vector2(half + 2, top * 0.45 * grow), Vector2(half, 2)])
	PX.poly(self, box, _c(1, 0.42))
	for i in box.size():
		PX.line(self, box[i], box[(i + 1) % box.size()], _c(4, 0.95), 1.0)
	# Facets and glints.
	PX.line(self, Vector2(-half * 0.4, top * grow), Vector2(-half * 0.1, 0), _c(0, 0.8), 1.0)
	PX.line(self, Vector2(half * 0.5, top * grow - 2), Vector2(half * 0.2, -4), _c(2, 0.7), 1.0)
	if int(_time * 6.0) % 3 == 0:
		_p(Vector2(-half * 0.6, top * 0.6 * grow), Color.WHITE, 2)
	_p(Vector2(half * 0.35, top * 0.8 * grow), Color.WHITE)
	if cracking:
		var spread := (t - 0.8) * 5.0
		for i in 4:
			var d := Vector2.from_angle(_bits[i].x)
			PX.line(self, Vector2(0, top * 0.5), Vector2(0, top * 0.5) + d * half * spread, _c(3), 1.0)
	# Frost on the ground about it.
	for i in 6:
		var b := _bits[i]
		_p(Vector2((b.y - 0.5) * half * 2.6, 2.0 + b.z * 2.0), _c(0, 0.7))


## A swing of the blade drawn in whole pixels: a band in its own colours
## sweeping across, its tail fading (the shadow cut, the kings' cuts).
func _fx_slash(t: float, fade: float) -> void:
	var reach := float(data.get("reach", 50.0))
	var spread := float(data.get("arc", 1.8))
	var tint: Color = data.get("tint", pal[1])
	var centre := Vector2(0, -12)
	var sweep := minf(t * 3.0, 1.0)
	var from := aim.angle() - spread * 0.5
	var to := from + spread * sweep
	var tail := maxf(from, to - spread * 0.7)
	PX.arc(self, centre, reach, tail, to, 0, Color(tint.lightened(0.45), fade), 2.0)
	PX.arc(self, centre, reach - 3.0, tail, to, 0, Color(tint, fade * 0.9), 2.0)
	PX.arc(self, centre, reach - 6.0, tail + (to - tail) * 0.4, to, 0, Color(tint.darkened(0.35), fade * 0.7), 1.0)
	# The bright point of the blade at the front of the sweep.
	_p(centre + Vector2.from_angle(to) * reach - Vector2.ONE, Color(Color.WHITE, fade), 3)


## Night Cut: a wisp of life flying back to its taker.
func _fx_wisp(t: float, fade: float) -> void:
	for k in range(1, _trail.size()):
		_p(_trail[k] - global_position, _c(2, (0.7 - k * 0.1) * fade), 2 if k < 3 else 1)
	PX.disc(self, Vector2.ZERO, 3.0 + roundf(sin(_time * 20.0)), _c(1, fade))
	_p(Vector2(-1, -1), _c(0, fade), 2)
	if t > 0.85:
		PX.arc(self, Vector2.ZERO, 6.0 + 10.0 * (t - 0.85) * 6.0, 0.0, TAU, 0, _c(0, fade), 1.0)


## Thunder Cut: a warning glyph over the foe, then the bolt from the sky.
func _fx_sky_bolt(t: float, fade: float) -> void:
	var at_strike := float(data.get("strike", 0.5))
	if t < at_strike:
		var lead := t / at_strike
		# A spark ring tightening on the ground and a cloud mark above.
		PX.arc(self, Vector2(0, 2), 18.0 - 10.0 * lead, 0.0, TAU, 0, _c(2, 0.6 + 0.4 * lead), 1.0)
		for i in 4:
			var a := _time * 6.0 + TAU * i / 4.0
			_p(Vector2(cos(a) * (18.0 - 10.0 * lead), 2.0 + sin(a) * 6.0), _c(0, 1.0))
		PX.disc(self, Vector2(-5, -64), 5.0, _c(3, 0.5 * lead))
		PX.disc(self, Vector2(3, -66), 6.0, _c(3, 0.5 * lead))
		return
	var after := (t - at_strike) / maxf(1.0 - at_strike, 0.01)
	var hold := 1.0 - after
	# The bolt itself: jagged, white at its heart.
	var p := Vector2((_bits[0].y - 0.5) * 40.0, -220.0)
	var steps := 9
	for k in steps:
		var next := p.lerp(Vector2(0, -8), 1.0 / float(steps - k))
		if k < steps - 1:
			next.x += (_bits[(k + 1) % _bits.size()].y - 0.5) * 18.0
		PX.line(self, p, next, _c(2, hold), 3.0)
		PX.line(self, p, next, _c(0, hold), 1.0)
		if k % 3 == 1:
			PX.line(self, next, next + Vector2((_bits[k].z - 0.8) * 30.0, 10.0), _c(1, hold * 0.8), 1.0)
		p = next
	PX.disc(self, Vector2(0, -8), 4.0 + 12.0 * after, Color(Color.WHITE, hold * 0.8))
	PX.arc(self, Vector2(0, 2), 10.0 + 26.0 * after, 0.0, TAU, 0, _c(1, fade), 2.0)
	for i in 8:
		var d := Vector2.from_angle(TAU * i / 8.0 + _bits[i].x * 0.3)
		_p(Vector2(0, -6) + d * (6.0 + 22.0 * after), _c(0, hold))


## Iaido: a hairline along the path, then the cut opening all at once.
func _fx_iaido_line(t: float, fade: float) -> void:
	var to: Vector2 = data.get("to", aim * 100.0)
	var split := float(data.get("split", 0.4))
	var side := to.orthogonal().normalized() if to.length() > 1.0 else Vector2.UP
	if t < split:
		PX.line(self, Vector2(0, -12), to + Vector2(0, -12), _c(2, 0.55), 1.0)
		var glint := to * (t / split) + Vector2(0, -12)
		PX.line(self, glint - to.normalized() * 6.0, glint, Color.WHITE, 1.0)
		return
	var open := (t - split) / maxf(1.0 - split, 0.01)
	var gap := side * 6.0 * open
	PX.line(self, Vector2(0, -12) + gap, to + Vector2(0, -12) + gap, _c(1, fade), 2.0)
	PX.line(self, Vector2(0, -12) - gap, to + Vector2(0, -12) - gap, _c(2, fade), 2.0)
	if open < 0.35:
		PX.line(self, Vector2(0, -12), to + Vector2(0, -12), Color(Color.WHITE, 1.0 - open * 2.5), 3.0)
	for i in 10:
		var b := _bits[i]
		var at := to * b.y + Vector2(0, -12) + side * (b.z - 0.8) * 30.0 * open
		_p(at, _c(0 if i % 2 == 0 else 1, fade))


## Nine Cuts: a nine-pointed star in the kings' colours where it ends.
func _fx_nine_star(t: float, fade: float) -> void:
	var centre := Vector2(0, -12)
	var r := radius * (0.3 + 0.7 * minf(t * 2.0, 1.0))
	for i in 9:
		var d := Vector2.from_angle(aim.angle() + TAU * i / 9.0)
		PX.line(self, centre + d * r * 0.25, centre + d * r, Color(king(i), fade), 2.0)
		_p(centre + d * r - Vector2.ONE, Color(Color.WHITE, fade), 2)
	PX.arc(self, centre, r * 0.3, 0.0, TAU, 0, _c(1, fade), 1.0)


## Moon Form: a full moon ringing the caster, lifting what it touches.
func _fx_full_moon(t: float, fade: float) -> void:
	var r := radius * minf(t * 3.0, 1.0)
	var centre := Vector2(0, -8)
	PX.disc(self, centre, r, _c(1, 0.18 * fade))
	PX.arc(self, centre, r, 0.0, TAU, 0, _c(0, fade), 2.0)
	PX.arc(self, centre, r - 4.0, 0.0, TAU, 0, _c(2, fade * 0.6), 1.0)
	# Craters and silver motes drifting up.
	for i in 5:
		var b := _bits[i]
		PX.disc(self, centre + Vector2.from_angle(b.x) * r * 0.55 * b.y, 2.0 + 2.0 * b.z, _c(2, 0.35 * fade))
	for i in 12:
		var b := _bits[i + 5]
		var a := b.x + _time * 1.5
		_p(centre + Vector2(cos(a), sin(a) * 0.6) * r - Vector2(0, 30.0 * t * b.z), _c(0, fade))


## Kingsfall: a king's blade falling from the sky onto a crowned foe.
func _fx_king_blade(t: float, fade: float) -> void:
	var land := float(data.get("land", 0.5))
	if t < land:
		var drop := t / land
		var y := lerpf(-200.0, -26.0, drop * drop)
		PX.disc(self, Vector2(0, 3), 3.0 + 7.0 * drop, _c(3, 0.45))
		sprite_of("king_blade", Vector2(0, y), 1.0, 2)
		return
	var after := (t - land) / maxf(1.0 - land, 0.01)
	sprite_of("king_blade", Vector2(0, -26), fade, 2)
	for i in 6:
		var d := Vector2.from_angle(_bits[i].x)
		PX.line(self, Vector2(0, 2), Vector2(0, 2) + Vector2(d.x, d.y * 0.4) * (8.0 + 22.0 * after), _c(3, fade), 1.0)
	PX.arc(self, Vector2(0, 2), 8.0 + 34.0 * after, 0.0, TAU, 0, _c(1, fade), 2.0)


## Petal Rhythm: a storm of petals whirling round the caster.
func _fx_petal_storm(_t: float, fade: float) -> void:
	for i in 16:
		var b := _bits[i]
		var a := b.x + _time * (2.4 + b.z * 2.0)
		var r := radius * (0.45 + 0.55 * b.y)
		var at := Vector2(cos(a) * r, sin(a) * r * 0.6 - 14.0)
		PatternArt.sprite_turned(self, "petal", at, pal, a + _time * 4.0, fade)


## Pulse: a ring of blood beating out from the caster.
func _fx_blood_ring(t: float, fade: float) -> void:
	var r := radius * (0.25 + 0.75 * (1.0 - pow(1.0 - t, 3.0)))
	PX.arc(self, Vector2(0, -6), r, 0.0, TAU, 0, _c(1, fade), 3.0)
	PX.arc(self, Vector2(0, -6), r - 3.0, 0.0, TAU, 0, _c(2, fade * 0.8), 1.0)
	# Veins running out from the ring.
	for i in 12:
		var a := TAU * i / 12.0 + _bits[i].x * 0.2
		var p := Vector2(0, -6) + Vector2(cos(a), sin(a) * 0.7) * r
		var q := p + Vector2(cos(a + 0.4), sin(a + 0.4) * 0.7) * 5.0
		PX.line(self, p, q, _c(3, fade), 1.0)
		PX.line(self, q, q + Vector2(cos(a - 0.3), sin(a - 0.3) * 0.7) * 4.0, _c(3, fade * 0.7), 1.0)
	var beat := 2 if t < 0.25 else 1
	sprite_of("heart", Vector2(0, -44), fade, beat)


## Storm Rush: a node of the storm crackling where you bounced.
func _fx_storm_node(t: float, fade: float) -> void:
	var centre := Vector2(0, -10)
	PX.disc(self, centre, 4.0, _c(1, fade))
	_p(centre - Vector2.ONE, Color(Color.WHITE, fade), 2)
	PX.arc(self, centre, 7.0 + 3.0 * sin(_time * 18.0), 0.0, TAU, 0, _c(2, fade * 0.8), 1.0)
	for i in 4:
		var a := _bits[(i + int(_time * 12.0)) % _bits.size()].x
		var p := centre
		for k in 3:
			var next := p + Vector2.from_angle(a + (k - 1) * 0.6) * 4.0
			PX.line(self, p, next, _c(0, fade), 1.0)
			p = next
	PX.arc(self, Vector2(0, 4), 8.0 + 6.0 * t, 0.0, TAU, 0, _c(3, fade * 0.5), 1.0)


## Oathstride: an echo of you running a leg again, in a king's colour.
func _fx_streak(t: float, fade: float) -> void:
	var to: Vector2 = data.get("to", aim * 80.0)
	var tint: Color = data.get("tint", pal[1])
	var run := minf(t * 2.5, 1.0)
	var head := to * run
	var tail := to * maxf(run - 0.6, 0.0)
	PX.line(self, tail + Vector2(0, -12), head + Vector2(0, -12), Color(tint, fade), 4.0)
	PX.line(self, tail + Vector2(0, -12), head + Vector2(0, -12), Color(tint.lightened(0.6), fade), 1.0)
	# Chevrons pointing the way it runs, and a ghostly head.
	var dir := to.normalized() if to.length() > 1.0 else aim
	var side := dir.orthogonal()
	for k in 3:
		var at := tail.lerp(head, (k + 1) / 4.0) + Vector2(0, -12)
		PX.line(self, at - dir * 4.0 + side * 4.0, at, Color(tint.darkened(0.2), fade), 1.0)
		PX.line(self, at - dir * 4.0 - side * 4.0, at, Color(tint.darkened(0.2), fade), 1.0)
	PX.disc(self, head + Vector2(0, -20), 4.0, Color(tint, fade * 0.7))
	PX.disc(self, head + Vector2(0, -10), 5.0, Color(tint, fade * 0.5))


## Sentence Carried: the headsman's blade dropping on the next foe.
func _fx_guillotine(t: float, fade: float) -> void:
	var land := float(data.get("land", 0.45))
	if t < land:
		var drop := t / land
		PX.line(self, Vector2(-8, -160), Vector2(-8, lerpf(-150.0, -34.0, drop * drop)), _c(3, 0.6), 1.0)
		PX.line(self, Vector2(8, -160), Vector2(8, lerpf(-150.0, -34.0, drop * drop)), _c(3, 0.6), 1.0)
		sprite_of("guillotine", Vector2(0, lerpf(-150.0, -22.0, drop * drop)), 1.0, 2)
		PX.disc(self, Vector2(0, 3), 4.0 + 6.0 * drop, _c(3, 0.4))
		return
	var after := (t - land) / maxf(1.0 - land, 0.01)
	sprite_of("guillotine", Vector2(0, -22), fade, 2)
	for i in 10:
		var b := _bits[i]
		_p(Vector2((b.y - 0.5) * 40.0 * after, -6.0 - 18.0 * after * b.z + 30.0 * after * after), _c(1 if i % 2 == 0 else 4, fade), 2)
	PX.arc(self, Vector2(0, 2), 10.0 + 26.0 * after, 0.0, TAU, 0, _c(2, fade), 2.0)


## Pyre: a pillar of flame standing where the blade went in.
func _fx_pyre_pillar(t: float, fade: float) -> void:
	var rise := minf(t * 6.0, 1.0)
	var falling := clampf((t - 0.85) / 0.15, 0.0, 1.0)
	var tall := 70.0 * rise * (1.0 - falling)
	PX.disc(self, Vector2(0, 2), radius * 0.35, _c(3, 0.22 * fade))
	PX.arc(self, Vector2(0, 2), radius * (0.9 + 0.1 * sin(_time * 10.0)), 0.0, TAU, 0, _c(2, 0.6 * fade), 1.0)
	for k in int(tall / 2.0):
		var y := -k * 2.0
		var share := float(k) / maxf(tall / 2.0, 1.0)
		var wide := (9.0 - 5.0 * share) * (0.85 + 0.15 * sin(_time * 18.0 + k * 0.7))
		var sway := roundf(sin(_time * 9.0 + k * 0.4) * 2.0 * share)
		var shade := 0 if share > 0.85 else (1 if share > 0.45 else 2)
		draw_rect(Rect2(Vector2(sway - wide, y).floor(), Vector2(wide * 2.0, 2)), _c(shade + 1, fade))
		draw_rect(Rect2(Vector2(sway - wide * 0.45, y).floor(), Vector2(wide * 0.9, 2)), _c(shade, fade))
	for i in 12:
		var b := _bits[i]
		var up := fmod(_time * (1.2 + b.z) + b.w, 1.0)
		_p(Vector2((b.y - 0.5) * 26.0, -tall * up - 4.0), _c(0, (1.0 - up) * fade))


## Combust Cut: a lit fuse sputtering over a foe until it bursts.
func _fx_fuse(_t: float, fade: float) -> void:
	var at := Vector2(0, -34)
	PX.line(self, Vector2(0, -24), at, _c(3, fade), 1.0)
	var flick := int(_time * 24.0) % 3
	_p(at - Vector2(1, 1), _c(flick, fade), 3)
	for i in 4:
		var b := _bits[(i + int(_time * 10.0)) % _bits.size()]
		_p(at + Vector2.from_angle(b.x) * (2.0 + 5.0 * b.y), _c(0, fade))


func sprite_of(name: String, at: Vector2, alpha: float, size: int = 1) -> void:
	PatternArt.sprite(self, name, at, pal, alpha, aim.x < 0.0 and name == "guillotine", false, size)


# ------------------------------------------------- casts, one per twist

func _cast_searing_wake(t: float, fade: float) -> void:
	# Flames licking up along the front of the cut.
	for i in 7:
		var a := aim.angle() + lerpf(-0.9, 0.9, i / 6.0)
		var base := Vector2.from_angle(a) * radius * 0.6 + Vector2(0, -6)
		var tall := int((5.0 + 5.0 * _bits[i].y) * fade)
		for h in tall:
			_p(base + Vector2(roundf(sin(_time * 18.0 + i + h)), -h - 8.0 * t), _c(0 if h > tall - 2 else (1 if h > tall / 2 else 2), fade), 2 if h < 2 else 1)


func _cast_rime_freeze(t: float, fade: float) -> void:
	# A puff of frost mist rolling off the blade, with flakes.
	for i in 12:
		var b := _bits[i]
		var at := aim * (10.0 + 30.0 * t * b.z) + aim.orthogonal() * (b.y - 0.5) * 30.0 + Vector2(0, -12)
		PX.disc(self, at, 2.0 + 3.0 * t, _c(1, fade * 0.5))
		_p(at, _c(0, fade))
	_snowflake(Vector2(0, -50), 5.0, fade)


func _cast_night_cut(t: float, fade: float) -> void:
	# An eye of shadow opening behind you.
	var at := -aim * 16.0 + Vector2(0, -20)
	var open := minf(t * 3.0, 1.0)
	PX.line(self, at + Vector2(-7, 0), at + Vector2(7, 0), _c(2, fade), 1.0)
	PX.arc(self, at, 7.0, PI + 0.3, TAU - 0.3, 0, _c(1, fade * open), 1.0)
	PX.arc(self, at, 7.0, 0.3, PI - 0.3, 0, _c(1, fade * open), 1.0)
	_p(at - Vector2.ONE, _c(0, fade * open), 2)


func _cast_thunder_call(t: float, fade: float) -> void:
	# A storm cloud gathering over your head, sparking.
	var at := Vector2(0, -60 - 6.0 * t)
	PX.disc(self, at + Vector2(-5, 0), 5.0, _c(3, fade))
	PX.disc(self, at + Vector2(4, -2), 6.0, _c(3, fade))
	PX.disc(self, at + Vector2(0, 1), 4.0, _c(2, fade))
	if int(_time * 14.0) % 2 == 0:
		PX.line(self, at + Vector2(0, 4), at + Vector2(-3, 10), _c(0, fade), 1.0)
		PX.line(self, at + Vector2(-3, 10), at + Vector2(1, 14), _c(0, fade), 1.0)


func _cast_iaido(t: float, fade: float) -> void:
	# A glint running along the sheathed blade at your hip.
	var hip := Vector2(-aim.x * 4.0, -10)
	var along := Vector2(aim.x if absf(aim.x) > 0.1 else 1.0, 0.25).normalized()
	PX.line(self, hip - along * 9.0, hip + along * 9.0, _c(3, fade), 2.0)
	var g := hip.lerp(hip + along * 9.0, fmod(t * 2.0, 1.0))
	_p(g - Vector2.ONE, Color(Color.WHITE, fade), 2)


func _cast_nine_cuts(t: float, fade: float) -> void:
	# Nine motes in the kings' colours circling into the blade.
	for i in 9:
		var a := TAU * i / 9.0 + _time * 6.0
		var r := 22.0 * (1.0 - t)
		_p(Vector2(cos(a), sin(a) * 0.6) * r + Vector2(0, -16), Color(king(i), fade), 2)
	PatternArt.sprite(self, "mark_crown", Vector2(0, -52), pal, fade)


func _cast_moon(t: float, fade: float) -> void:
	# A crescent moon rising over you.
	var at := Vector2(0, -48 - 8.0 * t)
	PX.arc(self, at, 7.0, -2.2, 2.2, 0, _c(1, fade), 3.0)
	PX.arc(self, at + Vector2(3, 0), 6.0, -1.8, 1.8, 0, _c(0, fade), 1.0)


func _cast_kingsfall(t: float, fade: float) -> void:
	PatternArt.sprite(self, "mark_crown", Vector2(0, -50 - 6.0 * t), pal, fade, false, false, 2)


func _cast_petals(t: float, fade: float) -> void:
	for i in 8:
		var b := _bits[i]
		var at := aim * (8.0 + 30.0 * t * b.z) + aim.orthogonal() * (b.y - 0.5) * 26.0 + Vector2(0, -16 + 10.0 * t * t)
		PatternArt.sprite_turned(self, "petal", at, pal, b.x + _time * 6.0, fade)


func _cast_kings_beat(t: float, fade: float) -> void:
	var beat := 1 + int(fmod(_time * 8.0, 2.0))
	PatternArt.sprite(self, "mark_crown", Vector2(0, -60), pal, fade)
	PatternArt.sprite(self, "heart", Vector2(0, -48), PatternArt.palette("pulse"), fade, false, false, beat)
	for i in 9:
		var a := TAU * i / 9.0
		_p(Vector2(cos(a), sin(a) * 0.6) * (10.0 + 14.0 * t) + Vector2(0, -16), Color(king(i), fade))


func _cast_pulse(t: float, fade: float) -> void:
	var beat := 1 + int(fmod(_time * 8.0, 2.0))
	PatternArt.sprite(self, "heart", Vector2(0, -50), pal, fade, false, false, beat)
	PX.arc(self, Vector2(0, -6), 8.0 + 20.0 * t, 0.0, TAU, 0, _c(1, fade * 0.7), 1.0)


func _cast_storm_nodes(_t: float, fade: float) -> void:
	# Sparks skittering over your body as you ride the lightning.
	for i in 6:
		var b := _bits[(i + int(_time * 16.0)) % _bits.size()]
		var p := Vector2((b.y - 0.5) * 20.0, -6.0 - 22.0 * b.z)
		PX.line(self, p, p + Vector2.from_angle(b.x) * 5.0, _c(0 if i % 2 == 0 else 1, fade), 1.0)


func _cast_oath_echo(t: float, fade: float) -> void:
	# Nine coloured chevrons streaming out the way you go.
	var side := aim.orthogonal()
	for i in 9:
		var along := aim * (6.0 + i * 5.0 * minf(t * 2.0, 1.0)) + Vector2(0, -14)
		var c := Color(king(i), fade)
		PX.line(self, along - aim * 3.0 + side * 3.0, along, c, 1.0)
		PX.line(self, along - aim * 3.0 - side * 3.0, along, c, 1.0)


func _cast_fuse(_t: float, fade: float) -> void:
	# A spark sputtering at the tip of the blade.
	var at := aim * 22.0 + Vector2(0, -12)
	for i in 6:
		var b := _bits[(i + int(_time * 20.0)) % _bits.size()]
		_p(at + Vector2.from_angle(b.x) * 6.0 * b.y, _c(i % 3, fade))
	_p(at - Vector2.ONE, Color(Color.WHITE, fade), 2)


func _cast_shatter_dance(t: float, fade: float) -> void:
	# Three snowflakes turning round you.
	for i in 3:
		var a := TAU * i / 3.0 + _time * 7.0
		_snowflake(Vector2(cos(a), sin(a) * 0.6) * (14.0 + 10.0 * t) + Vector2(0, -16), 4.0, fade)


func _cast_sentence(t: float, fade: float) -> void:
	PatternArt.sprite(self, "guillotine", Vector2(0, -54 - 6.0 * t), pal, fade)


func _cast_pyre(t: float, fade: float) -> void:
	# Sparks flung up off the blade as it goes in.
	for i in 10:
		var b := _bits[i]
		_p(aim * 30.0 + Vector2((b.y - 0.5) * 20.0, -10.0 - 40.0 * t * b.z + 30.0 * t * t), _c(i % 3, fade), 2)


func _snowflake(at: Vector2, size: float, fade: float) -> void:
	for k in 3:
		var d := Vector2.from_angle(k * PI / 3.0 + _time * 2.0) * size
		PX.line(self, at - d, at + d, _c(0, fade), 1.0)
	_p(at - Vector2.ONE, _c(1, fade), 2)
