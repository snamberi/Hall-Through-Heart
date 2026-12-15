"""The matron of Saint Lull's: a tall, too-thin woman in a long black
dress with a starched white apron and a great winged bonnet, a ring of iron keys at her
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
    """The long dress from the waist to the floor, its hem sweeping, two
    deep folds down it; the apron over the front, its bib up to the chest
    and its strings tied behind; the ring of iron keys at her waist."""
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    h, n = L["hip"], L["neck"]
    sway = math.sin(p.get("t", 0) * math.tau) * 1.5 * p["walk"]
    top = h[1] - 2.0
    pts = [(h[0] - 3.4, top), (h[0] + 3.4, top), (h[0] + 5.0 + sway * 0.6, G - 6.0), (h[0] + 6.6 + sway, G + 0.4), (h[0] + 2.0 + sway, G - 0.4),
           (h[0] - 2.0 + sway * 0.5, G + 0.4), (h[0] - 6.0 + sway * 0.3, G - 0.2), (h[0] - 7.6, G + 0.4), (h[0] - 5.4, G - 6.0)]
    pic.form([T(q) for q in pts], DRESS, bias=0.0)
    for dx in (-2.4, 0.6):
        pic.crease([T((h[0] + dx * 0.5, top + 3)), T((h[0] + dx * 1.5 + sway * 0.4, G - 1.5))], DRESS, 0)
    # The apron: skirt and bib, starched white.
    ap = [(h[0] + 0.4, top - 0.5), (h[0] + 3.6, top - 0.5), (h[0] + 5.2 + sway, G - 2.5), (h[0] + 3.0 + sway * 0.8, G - 1.6),
          (h[0] + 1.0 + sway * 0.7, G - 2.2)]
    pic.form([T(q) for q in ap], APRON, bias=0.2, lo=2)
    bib = [(n[0] + 0.6, n[1] + 2.0), (n[0] + 3.0, n[1] + 2.0), (h[0] + 3.4, top - 0.2), (h[0] + 0.8, top - 0.2)]
    pic.form([T(q) for q in bib], APRON, bias=0.25, lo=2)
    pic.crease([T((h[0] + 2.0, top + 2)), T((h[0] + 2.8 + sway * 0.6, G - 3))], APRON, 2)
    pic.line(T((h[0] - 3.4, top - 0.4)), T((h[0] + 0.6, top - 0.4)), APRON.r[2])
    # The ring of keys.
    kc = T((h[0] - 2.4, top + 1.2))
    pic.blob(kc[0], kc[1], 1.5, 1.5, KEY, sep=True)
    pic.px(kc[0], kc[1], DRESS.r[0])
    for j in range(3):
        a, b = T((h[0] - 2.4 + (j - 1) * 0.9, top + 2.4)), T((h[0] - 2.8 + (j - 1) * 1.3, top + 5.2))
        pic.tube([a, b], 1.2, 1.0, KEY)
        pic.px(b[0] + 1, b[1], KEY.r[2])


def _torso(ctx):
    """A narrow bodice, high-shouldered and stiff, buttoned to the throat;
    a starched collar."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hx, hy = L["hip"]
    nx, ny = L["neck"]
    pts = [(hx - 3.0, hy - 1.5), (hx - 3.2, hy - 4.0), (nx - 3.2, ny + 1.6), (nx - 2.2, ny - 0.4), (nx + 1.8, ny - 0.4),
           (nx + 3.0, ny + 2.0), (hx + 3.2, hy - 4.0), (hx + 3.0, hy - 1.5)]
    pic.form([T(q) for q in pts], DRESS, bias=0.05)
    pic.form([T((nx - 1.8, ny - 0.8)), T((nx + 2.2, ny - 0.6)), T((nx + 2.6, ny + 1.0)), T((nx - 1.6, ny + 1.2))], APRON, bias=0.3, lo=2)


def _head(ctx):
    """A long pale face in profile, the nose thin and sharp, eyes shut in
    two downward arcs, a small fixed smile; a great starched bonnet whose
    wings stand out behind and above her head."""
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]

    def Q(dx, dy):
        return T((h[0] + dx * r, h[1] + dy * r))

    pic.tube([T(L["neck"]), Q(-0.1, 0.6)], 2.4, 2.4, SKIN)
    # The bonnet's wings, behind the head.
    sway = math.sin(p.get("t", 0) * math.tau) * 0.08
    wing = [(-0.4, -0.6), (-1.2, -1.6 - sway), (-2.1, -1.9 - sway), (-2.4, -1.2), (-1.7, 0.2), (-2.2, 1.2), (-1.4, 1.3), (-0.6, 0.8)]
    pic.form([Q(*q) for q in wing], APRON, bias=0.15)
    pic.crease([Q(-0.7, -0.4), Q(-1.8, -1.4)], APRON, 1)
    pic.crease([Q(-0.8, 0.3), Q(-1.7, 0.9)], APRON, 1)
    # The face.
    face = [(-0.3, 0.4), (-0.2, -0.75), (0.4, -0.9), (0.85, -0.5), (0.95, -0.1), (1.2, 0.2), (0.95, 0.35), (1.0, 0.6),
            (0.85, 1.05), (0.3, 1.15), (-0.1, 0.9)]
    pic.form([Q(*q) for q in face], SKIN, bias=0.2, lo=2)
    # The bonnet's band over the crown, framing the face.
    band = [(-0.55, 1.0), (-0.65, -0.6), (-0.2, -1.15), (0.55, -1.15), (0.9, -0.85), (0.4, -0.7), (-0.15, -0.5), (-0.2, 0.9)]
    pic.form([Q(*q) for q in band], APRON, bias=0.2, lo=2)
    # Eyes shut, a fixed small smile, a dark brow.
    for dx in (0.45,):
        e = Q(dx, -0.15)
        pic.px(e[0], e[1], SHUT)
        pic.px(e[0] + 1, e[1] + 1, SHUT)
        pic.px(e[0] - 1, e[1] + 1, SHUT)
    pic.line(Q(0.25, -0.45), Q(0.75, -0.5), SHUT)
    pic.line(Q(0.55, 0.72), Q(0.9, 0.62), LIP)
    pic.px(*Q(0.5, 0.65), LIP)
    pic.px(*Q(0.35, 0.3), P.H("e8c0b8"))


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


SPEC = dict(leg=13.0, torso_len=11.0, head_r=4.4, arm=12.5, arm_w=2.0, leg_w=2.0, head_fwd=1.2, head_up=2.0, stride=2.0, shadow=9, sh_x=0.8,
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
