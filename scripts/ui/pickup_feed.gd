class_name PickupFeed
extends Control
## What you just picked up, as a short column of lines on the right above
## the hotbar. Picking up more of the same thing while its line is showing
## adds to it ("+12 Oak Wood") rather than adding a new line, so gathering
## a pile reads as one message. Lines fade after a few seconds.

const LINES := 6
const SHOW_FOR := 3.2
const FADE := 0.8
const LINE_HEIGHT := 22.0

signal quest_requested(id: String)

## Each line: {"key", "name", "count", "color", "age"}.
var _lines: Array[Dictionary] = []
var _quest_button: Button
var _quest_id := ""


func _ready() -> void:
	theme = UITheme.get_theme()
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	anchor_left = 1.0
	anchor_right = 1.0
	anchor_top = 1.0
	anchor_bottom = 1.0
	offset_left = -300.0
	offset_right = -20.0
	_place_feed()
	Events.pickup_noted.connect(note)
	_quest_button = UITheme.button("", func() -> void: quest_requested.emit(_quest_id), 0.0)
	_quest_button.name = "QuestUpdate"
	_quest_button.focus_mode = Control.FOCUS_CLICK
	_quest_button.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	UITheme.font_size(_quest_button, 14)
	add_child(_quest_button)
	_quest_button.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_quest_button.offset_top = -34.0
	_quest_button.offset_bottom = 0.0
	_quest_button.mouse_entered.connect(func() -> void: HudMenuButton.hovered = true)
	_quest_button.mouse_exited.connect(func() -> void: HudMenuButton.hovered = false)
	_quest_button.hide()


func note_quest(id: String, summary: String) -> void:
	_quest_id = id
	_quest_button.text = "Quest · %s  ›" % summary
	_quest_button.tooltip_text = "%s\nOpen %s in the Quest Book" % [summary, QuestBookDB.find(id).get("title", "this quest")]
	_quest_button.show()
	queue_redraw()


func clear_quest() -> void:
	_quest_id = ""
	_quest_button.hide()
	queue_redraw()


## On touchscreens the attack and ability buttons occupy the lower right.
static func bottom_margin() -> float:
	return 296.0 if TouchControls.active else 120.0


func _place_feed() -> void:
	var bottom := -bottom_margin()
	if offset_bottom != bottom:
		offset_top = bottom - LINES * LINE_HEIGHT
		offset_bottom = bottom


## Adds `count` of something to the feed, merging with a showing line.
func note(item_name: String, count: int, color: Color) -> void:
	for line: Dictionary in _lines:
		if line["key"] == item_name and float(line["age"]) < SHOW_FOR:
			line["count"] = int(line["count"]) + count
			line["total"] = _carried(item_name)
			line["age"] = 0.0
			line["bump"] = 0.25
			queue_redraw()
			return
	_lines.append({"key": item_name, "name": item_name, "count": count, "color": color, "age": 0.0, "bump": 0.25, "total": _carried(item_name)})
	while _lines.size() > LINES:
		_lines.pop_front()
	queue_redraw()


## How many of a thing (by its shown name) the player carries in all.
func _carried(item_name: String) -> int:
	if not is_inside_tree():
		return 0
	var player := get_tree().get_first_node_in_group("player") as Player
	if player == null or player.inventory == null:
		return 0
	var total := 0
	for item in player.inventory.items:
		if item and item.is_stackable() and item.display_name() == item_name:
			total += item.count
	return total


func _process(delta: float) -> void:
	_place_feed()
	if _lines.is_empty():
		return
	for line: Dictionary in _lines:
		line["age"] = float(line["age"]) + delta
		line["bump"] = maxf(float(line["bump"]) - delta, 0.0)
	_lines = _lines.filter(func(line: Dictionary) -> bool: return float(line["age"]) < SHOW_FOR + FADE)
	queue_redraw()


func _draw() -> void:
	var font := UITheme.body_bold()
	var quest_rows := 2 if _quest_button.visible else 0
	var count := mini(_lines.size(), LINES - quest_rows)
	for index in count:
		var line: Dictionary = _lines[_lines.size() - count + index]
		var fade := clampf(1.0 - (float(line["age"]) - SHOW_FOR) / FADE, 0.0, 1.0)
		var words := ("+%s  %s" % [InventoryMenu._thousands(int(line["count"])), line["name"]]) if int(line["count"]) > 0 else str(line["name"])
		# How many you carry now, for stacks of more than the pickup.
		if int(line.get("total", 0)) > int(line["count"]):
			words += "  (%s)" % InventoryMenu._thousands(int(line["total"]))
		var font_size := 15 + (2 if float(line["bump"]) > 0.0 else 0)
		var width := font.get_string_size(words, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
		var y := size.y - (count - index - 1 + quest_rows) * LINE_HEIGHT - 6.0
		var x := size.x - width - 6.0
		draw_rect(Rect2(x - 6.0, y - 16.0, width + 12.0, 20.0), Color(0.03, 0.04, 0.07, 0.6 * fade))
		var color: Color = line["color"]
		draw_string_outline(font, Vector2(x, y), words, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, 4, Color(0, 0, 0, 0.85 * fade))
		draw_string(font, Vector2(x, y), words, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, Color(color, fade))
