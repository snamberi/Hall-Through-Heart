# Planning the 8-colour budget

Assign every slot a job before drawing. If you can't name a slot's job, it's the slot to cut. Colours below are roles, not values: take actual colours from the project palette.

## Slot roles

| Role | What it does | Notes |
| --- | --- | --- |
| Outline | Separates the asset from any background | Dark, saturated, hue-shifted. Can double as the deepest shadow. |
| Shadow (deep) | Cast shadow areas, crevices | Cooler hue than the mid. |
| Turning edge | Where lit face turns into shadow | Often the missing slot when forms read flat. |
| Mid / base | The material's local colour | Largest area. |
| Light | Lit faces | Warmer hue than the mid. |
| Highlight | Specular glints, top edges | Tiny areas; one pixel on glass, metal, eyes. |
| Accent | Identity or meaning: a door colour, a boss's eye, a heart motif | Keep rare so it reads. Should not collide with the game's danger or interactable colours. |

## Worked slot plans

**Small prop (chair, barrel, pot) - 4 to 5 colours**
outline · shadow · mid · light · (highlight). Leaves room for a palette-swap variant inside the same budget.

**Building exterior - 8 colours, two or three materials**
1 outline · 2 roof shadow = wall deep shadow (shared) · 3 roof mid · 4 roof light · 5 wall mid · 6 wall light · 7 wood/door mid (its dark = slot 2) · 8 window/accent (also the highlight).
Sharing the dark between roof, wall and wood is what makes 8 colours enough for a multi-material building.

**Interior floor or wall tile - 3 to 5 colours**
Lower contrast than props and actors so furniture and characters sit on top of it.

**Boss - 8 colours, one sprite sheet**
1 outline · 2 deep shadow · 3 body mid · 4 body light · 5 secondary material mid (armour, cloth, bark...) · 6 secondary light · 7 signature accent (eyes, core, heart) · 8 highlight.
Telegraph and attack effects are separate assets with their own budget, so the boss's 8 stay spent on form.

**Effect (slash, burst, telegraph marker) - 3 to 5 colours**
outline or dark edge · core (brightest) · mid · edge. Separate from the actor that casts it.

## When 8 isn't enough

1. Share darks between materials.
2. Let the outline be the deepest shadow.
3. Drop the highlight where the light colour already reads.
4. Split the asset where the game would split it anyway (roof layer vs wall layer, boss body vs detachable weapon vs effect), each with its own 8. Only if the engine scene already treats them as separate nodes.
5. Dither two existing slots instead of adding a ninth, if the references use dithering.

Never solve it by adding a ninth colour "just this once".

## Palette swaps and variants

Night, damage states, faction or seasonal variants: recolour slot by slot, keeping the same slot roles and count. Keep each material on its own slots if it needs to recolour independently (a roof that changes per district can't share a slot with the walls that don't).
