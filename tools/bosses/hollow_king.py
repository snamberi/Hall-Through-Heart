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

IRON = mat("9497a2", "555862", "272930")
IRON_F = IRON.far(1)
DARK = mat("74767f", "3e4048", "1c1d22")
DARK_F = DARK.far(1)
EDGE = mat("c8cad4", "888a98", "46485a")
RUST = mat("b0683c", "7a3e24", "442018")
GOLD = mat("e4c068", "a88038", "5e4018")
CAPE = mat("a83430", "681c24", "340c16")
CAPE_F = CAPE.far(1)
BONE = mat("f6ecd2", "c8b894", "7e6e54")
BLADE = mat("c6cad4", "7c808c", "3a3d48")
BLOOD = mat("8e201c", "581016", "2c060a")
GRIP = mat("7a5640", "4a3226", "261a14")
HOLLOW = mat("1c2626", "121a1c", "0a0e10")
SOUL_M = mat("d4ffdc", "56e894", "17985e")
HEART = mat("bcffd0", "3ed880", "0f7a4a")
SMEAR = mat("e6fff0", "9cf0c4", "48b888")
SOUL = (130, 255, 176, 255)
SOUL_HI = (236, 255, 226, 255)
SOUL_DEEP = (40, 180, 110, 255)
EMBER = (240, 132, 52, 255)
EMBER_DIM = (168, 74, 34, 255)

# Proportions (design units, scaled by K): legs half his height, a short
# chest, the skull sunk between the pauldrons.
THIGH, SHIN = 32.0, 31.0
TORSO = 31.0
UPPER, FORE = 21.0, 21.0
BLADE_LEN = 86.0
HIP_UP = 61.0


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=2.0, crouch=0.0, kneel=0.0, t=0.0, walk=0.0, stance=0.0,
             grip=(8.0, 36.0), sword=40.0, two=False, far_hand=(-3.0, 40.0), head=0.0, jaw=0.4, eye=1.0,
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
    hip = (CX + p["bx"], G - HIP_UP * (1 - kneel * 0.46) + p["by"] + p["crouch"])
    neck = (hip[0] + p["lean"] * 0.7, hip[1] - TORSO + p["crouch"] * 0.3 + abs(p["lean"]) * 0.15)
    head = (neck[0] + 1 + p["head"] * 0.8 + p["lean"] * 0.2, neck[1] - 15 + p["head"] * 1.5)
    sh_n = (neck[0] + 27, neck[1] + 3)
    sh_f = (neck[0] - 27, neck[1] + 2)
    ph = p["t"] * math.tau
    stride = 11.0 * p["walk"]
    fn = [hip[0] + 21 + p["stance"] + math.sin(ph) * stride * 0.6, G]
    ff = [hip[0] - 21 - p["stance"] * 0.8 - math.sin(ph) * stride * 0.6, G - 1]
    fn[1] -= max(0.0, math.cos(ph)) * 8.0 * p["walk"]
    ff[1] -= max(0.0, -math.cos(ph)) * 8.0 * p["walk"]
    hip_n = (hip[0] + 12, hip[1] + 2)
    hip_f = (hip[0] - 12, hip[1] + 1)
    kn = joint(hip_n, fn, THIGH, SHIN, 1)
    kf = joint(hip_f, ff, THIGH, SHIN, -1)
    if kneel:
        kn = lerp2(kn, (hip_n[0] + 12, hip_n[1] + 10), kneel)
        fn = list(lerp2(fn, (kn[0] + 3, G), kneel))
        kf = lerp2(kf, (hip_f[0] - 5, G - 3), kneel)
        ff = list(lerp2(ff, (hip_f[0] - 12, G - 1), kneel))
    grip = (sh_n[0] + p["grip"][0], sh_n[1] + p["grip"][1])
    a = math.radians(p["sword"])
    d = (math.cos(a), math.sin(a))
    hn = grip
    hf = (grip[0] - d[0] * 11, grip[1] - d[1] * 11) if p["two"] else (sh_f[0] + p["far_hand"][0], sh_f[1] + p["far_hand"][1])
    en = joint(sh_n, hn, UPPER, FORE, 1)
    ef = joint(sh_f, hf, UPPER, FORE, -1)
    return dict(hip=hip, neck=neck, head=head, sh_n=sh_n, sh_f=sh_f, hip_n=hip_n, hip_f=hip_f, knee_n=kn, knee_f=kf,
                foot_n=tuple(fn), foot_f=tuple(ff), hand_n=hn, hand_f=hf, el_n=en, el_f=ef, grip=grip, d=d)


# ------------------------------------------------------------------ parts
def _cone(b, base, tip, w, m, o=1):
    """A spike: two flat faces, the lit one toward the upper left."""
    dx, dy = tip[0] - base[0], tip[1] - base[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    left, right = (base[0] + nx, base[1] + ny), (base[0] - nx, base[1] - ny)
    mid = lerp2(base, tip, 0.12)
    b.facet([left, tip, mid], m, normal=(-1, -0.4), ao=1)
    b.facet([mid, tip, right], m, normal=(1, 0.4), ao=0, sep=False)


def _spears(b, J, p):
    """Broken spears and an arrow driven into his back, standing up behind
    his far shoulder; behind the near one, a pike with a skull on it."""
    sf, sn = J["sh_f"], J["sh_n"]
    turn = -p["fall"] * 90
    for base, ang, ln, w in (((sf[0] + 10, sf[1] - 2), -103, 52, 3.0), ((sf[0] + 3, sf[1] + 1), -117, 44, 2.8)):
        a = math.radians(ang + turn)
        tip = (base[0] + math.cos(a) * ln, base[1] + math.sin(a) * ln)
        b.slab(base, tip, w, w * 0.85, GRIP, ao=1)
        head_end = (tip[0] + math.cos(a) * 8, tip[1] + math.sin(a) * 8)
        _cone(b, tip, head_end, 5.0, EDGE.far())
    a0 = (sf[0] + 18, sf[1] - 4)
    a = math.radians(-80 + turn)
    a1 = (a0[0] + math.cos(a) * 24, a0[1] + math.sin(a) * 24)
    b.slab(a0, a1, 1.6, 1.6, GRIP, ao=0, sep=False)
    n = (-math.sin(a), math.cos(a))
    for s in (1, -1):
        b.facet([lerp2(a0, a1, 0.72), (a1[0] + n[0] * 3.4 * s, a1[1] + n[1] * 3.4 * s), lerp2(a0, a1, 1.04)], CAPE_F, ao=0, sep=False)
    # The pike, and the skull rammed down on it.
    base = (sn[0] - 10, sn[1] + 2)
    a = math.radians(-87 + turn)
    tip = (base[0] + math.cos(a) * 46, base[1] + math.sin(a) * 46)
    b.slab(base, tip, 2.4, 2.0, DARK_F, ao=1)
    _cone(b, tip, (tip[0] + math.cos(a) * 6, tip[1] + math.sin(a) * 6), 3.6, DARK)
    _skull(b, tip[0], tip[1] + 7, 1.15, p, glow=False, jaw=0.4)
    b.streak((tip[0] + 0.5, tip[1] + 12.5), 9, BLOOD)


def _cape(b, J, p):
    """The cape behind him, from his shoulders to the ground, flaring out
    wide at the bottom and torn into long points; it shows either side."""
    sf, sn, hip = J["sh_f"], J["sh_n"], J["hip"]
    sway = p["cape"]
    foot_y = G - 2 if p["fall"] < 0.5 else hip[1] + 22
    left = hip[0] - 54 - max(0.0, -sway) * 18 - p["walk"] * 3
    right = hip[0] + 50 + max(0.0, sway) * 6 - max(0.0, -sway) * 10
    lift_l = max(0.0, -sway) * 20
    tears = [2, 13, 4, 0, 15, 5, 1, 11, 3, 14, 0, 8, 4, 12, 1, 9, 2]
    hem = []
    for k, tear in enumerate(tears):
        f = k / (len(tears) - 1)
        x = lerp(right, left, f)
        hem.append((x, foot_y - tear - lift_l * f * f))
    pts = [(sn[0] - 6, sn[1] - 6), (sn[0] + 10, sn[1] + 6), (right - 4, lerp(sn[1], foot_y, 0.55))] + hem + \
          [(left + 4, lerp(sf[1], foot_y, 0.5) - lift_l * 0.6), (sf[0] - 12, sf[1] + 6), (sf[0] + 6, sf[1] - 6)]
    mask = b._polym([b.P(q) for q in pts])
    cx, cy = b.P((hip[0], sf[1] - 10))
    ang = np.arctan2(b.XX - cx, np.maximum(1.0, b.YY - cy))
    fold = np.floor(ang * 9.0).astype(int) % 3
    lit = np.select([fold == 0, fold == 1], [-0.1, 0.2], -0.45)
    m = b.lay(mask, lit, CAPE)
    for hx, hy, rx, ry in ((0.12, 0.8, 2.8, 3.8), (0.9, 0.72, 2.2, 3.0), (0.06, 0.6, 1.8, 2.4)):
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
    b.stain(lerp(left, right, 0.22), foot_y - 4, 22, 8, BLOOD, seed=2, ragged=0.3, shift=-1)
    b.stain(lerp(left, right, 0.9), foot_y - 4, 12, 7, BLOOD, seed=5, ragged=0.3, shift=-1)


def _leg(b, J, near):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    iron = IRON if near else IRON_F
    dark = DARK if near else DARK_F
    out = 1 if near else -1
    # The thigh: one heavy plate, banded, cracked through to the fire.
    b.slab(hp, kn, 20.0, 16.0, iron, bias=0.05)
    q0, q1 = lerp2(hp, kn, 0.42), lerp2(hp, kn, 0.48)
    b.tone_line((q0[0] - 8, q0[1]), (q0[0] + 8, q0[1] - 1), 1)
    b.tone_line((q1[0] - 8, q1[1]), (q1[0] + 8, q1[1] - 1), 4)
    b.ember([lerp2(hp, kn, 0.6), (lerp2(hp, kn, 0.7)[0] + 2 * out, lerp2(hp, kn, 0.7)[1]), lerp2(hp, kn, 0.82)], EMBER, EMBER_DIM)
    # The greave, its ridge worn bright.
    b.slab(kn, (ft[0], ft[1] - 5), 16.0, 12.0, iron)
    b.tone_line(lerp2(kn, ft, 0.22), lerp2(kn, ft, 0.78), 5)
    if near:
        b.ember([lerp2(kn, ft, 0.4), (lerp2(kn, ft, 0.52)[0] - 2, lerp2(kn, ft, 0.52)[1]), lerp2(kn, ft, 0.64)], EMBER, EMBER_DIM)
    # The knee cop: a bright plate with a spike jutting out.
    k = kn
    _cone(b, (k[0] + 5 * out, k[1] - 1), (k[0] + 15 * out, k[1] - 4), 5.0, dark)
    b.plate([(k[0] - 8, k[1] - 6), (k[0], k[1] - 9), (k[0] + 8, k[1] - 6), (k[0] + 8, k[1] + 3), (k[0], k[1] + 7), (k[0] - 8, k[1] + 3)],
            iron, tone=3 if near else 2)
    b.rivet((k[0], k[1] - 1))
    # A heavy clawed sabaton.
    f = ft
    b.plate([(f[0] - 9, f[1] - 9), (f[0] + 7, f[1] - 10), (f[0] + 10 * out + 2, f[1] - 4), (f[0] + 12 * out, f[1]),
             (f[0] - 10, f[1]), (f[0] - 11, f[1] - 5)], iron, tone=2)
    for c in range(3):
        x = f[0] - 6 + c * 5.5 + (3 if near else -1)
        b.facet([(x - 1.8, f[1] - 2), (x + 1.4 + out, f[1] + 1.2), (x + 1.8, f[1] - 2)], EDGE if near else EDGE.far(), normal=(0, -1), ao=0)


def _skull(b, x, y, s, p, glow=True, jaw=0.0):
    """A small skull (trophies): a cranium, two sockets, teeth."""
    out = [(x - 4.4 * s, y + 0.5 * s), (x - 4 * s, y - 3 * s), (x - 1.6 * s, y - 4.8 * s), (x + 1.8 * s, y - 4.8 * s),
           (x + 4.2 * s, y - 3 * s), (x + 4.6 * s, y + 0.5 * s), (x + 3.4 * s, y + 2.6 * s), (x - 3.2 * s, y + 2.6 * s)]
    b.plate(out, BONE, tone=4, bevel=1, ao=1)
    b.facet([(x - 2.8 * s, y + 2.2 * s), (x + 3 * s, y + 2.2 * s), (x + 2.4 * s, y + (5 + jaw) * s), (x - 2 * s, y + (5 + jaw) * s)],
            BONE, normal=(0.2, 1), ao=0)
    for ex in (-1.9, 1.5):
        for dx in (0, 1 / K):
            for dy in (0, 1 / K):
                b.tone_px((x + ex * s + dx, y + 0.1 * s + dy), 0)
        if glow and p["eye"] > 0.3:
            b.glow((x + ex * s + 0.5 / K, y + 0.4 * s), SOUL_DEEP)
    b.tone_px((x - 0.2 * s, y + 1.9 * s), 0)
    for k in range(4):
        b.tone_px((x - 1.8 * s + k * 1.2 * s, y + 3.5 * s), 1)
    b.crack([(x - 1 * s, y - 4.4 * s), (x + 0.2 * s, y - 2 * s)])


def _pauldron(b, J, near, p):
    s0 = J["sh_n"] if near else J["sh_f"]
    iron = IRON
    dark = DARK if near else DARK_F
    o = 1 if near else -1
    c = (s0[0] + 2 * o, s0[1] - 3)

    def X(dx, dy):
        return (c[0] + dx * o, c[1] + dy)

    # Great black spikes rising off it, swept outward.
    for bx, by, h, sweep, w in ((-11, -8, 28, 0.12, 6.5), (1, -11, 36, 0.32, 7.5), (13, -6, 25, 0.7, 6.0)):
        base = X(bx, by)
        _cone(b, base, (base[0] + h * sweep * o, base[1] - h), w, dark)
    # The top plate: a broad angular shell over the shoulder.
    top = [X(-17, 9), X(-16, -5), X(-6, -13), X(10, -12), X(21, -3), X(23, 8), X(8, 13), X(-12, 13)]
    if o < 0:
        top = top[::-1]
    b.plate(top, iron, tone=3)
    b.ember([X(-8, -7), X(-4, -2), X(-6, 4)], EMBER, EMBER_DIM)
    b.ember([X(12, -6), X(15, 0)], EMBER, EMBER_DIM)
    # Two lames stepping down and out over the arm.
    for k in range(2):
        y = 12 + k * 7
        lame = [X(-8 + k * 3, y - 1), X(22 + k * 2, y - 4), X(24 + k * 2, y + 3), X(20 + k * 2, y + 7), X(-6 + k * 3, y + 6)]
        if o < 0:
            lame = lame[::-1]
        b.plate(lame, iron, tone=2 - k if near else 2 - k)
    for q in (X(-10, 9), X(4, 11), X(16, 7)):
        b.rivet(q)
    if near:
        b.scratch(X(-8, -9), X(-1, -11))
        b.dent(X(12, 3), 2.0)


def _belt(b, J, p):
    """His sword belt: big square plates, a skull for a buckle, and chains
    hanging in loops with the skulls of his court."""
    h = J["hip"]
    by = h[1] - 3
    b.slab((h[0] - 27, by + 1), (h[0] + 27, by - 1), 9.0, 9.0, GRIP, sep=False)
    for k in (-23, -15, 9, 17, 25):
        b.plate([(h[0] + k - 3.8, by - 5), (h[0] + k + 3.8, by - 5.4), (h[0] + k + 3.8, by + 4.6), (h[0] + k - 3.8, by + 5)],
                DARK, tone=3, bevel=1, ao=1)
        b.rivet((h[0] + k, by))


def _chains(b, J, p):
    h = J["hip"]
    by = h[1] - 3
    sw = math.sin(p["t"] * math.tau) * 2 * p["walk"]
    for x0, x1, sag in ((-6, -25, 17), (8, 26, 18)):
        pts = []
        for i in range(12):
            f = i / 11
            pts.append((h[0] + lerp(x0, x1, f) + sw * f, by + 3 + math.sin(f * math.pi) * sag))
        for i in range(len(pts) - 1):
            w = 2.8 if i % 2 == 0 else 1.5
            b.slab(pts[i], pts[i + 1], w, w, EDGE.far(), ao=0)
    _skull(b, h[0] + 17 + sw, by + 22, 1.05, p, jaw=0.6)
    _skull(b, h[0] - 15 + sw * 0.5, by + 21, 1.0, p, jaw=0.3)
    _skull(b, h[0] + 1, by - 0.5, 1.3, p)


def _torso(b, J, p):
    h, n = J["hip"], J["neck"]
    # The breastplate: a great wedge, broad at the shoulders, its near half
    # turned to the light.
    bot = h[1] - 6
    chest = [(n[0] - 25, n[1] + 1), (n[0] - 10, n[1] - 4), (n[0] + 12, n[1] - 4), (n[0] + 26, n[1] + 1), (n[0] + 23, n[1] + 14),
             (n[0] + 17, bot), (n[0] - 15, bot), (n[0] - 22, n[1] + 14)]
    b.plate(chest, IRON, tone=2)
    b.plate([(n[0] + 1, n[1] - 4), (n[0] + 12, n[1] - 4), (n[0] + 26, n[1] + 1), (n[0] + 23, n[1] + 14), (n[0] + 17, bot), (n[0] + 1, bot)],
            IRON, tone=3, sep=False, ao=0)
    b.ember([(n[0] - 20, n[1] + 4), (n[0] - 16, n[1] + 9), (n[0] - 18, n[1] + 15)], EMBER, EMBER_DIM)
    b.ember([(n[0] + 18, n[1] + 3), (n[0] + 21, n[1] + 8), (n[0] + 18, n[1] + 12)], EMBER, EMBER_DIM)
    b.scratch((n[0] - 19, n[1] + 17), (n[0] - 14, n[1] + 20))
    for k in range(3):
        b.rivet(lerp2((n[0] - 21, n[1] + 3), (n[0] - 15, bot - 2), k / 2))
        b.rivet(lerp2((n[0] + 22, n[1] + 3), (n[0] + 16, bot - 2), k / 2))
    # Ripped open over the heart: pale ribs clutching the grave-fire.
    c = (n[0] + 1, n[1] + 13)
    hole = [(c[0] - 14, c[1] - 8), (c[0] - 7, c[1] - 12), (c[0], c[1] - 9), (c[0] + 6, c[1] - 12), (c[0] + 14, c[1] - 8),
            (c[0] + 15, c[1] + 1), (c[0] + 10, c[1] + 9), (c[0] + 3, c[1] + 12), (c[0] - 3, c[1] + 10), (c[0] - 10, c[1] + 12),
            (c[0] - 15, c[1] + 3)]
    b.facet(hole, EDGE, normal=(0.4, 0.8), up=0.4, sep=False, ao=0)
    inner = [(x + (c[0] - x) * 0.14, y + (c[1] - y) * 0.14) for x, y in hole]
    b.facet(inner, HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    core = p["core"]
    if core > 0.1:
        r = 7.5 + 2.5 * core
        b.chisel((c[0] - 1, c[1]), [(c[0] - r - 1, c[1] - 1), (c[0] - r * 0.4, c[1] - r * 1.0), (c[0] + r * 0.6, c[1] - r * 0.9),
                                    (c[0] + r, c[1] + 0.5), (c[0], c[1] + r * 1.15)], HEART, bias=0.35 * core, sep=False, ao=0, ridge=False)
    # Bony fingers curled round the heart from both sides, holding it.
    for k in range(3):
        y = c[1] - 6 + k * 5.5
        for sgn in (-1, 1):
            a0 = (c[0] + 15 * sgn, y - 1)
            a1 = (c[0] + 11 * sgn, y - 2.8)
            a2 = (c[0] + 7.5 * sgn, y + 0.2)
            b.slab(a0, a1, 3.0, 2.7, BONE, ao=1)
            b.slab(a1, a2, 2.6, 2.0, BONE, ao=0)
            b.tone_px(a1, 1)
    b.slab((c[0] - 6, c[1] + 9), (c[0] + 6, c[1] + 9.5), 2.6, 2.6, BONE, ao=1)
    if core > 0:
        b.glow((c[0] - 1, c[1]), SOUL, spill=30 * core, strength=0.45 * core)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (0, -1)):
            b.glow((c[0] - 1 + dx / K, c[1] - 1 + dy / K), SOUL_HI)
    b.streak((c[0] + 7, c[1] + 10), 8, BLOOD, width=2)
    _belt(b, J, p)
    # A long torn tabard hanging in front between his legs.
    t0 = (h[0] + 1, h[1] + 1)
    L = 36
    pts = [(t0[0] - 10, t0[1]), (t0[0] + 10, t0[1]), (t0[0] + 13, t0[1] + L), (t0[0] + 8, t0[1] + L - 7), (t0[0] + 4, t0[1] + L + 3),
           (t0[0] - 1, t0[1] + L - 6), (t0[0] - 6, t0[1] + L + 1), (t0[0] - 13, t0[1] + L - 4)]
    b.facet(pts, CAPE, normal=(-0.2, -0.3), up=0.9, bias=-0.25)
    b.facet([(t0[0] + 2, t0[1]), (t0[0] + 10, t0[1]), (t0[0] + 13, t0[1] + L), (t0[0] + 8, t0[1] + L - 7), (t0[0] + 4, t0[1] + L + 3),
             (t0[0] + 2, t0[1] + L - 4)], CAPE, normal=(1, 0.2), up=0.6, sep=False, ao=0)
    for xx in (-4, 5):
        b.tone_line((t0[0] + xx, t0[1] + 4), (t0[0] + xx * 1.3, t0[1] + L - 7), 1)
    b.stain(t0[0], t0[1] + L - 2, 9, 4, BLOOD, seed=7, shift=-1)
    _chains(b, J, p)


def _head(b, J, p):
    h = J["head"]
    jaw = p["jaw"]
    # The helm: a dark hood of iron round the top and far side of the skull.
    b.plate([(h[0] - 16, h[1] + 15), (h[0] - 18, h[1] - 3), (h[0] - 13, h[1] - 15), (h[0] - 3, h[1] - 20), (h[0] + 9, h[1] - 19),
             (h[0] + 15, h[1] - 12), (h[0] + 15, h[1] + 1), (h[0] + 12, h[1] + 15)], DARK, tone=2)
    b.ember([(h[0] - 14, h[1] - 2), (h[0] - 12, h[1] + 3), (h[0] - 14, h[1] + 8)], EMBER, EMBER_DIM)
    b.rivet((h[0] - 14, h[1] - 8))
    # The skull: a broad cranium turned a little toward you.
    skull = [(h[0] - 11, h[1] - 1), (h[0] - 10, h[1] - 10), (h[0] - 5, h[1] - 15), (h[0] + 4, h[1] - 15), (h[0] + 10, h[1] - 11),
             (h[0] + 12, h[1] - 3), (h[0] + 11, h[1] + 3), (h[0] + 8, h[1] + 6), (h[0] - 7, h[1] + 6), (h[0] - 11, h[1] + 3)]
    b.plate(skull, BONE, tone=4)
    b.facet([(h[0] - 11, h[1] - 1), (h[0] - 10, h[1] - 10), (h[0] - 6, h[1] - 14), (h[0] - 4, h[1] + 6), (h[0] - 7, h[1] + 6),
             (h[0] - 11, h[1] + 3)], BONE, normal=(-0.3, 0.4), up=0.4, sep=False, ao=0)
    # Sockets: the far one black, the near one huge, burning.
    b.facet([(h[0] - 8, h[1] - 6), (h[0] - 2.5, h[1] - 7.5), (h[0] - 1.5, h[1] - 2), (h[0] - 4, h[1] + 0.5), (h[0] - 8, h[1] - 2)],
            HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    b.facet([(h[0] + 1, h[1] - 7.5), (h[0] + 8.5, h[1] - 8.5), (h[0] + 10, h[1] - 2), (h[0] + 7, h[1] + 1), (h[0] + 2, h[1])],
            HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    b.tone_line((h[0] - 8, h[1] - 9), (h[0] + 9, h[1] - 10.5), 6)
    b.facet([(h[0] - 0.8, h[1] + 1.2), (h[0] + 2, h[1] + 1.2), (h[0] + 0.6, h[1] + 4.5)], HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    b.crack([(h[0] + 2, h[1] - 14), (h[0] + 3.5, h[1] - 9)])
    # The teeth: a grille of long teeth, the mouth black behind them.
    top, bot = h[1] + 5, h[1] + 14 + jaw * 3
    b.facet([(h[0] - 7, top), (h[0] + 10, top), (h[0] + 9, bot + 1), (h[0] - 6, bot + 1)], HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    for k in range(7):
        x = h[0] - 6 + k * 2.3
        L = 6.0 + jaw * 1.2 - (0.8 if k in (0, 6) else 0)
        b.facet([(x, top), (x + 1.7, top), (x + 1.7, top + L - 0.7), (x + 0.85, top + L), (x, top + L - 0.7)], BONE, normal=(-0.3, -1), bias=0.25, ao=0)
        b.facet([(x + 0.3, bot), (x + 1.8, bot), (x + 1.8, bot - L * 0.45), (x + 0.3, bot - L * 0.45)], BONE, normal=(-0.3, -1), bias=0.0, ao=0)
    b.plate([(h[0] - 7, bot), (h[0] + 10, bot), (h[0] + 9, bot + 4), (h[0] + 2, bot + 5), (h[0] - 6, bot + 4)], BONE, tone=3, bevel=1)
    if jaw > 0.6:
        b.slab((h[0] + 6, bot + 4), (h[0] + 6.3, bot + 4 + 5 * jaw), 1.3, 1.0, BLOOD, ao=0, sep=False)
    e = p["eye"]
    if e > 0.05:
        ex, ey = h[0] + 5.5, h[1] - 4
        b.glow((ex, ey), SOUL_HI if e > 0.5 else SOUL_DEEP, spill=22 * e, strength=0.55 * e)
        ring = ((1, 0, SOUL_HI), (0, 1, SOUL_HI), (1, 1, SOUL_HI), (-1, 0, SOUL), (2, 0, SOUL), (0, -1, SOUL), (1, -1, SOUL),
                (-1, 1, SOUL), (2, 1, SOUL), (0, 2, SOUL), (1, 2, SOUL), (-1, -1, SOUL_DEEP), (2, -1, SOUL_DEEP), (-1, 2, SOUL_DEEP),
                (2, 2, SOUL_DEEP), (-2, 0, SOUL_DEEP), (3, 1, SOUL_DEEP), (0, -2, SOUL_DEEP), (1, 3, SOUL_DEEP))
        for dx, dy, col in ring:
            b.glow((ex + dx / K, ey + dy / K), col if e > 0.5 else SOUL_DEEP)
    # The crown: a gold band on the helm and five spikes.
    band = h[1] - 17
    for dx, tall in ((-11, 9), (-5.5, 13), (0, 16), (5.5, 13), (11, 9)):
        x = h[0] + dx
        tip = (x, band - tall)
        b.facet([(x - 2.8, band + 1), tip, (x + 0.1, band + 1)], GOLD, normal=(-1, -0.3), bias=0.15)
        b.facet([(x + 0.1, band + 1), tip, (x + 2.8, band + 1)], GOLD, normal=(1, 0.2), sep=False, ao=0)
    b.plate([(h[0] - 14, band - 1.5), (h[0] + 14, band - 1.5), (h[0] + 13, band + 4.5), (h[0] - 13, band + 4.5)], GOLD, tone=4, bevel=1)
    for x in (-8, 0, 8):
        b.tone_px((h[0] + x, band + 1.5), 6)
        b.tone_px((h[0] + x + 1 / K, band + 1.5 + 1 / K), 1)


def _arm(b, J, near, p, part="all"):
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    iron = IRON
    dark = DARK if near else DARK_F
    out = 1 if near else -1
    if part in ("all", "upper"):
        b.slab(sh, el, 15.0, 13.0, iron)
        q = lerp2(sh, el, 0.55)
        b.tone_line((q[0] - 6, q[1] + 1), (q[0] + 6, q[1] - 1), 1)
    if part == "upper":
        return
    # The vambrace, flaring to a cuff, and its elbow cop with a spike.
    b.slab(el, hd, 13.0, 17.0, iron)
    ax, ay = el[0] - sh[0], el[1] - sh[1]
    la = max(1e-3, math.hypot(ax, ay))
    bx, by = el[0] - hd[0], el[1] - hd[1]
    lb = max(1e-3, math.hypot(bx, by))
    _cone(b, el, (el[0] + (ax / la + bx / lb) * 9, el[1] + (ay / la + by / lb) * 9), 5.0, dark)
    b.plate([(el[0] - 6, el[1] - 4), (el[0] + 1, el[1] - 7), (el[0] + 7, el[1] - 3), (el[0] + 6, el[1] + 5), (el[0] - 2, el[1] + 6),
             (el[0] - 7, el[1] + 2)], iron, tone=3 if near else 2, bevel=1)
    b.rivet(el)
    cuff = lerp2(el, hd, 0.72)
    b.tone_line((cuff[0] - 8, cuff[1] - 1), (cuff[0] + 8, cuff[1] - 3), 5)
    b.tone_line((cuff[0] - 8, cuff[1]), (cuff[0] + 8, cuff[1] - 2), 1)
    # The gauntlet: a big squared fist.
    f = hd
    b.plate([(f[0] - 8, f[1] - 5), (f[0] + 2, f[1] - 9), (f[0] + 9, f[1] - 4), (f[0] + 9, f[1] + 4), (f[0] + 1, f[1] + 8),
             (f[0] - 8, f[1] + 4)], iron, tone=3 if near else 2, bevel=1)
    for k in range(4):
        b.tone_px((f[0] - 5 + k * 3.2, f[1] - 4), 6)
        b.tone_px((f[0] - 5 + k * 3.2, f[1] - 3), 1)
    if not near and not p["two"]:
        for k in range(3):
            base = (f[0] - 4 + k * 3.8, f[1] + 6)
            b.facet([(base[0] - 1.5, base[1]), (base[0] + 0.8 * out, base[1] + 9 + k % 2), (base[0] + 1.5, base[1])], EDGE.far(),
                    normal=(-1, 0), ao=0)
    if near:
        b.dent((cuff[0] + 2, cuff[1] + 3), 1.8)
        b.streak((cuff[0] - 2, cuff[1] + 3), 6, RUST)


def _reach(b, g, d):
    """The blade's length, shortened where it would leave the frame."""
    for L in range(int(BLADE_LEN), 40, -1):
        ok = True
        for side in (-11, 11):
            x, y = b.P((g[0] + d[0] * (L + 7) - d[1] * side, g[1] + d[1] * (L + 7) + d[0] * side))
            if x < 4 or x > SIZE - 4 or y < 4:
                ok = False
        if ok:
            return float(L)
    return 40.0


def _sword(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = _reach(b, g, d)
    # A cleaver: broad, wider toward the end, a clipped point; the back
    # notched, the edge chipped all along.
    back = [at(10, 8.5), at(L * 0.3, 9), at(L * 0.34, 7.2), at(L * 0.38, 9.2), at(L * 0.7, 10.2), at(L * 0.74, 8.4),
            at(L * 0.78, 10.4), at(L * 0.9, 10.2), at(L + 4, 3.2)]
    edge = [at(L + 7, -4.8), at(L * 0.92, -11), at(L * 0.84, -10.5), at(L * 0.8, -8.4), at(L * 0.77, -10.8), at(L * 0.6, -10.2),
            at(L * 0.55, -8.0), at(L * 0.5, -10), at(L * 0.3, -9.4), at(L * 0.26, -7.2), at(L * 0.22, -9.4), at(10, -8.5)]
    spine = [at(10, 0), at(L + 5, 0)]
    b.facet(back + edge, BLADE, normal=n, up=0.55)
    b.facet(back + [spine[1], spine[0]], BLADE, normal=(-n[0], -n[1]), up=0.55, sep=False, ao=0)
    b.facet([at(L * 0.2, -6.6), at(L * 0.9, -7.8), at(L + 5, -4.2)] + edge[1:-1] + [at(L * 0.2, -8.6)], BLADE,
            normal=(-n[0], -n[1]), up=0.2, bias=0.45, sep=False, ao=0)
    b.tone_line(at(11, -6.4), at(L * 0.9, -7.6), 1)
    # The fuller, its runes burning, a cross of green fire.
    b.tone_line(at(13, 2.0), at(L * 0.82, 2.6), 0)
    b.tone_line(at(13, 3.8), at(L * 0.82, 4.6), 5)
    for k in range(6):
        b.glow(at(18 + k * 10, 2.0), SOUL if k % 2 == 0 else SOUL_DEEP)
    q = at(L * 0.62, 1.6)
    for dx in range(-3, 4):
        b.glow(at(L * 0.62 + dx / K, 1.6), SOUL_HI if dx == 0 else SOUL)
    for dy in range(-3, 4):
        b.glow((q[0] + n[0] * dy / K, q[1] + n[1] * dy / K), SOUL_HI if dy == 0 else SOUL)
    b.glow(q, SOUL_HI, spill=7, strength=0.4)
    for s in range(3):
        q = at(L * (0.5 + s * 0.16), -7.8)
        b.stain(q[0], q[1], 7.5, 3.8, BLOOD, seed=s * 3 + 1)
    b.scratch(at(L * 0.4, 5), at(L * 0.46, 3))
    # A heavy spiked crossguard with a skull at its heart.
    b.facet([at(5, 15), at(1, 19), at(8.5, 16), at(9.5, -16), at(1, -19), at(5, -15), at(6, 0)], DARK, normal=(-0.6, -0.8), up=0.5)
    b.tone_line(at(6, 14), at(7.5, -14), 5)
    _skull(b, *at(7, 0), 0.75, p)
    # The grip wrapped in leather, a spiked pommel.
    b.slab(at(-15, 0), at(4, 0), 6.0, 6.0, GRIP)
    for k in range(5):
        b.tone_line(at(-13 + k * 3.5, -2.7), at(-11.5 + k * 3.5, 2.7), 1)
    b.plate([at(-12, -3.8), at(-16, -5.4), at(-21, -3.8), at(-21, 3.8), at(-16, 5.4), at(-12, 3.8)], DARK, tone=3, bevel=1)
    for sp in ((-25, 0), (-18, 7.5), (-18, -7.5)):
        b.facet([at(-17, sp[1] * 0.4 - 1.6), at(sp[0], sp[1]), at(-17, sp[1] * 0.4 + 1.6)], DARK, normal=(-0.6, -0.8), ao=0)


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
    b.shadow(J["hip"][0] + p["fall"] * 24, 50 + p["fall"] * 20, ry=7, alpha=80)
    _cape(b, J, p)
    _spears(b, J, p)
    _leg(b, J, False)
    raised = J["hand_f"][1] < J["sh_f"][1] - 6 and not p["two"]
    if not raised:
        _arm(b, J, False, p, "upper" if p["two"] else "all")
    _pauldron(b, J, False, p)
    if raised:
        _arm(b, J, False, p)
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
        a["walk"].append(pose(t=k / 8, walk=1.0, by=bob, lean=4.0, cape=0.6 + 0.3 * s, sword=40 + bob,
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
