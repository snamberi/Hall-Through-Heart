"""The Hollow King (hth-boss-design: a chunky, armoured brute).

A dead king grown monstrous inside his armour, turned three-quarters to
you so his face is the first thing you see. He stands hunched, his head
sunk low between two vast spiked pauldrons; the spikes and the broken
spears in his back tower over his crown. His helm's face was torn away:
under its ragged rim is a skull with long teeth, its near socket burning
with green grave-light, the far one cracked and dim. A crown of blackened
gold is nailed into the helm. His breastplate is ripped open over the
hollow where his heart was: ribs, and a green fire inside that lights his
jaw and chest from below. A tattered blood-red cape hangs behind him,
chains and the skulls of his court hang from his belt, another skull is
skewered on his pauldron, rust runs from every rivet. He holds a chipped,
blood-dark cleaver of a greatsword nearly as long as he is tall.

Built from angular, chiselled plates (tools/bosses/paint.py chisel, slab,
facet): no round masses. Drawn at full size in a 384 px cell.

Moves (scripts/enemies/boss_brain.gd, BossDB "hollow_king"):
  cleave  the sword drawn back across his body, then swept round in front
  slam    raised high in both hands and brought down: the ground splits
  cast    the sword planted, a clawed hand raised in grave-fire: his dead
          court climbs out of the ground
  charge  shoulder down, the sword trailing, he runs you down
"""
import math

import numpy as np

from bosses import kit
from bosses import paint as B
from bosses.paint import mat

SIZE = 384
G = 356
CX = 192
K = 1.75
MOVES = [("cleave", 6, 6), ("slam", 6, 6), ("cast", 4, 6), ("charge", 4, 6)]
ROWS = kit.rows_for(MOVES)
BUDGET = 112

IRON = mat("6a6e76", "3c3f46", "1d1f24")
IRON_F = IRON.far(1)
EDGE = mat("9a9cb0", "62647c", "34364c")
MAIL = mat("56586a", "30323e", "17181f")
RUST = mat("b0683c", "7a3e24", "442018")
GOLD = mat("d8b25c", "9a7634", "5a3e18")
CAPE = mat("a2302e", "641a22", "330c16")
CAPE_F = CAPE.far(1)
BONE = mat("ece0c2", "b4a486", "6e604c")
RIB = mat("e2ffe8", "9ad8b0", "3c7258")
BLADE = mat("a4a8b4", "5e6270", "30333f")
BLOOD = mat("8a1e1a", "561014", "2c060a")
GRIP = mat("6a4a36", "432c22", "241812")
HOLLOW = mat("1c2626", "121a1c", "0a0e10")
SOUL_M = mat("eaffe8", "7cf0a8", "22a86c")
SMEAR = mat("e6fff0", "9cf0c4", "48b888")
SOUL = (130, 255, 176, 255)
SOUL_HI = (236, 255, 226, 255)
SOUL_DEEP = (40, 180, 110, 255)
EMBER = (240, 132, 52, 255)
EMBER_DIM = (168, 74, 34, 255)

THIGH, SHIN = 24.0, 23.0
TORSO = 46.0
UPPER, FORE = 23.0, 22.0
BLADE_LEN = 76.0


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=2.0, crouch=0.0, kneel=0.0, t=0.0, walk=0.0, stance=0.0,
             grip=(8.0, 36.0), sword=34.0, two=False, far_hand=(-3.0, 40.0), head=0.0, jaw=0.4, eye=1.0,
             cape=0.0, fall=0.0, flame=0.0, smear=None, planted=False, sword_behind=False, core=1.0, dust=0.0,
             motes=0.0)
    p.update(kw)
    return p


def lerp(a, b, t):
    return a + (b - a) * t


def lerp2(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))


def _ik(a, target, l1, l2, bend):
    dx, dy = target[0] - a[0], target[1] - a[1]
    d = max(1e-3, math.hypot(dx, dy))
    d2 = min(d, l1 + l2 - 1e-3)
    x = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    ux, uy = dx / d, dy / d
    return (a[0] + ux * x - uy * h * bend, a[1] + uy * x + ux * h * bend)


def joint(a, target, l1, l2, out):
    """The middle joint, bent outward (out +1 to the right, -1 left) and a
    little down."""
    j1, j2 = _ik(a, target, l1, l2, 1), _ik(a, target, l1, l2, -1)
    s1 = (j1[0] - a[0]) * out + 0.3 * (j1[1] - a[1])
    s2 = (j2[0] - a[0]) * out + 0.3 * (j2[1] - a[1])
    return j1 if s1 >= s2 else j2


def skeleton(p):
    kneel = p["kneel"]
    hip = (CX + p["bx"], G - 46 * (1 - kneel * 0.46) + p["by"] + p["crouch"])
    neck = (hip[0] + p["lean"] * 0.7, hip[1] - TORSO + p["crouch"] * 0.3 + abs(p["lean"]) * 0.2)
    head = (neck[0] + 2 + p["head"] * 0.8 + p["lean"] * 0.2, neck[1] - 3 + p["head"] * 1.5)
    sh_n = (neck[0] + 24, neck[1] + 7)
    sh_f = (neck[0] - 24, neck[1] + 6)
    ph = p["t"] * math.tau
    stride = 9.0 * p["walk"]
    fn = [hip[0] + 16 + p["stance"] + math.sin(ph) * stride * 0.6, G]
    ff = [hip[0] - 16 - p["stance"] * 0.8 - math.sin(ph) * stride * 0.6, G - 1]
    fn[1] -= max(0.0, math.cos(ph)) * 7.0 * p["walk"]
    ff[1] -= max(0.0, -math.cos(ph)) * 7.0 * p["walk"]
    hip_n = (hip[0] + 10, hip[1] + 1)
    hip_f = (hip[0] - 10, hip[1])
    kn = joint(hip_n, fn, THIGH, SHIN, 1)
    kf = joint(hip_f, ff, THIGH, SHIN, -1)
    if kneel:
        kn = lerp2(kn, (hip_n[0] + 8, hip_n[1] + 8), kneel)
        fn = list(lerp2(fn, (kn[0] + 2, G), kneel))
        kf = lerp2(kf, (hip_f[0] - 4, G - 2), kneel)
        ff = list(lerp2(ff, (hip_f[0] - 6, G - 1), kneel))
    grip = (sh_n[0] + p["grip"][0], sh_n[1] + p["grip"][1])
    a = math.radians(p["sword"])
    d = (math.cos(a), math.sin(a))
    hn = grip
    hf = (grip[0] - d[0] * 10, grip[1] - d[1] * 10) if p["two"] else (sh_f[0] + p["far_hand"][0], sh_f[1] + p["far_hand"][1])
    en = joint(sh_n, hn, UPPER, FORE, 1)
    ef = joint(sh_f, hf, UPPER, FORE, -1)
    return dict(hip=hip, neck=neck, head=head, sh_n=sh_n, sh_f=sh_f, hip_n=hip_n, hip_f=hip_f, knee_n=kn, knee_f=kf,
                foot_n=tuple(fn), foot_f=tuple(ff), hand_n=hn, hand_f=hf, el_n=en, el_f=ef, grip=grip, d=d)


# ------------------------------------------------------------------ parts
def _spears(b, J, p):
    """Two broken spears and an arrow driven into his back long ago,
    standing up behind his far shoulder."""
    nk = J["neck"]
    for base, ang, ln, w in (((nk[0] - 14, nk[1] + 8), -112, 42, 2.8), ((nk[0] - 4, nk[1] + 4), -96, 32, 2.6)):
        a = math.radians(ang - p["fall"] * 90)
        tip = (base[0] + math.cos(a) * ln, base[1] + math.sin(a) * ln)
        b.slab(base, tip, w, w * 0.85, GRIP, ao=1)
        n = (-math.sin(a), math.cos(a))
        b.facet([(tip[0] + n[0] * 1.8, tip[1] + n[1] * 1.8), (tip[0] + math.cos(a) * 5, tip[1] + math.sin(a) * 5),
                 (tip[0] + math.cos(a) * 2, tip[1] + math.sin(a) * 2), (tip[0] - n[0] * 1.8, tip[1] - n[1] * 1.8)],
                GRIP, normal=(-0.6, -0.8), ao=0)
    a0 = (nk[0] + 10, nk[1] + 2)
    a = math.radians(-70 - p["fall"] * 90)
    a1 = (a0[0] + math.cos(a) * 15, a0[1] + math.sin(a) * 15)
    b.slab(a0, a1, 1.3, 1.3, GRIP, ao=0, sep=False)
    n = (-math.sin(a), math.cos(a))
    for s in (1, -1):
        b.facet([lerp2(a0, a1, 0.68), (a1[0] + n[0] * 3.2 * s, a1[1] + n[1] * 3.2 * s), lerp2(a0, a1, 1.06)], CAPE_F, ao=0, sep=False)


def _cape(b, J, p):
    """The cape behind him, from his shoulders to the ground, flaring out
    wide at the bottom and torn into long points; it shows either side."""
    sf, sn, hip = J["sh_f"], J["sh_n"], J["hip"]
    sway = p["cape"]
    foot_y = G - 2 if p["fall"] < 0.5 else hip[1] + 20
    left = hip[0] - 48 - max(0.0, -sway) * 16 - p["walk"] * 3
    right = hip[0] + 44 + max(0.0, sway) * 6 - max(0.0, -sway) * 10
    lift_l = max(0.0, -sway) * 18
    tears = [2, 12, 4, 0, 14, 5, 1, 10, 3, 13, 0, 7, 4, 11, 1, 8, 2]
    hem = []
    for k, tear in enumerate(tears):
        f = k / (len(tears) - 1)
        x = lerp(right, left, f)
        hem.append((x, foot_y - tear - lift_l * f * f))
    pts = [(sn[0] - 4, sn[1] - 6), (sn[0] + 10, sn[1] + 6), (right - 4, lerp(sn[1], foot_y, 0.55))] + hem + \
          [(left + 4, lerp(sf[1], foot_y, 0.5) - lift_l * 0.6), (sf[0] - 12, sf[1] + 6), (sf[0] + 4, sf[1] - 6)]
    mask = b._polym([b.P(q) for q in pts])
    # Lit in long faces: the cape hangs in folds that fan out downward.
    cx, cy = b.P((hip[0], sf[1] - 10))
    ang = np.arctan2(b.XX - cx, np.maximum(1.0, b.YY - cy))
    fold = np.floor(ang * 9.0).astype(int) % 3
    lit = np.select([fold == 0, fold == 1], [-0.2, 0.1], -0.5)
    m = b.lay(mask, lit, CAPE)
    for hx, hy, rx, ry in ((0.15, 0.8, 2.6, 3.6), (0.88, 0.72, 2.0, 2.8), (0.08, 0.58, 1.6, 2.2)):
        cxh, cyh = lerp(left, right, hx), lerp(sf[1], foot_y, hy)
        X0, Y0 = b.P((cxh, cyh))
        hole = b._polym([(X0 - b.S(rx), Y0), (X0 - b.S(rx) * 0.3, Y0 - b.S(ry)), (X0 + b.S(rx), Y0 - b.S(ry) * 0.4),
                         (X0 + b.S(rx) * 0.6, Y0 + b.S(ry)), (X0 - b.S(rx) * 0.5, Y0 + b.S(ry) * 0.8)]) & m
        b.tone[hole] = -1
        ring = hole.copy()
        ring[1:, :] |= hole[:-1, :]
        ring[:, 1:] |= hole[:, :-1]
        ring &= ~hole & (b.tone >= 0)
        b.tone[ring] = 0
    b.stain(lerp(left, right, 0.25), foot_y - 4, 22, 8, BLOOD, seed=2, ragged=0.3, shift=-1)
    b.stain(lerp(left, right, 0.88), foot_y - 4, 12, 7, BLOOD, seed=5, ragged=0.3, shift=-1)


def _leg(b, J, near):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    iron = IRON if near else IRON_F
    out = 1 if near else -1
    # The thigh: a heavy cuisse of plate over mail.
    b.slab(hp, kn, 18.0, 15.0, MAIL if near else MAIL.far(), ao=2)
    t0, t1 = lerp2(hp, kn, 0.05), lerp2(hp, kn, 0.78)
    b.slab(t0, t1, 17.0, 14.5, iron, bias=0.05)
    b.ember([lerp2(t0, t1, 0.3), (lerp2(t0, t1, 0.45)[0] + 2 * out, lerp2(t0, t1, 0.45)[1]), lerp2(t0, t1, 0.62)], EMBER, EMBER_DIM)
    # The greave: a wedge of plate, its ridge worn bright.
    b.slab(kn, (ft[0], ft[1] - 4), 15.0, 11.5, iron)
    b.tone_line(lerp2(kn, ft, 0.2), lerp2(kn, ft, 0.8), 5)
    if near:
        b.ember([lerp2(kn, ft, 0.35), (lerp2(kn, ft, 0.5)[0] - 2, lerp2(kn, ft, 0.5)[1]), lerp2(kn, ft, 0.62)], EMBER, EMBER_DIM)
    # A chiselled knee cop with a spike jutting outward.
    k = kn
    b.facet([(k[0] + 4 * out, k[1] - 4), (k[0] + 15 * out, k[1] - 2), (k[0] + 4 * out, k[1] + 3)], iron, normal=(-0.5, -1), ao=0)
    b.chisel((k[0] + 1 * out, k[1] - 1), [(k[0] - 8, k[1] - 6), (k[0] + 7, k[1] - 7), (k[0] + 9, k[1] + 1), (k[0] + 4, k[1] + 7),
                                          (k[0] - 5, k[1] + 7), (k[0] - 9, k[1])], iron)
    b.rivet((k[0] + 1, k[1] + 3))
    # A heavy sabaton, clawed.
    f = ft
    b.chisel((f[0] + 2 * out, f[1] - 4), [(f[0] - 8, f[1] - 7), (f[0] + 7, f[1] - 8), (f[0] + 12 * out + 1, f[1] - 2), (f[0] + 10 * out, f[1]),
                                          (f[0] - 9, f[1]), (f[0] - 10, f[1] - 4)], iron)
    for c in range(3):
        x = f[0] - 5 + c * 5 + (3 if near else -1)
        b.facet([(x - 1.6, f[1] - 1.5), (x + 1.2 + out, f[1] + 0.8), (x + 1.6, f[1] - 1.5)], EDGE if near else iron, normal=(0, -1), ao=0)


def _skull(b, x, y, s, p, glow=True, jaw=0.0):
    """A small skull (trophies), cut in facets."""
    out = [(x - 4.4 * s, y - 1 * s), (x - 2.6 * s, y - 4.2 * s), (x + 1.6 * s, y - 4.6 * s), (x + 4.4 * s, y - 1.8 * s),
           (x + 4 * s, y + 2.2 * s), (x - 4 * s, y + 2.2 * s)]
    b.chisel((x - 0.5 * s, y - 1.5 * s), out, BONE, bias=0.15, ao=1)
    b.facet([(x - 2.6 * s, y + 2 * s), (x + 3.2 * s, y + 2 * s), (x + 2.4 * s, y + (5 + jaw) * s), (x - 1.8 * s, y + (5 + jaw) * s)],
            BONE, normal=(0.2, 1), ao=0)
    for ex in (-1.8, 1.6):
        for dx in (0, 1 / K):
            b.tone_px((x + ex * s + dx, y + 0.4 * s), 0)
            b.tone_px((x + ex * s + dx, y + 0.4 * s + 1 / K), 0)
        if glow and p["eye"] > 0.3:
            b.glow((x + ex * s + 0.5 / K, y + 0.6 * s), SOUL_DEEP)
    b.tone_px((x + 0.1 * s, y + 2.1 * s), 0)
    for k in range(4):
        b.tone_px((x - 1.8 * s + k * 1.2 * s, y + 3.4 * s), 1)
    b.crack([(x - 1 * s, y - 4 * s), (x + 0.2 * s, y - 1.8 * s)])


def _pauldron(b, J, near, p):
    s0 = J["sh_n"] if near else J["sh_f"]
    iron = IRON if near else IRON_F
    o = 1 if near else -1
    c = (s0[0] + 2 * o, s0[1] - 4)

    def X(dx, dy):
        return (c[0] + dx * o, c[1] + dy)

    # Great spikes rising off it, swept outward.
    spikes = [(-8, -8, 30, 0.12), (0, -10, 26, 0.38), (9, -6, 19, 0.7)]
    for bx, by, h, sweep in spikes:
        base = X(bx, by)
        tip = (base[0] + h * sweep * o, base[1] - h)
        mid = lerp2(base, tip, 0.4)
        b.facet([(base[0] - 5, base[1] + 5), mid, tip], iron, normal=(-1, -0.3), ao=1)
        b.facet([(base[0] + 5, base[1] + 4), mid, tip], iron, normal=(1, 0.3), ao=0, sep=False)
    if near:
        # A lone spike further in, a skull driven down onto it.
        base, tip = X(-16, -6), X(-15, -36)
        b.facet([(base[0] - 3, base[1]), tip, (base[0] + 3, base[1])], iron, normal=(-1, -0.2), ao=1)
        _skull(b, tip[0], tip[1] + 6, 0.95, p, glow=False)
        b.streak((tip[0] - 0.5, tip[1] + 10.5), 8, BLOOD)
    # The top plate: a big angular shell over the shoulder.
    top = [X(-15, 7), X(-13, -6), X(-3, -12), X(12, -9), X(19, 1), X(17, 9), X(2, 12), X(-11, 11)]
    if o < 0:
        top = top[::-1]
    b.plate(top, iron, tone=3 if near else 2)
    b.ember([X(-6, -6), X(-2, -1), X(-4, 4)], EMBER, EMBER_DIM)
    # Two lames stepping down and out over the arm.
    for k in range(2):
        y = 10 + k * 6
        lame = [X(-6 + k * 3, y - 1), X(19 + k * 2, y - 4), X(21 + k * 2, y + 3), X(17 + k * 2, y + 6), X(-4 + k * 3, y + 5)]
        if o < 0:
            lame = lame[::-1]
        b.plate(lame, iron, tone=2 - k if near else 1)
    for q in (X(-8, 8), X(4, 10), X(14, 7)):
        b.rivet(q)
    if near:
        b.scratch(X(-6, -8), X(0, -10))
        b.dent(X(11, -2), 2.0)


def _belt(b, J, p):
    """His sword belt: square iron plates on leather, a skull for a buckle,
    and chains hanging in loops with the skulls of his court."""
    h = J["hip"]
    by = h[1] - 7
    b.slab((h[0] - 25, by + 1), (h[0] + 25, by - 1), 8.0, 8.0, GRIP, sep=False)
    for k in (-21, -14, -7, 9, 16, 23):
        b.chisel((h[0] + k - 0.5, by - 1), [(h[0] + k - 3.2, by - 4), (h[0] + k + 3.2, by - 4), (h[0] + k + 3.2, by + 3.5),
                                            (h[0] + k - 3.2, by + 3.5)], IRON, ao=1)
        b.rivet((h[0] + k, by))
    sw = math.sin(p["t"] * math.tau) * 2 * p["walk"]
    for x0, x1, sag in ((-22, -8, 13), (8, 22, 14)):
        pts = []
        for i in range(10):
            f = i / 9
            pts.append((h[0] + lerp(x0, x1, f) + sw * f, by + 3 + math.sin(f * math.pi) * sag))
        for i in range(len(pts) - 1):
            w = 2.6 if i % 2 == 0 else 1.4
            b.slab(pts[i], pts[i + 1], w, w, EDGE.far(), ao=0)
    _skull(b, h[0] + 15 + sw, by + 21, 0.9, p, jaw=0.6)
    _skull(b, h[0] - 15 + sw * 0.5, by + 20, 0.85, p, jaw=0.3)
    _skull(b, h[0] + 1, by, 1.1, p)


def _torso(b, J, p):
    h, n = J["hip"], J["neck"]
    sf, sn = J["sh_f"], J["sh_n"]
    # Faulds: two rows of plates round the hips, the far ones darker.
    for row in range(2):
        y = h[1] - 3 + row * 6
        for k in range(6):
            x = h[0] - 26 + k * 9 - row * 0.5
            nx = (k - 2.5) * 0.4
            b.plate([(x - 1, y), (x + 9.5, y - 0.4), (x + 10, y + 7.5), (x - 0.5, y + 8)], IRON, tone=2 - (1 if k < 2 else 0), bevel=1, ao=1)
    # Banded plates over the belly.
    for k in range(3):
        y0 = lerp(h[1] - 8, n[1] + 31, k / 3)
        y1 = lerp(h[1] - 8, n[1] + 31, (k + 1) / 3) - 1
        hw = 20 + k * 1.5
        b.plate([(h[0] - hw, y0 + 1), (h[0] + hw, y0), (h[0] + hw + 1, y1 + 1), (h[0] - hw - 1, y1 + 2)], IRON, tone=2, band=False, ao=1)
    # The breastplate: a great wedge, broad at the shoulders, cut in faces.
    ridge = (n[0] + 2, n[1] + 16)
    chest = [(sf[0] + 1, n[1] + 1), (n[0] - 8, n[1] - 3), (n[0] + 10, n[1] - 3), (sn[0] - 1, n[1] + 1), (sn[0] + 3, n[1] + 16),
             (n[0] + 20, n[1] + 31), (n[0] + 2, n[1] + 35), (n[0] - 17, n[1] + 31), (sf[0] - 3, n[1] + 16)]
    b.plate(chest, IRON, tone=2)
    b.plate([chest[2], chest[3], chest[4], chest[5], chest[6], (n[0] + 2, n[1] + 14)], IRON, tone=3, sep=False, ao=0)
    b.ember([(n[0] - 19, n[1] + 6), (n[0] - 15, n[1] + 12), (n[0] - 17, n[1] + 19), (n[0] - 13, n[1] + 24)], EMBER, EMBER_DIM)
    b.ember([(n[0] + 16, n[1] + 4), (n[0] + 19, n[1] + 10), (n[0] + 16, n[1] + 15)], EMBER, EMBER_DIM)
    b.ember([(n[0] + 12, n[1] + 24), (n[0] + 16, n[1] + 28)], EMBER, EMBER_DIM)
    b.scratch((n[0] - 21, n[1] + 22), (n[0] - 16, n[1] + 27))
    b.dent((n[0] + 15, n[1] + 21), 2.0)
    for k in range(4):
        b.rivet(lerp2((sf[0] + 5, n[1] + 3), (n[0] - 15, n[1] + 29), k / 3))
        b.rivet(lerp2((sn[0] - 3, n[1] + 3), (n[0] + 18, n[1] + 28), k / 3))
    _belt(b, J, p)
    # Ripped open down the middle: the hollow, a ribcage, and the grave-fire
    # burning where his heart was.
    c = (n[0] + 1, n[1] + 24)
    hole = [(c[0] - 12, c[1] - 9), (c[0] - 6, c[1] - 12), (c[0] - 1, c[1] - 9), (c[0] + 4, c[1] - 13), (c[0] + 11, c[1] - 9),
            (c[0] + 13, c[1] - 1), (c[0] + 10, c[1] + 7), (c[0] + 5, c[1] + 12), (c[0] - 2, c[1] + 10), (c[0] - 8, c[1] + 13),
            (c[0] - 12, c[1] + 5), (c[0] - 14, c[1] - 2)]
    b.facet(hole, EDGE, normal=(0.4, 0.8), up=0.4, sep=False, ao=0)
    inner = [(x + (c[0] - x) * 0.16, y + (c[1] - y) * 0.16) for x, y in hole]
    b.facet(inner, HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    core = p["core"]
    if core > 0.1:
        r = 5.5 + 3.5 * core
        b.chisel((c[0], c[1]), [(c[0] - r, c[1] + 1), (c[0] - r * 0.5, c[1] - r * 1.1), (c[0] + r * 0.5, c[1] - r),
                                (c[0] + r, c[1] + 1), (c[0], c[1] + r * 1.1)], SOUL_M, bias=0.7 * core, sep=False, ao=0, ridge=False)
    # Ribs curving round from the breastbone, lit green by the fire.
    for k in range(4):
        y = c[1] - 7 + k * 4.6
        for sgn in (-1, 1):
            a0 = (c[0] + 1 * sgn, y)
            a1 = (c[0] + 7 * sgn, y - 1.5)
            a2 = (c[0] + 11 * sgn, y + 1.5)
            b.slab(a0, a1, 2.2, 2.0, RIB, ao=0)
            b.slab(a1, a2, 2.0, 1.6, RIB, ao=0)
    b.slab((c[0], c[1] - 10), (c[0], c[1] + 9), 3.0, 2.4, RIB, ao=0)
    if core > 0:
        b.glow((c[0], c[1] - 1), SOUL_HI if core > 0.6 else SOUL, spill=34 * core, strength=0.6 * core)
        b.glow((c[0] + 1 / K, c[1] - 1), SOUL)
        b.glow((c[0], c[1] - 1 + 1 / K), SOUL)
    b.streak((c[0] + 6, c[1] + 11), 12, BLOOD, width=2)
    # A long torn tabard hanging in front between his legs.
    t0 = (h[0] + 1, h[1] - 3)
    L = 34
    pts = [(t0[0] - 8, t0[1]), (t0[0] + 8, t0[1]), (t0[0] + 10, t0[1] + L), (t0[0] + 6, t0[1] + L - 6), (t0[0] + 3, t0[1] + L + 3),
           (t0[0] - 1, t0[1] + L - 5), (t0[0] - 5, t0[1] + L + 1), (t0[0] - 10, t0[1] + L - 4)]
    b.facet(pts, CAPE, normal=(-0.2, -0.3), up=0.9, bias=-0.05)
    b.facet([(t0[0] + 2, t0[1]), (t0[0] + 8, t0[1]), (t0[0] + 10, t0[1] + L), (t0[0] + 6, t0[1] + L - 6), (t0[0] + 3, t0[1] + L + 3),
             (t0[0] + 2, t0[1] + L - 4)], CAPE, normal=(1, 0.2), up=0.6, sep=False, ao=0)
    for xx in (-4, 5):
        b.tone_line((t0[0] + xx, t0[1] + 4), (t0[0] + xx * 1.3, t0[1] + L - 6), 1)
    b.stain(t0[0], t0[1] + L - 2, 9, 4, BLOOD, seed=7, shift=-1)


def _head(b, J, p):
    h, n = J["head"], J["neck"]
    # A high iron collar standing up behind his head.
    b.plate([(h[0] - 18, h[1] + 17), (h[0] - 17, h[1] - 2), (h[0] - 9, h[1] + 4), (h[0] + 10, h[1] + 4),
             (h[0] + 18, h[1] - 3), (h[0] + 19, h[1] + 17), (h[0], h[1] + 21)], IRON_F, tone=2)
    # The skull: long, its face toward you.
    jaw = p["jaw"]
    b.chisel((h[0] + 2, h[1] - 3), [(h[0] - 9, h[1] - 9), (h[0] - 2, h[1] - 12), (h[0] + 8, h[1] - 11), (h[0] + 10, h[1] - 2),
                                    (h[0] + 9, h[1] + 5), (h[0] - 8, h[1] + 5), (h[0] - 10, h[1] - 2)], BONE, bias=0.15, up=0.7)
    # The teeth: a grille of long teeth top and bottom, the mouth black.
    top, bot = h[1] + 4, h[1] + 13 + jaw * 3
    b.facet([(h[0] - 7, top), (h[0] + 9, top), (h[0] + 8, bot + 1), (h[0] - 6, bot + 1)], HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    for k in range(7):
        x = h[0] - 6 + k * 2.2
        L = 4.2 + jaw * 1.2
        b.facet([(x, top), (x + 1.5, top), (x + 1.5, top + L - 0.6), (x + 0.75, top + L), (x, top + L - 0.6)], BONE, normal=(-0.3, -1), bias=0.2, ao=0)
        b.facet([(x + 0.2, bot), (x + 1.7, bot), (x + 1.7, bot - L * 0.55), (x + 0.2, bot - L * 0.55)], BONE, normal=(-0.3, -1), bias=0.0, ao=0)
    b.chisel((h[0] + 1, bot + 2), [(h[0] - 7, bot), (h[0] + 9, bot), (h[0] + 8, bot + 3.5), (h[0] - 6, bot + 3.5)], BONE, bias=-0.2, ridge=False)
    if jaw > 0.6:
        b.slab((h[0] + 5, bot + 3.5), (h[0] + 5.3, bot + 3.5 + 5 * jaw), 1.2, 1.0, BLOOD, ao=0, sep=False)
    # The near socket, huge; the nose a black notch.
    b.facet([(h[0] + 0.5, h[1] - 6), (h[0] + 7, h[1] - 7), (h[0] + 8, h[1] - 1.5), (h[0] + 5, h[1] + 1), (h[0] + 1, h[1])],
            HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    b.facet([(h[0] - 1, h[1] + 0.5), (h[0] + 1.5, h[1] + 0.5), (h[0] + 0.2, h[1] + 3.5)], HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    b.crack([(h[0] + 3, h[1] - 11), (h[0] + 4, h[1] - 7)])
    # The helm: a dark shell over the crown of the skull and down its far
    # side, torn away from the near half of the face.
    helm = [(h[0] - 12, h[1] + 12), (h[0] - 14, h[1] - 4), (h[0] - 10, h[1] - 13), (h[0] - 1, h[1] - 16), (h[0] + 9, h[1] - 15),
            (h[0] + 13, h[1] - 10), (h[0] + 12, h[1] - 7), (h[0] + 6, h[1] - 10), (h[0] + 2, h[1] - 8), (h[0] - 1, h[1] - 9),
            (h[0] - 3, h[1] - 4), (h[0] - 2, h[1] + 1), (h[0] - 5, h[1] + 5), (h[0] - 6, h[1] + 12)]
    b.plate(helm, IRON, tone=2)
    b.tone_path([(h[0] - 12, h[1] - 6), (h[0] - 9, h[1] - 12), (h[0] - 1, h[1] - 15)], 5)
    b.ember([(h[0] - 10, h[1] + 1), (h[0] - 8, h[1] + 5), (h[0] - 10, h[1] + 9)], EMBER, EMBER_DIM)
    for q in ((h[0] - 11, h[1] - 3), (h[0] - 9, h[1] + 8)):
        b.rivet(q)
    e = p["eye"]
    if e > 0.05:
        ex, ey = h[0] + 4, h[1] - 3.5
        b.glow((ex, ey), SOUL_HI if e > 0.5 else SOUL_DEEP, spill=20 * e, strength=0.55 * e)
        ring = ((1, 0, SOUL_HI), (0, 1, SOUL_HI), (1, 1, SOUL_HI), (-1, 0, SOUL), (2, 0, SOUL), (0, -1, SOUL), (1, -1, SOUL),
                (-1, 1, SOUL), (2, 1, SOUL), (0, 2, SOUL), (1, 2, SOUL), (-1, -1, SOUL_DEEP), (2, -1, SOUL_DEEP), (-1, 2, SOUL_DEEP),
                (2, 2, SOUL_DEEP))
        for dx, dy, col in ring:
            b.glow((ex + dx / K, ey + dy / K), col if e > 0.5 else SOUL_DEEP)
    # A gorget plate under his jaw, between the skull and the hollow.
    gy = h[1] + 17 + jaw * 3
    b.plate([(h[0] - 12, gy - 1), (h[0] + 12, gy - 2), (h[0] + 10, gy + 4), (h[0] - 10, gy + 5)], IRON_F, tone=2, bevel=1)
    # The crown: a gold band and five spikes.
    band = h[1] - 16
    for dx, tall in ((-10, 9), (-5, 13), (0, 16), (5, 13), (10, 9)):
        x = h[0] + dx
        tip = (x, band - tall)
        b.facet([(x - 2.6, band + 1), tip, (x + 0.1, band + 1)], GOLD, normal=(-1, -0.3), bias=0.15)
        b.facet([(x + 0.1, band + 1), tip, (x + 2.6, band + 1)], GOLD, normal=(1, 0.2), sep=False, ao=0)
    b.facet([(h[0] - 13, band - 1.5), (h[0] + 13, band - 1.5), (h[0] + 12, band + 4), (h[0] - 12, band + 4)], GOLD, normal=(0, -0.4), up=0.8)
    b.tone_line((h[0] - 12, band - 1), (h[0] + 12, band - 1), 5)
    b.tone_line((h[0] - 12, band + 3.5), (h[0] + 12, band + 3.5), 1)


def _arm(b, J, near, p, part="all"):
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    iron = IRON if near else IRON_F
    mail = MAIL if near else MAIL.far()
    out = 1 if near else -1
    if part in ("all", "upper"):
        b.slab(sh, el, 16.0, 13.0, mail)
        for f in (0.35, 0.7):
            q = lerp2(sh, el, f)
            b.tone_line((q[0] - 5, q[1] + 1), (q[0] + 5, q[1] - 1), 1)
    if part == "upper":
        return
    # The vambrace, flaring to a cuff, and its elbow cop with a spike
    # pointing back.
    b.slab(el, hd, 12.0, 16.0, iron)
    ax, ay = el[0] - sh[0], el[1] - sh[1]
    la = max(1e-3, math.hypot(ax, ay))
    bx, by = el[0] - hd[0], el[1] - hd[1]
    lb = max(1e-3, math.hypot(bx, by))
    spike = (el[0] + (ax / la + bx / lb) * 8, el[1] + (ay / la + by / lb) * 8)
    b.facet([(el[0] - 3.5, el[1] - 2.5), spike, (el[0] + 3.5, el[1] + 2.5)], iron, normal=(-0.6, -0.8), ao=0)
    b.chisel(el, [(el[0] - 6, el[1] - 4), (el[0] + 1, el[1] - 7), (el[0] + 7, el[1] - 2), (el[0] + 5, el[1] + 5), (el[0] - 2, el[1] + 6),
                  (el[0] - 7, el[1] + 2)], iron)
    b.rivet(el)
    cuff = lerp2(el, hd, 0.7)
    b.tone_line((cuff[0] - 7, cuff[1] - 1), (cuff[0] + 7, cuff[1] - 3), 4)
    b.tone_line((cuff[0] - 7, cuff[1]), (cuff[0] + 7, cuff[1] - 2), 1)
    # The clawed gauntlet: a squared fist.
    f = hd
    b.chisel((f[0] - 1, f[1] - 2), [(f[0] - 7, f[1] - 5), (f[0] + 2, f[1] - 8), (f[0] + 8, f[1] - 4), (f[0] + 8, f[1] + 4), (f[0] + 1, f[1] + 7),
                                    (f[0] - 7, f[1] + 4)], iron, bias=0.05)
    for k in range(4):
        b.tone_px((f[0] - 4 + k * 3, f[1] - 4), 5)
        b.tone_px((f[0] - 4 + k * 3, f[1] - 3), 1)
    if not near and not p["two"]:
        for k in range(3):
            base = (f[0] - 3 + k * 3.5, f[1] + 5)
            b.facet([(base[0] - 1.4, base[1]), (base[0] + 0.8 * out, base[1] + 8 + k % 2), (base[0] + 1.4, base[1])], EDGE.far(),
                    normal=(-1, 0), ao=0)
    if near:
        b.dent((cuff[0] + 2, cuff[1] + 3), 1.8)
        b.streak((cuff[0] - 2, cuff[1] + 3), 6, RUST)


def _sword(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = BLADE_LEN
    # A cleaver: broad, wider toward the end, a clipped point; the back
    # notched, the edge chipped all along. Two faces either side of the
    # spine, the bevel a third.
    back = [at(9, 8), at(L * 0.3, 8.4), at(L * 0.34, 6.8), at(L * 0.38, 8.6), at(L * 0.7, 9.6), at(L * 0.74, 8.0),
            at(L * 0.78, 9.8), at(L * 0.9, 9.6), at(L + 4, 3.0)]
    edge = [at(L + 7, -4.5), at(L * 0.92, -10.5), at(L * 0.84, -10.0), at(L * 0.8, -8.0), at(L * 0.77, -10.2), at(L * 0.6, -9.6),
            at(L * 0.55, -7.6), at(L * 0.5, -9.4), at(L * 0.3, -8.8), at(L * 0.26, -6.8), at(L * 0.22, -8.8), at(9, -8)]
    spine = [at(9, 0), at(L + 5, 0)]
    b.facet(back + edge, BLADE, normal=n, up=0.55)
    b.facet(back + [spine[1], spine[0]], BLADE, normal=(-n[0], -n[1]), up=0.55, sep=False, ao=0)
    b.facet([at(L * 0.2, -6.2), at(L * 0.9, -7.4), at(L + 5, -4.0)] + edge[1:-1] + [at(L * 0.2, -8.2)], BLADE,
            normal=(-n[0], -n[1]), up=0.2, bias=0.45, sep=False, ao=0)
    b.tone_line(at(10, -6.0), at(L * 0.9, -7.2), 1)
    # The fuller, its runes burning.
    b.tone_line(at(12, 1.8), at(L * 0.82, 2.4), 0)
    b.tone_line(at(12, 3.6), at(L * 0.82, 4.4), 5)
    for k in range(6):
        b.glow(at(17 + k * 9.5, 1.8), SOUL if k % 2 == 0 else SOUL_DEEP)
    b.glow(at(17 + 2 * 9.5, 1.8), SOUL_HI, spill=8, strength=0.35)
    q = at(L * 0.62, 1.5)
    for dx in range(-3, 4):
        b.glow(at(L * 0.62 + dx / K, 1.5), SOUL_HI if dx == 0 else SOUL)
    for dy in range(-3, 4):
        b.glow((q[0] + n[0] * dy / K, q[1] + n[1] * dy / K), SOUL_HI if dy == 0 else SOUL)
    b.glow(q, SOUL_HI, spill=7, strength=0.4)
    for s in range(3):
        q = at(L * (0.5 + s * 0.16), -7.5)
        b.stain(q[0], q[1], 7, 3.6, BLOOD, seed=s * 3 + 1)
    b.scratch(at(L * 0.4, 5), at(L * 0.46, 3))
    # A heavy spiked crossguard with a skull at its heart.
    b.facet([at(5, 14), at(1, 18), at(8.5, 15), at(9.5, -15), at(1, -18), at(5, -14), at(6, 0)], IRON, normal=(-0.6, -0.8), up=0.5)
    b.tone_line(at(6, 13), at(7.5, -13), 5)
    _skull(b, *at(7, 0), 0.7, p)
    # The grip wrapped in leather, a spiked pommel.
    b.slab(at(-14, 0), at(4, 0), 5.5, 5.5, GRIP)
    for k in range(5):
        b.tone_line(at(-12 + k * 3.4, -2.5), at(-10.5 + k * 3.4, 2.5), 1)
    b.chisel(at(-16, 0), [at(-12, -3.5), at(-16, -5), at(-20, -3.5), at(-20, 3.5), at(-16, 5), at(-12, 3.5)], IRON)
    for sp in ((-23, 0), (-17, 7), (-17, -7)):
        b.facet([at(-16, sp[1] * 0.4 - 1.5), at(sp[0], sp[1]), at(-16, sp[1] * 0.4 + 1.5)], IRON, normal=(-0.6, -0.8), ao=0)


def _smear(b, J, p):
    """The arc a great swing leaves: a green crescent sweeping round low in
    front of him, sparks flying off its edge."""
    a0, a1, r0, r1 = p["smear"]
    c = (J["hip"][0] + 4, J["hip"][1] - 4)
    n = 26
    outer, inner = [], []
    for k in range(n + 1):
        t = k / n
        a = math.radians(lerp(a0, a1, t))
        w = (r1 - r0) * 0.55 * (0.08 + 0.92 * math.sin(t * math.pi * 0.85 + 0.15) ** 0.7)
        outer.append((c[0] + math.cos(a) * r1, c[1] + math.sin(a) * r1 * 0.42))
        inner.append((c[0] + math.cos(a) * (r1 - w), c[1] + math.sin(a) * (r1 - w) * 0.42))
    pts = [(x, min(y, G - 1)) for x, y in outer + inner[::-1]]
    b.facet(pts, SMEAR, normal=(-0.5, -0.8), up=0.3, bias=-0.3, sep=False, ao=0)
    mid = [lerp2(o, i, 0.45) for o, i in zip(outer, inner)]
    b.facet(outer[n // 4:] + mid[n // 4:][::-1], SMEAR, normal=(-0.5, -0.8), up=0.3, bias=0.2, sep=False, ao=0)
    b.tone_path(outer[n // 3:], 6)
    for k in range(9):
        t = 0.2 + k * 0.09
        a = math.radians(lerp(a0, a1, t))
        r = r1 + 3 + (k % 3) * 3
        q = (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r * 0.42 - (k % 2) * 2)
        b.px(q, SOUL if k % 2 else SOUL_HI)
        if k % 3 == 0:
            b.px((q[0] + 1 / K, q[1]), SOUL_DEEP)


def _flame(b, J, p):
    """Grave-fire roaring up from the raised clawed hand, sparks round it."""
    hd = J["hand_f"]
    k = p["flame"]
    base_y = hd[1] - 5
    for i, (dx, hh, w) in enumerate(((-5, 14, 4.5), (0, 26, 6.5), (5, 16, 4.5), (-2, 19, 3.5), (3, 11, 3.0))):
        tip = (hd[0] + dx + 1.5, base_y - hh * (0.55 + 0.45 * k))
        b.facet([(hd[0] + dx - w, base_y + 2), (tip[0] - w * 0.4, lerp(base_y, tip[1], 0.55)), tip, (hd[0] + dx + 0.5, base_y + 2)],
                SOUL_M, normal=(-1, -0.4), bias=0.55 - i * 0.12, sep=False, ao=0)
        b.facet([(hd[0] + dx + 0.5, base_y + 2), tip, (tip[0] + w * 0.3, lerp(base_y, tip[1], 0.5)), (hd[0] + dx + w, base_y + 2)],
                SOUL_M, normal=(1, 0), bias=0.35 - i * 0.12, sep=False, ao=0)
    b.glow((hd[0] + 1, base_y - 8 * k), SOUL_HI, spill=28 * k, strength=0.55)
    for i in range(10):
        ph = (p["t"] + i * 0.23) % 1.0
        q = (hd[0] - 10 + (i * 7) % 22 + math.sin(i * 2.1) * 2, base_y - 6 - ph * 34 * k - (i % 3) * 3)
        b.px(q, SOUL_HI if i % 3 == 0 else SOUL)
        if i % 4 == 0:
            b.px((q[0], q[1] - 1 / K), SOUL_DEEP)
            b.px((q[0], q[1] + 1 / K), SOUL_DEEP)


def _dust(b, p, J):
    k = p["dust"]
    g = J["grip"]
    x0 = g[0] + J["d"][0] * BLADE_LEN * 0.9
    for i in range(16):
        x = x0 + (i - 8) * 5.5 * (0.6 + k)
        y = G - 2 - abs(math.sin(i * 1.7)) * 9 * k
        b.px((x, y), (170, 156, 136, 255) if i % 2 else (118, 106, 92, 255))
        if i % 3 == 0:
            b.px((x + 0.6, y - 0.6), (204, 192, 172, 255))


def _motes(b, J, p):
    """Grave-light rising off him like embers."""
    nk = J["neck"]
    for i in range(8):
        ph = (p["t"] + i * 0.37) % 1.0
        x = nk[0] - 26 + (i * 13) % 52 + math.sin(ph * 6 + i) * 2
        y = nk[1] + 30 - ph * 64
        b.px((x, y), SOUL if (i + int(ph * 4)) % 3 else SOUL_DEEP)


def draw(p):
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (SOUL_DEEP, 0.3)
    L = skeleton(p)
    a = -p["fall"] * math.pi / 2
    piv = (L["hip"][0], G)
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = -p["fall"] * 30, -p["fall"] * 8

    def T(q):
        x, y = q[0] - piv[0], q[1] - piv[1]
        return (piv[0] + x * ca + y * sa + dx, piv[1] - x * sa + y * ca + dy)

    J = {k: (T(v) if isinstance(v, tuple) and k != "d" else v) for k, v in L.items()}
    if p["fall"]:
        ang = math.atan2(L["d"][1], L["d"][0]) - a
        J["d"] = (math.cos(ang), math.sin(ang))
    b.shadow(J["hip"][0] + p["fall"] * 24, 44 + p["fall"] * 20, ry=7, alpha=80)
    _cape(b, J, p)
    _spears(b, J, p)
    _leg(b, J, False)
    _arm(b, J, False, p, "upper" if p["two"] else "all")
    _pauldron(b, J, False, p)
    if p["sword_behind"]:
        _sword(b, J, p)
    _leg(b, J, True)
    _torso(b, J, p)
    if p["two"]:
        _arm(b, J, False, p, "lower")
    _arm(b, J, True, p, "upper")
    _pauldron(b, J, True, p)
    _head(b, J, p)
    if p["smear"]:
        _smear(b, J, p)
    if not p["sword_behind"]:
        _sword(b, J, p)
    _arm(b, J, True, p, "lower")
    if p["flame"]:
        _flame(b, J, p)
    if p["dust"]:
        _dust(b, p, J)
    if p["motes"]:
        _motes(b, J, p)
    return b.finish()


# ------------------------------------------------------------------ poses
def _anims():
    a = {}
    a["idle"] = [pose(by=bb, cape=c, eye=e, jaw=j, t=k / 4, motes=1.0, core=0.85 + 0.15 * (k % 2))
                 for k, (bb, c, e, j) in enumerate(((0, 0, 1, 0.4), (0.8, 0.3, 1, 0.5), (1.4, 0.5, 0.9, 0.6), (0.8, 0.2, 1, 0.5)))]
    a["walk"] = []
    for k in range(8):
        s = math.sin(k / 8 * math.tau)
        bob = -2.4 * abs(s)
        a["walk"].append(pose(t=k / 8, walk=1.0, by=bob, lean=4.0, cape=0.6 + 0.3 * s, sword=34 + bob,
                              grip=(8.0, 36.0 + bob * 0.5), far_hand=(-3 + 5 * s, 38), motes=1.0))
    # The usual blow: hauled up over his shoulder, then chopped down in front.
    a["windup"] = [pose(two=True, lean=2 - k * 0.6, crouch=k * 0.6, grip=lerp2((6, 30), (-12, -16), (k / 5) ** 0.7),
                        sword=lerp(40, -125, (k / 5) ** 0.6), sword_behind=k >= 3, head=-0.4 * k, jaw=0.4 + k * 0.12) for k in range(6)]
    a["lunge"] = [pose(two=True, lean=4, grip=(-4, -14), sword=-70, jaw=1.0),
                  pose(two=True, lean=7, crouch=3, grip=(-2, 4), sword=-26, jaw=1.3, smear=(-120, -20, 48, 78)),
                  pose(two=True, lean=8, crouch=5, grip=(6, 26), sword=44, jaw=1.3, smear=(-90, 30, 52, 86), dust=0.6),
                  pose(two=True, lean=8, crouch=5, grip=(4, 27), sword=48, jaw=1.0, dust=1.0),
                  pose(two=True, lean=6, crouch=3, grip=(6, 30), sword=44, dust=0.5),
                  pose(lean=3, crouch=1, grip=(8, 34), sword=36)]
    a["hurt"] = [pose(lean=-5, bx=-3, head=-2, jaw=1.2, eye=0.5, cape=-0.5), pose(lean=-3, bx=-2, head=-1, jaw=0.8), pose(lean=0, bx=-1)]
    a["death"] = [pose(lean=-5, head=-2, jaw=1.4, eye=0.7, cape=-0.4),
                  pose(kneel=0.4, lean=4, grip=(4, 36), sword=88, planted=True, head=1, eye=0.6, core=0.8, jaw=1),
                  pose(kneel=1.0, lean=6, grip=(2, 32), sword=88, planted=True, head=2.5, eye=0.4, core=0.6, jaw=1.2),
                  pose(kneel=1.0, lean=8, grip=(2, 34), sword=88, planted=True, head=3.5, eye=0.2, core=0.3, jaw=1.2),
                  pose(kneel=0.7, lean=8, fall=0.3, grip=(4, 36), sword=70, head=3.5, eye=0.0, core=0.15, jaw=1.2),
                  pose(kneel=0.35, lean=8, fall=0.65, grip=(4, 38), sword=50, head=3.5, eye=0.0, core=0.0, jaw=1.2),
                  pose(kneel=0.1, lean=8, fall=0.92, grip=(4, 38), sword=30, head=3.5, eye=0.0, core=0.0, jaw=1.2, by=1),
                  pose(kneel=0.0, lean=8, fall=1.0, grip=(4, 38), sword=24, head=3.5, eye=0.0, core=0.0, jaw=1.2, by=2)]
    # Knelt over his planted sword, both hands on the pommel, dark; the
    # grave-fire wakes in his eye and his chest, he rises, hauls the sword
    # up and roars, his clawed hand raised in fire.
    kneel = dict(planted=True, grip=(-20, 12), sword=90.0, two=True)
    a["intro"] = [pose(kneel=1.0, lean=6, head=3.5, eye=0.0, core=0.15, jaw=0.3, **kneel),
                  pose(kneel=1.0, lean=6, head=3.5, eye=0.35, core=0.5, jaw=0.3, **kneel),
                  pose(kneel=1.0, lean=5, head=2, eye=1.0, core=1.0, jaw=0.6, **kneel),
                  pose(kneel=0.55, lean=3, head=1, eye=1.0, core=1.0, jaw=0.8, **kneel),
                  pose(kneel=0.1, lean=1, head=0, eye=1.0, grip=(-8, 16), sword=70.0, two=True, jaw=1.0),
                  pose(lean=-2, head=-2, jaw=1.6, grip=(-2, 28), sword=-30.0, far_hand=(-6, -20), motes=1.0),
                  pose(lean=-3, head=-3, jaw=2.0, grip=(-4, 26), sword=-38.0, far_hand=(-6, -36), flame=0.6, motes=1.0, t=0.3),
                  pose(lean=-3, head=-3, jaw=2.0, grip=(-4, 26), sword=-40.0, far_hand=(-6, -42), flame=1.0, motes=1.0, t=0.6)]
    # Cleave: drawn back across his body to the far side, then swept round
    # through the front to the near side.
    a["cleave_windup"] = [pose(two=True, lean=2 - k * 0.8, crouch=k * 1.2, stance=k * 0.8, grip=lerp2((6, 30), (-40, 24), k / 5),
                               sword=lerp(40, 192, k / 5), head=-0.3 * k, cape=0.15 * k, jaw=0.4 + k * 0.15, sword_behind=k >= 2)
                          for k in range(6)]
    # The sweep: low and wide, his feet spread, the sword level at his
    # waist as it comes round, the cape thrown out behind.
    a["cleave"] = [pose(two=True, lean=3, crouch=7, stance=5, grip=(-30, 30), sword=150, jaw=1.2, cape=-0.4, smear=(200, 150, 62, 80)),
                   pose(two=True, lean=5, crouch=8, stance=6, grip=(-22, 34), sword=70, jaw=1.5, cape=-0.8, smear=(200, 70, 64, 86)),
                   pose(two=True, lean=6, crouch=8, stance=6, grip=(-18, 32), sword=-6, jaw=1.5, cape=-1.2, smear=(200, -15, 66, 92)),
                   pose(two=True, lean=6, crouch=7, stance=6, grip=(-16, 30), sword=-12, jaw=1.1, cape=-1.0),
                   pose(two=True, lean=4, crouch=4, stance=3, grip=(-4, 30), sword=14, cape=-0.5),
                   pose(lean=3, crouch=1, grip=(6, 36), sword=36)]
    # Slam: raised high in both hands, brought down onto the ground.
    a["slam_windup"] = [pose(two=True, lean=2 - k * 0.8, crouch=-k * 0.3, grip=lerp2((6, 30), (-14, -26), (k / 5) ** 0.7), sword=lerp(40, -100, (k / 5) ** 0.6),
                             head=-0.6 * k, cape=-0.15 * k, sword_behind=k >= 3, jaw=0.4 + k * 0.18) for k in range(6)]
    a["slam"] = [pose(two=True, lean=4, grip=(-8, -18), sword=-62, jaw=1.4, smear=(-130, -50, 58, 100)),
                 pose(two=True, lean=8, crouch=4, grip=(-4, 4), sword=-28, jaw=1.8, smear=(-110, -5, 58, 92)),
                 pose(two=True, lean=10, crouch=8, grip=(4, 26), sword=56, jaw=1.8, dust=0.7),
                 pose(two=True, lean=10, crouch=8, grip=(4, 27), sword=57, jaw=1.6, dust=1.2),
                 pose(two=True, lean=8, crouch=6, grip=(4, 28), sword=58, jaw=0.9, dust=0.8),
                 pose(two=True, lean=5, crouch=3, grip=(6, 31), sword=48)]
    # Cast: the sword hefted up over his shoulder, his clawed hand raised
    # in roaring grave-fire.
    rest = dict(grip=(-4, 26), sword=-38.0)
    a["cast_windup"] = [pose(lean=3 - k, grip=lerp2((6, 36), rest["grip"], (k / 3) ** 0.6), sword=lerp(36, -38, (k / 3) ** 0.5),
                             far_hand=lerp2((-3, 40), (-6, -40), k / 3), flame=0.25 * k, jaw=0.5 + k * 0.3) for k in range(4)]
    a["cast"] = [pose(lean=0 - k * 0.3, head=-1 - k * 0.3, jaw=1.4 + 0.1 * k, far_hand=(-6, -42), flame=0.65 + 0.07 * k, core=1.0,
                      motes=1.0, t=k / 6, **rest) for k in range(6)]
    # Charge: shoulder down, the sword trailing low behind.
    a["charge_windup"] = [pose(lean=2 + k * 2.5, crouch=k * 1.5, grip=lerp2((8, 34), (-30, 30), k / 3), sword=lerp(34, 168, k / 3),
                               far_hand=(8, 28), stance=k, head=0.5 * k, jaw=0.6 + k * 0.2, sword_behind=k >= 2) for k in range(4)]
    a["charge"] = [pose(t=k / 6, walk=1.4, lean=12, crouch=4, by=-2.4 * abs(math.sin(k / 6 * math.tau)), grip=(-30, 30), sword=170,
                        far_hand=(14, 22), head=2, cape=1.0, jaw=1.3, motes=1.0, sword_behind=True) for k in range(6)]
    return a


ANIMS = _anims()
