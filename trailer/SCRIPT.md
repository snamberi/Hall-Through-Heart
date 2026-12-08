# Hall Through Heart: reveal trailer

**Length:** about 45 seconds · **Format:** 1920×1080, 30 fps, 2.39:1 letterbox for the film shots, opening to full frame for the title
**Footage:** real in-game footage from the game itself (Godot movie-maker), staged with the dev console. No mock-ups.
**Text:** the five Act taglines from the progression plan, so the trailer speaks in the game's own words.
**Music:** an original score written for this cut (drone → ostinato → drums → silence → braam → finale), with the game's own sounds on top: heartbeat, wind, crow, chop, thunder, swing, hit, transform.

---

## The idea

The world has a heart, and its pulse is the trailer's clock. It starts as one faint heartbeat in the dark. The beat becomes the kick drum, the kick drum becomes war drums, and at the peak everything stops for one beat before the heart *notices you*.

Each section is one of the game's Acts, and each Act gets one line of text:

| Act | Line |
|---|---|
| I · Wanderer | *Learn the land.* |
| II · Settler | *Put down roots.* |
| III · Warden | *Hold what you built.* |
| IV · Awakened | *The heart notices you.* |
| V · Heartbound | *Reach the heart.* |

---

## Shot by shot

### COLD OPEN (0:00 – 0:07)

| Time | Picture | Sound |
|---|---|---|
| 0:00 | **Black.** | One heartbeat. A long pause. A second one. |
| 0:01.5 | Text fades up, ivory on black: ***Every land has a heart.*** | A low drone swells underneath. |
| 0:04 | **SHOT 1: The night vista.** The title-screen castle and moon, built from its four parallax layers. The camera pushes in slowly while fog drifts and stars glint. | Wind. A crow, far off. |

### ACT I · WANDERER (0:07 – 0:12)

| Time | Picture | Sound |
|---|---|---|
| 0:07 | **SHOT 2: Morning at the Sanctuary.** The hero walks out across the stone plaza between the braziers. | A plucked ostinato starts, with the heartbeat as its kick. |
| 0:08.5 | Text: ***Learn the land.*** | |
| 0:09.5 | **SHOT 3: Forest.** Tall trees sway and leaves fall. The hero runs through the woods. | Footsteps on grass, birdsong. |

### ACT II · SETTLER (0:12 – 0:17)

| Time | Picture | Sound |
|---|---|---|
| 0:12 | **SHOT 4: Village at dusk.** Houses with lit windows, smoking chimneys, villagers. The hero passes through. | Strings join. |
| 0:14 | Text: ***Put down roots.*** | |
| 0:15 | **SHOT 5: Golden hour.** A slow drift over the countryside. | The music lifts. |

### ACT III · WARDEN (0:17 – 0:28)

| Time | Picture | Sound |
|---|---|---|
| 0:17 | **SHOT 6: The storm.** Rain sweeps in. A lightning strike whites out the frame. | **Thunder.** The drums come in. |
| 0:18.5 | Text: ***Hold what you built.*** | |
| 0:19.5 | **SHOT 7: The pack.** Wolves close in from the dark. The hero swings and they scatter, with damage numbers and sparks. | Swing, hit, swing, hit, landing on the drums. |
| 0:22 | **SHOT 8: Goblin raiders.** A fireball bursts and fire spreads. | Taiko and a rising string line. |
| 0:24 | **SHOT 9: Blizzard.** Snow howls over a frost troll. | A whoosh of wind. |
| 0:25.5 | **SHOT 10: The blood moon.** The world drains to crimson and the hero stands still. | Everything drops away to one held, rising note. |

### ACT IV · AWAKENED (0:28 – 0:38)

| Time | Picture | Sound |
|---|---|---|
| 0:28 | **Black. Silence.** | One heartbeat, much louder and closer. |
| 0:28.5 | Text: ***The heart notices you.*** | |
| 0:30.5 | **SHOT 11: The boss.** The Sword Keeper, three times the hero's height, steps out of the dark. The camera holds low. | **BRAAM.** |
| 0:32.5 | **SHOT 12: Ego.** The crimson aura of pride erupts around the hero. | The transform sound, then a drum fill. |
| 0:34 | **MONTAGE.** Four bosses, one cut per drum hit: the Corpse of Roots, the Cinderlord, the Unblinking Eye, the Elder Grove. | Hit · hit · hit · hit. |
| 0:36.5 | **SHOT 13: The clash.** The hero charges the boss. A white flash, then a smash cut to black. | A huge final hit, and its tail rings out. |

### ACT V · HEARTBOUND: TITLE (0:38 – 0:45)

| Time | Picture | Sound |
|---|---|---|
| 0:38.5 | Embers drift up in the dark. The **HALL THROUGH HEART** logo resolves out of them. | Heartbeat. A warm, wide final chord. |
| 0:39.5 | The heart in the logo glows and pulses with each beat. | Heartbeat. |
| 0:41 | Tagline: ***Reach the heart.*** | The chord blooms. |
| 0:42.5 | Small line: *14 races · 9 classes · 1200 levels · an endless world* | |
| 0:43.5 | Small line: *Solo or together · Windows · Android* | |
| 0:45 | A last heartbeat, then a cut to black. | Silence. |

---

## Look and effects

- **Grade:** a cool, desaturated blue for the night and storm shots, warm amber for the Sanctuary and the village, and crimson for the blood moon and Ego.
- **Letterbox:** 2.39:1 bars for the film shots. They slide away for the title card.
- **Camera:** slow push-ins and drifts, with a small shake on impacts.
- **Texture:** film grain, a soft vignette, a light bloom on fires, spells and the logo, and a gentle chromatic fringe on the big hits.
- **Transitions:** dips to black, white flashes on the thunder and the final clash, and hard cuts on the drum hits.
- **Type:** the game's own fonts: Almendra for the lines, Alegreya for the small text.

## Production plan

1. **Stage the shots in the real game.** A director script boots `main.tscn`, hides the HUD, uses the dev console (`tp`, `time`, `weather`, `summon`, `boss`, `level`, `give`, `god`) to set each scene, moves the camera and drives the hero with simulated input. Godot's movie writer records each shot frame by frame.
2. **Build the vista and title** from the game's own art (the title parallax layers, the logo and the fonts).
3. **Score:** synthesise the music to the cut list, then mix in the game's sound effects.
4. **Edit and finish:** grade, letterbox, text, transitions, grain, vignette and bloom in a Python/ffmpeg pass, then encode an H.264 MP4.
