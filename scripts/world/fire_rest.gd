class_name FireRest
extends Node2D
## Sit by a fire a while (stand still within reach of any lit fire, out of
## doors, with nothing hostile near) and you rest: a ring of embers fills
## round your head over ten seconds, then you are Warmed (health comes back
## faster and the cold bites less) and rested by the shared rules (Rest):
## by night you doze until first light. Walking off, fighting or being
## found empties the ring.

const REST_SECONDS := 10.0
const REACH := 70.0
const WARMED_SECONDS := 300.0

var _player: Player
var _day_night: DayNight
var _rest := 0.0
var _check_left := 0.0
var _fire_near := false


func setup(player: Player, day_night: DayNight) -> void:
	_player = player
	_day_night = day_night
	z_index = 60


func _process(delta: float) -> void:
	if _player == null:
		return
	_check_left -= delta
	if _check_left <= 0.0:
		_check_left = 0.4
		_fire_near = _near_fire() and not _foes_near()
	var still: bool = _player.state == Player.State.MOVE and _player.velocity.length() < 4.0 and not _player.is_dead() and not _player.indoors
	if still and _fire_near:
		var before := _rest
		_rest = minf(_rest + delta, REST_SECONDS)
		if before < REST_SECONDS and _rest >= REST_SECONDS:
			_rested()
	elif _rest < REST_SECONDS or not _fire_near or not still:
		_rest = 0.0
	queue_redraw()


func _rested() -> void:
	_player.buffs.add("warmed", "Warmed", WARMED_SECONDS, {"health_regen": {"flat": 2.0}, "frost_resist": {"flat": 0.15}})
	# The shared rest rules (Rest): by night you doze till dawn and wake
	# with half your health; by day it is a short rest.
	if _day_night and _day_night.is_night():
		if Rest.sleep(_player, "campfire") == "":
			if Rest.night_goes_on():
				Events.announcement.emit("WARMED", "You doze by the fire and wake warm and rested, but the night goes on in this world.")
			else:
				Events.announcement.emit("DAWN", "You doze by the fire until first light, and wake warm and rested.")
	elif Rest.rest_a_while(_player, "campfire") == "":
		Events.announcement.emit("WARMED", "You rest by the fire a while. The warmth stays with you, and you get up Well Rested.")


func _near_fire() -> bool:
	for node: Variant in Nearby.still_around(get_tree(), &"props", _player.global_position, REACH):
		if not is_instance_valid(node):
			continue
		var prop := node as Node2D
		if prop and prop.global_position.distance_to(_player.global_position) < REACH and prop.find_children("*", "PointLight2D", false, false).size() > 0:
			return true
	return false


## The same monsters that keep you from sleeping in a bed keep you from
## resting by a fire (Player.sleep_blockers).
func _foes_near() -> bool:
	return not _player.sleep_blockers().is_empty()


## The ring of embers over the head: twelve pips, lit one by one.
func _draw() -> void:
	if _rest <= 0.0 or _rest >= REST_SECONDS:
		return
	var centre := (_player.global_position + Vector2(0, -46)).round() - global_position
	var lit := int(_rest / REST_SECONDS * 12.0)
	for k in 12:
		var at := (centre + Vector2.from_angle(-PI / 2.0 + k * TAU / 12.0) * 9.0).round()
		var colour := Color(1.0, 0.72, 0.3, 0.95) if k < lit else Color(0.2, 0.14, 0.12, 0.55)
		draw_rect(Rect2(at - Vector2(1, 1), Vector2(2, 2)), colour)
