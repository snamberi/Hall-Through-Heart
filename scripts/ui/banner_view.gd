class_name BannerView
extends TextureRect
## A clan banner on screen, waving: its frames (ClanBanner) at a whole-
## number zoom so the pixels stay square.

const FPS := 5.0

var spec: Dictionary = {}:
	set(value):
		spec = value
		_frames = ClanBanner.frames(value)
		texture = _frames[0]
var zoom := 2:
	set(value):
		zoom = value
		custom_minimum_size = Vector2(ClanBanner.W, ClanBanner.H) * zoom
var _frames: Array = []
var _time := randf() * 4.0


func _init(p_spec: Dictionary = {}, p_zoom: int = 2) -> void:
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mouse_filter = Control.MOUSE_FILTER_PASS
	process_mode = Node.PROCESS_MODE_ALWAYS
	zoom = p_zoom
	spec = p_spec


func _process(delta: float) -> void:
	if _frames.is_empty() or not is_visible_in_tree():
		return
	_time += delta
	texture = _frames[int(_time * FPS) % _frames.size()]
