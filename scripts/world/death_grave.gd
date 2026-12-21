class_name DeathGrave
extends Node2D
## Where the player fell, a small grave: a mound of earth and a leaning
## stone with a cross, drawn whole-pixel. Walk back to it within ten
## minutes and a quarter of the experience lost there comes back to you;
## after that the stone crumbles and it is gone. One grave at a time (a
## new death moves it). It stays put across saving and loading.

const LIFE := 600.0
const REFUND := 0.25
const REACH := 40.0

var _player: Player
## [position, xp lost, seconds left] or [] for none.
var _grave: Array = []
var _bob := 0.0
## The grave of the world being played, for the minimap, compass and the
## arrow at the screen's edge.
static var active: DeathGrave


## Where the grave stands (world pixels) and the seconds it has left, or
## [] when there is none.
static func current() -> Array:
	if active == null or not is_instance_valid(active) or active._grave.is_empty():
		return []
	return [active._grave[0], maxf(float(active._grave[2]), 0.0)]


## Seconds left as "m:ss".
static func countdown(seconds: float) -> String:
	var whole := ceili(seconds)
	@warning_ignore("integer_division")
	return "%d:%02d" % [whole / 60, whole % 60]


func setup(player: Player) -> void:
	_player = player
	active = self
	z_index = -6
	SaveGame.register("grave", self)
	player.died.connect(_on_died)


func _on_died(xp_lost: int) -> void:
	if Difficulty.hardcore or _player.indoors:
		_grave = []
		queue_redraw()
		return
	_grave = [_player.global_position.round(), xp_lost, LIFE]
	queue_redraw()


func _process(delta: float) -> void:
	if _grave.is_empty() or _player == null:
		return
	_bob += delta
	_grave[2] = float(_grave[2]) - delta
	if float(_grave[2]) <= 0.0:
		_grave = []
		queue_redraw()
		return
	if not _player.is_dead() and not _player.indoors and _player.global_position.distance_to(_grave[0]) < REACH:
		var back := roundi(int(_grave[1]) * REFUND)
		if back > 0:
			_player.leveling.add_xp(back, "grave")
			Events.announcement.emit("YOUR GRAVE", "You stand where you fell and remember it: %d experience comes back to you." % back)
		else:
			Events.announcement.emit("YOUR GRAVE", "You stand where you fell. Nothing was lost here.")
		_grave = []
		SaveGame.request_save()
	queue_redraw()


func _draw() -> void:
	if _grave.is_empty():
		return
	var at: Vector2 = _grave[0]
	var fade := clampf(float(_grave[2]) / 30.0, 0.35, 1.0)
	# The mound, lighter on top.
	for row in 4:
		var half := 9 - row * 2
		draw_rect(Rect2(at + Vector2(-half, 2 - row), Vector2(half * 2, 1)), Color(0.36, 0.26, 0.17, fade) if row < 2 else Color(0.48, 0.36, 0.24, fade))
	# The stone: grey, lit on the left, a darker cross cut in it.
	var stone := at + Vector2(-4, -12)
	draw_rect(Rect2(stone + Vector2(-1, -1), Vector2(10, 14)), Color(0.08, 0.07, 0.09, fade))
	draw_rect(Rect2(stone, Vector2(8, 12)), Color(0.56, 0.56, 0.6, fade))
	draw_rect(Rect2(stone, Vector2(2, 12)), Color(0.7, 0.7, 0.74, fade))
	draw_rect(Rect2(stone + Vector2(6, 0), Vector2(2, 12)), Color(0.42, 0.42, 0.47, fade))
	draw_rect(Rect2(stone + Vector2(3, 2), Vector2(2, 7)), Color(0.3, 0.3, 0.34, fade))
	draw_rect(Rect2(stone + Vector2(1, 4), Vector2(6, 2)), Color(0.3, 0.3, 0.34, fade))
	# A faint soul-light over it while the experience can still be taken
	# back, slowly rising and sinking.
	var rise := roundf(sin(_bob * 2.0) * 2.0)
	var glow := at + Vector2(-1, -22 + rise)
	draw_rect(Rect2(glow, Vector2(2, 2)), Color(0.75, 0.9, 1.0, 0.8 * fade))
	draw_rect(Rect2(glow + Vector2(-1, 1), Vector2(4, 1)), Color(0.75, 0.9, 1.0, 0.35 * fade))


func save_data() -> Dictionary:
	if _grave.is_empty():
		return {}
	var at: Vector2 = _grave[0]
	return {"x": at.x, "y": at.y, "xp": int(_grave[1]), "left": float(_grave[2])}


func load_data(data: Dictionary) -> void:
	if data.has("x"):
		_grave = [Vector2(float(data["x"]), float(data["y"])), int(data.get("xp", 0)), float(data.get("left", LIFE))]
	queue_redraw()
