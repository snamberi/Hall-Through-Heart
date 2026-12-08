class_name FxSheet
extends Sprite2D
## One effect from the sheets drawn by tools/generate_fx.py: a row of
## frames, each drawn by hand, played over and over. The sheets:
##     hands.png     8 x 8   (fire, frost, lightning, light, dark, water, stone, wind)
##     aura.png      8 x 2   (dark, dread)
##     portal.png    8 x 1
##     gate.png      8 x 8   (E, D, C, B, A, S, red, chapel)
##     ego_aura.png  8 x 4   (Proud, Bold, Arrogant, Vainglorious and up)
##     ego_aura_front.png  8 x 4   (what of it passes before the body)
## status.png and status_ground.png are drawn by StatusFX itself.

const FRAMES := 8
const HANDS: Texture2D = preload("res://assets/effects/hands.png")
const AURA: Texture2D = preload("res://assets/effects/aura.png")
const PORTAL: Texture2D = preload("res://assets/effects/portal.png")
const GATE: Texture2D = preload("res://assets/effects/gate.png")
const EGO_AURA: Texture2D = preload("res://assets/effects/ego_aura.png")
const EGO_AURA_FRONT: Texture2D = preload("res://assets/effects/ego_aura_front.png")
## The rows of hands.png by kind.
const HAND_ROWS := {"fire": 0, "frost": 1, "water_frost": 1, "lightning": 2, "light": 3, "dark": 4, "water": 5, "stone": 6, "wind": 7}

var fps := 10.0
var row := 0
var _time := 0.0


static func make(sheet: Texture2D, rows: int, at_row: int, speed: float = 10.0) -> FxSheet:
	var fx := FxSheet.new()
	fx.texture = sheet
	fx.hframes = FRAMES
	fx.vframes = rows
	fx.row = at_row
	fx.fps = speed
	fx._time = randf() * FRAMES / speed
	fx._apply()
	return fx


func set_row(at_row: int) -> void:
	if at_row != row:
		row = clampi(at_row, 0, vframes - 1)
		_apply()


func _process(delta: float) -> void:
	_time += delta
	_apply()


func _apply() -> void:
	frame = row * FRAMES + int(_time * fps) % FRAMES
