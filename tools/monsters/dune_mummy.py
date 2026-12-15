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
LAPIS = P.ramp("6aa8e0", "2e62b0", "1a3470")
DUSTY = P.ramp("d4c296", "a89470", "6e5e44")     # the legs, stained with sand
FLESH = P.ramp("8a6648", "5e4230", "3a281c")
GAP = P.H("2a1a10")
G = P.GROUND


def _bands(ctx, a, b, w, n, phase=0.0, slant=0.6):
    """Bands wound round a limb or the body, slanting as linen does when
    it is wound: a dark seam under each band's edge, a lit lip above it."""
    pic = ctx["pic"]
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = max(1e-3, math.hypot(dx, dy))
    ux, uy = dx / ln, dy / ln
    nx, ny = -uy, ux
    for k in range(n):
        t = (k + 0.5 + phase) / n
        c = (a[0] + dx * t, a[1] + dy * t)
        s = slant * (1 if k % 2 else -1) * w * 0.5
        p0 = (c[0] - nx * w * 0.6 - ux * s, c[1] - ny * w * 0.6 - uy * s)
        p1 = (c[0] + nx * w * 0.6 + ux * s, c[1] + ny * w * 0.6 + uy * s)
        pic.line(p0, p1, LINEN.r[1])
        pic.line((p0[0] - ux, p0[1] - uy), (p1[0] - ux, p1[1] - uy), LINEN.r[4])


def _torso(ctx):
    """A gaunt, hunched body wound in crossing bands; on the chest the
    linen has torn away over dried brown flesh and two ribs. A broad gold
    collar banded with lapis lies over the shoulders; a loose strip hangs
    from the waist."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hip, neck = L["hip"], L["neck"]
    hx, hy, nx, ny = hip[0], hip[1], neck[0], neck[1]
    sway = math.sin(ctx["p"]["t"] * math.tau) * 1.5
    pic.tube([T((hx - 2.5, hy + 0.5)), T((hx - 4.0 - sway, hy + 4.5)), T((hx - 5.0 - sway * 1.5, hy + 7.5))], 1.8, 1.2, P.far(LINEN))
    body = [(hx - 3.4, hy + 1.2), (hx - 3.8, hy - 3.0), (nx - 4.4, ny + 3.0), (nx - 3.0, ny - 0.6), (nx + 1.5, ny - 0.8),
            (nx + 3.6, ny + 2.0), (nx + 3.0, ny + 5.5), (hx + 2.6, hy - 2.5), (hx + 3.2, hy + 1.2)]
    pic.form([T(q) for q in body], LINEN, bias=0.05)
    _bands(ctx, T((hx, hy)), T((nx - 0.5, ny + 2.5)), 7.0, 4, 0.1)
    # The torn place over the ribs.
    rip = [(hx - 0.6, hy - 4.6), (hx + 2.4, hy - 4.4), (hx + 2.8, hy - 1.6), (hx + 0.2, hy - 1.2), (hx - 1.0, hy - 2.6)]
    pic.form([T(q) for q in rip], FLESH, sep=False, lo=1, hi=3)
    for k in range(2):
        pic.line(T((hx - 0.2, hy - 3.8 + k * 1.3)), T((hx + 2.2, hy - 3.6 + k * 1.3)), P.H("d8ccaa"))
    # The collar: gold, a band of lapis, gold beads at its edge.
    col = [(nx - 3.6, ny - 0.4), (nx + 2.6, ny - 0.2), (nx + 3.4, ny + 1.6), (nx + 1.2, ny + 2.8), (nx - 2.2, ny + 2.6), (nx - 3.8, ny + 1.4)]
    pic.form([T(q) for q in col], GOLD, bias=0.2)
    pic.line(T((nx - 3.0, ny + 1.0)), T((nx + 2.6, ny + 1.2)), LAPIS.r[2])
    pic.line(T((nx - 3.0, ny + 0.4)), T((nx + 2.4, ny + 0.6)), LAPIS.r[3])
    for k in range(4):
        pic.px(*T((nx - 2.2 + k * 1.6, ny + 2.4 - abs(k - 1.5) * 0.3)), GOLD.r[4])


def _limbs_over(ctx):
    J = ctx["J"]
    _bands(ctx, J["hip_n"], J["knee_n"], 3.0, 2)
    _bands(ctx, J["knee_n"], J["foot_n"], 2.6, 2, 0.3)


def _head(ctx):
    """A wrapped head in profile, the bands slanting across it; one gap
    over the eyes where amber light burns; a loose end of linen flying
    from the back of the skull."""
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]

    def Q(dx, dy):
        return T((h[0] + dx * r, h[1] + dy * r))

    fl = math.sin(p["t"] * math.tau) * 0.3
    pic.tube([Q(-0.7, -0.3), Q(-1.5, 0.0 + fl), Q(-2.2, 0.5 - fl)], 1.6, 1.1, P.far(LINEN))
    pic.tube([T(L["neck"]), Q(-0.1, 0.6)], 3.0, 3.0, LINEN)
    head = [(-0.9, 0.3), (-0.85, -0.6), (-0.3, -1.0), (0.45, -0.95), (0.9, -0.5), (1.05, 0.05), (0.95, 0.6), (0.5, 0.95), (-0.2, 0.9)]
    pic.form([Q(*q) for q in head], LINEN, bias=0.15)
    for k, y in enumerate((-0.6, 0.45)):
        a, b = Q(-0.85, y + 0.25 * (1 if k else -1)), Q(1.0, y)
        pic.line(a, b, LINEN.r[1])
        pic.line((a[0], a[1] - 1), (b[0], b[1] - 1), LINEN.r[4])
    # The gap over the eyes.
    pic.line(Q(0.05, -0.12), Q(1.0, -0.12), GAP)
    pic.line(Q(0.15, 0.08), Q(0.95, 0.08), GAP)
    if p["eye"] > 0.5:
        for dx in (0.35, 0.8):
            pic.glow(*Q(dx, -0.12), EYE)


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
            sh_y=2.2, skin=LINEN, leg_mat=DUSTY, torso=_torso, head_draw=_head, foot=_foot, over_legs=_limbs_over, near_gear=_near_gear, arm_swing=0.2,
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
