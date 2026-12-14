"""The Elder Grove (hth-boss-design: an ancient tree risen up).

The oldest tree of a dead wood, pulled up out of the ground and walking.
Its body is plates of grey-brown bark split by deep fissures; moss grows
in the cracks and pale fungus shelves out of its sides. In the hollow of
its trunk a seed-heart glows green. Its face is carved in the bark at the
top of the trunk: a heavy brow, two hollows with green light in them, a
long maw of wooden splinters that creaks open. Out of its head grows a
crown of dead branches, hung with moss and the antlered skulls of deer.
Its arms are boughs ending in root-fingers; its legs end in roots that
spread over the ground. It swings a young tree it tore up, root-ball,
stones and all.

Moves (BossDB "elder_grove"): the humanoid rows (humanoid.py).
"""
import math

from bosses import humanoid as H
from bosses import paint as B
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=28.0, shin=27.0, torso=40.0, upper=26.0, fore=25.0, hip_up=52.0, blade=76.0,
          head=(3.0, -12.0), shoulder=26.0, feet=20.0, hips=12.0, two_hand=13.0)
K = R.k
lerp, lerp2, pose, cone = H.lerp, H.lerp2, H.pose, H.cone

BARK = mat("8e7a62", "54463a", "28201c")
BARK_F = BARK.far(1)
WOOD = mat("a88a62", "6a5238", "34261a")
MOSS = mat("7ea04a", "4a722a", "223c16")
LEAF = mat("a8602e", "6a3418", "34160c")
FUNGUS = mat("efe2c4", "b8a27c", "6e5c40")
BONE = mat("eee4cc", "b2a68c", "6c624e")
STONE = mat("9a9a94", "5c5c58", "2c2c2a")
HOLLOW = mat("181610", "100e0a", "080604")
SAP = mat("eaffd8", "9cf07a", "3c9a34")
BLOOD = mat("6a2a1a", "441a10", "220c08")
HI = (234, 255, 214, 255)
MID = (150, 246, 116, 255)
DEEP = (60, 160, 52, 255)


def _branch(b, base, ang, ln, w, depth, seed, m, leaves=True):
    """A forking dead bough, its tips bare or with a few dead leaves."""
    a = math.radians(ang)
    tip = (base[0] + math.cos(a) * ln, base[1] + math.sin(a) * ln)
    b.slab(base, tip, w, max(1.2, w * 0.6), m, ao=1)
    if depth > 0:
        for k, da in enumerate((-28, 24)):
            j = lerp2(base, tip, 0.55 + 0.25 * k)
            _branch(b, j, ang + da + (seed % 3 - 1) * 6, ln * 0.55, w * 0.6, depth - 1, seed + k + 1, m, leaves)
    elif leaves and seed % 3 == 0:
        q = tip
        b.facet([(q[0] - 3, q[1]), (q[0], q[1] - 3.5), (q[0] + 3.5, q[1] + 0.5), (q[0] + 0.5, q[1] + 3)], LEAF, normal=(-0.5, -0.8),
                bias=0.1 * (seed % 3 - 1), ao=0)


def _crown(b, J, p, back):
    h = J["head"]
    turn = -p["fall"] * 90
    sw = math.sin(p["t"] * math.tau) * 2
    boughs = ((-12, -150, 34, 0), (-8, -122, 44, 1), (0, -95, 40, 2), (8, -70, 46, 3), (13, -38, 34, 4)) if back else \
             ((-6, -108, 28, 5), (6, -78, 30, 6))
    for dx, ang, ln, seed in boughs:
        base = (h[0] + dx, h[1] - 12)
        _branch(b, base, ang + turn + sw, ln, 6.0 if back else 4.5, 2 if back else 1, seed, BARK_F if back else BARK)
    if back:
        # Moss hanging in long strands off the boughs.
        for k, (dx, dy, ln) in enumerate(((-22, -26, 18), (-8, -36, 14), (14, -30, 20), (26, -18, 12))):
            top = (h[0] + dx, h[1] + dy)
            for j in range(3):
                x = top[0] - 2 + j * 2
                b.slab((x, top[1]), (x + sw * 0.5 + (j - 1), top[1] + ln * (0.6 + 0.2 * ((j + k) % 3))), 1.6, 0.8, MOSS.far(1), ao=0)


def _skull(b, at, s, p):
    """A deer's skull hung in the branches, antlers and all."""
    x, y = at
    for side in (-1, 1):
        a0 = (x + 2.5 * side * s, y - 3 * s)
        a1 = (x + 7 * side * s, y - 11 * s)
        a2 = (x + 12 * side * s, y - 15 * s)
        b.slab(a0, a1, 1.8 * s, 1.4 * s, BONE.far(1), ao=0)
        b.slab(a1, a2, 1.4 * s, 1.0 * s, BONE.far(1), ao=0)
        b.slab(lerp2(a0, a1, 0.6), (x + 3 * side * s, y - 14 * s), 1.2 * s, 0.9 * s, BONE.far(1), ao=0)
    b.plate([(x - 4 * s, y - 3 * s), (x + 4 * s, y - 3 * s), (x + 3 * s, y + 3 * s), (x + 1 * s, y + 8 * s), (x - 1 * s, y + 8 * s),
             (x - 3 * s, y + 3 * s)], BONE, tone=4, bevel=1, ao=1)
    for ex in (-1.8, 1.8):
        b.tone_px((x + ex * s, y), 0)
        b.tone_px((x + ex * s, y + 1 / K), 0)
        if p["eye"] > 0.4:
            b.glow((x + ex * s, y), DEEP)


def _roots(b, ft, near):
    m = BARK if near else BARK_F
    out = 1 if near else -1
    b.plate([(ft[0] - 12, ft[1] - 12), (ft[0] + 10, ft[1] - 12), (ft[0] + 13, ft[1] - 3), (ft[0] + 12, ft[1]), (ft[0] - 13, ft[1]),
             (ft[0] - 14, ft[1] - 5)], m, tone=2)
    for k, (dx, ln, ang) in enumerate(((-10, 14, 170), (-4, 10, 150), (6, 12, 20), (10, 16, 5) if near else (10, 10, 25))):
        a = math.radians(ang if out > 0 else 180 - ang)
        base = (ft[0] + dx, ft[1] - 2)
        tip = (base[0] + math.cos(a) * ln, min(G, base[1] + math.sin(a) * ln + 2))
        b.slab(base, tip, 4.0, 1.4, m, ao=0)


def _leg(b, J, near):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    m = BARK if near else BARK_F
    b.slab(hp, kn, 21.0, 18.0, m, bias=0.05)
    b.slab(kn, (ft[0], ft[1] - 8), 18.0, 16.0, m)
    for f in (0.3, 0.7):
        q0 = lerp2(hp, kn, f)
        b.tone_line((q0[0] - 2, q0[1] - 4), (q0[0] + 1, q0[1] + 6), 0)
    q = lerp2(kn, ft, 0.5)
    b.tone_line((q[0] + 3, q[1] - 7), (q[0] + 1, q[1] + 6), 0)
    b.chisel(kn, [(kn[0] - 9, kn[1]), (kn[0] - 4, kn[1] - 8), (kn[0] + 6, kn[1] - 6), (kn[0] + 9, kn[1] + 2), (kn[0], kn[1] + 7)], m,
             bias=0.1, ao=0)
    if near:
        b.facet([(kn[0] - 6, kn[1] + 4), (kn[0] + 4, kn[1] + 2), (kn[0] + 2, kn[1] + 9), (kn[0] - 5, kn[1] + 10)], MOSS, normal=(-0.4, -0.8),
                ao=0)
    _roots(b, ft, near)


def _torso(b, J, p):
    h, n = J["hip"], J["neck"]
    bot = h[1] + 6
    trunk = [(n[0] - 24, n[1] + 4), (n[0] - 14, n[1] - 8), (n[0] + 14, n[1] - 9), (n[0] + 25, n[1] + 3), (n[0] + 22, n[1] + 22),
             (h[0] + 22, bot), (h[0] - 20, bot), (n[0] - 22, n[1] + 24)]
    b.plate(trunk, BARK, tone=2)
    # Bark plates: long slabs split by fissures.
    for x0, x1, w, t in ((-18, -20, 9, 2), (-7, -6, 10, 3), (5, 7, 10, 3), (16, 17, 8, 2)):
        top = (n[0] + x0, n[1] - 6)
        bt = (h[0] + x1, bot - 2)
        b.plate([(top[0] - w / 2, top[1] + 2), (top[0] + w / 2, top[1]), (bt[0] + w / 2, bt[1] - 2), (bt[0] - w / 2, bt[1])], BARK, tone=t,
                bevel=1, ao=1)
    for x in (-12, -1, 11):
        b.tone_line((n[0] + x, n[1] - 4), (h[0] + x + 1, bot - 3), 0)
    # Moss in the cracks, fungus shelves on the side.
    b.facet([(n[0] - 24, n[1] + 6), (n[0] - 14, n[1] - 4), (n[0] - 8, n[1] + 2), (n[0] - 16, n[1] + 14), (n[0] - 23, n[1] + 18)], MOSS,
            normal=(-0.5, -0.8), bias=0.05)
    for k, (dx, dy, w) in enumerate(((22, 18, 9), (20, 26, 7), (-22, 30, 6))):
        q = (n[0] + dx, n[1] + dy)
        side = 1 if dx > 0 else -1
        b.facet([(q[0] - 2 * side, q[1] - 1), (q[0] + w * side, q[1] - 2.5), (q[0] + (w + 1) * side, q[1] + 0.5), (q[0], q[1] + 2)], FUNGUS,
                normal=(0, -1), bias=0.2, ao=1)
    # The hollow and its seed-heart.
    c = (n[0] + 2, n[1] + 18)
    hole = [(c[0] - 8, c[1] + 6), (c[0] - 9, c[1] - 3), (c[0] - 4, c[1] - 11), (c[0] + 3, c[1] - 12), (c[0] + 8, c[1] - 4), (c[0] + 8, c[1] + 6),
            (c[0], c[1] + 10)]
    b.facet(hole, WOOD, normal=(0.4, 0.8), up=0.4, sep=False, ao=0)
    inner = [(x + (c[0] - x) * 0.25, y + (c[1] - y) * 0.2) for x, y in hole]
    b.facet(inner, HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    core = p["core"]
    if core > 0.1:
        r = 4.0 + 2.0 * core
        b.chisel((c[0], c[1] - 1), [(c[0] - r, c[1]), (c[0] - r * 0.4, c[1] - r * 1.3), (c[0] + r * 0.6, c[1] - r * 0.9), (c[0] + r, c[1] + 0.5),
                                    (c[0], c[1] + r * 1.2)], SAP, bias=0.35 * core, sep=False, ao=0)
        b.glow(c, MID, spill=20 * core, strength=0.35 * core)
        for dx, dy in ((0, 0), (1, 0), (0, -1)):
            b.glow((c[0] + dx / K, c[1] - 1 + dy / K), HI)
    for k in range(3):
        y = c[1] - 7 + k * 6
        b.slab((c[0] - 10, y), (c[0] - 4, y + 2), 2.0, 1.4, WOOD, ao=0)
        b.slab((c[0] + 10, y - 1), (c[0] + 4, y + 2), 2.0, 1.4, WOOD, ao=0)
    b.streak((c[0] + 4, c[1] + 9), 10, SAP)


def _arm(b, J, near, p, part="all"):
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    m = BARK if near else BARK_F
    if part in ("all", "upper"):
        b.slab(sh, el, 17.0, 14.0, m)
        q = lerp2(sh, el, 0.5)
        b.tone_line((q[0] - 1, q[1] - 6), (q[0] + 2, q[1] + 5), 0)
        _branch(b, lerp2(sh, el, 0.3), -100 if near else -80, 14, 3.0, 1, 7 if near else 8, m)
    if part == "upper":
        return
    b.slab(el, hd, 14.0, 11.0, m)
    b.chisel(el, [(el[0] - 7, el[1]), (el[0] - 2, el[1] - 6), (el[0] + 6, el[1] - 3), (el[0] + 5, el[1] + 5), (el[0] - 3, el[1] + 6)], m, ao=0)
    f = hd
    b.plate([(f[0] - 8, f[1] - 6), (f[0] + 3, f[1] - 8), (f[0] + 9, f[1] - 2), (f[0] + 7, f[1] + 6), (f[0] - 7, f[1] + 5)], m,
            tone=3 if near else 2, bevel=1)
    for k in range(4):
        base = (f[0] - 6 + k * 4.2, f[1] + 4)
        b.slab(base, (base[0] + (k - 1.5) * 2.5, base[1] + 10 + (k % 2) * 3), 3.0, 1.2, m, ao=0)


def _head(b, J, p):
    h = J["head"]
    jaw = p["jaw"]
    face = [(h[0] - 15, h[1] + 14), (h[0] - 16, h[1] - 4), (h[0] - 11, h[1] - 14), (h[0] + 10, h[1] - 15), (h[0] + 16, h[1] - 4),
            (h[0] + 16, h[1] + 14)]
    b.plate(face, BARK, tone=3)
    b.facet([(h[0] - 15, h[1] + 14), (h[0] - 16, h[1] - 4), (h[0] - 11, h[1] - 14), (h[0] - 4, h[1] - 15), (h[0] - 5, h[1] + 14)], BARK,
            normal=(-0.6, 0.4), up=0.3, sep=False, ao=0)
    # The brow: a heavy ridge of bark.
    b.plate([(h[0] - 14, h[1] - 8), (h[0] + 2, h[1] - 6), (h[0] + 16, h[1] - 9), (h[0] + 16, h[1] - 4), (h[0] + 2, h[1] - 1),
             (h[0] - 14, h[1] - 3)], BARK, tone=4, bevel=1)
    # Eye hollows, green light in them.
    for ex, w in ((-7, 3.0), (8, 3.8)):
        b.facet([(h[0] + ex - w, h[1] - 3), (h[0] + ex + w, h[1] - 4), (h[0] + ex + w * 0.6, h[1] + 2), (h[0] + ex - w * 0.6, h[1] + 2.5)],
                HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    H.eye(b, (h[0] + 8, h[1] - 1.2), p["eye"], HI, MID, DEEP, K, spill=24)
    H.eye(b, (h[0] - 7, h[1] - 0.8), p["eye"] * 0.7, HI, MID, DEEP, K, spill=0)
    # The maw: a long split with wooden splinters for teeth.
    my = h[1] + 5
    g = 2 + jaw * 3.5
    b.facet([(h[0] - 9, my), (h[0] + 12, my - 1), (h[0] + 10, my + g + 2), (h[0] + 1, my + g + 4), (h[0] - 8, my + g + 2)], HOLLOW,
            normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    for k in range(6):
        x = h[0] - 7 + k * 3.4
        b.facet([(x, my - 0.5), (x + 1.8, my - 0.5), (x + 0.7, my + 2.5 + (k % 2) * 1.5)], WOOD, normal=(-0.3, -1), bias=0.2, ao=0)
        b.facet([(x + 1, my + g + 3), (x + 2.6, my + g + 3), (x + 1.6, my + g)], WOOD, normal=(-0.3, -1), ao=0)
    if jaw > 0.6:
        b.glow((h[0] + 2, my + g * 0.6), DEEP, spill=8, strength=0.3)
    b.tone_line((h[0] - 12, h[1] + 4), (h[0] - 13, h[1] + 12), 0)
    b.tone_line((h[0] + 14, h[1] + 2), (h[0] + 13, h[1] + 12), 0)


def _club(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = H.reach(b, g, d, R.blade, side=20.0, past=14.0, floor=4.0,
                extra=((23, 0), (21, -13), (19, 18), (17, -25), (13, 27), (-4, 10), (-4, -10)))
    b.slab(at(-18, 0), at(L - 4, 0), 7.0, 10.0, WOOD)
    b.tone_line(at(-16, -2), at(L - 6, -3), 5)
    for k in (0.3, 0.55):
        b.slab(at(L * k, 3), at(L * k + 6, 10), 3.0, 1.6, WOOD, ao=0)
    # The root ball: roots splayed out, stones caught in them.
    for k, (s, ln) in enumerate(((-16, 16), (-9, 20), (-2, 22), (6, 20), (13, 18), (18, 12))):
        a0 = at(L - 2, s * 0.3)
        a1 = at(L + ln * 0.7, s)
        a2 = at(L + ln, s * 1.3 + (k % 2 - 0.5) * 6)
        b.slab(a0, a1, 4.5, 3.0, WOOD, ao=1)
        b.slab(a1, a2, 3.0, 1.2, WOOD, ao=0)
    b.chisel(at(L + 4, 0), [at(L - 3, -8), at(L + 6, -11), at(L + 12, -3), at(L + 11, 7), at(L + 2, 10), at(L - 4, 4)], BARK, ao=1)
    for k, s, r in ((L + 9, -6, 3.5), (L + 5, 8, 3.0), (L + 14, 3, 2.8)):
        c = at(k, s)
        b.chisel(c, [(c[0] - r, c[1]), (c[0] - r * 0.3, c[1] - r), (c[0] + r, c[1] - r * 0.2), (c[0] + r * 0.4, c[1] + r)], STONE, ao=0)
    b.facet([at(L - 1, -6), at(L + 8, -9), at(L + 6, -2), at(L, -1)], MOSS, normal=(n[0], n[1]), bias=0.1, ao=0)


def draw(p):
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (DEEP, 0.3)
    J = H.fallen(H.skeleton(p, R), p)
    b.shadow(J["hip"][0] + p["fall"] * 24, 50 + p["fall"] * 20, ry=7, alpha=85)
    _crown(b, J, p, True)
    _skull(b, (J["head"][0] - 28, J["head"][1] - 26), 1.5, p)
    _leg(b, J, False)
    raised = J["hand_f"][1] < J["sh_f"][1] - 6 and not p["two"]
    if not raised:
        _arm(b, J, False, p, "upper" if p["two"] else "all")
    if raised:
        _arm(b, J, False, p)
    if p["sword_behind"]:
        _club(b, J, p)
    _leg(b, J, True)
    _torso(b, J, p)
    if p["two"]:
        _arm(b, J, False, p, "lower")
    _head(b, J, p)
    _crown(b, J, p, False)
    _skull(b, (J["head"][0] + 26, J["head"][1] - 28), 1.7, p)
    _arm(b, J, True, p, "upper")
    if p["smear"]:
        H.smear(b, J, p, SAP, HI, MID, DEEP, K)
    if not p["sword_behind"]:
        _club(b, J, p)
    _arm(b, J, True, p, "lower")
    if p["flame"]:
        H.flame(b, J["hand_f"], p, SAP, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9, ((150, 120, 84, 255), (100, 80, 56, 255), (190, 164, 120, 255)))
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return b.finish()


ANIMS = H.anims()
for fr in ANIMS["death"]:
    fr["bx"] -= 30 * fr["fall"]
