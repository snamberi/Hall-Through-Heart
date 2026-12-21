"""The Sunless Prophet (hth-boss-design: a priest of the sun that went out).

Drawn from the user's picture of him (December 2026).

A preacher of the sun that went out, robed in crimson and gold. His face is
a mask of smooth gold, calm and smiling, its eyes burning white, framed by
a brown hood bordered in red and gold over a grey veil. Behind his head
hangs his god: a great black sun, a disc of dark teal in a ring of gold,
thin gold spokes across it and long gold rays standing out all round it,
its light warm on his hood and shoulders. Over his shoulders lies a mantle
of crimson capes, two deep, bordered in gold, a gold medallion on each; a
gold breastplate wrought in scrolls has a gold diamond burning at its
heart. Under a crimson sash with a gold diamond hung at its front falls a
crimson tabard, a gold rune down it, its foot a point; cream panels either
side of it, bordered and hemmed in gold, plaques of green framed in gold
hung over them. Over all a brown robe falls open from his shoulders to the
ground, spreading wide and torn at its foot, edged and written in gold, its
long sleeves hanging from his arms. His gloves are white, his boots gold.
One hand holds out his sceptre, a gold sun on a short staff, a green banner
hung under it and red cords by his hand; the other holds up a small rod, a
white star of fire at its tip and red beads under it, feathers hanging from
his wrist.

Every part is laid in the body's own frame (O), so when he falls in death
the whole of him turns together. The halo, the sun on his sceptre, his eyes
and the diamond in his breast burn with `eye` and `core`: dark while he
kneels in prayer and once he dies.

His moves (BossDB "sunless_prophet": meteor, volley, summon, then teleport
and spiral) play the humanoid rows (humanoid.py) in poses of his own:
  cast    the sceptre raised high over his halo, the other hand lifted in
          fire, the black sun blazing (meteors, volleys, summons, teleport)
  cleave  the sceptre swept round him in a wide arc of gold (the spiral)
  slam    the sceptre brought down sun first into the ground before him
  charge  borne in on his robes, the sceptre held out level before him
The intro: knelt in prayer, dark, he rises, lifts his arms and the sun in
his halo kindles. Extra pose keys: `flare` (the halo blazing, its rays
longer), `pray` (his hands brought together before his breast).
"""
import math

import numpy as np

from bosses import facets as F
from bosses import humanoid as H
from bosses import paint as B
from bosses.facets import LIT, O, Os, TURN, ang_of, bough, face, flat, lerp2, part, rock, unit
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=34.0, shin=33.0, torso=32.0, upper=21.0, fore=20.0, hip_up=66.0, blade=33.0,
          head=(1.0, -18.0), shoulder=18.0, feet=12.0, hips=7.0, two_hand=12.0)
K = R.k

GOLD = mat("fff0a0", "d4a436", "6a4412")       # his mask, the trim, the rays of his halo
GOLD_F = GOLD.far(1)
CRIMSON = mat("d4483c", "8c1c24", "3a0812")    # the mantle, the sleeves, the tabard
CRIMSON_F = CRIMSON.far(1)
CREAM = mat("f8ecd0", "cdb88c", "6c5834")      # the side panels of his skirt
ROBE = mat("8e6238", "45291a", "1a0d08")       # the brown outer robe and the hood
ROBE_F = ROBE.far(1)
DISC = mat("3e7c76", "17403e", "081a1a")       # the black sun behind him
GLOVE = mat("fbfbf4", "bdbdc6", "5c5c6e")      # his white gloves, the veil, the feathers
BANNER = mat("aab450", "5a6c2c", "1e2c10")     # the green of the banner and the plaques
BRONZE = mat("cc9450", "7e4e24", "361a0a")     # his breastplate
GLOW = mat("fffce6", "ffd66c", "d6861e", glint="ffffff")   # the sun's light, his eyes
HI = (255, 250, 226, 255)
MID = (255, 214, 108, 255)
DEEP = (214, 134, 30, 255)

ROUND = (1, 2, 2, 3, 3, 3, 2, 2, 2, 1, 1)
ROUND7 = (1, 2, 3, 3, 2, 2, 1)
# The front of him lies a little to his near side of the neck: he is
# turned that way.
FRONT = 2.0
# The rays of the black sun, round from straight up: long ones every 36
# degrees, short ones between them (angle, length past the ring, width).
RAYS = tuple((-90.0 + 36.0 * i, 20.0, 5.4) for i in range(10)) + tuple((-72.0 + 36.0 * i, 8.0, 3.4) for i in range(10))
HALO_R = (25.0, 29.6)      # the ring's inner and outer radius
# Each shoulder's capes: the middle of the cap's foot from the shoulder,
# its half width and height, how far its outer side drops.
MANTLE_N = dict(c=(3.0, 1.0), w=12.4, h=10.0, tilt=7.6)
MANTLE_F = dict(c=(-3.4, 1.4), w=13.0, h=10.4, tilt=-8.0)
# The robe behind him: its tongues, from his near side round to his far
# side, how far each falls short of the ground and how far up the slit
# after it runs.
TONGUES = ((3, 0.9), (0, 0.84), (7, 0.9), (1, 0.86), (4, 0.92), (0, 0.88), (6, 0.9), (2, 0.86), (0, 0.9), (5, 0.86), (1, 0.9),
           (4, 0.88))
# The robe's broad falls from each shoulder, outermost first: the angle out
# from straight down, how far short of the ground it ends, its half width
# where it is gathered and at its foot, gold down its inner edge, runes.
FALLS_F = ((28.0, 5.0, 4.6, 13.6, 0, 0), (17.0, 0.0, 5.0, 13.6, 0, 2), (6.0, 6.0, 4.6, 10.0, -1, 1))
FALLS_N = ((-25.0, 6.0, 4.4, 12.4, 0, 0), (-15.0, 1.0, 4.8, 12.6, 0, 2), (-5.0, 7.0, 4.4, 9.4, 1, 1))


# ------------------------------------------------------------------ pieces
def _at(c):
    """A placer in his own frame from c."""
    return lambda x, y: O(c, x, y)


def _limb(a, c):
    """A placer along the limb a to c: x across it (toward the light when
    positive), y down it from a."""
    u = unit(a, c)
    v = (-u[1], u[0])
    if -(v[0] * 0.62 + v[1] * 0.78) < 0:
        v = (-v[0], -v[1])
    return lambda x, y: (a[0] + v[0] * x + u[0] * y, a[1] + v[1] * x + u[1] * y)


def _band(b, L, w, y0, y1, sag, m, tones=ROUND7, flare=1.0, ao=1, lift=0.0):
    """A curved band through placer L: `w` half wide, from y0 to y1, bowed
    down in the middle by `sag` as a ring round him is seen from above, its
    foot `flare` times as wide, its foot's corners drawn up by `lift`; cut
    in bands toned across it, so it reads as rounded. Returns the points of
    its foot edge."""
    n = len(tones)
    xs = [-1 + 2 * i / n for i in range(n + 1)]
    fine = [-1 + 2 * i / (4 * n) for i in range(4 * n + 1)]

    def tp(s):
        return L(w * s, y0 + sag * (1 - s * s))

    def bt(s):
        return L(w * flare * s, y1 + sag * 1.25 * (1 - s * s) - lift * max(0.0, (abs(s) - 0.55) / 0.45) ** 2)

    faces = []
    for i in range(n):
        seg = [s for s in fine if xs[i] - 1e-9 <= s <= xs[i + 1] + 1e-9]
        faces.append(([tp(s) for s in seg] + [bt(s) for s in reversed(seg)], tones[i], 0))
    part(b, faces, m, ao=ao, inner=False)
    return [bt(s) for s in fine]


def _hemmed(b, L, w, y0, y1, sag, m, trim, tones, flare=1.0, hem=2.2, ao=1, lift=0.0, line=0):
    """A _band of cloth with a hem of `trim` along its foot, `hem` deep, and
    (given a tone, `line`) a thin line of it a little above."""
    _band(b, L, w, y0, y1, sag, m, tones, flare=flare, ao=ao, lift=lift)
    n = len(tones)
    fine = [-1 + 2 * i / (4 * n) for i in range(4 * n + 1)]

    def edge(y):
        f = (y - y0) / (y1 - y0)
        return [L(w * (1 + (flare - 1) * f) * s, y + sag * (1 + 0.25 * f) * (1 - s * s) - lift * f * max(0.0, (abs(s) - 0.55) / 0.45) ** 2)
                for s in fine]

    hi, lo = edge(y1 - hem), edge(y1)
    faces = []
    for i in range(n):
        a, c = 4 * i, 4 * (i + 1)
        faces.append((hi[a:c + 1] + lo[a:c + 1][::-1], min(5, tones[i] + 1), 0))
    part(b, faces, trim, ao=0, inner=False)
    if line:
        F.inlay(b, edge(y1 - hem - 2.4), trim, line)
    return lo


def _panel(b, c, x0, x1, y0, foot, m, folds, ao=1):
    """A panel of cloth hung from c: its top edge from x0 to x1 at y0, its
    foot the points `foot` from its far side to its near side; it hangs in
    folds, stripes down it (from, to, tone) as shares of its width, widening
    as it falls. Returns its mask."""
    mk = F.pmask(b, Os(c, [(x0, y0), (x1, y0)] + list(reversed(foot))))
    if not mk.any():
        return mk
    (xa, ya), (xb, yb) = foot[0], foot[-1]
    low = max(y for _, y in foot) + 1.0

    def at(s, t):
        return (x0 + (x1 - x0) * s + (xa + (xb - xa) * s - (x0 + (x1 - x0) * s)) * t, y0 + (low - y0) * t)

    lit = np.full((b.h, b.w), LIT[3])
    for s0, s1, tone in folds:
        lit[F.pmask(b, Os(c, [at(s0, 0.0), at(s1, 0.0), at(s1, 1.0), at(s0, 1.0)])) & mk] = LIT[tone]
    return b.lay(mk, lit, m, sep=True, ao=ao)


def _shell(b, c, x0, x1, top, bot, tones, m, ao=1):
    """A rounded part of his body from x0 to x1 (from c, in his own frame),
    its top and foot edges given as functions of x: cut in upright bands
    toned across it, so it reads as curved."""
    n = len(tones)
    faces = []
    for i in range(n):
        xa, xb = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        xm = (xa + xb) / 2
        faces.append((Os(c, [(xa, top(xa)), (xm, top(xm)), (xb, top(xb)), (xb, bot(xb)), (xm, bot(xm)), (xa, bot(xa))]), tones[i], 0))
    part(b, faces, m, ao=ao, inner=False)


def _star(b, c, w, h, m, tone):
    """A four-pointed star cut in eight faces, lit from the upper left."""
    x, y = c
    k = 0.3
    pts = [(x, y - h), (x + w * k, y - h * k), (x + w, y), (x + w * k, y + h * k), (x, y + h), (x - w * k, y + h * k), (x - w, y),
           (x - w * k, y - h * k)]
    faces = []
    for i in range(8):
        a, e = pts[i], pts[(i + 1) % 8]
        mx, my = (a[0] + e[0]) / 2 - x, (a[1] + e[1]) / 2 - y
        faces.append(([c, a, e], max(0, min(6, tone + F.ftone(mx, my) - 3)), 0))
    part(b, faces, m, ao=0, inner=False)


def _oval(b, c, rx, ry, m, pts=None, lift=0.0, ao=1, sep=True):
    """A rounded form: the ellipse rx by ry round c (or the outline `pts`),
    shaded as a dome lit from the upper left and in front."""
    if pts is None:
        pts = [O(c, rx * math.cos(i / 24 * math.tau), ry * math.sin(i / 24 * math.tau)) for i in range(24)]
    mk = F.pmask(b, pts)
    if not mk.any():
        return mk
    cx, cy = b.P(c)
    ca, sa = TURN[0], TURN[1]
    sx, sy = b.XX - cx, b.YY - cy
    X = (sx * ca - sy * sa) / b.S(rx)
    Y = (sx * sa + sy * ca) / b.S(ry)
    z = np.sqrt(np.clip(1 - X * X - Y * Y, 0.0, 1.0))
    nx, ny = X * ca + Y * sa, -X * sa + Y * ca
    d = -nx * 0.5 - ny * 0.6 + z * 0.62
    return b.lay(mk, -0.62 + 1.45 * d + lift, m, sep=sep, ao=ao)


def _ring(b, c, r0, r1, m, lift=0.0, ao=1):
    """A hoop round c from r0 to r1: its outer side lit toward the upper
    left, its inner side toward the lower right, its crown between."""
    cx, cy = b.P(c)
    dx, dy = b.XX - cx, b.YY - cy
    r = np.hypot(dx, dy)
    R0, R1 = b.S(r0), b.S(r1)
    mk = (r >= R0) & (r < R1)
    u = -(dx * 0.62 + dy * 0.78) / np.maximum(r, 1e-3)
    f = np.abs(2 * (r - R0) / max(1e-3, R1 - R0) - 1)
    side = np.where(r > (R0 + R1) / 2, u, -u)
    lit = 0.2 + 0.62 * side * f + 0.45 * (1 - f) * u + lift
    return b.lay(mk, lit, m, sep=True, ao=ao)


def _ray(b, base, ang, ln, w, m, hi=5, lo=2, glint=True):
    """A ray of the sun: a long spike swelling a little past its foot and
    drawn to a point, its two faces split down its ridge, the one toward
    the light bright, a glint up the ridge. Returns its tip."""
    a = math.radians(ang)
    d = (math.cos(a), math.sin(a))
    n = (-d[1], d[0])

    def P(s, t):
        return O(base, d[0] * s + n[0] * t, d[1] * s + n[1] * t)

    q, o = P(0, -1), P(0, 0)
    left_lit = -((q[0] - o[0]) * 0.62 + (q[1] - o[1]) * 0.78) > 0
    tl, tr = (hi, lo) if left_lit else (lo, hi)
    part(b, [([P(-1.5, 0.0), P(-1.5, -w * 0.4), P(ln * 0.2, -w * 0.5), P(ln, 0.0)], tl, 0),
             ([P(-1.5, 0.0), P(ln, 0.0), P(ln * 0.2, w * 0.5), P(-1.5, w * 0.4)], tr, 0)], m, ao=1, inner=False)
    if glint:
        b.tone_line(P(ln * 0.12, -0.4 if left_lit else 0.4), P(ln * 0.8, 0.0), min(6, hi + 1))
    return P(ln, 0.0)


def _glyph(b, at, kind, s=1.0, m=None, tone=4):
    """A rune worked in gold: a sun, an eye, or a stroke with a diamond."""
    m = m or GOLD
    x, y = at
    if kind == 0:     # a diamond on a stroke
        F.inlay(b, [(x, y - 3.6 * s), (x, y + 3.6 * s)], m, tone)
        F.inlay(b, [(x - 1.8 * s, y), (x, y - 1.8 * s), (x + 1.8 * s, y), (x, y + 1.8 * s), (x - 1.8 * s, y)], m, tone)
    elif kind == 1:   # a sun: a ring and four strokes
        F.inlay(b, [(x - 1.4 * s, y - 1.4 * s), (x + 1.4 * s, y - 1.4 * s), (x + 1.4 * s, y + 1.4 * s), (x - 1.4 * s, y + 1.4 * s),
                    (x - 1.4 * s, y - 1.4 * s)], m, tone)
        for dx, dy in ((0, -3.0), (0, 3.0), (-3.0, 0), (3.0, 0)):
            F.inlay(b, [(x + dx * s * 0.7, y + dy * s * 0.7), (x + dx * s, y + dy * s)], m, tone)
    else:             # a hook and a dot
        F.inlay(b, [(x - 1.6 * s, y - 2.6 * s), (x + 1.2 * s, y - 1.2 * s), (x - 1.2 * s, y + 0.8 * s), (x + 1.6 * s, y + 2.6 * s)], m, tone)
        F.inlay(b, [(x + 2.2 * s, y - 2.2 * s), (x + 2.2 * s, y - 2.2 * s)], m, tone)


def _fall(b, root, a, ln, w0, w1, m, seed, edge=0, glyphs=0):
    """A broad fall of his robe from `root`, `a` radians out from straight
    down (to his far side when positive): narrow where it is gathered,
    widening as it falls and swinging out as cloth does, hanging in folds,
    its foot torn into points. Hemmed in gold; with `edge` (-1 or 1 across
    it) edged in gold down that side, and `glyphs` gold runes on it."""
    if ln < 10.0:
        return

    def at(t, s):
        f = min(1.0, max(0.0, t) / ln)
        ang = a + 0.18 * f * f * (1 if a > 0 else -1)
        d = (-math.sin(ang), math.cos(ang))
        n = (math.cos(ang), math.sin(ang))
        w = (w0 + (w1 - w0) * f ** 0.75) * (1.0 + 0.08 * math.sin(math.pi * f))
        bx = -math.sin(a) * t + (d[0] + math.sin(a)) * t * 0.5
        by = math.cos(a) * t + (d[1] - math.cos(a)) * t * 0.5
        return O(root, bx + n[0] * s * w, by + n[1] * s * w)

    cut = ln * (0.88 + 0.05 * F.rnd(seed))
    sa_, sb_ = ln * (0.95 + 0.04 * F.rnd(seed + 1)), ln * (0.92 + 0.05 * F.rnd(seed + 2))
    outline = ([at(ln * f, -1.0) for f in (0.0, 0.3, 0.6, 0.85)] + [at(sa_, -0.94), at(ln, -0.5), at(cut, -0.1), at(ln * 0.98, 0.36),
                                                                   at(ln * 0.9, 0.62), at(sb_, 0.96)] + [at(ln * f, 1.0) for f in (0.85, 0.6, 0.3, 0.0)])
    mk = F.pmask(b, outline)
    if not mk.any():
        return
    # Folds down it: broad lit ones and narrow creases; darker where it is
    # gathered.
    lit = np.full((b.h, b.w), LIT[3])
    for i, (s0, s1, tone) in enumerate(((-1.0, -0.6, 4), (-0.6, -0.22, 3), (-0.22, 0.06, 2), (0.06, 0.22, 1), (0.22, 0.64, 3),
                                        (0.64, 1.0, 2))):
        wob = 0.07 * math.sin(seed * 1.7 + i * 2.3)
        poly = [at(ln * f, s0 + wob * f) for f in (0.0, 0.35, 0.7, 1.05)] + [at(ln * f, s1 + wob * f) for f in (1.05, 0.7, 0.35, 0.0)]
        lit[F.pmask(b, poly) & mk] = LIT[tone]
    gathered = F.pmask(b, [at(-2.0, -1.3), at(ln * 0.16, -1.3), at(ln * 0.16, 1.3), at(-2.0, 1.3)]) & mk
    lit[gathered] -= 0.36
    b.lay(mk, lit, m, sep=True, ao=1)
    rim = mk & ~F.erode(mk, 2)
    hem = F.pmask(b, [at(ln * 0.84, -1.4), at(ln * 0.84, 1.4), at(ln * 1.1, 1.4), at(ln * 1.1, -1.4)])
    if edge:
        hem |= F.pmask(b, [at(ln * 0.1, edge * 0.7), at(ln * 1.1, edge * 0.7), at(ln * 1.1, edge * 1.4), at(ln * 0.1, edge * 1.4)])
    b.recolour(rim & hem, GOLD)
    if glyphs:
        zig = [at(ln * (0.8 if i % 2 else 0.845), -0.78 + 1.56 * i / 9) for i in range(10)]
        F.inlay(b, _clip_path(b, F.erode(mk, 2), zig), GOLD, 3)
    for k in range(glyphs):
        f = 0.66 - 0.24 * k
        _glyph(b, at(ln * f, -0.1 + 0.2 * k), (seed + k) % 3, 1.2, tone=3)


# ------------------------------------------------------------------ parts
def _halo(b, J, p):
    """The black sun behind his head: a disc of dark teal in a ring of gold,
    gold spokes across it, long gold rays all round; its light warm on all
    near it. It blazes as he casts, its rays longer."""
    e = p["eye"]
    fl = p.get("flare", 0.0)
    c = O(J["head"], 0.0, -3.0)
    r0, r1 = HALO_R
    lit = e > 0.2
    # The rays, short ones first, each with a bead at its foot on the ring.
    for ang, ln, w in sorted(RAYS, key=lambda r: r[1]):
        a = math.radians(ang)
        base = O(c, math.cos(a) * (r1 - 1.0), math.sin(a) * (r1 - 1.0))
        _ray(b, base, ang, ln * (1.0 + 0.3 * fl), w * (1.0 + 0.1 * fl), GOLD, hi=5, lo=2, glint=ln > 10)
    # The disc: darkest behind his head, lighter toward the ring.
    cx, cy = b.P(c)
    pts = [O(c, r0 * math.cos(i / 32 * math.tau), r0 * math.sin(i / 32 * math.tau)) for i in range(32)]
    mk = F.pmask(b, pts)
    rr = np.hypot(b.XX - cx, b.YY - cy) / b.S(r0)
    up = -((b.XX - cx) * 0.62 + (b.YY - cy) * 0.78) / b.S(r0)
    b.lay(mk, LIT[1] + 0.55 * rr ** 2 + 0.12 * up, DISC, sep=False, ao=0)
    # The spokes: thin gold rods from behind his head to the ring, a bead
    # on each.
    for i in range(10):
        a = math.radians(-90.0 + 36.0 * i)
        u = (math.cos(a), math.sin(a))
        F.inlay(b, [O(c, u[0] * 7.0, u[1] * 7.0), O(c, u[0] * (r0 - 0.5), u[1] * (r0 - 0.5))], GOLD, 4)
        F.inlay(b, [O(c, u[0] * 7.0 + u[1] * 0.6, u[1] * 7.0 - u[0] * 0.6), O(c, u[0] * (r0 - 0.5) + u[1] * 0.6, u[1] * (r0 - 0.5) - u[0] * 0.6)],
                 GOLD, 2)
        F.gem(b, O(c, u[0] * 20.4, u[1] * 20.4), 1.3, 1.5, GOLD, 4, glint=False)
    # The ring, a thin gold line inside it, beads where the long rays stand.
    _ring(b, c, r0, r1, GOLD, lift=0.1 if lit else -0.1)
    for i in range(10):
        a = math.radians(-90.0 + 36.0 * i)
        F.gem(b, O(c, math.cos(a) * (r1 - 0.2), math.sin(a) * (r1 - 0.2)), 1.8, 2.0, GOLD, 5)
    if lit:
        hot = 3 + int(round(2 * fl))
        ring_in = mk & ~F.erode(mk, 2 + int(2 * fl))
        b.tone[ring_in] = np.maximum(b.tone[ring_in], 2)
        if fl > 0.2:
            b.recolour(ring_in, GLOW)
            b.tone[ring_in] = hot
        F.light(b, c, MID, 40 + 18 * fl, 0.18 + 0.22 * fl)
        if fl > 0.5:
            for i in range(10):
                a = math.radians(-90.0 + 36.0 * i)
                b.glow(O(c, math.cos(a) * (r1 + 20.0 * (1 + 0.3 * fl) - 3.0), math.sin(a) * (r1 + 20.0 * (1 + 0.3 * fl) - 3.0)), HI)


def _robe(b, J, p, down):
    """The brown robe: whole behind him to the ground, spreading wide and
    torn at its foot, hemmed in gold; then its broad falls from each
    shoulder over it, edged and written in gold."""
    H.torn_cape(b, J, p, ROBE_F, GOLD, TONGUES, near=-34.0, far=40.0, centre=(0.0, -2.0), top_n=((-6.0, -6.0), (12.0, 4.0)),
                top_f=((-12.0, 4.0), (6.0, -6.0)), holes=((0.16, 0.74, 2.0, 2.8),), span=(-60.0, 54.0), free=(-26.0, 28.0),
                taper=(0.03, 0.93, 0.92))
    sway = p["cape"] * 5.0 + math.sin(p["t"] * math.tau) * 2.0 * p["walk"]
    shrink = 1.0 - 0.35 * p["fall"]
    for s, falls, o in ((J["sh_f"], FALLS_F, -1), (J["sh_n"], FALLS_N, 1)):
        root = O(s, -2.0 * o, 5.0)
        ground = (J["hip"][1] + down) if p["fall"] < 0.5 else G
        for i, (deg, rise, w0, w1, edge, glyphs) in enumerate(falls):
            a = math.radians(deg + sway * (0.5 + 0.12 * i))
            ln = ((ground - 1 - root[1]) / max(0.5, math.cos(a)) - rise) * shrink
            _fall(b, root, a, ln, w0, w1, ROBE if i > 0 else ROBE_F, seed=i * 5 + (3 if o > 0 else 0), edge=edge, glyphs=glyphs)


def _boots(b, J, p, down):
    """His boots of gold under his hem, broad and rounded at the toe."""
    for ft, o in ((J["foot_f"], -1), (J["foot_n"], 1)):
        L = F.dome(b, ft, 1.8 * o, -1.2, 8.2, 8.0, GOLD, ao=2)
        F.inlay(b, [L(-7.0, -1.4), L(-2.8, -3.0), L(2.8, -3.0), L(7.0, -1.4)], GOLD, 1)
        F.inlay(b, [L(-5.4, -4.8), L(0.0, -6.0), L(5.4, -4.8)], GOLD, 2)


def _skirt(b, J, p, down):
    """The skirt under his sash: a dark under-robe, the cream panels either
    side bordered in gold and worked with it at their hems, the crimson
    tabard between them with a gold rune down it, plaques of green framed
    in gold hung over them."""
    hp = J["hip"]
    sway = p["cape"] * 3.0 + math.sin(p["t"] * math.tau) * 1.6 * p["walk"]
    y1 = down

    def sw(x, y):
        return (x + sway * max(0.0, y) / max(1.0, y1), y)

    # The under-robe behind his boots.
    _panel(b, hp, -18.0, 20.0, y1 - 22.0, [sw(-24.0, y1 - 1.5), sw(26.0, y1 - 1.5)], CRIMSON_F,
           ((0.0, 0.2, 1), (0.2, 0.3, 2), (0.3, 0.5, 1), (0.5, 0.62, 2), (0.62, 0.8, 1), (0.8, 0.88, 2), (0.88, 1.0, 1)), ao=0)
    _boots(b, J, p, down)
    # The cream panels, spreading as they fall in deep folds, the far one
    # lit, the near one turning from the light.
    fy = y1 - 9.0
    for o, x0, x1, foot, folds in (
            (-1, -18.5, -4.0, [(-31.0, fy - 2.6), (-24.0, fy + 2.0), (-19.0, fy - 0.6), (-12.0, fy + 2.6), (-5.4, fy - 1.0)],
             ((0.0, 0.16, 3), (0.16, 0.3, 4), (0.3, 0.42, 5), (0.42, 0.52, 3), (0.52, 0.58, 2), (0.58, 0.8, 5), (0.8, 0.9, 4), (0.9, 1.0, 2))),
            (1, 6.0, 20.5, [(7.4, fy - 1.0), (14.0, fy + 2.6), (21.0, fy - 0.6), (26.0, fy + 2.0), (33.0, fy - 2.6)],
             ((0.0, 0.1, 2), (0.1, 0.36, 4), (0.36, 0.44, 3), (0.44, 0.52, 2), (0.52, 0.74, 4), (0.74, 0.84, 3), (0.84, 1.0, 2)))):
        mk = _panel(b, hp, x0, x1, -0.6, [sw(*q) for q in foot], CREAM, folds)
        b.recolour(mk & ~F.erode(mk, 2), GOLD)
        # Gold worked above its hem: a scroll in each fold.
        xa, xb = foot[0][0], foot[-1][0]
        for f in (0.26, 0.72):
            x, y = sw(xa + (xb - xa) * f, fy - 5.0)
            F.inlay(b, Os(hp, [(x - 3.6, y + 2.4), (x - 1.6, y + 0.4), (x, y - 3.0), (x + 1.6, y + 0.4), (x + 3.6, y + 2.4)]), GOLD, 3)
            F.inlay(b, Os(hp, [(x, y - 7.0), (x, y - 4.6)]), GOLD, 3)
    # The crimson tabard, its foot a point at the ground between his boots.
    tab = [(-9.4, y1 - 14.0), (-7.6, y1 - 7.0), (-4.4, y1 - 9.0), (FRONT, y1 - 0.6), (8.4, y1 - 9.0), (11.6, y1 - 7.0), (13.4, y1 - 14.0)]
    mk = _panel(b, hp, -6.4, 10.4, -0.8, [sw(*q) for q in tab], CRIMSON,
                ((0.0, 0.14, 3), (0.14, 0.3, 5), (0.3, 0.4, 4), (0.4, 0.62, 3), (0.62, 0.7, 2), (0.7, 0.86, 3), (0.86, 1.0, 2)))
    b.recolour(mk & ~F.erode(mk, 2), GOLD)
    cx = FRONT
    for dx, tone in ((-0.4, 5), (0.4, 3)):
        F.inlay(b, Os(hp, [sw(cx + dx, 10.0), sw(cx + dx, y1 - 8.0)]), GOLD, tone)
    for y, s in ((y1 - 15.0, 1.5), (y1 - 33.0, 1.0)):
        q = sw(cx, y)
        for k, tone in ((1.0, 4), (0.5, 5)):
            F.inlay(b, Os(hp, [(q[0] - 2.8 * s * k, q[1]), (q[0], q[1] - 4.2 * s * k), (q[0] + 2.8 * s * k, q[1]), (q[0], q[1] + 4.2 * s * k),
                               (q[0] - 2.8 * s * k, q[1])]), GOLD, tone)
    for y in (y1 - 25.0, y1 - 41.0):
        q = sw(cx, y)
        for o in (-1, 1):
            F.inlay(b, Os(hp, [(q[0], q[1] + 1.6), (q[0] + 2.4 * o, q[1] - 0.6), (q[0] + 2.0 * o, q[1] - 2.6)]), GOLD, 4)
    # The plaques hung from the sash over the panels.
    for x0, x1, y1p, tone in ((-18.0, -10.0, 17.0, 4), (13.0, 21.0, 20.0, 3)):
        fr = Os(hp, [sw(x0, 0.0), sw(x1, 0.0), sw(x1 + 0.6, y1p), sw((x0 + x1) / 2, y1p + 3.0), sw(x0 - 0.6, y1p)])
        flat(b, fr, GOLD, tone=tone, band=0.7, ao=2)
        flat(b, Os(hp, [sw(x0 + 1.4, 3.4), sw(x1 - 1.4, 3.4), sw(x1 - 1.0, y1p - 1.0), sw((x0 + x1) / 2, y1p + 0.8), sw(x0 + 1.0, y1p - 1.0)]), BANNER,
             tone=tone - 1, band=0.7, ao=0)
        q = sw((x0 + x1) / 2, y1p * 0.56 + 0.6)
        _glyph(b, O(hp, *q), 0, 1.0, tone=5)


def _torso(b, J, p):
    """His body above the sash: a breastplate of bronze plates edged in gold
    and wrought with scrolls, a gold diamond burning at its heart; the
    crimson sash, a gold diamond hung at its front."""
    n, hp = J["neck"], J["hip"]
    t = TURN[2]
    fx = FRONT
    tor = math.dist(n, hp)

    def top(x):
        return 1.0 + 0.004 * (x - fx) ** 2

    def bot(x):
        return tor + 1.0 + 0.9 * (1 - ((x - fx) / 18.0) ** 2)

    _shell(b, n, -16.5, 19.0, top, bot, ROUND, BRONZE)
    # Its plates: gold along their edges, fanning out from the diamond.
    for o in (-1, 1):
        lit = 4 if o < 0 else 3
        for y0, y1, y2 in ((10.0, 13.6, 14.6), (18.0, 21.4, 22.4)):
            F.inlay(b, Os(n, [(fx + o * 2.6, y0), (fx + o * 9.0, y1), (fx + o * 17.0, y2)]), GOLD, lit)
            F.inlay(b, Os(n, [(fx + o * 2.6, y0 + 0.8), (fx + o * 9.0, y1 + 0.8), (fx + o * 17.0, y2 + 0.8)]), GOLD, 1)
        F.inlay(b, Os(n, [(fx + o * 10.0, 24.0), (fx + o * 11.6, 25.6), (fx + o * 13.0, 24.4)]), GOLD, lit)
    # The diamond at its heart, set in gold wings, burning with his core.
    core = p["core"]
    gc = O(n, fx, 13.4)
    for o in (-1, 1):
        flat(b, Os(gc, [(o * 1.0, -3.4), (o * 7.0, -5.4), (o * 4.4, -1.4), (o * 5.0, 2.0), (o * 1.0, 3.6)]), GOLD, tone=4 if o < 0 else 3, band=0.0, ao=1)
    F.gem(b, gc, 4.2, 8.4, GOLD, 4, glint=False)
    F.gem(b, gc, 2.6, 5.4, GLOW if core > 0.2 else GOLD, 2 + int(round(3 * core)), glint=core > 0.2)
    if core > 0.2:
        b.glow(gc, MID, spill=13 * core, strength=0.3 * core)
    # The sash round his waist: crimson, bound in gold, studs along it.
    _band(b, _at(O(hp, 1.0, 0.0)), 19.0, -6.0, 0.6, 1.4, CRIMSON, (2, 3, 4, 4, 3, 3, 3, 2, 2, 1, 1), flare=1.03)
    F.inlay(b, Os(hp, [(-17.8, 0.4), (fx, 2.0), (19.8, 0.4)]), GOLD, 4)
    F.inlay(b, Os(hp, [(-17.4, -5.2), (fx, -4.0), (19.4, -5.2)]), GOLD, 4)
    for x in (-13.6, -8.0, 12.0, 17.0):
        rock(b, O(hp, x, -1.6), 1.6, 1.8, t, GOLD, seed=int(x) + 50, tone=4, bevel=0.5, cut0=0.4, ao=1)
    # The diamond hung from it, set in gold leaves.
    dc = O(hp, fx, 4.0)
    for o in (-1, 1):
        flat(b, Os(dc, [(o * 1.0, -6.0), (o * 8.0, -7.6), (o * 5.4, -2.0), (o * 1.0, 1.0)]), GOLD, tone=4 if o < 0 else 3, band=0.0, ao=1)
    F.gem(b, dc, 5.6, 9.4, GOLD, 4, glint=False)
    F.gem(b, dc, 3.4, 6.2, GOLD, 5, glint=False)
    F.gem(b, O(dc, 0.0, -0.4), 1.7, 3.0, GLOW if core > 0.2 else GOLD, 4 if core > 0.2 else 2)


def _mantle(b, J, near, p):
    """The mantle on one shoulder: two crimson capes hanging over his upper
    arm, the lower one longer, each hemmed in gold, a rounded cap over them
    edged in gold, its inner edge standing up by his hood, a gold medallion
    at its front."""
    s = J["sh_n"] if near else J["sh_f"]
    P = MANTLE_N if near else MANTLE_F
    cx, base = P["c"]
    w, h = P["w"], P["h"]
    o = 1 if near else -1
    m, trim = (CRIMSON, GOLD) if near else (CRIMSON, GOLD)
    tones = (2, 3, 3, 3, 2, 2, 1) if near else (2, 3, 4, 4, 3, 2, 2)

    def L(x, y):
        return O(s, cx + x, base + y + P["tilt"] * x / w)

    for y0, y1, k, fl, hem, line in ((3.0, 18.0, 1.06, 1.0, 2.2, 2), (0.0, 9.0, 1.0, 1.04, 2.0, 0)):
        _hemmed(b, L, w * k, y0, y1, 4.4, m, trim, tones, flare=fl, hem=hem, lift=4.0, line=line)
    Lc = F.dome(b, s, cx, base, w, h, m, tilt=P["tilt"], ao=2)
    brim = F.band(L, w * 1.04, -1.0, 1.8, 4.4)
    flat(b, brim, trim, tone=4, band=0.55, ao=1)
    F.inlay(b, brim[:9], trim, 5)
    # Gold worked on the cap: a curling vine.
    F.inlay(b, [Lc(o * w * 0.7, -h * 0.14), Lc(o * w * 0.56, -h * 0.48), Lc(o * w * 0.2, -h * 0.62), Lc(-o * w * 0.06, -h * 0.4),
                Lc(o * w * 0.12, -h * 0.2), Lc(o * w * 0.3, -h * 0.32)], trim, 3)
    # The gold edge of it turned up beside his hood.
    n = J["neck"]
    lapel = [(8.6, 5.0), (9.4, -3.0), (12.0, -9.6), (15.4, -13.6), (18.6, -13.8), (17.6, -11.0), (15.6, -7.6), (13.4, -1.4), (12.6, 6.0)]
    flat(b, Os(n, [(x * o + (1.0 if near else 0.0), y) for x, y in lapel]), trim, tone=4 if o < 0 else 3, band=0.0, ao=1)
    F.inlay(b, Os(n, [(x * o + (1.0 if near else 0.0), y) for x, y in ((9.8, 3.0), (11.0, -4.0), (13.6, -9.8), (16.8, -12.6))]), trim, 5)
    # The medallion at its front.
    mc = L(-o * w * 0.36, 5.4)
    rock(b, mc, 4.0, 4.0, TURN[2], trim, seed=41 if near else 43, tone=4, bevel=0.4, cut0=0.42, chip=0.1, ao=1)
    rock(b, mc, 2.5, 2.5, TURN[2] + 0.4, trim, seed=45 if near else 47, tone=2, bevel=0.3, cut0=0.42, chip=0.1, ao=0)
    F.gem(b, mc, 1.5, 1.8, trim, 5)


def _head(b, J, p):
    """The hood, its front bordered in red and gold, the grey veil inside
    it; the mask of smooth gold, calm and smiling, its eyes burning white."""
    h = J["head"]
    e = p["eye"]
    fx = FRONT * 0.5
    jd = max(0.0, p["jaw"] - 0.8)
    # The hood: rising to a soft point, falling in folds to his shoulders.
    hood = [(-18.6, 23.0), (-16.6, 10.0), (-15.6, 0.0), (-13.6, -10.0), (-8.4, -17.0), (fx - 0.6, -20.4), (8.8, -17.2), (14.2, -10.2),
            (16.6, 0.0), (17.8, 10.0), (20.0, 23.0), (fx, 25.0)]
    _oval(b, O(h, fx - 3.0, -4.0), 17.5, 26.0, ROBE, pts=Os(h, hood), lift=0.42)
    F.inlay(b, Os(h, [(-14.2, 2.0), (-15.0, 11.0), (-16.8, 21.0)]), ROBE, 1)
    F.inlay(b, Os(h, [(15.0, 2.0), (15.8, 11.0), (17.8, 21.0)]), ROBE, 1)
    F.inlay(b, Os(h, [(-11.8, -11.4), (-7.4, -16.2), (fx - 1.0, -19.2)]), ROBE, 6)
    # Its border, red worked with gold, round the opening.
    op = [(-10.0, 22.0), (-9.6, 5.0), (-9.4, -5.0), (-6.4, -11.4), (fx, -13.8), (8.0, -11.4), (11.0, -5.0), (11.4, 5.0), (12.0, 22.0)]

    def grow(kx, ky):
        return Os(h, [(fx + (x - fx) * kx, y * (ky if y < 0 else 1.0)) for x, y in op])

    flat(b, grow(1.28, 1.22), CRIMSON, tone=3, band=0.0, ao=1)
    F.inlay(b, grow(1.25, 1.2), GOLD, 4)
    F.inlay(b, grow(1.04, 1.03), GOLD, 5)
    for x, y in ((-10.8, 5.0), (-10.2, -7.4), (-6.0, -14.0), (7.4, -14.0), (11.6, -7.4), (12.6, 5.0)):
        F.gem(b, O(h, x, y), 1.0, 1.3, GOLD, 4, glint=False)
    # The veil inside it, falling either side of his face.
    _oval(b, O(h, fx - 4.0, 2.0), 13.0, 20.0, GLOVE, pts=Os(h, op), lift=-0.34, ao=0)
    for pts in ([(-8.4, -4.0), (-8.6, 6.0), (-9.0, 18.0)], [(9.8, -4.0), (10.2, 6.0), (10.8, 18.0)]):
        F.inlay(b, Os(h, pts), GLOVE, 1)
    # The gem on his brow, set in the border.
    F.gem(b, O(h, fx, -15.8), 2.4, 3.2, GOLD, 5)
    # The mask: smooth gold, broad at the brow, drawn in to a firm chin.
    mask = [(-6.8, -4.0), (-6.2, -8.4), (-3.4, -11.0), (fx, -11.8), (5.4, -11.0), (8.2, -8.4), (8.8, -4.0), (8.6, 1.0), (7.6, 5.4), (5.4, 9.4),
            (2.8, 12.0), (fx - 1.8, 12.0), (-3.4, 9.4), (-5.6, 5.4), (-6.6, 1.0)]
    _oval(b, O(h, fx - 2.0, -4.0), 10.4, 20.0, GOLD, pts=Os(h, mask), lift=0.3)
    # His near cheek turned from the light; his jaw drawn in under it.
    face(b, Os(h, [(fx + 7.4, -6.0), (fx + 7.8, 1.0), (fx + 6.6, 5.6), (fx + 4.4, 9.4), (fx + 2.0, 11.4), (fx + 3.6, 7.6), (fx + 5.2, 3.0),
                   (fx + 5.8, -2.0)]), GOLD, 3)
    face(b, Os(h, [(fx + 7.6, -3.0), (fx + 7.8, 1.4), (fx + 6.4, 6.0), (fx + 4.4, 9.4), (fx + 6.0, 4.0)]), GOLD, 2)
    face(b, Os(h, [(fx - 7.2, 2.0), (fx - 5.4, 6.6), (fx - 3.2, 10.0), (fx - 4.6, 5.4), (fx - 5.8, 1.0)]), GOLD, 3)
    # The brows, and the shadow of the sockets under them.
    for o, x0 in ((-1, fx - 5.6), (1, fx + 1.4)):
        face(b, Os(h, [(x0, -3.8), (x0 + 1.4, -5.2), (x0 + 3.2, -5.0), (x0 + 4.4, -3.8), (x0 + 4.0, -1.6), (x0 + 0.4, -1.8)]), GOLD, 3 if o < 0 else 2)
    F.inlay(b, Os(h, [(fx - 6.4, -3.8), (fx - 4.4, -5.8), (fx - 2.0, -6.2), (fx - 0.8, -5.2)]), GOLD, 1)
    F.inlay(b, Os(h, [(fx + 0.9, -5.2), (fx + 2.2, -6.2), (fx + 4.8, -5.8), (fx + 6.8, -3.8)]), GOLD, 1)
    # The nose: lit down its far side, in shade down its near side.
    F.inlay(b, Os(h, [(fx - 0.2, -4.4), (fx - 0.4, 2.0)]), GOLD, 6)
    F.inlay(b, Os(h, [(fx + 0.6, -4.0), (fx + 1.2, 1.4), (fx + 1.4, 2.6)]), GOLD, 2)
    F.inlay(b, Os(h, [(fx - 1.6, 3.0), (fx + 1.4, 3.2)]), GOLD, 1)
    # The mark on his brow.
    F.gem(b, O(h, fx, -8.4), 0.9, 1.6, CRIMSON, 4, glint=False)
    # The eyes, burning white.
    for x0 in (fx - 5.2, fx + 1.8):
        eye = Os(h, [(x0, -2.6), (x0 + 1.2, -3.6), (x0 + 2.6, -3.5), (x0 + 3.6, -2.5), (x0 + 1.8, -1.6)])
        face(b, eye, GLOW if e > 0.05 else GOLD, min(6, 3 + int(round(3 * e))) if e > 0.05 else 0)
        F.inlay(b, Os(h, [(x0 - 0.2, -3.2), (x0 + 1.4, -4.2), (x0 + 3.8, -3.0)]), GOLD, 0)
    if e > 0.05:
        for x in (fx - 3.4, fx + 3.6):
            b.glow(O(h, x, -2.6), HI if e > 0.5 else MID)
            F.light(b, O(h, x, -2.6), MID, 5 * e, 0.3 * e)
    # The smile; as he preaches it opens, light behind it.
    if jd > 0.1:
        face(b, Os(h, [(fx - 3.4, 5.6), (fx, 6.2), (fx + 3.6, 5.6), (fx + 2.6, 7.0 + jd * 1.4), (fx, 7.8 + jd * 1.8), (fx - 2.4, 7.0 + jd * 1.4)]),
             ROBE, 0)
        if e > 0.3:
            b.glow(O(h, fx, 6.8 + jd * 0.8), MID, spill=6, strength=0.3)
    F.inlay(b, Os(h, [(fx - 3.6, 5.0), (fx - 1.8, 6.3), (fx, 6.0), (fx + 2.0, 6.3), (fx + 3.8, 5.0)]), GOLD, 0)
    if jd <= 0.1:
        F.inlay(b, Os(h, [(fx - 1.2, 7.4), (fx + 1.4, 7.4)]), GOLD, 5)
        F.inlay(b, Os(h, [(fx - 1.4, 8.4), (fx + 1.6, 8.4)]), GOLD, 2)


def _collar(b, J, p):
    """The collar of gold plates round his throat, spreading on his breast."""
    c = O(J["neck"], FRONT * 0.8, 0.0)
    for y0, y1, w, sag, fl, tones in ((-3.6, 1.0, 7.2, 2.4, 1.16, (2, 3, 4, 4, 3, 2, 1)), (0.2, 4.6, 9.0, 4.0, 1.26, (1, 2, 3, 4, 4, 3, 2, 1, 1))):
        foot = _band(b, _at(c), w, y0, y1, sag, GOLD, tones, flare=fl)
        F.inlay(b, foot, GOLD, 5)
        F.inlay(b, [lerp2(q, O(c, 0.0, -20.0), 0.08) for q in foot], GOLD, 1)
    for x in (-6.6, 0.0, 6.6):
        F.gem(b, O(c, x, 3.2 + 3.6 * (1 - (x / 11.0) ** 2)), 1.0, 1.3, CRIMSON, 4, glint=False)


def _arm(b, J, near, p, part_="all"):
    """An arm in its crimson sleeve, flaring to a bell at the wrist hemmed in
    gold, the robe's long brown sleeve hanging from it in folds, the white
    hand out of it."""
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    m = CRIMSON
    tones = (1, 2, 2, 3, 3, 4, 3) if near else (1, 2, 3, 3, 4, 5, 4)
    if part_ in ("all", "upper"):
        F.tube(b, sh, el, 7.4, 7.0, m, tones=tones)
    if part_ == "upper":
        return
    sway = p["cape"] * 3.0 + math.sin(p["t"] * math.tau) * p["walk"] * 1.6
    o = 1 if hd[0] >= el[0] else -1
    cuff = lerp2(el, hd, 0.7)
    # The robe's long sleeve, hanging from the forearm to a point.
    k = 1.0 - 0.5 * p["fall"]
    a0, a1 = lerp2(el, hd, -0.1), lerp2(el, hd, 0.74)
    c = O(a0, 0.0, 0.0)
    dx, dy = a1[0] - a0[0], a1[1] - a0[1]
    ca, sa = TURN[0], TURN[1]
    lx, ly = dx * ca - dy * sa, dx * sa + dy * ca      # the forearm, in his own frame
    pts = [(-2.0 * o, 2.0), (lx + 3.0 * o, ly + 2.0), (lx + 5.0 * o + sway * 0.6, ly + 14.0 * k), (lx + 1.0 * o + sway, ly + 31.0 * k),
           (lx - 5.0 * o + sway * 0.8, ly + 20.0 * k), (lx * 0.3 + sway * 0.6, ly * 0.3 + 24.0 * k), (-3.0 * o + sway * 0.4, 13.0 * k)]
    mk = flat(b, Os(c, pts), ROBE if near else ROBE, tone=3, band=0.0, ao=1)
    for f, tone in ((0.24, 2), (0.42, 4), (0.62, 2), (0.82, 4)):
        q0 = (lx * f, ly * f + 6.0)
        q1 = (lx * f + sway * 0.7 + o * 1.0, ly * f + 24.0 * k)
        for w in (-0.5, 0.2):
            A, C = O(c, q0[0] + w, q0[1]), O(c, q1[0] + w, q1[1])
            b.tone_line(A, C, tone) if False else F.inlay(b, _clip(b, mk, A, C), ROBE, tone)
    rim = mk & ~F.erode(mk, 2)
    low = F.pmask(b, Os(c, [(-14.0 * o, 7.0), (lx + 14.0 * o, ly + 7.0), (lx + 14.0 * o, ly + 46.0), (-14.0 * o, 46.0)]))
    b.recolour(rim & low, GOLD)
    _glyph(b, O(c, lx * 0.72 + sway * 0.6, ly * 0.72 + 15.0 * k), 0, 0.9, tone=4)
    # The crimson sleeve, widening to its bell, a broad gold cuff.
    F.tube(b, el, cuff, 6.8, 8.8, m, tones=tones)
    ln = math.dist(el, hd)
    _band(b, _limb(el, hd), 9.0, ln * 0.52, ln * 0.74, 1.4, GOLD, (1, 2, 3, 3, 4, 5, 4) if not near else (1, 2, 2, 3, 4, 4, 3), flare=1.08)
    F.inlay(b, [_limb(el, hd)(x, ln * 0.58 + 1.4 * (1 - (x / 9.0) ** 2)) for x in (-8.4, -4.0, 0.0, 4.0, 8.4)], CRIMSON, 2)
    # The dark of its mouth, the wrist out of it.
    Lm = _limb(el, hd)
    face(b, [Lm(-6.4, ln * 0.74), Lm(-3.0, ln * 0.74 + 1.6), Lm(3.0, ln * 0.74 + 1.6), Lm(6.4, ln * 0.74), Lm(3.0, ln * 0.7), Lm(-3.0, ln * 0.7)],
         CRIMSON, 0)
    F.tube(b, lerp2(el, hd, 0.72), hd, 3.4, 3.2, GLOVE, tones=(1, 2, 3, 4, 5))
    _hand(b, J, near, p)


def _clip_path(b, mk, pts):
    """The points of a path that lie inside a mask."""
    out = []
    for a, c in zip(pts, pts[1:]):
        for i in range(5):
            q = lerp2(a, c, i / 4)
            at = b._at(*b.P(q))
            if at and mk[at[1], at[0]]:
                out.append(q)
    return out


def _clip(b, mk, a, c):
    """The points along a to c that lie inside a mask (for a fold drawn on a
    hanging cloth, stopped at its edge)."""
    out = []
    for i in range(13):
        q = lerp2(a, c, i / 12)
        at = b._at(*b.P(q))
        if at and mk[at[1], at[0]]:
            out.append(q)
    return out


def _hand(b, J, near, p):
    """A white glove: a fist round the sceptre or the rod."""
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    m = GLOVE if near else GLOVE.far(1)
    u = unit(el, hd)
    v = (-u[1], u[0])
    rock(b, (hd[0] - u[0] * 0.5, hd[1] - u[1] * 0.5), 4.6, 4.0, ang_of(el, hd), m, seed=93 if near else 94, tone=4, bevel=0.4, cut0=0.36,
         chip=0.1)
    for k in range(3):
        q = (hd[0] + u[0] * 2.6 + v[0] * (k - 1) * 2.2, hd[1] + u[1] * 2.6 + v[1] * (k - 1) * 2.2)
        rock(b, q, 1.5, 1.4, ang_of(el, hd), m, seed=95 + k + (0 if near else 7), tone=4, bevel=0.5, cut0=0.35, ao=0)


def _sun(b, c, r, p, lit):
    """The sun on his sceptre: a gold ring, rays all round it, a burning
    heart."""
    for i in range(12):
        ang = i * 30.0 + 15.0 * (p["t"] if p.get("spin") else 0.0)
        a = math.radians(ang)
        ln = (6.8 if i % 2 == 0 else 3.6) * (1.0 + 0.25 * p.get("flare", 0.0))
        _ray(b, O(c, math.cos(a) * (r - 0.6), math.sin(a) * (r - 0.6)), ang, ln, 2.6 if i % 2 == 0 else 2.0, GOLD, hi=5, lo=2, glint=False)
    _oval(b, c, r - 2.6, r - 2.6, GLOW if lit else GOLD, lift=0.3 if lit else -0.2, ao=0)
    _ring(b, c, r - 2.8, r, GOLD, lift=0.1)
    if lit:
        _star(b, c, r * 0.72, r * 0.72, GLOW, 5)
        b.glow(c, HI, spill=22 * p["eye"], strength=0.5 * p["eye"])
        b.glow(O(c, 0.5, 0.0), HI)
        b.glow(O(c, -0.5, 0.0), HI)


def _staff(b, J, p):
    """His sceptre: a short gold staff, a sun at its head, a green banner hung
    under the sun, red cords by his hand."""
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    lit = max(p["eye"], p["core"]) > 0.3
    r = 9.4
    L = H.reach(b, g, d, R.blade, side=17.6, past=17.6, shortest=18)
    c = at(L)
    sway = p["cape"] * 2.0 + math.sin(p["t"] * math.tau) * 1.2 * p["walk"]
    # The banner, hung from the sun's foot (or its side when the staff
    # stands up under it).
    top = O(c, 0.0, r + 1.0) if d[1] > -0.6 else O(c, r * 0.9, r * 0.4)
    ban = [(-4.8, 0.0), (4.8, 0.0), (5.0, 29.0), (0.1, 35.0), (-0.1, 35.0), (-5.0, 29.0)]
    bq = [(x + sway * max(0.0, y) / 30.0, y) for x, y in ban]
    flat(b, Os(top, [(x * 1.26, y * 1.04 + (1.0 if y > 20 else -0.6)) for x, y in bq]), GOLD, tone=4, band=0.0, ao=1)
    flat(b, Os(top, bq), BANNER, tone=3, band=0.7, ao=0)
    face(b, Os(top, [(2.2, 0.4), (4.8, 0.4), (5.0 + sway * 0.9, 28.0), (2.4 + sway * 0.9, 30.0)]), BANNER, 2)
    _glyph(b, O(top, sway * 0.3, 8.0), 0, 0.9, tone=5)
    _glyph(b, O(top, sway * 0.55, 18.0), 0, 1.5, tone=5)
    _glyph(b, O(top, sway * 0.8, 27.0), 2, 0.8, tone=5)
    b.slab(O(top, -6.0, -0.6), O(top, 6.0, -0.6), 1.8, 1.8, GOLD, ao=1)
    # The shaft, bound in rings, a knob at its foot.
    bough(b, [at(-15.0), at(L - r + 1.0)], [2.8, 2.4], GOLD, ao=1)
    b.tone_line(at(-14.0, -0.6), at(L - r, -0.6), 5)
    for k in (-11.0, -2.0, 7.0, 16.0):
        if k < L - r - 3:
            b.slab(at(k), at(k + 1.6), 4.0, 4.0, GOLD, ao=0)
    rock(b, at(-16.0), 2.6, 2.6, TURN[2], GOLD, seed=5, tone=4, bevel=0.4, cut0=0.42, ao=1)
    b.slab(at(L - r - 2.4), at(L - r + 0.6), 4.2, 5.6, GOLD, ao=1)
    _sun(b, c, r, p, lit)
    # Red cords with gold beads, hung by his hand.
    for k, (off, ln) in enumerate(((4.5, 12.0), (6.5, 16.0))):
        q = at(off)
        end = O(q, sway * 0.6 + k * 0.8, ln)
        bough(b, [q, end], [1.2, 1.0], CRIMSON, ao=0)
        F.gem(b, O(q, sway * 0.3, ln * 0.45), 1.2, 1.2, GOLD, 4, glint=False)
        flat(b, Os(end, [(-1.4, -0.6), (1.4, -0.6), (1.8, 4.0), (-1.8, 4.0)]), CRIMSON, tone=3, band=0.6, ao=0)


def _wand(b, J, p):
    """The small rod in his other hand: red beads, a white star of fire at
    its tip; white feathers and a green one hanging from his wrist."""
    hd = J["hand_f"]
    lit = p["eye"] > 0.3
    sway = p["cape"] * 2.0 + math.sin(p["t"] * math.tau) * p["walk"]
    # The feathers, hung from the rod's foot.
    for deg, ln, w, m, tone in ((26.0, 15.0, 2.6, GLOVE, 3), (-8.0, 13.0, 2.2, GLOVE, 4), (10.0, 18.0, 2.8, BANNER, 3)):
        a = math.radians(deg + sway * 4.0)
        d, n = (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a))
        root = O(hd, 1.0, 2.6)

        def P(t, s):
            return O(root, d[0] * t + n[0] * s, d[1] * t + n[1] * s)

        flat(b, [P(0, -0.5), P(ln * 0.35, -w * 0.8), P(ln * 0.7, -w), P(ln, 0), P(ln * 0.78, w * 0.8), P(ln * 0.66, w * 0.4), P(ln * 0.56, w), P(0, 0.5)],
             m, tone=tone, band=0.6, ao=1)
        F.inlay(b, [P(1.0, 0), P(ln * 0.86, 0)], m, 1)
    if p["flame"] > 0.05:
        return
    a = math.radians(-104.0)
    d = (math.cos(a), math.sin(a))
    foot, tip = O(hd, -d[0] * 4.0, -d[1] * 4.0), O(hd, d[0] * 13.0, d[1] * 13.0)
    bough(b, [foot, tip], [2.0, 1.5], ROBE, ao=1)
    for dx, dy in ((-2.6, -7.0), (0.0, -8.2), (2.4, -7.2)):
        rock(b, O(hd, dx - 1.6, dy), 1.4, 1.4, TURN[2], CRIMSON, seed=int(dx * 3) + 20, tone=4, bevel=0.5, cut0=0.42, chip=0.1, ao=1)
    if lit:
        _star(b, tip, 4.6, 7.0, GLOW, 5)
        b.glow(tip, HI, spill=16 * p["eye"], strength=0.5 * p["eye"])
        for q in ((0.0, 0.0), (0.6, 0.0), (-0.6, 0.0), (0.0, -0.6), (0.0, 0.6)):
            b.glow(O(tip, *q), HI)
        for q in ((-6.0, -3.0), (5.6, -4.4), (-4.4, 4.4), (0.0, -10.0)):
            b.px(O(tip, *q), MID)
    else:
        F.gem(b, tip, 1.6, 1.8, GOLD, 3)


def _elbow(a, target, l1, l2):
    """The elbow between shoulder a and the hand: of the two bends that
    reach, the lower one, so his elbows hang by his sides."""
    dx, dy = target[0] - a[0], target[1] - a[1]
    d = max(1e-3, math.hypot(dx, dy))
    d2 = min(d, l1 + l2 - 1e-3)
    x = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    ux, uy = dx / d, dy / d
    j1 = (a[0] + ux * x - uy * h, a[1] + uy * x + ux * h)
    j2 = (a[0] + ux * x + uy * h, a[1] + uy * x - ux * h)
    return j1 if j1[1] >= j2[1] else j2


def _arms(J):
    """His elbows hanging low, the forearms held out from them."""
    J = dict(J)
    J["el_n"] = _elbow(J["sh_n"], J["hand_n"], R.upper, R.fore)
    J["el_f"] = _elbow(J["sh_f"], J["hand_f"], R.upper, R.fore)
    return J


# ------------------------------------------------------------------ the frame
def draw(p):
    F.set_turn(p)
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (MID, 0.3)
    J0 = _arms(H.skeleton(p, R))
    down = G - J0["hip"][1]
    J = H.fallen(J0, p)
    b.shadow(J["hip"][0] + p["fall"] * 14, 64 + p["fall"] * 8, ry=7, alpha=85)
    _halo(b, J, p)
    _robe(b, J, p, down)
    _wand(b, J, p)
    _arm(b, J, False, p)
    _skirt(b, J, p, down)
    _torso(b, J, p)
    # A hand raised over his shoulder goes behind his hood, never over it.
    up = J["hand_n"][1] < J["sh_n"][1] - 4 and p["fall"] < 0.3
    if up:
        _staff(b, J, p)
        _arm(b, J, True, p, "lower")
    _head(b, J, p)
    _arm(b, J, True, p, "upper")
    _mantle(b, J, False, p)
    _mantle(b, J, True, p)
    _collar(b, J, p)
    if p["smear"]:
        H.smear(b, J, p, GLOW, HI, MID, DEEP, K)
    if not up:
        _staff(b, J, p)
        _arm(b, J, True, p, "lower")
    if p["flame"]:
        H.flame(b, J["hand_f"], p, GLOW, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9)
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return b.finish()


# ------------------------------------------------------------------ poses
def _anims():
    a = H.anims()
    P = H.pose
    rest = dict(grip=(28.0, 26.0), sword=-12.0, far_hand=(-30.0, 24.0), lean=0.0)
    a["idle"] = [P(t=k / 4, by=0.6 * math.sin(k / 4 * math.tau), **rest) for k in range(4)]
    return a


ANIMS = _anims()
