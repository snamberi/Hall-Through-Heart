"""The bog lurker: a long, low swamp reptile, a wide flat head with eyes
set high on top, a back ridged with rough plates and fringed with trailing
weed, a heavy tail, short splayed legs. It sinks into the mud until only
its eyes and ridge show, then bursts out jaws first in a spray of mud;
struck, it thrashes; it dies on its side, sinking. Painted like the
approved wildlife (beast_body.py).
"""
import math

import numpy as np
from PIL import Image

import monster_paint as P
from monsters import beast_body as BB

SIZE = 96
G = P.GROUND
PLATE = P.ramp("8a9a5a", "56643a", "2e3820")
WEED = P.ramp("9ac060", "5e8a3a", "34542a")
MUD = P.ramp("8a7454", "5e4c36", "3a2e22")
SPRAY = P.H("7a6448")

SPEC = BB.species(fur=("6e7e46", "4c5a30", "2a3418"), belly="c0bc84", length=38, height=7, legs=4, leg_w=3, feet="claw", neck=(1, 1),
                  head=(14, 6), snout=(9, 4), ears=None, tail="long_thick", marks=("scales",), eye="e8d040", seed=16)


def _over(pic, sh, p):
    for k, (x, y) in enumerate(BB.along_back(sh, 0.12, 0.7, 2.8)):
        pic.blob(x, y + 0.5, 1.4, 1.2, PLATE, bias=0.3)
    # Weed trailing off its back.
    for f in (0.3, 0.5, 0.62):
        pts = BB.along_back(sh, f, f + 0.01, 1.0)
        if pts:
            x, y = pts[0]
            pic.tube([(x, y + 1), (x - 2, y + 3), (x - 3, y + 5)], 1.4, 0.8, WEED)


ANIMS, _draw = BB.make(SPEC, over=_over)


def draw(p):
    img = _draw(p)
    sink = p.get("sink", 0.0)
    spray = p.get("spray", 0.0)
    if not (sink or spray):
        return img
    a = np.array(img)
    if sink:
        # Under the mud: everything below the waterline is gone, only the
        # eyes and the ridge break the surface.
        line = int(round(G - 1 - sink * 6))
        a[line:, :, :] = 0
        img = Image.fromarray(a, "RGBA")
    pic = P.Pic()
    if sink:
        wl = (G - 1 - sink * 6) if sink else G
        pic.blob(46, wl + 0.5, 22, 1.8, MUD, bias=0.2)
        for k in range(4):
            pic.px(34 + k * 7, wl, MUD.r[3])
    if spray:
        for k in range(10):
            ang = math.radians(200 + k * 14)
            r = 4 + spray * 9 + (k % 3)
            pic.glow(62 + math.cos(ang) * r * 0.8, G - 4 + math.sin(ang) * r * 0.9, SPRAY if k % 2 else MUD.r[3])
    over = pic.finish()
    return Image.alpha_composite(img, over)


ANIMS["windup"] = [dict(f, sink=min(1.0, k / 4)) for k, f in enumerate(ANIMS["windup"])]
for i, f in enumerate(ANIMS["lunge"][:3]):
    f["spray"] = 0.3 + i * 0.35
