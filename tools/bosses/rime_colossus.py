"""The Rime Colossus (hth-boss-design: a shaggy frost troll).

Drawn from the user's example of it (December 2026). A troll grown huge in
the high snows, its hide gone to grey-blue stone, hunched under a great
mantle of white fur that hangs over its shoulders and arms. Two ram's horns
curl out and down from its skull, a crest of ice between them; under a
heavy scowling brow two burning blue eyes, and a jaw that drops open on a
mouth lit blue from inside, white fangs top and bottom, a beard of fur
round it. Iron plates and ice spikes on its shoulders, a necklace of bone
charms and a skull. Iron bracers bound in gold, a skull on each and runes
burning on them; clawed fists. A leather belt with a gold buckle and
pouches, great fangs of ice hung from it over a fur loincloth; iron knee
plates and greaves, fur at the ankles, broad clawed feet. It swings a mace:
a block of steel, spiked and crusted with ice, on a haft wound in red.

Every part is laid in the body's own frame (O), so when it falls in death
the whole of it turns together.

Moves (BossDB "rime_colossus"): the humanoid rows (humanoid.py).
"""
import math

import numpy as np

from bosses import facets as F
from bosses import humanoid as H
from bosses import paint as B
from bosses.facets import O, Os, TURN, ang_of, block, bough, eye, face, flat, front, lerp2, light, limb, prism, rock, solid, unit
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=26.0, shin=25.0, torso=36.0, upper=27.0, fore=26.0, hip_up=48.0, blade=74.0,
          head=(8.0, -10.0), shoulder=28.0, feet=20.0, hips=13.0, two_hand=13.0)
K = R.k

HIDE = mat("8492aa", "48526a", "1c2232")     # its hide, gone to grey-blue stone
HIDE_F = HIDE.far(1)
FUR = mat("f4f8fc", "b2c2d6", "5a6c8a")
FUR_F = FUR.far(1)
HORN = mat("dcbc8a", "8e6a44", "46301a")
IRON = mat("7c8292", "404452", "181a22")
GOLD = mat("e8c272", "a27a36", "4a3214")
LEATHER = mat("a4743f", "643f22", "2e1c0e")
ICE = mat("ecfcff", "5cb6f2", "1a56ae", out="1c50aa")
GLOW = mat("eefcff", "7ed2ff", "2a7ede", glint="ffffff")
FANG = mat("f6fbff", "b4cce6", "566f8c")
BONE = mat("ece0c4", "b09e7c", "62543c")
STEEL = mat("e2e6ee", "8e96a4", "3c424e")
WRAP = mat("bc4a3a", "782620", "38100c")
WOOD = mat("7a5638", "4a3222", "22160c")
HOLLOW = mat("1e1826", "120e18", "08060c")
BLOOD = mat("9a2228", "5e1418", "2e080a")
HI = (236, 252, 255, 255)
MID = (120, 210, 255, 255)
DEEP = (40, 120, 220, 255)

# Fur draped over a shoulder from the neck, for the near side (mirrored
# for the far one): rows of clumps rooted along the ridge out to the
# shoulder, their tips falling outward and down, each (root, tip, width,
# tone); the outer fringe first, each row above lying over the one below.
MANTLE = (((22, 6), (24, 24), 7.5, 3), ((30, 5), (35, 23), 7.5, 3), ((37, 2), (46, 18), 7.5, 3), ((43, -2), (55, 9), 6.5, 3),
          ((47, -6), (60, -1), 5.5, 3),
          ((20, -1), (22, 14), 8.5, 4), ((27, -3), (32, 13), 8.5, 4), ((33, -5), (42, 8), 8.5, 4), ((38, -7), (50, 1), 7.5, 4),
          ((12, -8), (18, 4), 8.5, 4), ((17, -10), (27, -1), 8.5, 4), ((24, -11), (36, -5), 8.0, 5), ((31, -10), (44, -9), 7.0, 4))
# The collar of fur rising behind the head, from the neck.
COLLAR = (((-18, -2), (-26, -13), 9.0), ((-10, -4), (-14, -18), 9.5), ((-1, -5), (-1, -20), 9.5), ((8, -5), (12, -19), 9.5),
          ((16, -3), (24, -14), 9.0))
# The ruff round the face: clumps on the cheeks and under the jaw, from the
# head; the last lot drop with the jaw.
CHEEKS = (((-14, -2), (-19, 7), 7.0), ((-13, 4), (-17, 13), 7.0), ((15, -2), (20, 6), 6.5), ((14, 4), (18, 12), 6.5))
CHIN = (((-9, 15), (-11, 21), 7.0), ((-3, 16), (-3, 23), 7.5), ((4, 16), (5, 23), 7.5), ((10, 15), (13, 20), 6.5))
# The horns: the far one seen side on, the near one from in front.
HORN_PATH = ((-9, -11), (-15, -18), (-23, -22), (-31, -20), (-35.5, -13.5), (-35, -6), (-30.5, -2), (-26, -2.5))
HORN_W = (10.4, 10.4, 9.6, 8.6, 7.4, 6.0, 4.4, 2.2)
# Ice fangs hung from the belt: where along it, the tilt, the length, the width.
FANGS = ((-18, 7, 13, 5.6), (-9, 3, 17, 6.4), (0.5, 0, 19, 6.8), (10, -3, 17, 6.4), (19, -7, 13, 5.6))
EYE_L = ("dm     ",
         "mhhm   ",
         "dmhhhmd",
         " ddmmd ")
EYE_R = tuple(r[::-1] for r in EYE_L)


def _clumps(b, tufts, m, ao=1, crevice=2):
    """Clumps of fur laid in one go, each (root, tip, width, tone, curl): a
    lock swelling from its root and drawn to a point, bent by `curl`, lit
    along its side toward the light and darker toward its tip and where it
    grows out from under the one above. Each later clump lies over the
    earlier ones, a crevice where it overlaps them."""
    lit = np.full((b.h, b.w), F.LIT[3])
    ids = np.full((b.h, b.w), -1, np.int32)
    whole = np.zeros((b.h, b.w), bool)
    for g, (root, tip, w, tone, curl) in enumerate(tufts):
        u = unit(root, tip)
        L = math.dist(root, tip)
        n = (-u[1], u[0])

        def P(a, s):
            s = s + curl * a * a
            return (root[0] + u[0] * a * L + n[0] * s * w, root[1] + u[1] * a * L + n[1] * s * w)

        if F.rnd(g * 11 + w) > 0.45:   # forked at its tip, two locks
            pts = [P(-0.1, 0), P(0.04, -0.52), P(0.42, -0.56), P(0.8, -0.34), P(1.02, -0.14), P(0.74, 0.04), P(0.9, 0.3), P(0.42, 0.5),
                   P(0.04, 0.5)]
        else:
            pts = [P(-0.1, 0), P(0.04, -0.52), P(0.42, -0.56), P(0.76, -0.3), P(1, 0), P(0.76, 0.3), P(0.42, 0.56), P(0.04, 0.52)]
        mk = F.pmask(b, pts)
        if not mk.any():
            continue
        (rx, ry), (tx, ty) = b.P(root), b.P(tip)
        Lp = math.hypot(tx - rx, ty - ry) or 1.0
        ux, uy = (tx - rx) / Lp, (ty - ry) / Lp
        X, Y = b.XX[mk] - rx, b.YY[mk] - ry
        a = (X * ux + Y * uy) / Lp
        sv = (X * -uy + Y * ux) / b.S(w * 0.56) - curl * a * a / 0.56
        shade = sv * (-uy * -0.62 + ux * -0.78)
        lit[mk] = (F.LIT[tone] + 0.5 * shade - 0.4 * np.clip((a - 0.55) / 0.45, 0, 1) - 0.36 * np.clip((0.16 - a) / 0.16, 0, 1))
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


def _fur(b, c, tufts, m, o=1, tone=4, ao=1, sway=0.0, dy=0.0):
    """Clumps of fur from `c` (o = -1 mirrors them); `sway` swings the
    tips, `dy` drops the whole lot."""
    _clumps(b, [(O(c, rx * o, ry + dy), O(c, (tx + sway) * o, ty + dy), w, tone, (F.rnd(g * 3 + 1) - 0.5) * 0.5 * o)
                for g, ((rx, ry), (tx, ty), w) in enumerate(tufts)], m, ao=ao)


def _shoulder_fur(b, n, o, m, p):
    """The fur draped over a shoulder from the neck `n` (o = -1 for the far
    side, which the example shows the broader); `cape` swings the fringe."""
    sx = 1.0 if o > 0 else 1.12
    sw = p["cape"] * 4
    tufts = []
    for g, ((rx, ry), (tx, ty), w, tone) in enumerate(MANTLE):
        lift = sw * max(0.0, ty) / 24
        tufts.append((O(n, rx * o * sx, ry), O(n, (tx + lift) * o * sx, ty - lift), w, tone, (F.rnd(g * 5 + (o > 0)) - 0.5) * 0.6))
    _clumps(b, tufts, m)


def _spike(b, base, ang, ln, w, p, frame=True):
    """An ice spike, and its light."""
    tip = prism(b, base, ang, ln, w, ICE, frame=frame)
    if p["core"] > 0.2:
        light(b, lerp2(base, tip, 0.4), MID, ln * 0.4 * p["core"], 0.2)
    return tip


def _collar(b, J, p):
    _fur(b, J["neck"], COLLAR, FUR_F, tone=3, sway=p["cape"] * 2)


def _mantle(b, J, near, p):
    """A shoulder: a boulder of stony hide, spikes of ice grown out of it
    behind, the fur draped over all."""
    n = J["neck"]
    o = 1 if near else -1
    s = J["sh_n"] if near else J["sh_f"]
    m = HIDE if near else HIDE_F
    if not near:
        _spike(b, O(s, -10, -8), -132, 20.0, 7.5, p)
        _spike(b, O(s, -17, -1), -166, 12.0, 5.0, p)
    rock(b, O(s, 5 * o, 3), 15.0, 12.5, TURN[2] + 0.2 * o, m, seed=17 if near else 19, cut0=0.4, chip=0.4)
    _shoulder_fur(b, n, o, FUR if near else FUR_F, p)
    if near:
        _spike(b, O(s, 9, -8), -42, 13.0, 5.6, p)
        _spike(b, O(s, 15, -4), -14, 10.0, 4.6, p)
    if near:
        b.stain(*O(n, 27, 4), 3, 2, BLOOD, seed=3)
    else:
        b.stain(*O(n, -21, -2), 3, 2, BLOOD, seed=7)


def _torso(b, J, p):
    n, hp = J["neck"], J["hip"]
    t = TURN[2]
    # The chest and belly, plates of stony hide.
    rock(b, O(n, 1.0, 16.0), 25.0, 18.0, t, HIDE, seed=3, bevel=0.28, cut0=0.36, chip=0.3)
    rock(b, O(hp, -9.5, -12.0), 11.5, 7.4, t + 0.08, HIDE, seed=5, bevel=0.4, lift=(-0.1, 0.24), cut0=0.36, chip=0.4)
    rock(b, O(hp, 10.5, -12.5), 12.0, 7.4, t - 0.06, HIDE, seed=7, bevel=0.4, lift=(-0.1, 0.24), cut0=0.36, chip=0.4)
    rock(b, O(n, -11.5, 10.0), 12.6, 10.4, t + 0.12, HIDE, seed=11, bevel=0.42, lift=(-0.1, 0.24), cut0=0.4, chip=0.4)
    rock(b, O(n, 13.5, 9.6), 13.0, 10.4, t - 0.1, HIDE, seed=13, bevel=0.42, lift=(-0.1, 0.24), cut0=0.4, chip=0.4)
    for k, (x, y, w, h) in enumerate(((-3.0, -21.5, 6.6, 4.8), (7.0, -22.0, 6.6, 4.8), (-13.0, -21.0, 5.6, 4.4), (16.5, -21.5, 5.6, 4.4))):
        rock(b, O(hp, x, y), w, h, t + 0.1 * (k - 1.5), HIDE, seed=101 + k, bevel=0.42, lift=(-0.1, 0.24), cut0=0.36, chip=0.5)
    c = p["core"]
    for pts in (((-16, 4), (-9, 9), (-11, 15)), ((9, 5), (14, 11), (12, 17)), ((-2, 21), (2, 26))):
        F.inlay(b, Os(n, pts), GLOW, 1 + int(round(2 * c)))
    if c > 0.2:
        light(b, O(n, 0, 16), MID, 12 * c, 0.18)
    # A loincloth of fur under the belt, between the thighs.
    _fur(b, hp, (((-17, 0), (-19, 14), 8.5), ((-8, 1), (-9, 17), 9.0), ((1, 1), (1, 18), 9.0), ((10, 0), (11, 17), 9.0),
                 ((19, -1), (21, 13), 8.0)), FUR_F, tone=3)
    # The belt: a gold buckle, a pouch either side.
    belt = Os(hp, [(-26.0, -6.0), (26.0, -8.6), (26.5, -2.0), (-25.5, 0.8)])
    solid(b, [belt], LEATHER, ao=2)
    front(b, belt, LEATHER, tone=3, band=0.6)
    for x, y in ((-22.0, -1.6), (23.5, -3.8)):
        pc = O(hp, x, y)
        block(b, Os(pc, [(-5.0, -2.6), (5.0, -3.0), (5.4, 0.0), (-5.0, 0.4)]), 6.5, LEATHER, tone=4, ao=2)
        face(b, Os(pc, [(-4.0, 0.6), (4.2, 0.2), (3.6, 3.4), (-3.4, 3.8)]), LEATHER, 2)
        b.rivet(O(pc, 0.2, 3.0))
    bc = O(hp, 2.5, -4.0)
    frame = Os(bc, [(-5.4, -4.0), (5.4, -4.4), (5.4, 3.6), (-5.4, 4.0)])
    solid(b, [frame], GOLD, ao=1)
    front(b, frame, GOLD, tone=4, band=0.6)
    face(b, Os(bc, [(-3.1, -2.1), (3.1, -2.4), (3.1, 1.8), (-3.1, 2.1)]), LEATHER, 1, sep=True)
    b.slab(O(bc, -3.1, 0), O(bc, 1.9, -0.1), 1.3, 1.3, GOLD, ao=0)
    # Fangs of ice hung from it.
    for x, tilt, ln, w in FANGS:
        y = -1.6 + (x + 26) / 52 * -2.4 + 1.6
        prism(b, O(hp, x, y + 1.0), 90 + tilt, ln, w, FANG, tones=(5, 4, 2), tip=0.55)


def _necklace(b, J, p):
    """A cord of bone charms round its neck, a skull hung in the middle."""
    n = J["neck"]
    cord = [O(n, -17 + k * 4.5, 8 + math.sin(k / 8 * math.pi) * 13) for k in range(9)]
    bough(b, cord, [1.8] * 9, LEATHER, ao=0)
    for i, r, m in ((1, 3.4, GOLD), (2, 2.2, BONE), (6, 2.2, BONE), (7, 3.4, GOLD)):
        c = O(cord[i], 0, r * 0.9)
        if m is GOLD:   # a medallion, a sign struck in it
            rock(b, c, r, r, TURN[2], GOLD, seed=97 + i, bevel=0.4, cut0=0.5, chip=0.1, ao=1, tone=4)
            b.tone_px(c, 1)
            b.tone_px(O(c, 0, -1.4), 2)
        else:           # a fang
            flat(b, Os(c, [(-r * 0.8, -r), (r * 0.8, -r), (0.3, r * 1.6)]), BONE, tone=4, band=0.0, ao=1)
    # The skull, and a long bone under it.
    sk = cord[4]
    bough(b, [O(sk, 0, 2), O(sk, 0.4, 9)], [2.6, 2.2], BONE, ao=1)
    rock(b, O(sk, 0.4, 9.6), 2.4, 1.6, TURN[2], BONE, seed=91, bevel=0.5, ao=1)
    rock(b, O(sk, 0, 0), 4.6, 4.2, TURN[2], BONE, seed=93, bevel=0.36, cut0=0.45, ao=1, tone=4)
    face(b, Os(sk, [(-2.8, 3.4), (2.8, 3.4), (2.2, 6.0), (-2.2, 6.0)]), BONE, 3, sep=True)
    for dx in (-1.6, 1.8):
        face(b, Os(sk, [(dx - 1.0, -0.6), (dx + 1.0, -0.6), (dx + 0.8, 1.2), (dx - 0.8, 1.2)]), HOLLOW, 1)


def _head(b, J, p):
    h = J["head"]
    jaw = p["jaw"]
    t = TURN[2]
    e = p["eye"]
    # The far horn first, behind the skull.
    _horn(b, h, -1, p)
    # The skull: a broad block of stony hide, a crest of ice on top.
    for k, (x, a, ln) in enumerate(((-7, -100, 6.0), (-3, -94, 8.0), (1.5, -86, 9.0), (6, -78, 7.5), (10, -70, 5.5))):
        _spike(b, O(h, x, -12.5 - (1.6 if k in (1, 2, 3) else 0)), a, ln, 4.2, p)
    rock(b, O(h, 0.0, -2.0), 16.5, 12.0, t, HIDE, seed=31, bevel=0.3, lift=(-0.06, 0.22), cut0=0.42, chip=0.4)
    b.tone_path(Os(h, [(-8, -12), (-6, -8), (-9, -4)]), 1)
    b.tone_path(Os(h, [(7, -12), (9, -7)]), 1)
    # The mouth, dropped open and lit blue from inside.
    jd = jaw * 4.0
    face(b, Os(h, [(-9.6, 4.4), (11.0, 3.8), (10.2, 10.6 + jd), (-8.8, 11.2 + jd)]), GLOW if e > 0.3 else HOLLOW, 1)
    light(b, O(h, 0.6, 7.2 + jd / 2), MID, 11 + 8 * jaw, (0.34 + 0.2 * jaw) * max(0.3, e))
    rock(b, O(h, 0.8, 13.8 + jd), 12.6, 3.8, t, HIDE, seed=33, bevel=0.4, ao=1, cut0=0.4)
    # Fangs: the great ones at the corners, small teeth between.
    for x, ln, w in ((-8.2, 6.0, 3.2), (-4.4, 3.0, 2.4), (-1.2, 3.4, 2.4), (2.0, 3.0, 2.4), (5.2, 3.4, 2.4), (8.8, 6.0, 3.2)):
        flat(b, Os(h, [(x - w / 2, 4.2), (x + w / 2, 4.1), (x + w * 0.18, 4.2 + ln)]), FANG, tone=4, band=0.0, ao=0)
    for x, ln, w in ((-6.6, 5.4, 3.0), (-2.6, 2.6, 2.2), (0.8, 2.8, 2.2), (4.2, 2.6, 2.2), (7.6, 5.4, 3.0)):
        flat(b, Os(h, [(x - w / 2, 11.0 + jd), (x + w / 2, 10.9 + jd), (x - w * 0.18, 11.0 + jd - ln)]), FANG, tone=3, band=0.0, ao=0)
    # A snout pushed forward, the brow heavy over it, scowling.
    rock(b, O(h, 1.0, 1.2), 5.6, 3.2, t, HIDE, seed=35, bevel=0.45, ao=1, cut0=0.4)
    for dx in (-1.4, 3.2):
        face(b, Os(h, [(dx - 0.8, 2.6), (dx + 0.8, 2.6), (dx + 0.8, 3.6), (dx - 0.8, 3.6)]), HOLLOW, 1)
    face(b, Os(h, [(-12.0, -4.6), (-3.0, -2.0), (-3.0, 1.0), (-11.4, 0.2)]), HOLLOW, 1, sep=True)
    face(b, Os(h, [(4.2, -2.0), (13.4, -4.6), (12.8, 0.2), (4.2, 1.0)]), HOLLOW, 1, sep=True)
    rock(b, O(h, -7.0, -5.6), 8.2, 3.0, t + 0.28, HIDE, seed=37, bevel=0.42, ao=1)
    rock(b, O(h, 8.6, -5.6), 8.2, 3.0, t - 0.28, HIDE, seed=39, bevel=0.42, ao=1)
    eye(b, O(h, -6.8, -1.0), e, HI, MID, DEEP, K, spill=14, pattern=EYE_L)
    eye(b, O(h, 8.4, -1.0), e, HI, MID, DEEP, K, spill=14, pattern=EYE_R)
    # The ruff round the face, and the near horn over all.
    _fur(b, h, CHEEKS, FUR, tone=4)
    _fur(b, h, CHIN, FUR, tone=4, dy=jd)
    _horn(b, h, 1, p)


def _horn(b, h, o, p):
    """A ram's horn curling out from the skull and back round under itself,
    ridged across; the far one seen side on, the near one foreshortened."""
    sx = 1.0 if o < 0 else -0.66
    pts = Os(h, [(x * sx + (0 if o < 0 else 1.5), y) for x, y in HORN_PATH])
    m = HORN.far(1) if o < 0 else HORN
    bough(b, pts, list(HORN_W), m, ao=1)
    for i in range(1, len(pts) - 2):
        a, c = pts[i], pts[i + 1]
        u = unit(a, c)
        v = (-u[1], u[0])
        for f in (0.3, 0.75):
            q = lerp2(a, c, f)
            w = HORN_W[i] * 0.42
            b.tone_line((q[0] - v[0] * w, q[1] - v[1] * w), (q[0] + v[0] * w, q[1] + v[1] * w), 1)


def _upper(b, J, near, p):
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    m = HIDE if near else HIDE_F
    limb(b, sh, el, 10.0, m, seed=3 if near else 5, depth=4.0, frac=(0.12, 0.9), cut0=0.4, chip=0.4)
    rock(b, el, 10.6, 9.6, ang_of(el, hd), m, seed=7 if near else 9, cut0=0.5, chip=0.4)


def _lower(b, J, near, p):
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    m = HIDE if near or not p["two"] else HIDE_F
    iron = IRON if near or not p["two"] else IRON.far(1)
    u = unit(el, hd)
    v = (-u[1], u[0])
    ang = ang_of(el, hd)
    ca, sa = math.cos(ang), math.sin(ang)
    fc = lerp2(el, hd, 0.5)

    def L(x, y):   # in the forearm's own frame: x across it, y along it
        return (fc[0] + x * ca - y * sa, fc[1] + x * sa + y * ca)

    # The bracer: a block of iron bound in gold, a skull on it, runes below.
    rock(b, fc, 12.4, 10.6, ang, iron, seed=19 if near else 23, bevel=0.34, cut0=0.22, chip=0.2)
    for y in (-8.4, 8.0):
        b.slab(L(-12.0, y), L(12.0, y), 2.6, 2.6, GOLD, ao=1)
    sk = L(-1.0, -2.0)
    rock(b, sk, 4.0, 3.6, ang, BONE, seed=95, bevel=0.36, cut0=0.45, ao=1, tone=4)
    for dx in (-1.4, 1.4):
        face(b, [L(-1.0 + dx - 0.8, -2.6), L(-1.0 + dx + 0.8, -2.6), L(-1.0 + dx + 0.7, -1.0), L(-1.0 + dx - 0.7, -1.0)], HOLLOW, 1)
    c = p["core"]
    for k in range(3):
        x0 = -7.0 + k * 5.0
        F.inlay(b, [L(x0, 2.6), L(x0, 6.2)], GLOW, 1 + int(round(2 * c)))
        F.inlay(b, [L(x0, 3.6), L(x0 + 2.0, 2.6)], GLOW, 1 + int(round(2 * c)))
    if c > 0.2:
        light(b, L(-2.0, 4.4), MID, 8 * c, 0.3)
    if near:
        # The fist round the haft.
        g, d = J["grip"], J["d"]
        nn = (-d[1], d[0])
        da = math.atan2(d[1], d[0])
        rock(b, (g[0] - nn[0] * 4.4, g[1] - nn[1] * 4.4), 9.4, 6.4, da, m, seed=79, ao=1, cut0=0.4)
        for i, al in enumerate((-6.0, -2.0, 2.0, 6.0)):
            rock(b, (g[0] + d[0] * al + nn[0] * 4.8, g[1] + d[1] * al + nn[1] * 4.8), 2.0, 3.0, da, m, seed=81 + i, bevel=0.5, ao=1)
        return
    pc = (hd[0] + u[0] * 4.0, hd[1] + u[1] * 4.0)
    rock(b, pc, 10.6, 9.4, ang, m, seed=83, cut0=0.42, chip=0.3)
    if p["two"]:
        return
    # A clawed fist: knuckles across its end, a claw out of each, the thumb.
    for i in range(4):
        k = (pc[0] + u[0] * 8.6 + v[0] * (i - 1.5) * 4.8, pc[1] + u[1] * 8.6 + v[1] * (i - 1.5) * 4.8)
        rock(b, k, 2.6, 3.0, ang, m, seed=85 + i, bevel=0.5, ao=1)
        tip = (k[0] + u[0] * 5.6 - v[0] * 0.8, k[1] + u[1] * 5.6 - v[1] * 0.8)
        flat(b, [(k[0] - v[0] * 1.3 + u[0] * 1.6, k[1] - v[1] * 1.3 + u[1] * 1.6), (k[0] + v[0] * 1.3 + u[0] * 1.6, k[1] + v[1] * 1.3 + u[1] * 1.6),
                 tip], HORN, tone=4, band=0.0, ao=0)
    rock(b, (pc[0] + u[0] * 2.4 - v[0] * 10.4, pc[1] + u[1] * 2.4 - v[1] * 10.4), 3.2, 4.8, ang + 0.3, m, seed=90, bevel=0.45, ao=1)


def _leg(b, J, near, p):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    m = HIDE if near else HIDE_F
    iron = IRON if near else IRON.far(1)
    t = TURN[2]
    limb(b, hp, kn, 13.0, m, seed=29 if near else 31, depth=4.0, frac=(0.02, 0.86), cut0=0.4, chip=0.4)
    an = O(ft, 0.0, -12.0)
    _, sang = limb(b, kn, an, 11.0, iron, seed=37 if near else 41, depth=4.0, frac=(0.25, 1.0), cut0=0.22, chip=0.3)
    q = lerp2(kn, an, 0.42)
    u = unit(kn, an)
    v = (-u[1], u[0])
    b.slab((q[0] - v[0] * 11.0, q[1] - v[1] * 11.0), (q[0] + v[0] * 11.0, q[1] + v[1] * 11.0), 2.6, 2.6, GOLD, ao=1)
    # The foot: broad, four great toes with claws, fur round the ankle.
    rock(b, O(ft, 0.6, -6.6), 14.8, 6.8, t, m, seed=43 if near else 47, bevel=0.42, lift=(-0.1, 0.28), cut0=0.3)
    for k, x in enumerate((-10.8, -3.6, 3.6, 10.8)):
        c = O(ft, x + (1.0 if near else -1.0), -2.8)
        rock(b, c, 3.8 if k in (1, 2) else 3.4, 3.4, t + (k - 1.5) * 0.06, m, seed=(51 if near else 57) + k, bevel=0.48, lift=(-0.1, 0.3),
             ao=1, cut0=0.45)
        flat(b, [O(c, -1.6, 2.0), O(c, 1.6, 2.0), O(c, 0.6 + (1.2 if near else -1.2), 4.6)], HORN, tone=4, band=0.0, ao=0)
    _fur(b, an, (((-9, -1), (-11, 4), 6.0), ((-3, 0), (-3, 6), 6.5), ((3, 0), (3, 6), 6.5), ((9, -1), (11, 4), 6.0)), FUR_F,
         tone=3 if near else 2)
    # The knee: a plate of iron.
    rock(b, kn, 11.2, 10.2, sang, iron, seed=61 if near else 67, cut0=0.45, chip=0.35, tone=3)
    b.rivet(O(kn, -1.0, -1.0))


def _mace(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])
    da = math.atan2(d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = H.reach(b, g, d, R.blade, side=17.0, past=13.0, floor=4.0,
                extra=((13, 17), (13, -17), (-9, 17), (-9, -17), (2, 23), (2, -23), (7, 23), (7, -23), (-3, 23), (-3, -23),
                       (26, 0), (25, 6), (26, -7), (22, 9), (22, -11)))
    # The haft, wound in red cord over leather.
    bough(b, [at(-15), at(L - 8)], [5.6, 5.8], WOOD, ao=2)
    for k in range(6):
        y0 = -11 + k * (L - 6) / 6.5
        b.slab(at(y0, -3.4), at(y0 + 2.6, 3.4), 1.8, 1.8, WRAP, ao=0)
    b.slab(at(-15), at(-3), 6.4, 6.4, LEATHER, ao=0)
    # The head: a block of steel, spiked along its edges, ice grown on it.
    rock(b, at(L + 2), 11.0, 15.0, da, STEEL, seed=71, bevel=0.32, lift=(-0.1, 0.22), cut0=0.18, chip=0.2, tone=3)
    b.slab(at(L - 7, -15), at(L - 7, 15), 2.4, 2.4, IRON, ao=1)
    for s in (-10, 0, 10):
        b.rivet(at(L - 7, s))
    for k, s, a in ((-4, -15, -96), (4, -15, -84), (-4, 15, 96), (4, 15, 84), (12, -10, -40), (12, 10, 40)):
        prism(b, at(L + 2 + k, s), math.degrees(da) + a, 7.0, 3.6, STEEL, frame=False, tones=(5, 3, 1), tip=0.6)
    for s, a, ln, w in ((-5, -8, 12, 6.0), (4, 10, 10, 5.0)):
        _spike(b, at(L + 12, s), math.degrees(da) + a, ln, w, p, frame=False)
    F.inlay(b, [at(L + 2, -8), at(L + 6, -3), at(L + 3, 3)], ICE, 4)
    b.stain(*at(L + 6, 4), 4, 3, BLOOD, seed=5)


def draw(p):
    F.set_turn(p)
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (DEEP, 0.3)
    J = H.fallen(H.skeleton(p, R), p)
    b.shadow(J["hip"][0] + p["fall"] * 24, 52 + p["fall"] * 20, ry=7, alpha=85)
    _collar(b, J, p)
    _leg(b, J, False, p)
    raised = J["hand_f"][1] < J["sh_f"][1] - 6 and not p["two"]
    if not raised:
        _upper(b, J, False, p)
    if p["sword_behind"]:
        _mace(b, J, p)
    _leg(b, J, True, p)
    _torso(b, J, p)
    _necklace(b, J, p)
    if not raised:
        _lower(b, J, False, p)
    _mantle(b, J, False, p)
    if raised:
        _upper(b, J, False, p)
        _lower(b, J, False, p)
    _upper(b, J, True, p)
    _mantle(b, J, True, p)
    # A fist raised overhead goes behind the head, and the mace with it, so
    # the face still shows.
    up = J["hand_n"][1] < J["sh_n"][1] and p["fall"] < 0.3
    if up:
        if not p["sword_behind"]:
            _mace(b, J, p)
        _lower(b, J, True, p)
    _head(b, J, p)
    if p["smear"]:
        H.smear(b, J, p, ICE, HI, MID, DEEP, K)
    if not up:
        if not p["sword_behind"]:
            _mace(b, J, p)
        _lower(b, J, True, p)
    if p["flame"]:
        H.flame(b, J["hand_f"], p, ICE, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9, ((214, 228, 244, 255), (150, 170, 196, 255), (244, 250, 255, 255)))
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return b.finish()


ANIMS = H.anims()
for row in ANIMS.values():
    for fr in row:
        # The free fist hangs out at its side, beside the thigh, as in the
        # example, not straight down over it.
        x, y = fr["far_hand"]
        if y > 20:
            fr["far_hand"] = (x - 10.0, y - 4.0)
for fr in ANIMS["death"]:
    # It falls forward, its horns, spikes and fur turned out ahead of it:
    # start it further back so the whole of it stays in the frame.
    f = fr["fall"]
    fr["bx"] -= 24.0 * f + 8.0 * math.sin(math.pi * f)
