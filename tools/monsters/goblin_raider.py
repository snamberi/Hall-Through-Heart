"""The goblin raider: a lean olive goblin with red war paint across its eyes,
a red rag tied round its head, a studded leather jerkin with a spiked
shoulder plate, swinging a notched iron cleaver. It raises the cleaver
overhead and hacks down and across; struck, it reels; it falls on its
back. Seen as the world is (biped.py, goblin_body.py).
"""
import math

import monster_paint as P
from monsters import biped as B
from monsters import goblin_body as GB

SIZE = 96
SKIN = P.ramp("9cb85a", "6c8a3c", "485e28")
RAG = P.ramp("e05a44", "b03630", "782224")
STUD = P.ramp("4a3a30", "34281f", "201812")
PAINT = P.H("b8302a")


def _hat(ctx):
    """A red rag tied round the skull, its knot ends trailing behind."""
    pic, L, T, s = ctx["pic"], ctx["L"], ctx["T"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    pts = [(h[0] - r * 0.95, h[1] - r * 0.2), (h[0] - r * 0.6, h[1] - r * 0.85), (h[0] + r * 0.2, h[1] - r * 1.0), (h[0] + r * 0.85, h[1] - r * 0.6),
           (h[0] + r * 0.9, h[1] - r * 0.42), (h[0] - r * 0.9, h[1] + 0.2)]
    pic.poly([T(q) for q in pts], RAG, bias=0.1)
    sway = math.sin(ctx["p"]["t"] * math.tau) * 1.2
    for k, (dx, dy) in enumerate(((-r * 1.5, -r * 0.1 + sway), (-r * 1.3, r * 0.4 + sway))):
        a = T((h[0] - r * 0.85, h[1] - r * 0.2))
        b = T((h[0] + dx, h[1] + dy))
        pic.tube([a, b], 2.0, 1.2, RAG if k else P.far(RAG))
    # War paint: a red band across the eyes.
    e0, e1 = T((h[0] + r * 0.1, h[1] - r * 0.05)), T((h[0] + r * 0.85, h[1] - r * 0.05))
    pic.line(e0, e1, PAINT)
    e = T((h[0] + r * 0.42, h[1] - r * 0.2))
    if ctx["p"]["eye"] > 0.5:
        pic.px(e[0], e[1] + 1, P.H("ffe86a"))


def _torso_extra(ctx):
    """Studs down the jerkin and a spiked plate on the near shoulder."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hip, neck = L["hip"], L["neck"]
    for k in range(3):
        q = T((neck[0] + 1.5 + k * 0.3, neck[1] + 2.5 + k * 2.2))
        pic.px(q[0], q[1], STUD.r[1])
    sh = L["sh_n"]
    c = T((sh[0] - 0.5, sh[1] + 0.3))
    pic.blob(c[0], c[1], 3.2, 2.4, GB.IRON, bias=0.1)
    for dx in (-2.0, 0.5):
        a, b = T((sh[0] + dx, sh[1] - 1.8)), T((sh[0] + dx - 0.8, sh[1] - 4.2))
        pic.tube([a, b], 1.6, 0.7, GB.IRON)


def _cleaver(ctx):
    """A short wooden grip and a broad notched iron blade."""
    p, pic = ctx["p"], ctx["pic"]
    grip = ctx["J"]["hand_n"]
    a, b = B.spear_line(ctx, grip, math.radians(p["swing"]), 2.5, 4.5)
    pic.tube([a, b], 1.6, 1.6, GB.WOOD)
    ang = math.radians(p["swing"]) - ctx["T"].angle
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux                       # the blade's edge side
    base = b
    tip = (base[0] + ux * 7, base[1] + uy * 7)
    pts = [(base[0] - nx * 1.0, base[1] - ny * 1.0), (tip[0] - nx * 1.2, tip[1] - ny * 1.2), (tip[0] + nx * 2.8, tip[1] + ny * 2.8),
           (base[0] + ux * 3 + nx * 3.2, base[1] + uy * 3 + ny * 3.2), (base[0] + ux * 2 + nx * 2.4, base[1] + uy * 2 + ny * 2.4),
           (base[0] + nx * 2.4, base[1] + ny * 2.4)]
    pic.poly(pts, GB.IRON, bias=0.15)
    e0 = (tip[0] + nx * 2.4, tip[1] + ny * 2.4)
    e1 = (base[0] + ux * 3.5 + nx * 2.9, base[1] + uy * 3.5 + ny * 2.9)
    pic.line(e0, e1, GB.IRON.r[4])
    if p.get("trail"):
        for k in range(5):
            t = k / 4
            q = (grip[0] + 10 * math.cos(ang - 0.9 + t * 0.9), grip[1] + 10 * math.sin(ang - 0.9 + t * 0.9))
            pic.glow(q[0], q[1], P.H("f4f8ff") if k % 2 else P.H("c8d4e4"))


SPEC = GB.spec(skin=SKIN, hat=_hat, torso_extra=_torso_extra, near_gear=_cleaver, leg=8.2, body_w=7.0, belly=0.6,
               top=P.ramp("9a6e46", "70502f", "4a341e"))


def _anims():
    a = B.standard_anims()
    sw = {"idle": [-35] * 4, "walk": [-30] * 8, "windup": [-40 - k * 18 for k in range(6)], "lunge": [-60, 0, 45, 60, 20, -20],
          "hurt": [-100, -80, -50], "death": [-90, -70, -40, 0, 40, 80, 90, 90], "rest": [10] * 4, "scratch": [-35] * 4,
          "stretch": [-35, -60, -80, -40]}
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["swing"] = sw[row][k]
    for f in a["idle"]:
        f["hand"] = (4.0, 6.5)
    a["windup"] = [dict(f, hand=(1 - k * 0.8, 3 - k * 2.0)) for k, f in enumerate(a["windup"])]
    a["lunge"] = [dict(f, hand=h, trail=(k in (1, 2))) for k, (f, h) in enumerate(zip(a["lunge"], [(6, -6), (10, 0), (9, 6), (7, 8), (5, 7), (4, 6.5)]))]
    a["scratch"] = [dict(f, hand=(4.0, 6.5), far_hand=(3.0, -8.0 + (k % 2))) for k, f in enumerate(a["scratch"])]
    for f in a["walk"]:
        f["walk"] = 1.15
    return a


ANIMS = _anims()


def draw(p):
    return B.draw(SPEC, p)
