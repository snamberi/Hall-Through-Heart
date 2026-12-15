"""The rotten corpse: a dead villager walking, grey-green swollen flesh,
ribs showing through a tear in a filthy shirt, trousers tied with rope and
ripped at the knee, bare feet, lank hair, one eye clouded white and the jaw
hanging slack. Flies circle it. It shambles with its arms out, lurches and
claws downward; struck, it sags back; it dies pitching forward onto its
face and lying still. Seen as the world is (biped.py).
"""
import math

import monster_paint as P
from monsters import biped as B

SIZE = 96
SKIN = P.ramp("c0c47e", "8e9656", "5e683a")
SHIRT = P.ramp("aa9c78", "7c6e52", "544a38")
PANTS = P.ramp("7a7a90", "545468", "363648")
ROPE = P.ramp("c8b07a", "9a8250", "6a5634")
HAIR = P.ramp("54483a", "3a3028", "241e18")
DARK = P.H("2a1e1a")
CLOUD = P.H("e8ece0")
FLY = P.H("1e1a22")


def _torso(ctx):
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hip, neck = L["hip"], L["neck"]
    hx, hy, nx, ny = hip[0], hip[1], neck[0], neck[1]
    # Bloated: round-shouldered, the swollen belly pushing the filthy
    # shirt out over the rope, the back bowed.
    pts = [(hx - 4.0, hy + 1.0), (hx - 4.6, hy - 3.5), (nx - 4.0, ny + 2.5), (nx - 2.0, ny - 1.0), (nx + 2.0, ny - 0.6),
           (nx + 4.0, ny + 2.5), (hx + 4.6, hy - 5.5), (hx + 5.6, hy - 2.0), (hx + 4.0, hy + 1.0), (hx + 2.0, hy + 2.4),
           (hx + 0.5, hy + 1.2), (hx - 1.0, hy + 2.6), (hx - 2.6, hy + 1.4)]
    pic.form([T(q) for q in pts], SHIRT, bias=-0.1)
    pic.crease([T((hx + 0.5, hy - 1.0)), T((hx + 3.5, hy - 0.8)), T((hx + 5.0, hy - 2.0))], SHIRT, 1)
    pic.crease([T((nx - 1.0, ny + 1.0)), T((nx - 1.6, ny + 4.5)), T((hx - 1.0, hy - 2.5))], SHIRT, 1)
    stain = T((hx + 2.0, hy - 4.0))
    pic.blob(stain[0], stain[1], 1.8, 1.2, P.far(SHIRT, 2), sep=False)
    # A tear across the chest, ribs beneath.
    rip = [(neck[0] + 0.5, neck[1] + 2.5), (neck[0] + 3.8, neck[1] + 2.0), (neck[0] + 3.6, neck[1] + 5.5), (neck[0] + 1.0, neck[1] + 5.0)]
    pic.poly([T(q) for q in rip], SKIN, sep=True, lo=2)
    for k in range(2):
        a, b2 = T((neck[0] + 1.0, neck[1] + 3.2 + k * 1.3)), T((neck[0] + 3.2, neck[1] + 3.0 + k * 1.3))
        pic.line(a, b2, SKIN.r[1])
    # Hem in tatters, rope belt.
    for k, dx in enumerate((-3.5, -1.0, 1.5, 3.5)):
        a, b2 = T((hip[0] + dx, hip[1] - 0.5)), T((hip[0] + dx + 0.5, hip[1] + 1.5 + (k % 2)))
        pic.tube([a, b2], 2.0, 1.0, SHIRT)
    pic.tube([T((hip[0] - 4.0, hip[1] + 0.5)), T((hip[0] + 4.4, hip[1] + 0.2))], 1.6, 1.6, ROPE)


def _over_legs(ctx):
    """The near trouser leg ripped at the knee."""
    pic, J = ctx["pic"], ctx["J"]
    k = J["knee_n"]
    pic.blob(k[0] + 0.3, k[1], 1.5, 1.6, SKIN, sep=True)


def _head(ctx):
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    m = p["mouth"] * 0.6

    def Q(dx, dy):
        return T((h[0] + dx * r, h[1] + dy * r))

    pic.poly([Q(-0.9, -0.6), Q(0.4, -1.0), Q(-0.2, 0.8), Q(-0.9, 1.4), Q(-1.25, 0.6)], HAIR)
    n0, n1 = T(L["neck"]), T((h[0] - 0.5, h[1] + r * 0.5))
    pic.tube([n0, n1], 3.2, 3.0, SKIN)
    # A puffy, sagging face in profile: a low brow, a swollen cheek, a
    # blunt nose, the jaw hanging slack under it.
    pts = [(-0.9, 0.1), (-0.6, -0.8), (0.15, -1.0), (0.75, -0.7), (0.95, -0.3), (0.85, -0.12), (1.12, 0.25), (0.9, 0.42),
           (0.95, 0.62), (0.8, 0.75 + m), (0.85, 1.05 + m), (0.25, 1.15 + m), (-0.25, 0.9), (-0.7, 0.6)]
    pic.form([Q(*q) for q in pts], SKIN, bias=0.05)
    pic.crease([Q(0.0, 0.25), Q(0.35, 0.62), Q(0.6, 0.66)], SKIN, 1)
    pic.line(Q(0.45, 0.68), Q(0.85, 0.7), DARK)
    if m > 0.2:
        pic.line(Q(0.5, 0.8 + m * 0.5), Q(0.8, 0.8 + m * 0.5), DARK)
    # One eye clouded white under a heavy lid, the other a dark hollow.
    e = Q(0.5, -0.2)
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        pic.px(e[0] + dx, e[1] + dy, DARK)
    pic.line(Q(0.25, -0.45), Q(0.85, -0.42), SKIN.r[1])
    if p["eye"] > 0.5:
        pic.px(e[0], e[1], CLOUD)
        pic.px(e[0] + 1, e[1], P.H("b8bca8"))
    sore = Q(-0.3, 0.2)
    pic.px(sore[0], sore[1], P.H("7a4a3a"))
    # Lank strands over the brow.
    for dx in (-0.1, 0.25):
        a, b = T((h[0] + r * dx - 0.5, h[1] - r * 0.9)), T((h[0] + r * dx + 0.5, h[1] - r * 0.1))
        pic.line(a, b, HAIR.r[1])
    # Flies circling.
    if p["eye"] > 0.5 or p["fall"] < 1:
        for k in range(3):
            a = p["t"] * math.tau + k * 2.1
            x = h[0] + math.cos(a) * (r + 3) - 1
            y = h[1] - r * 0.6 + math.sin(a * 2) * 2.5 - k
            pic.glow(*T((x, y)), FLY)


def _foot(ctx, ft, near):
    pic, T, L = ctx["pic"], ctx["T"], ctx["L"]
    lf = L["foot_n" if near else "foot_f"]
    toe = T((lf[0] + 2.4, lf[1] - 0.2))
    pic.tube([ft, toe], 2.8, 2.0, SKIN if near else P.far(SKIN))


SPEC = dict(leg=10.0, torso_len=11.0, head_r=5.0, arm=11.5, arm_w=2.6, leg_w=3.1, head_fwd=2.5, head_up=2.0, stride=2.4, shadow=10,
            sh_x=1.0, sh_y=2.4, skin=SKIN, leg_mat=PANTS, torso=_torso, head_draw=_head, foot=_foot, over_legs=_over_legs, arm_swing=0.3,
            fall_dir=-1, lie=3.8)


def _anims():
    a = B.standard_anims()
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["t"] = k / len(frames)
    for row in ("idle", "walk"):
        for k, f in enumerate(a[row]):
            f["lean"] = 2.5
            f["hand"] = (9.0 - (k % 2) * 0.5, 4.0 + (k % 2) * 0.5)
            f["far_hand"] = (10.0, 3.5)
            f["mouth"] = 0.7
    for k, f in enumerate(a["walk"]):
        f["walk"] = 0.75
        f["by"] = 0.9 * abs(math.sin(k / 8 * math.tau))
    a["windup"] = [dict(f, hand=(6 - k * 0.6, 0 - k * 1.6), far_hand=(7 - k * 0.6, -1 - k * 1.6), lean=2.0 - k * 0.5) for k, f in enumerate(a["windup"])]
    a["lunge"] = [dict(f, hand=h, far_hand=(h[0] - 1, h[1] - 1.5), lean=3.5) for f, h in zip(a["lunge"], [(10, -3), (11, 4), (10, 9), (9, 8), (9, 6), (9, 4)])]
    a["hurt"] = [dict(f, lean=-2) for f in a["hurt"]]
    # Pitching forward onto its face.
    a["death"] = [dict(f, lean=1.0 + k, hand=(9, 6), far_hand=(9, 5)) for k, f in enumerate(a["death"])]
    a["scratch"] = [dict(f, hand=(9, 4), far_hand=(3, -7 + (k % 2)), mouth=0.7, lean=2.5) for k, f in enumerate(a["scratch"])]
    a["stretch"] = [dict(f, lean=2.5) for f in a["stretch"]]
    return a


ANIMS = _anims()


def draw(p):
    return B.draw(SPEC, p)
