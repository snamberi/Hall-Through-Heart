class_name FishingCast
extends Node2D
## The line in the water and the catch it brings back.

const CAST_TIME := 0.45
const BITE_TIME := 1.65
const PERFECT_TIME := 0.45

var _rod_tip: Vector2
var _elapsed := 0.0
var _bite_at := 0.0


static func wait_seconds(player: Player, water: GatherDB.FishingWater) -> float:
	var rod := player.equipment.tool("rod")
	var speed := player.professions.speed_multiplier("fishing") * player.stats.get_stat("gather_speed")
	speed *= float(rod.definition()["tool"]["speed"]) * (1.0 + 0.1 * _rod_surplus(rod))
	if Atmosphere.weather in ["Rain", "Thunderstorm"]:
		speed *= 1.35
	var rich_work := ResourceNode.RICH_WORK if water == GatherDB.FishingWater.TEEMING else 1.0
	return (float(GatherDB.KINDS["fish"]["seconds"]) + 0.02) * rich_work / speed


## A full bag leaves the water available and gives no experience for the attempt.
static func land_catch(player: Player, at: Vector2, water: GatherDB.FishingWater, perfects: int) -> bool:
	var teeming := water == GatherDB.FishingWater.TEEMING
	if randf() < float(GatherDB.FISH_TREASURE_CHANCE[water]):
		var gold := randi_range(15, 40) * player.leveling.level
		player.inventory.add_gold(gold)
		DamageNumber.spawn_text(player.get_parent(), player.global_position + Vector2(0, -30), "Sunken treasure: +%d gold" % gold, UITheme.GOLD, 13)
	else:
		var rain := Atmosphere.weather in ["Rain", "Thunderstorm"]
		var skill := player.professions.level("fishing") + perfects * (12 if teeming else 5) + (10 if rain else 0)
		var id := GatherDB.roll_fish(skill, water)
		var surplus := _rod_surplus(player.equipment.tool("rod"))
		var count := 1
		for tier in surplus:
			if randf() < ResourceNode.SURPLUS_EXTRA:
				count += 1
		if teeming and perfects >= 2:
			count += 1
		if rain and randf() < 0.25:
			count += 1
		if randf() < player.professions.double_chance("fishing"):
			count *= 2
		var luck := 0.25 * surplus + (0.5 + 0.35 * perfects if teeming else 0.0)
		var item := Item.create_rolled(id, count, luck)
		if not player.inventory.add(item):
			player.pickup_full_feedback()
			return false
		Events.pickup_noted.emit(item.display_name(), count, item.tint().lightened(0.3))
		player.leveling.add_xp(3, "gathering")
		var terrain := player.fishing_terrain_at(at)
		if TerrainTiles.is_water(terrain):
			player.remember_recipe_source(id, "Fish in %s" % TerrainTiles.display_name(terrain))
		Events.resource_gathered.emit({"resource": "fishing_spot", "item": id, "count": count, "kind": "fish"})
	player.professions.add_xp("fishing", 30.0 if teeming else 12.0)
	return true


static func _rod_surplus(rod: Item) -> int:
	return maxi(int(rod.definition()["tool"]["tier"]) - 1, 0) if rod else 0


func setup(rod_tip: Vector2, wait: float) -> void:
	_rod_tip = to_local(rod_tip)
	_bite_at = CAST_TIME + wait
	z_as_relative = false
	z_index = 5


func advance(delta: float) -> void:
	var previous := _elapsed
	_elapsed += delta
	if previous < CAST_TIME and _elapsed >= CAST_TIME:
		Audio.play("step_water", -12.0, 0.08)
	if previous < _bite_at and _elapsed >= _bite_at:
		Audio.play("step_water", -2.0, 0.05)
	queue_redraw()


func casting() -> bool:
	return _elapsed < CAST_TIME


func bite_left() -> float:
	return clampf(1.0 - (_elapsed - _bite_at) / BITE_TIME, 0.0, 1.0) if _elapsed >= _bite_at else 0.0


func perfect() -> bool:
	return _elapsed >= _bite_at and _elapsed - _bite_at <= PERFECT_TIME


func escaped() -> bool:
	return _elapsed >= _bite_at + BITE_TIME


func _draw() -> void:
	var biting := bite_left() > 0.0
	var at := Vector2(0.0, sin(_elapsed * 5.0))
	if casting():
		var flight := _elapsed / CAST_TIME
		at = _rod_tip.lerp(Vector2.ZERO, flight) + Vector2(0.0, -sin(flight * PI) * 18.0)
	elif biting:
		at = Vector2(sin(_elapsed * 26.0) * 2.5, 2.0 + sin(_elapsed * 28.0) * 3.0)
	at = at.round()
	var bend := (_rod_tip + at) * 0.5 + Vector2(0, 5)
	draw_polyline(PackedVector2Array([_rod_tip, bend, at]), Color(0.83, 0.92, 0.89, 0.85), 1.0)
	if not casting():
		var ripple := fposmod((_elapsed - CAST_TIME) * (2.4 if biting else 0.9), 1.0)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.45))
		draw_arc(Vector2.ZERO, 5.0 + ripple * (16.0 if biting else 9.0), 0.0, TAU, 20,
			Color(0.76, 0.94, 1.0, (1.0 - ripple) * (0.95 if biting else 0.45)), 1.0)
		draw_set_transform(Vector2.ZERO)
	draw_rect(Rect2(at - Vector2(3, 6), Vector2(6, 8)), Color("20252e"))
	draw_rect(Rect2(at - Vector2(2, 5), Vector2(4, 3)), Color("f76a43"))
	draw_rect(Rect2(at - Vector2(2, 2), Vector2(4, 3)), Color("f5e9d2"))
	if biting:
		var mark := at - Vector2(0, 15)
		var gold := Color("ffdb72")
		draw_rect(Rect2(mark - Vector2(2, 5), Vector2(5, 12)), Color("20252e"))
		draw_rect(Rect2(mark - Vector2(1, 4), Vector2(3, 6)), gold)
		draw_rect(Rect2(mark + Vector2(-1, 4), Vector2(3, 2)), gold)
