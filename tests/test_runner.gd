extends Node
## Runs every test in res://tests/: each file named test_*.gd holds
## functions named test_* that take a TestContext. Prints a line per test
## and a summary, then quits with exit code 1 if anything failed.
##
## Run it from the editor by opening tests/run_tests.tscn and pressing F6,
## or from a terminal in the project folder:
##     godot --headless --path . res://tests/run_tests.tscn
## (with TESTS_ONLY=world in the environment to run just test_world.gd).
##
## Tests that need the running game ask for it with `await t.game()`: the
## main scene is loaded once, on a throwaway save file, so a real save is
## never touched.

const FOLDER := "res://tests/"
const TEST_SAVE := "user://tests_save.json"


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	# Tests change settings to try them; none of that may reach the
	# player's own settings file, and touch play is only on when a test
	# turns it on.
	GameSettings.path = "user://tests_settings.json"
	GameSettings.touch_controls = "auto"
	# The suites test features, not when they open: everything is open for
	# them (the progression tests close it again for themselves).
	Unlocks.everything_open = true
	# The look round the screen would pause the test games.
	ScreenTour.auto_start = false
	var t := TestContext.new()
	t.tree = get_tree()
	var files := Array(DirAccess.get_files_at(FOLDER)).filter(func(f: String) -> bool:
		return f.begins_with("test_") and f.ends_with(".gd") and f != "test_runner.gd" and f != "test_context.gd")
	files.sort()
	# TESTS_ONLY=stories runs only the files whose names hold that word.
	var only := OS.get_environment("TESTS_ONLY")
	if only != "":
		files = files.filter(func(f: String) -> bool: return f.contains(only))
	var passed := 0
	var failed := 0
	var started := Time.get_ticks_msec()
	for file: String in files:
		var script: GDScript = load(FOLDER + file)
		# A file that does not parse loads, but cannot be made: count it as
		# failed and go on, rather than stopping the whole run.
		if script == null or not script.can_instantiate():
			print("FAIL  %s  (did not load)" % file)
			failed += 1
			continue
		var suite: Object = script.new()
		for method in script.get_script_method_list():
			var test_name: String = method["name"]
			if not test_name.begins_with("test_"):
				continue
			var label := "%s.%s" % [file.get_basename(), test_name]
			_fresh_start()
			_watch(label)
			t.begin()
			# Each test starts from the same world: a test that ended in the
			# middle of a slow-motion moment, a pause or with features closed
			# must not slow or block the next one.
			Engine.time_scale = 1.0
			get_tree().paused = false
			Unlocks.everything_open = true
			await suite.call(test_name, t)
			_watching = ""
			if t.failures.is_empty():
				passed += 1
				print("pass  %s  (%d checks)" % [label, t.checks])
			else:
				failed += 1
				print("FAIL  %s" % label)
				for message: String in t.failures:
					print("        - " + message)
	t.close_game()
	print("")
	print("%d passed, %d failed in %.1fs" % [passed, failed, (Time.get_ticks_msec() - started) / 1000.0])
	get_tree().quit(1 if failed > 0 else 0)


## What one test leaves behind in the engine's shared state (a pause, slowed
## time, a held key) is cleared before the next, so tests do not depend on
## the order they run in.
func _fresh_start() -> void:
	get_tree().paused = false
	Engine.time_scale = 1.0
	Player.time_held = false
	for action: StringName in InputMap.get_actions():
		if Input.is_action_pressed(action):
			Input.action_release(action)


## A test that never finishes (waiting on a timer that cannot fire) fails
## the run after a few minutes instead of hanging it.
const TEST_LIMIT := 180.0
var _watching := ""
var _watch_serial := 0


func _watch(label: String) -> void:
	_watching = label
	_watch_serial += 1
	var serial := _watch_serial
	get_tree().create_timer(TEST_LIMIT, true, false, true).timeout.connect(func() -> void:
		if _watching == label and serial == _watch_serial:
			print("FAIL  %s  (still running after %d seconds)" % [label, int(TEST_LIMIT)])
			get_tree().quit(1))
