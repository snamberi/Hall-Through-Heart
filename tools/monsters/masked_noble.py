"""The masked noble: a courtier of Saint Lull in a long embroidered coat of
plum and gold over a waistcoat, a lace ruff and cuffs, white stockings and
buckled shoes, a powdered wig tied with a ribbon, and a porcelain mask with
a painted smile where a face should be. It walks with a mincing grace and
fights with a slim court sword: a bow, a lunge, a flick. Struck, the mask
tilts; it dies as the mask drops away to show only darkness beneath, and
the coat crumples empty. Seen as the world is (biped.py).
"""
import math

import monster_paint as P
from monsters import biped as B

SIZE = 96
G = P.GROUND
COAT = P.ramp("9a5a9a", "6c3a72", "44224a")
GOLD = P.ramp("ffe08a", "d4a640", "8e6a22")
LACE = P.ramp("ffffff", "e4e0ec", "aaa6b8")
STOCK = P.ramp("f4f2f0", "d0ccd4", "9a96a4")
SHOE = P.ramp("4a3a44", "2e242c", "1c161a")
WIG = P.ramp("ffffff", "e2dee4", "aeaab4")
MASK = P.ramp("fffdf6", "eae2d6", "b4aa9c")
STEEL = P.ramp("eef0f4", "b4bac4", "767e8a")
RIBBON = P.H("3a2a6a")
VOID = P.H("0e0a12")
PAINT = P.H("c83a4a")


def _behind(ctx):
    """The coat's long tails, flaring behind the legs."""
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    h = L["hip"]
    flare = 1.5 + math.sin(p.get("t", 0) * math.tau) * 1.0 * p["walk"] + p.get("flare", 0)
    pts = [(h[0] - 2.5, h[1] - 3), (h[0] + 1.0, h[1] - 1), (h[0] + 0.5, h[1] + 7.5), (h[0] - 3.0 - flare, h[1] + 8.5), (h[0] - 4.5 - flare, h[1] + 6.0)]
    pic.poly([T(q) for q in pts], P.far(COAT))
    pic.line(T((h[0] - 0.5, h[1] + 7.5)), T((h[0] - 3.5 - flare, h[1] + 8.2)), GOLD.r[2])


def _torso(ctx):
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hip, neck = L["hip"], L["neck"]
    pic.tube([T(hip), T(neck)], 6.4, 7.0, COAT, bias=0.0)
    # Gold waistcoat showing down the front, buttons.
    w = [(neck[0] + 1.0, neck[1] + 1.5), (neck[0] + 3.4, neck[1] + 1.5), (hip[0] + 3.4, hip[1] - 0.5), (hip[0] + 1.6, hip[1] + 0.5)]
    pic.poly([T(q) for q in w], GOLD, lo=2)
    for k in range(3):
        q = T((neck[0] + 2.6 + k * 0.15, neck[1] + 3.0 + k * 2.2))
        pic.px(q[0], q[1], GOLD.r[0])
    # Gold embroidery on the coat front edge.
    pic.line(T((neck[0] + 0.8, neck[1] + 1.5)), T((hip[0] + 1.2, hip[1] + 0.5)), GOLD.r[2])


def _head(ctx):
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    n = L["neck"]
    # Lace ruff round the neck.
    ruff = T((n[0] + 0.8, n[1] - 0.2))
    pic.blob(ruff[0], ruff[1], 3.6, 1.8, LACE, bias=0.2)
    for k in range(3):
        q = T((n[0] - 1.5 + k * 1.6, n[1] + 0.6))
        pic.px(q[0], q[1], LACE.r[1])
    # Powdered wig: rolls over the ears, tied at the back with a ribbon.
    wc = T((h[0] - r * 0.25, h[1] - r * 0.15))
    pic.blob(wc[0], wc[1], r * 1.0, r * 1.05, WIG, bias=0.1)
    roll = T((h[0] - r * 0.2, h[1] + r * 0.55))
    pic.blob(roll[0], roll[1], r * 0.45, r * 0.38, WIG, sep=True)
    tail = T((h[0] - r * 1.25, h[1] + r * 0.45))
    pic.tube([T((h[0] - r * 0.9, h[1] + r * 0.2)), tail], 2.2, 1.6, WIG)
    pic.px(*T((h[0] - r * 1.0, h[1] + r * 0.25)), RIBBON)
    pic.px(*T((h[0] - r * 1.1, h[1] + r * 0.4)), RIBBON)
    # The face: a porcelain mask, or darkness where it fell away.
    tilt = p.get("mask_tilt", 0.0)
    if p.get("mask_off"):
        hole = T((h[0] + r * 0.5, h[1] + r * 0.1))
        pic.blob(hole[0], hole[1], r * 0.55, r * 0.7, P.ramp("2a2032", "1a1420", "0e0a12"), sep=True, lo=0, hi=1)
        return
    mc = T((h[0] + r * 0.5, h[1] + r * 0.1 + tilt * 0.5))
    pic.blob(mc[0], mc[1], r * 0.6, r * 0.78, MASK, bias=0.15, sep=True)
    for dx in (0.3, 0.75):
        e = T((h[0] + r * dx, h[1] - r * 0.15 + tilt * (0.3 if dx > 0.5 else 0.7)))
        pic.px(e[0], e[1], VOID)
    sm = [T((h[0] + r * 0.3, h[1] + r * 0.4 + tilt * 0.6)), T((h[0] + r * 0.55, h[1] + r * 0.55 + tilt * 0.5)), T((h[0] + r * 0.85, h[1] + r * 0.38 + tilt * 0.3))]
    pic.line(sm[0], sm[1], PAINT)
    pic.line(sm[1], sm[2], PAINT)
    pic.px(*T((h[0] + r * 0.85, h[1] + r * 0.15)), P.H("f0b0b8"))


def _sword(ctx):
    pic, J, T, p = ctx["pic"], ctx["J"], ctx["T"], ctx["p"]
    g = J["hand_n"]
    pic.blob(g[0] - 0.5, g[1] - 0.5, 1.8, 1.4, LACE, sep=True)   # the lace cuff
    a = math.radians(p["swing"]) - T.angle
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    guard = (g[0] + ux * 1.5, g[1] + uy * 1.5)
    tip = (g[0] + ux * 17, g[1] + uy * 17)
    pic.tube([(g[0] - ux * 1.5, g[1] - uy * 1.5), guard], 1.4, 1.4, GOLD)
    pic.tube([(guard[0] - nx * 2, guard[1] - ny * 2), (guard[0] + nx * 2, guard[1] + ny * 2)], 1.2, 1.2, GOLD)
    pic.tube([guard, tip], 1.4, 0.8, STEEL)
    if p.get("flick"):
        for k in range(6):
            ang = a - 0.6 + k * 0.12
            pic.glow(g[0] + math.cos(ang) * 15, g[1] + math.sin(ang) * 15, P.H("f4f0ff"))


def _foot(ctx, ft, near):
    pic, T, L = ctx["pic"], ctx["T"], ctx["L"]
    lf = L["foot_n" if near else "foot_f"]
    pic.tube([ft, T((lf[0] + 2.6, lf[1] - 0.2))], 2.2, 1.8, SHOE if near else P.far(SHOE))
    if near:
        pic.px(*T((lf[0] + 1.2, lf[1] - 0.8)), GOLD.r[3])


SPEC = dict(leg=11.0, torso_len=10.0, head_r=4.6, arm=11.0, arm_w=2.4, leg_w=2.2, head_fwd=1.5, head_up=1.5, stride=3.0, shadow=9, sh_x=1.0,
            sh_y=2.0, skin=MASK, arm_mat=COAT, leg_mat=STOCK, hand_mat=MASK, torso=_torso, head_draw=_head, foot=_foot, behind=_behind,
            near_gear=_sword, fall_dir=-1, lie=3.0)


def _heap(p):
    """The coat crumpled empty on the ground, the mask beside it."""
    pic = P.Pic()
    k = p["heap"]
    cx = 48
    pic.shadow(cx, 12, alpha=55)
    pic.blob(cx - 2, G - 2.5 - (1 - k) * 2, 9, 3.2 + (1 - k) * 2, COAT)
    pic.blob(cx + 3, G - 3 - (1 - k) * 2, 3.5, 2.2, GOLD, sep=True)
    pic.blob(cx - 8, G - 3, 3.0, 2.5, WIG)
    pic.blob(cx + 10, G - 2, 2.6, 2.0, MASK, bias=0.2)
    pic.px(cx + 10, G - 2.5, VOID)
    pic.line((cx + 9, G - 1), (cx + 11, G - 1), PAINT)
    pic.tube([(cx + 4, G - 1), (cx + 18, G - 1.5)], 1.2, 0.8, STEEL)
    return pic.finish()


def _anims():
    a = B.standard_anims()
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["t"] = k / len(frames)
            f["swing"] = 70
            f["hand"] = (3.0, 8.0)
    for f in a["walk"]:
        f["walk"] = 0.8
        f["lean"] = 0.3
    # A bow, then the lunge and the flick.
    a["windup"] = [dict(f, lean=1.5 + k * 0.2, hand=(1 - k * 0.6, 6 - k * 0.5), swing=50 - k * 26, far_hand=(-4, 2 - k), crouch=k * 0.2, mask_tilt=0)
                   for k, f in enumerate(a["windup"])]
    lunge = [((14, 0), -8, 2, 4, False), ((15, 1), -2, 3, 6, False), ((14, 0), -15, 3, 6, True), ((11, -1), -40, 2, 4, True), ((8, 3), 20, 1, 2, False),
             ((4, 7), 60, 0, 0, False)]
    a["lunge"] = [dict(f, hand=h, swing=sw, lean=ln, bx=bx, stance=3, flick=fl, far_hand=(-5, 0)) for f, (h, sw, ln, bx, fl) in zip(a["lunge"], lunge)]
    a["hurt"] = [dict(f, mask_tilt=2.0 - k * 0.7) for k, f in enumerate(a["hurt"])]
    death = [dict(a["death"][0], mask_tilt=2.5), dict(a["death"][1], mask_off=True, fall=0.0, crouch=1, eye=0.0),
             dict(a["death"][2], mask_off=True, fall=0.0, crouch=3, eye=0.0, lean=2)]
    death += [B.pose(heap=v) for v in (0.0, 0.4, 0.8, 1.0, 1.0)]
    a["death"] = death
    return a


ANIMS = _anims()


def draw(p):
    if "heap" in p:
        return _heap(p)
    return B.draw(SPEC, p)
