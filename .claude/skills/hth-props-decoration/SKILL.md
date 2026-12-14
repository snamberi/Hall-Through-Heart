---
name: hth-props-decoration
description: Design and specify furniture, props and environmental decoration for Hall Through Heart's top-down pixel-art Godot world - scale against the player, base-line origins and collision footprints, Y-sorting, interactable vs decorative cues, clutter density, variants by palette swap and small animated props, all within 8 colours per asset with coloured outlines. Use when designing, drawing, specifying, placing or reviewing furniture, decorations, foliage clusters, debris, signs, lights or any set dressing indoors or out.
---

# Furniture, props and environmental decoration

Props make a place believable and tell its story, but in a top-down action game they are also obstacles and noise. Each prop has to earn its place: function, story, or guidance.

**Load `hth-pixel-art-style` first.** For where props go in a room, `hth-building-interiors`; around buildings, `hth-building-exteriors`.

## Read first

- `hth-pixel-art-style` § Read first, especially the player sprite (the ruler for every prop) and an approved prop.
- How props are placed in the project: TileSet tiles, scene instances, or both; how Y-sort is set; how interactables are marked and scripted. New props follow the same method.
- Existing prop sets, so new ones extend them rather than duplicate.

## Categories (decide one per prop)

| Category | Collision | Y-sort | Readability |
| --- | --- | --- | --- |
| Floor decoration (rugs, cracks, leaves, puddles) | none | under actors | lowest contrast; never looks walkable-blocking |
| Small clutter (cups, books, pebbles) | none | under or with actors | low contrast; groups, not singles |
| Furniture and blockers (tables, shelves, crates, barrels, rocks) | base footprint | with actors, origin at the base line | mid contrast; clear silhouette |
| Tall props (trees, lamp posts, wardrobes, statues) | base only | with actors; the player passes behind the top | top may need occlusion handling like roofs |
| Interactables (chests, beds, levers, notes, doors) | per function | with actors | highest prop contrast + the game's interactable cue |
| Light and life (candles, torches, hearths, banners, water) | per object | with actors | may animate; small loops |

## Method: one prop or prop set

1. **Job in one line**: function, story, or guidance (leads the eye, blocks a route, frames a door).
2. **Scale** against the player sprite at 1:1. Furniture matches human use (a chair seat around the player's knee height, a door the player fits through).
3. **Footprint and origin.** Collision only at the base the player would bump into. Origin at the base line for Y-sort. Footprint in whole tiles where the prop is part of the grid (a table that blocks a corridor), free placement only where the project already allows it.
4. **Silhouette** at game size: distinct from neighbouring props; interactables more distinct than decoration.
5. **Slot plan.** Small props aim for 4-5 colours so variants fit. Shared outline treatment and light direction with the rest of the set.
6. **Draw / specify**, then **variants** by palette swap and small part swaps (full/empty shelf, lit/unlit candle, intact/broken crate).
7. **Animated props**: loops of a few frames, same palette in every frame (checker with `--frame`), phase-offset copies so a row of torches doesn't flicker in unison. Palette cycling only if the project already does it.
8. **Check** with the checker and the review list.
9. **Placement guide** for designers (below). Placing them in game scenes only when the user asks.

## Placement and density

- **Clusters of mixed size**: one large, one or two medium, a few small. Singles scattered evenly read as noise.
- **Density follows importance**: busiest near points of interest, calm along paths and in combat space.
- **Leading lines**: rows of lamps, fences, rugs and debris trails can point at doors and goals.
- **Never block** a path the player can see as the main route with a prop that looks passable, or make passable decoration look solid.
- **Combat spaces** keep the floor readable: decoration under attack telegraphs or hazard markers is cut or kept very low contrast.
- **Interactable vs decorative**: the game's interactable cue goes only on real interactables. If two props look alike and only one is usable, change one.

## Review checklist

- [ ] `hth-pixel-art-style` checklist passes (per frame for animated props)
- [ ] Scale matches the player; same light direction and outline treatment as the set
- [ ] Collision at base only; origin at base line; footprint stated
- [ ] Category clear; contrast level matches its category
- [ ] Interactables carry the game's cue; decoration doesn't
- [ ] Variants made by palette or part swap inside the same slot plan
- [ ] Animated loops seamless; copies phase-offset

## Spec format

```
PROP: <id>   SET: <name>   CATEGORY: <from table>   JOB: <one line>
SIZE (px): <w x h>   FOOTPRINT (tiles or px): <...>   ORIGIN: <base line y>
COLLISION: <shape or none>   Y-SORT: <with actors / under>   INTERACT: <none / what + cue>
PALETTE SLOTS: <n <= 8, list>   VARIANTS: <list>   ANIMATION: <frames, fps, loop>
FILES: <project paths>   CHECKER: <output>   NOT CHECKED: <list>
```

## References

- `NOTICE.md`: sources.
