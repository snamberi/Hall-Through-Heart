---
name: hth-dimraeth-reference
description: Hall Through Heart's art-direction reference pack (frames from a Dimraeth reel, with notes): how trees, foliage, terrain, houses, fences, farming, combat effects, night, the world map, events and parchment UI should look. Use when drawing or redrawing any of those, when deciding outlines, palette or effects, or when the user mentions Dimraeth or "the reference pack".
---

# Dimraeth reference pack

The user's art-direction reference: `references/` holds eleven frames from
a Dimraeth reel and `HTH_Dimraeth_Reference.pdf` (six pages of notes). They
are **references, never assets**: frames carry the reel's captions, and
nothing is traced, cropped, downscaled or colour-picked into the game. Read
the frames for shape language, value structure, palette mood and density,
then draw HTH's own art in code at native size (`docs/STYLE_GUIDE.md`,
`hth-style`, `hth-pixel-art`).

| Frame | Look at it for |
| --- | --- |
| `forest.jpg` | Dense canopies, layered foliage, dark hollows, no black outlines |
| `terrain.jpg` | Warm ochre ground, irregular grass patches, pebble clusters, flowering clumps |
| `farming.jpg` | Fruit trees and bushes, root flares, tilled earth, broad-leaf bushes with berries |
| `home.jpg` | Wooden house with depth, chunky fences, gates, flower beds, pale cobble path |
| `combat.jpg` | Circular impact flashes, slash trails, floating damage numbers, compact health bars |
| `night.jpg` | Cool night grade, rain streaks, crisp sprites under smooth light |
| `map.jpg` | Illustrated regional map, dark unexplored areas, settlement icons |
| `event.jpg` | Regional event banner (title, region, objective), circular area marker |
| `character.jpg`, `trainer.jpg` | Parchment panels, diamond icons, serif small-caps headings, gold and bronze trim |
| `tree.jpg` | Skill tree on charcoal, gold branch lines, large milestone nodes |

## What it says, as rules for HTH

### Outlines (the big one)
* **Nothing is outlined in black.** Every part is edged, 1 px, in a darkened
  deep tone of **its own** material: leaves in their darkest green, bark and
  wood in dark brown, stone in dark grey-violet. Where a lit edge meets the
  sky or ground the outline may drop to the material's deep tone or vanish.
* **Terrain and ground cover have no outline at all**; patches are shaped by
  value and colour against the ground.
* Never stack two dark rings (an old outline plus a new one): one pixel.

### Foliage and trees
* A crown is **overlapping clusters of small leaf shapes**, not one disc:
  each cluster lit on its upper left (yellow-green tips), shaded on its
  lower right, with **dark blue-green hollows** between clusters.
* Edges are leafy and notched (clusters poke out), never a smooth circle.
* Greens are **earthy**: olive, sage, forest; highlights warm yellow-green;
  shadows cool blue-green, never grey.
* Trunks are thick at the foot with **spreading roots**, bark lit on the left,
  branches showing where the crown opens. Fruit and blossom are small bright
  accents (red apples, white blossom) on the lit side.
* A soft dark ground shadow sits under the crown, not only under the trunk.
* Vary silhouettes: no two species share a crown shape, and avoid the same
  diagonal shading on every sprite.

### Terrain and props
* Warm earth (ochre, umber) contrasts with dense green; transitions are
  organic and irregular. Stones lie in clusters of two or three tones.
* Fences, gates and furniture are chunky wood with visible thickness and
  dark-brown edges; flowers come in clumps of two or three colours.
* Houses show depth (a side plane, eaves, a door you can see into) in one
  consistent perspective.

### Combat, night, world and UI
* Hits: a bright circular flash with a white ring, a slash trail, damage
  numbers that float and a distinct crit style; restrained particles.
* Night: a cooler grade and rain streaks; sprites stay crisp, smooth light is
  a separate layer.
* Map: illustrated, with dark unexplored areas and clear settlement icons.
* Events: a banner with title, region and objective; a circular marker on
  the ground. Events are distinct from permanent quests.
* UI: parchment panels with bronze and gold trim, diamond icons, serif
  small-caps headings; the skill tree on charcoal with gold connectors and
  large milestone nodes. Adapt to HTH's races, classes and evolutions; do not
  copy layouts.

### Palette impressions (not extracted colours)
Earthy greens and ochres, parchment and bronze UI, charcoal skill tree, bright
gold and cool blue combat accents. Take actual colours from
`tools/style/palette.py`, adding ramps there when needed.

## How to use it

1. Open the frames for the thing you are drawing and note silhouette, value
   pattern, outline treatment and density. Write those down before drawing.
2. Draw HTH's own art in its tool (`hth-art-pipeline`), at native size.
3. Compare your result and the frame side by side at play size; adjust value
   and outline, not by copying pixels.
4. Check with `tools/style/check_style.py` and `tools/style/preview.py`.
