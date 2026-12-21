"""The Sword Keeper (hth-boss-design: a tall, cold knight-guardian).

Drawn from the user's example of him (December 2026), then on their notes
made taller and rounder: his plate in curved lames laid one over another,
his cape falling full in broad panels, a longer sword burning with a
stronger cold light, the light of his shards on his steel, a brighter
cross in his visor, and moves of his own.

The last keeper of the Ninefold Blade, a knight long dead and still on
guard, in dark steel trimmed with gold. His great helm looks straight at
you, a crown of gold round its brow and a shard of ice standing on its
top; behind its visor a cross of cold blue light burns, and when he roars
the foot of the cross splits open into a mouth. A mantle of white fur lies
over his shoulders, on pauldrons of lames rimmed in gold, a gold medallion
at the foot of each with a narrow blue banner hanging from it. Behind him
a fan of ice shards, and the old dark blades of those who came for his,
stands out of his back like a halo, its cold light on his fur and steel.
A blue star burns in his breast. His plate is lames on lames, edged in
gold: the gorget, the breastplate with the plackart over its foot, the
faulds at his hips and the tassets over his thighs, cops at elbow and
knee, the cuffs of his gauntlets, the sabatons. Under a belt with a gold
buckle a blue tabard with a gold cross falls to his shins, its torn hem
red. A navy cape falls from under his pauldrons to the ground in broad
panels laid over one another, hemmed in gold and sewn with gold signs,
torn at their feet. One fist hangs at his side, the other holds his long
sword low by his hip, cold light running down its blade.

Every part is laid in the body's own frame (O), so when he falls in death
the whole of him turns together; shards that would sink into the ground or
leave the frame break off short. The star, the visor, the shards and the
blade burn with `core` and `eye`: dark while he kneels asleep and once he
dies.

His moves (BossDB "sword_keeper": charge, slam, volley, then spiral and
teleport) play the humanoid rows (humanoid.py) in poses of his own:
  slam    the sword hauled up over his helm in both hands and brought down
          into the ground before him as he drops to a knee, ice bursting
          up round its point (the ring round him)
  charge  the sword drawn back to his hip and run in level, point first
          (the line)
  cast    the sword raised upright beside his helm, his free hand lifted
          in cold fire, the halo of shards flaring (the volley flies)
  cleave  a wide one-handed sweep on a long stride, the free arm flung out
          behind (the spiral)
The intro ends in the same salute. Extra pose keys: `flare` (the halo
blazing), `spikes` (the ice bursting up), `step` (his feet set apart
along the ground, near and far).
"""
import math

import numpy as np
from PIL import Image

from bosses import facets as F
from bosses import humanoid as H
from bosses import paint as B
from bosses.facets import O, Os, TURN, ang_of, bough, clumps, face, flat, lerp2, part, rock, unit
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=33.0, shin=34.0, torso=31.0, upper=21.0, fore=20.0, hip_up=66.0, blade=82.0,
          head=(0.5, -15.0), shoulder=30.0, feet=22.0, hips=11.0, two_hand=13.0)
K = R.k

STEEL = mat("aeb4c2", "4e5466", "151922")      # his dark steel armour
STEEL_F = STEEL.far(1)
GOLD = mat("f8dc78", "c08c30", "563810")       # its trim, the crown, the hilt
FUR = mat("fbf8f2", "bcb8b8", "56545c")        # the white fur over his shoulders
CLOTH = mat("5c74cc", "2a3a8c", "0e1448")      # the tabard and the banners
CAPE = mat("5672b8", "1e285c", "080c22")       # the navy cape
CAPE_F = CAPE.far(1)
ICE = mat("eafcff", "62aef0", "1e3e96", glint="ffffff")     # the shards, the stones
ICE_DIM = mat("9cb4d4", "3c5c94", "142450")    # the shards while he sleeps or lies dead
OLD = mat("8a90a2", "3a3e4e", "14161e")        # the dark blades in his back
BLADE = mat("f2f6fc", "a6b0c2", "4c5468")      # his sword's steel, cold
BLADE_LIT = mat("f2f6fc", "a6b0c2", "4c5468", out="4c9cf4", glint="ffffff")   # ... burning, edged in its light
LEATHER = mat("8c6038", "4a2c14", "1c1008")    # the belt, the grip
BLOOD = mat("c02c28", "741418", "320810")
HOLLOW = mat("18223a", "0c1222", "060810")     # the dark of the visor
GLOW = mat("f2fcff", "8cd2ff", "2c6ee0", glint="ffffff")    # the visor's cross, the star, the fire
SMEAR = mat("eaf8ff", "a4d8ff", "4a90e0")
HI = (236, 252, 255, 255)
MID = (140, 210, 255, 255)
DEEP = (52, 120, 226, 255)

# Across a plate wrapped round a limb, from the side turned from the light
# to the side toward it: dark but for a bright edge toward the light.
DARK = (1, 2, 3, 4, 4, 5, 3)
SHADE = (1, 1, 2, 2, 3, 3, 1)
# Across a curved plate on his body, from his far side to his near side:
# lit toward the light, dark as it turns away.
ROUND = (1, 2, 2, 3, 3, 3, 2, 2, 2, 1, 1)
ROUND7 = (1, 2, 3, 3, 2, 2, 1)
# The front of him (the visor's cross, the star, the buckle, the tabard's
# cross) lies a little to his near side of the neck: he is turned that way.
FRONT = 4.5
# The shards and blades standing out of his back: foot and tip from the
# neck, width, kind. Laid in this order, the dark blades first.
SHARDS = (((-30.0, -12.0), (-47.0, -29.0), 6.0, "blade"), ((-17.0, -19.0), (-25.0, -46.0), 6.6, "blade"),
          ((22.0, -10.0), (48.0, -22.0), 6.0, "blade"),
          ((-42.0, 10.0), (-63.0, 24.0), 6.4, "ice"), ((-38.0, -2.0), (-66.0, -1.0), 7.4, "ice"),
          ((-28.0, -9.0), (-59.0, -24.0), 8.4, "ice"), ((-22.0, -15.0), (-48.0, -43.0), 9.6, "ice"),
          ((37.0, 6.0), (60.0, 7.0), 6.4, "ice"), ((33.0, -4.0), (58.0, -13.0), 7.2, "ice"),
          ((22.0, -14.0), (40.0, -36.0), 8.2, "ice"), ((11.0, -16.0), (23.0, -30.0), 5.4, "ice"),
          ((15.0, -18.0), (28.0, -53.0), 8.6, "ice"))
# The small shards on his helm's crown: x, length, angle, width (from the head).
CROWN = ((-13.0, 8.0, -104.0, 4.0), (-8.0, 11.0, -96.0, 4.6), (8.5, 11.0, -84.0, 4.6), (13.5, 8.0, -76.0, 4.0))
# Each pauldron, from its shoulder: the middle of the dome's foot, its half
# width and height, how far its outer side drops, the medallion at its inner
# foot, and the fur over it (middle, half width and height).
PAULDRON_N = dict(c=(-0.5, 4.2), w=15.0, h=10.5, tilt=5.4, medal=(-7.0, 2.8), fur=(0.0, -5.6, 18.0, 11.0))
PAULDRON_F = dict(c=(-4.0, 5.0), w=18.6, h=11.0, tilt=-5.8, medal=(9.5, 3.4), fur=(-3.0, -6.6, 20.0, 12.0))
# The cape behind him: its tongues, from his near side round to his far
# side, how far each falls short of the ground, and how far up the slit
# after it runs (a share of its length; the smaller, the deeper). Short
# slits: it hangs whole, torn only at its foot.
TONGUES = ((4, 0.84), (0, 0.78), (6, 0.86), (1, 0.8), (3, 0.88), (0, 0.82), (5, 0.86), (2, 0.78), (0, 0.86), (4, 0.82))
# The broad falls of it from under each pauldron, outermost first (each
# laid over the one outside it): the angle out from straight down, how far
# short of the ground it ends, its half width where it is gathered and at
# its foot, and whether it is edged in gold and sewn with a sign.
DRAPES_F = ((31.0, 8.0, 4.0, 12.0, False), (20.0, 2.0, 4.6, 13.0, True), (9.0, 5.0, 4.6, 11.4, False))
DRAPES_N = ((-27.0, 7.0, 4.0, 11.0, True), (-16.0, 1.0, 4.4, 12.0, False), (-6.0, 4.0, 4.2, 10.0, True))
# The ice his slam bursts out of the ground, round the sword's point:
# offset along the ground, angle, length, width, and whether it stands in
# front of him.
SPIKES = ((-34.0, -118.0, 28.0, 7.4, False), (-17.0, -102.0, 42.0, 9.4, False), (12.0, -78.0, 44.0, 9.6, False),
          (29.0, -62.0, 31.0, 8.0, False), (-26.0, -132.0, 21.0, 6.6, True), (22.0, -48.0, 24.0, 7.2, True),
          (-3.0, -94.0, 20.0, 6.4, True))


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
    """A curved lame through placer L: `w` half wide, from y0 to y1, bowed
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
    """A rounded plate on his body from x0 to x1 (from c, in his own frame),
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


def _sign(b, at, s=1.0):
    """A gold cross sewn on cloth, its arms ending in knobs."""
    x, y = at
    F.inlay(b, [(x, y - 3.2 * s), (x, y + 3.6 * s)], GOLD, 4)
    F.inlay(b, [(x - 2.2 * s, y - 1.0 * s), (x + 2.2 * s, y - 1.0 * s)], GOLD, 4)
    for q in ((x, y - 3.4 * s), (x - 2.4 * s, y - 1.0 * s), (x + 2.4 * s, y - 1.0 * s)):
        F.inlay(b, [q, q], GOLD, 5)


def _drape(b, root, a, ln, w0, w1, trim, seed, outer):
    """A broad fall of the cape from `root` under a pauldron, `a` radians
    out from straight down (toward his far side when positive): gathered
    narrow at its root, widening as it falls, hanging in two folds down its
    length, its foot torn in two short points. Hemmed in gold; edged in
    gold down its `outer` side (-1 or 1 across it) and sewn with a sign if
    `trim`."""
    if ln < 10.0:
        return
    def at(t, s):
        f = min(1.0, max(0.0, t) / ln)
        # Out from his body it swings wider as it falls (a cloth flaring).
        ang = a + 0.16 * f * f * (1 if a > 0 else -1)
        d = (-math.sin(ang), math.cos(ang))
        n = (math.cos(ang), math.sin(ang))
        w = (w0 + (w1 - w0) * f ** 0.75) * (1.0 + 0.08 * math.sin(math.pi * f))
        # Along the straight line down, then bent out by the flare.
        bx = -math.sin(a) * t + (d[0] + math.sin(a)) * t * 0.5
        by = math.cos(a) * t + (d[1] - math.cos(a)) * t * 0.5
        return O(root, bx + n[0] * s * w, by + n[1] * s * w)

    cut = ln * (0.9 + 0.04 * F.rnd(seed))
    side_a, side_b = ln * (0.95 + 0.04 * F.rnd(seed + 1)), ln * (0.93 + 0.05 * F.rnd(seed + 2))
    outline = ([at(ln * f, -1.0) for f in (0.0, 0.3, 0.6, 0.85)] + [at(side_a, -0.94), at(ln, -0.42), at(cut, 0.06), at(ln * 0.99, 0.52),
                                                                   at(side_b, 0.96)] + [at(ln * f, 1.0) for f in (0.85, 0.6, 0.3, 0.0)])
    mk = F.pmask(b, outline)
    if not mk.any():
        return
    # Two folds down it: a broad lit one, a crease, a narrower one in shade;
    # darker where it is gathered under the pauldron.
    lit = np.full((b.h, b.w), F.LIT[3])
    for i, (s0, s1, tone) in enumerate(((-1.0, -0.62, 4), (-0.62, -0.18, 3), (-0.18, 0.1, 2), (0.1, 0.24, 1), (0.24, 0.62, 3), (0.62, 1.0, 2))):
        wob = 0.07 * math.sin(seed * 1.7 + i * 2.3)
        poly = [at(ln * f, s0 + wob * f) for f in (0.0, 0.35, 0.7, 1.05)] + [at(ln * f, s1 + wob * f) for f in (1.05, 0.7, 0.35, 0.0)]
        lit[F.pmask(b, poly) & mk] = F.LIT[tone]
    gathered = F.pmask(b, [at(-2.0, -1.3), at(ln * 0.16, -1.3), at(ln * 0.16, 1.3), at(-2.0, 1.3)]) & mk
    lit[gathered] -= 0.36
    b.lay(mk, lit, CAPE, sep=True, ao=1)
    rim = mk & ~F.erode(mk, 2)
    hem = F.pmask(b, [at(ln * 0.84, -1.4), at(ln * 0.84, 1.4), at(ln * 1.1, 1.4), at(ln * 1.1, -1.4)])
    if trim:
        hem |= F.pmask(b, [at(ln * 0.14, outer * 0.72), at(ln * 1.1, outer * 0.72), at(ln * 1.1, outer * 1.4), at(ln * 0.14, outer * 1.4)])
        _sign(b, at(ln * 0.56, -0.12 * outer), 0.95)
    b.recolour(rim & hem, GOLD)


def _fit(b, foot, d, ln):
    """How long a shard from `foot` along `d` (on screen) may be before its
    tip leaves the frame or sinks into the ground."""
    ground = b.P((0, G + 1))[1]
    for L in range(int(ln), 3, -1):
        x, y = b.P((foot[0] + d[0] * L, foot[1] + d[1] * L))
        if 7 <= x <= SIZE - 7 and 7 <= y <= ground:
            return float(L)
    return 4.0


def _fur(b, c, rx, ry, o, seed, tone=4):
    """A mantle of white fur: locks from its middle out to a ragged edge,
    the long ones up and outward over his shoulder, short ones hanging over
    its foot; then a lit layer of shorter locks over them."""
    tufts = []
    for layer, (n, a0, a1, reach, w0, t0) in enumerate(((14, 188.0, 382.0, 0.9, 9.4, tone - 1), (9, 18.0, 162.0, 0.62, 8.0, tone - 1),
                                                        (10, 200.0, 370.0, 0.58, 8.2, tone))):
        for i in range(n):
            a = math.radians(a0 + (a1 - a0) * i / (n - 1))
            k = seed + layer * 31 + i * 7
            r = reach * (0.82 + 0.3 * F.rnd(k)) * (1.0 + 0.25 * o * math.cos(a))
            root = O(c, (F.rnd(k + 1) - 0.5) * rx * 0.5, (F.rnd(k + 2) - 0.3) * ry * 0.4)
            tip = O(c, math.cos(a) * rx * r, math.sin(a) * ry * r + ry * 0.25)
            t = t0 + (1 if F.rnd(k + 3) > 0.7 else 0)
            tufts.append((root, tip, w0 * (0.8 + 0.3 * F.rnd(k + 4)), t, (F.rnd(k + 5) - 0.5) * 0.8))
    clumps(b, tufts, FUR, crevice=2)


# ------------------------------------------------------------------ parts
def _shards(b, J, p):
    """The fan of ice shards and dark blades standing out of his back, their
    cold light on his fur, his pauldrons and his helm; longer and brighter
    as the halo flares."""
    n = J["neck"]
    lit = max(p["eye"], p["core"])
    fl = p.get("flare", 0.0)
    ice = ICE if lit > 0.5 else ICE_DIM
    for foot, tip, w, kind in SHARDS:
        a, c = O(n, *foot), O(n, *tip)
        grow = 1.0 + (0.16 * fl if kind == "ice" else 0.0)
        ln = _fit(b, a, unit(a, c), math.dist(a, c) * grow)
        ang = math.degrees(math.atan2(tip[1] - foot[1], tip[0] - foot[0]))
        if kind == "blade":
            F.prism(b, a, ang, ln, w, OLD, tip=0.22, sink=2.0, tones=(4, 3, 1))
        else:
            F.prism(b, a, ang, ln, w * (1.0 + 0.08 * fl), ice, tip=0.34, sink=2.0, tones=(5, 3, 1))
    if lit <= 0.5:
        return
    for foot, tip, w, kind in SHARDS:
        if kind == "ice" and w > 7.0:
            a, c = O(n, *foot), O(n, *tip)
            F.light(b, lerp2(a, c, 0.25), MID, 18 + 8 * fl, 0.24 + 0.18 * fl)
            if fl > 0.3:
                u = unit(a, c)
                L = _fit(b, a, u, math.dist(a, c) * (1.0 + 0.16 * fl))
                b.glow((a[0] + u[0] * (L - 2.0), a[1] + u[1] * (L - 2.0)), HI)


def _spikes(b, J, p, front):
    """Ice bursting up out of the ground round the sword's point, as his
    slam drives it in."""
    s = p.get("spikes", 0.0)
    g, d = J["grip"], J["d"]
    if s <= 0.05 or d[1] < 0.3:
        return
    x0 = g[0] + d[0] * (G - g[1]) / d[1]
    for dx, ang, ln, w, fr in SPIKES:
        if fr != front:
            continue
        foot = (x0 + dx, G + (1.0 if fr else -3.0))
        u = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
        F.prism(b, foot, ang, _fit(b, foot, u, ln * s), w * (0.6 + 0.4 * s), ICE, tip=0.36, sink=2.0, tones=(5, 3, 1))
    if front:
        F.light(b, (x0, G - 10.0), MID, 34 * s, 0.4 * s)


def _cape(b, J, p):
    """The cape: navy, hemmed in gold; whole behind him to the ground, torn
    only at its foot, and over it broad panels falling from under each
    pauldron, laid one over another, sewn with gold signs."""
    H.torn_cape(b, J, p, CAPE_F, GOLD, TONGUES, near=-34.0, far=40.0, centre=(-2.0, -4.0), top_n=((-6.0, -8.0), (16.0, 6.0)),
                top_f=((-26.0, 7.0), (6.0, -8.0)), holes=((0.22, 0.72, 2.2, 3.0),), span=(-66.0, 58.0), free=(-28.0, 30.0),
                taper=(0.03, 0.93, 0.92))
    sway = p["cape"] * 5.0 + math.sin(p["t"] * math.tau) * 2.0 * p["walk"]
    shrink = 1.0 - 0.35 * p["fall"]
    for s, drapes, o in ((J["sh_f"], DRAPES_F, -1), (J["sh_n"], DRAPES_N, 1)):
        root = O(s, -4.0 * o, 6.0)
        for i, (deg, rise, w0, w1, trim) in enumerate(drapes):
            a = math.radians(deg + sway * (0.5 + 0.12 * i))
            ln = ((G - 2 - (s[1] + 6.0)) / max(0.5, math.cos(a)) - rise) * shrink
            _drape(b, root, a, ln, w0, w1, trim, seed=i * 5 + (3 if o > 0 else 0), outer=o)


def _leg(b, J, near, p):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    m, tones = (STEEL, DARK) if near else (STEEL_F, DARK)
    o = 1 if near else -1
    an = O(ft, 0.0, -6.0)
    # The cuisse over his thigh, narrowing to the knee, a lame over the
    # knee; the tassets hung over it from the faulds, three lames each
    # rimmed in gold.
    F.tube(b, O(hp, 0.0, -2.0), kn, 12.8, 9.8, m, tones=tones)
    th = math.dist(hp, kn)
    lk = _limb(hp, kn)
    _band(b, lk, 10.4, th * 0.72, th * 0.88, 1.8, m, tones)
    for y0, y1, w in ((0.38, 0.6, 11.0), (0.2, 0.42, 10.6), (0.0, 0.24, 10.2)):
        F.inlay(b, _band(b, lk, w, th * y0, th * y1, 2.6, m, tones, flare=1.06), GOLD, 4 if near else 3)
    # The greave, swelling over his calf and drawn in to the ankle, a ridge
    # down its front catching the light, gold at its foot.
    calf = lerp2(kn, an, 0.36)
    F.tube(b, kn, calf, 9.0, 10.2, m, tones=tones)
    F.tube(b, calf, an, 10.2, 6.4, m, tones=tones)
    lg = _limb(kn, an)
    sh = math.dist(kn, an)
    F.inlay(b, [lg(1.6, sh * 0.2), lg(1.8, sh * 0.5), lg(1.2, sh * 0.92)], m, 5)
    F.inlay(b, [lg(-0.2, sh * 0.2), lg(-0.2, sh * 0.5), lg(-0.4, sh * 0.92)], m, 1)
    F.inlay(b, [lg(-6.4, sh * 0.86), lg(0.0, sh * 0.9), lg(6.4, sh * 0.86)], GOLD, 4)
    # The sabaton: a broad dome of steel, its toes in lames, a thin gold
    # band round the ankle.
    Ls = F.dome(b, ft, 2.4 * o, -1.9, 13.8, 9.4, m, ao=2)
    for y in (-2.4, 0.2):
        F.inlay(b, [Ls(-11.4, y + 1.4), Ls(-5.2, y - 0.6), Ls(5.2, y - 0.6), Ls(11.4, y + 1.4)], m, 1)
    b.slab(O(ft, -7.4, -10.6), O(ft, 7.4, -10.6), 2.2, 2.2, GOLD, ao=1)
    # The knee: a fan off its outer side, the cop a broad dome rimmed in
    # gold, a stud at its crown.
    wing = Os(kn, [(5.0 * o, -6.4), (14.0 * o, -9.6), (12.6 * o, 2.6), (5.0 * o, 5.4)])
    flat(b, wing, m, tone=2, band=0.0, ao=1)
    F.inlay(b, wing[1:3], GOLD, 4)
    Lk = F.dome(b, kn, 0.0, 3.0, 9.8, 9.6, m, ao=2)
    F.inlay(b, [Lk(-9.4, 0.6), Lk(-3.8, 2.0), Lk(3.8, 2.0), Lk(9.4, 0.6)], GOLD, 4)
    rock(b, Lk(-1.6, -5.4), 1.4, 1.4, TURN[2], GOLD, seed=27, tone=4, bevel=0.5, cut0=0.4, ao=0)


def _pauldron(b, J, near, p):
    s = J["sh_n"] if near else J["sh_f"]
    P = PAULDRON_N if near else PAULDRON_F
    cx, base = P["c"]
    w, h = P["w"], P["h"]
    o = 1 if near else -1
    tones = ROUND7 if near else (1, 2, 3, 3, 2, 1, 1)

    def L(x, y):
        return O(s, cx + x, base + y + P["tilt"] * x / w)

    # Three lames under it and the dome, each rimmed in gold.
    for y0, y1, k in ((9.6, 14.0, 0.86), (5.6, 10.4, 0.95), (1.6, 6.6, 1.04)):
        F.inlay(b, _band(b, L, w * k, y0, y1, 4.2, STEEL_F, tones), GOLD, 4)
    F.dome(b, s, cx, base, w, h, STEEL if near else STEEL_F, tilt=P["tilt"], ao=2)
    brim = F.band(L, w * 1.03, -0.4, 1.2, 4.2)
    flat(b, brim, GOLD, tone=3, band=0.55, ao=1)
    F.inlay(b, brim[:9], GOLD, 5)
    for i in range(1, 8, 2):
        x = -w + 2 * w * i / 8
        rock(b, L(x * 1.05, 0.4 + 3.3 * (1 - (x / w) ** 2)), 0.8, 0.8, TURN[2], STEEL, seed=60 + i, tone=2, bevel=0.5, cut0=0.4, ao=0)
    # The fur lying over it.
    fx, fy, rx, ry = P["fur"]
    _fur(b, O(s, fx, fy), rx, ry, o, seed=11 if near else 47, tone=4)


def _medals(b, J, p):
    """The gold medallion at the foot of each pauldron, a blue stone in it,
    and the narrow blue banner hanging from it."""
    t = TURN[2]
    sway = p["cape"] * 3 + math.sin(p["t"] * math.tau) * 0.8 * p["walk"]
    for s, P, seed in ((J["sh_f"], PAULDRON_F, 43), (J["sh_n"], PAULDRON_N, 41)):
        mc = O(s, *P["medal"])
        top = O(mc, 0.0, 3.0)
        ban = [(-3.2, 0.0), (3.2, 0.0), (3.4, 34.0), (1.6, 39.0), (0.1, 34.5), (-1.6, 40.0), (-3.4, 35.0)]
        bq = [(x + sway * max(0.0, y) / 40.0, y) for x, y in ban]
        flat(b, Os(top, [(x * 1.24, y + (1.2 if y > 20 else 0.0)) for x, y in bq]), GOLD, tone=4, band=0.0, ao=1)
        flat(b, Os(top, bq), CLOTH, tone=2, band=0.6, ao=0)
        face(b, Os(top, [(1.2, 0.4), (3.2, 0.4), (3.4 + sway * 0.6, 33.0), (1.4 + sway * 0.6, 33.0)]), CLOTH, 1)
        _sign(b, O(top, 0.0 + sway * 0.3, 16.0), 0.8)
        F.inlay(b, Os(top, [(-0.2 + sway * 0.4, 24.0), (-0.2 + sway * 0.5, 29.0)]), GOLD, 3)
        rock(b, mc, 5.2, 5.2, t, GOLD, seed=seed, tone=4, bevel=0.36, cut0=0.42, chip=0.1, ao=1)
        rock(b, mc, 3.4, 3.4, t + 0.4, STEEL, seed=seed + 4, tone=2, bevel=0.3, cut0=0.42, chip=0.1, ao=0)
        F.gem(b, mc, 2.0, 2.4, ICE, 4)


def _torso(b, J, p):
    n, hp = J["neck"], J["hip"]
    t = TURN[2]
    sway = p["cape"] * 3 + math.sin(p["t"] * math.tau) * 0.8 * p["walk"]
    fx = FRONT

    # The breastplate: swelling over his chest and drawn in at his waist,
    # lit down its far side, a ridge down its front.
    def top(x):
        return -1.4 + 0.004 * (x - fx) ** 2

    def bot(x):
        dx = x - fx
        if dx < -17.0:
            return 27.0 - (-dx - 17.0) / 7.1 * 18.0
        if dx > 13.5:
            return 27.0 - (dx - 13.5) / 3.5 * 18.0
        return 27.0 + 1.8 * (1 - (dx / 16.0) ** 2)

    _shell(b, n, -19.6, 21.5, top, bot, ROUND, STEEL)
    F.inlay(b, Os(n, [(-16.0, 5.0), (-10.0, 2.6), (-3.0, 2.2)]), STEEL, 4)
    F.inlay(b, Os(n, [(fx - 0.8, 0.0), (fx - 0.8, 15.0)]), STEEL, 5)
    F.inlay(b, Os(n, [(fx + 0.8, 0.0), (fx + 0.8, 15.0)]), STEEL, 1)
    for side in (-1, 1):
        F.inlay(b, Os(n, [(fx + side * 3.0, 3.0), (fx + side * 8.5, 6.0), (fx + side * 11.5, 11.5), (fx + side * 10.5, 17.0)]), GOLD, 3)
    for q in ((-15.0, 5.0), (17.0, 5.0)):
        rock(b, O(n, *q), 0.9, 0.9, t, STEEL, seed=int(q[0]) + 90, tone=4, bevel=0.5, cut0=0.4, ao=0)
    b.scratch(O(n, -12.0, 9.0), O(n, -8.0, 13.0))

    # The plackart over its foot, its top rising to a point under the star,
    # rimmed in gold.
    def ptop(x):
        dx = abs(x - fx)
        return min(bot(x) - 0.6, 16.6 + dx * 0.55 + 0.004 * dx * dx)

    _shell(b, n, -12.4, 17.6, ptop, lambda x: bot(x) + 0.6, (2, 3, 3, 3, 3, 2, 2, 1), STEEL)
    F.inlay(b, Os(n, [(x, ptop(x) + 0.3) for x in (-11.6, -6.0, fx, 11.0, 16.8)]), GOLD, 4)
    for q in ((-8.5, 24.0), (14.0, 23.0)):
        rock(b, O(n, *q), 0.9, 0.9, t, STEEL, seed=int(q[0]) + 96, tone=4, bevel=0.5, cut0=0.4, ao=0)
    # The gorget under his helm: two lames rimmed in gold.
    for y0, y1, w, sag in ((-2.6, 2.4, 14.4, 2.0), (-7.0, -2.0, 12.4, 1.8)):
        F.inlay(b, _band(b, _at(O(n, fx * 0.5, 0.0)), w, y0, y1, sag, STEEL, ROUND7), GOLD, 4)
    # The star in his breast, in a boss of steel rimmed in gold, burning
    # with his core.
    core = p["core"]
    gc = O(n, fx, 11.0)
    F.gem(b, gc, 7.6, 8.6, GOLD, 4, glint=False)
    F.gem(b, gc, 6.4, 7.4, STEEL, 1, glint=False)
    _star(b, gc, 9.6, 11.4, GLOW, 1 + int(round(1.6 * core)))
    if core > 0.2:
        b.glow(gc, MID, spill=18 * core, strength=0.4 * core)
        b.tone_px(O(gc, -0.6, -1.4), 6)
        b.tone_px(O(gc, 0.0, 0.0), 6)
    # The faulds round his hips, two lames under the belt.
    for y0, y1, w, sag in ((3.6, 8.4, 20.4, 2.0), (-1.0, 4.6, 19.4, 1.6)):
        F.inlay(b, _band(b, _at(O(hp, 2.0, 0.0)), w, y0, y1, sag, STEEL, ROUND), GOLD, 4)
    # The belt, its gold buckle, studs along it.
    bough(b, Os(hp, [(-17.0, -3.0), (-6.0, -3.8), (8.0, -3.6), (20.5, -2.4)]), [6.0, 6.2, 6.2, 5.8], LEATHER, ao=1)
    for x in (-13.0, -8.5, 12.0, 16.5):
        rock(b, O(hp, x, -3.4), 1.3, 1.3, t, GOLD, seed=int(x) + 50, tone=4, bevel=0.5, cut0=0.4, ao=0)
    bk = Os(hp, [(FRONT - 4.0, -6.6), (FRONT + 4.0, -6.6), (FRONT + 4.0, -0.4), (FRONT - 4.0, -0.4)])
    flat(b, bk, GOLD, tone=4, band=0.5, ao=1)
    face(b, Os(hp, [(FRONT - 2.2, -5.0), (FRONT + 2.2, -5.0), (FRONT + 2.2, -2.0), (FRONT - 2.2, -2.0)]), LEATHER, 1)
    # The tabard: blue, its torn hem red with old blood, gold down its
    # sides, a gold cross on it.
    tab = [(-6.8, -0.6), (15.6, -0.6), (16.0, 34.0), (13.4, 45.0), (10.8, 38.0), (8.0, 48.0), (5.2, 39.5), (2.2, 47.0), (-0.8, 38.5),
           (-3.8, 45.5), (-7.2, 34.0)]
    tq = [(x + sway * max(0.0, y) / 30.0, y) for x, y in tab]
    flat(b, Os(hp, [((x - FRONT) * 1.05 + FRONT, y + (4.2 if y > 20 else -0.4)) for x, y in tq]), BLOOD, tone=4, band=0.0, ao=1)
    flat(b, Os(hp, tq), CLOTH, tone=3, band=0.7, ao=0)
    for x0, x1 in ((-7.0, -7.4), (15.8, 16.2)):
        F.inlay(b, Os(hp, [(x0 + sway * 0.1, 0.4), (x1 + sway * 1.0, 33.0)]), GOLD, 4)
    b.stain(*O(hp, 3.0 + sway, 40.0), 7.0, 2.6, BLOOD, seed=3, ragged=0.3, shift=-1)
    # Splashes of it above the hem, running down.
    for x, y0, y1 in ((-4.0, 29.0, 35.5), (11.0, 31.0, 36.5), (14.0, 26.0, 30.0)):
        x += sway * y0 / 30.0
        face(b, Os(hp, [(x - 0.9, y0), (x + 0.9, y0 + 0.6), (x + 0.5, y1), (x, y1 + 1.0), (x - 0.6, y1)]), BLOOD, 3)
    for x0, x1, tone in ((-6.6, -3.2, 4), (12.0, 15.6, 2)):
        face(b, Os(hp, [(x0 + sway * 0.2, 0.0), (x1 + sway * 0.2, 0.0), (x1 + sway * 1.0, 33.0), (x0 + sway * 1.0, 33.0)]), CLOTH, tone)
    cx = FRONT + sway * 0.3
    cross = [(cx - 1.3, 3.0), (cx + 1.3, 3.0), (cx + 1.3, 8.2), (cx + 6.6, 8.2), (cx + 6.6, 10.8), (cx + 1.3, 10.8), (cx + 1.3, 30.0),
             (cx + sway * 0.4, 34.0), (cx - 1.3, 30.0), (cx - 1.3, 10.8), (cx - 6.6, 10.8), (cx - 6.6, 8.2), (cx - 1.3, 8.2)]
    flat(b, Os(hp, cross), GOLD, tone=4, band=0.5, ao=1)
    F.inlay(b, Os(hp, [(cx - 0.7, 3.4), (cx - 0.7, 29.6)]), GOLD, 5)
    F.inlay(b, Os(hp, [(cx - 6.2, 8.8), (cx + 6.2, 8.8)]), GOLD, 5)
    for q in ((cx, 2.4), (cx - 7.0, 9.5), (cx + 7.0, 9.5)):
        rock(b, O(hp, *q), 1.6, 1.6, t, GOLD, seed=int(q[0] * 3) + 70, tone=4, bevel=0.45, cut0=0.4, ao=1)


def _head(b, J, p):
    h = J["head"]
    t = TURN[2]
    e = p["eye"]
    ice = ICE if max(e, p["core"]) > 0.5 else ICE_DIM
    jd = max(0.0, p["jaw"] - 0.5) * 2.6
    fx = FRONT
    # The shard on its steel spike at the top of the helm, smaller ones
    # round it along the crown.
    bough(b, [O(h, fx - 5.0, -15.0), O(h, fx - 5.0, -25.0)], [4.0, 3.0], STEEL, ao=1)
    for x, ln, ang, w in CROWN:
        F.prism(b, O(h, fx - 5.0 + x, -16.0), ang, ln, w, ice, tip=0.4, sink=1.0, tones=(5, 3, 2))
    F.prism(b, O(h, fx - 5.0, -24.0), -90.0, 20.0, 7.6, ice, tip=0.36, sink=1.0, tones=(5, 3, 2))
    # The great helm: its top rounded into its sides, narrowing a little to
    # its foot; its far side turned from the light, a ridge down its front.
    side = [(-15.0, -6.4), (-13.8, -9.8), (-10.6, -11.6), (-4.0, -12.2), (-4.0, 14.0), (-11.8, 12.6), (-14.2, 5.0)]
    front = [(-4.0, -12.2), (fx, -12.6), (12.2, -12.0), (15.4, -10.2), (16.6, -6.4), (16.0, 5.0), (13.2, 12.8), (-4.0, 14.0)]
    part(b, [(Os(h, side), 1, 0), (Os(h, front), 2, 1)], STEEL, ao=1)
    face(b, Os(h, [(-3.6, -11.6), (-0.6, -11.8), (-0.6, 13.6), (-3.6, 13.8)]), STEEL, 3)
    face(b, Os(h, [(0.6, -11.9), (fx - 2.6, -12.2), (fx - 2.6, 13.6), (0.6, 13.6)]), STEEL, 3)
    face(b, Os(h, [(11.4, -11.6), (15.0, -9.8), (16.0, -6.2), (15.4, 5.0), (12.8, 12.4), (11.4, 12.8)]), STEEL, 2)
    face(b, Os(h, [(fx - 0.6, -12.2), (fx + 0.8, -12.2), (fx + 0.8, 13.6), (fx - 0.6, 13.6)]), STEEL, 4)
    F.inlay(b, Os(h, [(-11.8, 12.6), (-4.0, 14.0), (13.2, 12.8)]), GOLD, 3)
    for q in ((-10.0, 8.0), (13.0, 8.0)):
        rock(b, O(h, *q), 0.9, 0.9, t, STEEL, seed=int(q[0] * 5 + q[1]) + 120, tone=4, bevel=0.5, cut0=0.4, ao=0)
    F.inlay(b, Os(h, [(12.0, 3.0), (13.4, 5.0), (12.2, 7.0)]), GOLD, 3)
    # The visor: a cross cut through it, its arms flaring and dipping at
    # their ends, its foot a point; white-hot light behind it, falling on
    # the helm round it. On a roar the foot of the cross opens into a mouth,
    # bars across it.
    cy = -2.6
    vert = [(fx - 2.0, -9.6), (fx + 2.0, -9.6), (fx + 2.0 + jd, 9.0 + jd * 1.4), (fx, 11.8 + jd * 1.6), (fx - 2.0 - jd, 9.0 + jd * 1.4)]
    hor = [(-5.0, cy - 1.0), (fx - 2.0, cy - 2.0), (fx + 2.0, cy - 2.0), (14.4, cy - 1.0), (14.4, cy + 2.8), (fx + 2.0, cy + 1.8),
           (fx - 2.0, cy + 1.8), (-5.0, cy + 2.8)]
    face(b, Os(h, vert), HOLLOW, 1, sep=True)
    face(b, Os(h, hor), HOLLOW, 1, sep=True)
    if e > 0.05:
        hot = min(4, 1 + int(round(3 * e)))
        face(b, Os(h, [(fx - 1.2, -8.8), (fx + 1.2, -8.8), (fx + 1.2 + jd * 0.6, 8.6 + jd), (fx, 10.4 + jd * 1.2),
                       (fx - 1.2 - jd * 0.6, 8.6 + jd)]), GLOW, hot)
        face(b, Os(h, [(-4.2, cy - 0.4), (fx, cy - 1.2), (13.6, cy - 0.4), (13.6, cy + 2.0), (fx, cy + 1.2), (-4.2, cy + 2.0)]), GLOW, hot)
        F.inlay(b, Os(h, [(fx, -8.2), (fx, 9.4 + jd)]), GLOW, min(6, hot + 1))
        F.inlay(b, Os(h, [(-3.4, cy + 0.4), (fx, cy), (12.8, cy + 0.4)]), GLOW, min(6, hot + 1))
        face(b, Os(h, [(fx - 1.0, cy - 1.0), (fx + 1.0, cy - 1.0), (fx + 1.0, cy + 1.0), (fx - 1.0, cy + 1.0)]), GLOW, 6)
        b.glow(O(h, fx, cy), MID, spill=24 * e, strength=0.5 * e)
        F.light(b, O(h, fx, cy + 8.0), MID, 12 * e, 0.28 * e)
        if e > 0.6:
            for q in ((fx, cy), (fx - 6.0, cy + 0.4), (fx + 6.0, cy + 0.4), (fx, cy - 5.0), (fx, cy + 5.0)):
                b.glow(O(h, *q), HI)
    if jd > 0.6:
        for y in (3.0, 6.0, 9.0):
            b.tone_line(O(h, fx - 2.2 - jd * 0.5, y + jd * 0.4), O(h, fx + 2.2 + jd * 0.5, y + jd * 0.4), 2)
    # The crown: a band of gold round its brow, blue stones in it, a gold
    # cross at its front.
    part(b, [(Os(h, [(-15.6, -15.4), (fx, -17.0), (16.8, -15.4), (17.0, -10.4), (fx, -11.4), (-15.8, -10.4)]), 3, 0)], GOLD, ao=1)
    F.inlay(b, Os(h, [(-15.4, -14.8), (fx, -16.4), (16.6, -14.8)]), GOLD, 5)
    F.inlay(b, Os(h, [(-15.6, -11.0), (fx, -12.0), (16.8, -11.0)]), GOLD, 1)
    for x in (-11.0, -4.4, 12.4):
        F.gem(b, O(h, x, -13.6), 1.3, 1.6, ICE, 4)
    F.inlay(b, Os(h, [(fx, -15.8), (fx, -11.6)]), GOLD, 6)
    F.inlay(b, Os(h, [(fx - 1.8, -14.2), (fx + 1.8, -14.2)]), GOLD, 6)


def _upper(b, J, near, p):
    """The upper arm, three lames down it under the pauldron, the lowest
    rimmed in gold."""
    sh, el = (J["sh_n"], J["el_n"]) if near else (J["sh_f"], J["el_f"])
    m, tones = (STEEL, DARK) if near else (STEEL_F, SHADE)
    F.tube(b, sh, el, 7.4, 6.4, m, tones=tones)
    ln = math.dist(sh, el)
    la = _limb(sh, el)
    for i, (y0, y1, w) in enumerate(((0.52, 0.76, 7.8), (0.3, 0.54, 8.2), (0.08, 0.32, 8.6))):
        foot = _band(b, la, w, ln * y0, ln * y1, 1.6, m, tones)
        if i == 0:
            F.inlay(b, foot, GOLD, 4 if near else 3)


def _lower(b, J, near, p):
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    m, tones = (STEEL, DARK) if near else (STEEL_F, SHADE)
    o = 1 if near else -1
    u = unit(el, hd)
    v = (-u[1], u[0])
    ln = math.dist(el, hd)
    # The vambrace, the gauntlet's cuff flaring over the wrist, rimmed in gold.
    F.tube(b, el, lerp2(el, hd, 0.74), 5.8, 6.6, m, tones=tones)
    F.inlay(b, _band(b, _limb(el, hd), 7.0, ln * 0.54, ln * 0.78, 1.6, m, tones, flare=1.2), GOLD, 4)
    # The couter: a dome at the elbow, a fan off its outer side.
    fan = Os(el, [(2.0 * o, -4.0), (10.0 * o, -7.0), (9.0 * o, 3.0), (2.0 * o, 4.0)])
    flat(b, fan, m, tone=2, band=0.0, ao=1)
    F.inlay(b, fan[1:3], GOLD, 4)
    Le = F.dome(b, el, 0.0, 2.8, 6.8, 7.0, m, ao=1)
    F.inlay(b, [Le(-6.4, 0.6), Le(-2.6, 1.6), Le(2.6, 1.6), Le(6.4, 0.6)], GOLD, 3)
    # A fist of steel: round the hilt, or clenched at his side.
    g = hd
    rock(b, (g[0] - u[0] * 0.5, g[1] - u[1] * 0.5), 6.4, 5.6, ang_of(el, hd), m, seed=93 if near else 94, tone=3 if near else 2, bevel=0.4,
         cut0=0.36, chip=0.1)
    if near or p["two"]:
        d = J["d"]
        for k in range(3):
            q = (g[0] + d[0] * (k - 1) * 2.8 + v[0] * 2.8, g[1] + d[1] * (k - 1) * 2.8 + v[1] * 2.8)
            rock(b, q, 1.9, 1.7, ang_of(el, hd), m, seed=95 + k, tone=4, bevel=0.5, cut0=0.35, ao=0)
        return
    for k in range(4):
        q = (g[0] + u[0] * 3.6 + v[0] * (k - 1.5) * 2.5, g[1] + u[1] * 3.6 + v[1] * (k - 1.5) * 2.5)
        rock(b, q, 1.6, 1.5, ang_of(el, hd), m, seed=99 + k, tone=3 if k < 2 else 2, bevel=0.5, cut0=0.35, ao=0)


def _sword(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    lit = max(p["eye"], p["core"])
    steel = BLADE_LIT if lit > 0.3 else BLADE
    L = H.reach(b, g, d, R.blade, side=2.0, past=1.5, floor=2.0, extra=((-13.6, 6.6), (-13.6, -6.6)))
    # The grip, bound in leather and gold, a gold pommel with a blue stone.
    bough(b, [at(-15.6), at(11.0)], [3.2, 3.0], LEATHER, ao=1)
    for k in (-11.0, -7.0, -3.0, 1.0, 5.0):
        b.slab(at(k), at(k + 0.9), 3.6, 3.6, GOLD, ao=0)
    rock(b, at(-17.2), 3.1, 3.1, TURN[2], GOLD, seed=101, tone=4, bevel=0.4, cut0=0.42, ao=1)
    F.gem(b, at(-17.2), 1.3, 1.5, ICE, 4)
    # The blade: long and broad, its edges ground bright; cold light burns
    # down its fuller, white at its heart, frost on its edges by the guard,
    # its light on all that is near it, its edge lit by it.
    base, shoulder = 13.8, L - 11.0
    up = [at(base, -6.6), at(shoulder, -5.8), at(L, 0.0)]
    dn = [at(L, 0.0), at(shoulder, 5.8), at(base, 6.6)]
    lit_up = -(-n[0] * 0.62 - n[1] * 0.78) > -(n[0] * 0.62 + n[1] * 0.78)
    tu, td = (4, 2) if lit_up else (2, 4)
    part(b, [(up + [at(base, 0.0)], tu, 0), (dn + [at(base, 0.0)], td, 0)], steel, ao=2)
    sl = -1 if lit_up else 1
    b.tone_line(at(base + 2.0, 6.2 * sl), at(shoulder, 5.4 * sl), 6)
    b.tone_line(at(base + 2.0, -6.2 * sl), at(shoulder, -5.4 * sl), 3)
    if lit > 0.3:
        for s, tone in ((-1.8, 3), (1.8, 3), (-0.9, 5), (0.9, 5), (0.0, 6)):
            F.inlay(b, [at(base + 1.5, s), at(L * 0.88 - abs(s) * 3.0, s)], GLOW, tone)
        for k, (f, s) in enumerate(((0.0, 5.2), (0.08, -5.0), (0.16, 5.4), (0.05, 2.6))):
            b.stain(*at(base + 3.0 + (L - base) * f, s), 2.6, 1.4, ICE, seed=31 + k * 7, ragged=0.4)
        for f in (0.3, 0.56, 0.82):
            F.light(b, at(L * f, 0.0), MID, 18, 0.36)
        for k in range(8):
            f = base + 4.0 + k * (L * 0.88 - base - 6.0) / 7
            b.glow(at(f, 0.0), HI if k % 2 == 0 else MID)
            if k % 3 == 1:
                b.glow(at(f + 2.0, 6.4 * (1 if k % 2 else -1)), HI)
    else:
        F.inlay(b, [at(base + 1.5, 0.0), at(L * 0.86, 0.0)], BLADE, 1)
    for a, s in ((L * 0.44, 5.4), (L * 0.66, -5.0)):
        face(b, [at(a - 1.0, s), at(a + 1.0, s), at(a, s * 0.72)], steel, 1)
    # Blood near its point, a tone down so it keeps to the reds the
    # tabard's hem holds in the sheet's palette.
    for k, (f, s0, r) in enumerate(((0.78, 1.2, 4.4), (0.85, -1.6, 3.2), (0.7, 2.6, 2.4))):
        b.stain(*at(L * f, s0), r, r * 0.62, BLOOD, seed=9 + k * 4, ragged=0.28, shift=-1)
    # The guard: gold, its arms curving toward the blade, a stone in it.
    cross = [at(10.6, -12.0), at(12.8, -13.4), at(14.8, -11.4), at(14.0, -3.2), at(15.0, 0.0), at(14.0, 3.2), at(14.8, 11.4),
             at(12.8, 13.4), at(10.6, 12.0), at(12.0, 0.0)]
    part(b, [(cross[:5] + [cross[9]], 4, 0), (cross[4:10], 3, 0)], GOLD, ao=1)
    F.gem(b, at(12.8, 0.0), 1.8, 2.1, ICE, 4)


def _stride(J, p):
    """His feet set apart along the ground (`step`: near foot, far foot),
    his knees bent to reach them."""
    dn, df = p.get("step", (0.0, 0.0))
    if not (dn or df) or p["kneel"]:
        return J
    J = dict(J)
    reach = R.thigh + R.shin - 1.0
    for foot, hip, knee, dx, out in (("foot_n", "hip_n", "knee_n", dn, 1), ("foot_f", "hip_f", "knee_f", df, -1)):
        fx, fy = J[foot]
        hx, hy = J[hip]
        room = math.sqrt(max(1.0, reach * reach - (fy - hy) ** 2))
        fx = hx + max(-room, min(room, fx + dx - hx))
        J[foot] = (fx, fy)
        J[knee] = H.joint(J[hip], J[foot], R.thigh, R.shin, out)
    return J


def draw(p):
    F.set_turn(p)
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (MID, 0.3)
    J = H.fallen(_stride(H.skeleton(p, R), p), p)
    b.shadow(J["hip"][0] + p["fall"] * 14, 60 + p["fall"] * 8, ry=7, alpha=85)
    _shards(b, J, p)
    _cape(b, J, p)
    _spikes(b, J, p, False)
    _leg(b, J, False, p)
    raised = J["hand_f"][1] < J["sh_f"][1] - 6 and not p["two"]
    if not raised:
        _upper(b, J, False, p)
    if p["sword_behind"]:
        _sword(b, J, p)
    _leg(b, J, True, p)
    _torso(b, J, p)
    _pauldron(b, J, False, p)
    if raised:
        _upper(b, J, False, p)
    _lower(b, J, False, p)
    _upper(b, J, True, p)
    _pauldron(b, J, True, p)
    _medals(b, J, p)
    # A hand raised over his shoulder goes behind his face, never over it.
    up = J["hand_n"][1] < J["sh_n"][1] - 4 and p["fall"] < 0.3
    if up:
        if not p["sword_behind"]:
            _sword(b, J, p)
        _lower(b, J, True, p)
    _head(b, J, p)
    if p["smear"]:
        H.smear(b, J, p, SMEAR, HI, MID, DEEP, K)
    if not up:
        if not p["sword_behind"]:
            _sword(b, J, p)
        _lower(b, J, True, p)
    _spikes(b, J, p, True)
    if p["flame"]:
        H.flame(b, J["hand_f"], p, GLOW, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9, ((200, 214, 230, 255), (140, 156, 180, 255), (236, 244, 255, 255)))
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return _blood(b.finish())


def _blood(img):
    """All his blood in two reds: spread over many shades, each too rare,
    the sheet's colour cut would merge them into the gold. Blood is red with
    no yellow in it (gold and leather have green over blue), the blade's
    light tinting it pink."""
    a = np.array(img)
    r, g, bl = (a[..., i].astype(int) for i in range(3))
    red = (a[..., 3] >= 200) & (r > 60) & (r > g + 40) & (bl > g - 25)
    light = red & (r >= 150)
    a[light, :3] = (192, 44, 40)
    a[red & ~light, :3] = (116, 20, 24)
    return Image.fromarray(a)


# ------------------------------------------------------------------ poses
def _anims():
    """The humanoid rows in his own poses: his hands by his sides as in the
    picture for the shared rows, and his attacks his own (see the top)."""
    a = H.anims()
    P, lerp, lerp2_ = H.pose, H.lerp, H.lerp2
    # His sword hand hangs close by his side with the blade steeper, his far
    # fist a little in from his side. He falls further left, so the shards
    # in his back stay in frame.
    for p in a["death"]:
        p["bx"] -= 22.0 * p["fall"]
    for row in ("idle", "walk", "windup", "lunge", "hurt", "death"):
        for p in a[row]:
            if not p["two"]:
                gx, gy = p["grip"]
                k = min(1.0, max(0.0, (gx + 4.0) / 12.0))
                p["grip"] = (gx - 10.0 * k, gy - 5.0 * k)
                if 30.0 <= p["sword"] <= 50.0:
                    p["sword"] += 8.0 * k
                fx, fy = p["far_hand"]
                if fy > 30:
                    p["far_hand"] = (fx + 2.0, fy - 8.0)
    rest_grip, rest_far = (-2.0, 31.0), (-1.0, 32.0)
    # Slam: hauled up over his helm in both hands, rising on his toes, the
    # halo flaring; brought down in a great arc into the ground before him
    # as he drops to a knee, ice bursting up round its point.
    a["slam_windup"] = [P(two=True, grip=lerp2_(rest_grip, (-22.0, -24.0), (k / 5) ** 0.7), sword=lerp(48.0, -96.0, (k / 5) ** 0.6),
                          lean=lerp(2.0, -6.0, k / 5), crouch=lerp(0.0, -3.5, k / 5), head=-0.6 * k, jaw=0.4 + 0.2 * k,
                          cape=-0.18 * k, flare=0.14 * k, sword_behind=k >= 3) for k in range(6)]
    # (The arcs it leaves keep to his near side, clear of his visor.)
    a["slam"] = [P(two=True, lean=5.0, crouch=2.0, grip=(-14.0, -12.0), sword=-50.0, jaw=1.6, smear=(-72, 4, 58, 92)),
                 P(two=True, lean=10.0, crouch=7.0, kneel=0.35, head=1.5, grip=(-16.0, 12.0), sword=40.0, jaw=2.0, smear=(-60, 50, 58, 92)),
                 P(two=True, lean=11.0, kneel=1.0, head=2.5, grip=(-20.0, 27.0), sword=60.0, planted=True, jaw=2.0, dust=1.0, spikes=0.7,
                   motes=1.0),
                 P(two=True, lean=11.0, kneel=1.0, head=3.0, grip=(-20.0, 28.0), sword=60.0, planted=True, jaw=1.7, dust=1.3, spikes=1.0,
                   motes=1.0, t=0.3),
                 P(two=True, lean=9.0, kneel=0.8, head=2.0, grip=(-20.0, 28.0), sword=60.0, planted=True, jaw=1.1, dust=0.7, spikes=0.85, t=0.6),
                 P(two=True, lean=5.0, kneel=0.35, grip=(-18.0, 30.0), sword=62.0, jaw=0.6, spikes=0.4)]
    # Charge: coiled, the sword drawn back to his hip point first; then run
    # in level, head down behind it.
    a["charge_windup"] = [P(two=k >= 2, grip=lerp2_(rest_grip, (-24.0, 30.0), k / 3), sword=lerp(48.0, 6.0, k / 3), far_hand=rest_far,
                            lean=lerp(2.0, -5.0, k / 3), crouch=2.6 * k, stance=1.4 * k, head=0.9 * k, jaw=0.6 + 0.3 * k, cape=-0.2 * k)
                          for k in range(4)]
    a["charge"] = [P(t=k / 6, walk=1.4, lean=16.0, crouch=7.0, by=-2.4 * abs(math.sin(k / 6 * math.tau)), grip=(-20.0, 28.0), sword=4.0,
                     two=True, head=3.6, cape=1.2, jaw=1.4, motes=1.0) for k in range(6)]
    # Cast: the sword raised upright beside his helm, his free hand lifted
    # in cold fire, the halo flaring.
    hold = dict(grip=(-4.0, -8.0), sword=-88.0)
    a["cast_windup"] = [P(lean=2.0 - k, head=-0.4 * k, grip=lerp2_(rest_grip, hold["grip"], (k / 3) ** 0.6),
                          sword=lerp(48.0, -88.0, (k / 3) ** 0.6), far_hand=lerp2_(rest_far, (-10.0, -40.0), (k / 3) ** 0.8),
                          flame=0.25 * k, flare=0.25 * k, jaw=0.5 + 0.3 * k, motes=1.0, t=k / 4) for k in range(4)]
    a["cast"] = [P(lean=-3.0, head=-2.4, by=0.6 * (k % 2), jaw=1.6 + 0.1 * (k % 3), far_hand=(-10.0, -42.0), flame=0.7 + 0.05 * k,
                   flare=1.0, core=1.0, motes=1.0, t=k / 6, **hold) for k in range(6)]
    # Cleave: drawn back across his body to his far side, his free arm out;
    # then swept round wide in one hand on a long stride, the free arm
    # flung out behind, the cape thrown back.
    a["cleave_windup"] = [P(grip=lerp2_(rest_grip, (-40.0, 16.0), (k / 5) ** 0.75), sword=lerp(48.0, 200.0, (k / 5) ** 0.75),
                            far_hand=lerp2_(rest_far, (-20.0, 14.0), (k / 5) ** 0.75), lean=lerp(2.0, -7.0, (k / 5) ** 0.75),
                            crouch=lerp(0.0, 7.0, k / 5), stance=lerp(0.0, 5.0, k / 5), head=-0.5 * k, cape=0.25 * k, jaw=0.4 + 0.2 * k,
                            sword_behind=k >= 2) for k in range(6)]
    a["cleave"] = [P(bx=2.0, lean=5.0, crouch=10.0, stance=7.0, step=(8.0, -8.0), grip=(-30.0, 26.0), sword=150.0, far_hand=(-22.0, 10.0),
                     jaw=1.4, cape=-0.6, smear=(205, 150, 62, 86)),
                   P(bx=4.0, lean=10.0, crouch=11.0, stance=8.0, step=(12.0, -12.0), grip=(-12.0, 32.0), sword=72.0, far_hand=(-26.0, 4.0),
                     jaw=1.8, cape=-1.0, smear=(205, 72, 64, 90)),
                   P(bx=5.0, lean=12.0, crouch=11.0, stance=8.0, step=(14.0, -14.0), grip=(2.0, 30.0), sword=-4.0, far_hand=(-26.0, 2.0),
                     jaw=1.8, head=1.0, cape=-1.4, smear=(205, -6, 60, 86)),
                   P(bx=5.0, lean=10.0, crouch=10.0, stance=8.0, step=(14.0, -14.0), grip=(6.0, 26.0), sword=-16.0, far_hand=(-24.0, 6.0),
                     jaw=1.3, head=1.0, cape=-1.2),
                   P(bx=3.0, lean=6.0, crouch=6.0, stance=4.0, step=(7.0, -7.0), grip=(4.0, 30.0), sword=14.0, far_hand=(-14.0, 20.0), cape=-0.6),
                   P(lean=3.0, crouch=1.0, grip=rest_grip, sword=40.0, far_hand=rest_far)]
    # Hurt: knocked back on his heels, his guard thrown wide.
    a["hurt"] = [P(lean=-8.0, bx=-6.0, crouch=3.0, head=-3.0, jaw=1.4, eye=0.4, cape=-0.8, grip=(4.0, 22.0), sword=20.0,
                   far_hand=(-12.0, 18.0)),
                 P(lean=-5.0, bx=-4.0, crouch=2.0, head=-1.5, jaw=0.9, cape=-0.4, grip=(0.0, 27.0), sword=34.0, far_hand=(-6.0, 26.0)),
                 P(lean=-1.0, bx=-1.0, grip=rest_grip, sword=46.0, far_hand=rest_far)]
    # The intro: knelt over his planted sword, dark, he wakes and rises, and
    # ends in the same salute, the halo flaring.
    a["intro"][5] = P(lean=-1.0, head=-1.0, jaw=1.4, grip=(-4.0, 4.0), sword=-64.0, far_hand=(-6.0, -14.0), flare=0.4, motes=1.0)
    a["intro"][6] = P(lean=-2.0, head=-2.0, jaw=1.8, grip=hold["grip"], sword=-88.0, far_hand=(-10.0, -34.0), flame=0.5, flare=0.8,
                      motes=1.0, t=0.3)
    a["intro"][7] = P(lean=-2.0, head=-2.4, jaw=2.0, grip=hold["grip"], sword=-88.0, far_hand=(-10.0, -40.0), flame=0.9, flare=1.0,
                      motes=1.0, t=0.6)
    return a


ANIMS = _anims()
