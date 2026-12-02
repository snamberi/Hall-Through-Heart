class_name ClanBannerStand
extends Node2D
## A clan's banner raised on a pole in the world: the design is kept with
## the placed record, so it stays as it was raised until someone raises
## their own clan's banner on it again.

var record: Dictionary = {}
var _frames: Array = []
var _sprite: Sprite2D
var _time := randf() * 3.0


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_sprite = Sprite2D.new()
	_sprite.centered = false
	_sprite.position = Vector2(-ClanBanner.W / 2.0, -78.0).round()
	add_child(_sprite)
	show_design()


func show_design() -> void:
	_frames = ClanBanner.frames(record.get("banner", {}))
	_sprite.texture = _frames[0]
	queue_redraw()


func _process(delta: float) -> void:
	_time += delta
	if not _frames.is_empty():
		_sprite.texture = _frames[int(_time * BannerView.FPS) % _frames.size()]


func _draw() -> void:
	# The pole from the ground up behind the rod, with an iron foot.
	var wood := [Color("2a1a0e"), Color("6a4628"), Color("9a6e44")]
	draw_rect(Rect2(-2, -78, 1, 78), wood[0])
	draw_rect(Rect2(-1, -78, 1, 78), wood[2])
	draw_rect(Rect2(0, -78, 1, 78), wood[1])
	draw_rect(Rect2(1, -78, 1, 78), wood[0])
	draw_rect(Rect2(-5, -3, 10, 3), Color("2e2a2a"))
	draw_rect(Rect2(-4, -4, 8, 1), Color("5a5658"))
	draw_set_transform(Vector2(0, 1), 0.0, Vector2(1.0, 0.35))
	draw_circle(Vector2.ZERO, 9.0, Color(0, 0, 0, 0.25))
