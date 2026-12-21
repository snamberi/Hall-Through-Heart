"""Tools shared by the bosses drawn the Elder Grove's way: stones cut in
facets, crystals, boughs and glowing cracks, laid in the body's own frame
so the whole body turns together as it falls.

A boss calls set_turn(p) at the top of its draw(p); O(c, dx, dy) is then
the point dx, dy from c in the body's frame. Parts are laid one material at
a time in one go (a lit value per pixel, quantised to the material's seven
tones), so a part is edged only against what already lies behind it.
"""
import math

import numpy as np

TURN = [1.0, 0.0, 0.0]   # cos, sin of the fall's turn, and the turn as a block angle


def set_turn(p):
    a = -p["fall"] * math.pi / 2
    TURN[:] = [math.cos(a), math.sin(a), -a]


def O(c, dx, dy):
    """The point dx, dy from c in the body's own frame (turned as it falls)."""
    ca, sa = TURN[0], TURN[1]
    return (c[0] + dx * ca + dy * sa, c[1] - dx * sa + dy * ca)


def Os(c, pts):
    return [O(c, x, y) for x, y in pts]


def lerp2(a, c, t):
    return (a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t)


def rnd(i):
    return (math.sin(i * 12.9898 + 78.233) * 43758.5453) % 1.0


def ang_of(a, c):
    """The block angle that runs a block's own y axis from a toward c."""
    dx, dy = c[0] - a[0], c[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    return math.atan2(-dx / L, dy / L)


def unit(a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    return (dx / L, dy / L)


# ---------------------------------------------------------------- faces
LIT = np.array([-0.8, -0.45, -0.1, 0.3, 0.6, 0.88, 1.2])   # the lit value that lands on each tone


def tone_of(lit):
    for t, th in ((6, 1.02), (5, 0.74), (4, 0.46), (3, 0.14), (2, -0.22), (1, -0.58)):
        if lit > th:
            return t
    return 0


def pmask(b, pts):
    return b._polym([b.P(q) for q in pts])


def face(b, pts, m, tone, sep=False, ao=0):
    """One flat face in one tone."""
    return b.lay(pmask(b, pts), np.full((b.h, b.w), LIT[tone]), m, sep=sep, ao=ao)


def solid(b, polys, m, ao=2):
    """A part of several faces, first laid whole for its edge and the shadow
    it casts, its faces laid over that."""
    mk = np.zeros((b.h, b.w), bool)
    for pts in polys:
        mk |= pmask(b, pts)
    return b.lay(mk, np.full((b.h, b.w), LIT[3]), m, sep=True, ao=ao)


def front_tones(b, mk, tone=3, band=0.62):
    """The tones of a flat face: one tone, a tone darker low down, a lit rim
    along its upper-left edges and a dark one along its lower-right."""
    t = np.full((b.h, b.w), tone, np.int16)
    if not mk.any():
        return t
    if band:
        ys = np.where(mk.any(axis=1))[0]
        t[int(ys.min() + (ys.max() - ys.min()) * band):, :] -= 1
    up = np.zeros_like(mk)
    up[1:, :] = mk[:-1, :]
    lf = np.zeros_like(mk)
    lf[:, 1:] = mk[:, :-1]
    dn = np.zeros_like(mk)
    dn[:-1, :] = mk[1:, :]
    rt = np.zeros_like(mk)
    rt[:, :-1] = mk[:, 1:]
    dark = mk & ~(dn & rt)
    lit = mk & ~(up & lf) & ~dark
    t[dark] -= 1
    t[lit] = tone + 1
    return np.clip(t, 0, 6)


def front(b, pts, m, tone=3, band=0.62, sep=False, ao=0):
    mk = pmask(b, pts)
    if not mk.any():
        return mk
    return b.lay(mk, LIT[front_tones(b, mk, tone, band)], m, sep=sep, ao=ao)


def flat(b, pts, m, tone=3, band=0.62, ao=1):
    """A flat part laid in one go: edged against what is behind it, casting
    its shadow, its face toned as front_tones."""
    mk = pmask(b, pts)
    if not mk.any():
        return mk
    return b.lay(mk, LIT[front_tones(b, mk, tone, band)], m, sep=True, ao=ao)


def part(b, faces, m, ao=1, inner=True):
    """Several faces of one material laid in one go: each (points, tone,
    group); where a later group lies over an earlier one, the earlier gets a
    dark edge there, so leaves and plates stay apart."""
    lit = np.full((b.h, b.w), LIT[3])
    ids = np.full((b.h, b.w), -1, np.int32)
    whole = np.zeros((b.h, b.w), bool)
    for pts, tone, grp in faces:
        mk = pmask(b, pts)
        lit[mk] = LIT[tone]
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


def clumps(b, tufts, m, ao=1, crevice=2):
    """Clumps of fur, moss or leaves laid in one go, each (root, tip, width,
    tone, curl): a lock swelling from its root and drawn to a point (some
    forked at it), bent by `curl`, lit along its side toward the light and
    darker toward its tip and where it grows out from under the one above.
    Each later clump lies over the earlier ones, a crevice where it
    overlaps them. (The Rime Colossus keeps its own copy.)"""
    lit = np.full((b.h, b.w), LIT[3])
    ids = np.full((b.h, b.w), -1, np.int32)
    whole = np.zeros((b.h, b.w), bool)
    for g, (root, tip, w, tone, curl) in enumerate(tufts):
        u = unit(root, tip)
        L = math.dist(root, tip)
        n = (-u[1], u[0])

        def P(a, s):
            s = s + curl * a * a
            return (root[0] + u[0] * a * L + n[0] * s * w, root[1] + u[1] * a * L + n[1] * s * w)

        if rnd(g * 11 + w) > 0.45:   # forked at its tip, two locks
            pts = [P(-0.1, 0), P(0.04, -0.52), P(0.42, -0.56), P(0.8, -0.34), P(1.02, -0.14), P(0.74, 0.04), P(0.9, 0.3), P(0.42, 0.5),
                   P(0.04, 0.5)]
        else:
            pts = [P(-0.1, 0), P(0.04, -0.52), P(0.42, -0.56), P(0.76, -0.3), P(1, 0), P(0.76, 0.3), P(0.42, 0.56), P(0.04, 0.52)]
        mk = pmask(b, pts)
        if not mk.any():
            continue
        (rx, ry), (tx, ty) = b.P(root), b.P(tip)
        Lp = math.hypot(tx - rx, ty - ry) or 1.0
        ux, uy = (tx - rx) / Lp, (ty - ry) / Lp
        X, Y = b.XX[mk] - rx, b.YY[mk] - ry
        a = (X * ux + Y * uy) / Lp
        sv = (X * -uy + Y * ux) / b.S(w * 0.56) - curl * a * a / 0.56
        shade = sv * (-uy * -0.62 + ux * -0.78)
        lit[mk] = (LIT[tone] + 0.5 * shade - 0.4 * np.clip((a - 0.55) / 0.45, 0, 1) - 0.36 * np.clip((0.16 - a) / 0.16, 0, 1))
        ids[mk] = g
        whole |= mk
    if not whole.any():
        return
    b.lay(whole, lit, m, sep=True, ao=ao)
    e = np.zeros_like(whole)
    e[:, :-1] |= (ids[:, 1:] > ids[:, :-1]) & whole[:, 1:]
    e[:, 1:] |= (ids[:, :-1] > ids[:, 1:]) & whole[:, :-1]
    e[:-1, :] |= (ids[1:, :] > ids[:-1, :]) & whole[1:, :]
    e[1:, :] |= (ids[:-1, :] > ids[1:, :]) & whole[:-1, :]
    e &= whole & (b.mid == b._mid(m))
    b.tone[e] = np.minimum(b.tone[e], crevice)


def inlay(b, pts, m, t):
    """A line laid into what is already painted in another material (runes,
    cracks, veins): it keeps the shape under it and takes the new colour."""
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


def light(b, pt, colour, spill, strength):
    """Light from a glowing thing on what is near it, with no pixel of its
    own (so a part laid over it later hides it)."""
    x, y = b.P(pt)
    b.lights.append((x, y, b.S(spill), colour, strength))


def glow_line(b, pts, m, colour=None, tone=5, spill=0.0, strength=0.28):
    """A glowing crack or rune cut into a part already laid: the line takes
    the glow's tone, its first point burns hottest, and with `spill` its
    light falls on what is round it."""
    inlay(b, pts, m, tone)
    inlay(b, [pts[0], pts[0]], m, 6)
    if spill and colour:
        mx = sum(q[0] for q in pts) / len(pts)
        my = sum(q[1] for q in pts) / len(pts)
        light(b, (mx, my), colour, spill, strength)


# ---------------------------------------------------------------- stones
def hull(pts):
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


def ftone(nx, ny, bias=0.0):
    """The tone of a stone's facet facing (nx, ny) on screen: lit up and to
    the left, in shade down and to the right."""
    d = -(nx * 0.62 + ny * 0.78) / (math.hypot(nx, ny) or 1.0) + bias
    return 5 if d > 0.68 else 4 if d > 0.22 else 2 if d > -0.32 else 1


def rock(b, c, w, h, ang, m, seed=0, tone=3, ao=2, crack=False, bevel=0.42, chip=0.5, jit=0.07, lift=(-0.12, 0.2), bias=0.0,
         cut0=0.14):
    """A stone cut in facets: an uneven outline of up to eight corners round
    a flat front face set low and to the left, so its bevel shows a broad
    lit top, a narrow lit left, a dark right side and a thin dark foot, each
    facet one tone. `w`, `h` are half its size, `ang` its turn on screen;
    each corner is cut off by cut0 to cut0 + chip of its smaller half, so
    a larger cut0 rounds it into a boulder. Returns the outline."""
    ca, sa = math.cos(ang), math.sin(ang)
    r = min(w, h)
    corners = ((-w, -h), (w, -h), (w, h), (-w, h))
    loc = []
    for i, (x, y) in enumerate(corners):
        cut = r * (cut0 + chip * rnd(seed * 7 + i))
        for ax, ay in (corners[i - 1], corners[(i + 1) % 4]):
            L = math.hypot(ax - x, ay - y)
            loc.append((x + (ax - x) / L * cut, y + (ay - y) / L * cut))
    loc = hull([(x + (rnd(seed * 11 + j) - 0.5) * 2 * jit * w, y + (rnd(seed * 13 + j + 5) - 0.5) * 2 * jit * h)
                for j, (x, y) in enumerate(loc)])
    t = bevel * r
    kx, ky = max(0.2, 1 - t / w), max(0.2, 1 - t / h)
    Lx, Ly = lift[0] * r, lift[1] * r
    lx, ly = Lx * ca + Ly * sa, -Lx * sa + Ly * ca

    def tr(x, y):
        return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)

    S = [tr(x, y) for x, y in loc]
    Fr = [tr(x * kx + lx, y * ky + ly) for x, y in loc]
    n = len(S)
    lit = np.full((b.h, b.w), LIT[tone])
    for i in range(n):
        a, e = S[i], S[(i + 1) % n]
        nx, ny = e[1] - a[1], a[0] - e[0]
        if nx * ((a[0] + e[0]) / 2 - c[0]) + ny * ((a[1] + e[1]) / 2 - c[1]) < 0:
            nx, ny = -nx, -ny
        lit[pmask(b, [a, e, Fr[(i + 1) % n], Fr[i]])] = LIT[ftone(nx, ny, bias)]
    lit[pmask(b, Fr)] = LIT[tone]
    b.lay(pmask(b, S), lit, m, sep=True, ao=ao)
    if crack and rnd(seed * 3 + 1) > 0.3:
        x0 = (rnd(seed * 5 + 2) - 0.5) * w * kx
        top = -h * ky + ly
        pts = [(x0 + lx, top), (x0 + lx + 1.3, top + h * ky * 0.5), (x0 + lx + 0.3, top + h * ky * 0.95)]
        b.tone_path([tr(x, y) for x, y in pts], 1)
    return S


def block(b, top, depth, m, tone=4, ao=2, sides=(3, 2, 1), rim=True, edge=True):
    """A slab seen from above and in front: its top face `top` (points as O
    places them, made convex) and, under each edge of it that faces the
    viewer, a face `depth` deep in the body's frame. The top takes `tone`,
    lit one tone up along its upper-left edges; a side face takes sides[0]
    facing down and to the left, sides[1] facing down, sides[2] facing down
    and to the right; with `edge`, the top's front edge catches the light.
    Laid in one go. Returns the top's outline."""
    T = hull(top)
    n = len(T)
    cx = sum(q[0] for q in T) / n
    cy = sum(q[1] for q in T) / n
    dv = (TURN[1] * depth, TURN[0] * depth)
    lit = np.full((b.h, b.w), LIT[sides[1]])
    tm = pmask(b, T)
    whole = tm.copy()
    for i in range(n):
        a, e = T[i], T[(i + 1) % n]
        nx, ny = e[1] - a[1], a[0] - e[0]
        if nx * ((a[0] + e[0]) / 2 - cx) + ny * ((a[1] + e[1]) / 2 - cy) < 0:
            nx, ny = -nx, -ny
        if nx * dv[0] + ny * dv[1] <= 0:
            continue
        k = nx / (math.hypot(nx, ny) or 1.0)
        t = sides[0] if k < -0.45 else sides[2] if k > 0.45 else sides[1]
        mk = pmask(b, [a, e, (e[0] + dv[0], e[1] + dv[1]), (a[0] + dv[0], a[1] + dv[1])])
        lit[mk] = LIT[t]
        whole |= mk
    tt = np.full((b.h, b.w), tone, np.int16)
    if rim:
        up = np.zeros_like(tm)
        up[1:, :] = tm[:-1, :]
        lf = np.zeros_like(tm)
        lf[:, 1:] = tm[:, :-1]
        tt[tm & ~(up & lf)] = tone + 1
    if edge:
        dn = np.zeros_like(tm)
        dn[:-1, :] = tm[1:, :]
        tt[tm & ~dn & np.roll(whole & ~tm, -1, axis=0)] = tone + 1
    lit[tm] = LIT[np.clip(tt, 0, 6)][tm]
    b.lay(whole, lit, m, sep=True, ao=ao)
    return T


def limb(b, a, c, w, m, seed=0, depth=4.0, frac=(0.2, 0.9), tone=3, **kw):
    """A stone along a limb, from frac[0] to frac[1] of the way a to c.
    Returns its outline and its turn."""
    L = math.dist(a, c) or 1.0
    ang = ang_of(a, c)
    f0, f1 = frac
    pad = depth * 0.3
    return rock(b, lerp2(a, c, (f0 + f1) / 2), w + pad, L * (f1 - f0) / 2 + pad, ang, m, seed=seed, tone=tone, **kw), ang


def slab_poly(a, c, w0, w1):
    """The outline Boss.slab gives a limb plate (for laying a chain whole)."""
    dx, dy = c[0] - a[0], c[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    a1, a2 = (a[0] + nx * w0 / 2, a[1] + ny * w0 / 2), (a[0] - nx * w0 / 2, a[1] - ny * w0 / 2)
    b1, b2 = (c[0] + nx * w1 / 2, c[1] + ny * w1 / 2), (c[0] - nx * w1 / 2, c[1] - ny * w1 / 2)
    cut0, cut1 = min(w0 * 0.22, L * 0.2), min(w1 * 0.22, L * 0.2)
    ux, uy = dx / L, dy / L
    return [(a1[0] + ux * cut0, a1[1] + uy * cut0), (b1[0] - ux * cut1, b1[1] - uy * cut1), (c[0] + ux * cut1 * 0.6, c[1] + uy * cut1 * 0.6),
            (b2[0] - ux * cut1, b2[1] - uy * cut1), (a2[0] + ux * cut0, a2[1] + uy * cut0), (a[0] - ux * cut0 * 0.6, a[1] - uy * cut0 * 0.6)]


def bough(b, pts, widths, m, ao=1):
    """A bough, root, haft or cord: plates from point to point, each its
    own width, laid whole so the joints show no seams."""
    segs = []
    for i in range(len(pts) - 1):
        a, c = pts[i], pts[i + 1]
        if i < len(pts) - 2:
            u = unit(a, c)
            c = (c[0] + u[0] * widths[i + 1] * 0.3, c[1] + u[1] * widths[i + 1] * 0.3)
        segs.append((a, c, widths[i], widths[i + 1]))
    solid(b, [slab_poly(*s) for s in segs], m, ao=ao)
    for a, c, w0, w1 in segs:
        b.slab(a, c, w0, w1, m, sep=False, ao=0)


# ---------------------------------------------------------------- crystals
def prism(b, base, ang, ln, w, m, frame=True, tip=0.3, ao=1, sink=2.0, tones=(4, 3, 1)):
    """A crystal: a six-sided prism standing out of `base` at angle `ang`
    (degrees, 0 to the right, -90 straight up; in the body's frame unless
    `frame` is False), `ln` long and `w` wide, pointed in a pyramid. Seen
    side on, three of its faces show: the one toward the light bright, the
    middle one, the other in shade, a glint up the lit edge. Its foot starts
    `sink` inside what it grows from. Returns its tip."""
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    n = (-d[1], d[0])

    def P(s, t):
        dx, dy = d[0] * s + n[0] * t, d[1] * s + n[1] * t
        return O(base, dx, dy) if frame else (base[0] + dx, base[1] + dy)

    q, o = P(0, -1), P(0, 0)
    left_lit = -((q[0] - o[0]) * 0.62 + (q[1] - o[1]) * 0.78) > 0
    s0, sh = -sink, ln * (1 - tip)
    xs = (-w / 2, -w / 6, w / 6, w / 2)
    hi, mi, lo = tones
    tl, tr = (hi, lo) if left_lit else (lo, hi)
    faces = (([P(s0, xs[0]), P(sh, xs[0]), P(sh, xs[1]), P(s0, xs[1])], tl),
             ([P(s0, xs[1]), P(sh, xs[1]), P(sh, xs[2]), P(s0, xs[2])], mi),
             ([P(s0, xs[2]), P(sh, xs[2]), P(sh, xs[3]), P(s0, xs[3])], tr),
             ([P(sh, xs[0]), P(ln, 0), P(sh, xs[1])], min(6, tl + 1)),
             ([P(sh, xs[1]), P(ln, 0), P(sh, xs[2])], min(6, mi + 1)),
             ([P(sh, xs[2]), P(ln, 0), P(sh, xs[3])], min(6, tr + 1)))
    lit = np.full((b.h, b.w), LIT[mi])
    whole = np.zeros((b.h, b.w), bool)
    for pts, t in faces:
        mk = pmask(b, pts)
        lit[mk] = LIT[t]
        whole |= mk
    b.lay(whole, lit, m, sep=True, ao=ao)
    edge = xs[1] if left_lit else xs[2]
    b.tone_line(P(ln * 0.08, edge), P(sh, edge), 6)
    return P(ln, 0)


# ---------------------------------------------------------------- eyes
EYE = ("  ddd  ",
       " dmhmd ",
       "dmhhhmd",
       " dmhmd ",
       "  ddd  ")


def eye(b, at, e, hi, mid, deep, k, spill=18, pattern=EYE):
    """A burning eye: a hot core, a ring round it, and its light."""
    if e <= 0.05:
        return
    hot = e > 0.5
    b.glow(at, hi if hot else deep, spill=spill * e, strength=0.55 * e)
    cols = {"h": hi if hot else mid, "m": mid if hot else deep, "d": deep}
    rows, cols_n = len(pattern), len(pattern[0])
    for dy, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch != " " and (hot or ch != "d"):
                b.glow((at[0] + (dx - cols_n // 2) / k, at[1] + (dy - rows // 2) / k), cols[ch])


# ---------------------------------------------------------------- plate armour
# The Hollow King's pieces, shared by the armoured humanoid bosses.
def erode(mk, n):
    """A mask shrunk by n pixels on every side."""
    out = mk.copy()
    for _ in range(n):
        e = out.copy()
        e[1:, :] &= out[:-1, :]
        e[:-1, :] &= out[1:, :]
        e[:, 1:] &= out[:, :-1]
        e[:, :-1] &= out[:, 1:]
        out = e
    return out


def inside(x, y, poly):
    """Whether (x, y) lies inside the polygon."""
    c = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi:
            c = not c
        j = i
    return c


def tube(b, a, c, w0, w1, m, ao=1, tones=(1, 2, 3, 3, 4, 5, 4)):
    """A plate wrapped round a limb from a to c (w0 half wide at a, w1 at c):
    bands along it, darkest on the side turned from the light, brightest
    just inside its lit edge, so it reads as rounded steel."""
    u = unit(a, c)
    v = (-u[1], u[0])
    if -(v[0] * 0.62 + v[1] * 0.78) < 0:
        v = (-v[0], -v[1])
    n = len(tones)
    faces = []
    for i in range(n):
        f0, f1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
        faces.append(([(a[0] + v[0] * w0 * f0, a[1] + v[1] * w0 * f0), (a[0] + v[0] * w0 * f1, a[1] + v[1] * w0 * f1),
                       (c[0] + v[0] * w1 * f1, c[1] + v[1] * w1 * f1), (c[0] + v[0] * w1 * f0, c[1] + v[1] * w1 * f0)], tones[i], 0))
    part(b, faces, m, ao=ao, inner=False)


def ring(b, a, c, f, w, m, ln=1.0):
    """A band round a limb, f of the way from a to c."""
    u = unit(a, c)
    q = lerp2(a, c, f)
    b.slab((q[0] - u[0] * ln, q[1] - u[1] * ln), (q[0] + u[0] * ln, q[1] + u[1] * ln), w, w, m, ao=1)


def gem(b, c, w, h, m, tone, glint=True):
    """A cut stone: four faces round a point, lit from the upper left."""
    x, y = c
    top, rt, bot, lf = (x, y - h), (x + w, y), (x, y + h), (x - w, y)
    part(b, [([lf, top, c], min(6, tone + 1), 0), ([top, rt, c], tone, 0), ([lf, c, bot], tone - 1, 0), ([c, rt, bot], max(0, tone - 2), 0)],
         m, ao=0, inner=False)
    if glint:
        b.tone_px(lerp2(c, top, 0.45), 6)


def dome(b, s, cx, base, w, h, m, tilt=0.0, n=8, rings=((0.66, -0.12), (0.34, 0.36)), cap=5, ao=2):
    """A dome cut in facets over a base line: two rings of facets round a
    lit cap set toward the upper left, each facet toned by the way it faces.
    `tilt` lets its outer side down. Returns its placer: a point from the
    middle of its foot, as the dome is turned and tilted."""
    def L(x, y):
        return O(s, cx + x, base + y + tilt * x / w)

    loc = [(w * math.cos(math.pi * (1 - i / n)), -h * math.sin(math.pi * (1 - i / n))) for i in range(n + 1)]
    loc += [(w * 0.97, h * 0.14), (0.0, h * 0.2), (-w * 0.97, h * 0.14)]
    pc = (-0.3 * w, -0.46 * h)
    faces, prev = [], loc
    for r, bias in rings:
        inner = [(pc[0] + (x - pc[0]) * r, pc[1] + (y - pc[1]) * r) for x, y in loc]
        for i in range(len(loc)):
            j = (i + 1) % len(loc)
            (x0, y0), (x1, y1) = prev[i], prev[j]
            nx, ny = y1 - y0, x0 - x1
            if nx * ((x0 + x1) / 2 - pc[0]) + ny * ((y0 + y1) / 2 - pc[1]) < 0:
                nx, ny = -nx, -ny
            faces.append(([L(*prev[i]), L(*prev[j]), L(*inner[j]), L(*inner[i])], ftone(nx, ny, bias), 0))
        prev = inner
    faces.append(([L(*q) for q in prev], cap, 0))
    part(b, faces, m, ao=ao, inner=False)
    return L


def band(L, w, y0, y1, sag, n=8):
    """A strip along a dome's foot (L its placer) from y0 to y1, sagging in
    the middle."""
    xs = [-w + 2 * w * i / n for i in range(n + 1)]
    top = [L(x, y0 + sag * (1 - (x / w) ** 2)) for x in xs]
    bot = [L(x, y1 + sag * 1.25 * (1 - (x / w) ** 2)) for x in reversed(xs)]
    return top + bot
