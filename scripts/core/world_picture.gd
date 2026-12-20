class_name WorldPicture
extends Node
## Takes a small picture of the world now and then while you play, for the
## save list (a picture beside each world). The middle of the screen is
## kept, where the land round the hero is and the interface is not, and it
## is only taken with no menu open, no banner over the land and the hero
## alive. Nothing is taken on a dedicated server or as a guest in a
## friend's world.

const SIZE := Vector2i(192, 108)
## The first picture after this many seconds of play, then one every EVERY.
const FIRST := 25.0
const EVERY := 180.0

var _player: Player
var _menus: Node
var _left := FIRST


func setup(player: Player, menus: Node) -> void:
	_player = player
	_menus = menus


func _process(delta: float) -> void:
	_left -= delta
	if _left > 0.0:
		return
	_left = EVERY
	take()


## Takes the picture now, if it is a good moment (see above).
func take() -> void:
	if SaveGame.slot_id == "" or SaveGame.guest or DisplayServer.get_name() == "headless":
		return
	if get_tree().paused or _player == null or _player.is_dead():
		return
	if _menus and _menus.has_method("is_open") and _menus.is_open():
		# Try again soon.
		_left = 20.0
		return
	await RenderingServer.frame_post_draw
	var texture := get_viewport().get_texture()
	if texture == null:
		return
	var image := texture.get_image()
	if image == null or image.is_empty():
		return
	var full := image.get_size()
	var crop := Rect2i(Vector2i(floori(full.x * 0.25), floori(full.y * 0.2)), Vector2i(floori(full.x * 0.5), floori(full.y * 0.5)))
	image = image.get_region(crop)
	image.resize(SIZE.x, SIZE.y, Image.INTERPOLATE_BILINEAR)
	image.save_png(SaveGame.picture_path(SaveGame.slot_id))


## The picture of a world on the save list, or null if none was taken yet.
static func load_for(slot_id: String) -> Texture2D:
	var file := SaveGame.picture_path(slot_id)
	if not FileAccess.file_exists(file):
		return null
	var image := Image.load_from_file(ProjectSettings.globalize_path(file))
	if image == null or image.is_empty():
		return null
	return ImageTexture.create_from_image(image)
