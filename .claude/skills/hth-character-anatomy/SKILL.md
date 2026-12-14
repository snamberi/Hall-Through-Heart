---
name: hth-character-anatomy
description: Draw Hall Through Heart (HTH) humanoid characters — player, NPCs, humanoid enemies, portraits — with correct proportions, anatomy, gesture and poses instead of stacked primitives. Use for any human/humanoid sprite, turnaround, pose sheet, face, hands, hair, clothing or costume design in HTH. Covers head-count by canvas size, line of action, contrapposto, three masses, limb taper, hands/feet at sprite scale, faces/expressions, directions/turnarounds, and layered characters for animation.
---

# HTH character anatomy & poses

Prerequisite: `hth-pixel-art-fundamentals` (+ its `STYLE.md`). Deep rules:
`pixel-art-rules/references/30…38-*.md` — open `30-proportions-by-size`,
`31-anatomy-and-pose` and `36-character-design` every time; the others per part.

## What goes wrong (and is banned)

- Head = circle, torso = rectangle, limbs = 2-px sticks, hands = squares.
- Head, chest, hips stacked on one vertical; arms hanging parallel ("mannequin").
- Symmetric front pose with mirrored shading.
- Limbs of constant width with mitred (right-angle) elbows and knees.
- Features floating: eyes too high, no neck, feet as flat rectangles.

## Proportions (pick per STYLE.md cell size)

| Figure height | Heads | Head px | What survives |
|---|---|---|---|
| 16 px | 2–2.5 | 6–7 | head mass, hair shape, 1-px arms, 2-px legs, one accent colour |
| 24 px | 2.5–3 | 8–9 | neck implied, shoulder line, bent knee, 2-px eyes |
| 28–32 px | 3–4 | 8–10 | contrapposto, elbow/knee bends, hands as 2×2–3×3 mitts, boots with heel/toe |
| 48–64 px | 4.5–6 | 10–13 | ribcage/pelvis as separate masses, 3–4 muscle planes, fingers as 2–3 groups |

Landmarks at 32 px (from the top of the head): eyes ~45–55 % down the head;
shoulders at ~1.1 heads; crotch at ~50–55 % of figure height for heroic, ~45 % for chibi;
fingertips reach mid-thigh; elbow at waist.

## Construction order (every character, every key pose)

1. **Line of action** — one 1-px C, S or diagonal on a guide layer, ending at
   the support foot. Decide weight: which foot, or both.
2. **Three hard masses, three soft links** — head, ribcage, pelvis as
   *tapered, tilted* shapes (ribcage = egg wider at top; pelvis = bowl), joined
   by neck, waist and hip. Tilt shoulder line and hip line **opposite** ways
   (1–2 px at 32 px). Shift chest and hips horizontally by different amounts for
   twist.
3. **Limbs as tapered tubes** — 3 px at the root → 2 px at the extremity at
   32 px. Bend elbows/knees with a curved cap, never a right angle. Calf bulge
   high outside, ankle bone high inside (1-px offset).
4. **Hands and feet** — hands are mitts with a thumb notch; show *gesture*
   (open/fist/grip) not fingers. Feet: heel, arch, toe as a wedge, 1 px longer
   forward than back. Template: `34-hands-and-feet.md`.
5. **Head & face** — skull shape first (back of head wider than jaw), then the
   face plane. Eyes on the centre line, 1-px gap from brow; mouth 1 px; nose
   only as a shadow pixel. Expressions from `33-eyes-and-expressions.md`.
6. **Hair & clothing** — hair is a *silhouette* (large clumps with 2–3 pointed
   locks), not strands. Clothing follows the body: folds radiate from tension
   points (shoulder, elbow, knee, waist), drape below them; hems are never
   straight lines. Template: `35-hair-and-clothing.md`.
7. **Silhouette test** in black → flats → form shading → selout → details.

## Pose library (key HTH poses)

Draw these with the grid authoring loop; keep bone lengths constant between poses.
- **Idle / ready**: weight on back leg, front knee soft, chest leads, weapon arm
  relaxed, head 1 px forward of the chest. Not symmetrical.
- **Heroic stand**: wide base, upward triangle, chest up 1 px, chin up.
- **Crouch / anticipation**: spine C opposite to the coming action, ~15–20 % shorter, same pixel mass.
- **Reach / lunge**: straight diagonal line of action, rear leg fully extended.
- **Hurt**: head and chest thrown back opposite the hit, arms open, one foot off ground.
- **Defeated**: shoulders down 1 px, head below shoulder line, narrow base.

Posture = personality: hero leads with chest, scholar/mage with head, brute
with shoulders/fists, coward with knees, rogue with hips.

## Directions & turnarounds

- Draw the **side view first** (it reads fastest), then 3/4, front, back.
- Keep height, head size, eye line, belt line and foot line on the *same rows*
  in every facing (draw guide lines).
- Back view: no face; show hair mass and shoulder blades instead.
- Mirror left/right only for the body; re-paint lighting so the light stays
  STYLE.md's direction (a mirrored sprite has mirrored light — fix it or accept
  it consistently per STYLE.md).

## Building for animation (layered)

Use the **pixel-art** MCP `create_document kind="character"` with parts
(head, torso, arm_front, arm_back, leg_front, leg_back, weapon) and `set_pivot`
at joints, or the **pixelart** MCP rig: draw limbs in a parts bin, then
`pixel_define_rig` → `pixel_render_motion motion="walk"/"run"/"idle"`. Always
hand-fix the generated frames' contact and passing poses afterwards.
For full humanoid action sets, `pixel-art-studio`'s LPC pipeline (`references/lpc.md`).

## Character design checklist

- Readable at 1x by silhouette alone; distinct from every other HTH character.
- One dominant shape language: round = friendly, square = sturdy, triangle = danger/agile.
- One focal accent colour (HTH "heart" accent on the player; see STYLE.md).
- Costume details ≤ 3 at 32 px; each one survives at 1x.
- Proportions match the HTH cast table (same head size at the same cell size).
