"""The crimson fiend: a lean devil of the Heartbound, skin the red of fresh
blood ridged darker along its muscles, swept-back horns, a narrow face with
white burning eyes and a lipless grin, goat legs furred dark and ending in cloven hooves, a row of bone spikes
down its spine, a whip of a tail, and forearms that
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
FUR = P.ramp("7a3438", "4a1c24", "2a0e14")
HOOF = P.ramp("5a4844", "34282a", "1c1416")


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
    """A lean devil's body: a deep chest, a pinched waist ridged with
    muscle, bone spikes down the spine; a dark wrap at the hips."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hx, hy = L["hip"]
    nx, ny = L["neck"]
    for k in range(4):
        t = (k + 0.5) / 4
        b = (nx - 3.4 + (hx - nx) * t * 0.9 - t * 0.6, ny + 0.8 + (hy - ny) * t)
        pic.tube([T(b), T((b[0] - 2.6 + t, b[1] - 1.6 + t * 0.6))], 1.8, 0.4, HORN, bias=0.2)
    pts = [(hx - 2.6, hy + 0.5), (hx - 3.0, hy - 2.5), (nx - 3.6, ny + 3.0), (nx - 2.6, ny - 0.6), (nx + 1.6, ny - 0.8),
           (nx + 4.4, ny + 2.0), (nx + 4.0, ny + 5.0), (hx + 2.4, hy - 3.2), (hx + 2.6, hy + 0.5)]
    pic.form([T(q) for q in pts], SKIN, bias=0.1)
    # The line under the chest and the ridges of the belly.
    pic.crease([T((nx + 0.4, ny + 4.6)), T((nx + 2.4, ny + 5.4)), T((nx + 3.8, ny + 4.6))], SKIN, 1)
    for k in range(2):
        pic.line(T((nx + 1.0, ny + 6.6 + k * 1.6)), T((hx + 2.0, hy - 3.4 + k * 1.6 - (1.6 if k == 0 else 0))), SKIN.r[1])
    wrap = [(hx - 3.0, hy - 1.0), (hx + 2.8, hy - 1.2), (hx + 3.2, hy + 2.4), (hx + 1.4, hy + 1.6), (hx + 0.2, hy + 3.2), (hx - 1.0, hy + 1.6),
            (hx - 3.0, hy + 2.0)]
    pic.form([T(q) for q in wrap], P.ramp("5a3a3a", "3a2426", "22141a"), bias=0.1)


def _head(ctx):
    """A narrow devil's face in profile: a high brow ridge, a long pointed
    chin, a lipless grin of teeth; white burning eyes; two big horns
    sweeping back and curling up."""
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]

    def Q(dx, dy):
        return T((h[0] + dx * r, h[1] + dy * r))

    for k, dx in enumerate((-0.35, 0.05)):
        m = HORN if k else P.far(HORN)
        pts = [(dx, -0.7), (dx - 0.6, -1.4), (dx - 1.6, -1.65), (dx - 2.3, -1.2), (dx - 2.3, -0.5)]
        pic.tube([Q(*q) for q in pts], 2.8, 0.6, m, bias=0.25)
    face = [(-0.8, 0.4), (-0.75, -0.5), (-0.2, -0.95), (0.55, -0.85), (0.9, -0.45), (1.1, 0.1), (1.0, 0.45), (1.15, 0.9),
            (0.85, 1.35), (0.5, 1.0), (-0.1, 0.9), (-0.55, 0.75)]
    pic.form([Q(*q) for q in face], SKIN, bias=0.15)
    pic.line(Q(0.05, -0.45), Q(0.95, -0.3), SKIN.r[0])
    e = Q(0.55, -0.15)
    pic.px(e[0], e[1], DARK)
    pic.px(e[0] + 1, e[1], DARK)
    if p["eye"] > 0.5:
        pic.glow(e[0], e[1], EYE)
        pic.glow(e[0] + 1, e[1], RING_HI)
    g0, g1 = Q(0.2, 0.55), Q(1.0, 0.5)
    pic.line(g0, g1, DARK)
    if p.get("mouth", 0) > 0.4:
        pic.line(Q(0.35, 0.72), Q(0.95, 0.68), DARK)
    for k in range(int(abs(g1[0] - g0[0])) // 2 + 1):
        pic.px(g0[0] + 1 + k * 2, g0[1] - 1, BLADE.r[3])
    pic.px(*Q(-0.3, 0.4), SKIN.r[1])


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
    """A cloven hoof."""
    pic, T, L = ctx["pic"], ctx["T"], ctx["L"]
    lf = L["foot_n" if near else "foot_f"]
    m = HOOF if near else P.far(HOOF)
    pic.form([T((lf[0] - 1.2, lf[1] - 2.2)), T((lf[0] + 1.4, lf[1] - 2.0)), T((lf[0] + 2.4, lf[1] + 0.3)), T((lf[0] - 1.4, lf[1] + 0.3))],
             m, bias=0.2)
    pic.px(*T((lf[0] + 0.6, lf[1] - 0.6)), m.r[0])


SPEC = dict(leg=11.5, torso_len=10.5, head_r=4.4, arm=12.0, arm_w=2.4, leg_w=3.2, head_fwd=2.0, head_up=1.0, stride=3.2, shadow=10, sh_x=1.0,
            sh_y=2.0, digi=True, skin=SKIN, hand_mat=SKIN, leg_mat=FUR, torso=_torso, head_draw=_head, foot=_foot, behind=_behind,
            near_gear=_near_gear, near_gear_back=_arm_far_blade, fall_dir=-1, lie=3.0)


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
