extends RefCounted
## Where the food is held in each frame of the "eat" animation, in pixels
## of the 96 x 96 frame at average height and build (the middle of the
## 16 x 16 food), and the frames where a bite is taken. Written by
## tools/generate_people.py with the body's sheets; do not edit by hand.
## Loaded by EatingFx.

const FOOD: Array[Vector2i] = [Vector2i(55, 56), Vector2i(54, 50), Vector2i(53, 51), Vector2i(53, 51), Vector2i(53, 51), Vector2i(53, 51), Vector2i(54, 50), Vector2i(55, 56)]
const BITES: Array[int] = [2, 4]
