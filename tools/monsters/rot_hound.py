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
    lying = p.get("lying")
    # Knobs of the spine showing through the thin hide.
    for x, y in BB.along_back(sh, 0.2, 0.62, 3.0):
        pic.px(x, y + 1, BONE.r[2], False)
        pic.px(x, y, BONE.r[3], False)
    # The torn flank: a dark wound with pale ribs curving down across it.
    cx = sh["x0"] + w * 0.5
    y0 = sh["top"].get(int(cx))
    if y0 is not None and not lying:
        cy = y0 + 5.0
        if BB.on_body(sh, cx, cy + 2):
            pic.form([(cx - 4.5, cy - 1.5), (cx + 3.5, cy - 2.2), (cx + 4.5, cy + 1.0), (cx + 1.0, cy + 3.2), (cx - 4.0, cy + 2.2)],
                     P.ramp("6a2a2a", "3e1618", "200a0c"), lo=0, hi=1, sep=False)
            for k in range(3):
                x = cx - 3 + k * 2.6
                pic.tube([(x, cy - 1.8), (x + 0.8, cy + 0.2), (x + 0.4, cy + 2.4)], 1.2, 0.9, BONE, sep=False)
    # Green slaver from the jaws, longer when it snarls.
    hx, hy = sh["head"]
    if not lying:
        for k in range(2 + (2 if p.get("mouth") else 0)):
            pic.glow(sh["x1"] - 3 - (k % 2), hy + 6 + k, SLAVER)
    # Flies.
    for k in range(4):
        a = k * 1.7 + p.get("by", 0) * 0.7 + p.get("bx", 0) * 0.3
        pic.glow(sh["x0"] + w * 0.5 + math.cos(a) * 10, (sh["top"].get(int(sh["x0"] + w * 0.5)) or 50) - 6 + math.sin(a) * 3, FLY)


ANIMS, draw = BB.make(SPEC, over=_over)
