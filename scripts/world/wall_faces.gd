class_name WallFaces
extends Node2D
## The front faces of a room's walls: wherever a wall has open floor below
## it, its lower part is drawn as a face (rough rock in caves, cut stone in
## crypts, logs in houses), with a lit rim along the top and a soft shadow
## cast onto the floor. Side edges get a thin highlight or shade.

const T := TerrainTiles.Type
const FACE := 0.62
const STYLES := {
	"rock": {"face": Color(0.33, 0.3, 0.37), "light": Color(0.46, 0.43, 0.5), "dark": Color(0.18, 0.16, 0.21), "rim": Color(0.55, 0.52, 0.6)},
	"stone": {"face": Color(0.38, 0.36, 0.42), "light": Color(0.52, 0.5, 0.56), "dark": Color(0.2, 0.19, 0.24), "rim": Color(0.62, 0.6, 0.66),
		"top": Color(0.16, 0.15, 0.19), "seam": Color(0.1, 0.1, 0.13)},
	"wood": {"face": Color(0.45, 0.31, 0.2), "light": Color(0.58, 0.42, 0.28), "dark": Color(0.26, 0.17, 0.11), "rim": Color(0.68, 0.52, 0.36),
		"top": Color(0.19, 0.13, 0.09), "seam": Color(0.11, 0.07, 0.05)},
	"cloth": {"face": Color(0.66, 0.58, 0.42), "light": Color(0.8, 0.72, 0.55), "dark": Color(0.4, 0.34, 0.24), "rim": Color(0.86, 0.79, 0.62),
		"top": Color(0.5, 0.43, 0.3), "seam": Color(0.36, 0.3, 0.2)},
	"void": {"face": Color(0.22, 0.16, 0.32), "light": Color(0.42, 0.3, 0.6), "dark": Color(0.1, 0.07, 0.16), "rim": Color(0.62, 0.45, 0.9),
		"top": Color(0.07, 0.05, 0.11), "seam": Color(0.04, 0.03, 0.07)},
}

var room: Room
var style := "rock"


## Torchlight on the walls: a warm wash over each wall face near a
## flickering light (torches, braziers, lanterns, a carried light), brighter
## the nearer, wavering with the flame. Drawn over the faces in its own
## node, a few times a second.
const GLOW_REACH := 190.0
var _glow: Node2D
var _faces: Array[Rect2] = []
var _glow_left := 0.0


func _ready() -> void:
	z_index = -9
	_glow = Node2D.new()
	var add := CanvasItemMaterial.new()
	add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_glow.material = add
	_glow.draw.connect(_draw_glow)
	add_child(_glow)


func _process(delta: float) -> void:
	_glow_left -= delta
	if _glow_left > 0.0 or room == null:
		return
	_glow_left = 0.08
	if _faces.is_empty():
		var size := float(TerrainTiles.TILE_SIZE)
		for cell: Vector2i in room.cells:
			if _is_wall(cell) and _is_open(cell + Vector2i.DOWN):
				_faces.append(Rect2(Vector2(cell) * size + Vector2(0, size * (1.0 - FACE)), Vector2(size, size * FACE)))
	_glow.queue_redraw()


func _draw_glow() -> void:
	var lights: Array[Vector2] = []
	var strength: Array[float] = []
	for node in get_tree().get_nodes_in_group("shadow_lights"):
		var light := node as PointLight2D
		if light == null or not light.is_visible_in_tree() or light.energy <= 0.05:
			continue
		lights.append(to_local(light.global_position))
		strength.append(light.energy)
	if lights.is_empty():
		return
	for face in _faces:
		var middle := face.get_center()
		var heat := 0.0
		for k in lights.size():
			var d := middle.distance_to(lights[k])
			if d < GLOW_REACH:
				heat += pow(1.0 - d / GLOW_REACH, 2.0) * strength[k]
		if heat < 0.03:
			continue
		heat = minf(heat, 1.2)
		# Brightest low on the face nearest the flame, in two-pixel bands.
		var rows := int(face.size.y / 2.0)
		for r in rows:
			var share := 1.0 - float(r) / rows * 0.5
			_glow.draw_rect(Rect2(face.position.x, face.position.y + r * 2.0, face.size.x, 2.0), Color(0.42, 0.22, 0.08, 0.55 * heat * share))


func _is_wall(cell: Vector2i) -> bool:
	return room.cells.get(cell, -1) == T.WALL


func _is_open(cell: Vector2i) -> bool:
	return room.cells.has(cell) and room.cells[cell] != T.WALL


func _draw() -> void:
	_faces.clear()
	# "hidden": the walls only stop you; something else draws them (the
	# colosseum's own stands and podium, BossArena.Stands).
	if room == null or style == "hidden":
		return
	var colors: Dictionary = STYLES.get(style, STYLES["rock"])
	var size := float(TerrainTiles.TILE_SIZE)
	for cell: Vector2i in room.cells:
		if not _is_wall(cell):
			continue
		var origin := Vector2(cell) * size
		var below := _is_open(cell + Vector2i.DOWN)
		var cell_seed := absi(hash(cell))
		# Built rooms cap their walls (beams, slabs) instead of showing raw rock.
		if colors.has("top"):
			_cap(Rect2(origin, Vector2(size, size * (1.0 - FACE) if below else size)), colors, cell_seed)
		if below:
			var top := origin.y + size * (1.0 - FACE)
			var face := Rect2(origin.x, top, size, size * FACE)
			var strip: String = {"stone": "masonry", "rock": "cave"}.get(style, "")
			if strip != "":
				# Cut stone and cave rock drawn a pixel at a time, from the
				# same strips as the cliffs (tools/generate_cliffs.py),
				# placed by position so a wall runs on without a seam.
				var row := CliffFaces.FACE_LOOKS.find(strip) * CliffFaces.FACE_HEIGHT
				var face_top := roundf(top)
				var tall := roundf(face.end.y) - face_top
				var sx := posmod(int(origin.x), CliffFaces.FACE_WIDTH - int(size) + 1)
				draw_texture_rect_region(CliffFaces.FACES, Rect2(origin.x, face_top, size, tall), Rect2(sx, row + CliffFaces.FACE_TOP, size, tall))
			else:
				draw_rect(face, colors["face"])
				_face_detail(face, colors, cell_seed)
			draw_line(Vector2(face.position.x, top), Vector2(face.end.x, top), colors["rim"], 2.0)
			draw_line(Vector2(face.position.x, face.end.y - 1), Vector2(face.end.x, face.end.y - 1), colors["dark"], 2.0)
			# The shadow the wall casts onto the floor in front of it.
			for k in 6:
				draw_rect(Rect2(origin.x, origin.y + size + k * 2.0, size, 2.0), Color(0, 0, 0, 0.32 * (1.0 - k / 6.0)))
			if style == "void":
				# Where solid ground ends at the void wall, a seam of violet
				# light, so the edge of the walkable floor is plain to see.
				var lip := Color(colors["rim"], 0.9)
				draw_line(Vector2(face.position.x, face.end.y + 1.0), Vector2(face.end.x, face.end.y + 1.0), lip, 2.0)
				for k in 3:
					draw_rect(Rect2(origin.x, face.end.y + 2.0 + k * 2.0, size, 2.0), Color(colors["rim"], 0.22 * (1.0 - k / 3.0)))
		# Edges against open floor at the sides and above.
		if _is_open(cell + Vector2i.LEFT):
			draw_line(origin + Vector2(1, 0), origin + Vector2(1, size), Color(colors["rim"], 0.7), 2.0)
			if style == "void":
				draw_rect(Rect2(origin.x - 4.0, origin.y, 4.0, size), Color(colors["rim"], 0.14))
		if _is_open(cell + Vector2i.RIGHT):
			draw_line(origin + Vector2(size - 1, 0), origin + Vector2(size - 1, size), Color(colors["dark"], 0.9), 2.0)
			if style == "void":
				draw_rect(Rect2(origin.x + size, origin.y, 3.0, size), Color(colors["rim"], 0.16))
			for k in 4:
				draw_rect(Rect2(origin.x + size + k * 2.0, origin.y, 2.0, size), Color(0, 0, 0, 0.18 * (1.0 - k / 4.0)))
		if _is_open(cell + Vector2i.UP):
			draw_line(origin + Vector2(0, 1), origin + Vector2(size, 1), Color(colors["rim"], 0.8), 2.0)


## The top of a wall seen from above.
func _cap(rect: Rect2, colors: Dictionary, wall_seed: int) -> void:
	draw_rect(rect, colors["top"])
	match style:
		"wood":
			# Roof beams running across.
			for k in range(1, 4):
				var y := rect.position.y + 11.0 * k
				if y < rect.end.y:
					draw_line(Vector2(rect.position.x, y), Vector2(rect.end.x, y), colors["seam"], 1.0)
			if wall_seed % 3 == 0:
				draw_rect(Rect2(rect.position + Vector2(wall_seed % 30 + 4, 3), Vector2(2, 2)), Color(colors["face"], 0.5))
		"cloth":
			# Canvas overhead: seams running across, sagging a little.
			for k in range(1, 3):
				var y := rect.position.y + 15.0 * k
				if y < rect.end.y:
					draw_line(Vector2(rect.position.x, y), Vector2(rect.end.x, y + 1.0), colors["seam"], 1.0)
		"stone":
			var x := rect.position.x + (22.0 if wall_seed % 2 else 0.0)
			draw_line(Vector2(x, rect.position.y), Vector2(x, rect.end.y), colors["seam"], 1.0)
			draw_line(Vector2(rect.position.x, rect.position.y + 1), Vector2(rect.end.x, rect.position.y + 1), Color(colors["face"], 0.35), 1.0)
		"void":
			if wall_seed % 4 == 0:
				@warning_ignore("integer_division")
				draw_rect(Rect2(rect.position + Vector2(wall_seed % 34 + 4, (wall_seed / 7) % maxi(int(rect.size.y) - 4, 1) + 2), Vector2(2, 2)), Color(colors["rim"], 0.6))


func _face_detail(face: Rect2, colors: Dictionary, wall_seed: int) -> void:
	var random := RandomNumberGenerator.new()
	random.seed = wall_seed
	match style:
		"wood":
			# Stacked logs with dark seams and round ends.
			var rows := 3
			for row in rows:
				var y := face.position.y + face.size.y * row / rows
				draw_rect(Rect2(face.position.x, y + 1, face.size.x, face.size.y / rows - 2), colors["face"].lerp(colors["light"], 0.15 * (row % 2)))
				draw_line(Vector2(face.position.x, y), Vector2(face.end.x, y), colors["dark"], 1.0)
				draw_line(Vector2(face.position.x, y + 2), Vector2(face.end.x, y + 2), Color(colors["light"], 0.5), 1.0)
				if random.randf() < 0.4:
					var knot := Vector2(face.position.x + random.randf_range(6, face.size.x - 6), y + face.size.y / rows / 2.0)
					draw_circle(knot, 1.6, colors["dark"])
		"cloth":
			# Canvas panels with stitched seams, darker where it sags.
			draw_rect(Rect2(face.position.x, face.position.y, face.size.x, face.size.y * 0.4), colors["face"].lerp(colors["light"], 0.3))
			for x in [face.position.x + 1.0, face.position.x + face.size.x / 2.0]:
				for y in range(int(face.position.y) + 2, int(face.end.y) - 1, 3):
					draw_rect(Rect2(x, y, 1, 2), colors["seam"])
			draw_line(Vector2(face.position.x, face.end.y - 4), Vector2(face.end.x, face.end.y - 4), Color(colors["dark"], 0.6), 1.0)
		"stone", "void":
			# Dressed blocks in courses.
			var rows := 2
			for row in rows:
				var y := face.position.y + face.size.y * row / rows
				var h := face.size.y / rows
				var x := face.position.x - (11.0 if row % 2 else 0.0)
				while x < face.end.x:
					var w := 22.0
					var block := Rect2(maxf(x, face.position.x) + 1, y + 1, minf(x + w, face.end.x) - maxf(x, face.position.x) - 2, h - 2)
					if block.size.x > 1.0:
						draw_rect(block, colors["face"].lerp(colors["light"], random.randf_range(0.0, 0.25)))
						draw_line(block.position, Vector2(block.end.x, block.position.y), Color(colors["light"], 0.8), 1.0)
					x += w
				draw_line(Vector2(face.position.x, y), Vector2(face.end.x, y), colors["dark"], 1.0)
			if style == "void":
				draw_rect(Rect2(face.position.x + random.randf_range(8, 30), face.position.y + face.size.y * 0.5, 3, 2), colors["rim"])
		_:
			# Rough rock: uneven strata, chips of light, a crack or two.
			for k in 3:
				var y := face.position.y + face.size.y * (0.25 + 0.25 * k) + random.randf_range(-2, 2)
				var points := PackedVector2Array()
				for step in 5:
					points.append(Vector2(face.position.x + face.size.x * step / 4.0, y + random.randf_range(-2.5, 2.5)))
				draw_polyline(points, colors["dark"], 1.0)
				draw_polyline(Array(points).map(func(p: Vector2) -> Vector2: return p + Vector2(0, 1.5)), Color(colors["light"], 0.6), 1.0)
			for k in 4:
				draw_rect(Rect2(face.position + Vector2(random.randf_range(2, face.size.x - 4), random.randf_range(2, face.size.y - 4)), Vector2(2, 2)), colors["light"])
			if random.randf() < 0.5:
				var x := face.position.x + random.randf_range(8, face.size.x - 8)
				draw_polyline(PackedVector2Array([Vector2(x, face.position.y + 3), Vector2(x + 3, face.position.y + 10), Vector2(x + 1, face.end.y - 3)]), colors["dark"], 1.0)
