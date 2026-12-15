extends Node
## Claude Bridge: a Pixelorama extension that lets the MCP server in
## tools/pixelorama_bridge/ draw live in this window.
##
## It listens on 127.0.0.1 only. Every request is one line of JSON:
##   {"id": 1, "token": "...", "cmd": "draw_rows", "args": {...}}
## and gets one line back: {"id": 1, "ok": true, "result": {...}}.
## The token is random per session and written to user://claude_bridge_token.txt,
## so only a process of this user on this PC can talk to the bridge.
## Every drawing request is exactly one undo step (Ctrl+Z takes it back).

const PORT := 47821
const TOKEN_PATH := "user://claude_bridge_token.txt"

var _server := TCPServer.new()
var _peers: Array[Dictionary] = []
var _token := ""


func _ready() -> void:
	# Pixelorama pauses its scene tree when the window loses focus ("Pause
	# application when it loses focus"); keep serving requests anyway, since
	# the user is usually looking at Claude while Pixelorama shows the result.
	process_mode = Node.PROCESS_MODE_ALWAYS
	_token =Crypto.new().generate_random_bytes(16).hex_encode()
	var f := FileAccess.open(TOKEN_PATH, FileAccess.WRITE)
	if f:
		f.store_string(_token)
		f.close()
	var err := _server.listen(PORT, "127.0.0.1")
	if err != OK:
		push_error("ClaudeBridge: cannot listen on port %d (%s)" % [PORT, error_string(err)])
	else:
		print("ClaudeBridge: listening on 127.0.0.1:%d" % PORT)


func _exit_tree() -> void:
	for p in _peers:
		(p.peer as StreamPeerTCP).disconnect_from_host()
	_peers.clear()
	_server.stop()
	if FileAccess.file_exists(TOKEN_PATH):
		DirAccess.remove_absolute(TOKEN_PATH)


func _process(_delta: float) -> void:
	while _server.is_connection_available():
		_peers.append({"peer": _server.take_connection(), "buf": PackedByteArray()})
	for i in range(_peers.size() - 1, -1, -1):
		var p: Dictionary = _peers[i]
		var peer: StreamPeerTCP = p.peer
		peer.poll()
		var status := peer.get_status()
		if status == StreamPeerTCP.STATUS_CONNECTING:
			continue
		if status != StreamPeerTCP.STATUS_CONNECTED:
			_peers.remove_at(i)
			continue
		var buf: PackedByteArray = p.buf
		var n := peer.get_available_bytes()
		if n > 0:
			var got: Array = peer.get_data(n)
			if got[0] == OK:
				buf.append_array(got[1])
		var nl := buf.find(10)
		while nl != -1:
			var line := buf.slice(0, nl).get_string_from_utf8()
			buf = buf.slice(nl + 1)
			var reply := _handle(line)
			peer.put_data((JSON.stringify(reply) + "\n").to_utf8_buffer())
			nl = buf.find(10)
		p.buf = buf


func _handle(line: String) -> Dictionary:
	var data = JSON.parse_string(line)
	if typeof(data) != TYPE_DICTIONARY:
		return {"ok": false, "error": "request is not a JSON object"}
	var id = data.get("id")
	if str(data.get("token", "")) != _token:
		return {"id": id, "ok": false, "error": "bad token"}
	var a: Dictionary = {}
	if typeof(data.get("args")) == TYPE_DICTIONARY:
		a = data.args
	var out: Variant
	match str(data.get("cmd", "")):
		"status":
			out = _status()
		"new_project":
			out = _new_project(a)
		"open":
			out = _open(a)
		"save":
			out = _save(a)
		"add_layer":
			out = _add_layer(a)
		"add_frame":
			out = _add_frame()
		"select":
			out = _select(a)
		"draw_rows":
			out = _draw_rows(a)
		"set_pixels":
			out = _set_pixels(a)
		"clear":
			out = _clear(a)
		"get_cels":
			out = _get_cels(a)
		"set_palette":
			out = _set_palette(a)
		"undo":
			Global.current_project.commit_undo()
			out = {"undone": true}
		_:
			out = "unknown command"
	if typeof(out) == TYPE_STRING:
		return {"id": id, "ok": false, "error": out}
	return {"id": id, "ok": true, "result": out}


# --- queries ---------------------------------------------------------------


func _status() -> Dictionary:
	var p: Project = Global.current_project
	var layers := []
	for i in p.layers.size():
		var l: BaseLayer = p.layers[i]
		layers.append(
			{
				"index": i,
				"name": l.name,
				"pixel": l is PixelLayer and l is not LayerTileMap,
				"visible": l.visible,
				"locked": l.locked,
				"opacity": l.opacity,
			}
		)
	var names := []
	for proj: Project in Global.projects:
		names.append(proj.name)
	return {
		"pixelorama": ExtensionsApi.general.get_pixelorama_version(),
		"api": ExtensionsApi.get_api_version(),
		"projects": names,
		"project":
		{
			"name": p.name,
			"width": p.size.x,
			"height": p.size.y,
			"save_path": p.save_path,
			"frames": p.frames.size(),
			"current_frame": p.current_frame,
			"current_layer": p.current_layer,
			"indexed": p.color_mode == Project.INDEXED_MODE,
			"unsaved_changes": p.has_changed,
		},
		"layers": layers,
	}


func _get_cels(a: Dictionary) -> Variant:
	var p: Project = Global.current_project
	var fi := int(a.get("frame", p.current_frame))
	if fi < 0 or fi >= p.frames.size():
		return "frame %d does not exist" % fi
	var cels := []
	for li in p.layers.size():
		var l: BaseLayer = p.layers[li]
		var cel: BaseCel = p.frames[fi].cels[li]
		var entry := {
			"index": li,
			"name": l.name,
			"visible": l.is_visible_in_hierarchy(),
			"opacity": l.opacity * cel.opacity,
			"rgba": "",
		}
		if cel is PixelCel:
			# Pixelorama 1.2 keeps only a cel's used area plus an offset:
			# put it back on a canvas-sized image.
			var src := Image.new()
			src.copy_from(cel.get_image())
			src.convert(Image.FORMAT_RGBA8)
			var img := Image.create_empty(p.size.x, p.size.y, false, Image.FORMAT_RGBA8)
			img.blit_rect(src, Rect2i(Vector2i.ZERO, src.get_size()), (cel as PixelCel).offset)
			entry.rgba = Marshalls.raw_to_base64(img.get_data())
		cels.append(entry)
	return {"width": p.size.x, "height": p.size.y, "frame": fi, "cels": cels}


# --- project, layers, frames -------------------------------------------------


func _new_project(a: Dictionary) -> Variant:
	var w := int(a.get("width", 64))
	var h := int(a.get("height", 64))
	if w < 1 or h < 1 or w > 4096 or h > 4096:
		return "size must be 1..4096"
	var proj_name := str(a.get("name", "untitled"))
	if not proj_name.is_valid_filename():
		return "name is not a valid file name"
	var proj := Project.new([], proj_name, Vector2i(w, h))
	proj.layers.append(PixelLayer.new(proj))
	proj.fill_color = Color(0, 0, 0, 0)
	proj.frames.append(proj.new_empty_frame())
	Global.projects.append(proj)
	Global.tabs.current_tab = Global.tabs.get_tab_count() - 1
	return _status()


func _open(a: Dictionary) -> Variant:
	var path := str(a.get("path", ""))
	if not FileAccess.file_exists(path):
		return "no file at %s" % path
	OpenSave.handle_loading_file(path)
	return {"opened": path}


func _save(a: Dictionary) -> Variant:
	var p: Project = Global.current_project
	var path := str(a.get("path", p.save_path))
	if path == "" or path.get_extension().to_lower() != "pxo":
		return "give a .pxo path"
	if not OpenSave.save_pxo_file(path, false):
		return "save failed"
	p.save_path = path
	return {"saved": path}


func _add_layer(a: Dictionary) -> Variant:
	var p: Project = Global.current_project
	var layer_name := str(a.get("name", ""))
	ExtensionsApi.project.add_new_layer(p.layers.size() - 1, layer_name)
	return {"index": p.layers.size() - 1, "name": p.layers[-1].name}


func _add_frame() -> Variant:
	var p: Project = Global.current_project
	ExtensionsApi.project.add_new_frame(p.frames.size() - 1)
	return {"index": p.frames.size() - 1}


func _select(a: Dictionary) -> Variant:
	var p: Project = Global.current_project
	var fi := int(a.get("frame", p.current_frame))
	var li := _layer_index(a)
	if li < 0:
		return "no such layer"
	ExtensionsApi.project.select_cels([[fi, li]])
	return {"frame": p.current_frame, "layer": p.current_layer}


func _set_palette(a: Dictionary) -> Variant:
	var colors: Array = a.get("colors", [])
	if colors.is_empty():
		return "colors is empty"
	var entries := []
	for i in colors.size():
		if not Color.html_is_valid(str(colors[i])):
			return "bad colour %s" % colors[i]
		entries.append({"color": Color.html(str(colors[i])), "index": i})
	var data := {"colors": entries, "width": 8, "height": int(ceil(colors.size() / 8.0))}
	ExtensionsApi.palette.create_palette_from_data(str(a.get("name", "Claude")), data, false)
	return {"colors": colors.size()}


# --- drawing: every call is one "Draw" undo step ----------------------------


func _layer_index(a: Dictionary) -> int:
	var p: Project = Global.current_project
	if not a.has("layer") or a.layer == null:
		return p.current_layer
	if typeof(a.layer) == TYPE_STRING:
		for i in p.layers.size():
			if p.layers[i].name == a.layer:
				return i
		return -1
	var li := int(a.layer)
	return li if li >= 0 and li < p.layers.size() else -1


## Returns [frame, layer, cel] or an error String.
func _target(a: Dictionary) -> Variant:
	var p: Project = Global.current_project
	var fi := int(a.get("frame", p.current_frame))
	if fi < 0 or fi >= p.frames.size():
		return "frame %d does not exist" % fi
	var li := _layer_index(a)
	if li < 0:
		return "layer %s does not exist" % str(a.get("layer"))
	var cel: BaseCel = p.frames[fi].cels[li]
	if cel is not PixelCel or cel is CelTileMap:
		return "layer %d is not a plain pixel layer" % li
	if p.layers[li].locked:
		return "layer %d is locked" % li
	return [fi, li, cel]


## changes: Array of [x, y, Color]. Out-of-canvas pixels are skipped.
func _commit(t: Array, changes: Array) -> Dictionary:
	var p: Project = Global.current_project
	var fi: int = t[0]
	var li: int = t[1]
	var cel: PixelCel = t[2]
	var cels: Array[BaseCel] = [cel]
	var undo_data := {}
	p.serialize_cel_undo_data(cels, undo_data)
	# Pixelorama 1.2 stores only a cel's used area (image + offset). Like its
	# pencil, grow the cel to cover what gets painted, draw in cel-local space,
	# and shrink it again after erasing.
	var canvas := Rect2i(Vector2i.ZERO, p.size)
	var paint_min := Vector2i(p.size)
	var paint_max := Vector2i(-1, -1)
	var erased := false
	for c in changes:
		var pos := Vector2i(c[0], c[1])
		if canvas.has_point(pos) and (c[2] as Color).a > 0.0:
			paint_min = paint_min.min(pos)
			paint_max = paint_max.max(pos)
	if paint_max.x >= 0:
		cel.ensure_canvas_rect_in_bounds(paint_min, paint_max - paint_min + Vector2i.ONE)
	var img: ImageExtended = cel.get_image()
	var count := 0
	for c in changes:
		var pos := Vector2i(c[0], c[1])
		if not canvas.has_point(pos):
			continue
		var local := pos - cel.offset
		if local.x < 0 or local.y < 0 or local.x >= img.get_width() or local.y >= img.get_height():
			continue  # erasing where the cel has no pixels: nothing to do
		img.set_pixelv_custom(local, c[2])
		erased = erased or (c[2] as Color).a == 0.0
		count += 1
	if erased:
		cel.shrink_to_content()
	var redo_data := {}
	p.serialize_cel_undo_data(cels, redo_data)
	p.undo_redo.create_action("Draw")
	p.deserialize_cel_undo_data(redo_data, undo_data)
	p.undo_redo.add_do_method(Global.undo_or_redo.bind(false, fi, li))
	p.undo_redo.add_undo_method(Global.undo_or_redo.bind(true, fi, li))
	p.undo_redo.commit_action()
	return {"frame": fi, "layer": li, "pixels": count}


func _parse_color(v: Variant) -> Variant:
	var s := str(v)
	if s == "" or s == "transparent":
		return Color(0, 0, 0, 0)
	if not Color.html_is_valid(s):
		return null
	return Color.html(s)


## rows: Array of Strings, one per pixel row, starting at (x, y).
## palette: {"a": "#20221f", ...}. "." and " " leave a pixel as it is, "~" erases it.
func _draw_rows(a: Dictionary) -> Variant:
	var t = _target(a)
	if typeof(t) == TYPE_STRING:
		return t
	var rows: Array = a.get("rows", [])
	var pal: Dictionary = a.get("palette", {})
	var colors := {"~": Color(0, 0, 0, 0)}
	for k in pal:
		var col = _parse_color(pal[k])
		if col == null or str(k).length() != 1:
			return "bad palette entry %s: %s" % [k, pal[k]]
		colors[str(k)] = col
	var x0 := int(a.get("x", 0))
	var y0 := int(a.get("y", 0))
	var changes := []
	for j in rows.size():
		var row := str(rows[j])
		for i in row.length():
			var ch := row[i]
			if ch == "." or ch == " ":
				continue
			if not colors.has(ch):
				return "row %d col %d: letter '%s' is not in the palette" % [j, i, ch]
			changes.append([x0 + i, y0 + j, colors[ch]])
	return _commit(t, changes)


## pixels: Array of [x, y, "#rrggbb" or "" to erase].
func _set_pixels(a: Dictionary) -> Variant:
	var t = _target(a)
	if typeof(t) == TYPE_STRING:
		return t
	var changes := []
	for px in a.get("pixels", []):
		if typeof(px) != TYPE_ARRAY or px.size() < 3:
			return "each pixel is [x, y, colour]"
		var col = _parse_color(px[2])
		if col == null:
			return "bad colour %s" % px[2]
		changes.append([int(px[0]), int(px[1]), col])
	return _commit(t, changes)


func _clear(a: Dictionary) -> Variant:
	var t = _target(a)
	if typeof(t) == TYPE_STRING:
		return t
	var cel: PixelCel = t[2]
	var img: Image = cel.get_image()
	var changes := []
	for y in img.get_height():
		for x in img.get_width():
			if img.get_pixel(x, y).a > 0.0:
				changes.append([x + cel.offset.x, y + cel.offset.y, Color(0, 0, 0, 0)])
	return _commit(t, changes)
