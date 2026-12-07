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
    """Hunched body: leather jerkin over a round belly, rope belt and a
    ragged loincloth."""
    pic, L, s = ctx["pic"], ctx["L"], ctx["spec"]
    hip, neck = L["hip"], L["neck"]
    T = ctx["T"]
    belly = s.get("belly", 1.0)
    top = s.get("top", LEATHER)
    pic.tube([T(hip), T(neck)], s["body_w"] + 1.0 * belly, s["body_w"] - 1.0, top, bias=-0.2)
    # The round belly pushing the jerkin forward.
    c = T((lerp_x(hip, neck, 0.4) + 1.5 * belly, lerp_y(hip, neck, 0.4)))
    pic.blob(c[0], c[1], 3.4 * belly + 1, 3.6, s.get("belly_mat", top), sep=False, bias=-0.1)
    # Rope belt and loincloth.
    pic.tube([T((hip[0] - 3.8, hip[1] - 1.0)), T((hip[0] + 4.6, hip[1] - 1.4))], 1.8, 1.8, ROPE, sep=True)
    loin = s.get("loin", CLOTH)
    pts = [(hip[0] - 1.0, hip[1] - 0.6), (hip[0] + 4.2, hip[1] - 0.8), (hip[0] + 3.4, hip[1] + 3.6), (hip[0] + 2.0, hip[1] + 2.6),
           (hip[0] + 0.8, hip[1] + 4.0), (hip[0] - 0.4, hip[1] + 2.4)]
    pic.poly([T(q) for q in pts], loin, sep=True)
    if "torso_extra" in s:
        s["torso_extra"](ctx)


def lerp_x(a, b, t):
    return a[0] + (b[0] - a[0]) * t


def lerp_y(a, b, t):
    return a[1] + (b[1] - a[1]) * t


def head(ctx):
    pic, L, p, s = ctx["pic"], ctx["L"], ctx["p"], ctx["spec"]
    T = ctx["T"]
    h = L["head"]
    r = s["head_r"]
    skin = s["skin"]
    farskin = P.far(skin)
    # Far ear first, peeking up behind the head.
    pic.poly([T((h[0] - 1.0, h[1] - r * 0.4)), T((h[0] - r * 1.45, h[1] - r * 1.05)), T((h[0] - 1.5, h[1] - r * 0.05))], farskin, sep=True)
    if "hair_back" in s:
        s["hair_back"](ctx)
    # The head: a wide skull, the jaw jutting forward.
    hc = T(h)
    pic.blob(hc[0], hc[1], r, r * 0.92, skin, bias=0.05)
    jaw = T((h[0] + r * 0.35, h[1] + r * 0.55))
    pic.blob(jaw[0], jaw[1], r * 0.62, r * 0.42, skin, sep=False, lo=2)
    # Near ear: long, swept back, its inside a warmer tone.
    ear = [(h[0] - r * 0.35, h[1] - r * 0.35), (h[0] - r * 1.9, h[1] - r * 0.85), (h[0] - r * 0.45, h[1] + r * 0.3)]
    pic.poly([T(q) for q in ear], skin, sep=True)
    inner = [(h[0] - r * 0.6, h[1] - r * 0.25), (h[0] - r * 1.45, h[1] - r * 0.6), (h[0] - r * 0.65, h[1] + r * 0.05)]
    pic.poly([T(q) for q in inner], s.get("ear_in", P.far(skin, 2)), sep=False, light=1)
    # Hooked nose.
    n = T((h[0] + r * 0.95, h[1] + r * 0.05))
    pic.blob(n[0], n[1], r * 0.36, r * 0.3, skin, sep=True)
    # Eye under a heavy brow, and the brow.
    e = T((h[0] + r * 0.42, h[1] - r * 0.2))
    if p["eye"] > 0.5:
        pic.px(e[0], e[1], BROW)
        pic.px(e[0] + 1, e[1], BROW)
        pic.px(e[0], e[1] + 1, s.get("eye", P.H("f4e04a")))
        pic.px(e[0] + 1, e[1] + 1, BROW)
    else:
        pic.line((e[0], e[1] + 1), (e[0] + 1.5, e[1] + 1), BROW)
    b0, b1 = T((h[0] + r * 0.1, h[1] - r * 0.42)), T((h[0] + r * 0.75, h[1] - r * 0.32))
    pic.line(b0, b1, P.darker(skin.r[1], 0.55))
    # The mouth: a wide underbite with two tusks.
    m0, m1 = T((h[0] + r * 0.05, h[1] + r * 0.55)), T((h[0] + r * 0.85, h[1] + r * 0.45))
    dark = P.H("3a1a14")
    pic.line(m0, m1, dark)
    if p["mouth"] > 0.4:
        m2, m3 = T((h[0] + r * 0.2, h[1] + r * 0.72)), T((h[0] + r * 0.8, h[1] + r * 0.62))
        pic.line(m2, m3, P.H("6a2a22"))
    for k, dx in enumerate((0.25, 0.7)):
        t = T((h[0] + r * dx, h[1] + r * 0.45 - 1))
        pic.px(t[0], t[1], TOOTH.r[3 - k])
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
