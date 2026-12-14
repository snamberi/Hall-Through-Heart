---
name: hth-boss-arena
description: Design Hall Through Heart boss arenas for top-down pixel-art Godot combat - right-sized and asymmetric layouts on the tile grid, sightline and projectile blockers, hazards, phase-driven arena changes, entry and exit sealing, camera framing, floor readability under telegraphs, and arena dressing that tells the boss's story in the area's architecture. Use when designing, laying out, specifying or reviewing a boss or mini-boss room, a set-piece combat space, or when a boss fight feels slow, cramped, unfair or visually noisy.
---

# Boss arena design

The arena is a participant in the fight, not a backdrop. It decides how far the player can run, where they can hide, what they can read, and how the fight changes. Design it with the boss's moves in hand.

**Load `hth-pixel-art-style` first** (ground rules). Use with `hth-boss-design` (the boss sheet), `hth-boss-combat` (moves and patterns), and `hth-building-exteriors` / `hth-building-interiors` / `hth-props-decoration` for the architecture and dressing.

## Read first

- The boss sheet and move list (danger shapes and sizes in tiles, pattern safe zones, phase changes).
- Player movement numbers from the project: speed, dodge distance and cooldown, collider size.
- Camera behaviour in the project (follow, fixed, zoom, limits) and the logical viewport size. How many tiles are visible across and down.
- How existing combat rooms are built (TileMapLayers, scenes, triggers, doors that lock) and the area's tileset and architecture kit.
- Where the HUD sits on screen, so nothing important happens under it.

## Method

1. **Purpose.** Restate the boss's question and how the room should help ask it (corner the player? reward circling? force them close?).
2. **Size from movement, not drama.** Size the arena so the player crosses it in a few seconds and can always reach a safe zone of the biggest attack within one dodge plus a step. Too big: the fight drifts and the boss chases. Too small: no reading, only reacting. Starting point: the playable floor fits on one screen or scrolls only a little on one axis (state actual tiles from the viewport).
3. **Asymmetric layout.** Circles and perfect squares give no landmarks and cause circular chasing. Give the room 2-3 distinct zones (open centre, a side with pillars, a narrow edge, a raised or hazardous strip) so position is a choice.
4. **Blockers.** Pillars, statues, rubble: break sightlines and stop projectiles without stopping movement around them. Decide per blocker: blocks projectiles? blocks the charge? destructible? The boss's moves decide; a blocker that trivialises a move goes or the move changes.
5. **Hazards** (optional): pits, water, fire tiles, thorns. Static hazards are visible from the start; dynamic ones are telegraphed like attacks. Hazards and attack markers never look alike.
6. **Phase changes.** For each phase: what changes in the room (tiles swap, sections collapse, hazards appear, lighting shifts via palette variant) and when. Changes happen during the phase-transition breather and never trap the player inside new danger.
7. **Entry, sealing, exit.** How the player enters (a reveal moment: the boss or its signature visible from the entry), how the room seals (using the project's existing door/lock method), and what opens on victory. The entry should give a second to read the room before the first attack.
8. **Camera framing.** Boss, player and the full extent of any active telegraph visible together. If the camera follows the player, no attack originates off-screen without an on-screen tell. Keep corners and the HUD area free of critical action.
9. **Readability pass.** The floor is the calmest surface. Decoration on the floor stays low contrast and sparse in the combat area; telegraph markers must read on every floor tile used. Run the grayscale test with a marker over each floor type.
10. **Dressing and story.** The room belongs to the boss: its family mark in the architecture, signs of its core action (claw marks, scorch, roots, broken chains), the area's tileset and kit. Dense dressing around the edges, calm in the middle. Props in the combat area follow the blocker rules above.
11. **Grid sketch and walkthrough.** A grid plan with zones, blockers, hazards and each pattern's safe zones drawn on it. Walk every pattern on paper: an escape route exists from every reachable tile.
12. **Hand-off spec** (below). Building the scene only when the user asks.

## Rules of thumb

- **Push forward, not camp.** If there's a corner where nothing reaches, the fight collapses into it; give the boss a reason to go there or remove it. Rewards (heal drops, openings) appear near the boss, not in corners.
- **Landmarks** for split-second routing: one distinct feature per zone.
- **No visual traps**: decoration that looks like a hazard, hazards that look like decoration, walkable tiles that look like walls.
- **Grid honesty**: hazards, blockers and arena edges align to tiles; telegraphs snap to tiles or whole pixels.
- **Retries**: the walk from checkpoint to boss is short, and the pre-fight moment doesn't repeat long scenes on every retry.

## Review checklist

- [ ] `hth-pixel-art-style` checklist passes for new tiles and props
- [ ] Size derived from player movement and the boss's largest attack; stated in tiles
- [ ] Asymmetric with 2-3 zones and landmarks; no dead safe corner
- [ ] Each blocker's rules stated (projectiles / charge / destructible)
- [ ] Every pattern has an escape route from every reachable tile (grid sketch)
- [ ] Phase changes never trap the player; happen during breathers
- [ ] Camera shows boss, player and full telegraphs; nothing critical under the HUD
- [ ] Markers read on every floor type in grayscale; hazards ≠ markers ≠ decoration
- [ ] Entry reveal, seal and exit use the project's existing methods

## Hand-off spec format

```
ARENA: <id>          BOSS: <id>         QUESTION SUPPORT: <one line>
SIZE (tiles): <w x h>   VISIBLE AT ONCE (tiles): <from viewport/camera>   CAMERA: <behaviour>
ZONES: <name - tiles - purpose>     LANDMARKS: <list>
BLOCKERS: <tile - blocks projectiles? charge? destructible?>
HAZARDS: <tile/area - static/dynamic - telegraph>
PHASES: <phase - what changes - when - how shown>
ENTRY/SEAL/EXIT: <how, using existing project method>
GRID PLAN: <path to text grid or image, with safe zones per pattern>
TILESET/KIT: <existing + new pieces>   DRESSING STORY: <one line, 3-5 details>
CHECKER: <output>   NOT CHECKED: <list>
```

## References

- `NOTICE.md`: sources.
