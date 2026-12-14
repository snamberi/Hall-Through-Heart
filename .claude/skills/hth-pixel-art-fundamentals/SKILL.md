---
name: hth-pixel-art-fundamentals
description: SUPERSEDED for style by hth-dusk-forest-style (use that first). House rules and the mandatory workflow for ALL pixel art in Hall Through Heart (HTH) — sprites, characters, creatures, bosses, items, tiles, effects, UI. Use whenever drawing, editing, shading, recolouring or reviewing any HTH pixel art, before the more specific hth-* skills. Bans primitive-built art (rectangles, circles, ellipses, cubes stamped and filled), enforces silhouette-first construction, hue-shifted ramps, clustering, pixel-perfect lines, a single light direction, and the see-critique-fix loop with the hth_qa.py checker.
---

> **Superseded (December 2026).** The cute restyle below was replaced by the dusk forest look of `docs/style/target.png`. Its style rules (cute/chibi, plum outline, 2-3 tone shading, bright palette) no longer apply; follow `.claude/skills/hth-dusk-forest-style/SKILL.md`. Only the general craft rules here still hold.

# HTH pixel-art fundamentals

Read `STYLE.md` (this folder) first: it is the HTH style sheet — canvas sizes,
palette, light, outline, view. **It overrides any default in any other skill.**

The failure this skill exists to stop: art assembled from geometric primitives —
an ellipse for a head, a rectangle for a torso, a circle for a shield, a filled
box for a wall — then shaded with concentric bands. It reads as programmer art
no matter how many colours it has.

## The non-negotiables

1. **No primitive is ever a finished shape.** `draw_rect` / `draw_ellipse` /
   `pixel_draw_ellipse` / `s.circle` may be used only as *throwaway blocking* on a
   guide layer or as a starting mass that is then carved. Every final contour is
   authored: text grid rows, `pixel_draw_curve` (Bézier), `pixel_draw_polygon` /
   `draw_polygon` with ≥ 5 irregular vertices, or hand-placed `draw_path` /
   `set_pixels` runs. Exceptions: genuinely manufactured edges (a sword's blade
   edge, a floor line, a UI frame) — and even those get wear, a bevel or a taper.
2. **Silhouette first, in one colour.** Draw the whole subject as a solid mass and
   judge it in black (`hth_qa.py --silhouette`). It must be identifiable, have a
   clear line of action, varied negative space, and at least one asymmetry.
   If the silhouette fails, nothing painted on top will save it.
3. **Organic contour vocabulary: straight, C and S only — paired asymmetrically.**
   Opposite sides of a limb/body never mirror; offset their bulges 1–2 px. Taper
   every limb, tail, horn, blade. No parallel sides on living things.
4. **Lines are pixel-perfect staircases.** Runs change length smoothly
   (1,1,2,2,3,3 not 1,3,1,2); no L-shaped doubles; slopes use clean ratios
   (1:1, 1:2, 2:1, 1:3) on long edges. See `pixel-art-rules/references/10-lines-and-curves.md`.
5. **One light direction for the whole game asset set** (STYLE.md). Shade by
   *form*, never by outline: no pillow shading (bands following the outline
   inward). Light planes face the light; the core shadow sits on the turn; a
   1-px reflected-light rim on the shadow side for round forms.
6. **Hue-shifted ramps, not darker/lighter copies.** Shadows shift toward cool
   (blue/purple) and lose a little saturation; highlights shift toward warm
   (yellow) and *gain* value, not white. 3–5 steps per material. Build with
   `pixel_build_ramp` or `ramp()` then hand-check. Never pure black outside the
   outline colour, never pure white except a 1-px specular.
7. **Clusters, not noise.** Every colour region is a deliberate cluster of
   ≥ 2–3 px with a readable shape. No single stray pixels except eyes, glints,
   sparks. No 2-px-wide parallel bands ("banding"); no checkerboard dither on
   small sprites unless STYLE.md allows it.
8. **Outline by kind.** Characters, creatures and items: the one plum-navy
   OUTLINE (`#2a2140`). World art: the darkest step of each local material's
   own ramp.
   Interior lines only where forms overlap (T-junctions, never crossings).
9. **Few tones, flat clusters.** 3 tones per material (up to 4–5 on large
   things and monsters); reuse ramps across materials (skin shadow = leather
   mid, etc.). See `docs/STYLE_GUIDE.md` (the cute restyle).
10. **Readability at 1x.** Judge at 1x and 2x, not only zoomed. If a detail
    doesn't read at 1x, remove it or exaggerate it.

## The workflow (every asset)

```
brief → reference/rules → thumbnail silhouettes (2–3) → pick → silhouette (1 colour)
→ flats (one colour per material) → form shading → selout → details/accents
→ cleanup (AA, orphans, banding) → QA (hth_qa.py + eyes + hth-art-review) → export
```

1. **Brief** (write it down in 5 lines): subject, gameplay role, canvas size,
   view, the one thing a player must read at a glance.
2. **Rules (mandatory, not optional)**: Read at least 2 matching
   `pixel-art-rules/references/*.md` files (routing table in that skill) plus
   `00-core-principles.md`, and the specific hth-* skill. Copy their grid
   templates. Name the files you read in your final report.
3. **Thumbnails**: 2–3 tiny silhouettes (half size) side by side; choose the most
   readable, not the first.
4. **Author on the grid**: write the silhouette as text rows and paint it
   (`pixel_paint_grid` / `draw_grid`). Read it back (`pixel_ascii_view` /
   `read_grid`) and fix by changing characters — not by stamping new primitives.
5. **Flats → shading**: `pixel_shade_region mode=form` is a *first pass* for
   organic masses (at ≤ 32 px it is often noisy — then assign ramp steps by
   hand per plane instead); always hand-correct afterwards (core shadow placement,
   overlaps casting shadow, light-side outline breaks).
6. **LOOK after every stage**: request a preview (`preview: true`,
   `pixel_view_canvas`, `render_preview`, or Read the preview PNG) and write a
   3-line critique before moving on. Minimum two full critique/fix passes.
7. **QA**: `python ~/.claude/skills/hth-pixel-art-fundamentals/scripts/hth_qa.py <1x.png> --silhouette sil.png`
   (Windows: `python %USERPROFILE%\.claude\skills\hth-pixel-art-fundamentals\scripts\hth_qa.py ...`).
   Zero BLOCKERs required; each warning must be fixed or justified in one line.
   Also use the servers' own checks: `pixel_lint` (pixelart), `validate_document`,
   `find_orphan_pixels` and `pixel_perfect` (pixel-art), and `render_in_context`
   to see the sprite next to other assets. Then run the `hth-art-review` procedure —
   **mandatory**: never report an asset as done without its scores table and a
   `SHIP` verdict (or say plainly that it is not SHIP and why). A clean
   hth_qa.py run is necessary, not sufficient.
8. **Export**: 1x master PNG + integer-scaled preview; spritesheet + JSON for
   animation. Never hand-edit an upscaled export.

## Choosing the tool

| Need | Use |
|---|---|
| Organic shapes, curves, auto form-shading, rigged walk/run from one drawing, quick iteration | **pixelart** MCP (`pixel_batch`, `pixel_paint_grid`, `pixel_draw_curve`, `pixel_shade_region`, `pixel_define_rig`/`pixel_render_motion`, `pixel_lint`) |
| Palette-locked indexed art, layers/frames/tags, layered characters with pivots, tilesets with seam checks & autotile, icon atlases, `.aseprite` export | **pixel-art** MCP (`load_palette`, `create_document`, `draw_grid`, `shade_with_ramp`, `auto_outline`, `check_seams`, `generate_autotile`, `export_spritesheet`, `export_aseprite`) |
| Fully scripted, regenerable assets; LPC humanoid sheets; cleaning up AI/messy art; learning a style from a reference PNG | **pixel-art-studio** skill (Python build.py) |

Draw a whole stage per call (`pixel_batch`, one `draw_grid` with all rows) —
round-trips are the expensive part.

## Quick self-check (say these out loud before showing anything)

- Would the black silhouette be recognised by a stranger? Where is the asymmetry?
- Which way is the light, and does every form obey it?
- Is any final contour still a rectangle, circle or ellipse?
- Count the colours. Any near-duplicates? Any lone pixels that aren't intentional?
- Does it match neighbouring HTH assets in scale, outline, palette and light?
