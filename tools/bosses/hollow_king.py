"""The Hollow King (hth-boss-design: a chunky, armoured brute).

Drawn from the user's example of him (December 2026). A dead king in black
armour trimmed with gold, turned to face you: his head is a grinning skull
with long teeth and green fire in its sockets, a hood of iron behind it and
a crown of gold set with blue and green stones on top, sunk in a mane of
white fur between two great domed pauldrons on brims of gold, a round gold
boss at the foot of each, fur swept out from under them. Behind him a fan of
iron-tipped stakes and spears stands out of his back, taller than his
crown. His breast is scaled in dark green round a great green gem burning
where his heart was; a belt with a gold buckle, a red tabard with a gold
sword on it, a narrow blue banner at his side. A blood-red cape hemmed in
gold, torn into long tongues, spreads behind him to the ground. His limbs
are rounded steel, domed at knee and elbow; one clawed hand hangs at his
side, the other holds a broad greatsword low by his hip, its blade running
with blood.

Every part is laid in the body's own frame (O), so when he falls in death
the whole of him turns together. The gem and his eyes burn with `core` and
`eye`: dark while he kneels asleep and once he dies.

Moves (BossDB "hollow_king"): the humanoid rows (humanoid.py), the poses
his own (king_poses.py).
"""
import math

import numpy as np

from bosses import facets as F
from bosses import humanoid as H
from bosses import paint as B
from bosses.facets import O, Os, TURN, ang_of, bough, clumps, eye, face, flat, lerp2, part, rock, unit
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=27.0, shin=27.0, torso=37.0, upper=20.0, fore=20.0, hip_up=52.0, blade=80.0,
          head=(-1.8, -10.5), shoulder=28.0, feet=20.5, hips=11.5, two_hand=12.0)
K = R.k

IRON = mat("b4b8c6", "50535e", "18191f")       # his black armour
IRON_F = IRON.far(1)
GOLD = mat("f6d272", "b8862e", "50340e")       # its trim, the crown, the hilt
FUR = mat("fbf7ee", "c2bab0", "625a54")        # the white fur of his collar
BONE = mat("f8f0dc", "c6b896", "6a5a44")       # the skull
CAPE = mat("cc3430", "7c1a22", "2c0610")       # the blood-red cape and tabard
CAPE_F = CAPE.far(1)
SCALE = mat("4a7454", "1e3426", "0a140e")      # the dark green scales of his breast
BLADE = mat("f0f2f8", "a2a7b4", "4a4f5c")      # the greatsword's steel
BLOOD = mat("c42c26", "761418", "34080c")
BLUE = mat("6c9ce8", "2a4c9e", "0e1c48")       # the banner at his side, the crown's stones
WOOD = mat("806040", "46321f", "1c140c")       # the shafts of the spears, the belt, the grip
HOLLOW = mat("16201a", "0c140e", "060a08")     # the sockets, the mouth
GEM = mat("e0fff0", "40e08e", "0e7a4a", glint="ffffff")   # the heart-gem, the crown's green stones, the fire
SMEAR = mat("e6fff0", "9cf0c4", "48b888")
HI = (236, 255, 226, 255)
MID = (130, 255, 176, 255)
DEEP = (40, 180, 110, 255)

# The stakes and spears in his back: foot and tip from the neck, width,
# kind (a wooden stake with a long iron point, a spike all of iron, a spear
# with a steel head).
SPEARS = (((-46, 10), (-66, -14), 3.6, "spike"), ((-46, 8), (-61, -26), 4.2, "stake"), ((-40, 6), (-51, -37), 4.4, "stake"),
          ((-37, 5), (-38, -49), 3.8, "spike"), ((-34, 4), (-44, -46), 4.6, "stake"),
          ((-24, 4), (-31, -51), 4.6, "stake"), ((-16, 4), (-19, -40), 3.6, "spike"), ((22, 4), (27.5, -36), 3.4, "spike"),
          ((30, 6), (43.5, -26), 4.0, "spear"))
# Each pauldron, from its shoulder: the middle of the dome's foot, its half
# width and height, how far its outer side drops, the gold boss at its
# inner foot, the spikes off its rim (the angle round the dome, length).
PAULDRON_N = dict(c=(0.5, 4.2), w=15.5, h=16.5, tilt=2.2, boss=(-11.0, 3.4), spikes=((28, 7.0), (62, 5.0)))
PAULDRON_F = dict(c=(-14.0, 5.2), w=20.0, h=17.5, tilt=-2.6, boss=(4.6, 4.0), spikes=((152, 7.5), (118, 5.5)))
# The cape's tongues, from his near side round to his far side: how far
# each falls short of the ground, and how deep the slit after it runs (a
# share of its length).
TONGUES = ((9, 0.72), (2, 0.66), (5, 0.8), (0, 0.84), (3, 0.82), (0, 0.86), (8, 0.8), (1, 0.7), (11, 0.6), (3, 0.56), (6, 0.6),
           (0, 0.66))
# The crown's points: x, top, width at the foot (from the head).
CROWN = ((-17.0, -29.0, 4.2), (-10.6, -32.6, 5.0), (-4.2, -31.0, 4.4), (2.0, -35.2, 5.4), (8.4, -30.6, 4.4), (13.0, -29.6, 3.8))
EYE = ("  ddd  ",
       " dmhmd ",
       "dmhhhmd",
       " dmhmd ",
       "  ddd  ")


def _erode(mk, n):
    out = mk.copy()
    for _ in range(n):
        e = out.copy()
        e[1:, :] &= out[:-1, :]
        e[:-1, :] &= out[1:, :]
        e[:, 1:] &= out[:, :-1]
        e[:, :-1] &= out[:, 1:]
        out = e
    return out


def _tube(b, a, c, w0, w1, m, ao=1, tones=(1, 2, 3, 3, 4, 5, 4)):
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


def _ring(b, a, c, f, w, m=GOLD, ln=1.0):
    """A band of gold round a limb, f of the way from a to c."""
    u = unit(a, c)
    q = lerp2(a, c, f)
    b.slab((q[0] - u[0] * ln, q[1] - u[1] * ln), (q[0] + u[0] * ln, q[1] + u[1] * ln), w, w, m, ao=1)


def _diamond(b, c, w, h, m, tone, glint=True):
    """A cut stone: four faces round a point, lit from the upper left."""
    x, y = c
    top, rt, bot, lf = (x, y - h), (x + w, y), (x, y + h), (x - w, y)
    part(b, [([lf, top, c], min(6, tone + 1), 0), ([top, rt, c], tone, 0), ([lf, c, bot], tone - 1, 0), ([c, rt, bot], max(0, tone - 2), 0)],
         m, ao=0, inner=False)
    if glint:
        b.tone_px(lerp2(c, top, 0.45), 6)


# ------------------------------------------------------------------ parts
def _cape(b, J, p):
    """The cape: from his shoulders to the ground, spreading behind him in a
    fan of long torn tongues, each folded down its middle, hemmed in gold
    along its torn edges."""
    sf, sn, hip = J["sh_f"], J["sh_n"], J["hip"]
    sway = p["cape"]
    fall = p["fall"] >= 0.5
    foot_y = G - 2 if not fall else hip[1] + 22
    C = (hip[0] - 6, sf[1] - 6)
    lift = max(0.0, -sway)
    a_far = math.radians(44 + 8 * lift + 3 * p["walk"])
    a_near = math.radians(-33 - 4 * max(0.0, sway) + 8 * lift)
    hem, folds = [], []
    n = len(TONGUES)
    for i, (rise, cut) in enumerate(TONGUES):
        f0, f1 = i / n, (i + 1) / n
        ta, tb = H.lerp(a_near, a_far, f0), H.lerp(a_near, a_far, f1)
        tm = (ta + tb) / 2
        ground = (foot_y - C[1]) / max(0.5, math.cos(tm))
        r_tip = ground - rise - lift * 26 * max(0.0, (tm - a_near) / (a_far - a_near)) ** 2
        r_cut = min(r_tip, (foot_y - C[1]) / max(0.5, math.cos(tb))) * cut
        hem.append((C[0] - math.sin(ta + 0.012) * r_tip * 0.97, C[1] + math.cos(ta + 0.012) * r_tip * 0.97))
        hem.append((C[0] - math.sin(tm) * r_tip, C[1] + math.cos(tm) * r_tip))
        hem.append((C[0] - math.sin(tb - 0.012) * r_tip * 0.95, C[1] + math.cos(tb - 0.012) * r_tip * 0.95))
        if i < n - 1:
            hem.append((C[0] - math.sin(tb) * r_cut, C[1] + math.cos(tb) * r_cut))
        folds.append((ta, tb))
    top_n = [(sn[0] - 6, sn[1] - 8), (sn[0] + 18, sn[1] + 6)]
    top_f = [(sf[0] - 30, sf[1] + 7), (sf[0] + 6, sf[1] - 8)]
    pts = top_n + hem + top_f
    mask = b._polym([b.P(q) for q in pts])
    # The same cape without its slits: the gold runs along its hem and its
    # sides, not up into the slits.
    whole_cape = top_n + [q for j, q in enumerate(hem) if j % 4 != 3] + top_f
    slits = b._polym([b.P(q) for q in whole_cape]) & ~mask
    cx, cy = b.P(C)
    ang = np.clip(np.arctan2(-(b.XX - cx), np.maximum(1.0, b.YY - cy)), min(a_near, a_far) + 1e-3, max(a_near, a_far) - 1e-3)
    lit = np.full((b.h, b.w), -0.45)
    for ta, tb in folds:
        ph = (ang - ta) / (tb - ta)
        inside = (ph >= 0) & (ph < 1)
        side = 0.3 * (((ta + tb) / 2 - a_near) / (a_far - a_near) - 0.5)
        lit[inside] = np.select([ph[inside] > 0.62, ph[inside] > 0.28], [0.5, 0.16], -0.3) + side
    mm = b.lay(mask, lit, CAPE)
    # Holes torn in it.
    for hx, hy, rx, ry in ((0.2, 0.62, 2.6, 3.4), (0.84, 0.66, 2.0, 2.8)):
        X0, Y0 = b.P((H.lerp(C[0] - 70, C[0] + 56, hx), H.lerp(sf[1], foot_y, hy)))
        hole = b._polym([(X0 - b.S(rx), Y0), (X0 - b.S(rx) * 0.3, Y0 - b.S(ry)), (X0 + b.S(rx), Y0 - b.S(ry) * 0.4),
                         (X0 + b.S(rx) * 0.6, Y0 + b.S(ry)), (X0 - b.S(rx) * 0.5, Y0 + b.S(ry) * 0.8)]) & mm
        b.tone[hole] = -1
        ring = hole.copy()
        ring[1:, :] |= hole[:-1, :]
        ring[:, 1:] |= hole[:, :-1]
        ring &= ~hole & (b.tone >= 0)
        b.tone[ring] = 0
    # Its gold hem: a band just inside its torn edges, below his hips (up
    # the slits only where its tongues hang free at his sides).
    inner = _erode(mm, 2)
    band = inner & ~_erode(mm, 4)
    x_far, x_near = b.P((hip[0] - 30, 0))[0], b.P((hip[0] + 34, 0))[0]
    slits &= (b.XX > x_far) & (b.XX < x_near)
    near_slit = slits.copy()
    for _ in range(4):
        g = near_slit.copy()
        g[1:, :] |= near_slit[:-1, :]
        g[:-1, :] |= near_slit[1:, :]
        g[:, 1:] |= near_slit[:, :-1]
        g[:, :-1] |= near_slit[:, 1:]
        near_slit = g
    band &= ~near_slit
    low = b.P((0, hip[1] + 6))[1] if not fall else 0
    band[:int(max(0, low)), :] = False
    b.recolour(band, GOLD)
    # Runes in gold down its far tongues.
    for i, k in enumerate((1, 3, 5)):
        ta, tb = folds[-1 - k]
        tm = (ta + tb) / 2
        r = (foot_y - C[1]) / max(0.5, math.cos(tm)) * (0.78 - 0.04 * i)
        x, y = C[0] - math.sin(tm) * r, C[1] + math.cos(tm) * r
        for a, c in (((x, y - 3), (x, y + 3)), ((x - 2, y - 1), (x + 2, y - 1)), ((x - 1.6, y + 2), (x, y + 3.4))):
            F.inlay(b, [a, c], GOLD, 3)


def _spears(b, J, p):
    """The stakes and spears in his back."""
    n = J["neck"]
    for foot, tip, w, kind in SPEARS:
        a, c = O(n, *foot), O(n, *tip)
        u = unit(a, c)
        far = foot[0] < 0
        if kind == "stake":
            neck = (c[0] - u[0] * 12.0, c[1] - u[1] * 12.0)
            bough(b, [a, neck], [w, w * 0.9], WOOD, ao=1)
            H.cone(b, (neck[0] - u[0] * 0.5, neck[1] - u[1] * 0.5), c, w + 2.0, BLADE)
            b.slab((neck[0] - u[0] * 2.0, neck[1] - u[1] * 2.0), (neck[0] + u[0] * 0.4, neck[1] + u[1] * 0.4), w + 2.2, w + 2.2, GOLD, ao=0)
            q = lerp2(a, neck, 0.55)
            b.slab(q, (q[0] + u[0] * 1.2, q[1] + u[1] * 1.2), w + 0.8, w + 0.8, IRON_F if far else IRON, ao=0)
        elif kind == "spike":
            H.cone(b, a, c, w + 1.8, IRON_F if far else IRON)
            mid = lerp2(a, c, 0.4)
            b.slab(mid, (mid[0] + u[0] * 1.6, mid[1] + u[1] * 1.6), w + 0.6, w + 0.4, GOLD, ao=0)
        else:
            head0 = (c[0] - u[0] * 13.0, c[1] - u[1] * 13.0)
            bough(b, [a, head0], [w, w * 0.9], IRON, ao=1)
            v = (-u[1], u[0])
            mid = (c[0] - u[0] * 7.0, c[1] - u[1] * 7.0)
            blade = [head0, (mid[0] + v[0] * 3.0, mid[1] + v[1] * 3.0), c, (mid[0] - v[0] * 3.0, mid[1] - v[1] * 3.0)]
            part(b, [(blade[:3] + [lerp2(head0, c, 0.5)], 4, 0), ([blade[0], lerp2(head0, c, 0.5), blade[2], blade[3]], 2, 0)], BLADE, ao=1)
            for k in (0.0, 2.2):
                q = (head0[0] - u[0] * k, head0[1] - u[1] * k)
                b.slab(q, (q[0] - u[0] * 1.2, q[1] - u[1] * 1.2), w + 1.4, w + 1.4, GOLD, ao=0)


def _fur(b, roots, tips, widths, tone=4, crevice=2):
    tufts = []
    for i, (r, t, w) in enumerate(zip(roots, tips, widths)):
        tufts.append((r, t, w, tone + (1 if F.rnd(i * 3 + 1) > 0.55 else 0) - (1 if F.rnd(i * 5 + 2) > 0.8 else 0), (F.rnd(i * 7) - 0.5) * 0.7))
    clumps(b, tufts, FUR, crevice=crevice)


def _leg(b, J, near, p):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    m = IRON if near else IRON_F
    o = 1 if near else -1
    # The thigh and the greave, rounded steel, gold down the greave.
    _tube(b, O(hp, 0.0, -2.0), kn, 12.0, 9.6, m)
    an = O(ft, 0.0, -6.0)
    _tube(b, kn, an, 9.0, 7.6, m)
    F.inlay(b, [lerp2(kn, an, 0.32), lerp2(kn, an, 0.9)], GOLD, 4)
    # The sabaton: a broad dome of steel, its toes in lames, a gold cuff.
    Ls = _dome(b, ft, 2.2 * o, -1.9, 13.5, 9.6, m, tilt=0.0, ao=2)
    for y in (-2.4, 0.2):
        F.inlay(b, [Ls(-11.0, y + 1.4), Ls(-5.0, y - 0.6), Ls(5.0, y - 0.6), Ls(11.0, y + 1.4)], m, 1)
    b.slab(O(ft, -6.6, -10.4), O(ft, 6.6, -10.4), 2.0, 2.0, GOLD, ao=1)
    # The knee: a dome of steel rimmed in gold, a wing off its outer side.
    wing = Os(kn, [(5.6 * o, -5.6), (13.0 * o, -9.4), (11.4 * o, 1.6), (5.6 * o, 4.4)])
    flat(b, wing, m, tone=2, band=0.0, ao=1)
    F.inlay(b, wing[1:3], GOLD, 4)
    Lk = _dome(b, kn, 0.0, 2.8, 8.6, 8.4, m, ao=2)
    F.inlay(b, [Lk(-8.2, 0.6), Lk(-3.4, 1.8), Lk(3.4, 1.8), Lk(8.2, 0.6)], GOLD, 4)
    rock(b, Lk(-1.4, -4.6), 1.2, 1.2, TURN[2], GOLD, seed=27, tone=4, bevel=0.5, cut0=0.4, ao=0)


def _dome(b, s, cx, base, w, h, m, tilt=0.0, n=8, rings=((0.66, -0.12), (0.34, 0.36)), cap=5, ao=2):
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
            faces.append(([L(*prev[i]), L(*prev[j]), L(*inner[j]), L(*inner[i])], F.ftone(nx, ny, bias), 0))
        prev = inner
    faces.append(([L(*q) for q in prev], cap, 0))
    part(b, faces, m, ao=ao, inner=False)
    return L


def _band(L, w, y0, y1, sag, n=8):
    """A strip along a dome's foot from y0 to y1, sagging in the middle."""
    xs = [-w + 2 * w * i / n for i in range(n + 1)]
    top = [L(x, y0 + sag * (1 - (x / w) ** 2)) for x in xs]
    bot = [L(x, y1 + sag * 1.25 * (1 - (x / w) ** 2)) for x in reversed(xs)]
    return top + bot


def _pauldron(b, J, near, p):
    s = J["sh_n"] if near else J["sh_f"]
    P = PAULDRON_N if near else PAULDRON_F
    t = TURN[2]
    cx, base = P["c"]
    w, h = P["w"], P["h"]
    o = 1 if near else -1

    def L(x, y):
        return O(s, cx + x, base + y + P["tilt"] * x / w)

    # Fur hanging from under it, swept outward and down: the collar of his cape.
    for layer, (n, y0, ln, tone) in enumerate(((4, 6.5, 13.0, 3), (5, 5.0, 9.5, 4))):
        roots, tips, widths = [], [], []
        for i in range(n):
            f = (i + 0.5 * layer) / (n - 0.5 + 0.5 * layer)
            x = (-0.1 + 1.1 * f) * w * o
            k = i * 3 + layer * 17 + (3 if near else 41)
            sweep = 0.25 + 0.75 * f
            r = ln * (0.8 + 0.4 * F.rnd(k + 5))
            roots.append(L(x + (F.rnd(k + 2) - 0.5) * 3.0, y0 + 2.0 * f + F.rnd(k + 4) * 1.5))
            tips.append(L(x + o * r * 0.7 * sweep + (F.rnd(k) - 0.5) * 3.5, y0 + 2.0 * f + r * (1.0 - 0.4 * sweep)))
            widths.append(8.4 - 1.8 * F.rnd(k + 9))
        _fur(b, roots, tips, widths, tone=tone, crevice=2)
    # The lame under it, rimmed in gold.
    lame = _band(L, w * 1.02, 1.6, 6.4, 3.4)
    flat(b, lame, IRON_F, tone=2, band=0.0, ao=1)
    F.inlay(b, lame[9:], GOLD, 4)
    # The dome, gold round its rim, a gold line over its crown.
    _dome(b, s, cx, base, w, h, IRON, tilt=P["tilt"], ao=2)
    F.inlay(b, [L(w * 0.84 * math.cos(math.pi * (1 - i / 8)), -h * 0.84 * math.sin(math.pi * (1 - i / 8)) + 0.6) for i in range(1, 8)], GOLD, 3)
    F.inlay(b, [L(-0.1 * w, -h * 0.98), L(-0.06 * w, -h * 0.6), L(0.04 * w, -h * 0.2)], GOLD, 3)
    # The brim: a broad band of gold along its foot.
    brim = _band(L, w * 1.05, -0.8, 1.8, 3.2)
    flat(b, brim, GOLD, tone=4, band=0.55, ao=1)
    F.inlay(b, brim[:9], GOLD, 5)
    for i in range(1, 8, 2):
        x = -w + 2 * w * i / 8
        rock(b, L(x * 1.05, 0.5 + 3.5 * (1 - (x / w) ** 2)), 0.8, 0.8, t, IRON, seed=60 + i, tone=2, bevel=0.5, cut0=0.4, ao=0)
    # Its spikes.
    for deg, ln in P["spikes"]:
        a = math.radians(deg)
        ux, uy = math.cos(a), -math.sin(a)
        foot = L(w * 0.82 * ux, h * 0.82 * uy)
        tip = L(w * 0.82 * ux + ux * ln * 1.6, h * 0.82 * uy + uy * ln * 1.4)
        H.cone(b, foot, tip, 4.6, BLADE if near else IRON)
    # The gold boss at its inner foot, a stone in it.
    bc = O(s, *P["boss"])
    rock(b, bc, 5.4, 5.4, t, GOLD, seed=41 if near else 43, tone=4, bevel=0.36, cut0=0.42, chip=0.1, ao=1)
    rock(b, bc, 3.2, 3.2, t + 0.4, IRON, seed=45, tone=2, bevel=0.3, cut0=0.42, chip=0.1, ao=0)
    _diamond(b, bc, 1.8, 2.2, BLUE if near else GEM, 4)


def _torso(b, J, p):
    n, hp = J["neck"], J["hip"]
    t = TURN[2]
    sway = p["cape"] * 3 + math.sin(p["t"] * math.tau) * 0.8 * p["walk"]
    # Red rags of his skirt, behind the plates.
    for x0, x1, ln in ((-19.0, -12.0, 22.0), (-12.5, -6.0, 26.0), (11.0, 17.0, 24.0), (16.5, 22.0, 19.0)):
        xm = (x0 + x1) / 2

        def S(x, y):
            return O(hp, x + sway * max(0.0, y) / 30.0, y)

        flat(b, [S(x0, -4), S(x1, -4), S(x1 + 0.4, ln * 0.7), S(xm + 1.0, ln * 0.86), S(xm - 0.2, ln), S(x0 - 0.2, ln * 0.78)], CAPE_F, tone=2,
             band=0.0, ao=1)
    # The breastplate.
    flat(b, Os(n, [(-17.0, -1.0), (17.5, -1.0), (19.5, 10.0), (16.5, 28.0), (-15.5, 28.0), (-18.5, 10.0)]), IRON, tone=2, band=0.0, ao=1)
    # Dark green scales over his breast, gold round them.
    panel = [(-11.5, 3.0), (12.5, 3.0), (13.5, 13.5), (10.5, 25.0), (-9.5, 25.0), (-12.5, 13.5)]
    flat(b, Os(n, panel), SCALE, tone=2, band=0.0, ao=0)
    faces = []
    for r in range(9):
        y = 4.4 + r * 2.4
        for c in range(9):
            x = -11.0 + c * 2.9 + (1.45 if r % 2 else 0.0)
            if not _inside(x, y, panel) or not _inside(x, y + 1.2, panel):
                continue
            tone = 3 if (c + r) % 3 else 4
            faces.append((Os(n, [(x - 1.4, y - 0.8), (x + 1.4, y - 0.8), (x + 1.4, y + 0.6), (x, y + 1.7), (x - 1.4, y + 0.6)]), tone, r))
    part(b, faces, SCALE, ao=0)
    F.inlay(b, Os(n, panel + panel[:1]), GOLD, 4)
    for side in (-1, 1):
        F.inlay(b, Os(n, [(side * 3.0, 4.0), (side * 7.5, 6.5), (side * 9.5, 11.0), (side * 8.0, 16.0)]), GOLD, 3)
        F.inlay(b, Os(n, [(side * 9.5, 11.0), (side * 12.0, 10.0)]), GOLD, 3)
    # The heart-gem in its gold setting, burning with his core.
    core = p["core"]
    gc = O(n, 0.6, 13.2)
    _diamond(b, gc, 6.8, 8.8, GOLD, 4, glint=False)
    tone = 1 + int(round(2 * core))
    _diamond(b, gc, 5.2, 7.0, GEM, max(1, min(3, tone)))
    if core > 0.2:
        b.glow(O(gc, -1.2, -2.0), MID, spill=22 * core, strength=0.42 * core)
        b.tone_px(O(gc, -1.6, -3.4), 6)
    # The belt, its gold buckle with a green stone.
    bough(b, Os(hp, [(-18.0, -7.0), (-6.0, -8.2), (8.0, -8.0), (21.0, -6.6)]), [5.0, 5.2, 5.2, 4.8], WOOD, ao=1)
    for x in (-13.0, 12.0, 17.0):
        rock(b, O(hp, x, -7.6), 1.4, 1.4, t, GOLD, seed=int(x) + 50, tone=4, bevel=0.5, cut0=0.4, ao=0)
    rock(b, O(hp, 1.5, -7.4), 7.2, 5.6, t, GOLD, seed=53, tone=4, bevel=0.34, cut0=0.36, chip=0.1, ao=1)
    rock(b, O(hp, 1.5, -7.4), 4.6, 3.6, t, GOLD, seed=55, tone=2, bevel=0.3, cut0=0.4, chip=0.1, ao=0)
    _diamond(b, O(hp, 1.5, -7.4), 2.6, 3.2, GEM, 3)
    # Plates hanging over his thighs, rimmed in gold.
    for x, m in ((-15.2, IRON_F), (16.6, IRON)):
        for y0, y1, w0, w1 in ((-5.0, 4.6, 6.8, 7.4), (3.4, 12.4, 7.4, 8.0), (11.2, 19.4, 8.0, 8.4)):
            a, c = O(hp, x + sway * y0 / 60.0, y0), O(hp, x * 1.04 + sway * y1 / 60.0, y1)
            _tube(b, a, c, w0, w1, m, tones=(1, 2, 3, 3, 4, 5, 3))
            u = unit(a, c)
            v = (-u[1], u[0])
            F.inlay(b, [(c[0] - v[0] * w1 * 0.98, c[1] - v[1] * w1 * 0.98), (c[0] + v[0] * w1 * 0.98, c[1] + v[1] * w1 * 0.98)], GOLD, 4)
            rock(b, lerp2(a, c, 0.4), 1.1, 1.1, t, GOLD, seed=int(x + y0) + 70, tone=4, bevel=0.5, cut0=0.4, ao=0)
    # The tabard: red, edged in gold, a gold sword on it.
    tab = [(-6.0, -4.6), (9.6, -4.6), (10.0, 24.0), (7.4, 31.0), (5.2, 26.5), (1.8, 34.5), (-1.6, 27.0), (-4.4, 31.5), (-6.4, 24.0)]
    tq = [(x + sway * max(0.0, y) / 30.0, y) for x, y in tab]
    flat(b, Os(hp, [(x * 1.14 + 0.3, y + (1.4 if y > 10 else -0.4)) for x, y in tq]), GOLD, tone=4, band=0.0, ao=1)
    flat(b, Os(hp, tq), CAPE, tone=3, band=0.7, ao=0)
    for x0, x1, tone in ((-6.0, -3.4, 4), (6.6, 9.6, 2)):
        face(b, Os(hp, [(x0 + sway * 0.2, -3.6), (x1 + sway * 0.2, -3.6), (x1 + sway * 0.8, 23.0), (x0 + sway * 0.8, 23.0)]), CAPE, tone)
    sx = 1.7 + sway * 0.3
    F.inlay(b, Os(hp, [(sx, -1.5), (sx, 20.0)]), GOLD, 4)
    F.inlay(b, Os(hp, [(sx + 0.6, 0.0), (sx + 0.6, 19.0)]), GOLD, 3)
    F.inlay(b, Os(hp, [(sx - 3.4, 3.4), (sx + 4.0, 3.4)]), GOLD, 4)
    F.inlay(b, Os(hp, [(sx - 1.0, -2.6), (sx + 1.6, -2.6)]), GOLD, 4)
    # The narrow blue banner at his far side.
    ban = [(-32.5, 12.5), (-24.0, 12.5), (-24.4, 30.0), (-28.2, 34.5), (-32.0, 30.0)]
    bq = [(x + sway * max(0.0, y - 12) / 40.0, y) for x, y in ban]
    flat(b, Os(n, bq), BLUE, tone=3, band=0.6, ao=1)
    F.inlay(b, Os(n, bq[1:4]), GOLD, 4)
    F.inlay(b, Os(n, [(-28.2, 16.0), (-28.2, 27.0)]), GOLD, 4)
    F.inlay(b, Os(n, [(-30.4, 19.0), (-26.0, 19.0)]), GOLD, 4)
    b.slab(O(n, -33.5, 12.6), O(n, -23.0, 12.6), 1.8, 1.8, GOLD, ao=0)


def _inside(x, y, poly):
    c = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / ((yj - yi) or 1e-9) + xi:
            c = not c
        j = i
    return c


def _head(b, J, p):
    h = J["head"]
    t = TURN[2]
    e = p["eye"]
    jd = max(0.0, p["jaw"]) * 2.6
    # The hood of iron behind the skull.
    hood = Os(h, [(-14.0, -18.0), (15.5, -18.0), (19.0, -8.0), (19.0, 4.0), (15.5, 13.0), (-13.5, 13.0), (-17.0, 4.0), (-17.0, -8.0)])
    flat(b, hood, IRON_F, tone=1, band=0.0, ao=1)
    F.inlay(b, hood[1:5], GOLD, 3)
    F.inlay(b, [hood[0]] + hood[7:4:-1], GOLD, 3)
    # The collar of white fur round it, a mane of locks.
    locks = ((-16.0, -6.0, -21.0, -12.5, 5.0), (18.0, -6.0, 23.0, -12.5, 5.0), (-16.5, -0.5, -24.5, -3.5, 6.2), (18.5, -0.5, 26.5, -3.5, 6.2),
             (-16.0, 5.0, -25.0, 5.5, 6.6), (18.0, 5.0, 27.0, 5.5, 6.6), (-14.0, 10.0, -22.0, 14.5, 6.2), (16.0, 10.0, 24.0, 14.5, 6.2),
             (-10.0, 13.0, -15.0, 20.0, 6.0), (12.0, 13.0, 17.0, 20.0, 6.0), (-16.5, -3.0, -21.0, 1.0, 4.4), (18.5, -3.0, 23.0, 1.0, 4.4),
             (-15.0, 8.0, -19.5, 11.5, 4.4), (17.0, 8.0, 21.5, 11.5, 4.4))
    _fur(b, [O(h, x0, y0) for x0, y0, _, _, _ in locks], [O(h, x1 + (F.rnd(i) - 0.5) * 2.0, y1 + (F.rnd(i + 3) - 0.5) * 2.0)
                                                         for i, (_, _, x1, y1, _) in enumerate(locks)],
         [w for _, _, _, _, w in locks], tone=3)
    # The skull: a broad cranium cut in faces, hollow at the temples, the
    # cheekbones standing out, a crack down its brow.
    skull = Os(h, [(-11.6, -15.5), (12.8, -15.5), (13.8, -8.5), (12.8, -2.5), (11.2, 1.2), (9.0, 3.6), (-7.4, 3.6), (-9.8, 1.2),
                   (-11.6, -2.5), (-12.6, -8.5)])
    b.chisel(O(h, -3.0, -8.4), skull, BONE, up=0.55, bias=0.12, ridge=False, sep=True, ao=1)
    for x, a in ((-9.2, 0.25), (11.0, -0.25)):
        rock(b, O(h, x, 0.4), 2.8, 2.4, t + a, BONE, seed=63 if x < 0 else 65, tone=4 if x < 0 else 3, bevel=0.42, ao=0, cut0=0.32)
    b.tone_path(Os(h, [(-1.2, -15.2), (0.2, -12.6), (-1.8, -10.4)]), 1)
    # Its grin: a dark mouth, long teeth above and below, the jaw under them.
    face(b, Os(h, [(-7.0, 3.2), (9.2, 3.2), (8.8, 12.6 + jd), (-6.6, 12.6 + jd)]), HOLLOW, 1, sep=True)
    for i, x in enumerate((-5.6, -3.4, -1.2, 1.0, 3.2, 5.4, 7.6)):
        ln = 5.6 - 0.9 * abs(i - 3) / 3
        flat(b, Os(h, [(x - 0.95, 3.4), (x + 0.95, 3.4), (x + 0.8, 3.4 + ln), (x - 0.7, 3.6 + ln)]), BONE, tone=4 if i < 4 else 3, band=0.7, ao=0)
    rock(b, O(h, 1.0, 15.0 + jd), 8.6, 3.6, t, BONE, seed=67, tone=3, bevel=0.38, ao=1, cut0=0.36)
    for i, x in enumerate((-4.4, -2.2, 0.0, 2.2, 4.4, 6.6)):
        ln = 4.4 - 0.8 * abs(i - 2.5) / 2.5
        flat(b, Os(h, [(x - 0.9, 13.0 + jd), (x + 0.9, 13.0 + jd), (x + 0.75, 13.0 + jd - ln), (x - 0.65, 13.0 + jd - ln)]), BONE,
             tone=3 if i < 3 else 2, band=0.0, ao=0)
    # A hole for a nose; deep sockets under a heavy brow, burning green.
    face(b, Os(h, [(-1.2, -0.2), (-0.4, -1.6), (1.0, -0.8), (2.4, -1.6), (3.2, -0.2), (1.0, 2.6)]), HOLLOW, 1, sep=True)
    for x in (-5.6, 7.0):
        sock = Os(h, [(x - 4.6, -6.6), (x - 2.0, -9.4), (x + 2.6, -9.2), (x + 4.6, -6.0), (x + 3.4, -2.2), (x - 2.8, -2.0)])
        face(b, sock, HOLLOW, 1, sep=True)
        b.tone_path(Os(h, [(x - 4.4, -7.4), (x - 1.8, -10.2), (x + 2.6, -10.0)]), 5)
    eye(b, O(h, -5.6, -5.8), e, HI, MID, DEEP, K, spill=16, pattern=EYE)
    eye(b, O(h, 7.0, -5.8), e, HI, MID, DEEP, K, spill=16, pattern=EYE)
    # The crown: a band of gold set with stones, its points tipped.
    faces = [(Os(h, [(-18.6, -20.6), (12.8, -20.4), (13.4, -15.2), (-2.2, -14.2), (-19.0, -15.4)]), 4, 0)]
    for x, top, w in CROWN:
        foot = -20.2
        faces.append((Os(h, [(x - w / 2, foot), (x, top), (x, foot)]), 5, 1))
        faces.append((Os(h, [(x, foot), (x, top), (x + w / 2, foot)]), 3, 1))
    part(b, faces, GOLD, ao=1)
    F.inlay(b, Os(h, [(-18.4, -19.8), (12.6, -19.6)]), GOLD, 5)
    F.inlay(b, Os(h, [(-18.6, -15.8), (-2.2, -14.8), (13.0, -15.8)]), GOLD, 2)
    for x, top, w in CROWN:
        rock(b, O(h, x, top - 0.4), 1.1, 1.1, t, GOLD, seed=int(x * 3) + 80, tone=4, bevel=0.5, cut0=0.4, ao=0)
    for x, y, m, s in ((-15.4, -17.6, BLUE, 1.5), (-6.4, -17.2, GEM, 1.5), (2.0, -17.4, GEM, 1.9), (9.6, -17.6, BLUE, 1.5), (2.0, -25.2, GEM, 1.3)):
        _diamond(b, O(h, x, y), s, s * 1.2, m, 4)


def _upper(b, J, near, p):
    sh, el = (J["sh_n"], J["el_n"]) if near else (J["sh_f"], J["el_f"])
    _tube(b, sh, el, 7.6, 6.6, IRON if near else IRON_F)


def _lower(b, J, near, p):
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    m = IRON if near else IRON_F
    u = unit(el, hd)
    v = (-u[1], u[0])
    # The vambrace, flaring to a gold cuff; a dome at the elbow.
    wr = lerp2(el, hd, 0.8)
    _tube(b, el, wr, 6.0, 7.4, m)
    _ring(b, el, hd, 0.76, 7.8)
    _dome(b, el, 0.0, 2.8, 6.8, 7.0, m, ao=1)
    if near or p["two"]:
        # A fist on the hilt.
        g = hd
        rock(b, (g[0] - u[0] * 0.5, g[1] - u[1] * 0.5), 6.6, 5.6, ang_of(el, hd), m, seed=93, tone=3, bevel=0.4, cut0=0.36, chip=0.1)
        d = J["d"]
        for k in range(3):
            q = (g[0] + d[0] * (k - 1) * 2.9 + v[0] * 2.9, g[1] + d[1] * (k - 1) * 2.9 + v[1] * 2.9)
            rock(b, q, 1.9, 1.7, ang_of(el, hd), m, seed=95 + k, tone=4, bevel=0.5, cut0=0.35, ao=0)
        return

    def H2(a, s):
        return (hd[0] + u[0] * a + v[0] * s, hd[1] + u[1] * a + v[1] * s)

    # An open hand of iron, clawed, hanging.
    for i in (0, 3, 1, 2):
        off = (i - 1.5) * 3.1
        ln = (7.6, 8.6, 9.2, 8.0)[i]
        bough(b, [H2(1.8, off), H2(1.8 + ln * 0.55, off * 1.15), H2(1.8 + ln, off * 1.1 - 1.6)], [3.2, 2.4, 0.9], m, ao=1)
    rock(b, H2(1.0, 0.0), 5.8, 4.8, ang_of(el, hd), m, seed=97, tone=3, bevel=0.4, cut0=0.34, chip=0.1)
    bough(b, [H2(-0.6, -5.4), H2(3.0, -7.4), H2(6.2, -6.6)], [2.8, 2.1, 0.9], m, ao=1)


def _sword(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = H.reach(b, g, d, R.blade, side=2.0, past=1.5, floor=2.0, extra=((-13.0, 8.4), (-13.0, -8.4)))
    # The grip, wound, and its pommel.
    bough(b, [at(-15.0), at(11.0)], [3.4, 3.2], WOOD, ao=1)
    for k in (-11.0, -7.0, -3.0, 1.0, 5.0):
        b.slab(at(k), at(k + 1.0), 3.8, 3.8, GOLD, ao=0)
    rock(b, at(-16.6), 2.9, 2.9, TURN[2], GOLD, seed=101, tone=4, bevel=0.4, cut0=0.42, ao=1)
    _diamond(b, at(-16.6), 1.1, 1.3, GEM, 4)
    # The blade: broad steel, a ridge down it, its edge ground bright.
    base, shoulder = 13.2, L - 13.0
    up = [at(base, -8.2), at(shoulder, -7.2), at(L, 0.0)]
    dn = [at(L, 0.0), at(shoulder, 7.2), at(base, 8.2)]
    lit_up = -(-n[0] * 0.62 - n[1] * 0.78) > -(n[0] * 0.62 + n[1] * 0.78)
    tu, td = (4, 2) if lit_up else (2, 4)
    part(b, [(up + [at(base, 0.0)], tu, 0), (dn + [at(base, 0.0)], td, 0)], BLADE, ao=2)
    b.tone_line(at(base + 2.0, 0.0), at(L * 0.78, 0.0), 1)
    sl = -1 if lit_up else 1
    b.tone_line(at(base + 2.0, 7.6 * sl), at(shoulder, 6.6 * sl), 6)
    b.tone_line(at(base + 2.0, -7.6 * sl), at(shoulder, -6.6 * sl), 3)
    for a, s in ((L * 0.48, 7.8), (L * 0.7, -7.0), (L * 0.34, -8.0)):
        face(b, [at(a - 1.2, s), at(a + 1.2, s), at(a, s * 0.78)], BLADE, 1)
    # Blood over it.
    for k, (f, s0, r) in enumerate(((0.46, 0.4, 5.2), (0.56, 2.4, 5.6), (0.66, -0.6, 5.0), (0.76, 1.6, 4.0), (0.85, -0.4, 3.0),
                                    (0.38, -3.6, 2.6), (0.62, -5.0, 2.2))):
        b.stain(*at(L * f, s0), r, r * 0.62, BLOOD, seed=3 + k * 4, ragged=0.28, shift=-1 if k % 3 == 2 else 0)
    for f, s0, ln in ((0.5, 5.6, 4.0), (0.62, 6.0, 5.0), (0.72, 5.0, 3.0)):
        b.tone_line(at(L * f, s0), at(L * f + 1.2, s0 + ln * 0.5), 1)
    # The guard: gold, its arms curling toward the blade, a stone in it.
    cross = [at(10.6, -10.4), at(12.6, -11.6), at(14.6, -10.2), at(13.6, -3.2), at(14.8, 0.0), at(13.6, 3.2), at(14.6, 10.2),
             at(12.6, 11.6), at(10.6, 10.4), at(11.8, 0.0)]
    part(b, [(cross[:5] + [cross[9]], 4, 0), (cross[4:10], 3, 0)], GOLD, ao=1)
    _diamond(b, at(12.6, 0.0), 1.6, 1.9, GEM, 4)


def draw(p):
    F.set_turn(p)
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (DEEP, 0.3)
    J = H.fallen(H.skeleton(p, R), p)
    b.shadow(J["hip"][0] + p["fall"] * 14, 58 + p["fall"] * 8, ry=7, alpha=85)
    _cape(b, J, p)
    _spears(b, J, p)
    _leg(b, J, False, p)
    raised = J["hand_f"][1] < J["sh_f"][1] - 6 and not p["two"]
    if not raised:
        _upper(b, J, False, p)
    _pauldron(b, J, False, p)
    if raised:
        _upper(b, J, False, p)
        _lower(b, J, False, p)
    if p["sword_behind"]:
        _sword(b, J, p)
    _leg(b, J, True, p)
    _torso(b, J, p)
    if not raised:
        _lower(b, J, False, p)
    _upper(b, J, True, p)
    _pauldron(b, J, True, p)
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
    if p["flame"]:
        H.flame(b, J["hand_f"], p, GEM, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9)
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return b.finish()


def _tune(a):
    """His sword hand hangs close by his side, as in the picture: the
    one-handed rest grip drawn in, the raised grips left as they are; his
    clawed hand hangs bent at his side, not straight down. He falls a little
    further left, so the crown and the spears in his back stay in frame."""
    for p in a["death"]:
        p["bx"] -= 10.0 * p["fall"]
    for row in a.values():
        for p in row:
            if not p["two"]:
                gx, gy = p["grip"]
                p["grip"] = (gx - 10.0 * min(1.0, max(0.0, (gx + 4.0) / 12.0)), gy)
                fx, fy = p["far_hand"]
                if fy > 30:
                    p["far_hand"] = (fx + 3.0, fy - 6.0)
    return a


ANIMS = _tune(H.anims())
