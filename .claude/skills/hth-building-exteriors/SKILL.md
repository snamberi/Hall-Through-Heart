---
name: hth-building-exteriors
description: Design and specify building exteriors and pixel-art architecture for Hall Through Heart's top-down Godot world - silhouettes, modular wall/roof/door kits on the tile grid, roof and occlusion layers, Y-sort and collision footprints, district identity and variants within 8 colours per asset. Use when designing, drawing, specifying or reviewing a house, shop, ruin, tower, wall, gate or any architecture seen from outside.
---

# Building exteriors and pixel-art architecture

A building in a top-down game does three jobs at once: it is a landmark the player navigates by, an obstacle the player walks around, and a promise about what's inside. Design for all three before drawing a pixel.

**Load `hth-pixel-art-style` first.** Its ground rules apply: specs and reviews by default, no game edits unless asked, every number from the project.

## Read first

- From `hth-pixel-art-style` § Read first: tile size, viewport, palette, light direction, reference assets.
- The **projection the game already uses**. Look at existing buildings, walls and cliffs and write down which one it is:
  - *Three-quarter top-down* (roof seen from above, south-facing front wall visible below it): the most common. Note how many pixels/tiles tall front walls are.
  - *Straight overhead* (roofs only, walls as thin edges).
  - Something else: describe it from the references.
  Every new building uses the same projection and the same wall height per storey. Never mix.
- How existing scenes handle buildings: TileMapLayer tiles, single Sprite2D per building, or scenes with separate roof nodes. How Y-sort is set up. How doors lead inside (scene change, same-map interior, teleport area). New specs follow the existing method.
- The location's role in the world (story, district, who lives here) from any world or level docs.

## Method: one building, start to finish

1. **Brief in six lines.** What it is; what it must say at a glance ("inn", not "a building"); where it stands and who sees it first; can the player enter, and where; footprint in tiles; which existing kit or district it belongs to.
2. **Silhouette first.** Thumbnails as flat shapes in one colour at game size (1:1 on the logical resolution, not zoomed). Keep the 2-3 that read as their purpose in a glance and differ from neighbours. Roof shape is the strongest identity tool in top-down: hip, gable, flat, dome, spire, broken.
3. **Footprint and grid.** Base footprint in whole tiles. Doors centred on a tile and facing the side the player approaches from (in three-quarter view, usually the south face). Mark the collision footprint (walls at the base only; the roof never blocks), the door trigger tile, and the tiles the roof overhangs.
4. **Layer plan.** List what draws where:
   - ground/foundation (under actors)
   - walls (Y-sorted with actors, origin at the base line)
   - roof (above actors behind the building; may need to hide or fade when the player walks behind or enters, following however the project already does it)
   - details that stick out (signs, chimneys, awnings) and which layer they ride on
5. **Value pass.** Block the building in 3 values (roof, wall, shadow) next to the player sprite and the ground tiles. It must separate from the ground and stay below the player in contrast. Fix it here, before colour.
6. **Slot plan** for the 8 colours (see `hth-pixel-art-style/references/palette-budget.md`, building plan). Shared darks between roof, wall and wood.
7. **Draw / specify details** in order of importance: entrance first (the player must find the door without hunting), then windows (they set scale: one window ≈ the player's head-and-shoulders), then material texture, then storytelling details (wear, repairs, plants, signs).
8. **Variants.** Palette swaps and swapped modules (different door, damaged roof, night windows lit) within the same slot plan, not redraws.
9. **Check.** Run the checker on every new PNG, then the review list below.
10. **Hand-off spec** (format below). Implementation in the game only when the user asks.

## Pixel-art architecture rules

- **Grid honesty.** Building edges, door frames and roof edges line up with the tile grid; ornament doesn't have to. Avoid walls that end half a tile off-grid; they break collision and tiling.
- **Consistent storey height.** One storey = the same number of pixels everywhere. Doors are the same height as other doors; the player fits through them visually.
- **Roofs: big, plain shapes, small texture.** Roof tiles/shingles are suggested with a sparse repeating mark, not drawn one by one. Large flat roof areas are the calmest part of the building and should be lower contrast than the entrance.
- **Edges and corners.** Roof edges and wall corners get the light/shadow treatment from the light direction: lit eave line, shadowed side wall. A 1px darker line under the eave sells the overhang.
- **Contact shadows.** A dark strip where the wall meets the ground, consistent with the game's other shadows (cast shadow shapes and direction match the light).
- **Windows and doors as value anchors.** Dark openings (or lit ones at night) give the facade rhythm. Keep them in a readable pattern; irregularity is a story choice, not noise.
- **No text in art** unless the game already uses lettered signs; prefer symbol signs (mug for inn, anvil for smith) that read at game size and need no translation.
- **Tileable kits.** For repeated architecture (town walls, rows of houses), build a kit: straight wall, inner and outer corners, end caps, door, window, roof straight, roof corner, roof ridge, roof end. Test every piece tiled 3x3 and in an L and a T. A kit piece's 8 colours are shared across the whole kit so pieces join without seams.
- **Scale honesty.** Interiors may be bigger than the outside suggests only if the game already does that; otherwise the door position and footprint must make sense with the interior plan (see `hth-building-interiors`).

## Identity and storytelling

- Each district or faction gets a **family mark**: one roof shape, one material, or one accent colour slot that repeats across its buildings. A new building is placed at a glance.
- Landmarks break the family on purpose (taller, odd roof, unique accent) and are visible from approach paths. Use them where the player needs to orient.
- State tells story: maintained vs neglected, fresh vs old damage, recently boarded windows, a lit window in a dead street. Pick one story per building and show it with 2-3 details, not ten.
- Wear and damage follow a cause the player can guess (fire scorch from windows up, siege damage from outside in, moss on the shaded side).

## Review checklist

- [ ] `hth-pixel-art-style` checklist passes
- [ ] Same projection and storey height as existing buildings
- [ ] Silhouette reads its purpose at game size; differs from neighbours; family mark present
- [ ] Door is found in under a second; door and collision footprint align to tiles
- [ ] Roof never blocks movement; occlusion behaviour stated and matches the project's method
- [ ] Building is lower in contrast than the player; grayscale test passes on its ground tiles
- [ ] Kit pieces tile in 3x3, L and T without seams
- [ ] Story details: one clear story, 2-3 details

## Hand-off spec format

```
BUILDING: <id>                     DISTRICT/KIT: <name>
PURPOSE AT A GLANCE: <one phrase>  ENTERABLE: yes/no -> <interior id or n/a>
PROJECTION: <as found in project>  LIGHT FROM: <as found>
FOOTPRINT (tiles): <w x h>         WALL HEIGHT (px): <n>    ROOF OVERHANG (tiles): <n>
COLLISION: <tiles / polygon at base>   DOOR TILE: <x,y>   TRIGGER: <how the project does doors>
LAYERS: ground | walls (Y-sort origin <y>) | roof (<hide/fade rule>) | extras
PALETTE SLOTS (<= 8): 1 outline <hex> | 2 ... | 8 ...
FILES: <paths following project conventions>   VARIANTS: <list>
STORY: <one line>   DETAILS: <2-3>
CHECKER: <pass/fail output>   CHECKED BY EYE: <list>   NOT CHECKED: <list>
```

## References

- `references/kit-checklist.md`: module list and seam tests for wall/roof kits.
- `NOTICE.md`: sources.
