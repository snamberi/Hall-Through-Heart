"""The spore shambler: a lumbering walker grown out of fungus. A great domed
cap spotted pale is its head, frilled gills beneath it glowing faintly
with two dim eyes in their dark; its body is knotted pale stalks wrapped in
shelf fungi; thick arms end in root-like fingers; its feet trail threads
into the ground. It squeezes its cap down and bursts out a cloud of
spores; struck, spores puff from it; it dies slumping into a mound that
sprouts a crop of small mushrooms. Seen as the world is (biped.py).
"""
import math

import monster_paint as P
from monsters import biped as B

SIZE = 96
G = P.GROUND
STALK = P.ramp("ece0c8", "bca88a", "7a6650")
CAP = P.ramp("d0705a", "9a4438", "5e2628")
SPOT = P.H("f4e8d4")
SHELF = P.ramp("d8a868", "a07440", "604424")
GILL = P.ramp("e8f0c0", "a8b880", "6a7450")
GLOW = P.H("d8ffb0")
EYE = P.H("f0ffc0")
SPORE = P.H("e8f0a0")
SPORE2 = P.H("b8c868")
THREAD = P.H("d8ccb0")
ROOT = P.ramp("b89c78", "7e6448", "4a3a2c")


def _torso(ctx):
    """A thick stalk for a body, swelling at the belly and knotted, a
    gaping maw in it; shelf fungi growing out of its sides in brackets."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hx, hy = L["hip"]
    nx, ny = L["neck"]
    pts = [(hx - 3.2, hy + 1.2), (hx - 3.8, hy - 3.0), (nx - 3.2, ny + 2.0), (nx - 2.0, ny - 0.4), (nx + 2.4, ny - 0.2),
           (nx + 3.4, ny + 2.4), (hx + 4.0, hy - 3.6), (hx + 3.6, hy + 1.2)]
    pic.form([T(q) for q in pts], STALK, bias=0.1)
    # Fibres running up the stalk.
    for dx in (-1.6, 1.2):
        pic.crease([T((hx + dx, hy)), T((nx + dx * 0.8 + 0.4, (hy + ny) / 2)), T((nx + dx * 0.7, ny + 1))], STALK, 1)
    # The maw: a dark ragged split under the cap.
    m0, m1 = T((nx + 0.8, ny + 2.6)), T((nx + 3.0, ny + 3.2))
    pic.line(m0, m1, P.H("2a2018"))
    pic.line((m0[0] + 0.5, m0[1] + 1), (m1[0] - 0.5, m1[1] + 1), P.H("4a3a28"))
    # Shelf fungi: half-moon brackets with a pale rim.
    for f, dx, w in ((0.2, 3.4, 3.6), (0.55, -3.6, 3.0), (0.75, 3.2, 2.6)):
        q = T(P.lerp2((hx, hy), (nx, ny), f))
        sgn = 1 if dx > 0 else -1
        br = [(q[0] + dx * 0.5, q[1] - 1.2), (q[0] + dx + sgn * w * 0.5, q[1] - 0.8), (q[0] + dx + sgn * w * 0.6, q[1] + 0.6),
              (q[0] + dx * 0.5, q[1] + 1.0)]
        pic.form(br, SHELF, bias=0.2)
        pic.line((q[0] + dx * 0.6, q[1] - 1.0), (q[0] + dx + sgn * w * 0.45, q[1] - 0.6), SHELF.r[4])


def _head(ctx):
    """A great domed cap with a wavy rim curled under, big pale spots; under
    its front the frilled gills, dark, with two eyes glowing in them."""
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h = L["head"]
    sq = p.get("squeeze", 0.0)
    c = T((h[0] + 1.0, h[1] + 2.5))
    w, ht = 8.5 * (1 + sq * 0.12), 7.5 * (1 - sq * 0.25)
    gills = [(c[0] - w * 0.6, c[1] - 0.2), (c[0] + w * 0.9, c[1] - 0.4), (c[0] + w * 0.7, c[1] + 2.4), (c[0] - w * 0.3, c[1] + 2.6)]
    pic.form(gills, GILL, sep=False, lo=1, hi=2)
    for k in range(-3, 6):
        pic.line((c[0] + k * 1.5, c[1] + 0.2), (c[0] + k * 1.5 + 0.6, c[1] + 2.4), GILL.r[0])
    if p["eye"] > 0.5:
        for ex in (3.0, 5.6):
            pic.glow(c[0] + ex, c[1] + 1.2, EYE)
            pic.glow(c[0] + ex + 1, c[1] + 1.2, GLOW)
            pic.glow(c[0] + ex, c[1] + 2.2, GLOW)
    else:
        pic.px(c[0] + 3.0, c[1] + 1.6, GILL.r[2])
        pic.px(c[0] + 5.6, c[1] + 1.6, GILL.r[2])
    cap = [(c[0] - w, c[1] + 0.6), (c[0] - w * 0.95, c[1] - ht * 0.45), (c[0] - w * 0.55, c[1] - ht * 0.9), (c[0], c[1] - ht * 1.02),
           (c[0] + w * 0.55, c[1] - ht * 0.9), (c[0] + w * 0.98, c[1] - ht * 0.4), (c[0] + w * 1.05, c[1] + 0.4), (c[0] + w * 0.6, c[1] - 0.2),
           (c[0] + w * 0.3, c[1] + 0.5), (c[0] - w * 0.1, c[1] - 0.2), (c[0] - w * 0.5, c[1] + 0.6)]
    pic.form(cap, CAP, bias=0.15)
    pic.line((c[0] - w + 1, c[1] - 0.2), (c[0] + w - 1, c[1] - 0.6), CAP.r[1])
    for dx, dy, r in ((-4.8, -3.0, 2), (-0.5, -5.2, 2), (3.8, -3.6, 2), (6.4, -1.4, 1), (1.6, -2.0, 1), (-6.8, -0.8, 1), (-2.6, -1.4, 1)):
        x, y = c[0] + dx * (1 + sq * 0.1), c[1] + dy * (1 - sq * 0.25)
        pic.px(x, y, SPOT)
        if r > 1:
            pic.px(x + 1, y, SPOT)
            pic.px(x, y - 1, SPOT)
            pic.px(x + 1, y - 1, SPOT)
            pic.px(x + 1, y + 1, CAP.r[1])
    if p.get("puff"):
        _cloud(pic, c[0] + 2, c[1] - 2, p["puff"], p["t"])


def _cloud(pic, x, y, k, t):
    """Spores bursting out from under the cap and spreading."""
    for j in range(int(10 + k * 16)):
        a = j * 2.39996 + t
        r = 3 + k * 16 * ((j * 37) % 11) / 11
        px, py = x + math.cos(a) * r * 1.2, y + 4 + math.sin(a) * r * 0.75
        if 1 < px < P.F - 2 and 1 < py < P.F - 2:
            pic.glow(px, py, SPORE if j % 3 else SPORE2)


def _root_hand(ctx, near):
    pic, J = ctx["pic"], ctx["J"]
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    a = math.atan2(hd[1] - el[1], hd[0] - el[0])
    m = ROOT if near else P.far(ROOT)
    for k in range(3):
        b = a + (k - 1) * 0.5
        mid = (hd[0] + math.cos(b) * 2.2, hd[1] + math.sin(b) * 2.2)
        tip = (mid[0] + math.cos(b + 0.4) * 1.8, mid[1] + math.sin(b + 0.4) * 1.8)
        pic.line(hd, mid, m.r[2], False)
        pic.line(mid, tip, m.r[1], False)


def _near_gear(ctx):
    _root_hand(ctx, True)


def _near_gear_back(ctx):
    _root_hand(ctx, False)


def _foot(ctx, ft, near):
    pic = ctx["pic"]
    m = STALK if near else P.far(STALK)
    pic.tube([ft, (ft[0] + 2.5, ft[1] + 0.2)], 2.4, 1.6, m)
    # Threads trailing into the ground.
    for k in range(2):
        pic.px(ft[0] - 1 - k * 1.5, ft[1] + 0.5, THREAD, False)


SPEC = dict(leg=9.0, torso_len=11.0, head_r=4.0, arm=11.0, arm_w=3.0, leg_w=3.4, head_fwd=0.5, head_up=1.5, stride=2.6, shadow=11, sh_x=0.5,
            sh_y=2.5, skin=STALK, hand_mat=ROOT, arm_mat=ROOT, leg_mat=STALK, torso=_torso, head_draw=_head, foot=_foot,
            near_gear=_near_gear, near_gear_back=_near_gear_back, fall_dir=-1, lie=3.5)


def _mound(p):
    """Slumped into a mound of stalk and cap, small mushrooms sprouting."""
    pic = P.Pic()
    k = p["mound"]
    pic.shadow(46, 12, alpha=70)
    pic.blob(46, G - 3, 10, 3.8, STALK, bias=0.1)
    pic.blob(50, G - 4.5, 6.5, 3.0, CAP, bias=0.15)
    pic.px(48, G - 6, SPOT)
    pic.px(51, G - 6.5, SPOT)
    pic.px(53, G - 5, SPOT)
    pic.poly([(38, G - 4), (35, G - 3), (37, G - 2)], SHELF)
    # The crop of little mushrooms, growing frame by frame.
    for j, (dx, hmax) in enumerate(((-7, 4), (-3, 5), (2, 3.5), (7, 4.5), (-10, 3))):
        h = hmax * min(1.0, max(0.0, k * 1.4 - j * 0.15))
        if h < 1:
            continue
        x, base = 46 + dx, G - 4 - (1 if abs(dx) < 6 else 0)
        pic.line((x, base), (x, base - h), STALK.r[3], False)
        pic.blob(x, base - h, 1.8, 1.1, CAP, sep=True, lo=2)
        pic.px(x - 0.5, base - h - 0.5, SPOT)
    if k < 0.6:
        _cloud(pic, 46, G - 10, 0.4 + k, p["t"])
    return pic.finish()


def _anims():
    a = B.standard_anims()
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["t"] = k / len(frames)
            f["lean"] = f.get("lean", 0) + 0.5
            if row in ("idle", "walk", "rest", "scratch"):
                f["hand"] = (3.0, 10.0)
                f["far_hand"] = (1.0, 10.5)
    a["windup"] = [dict(f, squeeze=k / 5, crouch=k * 0.4, lean=0.5 - k * 0.2, hand=(1 - k * 0.6, 6 - k * 1.4), far_hand=(-1 - k * 0.6, 6 - k * 1.4))
                   for k, f in enumerate(a["windup"])]
    a["lunge"] = [B.pose(t=k / 6, squeeze=max(0.0, 1 - k * 0.5), puff=min(1.0, 0.3 + k * 0.25), lean=1.5 - k * 0.2, crouch=max(0.0, 1.5 - k * 0.4),
                         hand=(5, 3 + k), far_hand=(-4, 3 + k)) for k in range(6)]
    for k, f in enumerate(a["hurt"]):
        f["puff"] = [0.35, 0.2, 0.0][k]
    death = [dict(a["death"][0], eye=0.0, puff=0.3), B.pose(kneel=0.6, eye=0.0, lean=1, puff=0.4), B.pose(kneel=1.0, eye=0.0, fall=0.4, puff=0.3),
             B.pose(kneel=1.0, eye=0.0, fall=0.9)]
    death += [B.pose(mound=v) for v in (0.15, 0.4, 0.7, 1.0)]
    a["death"] = death
    return a


ANIMS = _anims()


def draw(p):
    if "mound" in p:
        return _mound(p)
    return B.draw(SPEC, p)
