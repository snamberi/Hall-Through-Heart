"""The rot cultist: a stooped figure in a long hooded robe of mouldy green
and brown, frayed at the hem and stained, rope belted, two sickly green
points of light under the hood. Pale, spotted hands grip a crooked staff
hung with a glass jar of glowing rot. It lifts the staff while a ball of
green blight swells at its head, then casts it forward; struck, it reels;
it dies sinking into an empty heap of robes that breathes out green mist.
Seen as the world is (biped.py).
"""
import math

import monster_paint as P
from monsters import biped as B

SIZE = 96
G = P.GROUND
ROBE = P.ramp("7a8458", "545c3a", "363c26")
STAIN = P.ramp("7a6448", "584630", "3a2e20")
ROPE = P.ramp("c4ac78", "947c50", "665434")
HAND = P.ramp("e0dcc4", "b8b294", "848066")
WOOD = P.ramp("8a7050", "604c34", "3e3022")
GLASS = P.ramp("d8f0d0", "a0c8a0", "6a8a6c")
ROT = P.H("b4ff5a")
ROT_DIM = P.H("6ac83a")
VOID = P.H("141410")
CAP = P.ramp("e8c08a", "c0804a", "7a4a2a")       # the toadstools growing on it
SPOT = P.H("f4ecd8")
INNER = P.ramp("3a3a2a", "24241a", "141410")


def _skirt(ctx):
    """The robe from the rope belt down, flaring to a torn hem that drags
    on the ground in points; mould creeping up from it; the rope's end
    hanging. Then the toadstools sprouting from its humped back."""
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    h, n = L["hip"], L["neck"]
    sway = math.sin(p.get("t", 0) * math.tau) * 1.2 * p["walk"]
    top = h[1] - 2.0
    pts = [(h[0] - 3.6, top), (h[0] + 3.4, top), (h[0] + 5.0 + sway, G - 2.0), (h[0] + 5.6 + sway, G + 0.4), (h[0] + 3.4 + sway, G - 0.6),
           (h[0] + 1.8, G + 0.4), (h[0] - 0.2 + sway * 0.5, G - 0.8), (h[0] - 2.2, G + 0.4), (h[0] - 4.2 + sway * 0.3, G - 0.6),
           (h[0] - 6.2, G + 0.2), (h[0] - 5.6, G - 3.5)]
    m = pic.form([T(q) for q in pts], ROBE, bias=0.0)
    # Folds falling from the belt.
    for dx in (-1.5, 1.5):
        pic.crease([T((h[0] + dx, top + 1.5)), T((h[0] + dx * 1.6 + sway * 0.3, G - 2.5))], ROBE, 1)
    # Mould up from the hem.
    st = [(h[0] - 5.4, G - 0.5), (h[0] - 4.6, G - 4.5), (h[0] - 2.6, G - 3.0), (h[0] - 0.6, G - 5.5), (h[0] + 1.6, G - 3.0),
          (h[0] + 3.6, G - 4.0), (h[0] + 5.0 + sway, G - 0.5)]
    st_m = pic.form([T(q) for q in st], STAIN, sep=False, lo=1, hi=3)
    for dx, dy in ((-3.5, -2.0), (0.5, -3.0), (2.5, -1.5)):
        pic.px(*T((h[0] + dx, G + dy)), P.H("a8b878"))
    pic.tube([T((h[0] - 3.8, top + 0.5)), T((h[0] + 3.6, top + 0.2))], 1.6, 1.6, ROPE)
    pic.tube([T((h[0] + 2.0, top + 0.8)), T((h[0] + 2.6, top + 5.0))], 1.2, 1.0, ROPE)
    # Toadstools on the hump: two caps and a little one, pale spotted.
    for dx, dy, r in ((-6.2, 2.4, 2.2), (-6.4, 6.4, 1.5)):
        c = T((n[0] + dx, n[1] + dy))
        stem = (c[0] + 1.2, c[1] + 1.6)
        pic.tube([stem, (c[0] + 0.2, c[1] + 0.2)], 1.4, 1.2, P.ramp("f0e8d0", "d0c4a4", "9a8e74"), sep=False)
        cap = [(c[0] - r - 0.6, c[1] + 0.6), (c[0] - r * 0.7, c[1] - r * 0.7), (c[0], c[1] - r * 0.95), (c[0] + r * 0.8, c[1] - r * 0.5),
               (c[0] + r * 0.9, c[1] + 0.2), (c[0], c[1] + 0.4)]
        pic.form(cap, CAP, bias=0.25)
        pic.px(c[0] - r * 0.4, c[1] - r * 0.4, SPOT)
        if r > 2:
            pic.px(c[0] + r * 0.3, c[1] - r * 0.5, SPOT)


def _torso(ctx):
    """A stooped back humped under the robe, the chest sunk."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hx, hy = L["hip"]
    nx, ny = L["neck"]
    pts = [(hx - 3.8, hy - 1.0), (hx - 4.4, hy - 5.0), (nx - 4.6, ny + 2.0), (nx - 3.0, ny - 1.0), (nx + 1.5, ny - 1.0),
           (nx + 3.4, ny + 2.0), (nx + 2.6, ny + 5.5), (hx + 3.4, hy - 3.0), (hx + 3.4, hy - 0.5)]
    pic.form([T(q) for q in pts], ROBE, bias=0.05)
    pic.crease([T((nx - 2.0, ny + 1.5)), T((nx - 2.6, ny + 5.0)), T((hx - 2.0, hy - 2.5))], ROBE, 1)


def _head(ctx):
    """A deep cowl, its peak drooping forward over the face like a wilted
    leaf; inside it only darkness and two sickly green lights."""
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]

    def Q(dx, dy):
        return T((h[0] + dx * r, h[1] + dy * r))

    hood = [(-1.2, 1.0), (-1.25, -0.2), (-0.7, -1.0), (0.2, -1.25), (0.9, -1.05), (1.45, -0.55), (1.6, 0.1), (1.3, 0.2),
            (1.0, 0.95), (0.2, 1.15)]
    pic.form([Q(*q) for q in hood], ROBE, bias=0.15)
    inner = [(0.2, -0.35), (1.0, -0.2), (1.1, 0.6), (0.9, 1.0), (0.3, 0.9), (0.05, 0.3)]
    pic.form([Q(*q) for q in inner], INNER, sep=False, lo=1, hi=2)
    # The peak's lit edge over the opening.
    pic.line(Q(0.1, -0.45), Q(1.35, -0.3), ROBE.r[4])
    if p["eye"] > 0.5:
        for dx in (0.45, 0.85):
            pic.glow(*Q(dx, 0.2), ROT)
        pic.glow(*Q(0.45, 0.4), ROT_DIM)


def _staff(ctx):
    """A crooked staff, the glass jar of rot swinging from its hook; the
    blight swelling at its head or flung ahead."""
    pic, J, T, p = ctx["pic"], ctx["J"], ctx["T"], ctx["p"]
    g = J["hand_n"]
    a = math.radians(p["swing"]) - T.angle
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    foot = (g[0] - ux * 9, g[1] - uy * 9)
    bend = (g[0] + ux * 7 + nx * 1.0, g[1] + uy * 7 + ny * 1.0)
    top = (g[0] + ux * 11 + nx * 3.0, g[1] + uy * 11 + ny * 3.0)
    pic.bone([foot, g, bend, top], [1.6, 1.6, 1.5, 1.2], WOOD)
    jar = (top[0] + 1.5, top[1] + 4.0)
    pic.line(top, (jar[0], jar[1] - 2.2), ROPE.r[1], solid_only=False)
    pic.blob(jar[0], jar[1], 1.8, 2.2, GLASS, sep=True)
    pic.glow(jar[0], jar[1] + 0.5, ROT_DIM)
    pic.glow(jar[0] - 0.5, jar[1] + 1.2, ROT)
    pic.blob(g[0], g[1], 1.6, 1.5, HAND, sep=True)
    pic.px(g[0] + 0.5, g[1] - 0.5, STAIN.r[1])
    ball = p.get("ball", 0)
    if ball and not p.get("cast"):
        r = 1.2 + ball * 2.4
        for dx in range(-4, 5):
            for dy in range(-4, 5):
                d = dx * dx + dy * dy
                if d <= r * r:
                    pic.glow(top[0] + dx, top[1] - r + dy, ROT if d <= (r * 0.5) ** 2 else ROT_DIM)
    if p.get("cast"):
        x = top[0] + 4 + p["cast"] * 20
        y = top[1] + p["cast"] * 4
        if x + 4 < P.F - 2:
            for dx in range(-3, 4):
                for dy in range(-3, 4):
                    d = dx * dx + dy * dy
                    if d <= 7:
                        pic.glow(x + dx, y + dy, ROT if d <= 2 else ROT_DIM)
            for k in range(4):
                pic.glow(x - 5 - k * 2, y + (k % 2) - 1, ROT_DIM)


def _foot(ctx, ft, near):
    pass


SPEC = dict(leg=10.5, torso_len=10.0, head_r=4.6, arm=11.0, arm_w=2.4, leg_w=2.0, head_fwd=2.2, head_up=1.0, stride=2.2, shadow=9, sh_x=1.0,
            sh_y=2.0, skin=HAND, arm_mat=ROBE, leg_mat=ROBE, hand_mat=HAND, torso=_torso, head_draw=_head, foot=_foot, over_legs=_skirt,
            near_gear=_staff, fall_dir=-1, lie=3.0, arm_swing=0.3)


def _heap(p):
    """An empty heap of robes breathing out green mist."""
    pic = P.Pic()
    k = p["heap"]
    cx = 47
    pic.shadow(cx, 12, alpha=55)
    pic.blob(cx, G - 3 - (1 - k) * 4, 10, 3.2 + (1 - k) * 4, ROBE, bias=0.1)
    pic.blob(cx + 6, G - 4.5 - (1 - k) * 5, 3.5, 3.0, ROBE, sep=True)
    pic.blob(cx - 3, G - 2, 5, 1.6, STAIN, sep=False)
    pic.tube([(cx - 14, G - 1.5), (cx + 2, G - 3)], 1.6, 1.4, WOOD)
    for j in range(7):
        ang = j * 0.9 + k * 2
        d = 3 + k * 8 + (j % 3)
        pic.glow(cx + math.cos(ang) * d, G - 8 - k * 6 - (j % 4) * 2, ROT_DIM if j % 2 else P.H("8ae05a"))
    return pic.finish()


def _anims():
    a = B.standard_anims()
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["t"] = k / len(frames)
            f["swing"] = -82
            f["hand"] = (5.0, 6.0)
            f["far_hand"] = (2.0, 8.0)
            f["lean"] = f.get("lean", 0) + 1.5
    for f in a["walk"]:
        f["walk"] = 0.6
    a["windup"] = [dict(f, swing=-82 - k * 4, hand=(4 - k * 0.2, 5 - k * 1.6), ball=k / 5, lean=1.0 - k * 0.3) for k, f in enumerate(a["windup"])]
    a["lunge"] = [dict(f, swing=-40 + k * 6, hand=(9, 1 + k), cast=c, lean=2.5, stance=1) for k, (f, c) in enumerate(zip(a["lunge"], (0.15, 0.5, 0.9, 0, 0, 0)))]
    death = [dict(a["death"][0], lean=-1), dict(a["death"][1], fall=0, crouch=2), dict(a["death"][2], fall=0, crouch=5, lean=2)]
    death += [B.pose(heap=v) for v in (0.0, 0.3, 0.6, 0.85, 1.0)]
    a["death"] = death
    a["rest"] = [dict(f, sit=0.0, crouch=1.0, eye=(1.0 if k < 2 else 0.0)) for k, f in enumerate(a["rest"])]
    return a


ANIMS = _anims()


def draw(p):
    if "heap" in p:
        return _heap(p)
    return B.draw(SPEC, p)
