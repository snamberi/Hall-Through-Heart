"""The treant: an old tree that has pulled its roots from the ground and
walks on them. A thick trunk of furrowed bark, a split in it like a mouth,
a hollow knot above where two green lights burn for eyes, two branch-arms
knotted at the elbow with twiggy fingers, and a crown of leaves with moss
and a bird's nest. It raises its arms and brings them crashing down while
roots burst from the ground before it; struck, bark and leaves fly; it
dies falling, becoming a log in a drift of leaves. Seen as the world is
(biped.py), as big as a monster may be: one tile.
"""
import math

import monster_paint as P
from monsters import biped as B

SIZE = 128
G = P.GROUND
BARK = P.ramp("a08060", "6a4c34", "3a281a")
LEAF = P.ramp("9cba4c", "5a7c2e", "2c4618")
MOSS = P.ramp("b0cc70", "7a9a40", "46602a")
NEST = P.ramp("c09a62", "86643c", "4e3820")
EYE = P.H("c8ff7a")
HOLLOW = P.H("24160c")
CHIP = P.H("8a6a48")


def _crown(pic, c, sway, k=1.0):
    """The crown: a cluster of leafy lobes, lit on the upper left."""
    lobes = [(-7, 1, 5.0, 4.0), (7, 1, 5.0, 4.0), (-4, -4, 5.5, 4.4), (4, -4.5, 5.5, 4.4), (0, -7, 5.0, 3.6), (0, 0, 6.5, 4.6)]
    for j, (dx, dy, rx, ry) in enumerate(lobes):
        pic.blob(c[0] + dx * k + sway * (1 if dy < -3 else 0.5), c[1] + dy * k, rx * k, ry * k, LEAF, bias=0.25, sep=j < 2)
    # Leaf clumps catching the light, moss, and the nest on the near side.
    for dx, dy in ((-5, -6), (-1, -9), (3, -7), (-8, -1), (5, -2)):
        pic.px(c[0] + dx * k + sway, c[1] + dy * k, LEAF.r[4])
        pic.px(c[0] + dx * k + sway + 1, c[1] + dy * k + 1, LEAF.r[3])
    for dx, dy in ((-3, 3), (2, 2), (6, 3)):
        pic.px(c[0] + dx * k, c[1] + dy * k, LEAF.r[0])
    n = (c[0] + 6 * k + sway * 0.5, c[1] - 3 * k)
    pic.blob(n[0], n[1], 2.4, 1.2, NEST, sep=False, lo=1)
    pic.px(n[0] - 0.5, n[1] - 1, P.H("dfe8f0"))
    pic.px(n[0] + 0.8, n[1] - 1, P.H("c4d4e0"))


def _torso(ctx):
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    hip, neck = L["hip"], L["neck"]
    # The trunk: thick, widening to the roots, furrowed.
    top = (neck[0], neck[1] - 3)
    pic.tube([T((hip[0], hip[1] + 2)), T(top)], 9.5, 7.0, BARK, bias=0.15)
    for k, dx in enumerate((-4, -1, 3)):
        a = T((P.lerp(hip[0], top[0], 0.1) + dx, hip[1] - 1))
        b = T((P.lerp(hip[0], top[0], 0.85) + dx * 0.7, P.lerp(hip[1], top[1], 0.85)))
        pic.line(a, b, BARK.r[0])
        pic.line((a[0] - 1, a[1] - 2), (b[0] - 1, b[1] + 3), BARK.r[3] if k == 0 else BARK.r[2])
    # Moss on the shaded side.
    m = T((hip[0] - 5, (hip[1] + top[1]) / 2 + 2))
    pic.blob(m[0], m[1], 1.6, 3.0, MOSS, sep=False, lo=1)


def _head(ctx):
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    neck, hip = L["neck"], L["hip"]
    # The crown above the trunk.
    _crown(pic, T((neck[0] - 1, neck[1] - 9)), p.get("sway", 0.0))
    # The face on the trunk: a hollow knot with two lights, and the mouth split.
    f = T((neck[0] + 2.5, neck[1] + 1.5))
    pic.blob(f[0], f[1], 3.0, 1.5, P.ramp("4a3420", "2c1e12", "180e08"), sep=False, lo=0, hi=1)
    if p["eye"] > 0.5:
        pic.glow(f[0] - 1, f[1], EYE)
        pic.glow(f[0] + 1.5, f[1], EYE)
    else:
        pic.px(f[0] - 1, f[1], HOLLOW)
        pic.px(f[0] + 1.5, f[1], HOLLOW)
    m = p["mouth"]
    mo = T((neck[0] + 2.5, P.lerp(neck[1], hip[1], 0.35)))
    pic.line((mo[0] - 2, mo[1]), (mo[0] + 2, mo[1] + 0.5), HOLLOW)
    if m > 0.5:
        pic.line((mo[0] - 1.5, mo[1] + 1), (mo[0] + 1.5, mo[1] + 1.5), HOLLOW)


def _twigs(ctx, near):
    pic, J = ctx["pic"], ctx["J"]
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    m = BARK if near else P.far(BARK)
    pic.blob(el[0], el[1], 2.4, 2.2, m, bias=0.2)
    d = (hd[0] - el[0], hd[1] - el[1])
    n = math.hypot(*d) or 1
    d = (d[0] / n, d[1] / n)
    for a in (-40, 0, 40):
        r = math.radians(a)
        v = (d[0] * math.cos(r) - d[1] * math.sin(r), d[0] * math.sin(r) + d[1] * math.cos(r))
        pic.line(hd, (hd[0] + v[0] * 3.5, hd[1] + v[1] * 3.5), m.r[1], False)
    if near:
        pic.px(el[0] - 1, el[1] - 2.5, LEAF.r[3], False)
        pic.px(el[0], el[1] - 2.5, LEAF.r[2], False)


def _near_gear_back(ctx):
    _twigs(ctx, False)


def _near_gear(ctx):
    _twigs(ctx, True)
    pic, J, p = ctx["pic"], ctx["J"], ctx["p"]
    if p.get("roots"):
        # Roots bursting from the ground before it.
        k = p["roots"]
        x0 = J["hand_n"][0] + 3
        for j, (dx, h) in enumerate(((0, 7), (5, 10), (10, 6))):
            hh = h * k
            if hh < 1:
                continue
            pic.tube([(x0 + dx, G), (x0 + dx + 1, G - hh * 0.6), (x0 + dx - 0.5, G - hh)], 2.2, 0.8, BARK, bias=0.2)
            pic.glow(x0 + dx - 2, G - 1, CHIP)
            pic.glow(x0 + dx + 2, G - 2 - j, CHIP)
    if p.get("fly"):
        # Bark and leaves knocked loose.
        n = J["neck"]
        for j in range(5):
            c = LEAF.r[3] if j % 2 else CHIP
            pic.glow(n[0] + 8 + j * 1.8 * p["fly"], n[1] - 4 + j * 1.6 - (j % 2) * 3, c)


def _foot(ctx, ft, near):
    """Root-feet: a spread of roots gripping the ground."""
    pic = ctx["pic"]
    m = BARK if near else P.far(BARK)
    pic.blob(ft[0] + 0.5, ft[1] - 1.2, 3.0, 1.6, m, bias=0.1)
    pic.line((ft[0] + 2, ft[1] - 0.5), (ft[0] + 5, ft[1]), m.r[1], False)
    pic.line((ft[0] - 1.5, ft[1] - 0.5), (ft[0] - 4, ft[1]), m.r[1], False)


SPEC = dict(leg=8.0, torso_len=15.0, head_r=3.0, arm=16.0, arm_w=3.0, leg_w=5.0, head_fwd=0.0, head_up=-6.0, stride=2.0, shadow=15, sh_x=1.0,
            sh_y=2.0, skin=BARK, hand_mat=BARK, arm_mat=BARK, leg_mat=BARK, torso=_torso, head_draw=_head, foot=_foot,
            near_gear_back=_near_gear_back, near_gear=_near_gear, fall_dir=-1, lie=6.0)


def _log(p):
    """Fallen: a log on its side in a drift of leaves, the eyes gone dark."""
    pic = P.Pic()
    k = p["log"]
    pic.shadow(46, 18, alpha=66)
    pic.tube([(30, G - 4), (50, G - 4.5)], 4.6, 4.4, BARK, bias=0.2)
    pic.blob(30, G - 4, 2.4, 4.4, P.ramp("c8a678", "a08060", "6a4c34"), sep=False, lo=2)
    pic.px(30, G - 4, BARK.r[1])
    pic.line((35, G - 6), (47, G - 6.5), BARK.r[0])
    pic.line((36, G - 3), (46, G - 3.5), BARK.r[1])
    pic.blob(40, G - 6.5, 2.0, 1.2, P.ramp("4a3420", "2c1e12", "180e08"), sep=False, lo=0, hi=1)
    _crown(pic, (56, G - 6), 0.0, 0.6)
    for j in range(8):
        x = 27 + j * 4 + (j % 3)
        y = G - 1 - (j % 2) - (1 - k) * (6 + j % 4) * 2
        pic.blob(x, y, 1.6, 0.9, LEAF, sep=False, lo=1 + j % 3)
    pic.blob(40, G - 9, 2.4, 1.0, MOSS, sep=False, lo=2)
    return pic.finish()


def _anims():
    a = B.standard_anims()
    big = 1.4
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["t"] = k / len(frames)
            f["hand"] = (f["hand"][0] * big, f["hand"][1] * big)
            f["far_hand"] = (f["far_hand"][0] * big, f["far_hand"][1] * big)
            f["sway"] = math.sin(k / len(frames) * math.tau) * 0.8
            if row in ("idle", "walk", "rest", "scratch"):
                f["hand"] = (6.0 + f["sway"], 11.0)
                f["far_hand"] = (2.0, 12.0)
    a["windup"] = [B.pose(t=k / 6, lean=-k * 0.5, hand=(4 - k * 1.4, 9 - k * 4.4), far_hand=(1 - k * 1.2, 9 - k * 4.0), mouth=k / 5, sway=-k * 0.3)
                   for k in range(6)]
    a["lunge"] = [B.pose(lean=1, hand=(8, -9), far_hand=(5, -8), mouth=1, sway=-1), B.pose(lean=3, crouch=1, hand=(13, 8), far_hand=(10, 9), mouth=1, bx=1),
                  B.pose(lean=3.5, crouch=1.5, hand=(14, 11), far_hand=(11, 12), roots=0.5, mouth=1, bx=1),
                  B.pose(lean=3.5, crouch=1.5, hand=(14, 11), far_hand=(11, 12), roots=1.0, bx=1),
                  B.pose(lean=2, crouch=1, hand=(10, 11), far_hand=(6, 12), roots=0.6), B.pose(hand=(6, 11), far_hand=(2, 12), roots=0.2)]
    for k, f in enumerate(a["hurt"]):
        f["fly"] = (1.0, 0.6, 0.0)[k]
    a["death"] = [B.pose(lean=-2, eye=0.0, mouth=1, fly=1.0, hand=(-2, 6), far_hand=(-4, 6)), B.pose(fall=0.2, eye=0.0, mouth=1, hand=(2, 10)),
                  B.pose(fall=0.45, eye=0.0, hand=(4, 10)), B.pose(fall=0.75, eye=0.0, hand=(6, 9)), B.pose(log=0.4), B.pose(log=0.7),
                  B.pose(log=1.0), B.pose(log=1.0)]
    return a


ANIMS = _anims()


def draw(p):
    if "log" in p:
        return P.pad(_log(p), SIZE)
    return P.pad(B.draw(SPEC, p), SIZE)
