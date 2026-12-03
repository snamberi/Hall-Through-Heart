extends RefCounted
## Short routes around local obstacles. Sweep the enemy's actual collider
## so doors, cliffs and player-built walls use the same rules as movement.

const STEP := 22.0
const MAX_STEPS := 10
const MAX_EXPANSIONS := 48
const STEPS: Array[Vector2i] = [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP]

static var _last_search_frame := -1


static func take_search_slot() -> bool:
	var frame := Engine.get_physics_frames()
	if frame == _last_search_frame:
		return false
	_last_search_frame = frame
	return true


static func clear(body: CharacterBody2D, from: Vector2, to: Vector2) -> bool:
	var pose := body.global_transform
	pose.origin = from
	return not body.test_move(pose, to - from)


static func find(body: CharacterBody2D, goal: Vector2) -> Array[Vector2]:
	var origin := body.global_position
	var open: Array[Vector2i] = [Vector2i.ZERO]
	var parent := {}
	var cost := {Vector2i.ZERO: 0}
	var scores := {Vector2i.ZERO: origin.distance_to(goal) / STEP}
	var closest := Vector2i.ZERO
	var closest_distance := origin.distance_squared_to(goal)
	var joins_goal := false
	for expansion in MAX_EXPANSIONS:
		if open.is_empty():
			break
		var best := 0
		for i in range(1, open.size()):
			if scores[open[i]] < scores[open[best]]:
				best = i
		var cell: Vector2i = open.pop_at(best)
		var at := origin + Vector2(cell) * STEP
		var distance := at.distance_squared_to(goal)
		if distance < closest_distance:
			closest = cell
			closest_distance = distance
		if cell != Vector2i.ZERO and clear(body, at, goal):
			closest = cell
			joins_goal = true
			break
		var next_cost: int = cost[cell] + 1
		for step: Vector2i in STEPS:
			var next := cell + step
			if absi(next.x) > MAX_STEPS or absi(next.y) > MAX_STEPS or int(cost.get(next, MAX_EXPANSIONS + 1)) <= next_cost:
				continue
			var spot := origin + Vector2(next) * STEP
			if not clear(body, at, spot):
				continue
			cost[next] = next_cost
			scores[next] = next_cost + spot.distance_to(goal) / STEP
			parent[next] = cell
			if not next in open:
				open.append(next)
	var route: Array[Vector2] = []
	if joins_goal:
		route.append(goal)
	while closest != Vector2i.ZERO:
		route.append(origin + Vector2(closest) * STEP)
		closest = parent[closest]
	route.reverse()
	# Skip intermediate grid turns when the full body can cut the corner.
	var from := origin
	var i := 0
	while i + 1 < route.size():
		if clear(body, from, route[i + 1]):
			route.remove_at(i)
		else:
			from = route[i]
			i += 1
	return route
