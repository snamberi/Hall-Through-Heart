---
name: hth-art-review
description: Cold, critical quality-control review of Hall Through Heart (HTH) pixel art before it is called finished — silhouettes, primitive-shape tells, anatomy, lighting, colour, clustering, line quality, readability, consistency with the HTH style sheet, and animation timing. Use after drawing or editing any HTH sprite, tile, effect or animation, when the user asks for feedback/critique/QA, or when comparing two versions to pick the better one.
---

# HTH art review (quality control)

Review as a critic who did **not** draw the piece. If possible, run this in a
fresh subagent given only the image paths, `STYLE.md` and this file — the
artist always sees what they meant, not what is there.

## Inputs

- 1x master PNG(s); an integer-scaled preview (4–8×) for viewing; GIF for animations.
- `hth-pixel-art-fundamentals/STYLE.md`.
- One or two finished neighbouring HTH assets for comparison, if they exist.

## Procedure

1. **Automated pass**:
   `python <skills>/hth-pixel-art-fundamentals/scripts/hth_qa.py <1x.png> --silhouette <out>.png`
   plus `pixel_lint` or `validate_document` if the art lives in an MCP canvas.
   Every BLOCKER is an automatic fail.
2. **Cold read** (before reading the brief): look at the silhouette image and
   the preview and write what you think it is, what it's doing and what
   material each part is. Compare with the brief — every mismatch is a blocker.
3. **Score 1–5 on each axis** with one concrete, located observation per score
   ("left forearm, x=12–14 y=18: parallel sides, no taper"):

| Axis | 5 looks like | Red flags |
|---|---|---|
| Silhouette | identifiable in black; asymmetric; clear negative space | blob, rectangle, ellipse, mannequin stack |
| Shape construction | authored curves/tapers; no primitive-shaped contours | circles for heads/shields, boxes for torsos/bricks |
| Anatomy / structure | line of action, tilted masses, tapered limbs, believable joints | parallel limbs, right-angle elbows, floating features |
| Light & form | one light direction; core shadow on the turn; reflected light | pillow shading, mixed light directions, flat fills |
| Colour | hue-shifted ramps; rich materials and glow accents (fantasy look); accent used with purpose | greyed-out darks, pure black/white, near-duplicates |
| Clusters & lines | clean clusters, pixel-perfect staircases, deliberate AA | speckle, banding, jaggies, L-doubles |
| Readability | reads at 1x in context; focal point obvious | detail noise, low contrast vs background |
| Consistency | matches STYLE.md and neighbours in scale, outline, palette, light | different outline weight, scale or light |
| Animation (if any) | anticipation/contact/recovery, varied timing, stable volume and pivot | pose swaps, uniform timing, sliding feet, jitter |

4. **Verdict**: `SHIP` (no axis < 4, no blockers), `FIX` (list ≤ 5 fixes
   ordered by impact, each with location and the exact change), or `REDO`
   (silhouette or construction ≤ 2 — repainting won't fix it).
5. **Fix loop**: apply fixes one at a time, highest impact first. When
   comparing before/after, show both previews unlabelled in random order and
   pick the better one *before* revealing which is new; keep the fix only if it wins.

## Common primitive tells to call out explicitly

- Any contour that is a mathematically perfect circle, ellipse or rectangle.
- Bands of shading parallel to the outline all the way round (pillow shading).
- Identical left and right halves including lighting.
- Repeated identical sub-shapes (bricks, leaves, scales, teeth) with no variation.
- Uniform line thickness on organic forms; constant-width limbs.
- Gradients with more than 5 steps in a sprite; smooth AA on the outer silhouette.

Report to the user with the scores table, the verdict, and the top fixes — not
reassurance. If it isn't SHIP, say so.
