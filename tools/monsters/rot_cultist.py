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


def _skirt(ctx):
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    h = L["hip"]
    sway = math.sin(p.get("t", 0) * math.tau) * 1.2 * p["walk"]
    top = h[1] - 2.0
    pts = [(h[0] - 3.5, top), (h[0] + 3.5, top), (h[0] + 5.5 + sway, G - 0.5), (h[0] + 3.5 + sway, G + 0.5), (h[0] + 1.5, G - 0.5),
           (h[0] - 0.5 + sway * 0.5, G + 0.5), (h[0] - 3.0, G - 0.5), (h[0] - 5.0 + sway * 0.3, G + 0.5), (h[0] - 6.0, G - 1.0)]
    pic.poly([T(q) for q in pts], ROBE)
    # Stains creeping up from the hem.
    st = [(h[0] - 4.5, G - 1.0), (h[0] - 3.0, G - 5.0), (h[0] - 1.0, G - 3.0), (h[0] + 1.0, G - 6.0), (h[0] + 3.0, G - 2.5), (h[0] + 4.5 + sway, G - 1.0)]
    pic.poly([T(q) for q in st], STAIN, sep=False)
    pic.tube([T((h[0] - 3.8, top + 0.5)), T((h[0] + 3.8, top + 0.2))], 1.6, 1.6, ROPE)
    pic.tube([T((h[0] + 2.0, top + 0.8)), T((h[0] + 2.6, top + 5.0))], 1.2, 1.0, ROPE)


def _torso(ctx):
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hip, neck = L["hip"], L["neck"]
    pic.tube([T((hip[0], hip[1] - 2)), T(neck)], 6.4, 7.0, ROBE, bias=-0.05)


def _head(ctx):
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    hood = [(h[0] - r * 1.1, h[1] + r * 0.9), (h[0] - r * 1.1, h[1] - r * 0.3), (h[0] - r * 0.2, h[1] - r * 1.1), (h[0] + r * 0.8, h[1] - r * 0.8),
            (h[0] + r * 1.2, h[1] + r * 0.1), (h[0] + r * 0.9, h[1] + r * 1.0)]
    pic.poly([T(q) for q in hood], ROBE, bias=0.1)
    # The dark inside of the hood and two sickly lights.
    inner = [(h[0] + r * 0.15, h[1] - r * 0.4), (h[0] + r * 0.95, h[1] - r * 0.15), (h[0] + r * 0.85, h[1] + r * 0.85), (h[0] + r * 0.2, h[1] + r * 0.7)]
    pic.poly([T(q) for q in inner], P.ramp("3a3a2a", "24241a", "141410"), sep=False, lo=0, hi=1)
    if p["eye"] > 0.5:
        for dx in (0.4, 0.75):
            pic.glow(*T((h[0] + r * dx, h[1] + r * 0.15)), ROT)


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
