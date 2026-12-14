---
name: hth-building-interiors
description: Design and specify building interiors for Hall Through Heart's top-down pixel-art Godot world - room function and layout, walkable paths sized to the player, wall and floor treatment in the game's projection, exits, lighting, camera bounds and environmental storytelling. Use when designing, laying out, specifying or reviewing any room, house interior, shop, dungeon room or indoor space.
---

# Building interiors

An interior answers one question the moment the player walks in: *what is this place for, and what happened here?* Then it lets the player move, find what matters, and leave without thinking about it.

**Load `hth-pixel-art-style` first** (rules, no game edits unless asked, numbers from the project). For furniture and decoration pieces, also load `hth-props-decoration`. For the outside of the same building, `hth-building-exteriors`.

## Read first

- `hth-pixel-art-style` § Read first.
- How existing interiors are built: separate scene per interior or same map; how the camera behaves indoors (fixed, follows, clamped to room bounds); how the player enters and exits; whether walls are drawn as three-quarter back walls with a cut-away front wall or another convention. **Copy the existing convention exactly.**
- Interior tileset(s) already in the game: floor and wall tiles, their contrast against the player.
- The exterior this interior belongs to (footprint, door position, window positions), if any.
- The player's collision size in tiles. All path widths derive from it.

## Method: one interior, start to finish

1. **Purpose in one line.** "A widowed baker's shop, open but empty for a week." Function plus one story.
2. **Zones.** Split the room by use: entrance, main activity (counter, workbench, altar), living/resting, storage, the story spot. Every zone has a reason to exist; one zone is the focal point.
3. **Plan on the grid** (a text grid or rough block image is fine):
   - Entrance where the exterior door is. If the interior is larger than the exterior suggests, only do it if the game already does.
   - Main paths at least `player width + 1 tile` clear (state the actual number from the player collider). No path the player can see but can't walk.
   - Furniture mostly against walls and in groups; the middle stays readable floor.
   - The focal point is visible from the entrance.
   - Exits obvious: door, stairs, ladder each with a clear tile and a visual cue that doesn't rely on colour alone.
4. **Walls and floor.** Back wall shows height and material; side walls and the front cut-away follow the project convention. Floor is the calmest, lowest-contrast surface in the room; pattern it sparsely so the player and props sit on top.
5. **Light.** Decide where light comes from (window, hearth, lamp) and keep shading consistent with it within the game's established light rules. A warm light source in a cold room says someone was here. Lighting is expressed in palette (lit and unlit floor tiles, a glow tile) unless the project already uses Light2D or shaders; don't introduce them.
6. **Story pass.** Add 3-5 details that tell the one story (see `references/room-storytelling.md`). Fewer, readable details beat clutter.
7. **Interactables.** Mark what the player can use (chest, bed, notes, NPC). Each gets a redundant cue the game already uses (shape, sparkle, outline, prompt). Decoration must not look interactable.
8. **Camera.** State the room's bounds and how the camera behaves (fits on one screen, or scrolls and how). Keep important things off the screen edges and away from where the HUD sits.
9. **Value check** at game size: player vs floor, interactables vs decoration, exits vs walls. Grayscale test.
10. **Hand-off spec** (below). Implementation only when the user asks.

## Layout rules of thumb

- **Readable in one look.** From the door the player sees the focal point, the exits, and roughly where interactables are.
- **No dead pockets.** Corners reachable but containing nothing invite pointless checking; fill them with props or block them.
- **Collision honesty.** Furniture collision matches what the art shows at its base; tall furniture (shelves, wardrobes) blocks at its footprint, not its full sprite height, and is Y-sorted so the player passes behind its top.
- **Doors and stairs on the grid**, never half a tile off.
- **Scale.** A bed is about player length plus a little; a table seats characters at the same scale as the player. Use the player sprite as the ruler in every mock-up.
- **Room size.** Big enough for the room's function and its traffic; empty floor is not atmosphere. If a room feels bland, add purpose before adding props.

## Review checklist

- [ ] `hth-pixel-art-style` checklist passes for every new tile/prop
- [ ] Same projection and wall convention as existing interiors
- [ ] Purpose and story readable from the entrance; focal point visible
- [ ] Paths ≥ player width + margin; no visible-but-unwalkable routes; no dead pockets
- [ ] Exits and interactables have non-colour cues; decoration doesn't look interactable
- [ ] Floor is the calmest surface; player and props separate in grayscale
- [ ] Matches the exterior's footprint and door (or the project's established exception)
- [ ] Camera bounds stated

## Hand-off spec format

```
INTERIOR: <id>        EXTERIOR: <building id or n/a>     PURPOSE + STORY: <one line>
SIZE (tiles): <w x h>   PROJECTION/WALL CONVENTION: <as found>   CAMERA: <fixed/scroll, bounds>
ENTRANCE TILE: <x,y>   EXITS: <list with tiles and cues>
ZONES: <name - tiles - purpose>   FOCAL POINT: <what, where>
GRID PLAN: <text grid or image path>
LIGHT: <source, how shown>   STORY DETAILS (3-5): <list>
INTERACTABLES: <list with cue>   PROPS: <list, see hth-props-decoration specs>
TILES/ASSETS NEEDED: <new vs existing>   CHECKER: <output>   NOT CHECKED: <list>
```

## References

- `references/room-storytelling.md`: object states, arrangements and damage patterns that tell a story without text.
- `NOTICE.md`: sources.
