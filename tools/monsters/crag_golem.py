"""The crag golem: a hillside that got up. Built like a great ape of
stone: a huge hump of shoulder rising above a small head set low and
forward, a deep chest split into plates with a crystal heart burning amber
through the cracks, long arms thickening into fists like boulders, short
pillar legs. Grass and a fern grow on the hump. Under a heavy brow two
amber eyes burn; a glowing crack is its mouth.

It raises both fists high and slams them down, cracking the ground;
struck, chips fly; it dies coming apart, its stones tumbling into a heap
with its head on top and the light going out of its eyes and heart.
Seen as the world is (biped.py), as big as a monster may be: one tile.
"""
import math

import numpy as np

import monster_paint as P
from monsters import biped as B

SIZE = 128
G = P.GROUND
STONE = P.ramp("c4baa6", "8a8070", "4e4840")      # the lit stone of the body
DEEP = P.ramp("a49a88", "6e665a", "3c3832")       # legs, far limbs, shaded plates
MOSS = P.ramp("b4cc68", "6e8e36", "3a5420")
GLOW = P.H("ffc85a")
GLOW2 = P.H("ff8a2a")
HOT = P.H("fff2c0")
DIM = P.H("6a4a2a")
CHIP = P.H("9a907e")
RECESS = P.H("2a2420")


def _lit(p):
    return p.get("light", 1.0)


def _glow(p, bright=True):
    l = _lit(p)
    if l > 0.6:
        return GLOW if bright else GLOW2
    return GLOW2 if l > 0.2 else DIM


def _torso(ctx):
    """One great mass: the rump low, the back rising into a hump of
    shoulder higher than the head, the chest pushed forward and split into
    plates, the crystal heart burning through the split."""
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    hx, hy = L["hip"]
    nx, ny = L["neck"]
    body = [(hx - 6.0, hy + 1.5), (hx - 8.0, hy - 5.0), (nx - 9.5, ny + 1.5), (nx - 8.0, ny - 4.0), (nx - 5.0, ny - 6.5),
            (nx - 3.0, ny - 5.8), (nx - 0.5, ny - 7.5), (nx + 3.0, ny - 5.5), (nx + 6.5, ny + 0.5), (nx + 7.0, ny + 7.0),
            (hx + 5.0, hy - 3.0), (hx + 3.5, hy + 2.0)]
    bm = pic.form([T(q) for q in body], STONE, bias=0.1)
    # Moss: a cap along the top of the back and hump, two pixels deep,
    # its lower edge ragged.
    cv = pic.cv
    ys_top = np.where(bm.any(axis=0), np.argmax(bm, axis=0), cv.h)
    x_lo, x_hi = T((nx - 8.5, ny))[0], T((nx + 2.5, ny))[0]
    for x in range(int(min(x_lo, x_hi)), int(max(x_lo, x_hi)) + 1):
        y = ys_top[x]
        if y >= cv.h:
            continue
        depth = 2 + (x * 7 % 3 == 0)
        for d in range(depth):
            if bm[y + d, x]:
                cv.rgba[y + d, x] = MOSS.r[3 if d == 0 else 2 if d == 1 else 1]
    # The plates: two fissures, from the hump down over the chest, and
    # across the belly. The heart sits where they meet.
    c = (nx + 3.0, ny + 4.0)
    fis = [[(nx - 2.0, ny - 7.5), (nx + 0.5, ny + 0.5), c], [c, (nx + 6.5, ny + 2.0)], [c, (hx + 1.0, hy - 4.0), (hx - 5.0, hy - 3.0)]]
    for f in fis:
        pic.crease([T(q) for q in f], STONE, 0)
    # The lower body a plate deeper in shade.
    belly = [(hx - 6.0, hy + 1.5), (hx - 7.0, hy - 3.0), (hx + 1.0, hy - 4.0), (hx + 5.0, hy - 3.0), (hx + 3.5, hy + 2.0)]
    m = P.polym(pic.cv, P._BP.spline([T(q) for q in belly])) & (pic.cv.rgba[..., 3] >= 200)
    pic.cv.rgba[m & (pic.cv.rgba[..., 0] > DEEP.r[3][0])] = DEEP.r[3]
    # The crystal heart: a burning shard in the split, its light spilling
    # along the cracks.
    hc = T(c)
    if _lit(p) > 0.05:
        pic.line(T(P.lerp2(c, fis[0][1], 0.6)), hc, _glow(p, False))
        pic.line(hc, T(P.lerp2(c, (nx + 6.5, ny + 2.0), 0.7)), _glow(p, False))
        for dx, dy, col in ((0, -2, _glow(p)), (-1, -1, _glow(p)), (0, -1, _glow(p)), (1, -1, _glow(p, False)), (-1, 0, _glow(p)),
                            (1, 0, _glow(p, False)), (-1, 1, _glow(p, False)), (0, 1, _glow(p, False)), (1, 1, _glow(p, False)),
                            (0, 2, _glow(p, False)), (0, 0, HOT if _lit(p) > 0.6 else _glow(p))):
            pic.glow(hc[0] + dx, hc[1] + dy, col)
    else:
        pic.px(hc[0], hc[1], DIM)


def _head(ctx):
    """A small head set low before the hump: a block of stone with a heavy
    brow overhanging a dark recess where two amber eyes burn, a slab of jaw
    under it with a glowing crack for a mouth."""
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    h = L["head"]

    def Q(dx, dy):
        return T((h[0] + dx, h[1] + dy))

    pic.form([Q(-3.5, -2.0), Q(-1.5, -3.8), Q(2.5, -3.6), Q(4.4, -1.5), Q(4.2, 2.2), Q(2.0, 3.6), Q(-2.5, 3.4), Q(-3.8, 1.0)], STONE, bias=0.15)
    # The recess under the brow, and the brow's lit ledge over it.
    pic.line(Q(0.0, -0.6), Q(4.0, -0.6), RECESS)
    pic.line(Q(0.5, 0.4), Q(3.6, 0.4), RECESS)
    pic.line(Q(-0.5, -1.8), Q(4.0, -1.8), STONE.r[4])
    if p["eye"] > 0.5 and _lit(p) > 0.3:
        pic.glow(*Q(1.2, -0.6), _glow(p))
        pic.glow(*Q(3.2, -0.6), _glow(p))
        pic.glow(*Q(1.2, 0.4), _glow(p, False))
        pic.glow(*Q(3.2, 0.4), _glow(p, False))
    # The jaw slab and its glowing crack.
    pic.line(Q(0.5, 2.0), Q(4.0, 1.8), _glow(p, False) if _lit(p) > 0.3 else RECESS)
    pic.px(*Q(-1.5, 1.0), STONE.r[1])


def _shoulder(ctx, near):
    pic, J = ctx["pic"], ctx["J"]
    s = J["sh_n"] if near else J["sh_f"]
    m = STONE if near else DEEP
    pic.form([(s[0] - 3.8, s[1] + 1.5), (s[0] - 3.0, s[1] - 3.0), (s[0] + 1.5, s[1] - 4.0), (s[0] + 4.5, s[1] - 1.0),
              (s[0] + 3.5, s[1] + 3.0), (s[0] - 0.5, s[1] + 3.8)], m, bias=0.25)


def _arm(ctx, near, sh, el, hd):
    """The upper arm a column of stone; the forearm thickening toward the
    fist, like an ape's."""
    pic = ctx["pic"]
    m = STONE if near else DEEP
    up = P.lerp2(sh, el, 0.5)
    fo = P.lerp2(el, hd, 0.6)
    pic.limb([(sh[0], sh[1], 2.6, 2.6), (up[0], up[1], 2.3, 2.3), (el[0], el[1], 2.2, 2.4)], m, bias=0.1)
    pic.limb([(el[0], el[1], 2.3, 2.5), (fo[0], fo[1], 2.9, 3.0), (hd[0], hd[1], 3.0, 3.0)], m, bias=0.1)
    pic.line(P.lerp2(el, hd, 0.35), P.lerp2(el, hd, 0.55), m.r[1])


def _fist(ctx, near):
    """A fist like a boulder: four knuckles across its front, lit on top."""
    pic, J = ctx["pic"], ctx["J"]
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    m = STONE if near else DEEP
    d = (hd[0] - el[0], hd[1] - el[1])
    n = math.hypot(*d) or 1.0
    ux, uy = d[0] / n, d[1] / n
    c = (hd[0] + ux * 1.5, hd[1] + uy * 1.5)
    ang = math.atan2(uy, ux)

    def R(a, b):
        return (c[0] + a * math.cos(ang) - b * math.sin(ang), c[1] + a * math.sin(ang) + b * math.cos(ang))

    pic.form([R(-3.0, -3.8), R(1.5, -4.2), R(4.2, -2.6), R(4.6, 1.0), R(3.6, 3.8), R(-1.0, 4.2), R(-3.6, 2.0)], m, bias=0.2)
    for k in range(3):
        a, b = R(2.4, -2.0 + k * 1.9), R(4.2, -2.0 + k * 1.9)
        pic.line(a, b, m.r[1])


def _leg(ctx, near, hp, kn, ft):
    pic = ctx["pic"]
    m = DEEP if near else P.far(DEEP)
    pic.limb([(hp[0], hp[1], 3.6, 3.8), (kn[0], kn[1], 3.2, 3.4), (ft[0], ft[1] - 1.0, 3.0, 3.0)], m, bias=0.05)


def _foot(ctx, ft, near):
    pic = ctx["pic"]
    m = DEEP if near else P.far(DEEP)
    pic.form([(ft[0] - 3.5, ft[1] - 2.5), (ft[0] + 2.0, ft[1] - 3.0), (ft[0] + 5.0, ft[1] - 1.0), (ft[0] + 5.0, ft[1] + 0.4),
              (ft[0] - 3.8, ft[1] + 0.4)], m, bias=0.1)
    for dx in (2.5, 4.0):
        pic.px(ft[0] + dx, ft[1] - 1.0, m.r[1])


def _far_gear(ctx):
    _shoulder(ctx, False)


def _behind(ctx):
    pass


def _over_legs(ctx):
    _shoulder(ctx, True)


def _near_gear_back(ctx):
    _fist(ctx, False)


def _near_gear(ctx):
    _fist(ctx, True)
    p = ctx["p"]
    pic, J = ctx["pic"], ctx["J"]
    if p.get("crack"):
        x0 = J["hand_n"][0]
        k = p["crack"]
        for j in range(6):
            a = math.radians(200 + j * 28)
            r = 4 + k * 8
            pic.glow(x0 + math.cos(a) * r, G - 2 + math.sin(a) * r * 0.5 - k * 2, CHIP if j % 2 else STONE.r[3])
        pic.line((x0 - 6, G - 0.5), (x0 + 7, G - 0.5), DEEP.r[0])
    if p.get("chips"):
        n = J["neck"]
        for j in range(5):
            pic.glow(n[0] + 7 + j * 1.6, n[1] + 2 - j * 1.5 + (j % 2) * 2, CHIP)


SPEC = dict(leg=11.0, torso_len=15.0, head_r=3.2, arm=19.0, arm_w=5.0, leg_w=6.0, head_fwd=6.0, head_up=-3.0, stride=2.4, shadow=16, sh_x=3.0,
            sh_y=0.0, skin=STONE, hand_mat=STONE, arm_mat=STONE, leg_mat=DEEP, torso=_torso, head_draw=_head, foot=_foot,
            arm_draw=_arm, leg_draw=_leg, behind=_behind, over_legs=_over_legs, far_gear=_far_gear, near_gear_back=_near_gear_back, near_gear=_near_gear,
            fall_dir=-1, lie=6.0)


def _heap(p):
    """Come apart: its stones tumbled into a heap, the mossy hump on top
    and its head rolled to the front, the light dying in eyes and heart."""
    pic = P.Pic()
    k = p["heap"]
    pic.shadow(46, 17, alpha=72)
    stones = [(-12, 2.8, 4.4, DEEP), (-5, 3.6, 5.4, STONE), (3, 3.4, 5.6, STONE), (10, 2.6, 4.2, DEEP), (-3, 8.4, 5.0, STONE),
              (13, 2.0, 3.2, STONE), (-16, 1.6, 2.6, DEEP)]
    for j, (dx, h, r, m) in enumerate(stones):
        fall = min(1.0, k * 1.6 - j * 0.06)
        y = G - h - (1 - max(0.0, fall)) * (10 + j * 2)
        x = 46 + dx * (0.7 + 0.3 * max(0.0, fall))
        pic.rock(x, y, r, r * 0.8, m, seed=50 + j, n=7, angle=fall * (j - 3) * 0.2)
    top = (46 - 3, G - 8.4 - (1 - min(1.0, k * 1.6)) * 18)
    pic.form([(top[0] - 4, top[1] - 1.5), (top[0] - 1, top[1] - 4.5), (top[0] + 3, top[1] - 3.5), (top[0] + 2, top[1] - 1.0)], MOSS, sep=False)
    # The head, rolled to the front of the heap.
    fall = min(1.0, k * 1.4)
    hx, hy = 46 + 9 + fall * 4, G - 3.5 - (1 - fall) * 16
    pic.form([(hx - 3.5, hy - 1.5), (hx - 1.0, hy - 3.6), (hx + 3.0, hy - 3.0), (hx + 4.0, hy + 0.5), (hx + 2.0, hy + 3.4), (hx - 3.0, hy + 3.0)],
             STONE, bias=0.15)
    pic.line((hx, hy - 0.5), (hx + 3.5, hy - 0.5), RECESS)
    light = max(0.0, 1 - k * 1.2)
    if light > 0.05:
        col = GLOW if light > 0.5 else GLOW2 if light > 0.2 else DIM
        pic.glow(hx + 0.8, hy - 0.5, col)
        pic.glow(hx + 2.8, hy - 0.5, col)
        pic.glow(46, G - 6, col)
    return pic.finish()


def _anims():
    a = B.standard_anims()
    big = 1.5
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["t"] = k / len(frames)
            f["hand"] = (f["hand"][0] * big, f["hand"][1] * big)
            f["far_hand"] = (f["far_hand"][0] * big, f["far_hand"][1] * big)
            if row in ("idle", "walk", "rest", "scratch"):
                f["hand"] = (6.0, 13.0)
                f["far_hand"] = (3.0, 13.5)
    # Both fists raised high, then brought down together.
    a["windup"] = [B.pose(t=k / 6, lean=-k * 0.4, crouch=k * 0.3, hand=(4 - k * 1.4, 10 - k * 4.2), far_hand=(1 - k * 1.4, 10 - k * 4.2)) for k in range(6)]
    a["lunge"] = [B.pose(lean=1.5, hand=(10, -6), far_hand=(7, -6)), B.pose(lean=3.0, crouch=2, hand=(14, 12), far_hand=(11, 12), crack=0.3, bx=1),
                  B.pose(lean=3.0, crouch=2.5, hand=(14, 14), far_hand=(11, 14), crack=0.7, bx=1), B.pose(lean=2.5, crouch=2, hand=(13, 13), far_hand=(10, 13),
                  crack=1.0, bx=1), B.pose(lean=1.5, crouch=1, hand=(9, 12), far_hand=(6, 12.5)), B.pose(hand=(6, 13), far_hand=(3, 13.5))]
    for k, f in enumerate(a["hurt"]):
        f["chips"] = 1 if k < 2 else 0
    a["death"] = [B.pose(lean=-2, eye=0.0, hand=(-2, 8), far_hand=(-4, 8), chips=1, light=0.8),
                  B.pose(crouch=3, eye=0.0, hand=(4, 12), far_hand=(1, 12), light=0.6), B.pose(heap=0.15), B.pose(heap=0.35),
                  B.pose(heap=0.55), B.pose(heap=0.75), B.pose(heap=1.0), B.pose(heap=1.0)]
    return a


ANIMS = _anims()


def draw(p):
    if "heap" in p:
        return P.pad(_heap(p), SIZE)
    return P.pad(B.draw(SPEC, p), SIZE)
