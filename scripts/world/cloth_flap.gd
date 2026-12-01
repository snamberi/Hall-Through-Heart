class_name ClothFlap
extends Node
## Steps a banner's sprite through its cloth frames (assets/sprites/banners.png,
## drawn frame by frame by tools/generate_banners.py), each banner starting
## at its own moment so a row of them does not flap together.

const FRAMES := 8
const FPS := 7.0

var sprite: Sprite2D
var row := 0
var _t := 0.0


func _ready() -> void:
	_t = randf() * FRAMES


func _process(delta: float) -> void:
	if sprite == null or not sprite.is_visible_in_tree():
		return
	_t = fmod(_t + delta * FPS, float(FRAMES))
	sprite.frame = row * FRAMES + int(_t)
