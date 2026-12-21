class_name ActiveArea
extends Node
## Keeps the world awake only round the player. Creatures, villagers and
## animated props further out than the active radius (set by the view
## distance in the graphics settings) stop thinking and animating until the
## player comes near again: not merely hidden, but not processed at all,
## which saves the CPU most on slower machines and phones. Bosses always
## stay awake. Checked a few times a second, one group at a time.

const GROUPS: Array[StringName] = [&"enemies", &"critters", &"livestock", &"npcs", &"props", &"fires", &"scenery"]
## Each group is looked at once in this many seconds.
const INTERVAL := 0.25

var _player: Node2D
var _clock := 0.0
## Which group is looked at next: one at a time, so the thousands of props
## and scenery are not all gone through in the same frame (that was a
## hitch four times a second).
var _next_group := 0
## How many of each group are asleep.
var _asleep: Dictionary = {}
## How many are asleep now (for the debug overlay and tests).
var sleeping := 0


func setup(player: Node2D) -> void:
	_player = player


func _process(delta: float) -> void:
	_clock -= delta
	if _clock > 0.0 or _player == null or not is_instance_valid(_player):
		return
	_clock = INTERVAL / GROUPS.size()
	_refresh_group(GROUPS[_next_group])
	_next_group = (_next_group + 1) % GROUPS.size()


## Wakes what is near and puts to sleep what is far, now.
func refresh() -> void:
	for group in GROUPS:
		_refresh_group(group)


func _refresh_group(group: StringName) -> void:
	var radius := GameSettings.active_radius()
	var limit := radius * radius
	var here := _player.global_position
	var asleep := 0
	for node in get_tree().get_nodes_in_group(group):
		var thing := node as Node2D
		if thing == null or thing.is_in_group(&"bosses"):
			continue
		var far: bool = thing.global_position.distance_squared_to(here) > limit
		var wanted := Node.PROCESS_MODE_DISABLED if far else Node.PROCESS_MODE_INHERIT
		if thing.process_mode != wanted:
			thing.process_mode = wanted
		if far:
			asleep += 1
	sleeping += asleep - int(_asleep.get(group, 0))
	_asleep[group] = asleep
