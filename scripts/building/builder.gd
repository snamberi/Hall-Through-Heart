class_name Builder
extends Node2D
## Placement mode: the item is held in the player's hand and a glowing
## blueprint of it follows the mouse, blue where it can go and red where it
## cannot. Left-click sets it down (and keeps going while more are in the
## bag; hold the button to lay a run of walls or ground); T mirrors it;
## right-click or Esc puts it away.

const BLUEPRINT := """
shader_type canvas_item;
uniform vec4 tint : source_color = vec4(0.35, 0.75, 1.0, 1.0);
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec2 px = TEXTURE_PIXEL_SIZE;
	float around = texture(TEXTURE, UV + vec2(px.x, 0.0)).a + texture(TEXTURE, UV - vec2(px.x, 0.0)).a
		+ texture(TEXTURE, UV + vec2(0.0, px.y)).a + texture(TEXTURE, UV - vec2(0.0, px.y)).a;
	float edge = (c.a > 0.5 && around < 3.5) ? 1.0 : 0.0;
	float shade = dot(c.rgb, vec3(0.3, 0.59, 0.11));
	float scan = 0.5 + 0.5 * sin(FRAGCOORD.y * 0.9 - TIME * 7.0);
	float sweep = smoothstep(0.0, 0.08, 0.08 - abs(fract(UV.y * 2.0 - TIME * 0.5) - 0.5));
	vec3 body = tint.rgb * (0.35 + shade * 0.7) + sweep * 0.25;
	COLOR.rgb = mix(body, vec3(0.9, 0.98, 1.0) * tint.rgb + 0.3, edge);
	COLOR.a = c.a * (0.42 + 0.12 * scan) + edge * 0.45;
}
"""

var _buildings: Buildings
var _player: Player
var _item: Item
var _item_id := ""
var _kind := ""
var _moving_chest: Dictionary = {}
var _ghost: Sprite2D
var _problem := ""
var _material: ShaderMaterial
var _flip := false
## The way a turnable piece faces (Prop.Facing), turned with R.
var _facing := 0
## While the button is held over walls or ground, each new tile is laid.
var _painting := false
## By touch: where the last tap aimed the blueprint (a second tap there
## places it), or Vector2.INF before any.
var _touch_at := Vector2.INF


func setup(buildings: Buildings, player: Player) -> void:
	_buildings = buildings
	_player = player
	z_index = 80
	add_to_group("builder")
	Events.placement_requested.connect(begin)
	_material = ShaderMaterial.new()
	_material.shader = Shader.new()
	_material.shader.code = BLUEPRINT
	_ghost = Sprite2D.new()
	_ghost.texture = Prop.SHEET
	_ghost.hframes = Prop.FRAMES
	_ghost.material = _material
	_ghost.visible = false
	add_child(_ghost)


func is_active() -> bool:
	return _item != null


## The id of what is in hand while placing.
func held_id() -> String:
	return _item_id if _item != null else ""


func begin(item: Item) -> void:
	_moving_chest = {}
	_item = item
	_item_id = item.id
	_kind = item.definition()["place"]
	var kind: Dictionary = Buildings.KINDS[_kind]
	_ghost.texture = (Prop.DECOR_LIT if Prop.DECOR_FLAMES.has(kind["decor"]) else Prop.DECOR) if kind.has("decor") else Prop.SHEET
	_ghost.vframes = 1
	_ghost.hframes = Prop.DECOR_FRAMES if kind.has("decor") else Prop.FRAMES
	_ghost.frame = kind.get("decor", kind.get("art", 0))
	_ghost.scale = Vector2.ONE
	if _kind == "house":
		# The very cottage that will stand there, at its own size.
		_ghost.texture = Prop.HOUSES
		_ghost.hframes = Prop.HOUSE_VARIANTS
		_ghost.vframes = 4
		_ghost.frame = Prop.People.HUMAN * Prop.HOUSE_VARIANTS + int(Buildings.HOUSE_ART[1])
	_ghost.visible = not _kind in ["floor", "ground", "wall"]
	_ghost.flip_h = _flip
	if _ghost.has_meta("join"):
		_ghost.remove_meta("join")
	_show_facing()
	_player.placing = true
	_touch_at = Vector2.INF


func begin_chest_move(record: Dictionary) -> void:
	begin(Item.create("storage_chest"))
	_moving_chest = record


func cancel() -> void:
	_item = null
	_moving_chest = {}
	_ghost.visible = false
	_player.placing = false
	queue_redraw()


func _process(_delta: float) -> void:
	if _item == null:
		return
	if _player.is_dead() or (_moving_chest.is_empty() and not _item in _player.inventory.items):
		cancel()
		return
	var at := _target()
	_problem = _buildings.placement_problem(_kind, at) if _moving_chest.is_empty() else _buildings.chest_move_problem(_moving_chest, at)
	# Dragging lays a run of walls or ground, one tile at a time.
	if _painting and _kind in ["ground", "wall", "floor"]:
		if not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
			_painting = false
		elif _problem == "":
			confirm(at)
			if _item == null:
				return
	if _joins() and _moving_chest.is_empty():
		_show_join(at)
	_ghost.global_position = at + Vector2(0, Prop.HOUSE_ART.SPRITE_Y if _kind == "house" else -22.0)
	_material.set_shader_parameter("tint", Color(0.4, 0.8, 1.0) if _problem == "" else Color(1.0, 0.35, 0.3))
	queue_redraw()


func _draw() -> void:
	if _item == null:
		return
	var at := to_local(_target())
	var tile := float(TerrainTiles.TILE_SIZE)
	var half := tile * (2.0 if _kind == "house" else 0.5)
	var color := Color(0.45, 0.85, 1.0) if _problem == "" else UITheme.BAD
	var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 180.0)
	# A faint grid of the tiles around the cursor.
	for gx in range(-3, 4):
		for gy in range(-3, 4):
			var cell := Rect2(at + Vector2(gx, gy) * tile - Vector2(tile, tile) / 2.0, Vector2(tile, tile))
			var fade := 1.0 - Vector2(gx, gy).length() / 4.2
			if fade > 0.0:
				draw_rect(cell, Color(color, 0.12 * fade), false, 1.0)
	# The footprint with its own grid, and corner brackets.
	var rect := Rect2(at - Vector2(half, half), Vector2(half, half) * 2.0)
	draw_rect(rect, Color(color, 0.12 + 0.06 * pulse))
	var steps := int(round(half * 2.0 / tile))
	for line in range(1, steps):
		draw_line(rect.position + Vector2(line * tile, 0), rect.position + Vector2(line * tile, rect.size.y), Color(color, 0.35), 1.0)
		draw_line(rect.position + Vector2(0, line * tile), rect.position + Vector2(rect.size.x, line * tile), Color(color, 0.35), 1.0)
	var arm := minf(12.0, half)
	for corner: Vector2 in [rect.position, Vector2(rect.end.x, rect.position.y), rect.end, Vector2(rect.position.x, rect.end.y)]:
		var sx := 1.0 if corner.x == rect.position.x else -1.0
		var sy := 1.0 if corner.y == rect.position.y else -1.0
		draw_line(corner, corner + Vector2(arm * sx, 0), color, 2.0)
		draw_line(corner, corner + Vector2(0, arm * sy), color, 2.0)
	if _kind in ["floor", "ground"]:
		var tile_type: int = _item.definition()["floor" if _kind == "floor" else "ground"]
		draw_rect(rect.grow(-3.0), Color(TerrainTiles.COLORS[tile_type], 0.55))
	elif _kind == "wall":
		var look: Dictionary = StoneWall.STYLES.get(str(_item.definition()["wall"]), StoneWall.STYLES["wood"])
		var height: float = look["height"]
		draw_rect(Rect2(at.x - tile / 2.0, at.y + StoneWall.THICK / 2.0 - height, tile, height), Color(look["face"], 0.7))
		draw_rect(Rect2(at.x - tile / 2.0, at.y + StoneWall.THICK / 2.0 - height - 4.0, tile, 4.0), Color(look["top"], 0.8))
	# The item held in the hand.
	var hand := to_local(_player.global_position + Vector2(9.0 * signf(_player.aim_direction().x if _player.aim_direction().x != 0.0 else 1.0), -18.0 + 2.0 * sin(Time.get_ticks_msec() / 220.0)))
	draw_texture_rect(_item.icon(), Rect2(hand - Vector2(8, 8), Vector2(16, 16)), false)
	# What the mouse does here, right under the preview: first line the
	# click (or why it cannot), second the other keys.
	var left := _player.inventory.count_of(_item_id)
	var how := "Hold and drag  ·  " if _kind in ["ground", "wall", "floor"] else "T: mirror  ·  " if _ghost.visible else ""
	if _turnable():
		how = "R: rotate (%s)  ·  %s" % [["south", "east", "north", "west"][_facing], how]
	var first := "Click: place  ·  %d left" % left if _problem == "" else _problem
	var second := how + "Esc / right-click: cancel"
	if not _moving_chest.is_empty():
		first = "Click: move chest" if _problem == "" else _problem
	if TouchControls.active:
		var action := "Tap again to move chest" if not _moving_chest.is_empty() else "Tap again to place  ·  %d left" % left
		first = action if _problem == "" else _problem
		second = "Tap the ground to move it  ·  Back: put away"
	var font := UITheme.body_bold()
	var view := get_global_transform_with_canvas().affine_inverse() * get_viewport_rect()
	var top := at.y + half + 22.0
	if top + 22.0 > view.end.y:
		top = at.y - half - 24.0
	top = clampf(top, view.position.y + 18.0, maxf(view.position.y + 18.0, view.end.y - 24.0))
	var lines: Array[String] = [first, second]
	# Furniture near a bed: what it does for that home's comfort.
	if _moving_chest.is_empty() and _problem == "":
		var comfort := _buildings.comfort_preview(_kind, _target())
		if comfort != "":
			lines.append(comfort)
	if top + 17.0 * lines.size() > view.end.y:
		top = maxf(view.position.y + 18.0, view.end.y - 17.0 * lines.size() - 6.0)
	for line in lines.size():
		var words: String = lines[line]
		var size := 14 if line == 0 else 12
		var width := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
		var room := maxf(1.0, view.size.x - 12.0)
		if width > room:
			size = maxi(7, floori(size * room / width))
			width = font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x
		var x := clampf(at.x - width / 2.0, view.position.x + 6.0, maxf(view.position.x + 6.0, view.end.x - width - 6.0))
		var spot := Vector2(x, top + line * 17.0)
		draw_string_outline(font, spot, words, HORIZONTAL_ALIGNMENT_LEFT, -1, size, 4, Color.BLACK)
		var shade := color if line == 0 else UITheme.GOLD if line == 2 else Color(0.85, 0.85, 0.9)
		draw_string(font, spot, words, HORIZONTAL_ALIGNMENT_LEFT, -1, size, shade)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.ctrl_pressed and event.physical_keycode == KEY_Z and not ChatBox.typing and not _player.is_dead():
		if not _player.get_parent().get_node("Menus").is_open() and _buildings.undo_placement() == "":
			get_viewport().set_input_as_handled()
			return
	if _item == null:
		return
	if TouchControls.active:
		# A finger aims with one tap and places with a second on the same
		# spot; the mouse click a touch also makes is not used.
		if event is InputEventScreenTouch and not event.pressed:
			var world := get_viewport().get_canvas_transform().affine_inverse() * (event as InputEventScreenTouch).position
			var spot := _snapped(world)
			if _touch_at != Vector2.INF and spot.distance_to(_touch_at) < TerrainTiles.TILE_SIZE * 0.75:
				confirm(spot)
			else:
				_touch_at = spot
			get_viewport().set_input_as_handled()
			return
		if event is InputEventMouseButton:
			if event.button_index == MOUSE_BUTTON_LEFT:
				get_viewport().set_input_as_handled()
			return
	if event.is_action_pressed("ui_cancel") or (event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_RIGHT):
		if event is InputEventMouseButton:
			_player.spend_click()
		cancel()
		get_viewport().set_input_as_handled()
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		get_viewport().set_input_as_handled()
		# The player polls the mouse, so marking the event handled is not
		# enough: without this, setting down the last one broke it again.
		_player.spend_click()
		confirm(_target())
		_painting = _kind in ["ground", "wall", "floor"]
	elif event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_T:
		_flip = not _flip
		_ghost.flip_h = _flip
		get_viewport().set_input_as_handled()
	elif event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_R and _turnable():
		_facing = (_facing + 1) % 4
		_show_facing()
		get_viewport().set_input_as_handled()


func _turnable() -> bool:
	if _joins():
		return false
	return Buildings.KINDS.get(_kind, {}).has("decor") and int(Buildings.KINDS[_kind]["decor"]) in Prop.TURNABLE


## Fences and palisades join their neighbours by themselves, so they are
## not turned by hand: the preview shows how this one would join.
func _joins() -> bool:
	return Buildings.KINDS.get(_kind, {}).has("decor") and int(Buildings.KINDS[_kind]["decor"]) in Prop.JOINED


func _show_join(at: Vector2) -> void:
	_ghost.flip_h = false
	var mask := _buildings.join_preview(_kind, at)
	if _ghost.has_meta("join") and int(_ghost.get_meta("join")) == mask:
		return
	_ghost.set_meta("join", mask)
	var probe := Prop.create_decor(int(Buildings.KINDS[_kind]["decor"]), Vector2.ZERO)
	probe.set_join(mask)
	_ghost.texture = probe.sprite().texture
	_ghost.vframes = probe.sprite().vframes
	_ghost.hframes = probe.sprite().hframes
	_ghost.frame = probe.sprite().frame
	_ghost.flip_h = false
	probe.free()


## The ghost shows the view of the way it faces now.
func _show_facing() -> void:
	if not _turnable():
		return
	var probe := Prop.create_decor(int(Buildings.KINDS[_kind]["decor"]), Vector2.ZERO)
	probe.set_facing(_facing)
	_ghost.texture = probe.sprite().texture
	_ghost.hframes = probe.sprite().hframes
	_ghost.frame = probe.sprite().frame
	_ghost.flip_h = probe.sprite().flip_h
	probe.free()


## Places the item at a position if it is allowed there. Returns whether it
## was. With more of the same item in the bag, it stays in hand.
func confirm(at: Vector2) -> bool:
	if not _moving_chest.is_empty():
		if _buildings.move_chest(_moving_chest, at) != "":
			return false
		cancel()
		Audio.play("hit", -8.0)
		return true
	if _item == null or _buildings.placement_problem(_kind, at) != "":
		return false
	if not _player.inventory.take(_item_id, 1):
		return false
	_buildings.place(_kind, at, _item_id, _flip, _facing if _turnable() else 0)
	Audio.play("hit", -8.0)
	RingBurst.spawn(get_parent(), at, Color(0.5, 0.85, 1.0), 26.0)
	var more: Item = null
	for item in _player.inventory.items:
		if item and item.id == _item_id:
			more = item
			break
	if more and _kind != "house":
		begin(more)
	else:
		cancel()
	return true


## Where the blueprint stands: under the mouse, or by touch where the
## last tap put it (in front of the player before any tap).
func _target() -> Vector2:
	if TouchControls.active and _touch_at != Vector2.INF:
		return _touch_at
	return _snapped(_player.pointer())


## The middle of the tile under a point.
func _snapped(at: Vector2) -> Vector2:
	var size := float(TerrainTiles.TILE_SIZE)
	return (at / size).floor() * size + Vector2(size, size) / 2.0
