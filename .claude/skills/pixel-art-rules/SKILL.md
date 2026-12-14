---
name: pixel-art-rules
description: Reference library of 62 concrete pixel-art craft rules with ~400 copy-ready text-grid templates — palette and hue-shifted ramps, shading and light, silhouettes, outlines, lines/curves, clusters, anti-aliasing, dithering, readability, materials, proportions, anatomy and pose, heads/faces/eyes/hands/hair/clothing, character design, views, timing, idle/walk/run/jump/attack animation, secondary motion, quadrupeds, birds, monsters, skies, terrain, parallax, foliage, water, tiles, architecture, perspective, isometric, props, vehicles, VFX, impacts, particles, UI, fonts, era styles, composition, and the tells of generated art. Read the matching file BEFORE drawing any subject, and read 07-review-checklist + 92-generated-art-tells before calling any pixel art finished. Use with any pixel-art tool (pixelart MCP, pixel-art MCP, pixel-art-studio scripts).
---

# Pixel-art rules (reference library)

The rule files in `references/` come from the MIT-licensed knowledge base of
[with-pebbly/aseprite-ai-artist](https://github.com/with-pebbly/aseprite-ai-artist)
(commit `cd1bd2f`, see `LICENSE`). They are tool-agnostic craft: size budgets,
procedures, common mistakes and grid templates. **Aseprite is not required.**

## How to use

1. Before drawing a subject, open the file(s) for it from the routing table and
   follow the rules for your canvas size (most files have a "By size" table).
2. Copy grid templates instead of improvising shapes. Each template looks like:

   ````
   ```grid anatomy-loa-guides-32
   G = line-of-action  #e0506a
   ---
   ....G....
   ````

   Lines above `---` are the legend (`char = name #hex`); rows below are pixels,
   `.` = transparent. Feed them straight to:
   - **pixelart MCP** `pixel_paint_grid` → `rows` = the rows, `legend` = `{char: hex}` (omit `.`)
   - **pixel-art MCP** `draw_grid` → same rows, `legend` = `{char: paletteIndex}` (never put `.` in the legend)
   - **pixel-art-studio** → loop over rows and `s.px(x, y, color)`
   Recolour the legend to the HTH palette; keep the shapes.
3. `rules://NN-name` inside a file means `references/NN-name.md`.
4. Some files mention Aseprite-plugin tools (`preflight`, `sprite_info`, `draw`,
   `validate`, `look`). Translate: `sprite_info` → `pixel_canvas_info` / `get_document_info`;
   `look` → `pixel_view_canvas` / `render_preview`; `validate` → `pixel_lint` /
   `find_orphan_pixels` + `07-review-checklist.md` by eye.

## Routing

| Topic | Files |
|---|---|
| Core discipline (always) | `00-core-principles`, `01-palette-and-color`, `02-shading-and-light`, `03-silhouette-and-form`, `04-outlines-and-edges` |
| Pixel clustering & line quality | `10-lines-and-curves`, `11-clusters-and-noise`, `12-anti-aliasing`, `13-dithering-and-texture`, `14-readability-and-scale` |
| Colour theory & materials | `20-color-for-pixel-art`, `21-limited-and-platform-palettes`, `22-materials-hard` (metal, stone, wood, gems), `23-materials-soft` (cloth, skin, hair, fur, slime) |
| Lighting & shading | `02-shading-and-light`, `24-lighting-scenarios`, `72-3d-forms` |
| Characters: anatomy, proportions, poses | `30-proportions-by-size`, `31-anatomy-and-pose`, `32-heads-and-faces`, `33-eyes-and-expressions`, `34-hands-and-feet`, `35-hair-and-clothing`, `36-character-design`, `37-views-and-directions`, `38-portraits` |
| Animation | `05-animation`, `06-layers-and-rigging`, `40-timing-and-spacing`, `41-idle-and-breathing`, `42-walk-and-run`, `43-jump-fall-land`, `44-attacks-and-impacts`, `45-secondary-motion`, `46-subpixel-animation`, `47-top-down-animation` |
| Creatures & bosses | `50-quadrupeds`, `51-animal-gaits`, `52-birds-and-flight`, `53-small-creatures`, `54-monster-design` |
| Environments | `60-skies-and-atmosphere`, `61-landscapes-and-terrain`, `62-parallax-backgrounds`, `63-trees-and-foliage`, `64-water`, `65-ground-rocks-grass`, `66-tiles-and-autotiling`, `67-architecture-and-interiors`, `91-composition-and-scenes` |
| Objects, weapons, armour, perspective | `70-perspective`, `71-isometric`, `72-3d-forms`, `73-props-and-items`, `74-vehicles-and-machines`, `75-rotation-and-turnarounds`, `22-materials-hard` |
| Visual effects & game feel | `80-vfx-fire-smoke-magic`, `81-impacts-and-game-feel`, `82-particles-and-weather` |
| UI | `83-ui-and-icons`, `84-bitmap-fonts` |
| Style & quality control | `90-platform-styles`, `07-review-checklist`, `92-generated-art-tells` |

Finding a template fast: `grep -n '```grid' references/*.md` lists every template
name; names end in the canvas size they were drawn for (`-16`, `-32`, …).
