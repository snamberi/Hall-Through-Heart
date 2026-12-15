"""The masked noble: a courtier of Saint Lull in a long embroidered coat of
plum and gold over a waistcoat, a lace ruff and cuffs, white stockings and
buckled shoes, a powdered wig tied with a ribbon under a black tricorn hat, plum knee
breeches, and a porcelain mask with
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
HAT = P.ramp("4a3a52", "2c2234", "1a141e")
BREECH = P.ramp("7a4a80", "52305a", "321c3a")


def _behind(ctx):
    """The coat's long skirts flaring out behind the legs, gold at the hem."""
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    h = L["hip"]
    flare = 1.5 + math.sin(p.get("t", 0) * math.tau) * 1.0 * p["walk"] + p.get("flare", 0)
    pts = [(h[0] - 3.0, h[1] - 3), (h[0] + 1.0, h[1] - 1), (h[0] + 0.8, h[1] + 7.0), (h[0] - 3.0 - flare, h[1] + 8.4),
           (h[0] - 5.5 - flare, h[1] + 6.5), (h[0] - 4.2, h[1] + 1.0)]
    pic.form([T(q) for q in pts], P.far(COAT), bias=0.0)
    pic.line(T((h[0] + 0.4, h[1] + 7.0)), T((h[0] - 3.4 - flare, h[1] + 8.0)), GOLD.r[2])


def _torso(ctx):
    """The coat cut close at the chest, its front edges gold-laced and open
    over a gold waistcoat with buttons; the front skirts flaring over the
    hips."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hx, hy = L["hip"]
    nx, ny = L["neck"]
    coat = [(hx - 4.0, hy + 3.5), (hx - 3.6, hy - 2.0), (nx - 3.6, ny + 2.4), (nx - 2.2, ny - 0.6), (nx + 2.2, ny - 0.4),
            (nx + 3.6, ny + 2.4), (hx + 3.4, hy - 1.5), (hx + 5.2, hy + 3.6), (hx + 2.0, hy + 3.0)]
    pic.form([T(q) for q in coat], COAT, bias=0.05)
    w = [(nx + 1.2, ny + 1.2), (nx + 3.4, ny + 1.6), (hx + 3.2, hy - 1.2), (hx + 2.6, hy + 1.2), (hx + 1.0, hy - 0.2)]
    pic.form([T(q) for q in w], GOLD, sep=False, lo=2)
    for k in range(3):
        pic.px(*T((nx + 2.6 + k * 0.1, ny + 3.0 + k * 2.0)), GOLD.r[0])
    pic.line(T((nx + 1.0, ny + 1.2)), T((hx + 0.8, hy - 0.2)), GOLD.r[3])
    pic.line(T((hx + 2.8, hy + 1.2)), T((hx + 5.0, hy + 3.4)), GOLD.r[3])
    # A pocket flap.
    pic.line(T((hx - 2.6, hy + 0.4)), T((hx - 0.4, hy + 0.2)), GOLD.r[2])


def _head(ctx):
    """A powdered wig with a roll over the ear and a tail tied in a dark
    ribbon, a black tricorn hat cocked over it; under the brim a porcelain
    mask with almond eye-holes, a rouged cheek and a painted red smile."""
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    n = L["neck"]

    def Q(dx, dy):
        return T((h[0] + dx * r, h[1] + dy * r))

    # Lace jabot at the throat.
    pic.form([T((n[0] + 0.2, n[1] - 0.6)), T((n[0] + 2.6, n[1] - 0.4)), T((n[0] + 3.2, n[1] + 1.6)), T((n[0] + 1.4, n[1] + 2.6)),
              T((n[0] + 0.4, n[1] + 1.2))], LACE, bias=0.2)
    pic.px(*T((n[0] + 1.8, n[1] + 0.8)), LACE.r[1])
    # The wig: back hair and its queue.
    pic.tube([Q(-0.8, 0.2), Q(-1.3, 0.6), Q(-1.4, 1.2)], 2.2, 1.6, WIG)
    pic.px(*Q(-1.05, 0.35), RIBBON)
    pic.px(*Q(-1.2, 0.5), RIBBON)
    wig = [(-1.0, 0.7), (-1.05, -0.4), (-0.4, -0.85), (0.4, -0.8), (0.4, 0.2), (0.1, 0.95), (-0.5, 1.0)]
    pic.form([Q(*q) for q in wig], WIG, bias=0.1)
    pic.form([Q(-0.45, 0.2), Q(0.15, 0.1), Q(0.2, 0.7), Q(-0.35, 0.8)], WIG, bias=0.3)
    tilt = p.get("mask_tilt", 0.0)
    if p.get("mask_off"):
        pic.form([Q(0.25, -0.5), Q(1.0, -0.4), Q(1.1, 0.5), Q(0.7, 1.0), Q(0.25, 0.7)], P.ramp("2a2032", "1a1420", "0e0a12"), lo=1, hi=1)
    else:
        mask = [(0.2, -0.55), (0.85, -0.5), (1.12, 0.0 + tilt * 0.2), (1.05, 0.6 + tilt * 0.2), (0.7, 1.0 + tilt * 0.15),
                (0.3, 0.85), (0.15, 0.2)]
        pic.form([Q(*q) for q in mask], MASK, bias=0.3, lo=2)
        for dx in (0.45, 0.88):
            e = Q(dx, -0.1 + tilt * (0.1 if dx > 0.6 else 0.25))
            pic.px(e[0], e[1], VOID)
            pic.px(e[0] - 1, e[1], VOID)
        pic.line(Q(0.4, 0.55 + tilt * 0.2), Q(0.65, 0.68 + tilt * 0.2), PAINT)
        pic.line(Q(0.65, 0.68 + tilt * 0.2), Q(1.0, 0.5 + tilt * 0.2), PAINT)
        pic.px(*Q(0.55, 0.25), P.H("f0b0b8"))
    # The tricorn, cocked forward: a crown and an upturned brim with points
    # front and back, gold edging.
    brim = [(-1.5, -0.55), (-0.6, -0.95), (0.4, -0.9), (1.35, -0.55), (1.0, -0.95), (0.4, -1.45), (-0.6, -1.5), (-1.3, -1.05)]
    pic.form([Q(*q) for q in brim], HAT, bias=0.15)
    pic.form([Q(-0.7, -1.2), Q(-0.4, -1.9), Q(0.4, -1.95), Q(0.7, -1.2)], HAT, bias=0.2)
    pic.line(Q(-1.4, -0.6), Q(1.3, -0.58), GOLD.r[2])
    pic.px(*Q(1.25, -0.62), GOLD.r[4])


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


def _leg(ctx, near, hp, kn, ft):
    """Plum breeches to the knee, buckled there; white stockings below."""
    pic = ctx["pic"]
    b = BREECH if near else P.far(BREECH)
    st = STOCK if near else P.far(STOCK)
    th = P.lerp2(hp, kn, 0.45)
    ank = (ft[0], ft[1] - 1.2)
    calf = P.lerp2(kn, ank, 0.35)
    pic.limb([(kn[0], kn[1], 1.0, 1.0), (calf[0], calf[1], 1.0, 1.3), (ank[0], ank[1], 0.8, 0.8)], st, bias=0.2)
    pic.limb([(hp[0], hp[1], 1.6, 1.8), (th[0], th[1], 1.5, 1.6), (kn[0], kn[1] + 0.5, 1.3, 1.3)], b, bias=0.1)
    pic.px(kn[0] + 1, kn[1] + 0.8, GOLD.r[3])


def _foot(ctx, ft, near):
    pic, T, L = ctx["pic"], ctx["T"], ctx["L"]
    lf = L["foot_n" if near else "foot_f"]
    pic.form([T((lf[0] - 1.4, lf[1] - 1.8)), T((lf[0] + 1.0, lf[1] - 1.8)), T((lf[0] + 3.6, lf[1] - 0.6)), T((lf[0] + 3.4, lf[1] + 0.3)),
              T((lf[0] - 1.6, lf[1] + 0.3))], SHOE if near else P.far(SHOE), bias=0.1)
    if near:
        pic.px(*T((lf[0] + 1.0, lf[1] - 1.2)), GOLD.r[3])


SPEC = dict(leg=11.0, torso_len=10.0, head_r=4.6, arm=11.0, arm_w=2.4, leg_w=2.2, head_fwd=1.5, head_up=1.5, stride=3.0, shadow=9, sh_x=1.0,
            sh_y=2.0, skin=MASK, arm_mat=COAT, leg_mat=STOCK, hand_mat=MASK, torso=_torso, head_draw=_head, foot=_foot, behind=_behind,
            leg_draw=_leg, near_gear=_sword, fall_dir=-1, lie=3.0)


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
