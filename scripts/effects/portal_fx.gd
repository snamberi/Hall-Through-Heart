class_name PortalFX
extends Node2D
## The turning of a portal stone: three arms of light winding in to a bright
## eye, motes drawn into it, drawn frame by frame (tools/generate_fx.py,
## assets/effects/portal.png).

var color := Color(0.75, 0.5, 1.0)


func _ready() -> void:
	var swirl := FxSheet.make(FxSheet.PORTAL, 1, 0, 8.0)
	# The opening in the stone sits 2 pixels under this node.
	swirl.position = Vector2(0, 2)
	add_child(swirl)
