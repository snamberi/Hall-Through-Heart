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
R = H.Rig(k=1.75, thigh=31.0, shin=30.0, torso=28.0, upper=20.0, fore=19.0, hip_up=60.0, blade=36.0,
          head=(1.0, -15.0), shoulder=18.0, feet=12.0, hips=7.0, two_hand=12.0)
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
HALO_R = (22.4, 27.0)      # the ring's inner and outer radius
# Each shoulder's capes: the middle of the cap's foot from the shoulder,
# its half width and height, how far its outer side drops.
MANTLE_N = dict(c=(1.0, 2.0), w=14.0, h=8.4, tilt=4.4)
MANTLE_F = dict(c=(-1.0, 2.4), w=14.6, h=8.8, tilt=-4.8)
# The robe behind him: its tongues, from his near side round to his far
# side, how far each falls short of the ground and how far up the slit
# after it runs.
TONGUES = ((3, 0.9), (0, 0.84), (7, 0.9), (1, 0.86), (4, 0.92), (0, 0.88), (6, 0.9), (2, 0.86), (0, 0.9), (5, 0.86), (1, 0.9),
           (4, 0.88))
# The robe's broad falls from each shoulder, outermost first: the angle out
# from straight down, how far short of the ground it ends, its half width
# where it is gathered and at its foot, gold down its inner edge, runes.
FALLS_F = ((34.0, 4.0, 4.6, 15.0, 0, 0), (21.0, 0.0, 5.0, 14.0, 0, 2), (9.0, 6.0, 4.6, 10.0, -1, 1))
FALLS_N = ((-30.0, 5.0, 4.4, 13.0, 0, 0), (-18.0, 1.0, 4.8, 13.0, 0, 2), (-7.0, 7.0, 4.4, 9.0, 1, 1))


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


def _band(b, L, w, y0, y1, sag, m, tones=ROUND7, flare=1.0, ao=1):
    """A curved band through placer L: `w` half wide, from y0 to y1, bowed
    down in the middle by `sag` as a ring round him is seen from above, its
    foot `flare` times as wide; cut in bands toned across it, so it reads
    as rounded. Returns the points of its foot edge."""
    n = len(tones)
    xs = [-1 + 2 * i / n for i in range(n + 1)]

    def tp(s):
        return L(w * s, y0 + sag * (1 - s * s))

    def bt(s):
        return L(w * flare * s, y1 + sag * 1.25 * (1 - s * s))

    part(b, [([tp(xs[i]), tp(xs[i + 1]), bt(xs[i + 1]), bt(xs[i])], tones[i], 0) for i in range(n)], m, ao=ao, inner=False)
    return [bt(s) for s in xs]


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
    for k in range(glyphs):
        f = 0.42 + 0.26 * k
        _glyph(b, at(ln * f, 0.1 - 0.3 * k), (seed + k) % 3, 0.9, tone=3)


# ------------------------------------------------------------------ parts
def _halo(b, J, p):
    """The black sun behind his head: a disc of dark teal in a ring of gold,
    gold spokes across it, long gold rays all round; its light warm on all
    near it. It blazes as he casts, its rays longer."""
    e = p["eye"]
    fl = p.get("flare", 0.0)
    c = O(J["head"], 0.0, -1.0)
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
        F.inlay(b, [O(c, u[0] * 7.0, u[1] * 7.0), O(c, u[0] * (r0 - 0.5), u[1] * (r0 - 0.5))], GOLD, 3)
        F.gem(b, O(c, u[0] * 16.0, u[1] * 16.0), 1.1, 1.3, GOLD, 4, glint=False)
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
    H.torn_cape(b, J, p, ROBE_F, GOLD, TONGUES, near=-40.0, far=48.0, centre=(0.0, -2.0), top_n=((-6.0, -6.0), (12.0, 4.0)),
                top_f=((-12.0, 4.0), (6.0, -6.0)), holes=((0.16, 0.74, 2.0, 2.8),), span=(-70.0, 62.0), free=(-26.0, 28.0),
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
    """His boots of gold under his hem, rounded at the toe."""
    for ft, o in ((J["foot_f"], -1), (J["foot_n"], 1)):
        L = F.dome(b, ft, 1.6 * o, -1.0, 7.0, 6.6, GOLD if o > 0 else GOLD_F, ao=2)
        F.inlay(b, [L(-6.6, -1.6), L(-2.6, -3.0), L(2.6, -3.0), L(6.6, -1.6)], GOLD, 2)
        F.inlay(b, [L(-5.6, -4.6), L(0.0, -5.6), L(5.6, -4.6)], GOLD, 2)


def _skirt(b, J, p, down):
    """The skirt under his sash: a dark under-robe, the cream panels either
    side bordered and hemmed in gold, the crimson tabard between them with
    a gold rune down it, plaques of green framed in gold hung over them."""
    hp = J["hip"]
    sway = p["cape"] * 3.0 + math.sin(p["t"] * math.tau) * 1.6 * p["walk"]
    y1 = down

    def sw(x, y):
        return (x + sway * max(0.0, y) / max(1.0, y1), y)

    # The under-robe behind his boots.
    flat(b, Os(hp, [sw(-22.0, y1 - 16.0), sw(24.0, y1 - 16.0), sw(27.0, y1 - 1.0), sw(-25.0, y1 - 1.0)]), CRIMSON_F, tone=1, band=0.0, ao=0)
    _boots(b, J, p, down)
    # The cream panels, the far one in a little shade.
    for o, x0, x1, xb0, xb1, tone in ((-1, -19.0, -4.0, -27.0, -5.0, 3), (1, 6.0, 21.0, 7.0, 29.0, 4)):
        foot = y1 - 7.0
        mid = (xb0 + xb1) / 2
        pts = [sw(x0, -0.6), sw(x1, -0.6), sw(xb1, foot - 1.0), sw(mid + 3.0 * o, foot + 1.6), sw(mid, foot - 1.6), sw(mid - 3.4 * o, foot + 2.0),
               sw(xb0, foot)]
        mk = flat(b, Os(hp, pts), CREAM, tone=tone, band=0.75, ao=1)
        # Folds down it, a gold border inside its edges, a broad gold hem.
        for k in (0.3, 0.66):
            F.inlay(b, Os(hp, [sw(x0 + (x1 - x0) * k, 2.0), sw(xb0 + (xb1 - xb0) * k, foot - 2.0)]), CREAM, tone - 1)
        hem = F.pmask(b, Os(hp, [sw(xb0 - 3, foot - 5.0), sw(xb1 + 3, foot - 6.0), sw(xb1 + 3, foot + 4.0), sw(xb0 - 3, foot + 4.0)]))
        rim = mk & ~F.erode(mk, 2)
        b.recolour(rim | (hem & mk), GOLD)
        inner = Os(hp, [sw(x0 + 2.0 * o * -1 if o < 0 else x0 + 1.6, 1.0), sw(x0 + 1.6 if o > 0 else x0 + 2.0, 1.0)])
        for q in ((x0 + 2.0, 1.0), (x1 - 2.0, 1.0)):
            pass
        F.inlay(b, Os(hp, [sw(x1 - 2.2 if o < 0 else x0 + 2.2, 1.6), sw(xb1 - 2.6 if o < 0 else xb0 + 2.6, foot - 5.4)]), GOLD, 3)
        for k in range(3):
            q = sw(lerp2((xb0, foot - 3.2), (xb1, foot - 3.6), 0.2 + 0.3 * k)[0], foot - 3.4)
            _glyph(b, O(hp, *q), 1, 0.55, tone=2)
    # The crimson tabard, its foot a point at the ground between his boots.
    tab = [(-7.0, -0.8), (9.0, -0.8), (10.4, y1 - 7.0), (FRONT, y1 + 0.4), (-6.4, y1 - 7.0)]
    mk = flat(b, Os(hp, [sw(x, y) for x, y in tab]), CRIMSON, tone=3, band=0.8, ao=1)
    rim = mk & ~F.erode(mk, 2)
    b.recolour(rim, GOLD)
    for x0, x1, tone in ((-5.0, -2.6, 4), (6.0, 8.0, 2)):
        face(b, Os(hp, [sw(x0, 1.0), sw(x1, 1.0), sw(x1 + 0.6, y1 - 9.0), sw(x0 + 0.4, y1 - 9.0)]), CRIMSON, tone)
    cx = FRONT
    F.inlay(b, Os(hp, [sw(cx, 9.0), sw(cx, y1 - 13.0)]), GOLD, 4)
    F.inlay(b, Os(hp, [sw(cx - 0.8, 9.0), sw(cx - 0.8, y1 - 13.0)]), GOLD, 5)
    for y, s in ((y1 - 18.0, 1.4), (y1 - 31.0, 1.0)):
        q = sw(cx, y)
        F.inlay(b, Os(hp, [(q[0] - 3.4 * s, q[1]), (q[0], q[1] - 3.4 * s), (q[0] + 3.4 * s, q[1]), (q[0], q[1] + 3.4 * s), (q[0] - 3.4 * s, q[1])]),
                GOLD, 4)
    F.inlay(b, Os(hp, [sw(cx - 4.0, y1 - 9.0), sw(cx, y1 - 5.0), sw(cx + 4.0, y1 - 9.0)]), GOLD, 4)
    # The plaques hung from the sash over the panels.
    for x0, x1, y1p, tone in ((-17.6, -9.6, 17.0, 3), (11.6, 19.6, 20.0, 4)):
        fr = Os(hp, [sw(x0, 0.0), sw(x1, 0.0), sw(x1, y1p), sw((x0 + x1) / 2, y1p + 2.2), sw(x0, y1p)])
        flat(b, fr, GOLD, tone=tone, band=0.7, ao=1)
        flat(b, Os(hp, [sw(x0 + 1.5, 2.0), sw(x1 - 1.5, 2.0), sw(x1 - 1.5, y1p - 1.4), sw(x0 + 1.5, y1p - 1.4)]), BANNER, tone=tone - 1, band=0.7,
             ao=0)
        q = sw((x0 + x1) / 2, y1p * 0.5 + 0.6)
        _glyph(b, O(hp, *q), 0, 0.9, tone=4)


def _torso(b, J, p):
    """His body above the sash: crimson, a gold breastplate wrought in
    scrolls over it, a gold diamond burning at its heart; the sash, a gold
    diamond hung at its front."""
    n, hp = J["neck"], J["hip"]
    t = TURN[2]
    fx = FRONT
    tor = math.dist(n, hp)

    def top(x):
        return 1.0 + 0.004 * (x - fx) ** 2

    def bot(x):
        return tor + 1.0 + 0.9 * (1 - ((x - fx) / 18.0) ** 2)

    _shell(b, n, -17.0, 19.0, top, bot, ROUND, CRIMSON)
    # The breastplate: a shield of gold over his breast, its foot a point.
    def ptop(x):
        return 3.0 + 0.006 * (x - fx) ** 2

    def pbot(x):
        dx = abs(x - fx)
        return 21.0 + 3.2 * max(0.0, 1 - dx / 8.0) - 0.08 * dx * dx

    _shell(b, n, -12.5, 14.5, ptop, pbot, (1, 2, 3, 4, 4, 3, 3, 2, 2, 1), GOLD)
    for side in (-1, 1):
        F.inlay(b, Os(n, [(fx + side * 2.0, 5.0), (fx + side * 7.0, 6.0), (fx + side * 10.0, 9.4), (fx + side * 8.6, 12.6),
                          (fx + side * 5.6, 11.6)]), GOLD, 2)
        F.inlay(b, Os(n, [(fx + side * 3.4, 16.0), (fx + side * 8.0, 15.0), (fx + side * 10.6, 17.0)]), GOLD, 2)
        F.inlay(b, Os(n, [(fx + side * 9.6, 5.4), (fx + side * 11.6, 8.0)]), GOLD, 5 if side < 0 else 3)
    # The diamond at its heart, burning with his core.
    core = p["core"]
    gc = O(n, fx, 12.6)
    F.gem(b, gc, 4.0, 6.4, GOLD, 4, glint=False)
    F.gem(b, gc, 2.4, 4.2, GLOW if core > 0.2 else GOLD, 2 + int(round(3 * core)), glint=core > 0.2)
    if core > 0.2:
        b.glow(gc, MID, spill=14 * core, strength=0.3 * core)
    # The sash round his waist, gold studs along it.
    sash = _band(b, _at(O(hp, 1.0, 0.0)), 19.6, -5.6, 0.4, 1.4, CRIMSON, ROUND)
    F.inlay(b, sash, GOLD, 4)
    F.inlay(b, Os(hp, [(-18.4, -5.0), (fx, -5.6), (20.4, -5.0)]), GOLD, 3)
    for x in (-15.0, -10.0, 13.0, 18.0):
        rock(b, O(hp, x, -2.4), 1.2, 1.2, t, GOLD, seed=int(x) + 50, tone=4, bevel=0.5, cut0=0.4, ao=0)
    # The diamond hung from it.
    dc = O(hp, fx, 3.4)
    F.gem(b, dc, 5.4, 8.6, GOLD, 4, glint=False)
    F.gem(b, dc, 3.2, 5.4, GOLD, 3, glint=False)
    F.gem(b, O(dc, 0.0, -0.6), 1.6, 2.6, GLOW if core > 0.2 else GOLD, 4 if core > 0.2 else 3)


def _mantle(b, J, near, p):
    """The mantle on one shoulder: two crimson capes, the lower wider, each
    bordered in gold, over a rounded cap, a gold medallion at its front."""
    s = J["sh_n"] if near else J["sh_f"]
    P = MANTLE_N if near else MANTLE_F
    cx, base = P["c"]
    w, h = P["w"], P["h"]
    o = 1 if near else -1
    m = CRIMSON if near else CRIMSON_F
    tones = ROUND7 if near else (1, 2, 3, 3, 2, 1, 1)

    def L(x, y):
        return O(s, cx + x, base + y + P["tilt"] * x / w)

    for y0, y1, k in ((9.0, 18.0, 1.1), (3.4, 11.6, 1.02)):
        _band(b, L, w * k, y0, y1, 4.6, m, tones, flare=1.08)
        _band(b, L, w * k * 1.08, y1 - 2.4, y1, 4.6 * 1.25, GOLD if near else GOLD_F, tones, flare=1.0, ao=0)
        for i in (-2, 0, 2):
            x = w * k * 0.3 * i
            _glyph(b, L(x, (y0 + y1) / 2 + 4.6 * (1 - (x / (w * k)) ** 2) - 0.6), 2, 0.5, tone=3)
    Lc = F.dome(b, s, cx, base, w, h, m, tilt=P["tilt"], ao=2)
    brim = F.band(L, w * 1.03, -0.6, 1.6, 4.6)
    flat(b, brim, GOLD if near else GOLD_F, tone=4, band=0.55, ao=1)
    F.inlay(b, brim[:9], GOLD, 5)
    F.inlay(b, [Lc(-w * 0.55, -h * 0.5), Lc(-w * 0.1, -h * 0.72), Lc(w * 0.35, -h * 0.55)], GOLD, 3)
    # The medallion at its front.
    mc = L(-o * w * 0.72 if near else w * 0.66, 2.0)
    rock(b, mc, 3.4, 3.4, TURN[2], GOLD, seed=41 if near else 43, tone=4, bevel=0.4, cut0=0.42, chip=0.1, ao=1)
    F.gem(b, mc, 1.6, 1.9, CRIMSON, 4)


def _head(b, J, p):
    """The hood, its front bordered in red and gold, the grey veil inside
    it, the smooth gold mask calm and smiling, its eyes burning white; a
    collar of gold under it."""
    h = J["head"]
    e = p["eye"]
    fx = FRONT * 0.5
    jd = max(0.0, p["jaw"] - 0.8)
    # The hood: rising to a soft point, falling to his shoulders.
    hood = [(-15.5, 16.0), (-15.0, 2.0), (-13.4, -8.0), (-8.4, -14.6), (fx, -17.4), (9.4, -14.6), (14.4, -8.0), (16.0, 2.0), (16.5, 16.0),
            (fx, 18.0)]
    _oval(b, O(h, fx - 2.0, -2.0), 16.0, 19.0, ROBE, pts=Os(h, hood), lift=0.1)
    F.inlay(b, Os(h, [(-12.6, -7.0), (-8.0, -13.0), (fx, -15.8)]), ROBE, 5)
    # The opening, its border of red and gold.
    op = [(-10.6, 14.0), (-11.0, 1.0), (-9.6, -7.4), (-5.6, -12.2), (fx, -13.6), (6.6, -12.2), (10.6, -7.4), (12.0, 1.0), (11.6, 14.0)]
    big = [(x * 1.2, y * 1.12 - 0.6) for x, y in op]
    flat(b, Os(h, big), CRIMSON, tone=3, band=0.0, ao=1)
    F.inlay(b, Os(h, [(x * 1.18, y * 1.1 - 0.6) for x, y in op]), GOLD, 4)
    F.inlay(b, Os(h, [(x * 1.04, y * 1.03 - 0.2) for x, y in op]), GOLD, 3)
    # The veil inside it, in shadow.
    _oval(b, O(h, fx, 0.0), 11.0, 13.6, GLOVE, pts=Os(h, op), lift=-0.55, ao=0)
    # The mask: smooth gold, its chin a soft point.
    mask = [(-7.0, -4.0), (-6.2, -8.6), (-3.4, -10.6), (fx, -11.0), (4.4, -10.6), (7.2, -8.6), (8.0, -4.0), (7.4, 2.4), (5.0, 6.8), (fx, 9.0),
            (-3.0, 6.8), (-6.0, 2.4)]
    _oval(b, O(h, fx - 1.0, -2.6), 8.4, 11.4, GOLD, pts=Os(h, mask), lift=0.12)
    # Brows, the nose, the cheek in shade on his near side.
    F.inlay(b, Os(h, [(fx - 5.6, -4.6), (fx - 3.4, -5.6), (fx - 1.0, -5.0)]), GOLD, 2)
    F.inlay(b, Os(h, [(fx + 1.0, -5.0), (fx + 3.6, -5.6), (fx + 5.8, -4.6)]), GOLD, 2)
    F.inlay(b, Os(h, [(fx + 0.6, -4.0), (fx + 0.8, 0.6), (fx + 1.8, 1.4)]), GOLD, 2)
    F.inlay(b, Os(h, [(fx - 0.4, -4.0), (fx - 0.4, 0.2)]), GOLD, 5)
    F.inlay(b, Os(h, [(fx + 5.6, 1.0), (fx + 4.6, 4.8), (fx + 2.6, 6.8)]), GOLD, 2)
    # The mark on his brow.
    F.gem(b, O(h, fx, -8.0), 1.0, 1.4, CRIMSON, 4)
    # The eyes: burning white, calm.
    for x0 in (-4.4, 1.6):
        eye = Os(h, [(fx + x0, -2.6), (fx + x0 + 1.4, -3.4), (fx + x0 + 3.0, -2.8), (fx + x0 + 1.6, -1.9)])
        if e > 0.05:
            face(b, eye, GLOW, min(6, 3 + int(round(3 * e))))
        else:
            face(b, eye, GOLD, 1)
    if e > 0.05:
        b.glow(O(h, fx - 2.8, -2.6), HI if e > 0.5 else MID)
        b.glow(O(h, fx + 3.2, -2.6), HI if e > 0.5 else MID)
        F.light(b, O(h, fx, -2.0), MID, 10 * e, 0.2 * e)
    # The smile, opening as he preaches.
    if jd > 0.1:
        face(b, Os(h, [(fx - 3.0, 3.4), (fx, 4.0 + 0.2 * jd), (fx + 3.2, 3.4), (fx + 2.4, 4.6 + jd), (fx, 5.2 + jd * 1.4), (fx - 2.2, 4.6 + jd)]),
             ROBE, 0)
        if e > 0.3:
            b.glow(O(h, fx, 4.4 + jd * 0.6), MID, spill=6, strength=0.3)
    F.inlay(b, Os(h, [(fx - 3.2, 3.0), (fx - 1.6, 4.0), (fx + 1.6, 4.0), (fx + 3.4, 3.0)]), GOLD, 1)
    F.inlay(b, Os(h, [(fx - 1.4, 5.6), (fx + 1.6, 5.6)]), GOLD, 2)
    # The collar of gold under it: two bands round his throat.
    for y0, y1, w, sag in ((13.6, 17.4, 10.6, 1.6), (10.6, 14.4, 9.0, 1.4)):
        F.inlay(b, _band(b, _at(O(h, fx, 0.0)), w, y0, y1, sag, GOLD, ROUND7), GOLD, 2)


def _arm(b, J, near, p, part_="all"):
    """An arm in its crimson sleeve, flaring to a bell at the wrist hemmed in
    gold, the robe's long brown sleeve hanging from it, the white hand."""
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    m = CRIMSON if near else CRIMSON_F
    if part_ in ("all", "upper"):
        F.tube(b, sh, el, 7.0, 6.4, m, tones=(1, 2, 3, 3, 4, 4, 3))
    if part_ == "upper":
        return
    sway = p["cape"] * 3.0 + math.sin(p["t"] * math.tau) * p["walk"] * 1.6
    cuff = lerp2(el, hd, 0.8)
    # The robe's sleeve hanging from the arm, down to its point.
    u = unit(el, hd)
    hang = [lerp2(el, cuff, 0.1), lerp2(el, cuff, 1.0)]
    a0, a1 = hang
    drop = 24.0 if p["fall"] < 0.5 else 12.0
    tipx = (a0[0] + a1[0]) / 2 + sway - 2.0 * (1 if near else -1)
    pts = [a0, a1, O(a1, 2.0 * (1 if u[0] > 0 else -1), 8.0), O((tipx, a1[1]), 0.0, drop), O(a0, -1.0 * (1 if u[0] > 0 else -1), 10.0)]
    mk = flat(b, pts, ROBE if near else ROBE_F, tone=3, band=0.5, ao=1)
    rim = mk & ~F.erode(mk, 2)
    low = F.pmask(b, [O(a0, -12.0, 6.0), O(a1, 12.0, 6.0), O(a1, 12.0, 40.0), O(a0, -12.0, 40.0)])
    b.recolour(rim & low, GOLD)
    _glyph(b, O(((a0[0] + a1[0]) / 2, (a0[1] + a1[1]) / 2), 0.0, 10.0), 0, 0.8, tone=3)
    # The sleeve, widening to its bell.
    F.tube(b, el, cuff, 6.2, 9.2, m, tones=(1, 2, 3, 3, 4, 4, 3))
    ln = math.dist(el, hd)
    foot = _band(b, _limb(el, hd), 9.8, ln * 0.68, ln * 0.84, 1.6, GOLD if near else GOLD_F, ROUND7, flare=1.12)
    F.inlay(b, foot, GOLD, 2)
    _hand(b, J, near, p)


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
    r = 8.4
    L = H.reach(b, g, d, R.blade, side=17.0, past=17.0, shortest=18)
    c = at(L)
    sway = p["cape"] * 2.0 + math.sin(p["t"] * math.tau) * 1.2 * p["walk"]
    # The banner, hung from the sun's foot (or its side when the staff
    # stands up under it).
    top = O(c, 0.0, r + 1.0) if d[1] > -0.6 else O(c, r * 0.9, r * 0.4)
    ban = [(-3.8, 0.0), (3.8, 0.0), (4.0, 28.0), (0.2, 33.0), (-0.1, 33.0), (-4.0, 28.0)]
    bq = [(x + sway * max(0.0, y) / 30.0, y) for x, y in ban]
    flat(b, Os(top, [(x * 1.28, y * 1.04 + (0.8 if y > 20 else -0.6)) for x, y in bq]), GOLD, tone=4, band=0.0, ao=1)
    flat(b, Os(top, bq), BANNER, tone=3, band=0.7, ao=0)
    face(b, Os(top, [(1.6, 0.4), (3.8, 0.4), (4.0 + sway * 0.7, 27.0), (1.8 + sway * 0.7, 28.0)]), BANNER, 2)
    _glyph(b, O(top, sway * 0.45, 13.0), 0, 1.0, tone=4)
    _glyph(b, O(top, sway * 0.7, 22.0), 1, 0.7, tone=4)
    b.slab(O(top, -4.6, -0.4), O(top, 4.6, -0.4), 1.6, 1.6, GOLD, ao=1)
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
    its tip; feathers and a green ribbon hanging from his wrist."""
    hd, el = J["hand_f"], J["el_f"]
    lit = p["eye"] > 0.3
    sway = p["cape"] * 2.0 + math.sin(p["t"] * math.tau) * p["walk"]
    # The feathers and the ribbon.
    for k, (dx, ln, m, w) in enumerate(((-2.0, 13.0, GLOVE, 2.6), (1.0, 15.0, BANNER, 1.8), (3.0, 11.0, GLOVE, 2.2))):
        root = O(hd, dx, 2.0)
        tip = O(root, sway * 0.8 + (k - 1) * 1.6, ln)
        u = unit(root, tip)
        v = (-u[1], u[0])
        pts = [root, (root[0] + v[0] * w, root[1] + v[1] * w), (tip[0] + v[0] * w * 0.4, tip[1] + v[1] * w * 0.4), tip]
        flat(b, pts, m, tone=4 if m is GLOVE else 3, band=0.6, ao=0)
        F.inlay(b, [root, tip], m, 2)
    if p["flame"] > 0.05:
        return
    a = math.radians(-112.0)
    d = (math.cos(a), math.sin(a))
    tip = (hd[0] + d[0] * 11.0, hd[1] + d[1] * 11.0)
    bough(b, [(hd[0] - d[0] * 2.0, hd[1] - d[1] * 2.0), tip], [1.6, 1.3], GOLD, ao=1)
    for k in range(3):
        q = (hd[0] + d[0] * (5.0 + k * 2.0), hd[1] + d[1] * (5.0 + k * 2.0))
        F.gem(b, O(q, (k - 1) * 1.6, 0.0), 1.2, 1.2, CRIMSON, 4, glint=k == 1)
    if lit:
        _star(b, tip, 4.4, 5.6, GLOW, 5)
        b.glow(tip, HI, spill=14 * p["eye"], strength=0.45 * p["eye"])
        for q in ((0.0, 0.0), (0.6, 0.0), (0.0, -0.6)):
            b.glow(O(tip, *q), HI)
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
    raised_f = J["hand_f"][1] < J["sh_f"][1] - 6
    _arm(b, J, False, p)
    _wand(b, J, p)
    _skirt(b, J, p, down)
    _torso(b, J, p)
    _arm(b, J, True, p, "upper")
    _mantle(b, J, False, p)
    _mantle(b, J, True, p)
    up = J["hand_n"][1] < J["sh_n"][1] - 4 and p["fall"] < 0.3
    if up:
        if p["sword_behind"]:
            _staff(b, J, p)
        _arm(b, J, True, p, "lower")
        if not p["sword_behind"]:
            _staff(b, J, p)
            _hand(b, J, True, p)
    _head(b, J, p)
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
    rest = dict(grip=(28.0, 24.0), sword=-12.0, far_hand=(-28.0, 24.0), lean=0.0)
    a["idle"] = [P(t=k / 4, by=0.6 * math.sin(k / 4 * math.tau), **rest) for k in range(4)]
    return a


ANIMS = _anims()
