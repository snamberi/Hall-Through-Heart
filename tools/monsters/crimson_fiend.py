"""The crimson fiend: a lean devil of the Heartbound, skin the red of fresh
blood ridged darker along its muscles, swept-back horns, a narrow face with
white burning eyes and a lipless grin, a whip of a tail, and forearms that
end not in hands but in long curved blades of bone. It hunches with its
blades low, then whirls in a spinning slash, blades out, a ring of crimson
light round it; struck, it snarls and staggers; it dies falling to its
knees and pitching forward. Seen as the world is (biped.py).
"""
import math

import numpy as np
from PIL import Image

import monster_paint as P
from monsters import biped as B

SIZE = 96
SKIN = P.ramp("e0504a", "a82c30", "6a1a22")
BLADE = P.ramp("fff4e0", "dccab0", "9e8c74")
HORN = P.ramp("d8c8b0", "8e7c6c", "4e3e3c")
EYE = P.H("ffffff")
RING = P.H("ff3a4a")
RING_HI = P.H("ffb0b0")
DARK = P.H("2a0c10")


def _behind(ctx):
    """The whip of a tail, curling behind."""
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    h = L["hip"]
    w = math.sin(p.get("t", 0) * math.tau) * 2.0
    pts = [(h[0] - 2, h[1] + 1), (h[0] - 8, h[1] + 3 + w), (h[0] - 13, h[1] - 2 - w), (h[0] - 14, h[1] - 7 + w)]
    pic.tube([T(q) for q in pts], 2.2, 1.0, P.far(SKIN))
    tip = T(pts[-1])
    pic.poly([(tip[0] - 1.5, tip[1] + 1), (tip[0], tip[1] - 3), (tip[0] + 1.5, tip[1] + 1)], HORN)


def _torso(ctx):
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hip, neck = L["hip"], L["neck"]
    pic.tube([T(hip), T(neck)], 5.4, 7.2, SKIN, bias=0.05)
    # Ridged muscles: darker lines across the chest and belly.
    for k in range(3):
        a = T((neck[0] + 0.5, neck[1] + 2.5 + k * 2.2))
        b = T((neck[0] + 3.0 - k * 0.3, neck[1] + 3.0 + k * 2.2))
        pic.line(a, b, SKIN.r[1])
    pic.tube([T((hip[0] - 2.8, hip[1] + 0.3)), T((hip[0] + 3.0, hip[1] + 0.3))], 2.4, 2.4, HORN)


def _head(ctx):
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    # Swept-back horns.
    for k, (dx, ln) in enumerate(((-0.1, 0.9), (0.35, 1.0))):
        base = (h[0] + r * dx, h[1] - r * 0.75)
        pts = [base, (base[0] - r * 0.5 * ln, base[1] - r * 0.75 * ln), (base[0] - r * 1.4 * ln, base[1] - r * 0.95 * ln),
               (base[0] - r * 1.9 * ln, base[1] - r * 0.6 * ln)]
        pic.tube([T(q) for q in pts], 2.2, 0.7, HORN if k else P.far(HORN))
    c = T(h)
    pic.blob(c[0], c[1], r * 0.8, r * 0.95, SKIN, bias=0.1)
    jaw = T((h[0] + r * 0.5, h[1] + r * 0.55))
    pic.blob(jaw[0], jaw[1], r * 0.5, r * 0.4, SKIN, sep=False, lo=2)
    # White burning eye under a heavy ridge; the lipless grin.
    pic.line(T((h[0] + r * 0.05, h[1] - r * 0.4)), T((h[0] + r * 0.85, h[1] - r * 0.2)), SKIN.r[0])
    e = T((h[0] + r * 0.5, h[1] - r * 0.1))
    pic.px(e[0], e[1], DARK)
    pic.px(e[0] + 1, e[1], DARK)
    if p["eye"] > 0.5:
        pic.glow(e[0], e[1], EYE)
    g0, g1 = T((h[0] + r * 0.1, h[1] + r * 0.5)), T((h[0] + r * 1.0, h[1] + r * 0.45))
    pic.line(g0, g1, DARK)
    for k in range(3):
        q = T((h[0] + r * (0.25 + k * 0.25), h[1] + r * 0.5 - 1))
        pic.px(q[0], q[1], BLADE.r[3])


def _blade(ctx, near):
    """The forearm runs on into a long curved bone blade."""
    pic, J = ctx["pic"], ctx["J"]
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    ux, uy = hd[0] - el[0], hd[1] - el[1]
    ln = max(1e-3, math.hypot(ux, uy))
    ux, uy = ux / ln, uy / ln
    nx, ny = -uy, ux
    mid = (hd[0] + ux * 6 + nx * 1.5, hd[1] + uy * 6 + ny * 1.5)
    tip = (hd[0] + ux * 11 + nx * 4.0, hd[1] + uy * 11 + ny * 4.0)
    pic.tube([hd, mid, tip], 2.4, 0.8, BLADE if near else P.far(BLADE))


def _far_gear(ctx):
    pass


def _near_gear(ctx):
    _blade(ctx, True)
    p = ctx["p"]
    if p.get("ring"):
        pic, J = ctx["pic"], ctx["J"]
        c = (J["hip"][0] + 0.5, J["hip"][1] - 3)
        for k in range(28):
            a = k / 28 * math.tau + p["ring"]
            x, y = c[0] + math.cos(a) * 16, c[1] + math.sin(a) * 5
            if k % 3:
                pic.glow(x, y, RING if k % 2 else RING_HI)


def _arm_far_blade(ctx):
    _blade(ctx, False)


def _foot(ctx, ft, near):
    pic, T, L = ctx["pic"], ctx["T"], ctx["L"]
    lf = L["foot_n" if near else "foot_f"]
    m = HORN if near else P.far(HORN)
    pic.tube([ft, T((lf[0] + 2.8, lf[1] - 0.2))], 2.2, 1.0, m)


SPEC = dict(leg=11.5, torso_len=10.5, head_r=4.2, arm=12.0, arm_w=2.2, leg_w=2.6, head_fwd=2.0, head_up=1.0, stride=3.2, shadow=10, sh_x=1.0,
            sh_y=2.0, skin=SKIN, hand_mat=SKIN, torso=_torso, head_draw=_head, foot=_foot, behind=_behind, near_gear=_near_gear,
            near_gear_back=_arm_far_blade, fall_dir=-1, lie=3.0)


def _anims():
    a = B.standard_anims()
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["t"] = k / len(frames)
            f["lean"] = f.get("lean", 0) + 1.5
            f["crouch"] = f.get("crouch", 0) + 1.0
            f["hand"] = (6.0, 7.0)
            f["far_hand"] = (3.0, 8.0)
    a["windup"] = [dict(f, crouch=1 + k * 0.5, lean=2 + k * 0.3, hand=(-2 - k * 0.8, 6), far_hand=(-4 - k * 0.8, 6), stance=k * 0.4) for k, f in enumerate(a["windup"])]
    spin = []
    for k in range(6):
        out = 1.0 if k < 4 else 0.4
        side = 1 if k % 2 == 0 else -1
        spin.append(B.pose(t=k / 6, lean=0.5, crouch=1.0, hand=(13 * side * out, 3), far_hand=(-13 * side * out, 3), ring=(k * 1.1 if k < 4 else 0),
                           flip=(k % 2 == 1), stance=2, mouth=1))
    a["lunge"] = spin
    death = [dict(a["death"][0])]
    for k in range(1, 8):
        kn = min(1.0, k / 2)
        fall = max(0.0, (k - 3) / 3)
        death.append(B.pose(kneel=kn, fall=min(1.0, fall), eye=0.0, lean=1.5, hand=(6, 8), far_hand=(4, 8)))
    a["death"] = death
    return a


ANIMS = _anims()


def draw(p):
    img = B.draw(SPEC, p)
    if p.get("flip"):
        # Mid-spin: seen turned the other way.
        img = img.transpose(Image.FLIP_LEFT_RIGHT)
        a = np.array(img)
        a = np.roll(a, -2, axis=1)
        img = Image.fromarray(a, "RGBA")
    return img
