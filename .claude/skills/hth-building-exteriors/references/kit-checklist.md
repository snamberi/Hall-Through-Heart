# Architecture kit checklist

A kit is a set of grid-aligned pieces sharing one slot plan, so any combination joins without seams.

## Minimum pieces

Walls (front face in three-quarter view)
- straight, left end, right end
- outer corner, inner corner (if buildings have L shapes)
- door (closed; open if the game shows doors opening), window (dark; lit variant)
- damaged straight (optional), base/foundation strip

Roofs
- straight eave (front edge), ridge, back edge
- left end, right end (gable or hip, one style per kit)
- outer corner, inner corner (valley) for L-shaped roofs
- chimney or roof feature (one per district)

Boundary walls and fences
- straight horizontal, straight vertical, both corners, T, cross, end, gate

## Seam tests

1. Each fill piece tiled 3x3 against itself: no visible seam or repeating "stamp" pattern that draws the eye.
2. Every edge piece next to every piece it can touch (an L, a T, a 2x2 block).
3. At game size, next to the player, on each ground tile the kit can stand on.
4. After a palette swap: seams still invisible (swaps change all pieces through the same slots).

## Implementation notes to put in the spec (don't apply without being asked)

- Whether pieces become TileSet atlas tiles (with physics on the wall base only) or scene pieces, following what the project already does.
- Which pieces have collision, and that roofs have none.
- Which pieces are Y-sorted with actors and where their origin sits.
- Terrain or pattern setup for auto-connecting walls if the project already uses terrains; otherwise a placement guide.
