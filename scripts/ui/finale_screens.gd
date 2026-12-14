class_name FinaleScreens
extends CanvasLayer
## The screens at the end of the story (HeartChamber): the choice over the
## still Heart, and the credits that roll after the ending. Both pause the
## game while they are up and return once they are done.

signal finished(answer: String)

## [role, name]; a line with no name shows its role alone, large.
const CREDITS := [
	["Hall Through Heart", ""],
	["Built with", "Godot Engine"],
	["Type set in", "Alegreya"],
	["And you", "who walked all the way down"],
]
## Seconds each credit is up.
const CREDIT_SECONDS := 2.6

var _box: VBoxContainer
var _skipped := false


## Asks which ending: "restart" for `restart_text`, "take" for `take_text`.
static func choose(parent: Node, restart_text: String, take_text: String) -> String:
	var screen := FinaleScreens.new()
	parent.add_child(screen)
	screen._dim(0.55)
	screen._line("THE HEART IS STILL", 34, UITheme.GOLD)
	screen._line("It could beat again, as it did before the long night. Or something new could beat in its place.", UITheme.BODY, UITheme.TEXT)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 24)
	row.add_child(UITheme.primary_button(restart_text, func() -> void: screen.finished.emit("restart"), 220.0))
	row.add_child(UITheme.primary_button(take_text, func() -> void: screen.finished.emit("take"), 220.0))
	screen._box.add_child(row)
	screen._line("Either way, your world goes on: nothing is reset.", 14, UITheme.TEXT.darkened(0.25))
	UITheme.apply(screen)
	var answer: String = await screen.finished
	screen._close()
	return answer


## Rolls the credits under the ending's `title`; returns when they are done
## (any key or click skips to the end).
static func roll_credits(parent: Node, title: String) -> void:
	var screen := FinaleScreens.new()
	parent.add_child(screen)
	screen._dim(1.0)
	var heading := screen._line(title.to_upper(), 30, UITheme.GOLD)
	var role := screen._line("", 16, UITheme.TEXT.darkened(0.2))
	var who := screen._line("", 26, UITheme.TEXT)
	UITheme.apply(screen)
	screen.set_process_unhandled_input(true)
	await screen._hold(3.0)
	heading.visible = false
	for credit: Array in CREDITS:
		if screen._skipped:
			break
		role.text = str(credit[0]) if str(credit[1]) != "" else ""
		who.text = str(credit[1]) if str(credit[1]) != "" else str(credit[0])
		await screen._hold(CREDIT_SECONDS)
	role.text = ""
	who.text = "Thank you for playing."
	await screen._hold(2.5)
	screen._close()


func _init() -> void:
	layer = 120
	process_mode = Node.PROCESS_MODE_ALWAYS


func _ready() -> void:
	get_tree().paused = true
	set_process_unhandled_input(false)


func _unhandled_input(event: InputEvent) -> void:
	if (event is InputEventKey or event is InputEventMouseButton) and event.is_pressed():
		_skipped = true


func _dim(alpha: float) -> void:
	var back := ColorRect.new()
	back.color = Color(0.0, 0.0, 0.0, alpha)
	back.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(back)
	var centre := CenterContainer.new()
	centre.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(centre)
	_box = VBoxContainer.new()
	_box.alignment = BoxContainer.ALIGNMENT_CENTER
	_box.add_theme_constant_override("separation", 18)
	_box.custom_minimum_size = Vector2(620, 0)
	centre.add_child(_box)


func _line(text: String, size: int, colour: Color) -> Label:
	var label := UITheme.label(text, size, colour)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.custom_minimum_size.x = 620
	_box.add_child(label)
	return label


## Waits `seconds` of real time, or less once skipped.
func _hold(seconds: float) -> void:
	var left := seconds
	while left > 0.0 and not _skipped:
		await get_tree().create_timer(0.1, true, false, true).timeout
		left -= 0.1


func _close() -> void:
	get_tree().paused = false
	queue_free()
