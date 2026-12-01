extends RefCounted
## Written by tools/generate_structures.py: each structure's frame in
## assets/sprites/structures.png, and, in pixels from its own position (the
## middle of its front, on the ground), its door and the ground it covers.

const SPRITE_Y := -106.0
const FRAMES := {
	"stall": 0,
	"smithy": 1,
	"pavilion": 2,
	"watchtower": 3,
	"mausoleum": 4,
	"crypt": 5,
	"shrine": 6,
	"barn": 7,
}
const DOORS := {
	"stall": 0.0,
	"smithy": 36.0,
	"pavilion": 0.0,
	"watchtower": 0.0,
	"mausoleum": 0.0,
	"crypt": 0.0,
	"shrine": 0.0,
	"barn": 0.0,
}
## Rect2(left, top, width, depth).
const FOOTPRINTS := {
	"stall": Rect2(-78, -23, 156, 37),
	"smithy": Rect2(-64, -30, 150, 44),
	"pavilion": Rect2(-72, -37, 144, 51),
	"watchtower": Rect2(-42, -29, 84, 43),
	"mausoleum": Rect2(-68, -51, 135, 65),
	"crypt": Rect2(-48, -23, 130, 37),
	"shrine": Rect2(-64, -37, 127, 51),
	"barn": Rect2(-94, -64, 163, 78),
}
