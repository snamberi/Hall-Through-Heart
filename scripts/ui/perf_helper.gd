class_name PerfHelper
extends CanvasLayer
## Lighter graphics, offered once: when the game keeps running slowly while
## playing (fewer than 30 frames a second over a stretch of real play), a
## small card offers the next lighter graphics preset, which also loads less
## of the world round you. "Keep as it is" leaves everything alone. Either
## way it is never offered again (Settings > Graphics changes it any time).

## Frames a second under which the game counts as running slowly.
const SLOW_FPS := 30.0
## Seconds of play measured at a time.
const WINDOW := 20.0
## Seconds after a world loads before anything is measured (the first
## moments load the land round you and are always slower).
const SETTLE := 25.0
## The next lighter preset for each.
## (Settings of the player's own, "custom", are left to them.)
const LIGHTER := {"ultra": "high", "high": "normal", "normal": "low"}

var _wait := SETTLE
var _frames := 0
var _seconds := 0.0
var _panel: PanelContainer
## The card is on the screen.
static var showing := false


func _ready() -> void:
	layer = 62
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_process(not GameSettings.perf_offer_seen and DisplayServer.get_name() != "headless")


func _process(delta: float) -> void:
	if _panel != null:
		return
	if not _measuring():
		# A menu, a pause, a cinematic or the game speed: start again.
		_frames = 0
		_seconds = 0.0
		return
	# Real time, whatever the game speed.
	var real := delta / maxf(Engine.time_scale, 0.001)
	if _wait > 0.0:
		_wait -= real
		return
	_frames += 1
	_seconds += real
	if _seconds < WINDOW:
		return
	var fps := _frames / _seconds
	_frames = 0
	_seconds = 0.0
	if fps < SLOW_FPS and lighter_preset() != "":
		_show(fps)


## Whether this moment counts: playing, in the window, nothing open.
func _measuring() -> bool:
	if get_tree().paused or not is_equal_approx(Engine.time_scale, 1.0) or WhatsNew.showing or DevLab.open_now:
		return false
	if not DisplayServer.window_is_focused():
		return false
	# A frame cap of its own under 30 is the player's choice.
	return Engine.max_fps == 0 or Engine.max_fps >= SLOW_FPS


## The preset that would be offered, or "" at the lightest already.
static func lighter_preset() -> String:
	return LIGHTER.get(GameSettings.graphics_preset, "")


func _show(fps: float) -> void:
	showing = true
	var preset := lighter_preset()
	_panel = PanelContainer.new()
	_panel.add_theme_stylebox_override("panel", UITheme.card("card_selected", 14))
	_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_panel)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	_panel.add_child(box)
	var title := UITheme.heading("RUNNING SLOWLY", 22)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	box.add_child(title)
	box.add_child(UITheme.paragraph("The game has been running at about %d frames a second. The %s graphics preset draws less and loads less of the world round you, which should make it smoother." % [roundi(fps), preset.capitalize()], 400.0, 14, UITheme.TEXT))
	box.add_child(UITheme.label("You can change it any time in Settings > Graphics.", 12, UITheme.DIM))
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 10)
	box.add_child(row)
	var use := UITheme.primary_button("Use %s" % preset.capitalize(), func() -> void: _answer(true), 150.0)
	row.add_child(use)
	row.add_child(UITheme.button("Keep as it is", func() -> void: _answer(false), 150.0))
	use.grab_focus.call_deferred()
	_panel.reset_size()
	var screen := _panel.get_viewport_rect().size
	_panel.position = Vector2(roundf((screen.x - _panel.size.x) / 2.0), 90.0)


## Lighter graphics, or not; never offered again either way.
func _answer(lighter: bool) -> void:
	var preset := lighter_preset()
	GameSettings.set_value("perf_offer_seen", true)
	if lighter and preset != "":
		GameSettings.apply_preset(preset)
		Events.announcement.emit("GRAPHICS", "%s graphics on. Settings > Graphics changes them back." % preset.capitalize())
	showing = false
	if _panel:
		_panel.queue_free()
		_panel = null
	set_process(false)


func _exit_tree() -> void:
	showing = false


## Esc, or B on a gamepad, keeps things as they are.
func _input(event: InputEvent) -> void:
	if _panel == null:
		return
	var pad_close: bool = event is InputEventJoypadButton and event.pressed and (event as InputEventJoypadButton).button_index == JOY_BUTTON_B
	var key_close: bool = event is InputEventKey and event.pressed and not event.echo and (event as InputEventKey).keycode == KEY_ESCAPE
	if pad_close or key_close:
		_answer(false)
		get_viewport().set_input_as_handled()
