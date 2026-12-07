"""The void stalker: a tall, thin hunter cut out of the night between the
stars, its body a deep starry dark with a violet rim of light along its
edges, long thin arms ending in four blade claws, legs that walk on their
toes with the hock raised, and a crescent of a head with two swept horns
and one violet eye. It sinks low, then strikes in a three-slash combo,
violet arcs trailing the claws; struck, it flickers; it dies unravelling
into motes that drift away. Seen as the world is (biped.py).
"""
import math

import numpy as np
from PIL import Image

import monster_paint as P
from monsters import biped as B

SIZE = 96
BODY = P.ramp("7a58d0", "2c2252", "140f28")
CLAW = P.ramp("e8dcff", "a894e0", "6a58a8")
EYE = P.H("f0d0ff")
VIOLET = P.H("b080ff")
STAR = P.H("ffffff")
MOTE = P.H("c8a8ff")


def _torso(ctx):
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hip, neck = L["hip"], L["neck"]
    mid = ((hip[0] + neck[0]) / 2 + 1.0, (hip[1] + neck[1]) / 2)
    pic.tube([T(hip), T(mid), T(neck)], 3.6, 5.6, BODY, bias=-0.15)


def _head(ctx):
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    # Two horns swept back like the tips of a crescent.
    for k, (dx, ln) in enumerate(((-0.4, 0.8), (0.0, 1.0))):
        b = (h[0] + r * dx, h[1] - r * 0.5)
        pts = [b, (b[0] - r * 0.3 * ln, b[1] - r * 1.2 * ln), (b[0] - r * 1.0 * ln, b[1] - r * 2.0 * ln), (b[0] - r * 1.9 * ln, b[1] - r * 2.2 * ln)]
        pic.tube([T(q) for q in pts], 2.0, 0.6, BODY if k else P.far(BODY), bias=0.2)
    # The crescent face: the horns curve up and back, the chin hooks
    # forward and down; between them the hollow where the eye burns.
    c = T(h)
    pic.blob(c[0], c[1], r * 0.8, r * 0.75, BODY, bias=0.2)
    pic.tube([T((h[0] + r * 0.2, h[1] + r * 0.3)), T((h[0] + r * 1.0, h[1] + r * 0.7)), T((h[0] + r * 1.3, h[1] + r * 0.3))], 2.2, 0.8, BODY, bias=0.2)
    e = T((h[0] + r * 0.45, h[1] - r * 0.05))
    if p["eye"] > 0.5:
        pic.glow(e[0], e[1], EYE)
        pic.glow(e[0] + 1, e[1], VIOLET)
    else:
        pic.px(e[0], e[1], VIOLET)


def _claws(ctx, near):
    pic, J, p = ctx["pic"], ctx["J"], ctx["p"]
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    a = math.atan2(hd[1] - el[1], hd[0] - el[0])
    m = CLAW if near else P.far(CLAW)
    for k in range(4):
        b = a + (k - 1.5) * 0.28
        ln = 9.0 - abs(k - 1.5) * 1.2
        mid = (hd[0] + math.cos(b) * ln * 0.55, hd[1] + math.sin(b) * ln * 0.55)
        tip = (hd[0] + math.cos(b + 0.25) * ln, hd[1] + math.sin(b + 0.25) * ln)
        pic.line(hd, mid, m.r[2], False)
        pic.line(mid, tip, m.r[3] if k % 2 else m.r[2], False)


def _near_gear_back(ctx):
    _claws(ctx, False)


def _near_gear(ctx):
    _claws(ctx, True)
    pic, J, p = ctx["pic"], ctx["J"], ctx["p"]
    arc = p.get("arc")
    if arc:
        # A violet arc where the claws have just swept.
        cx, cy, r0, a0, a1 = arc
        c = (J["sh_n"][0] + cx, J["sh_n"][1] + cy)
        for k in range(14):
            a = math.radians(a0 + (a1 - a0) * k / 13)
            for dr in (0, 1.2):
                x, y = c[0] + math.cos(a) * (r0 + dr), c[1] + math.sin(a) * (r0 + dr)
                if 0 < x < P.F - 2 and 0 < y < P.F - 2 and (k + int(dr)) % 4:
                    pic.glow(x, y, STAR if dr == 0 and k > 9 else VIOLET)


def _foot(ctx, ft, near):
    pic = ctx["pic"]
    m = CLAW if near else P.far(CLAW)
    pic.line(ft, (ft[0] + 2.5, ft[1] + 0.3), m.r[2], False)


SPEC = dict(leg=14.0, torso_len=12.0, head_r=3.8, arm=16.0, arm_w=1.6, leg_w=2.2, head_fwd=3.0, head_up=1.5, stride=3.8, shadow=10, sh_x=1.0,
            sh_y=2.0, digi=True, skin=BODY, hand_mat=BODY, arm_mat=BODY, leg_mat=BODY, torso=_torso, head_draw=_head, foot=_foot,
            near_gear=_near_gear, near_gear_back=_near_gear_back, fall_dir=-1, lie=3.0)


def _anims():
    a = B.standard_anims()
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["t"] = k / len(frames)
            f["lean"] = f.get("lean", 0) + 1.0
            f["crouch"] = f.get("crouch", 0) + 0.5
            if row in ("idle", "walk", "scratch"):
                f["hand"] = (8.0, 11.0)
                f["far_hand"] = (5.0, 12.0)
    a["windup"] = [dict(f, crouch=0.5 + k * 0.5, lean=1.5 + k * 0.3, hand=(-3 - k * 0.6, 3 - k * 0.8), far_hand=(-1 - k * 0.4, 8), stance=k * 0.4)
                   for k, f in enumerate(a["windup"])]
    a["lunge"] = [
        B.pose(t=0.0, lean=2.5, crouch=1.5, stance=2, hand=(14, 2), far_hand=(-2, 8), arc=(0, 0, 14, -80, 10)),
        B.pose(t=0.15, lean=2.5, crouch=2.0, stance=2, hand=(10, 12), far_hand=(-3, 7), arc=(0, 0, 14, -40, 60)),
        B.pose(t=0.3, lean=1.5, crouch=1.5, stance=2.5, hand=(2, 10), far_hand=(15, 0), arc=(1, 0, 14, 70, -20)),
        B.pose(t=0.45, lean=1.5, crouch=1.5, stance=2.5, hand=(0, 9), far_hand=(13, 6), arc=(1, 0, 14, 40, -50)),
        B.pose(t=0.6, lean=3.5, crouch=2.5, stance=3.0, bx=2, hand=(16, 5), far_hand=(15, 6), arc=(2, 2, 15, -15, 15)),
        B.pose(t=0.8, lean=1.5, crouch=1.0, stance=1.0, hand=(6, 11), far_hand=(3, 12)),
    ]
    death = [dict(a["death"][0], eye=0.0)]
    for k in range(1, 8):
        death.append(B.pose(kneel=min(1.0, k / 2), eye=0.0, lean=2.0, hand=(6, 12), far_hand=(3, 12), unravel=max(0.0, (k - 2) / 5)))
    a["death"] = death
    for f in a["hurt"][:2]:
        f["flicker"] = 1
    return a


ANIMS = _anims()


def _stars(img, seed):
    """Speckle the darkest body pixels with stars so it looks cut from
    the night sky."""
    a = np.array(img)
    dark = np.all(a[..., :3] == np.array(BODY.r[2][:3]), axis=-1) & (a[..., 3] == 255)
    ys, xs = np.nonzero(dark)
    for y, x in zip(ys, xs):
        h = (x * 73 + y * 151 + seed) % 23
        if h == 0:
            a[y, x, :3] = STAR[:3]
        elif h in (7, 14):
            a[y, x, :3] = MOTE[:3]
    return Image.fromarray(a, "RGBA")


def draw(p):
    img = _stars(B.draw(SPEC, p), 0)
    if p.get("flicker"):
        # A glitch: a few bands of it slip a pixel sideways.
        a = np.array(img)
        for y0 in range(30, 72, 9):
            a[y0:y0 + 2] = np.roll(a[y0:y0 + 2], 1, axis=1)
        img = Image.fromarray(a, "RGBA")
    u = p.get("unravel", 0)
    if u:
        a = np.array(img)
        h, w = a.shape[:2]
        rng = np.random.default_rng(7)
        # It comes apart from the top down: the higher a pixel, the sooner it goes.
        ys = np.arange(h)[:, None] / h
        gone = rng.random((h, w)) < np.clip(u * 1.6 - ys * 0.9 + 0.2, 0, 1)
        a[gone] = 0
        img = Image.fromarray(a, "RGBA")
        pic = P.Pic()
        r2 = np.random.default_rng(int(u * 10))
        for k in range(int(4 + u * 10)):
            x = 44 + r2.uniform(-10, 10)
            y = P.GROUND - 10 - r2.uniform(0, 22) - u * 8
            pic.glow(x, y, STAR if k % 3 == 0 else MOTE)
        motes = pic.finish()
        img = Image.alpha_composite(img, motes)
    return img
