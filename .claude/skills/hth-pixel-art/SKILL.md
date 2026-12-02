---
name: hth-pixel-art
description: Create, revise, or review Hall Through Heart pixel art, including biome tiles, trees, houses, creatures, equipment, UI, and effects. Use for palette, lighting, readability, and sprite-sheet consistency work.
---

# Hall Through Heart pixel art

Draw at the asset's native resolution. Preview at 1× and an integer zoom with nearest-neighbor sampling. Start from the game's actual asset path and importer. A catalog atlas may contain trimmed, scaled, or single-frame previews. Use its IDs to find the source sheets.

## Set the palette in context

Place the sprite beside an ordinary ground tile, the player, and one neighboring prop. Choose a midtone first. Give each biome a recognizable hue family. Try olive and straw for Withered Fields, forest green with blue-green hollows for Gloomwood, and plum with a small lilac accent for Sporewood. Carry one local hue into the biome's trees and props. Preserve recognizable skin, item rarity, status, and danger colors.

Start ordinary ground with four to seven colors. Assign each a job such as soil, blades, crevice, or worn edge. Let a multi-material object use a separate short ramp per material. Merge shades that disappear at play size. Give quiet gray surfaces a restrained mineral or reflected hue. Save the strongest light-dark jumps for characters, pickups, and gameplay cues. Keep snow light and tar dark while giving each visible internal shapes.

## Draw the material

| Asset | Pixel decisions |
| --- | --- |
| Ground | Draw in clusters on a flat midtone. Break grass into small bent tufts, mud into broad irregular patches, and shallow water into interrupted horizontal ripples. Wrap motifs across opposite tile edges. Scatter variants in a 4×4 repeat and look for conspicuous stamps. |
| Trees and buildings | Group leaves into overlapping masses. Put shadows beneath foliage, eaves, balconies, and ledges. Show wall depth with a distinct side plane. Keep large roofs quiet enough for doors and windows to read. |
| Actors and equipment | Establish the silhouette first. Group outlines around overlapping parts. Restrict a blade's brightest pixels to its working edge. Keep eyes, hands, and held items legible at play size. |
| UI and effects | Give panel centers a quiet fill and use borders to signal hierarchy. Check selected, disabled, and normal states together. Concentrate glow around its emitter. Preserve intentional effect transparency. |

Remove corner-to-corner gradients and airbrushed fades. Let geometry explain each shadow. A crystal facet can catch light on its side while a canopy casts shade directly underneath. Keep contour steps and interior marks on the same pixel grid. Remove isolated noise unless it describes a specific feature.

## Finish a batch

Work by material, biome, or animation family. Preserve source dimensions, frame order, pivots, alpha boundaries, autotile masks, and equipment attachment points. Keep palette roles stable across frames. Test directional animations and equipment overlays on the player. Check ground joins across biome boundaries and inspect a daylight and night scene at gameplay zoom. Fix competing highlights, muddy silhouettes, and repeated diagonal lighting before moving to the next family. Report which source assets changed and which checks were possible.
