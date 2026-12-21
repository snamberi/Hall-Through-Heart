class_name OverlayHUD
extends CanvasLayer
## Things drawn over the game screen at its own pixel size, apart from the
## HUD panels:
##   - arrows at the screen's edge toward the waypoint, a tracked pin, where
##     you last fell, active bounties and treasure (each with how far);
##   - a card of what a monster is when the mouse rests on it: level, rank,
##     health, faction and what it expects, weaknesses, wards and traits;
##   - an optional damage-per-second meter over the last few seconds.

## How far in from each edge the arrows sit: clear of the bars at the top
## and the hotbar at the bottom.
const EDGE := 40.0
const EDGE_TOP := 132.0
const EDGE_BOTTOM := 122.0
## Seconds of hits the damage meter averages over.
const WINDOW := 5.0

var _player: Player
var _canvas: Control
## [time, amount] of each blow dealt lately.
var _hits: Array = []
var _peak := 0.0
## The monster the mouse rests on (kept a moment after it moves off).
var _hovered: Variant = null
var _cave_exit := Vector2.INF
var _incoming := Vector2.INF
var _incoming_label := ""
var _area_check_left := 0.0
var _warned_area_level := 0
var _chest_preview_left := 0.0
var _previewed_chest: Dictionary = {}
var _chest_lines: PackedStringArray = []


func setup(player: Player) -> void:
	_player = player
	layer = 4
	_canvas = Control.new()
	_canvas.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_canvas.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_canvas.draw.connect(_draw_all)
	add_child(_canvas)
	Events.damage_dealt.connect(_on_damage)


func _on_damage(_kind: String, amount: float) -> void:
	_hits.append([Time.get_ticks_msec() / 1000.0, amount])


func _process(delta: float) -> void:
	_update_chest_preview(delta)
	var now := Time.get_ticks_msec() / 1000.0
	while not _hits.is_empty() and now - float(_hits[0][0]) > WINDOW:
		_hits.pop_front()
	# Forget where the player fell once they have been back there.
	if MapMenu.last_death != null and not _player.indoors and _player.global_position.distance_to(MapMenu.last_death) < 90.0:
		MapMenu.last_death = null
	_hovered = _monster_under_mouse()
	_canvas.queue_redraw()


func _update_chest_preview(delta: float) -> void:
	_chest_preview_left -= delta
	var hovered := _player.hover_record
	if is_same(hovered, _previewed_chest) and _chest_preview_left > 0.0:
		return
	_previewed_chest = hovered
	_chest_preview_left = 0.25
	_chest_lines = chest_preview(hovered)


static func chest_preview(record: Dictionary) -> PackedStringArray:
	var lines: PackedStringArray = []
	if record.get("kind", "") != "chest":
		return lines
	var totals := {}
	for item: Variant in record.get("items", []):
		if item is Dictionary and ItemDB.ITEMS.has(item.get("id", "")):
			var id: String = item["id"]
			totals[id] = int(totals.get(id, 0)) + maxi(int(item.get("count", 1)), 1)
	var ids: Array = totals.keys()
	ids.sort_custom(func(a: String, b: String) -> bool: return totals[a] > totals[b] if totals[a] != totals[b] else a < b)
	var title := str(record.get("name", "")).strip_edges()
	lines.append(title if title != "" else "Storage chest")
	for id: String in ids.slice(0, 3):
		lines.append("%s ×%d" % [ItemDB.ITEMS[id]["name"], totals[id]])
	if totals.is_empty():
		lines.append("Empty")
	return lines


func _draw_chest_preview() -> void:
	var font := UITheme.body_bold()
	var width := 0.0
	for line in _chest_lines:
		width = maxf(width, font.get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x)
	var size := Vector2(width + 22.0, 14.0 + _chest_lines.size() * 19.0)
	var cursor := _canvas.get_local_mouse_position() + Vector2(18, 17)
	var at := Vector2(clampf(cursor.x, 0.0, maxf(_canvas.size.x - size.x, 0.0)), clampf(cursor.y, 0.0, maxf(_canvas.size.y - size.y, 0.0)))
	_canvas.draw_style_box(UITheme.card("card", 6), Rect2(at, size))
	for i in _chest_lines.size():
		_canvas.draw_string(font, at + Vector2(11, 20 + i * 19), _chest_lines[i], HORIZONTAL_ALIGNMENT_LEFT, -1, 14, UITheme.GOLD if i == 0 else UITheme.TEXT)


func _menus_open() -> bool:
	var menus: Node = _player.get_parent().get_node_or_null("Menus")
	return menus != null and menus.is_open()


func _physics_process(delta: float) -> void:
	_check_area_ahead(delta)
	_cave_exit = _hidden_cave_exit()
	_find_incoming_attack()


func _check_area_ahead(delta: float) -> void:
	_area_check_left -= delta
	if _area_check_left > 0.0:
		return
	_area_check_left = 0.25
	if _player.indoors or _player.is_dead() or _menus_open() or _player.velocity.length_squared() < 2500.0:
		return
	var world: World = _player.get_parent().get_node_or_null("World")
	if world == null or world.generator == null:
		return
	var here := world.generator.enemy_level_at(world.world_to_cell(_player.global_position))
	var ahead := _player.global_position + _player.velocity.normalized() * TerrainTiles.TILE_SIZE * 3.0
	var next := world.generator.enemy_level_at(world.world_to_cell(ahead))
	if next - here < maxi(4, roundi(here * 0.18)):
		_warned_area_level = 0
	elif _warned_area_level == 0:
		_warned_area_level = next
		Events.announcement.emit("DANGEROUS AREA AHEAD", "Enemy level %s · here %s" % [WorldGenerator.range_text(WorldGenerator.area_range_of_level(next)), WorldGenerator.range_text(WorldGenerator.area_range_of_level(here))])


func _find_incoming_attack() -> void:
	_incoming = Vector2.INF
	if _player.is_dead() or _menus_open():
		return
	var view := get_viewport().get_visible_rect()
	var canvas_transform := get_viewport().get_canvas_transform()
	var best := 1.4
	for group: String in ["heavy_enemy_shots", "enemies"]:
		for source: Node2D in get_tree().get_nodes_in_group(group):
			if view.has_point(canvas_transform * source.global_position):
				continue
			var seconds: float = source.threat_seconds(_player) if source is EnemyProjectile else source.incoming_charge_seconds(_player.global_position)
			if seconds >= best:
				continue
			var ray := PhysicsRayQueryParameters2D.create(source.global_position, _player.global_position, TerrainTiles.WALL_COLLISION)
			if not _player.get_world_2d().direct_space_state.intersect_ray(ray).is_empty():
				continue
			best = seconds
			_incoming = source.global_position
			_incoming_label = "Incoming shot!" if source is EnemyProjectile else "Incoming charge!"


func _hidden_cave_exit() -> Vector2:
	if not _player.indoors or _player.is_dead() or not GameSettings.quest_arrows:
		return Vector2.INF
	var instances: Instances = _player.get_parent().get_node("Instances")
	var room := instances.room
	if room == null or not is_instance_valid(room.cave_exit):
		return Vector2.INF
	var entry := room.cell_position(room.entry)
	if _player.global_position.distance_to(entry) < 2.0 * TerrainTiles.TILE_SIZE:
		return Vector2.INF
	var at := room.cave_exit.global_position
	var screen := get_viewport().get_canvas_transform() * at
	if not get_viewport().get_visible_rect().has_point(screen):
		return at
	var ray := PhysicsRayQueryParameters2D.create(_player.global_position, entry, TerrainTiles.WALL_COLLISION)
	return at if not _player.get_world_2d().direct_space_state.intersect_ray(ray).is_empty() else Vector2.INF


func _draw_all() -> void:
	if _player == null or _player.is_dead() or _menus_open():
		return
	if GameSettings.quest_arrows:
		if not _player.indoors:
			for target: Array in _targets():
				_draw_arrow(target[0], target[1], target[2])
		elif _cave_exit != Vector2.INF:
			_draw_arrow(_cave_exit, Color("c0d5cc"), "Cave exit", true)
	if not _player.indoors:
		var raids: Raids = _player.get_parent().get_node_or_null("Raids")
		if raids and raids.active and raids.target_position != Vector2.INF:
			_draw_arrow(raids.target_position, Color("f98b62"), raids.target_name)
	if _incoming != Vector2.INF:
		_draw_arrow(_incoming, Enemy.telegraph_color(), _incoming_label, false, false)
	if not _chest_lines.is_empty() and not _player.placing and not TouchControls.active:
		_draw_chest_preview()
	elif GameSettings.enemy_info and _hovered != null and is_instance_valid(_hovered):
		_draw_enemy_card(_hovered)
	if GameSettings.dps_meter:
		_draw_meter()
	if Net.online() and Clans.current:
		var instance := Net.instance_of(Net.my_id())
		var rows := party_rows(Clans.current.my_party(), Clans.current.my_name(), instance, _player.global_position)
		if not rows.is_empty():
			_draw_party(rows)


static func party_rows(party: Dictionary, self_name: String, instance: String, at: Vector2) -> Array[Dictionary]:
	var rows: Array[Dictionary] = []
	for peer: int in Net.roster:
		var who := Net.name_of(peer)
		if who == self_name or not who in party.get("members", []):
			continue
		var state: Dictionary = Net.places.get(peer, {})
		var elsewhere: bool = state.is_empty() or str(state.get("i", "?")) != instance
		var hp := float(state.get("hp", 0.0))
		var maximum := float(state.get("max_hp", 0.0))
		var distance := -1 if elsewhere else roundi(at.distance_to(state["p"]) / TerrainTiles.TILE_SIZE)
		rows.append({"name": who, "elsewhere": elsewhere, "known": not state.is_empty(), "hp": hp, "max_hp": maximum, "distance": distance})
	return rows


func _draw_party(rows: Array[Dictionary]) -> void:
	var font := UITheme.body_bold()
	var at := Vector2(15.0, 217.0)
	var width := 181.0
	_canvas.draw_style_box(UITheme.card("card", 6), Rect2(at, Vector2(width, rows.size() * 38.0 + 8.0)))
	for row in rows:
		var color := UITheme.DIM if row["elsewhere"] else UITheme.TEXT
		var target_name := str(row["name"]).left(19)
		_canvas.draw_string(font, at + Vector2(8, 17), target_name, HORIZONTAL_ALIGNMENT_LEFT, 105, 13, color)
		var where := "Another area" if row["known"] else "Connecting"
		if not row["elsewhere"]:
			where = "%d tiles" % row["distance"]
		_canvas.draw_string(font, at + Vector2(94, 17), where, HORIZONTAL_ALIGNMENT_RIGHT, 79, 11, color)
		var maximum := float(row["max_hp"])
		var fraction := clampf(float(row["hp"]) / maxf(maximum, 1.0), 0.0, 1.0)
		var bar := Rect2(at + Vector2(8, 22), Vector2(width - 16, 9))
		_canvas.draw_rect(bar, Color("332326"))
		_canvas.draw_rect(Rect2(bar.position, Vector2(bar.size.x * fraction, bar.size.y)), Color("866065") if row["elsewhere"] else Color("d85c5b"))
		if maximum > 0.0:
			var label := "%d / %d" % [int(row["hp"]), int(maximum)]
			_canvas.draw_string_outline(font, at + Vector2(38, 31), label, HORIZONTAL_ALIGNMENT_CENTER, 106, 10, 2, Color.BLACK)
			_canvas.draw_string(font, at + Vector2(38, 31), label, HORIZONTAL_ALIGNMENT_CENTER, 106, 10, color)
		at.y += 38.0


## Where the arrows point: [world position, colour, label].
func _targets() -> Array:
	var out: Array = []
	var world: Node = _player.get_parent()
	if MapMenu.waypoint != null:
		out.append([MapMenu.waypoint, UITheme.ON_WORLD_GOLD, "Waypoint"])
	var pinned := MapMenu.tracked_pin()
	if pinned >= 0:
		var pin: Dictionary = MapMenu.pins[pinned]
		var spot := (Vector2(float(pin["tile"][0]), float(pin["tile"][1])) + Vector2(0.5, 0.5)) * TerrainTiles.TILE_SIZE
		var note := str(pin.get("note", ""))
		out.append([spot, MapMenu.PIN_STYLES[int(pin["style"])][1], str(pin["name"]) + ("  (%s)" % note if note != "" else "")])
	if MapMenu.last_death != null:
		var grave := DeathGrave.current()
		var label := "Your grave  ·  " + DeathGrave.countdown(grave[1]) if not grave.is_empty() and (grave[0] as Vector2).distance_to(MapMenu.last_death) < 64.0 else "Where you fell"
		out.append([MapMenu.last_death, Color("ece4d2"), label])
	var bounties: Node = world.get_node_or_null("Bounties")
	if bounties:
		for bounty: Dictionary in bounties.active:
			out.append([(Vector2(bounties.cell_of(bounty)) + Vector2(0.5, 0.5)) * TerrainTiles.TILE_SIZE, Color("e0524a"), str(bounty.get("name", "Bounty"))])
	var gates: Gates = world.get_node_or_null("Gates")
	if gates:
		for gate: Dictionary in gates.gates:
			if not gate["broken"]:
				out.append([(Vector2(gate["cell"][0], gate["cell"][1]) + Vector2(0.5, 0.5)) * TerrainTiles.TILE_SIZE, Color("e0303a") if gate["red"] else Gates.RANKS[gate["rank"]]["color"], "%s-Gate" % gate["rank"]])
		if gates.chapel_cell != Vector2i.MAX:
			out.append([(Vector2(gates.chapel_cell) + Vector2(0.5, 0.5)) * TerrainTiles.TILE_SIZE, Color("e8bc4a"), "Crimson gate"])
	var hunts: Node = world.get_node_or_null("TreasureMaps")
	if hunts:
		for spot: Dictionary in hunts.spots:
			out.append([(Vector2(hunts.cell_of(spot)) + Vector2(0.5, 0.5)) * TerrainTiles.TILE_SIZE, Color("e8b85a"), "Treasure"])
	return out


## An arrow at the edge of the screen pointing toward a place off it, with
## its name and distance; nothing when the place is in view.
func _draw_arrow(target: Vector2, color: Color, label: String, obstructed: bool = false, show_distance: bool = true) -> void:
	var view := _canvas.size
	var screen := _player.get_viewport().get_canvas_transform() * target
	var inner := Rect2(Vector2(EDGE, EDGE_TOP), view - Vector2(EDGE * 2.0, EDGE_TOP + EDGE_BOTTOM))
	if not obstructed and inner.has_point(screen):
		return
	var middle := inner.get_center()
	var way := screen - middle
	if way.length() < 1.0:
		return
	var reach := minf(absf((inner.size.x / 2.0) / way.x) if way.x != 0.0 else INF, absf((inner.size.y / 2.0) / way.y) if way.y != 0.0 else INF)
	var at := (middle + way * reach).round()
	var dir := way.normalized()
	var side := dir.orthogonal()
	# A chevron with a dark edge, bobbing a little toward where it points.
	var bob := dir * (2.0 + 2.0 * sin(Time.get_ticks_msec() / 220.0))
	var tip := at + dir * 12.0 + bob
	var shape := PackedVector2Array([tip, at - dir * 4.0 + side * 10.0 + bob, at + dir * 1.0 + bob, at - dir * 4.0 - side * 10.0 + bob])
	var outline := PackedVector2Array([tip + dir * 3.0, at - dir * 6.0 + side * 13.0 + bob, at + dir * 0.0 + bob, at - dir * 6.0 - side * 13.0 + bob])
	_canvas.draw_colored_polygon(outline, Color(0.037, 0.028, 0.021, 0.85))
	_canvas.draw_colored_polygon(shape, color)
	var tiles := roundi(_player.global_position.distance_to(target) / TerrainTiles.TILE_SIZE)
	var font := UITheme.body_bold()
	var words := "%s  %d" % [label, tiles] if show_distance else label
	var width := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x
	var text_at := at - dir * 26.0 - Vector2(width / 2.0, -4.0)
	text_at.x = clampf(text_at.x, 6.0, view.x - width - 6.0)
	text_at.y = clampf(text_at.y, 16.0, view.y - 6.0)
	_canvas.draw_string_outline(font, text_at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, 4, Color(0, 0, 0, 0.9))
	_canvas.draw_string(font, text_at, words, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, color)


func _monster_under_mouse() -> Variant:
	if not GameSettings.enemy_info or _player.is_dead():
		return null
	var mouse := _player.get_global_mouse_position()
	var best: Variant = null
	var best_distance := INF
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy == null or enemy.state == Enemy.State.DEAD:
			continue
		var body := enemy.global_position + Vector2(0, -enemy.body_radius)
		var distance := body.distance_to(mouse)
		if distance < enemy.body_radius + 12.0 and distance < best_distance:
			best_distance = distance
			best = enemy
	return best


## The card for a monster under the mouse.
func _draw_enemy_card(enemy: Enemy) -> void:
	var lines: Array = []
	var rank_title: String = Enemy.RANK_DATA[enemy.rank]["title"]
	lines.append([("Lv %d %s%s" % [enemy.level, rank_title, enemy.display_name]).strip_edges(), UITheme.ON_WORLD_HEADING, 16])
	lines.append(["Health %s / %s" % [InventoryMenu._thousands(roundi(enemy.health.current)), InventoryMenu._thousands(roundi(enemy.health.max_health))], UITheme.ON_WORLD, 14])
	if enemy.shield > 0.0:
		lines.append(["Ward %d" % roundi(enemy.shield), Color(0.6, 0.85, 1.0), 14])
	if enemy.faction != "":
		var data: Dictionary = Factions.LIST[enemy.faction]
		var expects := "  ·  expects %s" % Factions.BELIEF[enemy.expected] if enemy.expected != "" else ""
		lines.append([str(data["name"]) + expects, data["color"], 14])
	var weak: PackedStringArray = []
	var hardy: PackedStringArray = []
	for element: String in Elements.LIST:
		var factor := Elements.multiplier(enemy.enemy_id, element)
		if factor > 1.0:
			weak.append(element.capitalize())
		elif factor < 1.0:
			hardy.append(element.capitalize())
	for ward: String in enemy.wards:
		if float(enemy.wards[ward]) > 0.0:
			hardy.append("%s (warded)" % ward.capitalize())
	if not weak.is_empty():
		lines.append(["Weak to " + ", ".join(weak), UITheme.ON_WORLD_GOOD, 14])
	if not hardy.is_empty():
		lines.append(["Resists " + ", ".join(hardy), Color(0.9, 0.7, 0.45), 14])
	var traits: PackedStringArray = []
	for id: String in enemy._traits:
		if EnemyDB.TRAITS.has(id) and not id.capitalize() in traits:
			traits.append(id.capitalize())
	if not traits.is_empty():
		lines.append([", ".join(traits), UITheme.ON_WORLD_DIM, 13])
	var font := UITheme.body_bold()
	var width := 0.0
	for line: Array in lines:
		width = maxf(width, font.get_string_size(line[0], HORIZONTAL_ALIGNMENT_LEFT, -1, line[2]).x)
	var height := 10.0 + lines.size() * 19.0
	var mouse := _canvas.get_local_mouse_position()
	var box := Rect2(mouse + Vector2(18, 14), Vector2(width + 20.0, height))
	box.position.x = minf(box.position.x, _canvas.size.x - box.size.x - 6.0)
	box.position.y = minf(box.position.y, _canvas.size.y - box.size.y - 6.0)
	_canvas.draw_style_box(UITheme.tooltip_box(), box)
	var y := box.position.y + 20.0
	for line: Array in lines:
		_canvas.draw_string(font, Vector2(box.position.x + 10.0, y), line[0], HORIZONTAL_ALIGNMENT_LEFT, -1, line[2], line[1])
		y += 19.0


## Damage per second over the last few seconds, and the best yet.
func _draw_meter() -> void:
	if _hits.is_empty():
		return
	var total := 0.0
	for hit: Array in _hits:
		total += float(hit[1])
	var span := clampf(Time.get_ticks_msec() / 1000.0 - float(_hits[0][0]), 1.0, WINDOW)
	var dps := total / span
	_peak = maxf(_peak, dps)
	var font := UITheme.body_bold()
	var words := "DPS %s   best %s" % [InventoryMenu._thousands(roundi(dps)), InventoryMenu._thousands(roundi(_peak))]
	var width := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x
	# Above the pickup feed (bottom right), never over it.
	var feed_top := _canvas.size.y - PickupFeed.bottom_margin() - PickupFeed.LINES * PickupFeed.LINE_HEIGHT
	var box := Rect2(Vector2(_canvas.size.x - width - 34.0, feed_top - 40.0), Vector2(width + 20.0, 28.0))
	_canvas.draw_style_box(UITheme.tooltip_box(), box)
	_canvas.draw_string(font, box.position + Vector2(10, 19), words, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, UITheme.ON_WORLD_GOLD)
