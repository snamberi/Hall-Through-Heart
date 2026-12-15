"""What the three goblins share (biped.py does the skeleton): a big head
with long ears swept back, a hooked nose, yellow eyes under a heavy brow
and an underbite with two tusks; a hunched pot-bellied body in leather,
a rope belt and a ragged loincloth; bare feet with long toes.

goblin.py, goblin_raider.py and goblin_chief.py give colours, size, what
they wear on their heads and what they carry.
"""
import math

import monster_paint as P
from monsters import biped as B

LEATHER = P.ramp("a87a4e", "7c5636", "523822")
ROPE = P.ramp("d6c08a", "a88e5c", "76603a")
CLOTH = P.ramp("8c7a5a", "665640", "44382a")
TOOTH = P.ramp("fffbe8", "e8dcbc", "b0a284")
WOOD = P.ramp("b08a5a", "84643e", "5a4228")
IRON = P.ramp("c4ccd6", "8a94a2", "586070")
STONE = P.ramp("b8b0a2", "8a8274", "5e584e")
BROW = P.H("2a2018")


def local(ctx, base, dx, dy):
    return ctx["T"]((base[0] + dx, base[1] + dy))


def torso(ctx):
    """Hunched body: a bony back curving into a round pot belly under the
    leather jerkin, a rope belt under the belly and a ragged loincloth."""
    pic, L, s = ctx["pic"], ctx["L"], ctx["spec"]
    hx, hy = L["hip"]
    nx, ny = L["neck"]
    T = ctx["T"]
    b = s.get("belly", 1.0)
    w = s["body_w"] * 0.5
    top = s.get("top", LEATHER)
    pts = [(hx - w * 0.8, hy + 0.5), (hx - w * 0.95, hy - 3.0), (nx - w * 0.9, ny + 1.2), (nx - w * 0.5, ny - 0.8), (nx + w * 0.4, ny - 0.6),
           (nx + w * 0.7, ny + 1.5), (hx + w * 0.7 + 2.2 * b, (hy + ny) / 2 + 1.5), (hx + w * 0.6 + 1.6 * b, hy - 0.8), (hx + w * 0.4, hy + 0.8)]
    pic.form([T(q) for q in pts], top, bias=0.0)
    pic.crease([T((nx - w * 0.3, ny + 1.0)), T((hx - w * 0.5, hy - 2.0))], top, 1)
    # Rope belt under the belly, and loincloth.
    pic.tube([T((hx - w * 0.9, hy - 0.4)), T((hx + w * 0.6 + 1.4 * b, hy - 0.9))], 1.8, 1.8, ROPE, sep=True)
    loin = s.get("loin", CLOTH)
    pts = [(hx - 1.0, hy), (hx + 4.2, hy - 0.4), (hx + 3.4, hy + 4.0), (hx + 2.0, hy + 3.0), (hx + 0.8, hy + 4.4), (hx - 0.4, hy + 2.8)]
    pic.form([T(q) for q in pts], loin, bias=0.0)
    if "torso_extra" in s:
        s["torso_extra"](ctx)


def lerp_x(a, b, t):
    return a[0] + (b[0] - a[0]) * t


def lerp_y(a, b, t):
    return a[1] + (b[1] - a[1]) * t


def head(ctx):
    """A goblin's head in profile: a low skull, a heavy brow, a long hooked
    nose, a jaw jutting forward in an underbite with a tusk standing up out
    of it; one bright yellow eye; a long ear swept back and up."""
    pic, L, p, s = ctx["pic"], ctx["L"], ctx["p"], ctx["spec"]
    T = ctx["T"]
    h = L["head"]
    r = s["head_r"]
    skin = s["skin"]

    def Q(dx, dy):
        return T((h[0] + dx * r, h[1] + dy * r))

    # Far ear, peeking up behind.
    pic.form([Q(-0.3, -0.5), Q(-1.3, -1.25), Q(-1.1, -0.85), Q(-0.5, -0.05)], P.far(skin), bias=0.1)
    if "hair_back" in s:
        s["hair_back"](ctx)
    face = [(-0.85, 0.35), (-0.8, -0.45), (-0.3, -0.85), (0.4, -0.8), (0.8, -0.45), (0.9, -0.2), (1.35, 0.05), (1.45, 0.3),
            (1.15, 0.35), (1.0, 0.45), (1.1, 0.75), (0.85, 0.95), (0.1, 0.95), (-0.5, 0.75)]
    pic.form([Q(*q) for q in face], skin, bias=0.15)
    # Near ear: long, pointed, swept back; its inside warmer.
    ear = [(-0.35, -0.35), (-1.1, -0.85), (-2.0, -1.2), (-1.5, -0.6), (-0.95, -0.05), (-0.4, 0.25)]
    pic.form([Q(*q) for q in ear], skin, bias=0.2)
    pic.line(Q(-0.6, -0.2), Q(-1.6, -0.9), s.get("ear_in", P.far(skin, 2)).r[2])
    # The brow ridge and the nose's lit bridge.
    pic.line(Q(0.1, -0.42), Q(0.85, -0.3), P.darker(skin.r[1], 0.6))
    pic.line(Q(0.95, -0.05), Q(1.3, 0.12), skin.r[4])
    # The eye under the brow.
    e = Q(0.5, -0.22)
    if p["eye"] > 0.5:
        pic.px(e[0], e[1], s.get("eye", P.H("f4e04a")))
        pic.px(e[0] + 1, e[1], s.get("eye", P.H("f4e04a")))
        pic.px(e[0] + 1, e[1], BROW)
    else:
        pic.line(e, (e[0] + 1.5, e[1]), BROW)
    # The mouth: a wide grin, a row of teeth, a tusk.
    dark = P.H("3a1a14")
    pic.line(Q(0.2, 0.55), Q(1.0, 0.5), dark)
    if p["mouth"] > 0.4:
        pic.line(Q(0.3, 0.7), Q(0.95, 0.66), P.H("6a2a22"))
    a, b = Q(0.4, 0.55), Q(0.95, 0.5)
    for k in range(0, int(abs(b[0] - a[0])) + 1, 2):
        pic.px(a[0] + k, a[1] - 1, TOOTH.r[3])
    t = Q(0.85, 0.5)
    pic.px(t[0], t[1] - 1, TOOTH.r[4])
    pic.px(t[0], t[1] - 2, TOOTH.r[3], False)
    if "hat" in s:
        s["hat"](ctx)


def foot(ctx, ft, near):
    """Bare feet with long toes."""
    pic, s, T = ctx["pic"], ctx["spec"], ctx["T"]
    L = ctx["L"]
    lf = L["foot_n" if near else "foot_f"]
    m = s["skin"] if near else P.far(s["skin"])
    toe = T((lf[0] + 3.0, lf[1] - 0.3))
    pic.tube([ft, toe], 2.6, 1.6, m)


def spec(**kw):
    s = dict(leg=8.0, torso_len=8.0, head_r=6.0, arm=9.0, arm_w=2.3, leg_w=2.7, body_w=7.5, head_fwd=1.8, stride=3.2, shadow=9,
             torso=torso, head_draw=head, foot=foot)
    s.update(kw)
    return s


def pole(ctx, grip, deg, back, front, mat=WOOD, w=1.5):
    a, b = B.spear_line(ctx, grip, math.radians(deg), back, front)
    ctx["pic"].tube([a, b], w, w, mat, sep=True)
    return a, b
