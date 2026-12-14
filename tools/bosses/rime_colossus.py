"""The Rime Colossus (hth-boss-design: a shaggy frost troll).

A troll grown huge in the high snows, hunched forward on long arms. Matted
white-blue fur hangs off its back and shoulders in long jagged tufts,
frozen into icicles at the ends; its belly is bare blue hide, scarred and
stitched. Two curled horns, a heavy brow over two small burning eyes, and a
jaw that drops open on two great upward tusks and a mouth of broken teeth,
a beard of icicles under it. A necklace of skulls on a rope round its neck.
It swings a frozen tree trunk, stones and an iron band bound into its head.

Moves (BossDB "rime_colossus"): the humanoid rows (humanoid.py).
"""
import math

from bosses import humanoid as H
from bosses import paint as B
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=26.0, shin=25.0, torso=36.0, upper=27.0, fore=26.0, hip_up=48.0, blade=74.0,
          head=(9.0, -7.0), shoulder=28.0, feet=20.0, hips=13.0, two_hand=13.0)
K = R.k
lerp, lerp2, pose, cone = H.lerp, H.lerp2, H.pose, H.cone

FUR = mat("c8d4e2", "7a8ca6", "36425e")
FUR_F = FUR.far(1)
HIDE = mat("7486a8", "424e70", "1e243c")
HIDE_F = HIDE.far(1)
HORN = mat("d8ccb0", "8e826a", "463e30")
TUSK = mat("f6eedc", "c4b698", "7a6c52")
BONE = mat("eae0c8", "aea28a", "6a604e")
ICE = mat("eefaff", "96d6f6", "3c80b8")
WOOD = mat("7e6248", "4a3828", "241a12")
ROPE = mat("b09a6c", "6e5c3c", "362c1c")
IRON = mat("7a7e8c", "444856", "202230")
STONE = mat("9a9a9c", "5c5c62", "2c2c32")
HOLLOW = mat("1e1420", "140c14", "08060a")
BLOOD = mat("8a2024", "561216", "2c060a")
HI = (236, 250, 255, 255)
MID = (150, 214, 255, 255)
DEEP = (60, 124, 212, 255)


def _tufts(b, pts, m, length, ang, seed, n=None, normal=(-0.3, -0.6)):
    """Jagged fur: a row of long tufts hanging along `pts`."""
    n = n or len(pts) - 1
    for i in range(n):
        a, c = pts[i], pts[i + 1]
        ln = length * (0.45 + 0.8 * ((i * 7 + seed) % 5) / 4)
        bend = ang + ((i * 5 + seed) % 3 - 1) * 14
        d = (math.cos(math.radians(bend)), math.sin(math.radians(bend)))
        mid = lerp2(a, c, 0.35 + 0.3 * ((i + seed) % 2))
        tip = (mid[0] + d[0] * ln, mid[1] + d[1] * ln)
        b.facet([a, c, tip], m, normal=normal, up=0.6, bias=-0.12 * ((i + seed) % 3), ao=0)
        if (i + seed) % 4 == 0:
            cone(b, lerp2(tip, ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2), 0.25), (tip[0], tip[1] + 5), 2.0, ICE)


def _mane(b, J, p):
    """The fur over its back, shoulders and down behind its arms."""
    n, sf, sn = J["neck"], J["sh_f"], J["sh_n"]
    sw = p["cape"] * 4
    top = [(sf[0] - 18, sf[1] + 22), (sf[0] - 16, sf[1] - 6), (n[0] - 10, n[1] - 18), (n[0] + 10, n[1] - 19), (sn[0] + 12, sn[1] - 8),
           (sn[0] + 18, sn[1] + 18), (sn[0] + 6, sn[1] + 36), (sf[0] - 4, sf[1] + 38)]
    b.facet(top, FUR_F, normal=(-0.3, -0.6), up=0.6, bias=-0.3)
    # Shaggy all round its outline, a few longer locks lit on top.
    _tufts(b, [lerp2(top[0], top[1], f) for f in (0, 0.33, 0.66, 1.0)], FUR_F, 12, 190, 2)
    _tufts(b, [lerp2(top[1], top[2], f) for f in (0, 0.25, 0.5, 0.75, 1.0)], FUR_F, 12, 230, 1)
    _tufts(b, [lerp2(top[3], top[4], f) for f in (0, 0.25, 0.5, 0.75, 1.0)], FUR_F, 12, 300, 3)
    _tufts(b, [lerp2(top[4], top[5], f) for f in (0, 0.33, 0.66, 1.0)], FUR_F, 12, 350, 2)
    for k in range(5):
        q = lerp2((sf[0] - 10, sf[1] + 4), (sn[0] + 8, sn[1] + 2), k / 4)
        b.tone_line(q, (q[0] + 2, q[1] + 18), 1)
    hang = [(sf[0] - 18 + k * 9.5, sf[1] + 30 + abs(k - 4) * 2) for k in range(9)]
    _tufts(b, [(x + sw, y) for x, y in hang], FUR_F, 16, 96, 1)


def _leg(b, J, near):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    fur = FUR if near else FUR_F
    hide = HIDE if near else HIDE_F
    b.slab(hp, kn, 23.0, 18.0, fur, bias=0.05)
    _tufts(b, [lerp2(hp, kn, f) for f in (0.55, 0.7, 0.85, 1.0)], fur, 9, 95 if near else 85, 3)
    b.slab(kn, (ft[0], ft[1] - 5), 17.0, 14.0, hide)
    f = ft
    out = 1 if near else -1
    b.plate([(f[0] - 11, f[1] - 9), (f[0] + 6, f[1] - 10), (f[0] + 13 * out + 1, f[1] - 3), (f[0] + 13 * out, f[1]), (f[0] - 12, f[1]),
             (f[0] - 13, f[1] - 4)], hide, tone=2)
    for c in range(4):
        x = f[0] - 9 + c * 5.5 + (3 if near else -1)
        b.facet([(x - 1.8, f[1] - 2), (x + 1.2 + out, f[1] + 1.5), (x + 1.8, f[1] - 2)], HORN, normal=(-0.5, -1), ao=0)
    # Bands of rope and fur wound round the shins.
    q = lerp2(kn, ft, 0.35)
    b.slab((q[0] - 9, q[1] - 1), (q[0] + 9, q[1] + 1), 3.0, 3.0, ROPE, ao=0)


def _torso(b, J, p):
    h, n = J["hip"], J["neck"]
    # The chest and the bare belly, hunched and heavy.
    belly = [(n[0] - 20, n[1] + 6), (n[0] - 6, n[1] - 2), (n[0] + 12, n[1] - 2), (n[0] + 24, n[1] + 8), (h[0] + 24, h[1] - 6),
             (h[0] + 18, h[1] + 6), (h[0] - 14, h[1] + 6), (h[0] - 20, h[1] - 6)]
    b.plate(belly, HIDE, tone=3)
    b.facet([(n[0] - 20, n[1] + 6), (n[0] - 6, n[1] - 2), (n[0] - 3, h[1] + 6), (h[0] - 14, h[1] + 6), (h[0] - 20, h[1] - 6)], HIDE,
            normal=(-0.6, 0.4), up=0.4, sep=False, ao=0)
    # Pecs and belly folds cut as planes.
    b.tone_line((n[0] - 14, n[1] + 14), (n[0] + 18, n[1] + 13), 1)
    b.tone_line((n[0] - 12, n[1] + 15), (n[0] + 16, n[1] + 14), 4)
    for y in (h[1] - 10, h[1] - 3):
        b.tone_line((h[0] - 14, y), (h[0] + 18, y - 1), 1)
    b.tone_line((n[0] + 3, n[1] + 16), (h[0] + 3, h[1] + 4), 1)
    # A long stitched scar across the belly; blood at one end.
    a0, a1 = (n[0] - 12, n[1] + 20), (h[0] + 16, h[1] - 6)
    b.tone_line(a0, a1, 0)
    for k in range(6):
        q = lerp2(a0, a1, 0.1 + k * 0.16)
        b.slab((q[0] - 1.5, q[1] - 2.2), (q[0] + 1.5, q[1] + 2.2), 1.0, 1.0, ROPE, ao=0, sep=False)
    b.streak((a1[0], a1[1] + 1), 8, BLOOD)
    # A loincloth of fur, tufted.
    _tufts(b, [(h[0] - 20 + k * 7.5, h[1] + 2 + abs(k - 3) * 0.4) for k in range(7)], FUR, 16, 92, 2)
    b.slab((h[0] - 20, h[1] + 1), (h[0] + 24, h[1] - 1), 4.0, 4.0, ROPE, ao=1)
    # Its glow: frost breath rising off the hide where it splits.
    core = p["core"]
    c = (n[0] + 6, n[1] + 24)
    if core > 0.2:
        b.facet([(c[0] - 2, c[1] - 6), (c[0] + 3, c[1] - 7), (c[0] + 4, c[1] + 6), (c[0] - 1, c[1] + 7)], ICE, normal=(-0.4, -0.6), bias=0.3 * core,
                sep=False, ao=0)
        b.glow(c, MID, spill=24 * core, strength=0.4 * core)


def _necklace(b, J, p):
    n = J["neck"]
    pts = [(n[0] - 18 + k * 4.5, n[1] + 8 + math.sin(k / 8 * math.pi) * 10) for k in range(9)]
    for i in range(len(pts) - 1):
        b.slab(pts[i], pts[i + 1], 1.8, 1.8, ROPE, ao=0)
    for k, (i, s) in enumerate(((1, 0.9), (4, 1.2), (7, 0.9))):
        x, y = pts[i]
        y += 4 * s
        out = [(x - 4 * s, y), (x - 3.4 * s, y - 3.4 * s), (x, y - 4.6 * s), (x + 3.6 * s, y - 3.4 * s), (x + 4.2 * s, y),
               (x + 3 * s, y + 2.6 * s), (x - 2.8 * s, y + 2.6 * s)]
        b.plate(out, BONE, tone=4, bevel=1, ao=1)
        b.facet([(x - 2.4 * s, y + 2.2 * s), (x + 2.6 * s, y + 2.2 * s), (x + 2 * s, y + 4.6 * s), (x - 1.8 * s, y + 4.6 * s)], BONE,
                normal=(0.2, 1), ao=0)
        for ex in (-1.8, 1.6):
            b.tone_px((x + ex * s, y - 0.4 * s), 0)
            b.tone_px((x + ex * s + 1 / K, y - 0.4 * s), 0)


def _arm(b, J, near, p, part="all"):
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    fur = FUR if near else FUR_F
    hide = HIDE if near else HIDE_F
    if part in ("all", "upper"):
        b.slab(sh, el, 21.0, 17.0, fur)
        _tufts(b, [lerp2(sh, el, f) for f in (0.2, 0.45, 0.7, 0.95)], fur, 10, 100, 5)
    if part == "upper":
        return
    b.slab(el, hd, 16.0, 17.0, hide)
    q = lerp2(el, hd, 0.4)
    b.slab((q[0] - 8, q[1] - 1), (q[0] + 8, q[1] + 1), 3.0, 3.0, ROPE, ao=0)
    f = hd
    b.plate([(f[0] - 10, f[1] - 6), (f[0] + 2, f[1] - 10), (f[0] + 11, f[1] - 4), (f[0] + 10, f[1] + 6), (f[0], f[1] + 10),
             (f[0] - 10, f[1] + 5)], hide, tone=3 if near else 2, bevel=1)
    for k in range(4):
        x = f[0] - 7 + k * 4.6
        b.facet([(x - 1.6, f[1] + 7), (x + 1.6, f[1] + 7), (x + 0.6, f[1] + 13)], HORN, normal=(-0.6, -0.5), ao=0)


def _head(b, J, p):
    h = J["head"]
    jaw = p["jaw"]
    # Horns curling back from the brow.
    for side, m in ((-1, HORN.far(1)), (1, HORN)):
        base = (h[0] + 9 * side, h[1] - 10)
        pts = [base, (base[0] + 10 * side, base[1] - 10), (base[0] + 18 * side, base[1] - 8), (base[0] + 22 * side, base[1] + 2)]
        for i in range(len(pts) - 1):
            b.slab(pts[i], pts[i + 1], 11.0 - i * 3.0, 8.0 - i * 2.6, m, ao=1)
            b.tone_line(lerp2(pts[i], pts[i + 1], 0.5), (lerp2(pts[i], pts[i + 1], 0.5)[0], lerp2(pts[i], pts[i + 1], 0.5)[1] + 3), 1)
        cone(b, pts[-1], (pts[-1][0] + 2 * side, pts[-1][1] + 7), 3.0, m)
    # The lower jaw, dropped open; the tusks rising out of it.
    jy = h[1] + 4 + jaw * 4
    b.facet([(h[0] - 8, h[1] + 1), (h[0] + 14, h[1]), (h[0] + 14, jy + 4), (h[0] - 7, jy + 4)], HOLLOW, normal=(1, 1), up=0, bias=-1, ao=0)
    if jaw > 0.5:
        b.glow((h[0] + 4, h[1] + 3 + jaw), MID, spill=10, strength=0.3)
    b.plate([(h[0] - 11, jy + 1), (h[0] + 16, jy), (h[0] + 15, jy + 9), (h[0] + 4, jy + 13), (h[0] - 9, jy + 10)], HIDE, tone=3)
    for k in range(5):
        x = h[0] - 5 + k * 4.2
        b.facet([(x, h[1] + 1), (x + 2.4, h[1] + 1), (x + 1.2, h[1] + 4 + (k % 2) * 2)], TUSK, normal=(-0.3, -1), bias=0.2, ao=0)
    for side, x in ((-1, h[0] - 7), (1, h[0] + 13)):
        b.facet([(x - 2.2, jy + 3), (x + 2.2, jy + 3), (x + 1.5 * side, jy - 11), (x + 0.5 * side, jy - 13)], TUSK, normal=(-0.6, -0.6), up=0.5,
                bias=0.15)
    for k in range(5):
        x = h[0] - 6 + k * 5
        cone(b, (x, jy + 10), (x + 0.5, jy + 18 + (k % 2) * 4), 3.2, ICE)
    # The skull: a heavy brow, a flat nose, a face pushed forward.
    b.plate([(h[0] - 12, h[1] + 3), (h[0] - 13, h[1] - 8), (h[0] - 5, h[1] - 14), (h[0] + 8, h[1] - 14), (h[0] + 15, h[1] - 7),
             (h[0] + 16, h[1] + 2)], HIDE, tone=3)
    b.facet([(h[0] - 14, h[1] - 6), (h[0] - 6, h[1] - 17), (h[0] + 8, h[1] - 17), (h[0] + 17, h[1] - 8), (h[0] + 17, h[1] - 6)], FUR,
            normal=(-0.3, -1), up=0.7, bias=-0.25)
    _tufts(b, [(h[0] - 14, h[1] - 7), (h[0] - 10, h[1] - 13), (h[0] - 5, h[1] - 17), (h[0] + 2, h[1] - 18), (h[0] + 9, h[1] - 17),
               (h[0] + 14, h[1] - 12)], FUR, 6, 260, 6)
    b.plate([(h[0] + 3, h[1] - 3), (h[0] + 9, h[1] - 3), (h[0] + 10, h[1] + 1), (h[0] + 2, h[1] + 1)], HIDE, tone=2, bevel=1, ao=0)
    for ex in (h[0] - 4, h[0] + 11):
        b.facet([(ex - 2.6, h[1] - 3.5), (ex + 2.6, h[1] - 4), (ex + 2.2, h[1] - 1.2), (ex - 2.2, h[1] - 1)], HOLLOW, normal=(1, 1), up=0,
                bias=-1, sep=False, ao=0)
    _tufts(b, [(h[0] - 14 + k * 4.4, h[1] - 7 - abs(k - 3.5) * 0.3) for k in range(8)], FUR, 5, 92, 4)
    H.eye(b, (h[0] + 11, h[1] - 2.6), p["eye"], HI, MID, DEEP, K, spill=18)
    H.eye(b, (h[0] - 4, h[1] - 2.4), p["eye"] * 0.6, HI, MID, DEEP, K, spill=0)
    b.tone_line((h[0] - 9, h[1] - 12), (h[0] - 5, h[1] - 5), 1)


def _club(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = H.reach(b, g, d, R.blade, side=16.0, past=10.0, floor=4.0)
    # A trunk thickening to its head, knotted, its branches lopped short.
    b.slab(at(-16, 0), at(L * 0.5, 0), 7.0, 10.0, WOOD)
    b.slab(at(L * 0.5, 0), at(L + 6, 0), 10.0, 18.0, WOOD)
    for k, s in ((0.3, 1), (0.62, -1), (0.8, 1)):
        q = at(L * k, 5 * s)
        b.slab(q, at(L * k + 6, 12 * s), 4.0, 3.0, WOOD, ao=1)
    for k in (0.2, 0.45, 0.7):
        b.tone_line(at(L * k, -4), at(L * k + 4, 3), 1)
    b.slab(at(L * 0.86, 0), at(L * 0.86 + 3, 0), 19.0, 19.0, IRON, ao=1)
    for s in (-7, 0, 7):
        b.rivet(at(L * 0.86 + 1.5, s))
    # Stones driven into its head, ice over all.
    for k, s, r in ((L - 2, -7, 4.0), (L + 2, 6, 4.5), (L - 8, 9, 3.5)):
        c = at(k, s)
        b.chisel(c, [(c[0] - r, c[1]), (c[0] - r * 0.3, c[1] - r), (c[0] + r, c[1] - r * 0.2), (c[0] + r * 0.4, c[1] + r)], STONE, ao=0)
    b.facet([at(L - 6, -9), at(L + 6, -10), at(L + 8, -2), at(L + 2, 0), at(L - 4, -4)], ICE, normal=(n[0], n[1]), up=0.6, bias=0.2, ao=0)
    for k in range(3):
        cone(b, at(L - 4 + k * 4, 9), at(L - 4 + k * 4, 16 + k % 2 * 3), 2.6, ICE)
    b.slab(at(-16, 0), at(-4, 0), 8.0, 8.0, ROPE, ao=0)
    b.stain(*at(L + 2, -2), 5, 4, BLOOD, seed=5)


def draw(p):
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (DEEP, 0.3)
    J = H.fallen(H.skeleton(p, R), p)
    b.shadow(J["hip"][0] + p["fall"] * 24, 48 + p["fall"] * 20, ry=7, alpha=85)
    _mane(b, J, p)
    _leg(b, J, False)
    raised = J["hand_f"][1] < J["sh_f"][1] - 6 and not p["two"]
    if not raised:
        _arm(b, J, False, p, "upper" if p["two"] else "all")
    if raised:
        _arm(b, J, False, p)
    if p["sword_behind"]:
        _club(b, J, p)
    _leg(b, J, True)
    _torso(b, J, p)
    if p["two"]:
        _arm(b, J, False, p, "lower")
    _head(b, J, p)
    _necklace(b, J, p)
    _arm(b, J, True, p, "upper")
    if p["smear"]:
        H.smear(b, J, p, ICE, HI, MID, DEEP, K)
    if not p["sword_behind"]:
        _club(b, J, p)
    _arm(b, J, True, p, "lower")
    if p["flame"]:
        H.flame(b, J["hand_f"], p, ICE, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9, ((214, 228, 244, 255), (150, 170, 196, 255), (244, 250, 255, 255)))
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return b.finish()


ANIMS = H.anims()
