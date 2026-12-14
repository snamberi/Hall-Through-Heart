# Top-down boss pattern building blocks

Mix these to serve the boss's question. Each lists what it tests and the usual counterplay. Pick the ones that come out of the boss's core action; don't add a move because a list has it.

## Single attacks

| Block | Tests | Counterplay | Telegraph note |
| --- | --- | --- | --- |
| Melee swipe (arc in front) | Spacing | Step back or around | Pose + arc marker |
| Slam (circle at a point) | Reading position | Move out of the circle | Circle grows/fills until impact |
| Charge (line) | Lateral movement | Sidestep, then punish the recovery | Full path shown first |
| Aimed shot / beam | Movement timing | Move off the line before it locks | Line visible, locks N ticks before fire |
| Ring burst (radial projectiles with a gap) | Finding the gap | Stand in the gap / dash through | Gap visible from the start |
| Ground wave (expanding ring) | Timing | Dash through or outrun | Ring edge crisp |
| Area denial (puddle, fire, thorns) | Space management | Avoid; often lasts for a phase | Persistent floor marker distinct from decoration |
| Summon adds | Priority | Kill adds or ignore and pressure boss | Cast pose + spawn markers |
| Pull/push | Positioning under force | Move against or with it | Pose + direction particles |
| Grab (short range, slow) | Staying out of range at the wrong time | Leave the zone | Long windup |

## Pattern shapes

- **A-A-B**: repeat a move to teach it, then a variation that punishes autopilot.
- **Herd and hit**: an area denial pushes the player toward where the next attack lands; the escape route must exist and be readable.
- **Rhythm**: three beats of the same attack with a fixed gap; the gap is the punish window.
- **Cross-fire**: two attacks with compatible safe zones (a ring's gap aligned with a slam's outside) to reward reading both.
- **Breather**: a low-threat move after a demanding chain.

## Phase recipes

- **Escalate**: same moves, faster recovery, one new move. Simple and clear.
- **Transform**: the boss changes state (armour breaks, core exposed, flies, grows); movement and weak points change. Pair with a palette or part swap within its 8 colours.
- **Arena change**: the floor changes (sections collapse, water rises, hazards appear). Coordinate with `hth-boss-arena`.
- **Desperation**: the last 10-20% of HP: the core action at full strength with the biggest telegraph. The climax should be the clearest, not the most chaotic, moment.

## Anti-patterns

- Attacks that start off-screen without warning
- Random timing inside a pattern (randomise pattern choice, not windup)
- Hitboxes that linger after the visual ends
- A safe spot that trivialises the fight (fix with arena or pattern, not by removing safety everywhere)
- HP sponge phases with no new idea
- Adds that hide the boss's telegraphs
