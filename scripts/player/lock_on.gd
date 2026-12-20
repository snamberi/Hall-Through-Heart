class_name LockOn
extends Node2D
## Lock-on: a key that fixes your aim on a boss or an elite foe (Elites,
## Champions, Ancients and bosses; plain foes are left to the mouse or the
## stick). While locked, every swing, shot and ability aims at the target
## and a gold reticle sits round it.
##
## Keyboard: the Lock-on key (Alt by default) locks the strongest foe near
## the pointer, and pressing it again lets go. Alt acts when it is let go
## alone, so Alt-Tab and other shortcuts leave the lock be.
## Gamepad: hold the right stick in for a moment to lock or let go (a quick
## tap still switches ability set), and flick the right stick to move the
## lock to another foe that way.
## The lock lets go by itself when the target dies, or gets too far away.

## How far a foe may be to lock on, and how far it may get before it slips.
const REACH := 460.0
const SLIP := 640.0
## Seconds the right stick must be held in to lock on with a gamepad.
const PAD_HOLD := 0.4
const PAD_BUTTON := JOY_BUTTON_RIGHT_STICK

var target: Node2D = null
var _player: Player
var _pad_held := 0.0
var _pad_fired := false
var _stick_ready := true
var _time := 0.0


func setup(player: Player) -> void:
	_player = player
	top_level = true
	z_as_relative = false
	z_index = 200


## Whether a node can be locked: a living Elite or stronger foe.
static func can_lock(node: Node) -> bool:
	if not (node is Enemy) or not is_instance_valid(node):
		return false
	var enemy := node as Enemy
	if enemy.state == Enemy.State.DEAD or enemy.health == null or enemy.health.is_dead():
		return false
	return enemy.rank >= Enemy.Rank.ELITE or enemy.is_in_group("bosses")


func is_locked() -> bool:
	return target != null and is_instance_valid(target) and can_lock(target)


## Toggles the lock: lets go if locked, else picks the best foe in reach.
func toggle() -> void:
	if is_locked():
		release()
		return
	var best := _pick(_player.pointer(), null)
	if best == null:
		DamageNumber.spawn_text(_player.get_parent(), _player.global_position + Vector2(0, -50), "No boss or elite close enough to lock on", UITheme.BAD, 13)
		return
	_lock(best)


func release() -> void:
	target = null
	queue_redraw()


func _lock(node: Node2D) -> void:
	target = node
	_time = 0.0
	queue_redraw()


## The lockable foe in reach nearest `toward` (the pointer), skipping `skip`;
## with `direction` set, only foes that way from the current target count.
func _pick(toward: Vector2, skip: Node, direction: Vector2 = Vector2.ZERO) -> Node2D:
	var best: Node2D = null
	var best_score := INF
	var from: Vector2 = (skip as Node2D).global_position if skip is Node2D else _player.global_position
	for node in get_tree().get_nodes_in_group("enemies"):
		if node == skip or not can_lock(node):
			continue
		var foe := node as Node2D
		if foe.global_position.distance_to(_player.global_position) > REACH:
			continue
		var score := foe.global_position.distance_to(toward)
		if direction != Vector2.ZERO:
			var offset := foe.global_position - from
			if offset.length() < 1.0 or offset.normalized().dot(direction) < 0.35:
				continue
			score = offset.length() * (2.0 - offset.normalized().dot(direction))
		if score < best_score:
			best_score = score
			best = foe
	return best


func _process(delta: float) -> void:
	if _player == null:
		return
	_time += delta
	if target != null and (not is_locked() or _player.is_dead() or target.global_position.distance_to(_player.global_position) > SLIP):
		release()
	if GameSettings.using_pad:
		_pad_input(delta)
	if target != null:
		global_position = target.global_position
		queue_redraw()


## The lock-on key held as a modifier (Alt by default) waits to be let go
## alone: Alt-Tab, Alt-Enter or any other key with it leaves the lock be.
var _key_armed := false
const MODIFIER_KEYS: Array[Key] = [KEY_ALT, KEY_CTRL, KEY_SHIFT, KEY_META]


func _free() -> bool:
	return _player != null and not _player.is_dead() and not _player.get_viewport().gui_get_focus_owner() is LineEdit


func _input(event: InputEvent) -> void:
	if _player == null or not InputMap.has_action("lock_on") or event is InputEventJoypadButton or event is InputEventJoypadMotion:
		return
	if event.is_action_pressed("lock_on") and not event.is_echo():
		var key := event as InputEventKey
		if key and (key.keycode in MODIFIER_KEYS or key.physical_keycode in MODIFIER_KEYS):
			_key_armed = true
		elif _free():
			toggle()
	elif event.is_action_released("lock_on"):
		if _key_armed and _free():
			toggle()
		_key_armed = false
	elif _key_armed and event.is_pressed() and not event.is_echo() and (event is InputEventKey or event is InputEventMouseButton):
		# Another key with it: a shortcut, not a lock.
		_key_armed = false


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		_key_armed = false


func _pad_input(delta: float) -> void:
	if Input.is_joy_button_pressed(0, PAD_BUTTON):
		_pad_held += delta
		if _pad_held >= PAD_HOLD and not _pad_fired:
			_pad_fired = true
			toggle()
	elif _pad_held > 0.0:
		# A quick tap is still the ability-set switch (AbilityUser leaves R3 to us).
		if not _pad_fired and _player.state == Player.State.MOVE and not _player.is_dead():
			_player.abilities.switch_set()
		_pad_held = 0.0
		_pad_fired = false
	# A flick of the right stick moves the lock to the next foe that way.
	if is_locked():
		var stick := Vector2(Input.get_joy_axis(0, JOY_AXIS_RIGHT_X), Input.get_joy_axis(0, JOY_AXIS_RIGHT_Y))
		if stick.length() > 0.8 and _stick_ready:
			_stick_ready = false
			var next := _pick(target.global_position + stick.normalized() * 200.0, target, stick.normalized())
			if next != null:
				_lock(next)
		elif stick.length() < 0.4:
			_stick_ready = true


func _draw() -> void:
	if not is_locked():
		return
	var enemy := target as Enemy
	var radius := 24.0 * float(Enemy.RANK_DATA[enemy.rank]["size"])
	if enemy.rank == Enemy.Rank.BOSS:
		radius = 48.0
	radius += 2.0 * sin(_time * 5.0)
	var colour := Color(1.0, 0.82, 0.35) if enemy.rank >= Enemy.Rank.MINIBOSS else Color(1.0, 0.92, 0.6)
	var centre := Vector2(0, -radius * 0.55)
	var arm := radius * 0.45
	for corner: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
		var at := centre + corner * radius
		for line: Vector2 in [Vector2(-corner.x, 0), Vector2(0, -corner.y)]:
			draw_line(at, at + line * arm, Color(0, 0, 0, 0.6), 4.0)
			draw_line(at, at + line * arm, colour, 2.0)
	draw_circle(centre, 2.5, colour)
