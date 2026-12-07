"""The goblin chief: bigger and fatter than the others, dark mossy skin
scarred across the cheek, a crown of bone spikes and a wolf-fur mantle over
the shoulders, a heavy club studded with iron spikes held in both hands.
It heaves the club over its head and slams it down; struck, it reels; it
topples onto its back. Seen as the world is (biped.py, goblin_body.py).
"""
import math

import monster_paint as P
from monsters import biped as B
from monsters import goblin_body as GB

SIZE = 96
SKIN = P.ramp("8aa65a", "5e7a3c", "3e5428")
FUR = P.ramp("a89470", "7a6848", "54462e")
BONE = P.ramp("fbf4e0", "dcd0b4", "a89c80")
CLUB = P.ramp("a07a4c", "765632", "4e3820")


def _hat(ctx):
    """A crown of bone spikes on a leather band."""
    pic, L, T, s = ctx["pic"], ctx["L"], ctx["T"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    pic.tube([T((h[0] - r * 0.9, h[1] - r * 0.45)), T((h[0] + r * 0.6, h[1] - r * 0.75))], 2.4, 2.2, GB.LEATHER)
    for k, (dx, ln) in enumerate(((-0.6, 2.6), (-0.05, 3.8), (0.5, 2.6))):
        base = (h[0] + r * dx, h[1] - r * (0.55 + dx * 0.25) - 0.5)
        tip = (base[0] - 0.6 - k * 0.2, base[1] - ln)
        pic.tube([T(base), T(tip)], 2.0, 0.8, BONE)
    # A scar across the cheek.
    a, b = T((h[0] + r * 0.1, h[1] + r * 0.05)), T((h[0] + r * 0.55, h[1] + r * 0.4))
    pic.line(a, b, P.darker(SKIN.r[1], 0.6))


def _mantle(ctx):
    """A ragged wolf-fur mantle over the shoulders."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    n = L["neck"]
    pts = [(n[0] - 5.5, n[1] + 0.5), (n[0] - 2, n[1] - 1.5), (n[0] + 3.5, n[1] - 0.5), (n[0] + 5.0, n[1] + 3.0), (n[0] + 3.0, n[1] + 4.0),
           (n[0] + 1.5, n[1] + 6.0), (n[0] - 0.5, n[1] + 4.5), (n[0] - 2.5, n[1] + 6.5), (n[0] - 4.0, n[1] + 4.0), (n[0] - 6.0, n[1] + 4.5)]
    pic.poly([T(q) for q in pts], FUR, bias=0.1)
    for k in range(3):
        a = T((n[0] - 4 + k * 3, n[1] + 1.0))
        b = T((n[0] - 4.5 + k * 3, n[1] + 3.5))
        pic.line(a, b, FUR.r[1])


def _club(ctx):
    p, pic = ctx["p"], ctx["pic"]
    grip = ctx["J"]["hand_n"]
    ang = math.radians(p["swing"])
    a, b = B.spear_line(ctx, grip, ang, 3, 9)
    pic.tube([a, b], 2.0, 4.8, CLUB, bias=0.05)
    u = ang - ctx["T"].angle
    ux, uy = math.cos(u), math.sin(u)
    nx, ny = -uy, ux
    for t, side in ((0.55, 1), (0.75, -1), (0.9, 1), (0.95, -1)):
        c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        w = 1.2 + t * 1.4
        q = (c[0] + nx * side * (w + 1.2), c[1] + ny * side * (w + 1.2))
        pic.tube([(c[0] + nx * side * w * 0.7, c[1] + ny * side * w * 0.7), q], 1.5, 0.7, GB.IRON)
    if p.get("dust"):
        for k in range(7):
            x = b[0] - 6 + k * 2.2
            pic.glow(x, P.GROUND - (k % 3), P.H("c8b898") if k % 2 else P.H("e8dcc0"))


SPEC = GB.spec(skin=SKIN, hat=_hat, near_gear=_club, over_legs=None, leg=9.2, torso_len=9.6, head_r=6.6, arm=10.5, arm_w=2.9, leg_w=3.3,
               body_w=9.0, belly=1.5, stride=3.0, shadow=11, top=P.ramp("8a6a48", "604a30", "40301e"))
SPEC.pop("over_legs")
SPEC["torso_extra"] = _mantle


def _anims():
    a = B.standard_anims()
    sw = {"idle": [-20] * 4, "walk": [-25] * 8, "windup": [-30 - k * 22 for k in range(6)], "lunge": [-120, -20, 35, 40, 15, -10],
          "hurt": [-90, -70, -40], "death": [-60, -40, 0, 40, 70, 88, 90, 90], "rest": [5] * 4, "scratch": [-20] * 4,
          "stretch": [-20, -60, -90, -30]}
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["swing"] = sw[row][k]
            f["far_hand"] = (f["far_hand"][0] + 3, f["far_hand"][1] - 0.5)
    for f in a["idle"] + a["walk"]:
        f["hand"] = (4.5, 8.0)
        f["far_hand"] = (5.0, 8.5)
    a["windup"] = [dict(f, hand=(2 - k * 1.2, 4 - k * 2.6), far_hand=(3 - k * 1.2, 4 - k * 2.6), lean=-k * 0.6) for k, f in enumerate(a["windup"])]
    a["lunge"] = [dict(f, hand=h, far_hand=(h[0] + 1, h[1]), dust=(k in (2, 3)), crouch=c)
                  for k, (f, h, c) in enumerate(zip(a["lunge"], [(3, -9), (9, -2), (9, 7), (8, 8), (6, 8), (5, 8)], [0, 1, 2.5, 2.5, 1, 0]))]
    a["scratch"] = [dict(f, hand=(4.5, 8.0), far_hand=(3.0, -9.0 + (k % 2))) for k, f in enumerate(a["scratch"])]
    for f in a["walk"]:
        f["walk"] = 0.85
    return a


ANIMS = _anims()


def draw(p):
    return B.draw(SPEC, p)
