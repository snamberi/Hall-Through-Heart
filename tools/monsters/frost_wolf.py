"""The frost wolf: a big pale wolf of the snowfields, its coat white shading
to ice-blue, frost glittering in its fur, a ridge of ice crystals grown
along its spine, and eyes of cold blue light. Its breath smokes. It drops
low and snarls, breath steaming, then pounces; struck, it yelps; it dies
on its side as the crystals dim. Painted like the approved wildlife
(beast_body.py).
"""
import math

import monster_paint as P
from monsters import beast_body as BB

SIZE = 96
ICE = P.ramp("ffffff", "bfe8ff", "6aa8d8")
BREATH = P.H("e8f6ff")

SPEC = BB.species(fur=("f4f8fc", "c4d4e6", "7e94b4"), belly="ffffff", length=31, height=12, legs=12, leg_w=3, feet="paw", neck=(3, 6),
                  head=(11, 9), snout=(8, 4), ears="pointy", tail="bushy", marks=("frost",), glow="bff4ff", eye="6ae0ff", seed=12)


def _over(pic, sh, p):
    dead = p.get("lying") and p.get("eye") == "dead"
    for k, (x, y) in enumerate(BB.along_back(sh, 0.32, 0.66, 3.0)):
        h = 3.5 + (k % 2) * 1.8 + (1.0 if 1 <= k <= 3 else 0)
        BB.spike(pic, x, y + 1, h * (0.7 if dead else 1.0), ICE if not dead else P.far(ICE), lean=-0.6, w=1.3)
    # Breath smoking from its jaws.
    if p.get("mouth") or p.get("t_breath"):
        hx, hy = sh["head"]
        for k in range(4):
            x = sh["x1"] + 1 + k * 1.5
            if x < 93:
                pic.glow(x, hy + 5 - k * 1.2 + (k % 2), BREATH)


ANIMS, draw = BB.make(SPEC, over=_over)
