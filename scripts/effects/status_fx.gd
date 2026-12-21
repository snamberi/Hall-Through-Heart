class_name StatusFX
extends Node2D
const PX := preload("res://scripts/effects/pixel_draw.gd")
## Little particles around a creature for each status it suffers, each
## one a short life drawn frame by frame (tools/generate_fx.py,
## assets/effects/status.png): a flame that grows, splits and smokes for
## burn, a bubble that swells and bursts for poison, a drop that beads,
## falls and splashes for bleed, a snow crystal that opens and melts for
## chill. Chill crusts the ground round the feet with frost and poison
## pools under them (status_ground.png); a row of drawn badges (flame,
## drop, blood, snowflake) floats over the head.

const SHEET: Texture2D = preload("res://assets/effects/status.png")
const GROUND: Texture2D = preload("res://assets/effects/status_ground.png")
const ROWS := {"burn": 0, "poison": 1, "bleed": 2, "chill": 3}
const LIFE_FRAMES := 8
const BADGE := 8

## Returns the ids of the statuses on the owner right now.
var source: Callable
## How tall the owner is, for where the badges go.
var height := 44.0
var width := 14.0

var _particles: Array[Dictionary] = []
var _spawn := 0.0
var _ids: Array = []
var _time := 0.0


## With `can_sleep`, it stops looking once nothing shows and its owner has
## no status, until wake() (called when a status starts): monsters, of
## which there are many and most with no status at all.
var can_sleep := false


static func attach(target: Node2D, statuses: Callable, p_height: float, p_width: float, p_can_sleep := false) -> StatusFX:
	var fx := StatusFX.new()
	fx.can_sleep = p_can_sleep
	fx.source = statuses
	fx.height = p_height
	fx.width = p_width
	fx.z_index = 2
	target.add_child(fx)
	return fx


func _process(delta: float) -> void:
	_time += delta
	_ids = source.call() if source.is_valid() else []
	_spawn -= delta
	if _spawn <= 0.0 and not _ids.is_empty():
		_spawn = 0.16
		for id: String in _ids:
			if ROWS.has(id) and randf() < 0.75 and _particles.size() < 24:
				_particles.append(_new_particle(id))
	for particle in _particles:
		particle["life"] -= delta
		particle["pos"] += particle["vel"] * delta
	_particles = _particles.filter(func(p: Dictionary) -> bool: return p["life"] > 0.0)
	visible = not _particles.is_empty() or not _ids.is_empty()
	if can_sleep and not visible:
		set_process(false)
		return
	# Nothing to draw while hidden (most of the time: no status on it).
	if visible and PX.on_screen(self, 96.0):
		queue_redraw()


func _new_particle(id: String) -> Dictionary:
	var x := randf_range(-width, width)
	match id:
		"burn":
			return {"id": id, "pos": Vector2(x, randf_range(-height * 0.6, -2)), "vel": Vector2(randf_range(-3, 3), randf_range(-22, -12)), "life": 0.7, "max": 0.7}
		"poison":
			return {"id": id, "pos": Vector2(x, randf_range(-height * 0.7, -4)), "vel": Vector2(randf_range(-3, 3), randf_range(-12, -6)), "life": 0.9, "max": 0.9}
		"bleed":
			return {"id": id, "pos": Vector2(x * 0.7, randf_range(-height * 0.7, -height * 0.3)), "vel": Vector2.ZERO, "life": 0.7, "max": 0.7}
	return {"id": id, "pos": Vector2(x * 1.2, randf_range(-height, -height * 0.2)), "vel": Vector2(randf_range(-4, 4), randf_range(6, 12)), "life": 1.1, "max": 1.1}


func _draw() -> void:
	# Frost crusting the ground, or a pool of poison, under the feet: as
	# wide as the creature, in whole-pixel steps of scale.
	var wide := maxf(1.0, roundf((width * 2.0 + 12.0) / 40.0))
	var ground_frame := int(_time * 8.0) % LIFE_FRAMES
	for pair: Array in [["poison", 1], ["chill", 0]]:
		if pair[0] in _ids:
			var size := Vector2(48, 20) * wide
			draw_texture_rect_region(GROUND, Rect2((-size * 0.5 + Vector2(0, 2)).round(), size), Rect2(ground_frame * 48, int(pair[1]) * 20, 48, 20))
	for particle in _particles:
		var share: float = 1.0 - particle["life"] / particle["max"]
		var frame := mini(int(share * LIFE_FRAMES), LIFE_FRAMES - 1)
		var at := (particle["pos"] as Vector2 - Vector2(8, 14)).round()
		draw_texture_rect_region(SHEET, Rect2(at, Vector2(16, 16)), Rect2(frame * 16, int(ROWS[particle["id"]]) * 16, 16, 16))
	# Badges: one drawn sign per status above the head.
	var shown: Array = _ids.filter(func(id: String) -> bool: return ROWS.has(id))
	var start := -(shown.size() - 1) * 7.0
	for index in shown.size():
		var at := Vector2(start + index * 14.0 - 8.0, -height - 15.0).round()
		draw_texture_rect_region(SHEET, Rect2(at, Vector2(16, 16)), Rect2(BADGE * 16, int(ROWS[shown[index]]) * 16, 16, 16))


## A status has started on its owner: look again.
func wake() -> void:
	set_process(true)
