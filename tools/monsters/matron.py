"""The matron of Saint Lull's: a tall, too-thin woman in a long black
dress with a starched white apron and bonnet, a ring of iron keys at her
waist, a pale narrow face with a fixed small smile and eyes always shut.
She glides more than walks, the hem sweeping. She carries a long brass
warming pan, lifts it high over her head and brings it down in a slam
that rings; struck, she stiffens; she dies folding down into a pool of
black skirts, the keys spilling out across the floor. Seen as the world is
(biped.py).
"""
import math

import monster_paint as P
from monsters import biped as B

SIZE = 96
G = P.GROUND
DRESS = P.ramp("5a5266", "3a3444", "221e2a")
APRON = P.ramp("ffffff", "e2e0ea", "a8a6b8")
SKIN = P.ramp("f4e8dc", "d6c4b4", "a08e80")
BRASS = P.ramp("ffe48a", "d8a03e", "906420")
WOOD = P.ramp("8a6444", "604430", "3e2c20")
KEY = P.ramp("c8ccd4", "8a90a0", "585e6c")
SHUT = P.H("5a4648")
LIP = P.H("a85a5e")


def _skirt(ctx, k=1.0):
    """The long dress from the waist to the floor, the hem sweeping."""
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    h = L["hip"]
    sway = math.sin(p.get("t", 0) * math.tau) * 1.5 * p["walk"]
    top = h[1] - 2.0
    pts = [(h[0] - 3.5, top), (h[0] + 3.5, top), (h[0] + 6.5 + sway, G - 0.5), (h[0] + 3.0 + sway, G + 0.5), (h[0] - 1.0 + sway * 0.5, G),
           (h[0] - 5.0 + sway * 0.3, G + 0.5), (h[0] - 7.5, G - 0.5)]
    pic.poly([T(q) for q in pts], DRESS, bias=0.0)
    for dx in (-2.0, 1.5):
        pic.line(T((h[0] + dx * 0.6, top + 3)), T((h[0] + dx * 1.6 + sway * 0.4, G - 1.5)), DRESS.r[0])
    # The apron down the front.
    ap = [(h[0] + 0.5, top - 4.0), (h[0] + 3.4, top - 4.0), (h[0] + 5.5 + sway, G - 2.5), (h[0] + 1.5 + sway * 0.7, G - 2.0)]
    pic.poly([T(q) for q in ap], APRON, bias=0.1)
    # The ring of keys at her waist.
    kc = T((h[0] - 2.5, top + 1.5))
    pic.blob(kc[0], kc[1], 1.4, 1.4, KEY, sep=True)
    for j in range(3):
        a, b = T((h[0] - 2.5 + (j - 1) * 0.9, top + 2.5)), T((h[0] - 2.8 + (j - 1) * 1.2, top + 5.0))
        pic.tube([a, b], 1.2, 1.0, KEY)


def _torso(ctx):
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hip, neck = L["hip"], L["neck"]
    pic.tube([T((hip[0], hip[1] - 2)), T(neck)], 5.0, 5.6, DRESS, bias=0.0)
    # Starched white collar.
    pic.tube([T((neck[0] - 1.5, neck[1] + 0.5)), T((neck[0] + 2.0, neck[1] + 0.8))], 2.2, 2.2, APRON)


def _head(ctx):
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    n0, n1 = T(L["neck"]), T((h[0] - 0.3, h[1] + r * 0.6))
    pic.tube([n0, n1], 2.4, 2.4, SKIN)
    # The bonnet behind and over the head, a frill round the face.
    b = T((h[0] - r * 0.35, h[1] - r * 0.15))
    pic.blob(b[0], b[1], r * 1.05, r * 1.1, APRON, bias=0.1)
    c = T((h[0] + r * 0.25, h[1] + r * 0.15))
    pic.blob(c[0], c[1], r * 0.75, r * 0.95, SKIN, bias=0.15, sep=True)
    pic.line(T((h[0] - r * 0.25, h[1] - r * 0.95)), T((h[0] - r * 0.55, h[1] + r * 0.9)), APRON.r[1])
    # Eyes always shut, a small fixed smile.
    for dx in (0.25, 0.75):
        e = T((h[0] + r * dx, h[1] - r * 0.05))
        pic.px(e[0], e[1], SHUT)
        pic.px(e[0] + 1, e[1] + 0.5, SHUT)
    m0, m1 = T((h[0] + r * 0.4, h[1] + r * 0.55)), T((h[0] + r * 0.8, h[1] + r * 0.5))
    pic.line(m0, m1, LIP)


def _pan(ctx):
    """A long brass warming pan: a wooden handle and a round lidded pan."""
    pic, J, T, p = ctx["pic"], ctx["J"], ctx["T"], ctx["p"]
    g = J["hand_n"]
    a = math.radians(p["swing"]) - T.angle
    ux, uy = math.cos(a), math.sin(a)
    end = (g[0] + ux * 15, g[1] + uy * 15)
    pic.tube([(g[0] - ux * 3, g[1] - uy * 3), end], 1.5, 1.5, WOOD)
    c = (end[0] + ux * 4.0, end[1] + uy * 4.0)
    pic.blob(c[0], c[1], 4.2, 4.2, BRASS, bias=0.1)
    pic.blob(c[0] - 0.8, c[1] - 0.8, 2.0, 2.0, BRASS, sep=False, lo=3)
    if p.get("ring"):
        for k in range(10):
            ang = k / 10 * math.tau
            d = 6 + p["ring"] * 3
            pic.glow(c[0] + math.cos(ang) * d, c[1] + math.sin(ang) * d * 0.5, P.H("fff4c0") if k % 2 else BRASS.r[3])


def _foot(ctx, ft, near):
    pass


SPEC = dict(leg=13.0, torso_len=11.0, head_r=4.2, arm=12.5, arm_w=2.0, leg_w=2.0, head_fwd=1.2, head_up=2.0, stride=2.0, shadow=9, sh_x=0.8,
            sh_y=2.0, skin=SKIN, arm_mat=DRESS, leg_mat=DRESS, hand_mat=SKIN, torso=_torso, head_draw=_head, foot=_foot, over_legs=_skirt,
            near_gear=_pan, fall_dir=-1, lie=3.0, arm_swing=0.3)


def _pool(p):
    """Folded down into a pool of black skirts, the keys spilled out."""
    pic = P.Pic()
    k = p["pool"]
    cx = 47
    pic.shadow(cx, 13, alpha=55)
    pic.blob(cx, G - 2.5 - (1 - k) * 4, 11 + k * 1.5, 3.0 + (1 - k) * 4, DRESS, bias=0.1)
    pic.blob(cx + 3, G - 4.5 - (1 - k) * 6, 4, 2.0 + (1 - k), APRON, sep=True)
    pic.blob(cx - 4, G - 5.0 - (1 - k) * 6, 3.0, 2.4, APRON, sep=True)
    for j in range(3):
        x = cx + 12 + j * 3 + k * j * 2
        pic.tube([(x, G - 1), (x + 2, G - 1.5)], 1.2, 1.0, KEY)
    pic.blob(cx + 9, G - 1.2, 1.3, 1.2, KEY)
    pic.blob(cx - 13, G - 3, 4.2, 3.5, BRASS)
    pic.tube([(cx - 9, G - 2.5), (cx - 1, G - 2)], 1.4, 1.4, WOOD)
    return pic.finish()


def _anims():
    a = B.standard_anims()
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["t"] = k / len(frames)
            f["swing"] = -66
            f["hand"] = (6.0, 8.0)
            f["far_hand"] = (1.0, 8.5)
    # She glides: no bob, only the hem sweeps.
    for f in a["walk"]:
        f["by"] = 0.0
        f["walk"] = 0.6
    a["windup"] = [dict(f, swing=-66 - k * 24, hand=(4 - k * 1.0, 6 - k * 2.8), far_hand=(4 - k * 0.8, 6 - k * 2.6), lean=-k * 0.4) for k, f in enumerate(a["windup"])]
    slam = [(-160, (2, -9), 0), (-40, (8, -2), 0), (25, (10, 6), 1.0), (30, (10, 7), 0.6), (5, (7, 7), 0.2), (-50, (5, 7), 0)]
    a["lunge"] = [dict(f, swing=sw, hand=h, far_hand=(h[0] - 1, h[1] + 0.5), ring=rg, lean=2 if rg else 0.5) for f, (sw, h, rg) in zip(a["lunge"], slam)]
    a["hurt"] = [dict(f, lean=-1.0, bx=-1.5 + k * 0.5, mouth=0) for k, f in enumerate(a["hurt"])]
    death = [dict(a["death"][0], lean=-1), dict(a["death"][1], fall=0, crouch=2), dict(a["death"][2], fall=0, crouch=5, lean=1)]
    death += [B.pose(pool=v) for v in (0.0, 0.4, 0.8, 1.0, 1.0)]
    a["death"] = death
    a["rest"] = [dict(f, sit=0.0, eye=0.0) for f in a["rest"]]
    return a


ANIMS = _anims()


def draw(p):
    if "pool" in p:
        return _pool(p)
    return B.draw(SPEC, p)
