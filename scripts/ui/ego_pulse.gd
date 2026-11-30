class_name EgoPulse
extends Control
## Pride pressing in on you: from Vain on, the edges of the screen throb
## with a heartbeat of its colour, a band of whole-pixel steps that
## brightens on each beat and fades between, stronger at Insufferable. It
## never covers the middle of the screen, and it can be turned off with
## the screen-shake setting (Reduce flashes).

var _player: Player
var _time := 0.0

const STEPS := 6
const STEP := 6.0


func setup(player: Player) -> void:
	_player = player
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _process(delta: float) -> void:
	_time += delta
	visible = _player != null and _player.ego != null and _player.ego.value >= float(Ego.TIERS[2][0]) and not _player.is_dead() and not GameSettings.reduce_flashes
	if visible:
		queue_redraw()


func _draw() -> void:
	var strong := 1.0 if _player.ego.value >= float(Ego.TIERS[3][0]) else 0.55
	var hot := clampf((_player.ego.value - Ego.FREE) / (Ego.MAX - Ego.FREE), 0.0, 1.0)
	var colour := Color(0.62, 0.42, 1.0).lerp(Color(0.85, 0.12, 0.18), hot)
	# Two quick beats, then rest: lub-dub.
	var phase := fmod(_time * 1.2, 1.0)
	var beat := maxf(exp(-pow((phase - 0.08) * 22.0, 2.0)), 0.7 * exp(-pow((phase - 0.28) * 22.0, 2.0)))
	var alpha := (0.06 + 0.22 * beat) * strong
	for k in STEPS:
		var inset := k * STEP
		var a := alpha * (1.0 - float(k) / STEPS)
		var c := Color(colour, a)
		draw_rect(Rect2(inset, inset, size.x - inset * 2.0, STEP), c)
		draw_rect(Rect2(inset, size.y - inset - STEP, size.x - inset * 2.0, STEP), c)
		draw_rect(Rect2(inset, inset + STEP, STEP, size.y - inset * 2.0 - STEP * 2.0), c)
		draw_rect(Rect2(size.x - inset - STEP, inset + STEP, STEP, size.y - inset * 2.0 - STEP * 2.0), c)
