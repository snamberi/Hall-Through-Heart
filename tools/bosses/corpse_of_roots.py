"""The Corpse of Roots (hth-boss-design: a stone giant the roots stood up).

Drawn from the user's example of it (December 2026). Something huge was
buried here, a giant of stone, and the roots grew through it until they
could stand it back up: dark stones fitted like a wall and bound with
root, moss grown thick over its shoulders and crown, dead branches thrust
up out of its back with vines wound round them, red toadstools crowding
the moss. A skull of paler stone, a heavy scowling brow, two eyes burning
yellow, a grimace of broken teeth over a slab of a jaw. On its chest,
where its heart was, a rosette of leaves and petals round a glowing
golden seed. Its arms are roots with pale boulders for elbows, bracers of
stone bound with moss and great grey hands; a belt of root ringed with
gold, a banner hung from it over long rags gone to moss; pale boulders for
knees, feet of stone. It swings an axe: a broad blade of chipped stone
lashed with cord and vine to a haft of wood.

The body is dark stone and root, so what catches the eye is what matters:
the eyes and the seed burning, the pale boulders, the moss and the caps.

Every part is laid in the body's own frame (O), so when it falls in death
the whole of it turns together.

Moves (BossDB "corpse_of_roots"): the humanoid rows (humanoid.py).
"""
import math

from bosses import facets as F
from bosses import humanoid as H
from bosses import paint as B
from bosses.facets import O, Os, TURN, ang_of, block, bough, clumps, eye, face, flat, front, lerp2, light, limb, part, rock, solid, unit
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=27.0, shin=26.0, torso=40.0, upper=25.0, fore=25.0, hip_up=49.0, blade=72.0,
          head=(6.0, -13.5), shoulder=28.0, feet=24.0, hips=17.0, two_hand=13.0)
K = R.k
HS = 0.88   # the head's size: small for the body, as in the example

STONE = mat("8c8874", "56543f", "222219")      # the dark stones of its body
STONE_F = STONE.far(1)
GREY = mat("bcb69c", "7c7862", "343228")       # the paler stone of its skull, its hands and its axe
GREY_F = GREY.far(1)
PALE = mat("f2e6c8", "b4a688", "5c503c")       # the pale boulders at its elbows and knees
WOOD = mat("a87a4c", "64442a", "2a1c10")       # root and wood
WOOD_F = WOOD.far(1)
MOSS = mat("c2c65a", "6e8a2e", "203418")
MOSS_F = MOSS.far(1)
RAG = mat("a4ac54", "4e5e2a", "1a2410")        # the rags of its skirt, gone to moss
CAP = mat("f45c3e", "c0281e", "5a100c")
STEM = mat("f8f2e4", "c6baa2", "6c624e")       # toadstool stalks, its teeth, a rag
LEAF = mat("e2de7a", "98a23a", "3c4a16")       # the rosette's leaves
GOLD = mat("fadc7c", "ca962e", "624010")       # gold leaves, the banner's hem, the belt's rings
PETAL = mat("f8ecd2", "d8c29c", "7a6448")
CLOTH = mat("d0a464", "8a6232", "3e2810")      # the banner, cords, rust
GLOW = mat("fffff0", "f6ea5a", "a89418", glint="ffffff")
HOLLOW = mat("1c1a14", "100e0a", "060504")
HI = (255, 255, 214, 255)
MID = (246, 234, 96, 255)
DEEP = (150, 168, 34, 255)

# Dead branches thrust up out of its back, from the neck: each a path, its
# widths, the twigs forked off its end, a twig off its side (from which
# point of the path, to where) and whether a vine winds up it.
BRANCHES = (
    (((-17, 2), (-20, -14), (-22, -30), (-24.5, -44)), (8.0, 6.6, 5.2, 4.0), ((-31, -53), (-20, -54)), (2, (-31, -36)), True),
    (((-1, -4), (0, -20), (1, -32), (0.5, -41)), (6.6, 5.6, 4.4, 3.4), ((-6, -48), (5, -47)), None, False),
    (((9, -6), (11, -18), (13, -28)), (5.0, 4.0, 3.0), ((10, -35), (18, -33)), None, False),
    (((20, -2), (28, -12), (35, -24), (39, -31)), (7.6, 6.2, 4.8, 3.6), ((36, -40), (47, -36)), (1, (22, -22)), True),
    (((-28, 4), (-42, -2), (-55, -10), (-64, -16)), (6.8, 5.4, 4.2, 3.0), ((-69, -24), (-72, -13)), (2, (-52, -21)), False),
    (((-30, 14), (-44, 12), (-56, 9), (-65, 8)), (5.6, 4.6, 3.6, 2.8), ((-70, 2), (-71, 13)), None, False),
)
# A vine hanging off the tall branch on its far side, from the neck.
HANGING_VINE = ((-22, -33), (-28, -32), (-31.5, -26), (-31, -19.5), (-28, -17.5))

# A shoulder's slab of stone (its top, from the shoulder, near side; the
# far side mirrored).
SLAB = ((-9, -5.0), (3, -10.0), (19, -7.5), (28, -0.5), (25, 7), (6, 7), (-9, 2.5))
# Mats of moss (from where they grow: the outline of each, and strands
# hanging off it, x, y, length): on a shoulder's slab, its inner part and a
# clump over its end; round the neck; over the crown; on an elbow; over an
# ankle.
SLAB_MOSS = ((-8.5, -5.6), (3, -10.6), (12, -9.4), (15.5, -6), (13.5, -1), (9, 4), (4, 6.5), (-2, 5), (-8, 3))
SLAB_HANG = ((-4, 4, 6), (3, 6, 7), (10, 4.5, 5))
SLAB_END = ((23.5, -3.0), (27.5, -1.5), (28.6, 3), (26.5, 6.4), (23.2, 4.0))
END_HANG = ((27, 5, 6), (23.5, 5.5, 4.5))
NECK_MOSS = ((-21, -6), (-11, -9.5), (0, -10), (12, -9.5), (23, -6), (23, 0), (15, 3.5), (5, 4), (-5, 4), (-15, 3.5), (-22, 0))
NECK_HANG = ((-17, 2.5, 5), (-9, 3.5, 6), (9, 3.5, 6), (18, 2, 5))
CROWN_MOSS = ((-15.5, -12.0), (-9, -15.6), (0, -16.4), (8.5, -15.6), (14.6, -12.6), (14, -10), (6, -10.5), (0, -10), (-7, -10.5), (-15, -9.5))
CROWN_HANG = ((-14, -10, 5), (-9, -10.5, 4), (11, -10.5, 4))
ELBOW_MOSS = ((-5.0, -5.0), (-1.5, -7.2), (2.5, -7.2), (5.4, -5.2), (5.0, -3.2), (0, -3.4), (-4.6, -3.2))
ANKLE_MOSS = ((-7.6, -12.6), (-3.4, -13.8), (1.0, -13.2), (5.0, -13.9), (8.2, -12.6), (8.2, -10.8), (0, -10.4), (-7.8, -10.8))
ANKLE_HANG = ((-5, -10.8, 3.5), (2, -10.6, 4), (6.6, -10.8, 3))
# Toadstools out of the moss on each shoulder (from the shoulder: x, y,
# stalk, cap width, lean), the ones behind first.
TOADSTOOLS_N = ((5, -8.0, 3.5, 6.5, 0.2), (11, -7.0, 8.0, 13.0, 1.8), (-1.5, -8.5, 14.0, 19.0, 1.0))
TOADSTOOLS_F = ((1, -8.8, 8.5, 11.0, 0.6), (-18, -5.5, 7.0, 11.5, -1.2), (-9, -8.5, 12.0, 19.0, -0.5))

# Roots up its flanks behind the stones of its chest, and over the seams
# between them (from the neck: a path and its widths).
FLANK_ROOTS = ((((-24, -3), (-29, 9), (-28.5, 21), (-24, 33)), (5.4, 6.0, 5.4, 4.4)),
               (((23, -3), (28, 8), (27.5, 20), (23, 32)), (5.4, 6.0, 5.4, 4.4)))
SEAM_ROOTS = ((((-7.5, -3), (-6, 8), (-8, 19), (-6.5, 28)), (3.4, 3.2, 3.0, 2.4)),
              (((7.5, -3), (9, 9), (7, 20), (8.5, 28)), (3.4, 3.2, 3.0, 2.4)),
              (((-27, 25), (-21, 28.5), (-14, 27)), (3.0, 2.8, 2.2)),
              (((26, 24), (20, 28), (13, 26.5)), (3.0, 2.8, 2.2)))
# The rosette's pods (ring radius, size along and across, how many, turn,
# their colours in turn).
PODS = ((12.0, 4.4, 2.9, 11, 16, ("MOSS", "PETAL", "GOLD", "MOSS", "CLOTH", "LEAF", "MOSS", "PETAL", "GOLD", "CLOTH", "LEAF")),
        (7.0, 3.5, 2.4, 7, 0, ("LEAF", "MOSS", "PETAL", "GOLD", "MOSS", "LEAF", "PETAL")))
# The rags of its skirt (from the hip: left, right, length), the middle
# ones longest and laid last.
RAGS = ((-24, -18.5, 17), (19, 24, 16), (-17.5, -12.5, 22), (13, 18, 21), (-11.5, -6.5, 28), (7.5, 12, 27), (-6.5, -0.5, 32), (0.5, 6.5, 31))
# The axe's blade, a half-moon of stone (along the haft from its end, across
# it): a straight back lashed to the haft, a round edge.
EDGE = tuple((-1.0 + 21.0 * math.cos(math.radians(a)), -1.0 + 20.0 * math.sin(math.radians(a))) for a in range(-90, 91, 15))
BLADE = ((0.6, -20.4), (-2.0, -10.0), (-2.6, 0.0), (-2.0, 9.0), (0.6, 18.4)) + tuple(reversed(EDGE[1:-1]))
EYE = ("  ddmmmdd  ",
       " dmmhhhmmd ",
       "dmhhhhhhhmd",
       "dmhhhhhhhmd",
       " dmmhhhmmd ",
       "  ddddddd  ")


# ---------------------------------------------------------------- moss and leaves
def _inside(x, y, poly):
    hit = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def _leaf(base, ang, ln, wd, grp):
    """A pointed leaf as two faces, the halves either side of the midrib lit
    apart (`ang` in degrees in the body's frame, 90 straight down)."""
    a = math.radians(ang)
    u = O((0.0, 0.0), math.cos(a), math.sin(a))
    v = (-u[1], u[0])
    tip = (base[0] + u[0] * ln, base[1] + u[1] * ln)
    mid = (base[0] + u[0] * ln * 0.45, base[1] + u[1] * ln * 0.45)
    s1 = (mid[0] + v[0] * wd, mid[1] + v[1] * wd)
    s2 = (mid[0] - v[0] * wd, mid[1] - v[1] * wd)
    t1 = F.tone_of(B.Boss._face_lit(v[0] + u[0] * 0.3, v[1] + u[1] * 0.3, 0.7))
    t2 = F.tone_of(B.Boss._face_lit(-v[0] + u[0] * 0.3, -v[1] + u[1] * 0.3, 0.7))
    return [([base, s1, tip], t1, grp), ([base, tip, s2], t2, grp)]


def _moss(b, c, area, m, seed, o=1, step=2.6, ln=4.0, w=2.6, up=0.55, hang=()):
    """A mat of moss over `area` (points from `c` in the body's frame, o = -1
    mirrors them): laid dark, then many small tufts out of it, those in its
    upper part standing up toward the light and lit, those lower down
    hanging over its edge, and strands (x, y, length) hanging off it."""
    poly = [(x * o, y) for x, y in area]
    solid(b, [Os(c, poly)], m, ao=1)
    front(b, Os(c, poly), m, tone=2, band=0.0)
    xs, ys = [q[0] for q in poly], [q[1] for q in poly]
    y0, y1 = min(ys), max(ys)
    pts = []
    j = 0
    y = y0 + step * 0.3
    while y < y1:
        x = min(xs) + step * (0.2 + 0.5 * (j % 2))
        while x < max(xs):
            k = len(pts) + seed * 101
            px, py = x + (F.rnd(k) - 0.5) * step * 0.6, y + (F.rnd(k + 7) - 0.5) * step * 0.6
            if _inside(px, py, poly):
                pts.append((px, py, k))
            x += step
        y += step * 0.75
        j += 1
    tufts = []
    for px, py, k in sorted(pts, key=lambda q: q[1]):
        r = F.rnd(k + 11)
        if (py - y0) / max(1e-6, y1 - y0) < up:
            a = math.radians(-90 + (F.rnd(k + 3) - 0.5) * 110)
            tone = 5 if r > 0.8 else 4 if r > 0.3 else 3
        else:
            a = math.radians(90 + (F.rnd(k + 3) - 0.5) * 70)
            tone = 3 if r > 0.45 else 2
        L = ln * (0.75 + 0.5 * F.rnd(k + 5))
        tufts.append((O(c, px, py), O(c, px + math.cos(a) * L, py + math.sin(a) * L), w * (0.85 + 0.3 * F.rnd(k + 9)), tone,
                      (F.rnd(k + 13) - 0.5) * 0.6))
    for i, (x, y, L) in enumerate(hang):
        k = seed * 31 + i
        tufts.append((O(c, x * o, y), O(c, (x + (F.rnd(k) - 0.5) * 3) * o, y + L), w * 0.9, 3, (F.rnd(k + 1) - 0.5) * 0.8))
    clumps(b, tufts, m, crevice=3)


def _band(b, c, u, v, w, m):
    """A band of moss bound round a limb at c (u along the limb, v across
    it), its lower edge ragged."""
    def L(a, s):
        return (c[0] + u[0] * a + v[0] * s, c[1] + u[1] * a + v[1] * s)

    pts = [L(-2.4, -w), L(-2.8, 0), L(-2.4, w), L(1.8, w + 0.6), L(3.6, w * 0.6), L(2.0, w * 0.25), L(4.0, -w * 0.1), L(2.2, -w * 0.5),
           L(3.4, -w * 0.85), L(1.8, -w - 0.6)]
    flat(b, pts, m, tone=2, band=0.0)
    clumps(b, [(L(-2.4, s * w), L(1.6 + 2.2 * abs(s - 0.2), s * w * 1.1), 2.6, 4 if s < 0.3 else 3, 0.2 * s) for s in (-0.8, -0.4, 0.0, 0.4, 0.8)], m,
           crevice=3)


# ---------------------------------------------------------------- the back
def _vine(b, pts, ws):
    """A vine winding up a branch, from one side of it to the other."""
    path = []
    for i, (a, c) in enumerate(zip(pts, pts[1:])):
        u = unit(a, c)
        v = (-u[1], u[0])
        for k, f in enumerate((0.0, 0.5)):
            q = lerp2(a, c, f)
            w = (ws[i] + (ws[i + 1] - ws[i]) * f) * 0.5
            s = 1 if (i * 2 + k) % 2 == 0 else -1
            path.append((q[0] + v[0] * w * s, q[1] + v[1] * w * s))
    path.append(pts[-1])
    bough(b, path, [1.6] * len(path), MOSS_F, ao=0)


def _branches(b, J, p):
    n = J["neck"]
    sway = math.sin(p["t"] * math.tau) * 1.2
    for path, ws, forks, side, vine in BRANCHES:
        pts = [O(n, x + sway * k / 3, y) for k, (x, y) in enumerate(path)]
        bough(b, pts, ws, WOOD, ao=1)
        tip = pts[-1]
        for fx, fy in forks:
            bough(b, [tip, O(n, fx + sway, fy)], [ws[-1] * 0.85, ws[-1] * 0.4], WOOD, ao=0)
        if side:
            k, (sx, sy) = side
            bough(b, [pts[k], O(n, sx + sway * 0.5, sy)], [ws[k] * 0.55, 1.2], WOOD, ao=0)
        if vine:
            _vine(b, pts, ws)
    bough(b, [O(n, x + sway * 0.6, y) for x, y in HANGING_VINE], [1.8, 1.6, 1.5, 1.3, 1.0], MOSS_F, ao=0)
    for g, (x, y, a) in enumerate(((-31.5, -24, 160), (-29, -18, 60), (-26, -32, -60))):
        part(b, _leaf(O(n, x + sway * 0.6, y), a, 4.0, 1.6, g), MOSS_F, ao=0)


def _toadstool(b, base, hgt, w, lean, far):
    """A toadstool: a pale stalk `hgt` tall, a red cap `w` wide flecked
    white, the pale gills showing under its rim."""
    sm = STEM.far(1) if far else STEM
    cm = CAP.far(1) if far else CAP
    top = O(base, lean, -hgt)
    bough(b, [O(base, 0, 1), O(base, lean * 0.4, -hgt * 0.5), top], [w * 0.24, w * 0.2, w * 0.17], sm, ao=1)
    hh = w * 0.5

    def C(x, y):
        return O(top, x * w, y * hh)

    face(b, [C(-0.46, 0.0), C(0.46, 0.0), C(0.3, 0.3), C(-0.3, 0.3)], sm, 2)
    part(b, [([C(-0.5, 0.08), C(-0.44, -0.42), C(-0.26, -0.82), C(-0.08, -0.97), C(-0.12, 0.12)], 5, 0),
             ([C(-0.08, -0.97), C(0.08, -1.0), C(0.24, -0.9), C(0.2, 0.12), C(-0.12, 0.12)], 4, 0),
             ([C(0.24, -0.9), C(0.36, -0.76), C(0.47, -0.42), C(0.5, 0.08), C(0.2, 0.12)], 2, 0),
             ([C(-0.5, 0.08), C(0.5, 0.08), C(0.44, 0.2), C(-0.44, 0.2)], 1, 0)], cm, ao=1, inner=False)
    for x, y in ((-0.26, -0.48), (0.02, -0.76), (0.27, -0.4), (-0.04, -0.24)):
        face(b, [C(x - 0.06, y - 0.09), C(x + 0.06, y - 0.09), C(x + 0.06, y + 0.09), C(x - 0.06, y + 0.09)], sm, 5)


def _shoulder(b, J, near, p):
    s = J["sh_n"] if near else J["sh_f"]
    o = 1 if near else -1
    mm = MOSS if near else MOSS_F
    # A second stone wedged under the slab's end.
    rock(b, O(s, 22.0 * o, 15.5), 6.4, 4.6, TURN[2] - 0.15 * o, STONE_F, seed=71 if near else 73, bevel=0.4, cut0=0.25, chip=0.5)
    block(b, Os(s, [(x * o, y) for x, y in SLAB]), 9.0, STONE if near else STONE_F, tone=4, ao=2, sides=(3, 2, 2))
    b.tone_path(Os(s, [(15 * o, 7.5), (12.5 * o, 11.0), (14.5 * o, 15.4)]), 1)
    b.tone_path(Os(s, [(24 * o, -0.5), (21 * o, 2.6)]), 1)
    for x, y in ((26.5, 8.5), (-7.5, 4.5)):
        face(b, Os(s, [(x * o, y), ((x + 1.6) * o, y + 1.2), (x * o, y + 2.4)]), STONE if near else STONE_F, 1)
    _moss(b, s, SLAB_MOSS, mm, 3 if near else 4, o=o, hang=SLAB_HANG)
    _moss(b, s, SLAB_END, mm, 5 if near else 6, o=o, up=0.4, hang=END_HANG)
    for x, y, hgt, w, lean in (TOADSTOOLS_N if near else TOADSTOOLS_F):
        _toadstool(b, O(s, x, y), hgt, w, lean, not near)


# ---------------------------------------------------------------- the body
def _rag(b, hp, x0, x1, ln, sway):
    """A rag of its skirt gone to moss, torn at its end, moss running down
    it."""
    xm = (x0 + x1) / 2

    def S(x, y):
        return O(hp, x + sway * max(0.0, y) / 30.0, y)

    pts = [S(x0, -4), S(x1, -4), S(x1 + 0.4, ln * 0.62), S(x1 - 0.6, ln * 0.9), S(xm + 0.8, ln * 0.78), S(xm - 0.4, ln), S(x0 + 0.4, ln * 0.84),
           S(x0 - 0.4, ln * 0.6)]
    flat(b, pts, RAG, tone=2, band=0.0, ao=1)
    b.tone_line(S(x0 + 1.0, -2), S(x0 + 1.1, ln * 0.58), 3)
    q = S(xm + 0.6, ln * 0.15)
    b.tone_line(q, S(xm + 0.6, ln * 0.15 + 4.5), 4)
    b.tone_px(S(xm + 0.6, ln * 0.15 + 5.2), 4)
    if ln > 20:
        drip = [S(xm - 1.6, -3.6), S(xm + 1.8, -3.6), S(xm + 1.2, ln * 0.35), S(xm + 0.2, ln * 0.45), S(xm - 1.0, ln * 0.3)]
        flat(b, drip, MOSS, tone=3, band=0.0, ao=0)
        b.tone_line(S(xm - 0.6, -3.0), S(xm - 0.4, ln * 0.3), 4)


def _torso(b, J, p):
    n, hp = J["neck"], J["hip"]
    t = TURN[2]
    # A body of root under the stones, roots up its flanks.
    rock(b, O(n, 0.0, 19.0), 25.0, 22.0, t, WOOD_F, seed=1, cut0=0.4, chip=0.3, ao=2)
    for pts, ws in FLANK_ROOTS:
        bough(b, Os(n, pts), ws, WOOD_F, ao=1)
    # The stones of a broad chest, fitted together like a wall.
    rock(b, O(n, -17.0, 14.0), 10.0, 16.0, t + 0.06, STONE, seed=3, bevel=0.34, cut0=0.22, chip=0.4, crack=True)
    rock(b, O(n, 17.5, 13.5), 9.4, 15.5, t - 0.05, STONE, seed=5, bevel=0.34, cut0=0.22, chip=0.4, crack=True)
    rock(b, O(n, -26.0, 28.0), 4.6, 6.0, t + 0.1, STONE_F, seed=9, bevel=0.4, cut0=0.3, chip=0.4)
    rock(b, O(n, 25.5, 27.0), 4.4, 6.0, t - 0.1, STONE, seed=10, bevel=0.4, cut0=0.3, chip=0.4)
    rock(b, O(n, -0.5, 30.0), 12.5, 4.6, t, STONE, seed=7, bevel=0.4, lift=(-0.1, 0.24), cut0=0.3, chip=0.45)
    for pts, ws in SEAM_ROOTS:
        bough(b, Os(n, pts), ws, WOOD, ao=1)
    # Moss round its neck, the rosette on its chest.
    _moss(b, n, NECK_MOSS, MOSS, 7, up=0.5, hang=NECK_HANG)
    _wreath(b, O(n, -0.5, 16.0), p["core"])
    # A skirt of rags under the belt, the banner over it.
    sway = p["cape"] * 3.0 + math.sin(p["t"] * math.tau) * 0.8 * p["walk"]
    for x0, x1, ln in RAGS:
        _rag(b, hp, x0, x1, ln, sway)
    ban = Os(hp, [(-5.8, -4.0), (5.8, -4.4), (6.2 + sway * 0.6, 18.0), (0.2 + sway * 0.8, 25.5), (-5.6 + sway * 0.6, 18.4)])
    flat(b, ban, CLOTH, tone=4, band=0.0)
    inner = Os(hp, [(-3.8, -2.0), (3.8, -2.4), (4.2 + sway * 0.5, 16.4), (0.2 + sway * 0.7, 22.0), (-3.6 + sway * 0.5, 16.8)])
    front(b, inner, CLOTH, tone=2, band=0.0)
    F.inlay(b, inner + inner[:1], GOLD, 4)
    rc = O(hp, 0.2 + sway * 0.3, 8.5)
    for pts in (((0, -6.5), (0, 8.0)), ((-2.6, -0.5), (0, -3.4), (2.6, -0.5), (0, 2.4), (-2.6, -0.5)), ((-2.2, 5.6), (2.2, 5.6))):
        F.inlay(b, Os(rc, pts), MOSS, 4)
    # Tags hung from the belt: a rune stone, a strip of rag, a stone tablet.
    tab = Os(hp, [(-30.0, -3.0), (-22.5, -4.0), (-22.0, 9.6), (-25.4, 13.2), (-30.4, 10.2)])
    flat(b, tab, GREY, tone=3, band=0.62)
    for pts in (((-27.8, 1.0), (-26.0, 3.4), (-24.4, 1.0)), ((-26.0, 3.4), (-26.0, 8.4))):
        F.inlay(b, Os(hp, pts), GREY, 1)
    tag = Os(hp, [(-19.0, -3.0), (-13.8, -3.4), (-13.4, 16.6), (-16.2, 21.0), (-19.2, 16.8)])
    flat(b, tag, PALE, tone=3, band=0.7)
    for y in (1.6, 5.4, 9.2, 13.0):
        F.inlay(b, Os(hp, [(-17.8, y), (-15.0, y + 1.2)]), PALE, 1)
    flat(b, Os(hp, [(11.6, -3.4), (15.0, -3.6), (15.2, 11.0), (13.4, 13.6), (11.8, 11.2)]), STEM, tone=3, band=0.6)
    # The belt: a root ringed with gold.
    bough(b, Os(hp, [(-28.0, -4.0), (-9.0, -6.0), (9.0, -6.6), (26.0, -5.4)]), [5.0, 5.2, 5.2, 4.8], WOOD, ao=2)
    b.tone_line(O(hp, -24.0, -5.8), O(hp, 22.0, -7.6), 5)
    for x in (-21.0, -10.0, 11.0, 20.0):
        y = -4.0 - (x + 28) / 54 * 2.4
        b.slab(O(hp, x, y - 2.8), O(hp, x + 0.6, y + 2.8), 2.4, 2.4, GOLD, ao=0)


def _wreath(b, c, core):
    """Where its heart was, a rosette: dark leaves behind, pods of green,
    gold, cream and brown, and in the middle a golden seed burning."""
    back = []
    for k in range(14):
        a = math.radians(k * 360 / 14 - 75 + (F.rnd(k + 5) - 0.5) * 10)
        d = (math.cos(a), math.sin(a) * 0.88)
        back.append((O(c, d[0] * 7.0, d[1] * 7.0), O(c, d[0] * 20.0, d[1] * 20.0), 6.0, 3, (F.rnd(k * 5) - 0.5) * 0.4))
    clumps(b, back, MOSS_F, ao=0)
    mats = {"MOSS": MOSS, "PETAL": PETAL, "GOLD": GOLD, "CLOTH": CLOTH, "LEAF": LEAF}
    pods = []
    for ring, (r, ln, w, cnt, off, names) in enumerate(PODS):
        for k in range(cnt):
            a = math.radians(off + k * 360 / cnt - 90 + (F.rnd(k + ring * 31) - 0.5) * 8)
            q = O(c, math.cos(a) * r, math.sin(a) * r * 0.88)
            pods.append((ring, q[1], q, k, mats[names[k % len(names)]]))
    for ring, _, q, k, m in sorted(pods, key=lambda e: (e[0], e[1])):
        r, ln, w = PODS[ring][:3]
        rock(b, q, w, ln, ang_of(c, q), m, seed=41 + ring * 13 + k, bevel=0.45, cut0=0.4, chip=0.25, ao=1)
    # The seed, and a brown one hung under it.
    flat(b, Os(c, [(0, 4.0), (2.8, 7.6), (0.2, 12.4), (-2.6, 7.8)]), CLOTH, tone=3, band=0.0, ao=1)
    tone = 1 + int(round(2.4 * core))
    part(b, [(Os(c, [(0, -9.6), (-4.2, -3.4), (-4.0, 2.0), (0, 5.4)]), min(6, tone + 1), 0),
             (Os(c, [(0, -9.6), (4.2, -3.4), (4.0, 2.0), (0, 5.4)]), tone, 0)], GLOW, ao=1, inner=False)
    F.inlay(b, Os(c, [(0, -4.4), (0, 1.8)]), GLOW, max(0, tone - 2))
    F.inlay(b, Os(c, [(-1.6, -1.4), (0, -0.2), (1.6, -1.4)]), GLOW, max(0, tone - 2))
    if core > 0.2:
        light(b, c, MID, 18 * core, 0.34 * core)


def _head(b, J, p):
    h = J["head"]
    jaw = p["jaw"]
    t = TURN[2]
    e = p["eye"]
    jd = jaw * 3.5

    def Q(x, y):
        return O(h, x * HS, y * HS)

    def Qs(pts):
        return [Q(x, y) for x, y in pts]

    # The skull: a block of paler stone, a crack down its brow.
    rock(b, Q(0.0, -3.0), 15.5 * HS, 11.5 * HS, t, GREY, seed=31, tone=2, bevel=0.3, lift=(-0.08, 0.22), cut0=0.22, chip=0.35)
    b.tone_path(Qs([(-2.0, -12.0), (0.0, -9.6), (-2.6, -7.4)]), 1)
    # Its grimace: a dark mouth, broken teeth, a slab of a jaw.
    face(b, Qs([(-9.4, 4.0), (11.0, 3.4), (10.2, 9.0 + jd), (-8.6, 9.6 + jd)]), HOLLOW, 1)
    for x, ln, w in ((-7.0, 2.6, 2.0), (-4.4, 1.6, 1.8), (-0.8, 3.0, 2.2), (2.2, 1.4, 1.6), (5.6, 2.8, 2.0), (8.4, 1.8, 1.6)):
        flat(b, Qs([(x - w / 2, 3.8), (x + w / 2, 3.7), (x + w * 0.4, 3.8 + ln), (x - w * 0.3, 3.8 + ln * 0.9)]), STEM, tone=4, band=0.0, ao=0)
    for x, ln, w in ((-5.8, 2.0, 1.8), (-1.6, 1.4, 1.6), (3.8, 2.2, 1.8), (7.4, 1.6, 1.6)):
        flat(b, Qs([(x - w / 2, 9.4 + jd), (x + w / 2, 9.3 + jd), (x + w * 0.3, 9.4 + jd - ln), (x - w * 0.4, 9.4 + jd - ln * 0.9)]), STEM,
             tone=3, band=0.0, ao=0)
    rock(b, Q(1.6, 12.6 + jd), 11.0 * HS, 4.2 * HS, t, GREY, seed=33, bevel=0.38, ao=1, cut0=0.3)
    rock(b, Q(-12.6, 4.0), 4.4 * HS, 6.0 * HS, t + 0.1, GREY, seed=35, tone=2, bevel=0.42, ao=1, cut0=0.25)
    rock(b, Q(14.2, 3.4), 4.2 * HS, 6.0 * HS, t - 0.1, GREY, seed=36, bevel=0.42, ao=1, cut0=0.25)
    # A hole for a nose; deep sockets under a heavy scowling brow.
    face(b, Qs([(0.2, -0.6), (3.2, -0.6), (2.8, 2.2), (0.6, 2.2)]), HOLLOW, 1)
    face(b, Qs([(-11.4, -5.4), (-2.4, -3.0), (-2.8, 1.0), (-10.8, 0.4)]), HOLLOW, 1, sep=True)
    face(b, Qs([(4.0, -3.0), (13.4, -5.4), (12.8, 0.4), (4.2, 1.0)]), HOLLOW, 1, sep=True)
    rock(b, Q(-6.6, -6.2), 7.8 * HS, 2.8 * HS, t + 0.3, GREY, seed=37, bevel=0.42, ao=1, cut0=0.2)
    rock(b, Q(8.6, -6.2), 7.8 * HS, 2.8 * HS, t - 0.3, GREY, seed=39, bevel=0.42, ao=1, cut0=0.2)
    # Moss over its crown.
    _moss(b, h, [(x * HS, y * HS) for x, y in CROWN_MOSS], MOSS, 11, up=0.35, ln=3.4,
          hang=tuple((x * HS, y * HS, L * HS) for x, y, L in CROWN_HANG))
    eye(b, Q(-6.6, -1.4), e, HI, MID, DEEP, K, spill=14, pattern=EYE)
    eye(b, Q(8.4, -1.4), e, HI, MID, DEEP, K, spill=14, pattern=EYE)


def _upper(b, J, near, p):
    sh, el = (J["sh_n"], J["el_n"]) if near else (J["sh_f"], J["el_f"])
    w = WOOD if near else WOOD_F
    limb(b, sh, el, 7.5, w, seed=3 if near else 5, depth=3.0, frac=(0.05, 1.0), cut0=0.45, chip=0.3)
    q0, q1 = lerp2(sh, el, 0.3), lerp2(sh, el, 0.8)
    u = unit(sh, el)
    v = (-u[1], u[0])
    bough(b, [(q0[0] - v[0] * 5, q0[1] - v[1] * 5), (lerp2(q0, q1, 0.5)[0] + v[0] * 5, lerp2(q0, q1, 0.5)[1] + v[1] * 5),
              (q1[0] - v[0] * 4, q1[1] - v[1] * 4)], [2.8, 2.6, 2.2], w, ao=1)


def _lower(b, J, near, p):
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    m = GREY if near or not p["two"] else GREY_F
    s = STONE if near else STONE_F
    w = WOOD if near else WOOD_F
    mm = MOSS if near else MOSS_F
    u = unit(el, hd)
    v = (-u[1], u[0])
    ang = ang_of(el, hd)
    # A root for a forearm, a bracer of stone along it, moss bound round
    # the wrist.
    limb(b, el, hd, 6.4, w, seed=15 if near else 17, depth=3.0, frac=(0.0, 1.0), cut0=0.45, chip=0.3)
    rock(b, lerp2(el, hd, 0.55), 6.8, 7.4, ang, s, seed=19 if near else 23, bevel=0.36, cut0=0.25, chip=0.4, crack=True)
    _band(b, lerp2(el, hd, 0.86), u, v, 7.2, mm)
    # The elbow: a pale boulder, moss on it.
    rock(b, el, 7.6, 6.8, ang + 0.3, PALE, seed=27 if near else 29, bevel=0.42, cut0=0.16, chip=0.55)
    _moss(b, el, ELBOW_MOSS, mm, 17 if near else 18, up=0.6, step=2.4, ln=3.4, w=2.4)
    if near:
        # The fist round the haft.
        g, d = J["grip"], J["d"]
        nn = (-d[1], d[0])
        da = math.atan2(d[1], d[0])
        rock(b, (g[0] - nn[0] * 4.0, g[1] - nn[1] * 4.0), 8.4, 6.2, da, m, seed=79, ao=1, cut0=0.3)
        for i, al in enumerate((-5.4, -1.8, 1.8, 5.4)):
            rock(b, (g[0] + d[0] * al + nn[0] * 4.4, g[1] + d[1] * al + nn[1] * 4.4), 1.9, 3.0, da, m, seed=81 + i, bevel=0.5, ao=1, cut0=0.3)
        return
    # The palm, its great stone fingers hanging open, the thumb.
    pc = (hd[0] + u[0] * 3.6, hd[1] + u[1] * 3.6)
    rock(b, pc, 8.0, 7.0, ang, m, seed=83, cut0=0.3, chip=0.4)
    if p["two"]:
        return
    def H2(a, s):
        return (pc[0] + u[0] * a + v[0] * s, pc[1] + u[1] * a + v[1] * s)

    # The fingers, the outer ones first so the inner lie over them: each
    # from its knuckle, a joint, its tip curled in toward the body.
    for i in (0, 3, 1, 2):
        off = (i - 1.5) * 3.5
        ln = (7.0, 8.4, 8.8, 7.6)[i]
        bough(b, [H2(2.6, off), H2(2.6 + ln * 0.55, off - 0.4), H2(2.6 + ln * 0.9, off - 1.8), H2(2.6 + ln, off - 3.2)], [4.0, 3.5, 2.8, 1.4],
              m, ao=1)
    rock(b, pc, 6.8, 5.6, ang, m, seed=83, cut0=0.3, chip=0.4)
    bough(b, [H2(-1.0, -6.4), H2(2.6, -8.6), H2(5.6, -8.0)], [3.8, 3.0, 1.4], m, ao=1)


def _leg(b, J, near, p):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    s = STONE if near else STONE_F
    w = WOOD if near else WOOD_F
    o = 1 if near else -1
    t = TURN[2]
    # The thigh: a root, another twisted round it, a stone over its outside.
    limb(b, hp, kn, 9.5, w, seed=29 if near else 31, depth=3.0, frac=(0.0, 0.95), cut0=0.4, chip=0.3)
    u = unit(hp, kn)
    v = (-u[1], u[0])
    q0, q1 = lerp2(hp, kn, 0.15), lerp2(hp, kn, 0.85)
    bough(b, [(q0[0] + v[0] * 6, q0[1] + v[1] * 6), (lerp2(q0, q1, 0.5)[0] - v[0] * 6, lerp2(q0, q1, 0.5)[1] - v[1] * 6),
              (q1[0] + v[0] * 5, q1[1] + v[1] * 5)], [3.0, 2.8, 2.4], w, ao=1)
    rock(b, O(lerp2(hp, kn, 0.45), 4.0 * o, 0), 6.0, 7.8, ang_of(hp, kn), s, seed=33 if near else 35, cut0=0.28, chip=0.4, crack=True)
    # The shin: a root, a stone guarding its front.
    an = O(ft, 0.0, -9.0)
    limb(b, kn, an, 7.6, w, seed=37 if near else 41, depth=3.0, frac=(0.1, 1.0), cut0=0.4, chip=0.3)
    rock(b, lerp2(kn, an, 0.56), 5.8, 6.4, ang_of(kn, an), s, seed=39 if near else 43, cut0=0.3, chip=0.45)
    u2 = unit(kn, an)
    v2 = (-u2[1], u2[0])
    q0, q1 = lerp2(kn, an, 0.3), lerp2(kn, an, 0.95)
    bough(b, [(q0[0] - v2[0] * 6.5, q0[1] - v2[1] * 6.5), (lerp2(q0, q1, 0.5)[0] + v2[0] * 6.5, lerp2(q0, q1, 0.5)[1] + v2[1] * 6.5),
              (q1[0] - v2[0] * 5.5, q1[1] - v2[1] * 5.5)], [2.6, 2.4, 2.0], w, ao=1)
    # The foot: a slab of stone on four great toes, moss over its ankle.
    rock(b, O(ft, 1.0 * o, -5.6), 13.8, 6.0, t, s, seed=45 if near else 47, bevel=0.42, lift=(-0.1, 0.28), cut0=0.3)
    for k, x in enumerate((-9.6, -3.2, 3.2, 9.6)):
        rock(b, O(ft, x + 1.5 * o, -2.4), 3.4 if k in (1, 2) else 3.0, 2.8, t + (k - 1.5) * 0.05, s, seed=(51 if near else 57) + k, bevel=0.48,
             lift=(-0.1, 0.3), ao=1, cut0=0.4)
    _moss(b, ft, ANKLE_MOSS, MOSS if near else MOSS_F, 13 if near else 14, o=o, up=0.5, step=2.2, ln=2.6, w=2.2, hang=ANKLE_HANG)


def _knee(b, J, near):
    kn = J["knee_n"] if near else J["knee_f"]
    rock(b, O(kn, 0, -2.0), 9.0, 8.6, TURN[2] + 0.2, PALE, seed=61 if near else 67, cut0=0.16, chip=0.55)
    b.tone_path(Os(kn, [(-2.0, -8.4), (0.6, -4.8), (-1.0, -1.0)]), 1)


# ---------------------------------------------------------------- the axe
def _axe(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = H.reach(b, g, d, R.blade, side=12.0, past=20.0, floor=4.0, extra=tuple((a + (1 if a > 0 else -1), s + (1 if s > 0 else -1)) for a, s in BLADE))
    # The haft, its grain; cord wound round its foot, cord and a vine round
    # it under the blade.
    bough(b, [at(-14), at(L + 4)], [5.2, 4.6], WOOD, ao=2)
    b.tone_line(at(-11, -1.0), at(L - 8, -1.0), 2)
    b.slab(at(-14), at(-6), 5.8, 5.8, CLOTH, ao=0)
    for k in range(3):
        y0 = L - 19 + k * 2.6
        b.slab(at(y0, -3.0), at(y0 + 1.4, 3.0), 1.6, 1.6, CLOTH, ao=0)
    bough(b, [at(L - 13, -2.6), at(L - 11, 2.6), at(L - 9, -2.6), at(L - 7, 2.6), at(L - 5, -2.6)], [1.6] * 5, MOSS_F, ao=0)
    # The blade: a half-moon of chipped grey stone, its edge ground pale.
    blade = [at(L + a, s) for a, s in BLADE]
    solid(b, [blade], GREY, ao=2)
    front(b, blade, GREY, tone=3, band=0.58)
    inner = [(-1.0 + 18.4 * math.cos(math.radians(a)), -1.0 + 17.4 * math.sin(math.radians(a))) for a in range(-75, 76, 15)]
    face(b, [at(L + a, s) for a, s in EDGE[1:-1]] + [at(L + a, s) for a, s in reversed(inner)], GREY, 5)
    face(b, [at(L + 3, -9), at(L + 9, -13), at(L + 13, -6), at(L + 7, -3)], GREY, 2)
    face(b, [at(L + 4, 6), at(L + 9, 4), at(L + 11, 10), at(L + 5, 12)], GREY, 4)
    for a, s in ((19.6, -3.6), (12.4, 14.6), (11.0, -17.4)):
        face(b, [at(L + a - 1.4, s - 1.0), at(L + a + 1.2, s), at(L + a - 1.4, s + 1.0)], GREY, 1)
    b.tone_path([at(L + 15, -14), at(L + 10, -9), at(L + 12, -2), at(L + 7, 3)], 1)
    b.tone_path([at(L + 10, -9), at(L + 5, -11)], 1)
    b.tone_path([at(L + 13, 4), at(L + 9, 9), at(L + 10, 13)], 1)
    b.stain(*at(L + 12, 8), 4.6, 3.4, CLOTH, seed=5, shift=-1)
    # Moss on its back; a stick lashed along its back, cord binding it on.
    clumps(b, [(at(L + 1, -14), at(L + 7, -21), 5.0, 4, 0.2), (at(L + 4, -16), at(L + 10, -21), 4.6, 4, -0.2),
               (at(L - 1, -9), at(L + 2, -16), 4.4, 3, 0.1)], MOSS)
    bough(b, [at(L + 0.6, -19.0), at(L + 0.2, 0.0), at(L + 0.6, 16.0)], [2.8, 3.0, 2.4], WOOD, ao=1)
    for k in range(3):
        a0 = L - 5 + k * 2.6
        b.slab(at(a0, -4.0), at(a0 + 1.2, 4.0), 1.8, 1.8, CLOTH, ao=0)
    bough(b, [at(L - 3, -3.6), at(L + 3, -12)], [1.8, 1.6], CLOTH, ao=1)
    bough(b, [at(L - 3, 3.6), at(L + 4, 10)], [1.8, 1.6], CLOTH, ao=1)


def draw(p):
    F.set_turn(p)
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (DEEP, 0.3)
    J = H.fallen(H.skeleton(p, R), p)
    b.shadow(J["hip"][0] + p["fall"] * 24, 52 + p["fall"] * 20, ry=7, alpha=85)
    _branches(b, J, p)
    _leg(b, J, False, p)
    raised = J["hand_f"][1] < J["sh_f"][1] - 6 and not p["two"]
    if not raised:
        _upper(b, J, False, p)
    if p["sword_behind"]:
        _axe(b, J, p)
    _leg(b, J, True, p)
    _torso(b, J, p)
    _knee(b, J, False)
    _knee(b, J, True)
    _shoulder(b, J, False, p)
    if not raised:
        _lower(b, J, False, p)
    if raised:
        _upper(b, J, False, p)
        _lower(b, J, False, p)
    _upper(b, J, True, p)
    _shoulder(b, J, True, p)
    # A fist raised overhead goes behind the head, and the axe with it, so
    # the face still shows.
    up = J["hand_n"][1] < J["sh_n"][1] and p["fall"] < 0.3
    if up:
        if not p["sword_behind"]:
            _axe(b, J, p)
        _lower(b, J, True, p)
    _head(b, J, p)
    if p["smear"]:
        H.smear(b, J, p, GLOW, HI, MID, DEEP, K)
    if not up:
        if not p["sword_behind"]:
            _axe(b, J, p)
        _lower(b, J, True, p)
    if p["flame"]:
        H.flame(b, J["hand_f"], p, GLOW, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9, ((140, 118, 86, 255), (96, 80, 58, 255), (184, 160, 120, 255)))
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return b.finish()


ANIMS = H.anims()
for row in ANIMS.values():
    for fr in row:
        # The free hand hangs out at its side, beside the thigh, as in the
        # example, not straight down over it.
        x, y = fr["far_hand"]
        if y > 20:
            fr["far_hand"] = (x - 12.0, y - 1.0)
for fr in ANIMS["death"]:
    # It falls forward, the branches on its back turned out ahead of it:
    # start it further back so the whole of it stays in the frame.
    f = fr["fall"]
    fr["bx"] -= 24.0 * f + 8.0 * math.sin(math.pi * f)
