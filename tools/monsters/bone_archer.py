"""The bone archer: a skeleton in a tattered grey-brown hood and a scrap
of cloak, a quiver of black-fletched arrows on its back and a long bow of
dark wood; two cold points burn in its sockets. It nocks, draws the string
back to its jaw and looses; struck, it rattles back; it falls in a heap of
bones. Seen as the world is (biped.py). Built like the bound archer
(bound_archer.py), dressed apart.
"""
import math

import monster_paint as P
from monsters import biped as B

SIZE = 96
BONE = P.ramp("e8e0c8", "c2b698", "8a7e64")
HOOD = P.ramp("8a8070", "625a4e", "403a32")
BOW = P.ramp("6e5444", "4a382c", "2e221a")
STRING = P.H("d8d4c8")
GLOW = P.H("bfe8ff")
DARK = P.H("241a2c")


QUIVER = P.ramp("8a6444", "604430", "3e2c20")
FLETCH = P.ramp("4a4450", "2e2a34", "1c1a22")


def _behind(ctx):
    """The quiver on its back, black fletching showing; the cape below."""
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    n, h = L["neck"], L["hip"]
    q0, q1 = T((n[0] - 3.5, n[1] - 2.5)), T((h[0] - 1.5, h[1] - 1.0))
    for k, dx in enumerate((-1.2, 0.4, 1.8)):
        a, b = T((n[0] - 4.2 + dx, n[1] - 3.0)), T((n[0] - 5.6 + dx, n[1] - 6.5 + (k % 2)))
        pic.tube([a, b], 1.8, 1.4, FLETCH)
    pic.tube([q0, q1], 3.4, 3.0, QUIVER)
    flap = math.sin(p["t"] * math.tau) * 1.2 * p["walk"]
    pts = [(n[0] - 1.0, n[1] - 0.5), (n[0] - 4.5, n[1] + 2), (h[0] - 6.0 - flap, h[1] + 3.5), (h[0] - 4.0, h[1] + 2.5), (h[0] - 3.0, h[1] + 4.0),
           (h[0] - 1.0, h[1] + 2.0), (n[0] + 1.0, n[1] + 2.0)]
    pic.poly([T(q) for q in pts], P.far(HOOD), sep=True)


def _torso(ctx):
    """Spine, ribs and pelvis under the cape's front edge."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hip, neck = L["hip"], L["neck"]
    pic.tube([T(hip), T(neck)], 2.0, 2.0, BONE)
    for k in range(3):
        y = neck[1] + 2.0 + k * 1.9
        a, b = T((neck[0] - 1.5, y)), T((neck[0] + 3.2 - k * 0.3, y + 0.8))
        pic.tube([a, b], 1.4, 1.2, BONE)
    pel = T((hip[0] + 0.3, hip[1]))
    pic.blob(pel[0], pel[1], 3.0, 1.8, BONE)
    # The hood's mantle over the shoulders.
    pts = [(neck[0] - 3.5, neck[1] - 0.5), (neck[0] + 2.5, neck[1] - 0.5), (neck[0] + 3.0, neck[1] + 2.5), (neck[0] - 3.0, neck[1] + 3.5)]
    pic.poly([T(q) for q in pts], HOOD)


def _head(ctx):
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    # The hood behind and over the skull.
    hood = [(h[0] - r * 1.2, h[1] + r * 0.6), (h[0] - r * 1.1, h[1] - r * 0.6), (h[0] - r * 0.2, h[1] - r * 1.25), (h[0] + r * 0.8, h[1] - r * 0.9),
            (h[0] + r * 0.9, h[1] - r * 0.2), (h[0] + r * 0.2, h[1] + r * 0.9)]
    pic.poly([T(q) for q in hood], HOOD, bias=0.05)
    c = T((h[0] + r * 0.25, h[1] + r * 0.05))
    pic.blob(c[0], c[1], r * 0.75, r * 0.8, BONE, sep=True)
    jaw = T((h[0] + r * 0.45, h[1] + r * 0.75 + p["mouth"] * 0.8))
    pic.blob(jaw[0], jaw[1], r * 0.45, r * 0.3, BONE, sep=True)
    for k in range(2):
        t = T((h[0] + r * (0.2 + k * 0.35), h[1] + r * 0.5))
        pic.px(t[0], t[1], BONE.r[1])
    # The hood's shadow over the brow, and the socket.
    a, b = T((h[0] - r * 0.3, h[1] - r * 0.55)), T((h[0] + r * 0.85, h[1] - r * 0.5))
    pic.line(a, b, HOOD.r[0])
    e = T((h[0] + r * 0.55, h[1] - r * 0.05))
    pic.px(e[0], e[1], DARK)
    pic.px(e[0] + 1, e[1], DARK)
    pic.px(e[0], e[1] + 1, DARK)
    pic.px(e[0] + 1, e[1] + 1, DARK)
    if p["eye"] > 0.5:
        pic.glow(e[0], e[1], GLOW)
    nose = T((h[0] + r * 0.95, h[1] + r * 0.25))
    pic.px(nose[0], nose[1], DARK)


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


def _foot(ctx, ft, near):
    pic, T, L = ctx["pic"], ctx["T"], ctx["L"]
    lf = L["foot_n" if near else "foot_f"]
    toe = T((lf[0] + 2.2, lf[1] - 0.2))
    pic.tube([ft, toe], 1.8, 1.2, BONE if near else P.far(BONE))


SPEC = dict(leg=10.0, torso_len=9.0, head_r=5.0, arm=10.5, arm_w=1.7, leg_w=1.9, head_fwd=1.5, stride=3.0, shadow=8, skin=BONE,
            torso=_torso, head_draw=_head, foot=_foot, behind=_behind, near_gear=_bow)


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
