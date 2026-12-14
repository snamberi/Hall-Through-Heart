---
name: hth-weapons-armor
description: Draw Hall Through Heart (HTH) weapons, armour, shields, equipment, pickups and inventory icons with believable construction, materials and readable silhouettes. Use for swords, axes, spears, bows, staffs, guns, shields, helmets, armour sets, accessories, potions, loot, icons and on-body equipment layers. Covers functional design, the grip/pivot convention, metal/wood/leather/gem material ramps, rarity tiers, icon framing and on-character fit.
---

# HTH weapons, armour & equipment

Prerequisites: `hth-pixel-art-fundamentals` + `STYLE.md`. Deep rules:
`pixel-art-rules/references/22-materials-hard` (metal, wood, gems — always),
`23-materials-soft` (leather, cloth), `73-props-and-items`, `83-ui-and-icons`,
`10-lines-and-curves`, `72-3d-forms`, `35-hair-and-clothing` (worn gear).

## Banned

- A sword = one rectangle + a rectangle crossguard.
- Shields as perfect circles/rectangles with a flat fill and a centre dot.
- Every metal sharing one grey ramp; a white highlight on every material.
- Armour drawn as a separate box on top of the body, ignoring its form.

## Functional construction

Every item is designed from how it's *held and used*:
- Parts: **grip → guard/ferrule → working end** (blade, head, limb, barrel).
  Each part differs in material, width and silhouette.
- Taper: blades narrow toward the tip with a distinct point geometry (spear
  leaf, clip point, falchion belly); hafts thicken toward the head.
- **Diagonal presentation** for icons and pickups: 45° (1:1 staircase) reads as
  the cleanest line; long weapons use a 1:1 or 2:1 slope edge consistently.
- Weight reads through mass distribution: heavy weapons put most pixels at the
  head; quick weapons are slim with a small guard.
- **Grip pivot**: record the grip pixel (`set_pivot` / JSON pivot) so held
  weapons align in every animation frame.

## Materials (hue-shifted ramps, 3–5 steps)

| Material | Ramp & rendering |
|---|---|
| Polished steel | cool blue-grey, high contrast; dark core line along the fuller; 1–2 px hard white specular on the edge facing the light; reflected light on the far edge |
| Iron / dark metal | lower contrast, desaturated; specular grey not white |
| Gold / brass | dark = red-brown, mid = ochre, light = yellow, spec = pale cream; never pure yellow everywhere |
| Wood | warm brown ramp; grain as 1-px darker lines following the shape; knots sparingly |
| Leather | warm, low contrast, soft highlights; stitching only at ≥ 32 px |
| Cloth wrap | alternating diagonal bands with 1-px shadow at each overlap |
| Gem / crystal | inverted: darkest at the top facet (light passes through), brightest at the bottom inside + 1-px sharp top specular; facets as polygon planes |
| Magic / emissive | brightest at the core, bleed 1 px of a lighter tint onto adjacent pixels; no outline on the glow |

## Armour

- Armour wraps forms: bands curve with the cylinder of the limb/torso (top edge
  of a breastplate is an arc, not a line).
- Plates overlap downward (like shingles); each lower plate casts a 1-px shadow
  on the one below.
- Keep the body silhouette readable: armour changes the silhouette at 2–3
  places max (pauldrons, helmet crest, skirt flare).
- Sets: share one ramp and one trim colour; rarity changes trim and accent, not
  the base material.

## Icons (inventory / UI)

- Canvas per STYLE.md (16×16 default), 1-px transparent safe margin, item on
  the diagonal, selout outline, consistent light, optional 1-px drop shadow
  bottom-right (`drop_shadow`).
- Use the **pixel-art** MCP icon pipeline for sets: `create_icon_set` →
  draw each → `apply_icon_style` (shared outline/shadow) → `export_icon_atlas`.
- Read test: at 1x, can a player tell sword vs dagger vs knife? If not, exaggerate the defining part.
- Rarity: tint frame/background or add a sparkle overlay — never recolour the item into mush.

## On-character equipment

- Draw held weapons on their own layer per frame with the grip pivot locked to the hand.
- Re-draw (don't rotate-filter) a weapon at each major angle: 0°, 45°, 90°,
  135°; for intermediate frames use smear frames instead (see `hth-combat-animation`).
- Hands wrap the grip: 1 px of hand colour in front of the grip, knuckles over it.

## Review

`hth_qa.py` (blades legitimately trigger the straight-run warning — justify it),
silhouette read at 1x, material check (can you tell steel from iron from
silver?), then `hth-art-review`.
