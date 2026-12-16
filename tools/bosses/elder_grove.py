"""The Elder Grove (hth-boss-design: an ancient tree risen up).

Drawn from the user's picture of it (December 2026). The oldest tree of a
dead wood, pulled up out of the ground and walking. Its body is stacked
stones of weathered heartwood, cut in facets like quarried rock: a box of
a head under a heavy brow, green fire in its eyes and two rows of long
teeth; shoulders, arms and knees of stones, its free hand hanging open at
its hip on long stone fingers; feet of stacked stones with long toes of
root lying over the ground. Out of its head grows a crown of twisted
boughs, dark leaves and autumn-orange sprigs, hung with moss, two skulls
with a rune cut in the brow and a bone charm on a cord. A mantle of moss
lies over one shoulder; green stoles run down its chest to a studded belt
with an iron buckle, and a torn green tabard with a gold rune hangs from
it. In its chest a seed-gem glows in a cage of stakes, and runes glow on
its knees and bracer. It swings a young tree bound with an iron ring and a
cord, its roots clenched like a hand round a second gem.

Every part is laid in the body's own frame (O), so when it falls in death
the whole of it turns together.

Moves (BossDB "elder_grove"): the humanoid rows (humanoid.py).
"""
import math

import numpy as np

from bosses import humanoid as H
from bosses import paint as B
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=28.0, shin=27.0, torso=40.0, upper=26.0, fore=25.0, hip_up=52.0, blade=76.0,
          head=(4.0, -12.0), shoulder=26.0, feet=20.0, hips=12.0, two_hand=13.0)
K = R.k
lerp, lerp2 = H.lerp, H.lerp2

STONE = mat("a08664", "6a523a", "302318")      # the blocks of weathered heartwood
STONE_F = STONE.far(1)
TRUNK = mat("6a5a48", "3a3028", "1a1612")      # the dark chest
WOOD = mat("9a6c44", "5e4030", "2c1c12")       # boughs, roots and the club
WOOD_F = WOOD.far(1)
FOLIAGE = mat("5c8a36", "30521e", "142410")
MOSS = mat("bcd24a", "7e922c", "3a4a16")
LEAF = mat("f4a040", "c4642a", "6a2e12")
CLOTH = mat("6e8c36", "3e5a22", "1c2810")
CLOTH_F = CLOTH.far(1)
TAN = mat("eed4a0", "b08a58", "5c4226")        # stakes, the cord and the gold of the runes
BONE = mat("f2e2be", "bea886", "6c5c46")       # skulls, teeth and shards
LEATHER = mat("8c5a38", "5c3622", "2a160c")
METAL = mat("cfccc2", "86847c", "38383c")
HOLLOW = mat("2e1e16", "1a120c", "0a0604")
SAP = mat("ecffb8", "a4e84e", "3c9a24")
HI = (238, 255, 196, 255)
MID = (168, 240, 84, 255)
DEEP = (66, 156, 36, 255)

# ---------------------------------------------------------------- the body's frame
_TURN = [1.0, 0.0, 0.0]   # cos, sin of the fall's turn, and the turn as a block angle


def _set_turn(p):
    a = -p["fall"] * math.pi / 2
    _TURN[:] = [math.cos(a), math.sin(a), -a]


def O(c, dx, dy):
    """The point dx, dy from c in the body's own frame (turned as it falls)."""
    ca, sa = _TURN[0], _TURN[1]
    return (c[0] + dx * ca + dy * sa, c[1] - dx * sa + dy * ca)


def Os(c, pts):
    return [O(c, x, y) for x, y in pts]


def _rnd(i):
    return (math.sin(i * 12.9898 + 78.233) * 43758.5453) % 1.0


def _ang(a, c):
    """The block angle that runs a block's own y axis from a toward c."""
    dx, dy = c[0] - a[0], c[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    return math.atan2(-dx / L, dy / L)


def _unit(a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    return (dx / L, dy / L)


# ---------------------------------------------------------------- faces
_LIT = np.array([-0.8, -0.45, -0.1, 0.3, 0.6, 0.88, 1.2])   # the lit value that lands on each tone


def _tone_of(lit):
    for t, th in ((6, 1.02), (5, 0.74), (4, 0.46), (3, 0.14), (2, -0.22), (1, -0.58)):
        if lit > th:
            return t
    return 0


def _mask(b, pts):
    return b._polym([b.P(q) for q in pts])


def _face(b, pts, m, tone, sep=False, ao=0):
    """One flat face in one tone."""
    return b.lay(_mask(b, pts), np.full((b.h, b.w), _LIT[tone]), m, sep=sep, ao=ao)


def _solid(b, polys, m, ao=2):
    """A part made of several faces is first laid whole, for its edge and
    the shadow it casts, and its faces are laid over that."""
    mask = np.zeros((b.h, b.w), bool)
    for pts in polys:
        mask |= _mask(b, pts)
    return b.lay(mask, np.full((b.h, b.w), _LIT[3]), m, sep=True, ao=ao)


def _front_tones(b, mask, tone=3, band=0.62):
    """The tones of a flat face: one tone, a tone darker low down, a lit rim
    along its upper-left edges and a dark one along its lower-right."""
    t = np.full((b.h, b.w), tone, np.int16)
    if not mask.any():
        return t
    if band:
        ys = np.where(mask.any(axis=1))[0]
        t[int(ys.min() + (ys.max() - ys.min()) * band):, :] -= 1
    up = np.zeros_like(mask)
    up[1:, :] = mask[:-1, :]
    lf = np.zeros_like(mask)
    lf[:, 1:] = mask[:, :-1]
    dn = np.zeros_like(mask)
    dn[:-1, :] = mask[1:, :]
    rt = np.zeros_like(mask)
    rt[:, :-1] = mask[:, 1:]
    dark = mask & ~(dn & rt)
    lit = mask & ~(up & lf) & ~dark
    t[dark] -= 1
    t[lit] = tone + 1
    return np.clip(t, 0, 6)


def _front(b, pts, m, tone=3, band=0.62, sep=False, ao=0):
    mask = _mask(b, pts)
    if not mask.any():
        return mask
    return b.lay(mask, _LIT[_front_tones(b, mask, tone, band)], m, sep=sep, ao=ao)


def _flat(b, pts, m, tone=3, band=0.62, ao=1):
    """A flat part laid in one go: edged against what is behind it, casting
    its shadow, its face toned as _front_tones."""
    mask = _mask(b, pts)
    if not mask.any():
        return mask
    return b.lay(mask, _LIT[_front_tones(b, mask, tone, band)], m, sep=True, ao=ao)


def _part(b, faces, m, ao=1, inner=True):
    """Several faces of one material laid in one go: each (points, tone,
    group); where a later group lies over an earlier one, the earlier gets a
    dark edge there, so leaves and plates stay apart."""
    lit = np.full((b.h, b.w), _LIT[3])
    ids = np.full((b.h, b.w), -1, np.int32)
    whole = np.zeros((b.h, b.w), bool)
    for pts, tone, grp in faces:
        mk = _mask(b, pts)
        lit[mk] = _LIT[tone]
        ids[mk] = grp
        whole |= mk
    if not whole.any():
        return whole
    b.lay(whole, lit, m, sep=True, ao=ao)
    if inner:
        e = np.zeros_like(whole)
        e[:, :-1] |= (ids[:, 1:] > ids[:, :-1]) & whole[:, 1:]
        e[:, 1:] |= (ids[:, :-1] > ids[:, 1:]) & whole[:, :-1]
        e[:-1, :] |= (ids[1:, :] > ids[:-1, :]) & whole[1:, :]
        e[1:, :] |= (ids[:-1, :] > ids[1:, :]) & whole[:-1, :]
        e &= whole & (b.mid == b._mid(m))
        b.tone[e] = np.minimum(b.tone[e], 1)
    return whole


def _paint(b, pts, m, t):
    """A line laid into what is already painted in another material (runes,
    veins): it keeps the shape under it and takes the new colour."""
    mi = b._mid(m)
    for a, c in zip(pts, pts[1:]):
        A, C = b.P(a), b.P(c)
        n = int(max(abs(C[0] - A[0]), abs(C[1] - A[1]))) + 1
        for i in range(n + 1):
            f = i / n
            at = b._at(A[0] + (C[0] - A[0]) * f, A[1] + (C[1] - A[1]) * f)
            if at:
                b.tone[at[1], at[0]] = t
                b.mid[at[1], at[0]] = mi


def _light(b, pt, colour, spill, strength):
    """Light from a glowing thing on what is near it, with no pixel of its
    own (so a part laid over it later hides it)."""
    x, y = b.P(pt)
    b.lights.append((x, y, b.S(spill), colour, strength))


DEPTH = (0.5, -0.86)   # the way a block's depth runs on screen: up and to the right


def chunk(b, c, w, h, ang, m, depth=4.0, chip=0.3, seed=0, tone=3, ao=2, crack=True, way=DEPTH, faces=None):
    """A chunk of weathered heartwood, square as cut stone: a front face with
    its corners knocked off and, behind it, the faces its depth shows, each
    one tone by the way it faces the light. Returns the front (design
    points)."""
    ca, sa = math.cos(ang), math.sin(ang)
    corners = ((-w, -h), (w, -h), (w, h), (-w, h))
    loc = []
    for i, (x, y) in enumerate(corners):
        cut = chip * min(w, h) * (0.5 + _rnd(seed * 7 + i))
        for ax, ay in (corners[i - 1], corners[(i + 1) % 4]):
            L = math.hypot(ax - x, ay - y)
            loc.append((x + (ax - x) / L * cut, y + (ay - y) / L * cut))
    front = [(c[0] + x * ca - y * sa, c[1] + x * sa + y * ca) for x, y in loc]
    D = (way[0] * depth, way[1] * depth)
    mx0 = sum(q[0] for q in front) / len(front)
    my0 = sum(q[1] for q in front) / len(front)
    sides = []
    for i in range(len(front)):
        a, e = front[i], front[(i + 1) % len(front)]
        ex, ey = e[0] - a[0], e[1] - a[1]
        el = math.hypot(ex, ey)
        if el < 1e-6:
            continue
        nx, ny = ey / el, -ex / el
        if nx * ((a[0] + e[0]) / 2 - mx0) + ny * ((a[1] + e[1]) / 2 - my0) < 0:
            nx, ny = -nx, -ny
        if nx * D[0] + ny * D[1] > 0.05 * depth:
            t = faces(nx, ny) if faces else _tone_of(B.Boss._face_lit(nx, ny, 0.1))
            sides.append(([a, e, (e[0] + D[0], e[1] + D[1]), (a[0] + D[0], a[1] + D[1])], t))
    lit = np.full((b.h, b.w), _LIT[3])
    whole = np.zeros((b.h, b.w), bool)
    for f, t in sides:
        mk = _mask(b, f)
        lit[mk] = _LIT[t]
        whole |= mk
    fm = _mask(b, front)
    lit[fm] = _LIT[_front_tones(b, fm, tone, 0.66)][fm]
    whole |= fm
    b.lay(whole, lit, m, sep=True, ao=ao)
    if crack and _rnd(seed * 3 + 1) > 0.35:
        x0 = (_rnd(seed * 5 + 2) - 0.5) * w
        loc = [(x0, -h), (x0 + 1.4, -h + h * 0.45), (x0 + 0.4, -h + h * 0.8)]
        b.tone_path([(c[0] + x * ca - y * sa, c[1] + x * sa + y * ca) for x, y in loc], 1)
    return front


def _hull(pts):
    """The convex hull of pts (monotone chain)."""
    pts = sorted(set((round(x, 5), round(y, 5)) for x, y in pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, e):
        return (a[0] - o[0]) * (e[1] - o[1]) - (a[1] - o[1]) * (e[0] - o[0])

    lo, hi = [], []
    for q in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0:
            lo.pop()
        lo.append(q)
    for q in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], q) <= 0:
            hi.pop()
        hi.append(q)
    return lo[:-1] + hi[:-1]


def _ftone(nx, ny, bias=0.0):
    """The tone of a stone's facet facing (nx, ny) on screen: lit up and to
    the left, in shade down and to the right."""
    d = -(nx * 0.62 + ny * 0.78) / (math.hypot(nx, ny) or 1.0) + bias
    return 5 if d > 0.68 else 4 if d > 0.22 else 2 if d > -0.32 else 1


def rock(b, c, w, h, ang, m, seed=0, tone=3, ao=2, crack=False, bevel=0.42, chip=0.5, jit=0.07, lift=(-0.12, 0.2), bias=0.0):
    """A stone cut in facets, as the picture's: an uneven outline of up to
    eight corners round a flat front face set low and to the left, so its
    bevel shows a broad lit top, a narrow lit left, a dark right side and a
    thin dark foot, each facet one tone. Returns the outline."""
    ca, sa = math.cos(ang), math.sin(ang)
    r = min(w, h)
    corners = ((-w, -h), (w, -h), (w, h), (-w, h))
    loc = []
    for i, (x, y) in enumerate(corners):
        cut = r * (0.14 + chip * _rnd(seed * 7 + i))
        for ax, ay in (corners[i - 1], corners[(i + 1) % 4]):
            L = math.hypot(ax - x, ay - y)
            loc.append((x + (ax - x) / L * cut, y + (ay - y) / L * cut))
    loc = _hull([(x + (_rnd(seed * 11 + j) - 0.5) * 2 * jit * w, y + (_rnd(seed * 13 + j + 5) - 0.5) * 2 * jit * h)
                 for j, (x, y) in enumerate(loc)])
    t = bevel * r
    kx, ky = max(0.2, 1 - t / w), max(0.2, 1 - t / h)
    Lx, Ly = lift[0] * r, lift[1] * r
    lx, ly = Lx * ca + Ly * sa, -Lx * sa + Ly * ca

    def tr(x, y):
        return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)

    S = [tr(x, y) for x, y in loc]
    F = [tr(x * kx + lx, y * ky + ly) for x, y in loc]
    n = len(S)
    lit = np.full((b.h, b.w), _LIT[tone])
    for i in range(n):
        a, e = S[i], S[(i + 1) % n]
        nx, ny = e[1] - a[1], a[0] - e[0]
        if nx * ((a[0] + e[0]) / 2 - c[0]) + ny * ((a[1] + e[1]) / 2 - c[1]) < 0:
            nx, ny = -nx, -ny
        lit[_mask(b, [a, e, F[(i + 1) % n], F[i]])] = _LIT[_ftone(nx, ny, bias)]
    lit[_mask(b, F)] = _LIT[tone]
    b.lay(_mask(b, S), lit, m, sep=True, ao=ao)
    if crack and _rnd(seed * 3 + 1) > 0.3:
        # A crack down from the top of the front face.
        x0 = (_rnd(seed * 5 + 2) - 0.5) * w * kx
        top = -h * ky + ly
        pts = [(x0 + lx, top), (x0 + lx + 1.3, top + h * ky * 0.5), (x0 + lx + 0.3, top + h * ky * 0.95)]
        b.tone_path([tr(x, y) for x, y in pts], 1)
    return S


def _limb(b, a, c, w, m, seed=0, depth=4.0, frac=(0.2, 0.9), tone=3):
    """A stone along a limb, from frac[0] to frac[1] of the way a to c."""
    L = math.dist(a, c) or 1.0
    ang = _ang(a, c)
    f0, f1 = frac
    pad = depth * 0.3
    return rock(b, lerp2(a, c, (f0 + f1) / 2), w + pad, L * (f1 - f0) / 2 + pad, ang, m, seed=seed, tone=tone), ang


def _slab_poly(a, c, w0, w1):
    """The outline B.Boss.slab gives a limb plate (for laying a chain whole)."""
    dx, dy = c[0] - a[0], c[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    a1, a2 = (a[0] + nx * w0 / 2, a[1] + ny * w0 / 2), (a[0] - nx * w0 / 2, a[1] - ny * w0 / 2)
    b1, b2 = (c[0] + nx * w1 / 2, c[1] + ny * w1 / 2), (c[0] - nx * w1 / 2, c[1] - ny * w1 / 2)
    cut0, cut1 = min(w0 * 0.22, L * 0.2), min(w1 * 0.22, L * 0.2)
    ux, uy = dx / L, dy / L
    return [(a1[0] + ux * cut0, a1[1] + uy * cut0), (b1[0] - ux * cut1, b1[1] - uy * cut1), (c[0] + ux * cut1 * 0.6, c[1] + uy * cut1 * 0.6),
            (b2[0] - ux * cut1, b2[1] - uy * cut1), (a2[0] + ux * cut0, a2[1] + uy * cut0), (a[0] - ux * cut0 * 0.6, a[1] - uy * cut0 * 0.6)]


def _bough(b, pts, widths, m, ao=1):
    """A bough, root or cord: plates from point to point, each its own
    width, laid whole so the joints show no seams."""
    segs = []
    for i in range(len(pts) - 1):
        a, c = pts[i], pts[i + 1]
        if i < len(pts) - 2:
            u = _unit(a, c)
            c = (c[0] + u[0] * widths[i + 1] * 0.3, c[1] + u[1] * widths[i + 1] * 0.3)
        segs.append((a, c, widths[i], widths[i + 1]))
    _solid(b, [_slab_poly(*s) for s in segs], m, ao=ao)
    for a, c, w0, w1 in segs:
        b.slab(a, c, w0, w1, m, sep=False, ao=0)


def _leaf(base, ang, ln, wd, grp, bias=0.0):
    """A pointed leaf as two faces, the halves either side of the midrib
    lit apart."""
    a = math.radians(ang)
    u = (math.cos(a), math.sin(a))
    v = (-u[1], u[0])
    tip = (base[0] + u[0] * ln, base[1] + u[1] * ln)
    mid = (base[0] + u[0] * ln * 0.45, base[1] + u[1] * ln * 0.45)
    s1 = (mid[0] + v[0] * wd, mid[1] + v[1] * wd)
    s2 = (mid[0] - v[0] * wd, mid[1] - v[1] * wd)
    t1 = _tone_of(B.Boss._face_lit(v[0] + u[0] * 0.3, v[1] + u[1] * 0.3, 0.7) + bias)
    t2 = _tone_of(B.Boss._face_lit(-v[0] + u[0] * 0.3, -v[1] + u[1] * 0.3, 0.7) + bias)
    return [([base, s1, tip], t1, grp), ([base, tip, s2], t2, grp)]


def _sprig(b, at, ang, size=1.0, seed=0, m=LEAF):
    """Three or four leaves fanned out of a twig's end."""
    spread = (-56, -18, 20, 56) if seed % 2 else (-42, 2, 44)
    order = sorted(range(len(spread)), key=lambda k: -math.cos(math.radians(ang + spread[k] + 128)))
    faces, green = [], []
    for g, k in enumerate(order):
        ln = (7.0 + 1.8 * _rnd(seed * 5 + k)) * size
        (green if (seed + k) % 6 == 0 else faces).extend(_leaf(at, ang + spread[k], ln, 2.5 * size, g))
    _part(b, faces, m, ao=1)
    if green:
        _part(b, green, MOSS, ao=1)


def _clump(b, c, r, seed, m=FOLIAGE):
    """A clump of dark leaves behind the boughs: a core in shade and leaves
    pointing out of it, the ones toward the light laid last."""
    ring = []
    for i in range(8):
        a = math.tau * i / 8 + seed
        rr = r * (0.55 + 0.14 * _rnd(seed * 11 + i))
        ring.append((c[0] + math.cos(a) * rr, c[1] + math.sin(a) * rr * 0.85))
    faces, green = [(ring, 1, 0)], []
    leaves = []
    for i in range(10):
        a = seed * 57 + i * 36 + 16 * (_rnd(seed + i * 3) - 0.5)
        r_ = math.radians(a)
        leaves.append((-0.62 * math.cos(r_) - 0.78 * math.sin(r_), a, i))
    for g, (lit, a, i) in enumerate(sorted(leaves)):
        r_ = math.radians(a)
        base = (c[0] + math.cos(r_) * r * 0.22, c[1] + math.sin(r_) * r * 0.2)
        lf = _leaf(base, a, r * (0.85 + 0.25 * _rnd(seed * 3 + i)), r * 0.32, g + 1, bias=-0.3)
        (green if lit > 0.55 and (i + seed) % 3 == 0 else faces).extend(lf)
    _part(b, faces, m, ao=1)
    if green:
        _part(b, green, MOSS, ao=0)


def _strand(b, top, ln, w=2.0, sway=0.0, m=MOSS):
    """A strand of moss hanging straight down, ragged at its tip."""
    x, y = top
    pts = [(x - w / 2, y), (x + w / 2, y), (x + w * 0.45 + sway * 0.5, y + ln * 0.55), (x + sway + w * 0.12, y + ln),
           (x - w * 0.35 + sway * 0.5, y + ln * 0.62)]
    _flat(b, pts, m, tone=3, band=0.0)
    b.tone_line((x + sway * 0.6 - w * 0.1, y + ln * 0.62), (x + sway, y + ln - 0.6), 5)


def _stud(b, at):
    """A round-headed iron stud."""
    _face(b, Os(at, [(-0.95, -0.95), (0.95, -0.95), (0.95, 0.95), (-0.95, 0.95)]), METAL, 4, sep=True)
    b.tone_px(O(at, -0.4, -0.4), 6)


def _fang(b, l, r, tip, m=BONE, down=True):
    """A tooth: the half toward the light bright, the other in shade."""
    mid = lerp2(l, r, 0.5)
    _part(b, [([l, mid, tip], 5 if down else 4, 0), ([mid, r, tip], 3 if down else 2, 0)], m, ao=0)


def _rune(b, c, ang, segs, spill=7.0):
    """Lines of green fire cut into a block."""
    ca, sa = math.cos(ang), math.sin(ang)

    def L(q):
        return (c[0] + q[0] * ca - q[1] * sa, c[1] + q[0] * sa + q[1] * ca)

    for a, e in segs:
        _paint(b, [L(a), L(e)], SAP, 4)
    _paint(b, [L(segs[0][1]), L(segs[0][1])], SAP, 6)
    _light(b, c, MID, spill, 0.32)


EYE = ("  ddd  ",
       " dmhmd ",
       "dmhhhmd",
       " dmhmd ",
       "  ddd  ")


def _eye(b, at, e, spill=18):
    """A burning eye: a hot core, a ring round it, and its light."""
    if e <= 0.05:
        return
    hot = e > 0.5
    b.glow(at, HI if hot else DEEP, spill=spill * e, strength=0.55 * e)
    cols = {"h": HI if hot else MID, "m": MID if hot else DEEP, "d": DEEP}
    for dy, row in enumerate(EYE):
        for dx, k in enumerate(row):
            if k != " " and (hot or k != "d"):
                b.glow((at[0] + (dx - 3) / K, at[1] + (dy - 2) / K), cols[k])


# ---------------------------------------------------------------- the crown
# Design units from the middle of the head. Each bough: its points and widths.
BOUGHS = (
    # The heart of the crown, out of the top of the head.
    ([(0, -20), (-4, -30), (-9, -38), (-13, -46), (-17, -55), (-22, -63)], [10.0, 8.2, 6.6, 5.2, 3.8, 2.2]),
    ([(1, -22), (2, -32), (3.5, -42), (5, -50), (7, -59)], [9.0, 7.2, 5.6, 4.0, 2.4]),
    ([(2, -21), (7, -29), (12, -37), (17, -44), (23, -52), (29, -61)], [9.0, 7.4, 6.0, 4.6, 3.4, 2.0]),
    # Out to the left.
    ([(-8, -15), (-14, -21), (-21, -27), (-29, -32), (-37, -36), (-45, -40), (-55, -47)], [8.5, 7.2, 6.0, 5.0, 3.9, 2.8, 1.6]),
    ([(-12, -15), (-19, -19), (-27, -21), (-36, -22), (-45, -21), (-52, -19), (-58, -20)], [8.0, 6.6, 5.4, 4.4, 3.4, 2.5, 1.6]),
    ([(-24, -27), (-29, -33), (-36, -35), (-45, -34), (-56, -36)], [5.0, 4.2, 3.4, 2.5, 1.5]),
    ([(-9, -38), (-18, -43), (-26, -47), (-34, -49), (-42, -53)], [5.0, 4.2, 3.2, 2.4, 1.5]),
    # Out to the right.
    ([(9, -15), (15, -21), (22, -25), (30, -28), (38, -31), (45, -35), (52, -40), (59, -45)], [8.5, 7.2, 6.2, 5.2, 4.4, 3.4, 2.5, 1.6]),
    ([(13, -15), (21, -18), (30, -20), (39, -22), (47, -24), (54, -22), (60, -19)], [8.0, 6.6, 5.4, 4.5, 3.6, 2.6, 1.6]),
    ([(17, -44), (25, -47), (33, -50), (40, -54)], [4.6, 3.6, 2.6, 1.5]),
    ([(-4, -30), (-6, -42), (-5, -54), (-3, -63), (-1, -70)], [6.0, 5.0, 3.8, 2.6, 1.5]),
    ([(3.5, -42), (9, -51), (13, -60), (16, -67)], [4.6, 3.6, 2.6, 1.5]),
    ([(-21, -27), (-26, -36), (-31, -44), (-33, -51)], [4.4, 3.6, 2.6, 1.5]),
    ([(22, -25), (28, -34), (33, -41), (36, -47)], [4.4, 3.6, 2.6, 1.5]),
)
TWIGS = (((-13, -46), (-7, -54), 2.6), ((-17, -55), (-12, -61), 1.8), ((5, -50), (11, -56), 2.4), ((17, -44), (16, -55), 2.6),
         ((-37, -36), (-38, -45), 2.4), ((-45, -21), (-48, -14), 2.0), ((38, -31), (40, -41), 2.4), ((47, -24), (50, -16), 2.0),
         ((-45, -40), (-50, -49), 1.8), ((45, -35), (50, -46), 1.8), ((-26, -47), (-28, -55), 2.0), ((25, -47), (27, -56), 2.0))
SPRIGS = ((-22, -63, -112, 1.0), (29, -61, -64, 1.0), (-55, -47, -150, 1.0), (-58, -20, 172, 0.95), (-56, -36, -172, 0.9),
          (59, -45, -32, 1.0), (60, -19, 8, 0.95), (-48, -14, 120, 0.8), (50, -16, 70, 0.8), (-42, -53, -140, 0.9),
          (40, -54, -50, 0.9), (-1, -70, -92, 1.0), (16, -67, -70, 0.95), (50, -46, -50, 0.85), (-50, -49, -130, 0.85))
CLUMPS = ((3, -58, 12.5), (-24, -48, 11.5), (18, -48, 11.5), (-43, -31, 9.5), (40, -34, 9.5), (-8, -44, 11.0), (-12, -61, 9.5),
          (8, -65, 9.0), (30, -55, 9.0), (-35, -43, 9.0), (8, -38, 9.0), (-30, -25, 7.0),
          (30, -25, 7.0), (-20, -36, 8.0), (20, -36, 8.0))
STRANDS = ((-29.5, -17, 10), (36, -22, 11), (-45, -20, 8), (50, -38, 7))
NEAR_STRANDS = ((-18.5, -17, 15), (16, -17, 13))


def _crown(b, J, p, back):
    h = J["head"]
    sw = math.sin(p["t"] * math.tau) * 1.4

    def at(x, y):
        # The boughs sway, more the further out they reach.
        return O(h, x + sw * (-y / 60.0), y)

    if back:
        for x, y, r in CLUMPS:
            _clump(b, at(x, y), r * 0.88, int(abs(x * 3 + y)) % 17 + 1)
        for pts, ws in BOUGHS:
            _bough(b, [at(x, y) for x, y in pts], [w * 1.15 for w in ws], WOOD_F)
        for a, c, w in TWIGS:
            _bough(b, [at(*a), at(*c)], [w, w * 0.6], WOOD_F, ao=0)
        # A pale horn caught in the boughs.
        _bough(b, [at(11, -29), at(12.5, -35), at(15.5, -40)], [2.6, 2.0, 0.9], BONE, ao=1)
        for k, (x, y, a, s) in enumerate(SPRIGS):
            _sprig(b, at(x, y), a - p["fall"] * 90, s, seed=k)
        # The bone charm on its cord, off the right-hand bough.
        top = at(44.5, -26)
        _bough(b, [O(top, -1.6, -1.4), O(top, 1.6, -1.0)], [2.0, 2.0], MOSS, ao=0)
        bot = (top[0] + sw * 0.4, top[1] + 13)
        _bough(b, [top, lerp2(top, bot, 0.5), bot], [0.8, 0.8, 0.8], TAN, ao=0)
        _face(b, [(bot[0] - 0.9, bot[1] - 3.6), (bot[0] + 0.9, bot[1] - 3.6), (bot[0] + 0.9, bot[1] - 2.0), (bot[0] - 0.9, bot[1] - 2.0)],
              TAN, 4, sep=True)
        charm = [(bot[0], bot[1] - 1), (bot[0] + 2.0, bot[1] + 1.8), (bot[0], bot[1] + 5.5), (bot[0] - 2.0, bot[1] + 1.8)]
        _solid(b, [charm], BONE, ao=1)
        _face(b, [charm[0], charm[2], charm[3]], BONE, 5)
        _face(b, [charm[0], charm[1], charm[2]], BONE, 3)
        for x, y, ln in STRANDS:
            _strand(b, at(x, y), ln, 2.2, sway=sw * 0.5)
        return
    # In front: the trunks rising out of the top of the head, and moss
    # hanging over its corners.
    for pts, ws in (([(1, -11), (0, -20), (-1, -27)], [11.0, 8.5, 7.0]), ([(-7, -11), (-11, -17), (-15, -22)], [7.0, 6.0, 5.0]),
                    ([(9, -11), (12, -17), (16, -21)], [7.0, 6.0, 5.0])):
        _bough(b, [at(x, y) for x, y in pts], ws, WOOD)
    b.tone_line(at(-1, -13), at(-2, -25), 2)
    b.tone_line(at(4, -13), at(3, -22), 5)
    _sprig(b, at(-3, -24), -120, 0.75, seed=7, m=MOSS)
    for x, y, ln in NEAR_STRANDS:
        _strand(b, at(x, y), ln, 2.4, sway=sw * 0.5)


def _skull(b, c, s, p):
    """A skull hung in the crown: a broad cranium with a rune cut in its
    brow, angry sockets, a jaw narrowing to a point, moss hanging off it."""
    def S(pts):
        return Os(c, [(x * s, y * s) for x, y in pts])

    outline = S([(-6.0, -6.6), (-3, -8.6), (3.2, -8.6), (6.2, -6.4), (6.6, -1.6), (6.0, 1.6), (3.6, 3.4), (3.1, 6.6), (1.2, 8.4),
                 (-1.4, 8.4), (-3.3, 6.6), (-3.8, 3.4), (-6.2, 1.6), (-6.6, -1.7)])
    _solid(b, [outline], BONE, ao=1)
    b.chisel(O(c, -1.2 * s, -2.6 * s), outline, BONE, bias=0.18, sep=False, ao=0, ridge=False)
    b.tone_path(S([(0, -7.6), (1.8, -5.3), (0, -3.0), (-1.8, -5.3), (0, -7.6)]), 1)
    b.tone_px(O(c, 0, -5.3 * s), 1)
    for pts in (S([(-4.9, -1.4), (-1.2, 0.2), (-1.6, 2.4), (-4.4, 1.8)]), S([(1.2, 0.2), (4.9, -1.4), (4.4, 1.8), (1.6, 2.4)])):
        _face(b, pts, HOLLOW, 1)
    if p["eye"] > 0.4:
        _paint(b, [O(c, -2.6 * s, 1.0 * s), O(c, -2.6 * s, 1.0 * s)], SAP, 3)
        _paint(b, [O(c, 2.6 * s, 1.0 * s), O(c, 2.6 * s, 1.0 * s)], SAP, 3)
    _face(b, S([(-0.9, 3.1), (0.9, 3.1), (0, 4.9)]), HOLLOW, 1)
    for x in (-1.6, -0.3, 1.0):
        b.tone_line(O(c, x * s, 5.6 * s), O(c, x * s, 7.6 * s), 1)
    b.tone_line(O(c, -2.6 * s, 6.5 * s), O(c, 2.6 * s, 6.5 * s), 1)
    b.tone_path(S([(3.0, -8.2), (2.2, -6.4), (3.0, -5.0)]), 2)
    sw = math.sin(p["t"] * math.tau) * 0.6
    for dx, dy, ln in ((-4.2, 4.5, 8), (3.6, 5.5, 11)):
        _strand(b, O(c, dx * s, dy * s), ln, 1.9, sway=sw)


# ---------------------------------------------------------------- the head
def _head(b, J, p):
    h = J["head"]
    jaw = p["jaw"]
    my = 2.8                      # the top of the mouth
    cb = my + 4.6 + jaw * 4.4     # the top of the chin
    # The box of the head; its depth runs up and to the left, so its top
    # and its shaded left side show.
    chunk(b, O(h, 0, (cb + 4.2 - 12) / 2), 15.0, (cb + 4.2 + 12) / 2, _TURN[2], STONE, depth=3.6, chip=0.12, seed=71,
          way=(-0.55, -0.83), faces=lambda nx, ny: 5 if ny < -0.6 else 2, crack=False)
    # A bolt of wood driven into its side.
    chunk(b, O(h, -18.6, -2.5), 1.8, 2.4, _TURN[2], STONE, depth=1.6, chip=0.15, seed=73, way=(-0.55, -0.83), crack=False)
    # The brow: a heavy block across the top, cracked.
    brow = Os(h, [(-16, -13.2), (16.5, -13.2), (16.5, -4.8), (-16, -4.4)])
    _solid(b, [brow], STONE, ao=1)
    _front(b, brow, STONE, tone=4, band=0.7)
    b.tone_path(Os(h, [(3, -13), (2.2, -10), (3.4, -7.2)]), 1)
    b.tone_path(Os(h, [(-11, -13), (-11.8, -11)]), 1)
    # Eye hollows under the brow, green fire in them.
    for pts in (Os(h, [(-12.8, -4.4), (-4, -3.9), (-4.4, 0.8), (-12.2, 0.4)]), Os(h, [(4, -3.9), (12.8, -4.4), (12.2, 0.4), (4.4, 0.8)])):
        _face(b, pts, HOLLOW, 1)
    _eye(b, O(h, -8.2, -1.8), p["eye"], spill=14)
    _eye(b, O(h, 8.4, -1.8), p["eye"], spill=20)
    b.tone_path(Os(h, [(-13.6, 1.4), (-11.6, 3.4), (-12.6, 6)]), 1)
    # The maw, and two rows of long teeth that lock together.
    _face(b, Os(h, [(-12.6, my), (13.2, my - 0.4), (12.6, cb), (-12.1, cb + 0.3)]), HOLLOW, 1, sep=True)
    for k in range(7):
        x0 = -12.2 + k * 3.56
        ln = 4.3 + (0.9 if k % 2 == 0 else 0.0)
        _fang(b, O(h, x0, my - 0.6), O(h, x0 + 3.3, my - 0.7), O(h, x0 + 1.8, my + ln))
    for k in range(6):
        x0 = -10.4 + k * 3.6
        ln = 3.2 + (0.7 if k % 2 else 0.0)
        _fang(b, O(h, x0, cb + 0.5), O(h, x0 + 3.0, cb + 0.4), O(h, x0 + 1.4, cb - ln), down=False)
    b.tone_path(Os(h, [(6.2, cb + 4.2), (7.0, cb + 2.6), (6.4, cb + 1.4)]), 1)
    # Moss over the top corner.
    tuft = Os(h, [(-18.2, -16.4), (-11, -17.6), (-6.8, -14.6), (-9.8, -12.4), (-12.4, -14.0), (-15, -12), (-17.6, -13.6)])
    _solid(b, [tuft], MOSS, ao=1)
    _front(b, tuft, MOSS, tone=4, band=0.6)


# ---------------------------------------------------------------- the body
def _torso(b, J, p):
    n, hp = J["neck"], J["hip"]
    sway = math.sin(p["t"] * math.tau) * 1.4 * p["walk"] + p["cape"] * 3.0
    # A collar of dark cloth round the neck, behind the head.
    collar = Os(n, [(-21, -3), (-15, -12), (16, -13), (23, -3), (17, 4), (-17, 4)])
    _solid(b, [collar], CLOTH_F, ao=1)
    _front(b, collar, CLOTH_F, tone=3, band=0.5)
    # The chest: dark heartwood split by fissures.
    trunk = Os(n, [(-24, 3), (-16, -7), (15, -8), (25, 2), (24, 20)]) + Os(hp, [(22, -2), (21, 6), (-19, 6), (-21, -2)]) + \
        Os(n, [(-23, 22)])
    _solid(b, [trunk], TRUNK, ao=2)
    _front(b, trunk, TRUNK, tone=3, band=0.72)
    for x in (-18, -3.5, 5.5, 18):
        b.tone_line(O(n, x, -2), O(hp, x * 0.9, -9), 1)
        b.tone_line(O(n, x + 1.1, -2), O(hp, x * 0.9 + 1.1, -9), 4)
    # Bone shards driven into its sides.
    for a, c in (((-21, 20.5), (-31, 21.5)), ((20, 21), (29, 20))):
        b.slab(O(n, *a), O(n, *c), 2.3, 2.0, BONE, ao=1)
    # The tails of the stoles, hanging behind the tabard.
    for pts in ([(-23, -6), (-11, -7), (-10.5, 14), (-12.5, 23), (-15, 15), (-17.5, 22), (-20, 13), (-22.5, 18)],
                [(6, -9), (21, -10), (21.5, 10), (19.5, 19), (17, 12), (14.5, 20), (12, 13), (9.5, 18), (7, 12)]):
        q = Os(hp, [(x + sway * max(0.0, y) / 25.0, y) for x, y in pts])
        _solid(b, [q], CLOTH_F, ao=1)
        _front(b, q, CLOTH_F, tone=3, band=0.7)
    # The stoles down the chest.
    for x0, x1 in ((-12.5, -7.5), (8.0, 13.0)):
        q = Os(n, [(x0, -6), (x1, -6.5)]) + Os(hp, [(x1 - 0.5, -8), (x0 - 0.5, -7.5)])
        _solid(b, [q], CLOTH, ao=1)
        _front(b, q, CLOTH, tone=3, band=0.8)
        b.tone_line(O(n, (x0 + x1) / 2, -4), O(hp, (x0 + x1) / 2 - 0.5, -9), 2)
    # The seed-gem in its cage of stakes, in a hollow of the chest.
    c = O(n, 1.0, 10.0)
    core = p["core"]
    _face(b, Os(c, [(-6.5, -7.5), (5.5, -9), (7.6, 0), (5, 8.4), (-5, 8.4), (-7.6, 0)]), HOLLOW, 1, sep=True)
    for x in (-9.5, 9.5):
        b.slab(O(c, x, -12), O(c, x * 0.95, 0.5), 2.2, 2.0, TAN, ao=1)
    b.slab(O(c, -15.5, -4.4), O(c, 15.5, -5.6), 2.6, 2.6, TAN, ao=1)
    gem = Os(c, [(0, -6.2), (4.5, -2.4), (4.3, 2.6), (0, 6.4), (-4.3, 2.6), (-4.5, -2.4)])
    b.chisel(O(c, -1.0, -1.6), gem, SAP, bias=-0.5 + 0.8 * core, sep=True, ao=0, ridge=False)
    if core > 0.1:
        _light(b, c, MID, 15 * core, 0.34 * core)
        _paint(b, [O(c, -1.6, -4.4), O(c, -2.6, -1.8)], SAP, 6 if core > 0.5 else 4)
    for a, e in (((-12.5, 2.4), (0, 11.2)), ((12.5, 1.8), (0, 11.2))):
        b.slab(O(c, *a), O(c, *e), 2.4, 2.2, TAN, ao=1)
    for x, y in ((-9.5, -4.6), (9.5, -5.4)):
        b.tone_line(O(c, x - 1.2, y - 1.1), O(c, x + 1.2, y + 1.1), 1)
    b.streak(O(c, 0.6, 12.4), 6, SAP)
    # The torn tabard, hanging from the belt; its tatters gone to moss.
    hem = [(8, 19), (6, 29), (3.5, 21), (1, 33), (-1.5, 22), (-4, 31), (-6.5, 21), (-9, 28), (-11.5, 18)]
    tab = Os(hp, [(-11, -8), (6.5, -10), (8.0, 4)] + [(x + sway * y / 30.0, y) for x, y in hem] + [(-12.5, 3)])
    _solid(b, [tab], CLOTH, ao=2)
    _front(b, tab, CLOTH, tone=3, band=0.0)
    for x, t in ((-7, 2), (-5.8, 4), (0.5, 2), (1.7, 4), (5.5, 2)):
        b.tone_line(O(hp, x, -3), O(hp, x + sway * 0.6, 20), t)
    tips = _mask(b, Os(hp, [(-17, 19.5), (13, 19.5), (13, 36), (-17, 36)])) & _mask(b, tab)
    b.recolour(tips, MOSS)
    rc = O(hp, -2.5, 4.5)
    _paint(b, Os(rc, [(0, -4.4), (3.1, 0), (0, 4.4), (-3.1, 0), (0, -4.4)]), TAN, 4)
    _paint(b, Os(rc, [(0, 2.4), (0, -1.0)]), TAN, 4)
    _paint(b, Os(rc, [(-1.5, -2.0), (0, -0.6), (1.5, -2.0)]), TAN, 4)
    # The belt, a strap crossing to the hip, studs and an iron buckle.
    belt = Os(hp, [(-25, -12.5), (24, -15), (25, -8.5), (-24, -6)])
    _solid(b, [belt], LEATHER, ao=2)
    _front(b, belt, LEATHER, tone=3, band=0.62)
    strap = Os(hp, [(-6, -10.5), (-1.5, -11.2), (-18.5, -0.5), (-23, -1.2)])
    _solid(b, [strap], LEATHER, ao=1)
    _front(b, strap, LEATHER, tone=2, band=0.0)
    for k in (0.25, 0.5, 0.75):
        _stud(b, lerp2(O(hp, -4, -10.6), O(hp, -20.5, -1), k))
    for x in (-20.5, -14.5, 15, 20.5):
        _stud(b, O(hp, x, lerp(-9.2, -11.8, (x + 25) / 50.0)))
    sw = math.sin(p["t"] * math.tau) * 0.6
    for x, ln in ((-22.5, 12), (-18, 8), (17, 10), (21.5, 14)):
        _strand(b, O(hp, x, lerp(-7.0, -10.0, (x + 25) / 50.0)), ln, 2.0, sway=sw)
    bc = O(hp, 3.5, -10.6)
    frame = Os(bc, [(-4.6, -3.8), (4.6, -3.8), (4.6, 3.8), (-4.6, 3.8)])
    _solid(b, [frame], METAL, ao=1)
    _front(b, frame, METAL, tone=4, band=0.6)
    _face(b, Os(bc, [(-2.7, -2.0), (2.7, -2.0), (2.7, 2.0), (-2.7, 2.0)]), LEATHER, 2, sep=True)
    b.slab(O(bc, -2.7, 0), O(bc, 1.8, 0), 1.1, 1.1, METAL, ao=0)


def _mantle(b, J, p):
    """The moss lying over the far shoulder and down the chest."""
    n = O(J["neck"], -4.0, -3.0)
    pad = Os(n, [(-28, -2), (-22, -10), (-12, -12), (-5, -9), (-4, -1), (-6, 7), (-8.5, 3.5), (-10.5, 11), (-13.5, 5.5), (-16.5, 12),
                 (-19, 6), (-22, 10.5), (-24.5, 4.5), (-27, 7)])
    _solid(b, [pad], MOSS, ao=2)
    _front(b, pad, MOSS, tone=3, band=0.72)
    top = Os(n, [(-26, -3), (-21, -9), (-12, -10.5), (-7, -7.5), (-8, -2), (-11, 2), (-14, -1), (-17, 3), (-20, -1), (-23, 2)])
    _solid(b, [top], MOSS, ao=1)
    _front(b, top, MOSS, tone=4, band=0.0)
    # Tufts of moss over it, pointing down and out.
    faces = []
    for g, (x, y, a) in enumerate(((-25, 3, 105), (-20, 6, 95), (-15, 7, 85), (-10, 5, 80), (-23, -4, 120), (-17, -3, 100),
                                   (-11, -4, 75), (-19, -9, 140), (-12, -10, 60), (-27, -1, 140))):
        faces.extend(_leaf(O(n, x, y), a - p["fall"] * 90, 5.4, 1.9, g))
    _part(b, faces, MOSS, ao=1)


def _shoulder(b, J, near, p):
    """The great block of the shoulder, a twig of autumn leaves out of it;
    moss hangs off the far one, bone shards stick out of the near one."""
    sh = J["sh_n"] if near else J["sh_f"]
    m = STONE if near else STONE_F
    c = O(sh, 3.0, -3.5) if near else O(sh, -6.5, -4.0)
    w, h = (8.2, 7.6) if near else (9.6, 9.0)
    if near:
        rock(b, O(c, 4.5, 6.5), 7.6, 6.8, _TURN[2] + 0.18, m.far(1), seed=89)
    rock(b, c, w + 1.6, h + 1.6, _TURN[2] - (0.12 if near else -0.1), m, seed=13 if near else 17, crack=True)
    if near:
        fold = Os(c, [(-9.5, -9), (-3, -10.5), (-1.5, -4), (-4, 2), (-6.5, -1), (-9, 3)])
        _flat(b, fold, CLOTH_F, tone=3, band=0.5, ao=1)
    base = O(c, -1.5 if near else 2.0, -h - 2.4)
    tw = [base, O(base, -1.0, -4.5), O(base, 0.8, -8.5)]
    _bough(b, tw, [2.4, 1.8, 1.1], WOOD if near else WOOD_F)
    _sprig(b, tw[-1], -90 + (14 if near else -12) - p["fall"] * 90, 0.8, seed=3 if near else 4)
    sw = math.sin(p["t"] * math.tau) * 0.7
    if not near:
        for dx, ln in ((-8.4, 15), (-6.4, 21), (-4.4, 12), (-2.4, 18)):
            _strand(b, O(c, dx, h - 1.6), ln, 2.2, sway=sw)
        return
    n = J["neck"]
    for a, e, w2 in (((19, -3), (30, -5.5), 2.5), ((21, 2.5), (33, 1.0), 2.3), ((15, 8.5), (25, 9.5), 2.2)):
        b.slab(O(n, *a), O(n, *e), w2, w2 * 0.85, BONE, ao=1)


def _upper(b, J, near, p):
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    m = STONE if near else STONE_F
    _limb(b, sh, el, 8.0, m, seed=3 if near else 5, depth=4.6, frac=(0.2, 0.86))
    rock(b, el, 8.6, 7.8, _ang(el, hd), m, seed=7 if near else 9)


def _lower(b, J, near, p):
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    # The free forearm and hand hang in front, on the side the light comes
    # from: lit like the near ones, not in the far side's shade.
    m = STONE if near or not p["two"] else STONE_F
    _, ang = _limb(b, el, hd, 6.8, m, seed=19 if near else 23, depth=4.0, frac=(0.32, 0.86))
    ca, sa = math.cos(ang), math.sin(ang)
    bc = lerp2(el, hd, 0.6)

    def L(x, y):
        return (bc[0] + x * ca - y * sa, bc[1] + x * sa + y * ca)

    band = [L(-7.8, -2.1), L(7.8, -2.1), L(7.8, 2.1), L(-7.8, 2.1)]
    _solid(b, [band], LEATHER, ao=1)
    _front(b, band, LEATHER, tone=3, band=0.0)
    if near:
        for x in (-3.4, 0.2, 3.6):
            _stud(b, L(x, 0))
        # A scrap of cloth with a gold rune, and moss, hanging off it.
        t0 = L(2.5, 2.0)
        tag = [(t0[0] - 1.9, t0[1]), (t0[0] + 1.9, t0[1]), (t0[0] + 2.1, t0[1] + 6.2), (t0[0] + 0.2, t0[1] + 5.0), (t0[0] - 1.7, t0[1] + 6.4)]
        _solid(b, [tag], CLOTH, ao=1)
        _front(b, tag, CLOTH, tone=3, band=0.0)
        _paint(b, [(t0[0], t0[1] + 1.4), (t0[0] + 1.0, t0[1] + 2.6), (t0[0], t0[1] + 3.8), (t0[0] - 1.0, t0[1] + 2.6), (t0[0], t0[1] + 1.4)],
               TAN, 4)
        _strand(b, L(-4.0, 2.0), 11, 1.9)
    else:
        _rune(b, L(0, 0), ang + math.pi / 2, [((0, 1.6), (0, 0)), ((0, 0), (-1.4, -1.6)), ((0, 0), (1.4, -1.6))], spill=6)
    u = _unit(el, hd)
    if near:
        # The fist round the club: knuckles over the shaft, fingers wrapped
        # round the front of it.
        g, d = J["grip"], J["d"]
        nn = (-d[1], d[0])
        rock(b, (g[0] - nn[0] * 3.6, g[1] - nn[1] * 3.6), 8.4, 5.2, math.atan2(d[1], d[0]), m, seed=79, ao=1)
        for i in range(4):
            al = (i - 1.5) * 3.4
            a0 = (g[0] + d[0] * al - nn[0] * 2.4, g[1] + d[1] * al - nn[1] * 2.4)
            a1 = (g[0] + d[0] * (al + 0.5) + nn[0] * 5.0, g[1] + d[1] * (al + 0.5) + nn[1] * 5.0)
            a2 = (a1[0] - d[0] * 1.6 + nn[0] * 1.4, a1[1] - d[1] * 1.6 + nn[1] * 1.4)
            _bough(b, [a0, a1, a2], [3.3, 2.8, 1.4], m, ao=1)
        return
    pc = (hd[0] + u[0] * 2.4, hd[1] + u[1] * 2.4)
    if p["two"]:
        rock(b, pc, 7.4, 6.4, ang, m, seed=83, ao=1)
        return
    # The free hand: a palm stone and four long fingers of stone hanging
    # from it, curling in toward the body, and a thumb.
    raised = hd[1] < J["sh_f"][1] - 6
    dn = O((0, 0), 0, 1)
    fd = u if raised else (u[0] * 0.25 + dn[0] * 0.75, u[1] * 0.25 + dn[1] * 0.75)
    fl = math.hypot(*fd) or 1.0
    fd = (fd[0] / fl, fd[1] / fl)
    v = (-fd[1], fd[0])

    def turn(q, deg):
        a = math.radians(deg)
        return (q[0] * math.cos(a) - q[1] * math.sin(a), q[0] * math.sin(a) + q[1] * math.cos(a))

    tb = (pc[0] + fd[0] * 1.5 - v[0] * 5.8, pc[1] + fd[1] * 1.5 - v[1] * 5.8)
    t1 = turn(fd, -48)
    tj = (tb[0] + t1[0] * 5.6, tb[1] + t1[1] * 5.6)
    t2 = turn(fd, -20)
    _bough(b, [tb, tj, (tj[0] + t2[0] * 3.8, tj[1] + t2[1] * 3.8)], [4.0, 3.2, 1.1], m, ao=1)
    # The fingers fan out from the palm, gaps between them, and curl in
    # toward the body at the tips (outer ones first, so the inner lie over).
    for i in (3, 2, 1, 0):
        off = (i - 1.5) * 4.3
        fi = turn(fd, (-12, -3, 7, 16)[i])
        ln = (6.6, 7.4, 7.2, 6.2)[i]
        base = (pc[0] + fd[0] * 4.0 + v[0] * off, pc[1] + fd[1] * 4.0 + v[1] * off)
        j1 = (base[0] + fi[0] * ln, base[1] + fi[1] * ln)
        f2 = turn(fi, -12)
        j2 = (j1[0] + f2[0] * 5.6, j1[1] + f2[1] * 5.6)
        f3 = turn(fi, -32)
        tip = (j2[0] + f3[0] * 3.8, j2[1] + f3[1] * 3.8)
        _bough(b, [base, j1, j2, tip], [4.2, 3.7, 2.9, 1.0], m, ao=1)
    rock(b, pc, 8.2, 7.0, ang, m, seed=83, ao=1)


# Toes of root under each foot: (base, knuckle, tip) and the base's width,
# the ones further back first.
TOES_N = (([(9, -7.0), (16.5, -6.6), (23, -3.4)], 5.2), ([(-9, -7.0), (-14.5, -6.6), (-19, -3.6)], 4.6),
          ([(6, -3.4), (14.5, -2.2), (22.5, 0.0)], 6.8), ([(-6, -3.4), (-12.5, -2.4), (-18, 0.0)], 6.0))
TOES_F = (([(9, -7.0), (15.5, -6.6), (21, -3.4)], 5.0), ([(-9, -7.0), (-16, -6.6), (-21.5, -3.6)], 4.8),
          ([(6, -3.4), (13.5, -2.2), (19.5, 0.0)], 6.6), ([(-6, -3.4), (-13.5, -2.4), (-19.5, 0.0)], 6.2))


def _toe(b, pts, wb, m):
    """A toe of root: a long wedge lying on the ground, cut along its length
    into a lit top facet and a shaded side, a groove of grain on top."""
    a, k, t = pts

    def up(p0, p1):
        u = _unit(p0, p1)
        n = (-u[1], u[0])
        return n if n[1] <= 0 else (-n[0], -n[1])

    n0, n1 = up(a, k), up(k, t)
    ra = (a[0] - n0[0] * wb * 0.06, a[1] - n0[1] * wb * 0.06)
    rk = (k[0] - n1[0] * wb * 0.04, k[1] - n1[1] * wb * 0.04)
    upper = [(a[0] + n0[0] * wb * 0.5, a[1] + n0[1] * wb * 0.5), (k[0] + n1[0] * wb * 0.34, k[1] + n1[1] * wb * 0.34), t, rk, ra]
    lower = [ra, rk, t, (k[0] - n1[0] * wb * 0.36, k[1] - n1[1] * wb * 0.36), (a[0] - n0[0] * wb * 0.5, a[1] - n0[1] * wb * 0.5)]
    um = _mask(b, upper)
    lit = np.full((b.h, b.w), _LIT[2])
    lit[um] = _LIT[4]
    b.lay(um | _mask(b, lower), lit, m, sep=True, ao=1)
    b.tone_line((a[0] + n0[0] * wb * 0.26, a[1] + n0[1] * wb * 0.26), (k[0] + n1[0] * wb * 0.17, k[1] + n1[1] * wb * 0.17), 3)


def _leg(b, J, near, p):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    m = STONE if near else STONE_F
    _limb(b, hp, kn, 8.8, m, seed=29 if near else 31, depth=4.6, frac=(0.05, 0.8))
    an = O(ft, 0.0, -14.0)
    _, sang = _limb(b, kn, an, 7.4, m, seed=37 if near else 41, depth=4.4, frac=(0.3, 1.0))
    # The foot: a broad low stone on toes of root, an ankle stone on it.
    for pts, wb in (TOES_N if near else TOES_F):
        _toe(b, [O(ft, x, y) for x, y in pts], wb, WOOD if near else WOOD_F)
    rock(b, O(ft, 0.4, -5.6), 13.0 if near else 12.2, 5.8, _TURN[2], m, seed=43 if near else 47, bevel=0.46, lift=(-0.1, 0.26))
    rock(b, O(ft, -0.6, -13.0), 9.4 if near else 8.8, 4.4, _TURN[2] + (0.06 if near else -0.05), m, seed=53 if near else 59)
    if near:
        # Moss grown over the ankle stone: lumps on top, drips over its face.
        pad = Os(ft, [(-9.2, -11.8), (-7.0, -13.6), (-4.0, -12.8), (-1.0, -14.2), (2.6, -13.2), (5.8, -14.0), (8.6, -12.6),
                      (9.8, -10.6), (8.2, -9.2), (7.4, -6.6), (6.0, -8.8), (4.4, -5.4), (2.8, -8.4), (0.8, -6.4), (-1.2, -8.6),
                      (-3.2, -4.8), (-4.9, -8.4), (-6.8, -6.8), (-7.9, -9.4)])
        _solid(b, [pad], MOSS, ao=1)
        _front(b, pad, MOSS, tone=4, band=0.55)
        for x in (-4.0, -1.0, 2.6, 5.8):
            b.tone_px(O(ft, x, -13.0), 6)
        for x0, x1 in ((-2.5, -2.2), (4.2, 4.0)):
            b.tone_line(O(ft, x0, -12.4), O(ft, x1, -10.6), 2)
    # The knee: the biggest stone of the leg, a rune burning in it.
    rock(b, kn, 9.8, 9.0, sang, m, seed=61 if near else 67)
    _rune(b, kn, sang, [((0, 3.2), (0, 0.2)), ((0, 0.2), (-2.4, -2.8)), ((0, 0.2), (2.2, -3.0))])


# ---------------------------------------------------------------- the club
FINGERS = (([(6, 5), (12, 12), (15, 19), (14, 26)], [4.6, 3.6, 2.6, 1.0]),
           ([(9, 2), (17, 7), (23, 13), (26, 20)], [4.2, 3.3, 2.3, 1.0]),
           ([(10, -2), (19, 0), (26, 4), (31, 9)], [4.0, 3.0, 2.0, 0.9]),
           ([(9, -6), (17, -10), (23, -13), (29, -13)], [3.4, 2.6, 1.8, 0.9]),
           ([(4, -8), (8, -14), (13, -18), (18, -19)], [3.0, 2.3, 1.6, 0.8]),
           ([(0, 7), (2, 13), (1, 17)], [3.0, 2.0, 0.9]))
REACH = ((15, 29), (28, 23), (35, 11), (38, -16), (24, -27), (2, 19), (-5, 11), (-5, -11))


def _club(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = H.reach(b, g, d, R.blade, side=14.0, past=12.0, floor=4.0, extra=REACH)
    _bough(b, [at(-17), at(L * 0.45), at(L + 1)], [7.0, 8.2, 9.8], WOOD, ao=2)
    b.tone_line(at(-14, -1.2), at(L - 4, -1.8), 4)
    b.tone_line(at(-10, 1.8), at(L - 8, 2.6), 2)
    for k, s in ((L * 0.3, -0.8), (L * 0.82, 1.6)):
        b.chisel(at(k, s), [at(k - 1.8, s), at(k, s - 1.3), at(k + 1.8, s), at(k, s + 1.3)], WOOD, bias=-0.6, sep=True, ao=0, ridge=False)
    # A cord bound twice round it, a loop of vine hanging from it.
    for k in (L * 0.5, L * 0.555):
        b.slab(at(k - 0.8, -4.7), at(k + 0.8, 4.9), 1.5, 1.5, TAN, ao=0)
    lt = at(L * 0.52, 4.4)
    _bough(b, [lt, (lt[0] - 1.0, lt[1] + 6.0), (lt[0] + 1.5, lt[1] + 11.0), (lt[0] + 4.5, lt[1] + 11.5), (lt[0] + 6.5, lt[1] + 7.0),
               at(L * 0.6, 4.6)], [1.6] * 6, MOSS, ao=0)
    # An iron ring.
    k = L * 0.66
    ring = [at(k - 1.7, -5.9), at(k + 1.7, -6.2), at(k + 1.7, 6.2), at(k - 1.7, 5.9)]
    _solid(b, [ring], METAL, ao=1)
    _front(b, ring, METAL, tone=4, band=0.0)
    b.rivet(at(k, -2.6))
    # The head: roots clenched like a hand round a second gem.
    for pts, ws in FINGERS:
        _bough(b, [at(L + a, s) for a, s in pts], ws, WOOD, ao=1)
    for f in (3, 4):
        pts = FINGERS[f][0]
        a0, a1 = at(L + pts[-2][0], pts[-2][1]), at(L + pts[-1][0], pts[-1][1])
        _sprig(b, a1, math.degrees(math.atan2(a1[1] - a0[1], a1[0] - a0[0])), 0.85, seed=5 + f)
    knot = [at(L - 3, -7.5), at(L + 4, -10), at(L + 11, -6), at(L + 12.5, 2), at(L + 7, 8.5), at(L - 1, 8), at(L - 4, 0)]
    b.chisel(at(L + 4, -1), knot, WOOD, bias=0.08, ao=1, ridge=False)
    moss = [at(L - 3, -7.6), at(L + 4, -10.3), at(L + 9.5, -7.6), at(L + 4.5, -6.0), at(L, -5.2)]
    _solid(b, [moss], MOSS, ao=0)
    _front(b, moss, MOSS, tone=4, band=0.0)
    core = p["core"]
    gc = at(L + 5.5, 0.8)
    gem = [at(L + 5.5 + 3.8 * math.cos(t), 0.8 + 3.8 * math.sin(t)) for t in (0.0, 1.05, 2.1, 3.14, 4.19, 5.24)]
    b.chisel((gc[0] - 0.9, gc[1] - 0.9), gem, SAP, bias=-0.5 + 0.8 * core, sep=True, ao=0, ridge=False)
    if core > 0.1:
        _light(b, gc, MID, 14 * core, 0.4 * core)
        for a, e in (((L + 9, 2), (L + 16, 6.5)), ((L + 9, -1.5), (L + 17, -4.5)), ((L + 2.5, -2.5), (L - 1.5, -5.5))):
            _paint(b, [at(*a), at(*e)], SAP, 4)


# ---------------------------------------------------------------- the whole
def draw(p):
    _set_turn(p)
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (DEEP, 0.3)
    J = H.fallen(H.skeleton(p, R), p)
    b.shadow(J["hip"][0] + p["fall"] * 24, 50 + p["fall"] * 20, ry=7, alpha=85)
    _crown(b, J, p, True)
    _skull(b, O(J["head"], -26.0, -27.0), 1.0, p)
    _leg(b, J, False, p)
    _upper(b, J, False, p)
    if p["sword_behind"]:
        _club(b, J, p)
    _leg(b, J, True, p)
    _torso(b, J, p)
    if not p["two"]:
        # The free hand hangs at the hip in front of the clothes.
        _lower(b, J, False, p)
    _shoulder(b, J, False, p)
    _mantle(b, J, p)
    if p["two"]:
        _lower(b, J, False, p)
    _head(b, J, p)
    _crown(b, J, p, False)
    _skull(b, O(J["head"], 22.0, -27.0), 1.0, p)
    _upper(b, J, True, p)
    _shoulder(b, J, True, p)
    if p["smear"]:
        H.smear(b, J, p, SAP, HI, MID, DEEP, K)
    if not p["sword_behind"]:
        _club(b, J, p)
    _lower(b, J, True, p)
    if p["flame"]:
        H.flame(b, J["hand_f"], p, SAP, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9, ((150, 120, 84, 255), (100, 80, 56, 255), (190, 164, 120, 255)))
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return b.finish()


ANIMS = H.anims()
for row in ANIMS.values():
    for fr in row:
        # The free hand hangs further out and higher than the king's, beside
        # the thigh, so its long fingers end at the knee and not over it.
        x, y = fr["far_hand"]
        if y > 20:
            fr["far_hand"] = (x - 8.0, y - 4.0)
for fr in ANIMS["death"]:
    # The crown turns with the body as it falls and swings out widest half
    # way down: start further left so it stays in the frame.
    fr["bx"] -= 46 * fr["fall"] + 14 * math.sin(math.pi * fr["fall"])
