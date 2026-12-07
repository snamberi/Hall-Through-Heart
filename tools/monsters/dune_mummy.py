"""The dune mummy: a gaunt figure bound in sand-yellowed linen, wound in
bands that cross its body, loose strips trailing from its arms and waist,
a gold collar and two amber eyes burning in a gap of its wrappings. It
drags one foot as it walks, arms reaching. It raises both hands high and
rakes them down; struck, sand puffs from it; it dies unwinding, the bands
falling into a pile of linen and sand with the collar on top. Seen as the
world is (biped.py).
"""
import math

import monster_paint as P
from monsters import biped as B

SIZE = 96
LINEN = P.ramp("ecdeb6", "c4b088", "8e7a58")
GOLD = P.ramp("ffe680", "e0aa36", "9a6a1c")
SAND = P.ramp("e8cc8a", "c8a462", "967442")
EYE = P.H("ffb030")
GAP = P.H("2a1a10")
G = P.GROUND


def _bands(ctx, a, b, w, n, phase=0.0):
    """Bands wound round a limb or the body: darker lines across it."""
    pic = ctx["pic"]
    for k in range(n):
        t = (k + 0.5 + phase) / n
        c = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = max(1e-3, math.hypot(dx, dy))
        nx, ny = -dy / ln, dx / ln
        pic.line((c[0] - nx * w * 0.5 + dx / ln, c[1] - ny * w * 0.5 + dy / ln), (c[0] + nx * w * 0.5, c[1] + ny * w * 0.5), LINEN.r[1])


def _torso(ctx):
    pic, L, T, J = ctx["pic"], ctx["L"], ctx["T"], ctx["J"]
    hip, neck = L["hip"], L["neck"]
    pic.tube([T(hip), T(neck)], 6.6, 6.0, LINEN, bias=-0.1)
    _bands(ctx, T(hip), T(neck), 6.0, 4, 0.2)
    # A loose strip hanging from the waist, swaying.
    sway = math.sin(ctx["p"]["t"] * math.tau) * 1.5
    pic.tube([T((hip[0] - 2.5, hip[1] + 0.5)), T((hip[0] - 4.0 - sway, hip[1] + 4.5)), T((hip[0] - 5.0 - sway * 1.5, hip[1] + 7.5))], 1.8, 1.2, P.far(LINEN))
    # The gold collar.
    pic.tube([T((neck[0] - 3.0, neck[1] + 0.5)), T((neck[0] + 3.0, neck[1] + 1.0))], 2.6, 2.6, GOLD)
    pic.px(*T((neck[0] + 1.0, neck[1] + 1.6)), GOLD.r[4])


def _limbs_over(ctx):
    J = ctx["J"]
    _bands(ctx, J["hip_n"], J["knee_n"], 3.0, 2)
    _bands(ctx, J["knee_n"], J["foot_n"], 2.6, 2, 0.3)


def _head(ctx):
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    n0, n1 = T(L["neck"]), T((h[0] - 0.5, h[1] + r * 0.5))
    pic.tube([n0, n1], 3.0, 3.0, LINEN)
    c = T(h)
    pic.blob(c[0], c[1], r * 0.9, r, LINEN, bias=0.0)
    for k in range(3):
        a, b = T((h[0] - r * 0.9, h[1] - r * 0.6 + k * r * 0.6)), T((h[0] + r * 0.9, h[1] - r * 0.4 + k * r * 0.6))
        pic.line(a, b, LINEN.r[1])
    # The gap in the wrappings, two amber eyes burning.
    g0, g1 = T((h[0] + r * 0.05, h[1] - r * 0.05)), T((h[0] + r * 0.95, h[1] - r * 0.05))
    pic.line(g0, g1, GAP)
    if p["eye"] > 0.5:
        for dx in (0.35, 0.8):
            pic.glow(*T((h[0] + r * dx, h[1] - r * 0.05)), EYE)


def _near_gear(ctx):
    """Strips trailing from the near wrist, and sand puffing when struck."""
    pic, J, p = ctx["pic"], ctx["J"], ctx["p"]
    hd = J["hand_n"]
    sway = math.sin(p["t"] * math.tau + 1) * 1.5
    pic.tube([hd, (hd[0] - 2.5, hd[1] + 3 + sway), (hd[0] - 4.0, hd[1] + 5.5 + sway)], 1.6, 1.0, LINEN)
    _bands(ctx, J["sh_n"], J["el_n"], 2.6, 2)
    if p.get("puff"):
        c = J["neck"]
        for k in range(9):
            a = k * 0.7
            d = 5 + p["puff"] * 5 + (k % 3)
            pic.glow(c[0] + math.cos(a) * d, c[1] + 4 + math.sin(a) * d * 0.7, SAND.r[3 - k % 3])


def _foot(ctx, ft, near):
    pic, T, L = ctx["pic"], ctx["T"], ctx["L"]
    lf = L["foot_n" if near else "foot_f"]
    pic.tube([ft, T((lf[0] + 2.2, lf[1] - 0.2))], 2.4, 1.8, LINEN if near else P.far(LINEN))


SPEC = dict(leg=11.0, torso_len=11.0, head_r=4.6, arm=12.0, arm_w=2.2, leg_w=2.5, head_fwd=2.0, head_up=2.0, stride=2.4, shadow=9, sh_x=1.0,
            sh_y=2.2, skin=LINEN, torso=_torso, head_draw=_head, foot=_foot, over_legs=_limbs_over, near_gear=_near_gear, arm_swing=0.2,
            fall_dir=-1, lie=3.8)


def _pile(p):
    """The bands fallen into a heap of linen and sand, the collar on top."""
    pic = P.Pic()
    k = p["pile"]
    cx = 50
    pic.shadow(cx, 12, alpha=55)
    pic.blob(cx - 3, G - 1.5, 10 + k * 2, 2.5 + (1 - k) * 2, SAND, bias=0.2)
    pic.blob(cx, G - 3 - (1 - k) * 2, 7, 3.2 + (1 - k) * 2, LINEN)
    for j in range(4):
        x = cx - 6 + j * 3.5
        pic.line((x, G - 5 - (1 - k) * 3 + (j % 2)), (x + 2.5, G - 2), LINEN.r[1])
    pic.tube([(cx - 2.5, G - 6.5 - (1 - k) * 2), (cx + 3.0, G - 6.0 - (1 - k) * 2)], 2.4, 2.4, GOLD)
    for j in range(4):
        pic.tube([(cx + 6 + j, G - 1), (cx + 9 + j * 2, G - 0.5)], 1.4, 1.0, LINEN)
    return pic.finish()


def _anims():
    a = B.standard_anims()
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["t"] = k / len(frames)
    for row in ("idle", "walk"):
        for k, f in enumerate(a[row]):
            f["lean"] = 1.5
            f["hand"] = (9.5, 2.5 + (k % 2) * 0.5)
            f["far_hand"] = (10.0, 2.0)
    # Dragging one foot: the far foot barely leaves the ground.
    for k, f in enumerate(a["walk"]):
        f["walk"] = 0.7
    a["windup"] = [dict(f, hand=(4 - k * 0.6, -2 - k * 2.0), far_hand=(5 - k * 0.6, -3 - k * 2.0), lean=1.0 - k * 0.5, mouth=0) for k, f in enumerate(a["windup"])]
    a["lunge"] = [dict(f, hand=h, far_hand=(h[0] - 1, h[1] - 1.5), lean=3.0) for f, h in zip(a["lunge"], [(9, -6), (11, 2), (10, 8), (9, 7), (9, 5), (9, 3)])]
    a["hurt"] = [dict(f, puff=(1.0 - k * 0.4)) for k, f in enumerate(a["hurt"])]
    death = [dict(f, lean=1.0 + k, hand=(9, 6), far_hand=(9, 5)) for k, f in enumerate(a["death"][:4])]
    death += [B.pose(pile=v) for v in (0.0, 0.4, 0.8, 1.0)]
    a["death"] = death
    a["scratch"] = [dict(f, hand=(9.5, 2.5), far_hand=(3, -7 + (k % 2)), lean=1.5) for k, f in enumerate(a["scratch"])]
    return a


ANIMS = _anims()


def draw(p):
    if "pile" in p:
        return _pile(p)
    return B.draw(SPEC, p)
