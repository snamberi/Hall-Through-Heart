"""The Frostwarden (hth-boss-design: a hunched golem of stone and ice).

Drawn from the user's example of it (December 2026). A guardian of dark
stone grown through with ice, hunched like a great ape under its own
weight. Its head sits low between two slab shoulders: a broad block of
stone with a heavy scowling brow, two burning ice eyes, a broad nose and a
wide mouth of clenched teeth lit blue from inside. Blue crystals grow out
of its back and shoulders, the tallest higher than its head, and out of
each thigh and forearm. A heart of ice is set in the middle of its chest,
and glowing cracks run from it over the plates of its chest and belly. A
leather belt with a gold buckle; short legs of stacked stone on broad feet
with blocky toes; long arms ending in great fists, runes burning on the
free one. It swings a maul: a boulder on a wrapped haft, crystals grown out
of its top and runes cut in its face.

Every part is laid in the body's own frame (O), so when it falls in death
the whole of it turns together. The cracks and runes burn with its heart
(`core`): dark while it sleeps and once it dies.

Moves (BossDB "frostwarden"): the humanoid rows (humanoid.py).
"""
import math

from bosses import facets as F
from bosses import humanoid as H
from bosses import paint as B
from bosses.facets import O, Os, TURN, ang_of, block, bough, eye, face, flat, front, lerp2, light, limb, prism, rock, solid, unit
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=24.0, shin=24.0, torso=34.0, upper=25.0, fore=25.0, hip_up=46.0, blade=70.0,
          head=(4.0, -9.0), shoulder=31.0, feet=22.0, hips=14.0, two_hand=13.0)
K = R.k

STONE = mat("878c99", "40444f", "16181f")    # dark stone, a cold blue in its light
STONE_F = STONE.far(1)
ICE = mat("ecfcff", "3aa2f2", "123e9c", out="1c50aa")      # the crystals, edged in their own blue
GLOW = mat("eefcff", "7ed2ff", "2a7ede", glint="ffffff")   # the light in its cracks and runes
HOLLOW = mat("161c2c", "0e121e", "060810")
TEETH = mat("eef6fc", "a2b6ca", "46546a")
LEATHER = mat("5e4636", "3a2a24", "1c1410")
GOLD = mat("f2cc76", "a87e3a", "4a3216")
WOOD = mat("9a6a44", "5c3e2c", "2a1a10")
HI = (236, 252, 255, 255)
MID = (120, 210, 255, 255)
DEEP = (40, 120, 220, 255)

# Crystals: where each grows from, its angle in degrees in the body's
# frame (-90 straight up), its length and its width.
BACK = ((-6, -10, -88, 24, 8), (-18, -8, -101, 36, 12), (20, -8, -74, 26, 10))     # from the neck
NEAR_SH = ((2, -13, -88, 13, 7), (8, -14, -64, 21, 9), (14, -11, -38, 14, 7), (18, -7, -16, 9, 5))   # from the shoulder
FAR_SH = ((-2, -13, -94, 13, 7), (-8, -14, -116, 23, 10), (-14, -11, -142, 15, 7), (-18, -7, -162, 9, 5))
# The slabs of the shoulder, for the near side (mirrored for the far one):
# the great slab's top, and the plate under it.
SLAB = ((-19, -13), (-9, -17), (6, -16.5), (15, -12.5), (19.5, -6.5), (14, -2.5), (-7, -3.5), (-18.5, -7.5))
LAME = ((-1, -2), (14, -2.5), (20, 3), (16.5, 9), (1, 7.5))
# Runes: strokes in a forearm's own frame, burning blue.
RUNES = ((((0, -2.2), (0, 2.2)), ((0, -0.8), (2.0, -2.2))),
         (((-1.2, -2.2), (1.2, 2.2)), ((1.2, -2.2), (-1.2, 2.2))),
         (((0, -2.2), (0, 2.2)), ((0, -2.2), (1.9, -0.8)), ((1.9, -0.8), (0, 0.5))))
# Eyes slanted in a scowl, the left one's top edge falling toward the nose.
EYE_L = ("dm     ",
         "mhhm   ",
         "dmhhhmd",
         " ddmmd ")
EYE_R = tuple(r[::-1] for r in EYE_L)


def _crack(b, pts, p, spill=6.0, strength=0.3):
    """A crack lit from inside, burning with the heart: its first point
    hottest, its light on the stone round it."""
    c = p["core"]
    t = 1 + int(round(2 * c))
    F.inlay(b, pts, GLOW, t)
    F.inlay(b, [pts[0], pts[0]], GLOW, t + 1)
    if spill and c > 0.2:
        light(b, (sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)), MID, spill * c, strength)


def _crystal(b, base, ang, ln, w, p, frame=True, glow=0.45):
    """One of its crystals, and the light it gives the stone round it."""
    tip = prism(b, base, ang, ln, w, ICE, frame=frame)
    if glow and p["core"] > 0.2:
        light(b, lerp2(base, tip, 0.35), MID, ln * glow * p["core"], 0.22)
    return tip


def _back(b, J, p):
    """The great crystals growing out of its back, behind the head."""
    n = J["neck"]
    for dx, dy, a, ln, w in BACK:
        _crystal(b, O(n, dx, dy), a, ln, w, p, glow=0.5)


def _pauldron(b, J, near, p):
    """The slab of the shoulder jutting out sideways, a plate under it,
    crystals growing out of its top."""
    s = J["sh_n"] if near else J["sh_f"]
    o = 1 if near else -1

    def M(pts):
        return Os(s, [(x * o, y) for x, y in pts])

    block(b, M(LAME), 6.0, STONE.far(1), tone=3, ao=2)
    block(b, M(SLAB), 11.0, STONE, tone=4, ao=2)
    _crack(b, M(((0, -13), (3, -9), (9, -10), (12, -5))), p)
    _crack(b, M(((-4, 0), (-2, 4), (3, 5), (5, 8))), p, spill=0)
    for dx, dy, a, ln, w in (NEAR_SH if near else FAR_SH):
        _crystal(b, O(s, dx, dy), a, ln, w, p)


def _torso(b, J, p):
    n, hp = J["neck"], J["hip"]
    core = p["core"]
    t = TURN[2]
    # The barrel of the chest; plates over the belly, the pelvis under the belt.
    rock(b, O(n, 1.0, 14.0), 26.0, 17.5, t, STONE, seed=3, bevel=0.28, cut0=0.36, chip=0.3)
    rock(b, O(hp, -9.5, -12.0), 11.0, 7.0, t + 0.08, STONE, seed=5, bevel=0.4, lift=(-0.1, 0.24), cut0=0.36, chip=0.4)
    rock(b, O(hp, 10.5, -12.5), 11.6, 7.0, t - 0.06, STONE, seed=7, bevel=0.4, lift=(-0.1, 0.24), cut0=0.36, chip=0.4)
    rock(b, O(hp, 1.0, 5.4), 17.5, 6.2, t, STONE, seed=17, bevel=0.4, cut0=0.3)
    rock(b, O(hp, 2.0, 11.0), 8.4, 5.2, t, STONE, seed=19, bevel=0.42, cut0=0.36)
    # Two great plates either side of the heart.
    rock(b, O(n, -12.6, 8.0), 13.0, 10.8, t + 0.12, STONE, seed=11, bevel=0.42, lift=(-0.1, 0.24), cut0=0.4, chip=0.4)
    rock(b, O(n, 14.6, 7.6), 13.4, 10.8, t - 0.1, STONE, seed=13, bevel=0.42, lift=(-0.1, 0.24), cut0=0.4, chip=0.4)
    # Cracks running out from the heart, lit from inside.
    for pts in (((-7, 15), (-13, 10), (-17, 12), (-23, 6)), ((9, 15), (15, 9), (21, 11), (26, 6)), ((-7, 25), (-11, 28), (-17, 27)),
                ((9, 25), (13, 29), (12, 33)), ((1, 30), (-1, 33), (1, 36))):
        _crack(b, Os(n, pts), p, spill=8, strength=0.34)
    for pts in (((-12, -15), (-8, -11), (-12, -7), (-9, -4)), ((12, -16), (15, -11), (11, -7))):
        _crack(b, Os(hp, pts), p, spill=7, strength=0.34)
    # The heart of ice, set deep in a socket of the chest.
    c = O(n, 1.0, 19.0)
    face(b, Os(c, [(0, -11.2), (9.8, -3.6), (8.4, 5.0), (0, 12.0), (-8.4, 5.0), (-9.8, -3.6)]), HOLLOW, 1, sep=True)
    gem = Os(c, [(0, -9.4), (8.0, -3.0), (6.8, 4.2), (0, 10.2), (-6.8, 4.2), (-8.0, -3.0)])
    b.chisel(O(c, -1.4, -2.0), gem, ICE, bias=-0.5 + 0.6 * core, sep=True, ao=0, ridge=core > 0.3)
    if core > 0.1:
        light(b, c, MID, 30 * core, 0.55 * core)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1), (2, 0), (0, 2)):
            b.glow(O(c, -1.8 + dx / K, -3.0 + dy / K), HI)
    # The belt, a gold buckle on it.
    belt = Os(hp, [(-25.5, -5.4), (25.5, -8.0), (26.0, -2.2), (-25.0, 0.6)])
    solid(b, [belt], LEATHER, ao=2)
    front(b, belt, LEATHER, tone=3, band=0.62)
    bc = O(hp, 2.5, -3.6)
    frame = Os(bc, [(-5.2, -3.9), (5.2, -4.3), (5.2, 3.5), (-5.2, 3.9)])
    solid(b, [frame], GOLD, ao=1)
    front(b, frame, GOLD, tone=4, band=0.6)
    face(b, Os(bc, [(-3.0, -2.0), (3.0, -2.3), (3.0, 1.7), (-3.0, 2.0)]), LEATHER, 1, sep=True)
    b.slab(O(bc, -3.0, 0), O(bc, 1.8, -0.1), 1.3, 1.3, GOLD, ao=0)


def _head(b, J, p):
    h = J["head"]
    jaw = p["jaw"]
    t = TURN[2]
    # The skull: a broad block of stone, a plate over its crown.
    rock(b, O(h, 0.0, -1.2), 18.0, 11.0, t, STONE, seed=31, bevel=0.3, lift=(-0.06, 0.22), cut0=0.42, chip=0.4)
    block(b, Os(h, [(-10.5, -13.8), (2, -15.6), (11.5, -13.8), (9, -10.8), (-8.5, -10.5)]), 2.6, STONE, tone=4, ao=1)
    _crack(b, Os(h, [(-1, -14.8), (1.5, -12.4), (-0.5, -10.0)]), p, spill=5)
    _crystal(b, O(h, -6.0, -13.0), -104, 7.0, 4.4, p, glow=0)
    # The mouth: a wide gap of clenched teeth lit blue from inside; the jaw
    # drops away under it when it roars.
    jd = jaw * 3.6
    face(b, Os(h, [(-11.0, 4.0), (11.2, 3.6), (10.8, 10.2 + jd), (-10.6, 10.6 + jd)]), GLOW if p["eye"] > 0.3 else HOLLOW, 1)
    light(b, O(h, 0.4, 7.0 + jd / 2), MID, 10 + 7 * jaw, (0.32 + 0.2 * jaw) * max(0.3, p["eye"]))
    rock(b, O(h, 0.3, 13.4 + jd), 16.5, 4.2, t, STONE, seed=33, bevel=0.4, ao=1, chip=0.7)
    # Fangs: a row hanging from the skull and a row standing up from the
    # jaw, set between each other, the corner ones longest.
    for k in range(6):
        x = -10.2 + k * 3.45
        ln = 4.4 if k in (0, 5) else 3.4 + 0.5 * (k % 2)
        flat(b, Os(h, [(x, 4.1), (x + 2.8, 4.0), (x + 2.6, 4.0 + ln * 0.62), (x + 1.4, 4.0 + ln), (x + 0.2, 4.1 + ln * 0.62)]), TEETH,
             tone=4, band=0.0, ao=0)
    for k in range(5):
        x = -8.5 + k * 3.45
        ln = 3.6 if k in (0, 4) else 3.0 + 0.4 * (k % 2)
        flat(b, Os(h, [(x + 0.1, 10.6 + jd), (x + 2.8, 10.5 + jd), (x + 2.6, 10.5 + jd - ln * 0.6), (x + 1.4, 10.5 + jd - ln),
                       (x + 0.2, 10.6 + jd - ln * 0.6)]), TEETH, tone=3, band=0.0, ao=0)
    # Eye sockets under a heavy brow set in a scowl, a broad nose.
    face(b, Os(h, [(-12.0, -4.2), (-2.8, -1.6), (-2.8, 1.4), (-11.4, 0.6)]), HOLLOW, 1, sep=True)
    face(b, Os(h, [(3.4, -1.6), (12.6, -4.2), (12.2, 0.6), (3.4, 1.4)]), HOLLOW, 1, sep=True)
    rock(b, O(h, 0.3, 1.0), 4.2, 2.8, t, STONE, seed=35, bevel=0.45, ao=1)
    for dx in (-1.8, 2.0):
        face(b, Os(h, [(dx - 0.7, 2.6), (dx + 0.7, 2.6), (dx + 0.7, 3.5), (dx - 0.7, 3.5)]), HOLLOW, 1)
    rock(b, O(h, -7.0, -5.2), 8.4, 3.0, t + 0.28, STONE, seed=37, bevel=0.42, ao=1)
    rock(b, O(h, 7.6, -5.2), 8.4, 3.0, t - 0.28, STONE, seed=39, bevel=0.42, ao=1)
    e = p["eye"]
    eye(b, O(h, -6.8, -0.6), e, HI, MID, DEEP, K, spill=14, pattern=EYE_L)
    eye(b, O(h, 7.4, -0.6), e, HI, MID, DEEP, K, spill=14, pattern=EYE_R)


def _upper(b, J, near, p):
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    m = STONE if near else STONE_F
    _, ang = limb(b, sh, el, 9.6, m, seed=3 if near else 5, depth=4.0, frac=(0.12, 0.9), cut0=0.4, chip=0.4)
    rock(b, el, 10.8, 9.8, ang_of(el, hd), m, seed=7 if near else 9, cut0=0.5, chip=0.4)
    _crack(b, [lerp2(sh, el, 0.45), O(lerp2(sh, el, 0.6), 2, 0), lerp2(sh, el, 0.75)], p, spill=4)


def _lower(b, J, near, p):
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    # The free forearm and fist hang in front, on the side the light comes
    # from: lit like the near ones.
    m = STONE if near or not p["two"] else STONE_F
    _, ang = limb(b, el, hd, 11.0, m, seed=19 if near else 23, depth=4.0, frac=(0.12, 0.86), cut0=0.3, chip=0.3)
    u = unit(el, hd)
    v = (-u[1], u[0])
    ca, sa = math.cos(ang), math.sin(ang)
    fc = lerp2(el, hd, 0.49)
    ua = math.degrees(math.atan2(u[1], u[0]))

    def L(x, y):   # in the forearm's own frame: x across it, y along it
        return (fc[0] + x * ca - y * sa, fc[1] + x * sa + y * ca)

    # Crystals out of the outer side of the forearm.
    if near:
        _crystal(b, L(11.0, -5.0), ua - 140, 13.0, 6.4, p, frame=False)
    else:
        _crystal(b, L(-11.0, -6.0), ua + 140, 14.0, 6.8, p, frame=False)
        _crystal(b, L(-12.0, 2.0), ua + 115, 9.0, 5.0, p, frame=False)
    if not near and not p["two"]:
        for k, rune in enumerate(RUNES):
            y0 = -6.4 + k * 6.0
            for a, e in rune:
                _crack(b, [L(a[0] - 1.0, a[1] + y0), L(e[0] - 1.0, e[1] + y0)], p, spill=0)
        if p["core"] > 0.2:
            light(b, fc, MID, 10 * p["core"], 0.3)
    if near:
        # The fist round the haft: knuckles over it, fingers round the front.
        g, d = J["grip"], J["d"]
        nn = (-d[1], d[0])
        da = math.atan2(d[1], d[0])
        rock(b, (g[0] - nn[0] * 4.2, g[1] - nn[1] * 4.2), 9.6, 6.4, da, m, seed=79, ao=1, cut0=0.4)
        _crack(b, [L(4, -6), L(6, -2), L(3, 3)], p, spill=4)
        for i, al in enumerate((-6.0, -2.0, 2.0, 6.0)):
            rock(b, (g[0] + d[0] * al + nn[0] * 4.8, g[1] + d[1] * al + nn[1] * 4.8), 2.0, 3.0, da, m, seed=81 + i, bevel=0.5, ao=1)
        return
    pc = (hd[0] + u[0] * 3.6, hd[1] + u[1] * 3.6)
    rock(b, pc, 12.0, 10.8, ang, m, seed=83, cut0=0.42, chip=0.3)
    if p["two"]:
        return
    # A great fist: four knuckles across its end, the thumb along its side.
    for i in range(4):
        k = (pc[0] + u[0] * 9.8 + v[0] * (i - 1.5) * 5.6, pc[1] + u[1] * 9.8 + v[1] * (i - 1.5) * 5.6)
        rock(b, k, 3.0, 3.4, ang, m, seed=85 + i, bevel=0.5, ao=1)
    rock(b, (pc[0] + u[0] * 2.4 - v[0] * 11.8, pc[1] + u[1] * 2.4 - v[1] * 11.8), 3.4, 5.2, ang + 0.3, m, seed=90, bevel=0.45, ao=1)


def _leg(b, J, near, p):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    m = STONE if near else STONE_F
    t = TURN[2]
    limb(b, hp, kn, 13.0, m, seed=29 if near else 31, depth=4.0, frac=(0.02, 0.86), cut0=0.4, chip=0.4)
    _crack(b, [lerp2(hp, kn, 0.3), O(lerp2(hp, kn, 0.45), -2.5, 0), lerp2(hp, kn, 0.62)], p, spill=4)
    an = O(ft, 0.0, -12.0)
    _, sang = limb(b, kn, an, 11.4, m, seed=37 if near else 41, depth=4.0, frac=(0.25, 1.0), cut0=0.3, chip=0.4)
    sc = lerp2(kn, an, 0.6)
    _crack(b, [O(sc, -2.5, -4), O(sc, -0.5, -0.5), O(sc, -2.0, 3.5)], p)
    # The foot: a broad stone, four blocky toes along its front.
    rock(b, O(ft, 0.6, -7.2), 15.6, 7.2, t, m, seed=43 if near else 47, bevel=0.42, lift=(-0.1, 0.28), cut0=0.3)
    for k, x in enumerate((-11.6, -4.0, 3.6, 11.2)):
        rock(b, O(ft, x + (1.0 if near else -1.0), -3.0), 4.0 if k in (1, 2) else 3.6, 3.4, t + (k - 1.5) * 0.06, m,
             seed=(51 if near else 57) + k, bevel=0.48, lift=(-0.1, 0.3), ao=1)
    _crack(b, [O(ft, 1.6, -5.4), O(ft, 3.2, -3.0), O(ft, 2.4, -1.2)], p, spill=4)
    # The knee.
    rock(b, kn, 11.6, 10.6, sang, m, seed=61 if near else 67, cut0=0.5, chip=0.35)
    _crack(b, [O(kn, -3, -5), O(kn, 0, -1.5), O(kn, -1.5, 3)], p, spill=4)


def _thigh_crystal(b, J, near, p):
    """A crystal out of the front of each thigh, rising past the belt."""
    hp, kn = (J["hip_n"], J["knee_n"]) if near else (J["hip_f"], J["knee_f"])
    o = 1 if near else -1
    _crystal(b, O(lerp2(hp, kn, 0.6), 1.5 * o, 0.0), -90 - 16 * o, 12.0, 6.4, p)


def _maul(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])
    da = math.atan2(d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = H.reach(b, g, d, R.blade, side=16.0, past=18.0, floor=4.0,
                extra=((19, 16), (-15, 16), (-15, -16), (19, -16), (-16, -26), (-3, -36), (14, -28)))
    bough(b, [at(-17), at(L - 10)], [6.6, 6.6], WOOD, ao=2)
    for k in range(5):
        b.slab(at(-14 + k * 3.2, -3.7), at(-12.6 + k * 3.2, 3.7), 1.6, 1.6, LEATHER, ao=0)
    # The head: a boulder, runes cut in its face, crystals grown out of its top.
    rock(b, at(L + 2), 16.0, 14.5, da, STONE, seed=71, bevel=0.36, lift=(-0.12, 0.24), cut0=0.45, chip=0.35)
    for pts in (((-8, -5), (-3, -8), (0, -3)), ((-9, 4), (-4, 7), (-7, 10)), ((3, 3), (7, 7), (11, 5)), ((5, -7), (9, -3))):
        _crack(b, [at(L + x, y) for x, y in pts], p, spill=0)
    for k, s, a, ln, w in ((-6, -13, -130, 15, 7), (2, -14, -104, 22, 10), (10, -11, -78, 16, 8)):
        _crystal(b, at(L + k, s), math.degrees(da) + a, ln, w, p, frame=False)
    if p["core"] > 0.2:
        light(b, at(L + 2), MID, 16 * p["core"], 0.26)


def draw(p):
    F.set_turn(p)
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (DEEP, 0.3)
    J = H.fallen(H.skeleton(p, R), p)
    b.shadow(J["hip"][0] + p["fall"] * 24, 54 + p["fall"] * 20, ry=7, alpha=85)
    _back(b, J, p)
    _leg(b, J, False, p)
    raised = J["hand_f"][1] < J["sh_f"][1] - 6 and not p["two"]
    if not raised:
        _upper(b, J, False, p)
    _pauldron(b, J, False, p)
    if raised:
        _upper(b, J, False, p)
        _lower(b, J, False, p)
    if p["sword_behind"]:
        _maul(b, J, p)
    _leg(b, J, True, p)
    _torso(b, J, p)
    _thigh_crystal(b, J, False, p)
    _thigh_crystal(b, J, True, p)
    if not raised:
        # The free fist hangs at the hip in front of the body (or grips the
        # haft with the other).
        _lower(b, J, False, p)
    _upper(b, J, True, p)
    _pauldron(b, J, True, p)
    _head(b, J, p)
    if p["smear"]:
        H.smear(b, J, p, ICE, HI, MID, DEEP, K)
    if not p["sword_behind"]:
        _maul(b, J, p)
    _lower(b, J, True, p)
    if p["flame"]:
        H.flame(b, J["hand_f"], p, ICE, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9, ((214, 228, 244, 255), (150, 170, 196, 255), (244, 250, 255, 255)))
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return b.finish()


ANIMS = H.anims()
for row in ANIMS.values():
    for fr in row:
        # The free fist hangs out to the side, beside the thigh, as in the
        # example, not straight down over it.
        x, y = fr["far_hand"]
        if y > 20:
            fr["far_hand"] = (x - 10.0, y - 4.0)
for fr in ANIMS["death"]:
    # It falls forward onto its face, the crystals on its back turning to
    # point the way it falls: start further left so they stay in the frame.
    fr["bx"] -= 24 * fr["fall"] + 8 * math.sin(math.pi * fr["fall"])
