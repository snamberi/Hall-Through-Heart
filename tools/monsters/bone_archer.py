"""The bone archer: an old soldier's skeleton under a dented, rusted
kettle helm, a ragged brown scarf knotted at its neck and streaming behind,
a quiver of black-fletched arrows on its back and a long bow of dark wood;
a cold point burns in its socket. It nocks, draws the string
back to its jaw and looses; struck, it rattles back; it falls in a heap of
bones. Seen as the world is (biped.py). Built like the bound archer
(bound_archer.py), dressed apart.
"""
import math

import monster_paint as P
from monsters import biped as B
from monsters import skeleton as SK

SIZE = 96
BONE = P.ramp("e8e0c8", "c2b698", "8a7e64")
IRON = P.ramp("a49888", "6e6258", "3c3430")
RUST = P.H("9a5a34")
SCARF = P.ramp("a4744c", "74503a", "4a3226")
BOW = P.ramp("6e5444", "4a382c", "2e221a")
STRING = P.H("d8d4c8")
GLOW = P.H("bfe8ff")
DARK = P.H("241a2c")


QUIVER = P.ramp("8a6444", "604430", "3e2c20")
FLETCH = P.ramp("4a4450", "2e2a34", "1c1a22")


def _behind(ctx):
    """The quiver on its back, black fletching showing; the scarf's long
    tail streaming back from the knot."""
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    n, h = L["neck"], L["hip"]
    q0, q1 = T((n[0] - 3.5, n[1] - 2.5)), T((h[0] - 1.5, h[1] - 1.0))
    for k, dx in enumerate((-1.2, 0.4, 1.8)):
        a, b = T((n[0] - 4.2 + dx, n[1] - 3.0)), T((n[0] - 5.6 + dx, n[1] - 6.5 + (k % 2)))
        pic.tube([a, b], 1.8, 1.4, FLETCH)
    pic.tube([q0, q1], 3.4, 3.0, QUIVER)
    pic.line(T((n[0] - 2.5, n[1] - 1.0)), T((h[0] + 0.5, h[1] - 2.0)), QUIVER.r[0])
    flap = math.sin(p["t"] * math.tau) * 1.5 * p["walk"]
    tail = [(n[0] - 1.0, n[1] + 0.5), (n[0] - 4.0, n[1] + 2.0 + flap * 0.4), (n[0] - 7.0 - flap, n[1] + 3.5 + flap)]
    pic.tube([T(q) for q in tail], 2.6, 1.4, P.far(SCARF))
    tip = T(tail[-1])
    pic.px(tip[0] - 1, tip[1] + 1, P.far(SCARF).r[2], False)


def _torso(ctx):
    SK.torso(ctx, BONE, DARK)
    # The scarf wound round the neck, knotted at the front.
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    n = L["neck"]
    pic.tube([T((n[0] - 2.2, n[1] - 0.2)), T((n[0] + 0.4, n[1] + 0.6)), T((n[0] + 2.0, n[1] - 0.2))], 2.0, 1.8, SCARF)


def _head(ctx):
    """The skull under a rusted kettle helm: a dome and a wide brim."""
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    Q = SK.skull(ctx, h, r, BONE, DARK, GLOW, p["mouth"], p["eye"])
    dome = [(-0.85, -0.5), (-0.65, -1.1), (-0.1, -1.4), (0.5, -1.32), (0.85, -0.9), (0.88, -0.58)]
    pic.form([Q(*q) for q in dome], IRON, bias=0.2)
    pic.tube([Q(-1.15, -0.5), Q(0.1, -0.6), Q(1.3, -0.68)], 1.4, 1.1, IRON, bias=0.1)
    # A dent and rust.
    pic.px(*Q(0.15, -1.0), IRON.r[1])
    pic.px(*Q(-0.4, -0.8), RUST)
    pic.px(*Q(0.95, -0.66), RUST)


def _bow(ctx):
    """A recurved bow held out in the near hand; the string drawn back to
    the far hand when it pulls."""
    pic, J, T, p = ctx["pic"], ctx["J"], ctx["T"], ctx["p"]
    g = J["hand_n"]
    a = -T.angle + math.radians(p["swing"])
    ux, uy = math.cos(a), math.sin(a)          # along the bow
    nx, ny = uy, -ux                           # toward the string side (back)
    top = (g[0] + ux * 10 - nx * 2.0, g[1] + uy * 10 - ny * 2.0)
    bot = (g[0] - ux * 10 - nx * 2.0, g[1] - uy * 10 - ny * 2.0)
    pic.tube([top, (g[0] + ux * 5 + nx * 0.8, g[1] + uy * 5 + ny * 0.8), g], 1.1, 1.8, BOW)
    pic.tube([g, (g[0] - ux * 5 + nx * 0.8, g[1] - uy * 5 + ny * 0.8), bot], 1.8, 1.1, BOW)
    pull = p["extra"]
    nock = (g[0] + nx * (2.0 + pull * 6.0) * -1 * -1, g[1])
    nock = (g[0] - (2.0 + pull * 6.5) * math.cos(-T.angle), g[1] + (2.0 + pull * 6.5) * math.sin(-T.angle))
    pic.line(top, nock, STRING, solid_only=False)
    pic.line(nock, bot, STRING, solid_only=False)
    if p.get("arrow"):
        tip = (g[0] + 3.0, g[1])
        pic.line(nock, tip, BOW.r[2], solid_only=False)
        pic.glow(tip[0], tip[1], GLOW)
    if p.get("shot"):
        x = g[0] + 4 + p["shot"] * 18
        if x + 6 < P.F - 2:
            for k in range(6):
                pic.glow(x - k, g[1], GLOW if k < 2 else P.darker(GLOW, 0.8 - k * 0.08))


def _arm(ctx, near, sh, el, hd):
    SK.arm(ctx, near, sh, el, hd, BONE)


def _leg(ctx, near, hp, kn, ft):
    SK.leg(ctx, near, hp, kn, ft, BONE)


def _foot(ctx, ft, near):
    SK.foot(ctx, ft, near, BONE)


SPEC = dict(leg=10.0, torso_len=9.0, head_r=5.6, arm=10.5, arm_w=1.7, leg_w=1.9, head_fwd=1.5, stride=3.0, shadow=8, skin=BONE,
            torso=_torso, head_draw=_head, foot=_foot, behind=_behind, near_gear=_bow,
            arm_draw=_arm, leg_draw=_leg)


def _anims():
    a = B.standard_anims()
    for row, frames in a.items():
        for f in frames:
            f.setdefault("swing", -90)
            f["extra"] = 0.0
            if row in ("idle", "walk", "rest", "scratch", "stretch"):
                f["hand"] = (5.0, 6.5)
                f["swing"] = -80
    # Nock and draw: bow raised level in front, string pulled to the cheek.
    a["windup"] = [dict(f, hand=(8.0, 0.0), far_hand=(8.0 - k * 1.6, 0.5), swing=-90, extra=k / 5, arrow=True, lean=-0.3 * k) for k, f in enumerate(a["windup"])]
    a["lunge"] = [dict(f, hand=(8.0, 0.0), far_hand=(-1.0, 0.5), swing=-90, extra=0.0, shot=s, lean=-1.0, bx=-1, stance=0) for f, s in
                  zip(a["lunge"], (0.2, 0.6, 1.0, 0.0, 0.0, 0.0))]
    a["scratch"] = [dict(f, far_hand=(3.0, -7.0 + (k % 2)), hand=(5.0, 6.5)) for k, f in enumerate(a["scratch"])]
    a["stretch"] = [dict(f, hand=(5.0, 6.5)) for f in a["stretch"]]
    return a


ANIMS = _anims()


def draw(p):
    return B.draw(SPEC, p)
