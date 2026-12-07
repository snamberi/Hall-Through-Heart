"""The camp goblin: a small hunched green goblin in a leather jerkin and
loincloth, long ears swept back, carrying a crude spear with a flint head.
It draws the spear back and thrusts; struck, it reels; it falls on its
back. Seen as the world is (biped.py, goblin_body.py).
"""
import monster_paint as P
from monsters import biped as B
from monsters import goblin_body as GB

SIZE = 96
SKIN = P.ramp("a6cc62", "74a040", "4c702c")


def _spear(ctx):
    p = ctx["p"]
    a, b = GB.pole(ctx, ctx["J"]["hand_n"], p["swing"], 8, 15)
    # The flint head, bound on with cord.
    import math
    ang = math.radians(p["swing"]) - ctx["T"].angle
    ux, uy = math.cos(ang), math.sin(ang)
    tip = (b[0] + ux * 5, b[1] + uy * 5)
    side = (-uy * 2.0, ux * 2.0)
    ctx["pic"].poly([(b[0] + side[0], b[1] + side[1]), tip, (b[0] - side[0], b[1] - side[1]), (b[0] - ux * 1.5, b[1] - uy * 1.5)], GB.STONE)
    ctx["pic"].px(b[0] - ux * 1.0, b[1] - uy * 1.0, GB.ROPE.r[2])


SPEC = GB.spec(skin=SKIN, over_legs=_spear)


def _anims():
    a = B.standard_anims()
    sw = {"idle": [-82] * 4, "walk": [-62] * 8, "windup": [-60 + k * 11 for k in range(6)], "lunge": [-4, -2, 0, -10, -30, -60],
          "hurt": [-110, -100, -90], "death": [-115, -100, -60, -20, 30, 80, 92, 95], "rest": [-70] * 4,
          "scratch": [-80] * 4, "stretch": [-80, -95, -100, -82]}
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["swing"] = sw[row][k]
    # Holding the spear: the hand stays at the chest in idle and walk.
    for f in a["idle"]:
        f["hand"] = (3.5, 6.0)
    for f in a["walk"]:
        f["hand"] = (4.0, 5.0)
    a["windup"] = [dict(f, hand=(2 - k * 1.4, 4 - k * 0.3)) for k, f in enumerate(a["windup"])]
    a["scratch"] = [dict(f, hand=(3.5, 6.0), far_hand=(3.0, -8.0 + (k % 2))) for k, f in enumerate(a["scratch"])]
    a["stretch"] = [dict(f, hand=(3.5, 5.0)) for f in a["stretch"]]
    return a


ANIMS = _anims()


def draw(p):
    return B.draw(SPEC, p)
