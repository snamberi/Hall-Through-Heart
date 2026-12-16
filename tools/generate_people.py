"""People, drawn pixel by pixel.

The player, villagers and every look and piece of armour worn over them are
hand-placed pixel maps: a head, a torso, arms in a handful of drawn poses,
and legs built row by row. A frame is made only by moving those maps by
whole pixels and, for rolls and falls, turning the whole figure by exact
quarter turns, so no pixel is ever resampled, rotated off the grid or
scaled. Every layer sheet is made from the same frame plan as the body, so
hair, hats and armour sit on the same pixels in every frame.

Each race has a body of its own on the same skeleton (people_races.py):
its own head, face, garment, hands and feet, one sheet per height and build
its designs can have (people/<race>_h<h>_b<b>.png); humans wear the plain
body. Outlines take the colour of what they edge (skin, clothes, trousers,
leather), never black; the game recolours them with the look.

Heights and builds are real pixel differences too: longer or shorter legs,
a narrower or broader body. The body has one sheet per height and build;
the game shifts the other layers by whole pixels to match (see
scripts/player/body_frames.gd, which this script writes).

Run from the repository root:  python3 tools/generate_people.py
(tools/generate_art.py calls it as part of the full rebuild.)
"""
import json
import math
import os
import re

import numpy as np
from PIL import Image, ImageDraw

import generate_art as GA
import people_races as RACES
import people_looks as RACE_LOOKS
import weapons_own as WEAPONS_OWN

ROOT = GA.ROOT
FRAME = GA.FRAME
OX, OY = GA.FRAME_OFFSET
GROUND = 41
OUTLINE = GA.OUTLINE

# --------------------------------------------------------------- colours
# Body colours are the palette-swap keys the game recolours (Appearance.SOURCE).
BODY = {
    "o": OUTLINE,
    "S": "e8c4a0", "s": "c99c7c", "k": "9c7460", "h": "b98a6c",
    "T": "b9ad92", "t": "968a72", "u": "6e6454", "f": "7d7260",
    "P": "4c4a5e", "p": "383648", "q": "272633",
    "B": "4a3b33", "b": "382b26", "n": "261c1a", "c": "6a554a",
    "L": "5a4032", "l": "46312a", "G": "b89a52", "g": "8e7338",
    "e": "0b0a12", "w": "f4f4f0",
    # Outlines in the colour of what they edge: these three are recoloured
    # with the skin, the clothes and the trousers (Appearance.SOURCE), the
    # last is the leather's own.
    "O": "553f34", "Q": "3c372e", "R": "1f1e29", "Y": "2a1a14",
}
BODY.update(RACES.COLOURS)
# What each outline pixel edges, by the letters beside it (most of them wins).
OUTLINE_OF = {}
for _letters, _key in (("SskhiIarmM", "O"), ("TtufWvVE", "Q"), ("Ppq", "R"), ("BbncLlGgHDF", "Y")):
    for _ch in _letters:
        OUTLINE_OF[_ch] = _key
OUTLINE_RANK = {"O": 0, "Q": 1, "R": 2, "Y": 3}
# Layers drawn in pale greys are tinted in the game (hair colour, skin, dye,
# metal); named materials keep their own colours.
GREY = {"M": "f4f6f8", "m": "c2c9d0", "d": "8c96a0", "D": "6c7682", "x": "4e5762", "o": OUTLINE}


def mat(name, shade=0):
    return GA.PALETTE[name][shade]


# Extra single letters for coloured details in layer maps.
ACCENT = {
    "y": mat("guard", 0), "Y": mat("guard", 1), "j": mat("guard", 2),          # gold
    "r": mat("ruby", 0), "R": mat("ruby", 1),                                   # ruby
    "a": mat("sapphire", 0), "A": mat("sapphire", 1),                           # sapphire
    "v": mat("bone", 0), "V": mat("bone", 1), "z": mat("bone", 2),              # bone / horn
    "i": mat("tooth", 0),
    "g": mat("leaf_dark", 0), "G": mat("leaf_dark", 1),                         # leaf
    "w": "ffffff", "e": mat("void", 0),
    "c": mat("crystal", 0), "C": mat("crystal", 1), "K": mat("crystal", 2),
    "f": mat("fire", 0), "F": mat("fire", 1),
    "b": mat("blood", 0), "B": mat("blood", 1),
    "p": mat("gill", 0), "P": mat("gill", 1),
    "u": mat("glow_cyan", 0), "U": mat("glow_purple", 0),
    "l": mat("leather_v", 0), "L": mat("leather_v", 1), "n": mat("leather_d", 1), "N": mat("leather_b", 1),
    "s": mat("stitch", 0),
    "h": mat("fur_m", 0), "H": mat("fur_m", 1), "k": mat("fur_m", 2),
    "t": "e8d27a", "T": "c8a850", "q": "9a7a34",                               # straw
    "z": mat("bone", 2),
    "1": mat("hplate", 0) if "hplate" in GA.PALETTE else "c83040",
    "2": mat("hplate", 1) if "hplate" in GA.PALETTE else "a02030",
    "3": mat("hplate", 2) if "hplate" in GA.PALETTE else "701824",
    "4": mat("htrim", 0) if "htrim" in GA.PALETTE else "ffd060",
    "5": mat("heart", 0) if "heart" in GA.PALETTE else "ff4060",
    "6": mat("heart_glow", 0) if "heart_glow" in GA.PALETTE else "ffb0c0",
    "7": mat("moss", 0), "8": mat("moss", 1),
    "9": mat("feather", 0), "0": mat("feather", 1),
    "#": mat("dark", 0), "$": mat("dark", 1),
    "%": mat("petal", 0) if "petal" in GA.PALETTE else "f080a0",
    "&": mat("petal_y", 0) if "petal_y" in GA.PALETTE else "f8d860",
    "*": mat("petal_w", 0) if "petal_w" in GA.PALETTE else "fff8f0",
    "!": mat("wound", 0),
    "+": mat("shine", 0),
    "~": "b98a6c",                                                              # skin shade
    "^": mat("dark", 2),
}


def grid(rows, x0, y0, legend):
    """A pixel map: each character of each row is one pixel at (x0+col,
    y0+row) in the 44-pixel box, coloured from `legend`; '.' is empty."""
    out = {}
    for row, line in enumerate(rows):
        for col, ch in enumerate(line):
            if ch == "." or ch == " ":
                continue
            out[(x0 + col, y0 + row)] = legend[ch]
    return out


def layer_grid(rows, x0, y0):
    legend = dict(ACCENT)
    legend.update(GREY)
    return grid(rows, x0, y0, legend)


def mirror(pixels, axis=43):
    """The same pixels reflected about the box's middle (x -> 43 - x)."""
    return {(axis - x, y): c for (x, y), c in pixels.items()}


def merged(*maps):
    out = {}
    for m in maps:
        out.update(m)
    return out


# --------------------------------------------------------------- the body
# Box columns 14..29 hold the head; the body is centred on x 21.5.
SKULL = [
    "....oooooooo....",
    "..ooSSSSSSSSoo..",
    ".oSSSSSSSSSSSso.",
    "oSSSSSSSSSSSSsso",
    "oSSSSSSSSSSSSsso",
    "oSSSSSSSSSSSSsso",
    "oSSSSSSSSSSSSsso",
    "oSSSSeSSSSeSSsso",
    "oSSSSeSSSSeSSsso",
    "oSSSSSSSSSSSssso",
    ".oSSSSSSSSSssso.",
    "..oosSSSSsssoo..",
    "....oooooooo....",
]
# Eyes: columns 19 and 24, rows 19 and 20 (the eye layer colours the lower).
EYES = [(19, 20), (24, 20)]
# From behind: the same round head, no face.
SKULL_BACK = [row.replace("e", "S") for row in SKULL]
# In profile, facing right: one eye near the front, the nose past the
# outline, an ear in the middle of the side of the head.
SKULL_SIDE = [
    "....oooooooo.....",
    "..ooSSSSSSSSoo...",
    ".oSSSSSSSSSSSso..",
    "oSSSSSSSSSSSSsso.",
    "oSSSSSSSSSSSSsho.",
    "oSSSSShSSSSSSsho.",
    "oSSSShsSSSSSSsho.",
    "oSSSShsSSSSSeSso.",
    "oSSSShsSSSSSeSSSo",
    "osSSSShSSSSSsshoo",
    ".osSSSSSSSSskho..",
    "..oohSSSSsssoo...",
    "....oooooooo.....",
]
# The eye's place in profile.
EYE_SIDE_SHIFT = 2
# Three-quarter front (walking down and to the right): the face turned a
# pixel toward the near side, the far eye closer to the edge, a cheek shade.
SKULL_FQ = ["oSSSSSSeSSSeSsso" if "e" in row else row for row in SKULL]
SKULL_FQ[9] = SKULL_FQ[9][:12] + "h" + SKULL_FQ[9][13:]


def fq_shift(x):
    """Where a face pixel moves in three-quarter front: the far half two
    pixels toward the near side, the near half one."""
    return x + (2 if x < HEAD_X + 8 else 1)


def _turned_details(rows):
    """A front torso turned a little: its collar folds and buckle (f, G, g)
    moved a pixel toward the near side, cloth or belt filling behind them."""
    out = []
    for row in rows:
        cells = list(row)
        for i in range(len(cells) - 2, 0, -1):
            if cells[i] in "fGg" and cells[i + 1] not in "o.":
                cells[i + 1] = cells[i]
                cells[i] = "L" if cells[i] in "Gg" else "T"
        out.append("".join(cells))
    return out
# Three-quarter back (walking up and to the right): the back of the head,
# an ear and a sliver of cheek on the near side.
SKULL_BQ = [row[:13] + "h" + row[14:] if i in (7, 8) else row for i, row in enumerate(SKULL_BACK)]
# The views drawn facing right that the game mirrors for the left.
QUARTER_VIEWS = ("fq", "bq")
HEAD_X, HEAD_Y = 14, 12

# The torso by build: slight, average, broad. Belt with a buckle, a skirt
# with folds and a dark hem.
TORSOS = [
    [
        ".oooooooo.",
        "oTTffffTto",
        "oTTTffTtto",
        "oTTTTTttfo",
        "otTTTtttfo",
        "oLLLGgLllo",
        "otfTTtLlfo",
        "ouuuuuLluo",
        "oooooooooo",
    ],
    [
        ".oooooooooo.",
        "oTTTffffTtto",
        "oTTTTffTTtto",
        "oTTTTTTTttfo",
        "otTTTTTtttfo",
        "oLLLLGgLLllo",
        "otTfTTttLlfo",
        "ouuuuuuuLluo",
        "oooooooooooo",
    ],
    [
        ".oooooooooooo.",
        "oTTTTffffTTtto",
        "oTTTTTffTTTtto",
        "oTTTTTTTTTttfo",
        "otTTTTTTTtttfo",
        "oLLLLLGgLLLllo",
        "otTTfTTTttLlfo",
        "ouuuuuuuuuLluo",
        "oooooooooooooo",
    ],
]
# Left edge of the torso by build, and how far each arm moves out.
TORSO_X = [17, 16, 15]
# From behind: the belt runs round without its buckle, no collar folds.
TORSOS_BACK = [[re.sub("f(?!o)", "T", row.replace("G", "L").replace("g", "l")) for row in torso] for torso in TORSOS]
# In profile the torso is narrower: its back three columns and its front
# (two to four, by build) are kept, the middle taken out (whole columns,
# nothing resampled), and it stands centred over the legs.
SIDE_KEEP_FRONT = [4, 5, 6]
SIDE_TORSO_X = 18
# Shoulder joints in profile: the far arm behind the body, the near one over it.
JOINT_L_SIDE = (21, 24)
JOINT_R_SIDE = (23, 24)


def side_columns(pixels, build):
    """A torso piece (body or worn) narrowed to its profile: the back three
    columns and the front ones, closed up, from the build's own torso box."""
    x0 = TORSO_X[build]
    width = len(TORSOS[build][0])
    keep_front = SIDE_KEEP_FRONT[build]
    out = {}
    for (x, y), c in pixels.items():
        col = x - x0
        if col < 3:
            out[(SIDE_TORSO_X + col, y)] = c
        elif col >= width:
            out[(SIDE_TORSO_X + 3 + keep_front + col - width, y)] = c
        elif col >= width - keep_front:
            out[(SIDE_TORSO_X + 3 + col - (width - keep_front), y)] = c
    return out
ARM_OUT = [-1, 0, 1]
TORSO_Y = 24

# Arms: a few drawn poses. Each is (rows, anchor col, anchor row, hand col,
# hand row): the anchor pixel sits on the shoulder joint, and the hand point
# is where a held weapon's grip goes.
ARMS = {
    "down": ([
        ".oo.",
        "oTTo",
        "oTto",
        "oTto",
        "ouuo",
        "oSso",
        "osso",
        ".oo.",
    ], 1, 0, 2, 6),
    "fwd": ([
        ".oooooo.",
        "oTTTuSSo",
        "ottuusso",
        ".oooooo.",
    ], 0, 1, 6, 2),
    "up": ([
        ".oo.",
        "oSSo",
        "oSso",
        "ouuo",
        "oTto",
        "oTto",
        "otto",
        ".oo.",
    ], 1, 7, 2, 2),
    "fwd_down": ([
        ".oo....",
        "oTTo...",
        "otTTo..",
        ".ottuo.",
        "..ouSSo",
        "...oSso",
        "....oo.",
    ], 1, 1, 5, 5),
    "fwd_up": ([
        "....oo.",
        "...oSSo",
        "..ouSso",
        ".oTTuo.",
        "oTTto..",
        "oTto...",
        ".oo....",
    ], 1, 5, 5, 2),
    "out": ([
        ".oooooo.",
        "oSSuTTTo",
        "ossuttto",
        ".oooooo.",
    ], 7, 1, 2, 2),
}
# Shoulder joints at average build.
JOINT_L = (14, 24)
JOINT_R = (28, 24)
# Raised arms stand clear of the head.
UP_SHIFT = {"up": 1, "fwd_up": 0}

# Legs are built row by row: a trouser column, then a boot a pixel wider on
# the outside. HEIGHT_ROWS is how many trouser rows each height has.
HEIGHT_ROWS = [2, 3, 4, 5, 6]
BASE_ROWS = 5
LEG_X = {"l": 17, "r": 23}
# In profile the legs stand one before the other under the body.
LEG_X_SIDE = {"l": 19, "r": 21}
# In three-quarter the far leg stands a pixel nearer the near one.
LEG_X_Q = {"l": 18, "r": 23}


def trouser_tone(index, n):
    """A plain trouser row: in the tunic's shadow at the top, lit down the
    shin, darker again where the boot's cuff meets it."""
    if n > 2 and index == 0:
        return "oppo"
    return "oPpo" if index < n - 1 else "oPqo"


DEFAULT_BOOT = ["occco", "oBcbo", "oBbbo", "ooooo"]


def leg(side, trouser_rows, lift=0, dx=0, trouser=None, boot=None, parts=("trouser", "boot"), view="front"):
    """One leg standing on the ground (or lifted `lift` pixels), its foot
    moved `dx` sideways: a trouser column (rows from `trouser(index, n)`,
    default plain) and a boot a pixel wider on the outside (`boot` rows).
    In profile both legs stand under the body and the toes point ahead."""
    x = LEG_X_SIDE[side] if view == "side" else LEG_X_Q[side] if view in QUARTER_VIEWS else LEG_X[side]
    if view == "side":
        side = "r"
    out = {}
    bottom = GROUND - lift
    boot_top = bottom - 3
    top = boot_top - trouser_rows
    if "trouser" in parts:
        for index, y in enumerate(range(top, boot_top)):
            # The lower half carries the step's sideways shift.
            shift = dx if index >= trouser_rows // 2 else (dx // 2 if dx else 0)
            row = trouser(index, trouser_rows) if trouser else trouser_tone(index, trouser_rows)
            for col, ch in enumerate(row):
                if ch != ".":
                    out[(x + col + shift, y)] = ch
    if "boot" in parts:
        bx = x - 1 if side == "l" else x
        for row, line in enumerate(boot or DEFAULT_BOOT):
            for col, ch in enumerate(line):
                if ch != ".":
                    out[(bx + col + dx, boot_top + row)] = ch
    return out


def colour_body(pixels):
    return {p: BODY[ch] for p, ch in pixels.items()}


# Kneeling and sitting legs are drawn whole.
KNEEL = [
    "..oooo....",
    "..oPpo....",
    "..oPpooooo",
    "..oPPPPppo",
    ".occcooooo",
    "oBBbo.....",
    "ooooo.....",
]


# --------------------------------------------------------------- frames
# A frame plan says where each part is: offsets in whole pixels, which arm
# pose, how each leg steps, the weapon's angle (multiples of 45 degrees, so
# blades stay clean stair-steps) and a quarter-turn for the whole figure.
def F(body=(0, 0), head=None, arm_l=("down", 0, 0), arm_r=("down", 0, 0), leg_l=(0, 0), leg_r=(0, 0),
      weapon=45, turn=0, crouch=0, legs=None, shadow=9, ground_shift=0, view="front", trail=0):
    """`view`: "front" (the usual three-quarter front), "back" (walking up,
    away from us) or "side" (in profile, walking sideways). `trail`: how
    far a cape's hem and long hair swing behind (whole pixels; negative is
    back, in profile)."""
    return {"body": body, "head": head if head is not None else body, "arm_l": arm_l, "arm_r": arm_r,
            "leg_l": leg_l, "leg_r": leg_r, "weapon": weapon, "turn": turn, "crouch": crouch, "legs": legs,
            "shadow": shadow, "ground_shift": ground_shift, "view": view, "trail": trail}


# Twelve frames a stride (phase 6): contact, passing and the held lift
# between, the arms swinging a frame behind the legs.
WALK_STEPS = [0, 1, 1, 1, 0, 0, 0, -1, -1, -1, 0, 0]
RUN_STEPS = [0, 1, 2, 2, 1, 0, 0, -1, -2, -2, -1, 0]


def _walk():
    frames = []
    n = len(WALK_STEPS)
    for i in range(n):
        step = WALK_STEPS[i]
        arm = WALK_STEPS[(i - 1) % n]
        # The foot lifts only while it passes (the middle of a held step).
        lift_l = 1 if step > 0 and WALK_STEPS[(i - 1) % n] > 0 else 0
        lift_r = 1 if step < 0 and WALK_STEPS[(i - 1) % n] < 0 else 0
        bob = -1 if lift_l or lift_r else 0
        frames.append(F(body=(0, bob), head=(0, bob if i % 2 else 0), arm_l=("down", -arm, 0), arm_r=("down", arm, 0),
                        leg_l=(lift_l, step), leg_r=(lift_r, -step), trail=1 if step > 0 else -1 if step < 0 else 0))
    return frames


def _run():
    frames = []
    n = len(RUN_STEPS)
    for i in range(n):
        step = RUN_STEPS[i]
        arm = RUN_STEPS[(i - 1) % n]
        lift_l = 2 if step >= 2 else (1 if step == 1 else 0)
        lift_r = 2 if step <= -2 else (1 if step == -1 else 0)
        bob = -1 if abs(step) == 2 else 0
        front = "fwd_down" if arm > 0 else "down"
        frames.append(F(body=(1, bob), arm_l=("down", -arm, -1 if arm < 0 else 0), arm_r=(front, 0, 0),
                        leg_l=(lift_l, step), leg_r=(lift_r, -step), weapon=90 if arm > 0 else 45,
                        trail=1 if step > 0 else -1 if step < 0 else 0))
    return frames


ANIMATIONS = [
    # Breathing: the chest rises and settles, the head following a beat behind.
    ("idle", [F(body=(0, b), head=(0, h)) for b, h in ((0, 0), (0, 0), (0, 0), (1, 0), (1, 1), (1, 1), (1, 1), (0, 1))]),
    ("walk", _walk()),
    ("run", _run()),
    ("attack", [
        F(body=(-1, 0), arm_r=("up", 0, 0), weapon=-45),
        F(body=(-1, 0), arm_r=("up", 0, 0), weapon=-10, leg_l=(0, -1)),
        F(body=(0, 0), arm_r=("up", 0, 0), weapon=20, leg_l=(0, -1)),
        F(body=(1, 0), arm_r=("fwd_up", 0, 0), weapon=50),
        F(body=(2, 0), arm_r=("fwd", 0, 0), weapon=90, leg_r=(0, 1), arm_l=("down", -1, 0)),
        F(body=(2, 0), arm_r=("fwd", 0, 0), weapon=115, leg_r=(0, 1), arm_l=("down", -1, 0)),
        F(body=(1, 0), arm_r=("fwd_down", 0, 0), weapon=135, leg_r=(0, 1)),
        F(body=(0, 0), arm_r=("down", 0, 0), weapon=70),
    ]),
    ("heavy", [
        F(body=(-1, 0), arm_r=("up", 0, 0), weapon=-45),
        F(body=(-1, 1), arm_r=("up", 0, 0), weapon=-45, crouch=1),
        F(body=(-2, 1), arm_r=("up", 0, 0), weapon=0, crouch=1, leg_l=(0, -1)),
        F(body=(0, 0), arm_r=("fwd_up", 0, 0), weapon=0),
        F(body=(2, 0), arm_r=("fwd", 0, 0), weapon=90, leg_r=(0, 2), arm_l=("out", 0, 0)),
        F(body=(2, 1), arm_r=("fwd_down", 0, 0), weapon=135, crouch=1, leg_r=(0, 2), arm_l=("out", 0, 0)),
        F(body=(1, 1), arm_r=("fwd_down", 0, 0), weapon=135, crouch=1, leg_r=(0, 1)),
        F(body=(0, 0), arm_r=("down", 0, 0), weapon=45),
    ]),
    ("dodge", [
        F(crouch=2, body=(0, 2), arm_r=("fwd_down", 0, 0), weapon=90),
        F(crouch=3, body=(0, 3), arm_r=("fwd_down", 0, 0), weapon=50, turn=1),
        F(crouch=3, body=(0, 3), arm_r=("fwd_down", 0, 0), weapon=90, turn=2),
        F(crouch=3, body=(0, 3), arm_r=("fwd_down", 0, 0), weapon=90, turn=3),
        F(crouch=3, body=(0, 3), arm_r=("fwd_down", 0, 0), weapon=90),
        F(crouch=1, body=(0, 1), arm_r=("down", 0, 0), weapon=45),
        F(),
    ]),
    ("hurt", [
        F(body=(-1, 0), head=(-2, 0), arm_l=("down", -1, 0), arm_r=("down", -1, 0), weapon=0),
        F(body=(-2, 0), head=(-3, 1), arm_l=("out", 0, 0), arm_r=("fwd_up", -1, 0), weapon=-45, leg_l=(0, -1)),
        F(body=(-1, 0), head=(-1, 0), arm_r=("down", 0, 0), weapon=0),
    ]),
    ("death", [
        F(),
        F(body=(-1, 0), head=(-3, 1), arm_l=("out", 0, 0), arm_r=("fwd_up", -1, 0), weapon=-45),
        F(crouch=2, body=(0, 2), head=(0, 3), weapon=135, arm_r=("fwd_down", 0, 0)),
        F(body=(0, 4), head=(0, 5), legs="kneel", weapon=180, arm_r=("fwd_down", 0, 0), arm_l=("down", 0, 1)),
        F(body=(0, 4), head=(0, 5), legs="kneel", weapon=180, arm_r=("fwd_down", 0, 0), arm_l=("down", 0, 1)),
        F(turn=3, weapon=45, shadow=16, ground_shift=1),
        F(turn=3, weapon=45, shadow=16, ground_shift=1),
        F(turn=3, weapon=45, shadow=16, ground_shift=1),
    ]),
    ("rebirth", [
        F(turn=3, weapon=45, shadow=16, ground_shift=1),
        F(turn=3, weapon=45, shadow=16, ground_shift=1),
        F(body=(0, 4), head=(0, 4), legs="kneel", weapon=0, arm_r=("down", 0, 0)),
        F(body=(0, 4), head=(0, 3), legs="kneel", weapon=0, arm_l=("up", 0, 0), arm_r=("up", 0, 0)),
        F(crouch=1, body=(0, 1), arm_l=("up", 0, 0), arm_r=("up", 0, 0), weapon=0),
        F(arm_l=("up", 0, 0), arm_r=("up", 0, 0), weapon=0),
        F(arm_l=("up", 0, 0), arm_r=("up", 0, 0), weapon=0, body=(0, -1)),
        F(),
    ]),
    # In the saddle (see ride_leg), the near hand forward on the reins,
    # rocking with the beast's stride.
    ("ride", [F(body=(0, b), legs="ride", arm_l=("down", 0, 0), arm_r=("fwd_down", 0, 0), weapon=90,
                shadow=0) for b in (0, 1, 1, 0)]),
    # Each weapon family's own attack (the plain swing is "attack" above).
    # A thrust: drawn back, then a lunge with the point straight ahead.
    ("thrust", [
        F(body=(-1, 0), arm_r=("fwd", -2, 0), weapon=90, leg_l=(0, -1)),
        F(body=(-1, 0), arm_r=("fwd", -2, 0), weapon=90, leg_l=(0, -1), arm_l=("fwd_down", -1, 0)),
        F(body=(2, 0), arm_r=("fwd", 2, 0), weapon=90, leg_r=(0, 1)),
        F(body=(3, 0), arm_r=("fwd", 1, 0), weapon=90, leg_r=(0, 2), arm_l=("out", 0, 0)),
        F(body=(1, 0), arm_r=("fwd", 1, 0), weapon=90, leg_r=(0, 1)),
        F(arm_r=("down", 0, 0), weapon=60),
    ]),
    # A smash: raised high overhead in both hands, then brought down hard.
    ("smash", [
        F(body=(-1, 0), arm_r=("up", 0, 0), arm_l=("up", 0, 0), weapon=-40),
        F(body=(-2, -1), arm_r=("up", -1, -1), arm_l=("up", -1, -1), weapon=-80),
        F(body=(-1, -1), arm_r=("up", 0, -1), arm_l=("up", 0, -1), weapon=-20),
        F(body=(1, 0), arm_r=("fwd_up", 0, 0), arm_l=("fwd_up", 0, 0), weapon=50),
        F(body=(2, 2), arm_r=("fwd_down", 0, 1), arm_l=("fwd_down", 0, 1), weapon=140, crouch=2, leg_r=(0, 1)),
        F(body=(2, 2), arm_r=("fwd_down", 0, 1), arm_l=("fwd_down", 0, 1), weapon=150, crouch=2, leg_r=(0, 1)),
        F(arm_r=("down", 0, 0), weapon=45),
    ]),
    # A shot: the bow held out, the string drawn to the cheek, loosed.
    ("shoot", [
        F(arm_r=("fwd", 0, 0), arm_l=("fwd", 0, 0), weapon=8),
        F(body=(-1, 0), arm_r=("fwd", 0, 0), arm_l=("fwd", -2, 0), weapon=8),
        F(body=(-1, 0), arm_r=("fwd", 0, 0), arm_l=("fwd", -4, 0), weapon=8),
        F(body=(-1, 0), arm_r=("fwd", 0, 0), arm_l=("fwd", -4, 0), weapon=8),
        F(body=(1, 0), arm_r=("fwd", 1, 0), arm_l=("out", 0, 0), weapon=8),
        F(arm_r=("down", 0, 0), weapon=15),
    ]),
    # A cast: the staff raised high, then swept forward to send the spell.
    ("cast", [
        F(arm_r=("fwd_up", 0, 0), arm_l=("fwd_up", 0, 0), weapon=0),
        F(body=(0, -1), arm_r=("up", 0, 0), arm_l=("up", 0, 0), weapon=-8),
        F(body=(0, -1), arm_r=("up", 0, -1), arm_l=("up", 0, -1), weapon=-8),
        F(body=(1, 0), arm_r=("fwd", 0, 0), arm_l=("fwd", 0, 0), weapon=60),
        F(body=(1, 0), arm_r=("fwd", 1, 0), arm_l=("out", 0, 0), weapon=75),
        F(arm_r=("down", 0, 0), weapon=10),
    ]),
]

# Each class at rest, its own way (4 frames, breathing).
def _breathe(make):
    return [make(b) for b in (0, 0, 1, 1)]


CLASS_IDLES = [
    # Weapon resting on the shoulder, feet planted wide.
    ("idle_warrior", _breathe(lambda b: F(body=(0, b), arm_r=("fwd_up", -1, 1), weapon=-50, leg_l=(0, -1), leg_r=(0, 1)))),
    # Shield arm braced forward, low and square.
    ("idle_guardian", _breathe(lambda b: F(body=(1, 1 + b), crouch=1, arm_l=("fwd", 0, 0), weapon=70, leg_l=(0, -1), leg_r=(0, 1)))),
    # Bow held low and ready, the head turning to look about.
    ("idle_ranger", [F(body=(0, 0), head=(h, 0), arm_r=("fwd_down", 0, 0), weapon=100, leg_l=(0, -1))
                     for h in (1, 1, 0, -1)]),
    # Crouched, blade low in a reverse grip, the free hand out.
    ("idle_assassin", _breathe(lambda b: F(body=(1, 1 + b), crouch=1, arm_r=("fwd_down", 0, 0), arm_l=("out", 0, 0), weapon=150,
                                           leg_l=(0, -2), leg_r=(0, 1)))),
    # Both hands raised, drawing on the arcane; light on the feet.
    ("idle_mage", [F(body=(0, b), arm_l=("fwd_up", 0, 0), arm_r=("fwd_up", 0, 0), weapon=0) for b in (0, -1, -1, 0)]),
    # The blade upright before the face, the free hand low.
    ("idle_spellblade", _breathe(lambda b: F(body=(0, b), arm_r=("fwd", -2, -1), arm_l=("fwd_down", 0, 0), weapon=0, leg_l=(0, -1),
                                             leg_r=(0, 1)))),
    # Hunched, head bowed, a clawed hand held out over the ground.
    ("idle_necromancer", _breathe(lambda b: F(body=(1, 1 + b), head=(2, 2 + b), crouch=1, arm_l=("fwd", 0, 0), weapon=10))),
    # One palm raised, a spell held ready in it.
    ("idle_spellcaster", [F(body=(0, b), arm_l=("fwd_up", 0, 0), weapon=30) for b in (0, -1, -1, 0)]),
]


def _walk_view(view):
    frames = []
    n = len(WALK_STEPS)
    for i in range(n):
        step = WALK_STEPS[i]
        arm = WALK_STEPS[(i - 1) % n]
        lift_l = 1 if step > 0 and WALK_STEPS[(i - 1) % n] > 0 else 0
        lift_r = 1 if step < 0 and WALK_STEPS[(i - 1) % n] < 0 else 0
        bob = -1 if lift_l or lift_r else 0
        if view == "side":
            # In profile the legs stride ahead and behind, the arms swing,
            # and the cape and hair stream back.
            frames.append(F(body=(0, bob), arm_l=("down", -arm, 0), arm_r=("down", arm, 0),
                            leg_l=(lift_l, 2 * step), leg_r=(lift_r, -2 * step), view=view, trail=-1 - (1 if bob else 0)))
        else:
            frames.append(F(body=(0, bob), arm_l=("down", 0, -abs(arm)), arm_r=("down", 0, -abs(arm) if arm < 0 else 0),
                            leg_l=(lift_l, 0), leg_r=(lift_r, 0), view=view, trail=1 if step > 0 else -1 if step < 0 else 0))
    return frames


def _run_view(view):
    frames = []
    for i in range(len(RUN_STEPS)):
        step = RUN_STEPS[i]
        lift_l = 2 if step >= 2 else (1 if step == 1 else 0)
        lift_r = 2 if step <= -2 else (1 if step == -1 else 0)
        bob = -1 if abs(step) == 2 else 0
        if view == "side":
            frames.append(F(body=(1, bob), arm_l=("down", -step, 0), arm_r=("fwd_down" if step > 0 else "down", 0, 0),
                            leg_l=(lift_l, 2 * step), leg_r=(lift_r, -2 * step), view=view, weapon=90 if step > 0 else 45,
                            trail=-2 - (1 if bob else 0)))
        else:
            frames.append(F(body=(0, bob), arm_l=("down", 0, -1 if step > 0 else 0), arm_r=("down", 0, -1 if step < 0 else 0),
                            leg_l=(lift_l, 0), leg_r=(lift_r, 0), view=view, trail=1 if step > 0 else -1 if step < 0 else 0))
    return frames


VIEWS = [
    ("idle_back", [F(body=(0, b), view="back") for b in (0, 0, 1, 1)]),
    ("idle_side", [F(body=(0, b), view="side") for b in (0, 0, 1, 1)]),
    ("walk_back", _walk_view("back")), ("run_back", _run_view("back")),
    ("walk_side", _walk_view("side")), ("run_side", _run_view("side")),
    # The diagonals: three-quarter front and back.
    ("idle_fq", [F(body=(0, b), view="fq") for b in (0, 0, 1, 1)]),
    ("idle_bq", [F(body=(0, b), view="bq") for b in (0, 0, 1, 1)]),
    ("walk_fq", _walk_view("fq")), ("run_fq", _run_view("fq")),
    ("walk_bq", _walk_view("bq")), ("run_bq", _run_view("bq")),
]
# Every blow in every view, so a swing, a shot or a spell faces the way
# it goes: the front frames redrawn from behind, in profile and in the
# two three-quarter views.
BLOWS = ("attack", "heavy", "thrust", "smash", "shoot", "cast")
BLOW_VIEWS = ("back", "side", "fq", "bq")
_front = dict(ANIMATIONS)
VIEWED_BLOWS = [("%s_%s" % (blow, view), [dict(frame, view=view) for frame in _front[blow]]) for view in BLOW_VIEWS for blow in BLOWS]
ANIMATIONS += CLASS_IDLES + VIEWS + VIEWED_BLOWS
# Where each animation sits in a sheet: [row, first column]. The first
# fourteen keep their rows; short ones after them share a row in pairs
# (sheets stay small), matching PlayerAnimator.ROWS.
LAYOUT = {name: (row, 0) for row, (name, _frames) in enumerate(ANIMATIONS[:14])}
for k, (name, _frames) in enumerate(CLASS_IDLES):
    LAYOUT[name] = (14 + k // 2, 4 * (k % 2))
LAYOUT.update({"idle_back": (18, 0), "idle_side": (18, 4), "walk_back": (19, 0), "run_back": (20, 0), "walk_side": (21, 0), "run_side": (22, 0)})
LAYOUT.update({"idle_fq": (23, 0), "idle_bq": (23, 4), "walk_fq": (24, 0), "run_fq": (25, 0), "walk_bq": (26, 0), "run_bq": (27, 0)})
for k, (name, _frames) in enumerate(VIEWED_BLOWS):
    LAYOUT[name] = (28 + k, 0)
SHEET_ROWS = 28 + len(VIEWED_BLOWS)
# A sheet stays eight frames wide; an animation longer than its row
# carries on in a row of its own at the bottom (the twelve-frame strides).
COLUMNS = 8
WRAP = {}
for name, frames in ANIMATIONS:
    row, first = LAYOUT[name]
    if first + len(frames) > COLUMNS:
        WRAP[name] = SHEET_ROWS
        SHEET_ROWS += 1

# Eating, after every other row so no row before it moves: the near hand
# brings the food up to the chin, two bites with the head dipping into
# each and a chew after each, then the hand comes down again. The game
# draws the food itself in that hand (scripts/effects/eat_hands.gd) and
# puts the weapon away while it is eaten.
EAT = [
    F(arm_r=("fwd_down", -1, -1)),
    F(arm_r=("fwd_up", -2, 0)),
    F(arm_r=("fwd_up", -3, 1), head=(0, 1)),
    F(arm_r=("fwd_up", -3, 1), head=(0, 0)),
    F(arm_r=("fwd_up", -3, 1), head=(0, 1)),
    F(arm_r=("fwd_up", -3, 1), body=(0, 0), head=(0, 0)),
    F(arm_r=("fwd_up", -2, 0)),
    F(arm_r=("fwd_down", -1, -1)),
]
ANIMATIONS.append(("eat", EAT))
LAYOUT["eat"] = (SHEET_ROWS, 0)
SHEET_ROWS += 1

# How each family carries its weapon when not attacking: [weapon angle].
# 0 points straight up, 90 ahead, 180 down.
GRIPS = {
    "upright": (8, ["spear", "heartpiercer", "sunfang", "halberd", "staff", "ember_staff", "wispkeeper", "rod"]),
    "bow": (14, ["bow", "heartstring", "splitshot"]),
    "dagger": (140, ["dagger", "fang", "frostbite"]),
    # Heavy arms hang low at the side, head down, ready to swing up.
    "low": (158, ["greatsword", "executioner", "pulsebrand", "axe", "reaver", "bloodthirst", "club"]),
}
GRIP_ROWS = ("idle", "walk", "run", "hurt", "idle_back", "walk_back", "run_back", "idle_side", "walk_side", "run_side",
             "idle_fq", "walk_fq", "run_fq", "idle_bq", "walk_bq", "run_bq")


def grip_angle(name):
    for _family, (angle, names) in GRIPS.items():
        if name in names:
            return angle
    return None


# --------------------------------------------------------------- drawing
PIVOT = (48, 57)  # frame pixel the whole figure turns about
GRIP = (35.5, 33.0)  # where every weapon's art is held (generate_art.WEAPONS)


def lift_of(height):
    """How far up the body sits for a height: taller legs, higher body."""
    return HEIGHT_ROWS[height] - BASE_ROWS


def place(frame, height, build):
    """Where each part goes in one frame: offsets for the head and body, the
    arm maps placed on their joints, the legs, and the weapon hand."""
    up = lift_of(height)
    bx, by = frame["body"]
    hx, hy = frame["head"]
    out = {"body": (bx, by - up), "head": (hx, hy - up)}
    arms = {}
    for side, joint, push in (("l", JOINT_L, -ARM_OUT[build]), ("r", JOINT_R, ARM_OUT[build])):
        pose, dx, dy = frame["arm_" + side]
        rows, ax, ay, handx, handy = ARMS[pose]
        shift = UP_SHIFT.get(pose, 0) * (1 if side == "r" else -1)
        ox = joint[0] + push + bx + dx + shift - ax
        oy = joint[1] + by - up + dy - ay
        arms[side] = (pose, ox, oy, (ox + handx, oy + handy))
    out["arms"] = arms
    if frame.get("view") in QUARTER_VIEWS:
        pose, ox, oy, hand = arms["l"]
        arms["l"] = (pose, ox + 1, oy, (hand[0] + 1, hand[1]))
    if frame.get("view") == "side":
        # In profile the arms hang from the shoulder at the side of the body.
        for side, joint in (("l", JOINT_L_SIDE), ("r", JOINT_R_SIDE)):
            pose, dx, dy = frame["arm_" + side]
            rows, ax, ay, handx, handy = ARMS[pose]
            ox = joint[0] + bx + dx - ax
            oy = joint[1] + by - up + dy - ay
            arms[side] = (pose, ox, oy, (ox + handx, oy + handy))
    return out


def _race_leg(race, side, rows, lift, dx, view):
    """One leg drawn for a race: its own trouser rows and feet."""
    def trouser(index, n):
        own = RACES.trouser_row(race, index, n, side)
        return own or trouser_tone(index, n)
    feet = RACES.FEET.get(race)
    if feet is None:
        return leg(side, rows, lift, dx, trouser=trouser, view=view)
    out = leg(side, rows, lift, dx, trouser=trouser, parts=("trouser",), view=view)
    x = LEG_X_SIDE[side] if view == "side" else LEG_X_Q[side] if view in QUARTER_VIEWS else LEG_X[side]
    boot_top = GROUND - lift - 3
    mirror_it = side == "l" and view != "side"
    for row, line in enumerate(feet):
        line = line[::-1] if mirror_it else line
        # The left foot's inner edge stays at the trouser's, its toes out.
        bx = x + 4 - len(line) if mirror_it else x
        for col, ch in enumerate(line):
            if ch != ".":
                out[(bx + col + dx, boot_top + row)] = ch
    return out


def body_pixels(frame, height, build, race="human"):
    """The bare body of one frame, as box pixels -> letter, in drawing order."""
    where = place(frame, height, build)
    bx, by = where["body"]
    hx, hy = where["head"]
    rows = HEIGHT_ROWS[height] - frame["crouch"]
    view = frame.get("view", "front")
    layers = []
    if frame["legs"] == "kneel":
        kneel = {}
        for (x, y), ch in grid(KNEEL, 15, GROUND - 6, {c: c for c in "oPpBbcq"}).items():
            kneel[(x, y)] = ch
        layers.append(kneel)
    elif frame["legs"] == "ride":
        layers.append(_ride_legs(bx, by, race, build))
    else:
        if race == "slime":
            layers.append(RACES.puddle(bx))
        for side in ("l", "r"):
            lift, dx = frame["leg_" + side]
            layers.append(_race_leg(race, side, max(rows, 1), lift, dx, view))
    base = TORSOS_BACK[build] if view in ("back", "bq") else _turned_details(TORSOS[build]) if view == "fq" else TORSOS[build]
    torso_map, tshift = RACES.torso(race, base)
    torso = {}
    for (x, y), ch in grid(torso_map, TORSO_X[build] + tshift, TORSO_Y, {c: c for c in set("".join(torso_map)) - {"."}}).items():
        torso[(x, y)] = ch
    if view == "side":
        torso = side_columns(torso, build)
    torso = {(x + bx, y + by): ch for (x, y), ch in torso.items()}
    arm_layers = []
    extras = {}
    for side in ("l", "r"):
        pose, ox, oy, _hand = where["arms"][side]
        rows_, ax, ay = ARMS[pose][0], ARMS[pose][1], ARMS[pose][2]
        drawn = RACES.arm(race, rows_, (ax, ay))
        arm_layers.append(grid(drawn, ox, oy, {c: c for c in set("".join(drawn)) - {"."}}))
        if race == "merfolk" and view == "front":
            extras.update(RACES.fins(pose, ox, oy, side))
    if race == "stoneborn" and view not in ("side",):
        w = len(TORSOS[build][0])
        arm_layers.append({(x + bx, y + by): ch for (x, y), ch in RACES.boulders(TORSO_X[build], w, TORSO_Y).items()})
    if extras:
        arm_layers.append(extras)
    if view == "side":
        skull = SKULL_SIDE
        head = grid(skull, HEAD_X + hx, HEAD_Y + hy, {c: c for c in "oSskhe"})
    else:
        own = RACES.SKULLS.get(race, RACES.SKULLS["human"])
        skull = RACES.skull_back(own) if view in ("back", "bq") else own
        head = grid(skull, RACES.SKULL_X + hx, RACES.SKULL_Y + hy, {c: c for c in set("".join(skull)) - {"."}})
    if view == "fq" and race == "human":
        # (Other races' faces carry brows and snouts of their own, left as drawn.)
        head = _face_turned(head, hx)
    behind_head = []
    if race == "vampire" and view not in ("side",):
        behind_head.append(RACES.collar(hx, hy))
    if view in QUARTER_VIEWS or view == "side":
        # The far arm behind the body, the near one over it.
        return layers + [arm_layers[0], torso] + arm_layers[1:] + behind_head + [head]
    return layers + [torso] + arm_layers + behind_head + [head]


def _face_turned(head, hx):
    """Three-quarter front: the eyes and mouth moved toward the near side as
    the eye layer and face looks are (fq_shift), skin left behind them."""
    moves = {}
    # The mouth moves as one piece, as far as its left end does.
    mouth = [x - hx for (x, y), ch in head.items() if ch == "k" and x - hx >= HEAD_X + 3]
    mouth_by = fq_shift(min(mouth)) - min(mouth) if mouth else 0
    for (x, y), ch in head.items():
        local = x - hx
        if ch in "ek" and local >= HEAD_X + 3:
            to = ((fq_shift(local) if ch == "e" else local + mouth_by) + hx, y)
            if head.get(to, "o") not in "o.":
                moves[(x, y)] = (to, ch)
    out = dict(head)
    for at in moves:
        out[at] = "S"
    for to, ch in moves.values():
        out[to] = ch
    return out


def coloured_outline(pixel_layers):
    """The figure flattened, each outline pixel given the colour of what it
    edges (skin, clothes, trousers or leather), never black."""
    flat = {}
    for layer in pixel_layers:
        flat.update(layer)
    out = dict(flat)
    for (x, y), ch in flat.items():
        if ch != "o":
            continue
        votes = {}
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1), (1, -1), (-1, -1)):
            key = OUTLINE_OF.get(flat.get((x + dx, y + dy), "."))
            if key:
                votes[key] = votes.get(key, 0) + (2 if dx == 0 or dy == 0 else 1)
        if not votes:
            out[(x, y)] = "O"
            continue
        # The most of what it edges, unless something beside it is darker
        # than that outline: then the next darker one, so it still reads.
        darkest_beside = min((_lum(BODY[flat[(x + dx, y + dy)]]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                              if flat.get((x + dx, y + dy), "o") not in "o." and len(flat[(x + dx, y + dy)]) == 1
                              and flat[(x + dx, y + dy)] in BODY), default=999)
        choices = sorted(votes, key=lambda k: (-votes[k], OUTLINE_RANK[k]))
        pick = choices[0]
        if _lum(BODY[pick]) > darkest_beside * 0.92 + 4:
            darker = [k for k in ("O", "Q", "R", "Y") if _lum(BODY[k]) <= darkest_beside * 0.92 + 4]
            pick = min(darker, key=lambda k: (-votes.get(k, 0), -_lum(BODY[k]))) if darker else "Y"
        # A line inside the figure (nothing clear beside it) is drawn in the
        # material's own dark tone: only the silhouette carries the outline.
        if all((x + dx, y + dy) in flat for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            pick = INNER_LINE[pick]
        out[(x, y)] = pick
    return [out]


INNER_LINE = {"O": "k", "Q": "u", "R": "q", "Y": "n"}


def _lum(hex_colour):
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (0, 2, 4))
    return 0.299 * r + 0.587 * g + 0.114 * b


# Sitting in the saddle: the near leg only (the far one is behind the
# beast), at the standing leg's own size. It leaves the hip at the back of
# the torso and runs down and forward in one long line to the knee,
# then the shin drops straight to the foot in the stirrup: no hard corner.
# x from the torso's left edge, y from its bottom row. T/t thigh (lit
# upper edge, shaded under), S/s shin; the foot (side_foot) goes under
# the shin at RIDE_SHIN_X.
RIDE_LEG = [
    ".ooooooo........",
    ".oTTTTTToo......",
    ".otTTTTTTTo.....",
    "..oottttTTTo....",
    "....oooottTTo...",
    "........oSSso...",
    "........oSSso...",
    "........oSsso...",
]
RIDE_SHIN_X = 8


def ride_leg(thigh, shin, foot):
    """The seated leg as {(col, row): letter}: `thigh` and `shin` are
    (light, dark) letters, `foot` the foot's rows (see side_foot), or None
    for the leg alone; with thigh None, the foot alone."""
    out = {}
    if thigh:
        letters = {"T": thigh[0], "t": thigh[1], "S": shin[0], "s": shin[1]}
        for row, line in enumerate(RIDE_LEG):
            for col, ch in enumerate(line):
                if ch != ".":
                    out[(col, row)] = letters.get(ch, ch)
    if foot:
        for row, line in enumerate(foot):
            for col, ch in enumerate(line):
                if ch != ".":
                    out[(RIDE_SHIN_X + col, len(RIDE_LEG) + row)] = ch
    return out


# The seated foot seen from the side: heel back under the shin, toes
# ahead, the sole flat on the stirrup. A: cuff, F/f: light/dark, n: toe.
SIDE_BOOT = [
    "oAAAo.",
    "oFFfo.",
    "oFFffo",
    "oooooo",
]
SIDE_BARE = [
    "oFfo..",
    "oFFfo.",
    "oFFfno",
    ".oooo.",
]
SIDE_HOOF = [
    "oFfo.",
    "oFFfo",
    "oFFfo",
    "ooooo",
]


def side_foot(feet, legend=None):
    """The seated foot for a standing foot's rows (5 wide, front view): its
    own letters laid on the side view of a boot, a bare foot or a hoof."""
    letters = [c for row in feet[1:3] for c in row if c not in "o."]
    accent = [c for row in feet for c in row if c == "i"]
    letters = [c for c in letters if c != "i"] or ["B"]
    def lum(c):
        colour = (legend or BODY).get(c) or "808080"
        return _lum(colour) if len(colour) == 6 else 128
    # The boot's own colour is its second row (trim and toes come after).
    main = [c for c in feet[1] if c not in "o.i"] or letters
    light = max(set(main), key=lum)
    dark = min(set(letters), key=lum)
    top = [c for c in feet[0] if c not in "o."]
    cuff = top[len(top) // 2] if top else light
    bare = feet[0].startswith(".") or "S" in letters
    hoof = "H" in letters
    shape = SIDE_HOOF if hoof else SIDE_BARE if bare else SIDE_BOOT
    toe = accent[0] if accent else ("o" if hoof else dark)
    return ["".join({"A": cuff, "F": light, "f": dark, "n": toe}.get(ch, ch) for ch in line) for line in shape]


def _race_ride_leg(race):
    def pair(row, fallback):
        chars = [c for c in (row or "") if c not in "o."]
        return (chars[0], chars[-1]) if chars else fallback
    thigh = pair(RACES.trouser_row(race, 0, 4, "r"), ("P", "p"))
    shin = pair(RACES.trouser_row(race, 3, 4, "r"), ("P", "p"))
    return ride_leg(thigh, shin, side_foot(RACES.FEET.get(race) or DEFAULT_BOOT))


def _ride_armour(spec, body, build):
    """Leg armour or boots on the seated leg (ride_leg), in the piece's own
    leg rows and boot rows. The torso's bottom edge stays over the thigh,
    as it does on the body."""
    bx, by = body
    x0 = TORSO_X[build] + bx
    y0 = TORSO_Y + len(TORSOS[build]) - 1 + by
    width = len(TORSOS[build][0])
    if "trouser" in spec:
        top, low = spec["trouser"](0, 4), spec["trouser"](3, 4)
        pixels = ride_leg((top[1], top[2]), (low[1], low[2]), None)
    else:
        pixels = ride_leg(None, None, side_foot(spec["boot"], LAYER_LEGEND))
    out = {}
    for (col, row), ch in pixels.items():
        if row == 0 and col < width:
            continue
        out[(x0 + col, y0 + row)] = LAYER_LEGEND.get(ch, ch)
    return out


def _ride_legs(bx, by, race="human", build=1):
    x0 = TORSO_X[build] + bx
    y0 = TORSO_Y + len(TORSOS[build]) - 1 + by
    return {(x0 + col, y0 + row): ch for (col, row), ch in _race_ride_leg(race).items()}


def to_image(pixel_layers, legend):
    img = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
    for layer in pixel_layers:
        for (x, y), ch in layer.items():
            colour = legend.get(ch, ch) if len(ch) == 1 else ch
            fx, fy = x + OX, y + OY
            if 0 <= fx < FRAME and 0 <= fy < FRAME:
                img.putpixel((fx, fy), GA.rgba(colour))
    return img


def turned(img, frame):
    """Quarter-turns about PIVOT, exact to the pixel, then the lying shift."""
    turns = frame["turn"] % 4
    if turns == 0 and frame["ground_shift"] == 0:
        return img
    cx, cy = PIVOT
    half = 40
    box = (cx - half, cy - half, cx + half, cy + half)
    piece = img.crop(box)
    for _ in range(turns):
        piece = piece.transpose(Image.Transpose.ROTATE_270)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(piece, (box[0], box[1] + frame["ground_shift"] * LYING_DROP))
    return out


LYING_DROP = 5


def weapon_image(parts, frame, height, build):
    """A held weapon for one frame: its art turned by a multiple of 45
    degrees about its grip, the grip on the right hand."""
    where = place(frame, height, build)
    hand = where["arms"]["r"][3]
    return WEAPONS_OWN.draw_weapon(parts, GRIP, (hand[0] - GRIP[0], hand[1] - GRIP[1]), frame["weapon"])


def shadow_under(img, frame):
    if frame["turn"] % 4 and frame["ground_shift"] == 0:
        width = 7
    else:
        width = frame["shadow"]
    if width <= 0:
        # In the saddle: the mount casts the shadow.
        return img
    shade = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gy = GROUND + OY
    ImageDraw.Draw(shade).ellipse((22 + OX - width, gy - 1, 22 + OX + width, gy + 2), fill=(0, 0, 0, 90))
    shade.alpha_composite(img)
    return shade


def within_budget(layers, budget=23):
    """Fold a frame's rarest tones into their nearest neighbour until it
    keeps the style's colour budget (the shadow under the feet is one more).
    Outline keys are never folded away."""
    flat = {}
    for layer in layers:
        flat.update(layer)
    while True:
        used = {}
        for key in flat.values():
            used[key] = used.get(key, 0) + 1
        if len(used) <= budget:
            return [flat]
        rare = min((k for k in used if k not in "OQRY"), key=lambda k: (used[k], k))
        rgb = _rgb(BODY[rare])
        near = min((k for k in used if k != rare),
                   key=lambda k: sum((a - b) ** 2 for a, b in zip(_rgb(BODY[k]), rgb)))
        flat = {at: near if key == rare else key for at, key in flat.items()}


def _rgb(hex6):
    return tuple(int(hex6[i:i + 2], 16) for i in (0, 2, 4))


def body_frame(frame, height, build, race="human"):
    img = to_image(within_budget(coloured_outline(body_pixels(frame, height, build, race))), BODY)
    return shadow_under(turned(img, frame), frame)


def sheet(make_frame):
    out = Image.new("RGBA", (COLUMNS * FRAME, SHEET_ROWS * FRAME), (0, 0, 0, 0))
    for name, frames in ANIMATIONS:
        row, first = LAYOUT[name]
        for col, frame in enumerate(frames):
            at = first + col
            if at >= COLUMNS:
                out.paste(make_frame(frame), ((at - COLUMNS) * FRAME, WRAP[name] * FRAME))
            else:
                out.paste(make_frame(frame), (at * FRAME, row * FRAME))
    return out


# --------------------------------------------------------------- looks
# Head looks are drawn on the box: the skull spans x 14..29, y 12..24, the
# eyes sit at x 19 and 24 on rows 19-20. Maps start at x 11 unless noted.
HX = 11


def head_look(rows, y0, x0=HX):
    return {"head": layer_grid(rows, x0, y0)}


HAIR = {}
HAIR["hair_0"] = head_look([  # Tousled
    ".......oo....oo.......",
    "......oMMo..oMMo..o...",
    ".....oMMMMooMMmMoomo..",
    "....oMMMMMMMMMMmmmmo..",
    "...oMMMMMMMMMMMmmmmmo.",
    "..oMMMMMMMMMMMMmmmmmdo",
    "..oMMMMMmMMMMMmmmmmmdo",
    ".oMMMMmMMMmMMmMmmmmddo",
    ".oMMMmMMMmMMMmMmmmdmdo",
    ".oMMmoMmoMMmoMmdomddo.",
    ".oMmo.mo.oMo.omo.odmo.",
    ".omo..o...o...o...odo.",
    ".omo..............odo.",
    "..oo..............oo..",
], 7)
HAIR["hair_1"] = head_look([  # Cropped
    "......oooooooooo......",
    "....ooMMMMMMMMMmoo....",
    "...oMMMMMMMMMMMmmmo...",
    "..oMMMMMMMMMMMMmmmmo..",
    "..oMMMMMMMMMMMmmmmdo..",
    "..oMMmMMMmMMMmmmmddo..",
    "..omoMmoMmoMmoMmoddo..",
    "..oo.o..o..o..o..oo...",
], 10)
HAIR["hair_2"] = head_look([  # Long
    ".......oooooooo.......",
    ".....ooMMMMMMMMoo.....",
    "....oMMMMMMMMMMmmo....",
    "...oMMMMMMMMMMMmmmo...",
    "..oMMMMMMMMMMMMmmmmo..",
    "..oMMMMMmMMMMMmmmmmdo.",
    ".oMMMMmMMMMmMMMmmmmdo.",
    ".oMMMmoMMmoMMmoMmmdmdo",
    ".oMMmo.omo.omo.ommdmdo",
    ".oMMo..............mdo",
    ".oMmo..............mdo",
    ".oMmo..............mdo",
    ".oMmo..............mdo",
    ".oMmo..............mdo",
    ".omdo..............ddo",
    ".omdo..............ddo",
    ".omdo..............ddo",
    "..odo..............do.",
    "..oo...............oo.",
], 9)
HAIR["hair_6"] = head_look([  # Spiky
    "....o.....o.....o.....",
    "....oo...oMo...oMo....",
    "...oMo..oMMo..oMmo..o.",
    "...oMMooMMMMooMmmo.omo",
    "o..oMMMMMMMMMMmmmmomdo",
    "oMooMMMMMMMMMMMmmmmmo.",
    ".oMMMMMMMMMMMMMmmmmmo.",
    "..oMMMMMMMMMMMMmmmmdo.",
    ".oMMMMmMMMMMmMMmmmmddo",
    ".oMMMmoMMMmoMmmomdmddo",
    "..oMo.oMmo.oMo.omo.do.",
    "..oo...oo...oo..oo.oo.",
], 6)
HAIR["hair_9"] = head_look([  # Wild mane
    ".....oo..oooo..oo.....",
    "....oMMooMMMMooMmo....",
    "...oMMMMMMMMMMMmmmo...",
    "..oMMMMMMMMMMMMmmmmo..",
    ".oMMMMMMMMMMMMMmmmmmo.",
    ".oMMMMMMMMMMMMmmmmmmdo",
    "oMMMMMmMMMMMmMMmmmmmdo",
    "oMMMMmMMMmMMMmmmmmdmdo",
    "oMMMmoMMmoMMmoMmmmdmdo",
    "oMMmo.omo.omo.omdmddo.",
    "oMMmo.............mddo",
    "oMmmo.............mddo",
    "oMmdo.............dddo",
    ".omdo.............ddo.",
    ".omo...............do.",
    "..o.................o.",
], 7)
HAIR["hair_3"] = head_look([  # Ponytail
    "......oooooooo........",
    "....ooMMMMMMMMoo......",
    "...oMMMMMMMMMMmmooo...",
    "..oMMMMMMMMMMMmmmmMo..",
    "..oMMMMMMMMMMMmmmmMMo.",
    "..oMMMMmMMMMMmmmmdomMo",
    "..oMMmoMMmoMMmomddoMmo",
    "..omo.omo.omo.omddoMmo",
    "..oo...o...o...oddomdo",
    "...................mdo",
    "...................mdo",
    "..................omdo",
    "..................odo.",
    "...................o..",
], 9)
HAIR["hair_4"] = head_look([  # Mohawk
    "..........oo..........",
    ".........oMmo.........",
    ".........oMmo.........",
    "........oMMmmo........",
    "........oMMmmo........",
    "........oMMmmo........",
    ".......oMMMmmdo.......",
    ".......oMMMmmdo.......",
    "........oMmmdo........",
    ".........oooo.........",
], 5)
HAIR["hair_5"] = head_look([  # Topknot
    ".........oooo.........",
    "........oMMMmo........",
    "........oMMmmo........",
    ".........oDDo.........",
    "......ooommmmooo......",
    "....ooMMMMMMMMMmoo....",
    "...oMMMMMMMMMMMmmmo...",
    "..oMMMMMMMMMMMMmmmmo..",
    "..oMMMMMMMMMMMmmmmdo..",
    "..oMMmMMMmMMMmmmmddo..",
    "..omoMmoMmoMmoMmoddo..",
    "..oo.o..o..o..o..oo...",
], 6)
HAIR["hair_7"] = head_look([  # Bob
    ".......oooooooo.......",
    ".....ooMMMMMMMMoo.....",
    "....oMMMMMMMMMMmmo....",
    "...oMMMMMMMMMMMmmmo...",
    "..oMMMMMMMMMMMMmmmmo..",
    "..oMMMMMMMMMMMMmmmmo..",
    ".oMMMMMMMMMMMMMmmmmdo.",
    ".oMMmmmmmmmmmmmmmmddo.",
    ".oMMoooooooooooooomdo.",
    ".oMmo............omdo.",
    ".oMmo............omdo.",
    ".oMmo............omdo.",
    ".omdo............oddo.",
    ".omddo..........oddo..",
    "..oooo..........oooo..",
], 9)
HAIR["hair_8"] = head_look([  # Braids
    "......oooooooooo......",
    "....ooMMMMMMMMMmoo....",
    "...oMMMMMMMMMMMmmmo...",
    "..oMMMMMMMMMMMMmmmmo..",
    "..oMMMMMMMMMMMmmmmdo..",
    ".ooMMmMMMmMMMmmmmddoo.",
    ".oMmoMmoMmoMmoMmomdmo.",
    ".oMmo............omdo.",
    ".oMdo............oddo.",
    ".ooo..............ooo.",
    ".oMmo............omdo.",
    ".omdo............oddo.",
    ".ooo..............ooo.",
    ".oMmo............omdo.",
    ".omdo............oddo.",
    "..oo..............oo..",
], 10)
HAIR["hair_10"] = head_look([  # Side sweep
    "......oooooooooo......",
    "....ooMMMMMMMMMMoo....",
    "...oMMMMMMMMMMMMmmo...",
    "..oMMMMMMMMMMMMMmmmo..",
    "..oMMMMMMMMMMMMMmmmdo.",
    "..oMMMMMMMMMMMMmmmmdo.",
    "..omMMMMMMMMMmmmmmddo.",
    "..oooommMMMMmmmmmmddo.",
    "......ooommmmmmmdddo..",
    ".........oooommddo.o..",
    "............ooddo.....",
    "..............oo......",
], 10)
HAIR["hair_11"] = head_look([  # Curls
    "......oo.oooo.oo......",
    ".....oMMoMMMmoMmo.....",
    "....oMMMMMmMMMMmmo....",
    "...oMmMMMMMMmMMmmmo...",
    "..oMMMMmMMMMMMmmmmmo..",
    ".oMMmMMMMmMMMmMmmmdmo.",
    ".oMMMMmMMMMmMMmmdmmdo.",
    ".omMmMMmMMmMMmMmmdmddo",
    ".oMMmoMmoMMoMmomdmddo.",
    ".omMo.omo.oo.omo.dmdo.",
    ".oMmo............omdo.",
    ".omdo............oddo.",
    "..oo..............oo..",
], 7)
HAIR["hair_12"] = head_look([  # Curtains
    ".......oooooooo.......",
    ".....ooMMMMdMMMMoo....",
    "....oMMMMMMdMMMMmmo...",
    "...oMMMMMMMdMMMMmmmo..",
    "..oMMMMMMMMdMMMMmmmmo.",
    "..oMMMMMMModoMMMmmmmo.",
    ".oMMMMMMMo..oMMmmmmdo.",
    ".oMMMMMoo....ooMmmmdo.",
    ".oMMMoo........oommdo.",
    ".oMMo............omdo.",
    ".oMmo............omdo.",
    ".omdo............oddo.",
    "..oo..............oo..",
], 9)
HAIR["hair_13"] = head_look([  # Buzz cut
    "......oooooooooo......",
    "....oodMdMdMdMdmoo....",
    "...odMdMdMdMdMdmdmo...",
    "..odMdMdMdMdMdMdmdmo..",
    "..omdmdmdmdmdmdmdmdo..",
    "..oo..............oo..",
], 11)
HAIR["hair_14"] = head_look([  # Twin tails
    "......oooooooooo......",
    "....ooMMMMMMMMMmoo....",
    "...oMMMMMMMMMMMmmmo...",
    ".yooMMMMMMMMMMMMmmmooy",
    "yyoMMMMMMMMMMMMmmmmoyy",
    "oMoMMmMMMmMMMmmmmddoMo",
    "oMoMoMmoMmoMmoMmoddoMo",
    "oMmoo.o..o..o..o.ooomo",
    "oMmo..............omdo",
    "oMmo..............omdo",
    "oMdo..............oddo",
    "omdo..............oddo",
    ".oo................oo.",
], 10)
HAIR["hair_15"] = head_look([  # Long braid
    "......oooooooooo......",
    "....ooMMMMMMMMMmoo....",
    "...oMMMMMMMMMMMmmmo...",
    "..oMMMMMMMMMMMMmmmmo..",
    "..oMMMMMMMMMMMmmmmdo..",
    ".ooMMmMMMmMMMmmmmddo..",
    ".oMmoMmoMmoMmoMmoddo..",
    ".oMmo.o..o..o..o.oo...",
    ".oMdo.................",
    ".ooo..................",
    ".oMmo.................",
    ".omdo.................",
    ".ooo..................",
    ".oMmo.................",
    ".omdo.................",
    ".oyyo.................",
    ".oMmo.................",
    "..oo..................",
], 10)
HAIR["hair_16"] = head_look([  # Cloud
    ".....oooo....oooo.....",
    "...ooMMMMooooMMmmoo...",
    "..oMMMMMMMMMMMMmmmmo..",
    ".oMMMMMMmMMMMMMmmmmmo.",
    ".oMMMMMMMMMMMmMmmmmmo.",
    "oMMmMMMMMMMMMMMmmmmdmo",
    "oMMMMMMMMMMmMMMmmmmmdo",
    "oMMMMMMmMMMMMMmmmmdmdo",
    "oMMmMMMMMMMMMmmmmmmddo",
    "oMMMMMooooooooommmdmdo",
    ".oMMMo........omddmdo.",
    ".oMMmo........omdmddo.",
    ".omMdo........oddmdo..",
    "..omdo........oddo....",
    "...oo..........oo.....",
], 4)
HAIR["hair_17"] = head_look([  # Undercut
    "......oooooooooooo....",
    "....ooMMMMMMMMMMmmo...",
    "...oMMMMMMMMMMMMmmmo..",
    "..oMMMMMMMMMMMMMmmmdo.",
    "..oMMMMMMMMMMMMmmmddo.",
    "..oddMMMMMMMMmmmmddo..",
    "..o..ooMMMMmmmmdddo...",
    "..o....oooooooooooo...",
], 9)
HAIR["hair_18"] = head_look([  # Messy bun
    ".........o..o.........",
    "........oMooMo........",
    ".......oMMMMmmo.......",
    ".......oMMMmmdo.......",
    "........oDDDDo........",
    "......oooMMMmoo.......",
    "....ooMMMMMMMMMmoo....",
    "...oMMMMMMMMMMMmmmo...",
    "..oMMMMMMMMMMMMmmmmo..",
    "..oMMMMMMMMMMMmmmmdo..",
    ".ooMMmMMMmMMMmmmmddoo.",
    ".oMmo.Mmo.oMo.omoodmo.",
    ".omo...o...o...o..odo.",
    "..oo..............oo..",
], 5)
HAIR["hair_19"] = head_look([  # Slicked back
    "......oooooooooo......",
    "....ooMMMMMMMMMmoo....",
    "...oMMddMMddMMddmmo...",
    "..oMMMMMMMMMMMMmmmmo..",
    "..oMMddMMddMMddmmmdo..",
    "..oMMMMMMMMMMMmmmmdo..",
    "..ooooooooooooooooo...",
], 10)
HAIR["hair_20"] = head_look([  # Shaggy
    "......oooooooooo......",
    "....ooMMMMMMMMMmoo....",
    "...oMMMMMMMMMMMmmmo...",
    "..oMMMMMMMMMMMMmmmmo..",
    ".oMMMMMMMMMMMMMmmmmdo.",
    ".oMMMmMMmMMmMMmmmmddo.",
    ".oMMoMmoMmoMmoMmmoddo.",
    ".oMmo.mo.mo.mo.mo.mdo.",
    ".oMmo..o..o..o..o.mdo.",
    ".oMmmo...........omddo",
    ".omdmo...........oddo.",
    "..odo.............do..",
    "...o..............o...",
], 10)


def face(rows, y0, x0=14):
    return {"head": layer_grid(rows, x0, y0)}


def pair(rows, y0, x0):
    """A left-side map and its mirror on the right (ears, horns)."""
    left = layer_grid(rows, x0, y0)
    return {"head": merged(left, mirror(left))}


LOOK = {}
LOOK["eyes"] = {"head": layer_grid(["M"], 19, 20) | layer_grid(["M"], 24, 20)}

# --- beards (tinted with the hair colour)
LOOK["beard_1"] = face([  # Moustache
    "....oooooooo....",
    "...oMMmooMmmo...",
    "....oo....oo....",
], 21)
LOOK["beard_2"] = face([  # Goatee
    "....oooooooo....",
    "...oMMmooMmmo...",
    "....oo.oo.oo....",
    "......oMmo......",
    "......oMdo......",
    ".......oo.......",
], 21)
_SHORT = [
    "o..............o",
    "oMo..........omo",
    "oMMo.oMMmmo.omdo",
    "oMMMoMmoomMomddo",
    ".oMMMMMMMMmmddo.",
]
LOOK["beard_3"] = face(_SHORT + [  # Short beard
    "..ooMMMMMmmdoo..",
    "....oooooooo....",
], 19)
LOOK["beard_4"] = face(_SHORT + [  # Long beard
    ".oMMMMMMMMmmddo.",
    "..oMMMMMMmmddo..",
    "..oMMMmMMmmddo..",
    "...oMMMMmmddo...",
    "....oMMmmddo....",
    ".....oMmmdo.....",
    "......oMdo......",
    ".......oo.......",
], 19)
LOOK["beard_5"] = face(_SHORT + [  # Forked beard
    ".oMMMMMMMMmmddo.",
    "..oMMMMooMmmdo..",
    "..oMMmo..oMmdo..",
    "...oyyo..oyyo...",
    "...oMdo..oMdo...",
    "....oo....oo....",
], 19)
LOOK["beard_6"] = face([  # Chin strap
    "o..............o",
    "oo............oo",
    "oMo..........odo",
    "oMo..........odo",
    ".oMo........odo.",
    "..oMMMMMMMMmdo..",
    "...oooooooooo...",
], 18)
LOOK["beard_7"] = face([  # Mutton chops
    "o..............o",
    "oo............oo",
    "oMo..........omo",
    "oMMo.oooooo.omdo",
    "oMMMoMmoomMomddo",
    ".oMMo.oooo.omdo.",
    "..oo........oo..",
], 18)
LOOK["beard_8"] = face(_SHORT + [  # Braided beard
    "..ooMMMMMmmdoo..",
    "....ooMMmmoo....",
    "......oMmo......",
    "......oooo......",
    "......oMmo......",
    "......oyyo......",
    "......oMdo......",
    ".......oo.......",
], 19)

# --- ears (tinted with the skin)
LOOK["ears_1"] = pair([  # Pointed
    "o....",
    "oMo..",
    ".oMMo",
    ".omMo",
    "..ooo",
], 16, 10)
LOOK["ears_2"] = pair([  # Long
    "o......",
    "oMo....",
    ".oMMo..",
    "..omMMo",
    "...omMo",
    "....ooo",
], 14, 8)
LOOK["ears_3"] = pair([  # Beast (on top, in the hair colour)
    "o....",
    "oMo..",
    "oMpo.",
    "oMppo",
    "oMMMo",
    ".ooo.",
], 7, 15)
LOOK["ears_4"] = pair([  # Fins
    "o.....",
    "oMo...",
    "oMdMo.",
    ".oMdMo",
    "oMdMMo",
    "oMMmo.",
    ".ooo..",
], 15, 9)

# --- horns (bone, in their own colours)
LOOK["horns_1"] = pair([  # Nubs
    ".o.",
    "ovo",
    "oVo",
], 9, 16)
LOOK["horns_2"] = pair([  # Ram
    "..oooo..",
    ".ovvVVo.",
    "ovVoozVo",
    "ovo..oVo",
    "ovVo.ozo",
    ".oVVozo.",
    "..oooo..",
], 13, 9)
LOOK["horns_3"] = pair([  # Devil
    "o....",
    "ovo..",
    "ovo..",
    "oVvo.",
    ".oVvo",
    ".oVVo",
    "..oVo",
    "..ooo",
], 3, 13)
LOOK["horns_4"] = pair([  # Antlers
    "o...o...",
    "ovo.ovo.",
    ".ovoovo.",
    "..ovVo..",
    "o.oVvo..",
    "ovoVVo..",
    ".ovVzo..",
    "..oVzo..",
    "...ooo..",
], 2, 11)
LOOK["horns_5"] = {"head": merged(layer_grid([  # Crystal crown
    "..oo..",
    ".ocCo.",
    ".ocCo.",
    "ocCCKo",
    "ocCCKo",
    "ocCKKo",
    ".oooo.",
], 19, 4), mirror(layer_grid([
    ".o..",
    "oco.",
    "ocCo",
    "oCKo",
    ".oo.",
], 15, 8)), layer_grid([
    ".o..",
    "oco.",
    "ocCo",
    "oCKo",
    ".oo.",
], 15, 8))}
LOOK["horns_6"] = {"head": layer_grid([  # Unicorn
    "...o...",
    "..ovo..",
    "..ovo..",
    "..oVo..",
    ".ovVvo.",
    ".oVvzo.",
    ".ovVzo.",
    "..ooo..",
], 18, 3)}

# --- hats (pale ones take the dye)
LOOK["hat_1"] = head_look([  # Hood
    ".......oooooooo.......",
    ".....ooMMMMMMMMoo.....",
    "....oMMMMMMMMMMmmo....",
    "...oMMMMMMMMMMMmmmo...",
    "..oMMMMMMMMMMMMmmmmo..",
    "..oMMMMMoooooommmmmo..",
    ".oMMMMooDDDDDDoommmdo.",
    ".oMMMoDDDDDDDDDDomddo.",
    ".oMMoD..........Domdo.",
    ".oMMo............omdo.",
    ".oMMo............omdo.",
    ".oMmo............omdo.",
    ".oMmo............omdo.",
    ".oMmmo..........omddo.",
    "oMMmmmo........ommdddo",
    "oMMmmmmoooooooommmdddo",
    ".oooooooooooooooooooo.",
], 8)
LOOK["hat_2"] = head_look([  # Bandana
    "..oooooooooooooooo....",
    "..oMMMMMMMMMMMmmmmoo..",
    "..oMmMMMmMMMmMmmmdomo.",
    "..oooooooooooooooomMdo",
    "..................oMmo",
    "...................oo.",
], 13)
LOOK["hat_3"] = head_look([  # Straw hat
    ".......oooooooo.......",
    "......otttttttTo......",
    ".....otttttttttTo.....",
    ".....otTtTtTtTTTo.....",
    "...oo!!!!!!!!!!!!oo...",
    ".oottttttttttttttTTTo.",
    "otttTtTtTtTtTtTtTTTTqo",
    ".ooqqqqqqqqqqqqqqqqqo.",
    "...oooooooooooooooo...",
], 6)
LOOK["hat_4"] = head_look([  # Wizard hat
    "................ooo...",
    "..............ooMmo...",
    ".............oMMmo....",
    "............oMMMo.....",
    "...........oMMMmo.....",
    "..........oMMMmmo.....",
    ".........oMMMMmmo.....",
    "........oMMMMMmmmo....",
    ".......oMMMMMMmmmo....",
    "......oDDDyyyDDDDDo...",
    "......oDDyoeyDDDDDo...",
    "..ooooMMMyyyMMmmmmoooo",
    "ooMMMMMMMMMMMMMmmmmmmo",
    ".oooooooooooooooooooo.",
], 1)
LOOK["hat_5"] = head_look([  # Flower crown
    ".....o..o.oo.o..o.....",
    "....o%o.&o**o&.o%o....",
    "...o%y%o&o*y*o&o%y%o..",
    "...oG%G7&&***&&7G%Go..",
    "....oGG77GG77GG77GGo..",
    ".....oooooooooooooo...",
], 8)
LOOK["hat_6"] = head_look([  # Circlet
    "..........oo..........",
    ".........oyyo.........",
    ".....oooorrRoooo......",
    "....oyyyyoRoyyyyjo....",
    ".....oooooooooooo.....",
], 10)
LOOK["hat_7"] = head_look([  # Feathered cap
    "....................o.",
    "...................o9o",
    "..................o90o",
    "......oooooooooo.o90o.",
    "....ooMMMMMMMMMmo90o..",
    "...oMMMMMMMMMMMmmo0o..",
    "..oMMMMMMMMMMMMmmmmo..",
    "..oDDDDDDDDDDDDDDDDo..",
    "..oooooooooooooooooo..",
], 5)
LOOK["hat_8"] = head_look([  # Headband
    "..oooooooooooooooo....",
    ".ooMMMMMMMMMMMMmmmo...",
    "oMoDDDDDDDDDDDDDDDo...",
    "oMooooooooooooooooo...",
    ".oMo..................",
    "..oo..................",
], 14)
LOOK["hat_9"] = head_look([  # Woolly hat
    "..........oo..........",
    ".........oMMo.........",
    ".........oMmo.........",
    "......oooooooooo......",
    "....ooMMMMMMMMMmoo....",
    "...oMMMMMMMMMMMmmmo...",
    "..oMMMMMMMMMMMMmmmmo..",
    "..oDMDMDMDMDMDMDMDDo..",
    "..oDDDDDDDDDDDDDDDDo..",
    "..oooooooooooooooooo..",
], 5)
LOOK["hat_10"] = head_look([  # Tricorn
    "........oooooo........",
    "......ooMMMMMMoo......",
    "....ooMMMMMMMMmmoo....",
    ".ooooMMMMMMMMMMmmmoooo",
    "oyMMMMMMMMMMMMMMmmmmyo",
    ".oyyMMMMMMMMMMMmmmyyo.",
    "..ooyyyyyyyyyyyyyyoo..",
    "....oooooooooooooo....",
], 7)

# --- worn on the face
LOOK["acc_1"] = face([  # Spectacles
    "...oooo..oooo...",
    "...o+.oooo+.o...",
    "...o..o..o..o...",
    "...oooo..oooo...",
], 18)
LOOK["acc_2"] = face([  # Eyepatch
    "oo..............",
    "..oo............",
    "....oo..oooo....",
    "......oooeeeo...",
    ".........eeeo...",
    ".........ooo....",
], 15)
LOOK["acc_3"] = face([  # Monocle
    ".........yyyy...",
    ".........y+.y...",
    ".........y..y...",
    ".........yyyy...",
    "............y...",
    "............y...",
], 18)
LOOK["acc_4"] = face([  # Earrings
    "y..............y",
    "r..............r",
], 21, 13)
LOOK["acc_5"] = face([  # Nose ring
    ".......yy.......",
    "......y..y......",
    ".......yy.......",
], 21)
LOOK["acc_6"] = face([  # Face cloth
    ".oooooooooooooo.",
    "oMMMMMMMMMMmmmdo",
    "oMMMMMMdMMMmmmdo",
    ".oMMMMMdMMmmmdo.",
    "..ooMMMdMmmdoo..",
    "....oooooooo....",
], 21)

# --- marks on the skin (no outline; their own colours)
LOOK["mark_1"] = face(["!...", ".!..", ".!..", "..!."], 17, 25)                      # Scar
LOOK["mark_2"] = face(["......bb......", "..............", "..............",
                       "..............", "..............", "...bbb..bbb...", ], 15, 15)  # War paint
LOOK["mark_3"] = face(["~......~", "..~..~..", "........"], 21, 18)                 # Freckles
LOOK["mark_4"] = face(["pp......pp"], 21, 17)                                       # Blush
LOOK["mark_5"] = face([".u.", "u+u", ".u."], 14, 20)                                # Brow gem
LOOK["mark_6"] = face(["eee..", "ee...", "e...."], 21, 16)                          # Tattoo
LOOK["mark_7"] = face(["i....i", "i....i"], 22, 19)                                 # Tusks
LOOK["mark_8"] = face(["i..i"], 23, 20)                                             # Fangs
LOOK["mark_9"] = face(["aaa....aaa", "..........", "aa......aa"], 21, 17)          # Woad
LOOK["mark_10"] = face([".#.", "###", ".#."], 20, 26)                               # Star
LOOK["mark_11"] = face(["yyy....yyy", "..........", "...yyyy..."], 21, 17)         # Gold paint
LOOK["mark_12"] = face([".U.", "UeU", ".U."], 14, 20)                               # Third eye

# What each race has of its own is drawn into its body (people_races.py).
LOOK.update(HAIR)
# What only some races wear (people_looks.py): crests, frills, moss and
# crystals instead of hair, their own beards and face marks.
for _drawn in (RACE_LOOKS.HAIR, RACE_LOOKS.BEARD, RACE_LOOKS.MARK):
    for _name, _maps in _drawn.items():
        LOOK[_name] = {"head": merged(*(layer_grid(rows, x0, y0) for rows, x0, y0 in _maps))}


# --- worn on the body: anchored to the torso (x 16..27 at average build)
def body_look(rows, y0, x0, fit=True, behind=False):
    return {"torso": layer_grid(rows, x0, y0), "fit": fit, "behind": behind}


LOOK["neck_1"] = body_look([  # Scarf
    "..oooooooo..",
    ".oMMMMMMmmo.",
    ".oMMMMmmmmdo",
    "..oooooMmdo.",
    "......oMmdo.",
    "......oMddo.",
    ".......ooo..",
], 23, 16, fit=False)
LOOK["neck_2"] = body_look([  # Fur collar
    "...oooooooooo...",
    ".ooHhhhhhhhhHHoo",
    "ohhhhHhhhHhhHHko",
    "oHhhHhhHhhHHkHko",
    ".ooHkoooooooHkoo",
    "...oo......oo...",
], 23, 14, fit=False)
LOOK["neck_3"] = body_look([  # Shawl
    "..oooooooo..",
    ".oMMMMMMmmo.",
    "oMMMMMMMmmdo",
    ".oMMMMMmmdo.",
    "..oMMMmmdo..",
    "...oMmmdo...",
    "....oddo....",
    ".....oo.....",
], 23, 16, fit=False)
LOOK["neck_4"] = body_look([  # Pendant
    "y......y",
    ".y....y.",
    "..y..y..",
    "...oo...",
    "..oyro..",
    "...oo...",
], 24, 18, fit=False)
LOOK["neck_5"] = body_look([  # Bandolier
    "oo..........",
    "oLLo........",
    ".oLLo.......",
    "..oLsLo.....",
    "...oyyo.....",
    "....oLLo....",
    ".....oLLo...",
    "......oLLo..",
    ".......oLLo.",
    "........oo..",
], 24, 16, fit=False)

# Garments over the tunic, in the clothes colour (greys take its tones).
LOOK["outfit_1"] = body_look([  # Robe to the ankles, with a gold sash
    ".oooooooooooo.",
    "oMMMMdddMMMmmo",
    "oMMMMMddMMMmmo",
    "oMMMMMMMMMMmmo",
    "oMMMMMMMMMMmmo",
    "oyyyyyyyyyyYYo",
    "oMMMMMMMMMMmmo",
    "oMMMMMdMMMMmmo",
    "oMMMMMdMMMMmmo",
    ".oMMMMdMMMmmo.",
    ".oMMMMdMMMmmo.",
    ".oMMMMdMMMmmo.",
    ".oMMMMdMMMmmo.",
    ".oMMMMdMMmmmo.",
    ".oddddddddddo.",
    ".oooooooooooo.",
], 24, 15)
LOOK["outfit_2"] = body_look([  # Open vest over the shirt
    ".oooo....oooo.",
    "oMMmo....oMmmo",
    "oMMmo....oMmmo",
    "oMMMmo..oMMmmo",
    "oMMMmo..oMMmmo",
    "oMMMMo..oMMmmo",
    "oMMMMmooMMMmmo",
    "oddddddddddddo",
    ".oooooooooooo.",
], 24, 15)
LOOK["outfit_3"] = body_look([  # Long coat with a high collar and buttons
    "oooo......oooo",
    "oMMMoo..ooMmmo",
    "oMMMMMooMMMmmo",
    "oMMMMMyoMMMmmo",
    "oMMMMMMoMMMmmo",
    "oMMMMMyoMMMmmo",
    "oMMMMMMoMMMmmo",
    "oMMMMMyoMMMmmo",
    "oMMMMMMoMMMmmo",
    ".oMMMMMoMMMmo.",
    ".oMMMMdodMMmo.",
    ".oMMMdd.ddMmo.",
    ".ooooo...oooo.",
], 23, 15)
LOOK["outfit_4"] = body_look([  # Jerkin: crossed straps and studs
    ".oooooooooooo.",
    "oMMMMMMMMMMmmo",
    "oMyMMMMMMMMmyo",
    "oMMMdMMMMdMmmo",
    "oMMMMdMMdMMmmo",
    "oMMMMMddMMMmmo",
    "oMMMMdMMdMMmmo",
    "oddddddddddddo",
    ".oooooooooooo.",
], 24, 15)
LOOK["outfit_5"] = body_look([  # Dress: a fitted bodice and a full skirt
    "..oooooooooooo..",
    ".oMMMMMMMMMMmmo.",
    ".oMMMMMMMMMMmmo.",
    "..oMMMMMMMMmmo..",
    "..oMMMMMMMMmmo..",
    "..oyyyyyyyyYYo..",
    ".oMMMMMMMMMMmmo.",
    ".oMMMMdMMdMMmmo.",
    "oMMMMMdMMdMMmmmo",
    "oMMMMdMMMMdMmmmo",
    "oMMMMdMMMMdMmmmo",
    "oMMMdMMMMMMdmmmo",
    "odddddddddddddo.",
    ".oooooooooooooo.",
], 24, 14)
LOOK["outfit_6"] = body_look([  # Rags: patched and torn at the hem
    ".oooooooooooo.",
    "oMMMMMMdMMMmmo",
    "oMMdMMMMMMMmmo",
    "oMMMMMMMMMdmmo",
    "oMMMMdMMMMMmmo",
    "oMMMMMMMMMMmmo",
    "oMMdMMMMMdMmmo",
    "oMoMMoMMoMMmmo",
    ".o.oo.oo.oooo.",
], 24, 15)

# Capes hang behind: the body is drawn over them, so only the edges and
# the hem show round the figure.
LOOK["cape_1"] = body_look([  # Short cape
    "...oooooooooooo...",
    "..oMMMMMMMMMMmmo..",
    ".oMMMMMMMMMMMmmmo.",
    ".oMMMMMMMMMMMmmmo.",
    "oMMMMMMMMMMMMmmmdo",
    "oMMMMMMMMMMMmmmmdo",
    "oMMMMMMMMMMMmmmddo",
    "oMMMMMMMMMMmmmmddo",
    "oDDDDDDDDDDDDDDDDo",
    ".oooooooooooooooo.",
], 24, 13, behind=True)
LOOK["cape_2"] = body_look([  # Long cloak
    "...oooooooooooo...",
    "..oMMMMMMMMMMmmo..",
    ".oMMMMMMMMMMMmmmo.",
    ".oMMMMMMMMMMMmmmo.",
    "oMMMMMMMMMMMMmmmdo",
    "oMMMMMMMMMMMmmmmdo",
    "oMMMMMMMMMMMmmmddo",
    "oMMMMMMMMMMmmmmddo",
    "oMMdMMMMMMMMmmdmdo",
    "oMMdMMMMMMMmmmdmdo",
    "oMMdMMMMMMMmmmdmdo",
    "oMMdMMMMMMmmmmdmdo",
    "oMMdMMMMMMmmmmdmdo",
    "oMMdMMMMMmmmmmdddo",
    "oMMdMMMMMmmmmmdddo",
    "oDDDDDDDDDDDDDDDDo",
    ".oooooooooooooooo.",
], 24, 13, behind=True)
LOOK["cape_3"] = body_look([  # Tattered cloak
    "...oooooooooooo...",
    "..oMMMMMMMMMMmmo..",
    ".oMMMMMMMMMMMmmmo.",
    ".oMMMMMMMMMMMmmmo.",
    "oMMMMMMMMMMMMmmmdo",
    "oMMMMMMMMMMMmmmmdo",
    "oMMMMMMMMMMMmmmddo",
    "oMMdMMMMMMMmmmmddo",
    "oMMdMMMMMMMmmmdmdo",
    "oMMdMMMMMMmmmmdmdo",
    "oMdoMMMMoMmmmodmdo",
    "odo.oMMo.omdo.oddo",
    ".o...oo...oo...oo.",
], 24, 13, behind=True)
LOOK["cape_4"] = body_look([  # Feather mantle
    "..oooooooooooooo..",
    ".o99999999999990o.",
    "o9990999099909900o",
    "o9909909990990900o",
    ".o90o90o90o90o90o.",
    "..o0o.o0o.o0o.o0o.",
    "...o...o...o...o..",
], 23, 13, fit=False)

# Tails and wings, behind the body.
LOOK["tail_1"] = body_look([  # Devil
    "oo........",
    "oMo.......",
    "ooMo......",
    "..oMo.....",
    "...oMo...o",
    "....oMoooo",
    ".....oMMMo",
    "......oooo",
], 25, 7, fit=False, behind=True)
LOOK["tail_1"]["torso"] = mirror(LOOK["tail_1"]["torso"], 43) if False else LOOK["tail_1"]["torso"]
LOOK["tail_2"] = body_look([  # Brush
    "..oooo....",
    ".oMMMMoo..",
    "oMMMMMMMoo",
    "oMMMMMMmmo",
    "ovMMMMmmmo",
    "ovvMMmmmo.",
    ".ovvooooo.",
    "..oo......",
], 26, 8, fit=False, behind=True)
LOOK["tail_3"] = body_look([  # Lizard
    "........oooo",
    "......ooMMmo",
    "....ooMMmmdo",
    "..ooMMmmddo.",
    ".oMmdddooo..",
    "oMdooo......",
    ".oo.........",
], 28, 6, fit=False, behind=True)
LOOK["wings_1"] = body_look([  # Fairy
    ".oo....................oo.",
    "oMMoo................ooMMo",
    "oMMMMo..............oMMMMo",
    "oMMdMMo............oMMdMMo",
    ".oMMdMMo..........oMMdMMo.",
    "..oMMMMo..........oMMMMo..",
    "...oooo............oooo...",
    "..oMMMo............oMMMo..",
    ".oMMdo..............odMMo.",
    ".oooo................oooo.",
], 16, 9, fit=False, behind=True)
LOOK["wings_2"] = body_look([  # Bat
    "oo......................oo",
    "oMoo..................ooMo",
    "oMMMoo..............ooMMMo",
    "oMdMMMoo..........ooMMMdMo",
    "oMdMdMMMo........oMMMdMdMo",
    "oMdMdMMMo........oMMMdMdMo",
    ".oMoMoMMo........oMMoMoMo.",
    "..o.o.oo..........oo.o.o..",
], 17, 9, fit=False, behind=True)
LOOK["wings_3"] = body_look([  # Awakened: pale feathers tipped with gold
    ".oo........................oo.",
    "oMMoo....................ooMMo",
    "oMMMMoo................ooMMMMo",
    "oMMmMMMoo............ooMMMmMMo",
    ".oMMmMMMMo..........oMMMMmMMo.",
    "..oMMmMmMMo........oMMmMmMMo..",
    "..oMyMmMmMo........oMmMmMyMo..",
    "...oMyMmmo..........ommMyMo...",
    "....oMyMo............oMyMo....",
    ".....oyo..............oyo.....",
    "......o................o......",
], 17, 7, fit=False, behind=True)


# --------------------------------------------------------------- armour
# Plate is drawn pale and tinted with its metal in the game; leather, fur,
# gold and the Heartsworn set keep their own colours.
ARMOUR = {}


def head_piece(rows, y0, x0=13):
    return {"head": layer_grid(rows, x0, y0)}


_CAP = [
    ".....oooooooo.....",
    "...ooMMMdMMMmoo...",
    "..oMMMMMdMMMMmmo..",
    ".oMMMMMMdMMMMmmmo.",
    ".oMMMMMMdMMMMmmmo.",
    "oMMMMMMMdMMMMmmmdo",
    "oDDDDDDDDDDDDDDDDo",
]
ARMOUR["helmet"] = head_piece(_CAP + [
    "oMmo....oMo...omdo",
    "oMmo....oMo...omdo",
    "oMmo.....o....omdo",
    "omdo..........oddo",
    ".oo............oo.",
], 10)
ARMOUR["helmet_plate_1"] = ARMOUR["helmet"]
ARMOUR["helmet_plate_2"] = head_piece([
    ".....oooooooo.....",
    "...ooMMMMMMMmoo...",
    "..oMMMMMMMMMMmmo..",
    ".oMMMMMMMMMMMmmmo.",
    ".oMMMMMMMMMMMmmmo.",
    "oMMMMMMMMMMMMmmmdo",
    "oDDDDDDDDDDDDDDDDo",
    "oMMMMMMMMMMMMmmmdo",
    "oMeeeeeeeeeeeeemdo",
    "oMMMMMMMdMMMMmmmdo",
    "oMMMMMMMdMMeMemmdo",
    "oMMMMMMMdMMMMmmmdo",
    ".oMMMMMMdMMeMemdo.",
    "..oDDDDDDDDDDDDo..",
    "...oooooooooooo...",
], 10)
ARMOUR["helmet_plate_3"] = head_piece([
    "oo.......oo.......oo",
    "oMo.....oyyo.....oMo",
    "oMMo...oyaayo...oMmo",
    ".oMMoooooyyoooooomo.",
    "..oMMMMMMdMMMMmmmo..",
    "...oMMMMMdMMMMmmmo..",
    "..oMMMMMMdMMMMmmmmo.",
    "..oMMMMMMdMMMMmmmmo.",
    ".oMMMMMMMdMMMMmmmmdo",
    ".oyyyyyyyyyyyyyyyyyo",
    ".oMmo....oMo...omdo.",
    ".oMmo....oMo...omdo.",
    ".oMmo.....o....omdo.",
    ".omdo..........oddo.",
    "..oo............oo..",
], 7, 12)
ARMOUR["helmet_leather"] = head_piece([
    ".....oooooooo.....",
    "...oolllslllLoo...",
    "..olllllslllLLLo..",
    ".olllllllsllLLLLo.",
    ".olllllllsllLLLLo.",
    "olllllllllllLLLLNo",
    "oNsNNsNNsNNsNNsNNo",
    "olLo..........oLNo",
    "olLo..........oLNo",
    "oLNo..........oNNo",
    ".oo............oo.",
], 10)
ARMOUR["helmet_crown"] = head_piece([
    "..o....o..o....o..",
    ".oyo..oyooyo..oyo.",
    ".oyyooyyrryyooyyo.",
    "oyyyyyyyyyyyyyyyYo",
    "oyrYyyyYrrYyyyYrYo",
    "ojjjjjjjjjjjjjjjjo",
    ".oooooooooooooooo.",
], 7)
ARMOUR["helmet_heart"] = head_piece([
    ".....oo4oo4oo.....",
    "...oo1114111oo....",
    "..o1111545111o....",
    ".o111115551112o...",
    ".o111111511122o...",
    "o1111111111122o...",
    "o4444444444444o...",
    "o11111111111222o..",
    "o1e66eeeee66e23o..",
    "o11111111111223o..",
    "o1111111111123o...",
    ".o1111111111223o..",
    "..o33333333333o...",
    "...ooooooooooo....",
], 10)
# The heart helm is drawn left-weighted; centre it on the head.
ARMOUR["helmet_heart"] = head_piece([
    "......oo4oo4oo......",
    "....oo1114111oo.....",
    "...o11115451112o....",
    "..o1111155511122o...",
    "..o1111115111122o...",
    ".o111111111111122o..",
    ".o444444444444444o..",
    ".o111111111111222o..",
    ".o1ee66eeee66ee23o..",
    ".o111111111111223o..",
    ".o111111111111223o..",
    "..o1111111111223o...",
    "...o33333333333o....",
    "....ooooooooooo.....",
], 10, 12)
ARMOUR["hood"] = head_piece([
    "......oooooooooo......",
    "....ooMMMMMMMMMmoo....",
    "...oMMMMMMMMMMMMmmo...",
    "..oMMMMMMMMMMMMMmmmo..",
    ".oMMMMMMMMMMMMMMmmmmo.",
    ".oMMMMMooooooooommmmo.",
    "oMMMMooxxxxxxxxoommmdo",
    "oMMMoxxxxxxxxxxxxommdo",
    "oMMoxx..........xxomdo",
    "oMMoxx..........xxomdo",
    "oMMoxx..........xxomdo",
    "oMMox............xomdo",
    "oMMmo............omddo",
    "oMMmmo..........ommddo",
    "oMMmmmo........ommmddo",
    "oMMmmmmoooooooommmmddo",
    ".oooooooooooooooooooo.",
], 7, 11)


def chest_piece(rows, y0=24, x0=16, extra=None):
    piece = {"torso": layer_grid(rows, x0, y0), "fit": True}
    if extra:
        piece["torso"].update(extra)
    return piece


_PLATE_CHEST = [
    ".oooooooooo.",
    "oMMMMdMMMmmo",
    "oMMMMdMMMmmo",
    "oMMMMdMMmmmo",
    "oMMMMdMMmmdo",
    "oDDDDDDDDDDo",
    "oMMMMdMMmmdo",
    "oDDDDDDDDDDo",
    "oooooooooooo",
]
ARMOUR["chest"] = chest_piece(_PLATE_CHEST)
ARMOUR["chest_plate_1"] = ARMOUR["chest"]
_PAULDRONS = layer_grid([
    ".ooo..........ooo.",
    "oMMMo........oMmdo",
    "oMMmo........omddo",
    ".ooo..........ooo.",
], 13, 23)
ARMOUR["chest_plate_2"] = chest_piece([
    ".oooooooooo.",
    "oMMMMdMMMmmo",
    "oMwMMdMMwmmo",
    "oMMMMdMMmmmo",
    "oMwMMdMMwmdo",
    "oDDDDDDDDDDo",
    "oMMMMdMMmmdo",
    "oDMDMDMDMDDo",
    "oooooooooooo",
], extra=_PAULDRONS)
ARMOUR["chest_plate_3"] = chest_piece([
    ".oyyyyyyyyo.",
    "oMMMMyyMMmmo",
    "oMMMyrryMmmo",
    "oMMMMyyMMmmo",
    "oMMMMdMMmmdo",
    "oyyyyyyyyyyo",
    "oMMMMdMMmmdo",
    "oDyDyDyDyDDo",
    "oooooooooooo",
], extra=layer_grid([
    ".ooo..........ooo.",
    "oMMMo........oMmdo",
    "oMMmo........omddo",
    "oyyyo........oyyjo",
    ".ooo..........ooo.",
], 13, 23))
# Mail, the first metal anyone wears: a coif of rings over the head and
# shoulders, open at the face, and a ring shirt belted at the waist. The
# rings alternate light and mid so they read as links, shading darker on
# the far side; the game tints it with its metal like plate.
ARMOUR["helmet_chain"] = head_piece([
    ".....oooooooo.....",
    "...ooMmMmMmMmoo...",
    "..oMmMmMmMmMmmdo..",
    ".oMmMmMmMmMmMmdmo.",
    ".omMmMmMmMmMmdmdo.",
    "oMmMmMmMmMmMmmdmdo",
    "oDdDdDdDdDdDdDdDdo",
    "oMmMo........omdmo",
    "omMmo........odmdo",
    "oMmMo........omdmo",
    "omMmMo......omdmdo",
    ".oMmMmo....omdmdo.",
    "..omMmMooooomdmo..",
    "...oooooooooooo...",
], 10)
ARMOUR["chest_chain"] = chest_piece([
    ".oooooooooo.",
    "oMmMmMmMmmdo",
    "omMmMmMmMdmo",
    "oMmMmMmMmmdo",
    "omMmMmMmMdmo",
    "oNNNNyNNNNNo",
    "oMmMmMmMmmdo",
    "omMmMmMmMdmo",
    "o.o.oo.o.o.o",
], extra=layer_grid([
    ".ooo..........ooo.",
    "oMmMo........omdmo",
    "omMmo........odmdo",
    ".ooo..........ooo.",
], 13, 23))
ARMOUR["chest_leather"] = chest_piece([
    ".oooooooooo.",
    "olllsNslLLLo",
    "ollllNlllLLo",
    "olllsNslLLLo",
    "ollllNlllLLo",
    "oNNNNyNNNNNo",
    "olllsNslLLNo",
    "oNNNNNNNNNNo",
    "oooooooooooo",
])
ARMOUR["chest_fur"] = chest_piece([
    "..............",
    "..............",
    "..............",
    "..olllNlllLo..",
    "..olllNllLLo..",
    "..oNNNyNNNNo..",
    "..olllNlllLo..",
    "..oNNNNNNNNo..",
    "..oooooooooo..",
], x0=14, extra=layer_grid([
    "...oooooooooooo...",
    ".oohhhhhhhhhhHHoo.",
    "ohhhhHhhhHhhHHHHko",
    "ohhHhhhHhhhHHkHHko",
    ".ooHkooooooooHkoo.",
    "...oo........oo...",
], 13, 23))
ARMOUR["chest_heart"] = chest_piece([
    ".o44444444o.",
    "o1111111122o",
    "o1115515122o",
    "o1115555122o",
    "o1111551223o",
    "o4444444444o",
    "o1111411223o",
    "o3333433333o",
    "oooooooooooo",
], extra=layer_grid([
    ".ooo..........ooo.",
    "o111o........o123o",
    "o112o........o233o",
    "o444o........o444o",
    ".ooo..........ooo.",
], 13, 23))
ARMOUR["shoulders"] = {"torso": layer_grid([
    ".oooo........oooo.",
    "oMMMmo......oMMmdo",
    "oMMmmo......oMmmdo",
    "oDDDDo......oDDDDo",
    ".oooo........oooo.",
], 13, 23), "fit": True}
ARMOUR["cape"] = dict(LOOK["cape_2"])
ARMOUR["shield"] = {"hand_l": layer_grid([
    ".oooooooo.",
    "oMMMMMMmmo",
    "oMDDDDDDmo",
    "oMDMMMmDmo",
    "oMDMMmmDmo",
    "oMDMmmmDdo",
    ".oMDDDDdo.",
    "..oMmmdo..",
    "...oddo...",
    "....oo....",
], -5, -4)}

# Leg armour: rows for the trouser part (index from the top, of `rows`)
# and the boot.
LEG_LOOKS = {
    "legs_plate": {"leg": lambda i, n: "oDDo" if i == n // 2 else ("oMmo" if i < n // 2 else "omdo")},
    "legs_chain": {"leg": lambda i, n: "oMmo" if i % 2 == 0 else "omdo"},
    "legs_leather": {"leg": lambda i, n: "oNNo" if i == n - 1 else "olso"},
    "legs_heart": {"leg": lambda i, n: "o5to"[0:0] + ("o44o" if i == n // 2 else ("o12o" if i < n // 2 else "o23o"))},
}
BOOT_LOOKS = {
    "boots_plate": {"boot": ["oDDDo", "oMMmo", "oMmdo", "ooooo"]},
    "boots_leather": {"boot": ["olllo", "oNNNo", "oNNno", "ooooo"]},
    "boots_heart": {"boot": ["o444o", "o112o", "o123o", "ooooo"]},
}


# --------------------------------------------------------------- layers
def fit_build(pixels, build):
    """A torso piece drawn for the average build made to fit a slighter or
    broader one, by taking out or doubling one whole column each side
    (x 18 and x 25), so nothing is resampled."""
    if build == 1:
        return pixels
    out = {}
    for (x, y), c in pixels.items():
        if build == 0:
            if x in (18, 25):
                continue
            out[(x + 1 if x < 18 else (x - 1 if x > 25 else x), y)] = c
        else:
            if x <= 18:
                out[(x - 1, y)] = c
                if x == 18:
                    out[(18, y)] = c
            elif x >= 25:
                out[(x + 1, y)] = c
                if x == 25:
                    out[(25, y)] = c
            else:
                out[(x, y)] = c
    return out


LAYER_LEGEND = dict(ACCENT)
LAYER_LEGEND.update(GREY)

# --------------------------------------------------------------- views
# Every look and piece is drawn for the front; its back and profile come
# from rules by what it is, worked on whole pixels.
SKULL_CELLS = {(HEAD_X + col, HEAD_Y + row): ch for row, line in enumerate(SKULL) for col, ch in enumerate(line) if ch != "."}
SKULL_TOP = HEAD_Y
# Head looks that are part of the face: gone from behind, and turned to
# the face side in profile (except what stands out past the head).
FACE_LOOKS = ("eyes", "mark", "beard", "acc", "race_")


def _fill_holes(pixels):
    """Closes a piece's openings (a helmet's or hood's face) with its own
    middle tone: any empty pixel inside it, row by row and column by column."""
    if not pixels:
        return pixels
    out = dict(pixels)
    fill = GREY["m"]
    xs = [x for x, _y in pixels]
    ys = [y for _x, y in pixels]
    for y in range(min(ys), max(ys) + 1):
        row = sorted(x for (x, yy) in pixels if yy == y)
        if len(row) < 2:
            continue
        for x in range(row[0], row[-1] + 1):
            if (x, y) in out:
                continue
            column = [yy for (xx, yy) in pixels if xx == x]
            if column and min(column) < y < max(column):
                out[(x, y)] = fill
    return out


def _hair_from_behind(pixels, half=None):
    """Hair seen from behind: the back of the skull covered down to as long
    as it hangs at the sides (or over the crown, for short hair), shaded
    from the light crown to the dark nape with a few strands, outlined on
    the skull's own outline. `half` "back" covers only the back of the
    head (for the profile)."""
    sides = [y for (x, y) in pixels if (x <= HEAD_X + 2 or x >= HEAD_X + 13) and SKULL_TOP <= y <= SKULL_TOP + 12]
    bottom = max(sides) if sides else SKULL_TOP + 5
    bottom = max(bottom, SKULL_TOP + 5)
    out = dict(pixels)
    for (x, y), ch in SKULL_CELLS.items():
        if y > bottom or (x, y) in out:
            continue
        if half == "back" and x > HEAD_X + 7:
            continue
        if ch == "o":
            out[(x, y)] = GREY["o"]
        elif y <= SKULL_TOP + 2:
            out[(x, y)] = GREY["M"]
        elif y >= bottom - 1:
            out[(x, y)] = GREY["d"]
        else:
            out[(x, y)] = GREY["d"] if (x * 3 + y) % 7 == 0 else GREY["m"]
    # A hairline: the last row darker where it meets the neck.
    for (x, y), ch in SKULL_CELLS.items():
        if y == bottom and ch != "o" and (half != "back" or x <= HEAD_X + 7):
            out[(x, y)] = GREY["x"]
    return out


def view_head(name, pixels, view):
    """A head look or piece from behind or in profile (box pixels)."""
    if view == "front":
        return pixels
    face = name.startswith(FACE_LOOKS)
    if view == "fq":
        # The face turned a pixel toward the near side; the rest stays.
        if face or name == "eyes":
            return {(fq_shift(x), y): c for (x, y), c in pixels.items() if x >= HEAD_X + 3}
        return pixels
    if view == "bq":
        pixels = view_head(name, pixels, "back")
        if name.startswith("hair"):
            # A sliver of the near cheek and ear shows past the hair.
            return {(x, y): c for (x, y), c in pixels.items() if not (x >= HEAD_X + 13 and SKULL_TOP + 5 <= y <= SKULL_TOP + 9 and c != GREY["o"])}
        return pixels
    if view == "back":
        if name.startswith("hair"):
            return _hair_from_behind(pixels)
        if name.startswith(("helmet", "hood")):
            return _fill_holes(pixels)
        if name.startswith(("eyes", "mark", "beard")):
            return {}
        if face:
            # Only what stands out past the head shows from behind.
            return {p: c for p, c in pixels.items() if p not in SKULL_CELLS or p[1] <= SKULL_TOP + 3}
        return pixels
    # In profile.
    if name.startswith("hair"):
        shifted = {(x - 1, y): c for (x, y), c in pixels.items() if x >= HEAD_X + 2}
        return _hair_from_behind(shifted, "back")
    if name == "eyes":
        return {(x + EYE_SIDE_SHIFT, y): c for (x, y), c in pixels.items() if x >= HEAD_X + 8}
    if name.startswith("ears"):
        # One ear, on the side of the head, its tip toward the back.
        return {(x + 6, y): c for (x, y), c in pixels.items() if x <= HEAD_X + 2}
    if face:
        return {(x + EYE_SIDE_SHIFT, y): c for (x, y), c in pixels.items() if x >= HEAD_X + 3}
    return pixels


def view_torso(name, pixels, view, build, behind):
    """A torso look or piece from behind or in profile."""
    if view == "side":
        return side_columns(pixels, build)
    if view in ("back", "bq") and behind and name.startswith(("cape", "cape_")):
        # A cape seen from behind covers the back, edge to edge.
        out = dict(pixels)
        rows = {}
        for (x, y) in pixels:
            rows.setdefault(y, []).append(x)
        for y, xs in rows.items():
            for x in range(min(xs), max(xs) + 1):
                if (x, y) not in out:
                    out[(x, y)] = GREY["m"] if (x + y) % 5 else GREY["d"]
        return out
    return pixels


def layer_frame(spec, frame, height, build):
    """One frame of a worn layer, on exactly the pixels its body part has
    in the same frame of the body sheet."""
    where = place(frame, height, build)
    bx, by = where["body"]
    hx, hy = where["head"]
    view = frame.get("view", "front")
    name = spec.get("name", "")
    layers = []
    trail = frame.get("trail", 0)
    if "sleeve" in spec and view != "side":
        # Armour on the arms too, on exactly the pixels the arms have in
        # this frame, so a chest piece is worn, not a vest over a shirt.
        for side in ("l", "r"):
            pose, ox, oy, _hand = where["arms"][side]
            arm = grid(ARMS[pose][0], ox, oy, {c: c for c in "oTtuSs"})
            sleeve = {}
            for (x, y), ch in arm.items():
                tone = OUTLINE if ch == "o" else spec["sleeve"].get(ch)
                if spec.get("mail") and ch in "Tt" and (x + y) % 2:
                    tone = spec["sleeve"]["t"]
                if tone:
                    sleeve[(x, y)] = tone
            layers.append(sleeve)
    if "torso" in spec:
        pixels = fit_build(spec["torso"], build) if spec.get("fit") else spec["torso"]
        pixels = view_torso(name, pixels, view, build, spec.get("behind", False))
        if trail and name.startswith("cape"):
            pixels = _trailed(pixels, trail, 34)
        layers.append({(x + bx, y + by): c for (x, y), c in pixels.items()})
    if "head" in spec:
        pixels = view_head(name, spec["head"], view)
        if trail and name.startswith("hair"):
            pixels = _trailed(pixels, trail, 25)
        layers.append({(x + hx, y + hy): c for (x, y), c in pixels.items()})
    if "hand_l" in spec:
        hand = where["arms"]["l"][3]
        ax, ay = int(hand[0]), int(hand[1])
        layers.append({(x + ax, y + ay): c for (x, y), c in spec["hand_l"].items()})
    if ("trouser" in spec or "boot" in spec) and frame["legs"] is None:
        rows = max(HEIGHT_ROWS[height] - frame["crouch"], 1)
        parts = ("trouser",) if "trouser" in spec else ("boot",)
        for side in ("l", "r"):
            lift, dx = frame["leg_" + side]
            pixels = leg(side, rows, lift, dx, trouser=spec.get("trouser"), boot=spec.get("boot"), parts=parts, view=view)
            layers.append({p: LAYER_LEGEND[ch] for p, ch in pixels.items()})
    elif ("trouser" in spec or "boot" in spec) and frame["legs"] == "ride":
        layers.append(_ride_armour(spec, where["body"], build))
    if spec.get("look") or spec.get("armour"):
        layers = look_outline(layers)
    img = to_image(layers, {})
    if spec.get("armour") and view == "front":
        _contact_shadow(img, layers, frame, height, build)
    return turned(img, frame)


def _contact_shadow(img, layers, frame, height, build):
    """Worn, not pasted on: under each lower edge of a piece the body it
    rests on is shaded a pixel deep, as the piece would shade it."""
    body = set()
    for layer in body_pixels(frame, height, build):
        body.update(layer)
    worn = set()
    for layer in layers:
        worn.update(layer)
    for (x, y) in worn:
        below = (x, y + 1)
        if below not in worn and below in body:
            fx, fy = x + OX, y + 1 + OY
            if 0 <= fx < FRAME and 0 <= fy < FRAME:
                img.putpixel((fx, fy), (0, 0, 0, 72))


# A look's outline in the game: grey art round grey art takes this grey,
# which the layer shader turns into the chosen colour's darkest tone
# (PlayerAnimator.LAYER_SHADER); lines inside it take the dark grey.
LOOK_LINE = "363b40"
GREY_TONES = {GREY[k] for k in "MmdDx"}


def _darker(hex6, by):
    """A darker tone of a colour, but never so dark it reads as black."""
    rgb = [int(hex6[i:i + 2], 16) for i in (0, 2, 4)]
    lum = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]
    if lum * by < 30 and lum > 0:
        by = min(1.0, 30 / lum) * 0.97
    return "".join("%02x" % int(c * by) for c in rgb)


def look_outline(layers):
    """Every outline pixel of a look in a darker tone of what it edges,
    never black: grey (tinted) art gets LOOK_LINE, coloured art its own
    colour darkened. Lines with art on all four sides are softer."""
    flat = {}
    for layer in layers:
        flat.update(layer)
    out = {}
    for (x, y), colour in flat.items():
        if colour != OUTLINE:
            out[(x, y)] = colour
            continue
        votes = {}
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                near = flat.get((x + dx, y + dy))
                if (dx or dy) and near is not None and near != OUTLINE:
                    votes[near] = votes.get(near, 0) + (1 if dx and dy else 2)
        inner = all((x + dx, y + dy) in flat for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        grey = sum(n for c, n in votes.items() if c in GREY_TONES)
        if not votes or grey * 2 >= sum(votes.values()):
            out[(x, y)] = GREY["D"] if inner else LOOK_LINE
        else:
            own = max((c for c in votes if c not in GREY_TONES), key=lambda c: votes[c])
            out[(x, y)] = _darker(own, 0.72 if inner else 0.5)
    return [out]


def _trailed(pixels, trail, below):
    """The part of a layer below row `below` swung `trail` pixels to the
    side, more toward its lowest edge, so a hem or long hair streams."""
    if not pixels:
        return pixels
    bottom = max(y for _x, y in pixels)
    if bottom <= below:
        return pixels
    out = {}
    for (x, y), c in pixels.items():
        if y > below:
            shift = int(round(trail * (y - below) / (bottom - below)))
            out[(x + shift, y)] = c
        else:
            out[(x, y)] = c
    # Rows that moved keep no gaps against the still part above.
    return out


def weapon_frame(parts, frame, height, build):
    return turned(weapon_image(parts, frame, height, build), frame)


def save(img, *path):
    full = os.path.join(ROOT, "sprites", *path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    img.save(full)


AVERAGE_HEIGHT, AVERAGE_BUILD = 2, 1


def write_body():
    for height in range(len(HEIGHT_ROWS)):
        for build in range(len(TORSOS)):
            img = sheet(lambda frame: body_frame(frame, height, build))
            save(img, "people", "body_h%d_b%d.png" % (height, build))
            if (height, build) == (AVERAGE_HEIGHT, AVERAGE_BUILD):
                save(img, "player_sheet.png")
    write_race_bodies()


def write_race_bodies():
    """Each race's own body (people/<race>_h<h>_b<b>.png), for every height
    and build its designs can be born with; humans wear body_h<h>_b<b>."""
    pairs = RACES.pools(os.path.join(ROOT, "..", "scripts", "player", "appearance.gd"))
    for race, combos in pairs.items():
        if race == "human":
            continue
        for height, build in combos:
            save(sheet(lambda frame: body_frame(frame, height, build, race)), "people", "%s_h%d_b%d.png" % (race, height, build))


# Chest armour's sleeves, by the arm's letters (sleeve light and dark,
# cuff, hand light and dark): plate with gauntlets, mail with leather
# gloves, the heartsworn plate in its own red and gold.
_PLATE_SLEEVE = {"T": GREY["M"], "t": GREY["m"], "u": GREY["D"], "S": GREY["m"], "s": GREY["d"]}
SLEEVES = {
    "chest": (_PLATE_SLEEVE, False), "chest_plate_1": (_PLATE_SLEEVE, False),
    "chest_plate_2": (_PLATE_SLEEVE, False), "chest_plate_3": (_PLATE_SLEEVE, False),
    "chest_chain": ({"T": GREY["m"], "t": GREY["d"], "u": "553824", "S": "7a5438", "s": "553824"}, True),
    "chest_heart": ({"T": "d06a78", "t": "963848", "u": "f0c878", "S": "963848", "s": "5a1c2c"}, False),
}


def write_armour():
    """Worn armour: coloured outlines, a contact shadow under each piece,
    sleeves on the arms, and helmets refitted to every race whose head is
    not a human's."""
    for name, spec in ARMOUR.items():
        if name in SLEEVES:
            spec = dict(spec, sleeve=SLEEVES[name][0], mail=SLEEVES[name][1])
        write_layer(dict(spec, armour=True), "layers", name)
        if "head" in spec:
            for race in RACES.SKULLS:
                if race != "human" and _spans_of(race) != _spans_of("human"):
                    write_layer(dict(spec, armour=True, head=fit_to_skull(spec["head"], race)), "layers", "%s_%s" % (name, race))
    for name, look in LEG_LOOKS.items():
        write_layer({"trouser": look["leg"], "armour": True}, "layers", name)
    for name, look in BOOT_LOOKS.items():
        write_layer({"boot": look["boot"], "armour": True}, "layers", name)


def _spans_of(race):
    """Each skull row's leftmost and rightmost pixel, by box row."""
    out = {}
    for r, row in enumerate(RACES.SKULLS[race]):
        cols = [c for c, ch in enumerate(row) if ch != "."]
        if cols:
            out[RACES.SKULL_Y + r] = (RACES.SKULL_X + min(cols), RACES.SKULL_X + max(cols))
    return out


def fit_to_skull(pixels, race):
    """A head piece drawn for the human skull, refitted to another race's:
    each row stretched or narrowed by how much wider or narrower that
    race's head is there; above the skull it only moves to its middle."""
    human, own = _spans_of("human"), _spans_of(race)
    top, last_h, last_r = min(human), max(human), max(own)
    out = {}
    for y in sorted({y for _x, y in pixels}):
        row = {x: c for (x, yy), c in pixels.items() if yy == y}
        al, ar = min(row), max(row)
        if y < top:
            hl, hr = human[top]
            rl, rr = own.get(top, (hl, hr))
            shift = ((rl + rr) - (hl + hr)) // 2
            for x, c in row.items():
                out[(x + shift, y)] = c
            continue
        hl, hr = human.get(y, human[last_h])
        rl, rr = own.get(y, own[min(y, last_r)] if y <= last_r else own[last_r])
        tl, tr = al + (rl - hl), ar + (rr - hr)
        for x in range(tl, tr + 1):
            src = al + round((x - tl) * (ar - al) / max(tr - tl, 1))
            if src in row:
                out[(x, y)] = row[src]
        # The row's own ends (its outline) stay its ends.
        out[(tl, y)], out[(tr, y)] = row[al], row[ar]
    # A row widened past the one above is left open on top: close it.
    for (x, y), c in list(out.items()):
        if c != OUTLINE and any((x + dx, y + dy) not in out for dx, dy in ((0, -1), (-1, 0), (1, 0))):
            out[(x, y)] = OUTLINE
    return out


def write_looks():
    for name, spec in LOOK.items():
        write_layer(dict(spec, look=True), "looks", name)


def write_layer(spec, folder, name):
    """A layer at the average height and build, plus build variants for
    pieces fitted to the torso and height variants for leg armour."""
    spec = dict(spec, name=name)
    save(sheet(lambda frame: layer_frame(spec, frame, AVERAGE_HEIGHT, AVERAGE_BUILD)), folder, name + ".png")
    if spec.get("fit"):
        for build in (0, 2):
            save(sheet(lambda frame: layer_frame(spec, frame, AVERAGE_HEIGHT, build)), folder, "%s_b%d.png" % (name, build))
    if "trouser" in spec or "boot" in spec:
        # Leg armour, and boots for the seated leg (it hangs from the torso,
        # which sits higher on taller legs).
        for height in range(len(HEIGHT_ROWS)):
            if height != AVERAGE_HEIGHT:
                save(sheet(lambda frame: layer_frame(spec, frame, height, AVERAGE_BUILD)), folder, "%s_h%d.png" % (name, height))


def write_frames_table():
    """scripts/player/body_frames.gd: which frames are turned, and how many
    pixels each height and build moves the layers, for the game to line
    every layer up with the body it is worn on."""
    turns = {name: [frame["turn"] % 4 for frame in frames] for name, frames in ANIMATIONS}
    lines = [
        "class_name BodyFrames",
        "extends RefCounted",
        "## Written by tools/generate_people.py: do not edit by hand.",
        "##",
        "## The body has a sheet per height and build (people/body_h<h>_b<b>.png);",
        "## layers are drawn for the average one. A layer worn on the head or",
        "## body moves up by `lift(height)` pixels; one held in a hand also moves",
        "## out by `arm_out(build)`. Frames turned for rolls and falls turn that",
        "## shift with them (`turns`: quarter turns clockwise per frame).",
        "",
        "const AVERAGE_HEIGHT := %d" % AVERAGE_HEIGHT,
        "const AVERAGE_BUILD := %d" % AVERAGE_BUILD,
        "const HEIGHT_ROWS: Array[int] = %s" % json.dumps(HEIGHT_ROWS),
        "const ARM_OUT: Array[int] = %s" % json.dumps(ARM_OUT),
        "const TURNS := %s" % json.dumps(turns),
        "",
        "",
        "## Pixels a layer moves up for a height (taller legs lift everything).",
        "static func lift(height: int) -> int:",
        "\treturn HEIGHT_ROWS[clampi(height, 0, HEIGHT_ROWS.size() - 1)] - HEIGHT_ROWS[AVERAGE_HEIGHT]",
        "",
        "",
        "## Pixels a held thing moves outward for a build.",
        "static func arm_out(build: int) -> int:",
        "\treturn ARM_OUT[clampi(build, 0, ARM_OUT.size() - 1)]",
        "",
        "",
        "## A shift in the frame's own turn: (x, y) turned `turns` quarters clockwise.",
        "static func turned(shift: Vector2i, turns: int) -> Vector2i:",
        "\tvar out := shift",
        "\tfor i in posmod(turns, 4):",
        "\t\tout = Vector2i(-out.y, out.x)",
        "\treturn out",
        "",
    ]
    path = os.path.join(ROOT, "..", "scripts", "player", "body_frames.gd")
    with open(path, "w") as handle:
        handle.write("\n".join(lines))


def _tint_hex(colour, tint):
    r, g, b = (int(colour[i:i + 2], 16) for i in (0, 2, 4))
    return "%02x%02x%02x" % (r * tint[0] // 255, g * tint[1] // 255, b * tint[2] // 255)


def _tinted(pixels, tint):
    return {p: (c if c == OUTLINE else _tint_hex(c, tint)) for p, c in pixels.items()}


# Villagers with a sheet of their own: body colours swapped, hair and a hat
# or helm worn, one idle row.
# The two stock figures (scripts/world/npc.gd) built the way the game
# builds a person: the body sheet in their own colours (Appearance.SOURCE
# swapped, outlines a dark tone of each colour), then their looks in a
# colour's three tones (the layer shader's ramp) and gear multiplied by
# its tint. So they wear the same coloured outlines as everyone else.
# "body": skin, clothes and trousers as Appearance's [light, mid, dark,
# shade] lists; "layers": (sheet, tones or a tint, behind the body?).
NPCS = {
    "merchant": {"skin": ["d0a078", "a87a56", "7a5236", "9a6a48"], "clothes": ["4e8a4a", "386a36", "264a24", "2e5a2c"],
                 "trousers": ["6a5040", "4e3a2e", "34261e"],
                 "layers": [("looks/outfit_3", ["4e8a4a", "386a36", "264a24"], False),
                            ("looks/hair_20", ["c8b8a8", "9c8c7c", "706252"], False),
                            ("looks/beard_1", ["c8b8a8", "9c8c7c", "706252"], False),
                            ("looks/hat_9", ["d0a030", "a87c20", "785814"], False),
                            ("looks/neck_5", None, False)]},
    "warden": {"skin": ["e8c4a0", "c99c7c", "9c7460", "b98a6c"], "clothes": ["5a8ac8", "4068a0", "2c4874", "345484"],
               "trousers": ["2a2a30", "1c1c22", "121216"],
               "layers": [("looks/cape_2", ["d45a56", "b04442", "8e3634"], True),
                          ("layers/chest_chain", "aab2bc", False),
                          ("layers/legs_chain", "aab2bc", False),
                          ("layers/boots_plate", "aab2bc", False),
                          ("layers/helmet", "c4ccd8", False)]},
}


def _sheet_cell(path, row, col):
    img = Image.open(os.path.join(ROOT, "sprites", path + ".png")).convert("RGBA")
    return np.array(img.crop((col * FRAME, row * FRAME, (col + 1) * FRAME, (row + 1) * FRAME))).astype(np.float32)


def _hex(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def _swap_body(a, spec):
    """Appearance.make_material: each SOURCE colour to the wearer's, the
    outlines a dark tone of the colour they edge."""
    source = ["e8c4a0", "c99c7c", "9c7460", "b98a6c", "6e4a33", "523625", "38241a",
              "b9ad92", "968a72", "6e6454", "7d7260", "4c4a5e", "383648", "272633", "553f34", "3c372e", "1f1e29"]
    skin, clothes, trousers = spec["skin"], spec["clothes"], spec["trousers"]
    targets = [_hex(c) for c in skin] + [_hex(c) for c in ("6e4a33", "523625", "38241a")] + [_hex(c) for c in clothes]
    targets += [_hex(c) for c in trousers]
    targets += [_hex(skin[2]) * 0.55, _hex(clothes[2]) * 0.55, _hex(trousers[2]) * 0.8]
    out = a.copy()
    for s_, t in zip(source, targets):
        m = (np.abs(a[..., :3] - _hex(s_)).sum(-1) < 1) & (a[..., 3] > 0)
        out[m, :3] = t
    return out


def _ramped(a, tones):
    """The layer shader's ramp: grey art takes a colour's three tones."""
    out = a.copy()
    rgb = a[..., :3] / 255.0
    spread = rgb.max(-1) - rgb.min(-1)
    grey = (a[..., 3] > 0) & (spread < 0.08) & (rgb.sum(-1) >= 0.125 * 3)
    g = rgb[..., 1]
    light, mid, dark = (_hex(c) for c in tones)
    for m, t in ((g > 0.88, light), ((g <= 0.88) & (g > 0.68), mid), ((g <= 0.68) & (g > 0.5), dark),
                 ((g <= 0.5) & (g > 0.3), dark * 0.78), (g <= 0.3, dark * 0.5)):
        out[grey & m, :3] = t
    return out


def _over(base, top):
    a = top[..., 3:4] / 255.0
    out = base.copy()
    out[..., :3] = top[..., :3] * a + base[..., :3] * (1 - a)
    out[..., 3:4] = np.maximum(base[..., 3:4], top[..., 3:4])
    return out


def write_npcs():
    """Run after the body, looks and armour are written: built from them."""
    for name, spec in NPCS.items():
        # Villagers' sheets keep four idle frames (every other breath).
        cols = list(range(0, len(dict(ANIMATIONS)["idle"]), 2))
        out = Image.new("RGBA", (len(cols) * FRAME, FRAME), (0, 0, 0, 0))
        frames = []
        for col in cols:
            img = np.zeros((FRAME, FRAME, 4), np.float32)
            body = _swap_body(_sheet_cell("player_sheet", 0, col), spec)
            behind = [(p, t) for p, t, b in spec["layers"] if b]
            front = [(p, t) for p, t, b in spec["layers"] if not b]
            for group in (behind, None, front):
                if group is None:
                    img = _over(img, body)
                    continue
                for path, tone in group:
                    layer = _sheet_cell(path, 0, col)
                    if isinstance(tone, list):
                        layer = _ramped(layer, tone)
                    elif isinstance(tone, str):
                        layer[..., :3] *= _hex(tone) / 255.0
                    img = _over(img, layer)
            frames.append(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGBA"))
        # Gear over clothes can run past the colour budget: the rarest
        # colours fold into their nearest, the same in every frame.
        import animals_own
        for i, img in enumerate(animals_own.reduce_sheet(frames, limit=23)):
            out.paste(img, (i * FRAME, 0))
        save(out, "npc_%s.png" % name)


def main():
    write_body()
    write_looks()
    write_armour()
    write_weapons()
    write_npcs()
    write_frames_table()
    write_eat_hands()


# Where the eaten food sits against the hand that holds it: up and toward
# the mouth, so its near edge is at the lips and the bites show.
EAT_FOOD_SHIFT = (-2, -2)
# The frames of "eat" where a bite is taken (the head dips into the food).
EAT_BITES = [2, 4]


def write_eat_hands():
    """scripts/effects/eat_hands.gd: where the food is held in each frame of
    "eat", in pixels of the 96 x 96 frame at average height and build, and
    which frames take a bite, for the game to draw the meal in the hand."""
    rows = []
    for frame in dict(ANIMATIONS)["eat"]:
        hx, hy = place(frame, AVERAGE_HEIGHT, AVERAGE_BUILD)["arms"]["r"][3]
        rows.append((int(hx + OX) + EAT_FOOD_SHIFT[0], int(hy + OY) + EAT_FOOD_SHIFT[1]))
    lines = ["extends RefCounted",
             "## Where the food is held in each frame of the \"eat\" animation, in pixels",
             "## of the 96 x 96 frame at average height and build (the middle of the",
             "## 16 x 16 food), and the frames where a bite is taken. Written by",
             "## tools/generate_people.py with the body's sheets; do not edit by hand.",
             "## Loaded by EatingFx.", "",
             "const FOOD: Array[Vector2i] = [%s]" % ", ".join("Vector2i(%d, %d)" % at for at in rows),
             "const BITES: Array[int] = %s" % json.dumps(EAT_BITES)]
    path = os.path.join(ROOT, "..", "scripts", "effects", "eat_hands.gd")
    with open(path, "w") as out:
        out.write("\n".join(lines) + "\n")


# --------------------------------------------------------------- weapon grades
# A weapon looks better as it grows: each grade is drawn from its own art,
# shape by shape (no recolouring in the game):
#   1 honed   a bright edge down the blade or shaft, bindings on the grip
#   2 gilded  the guard in gold and wider, a gem set at its heart
#   3 runed   runes glowing down the weapon, its tip catching the light
TOOLS = ("pickaxe", "hatchet", "rod")
GRADES = 3


def _bounds(polygon):
    xs = [p[0] for p in polygon]
    ys = [p[1] for p in polygon]
    return min(xs), min(ys), max(xs), max(ys)


def graded(parts, grade):
    """A weapon's art at a grade (see GRADES)."""
    out = list(parts)
    if grade <= 0:
        return out
    blades = [poly for m, poly in parts if m in ("blade", "edge", "dark_edge", "obsidian", "crystal", "bone")]
    shafts = [poly for m, poly in parts if m in ("wood", "bark", "belt", "wrap")]
    longest = max(blades or shafts or [poly for _m, poly in parts], key=lambda poly: (_bounds(poly)[3] - _bounds(poly)[1]) + (_bounds(poly)[2] - _bounds(poly)[0]))
    x0, y0, x1, y1 = _bounds(longest)
    tall = (y1 - y0) >= (x1 - x0)
    # 1: a bright edge along the long side of the blade or shaft, and
    # bindings round the grip.
    if tall:
        out.append(("holy" if grade >= 3 else "edge", [(x0, y0 + 1), (x0 + 0.6, y0 + 1), (x0 + 0.6, y1 - 0.5), (x0, y1 - 0.5)]))
    else:
        out.append(("holy" if grade >= 3 else "edge", [(x0 + 1, y0), (x1 - 0.5, y0), (x1 - 0.5, y0 + 0.6), (x0 + 1, y0 + 0.6)]))
    for k in range(2):
        out.append(("gold_m" if grade >= 2 else "wrap", [(34.6, 32.4 + k * 1.2), (36.4, 32.4 + k * 1.2), (36.4, 33.0 + k * 1.2), (34.6, 33.0 + k * 1.2)]))
    if grade >= 2:
        # The guard in gold, a third wider, with a gem at its heart.
        guards = [poly for m, poly in parts if m == "guard"]
        out = [(("gold_m" if m == "guard" else m), poly) for m, poly in out]
        for poly in guards:
            gx0, gy0, gx1, gy1 = _bounds(poly)
            cx, cy = (gx0 + gx1) / 2, (gy0 + gy1) / 2
            out.append(("gold_m", [(cx + (x - cx) * 1.3, cy + (y - cy) * 1.1) for x, y in poly]))
            out.append(("sapphire", [(cx - 0.7, cy - 0.7), (cx + 0.7, cy - 0.7), (cx + 0.7, cy + 0.7), (cx - 0.7, cy + 0.7)]))
        if not guards:
            out.append(("sapphire", [(34.8, 30.4), (36.2, 30.4), (36.2, 31.6), (34.8, 31.6)]))
    if grade >= 3:
        # Runes glowing down the length, and a bright tip.
        steps = 4
        for k in range(steps):
            t = (k + 1) / (steps + 1)
            if tall:
                rx, ry = (x0 + x1) / 2, y0 + (y1 - y0) * t
            else:
                rx, ry = x0 + (x1 - x0) * t, (y0 + y1) / 2
            out.append(("glow_cyan", [(rx - 0.5, ry - 0.5), (rx + 0.5, ry - 0.5), (rx + 0.5, ry + 0.5), (rx - 0.5, ry + 0.5)]))
        tip = (x0 + x1) / 2 if tall else x1
        tip_y = y0 if tall else (y0 + y1) / 2
        out.append(("holy", [(tip - 0.6, tip_y), (tip + 0.6, tip_y), (tip, tip_y + 1.5)]))
    return out


# How far a weapon may reach past the hand (its art above GRIP) and still
# stay inside the frame at full stretch. Longer ones are held further up:
# poles slide through the hand (more shaft behind it), blades are shortened.
REACH = 29.0


def fit_reach(name, parts):
    pts = [p for _, poly in parts for p in poly]
    over = GRIP[1] - min(p[1] for p in pts) - REACH
    if over <= 0:
        return parts
    if name in GRIPS["upright"][1]:
        return [(m, [(x, y + over) for x, y in poly]) for m, poly in parts]
    scale = REACH / (REACH + over)
    return [(m, [(x, y if y >= GRIP[1] else GRIP[1] - (GRIP[1] - y) * scale) for x, y in poly]) for m, poly in parts]


def write_weapons(only=None):
    row_of = {id(frame): row for row, frames in ANIMATIONS for frame in frames}
    for name, parts in GA.WEAPONS.items():
        if only and name not in only:
            continue
        angle = grip_angle(name)

        def carried(frame, angle=angle):
            # Out of the attack rows, the weapon sits in its family's grip.
            if angle is not None and row_of.get(id(frame)) in GRIP_ROWS:
                return dict(frame, weapon=angle)
            return frame
        for grade in range(0 if name in TOOLS else 0, 1 if name in TOOLS else GRADES + 1):
            art = fit_reach(name, graded(parts, grade))
            suffix = "" if grade == 0 else "_g%d" % grade
            save(sheet(lambda frame, art=art, carried=carried: weapon_frame(art, carried(frame), AVERAGE_HEIGHT, AVERAGE_BUILD)), "weapons", name + suffix + ".png")
        if name == "rod":
            write_rod_tips(fit_reach(name, parts), carried)


def write_rod_tips(art, carried):
    """Where the rod's tip-top (GA.ROD_TIP) is in every frame of every
    animation, so the game ties the fishing line to the pixel the rod ends
    on, whatever the pose (scripts/effects/rod_tips.gd)."""
    gx, gy = GRIP
    tips = {}
    for name, frames in ANIMATIONS:
        row = []
        for frame in frames:
            held = carried(frame)
            where = place(held, AVERAGE_HEIGHT, AVERAGE_BUILD)
            hand = where["arms"]["r"][3]
            a = math.radians(held["weapon"])
            x, y = GA.ROD_TIP[0] - gx, GA.ROD_TIP[1] - gy
            # The same turn about the grip as weapons_own.draw_weapon.
            px = gx + x * math.cos(a) - y * math.sin(a) + hand[0] - gx + OX
            py = gy + x * math.sin(a) + y * math.cos(a) + hand[1] - gy + OY
            # Then the frame's own quarter turns, through the very same
            # function the art goes through.
            mark = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
            mark.putpixel((min(max(int(px), 0), FRAME - 1), min(max(int(py), 0), FRAME - 1)), (255, 255, 255, 255))
            box = turned(mark, held).getbbox()
            want = (box[0], box[1]) if box else (int(px), int(py))
            # Snapped to the nearest solid pixel the rod is drawn with.
            image = weapon_frame(art, held, AVERAGE_HEIGHT, AVERAGE_BUILD)
            alpha = image.getchannel("A")
            best, gap = want, 99
            for dy in range(-3, 4):
                for dx in range(-3, 4):
                    at = (want[0] + dx, want[1] + dy)
                    if 0 <= at[0] < FRAME and 0 <= at[1] < FRAME and alpha.getpixel(at) > 0 and dx * dx + dy * dy < gap:
                        best, gap = at, dx * dx + dy * dy
            row.append(best)
        tips[name] = row
    lines = ["extends RefCounted",
             "## Where a fishing rod's tip-top is in each frame of each animation, in",
             "## pixels of the 96 x 96 frame: the line is tied there. Written by",
             "## tools/generate_people.py (python3 tools/generate_people.py weapons rod)",
             "## with the rod's sheet; do not edit by hand. Loaded by PlayerAnimator.", "",
             "const TIPS := {"]
    for name, row in tips.items():
        lines.append('\t"%s": [%s],' % (name, ", ".join("Vector2i(%d, %d)" % at for at in row)))
    lines.append("}")
    path = os.path.join(ROOT, "..", "scripts", "effects", "rod_tips.gd")
    with open(path, "w") as out:
        out.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "weapons":
        write_weapons(sys.argv[2:] or None)
    else:
        main()
