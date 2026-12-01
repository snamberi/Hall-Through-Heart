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
const DOT := {"ore": Color("c8c8d0"), "tree": Color("4fae5a"), "herb": Color("a8e070"), "fish": Color("6fc0ff")}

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
	var moved := _player.global_position.distance_to(_drawn_from) * SCALE / TerrainTiles.TILE_SIZE >= 1.0
	if moved or _redraw_left <= 0.0:
		_redraw_left = 0.1
		_drawn_from = _player.global_position
		_gather_dots()
		queue_redraw()


## Resources and loot within the minimap's reach, gathered from the
## thousands in the world twice a second rather than every draw.
var _dots_left := 0.0
var _resources: Array = []
var _redraw_left := 0.0
var _drawn_from := Vector2.INF


func _gather_dots() -> void:
	_dots_left -= 0.1
	if _dots_left > 0.0:
		return
	_dots_left = 0.5
	_resources.clear()
	var reach := (size.x * 0.75 / SCALE + 4.0) * TerrainTiles.TILE_SIZE
	var origin := _player.global_position
	for node in get_tree().get_nodes_in_group("resource_nodes"):
		if (node as Node2D).global_position.distance_squared_to(origin) < reach * reach:
			_resources.append(node)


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


func _draw() -> void:
	var inner := Rect2(Vector2(4, 4), size - Vector2(8, 8))
	# The map sits in a HUD plate of the style's material and metal.
	draw_style_box(UITheme.hud_plate(), Rect2(Vector2(-2, -2), size + Vector2(4, 4)))
	draw_rect(Rect2(Vector2(3, 3), size - Vector2(6, 6)), UITheme.METAL, false, 1.0)
	if _texture and _drawn_cell != Vector2i.MAX:
		# The window of the drawn land centred on the player, moved by whole
		# screen pixels as they walk, so the land glides with the markers.
		var at := _player.global_position / TerrainTiles.TILE_SIZE - Vector2(_drawn_cell - Vector2i(RADIUS + MARGIN, RADIUS + MARGIN))
		var corner := ((at - Vector2(RADIUS + 0.5, RADIUS + 0.5)) * SCALE).round() / SCALE
		draw_texture_rect_region(_texture, inner, Rect2(corner, Vector2(RADIUS * 2 + 1, RADIUS * 2 + 1)))
	var middle := size / 2.0
	var origin := _player.global_position
	# At night you see less: resources, loot and creatures show only close
	# by, so the minimap stays readable in the dark.
	var sight := INF
	if _day_night and _day_night.is_night() and not _player.indoors:
		sight = lerpf(size.x * 0.5, NIGHT_REACH, clampf(_day_night.darkness() * 1.4, 0.0, 1.0)) * TerrainTiles.TILE_SIZE / SCALE
	for node: Variant in _resources:
		if is_instance_valid(node) and node.is_inside_tree() and node.global_position.distance_to(origin) < sight:
			_dot(inner, middle, node.global_position - origin, DOT[node.kind()], 1.5)
	for pickup in get_tree().get_nodes_in_group("pickups"):
		if pickup.global_position.distance_to(origin) < sight:
			_dot(inner, middle, pickup.global_position - origin, UITheme.ON_WORLD_GOLD, 1.5)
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
	for node in get_tree().get_nodes_in_group("npcs"):
		_icon(inner, middle, (node as Node2D).global_position - origin, "npc", 10.0)
	if _player.pets and _player.pets.active >= 0:
		_icon(inner, middle, _player.pets.global_position - origin, "pet", 9.0)
	_icon(inner, middle, -origin, "temple", 12.0)
	# The waypoint set on the big map: a gold diamond, kept at the edge
	# (pointing the way) when it lies beyond the minimap.
	if MapMenu.waypoint != null:
		var point := middle + (MapMenu.waypoint as Vector2 - origin) / TerrainTiles.TILE_SIZE * SCALE
		var edge := inner.grow(-6.0)
		if not edge.has_point(point):
			var way := (point - middle)
			var reach := minf(absf(edge.size.x / 2.0 / way.x) if way.x != 0.0 else INF, absf(edge.size.y / 2.0 / way.y) if way.y != 0.0 else INF)
			point = middle + way * reach
		draw_colored_polygon(PackedVector2Array([point + Vector2(0, -6), point + Vector2(5, 0), point + Vector2(0, 6), point + Vector2(-5, 0)]), Color(0, 0, 0, 0.8))
		draw_colored_polygon(PackedVector2Array([point + Vector2(0, -4), point + Vector2(3.5, 0), point + Vector2(0, 4), point + Vector2(-3.5, 0)]), UITheme.ON_WORLD_GOLD)
	# Your pins, and where you last fell.
	for pin: Dictionary in MapMenu.pins:
		var spot := Vector2(float(pin["tile"][0]), float(pin["tile"][1])) * TerrainTiles.TILE_SIZE + Vector2.ONE * TerrainTiles.TILE_SIZE / 2.0
		var point := middle + (spot - origin) / TerrainTiles.TILE_SIZE * SCALE
		if inner.has_point(point):
			MapMenu._draw_pin_shape(self, point + Vector2(0, 4), int(pin["style"]), 0.6)
	if MapMenu.last_death != null:
		var point := middle + (MapMenu.last_death as Vector2 - origin) / TerrainTiles.TILE_SIZE * SCALE
		if inner.has_point(point):
			MapMenu._draw_skull(self, point, 0.6)
	MapIcons.draw_player(self, middle, _player.facing, 14.0)
	# The day count and time of day, just under the map.
	if _day_night:
		var font := UITheme.get_theme().default_font
		var text := "%s  -  Day %d  -  %s" % [Seasons.name_of(_day_night.day, _day_night.time), _day_night.day, _day_night.phase()]
		draw_string_outline(font, Vector2(0, size.y + 16.0), text, HORIZONTAL_ALIGNMENT_CENTER, size.x, 14, 4, Color.BLACK)
		draw_string(font, Vector2(0, size.y + 16.0), text, HORIZONTAL_ALIGNMENT_CENTER, size.x, 14, UITheme.ON_WORLD_HEADING)
		# Weather and blood moons, in a line of their own over the map.
		var sky := Atmosphere.weather
		if DayNight.blood_moon:
			sky = "Blood Moon" if sky == "" else sky + "  -  Blood Moon"
		if sky != "":
			var color := Color(1.0, 0.45, 0.4) if DayNight.blood_moon else Color(0.75, 0.88, 1.0)
			draw_string_outline(font, Vector2(-40, -5.0), sky, HORIZONTAL_ALIGNMENT_RIGHT, size.x + 40.0, 13, 4, Color.BLACK)
			draw_string(font, Vector2(-40, -5.0), sky, HORIZONTAL_ALIGNMENT_RIGHT, size.x + 40.0, 13, color)


## Draws a map icon for something `offset` world pixels from the player.
func _icon(inner: Rect2, middle: Vector2, offset: Vector2, kind: String, icon_size: float) -> void:
	var point := middle + offset / TerrainTiles.TILE_SIZE * SCALE
	if inner.grow(-icon_size * 0.4).has_point(point):
		MapIcons.draw(self, point, kind, icon_size)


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
				if not site.is_empty() and (_exploration == null or _exploration.is_tile_seen(site["cell"])):
					_places.append([_world.cell_to_world(site["cell"]), site["kind"]])
	var region := Vector2i((Vector2(center) / WorldGenerator.VILLAGE_REGION).floor())
	for ry in range(region.y - 1, region.y + 2):
		for rx in range(region.x - 1, region.x + 2):
			var village: Variant = _world.generator.village_center(Vector2i(rx, ry))
			if village != null and (_exploration == null or _exploration.is_tile_seen(village)):
				_places.append([_world.cell_to_world(village), "village"])


## Draws a dot for something `offset` world pixels from the player.
func _dot(inner: Rect2, middle: Vector2, offset: Vector2, color: Color, radius: float) -> void:
	var point := middle + offset / TerrainTiles.TILE_SIZE * SCALE
	if inner.grow(-radius).has_point(point):
		draw_circle(point, radius, color)


func _on_settings_changed() -> void:
	visible = GameSettings.show_minimap
