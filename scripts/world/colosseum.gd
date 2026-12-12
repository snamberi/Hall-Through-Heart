class_name Colosseum
extends Node2D
## A world boss's colosseum, seen from outside: a drum of weathered stone
## with two tiers of arches and a great gate (tools/bosses/colosseum.py).
## Its footprint is solid; the gate in the middle of its face is the way in.

const ART: Texture2D = preload("res://assets/sprites/structures/colosseum.png")
## Where the middle of the footprint lies in the picture, and its radii.
const FOOT := Vector2(176, 196)
const RADII := Vector2(158, 44)

## The way in: an unseen prop on the gate, with its words.
var gate: Prop


static func create(at: Vector2, prompt: String, action: Callable) -> Colosseum:
	var building := Colosseum.new()
	building.position = at
	var sprite := Sprite2D.new()
	sprite.texture = ART
	sprite.centered = false
	sprite.position = -FOOT
	sprite.add_to_group("occluders")
	building.add_child(sprite)
	var body := StaticBody2D.new()
	body.collision_layer = TerrainTiles.WALL_COLLISION
	body.collision_mask = 0
	var shape := CollisionPolygon2D.new()
	var points := PackedVector2Array()
	for k in 32:
		points.append(Vector2.from_angle(TAU * k / 32.0) * RADII)
	shape.polygon = points
	body.add_child(shape)
	building.add_child(body)
	BuildingGround.under(building, Rect2(-RADII, RADII * 2.0), 0.0, true)
	building.gate = Prop.create(Prop.Art.DOOR, at + Vector2(0, RADII.y + 10), 0.0, prompt, action)
	building.gate.reach = 100.0
	building.gate.sprite().visible = false
	return building


## Where the gate stands, for things placed beside it.
func gate_position() -> Vector2:
	return position + Vector2(0, RADII.y + 10)
