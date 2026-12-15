"""The risen dead (a necromancer's minion): a shambling corpse with grey-
green skin, a torn shirt and ragged trousers, a slack jaw and violet light
in its sunken eyes, arms reaching ahead. It draws back and claws with both
hands; struck, it lurches; it collapses onto its back. Seen as the world is
(biped.py).
"""
import math

import monster_paint as P
from monsters import biped as B

SIZE = 96
SKIN = P.ramp("b4bc98", "848e6c", "5a634a")
SHIRT = P.ramp("8a98a8", "606c7c", "424a58")
PANTS = P.ramp("6a5a4a", "4a3e34", "302822")
HAIR = P.ramp("4a4038", "302a24", "1e1a16")
GLOW = P.H("e8b8ff")
GLOW2 = P.H("a860e8")
ROPE = P.ramp("b8a070", "8a7450", "5a4a34")
BONE = P.H("e0d8bc")
DARK = P.H("2a2228")


def _torso(ctx):
    """A stooped, wasted body: shoulders hunched up, the chest caved in,
    the shirt hanging slack from them and torn to tatters at the hem, a
    rip over the ribs."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hip, neck = L["hip"], L["neck"]
    hx, hy, nx, ny = hip[0], hip[1], neck[0], neck[1]
    pts = [(hx - 3.6, hy + 1.0), (hx - 4.0, hy - 3.0), (nx - 4.2, ny + 3.0), (nx - 2.5, ny - 0.8), (nx + 1.5, ny - 0.6),
           (nx + 3.6, ny + 2.0), (nx + 2.6, ny + 5.0), (hx + 3.0, hy - 3.0), (hx + 3.6, hy + 0.5), (hx + 2.2, hy + 2.6),
           (hx + 0.8, hy + 1.4), (hx - 0.6, hy + 3.0), (hx - 2.0, hy + 1.6)]
    pic.form([T(q) for q in pts], SHIRT, bias=-0.1)
    # Folds where the slack cloth hangs from the shoulder.
    pic.crease([T((nx - 1.0, ny + 1.5)), T((nx - 1.8, ny + 5.0)), T((hx - 1.5, hy - 1.5))], SHIRT, 1)
    pic.crease([T((nx + 1.5, ny + 1.0)), T((hx + 1.2, hy - 2.0))], SHIRT, 1)
    rip = [(nx + 0.6, ny + 2.6), (nx + 2.8, ny + 2.0), (nx + 2.4, ny + 5.4), (nx + 0.8, ny + 4.8)]
    pic.form([T(q) for q in rip], SKIN, lo=2)
    # Ribs showing pale through the rip.
    for k in range(2):
        a, b = T((nx + 1.0, ny + 3.2 + k * 1.3)), T((nx + 2.4, ny + 3.0 + k * 1.3))
        pic.line(a, b, BONE)
    pic.tube([T((hx - 3.2, hy + 0.5)), T((hx + 3.4, hy + 0.2))], 2.4, 2.4, PANTS)


def _head(ctx):
    """A gaunt head in profile, lolling forward on a thin neck: a bald
    crown with lank hair at the back, a heavy brow over a sunken socket
    lit violet, a hollow cheek, a sharp nose and the jaw hanging open."""
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    m = p["mouth"] * 0.9

    def Q(dx, dy):
        return T((h[0] + dx * r, h[1] + dy * r))

    n0, n1 = T(L["neck"]), T((h[0] - 0.5, h[1] + r * 0.5))
    pic.tube([n0, n1], 2.6, 2.4, SKIN)
    pic.poly([Q(-0.8, -0.6), Q(-0.1, -1.0), Q(-0.4, 0.2), Q(-0.6, 1.6), Q(-0.9, 2.1), Q(-1.1, 1.2), Q(-1.3, 0.3)], HAIR)
    pts = [(-0.85, 0.1), (-0.6, -0.75), (0.1, -1.0), (0.7, -0.75), (0.95, -0.35), (0.8, -0.15), (1.1, 0.25), (0.85, 0.38),
           (0.9, 0.55), (0.75, 0.65), (0.85, 0.95 + m * 0.3), (0.3, 1.1 + m * 0.3), (-0.2, 0.8), (-0.6, 0.55)]
    pic.form([Q(*q) for q in pts], SKIN, bias=0.05)
    # The hollow of the cheek and the sunken socket under the brow.
    pic.crease([Q(0.05, 0.1), Q(0.3, 0.45), Q(0.55, 0.5)], SKIN, 1)
    e = Q(0.5, -0.2)
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        pic.px(e[0] + dx, e[1] + dy, DARK)
    pic.line(Q(0.2, -0.45), Q(0.8, -0.42), SKIN.r[1])
    if p["eye"] > 0.5:
        pic.glow(e[0] + 1, e[1], GLOW)
        pic.glow(e[0], e[1], GLOW2)
        pic.glow(e[0] + 1, e[1] + 1, GLOW2)
    # The open mouth: a dark gap, two crooked teeth.
    pic.line(Q(0.45, 0.62), Q(0.8, 0.62), DARK)
    if m > 0.3:
        pic.line(Q(0.45, 0.62 + m * 0.2), Q(0.78, 0.7 + m * 0.2), DARK)
        pic.px(*Q(0.6, 0.62), P.H("d8d0b0"))
    # Lank strands from the crown, one fallen over the brow.
    for x0, x1, y1 in ((-0.3, -0.1, -0.2), (0.0, 0.35, -0.35)):
        pic.line(Q(x0, -0.95), Q(x1, y1), HAIR.r[1])
    for k in range(3):
        a = Q(-0.95 - k * 0.12, 0.6 + k * 0.4)
        pic.px(a[0], a[1], HAIR.r[2])
    g = Q(-0.15, -0.55)
    pic.px(g[0], g[1], P.H("6a2a2a"))

def _over_legs(ctx):
    """The shirt's ragged hem and the rope belt hang over the near thigh."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hx, hy = L["hip"]
    # The shirt's hem torn into rags hanging over the hips.
    for x0, x1, d in ((-3.8, -1.4, 4.6), (-1.4, 1.0, 3.0), (1.0, 3.6, 4.2)):
        tip = (hx + (x0 + x1) / 2 - 0.4, hy + 0.2 + d)
        pic.poly([T((hx + x0, hy - 1.5)), T((hx + x1, hy - 1.5)), T(tip)], SHIRT, sep=False)
    # A length of rope for a belt, knotted at the front, the end hanging.
    pic.line(T((hx - 3.8, hy - 1.4)), T((hx + 3.6, hy - 1.6)), ROPE.r[2])
    kx, ky = T((hx + 2.4, hy - 1.5))
    pic.px(kx, ky, ROPE.r[3])
    pic.line((kx, ky + 1), (kx + 1, ky + 3), ROPE.r[1])


def _near_gear(ctx):
    """A torn sleeve over the near shoulder, its edge ragged."""
    pic, J = ctx["pic"], ctx["J"]
    sh, el = J["sh_n"], J["el_n"]
    a = P.lerp2(sh, el, 0.55)
    pic.limb([(sh[0], sh[1] - 0.5, 3.0, 3.0), (a[0], a[1], 2.8, 2.8)], SHIRT, bias=0.1)
    d = (el[0] - sh[0], el[1] - sh[1])
    n = math.hypot(*d) or 1.0
    ux, uy = d[0] / n, d[1] / n
    for k in (-1.8, 0.2):
        b = (a[0] - uy * k, a[1] + ux * k)
        pic.px(b[0] + ux * 1.6, b[1] + uy * 1.6, SHIRT.r[1])



def _foot(ctx, ft, near):
    pic, T, L = ctx["pic"], ctx["T"], ctx["L"]
    lf = L["foot_n" if near else "foot_f"]
    toe = T((lf[0] + 2.4, lf[1] - 0.2))
    pic.tube([ft, toe], 2.6, 2.0, SKIN if near else P.far(SKIN))


SPEC = dict(leg=10.0, torso_len=11.0, head_r=5.0, arm=11.0, arm_w=2.4, leg_w=2.8, head_fwd=2.5, stride=2.6, shadow=9, sh_x=1.0, sh_y=2.0, head_up=2.5,
            skin=SKIN, leg_mat=PANTS, torso=_torso, head_draw=_head, foot=_foot, arm_swing=0.3,
            over_legs=_over_legs, near_gear=_near_gear)


def _anims():
    a = B.standard_anims()
    reach = (9.0, 3.0)
    for row in ("idle", "walk"):
        for k, f in enumerate(a[row]):
            f["lean"] = 2.0
            f["hand"] = (reach[0] - (k % 2) * 0.5, reach[1] + (k % 2) * 0.5)
            f["far_hand"] = (reach[0] + 1.0, reach[1] - 0.5)
            f["mouth"] = 0.6
            f["head"] = 0.6 if row == "idle" and k == 2 else 0.0
    # A dragging, limping walk.
    for k, f in enumerate(a["walk"]):
        f["by"] = 0.8 * abs(math.sin(k / 8 * math.tau))
        f["walk"] = 0.8
    a["windup"] = [dict(f, hand=(5 - k * 1.0, -1 - k * 1.2), far_hand=(6 - k * 1.0, -2 - k * 1.2), lean=1.5 - k * 0.4) for k, f in enumerate(a["windup"])]
    a["lunge"] = [dict(f, hand=h, far_hand=(h[0] - 1, h[1] - 1.5)) for f, h in zip(a["lunge"], [(10, 0), (11, 5), (10, 8), (9, 6), (9, 4), (9, 3)])]
    a["scratch"] = [dict(f, hand=(9, 3), far_hand=(3, -7 + (k % 2)), mouth=0.6, lean=2) for k, f in enumerate(a["scratch"])]
    a["stretch"] = [dict(f, lean=2) for f in a["stretch"]]
    return a


ANIMS = _anims()


def draw(p):
    return B.draw(SPEC, p)
