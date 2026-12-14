---
name: hth-environment-art
description: Create Hall Through Heart (HTH) environment art — tilesets, autotiles, platforms, walls, floors, halls and interiors, props, foliage, rocks, water, skies and parallax backgrounds — that tiles seamlessly, reads clearly behind gameplay, and avoids boxy, repetitive, noise-textured results. Use for any level art, background, scene composition, tile, terrain transition or set-dressing prop in HTH.
---

# HTH environment art

Prerequisites: `hth-pixel-art-fundamentals` + `STYLE.md`. Deep rules in
`pixel-art-rules/references/`: `66-tiles-and-autotiling` (always for tiles),
`65-ground-rocks-grass`, `67-architecture-and-interiors` (HTH halls!),
`63-trees-and-foliage`, `64-water`, `60-skies-and-atmosphere`,
`61-landscapes-and-terrain`, `62-parallax-backgrounds`, `91-composition-and-scenes`,
`70-perspective`, `73-props-and-items`, `24-lighting-scenarios`.

## Banned

- Brick walls as a perfect grid of identical rectangles.
- Texture as random noise pixels ("salt and pepper" grass and stone).
- A single standout feature on a repeating tile (becomes wallpaper polka dots).
- Backgrounds with the same contrast/saturation as the play layer.
- Rocks and bushes as circles/ellipses; clouds as overlapping circles.

## Readability hierarchy (the most important rule)

Play layer (characters, enemies, hazards, pickups) > interactive terrain
(platforms, walls you collide with) > decoration > background > far background.

- Each step back: lower contrast, lower saturation, values pulled toward the
  sky/fog colour, less detail, no outlines (STYLE.md).
- Walkable surfaces get the strongest top-edge highlight in the tileset — the
  player must see where they can stand.
- Reserve the HTH "heart" accent hue for gameplay-relevant things only.

## Tiles

1. Plan the set before drawing: base fill, top edge, side edges, outer corners,
   inner corners, slopes, single-tile platform, decorative variants.
2. Draw the **base fill tile** with **wrap mode on** (`set_wrap_mode` in
   pixel-art MCP; `pixel_shift_canvas wrap=true` by half a tile in pixelart MCP to
   reveal seams). Fix seams, shift back. Run `check_seams`.
3. Texture follows *structure*: stones have shape, a lit top plane and a shadow
   side; mortar is the shadow between them; grass grows in clumps of 2–4 blades
   with tips catching light. Low detail density in the centre, more at edges.
4. Transitions: draw full, edge, outer corner, inner corner, then
   `create_transition_set` / `generate_autotile` (corner15 or blob47) and
   `check_transition_set`. Preview a real map with `render_terrain_preview` /
   `render_tiled`.
5. Make 2–4 **variants** of the base tile (one crack, one moss patch, one
   missing stone) and scatter them to break repetition. Variants share every
   edge pixel with the base.

## Halls, architecture, interiors

- Masonry: courses get irregular — vary block width 20–40 %, stagger joints,
  chip 1–2 corners per tile, one darker block per few. Mortar lines are 1 px,
  broken where blocks touch.
- Arches and columns: build the curve with `pixel_draw_curve` or a clean
  staircase (runs 1,1,2,3,4… mirrored), shade as cylinders (`cylinder_upright`)
  then hand-correct; capitals/bases are distinct shapes, not stacked rectangles.
- Depth in side-view halls: back wall darker and cooler, a 1–2 px contact
  shadow where floor meets wall, foreground pillars dark silhouettes.
- Light sources (torches, windows, magic): a pool of warmer, lighter value on
  nearby surfaces with a hard-edged falloff in 2–3 steps (no smooth gradient).

## Props & foliage

- Props sit on the ground: contact shadow 1–2 px, perspective matching the tile view.
- Trees and bushes: big silhouette lobes (3–5 clumps), shade each clump as a form
  (`pixel_shade_region mode="form"`), sky holes through the canopy, trunk tapers and forks.
- Rocks: faceted polygons (`pixel_draw_polygon`) with a lit top plane, mid side
  plane, dark base; moss/grass overlaps their bottom edge.

## Backgrounds, sky, parallax

- 3–5 parallax planes, each with its own value band; far planes have simplified
  silhouettes and 2–3 colours.
- Each layer tiles horizontally: width = multiple of the scroll period; check
  the wrap seam by shifting half the width.
- Skies: 3–6 flat colour bands or sparse ordered dither between bands (STYLE.md);
  clouds are flat-bottomed, lobed tops, lit from STYLE.md's light.
- Water: a depth ramp, a horizon/surface highlight line, reflections broken
  into horizontal dashes, animated by shifting highlight clusters, not the whole surface.

## Composition check

Render a mock screen (`render_in_context` / compose tiles + a character): does
the character pop? Can you see every platform edge? Is the eye led toward the
path forward? Squint test: the play layer should still separate from the background.

## Review

`hth_qa.py` on individual props (tiles legitimately fill their bbox — ignore
the rectangle blocker for full tiles only), `check_seams`/`check_transition_set`
clean, tiled preview with no visible repetition pattern at 3×3, then `hth-art-review`.
