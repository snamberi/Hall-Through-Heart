---
name: hth-boss-animation-vfx
description: Plan, specify and review Hall Through Heart boss animations and visual effects in true-grid pixel art for Godot - frame-by-frame poses on the pixel grid, anticipation/contact/recovery timing in frames, telegraph animations matched to attack specs, hit flash, screen shake and hitstop in whole pixels, pixel particles and effect sprites within 8 colours each, phase transitions, and boss entrance and death sequences, using only Godot's built-in nodes. Use when designing, timing, drawing, implementing (when asked) or reviewing any boss animation, attack effect, telegraph visual or boss-fight game feel.
---

# Boss animations and visual effects

The bar: **every boss moment reads in one look at game size, lands on the frame the attack does, and stays inside the pixel rules.** Motion carries the telegraph; effects carry the impact; neither may blur the grid.

**Load `hth-pixel-art-style` first** (rules, no game edits unless asked). Timings come from `hth-boss-combat`'s attack specs; look and colour slots from `hth-boss-design`.

## Read first

- The boss sheet (key pose from the core action, state reads, 8-slot plan) and every attack spec (windup/active/recovery ticks).
- How the project animates now: `AnimatedSprite2D` + `SpriteFrames`, `AnimationPlayer` on a `Sprite2D` frame property, `AnimationTree`, existing hit-flash shader or modulate, existing camera shake, existing hitstop. Reuse what exists. No addons, no new shader frameworks.
- The animation frame rate convention used by existing sprites (e.g. 8, 10 or 12 fps for sprites while physics runs at 60). Boss animation uses the same convention unless the user agrees otherwise.
- Project 2D pixel-snap settings (report them; don't change them).

## Pixel-grid motion rules

- **Animation is drawn frames**, not transforms. No scaling, free rotation or skew on pixel sprites at runtime. Squash and stretch are drawn as frames.
- **Whole-pixel movement**: positions, shakes and offsets land on whole logical pixels.
- **Every frame obeys the 8 colours** of the sheet (checker with `--frame WxH`). No in-between colours from blending.
- **Hold frames** carry weight: a long hold on the windup's peak pose sells the telegraph better than more frames.
- **Smears and multiples** (drawn motion blur) are fine as drawn frames in the palette; no runtime motion blur.
- **Silhouette change** between key poses must read at game size; tiny pixel shifts don't read.

## Animation list (per boss)

| Clip | Purpose | Notes |
| --- | --- | --- |
| idle | Presence, breathing, habit | Loop; shows "waiting" habit from the sheet |
| move | Locomotion per facing | Facings match project convention |
| windup_<attack> | The telegraph | Duration = attack spec windup; peak pose = clearest silhouette |
| active_<attack> | The hit | Short; contact frame marked for sound and hitstop |
| recover_<attack> | Punish window | Visibly vulnerable pose |
| hurt / stagger | Feedback | Very short; must not hide the next telegraph |
| phase_transition | State change | During the combat breather; ends in the new state's idle |
| entrance | Reveal | Shows core action or signature |
| death | Payoff | See sequence below |

Frame counts come from the attack spec ticks and the sprite fps: `frames ≈ duration_ms / (1000 / sprite_fps)`, rounded so the contact frame lands on the active tick. Write a timing table per clip (frame → ms → event).

## Effect rules

- **Effects are separate assets** (their own sheets, up to 8 colours each) on their own nodes, not painted into the boss sheet.
- **Three beats**: anticipation → contact → dissipation. Contact is short (1-3 frames at 60 fps-equivalent) and brightest; dissipation is longer and gives the eye time.
- **Shape language**: boss/danger effects spiky and hard-edged; player-friendly effects round. Telegraphs use the game's reserved danger colours.
- **Hierarchy by strength**: standard hits small and short; the core action and the desperation attack biggest. Save the strongest flash, shake and hitstop for the strongest moments.
- **Value first**: build the effect in 3 values and test at game size before colouring from the palette.
- **No off-palette blending**: avoid additive or soft alpha that creates new colours; use opaque palette pixels, dithering or stepped alpha (fully on/off). If the project already uses additive light for specific effects, follow that precedent and say so.
- **Particles**: `GPUParticles2D`/`CPUParticles2D` with a 1-pixel or small pixel-art texture, palette colours per particle (colour ramp with constant steps, not smooth gradients), positions effectively on the grid at the game's resolution. Keep counts modest; frequent effects get the tightest budget.

## Game-feel devices (pixel-safe)

| Device | Pixel-safe version | Starting values (tune) |
| --- | --- | --- |
| Hit flash | Swap the sprite to one palette colour (lightest slot or a reserved flash colour) via the project's existing shader or a palette-swap; not a blend toward white | 1-3 frames |
| Hitstop | Pause the boss and player animations on contact (e.g. `speed_scale = 0`); effects keep playing; never change `Engine.time_scale` for this if the project's logic would be affected | standard 2-4 frames, heavy 6-10, boss death 10+ |
| Screen shake | Trauma model (add per event, decay over time, amplitude = trauma²), offsets rounded to whole pixels, smooth noise for direction | heavy hit 2-4 px max, boss slam/entrance 4-6 px |
| Squash/stretch | Drawn frames only | — |
| Knockback | Whole-pixel steps, eased by frames | — |

Starting beat values (60 fps frames; tune by eye at game size):

| Moment | Anticipation | Contact | Dissipation | Hitstop | Shake |
| --- | --- | --- | --- | --- | --- |
| Boss standard hit | per attack spec | 1-2 | 6-12 | 2-4 | small |
| Boss heavy/area | per attack spec | 2-3 | 12-20 | 4-6 | medium |
| Phase transition | 12-30 | 3-6 | 20-40 | 6 | medium |
| Boss entrance | 30-60 | 10-20 | 20-40 | none | medium-large |
| Boss death | empty pause 6-18 | 6 | 60-90 (break-up, settle) | 10+ | large, then calm |

## Sequences

- **Entrance**: the room is read first (see `hth-boss-arena`), then the boss's signature (sound, shape), then the key pose from the core action, then the fight starts. Keep it short on retries.
- **Phase transition**: boss invulnerable, attacks cleared, a clear state change (pose, palette or part swap within the 8 slots), the new phase's first move telegraphed generously.
- **Death**: a short silence/stillness before the final break, then the release (break-up into pixel debris or the story's equivalent), then calm. The strongest moment of the fight.

## Workflow

1. Timing table per clip from the attack specs.
2. Key poses only (blocking) at game size; check silhouettes and readability.
3. In-betweens and holds; smears where motion is fast.
4. Effects in 3 values, then palette.
5. Checker on every sheet (`--frame`), review at game size next to the player.
6. Spec for implementation (node setup, clip names, call/method tracks for hitbox on/off and sound, contact frames). Implementing in the game only when the user asks.

## Review checklist

- [ ] Every frame of every sheet passes the checker; effects have their own ≤8-colour sheets
- [ ] No runtime scale/rotation/skew on pixel sprites; all offsets whole pixels
- [ ] Windup lengths match the attack specs; contact frames line up with active ticks and sound
- [ ] Telegraph poses are the clearest silhouettes; recover poses look vulnerable
- [ ] Flash/hitstop/shake strength scales with the moment; no off-palette blending
- [ ] Uses only Godot built-in nodes and the project's existing shaders/systems
- [ ] Entrance, phase transitions and death follow the sequences

## References

- `NOTICE.md`: sources.
