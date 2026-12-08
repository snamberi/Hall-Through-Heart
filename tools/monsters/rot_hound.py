"""The rot hound: a dead hunting dog that did not stay dead. Its coat is
patchy and dull, torn away along the flank so the ribs show pale through
it, one ear ragged, its eyes a sick green glow and green slaver dripping
from its jaws; flies follow it. It crouches with its hackles up and
pounces; struck, it yelps; it dies collapsing, and stays down this time.
Painted like the approved wildlife (beast_body.py).
"""
import math

import monster_paint as P
from monsters import beast_body as BB

SIZE = 96
BONE = P.ramp("f0e6cc", "c8b894", "8a7a5c")
RAW = P.H("6a2a2a")
SLAVER = P.H("b8f040")
FLY = P.H("1e1a1a")

SPEC = BB.species(fur=("8a6e5a", "624a3c", "3a2a22"), belly="9a8470", length=30, height=11, legs=12, leg_w=3, feet="paw", neck=(3, 5),
                  head=(11, 8), snout=(8, 4), ears="pointy", tail="thin", marks=("scar", "patches"), eye="b8f040", seed=13)


def _over(pic, sh, p):
    w = sh["x1"] - sh["x0"]
    # The torn flank: a raw patch with three ribs curving down across it.
    cx = sh["x0"] + w * 0.44
    y0 = sh["top"].get(int(cx))
    if y0 is not None and not p.get("lying"):
        cy = y0 + 5.5
        if BB.on_body(sh, cx, cy + 2):
            pic.blob(cx, cy, 3.0, 2.0, P.mono("6a2a2a"), sep=False, lo=1, hi=2)
            for k in range(3):
                x = cx - 2 + k * 2
                for j in range(3):
                    pic.px(x - abs(j - 1) * 0.6, cy - 1 + j, BONE.r[3] if j < 2 else BONE.r[2], False)
    # Green slaver from the jaws.
    hx, hy = sh["head"]
    if not p.get("lying"):
        for k in range(1 + (1 if p.get("mouth") else 0)):
            pic.glow(sh["x1"] - 3, hy + 6 + k, SLAVER)
    # Flies.
    for k in range(3):
        a = k * 2.1 + p.get("by", 0) * 0.7 + p.get("bx", 0) * 0.3
        pic.glow(sh["x0"] + w * 0.5 + math.cos(a) * 9, (sh["top"].get(int(sh["x0"] + w * 0.5)) or 50) - 6 + math.sin(a) * 3, FLY)


ANIMS, draw = BB.make(SPEC, over=_over)
