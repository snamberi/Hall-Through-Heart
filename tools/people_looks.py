"""Looks only some races wear: what grows on a slime, a skull, a lizard or a
stone head instead of hair, and the beards and face marks that belong to
one people. generate_people.py draws each into assets/sprites/looks with
the rest; Appearance.RACE_STYLES says which race may choose which.

Each entry is a list of (rows, x0, y0) maps in the 44-pixel box, in the
look letters of generate_people (pale greys M m d D x take the chosen
colour's ramp in the game, 'o' is the outline, other letters keep their
own colours). Race skulls span x 13..30 from y 12, eyes at x 19 and 24 on
rows 19-20 (see people_races.py).
"""
import math

import people_races as RACES

HAIR = {}
BEARD = {}
MARK = {}


def _fan(race, spokes, reach, top, rib="d"):
    """A frill fanned out behind the head: scalloped spokes round the skull
    from the cheeks over the top, nothing drawn over the skull itself."""
    skull = RACES.SKULLS[race]
    sx, sy = RACES.SKULL_X, RACES.SKULL_Y
    inside = {(sx + c, sy + r) for r, row in enumerate(skull) for c, ch in enumerate(row) if ch != "."}
    cx, cy = sx + 8.5, sy + 7.5
    shape = {}
    for y in range(sy - 8, sy + 12):
        for x in range(sx - 6, sx + 24):
            if (x, y) in inside or y > cy + top:
                continue
            a = math.atan2(y - cy, x - cx)
            r = math.hypot(x - cx, y - cy)
            edge = reach + 1.6 * math.cos(spokes * a)
            if r <= edge:
                on_rib = abs(math.sin(spokes * a / 2.0)) < 0.22
                shape[(x, y)] = rib if on_rib else ("M" if r < edge - 2.2 else "m")
    out = dict(shape)
    for (x, y) in shape:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n not in shape and n not in inside:
                out[n] = "o"
    x0 = min(x for x, _ in out)
    y0 = min(y for _, y in out)
    w = max(x for x, _ in out) - x0 + 1
    h = max(y for _, y in out) - y0 + 1
    rows = ["".join(out.get((x0 + c, y0 + r), ".") for c in range(w)) for r in range(h)]
    return [(rows, x0, y0)]


def _skull_cells(race):
    skull = RACES.SKULLS[race]
    sx, sy = RACES.SKULL_X, RACES.SKULL_Y
    return {(sx + c, sy + r) for r, row in enumerate(skull) for c, ch in enumerate(row) if ch != "."}


def _as_map(out):
    x0 = min(x for x, _ in out)
    y0 = min(y for _, y in out)
    w = max(x for x, _ in out) - x0 + 1
    h = max(y for _, y in out) - y0 + 1
    rows = ["".join(out.get((x0 + c, y0 + r), ".") for c in range(w)) for r in range(h)]
    return [(rows, x0, y0)]


def _spikes(race, spikes, facet=True, centre_y=8.0):
    """Spikes, crests or crystals growing out of the skull's own edge: each
    (angle from straight up in degrees, length, root width). Lit on the
    left, dark on the right. Their roots cover the skull's outline and no
    more, so they join the head without painting over the face."""
    skull = RACES.SKULLS[race]
    sx, sy = RACES.SKULL_X, RACES.SKULL_Y
    inside = _skull_cells(race)
    rim = {(sx + c, sy + r) for r, row in enumerate(skull) for c, ch in enumerate(row) if ch == "o"}
    cx, cy = sx + 8.5, sy + centre_y
    shape = {}
    for angle, length, width in spikes:
        a = math.radians(angle)
        ux, uy = math.sin(a), -math.cos(a)
        t = 0.0
        while (round(cx + ux * t), round(cy + uy * t)) in inside:
            t += 0.25
        root = t - 1.0
        steps = int((length + 1.0) * 4) + 1
        for step in range(steps):
            d = root + step * 0.25
            half = (width / 2.0) * (1.0 - step / steps)
            k = -half
            while k <= half + 0.01:
                p = (round(cx + ux * d - uy * k), round(cy + uy * d + ux * k))
                if p not in inside or p in rim:
                    shape[p] = "m" if abs(k) < 0.3 else ("M" if (k < 0 or not facet) else "d")
                k += 0.5
    out = dict(shape)
    for (x, y) in shape:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n not in shape and n not in inside:
                out[n] = "o"
    return _as_map(out)


# ------------------------------------------------------------------ slime
HAIR["hair_22"] = _spikes("slime", [(12, 6, 6)], facet=False)  # Goo crest: the dome pulled up into a peak
HAIR["hair_23"] = [([  # Bubbles rising through it and out of the top
    ".............o........",
    "............oMo.......",
    ".............o........",
    "......................",
    "........o.............",
    ".......oMo............",
    "........o.............",
    "......................",
    "..........Mm..........",
    "..........md....M.....",
    "......M...............",
    "......................",
    ".............Mm.......",
    ".............md.......",
], 11, 5)]
HAIR["hair_24"] = [([  # Drip locks: the top sags over and runs down the sides
    ".......oooooooo.......",
    ".....ooMMMMMMMMoo.....",
    "....oMMMMMMMMMMmmo....",
    "...oMMMMMMMMMMMmmmo...",
    "...oMMmMMMMMmMmmmdo...",
    "..oMMmoMMoMMmoMmmdmo..",
    "..oMmo.oo.omo..omddo..",
    "..oMo.....o.....omdo..",
    "..oMo............odo..",
    "..oMmo...........odo..",
    "..oMmo...........omdo.",
    "...oMo...........omdo.",
    "...omo............odo.",
    "...oMo............omo.",
    "....o.............odo.",
    "...................o..",
], 11, 10)]

# ----------------------------------------------------------------- undead
HAIR["hair_25"] = [([  # Grave wisps: a few long strands left on the skull
    "........o.....o.......",
    ".......oMo...oMo......",
    "......o.oMooMmo.o.....",
    ".....oMo.oMMmo.oMo....",
    "....oMmo..omo..omdo...",
    "...oMmo........omdo...",
    "...oMo..........odmo..",
    "..oMmo..........omdo..",
    "..oMo............odo..",
    "..oMo............odo..",
    "..omo............omo..",
    "..oMo.............odo.",
    "..omo.............odo.",
    "...o..............omo.",
    "..................oo..",
], 11, 10)]
HAIR["hair_26"] = [([  # Ghost flame burning on the crown
    "...........o..........",
    "..........oMo.........",
    "......o...oMo...o.....",
    ".....oMo.oMMmo.oMo....",
    ".....oMMooMMmmoMmo....",
    "......oMMMMMmmmmo.....",
    ".....oMMMMMMmmmmdo....",
    "....oMMMMmMMMmmmdo....",
    "....oMMMmmMMmmmmddo...",
    "...oMMmmMmmMmmmdddo...",
    "...oMmmo.mmmo.mdo.o...",
    "....oo....oo...oo.....",
], 11, 3)]

# ------------------------------------------------------------- lizardfolk
HAIR["hair_27"] = _fan("lizardfolk", 9, 12.5, 3.5)  # Frill
HAIR["hair_28"] = _spikes("lizardfolk", [(-22, 3, 3), (0, 6, 4), (22, 3, 3)])  # Spine crest
HAIR["hair_39"] = _spikes("lizardfolk", [(-52, 3, 3), (-26, 4, 3), (0, 4, 3), (26, 4, 3), (52, 3, 3)])  # Crown spikes

# -------------------------------------------------------------- stoneborn
HAIR["hair_29"] = [([  # Moss cap growing over the top
    "........oo..oo........",
    "......ooMMooMMoo......",
    "....ooMMMMMMMMmmoo....",
    "...oMMMmMMMMMmmmmdo...",
    "...oMMmMMMMmMmmmmdo...",
    "...oMmMMmMMMMmmdmdo...",
    "...oMo.mMo.oMm.omdo...",
    "...omo..o...od..odo...",
    "....o...........o.....",
], 11, 8)]
HAIR["hair_30"] = _spikes("stoneborn", [(-45, 4, 3), (-18, 7, 4), (8, 5, 4), (32, 6, 3), (58, 3, 3)])  # Crystals
HAIR["hair_40"] = [([  # Grass tuft with a flower in it
    "..............o.......",
    ".............o%o......",
    "......o..o..o%&%o.....",
    ".....oMooMo..o%o.o....",
    "...o.oMooMo.oMo.oMo...",
    "..oMooMmoMmooMooMmo...",
    "..oMmoMmoMmoMmoMmdo...",
    "...oMMmMMmMMmMmmdo....",
], 11, 5)]

# --------------------------------------------------------------- beastkin
HAIR["hair_31"] = [([  # Ruff mane standing out all round the head
    "......o..o..o..o......",
    "....ooMooMooMooMoo....",
    "...oMMMMMMMMMMMmmmo...",
    ".ooMMMMMMMMMMMMmmmmoo.",
    "oMMMMMMMMMMMMMMmmmmmdo",
    ".oMMMmMMMmMMMmMmmmmdo.",
    "oMMMmoMmoMMmoMmmommmdo",
    "oMMmo.mo..o..omo.omddo",
    ".oMo..............omo.",
    "oMMo..............omdo",
    "oMmo..............omdo",
    ".oMo..............odo.",
    "oMmo..............omdo",
    ".omo..............odo.",
    "..o................o..",
], 11, 8)]

# ---------------------------------------------------------------- merfolk
HAIR["hair_32"] = [([  # Seaweed locks: long wavy strands
    ".......oooooooo.......",
    ".....ooMMMMMMMMoo.....",
    "....oMMMMMMMMMMmmo....",
    "...oMMMMMMMMMMMmmmo...",
    "..oMMMMMmMMMMmmmmmmo..",
    "..oMMMmoMMmoMMmoMmmdo.",
    ".oMMMo.omo.omo.ommdmo.",
    ".oMMo.............omdo",
    "..oMo..............mdo",
    ".oMmo.............omdo",
    ".oMo..............odo.",
    "..oMo..............odo",
    ".oMmo.............omdo",
    ".oMo..............odo.",
    "..oMo..............odo",
    "..omo..............omo",
    "...o................o.",
], 11, 9)]
HAIR["hair_33"] = [([  # Fin crest from brow to crown
    ".........o............",
    "........oMo...........",
    "........oMdo..........",
    ".......oMmMdo.........",
    ".......oMmdMdo........",
    "......oMmMdMMdo.......",
    "......oMmdMdMmdo......",
    ".....oMmMdMdMmmdo.....",
    ".....ooooooooooooo....",
], 11, 4)]

# --------------------------------------------------------------- demonkin
HAIR["hair_34"] = [([  # Flame hair licking upward
    ".....o.....o....o.....",
    "....oMo...oMo..oMo....",
    "....oMo..oMmo.oMmo.o..",
    "..o.oMMooMmmooMmo.oMo.",
    ".oMooMMMMMmmMMmmooMmo.",
    ".oMMoMMMMMMMMmmmoMmdo.",
    "..oMMMMMMMMMMMmmmmmdo.",
    "..oMMMMMMMMMMMmmmmmdo.",
    "..oMMMmMMMmMMMmmmmddo.",
    "..oMMmoMmoMMmoMmdomdo.",
    "..oMo..o..omo..o..odo.",
    "...o...............o..",
], 11, 3)]

# ------------------------------------------------------------------ fairy
HAIR["hair_35"] = [([  # Petal locks: a soft bob with flowers in it
    ".......oooooooo.......",
    ".....ooMMMMMMMMoo.....",
    "....oMMMMMMo%oMmmo....",
    "...oMMMMMMMo%&%mmmo...",
    "..o%oMMMMMMMo%oMmmmo..",
    ".o%&%MMMMMMMMMMMmmmdo.",
    "..o%oMmMMMmMMMmmmmddo.",
    "..oMMMmoMmoMMmoMmmddo.",
    "..oMMo.omo.omo.ommddo.",
    "..oMmo...........omdo.",
    "..oMmo...........omo..",
    "...oo.............o...",
], 11, 8)]

# ---------------------------------------------------------------- vampire
HAIR["hair_36"] = [([  # Widow's peak, slicked back
    "......oooooooooo......",
    "....ooMMMMMMMMMmoo....",
    "...oMMMMMMMMMMMmmmo...",
    "..oMMMMMMMMMMMMmmmmo..",
    "..oMMMMMMMMMMMmmmmdo..",
    "..oMMMMMMmmMMmmmmmdo..",
    "..oMMoooMMMMoooommdo..",
    "..oMo...oMMo....omdo..",
    "..oMo....oo.....omo...",
    "..oo.............o....",
], 11, 9)]

# ------------------------------------------------------------ orc, goblin
HAIR["hair_37"] = [([  # War braids: a shaved crown, a braid at each temple
    "......................",
    "...oo............oo...",
    "..oMMo..........omdo..",
    "..oyyo..........oyyo..",
    "..oMMo..........omdo..",
    "..omMo..........omdo..",
    "..oMmo..........odmo..",
    "..oyyo..........oyyo..",
    "..oMdo..........omdo..",
    "...oo............oo...",
], 11, 13)]
HAIR["hair_38"] = [([  # Scalp lock: one long tuft from the crown
    "............oo........",
    "...........oMmo.......",
    "..........oMmo........",
    ".........oMMo.........",
    ".........oMmo.........",
    "........oMMmdo........",
    "........ooooooo.......",
], 11, 6)]

# ---------------------------------------------------------------- beards
BEARD["beard_9"] = [([  # Great beard to the belt, a gold band in it
    "o................o",
    "oMo............omo",
    "oMMo..oooooo..omdo",
    "oMMMooMMMmmmoomddo",
    "oMMMMMMMmMMmmmmddo",
    ".oMMMMmMMMmMmmmdo.",
    ".oMMmMMMMmMMmmddo.",
    ".oMMMMmMMMMmmmmdo.",
    "..oMMMMyyyymmmdo..",
    "..oMMmMyYYymmmdo..",
    "...oMMMMmMMmmdo...",
    "...oMMMmMMmmddo...",
    "....oMMMMmmddo....",
    ".....oMmmdddo.....",
    "......oMddo.......",
    ".......oo.........",
], 13, 20)]
BEARD["beard_10"] = [([  # Twin braids hanging from a short beard
    "o................o",
    "oMo............omo",
    "oMMo..oooooo..omdo",
    "oMMMooMMMmmmoomddo",
    ".oMMMMMMMMMMmmmdo.",
    "..oMMMMMMMmmmmdo..",
    "...oMMooooooMmo...",
    "...oyyo....oyyo...",
    "...oMdo....oMdo...",
    "...omMo....omdo...",
    "...oMdo....oMdo...",
    "...oyyo....oyyo...",
    "...oMdo....oMdo...",
    "....oo......oo....",
], 13, 20)]
BEARD["beard_11"] = [([  # Chin tuft
    ".oMMmo.",
    "oMMmmdo",
    ".oMmdo.",
    "..oMo..",
    "...o...",
], 19, 24)]
BEARD["beard_12"] = [([  # Cheek ruffs standing out past the face
    "o....",
    "oMo..",
    "oMMo.",
    ".oMMo",
    "oMMmo",
    ".oMo.",
    "..o..",
], 10, 19), ([
    "....o",
    "..omo",
    ".omdo",
    "omdo.",
    "omddo",
    ".odo.",
    "..o..",
], 29, 19)]
BEARD["beard_13"] = [([  # Whiskers from the muzzle
    "DD......",
    "..DDD...",
    "........",
    "DDDDD...",
    "........",
    "...DDD..",
    "DDD.....",
], 10, 19), ([
    "......DD",
    "...DDD..",
    "........",
    "...DDDDD",
    "........",
    "..DDD...",
    ".....DDD",
], 26, 19)]
BEARD["beard_14"] = [([  # Barbels hanging from the corners of the mouth
    ".o.",
    "oMo",
    "oMo",
    ".oMo",
    ".omo",
    "..oMo",
    "..oo.",
], 14, 23), ([
    ".o.",
    "omo",
    "omo",
    "omo.",
    "odo.",
    "omo..",
    ".oo..",
], 27, 23)]
BEARD["beard_15"] = [([  # Rot beard: what is left of one
    "o.............o",
    "oMo..o.o.o..omo",
    ".oMooMoMomoomo.",
    "..oMoMoMoMdmo..",
    "...oMoo.oomo...",
    "...oMo...odo...",
    "....o.....o....",
], 14, 21)]
BEARD["beard_16"] = [([  # Curled moustache
    "o..........o",
    "oo.oooooo.oo",
    ".oMMMMmmmmo.",
    "..oooooooo..",
], 16, 20)]

# ----------------------------------------------------------------- marks
MARK["mark_13"] = [([  # Warts
    "Md.......",
    "dd.......",
    ".........",
    ".........",
    "......Md.",
    "......dd.",
    ".........",
    "..Md.....",
], 15, 14)]
MARK["mark_14"] = [([  # Stitches across the brow and down a cheek
    "#.#.#.#.#",
    "$$$$$$$$$",
    "#.#.#.#.#",
    ".........",
    "......#$#",
    ".......$.",
    "......#$#",
    ".......$.",
    "......#$#",
], 17, 14)]
MARK["mark_15"] = [([  # Cracks that glow from inside
    "...f......",
    "...F......",
    "..fF......",
    "..F.......",
    ".........f",
    "........fF",
    "..........",
    "........F.",
    ".......fF.",
    "........F.",
], 16, 13)]
MARK["mark_16"] = [([  # Runes carved and glowing
    ".uuu.",
    ".u.u.",
    "..u..",
    ".....",
    ".....",
    ".....",
    ".....",
    "u...u",
], 19, 13), ([
    "u",
    "uu",
    "u",
], 16, 19), ([
    ".u",
    "uu",
    ".u",
], 26, 19)]
MARK["mark_17"] = [([  # Stripes on the brow and cheeks
    "x..x..x..x",
    "x..x..x..x",
    ".x......x.",
    "..........",
    "..........",
    "..........",
    "xx......xx",
    "..........",
    "xx......xx",
], 16, 13)]
MARK["mark_18"] = [([  # Scales on the cheeks
    "dMd......dMd",
    ".d........d.",
    "dMd......dMd",
], 16, 21)]
MARK["mark_19"] = [([  # Pollen dust shining on the cheeks
    "+..........+",
    "..&......&..",
    ".+..&..&..+.",
], 16, 20)]
MARK["mark_20"] = [([  # A drop of blood at the mouth
    "b",
    "B",
    "b",
], 24, 23)]
MARK["mark_21"] = [([  # Ember lines on the brow and cheeks
    "..fFFf....",
    ".F....F...",
    "..........",
    "..........",
    "..........",
    "..........",
    "..........",
    "fF......Ff",
    ".F......F.",
], 16, 13), ([
    "f",
], 26, 14)]
MARK["mark_22"] = [([  # A glowing core inside the goo
    ".uu.",
    "uwwu",
    "uwwu",
    ".uu.",
], 20, 23)]
MARK["mark_23"] = [([  # Tribal scars: light lines across brow and cheek
    "MM.MM.MM.",
    ".........",
    ".........",
    ".........",
    ".........",
    ".........",
    ".........",
    "M.......M",
    ".M.....M.",
    "..M...M..",
], 16, 13)]
