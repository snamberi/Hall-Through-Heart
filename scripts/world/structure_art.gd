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
	"stall": -4.0,
	"smithy": 36.0,
	"pavilion": 0.0,
	"watchtower": -8.0,
	"mausoleum": -4.0,
	"crypt": 0.0,
	"shrine": 0.0,
	"barn": -28.0,
}
## Rect2(left, top, width, depth).
const FOOTPRINTS := {
	"stall": Rect2(-78, -10, 166, 24),
	"smithy": Rect2(-64, -16, 184, 30),
	"pavilion": Rect2(-70, -8, 140, 22),
	"watchtower": Rect2(-48, -8, 80, 22),
	"mausoleum": Rect2(-66, -23, 145, 37),
	"crypt": Rect2(-48, 0, 130, 14),
	"shrine": Rect2(-56, -16, 130, 30),
	"barn": Rect2(-100, -28, 162, 42),
}
