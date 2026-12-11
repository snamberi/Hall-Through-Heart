class_name HudMenuButton
extends Control
## The row of buttons under the HUD's top-left block: Menu (with a badge
## counting everything that waits inside: points to spend, a class to
## choose), then the bag, the quest book and the map, each with its key on
## a little cap underneath. Click one to open it.

## True while the mouse is over any clickable piece of the HUD, so a click
## there is not also a sword swing.
static var hovered := false
## What waits in the menu, in words: shown when the button is pointed at.
static var waiting_note := ""

const MENU := Rect2(0, 0, 106, 38)
const QUICK_SIZE := Vector2(40, 38)
const QUICK_GAP := 7.0
const CAP := Vector2(22, 17)
const CAP_GAP := 2.0
## The quick buttons: screen, its key's action, and what it is.
const QUICK := [
	["inventory", "open_inventory", "Inventory"],
	["journal", "open_quests", "Quest book"],
	["map", "open_map", "Map"],
]

var _player: Player
var _over := -2
var _waiting := 0
var _check := 0.0
var _button := UITheme._frame("hud_button", 10, 0)
var _button_lit := UITheme._frame("hud_button_hover", 10, 0)
var _cap := UITheme._frame("key_cap", 6, 0)


func setup(player: Player) -> void:
	_player = player
	custom_minimum_size = Vector2(_zone(QUICK.size() - 1).end.x + 4.0, MENU.size.y + CAP_GAP + CAP.y)
	size = custom_minimum_size
	mouse_filter = Control.MOUSE_FILTER_STOP
	mouse_exited.connect(func() -> void:
		_over = -2
		hovered = false
		queue_redraw()
	)
	tree_exited.connect(func() -> void: hovered = false)


## The button at `index`: -1 is Menu, 0.. the quick buttons.
func _zone(index: int) -> Rect2:
	if index < 0:
		return MENU
	return Rect2(Vector2(MENU.end.x + QUICK_GAP + index * (QUICK_SIZE.x + QUICK_GAP), 0), QUICK_SIZE)


func _zone_at(at: Vector2) -> int:
	for index in range(-1, QUICK.size()):
		if _zone(index).has_point(at):
			return index
	return -2


func _get_tooltip(at: Vector2) -> String:
	var index := _zone_at(at)
	if index == -1:
		return "Open the menu: inventory, quests, map and everything else" + ("\n" + waiting_note if waiting_note != "" else "")
	if index >= 0:
		return "%s (%s)" % [QUICK[index][2], _key(QUICK[index][1])]
	return ""


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		var index := _zone_at((event as InputEventMouseMotion).position)
		if index != _over:
			_over = index
			hovered = index != -2
			if index != -2:
				Audio.play("ui_hover", -16.0, 0.03)
			queue_redraw()
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var index := _zone_at((event as InputEventMouseButton).position)
		if index == -2:
			return
		Audio.play("ui_click", -10.0, 0.05)
		Events.screen_requested.emit("wheel" if index == -1 else str(QUICK[index][0]))
		accept_event()


func _process(delta: float) -> void:
	_check -= delta
	if _check <= 0.0:
		_check = 0.4
		var menus: Node = _player.get_parent().get_node_or_null("Menus") if _player else null
		_waiting = menus.badge_total() if menus else 0
		queue_redraw()
	# The badge pulses while something waits.
	if _waiting > 0 and Engine.get_process_frames() % 3 == 0:
		queue_redraw()


func _key(action: String) -> String:
	return GameSettings.describe(action).split(" / ")[0]


func _draw() -> void:
	var font := UITheme.body_bold()
	var ink := Color(0.08, 0.03, 0.02, 0.9)
	# Menu: three bars, the word, and its key below.
	draw_style_box(_button_lit if _over == -1 else _button, MENU)
	for k in 3:
		draw_rect(Rect2(13.0, 12.0 + k * 6.0, 18.0, 3.0), Color("2a1606"))
		draw_rect(Rect2(12.0, 11.0 + k * 6.0, 18.0, 3.0), UITheme.HEADING)
	draw_string_outline(font, Vector2(37.0, 25.0), "Menu", HORIZONTAL_ALIGNMENT_LEFT, -1, UITheme.px(19), 4, ink)
	draw_string(font, Vector2(37.0, 25.0), "Menu", HORIZONTAL_ALIGNMENT_LEFT, -1, UITheme.px(19), UITheme.HEADING)
	_draw_cap(MENU, _key("toggle_menu"), font)
	for index in QUICK.size():
		var zone := _zone(index)
		draw_style_box(_button_lit if _over == index else _button, zone)
		var picture := MenuIcons.icon(str(QUICK[index][0]))
		if picture:
			draw_texture_rect(picture, Rect2(zone.get_center() - Vector2(14, 14), Vector2(28, 28)), false)
		_draw_cap(zone, _key(QUICK[index][1]), font)
	if _waiting > 0:
		var at := Vector2(MENU.end.x - 4.0, 8.0)
		var pulse := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 220.0)
		draw_circle(at, 11.0 + pulse * 3.0, Color(0.95, 0.3, 0.25, 0.3))
		draw_circle(at, 10.0, Color(0.78, 0.16, 0.16))
		draw_arc(at, 10.0, 0.0, TAU, 20, Color(1.0, 0.85, 0.6), 1.5)
		draw_string_outline(UITheme.bold(), at + Vector2(-10.0, 5.0), str(mini(_waiting, 99)), HORIZONTAL_ALIGNMENT_CENTER, 20.0, 13, 3, ink)
		draw_string(UITheme.bold(), at + Vector2(-10.0, 5.0), str(mini(_waiting, 99)), HORIZONTAL_ALIGNMENT_CENTER, 20.0, 13, Color.WHITE)


## A key's name on a little cap centred under a button.
func _draw_cap(under: Rect2, key: String, font: Font) -> void:
	var width := maxf(CAP.x, font.get_string_size(key, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x + 12.0)
	var cap := Rect2(Vector2(roundf(under.get_center().x - width / 2.0), under.end.y + CAP_GAP), Vector2(width, CAP.y))
	draw_style_box(_cap, cap)
	draw_string(font, cap.position + Vector2(0, 13.0), key, HORIZONTAL_ALIGNMENT_CENTER, cap.size.x, 13, UITheme.HEADING)
