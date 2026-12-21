class_name RoomEvents
extends RefCounted
## What makes one room of a crypt, rift or gate unlike the next.
##
## A shape, cut into the floor before the room is built:
##   hall      plain stone, as before
##   pillars   a grid of standing pillars to fight round
##   flooded   pools of shallow water that slow every step
##   chasm     a band of black water across the room, one bridge over it
##   rubble    the ceiling has come down in heaps
## The way through (three cells either side of the middle, both ways) is
## always left clear, so every door still meets every other.
##
## And now and then an event, once the monsters are in:
##   ambush    the room looks empty; step into it and they rise
##   shrine    an old stone that blesses whoever prays at it, once
##   altar     a bargain: take a curse for a while, and a rich chest appears
##   hoard     a chest, and a guardian that will not leave it

const SHAPES: Array[String] = ["hall", "hall", "pillars", "flooded", "chasm", "rubble"]
const EVENTS: Array[String] = ["", "", "", "ambush", "shrine", "altar", "hoard"]
const T := TerrainTiles.Type


static func _on_way(cell: Vector2i, rect: Rect2i) -> bool:
	var middle := rect.get_center()
	return absi(cell.x - middle.x) <= 1 or absi(cell.y - middle.y) <= 1


## Cuts a shape into a room's floor cells. Returns the shape's name.
static func shape(floor_cells: Dictionary, rect: Rect2i, random: RandomNumberGenerator, _floor_type: int) -> String:
	var kind: String = SHAPES[random.randi_range(0, SHAPES.size() - 1)]
	var inner := Rect2i(rect.position + Vector2i(1, 1), rect.size - Vector2i(2, 2))
	match kind:
		"pillars":
			for y in range(inner.position.y, inner.end.y):
				for x in range(inner.position.x, inner.end.x):
					var cell := Vector2i(x, y)
					if (x - rect.position.x) % 3 == 2 and (y - rect.position.y) % 3 == 2 and not _on_way(cell, rect):
						floor_cells[cell] = T.WALL
		"flooded":
			var room_seed := random.randi()
			for y in range(inner.position.y, inner.end.y):
				for x in range(inner.position.x, inner.end.x):
					var cell := Vector2i(x, y)
					var wave := sin(x * 0.9 + room_seed % 7) + cos(y * 1.1 + room_seed % 5)
					if wave > 0.6:
						floor_cells[cell] = T.SHALLOW_WATER
		"chasm":
			# A band of black water two cells wide, set off the middle so the
			# way in from either end stays dry; a bridge where the way
			# across meets it.
			var middle := rect.get_center()
			var across: bool = rect.size.x >= rect.size.y
			var side := 1 if random.randf() < 0.5 else -1
			for k in 2:
				var offset := side * (3 + k)
				var length := rect.size.y if across else rect.size.x
				for t in range(1, length - 1):
					var cell := Vector2i(middle.x + offset, rect.position.y + t) if across else Vector2i(rect.position.x + t, middle.y + offset)
					if not rect.has_point(cell):
						continue
					var on_bridge: bool = absi((cell.y - middle.y) if across else (cell.x - middle.x)) <= 1
					floor_cells[cell] = T.PATH if on_bridge else T.DEEP_WATER
		"rubble":
			for i in random.randi_range(3, 5):
				var at := inner.position + Vector2i(random.randi_range(0, inner.size.x - 2), random.randi_range(0, inner.size.y - 2))
				for dy in 2:
					for dx in 2:
						var cell := at + Vector2i(dx, dy)
						if not _on_way(cell, rect) and random.randf() < 0.8:
							floor_cells[cell] = T.WALL
		_:
			pass
	return kind


## Picks and lays out an event in a built room. `enemies` are the room's
## monsters; returns the event's name ("" for none).
static func dress(instances: Instances, room: Room, rect: Rect2i, enemies: Array, level: int, random: RandomNumberGenerator, spawner: EnemySpawner, player: Player) -> String:
	var kind: String = EVENTS[random.randi_range(0, EVENTS.size() - 1)]
	var middle := room.cell_position(rect.get_center())
	match kind:
		"ambush":
			var watch := Ambush.new()
			watch.room = room
			watch.rect = rect
			watch.player = player
			for enemy: Variant in enemies:
				if is_instance_valid(enemy):
					(enemy as Enemy).dormant = true
					(enemy as Enemy).visible = false
					watch.hidden.append(enemy)
			room.add_child(watch)
		"shrine":
			var used := [false]
			var stone := Prop.create_decor(Prop.Decor.RUNE_STELE, middle + Vector2(0, -60), 12.0, "Pray at the old shrine")
			stone.on_interact = func(p: Player) -> void:
				if used[0]:
					return
				used[0] = true
				stone.prompt_text = "The shrine is quiet"
				var blessing: Array = [["shrine_might", "Shrine's Might", {"physical_damage": {"percent": 0.15}, "magic_power": {"percent": 0.15}}],
					["shrine_ward", "Shrine's Ward", {"damage_taken": {"percent": -0.15}}],
					["shrine_haste", "Shrine's Haste", {"move_speed": {"percent": 0.15}, "attack_speed": {"percent": 0.1}}]].pick_random()
				p.buffs.add(blessing[0], blessing[1], 180.0, blessing[2])
				p.health.heal(p.health.max_health * 0.3)
				RingBurst.spawn(room, stone.global_position, Color(0.75, 0.9, 1.0), 90.0)
				Events.announcement.emit("THE SHRINE ANSWERS", "%s, for three minutes." % blessing[1])
			stone.add_light(0.7, 1.4, Color(0.7, 0.9, 1.0))
			room.add_prop(stone)
		"altar":
			var taken := [false]
			var altar := Prop.create(Prop.Art.ALTAR, middle + Vector2(0, -60), 14.0, "Take the altar's bargain: a curse, for a rich chest")
			altar.on_interact = func(p: Player) -> void:
				if taken[0]:
					return
				taken[0] = true
				altar.prompt_text = "The bargain is struck"
				p.buffs.add("altar_curse", "Altar's Curse", 300.0, {"max_health": {"percent": -0.2}, "damage_taken": {"percent": 0.1}})
				RingBurst.spawn(room, altar.global_position, Color(0.8, 0.2, 0.3), 90.0)
				Events.announcement.emit("THE BARGAIN IS STRUCK", "Cursed for five minutes. The chest is yours.")
				instances.add_room_chest(room, rect.get_center() + Vector2i(0, 2), level, 3.0)
			room.add_prop(altar)
		"hoard":
			instances.add_room_chest(room, rect.get_center() + Vector2i(0, -2), level, 2.5)
			var guardian := spawner.spawn_at(middle + Vector2(0, 10), level + 1, Enemy.Rank.CHAMPION, enemies[0].enemy_id if not enemies.is_empty() and is_instance_valid(enemies[0]) else "crag_golem")
			if guardian:
				guardian.custom_name = "Guardian of the Hoard"
				guardian.display_name = guardian.custom_name
				guardian.lair_home = middle
				room.enemies.append(guardian)
		_:
			kind = ""
	return kind


## An empty-looking room that comes alive when you walk into it.
class Ambush:
	extends Node

	var room: Room
	var rect: Rect2i
	var player: Player
	var hidden: Array = []

	func _process(_delta: float) -> void:
		if player == null or hidden.is_empty():
			queue_free()
			return
		var at := Vector2i(((player.global_position - Room.ORIGIN) / TerrainTiles.TILE_SIZE).floor())
		if not rect.grow(-2).has_point(at):
			return
		for enemy: Variant in hidden:
			if is_instance_valid(enemy):
				(enemy as Enemy).visible = true
				(enemy as Enemy).dormant = false
				RingBurst.spawn(room, (enemy as Enemy).global_position, Color(0.7, 0.2, 0.25), 50.0)
		Events.announcement.emit("AMBUSH", "It was never empty.")
		player.shake_camera(5.0)
		hidden.clear()
