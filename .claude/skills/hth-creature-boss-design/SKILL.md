---
name: hth-creature-boss-design
description: Design and draw Hall Through Heart (HTH) creatures, monsters, enemies and bosses with organic silhouettes, believable anatomy and clear gameplay readability. Use for any non-humanoid or monstrous sprite — beasts, quadrupeds, birds, insects, slimes, ghosts, undead, golems, multi-part bosses, boss phases and weak points. Covers shape language, the one-idea rule, anatomy borrowing from real animals, scale tiers, telegraph poses, layered/multi-part boss construction and phase variants.
---

# HTH creature & boss design

Prerequisites: `hth-pixel-art-fundamentals` + `STYLE.md`. Deep rules in
`pixel-art-rules/references/`: `54-monster-design` (always), `50-quadrupeds`,
`51-animal-gaits`, `52-birds-and-flight`, `53-small-creatures`,
`23-materials-soft` (fur, slime, flesh), `22-materials-hard` (shell, bone, stone),
`14-readability-and-scale`, `91-composition-and-scenes` (bosses fill a scene).

## Banned

- A pile of scary parts: horns + wings + tentacles + spikes on one body.
- A blob (ellipse) with legs as rectangles underneath — "a table".
- Bilateral symmetry in a side-view creature; both eyes visible in profile.
- Detail spread evenly; noise texture standing in for fur/scales.
- A boss that is just a scaled-up enemy sprite (pixels doubled).

## Design procedure

1. **One idea** (write it in ≤ 8 words): "a moth that wears a lantern",
   "a grief-swollen knight's hound". Every feature serves it.
2. **Gameplay read**: what must the player know instantly — where it attacks
   from, where it's weak, how big its hitbox is? Put the danger in the
   silhouette (claws, maw, stinger) and the weak point in a contrasting colour/value.
3. **Real anatomy donor**: pick 1–2 real animals and keep their skeleton logic
   (leg joints, where the weight sits, how it breathes). Quadruped legs: the
   back leg's "knee" is the ankle (hock) and points backward; front leg's wrist
   bends forward. Birds' visible "knee" is the ankle. See `50`/`52`.
4. **Shape language**: dominant primary shape + secondary + tertiary in
   size ratio ~ 60/30/10. Round = harmless/bouncy, square = tanky, triangle/spike
   = fast/dangerous. Contrast big calm masses with one area of small busy detail
   (the face/maw/weak point).
5. **Thumbnail 3–5 silhouettes** at half size via grid rows; pick by readability
   and distinctness from the other HTH enemies.
6. **Build**: silhouette (one colour) → flats per material → form shading
   (`pixel_shade_region mode="form"` for organic masses, hand-corrected) →
   selout → face/eyes last. Eyes are the focal point: brightest contrast near them.

## Scale tiers (cell sizes from STYLE.md)

| Tier | Cell | Detail budget | Notes |
|---|---|---|---|
| Fodder | 16–32 | silhouette + 1 accent | readable in a crowd; strong value contrast vs background |
| Standard | 32–48 | + 1 material texture, face | 2–3 unique frames of personality (idle) |
| Elite | 48–64 | + armour/variant parts | recolour + one silhouette change vs the standard version |
| Boss | 96–128+ | multi-part, phases | build as parts on layers; each part ≤ 64 px for animation |

## Boss construction

- **Parts, not a picture**: head, jaw, torso, each limb, tail/wings, weak point
  and FX on separate layers/parts (`create_document kind="character"` with custom
  `parts`, `set_pivot`, `define_rig_part`, `define_pose`) so attacks animate by
  rotating/offsetting parts. Rotations > 15° need redraws, not rotation filters
  (`75-rotation-and-turnarounds`).
- **Telegraph poses**: every attack has a held, exaggerated wind-up pose that
  differs in silhouette from idle (see `hth-combat-animation`).
- **Weak point**: highest-contrast or emissive colour on the sprite, visible
  in all phases; hidden/exposed state is a part swap.
- **Phases**: phase 2/3 change the silhouette (broken horn, exposed core, cape
  torn) and the palette temperature (hotter/more saturated), not only a tint.
- **Scale cues**: small repeated details (teeth, plates, scales) at the same
  pixel size as on normal sprites make a boss feel *big*; scaled-up pixels make
  it feel *zoomed*.

## Materials quick guide

- Fur/hair: clumps with pointed tips along the silhouette, 2–3 clump rows, shade per clump.
- Scales/plates: shade the *form* first, then indicate 3–6 plates in the light→core
  transition only; none in deep shadow or full light.
- Slime/ectoplasm: high-value specular blob + soft inner core, translucent edge
  one step lighter than body, subsurface warm tint near the light.
- Bone/chitin: hard bevel highlights, crisp core shadow, cool dark cracks.
- Ghost/ethereal: no outline or a light outline, value ramp toward the edges, few colours.

## Review

`hth_qa.py` (no blockers), black-silhouette read test against 2 other HTH enemies
(must be distinguishable), and `hth-art-review`. Answer: what is the one idea?
Where is the danger? Where is the weak point? If any answer isn't obvious in
the silhouette, redesign before polishing.
