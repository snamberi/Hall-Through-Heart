---
name: hth-boss-combat
description: Design Hall Through Heart boss abilities, attack patterns and phases for top-down real-time combat - attack specs in frames with windup/active/recovery, reactable telegraphs and ground markers on the tile grid, counterplay and punish windows, pattern sequencing without unavoidable combos, phase triggers, adds, and time-to-kill targets derived from the player's real damage - with all values kept in the project's existing data format. Use when designing, tuning, reviewing or fixing a boss's moves, patterns, phases, difficulty or fairness.
---

# Boss abilities and attack patterns

Boss combat is two systems that feel like one: a **clock** (can the player see it coming and act?) and a **spreadsheet** (how long does everyone live?). Most bad boss fights are broken in exactly one of them. Design the clock first, in frames, then derive the numbers.

**Load `hth-pixel-art-style` first** (ground rules). The boss's look and core action come from `hth-boss-design`; the room from `hth-boss-arena`; the motion and effects that carry each telegraph from `hth-boss-animation-vfx`.

## Read first

- The boss sheet (question, core action, verbs, phases outline).
- The player's real kit at this point: move speed, dodge/dash (startup, distance, invulnerability if any), attack damage and rate, ranged options, healing, i-frames after hits. **Read these from the project's scripts and data**; if they aren't set yet, say so and mark every derived number as provisional.
- How existing enemies are implemented: state machine style, hitbox/hurtbox layers, where tuning values live (exported vars, `.tres` resources, JSON). Boss data goes in the same format. Don't introduce a new system.
- Physics tick rate (`physics/common/physics_ticks_per_second`, default 60) and target platforms/input devices.

## Method

1. **Restate the question** from the boss sheet. Every attack must serve it or support one that does.
2. **Move list.** 3-6 moves per phase for a boss, 2-3 for a mini-boss. For each: verb, shape of the danger area (line, cone, circle, ring, projectile pattern, charge path), what it teaches, counterplay. At least one move per phase must be punishable with a clear opening.
3. **Spec each attack** with the template below. Design in milliseconds, store in physics ticks (at 60 Hz, 1 tick ≈ 16.7 ms) so frame-rate drops don't change windows.
4. **Reaction check** for every attack (formula below). Fails get a longer telegraph or a smaller/clearer area, never "players will learn it".
5. **Sequence patterns.** A pattern is a chain of attacks with gaps. Rules:
   - Every chain leaves at least one escape route given the player's speed and dodge; prove it on a grid sketch.
   - No two attacks whose safe zones contradict each other land inside one dodge cooldown.
   - Chains end in recovery: a vulnerable window that pays off reading the pattern.
   - Randomise *which* pattern comes next from a short list, not the timing inside a pattern; avoid the same pattern twice in a row.
   - Every move appears alone before it appears combined.
6. **Phases.** Triggered by health thresholds (and optionally a scripted event). Each phase adds one idea, remixes earlier ones, and changes the arena or the boss's state visibly. Phase transitions give the player a breather (boss invulnerable during the transition, attacks cleared) and are telegraphed.
7. **Adds** (if any) are a tool for the question, not filler. Cap simultaneous attackers (an attack token: enemies request a token before attacking; without one they reposition). Adds never hide boss telegraphs.
8. **Numbers last.** Derive boss HP from a target time-to-kill and the player's effective DPS (below). Check hits-to-kill for the player too: how many mistakes may they make?
9. **Spec hand-off** in the project's data format, with a test plan. Implementation only when the user asks.

## Attack spec template

```
ATTACK: <id>            BOSS: <id>        PHASE(S): <n>     VERB: <one word>
TEACHES / QUESTION: <one line>
DANGER AREA: <shape, size in tiles, origin, aimed or fixed, tracks until tick n>
TIMING (ticks @60): windup <n> | active <n> | recovery <n>    (ms in brackets)
TELEGRAPH: <pose/anim, ground marker, sound; earliest tick visible before active>
COUNTERPLAY: <dodge through / move out / break line of sight / interrupt / out-range>
PUNISH WINDOW: <ticks, where the player should stand>
HITBOX: <no larger than the art/marker; active ticks only>
DAMAGE: <data path; value set later>      KNOCKBACK/STATUS: <...>
CANCELS INTO / FOLLOW-UPS: <list>         MUST NOT COMBO WITH: <list>
DATA LOCATION: <res://... in the project's existing format>
TEST: <how to verify: debug scene, frame step, hitbox debug draw>
```

## Timing reference (starting points, tune in playtests)

| Element | Starting value | Why |
| --- | --- | --- |
| Human visual reaction | 200-250 ms | Faster than this can only be memorised |
| Input + display latency | 50-100 ms (more on touch/TV) | Budget the worst supported setup |
| Standard boss attack telegraph | ≥ 500 ms (≈30 ticks) | Reaction + input + dodge startup + margin |
| Heavy/area boss attack telegraph | 700-1200 ms (≈42-72 ticks) | Must be read, not memorised |
| Punish window after a big attack | ≥ player's full attack string + 150 ms | So reading the pattern pays off |
| Phase transition breather | 1-3 s | Lets the player reset and notice the change |

**Reaction check:** `telegraph_ms ≥ reaction_ms + input_latency_ms + dodge_startup_ms + 100 ms margin`. Example: 250 + 80 + (player dodge startup from the project) + 100.

**Fairness:** player hurtbox a little smaller than their sprite; boss hitboxes no larger than the art and the marker; hitboxes only during active ticks; off-screen attacks always announced on-screen (edge indicator or sound) or not allowed.

## Top-down specifics

- **Ground markers on the grid.** Area telegraphs snap to tiles or to whole pixels, with crisp edges (no soft gradients) and a fill/flash that grows toward the active tick. Markers use the game's reserved danger colours and draw above floor decoration.
- **Directional tells.** In top-down the boss's facing is ambiguous unless the pose says it; aimed attacks show their line or cone.
- **Projectile patterns** read as shapes (rings with a gap, spirals, walls with holes). Gaps are at least the player's collider plus a margin. Limit simultaneous projectiles so each stays readable at the game's resolution.
- **Charges and dashes** show the full path before they move, and stop at walls or a marked point.
- **Spatial pressure** comes from the arena too: coordinate with `hth-boss-arena` so hazards and pattern safe zones don't contradict.

## Numbers (after the clock is right)

- Player effective DPS: `damage per hit × hits per second × accuracy × uptime`. If unknown, assume accuracy 0.85 and uptime 0.6-0.7 for melee and say so. Leaving out uptime makes bosses spongy.
- Target time-to-kill per phase: about 20-60 s at the expected player power for this point in the game (heuristic; tune).
- `boss_phase_HP = target_TTK × player_DPS_eff`.
- Player hits-to-die from the boss's moves: decide how many mistakes a phase allows (e.g. 3-5 hits from full health early, fewer for optional bosses).
- Healing during the fight: if the player can out-heal mistakes indefinitely, add pressure (time-gated heals, an enrage, or fewer healing chances) rather than more boss HP.
- Validate at low, expected and high player power: the strong player must not skip phases unintentionally; the weak player must be able to win by playing well.

## Review checklist

- [ ] Every attack has a spec; every spec passes the reaction check
- [ ] Each phase: one new idea, at least one punishable move, a breather on transition
- [ ] Every pattern has a proven escape route; no contradictory safe zones within one dodge cooldown
- [ ] Moves introduced alone before combined
- [ ] Telegraph markers on the grid, reserved danger colours, above decoration
- [ ] Numbers derived from the player's real kit, marked provisional where the kit isn't final
- [ ] All values live in the project's existing data format; no new systems or dependencies

## References

- `references/boss-patterns.md`: pattern building blocks and phase recipes for top-down bosses.
- `NOTICE.md`: sources.
