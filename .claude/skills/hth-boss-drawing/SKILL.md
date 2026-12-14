---
name: hth-boss-drawing
description: Draw, animate and check a Hall Through Heart boss sheet in code (tools/bosses/, paint.py, humanoid.py) after its concept is set with hth-boss-design: big, chunky, many-coloured and properly scary, built from angular plates, never round blobs. Use whenever a boss is drawn, redrawn, given new moves, a pattern or an arena, or when the user says a boss is not big, detailed or scary enough.
---

# Hall Through Heart bosses

A boss is the one picture in the game allowed to break the small-sprite rules.
It is drawn at its own size in `tools/bosses/<name>.py`, painted with
`tools/bosses/paint.py`, and written by `python3 tools/bosses/__init__.py NAME`
to `assets/sprites/bosses/<name>.png`. The Hollow King
(`tools/bosses/hollow_king.py`) is the template the user approved: read it
before drawing another.

Walking, weapon-holding bosses share the king's machinery through
`tools/bosses/humanoid.py`: a `Rig` (leg, chest, arm and weapon lengths,
`hover` for floaters), `skeleton`, `fallen`, the king's approved animation
set (`anims()`, a deep copy each boss may adjust), and the shared smear,
hand fire, dust, motes, spike (`cone`), cape and weapon fit (`reach`) in the
boss's own colours. Such a boss (`sword_keeper.py`, `sunless_prophet.py`,
`pale_matron.py`) only brings its materials and parts. In BossDB it uses
`"rows": HUMANOID_ROWS` and `DRAWN_ROWS` `HUMANOID_SHEET`. Parts laid
out sideways from the body (extra arms, veils, skirts) are not turned by
the fall: start the death row further left (`bx`) so they stay in frame.

References the user sends are only references. Draw our own design in our own
code; the one exception is a picture of **our own** design that the user
asks for ("make this"): then match it closely.

## Size

* Frame **384 x 384**, feet on row **356**, middle on column 192, facing right.
  The sheet is 8 frames across (the game reads the frame size as width / 8).
* The body stands **5-8 times the player** (the player is 32 px): about
  160-260 px from sole to crown, plus weapon. Design units scaled by `K`
  (the king uses `K = 1.75`) so proportions stay readable in the code.
* Wide, heavy silhouette: shoulders at least twice the hip width, a weapon
  as long as the body is tall, a cape or mass that widens to the ground.
* Bosses are exempt from the one-tile rule. Nothing may touch the frame's
  sides or top in any frame (`clipped`).
* `scripts/enemies/boss_db.gd`: `"art"`, `"ground": 356`, `"radius"` (about a
  third of the body's width; the king is 36), `"color"` = the boss's glow colour
  (it tints telegraphs and the health bar).

## No circles

The user said "u are using wayy too much circles looks bad". A boss is
built from **angular plates and facets**:

| Use | For |
| --- | --- |
| `plate(pts, m)` | armour plates, lames, belts, collars: flat, lower part a tone darker, bright top-left bevel, dark bottom-right bevel |
| `slab(a, b, w0, w1, m)` | limbs, two faces with bevelled ends |
| `facet(pts, m, normal)` | one flat face of one tone (blades, crowns, spikes) |
| `chisel(centre, outer, m)` | knuckles, knee cops, skulls: faces fanned out to the outline |
| `poly(pts, m)` | cloth, capes, flames |

`blob` and `tube` exist but are not for bosses. A round thing (a skull, a
fist) is still cut into 3-6 faces with `chisel`. Pauldrons are stacked
`plate`s with spikes, not domes; a single chiselled lump reads as a rock.

## Colour

* About **112 colours per sheet** (`BUDGET = 112` in the boss module), seven
  tones per material: `mat(light, mid, dark)` makes them hue-shifted (cool
  violet shadows, warm lights, a glint). `Mat.far(k)` is the same material
  for the far side, darker.
* Use many materials: dark iron, edged steel, mail, rust, gold, bone, cloth,
  leather, blood, and one glow colour. The body stays **dark in value**; the
  brightest pixels are kept for the glow and the weapon's edge.
* Outlines are 1 px and **coloured**, never black: each material's own dark
  tone, lifted to at least luminance 30 (`coloured_line`). `finish()` keeps the
  deepest tones from touching the outline. Inner part edges use the front
  part's line colour (`sep=True`).

## Scary checklist

Check every one before showing the user:

1. **A face that looks at the player**: front three-quarter view, the face
   never hidden by a pauldron or weapon.
2. **One glowing eye or core** as the single brightest point, with spill
   (`glow(pt, colour, spill)`): the faces near it step up a tone and take its
   colour; the reach is ragged, never a clean circle.
3. **Teeth or a grille, a jaw that moves** (opens on wind-ups and roars).
4. **Spikes**: on pauldrons, knees, elbows, crown, weapon guard and pommel.
5. **Trophies**: skulls on the belt and pauldron, broken spears and arrows
   stuck in the back.
6. **Wounds and wear**: ember cracks (`ember`), rust stains (`stain`), blood
   on the weapon and cloth hem (`stain`, `streak`), dents, scratches, rivets.
7. **Torn cloth**: a cape with fanned folds, holes and a ragged hem, flaring
   with the motion.
8. **A visible inside**: a hole in the chest or helm showing the glow (the
   king's ribs and grave-fire).
9. **Rim light** from behind in the glow colour (`b.rim = (colour, 0.3)`).
10. **Hunched and heavy**: head forward and low between the shoulders,
    knees bent, weight shown.

## Chunky detail

Every plate gets something: rivets on its rim, a dent, a scratch, a crack.
Chains between belt plates. Runes cut into the blade with a glow at one
point. Clawed sabatons and gauntlets. Detail sits on the lit faces where it
reads; shadow faces stay quieter. Check at zoom 1 that the detail still reads
as shapes and not noise.

## Animation

Rows (`kit.rows_for(MOVES)`): idle 4, walk 8, windup 6, lunge 6, hurt 3,
death 8, intro 8, then each move's wind-up and strike
(`MOVES = [(name, windup_frames, strike_frames)]`).

* Poses are a dict per frame (`pose(**kw)`); a skeleton turns it into joint
  positions; `draw(p)` lays parts back to front.
* Wind-ups are slow and big (the tell the player reads): the weapon goes far
  back, the body crouches, the jaw opens, the cape lifts. Ease them
  (`(k / n) ** 0.6`) rather than lerping straight through horizontal, where a
  long weapon leaves the frame.
* Strikes: a smear (a thin crescent in the glow colour with sparks) on the
  fast frame, dust on the impact frame, then a held recovery.
* Intro: dormant (kneeling, glow off), the eye lights, he rises and roars.
  Death: the glow goes out first, then the body falls.
* Hold the weapon so it never clips: check every row, not only idle.

## Patterns and arena

* `boss_db.gd`: `"rows"` maps each attack to a sheet move; `"pattern"` is the
  move order (`+name` chains it without a pause); phases add attacks.
* Wind-up length on the sheet matches the telegraph time in
  `scripts/enemies/boss_brain.gd`; the telegraph shape matches the reach drawn.
* The fight is 1 v 1 in an arena (`scripts/world/boss_arena.gd`, the
  colosseum `scripts/world/colosseum.gd`): a gate that shuts, a lever out, an
  intro, and the boss's summons crumble when he falls.

## Verify

1. Preview rows while working:
   `kit.preview(M.draw, M.ANIMS, M.ROWS, M.SIZE, OUT, zoom=1, only=[rows])`.
   Look at every row at zoom 1 and the key frames at zoom 2.
2. Write: `python3 tools/bosses/__init__.py NAME`.
3. `python3 tools/style/check_style.py assets/sprites/bosses/NAME.png --kind boss`:
   no hard fails (`clipped`, `outline`, `colours`). `noise` warnings are
   expected from the chunky detail.
4. Reimport (`godot --headless --path . --import`, then revert changed
   `.import` files) and shoot it in the game:
   `SHOTS_OUT=<new dir> xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --rendering-driver opengl3 res://tools/screens/boss.tscn`
   (`BOSS_ID`, `BOSS_ZOOM` optional). Check size against the player, the
   telegraphs, the intro, the death and the arena.
5. Tests, commit the tool and the sheet together, push to main, show the
   user, and wait for their OK before the next boss.
