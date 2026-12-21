"""The Hollow King (hth-boss-design: a chunky, armoured brute).

Drawn from the user's example of him (December 2026). A dead king in black
armour trimmed with gold, turned to face you: his head is a grinning skull
with long teeth and green fire in its sockets, a hood of iron behind it and
a crown of gold set with blue and green stones on top, sunk in a collar of
white fur between two vast black pauldrons, each trimmed in gold, a round
gold boss at its front, fur hanging from under it. Behind him a fan of
iron-tipped stakes and spears stands out of his back, taller than his
crown. His breast is scaled in dark green round a great green gem burning
where his heart was; a belt with a gold buckle, a red tabard with a gold
sword on it, a narrow blue banner at his side. A blood-red cape hemmed in
gold, torn to rags, spreads behind him to the ground. He holds a broad
greatsword low at his side, its blade running with blood.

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
from bosses.facets import O, Os, TURN, ang_of, bough, clumps, eye, face, flat, front, lerp2, limb, part, rock, solid, unit
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=28.0, shin=28.0, torso=37.0, upper=20.0, fore=20.0, hip_up=52.0, blade=80.0,
          head=(0.0, -10.5), shoulder=28.0, feet=23.0, hips=14.0, two_hand=12.0)
K = R.k

IRON = mat("a4a8b4", "50535e", "1a1b22")       # his black armour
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
SPEARS = (((-46, 8), (-61, -26), 4.2, "stake"), ((-40, 6), (-51, -37), 4.4, "stake"), ((-34, 4), (-44, -46), 4.6, "stake"),
          ((-24, 4), (-31, -51), 4.6, "stake"), ((-16, 4), (-19, -40), 3.6, "spike"), ((22, 4), (27.5, -36), 3.4, "spike"),
          ((30, 6), (43.5, -26), 4.0, "spear"))
# Each pauldron, from its shoulder: the dome's outline, the peak its facets
# meet at, the lame under it, the gold boss on its front and the spike off
# its outer top (foot, tip).
PAULDRON_N = dict(shell=((-15.5, 9.5), (-16.0, 2.0), (-13.0, -6.0), (-7.0, -12.0), (0.0, -14.5), (8.0, -12.5), (14.5, -7.0),
                         (18.5, 0.0), (19.0, 7.0), (16.0, 11.0), (0.0, 12.5)),
                  peak=(-1.5, -5.5), lame=((-15.0, 8.0), (19.0, 6.5), (18.0, 14.0), (-14.0, 15.5)),
                  boss=(-11.0, 4.5), spike=((14.0, -8.0), (21.5, -17.0)))
PAULDRON_F = dict(shell=((-34.5, 11.5), (-35.5, 4.0), (-32.0, -5.0), (-25.0, -12.0), (-15.0, -15.5), (-5.0, -14.0), (3.0, -9.0),
                         (8.0, -2.0), (8.5, 5.0), (6.0, 10.0), (-12.0, 13.0)),
                  peak=(-17.0, -6.5), lame=((-35.0, 9.5), (8.0, 8.0), (7.0, 15.0), (-33.5, 16.5)),
                  boss=(1.0, 4.5), spike=((-30.0, -7.0), (-39.5, -14.5)))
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
    """The cape: from his shoulders to the ground, flaring wide behind him,
    torn into long rags, folded, hemmed in gold along its torn edges."""
    sf, sn, hip = J["sh_f"], J["sh_n"], J["hip"]
    sway = p["cape"]
    foot_y = G - 2 if p["fall"] < 0.5 else hip[1] + 22
    left = hip[0] - 70 - max(0.0, -sway) * 14 - p["walk"] * 3
    right = hip[0] + 48 + max(0.0, sway) * 6 - max(0.0, -sway) * 10
    lift_l = max(0.0, -sway) * 20
    tears = [3, 18, 6, 1, 9, 22, 4, 0, 14, 7, 19, 2, 11, 0, 16, 5, 12, 1, 8, 20, 3, 10, 0]
    hem = []
    for k, tear in enumerate(tears):
        f = k / (len(tears) - 1)
        hem.append((H.lerp(right, left, f), foot_y - tear - lift_l * f * f))
    pts = [(sn[0] - 6, sn[1] - 8), (sn[0] + 12, sn[1] + 4), (right - 4, H.lerp(sn[1], foot_y, 0.55))] + hem + \
          [(left + 6, H.lerp(sf[1], foot_y, 0.45) - lift_l * 0.6), (sf[0] - 18, sf[1] + 4), (sf[0] + 6, sf[1] - 8)]
    mask = b._polym([b.P(q) for q in pts])
    cx, cy = b.P((hip[0], sf[1] - 10))
    ang = np.arctan2(b.XX - cx, np.maximum(1.0, b.YY - cy))
    fold = np.floor(ang * 9.0).astype(int) % 3
    lit = np.select([fold == 0, fold == 1], [-0.1, 0.2], -0.45)
    mm = b.lay(mask, lit, CAPE)
    # Holes torn in it.
    for hx, hy, rx, ry in ((0.14, 0.8, 2.6, 3.6), (0.88, 0.74, 2.0, 2.8)):
        X0, Y0 = b.P((H.lerp(left, right, hx), H.lerp(sf[1], foot_y, hy)))
        hole = b._polym([(X0 - b.S(rx), Y0), (X0 - b.S(rx) * 0.3, Y0 - b.S(ry)), (X0 + b.S(rx), Y0 - b.S(ry) * 0.4),
                         (X0 + b.S(rx) * 0.6, Y0 + b.S(ry)), (X0 - b.S(rx) * 0.5, Y0 + b.S(ry) * 0.8)]) & mm
        b.tone[hole] = -1
        ring = hole.copy()
        ring[1:, :] |= hole[:-1, :]
        ring[:, 1:] |= hole[:, :-1]
        ring &= ~hole & (b.tone >= 0)
        b.tone[ring] = 0
    # Its gold hem: a band just inside its torn edges, below his hips.
    whole = b.tone >= 0
    inner = _erode(mm & whole, 2)
    band = inner & ~_erode(mm & whole, 4)
    low = b.P((0, hip[1] + 6))[1] if p["fall"] < 0.5 else 0
    band[:int(max(0, low)), :] = False
    b.recolour(band, GOLD)
    # Runes in gold over its far side.
    for i in range(4):
        x = H.lerp(left + 8, hip[0] - 22, i / 3)
        y = foot_y - 22 - (i % 2) * 6 - lift_l * ((x - right) / (left - right)) ** 2
        for a, c in (((x, y - 3), (x, y + 3)), ((x - 2, y - 1), (x + 2, y - 1)), ((x - 1.6, y + 2), (x, y + 3.4))):
            F.inlay(b, [a, c], GOLD, 3)


def _spears(b, J, p):
    """The stakes and spears in his back."""
    n = J["neck"]
    for foot, tip, w, kind in SPEARS:
        a, c = O(n, *foot), O(n, *tip)
        u = unit(a, c)
        L = math.dist(a, c)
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
        del L


def _fur(b, roots, tips, widths, tone=4, crevice=2):
    tufts = []
    for i, (r, t, w) in enumerate(zip(roots, tips, widths)):
        tufts.append((r, t, w, tone + (1 if F.rnd(i * 3 + 1) > 0.55 else 0) - (1 if F.rnd(i * 5 + 2) > 0.8 else 0), (F.rnd(i * 7) - 0.5) * 0.7))
    clumps(b, tufts, FUR, crevice=crevice)


def _leg(b, J, near, p):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    m = IRON if near else IRON_F
    o = 1 if near else -1
    t = TURN[2]
    # The thigh, a plate over it.
    limb(b, hp, kn, 8.4, m, seed=3 if near else 5, depth=3.0, frac=(0.0, 1.0), cut0=0.3, chip=0.2, bevel=0.36)
    # The greave, gold down its shin.
    an = O(ft, 0.0, -7.0)
    (gr, ga) = limb(b, kn, an, 6.6, m, seed=7 if near else 9, depth=3.0, frac=(0.1, 1.0), cut0=0.25, chip=0.2, bevel=0.36)
    F.inlay(b, [lerp2(kn, an, 0.3), lerp2(kn, an, 0.92)], GOLD, 3)
    # The sabaton: a broad iron foot, its toes in lames, gold at its cuff.
    rock(b, O(ft, 2.6 * o, -4.4), 13.0, 5.0, t, m, seed=11 if near else 13, tone=3, bevel=0.4, lift=(-0.1, 0.24), cut0=0.3, chip=0.2)
    for k, x in enumerate((-2.0, 4.0, 10.0) if near else (-10.0, -4.0, 2.0)):
        rock(b, O(ft, x + 3.0 * o, -2.0), 3.4, 2.4, t, m, seed=(17 if near else 19) + k, tone=3, bevel=0.5, ao=1, cut0=0.35)
    b.slab(O(ft, -7.0, -9.6), O(ft, 7.0, -9.6), 2.2, 2.2, GOLD, ao=1)
    # The knee: a cop of iron rimmed in gold.
    S = rock(b, O(kn, 0.0, -0.5), 6.8, 6.0, t + 0.15 * o, m, seed=23 if near else 29, tone=3, bevel=0.42, cut0=0.36, chip=0.2)
    lo = sorted(S, key=lambda q: q[1])[-4:]
    lo.sort(key=lambda q: q[0])
    F.inlay(b, lo, GOLD, 4)
    del gr, ga


def _pauldron(b, J, near, p):
    s = J["sh_n"] if near else J["sh_f"]
    P = PAULDRON_N if near else PAULDRON_F
    m = IRON
    t = TURN[2]
    shell = Os(s, P["shell"])
    lame = Os(s, P["lame"])
    # White fur hanging from under it.
    lx = [q[0] for q in P["lame"]]
    outer = max(lx) if near else min(lx)
    inner = (min(lx) + max(lx)) / 2
    y0 = max(q[1] for q in P["lame"]) - 2.0
    roots, tips = [], []
    for i in range(6):
        f = i / 5
        x = outer + (inner - outer) * f
        k = i + (3 if near else 9)
        roots.append(O(s, x, y0 - 1.0 * f))
        tips.append(O(s, x + (1.6 if near else -1.6) * (1 - f) + (F.rnd(k) - 0.5) * 2.0, y0 + 7.0 - 4.0 * f + 3.0 * F.rnd(k + 5)))
    _fur(b, roots, tips, [4.2, 4.6, 4.0, 4.4, 3.8, 3.4], tone=3)
    # The lame under the dome, rimmed in gold.
    flat(b, lame, m, tone=2, band=0.0, ao=1)
    F.inlay(b, [lame[3], lame[2]], GOLD, 4)
    F.inlay(b, [lerp2(lame[3], lame[0], 0.25), lerp2(lame[2], lame[1], 0.25)], GOLD, 3)
    # The dome, its facets meeting at its peak, gold round its rim and over
    # its crown.
    b.chisel(O(s, *P["peak"]), shell, m, up=0.5, bias=0.05 if near else -0.05, sep=True, ao=2)
    rim = shell[-3:] + shell[:2]
    F.inlay(b, rim, GOLD, 4)
    F.inlay(b, [(q[0], q[1] - 0.6) for q in rim], GOLD, 3)
    pk = O(s, *P["peak"])
    for i in (3, 5, 7):
        F.inlay(b, [lerp2(pk, shell[i], 0.35), lerp2(pk, shell[i], 0.85)], GOLD, 3)
    # Its spike.
    fo, tp = P["spike"]
    H.cone(b, O(s, *fo), O(s, *tp), 5.4, BLADE if near else IRON)
    # The gold boss on its front, a stone in it.
    bc = O(s, *P["boss"])
    rock(b, bc, 5.4, 5.4, t, GOLD, seed=41 if near else 43, tone=4, bevel=0.36, cut0=0.42, chip=0.1, ao=1)
    rock(b, bc, 3.2, 3.2, t + 0.4, m, seed=45, tone=2, bevel=0.3, cut0=0.42, chip=0.1, ao=0)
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
    tone = 1 + int(round(3 * core))
    _diamond(b, gc, 5.2, 7.0, GEM, max(1, min(4, tone)))
    if core > 0.2:
        b.glow(O(gc, -1.2, -2.0), HI, spill=20 * core, strength=0.45 * core)
    # The belt, its gold buckle with a green stone.
    bough(b, Os(hp, [(-18.0, -7.0), (-6.0, -8.2), (8.0, -8.0), (21.0, -6.6)]), [5.0, 5.2, 5.2, 4.8], WOOD, ao=1)
    for x in (-13.0, 12.0, 17.0):
        rock(b, O(hp, x, -7.6), 1.4, 1.4, t, GOLD, seed=int(x) + 50, tone=4, bevel=0.5, cut0=0.4, ao=0)
    rock(b, O(hp, 1.5, -7.4), 5.8, 4.6, t, GOLD, seed=53, tone=4, bevel=0.34, cut0=0.3, chip=0.2, ao=1)
    _diamond(b, O(hp, 1.5, -7.4), 2.0, 2.6, GEM, 4)
    # Plates hanging over his thighs, rimmed in gold.
    for pts, m in (([(-21.0, -4.5), (-8.5, -4.5), (-9.0, 13.0), (-14.0, 17.0), (-21.5, 12.5)], IRON_F),
                   ([(10.5, -4.5), (22.5, -4.5), (23.0, 12.0), (17.5, 16.5), (11.0, 13.0)], IRON)):
        q = [(x + sway * max(0.0, y) / 60.0, y) for x, y in pts]
        flat(b, Os(hp, q), m, tone=3, band=0.5, ao=1)
        F.inlay(b, Os(hp, q[2:] + q[:1]), GOLD, 4)
    # The tabard: red, edged in gold, a gold sword on it.
    tab = [(-7.6, -4.6), (11.0, -4.6), (11.4, 22.0), (2.0, 33.5), (-7.8, 22.0)]
    tq = [(x + sway * max(0.0, y) / 30.0, y) for x, y in tab]
    flat(b, Os(hp, [(x * 1.12 + 0.4, y + (1.4 if y > 10 else -0.4)) for x, y in tq]), GOLD, tone=4, band=0.0, ao=1)
    flat(b, Os(hp, tq), CAPE, tone=3, band=0.7, ao=0)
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
    flat(b, Os(h, [(-16.5, -16.0), (16.0, -16.0), (18.0, -3.0), (16.0, 10.0), (-15.5, 10.0), (-18.0, -3.0)]), IRON_F, tone=1, band=0.0, ao=1)
    # The collar of white fur round it.
    roots = [(-11.5, -5.0), (-12.5, 1.0), (-13.0, 7.0), (-12.0, 12.5), (12.0, -5.0), (13.0, 1.0), (13.5, 7.0), (12.5, 12.5)]
    tips = [(-17.5, -11.0), (-20.5, -4.0), (-21.5, 3.0), (-19.0, 11.5), (18.0, -11.0), (21.0, -4.0), (22.0, 3.0), (19.5, 11.5)]
    _fur(b, Os(h, roots), Os(h, tips), [4.4, 4.8, 4.6, 4.2, 4.4, 4.8, 4.6, 4.2], tone=3)
    # The skull: its crown, its cheeks, a crack.
    rock(b, O(h, 0.8, -6.4), 11.2, 9.2, t, BONE, seed=61, tone=4, bevel=0.3, lift=(-0.08, 0.18), cut0=0.4, chip=0.2, jit=0.04)
    rock(b, O(h, -9.4, -0.8), 3.0, 3.2, t + 0.2, BONE, seed=63, tone=3, bevel=0.42, ao=1, cut0=0.3)
    rock(b, O(h, 10.6, -1.0), 2.8, 3.0, t - 0.2, BONE, seed=65, tone=3, bevel=0.42, ao=1, cut0=0.3)
    b.tone_path(Os(h, [(-2.4, -15.2), (-1.0, -13.0), (-3.6, -10.6)]), 1)
    # Its grin: a dark mouth, long teeth above and below, the jaw under them.
    face(b, Os(h, [(-7.2, 0.4), (10.2, 0.2), (9.6, 7.2 + jd), (-6.6, 7.4 + jd)]), HOLLOW, 1)
    for x in (-4.6, -2.2, 0.2, 2.6, 5.0, 7.4):
        flat(b, Os(h, [(x - 0.9, 7.6 + jd), (x + 0.9, 7.6 + jd), (x + 0.7, 4.2 + jd), (x - 0.6, 4.0 + jd)]), BONE, tone=3, band=0.0, ao=0)
    for x in (-5.8, -3.5, -1.2, 1.1, 3.4, 5.7, 8.0):
        flat(b, Os(h, [(x - 1.0, 0.6), (x + 1.0, 0.6), (x + 0.8, 5.2), (x - 0.7, 5.4)]), BONE, tone=4, band=0.0, ao=0)
    rock(b, O(h, 1.8, 11.4 + jd), 7.6, 4.0, t, BONE, seed=67, tone=3, bevel=0.38, ao=1, cut0=0.32)
    # A hole for a nose; sockets under a scowling brow, burning green.
    face(b, Os(h, [(0.3, -1.4), (2.9, -1.4), (2.5, 0.8), (1.6, 1.5), (0.7, 0.8)]), HOLLOW, 1)
    face(b, Os(h, [(-7.6, -9.6), (-1.0, -7.6), (-0.6, -4.2), (-3.4, -3.2), (-7.2, -4.4)]), HOLLOW, 1, sep=True)
    face(b, Os(h, [(2.6, -7.6), (9.6, -9.8), (10.0, -4.6), (6.2, -3.2), (3.0, -4.2)]), HOLLOW, 1, sep=True)
    rock(b, O(h, -4.2, -10.4), 4.4, 1.5, t + 0.22, BONE, seed=69, tone=4, bevel=0.45, ao=1, cut0=0.2)
    rock(b, O(h, 6.4, -10.6), 4.4, 1.5, t - 0.22, BONE, seed=71, tone=4, bevel=0.45, ao=1, cut0=0.2)
    eye(b, O(h, -3.9, -6.3), e, HI, MID, DEEP, K, spill=16, pattern=EYE)
    eye(b, O(h, 6.2, -6.4), e, HI, MID, DEEP, K, spill=16, pattern=EYE)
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
    limb(b, sh, el, 6.0, IRON if near else IRON_F, seed=81 if near else 83, depth=3.0, frac=(0.0, 1.0), cut0=0.3, chip=0.2, bevel=0.36)


def _lower(b, J, near, p):
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    m = IRON if near else IRON_F
    u = unit(el, hd)
    v = (-u[1], u[0])
    # The vambrace, gold at its cuff.
    limb(b, el, hd, 5.4, m, seed=85 if near else 87, depth=3.0, frac=(0.0, 0.82), cut0=0.3, chip=0.2, bevel=0.36)
    cuff = lerp2(el, hd, 0.74)
    b.slab((cuff[0] - u[0] * 1.2, cuff[1] - u[1] * 1.2), (cuff[0] + u[0] * 1.2, cuff[1] + u[1] * 1.2), 12.6, 12.6, GOLD, ao=1)
    rock(b, el, 5.4, 4.8, ang_of(el, hd) + 0.3, m, seed=89 if near else 91, tone=3, bevel=0.42, cut0=0.36, chip=0.2, ao=1)
    if near or p["two"]:
        # A fist on the hilt.
        g = hd
        rock(b, (g[0] - u[0] * 0.5, g[1] - u[1] * 0.5), 5.4, 4.6, ang_of(el, hd), m, seed=93, tone=3, bevel=0.4, cut0=0.3, chip=0.2)
        d = J["d"]
        for k in range(3):
            q = (g[0] + d[0] * (k - 1) * 2.4 + v[0] * 2.4, g[1] + d[1] * (k - 1) * 2.4 + v[1] * 2.4)
            rock(b, q, 1.6, 1.4, ang_of(el, hd), m, seed=95 + k, tone=4, bevel=0.5, cut0=0.35, ao=0)
        return

    def H2(a, s):
        return (hd[0] + u[0] * a + v[0] * s, hd[1] + u[1] * a + v[1] * s)

    # An open hand of iron, clawed, hanging.
    for i in (0, 3, 1, 2):
        off = (i - 1.5) * 2.6
        ln = (6.6, 7.6, 8.0, 7.0)[i]
        bough(b, [H2(1.6, off), H2(1.6 + ln * 0.55, off * 1.15), H2(1.6 + ln, off * 1.1 - 1.4)], [2.6, 2.0, 0.8], m, ao=1)
    rock(b, H2(1.0, 0.0), 4.8, 4.0, ang_of(el, hd), m, seed=97, tone=3, bevel=0.4, cut0=0.3, chip=0.2)
    bough(b, [H2(-0.6, -4.6), H2(2.6, -6.4), H2(5.4, -5.6)], [2.4, 1.8, 0.8], m, ao=1)


def _sword(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = H.reach(b, g, d, R.blade, side=1.5, past=1.0, floor=2.0, extra=((-12.0, 6.4), (-12.0, -6.4)))
    # The grip, wound, and its pommel.
    bough(b, [at(-15.0), at(11.0)], [3.4, 3.2], WOOD, ao=1)
    for k in (-11.0, -7.0, -3.0, 1.0, 5.0):
        b.slab(at(k), at(k + 1.0), 3.8, 3.8, GOLD, ao=0)
    rock(b, at(-16.6), 2.9, 2.9, TURN[2], GOLD, seed=101, tone=4, bevel=0.4, cut0=0.42, ao=1)
    _diamond(b, at(-16.6), 1.1, 1.3, GEM, 4)
    # The blade: broad steel, a ridge down it, its edge ground bright.
    base, shoulder = 13.2, L - 12.0
    up = [at(base, -6.8), at(shoulder, -5.8), at(L, 0.0)]
    dn = [at(L, 0.0), at(shoulder, 5.8), at(base, 6.8)]
    lit_up = -(-n[0] * 0.62 - n[1] * 0.78) > -(n[0] * 0.62 + n[1] * 0.78)
    tu, td = (4, 2) if lit_up else (2, 4)
    part(b, [(up + [at(base, 0.0)], tu, 0), (dn + [at(base, 0.0)], td, 0)], BLADE, ao=2)
    b.tone_line(at(base + 2.0, 0.0), at(L * 0.78, 0.0), 1)
    sl = -1 if lit_up else 1
    b.tone_line(at(base + 2.0, 6.2 * sl), at(shoulder, 5.3 * sl), 6)
    b.tone_line(at(base + 2.0, -6.2 * sl), at(shoulder, -5.3 * sl), 3)
    for a, s in ((L * 0.48, 6.4), (L * 0.7, -5.8), (L * 0.34, -6.6)):
        face(b, [at(a - 1.2, s), at(a + 1.2, s), at(a, s * 0.78)], BLADE, 1)
    # Blood over it.
    for k, (f, s0, r) in enumerate(((0.44, 1.0, 3.0), (0.5, 2.2, 3.4), (0.57, 0.6, 3.2), (0.64, -1.4, 2.8), (0.7, -2.6, 2.4),
                                    (0.78, -0.8, 2.6), (0.86, 1.6, 2.0), (0.36, -4.0, 1.8))):
        b.stain(*at(L * f, s0), r, r * 0.7, BLOOD, seed=3 + k * 4, ragged=0.5, shift=-1 if k % 3 == 2 else 0)
    for f, s0 in ((0.52, 5.0), (0.66, 4.4), (0.8, 3.6)):
        b.tone_line(at(L * f, s0), at(L * f + 2.4, s0 + 1.6), 1)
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
    b.shadow(J["hip"][0] + p["fall"] * 24, 58 + p["fall"] * 20, ry=7, alpha=85)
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


ANIMS = H.anims()
