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
GLOW = P.H("d89cff")
DARK = P.H("2a2228")


def _torso(ctx):
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hip, neck = L["hip"], L["neck"]
    pic.tube([T(hip), T(neck)], 7.6, 7.0, SHIRT, bias=-0.15)
    # Torn: the hem in tatters and a rip showing the ribs beneath.
    for k, dx in enumerate((-3.0, -0.5, 2.0)):
        a = T((hip[0] + dx, hip[1] + 0.5))
        b = T((hip[0] + dx + 0.6, hip[1] + 2.5 + (k % 2)))
        pic.tube([a, b], 2.0, 1.0, SHIRT)
    rip = [(neck[0] + 0.5, neck[1] + 3.0), (neck[0] + 3.3, neck[1] + 2.5), (neck[0] + 3.0, neck[1] + 6.0), (neck[0] + 1.0, neck[1] + 5.5)]
    pic.poly([T(q) for q in rip], SKIN, sep=True, lo=2)
    for k in range(2):
        a, b = T((neck[0] + 1.2, neck[1] + 3.8 + k * 1.3)), T((neck[0] + 2.8, neck[1] + 3.5 + k * 1.3))
        pic.line(a, b, SKIN.r[1])
    # Trouser waist.
    pic.tube([T((hip[0] - 3.2, hip[1] + 0.5)), T((hip[0] + 3.4, hip[1] + 0.2))], 2.6, 2.6, PANTS)


def _head(ctx):
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    # Lank hair behind.
    pic.poly([T((h[0] - r * 0.9, h[1] - r * 0.5)), T((h[0] + r * 0.4, h[1] - r * 1.0)), T((h[0] - r * 0.3, h[1] + r * 0.6)),
              T((h[0] - r * 1.1, h[1] + r * 0.9))], HAIR)
    n0, n1 = T(L["neck"]), T((h[0] - 0.5, h[1] + r * 0.5))
    pic.tube([n0, n1], 3.0, 3.0, SKIN)
    c = T(h)
    pic.blob(c[0], c[1], r * 0.92, r, SKIN, bias=0.0)
    # The slack jaw hanging open.
    jaw = T((h[0] + r * 0.35, h[1] + r * 0.75 + p["mouth"] * 0.8))
    pic.blob(jaw[0], jaw[1], r * 0.5, r * 0.35, SKIN, sep=True, lo=1)
    m0, m1 = T((h[0] + r * 0.2, h[1] + r * 0.45)), T((h[0] + r * 0.8, h[1] + r * 0.5))
    pic.line(m0, m1, DARK)
    if p["mouth"] > 0.3:
        m2 = T((h[0] + r * 0.5, h[1] + r * 0.62))
        pic.px(m2[0], m2[1], DARK)
    # Sunken eye with violet light; the far eye a dimmer point.
    e = T((h[0] + r * 0.45, h[1] - r * 0.15))
    pic.px(e[0], e[1], DARK)
    pic.px(e[0] + 1, e[1], DARK)
    pic.px(e[0], e[1] + 1, DARK)
    if p["eye"] > 0.5:
        pic.glow(e[0], e[1], GLOW)
    # Hair strands over the brow.
    a, b = T((h[0] - r * 0.2, h[1] - r * 0.85)), T((h[0] + r * 0.3, h[1] - r * 0.25))
    pic.line(a, b, HAIR.r[1])
    # A dark gash on the scalp.
    g = T((h[0] - r * 0.3, h[1] - r * 0.45))
    pic.px(g[0], g[1], P.H("6a2a2a"))


def _foot(ctx, ft, near):
    pic, T, L = ctx["pic"], ctx["T"], ctx["L"]
    lf = L["foot_n" if near else "foot_f"]
    toe = T((lf[0] + 2.4, lf[1] - 0.2))
    pic.tube([ft, toe], 2.6, 2.0, SKIN if near else P.far(SKIN))


SPEC = dict(leg=10.0, torso_len=11.0, head_r=5.0, arm=11.0, arm_w=2.4, leg_w=2.8, head_fwd=2.5, stride=2.6, shadow=9, sh_x=1.0, sh_y=2.0, head_up=2.5,
            skin=SKIN, leg_mat=PANTS, torso=_torso, head_draw=_head, foot=_foot, arm_swing=0.3)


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
