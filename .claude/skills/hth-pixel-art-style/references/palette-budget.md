# Planning the palette

There is **no colour cap** any more (the user removed the 8-colour rule in
December 2026; see `fantasy-look.md`). Plan ramps, not a count.

## Ramps per material

| Material size | Tones |
| --- | --- |
| A few pixels (an earring, a buckle) | 2-3 |
| A part (a cape, a pouch, a mushroom) | 3-4 |
| The main body (skin, fur, slime) | 5-6 |

Each ramp: deep (cool, toward blue/violet) · shade · base · light (warm) ·
shine (a few pixels only). Write the ramps down before drawing.

## Roles that still matter

| Role | What it does |
| --- | --- |
| Outline | Very dark, saturated, hue-shifted; one per creature, or one per material for selective outlining. Never `#000000`. |
| Turning edge | The darkest value where the lit face turns into shadow. |
| Rim / reflected light | A lighter tone on the shadow side of round forms (slime, fur). |
| Emissive | Eyes, runes, magic: the most saturated, brightest colours on the sprite. |
| Accent | Identity: a red cape, a skull charm. Keep rare so it reads. |

## Keep it clean

- No near-duplicate colours (two tones the eye can't tell apart).
- No soft gradients or per-pixel noise: every tone is a readable cluster.
- Effects and telegraphs are still separate assets.
