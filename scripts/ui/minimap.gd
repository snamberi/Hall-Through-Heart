extends Control
## A small live map in the corner of the screen. Turn it on or off from the
## Map screen or the pause menu.

## Tiles shown in each direction from the player.
const RADIUS := 34
## Screen pixels per tile.
const SCALE := 2.0
const REFRESH_SECONDS := 0.3
## Extra tiles drawn round the edge, so the map can slide smoothly under
## the player between redraws instead of jumping a tile at a time.
const MARGIN := 3
## How far (in minimap pixels from the middle) small things show in the
## darkest night.
const NIGHT_REACH := 16.0

var _player: Player
var _world: World
var _texture: ImageTexture
var _drawn_cell := Vector2i.MAX
var _refresh_left := 0.0
var _day_night: DayNight
var _exploration: Exploration
## Places near enough to show: [world position, kind].
var _places: Array = []


func setup(player: Player, world: World) -> void:
	_player = player
	_world = world
	_day_night = world.get_parent().get_node_or_null("DayNight")
	_exploration = world.get_parent().get_node_or_null("Exploration")
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	custom_minimum_size = Vector2.ONE * ((RADIUS * 2 + 1) * SCALE + 8.0)
	GameSettings.changed.connect(_on_settings_changed)
	visible = GameSettings.show_minimap


func _process(delta: float) -> void:
	if _player == null:
		return
	# There is no map of caves and interiors.
	visible = GameSettings.show_minimap and not _player.indoors and not BuildPalette.on
	if not visible:
		return
	_refresh_left -= delta
	var cell := _world.world_to_cell(_player.global_position)
	var drift := (cell - _drawn_cell).abs() if _drawn_cell != Vector2i.MAX else Vector2i(999, 999)
	# Redrawn when the margin is about to run out, or now and then to
	# catch the land being uncovered.
	if (cell != _drawn_cell and _refresh_left <= 0.0) or maxi(drift.x, drift.y) >= MARGIN:
		_refresh_left = REFRESH_SECONDS
		_drawn_cell = cell
		_render(cell)
		_find_places(cell)
	# Redrawn when the player has moved a screen pixel on it, and otherwise
	# ten times a second for the creatures (it used to be every frame).
	_redraw_left -= delta
	_still_left -= delta
	var moved: bool = _player.global_position.distance_to(_drawn_from) * SCALE / TerrainTiles.TILE_SIZE >= 1.0
	if moved or _redraw_left <= 0.0:
		_redraw_left = 0.1
		# Standing still, it rests: redrawn only when a creature's mark or
		# the way you face has moved a pixel on it, and once a second for
		# the rest (the time of day, the weather...).
		var marks := _marks_now()
		if moved or marks != _drawn_marks or _still_left <= 0.0:
			_still_left = 1.0
			_drawn_marks = marks
			_drawn_from = _player.global_position
			queue_redraw()


var _redraw_left := 0.0
var _still_left := 0.0
var _drawn_from := Vector2.INF
var _drawn_marks := 0


## Where the creatures' marks and the player's arrow fall on the map, in
## whole map pixels, as one number.
func _marks_now() -> int:
	var origin := _player.global_position
	var marks := hash(Vector2i((_player.facing * 8.0).round()))
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy == null or enemy.health.is_dead():
			continue
		marks = hash([marks, Vector2i(((enemy.global_position - origin) / TerrainTiles.TILE_SIZE * SCALE).round())])
	return marks


func _render(center: Vector2i) -> void:
	var generator := _world.generator
	var reach := RADIUS + MARGIN
	var side := reach * 2 + 1
	var image := Image.create(side, side, false, Image.FORMAT_RGB8)
	for y in side:
		for x in side:
			var tile := center + Vector2i(x - reach, y - reach)
			if _exploration and not _exploration.is_tile_seen(tile):
				image.set_pixel(x, y, Color(0.07, 0.075, 0.09))
				continue
			image.set_pixel(x, y, TerrainTiles.COLORS[generator.tile_type_at(tile)].lightened(0.16))
	if _texture == null:
		_texture = ImageTexture.create_from_image(image)
	else:
		_texture.update(image)


## How tall the bands above and below the map are.
const BAND := 26.0
var _plate := UITheme.hud_plate()


func _draw() -> void:
	var inner := Rect2(Vector2(4, 4), size - Vector2(8, 8))
	# The map sits in a gold-rimmed plate with a band above for the land's
	# name and a band below for the season, day and time, gold studs at its
	# corners.
	var plate := Rect2(Vector2(-12, -BAND - 8.0), size + Vector2(24, BAND * 2.0 + 16.0))
	draw_style_box(_plate, plate)
	# The map's own rim: a gold line in a dark one.
	draw_rect(Rect2(Vector2(1, 1), size - Vector2(2, 2)), Color("2a1606"), false, 2.0)
	draw_rect(Rect2(Vector2(2, 2), size - Vector2(4, 4)), Color("e0a640"), false, 1.0)
	if _texture and _drawn_cell != Vector2i.MAX:
		# The window of the drawn land centred on the player, moved by whole
		# screen pixels as they walk, so the land glides with the markers.
		var at := _player.global_position / TerrainTiles.TILE_SIZE - Vector2(_drawn_cell - Vector2i(RADIUS + MARGIN, RADIUS + MARGIN))
		var corner := ((at - Vector2(RADIUS + 0.5, RADIUS + 0.5)) * SCALE).round() / SCALE
		draw_texture_rect_region(_texture, inner, Rect2(corner, Vector2(RADIUS * 2 + 1, RADIUS * 2 + 1)))
	var middle := size / 2.0
	var origin := _player.global_position
	# At night you see less: creatures show only close
	# by, so the minimap stays readable in the dark.
	var sight := INF
	if _day_night and _day_night.is_night() and not _player.indoors:
		sight = lerpf(size.x * 0.5, NIGHT_REACH, clampf(_day_night.darkness() * 1.4, 0.0, 1.0)) * TerrainTiles.TILE_SIZE / SCALE
	# Places close by, as on the big map.
	for place: Array in _places:
		_icon(inner, middle, (place[0] as Vector2) - origin, place[1], 13.0)
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy == null or enemy.health.is_dead():
			continue
		if enemy.rank < Enemy.Rank.MINIBOSS and enemy.global_position.distance_to(origin) > sight:
			continue
		if enemy.is_wild():
			_icon(inner, middle, enemy.global_position - origin, "animal", 10.0)
		elif enemy.rank >= Enemy.Rank.MINIBOSS:
			_icon(inner, middle, enemy.global_position - origin, "lair", 12.0)
		else:
			_icon(inner, middle, enemy.global_position - origin, "monster", 8.0)
	_icon(inner, middle, -origin, "temple", 12.0)
	_draw_grave(inner, middle, origin)
	MapIcons.draw_player(self, middle, _player.facing, 14.0)
	var font := UITheme.body_bold()
	var font_px := UITheme.px(14)
	# The land underfoot, in the band above.
	var land := AreaBanner.current_land if not _player.indoors else "Indoors"
	if land != "":
		draw_string_outline(font, Vector2(-4, -BAND / 2.0 + 4.0), land, HORIZONTAL_ALIGNMENT_CENTER, size.x + 8.0, font_px, 3, Color(0.08, 0.03, 0.02, 0.9))
		draw_string(font, Vector2(-4, -BAND / 2.0 + 4.0), land, HORIZONTAL_ALIGNMENT_CENTER, size.x + 8.0, font_px, UITheme.HEADING)
	# The season, day and time of day, in the band below.
	if _day_night:
		var text := "%s  ·  Day %d  ·  %s" % [Seasons.name_of(_day_night.day, _day_night.time), _day_night.day, _day_night.phase()]
		draw_string_outline(font, Vector2(-4, size.y + BAND / 2.0 + 6.0), text, HORIZONTAL_ALIGNMENT_CENTER, size.x + 8.0, font_px, 3, Color(0.08, 0.03, 0.02, 0.9))
		draw_string(font, Vector2(-4, size.y + BAND / 2.0 + 6.0), text, HORIZONTAL_ALIGNMENT_CENTER, size.x + 8.0, font_px, UITheme.TEXT)
		# Weather and blood moons, in a line of their own under the plate.
		var sky := Atmosphere.weather
		if DayNight.blood_moon:
			sky = "Blood Moon" if sky == "" else sky + "  ·  Blood Moon"
		if sky != "":
			var color := Color(1.0, 0.45, 0.4) if DayNight.blood_moon else Color(0.75, 0.88, 1.0)
			draw_string_outline(font, Vector2(-40, size.y + BAND + 28.0), sky, HORIZONTAL_ALIGNMENT_RIGHT, size.x + 48.0, 13, 4, Color.BLACK)
			draw_string(font, Vector2(-40, size.y + BAND + 28.0), sky, HORIZONTAL_ALIGNMENT_RIGHT, size.x + 48.0, 13, color)


## Draws a map icon for something `offset` world pixels from the player.
func _icon(inner: Rect2, middle: Vector2, offset: Vector2, kind: String, icon_size: float) -> void:
	var point := middle + offset / TerrainTiles.TILE_SIZE * SCALE
	if inner.grow(-icon_size * 0.4).has_point(point):
		MapIcons.draw(self, point, kind, icon_size)


## Your grave while it stands: a small skull with the minutes left to walk
## back to it. Beyond the map's edge it sits on the rim, toward the grave.
func _draw_grave(inner: Rect2, middle: Vector2, origin: Vector2) -> void:
	var grave := DeathGrave.current()
	if grave.is_empty():
		return
	var point := middle + ((grave[0] as Vector2) - origin) / TerrainTiles.TILE_SIZE * SCALE
	var room := inner.grow(-9.0)
	if not room.has_point(point):
		var way := point - middle
		var reach := minf(absf(room.size.x / 2.0 / way.x) if way.x != 0.0 else INF, absf(room.size.y / 2.0 / way.y) if way.y != 0.0 else INF)
		point = middle + way * reach
	point = point.round()
	MapMenu._draw_skull(self, point, 0.75)
	var font := UITheme.body_bold()
	var words := DeathGrave.countdown(grave[1])
	var width := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 11).x
	var at := Vector2(clampf(point.x - width / 2.0, inner.position.x + 1.0, inner.end.x - width - 1.0), point.y + (17.0 if point.y < middle.y else -9.0))
	draw_string_outline(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, 3, Color(0.04, 0.03, 0.03, 0.95))
	draw_string(font, at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, 11, Color("ece4d2") if float(grave[1]) > 60.0 else UITheme.ON_WORLD_BAD)


## Villages and structures within the minimap's reach that the player has
## seen: [world position, kind].
func _find_places(center: Vector2i) -> void:
	_places.clear()
	var structures: Structures = _world.get_parent().get_node_or_null("Structures")
	var chunk := _world.cell_to_chunk(center)
	var reach := ceili(float(RADIUS) / World.CHUNK_SIZE) + 1
	if structures:
		for cy in range(chunk.y - reach, chunk.y + reach + 1):
			for cx in range(chunk.x - reach, chunk.x + reach + 1):
				var site := structures.site_for(Vector2i(cx, cy))
				if not site.is_empty() and not structures.is_hidden(site) and (_exploration == null or _exploration.is_tile_seen(site["cell"])):
					_places.append([_world.cell_to_world(site["cell"]), site["kind"]])
	var region := Vector2i((Vector2(center) / WorldGenerator.VILLAGE_REGION).floor())
	for ry in range(region.y - 1, region.y + 2):
		for rx in range(region.x - 1, region.x + 2):
			var village: Variant = _world.generator.village_center(Vector2i(rx, ry))
			if village != null and (_exploration == null or _exploration.is_tile_seen(village)):
				_places.append([_world.cell_to_world(village), "village"])


func _on_settings_changed() -> void:
	visible = GameSettings.show_minimap
