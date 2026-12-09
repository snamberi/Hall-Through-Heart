"""The Sword Keeper (hth-boss-design: a tall, cold knight-guardian).

The last keeper of the Ninefold Blade: a knight grown to a giant inside
his pale blue steel, long dead and still on guard. His closed great helm
looks straight at you; behind its T-shaped visor burns cold blue light,
and when he roars the slit splits open into a mouth. A crown of broken
blade points is riveted round the helm. Nine swords stand fanned out
behind him like a halo, points outward: the blades of those who came for
his. One of them is run right through his chest, its hilt standing out in
front, its point out of his back; beside it his breastplate is torn open
on a keyhole of blue light. A long torn tabard with a gilt sword hangs over
a mail skirt; chains wrap his arms. He holds a straight greatsword cut with
glowing runes, as long as he is tall.

Moves (BossDB "sword_keeper"): the humanoid rows (humanoid.py): cleave,
slam, cast (cold fire in the raised hand), charge.
"""
import math

from bosses import humanoid as H
from bosses import paint as B
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=34.0, shin=33.0, torso=33.0, upper=22.0, fore=22.0, hip_up=65.0, blade=90.0,
          head=(1.0, -16.0), shoulder=25.0, feet=19.0, hips=11.0)
K = R.k
lerp, lerp2, pose, cone = H.lerp, H.lerp2, H.pose, H.cone

STEEL = mat("8e9cb4", "4a5672", "202640")
STEEL_F = STEEL.far(1)
DARK = mat("545a74", "2c3046", "141624")
DARK_F = DARK.far(1)
GILT = mat("eedca0", "b09a5a", "66522c")
CLOTH = mat("5468a8", "2c386e", "141a3a")
MAIL = mat("707a90", "3c4458", "1c2032")
MANTLE = mat("3e4c86", "222a58", "10142e")
BLADE = mat("dce4f0", "8e9aae", "424c62")
OLD = mat("8a8c94", "52545e", "2a2a32")
GRIP = mat("6a4e40", "40302a", "201814")
HOLLOW = mat("1a2032", "10141e", "080a12")
FROST = mat("eaf6ff", "8ec4ff", "3a6ed0")
RUST = mat("a8683c", "703c22", "3e1e14")
BLOOD = mat("7e1e22", "501016", "28060c")
HI = (232, 246, 255, 255)
MID = (140, 196, 255, 255)
DEEP = (58, 108, 206, 255)


def _halo(b, J, p):
    """Nine swords fanned out behind him, points outward."""
    n = J["neck"]
    c = (n[0] - 1, n[1] + 10)
    turn = -p["fall"] * 90
    for i in range(9):
        ang = math.radians(-168 + i * 19.5 + turn + math.sin(i * 1.7) * 3)
        ln = 46 + (i % 3) * 6 - abs(i - 4) * 2.5
        d = (math.cos(ang), math.sin(ang))
        nn = (-d[1], d[0])
        r0 = 22
        base = (c[0] + d[0] * r0, c[1] + d[1] * r0)
        tip = (c[0] + d[0] * (r0 + ln), c[1] + d[1] * (r0 + ln))
        m = OLD if i % 2 else BLADE.far(1)
        w = 3.2 if i % 3 else 3.8
        sh = lerp2(base, tip, 0.88)
        b.facet([(base[0] + nn[0] * w, base[1] + nn[1] * w), (sh[0] + nn[0] * w * 0.8, sh[1] + nn[1] * w * 0.8), tip,
                 (base[0], base[1])], m, normal=(nn[0], nn[1]), up=0.5)
        b.facet([(base[0], base[1]), tip, (sh[0] - nn[0] * w * 0.8, sh[1] - nn[1] * w * 0.8),
                 (base[0] - nn[0] * w, base[1] - nn[1] * w)], m, normal=(-nn[0], -nn[1]), up=0.5, sep=False, ao=0)
        g = lerp2(base, tip, 0.06)
        b.slab((g[0] + nn[0] * 7, g[1] + nn[1] * 7), (g[0] - nn[0] * 7, g[1] - nn[1] * 7), 2.4, 2.4, DARK_F, ao=1)
        if i % 3 == 1:
            b.stain(*lerp2(base, tip, 0.6), 3.5, 2.2, RUST, seed=i)
        if i % 4 == 0:
            b.glow(lerp2(base, tip, 0.4), DEEP)


def _pierce_back(b, J, p):
    """The point of the sword through his chest, out of his back."""
    n = J["neck"]
    a = (n[0] - 8, n[1] + 16)
    t = (n[0] - 34, n[1] + 30)
    b.facet([(a[0], a[1] - 3), (t[0], t[1]), (a[0] + 1, a[1] + 3)], OLD, normal=(-0.3, -1), up=0.5)
    b.stain(lerp(a[0], t[0], 0.5), lerp(a[1], t[1], 0.5), 5, 2, BLOOD, seed=4)


def _leg(b, J, near):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    st = STEEL if near else STEEL_F
    out = 1 if near else -1
    b.slab(hp, kn, 20.0, 16.0, st, bias=0.05)
    q = lerp2(hp, kn, 0.5)
    b.tone_line((q[0] - 7, q[1]), (q[0] + 7, q[1] - 1), 1)
    b.slab(kn, (ft[0], ft[1] - 5), 16.0, 12.0, st)
    b.tone_line(lerp2(kn, ft, 0.2), lerp2(kn, ft, 0.8), 5)
    k = kn
    cone(b, (k[0] + 5 * out, k[1] - 1), (k[0] + 13 * out, k[1] - 3), 4.0, DARK if near else DARK_F)
    b.plate([(k[0] - 7, k[1] - 6), (k[0], k[1] - 9), (k[0] + 7, k[1] - 6), (k[0] + 7, k[1] + 3), (k[0], k[1] + 7), (k[0] - 7, k[1] + 3)],
            st, tone=3 if near else 2)
    b.tone_line((k[0] - 5, k[1] - 5), (k[0] + 5, k[1] - 5), 1 if not near else 4)
    b.rivet((k[0], k[1] - 1))
    f = ft
    b.plate([(f[0] - 8, f[1] - 9), (f[0] + 6, f[1] - 9), (f[0] + 10 * out + 2, f[1] - 3), (f[0] + 15 * out, f[1]),
             (f[0] - 9, f[1]), (f[0] - 10, f[1] - 5)], st, tone=2)
    b.tone_line((f[0] - 6, f[1] - 5), (f[0] + 8 * out, f[1] - 4), 4)


def _skirt(b, J, p):
    """Mail to the knee under the tabard."""
    h = J["hip"]
    pts = [(h[0] - 20, h[1] - 4), (h[0] + 20, h[1] - 4), (h[0] + 24, h[1] + 22), (h[0] + 10, h[1] + 25), (h[0] - 10, h[1] + 25),
           (h[0] - 23, h[1] + 21)]
    b.facet(pts, MAIL, normal=(-0.3, -0.5), up=0.7)
    for k in range(5):
        y = h[1] + k * 5
        b.tone_line((h[0] - 20 - k * 0.6, y), (h[0] + 20 + k * 0.8, y + 1), 1)
        for x in range(-18, 20, 4):
            b.tone_px((h[0] + x + (k % 2) * 2, y + 2.5), 4)


def _tabard(b, J, p):
    h = J["hip"]
    t0 = (h[0] + 1, h[1] - 6)
    L = 46
    sw = p["cape"] * 3
    pts = [(t0[0] - 12, t0[1]), (t0[0] + 12, t0[1]), (t0[0] + 14 + sw, t0[1] + L - 4), (t0[0] + 9 + sw, t0[1] + L - 10),
           (t0[0] + 6 + sw, t0[1] + L + 2), (t0[0] + 1 + sw, t0[1] + L - 7), (t0[0] - 4 + sw, t0[1] + L), (t0[0] - 8 + sw, t0[1] + L - 9),
           (t0[0] - 14 + sw, t0[1] + L - 2)]
    b.facet(pts, CLOTH, normal=(-0.2, -0.3), up=0.9, bias=-0.1)
    b.facet([(t0[0] + 2, t0[1]), (t0[0] + 12, t0[1]), (t0[0] + 14 + sw, t0[1] + L - 4), (t0[0] + 9 + sw, t0[1] + L - 10),
             (t0[0] + 6 + sw, t0[1] + L + 2), (t0[0] + 2 + sw, t0[1] + L - 4)], CLOTH, normal=(1, 0.2), up=0.6, sep=False, ao=0)
    for xx in (-10.5, 10.5):
        b.tone_line((t0[0] + xx, t0[1] + 2), (t0[0] + xx * 1.15 + sw, t0[1] + L - 10), 5)
    # A gilt sword, point down.
    s = (t0[0] + 0.5, t0[1] + 5)
    b.facet([(s[0] - 1.6, s[1] + 6), (s[0] + 1.6, s[1] + 6), (s[0] + sw * 0.6, s[1] + 28), ], GILT, normal=(-0.4, -1), bias=0.2, ao=0)
    b.facet([(s[0] - 6, s[1] + 4.5), (s[0] + 6, s[1] + 4.5), (s[0] + 6, s[1] + 6.8), (s[0] - 6, s[1] + 6.8)], GILT, normal=(0, -1), ao=0)
    b.facet([(s[0] - 1.4, s[1]), (s[0] + 1.4, s[1]), (s[0] + 1.4, s[1] + 4.5), (s[0] - 1.4, s[1] + 4.5)], GILT, normal=(0, -1), bias=-0.2, ao=0)
    b.stain(t0[0] + sw, t0[1] + L - 3, 10, 4, BLOOD, seed=3, shift=-1)
    b.stain(t0[0] - 6, t0[1] + 18, 3, 6, RUST, seed=6)


def _torso(b, J, p):
    h, n = J["hip"], J["neck"]
    bot = h[1] - 2
    chest = [(n[0] - 21, n[1] + 1), (n[0] - 8, n[1] - 5), (n[0] + 10, n[1] - 5), (n[0] + 22, n[1] + 1), (n[0] + 20, n[1] + 16),
             (n[0] + 13, bot), (n[0] - 12, bot), (n[0] - 19, n[1] + 16)]
    b.plate(chest, STEEL, tone=2)
    b.plate([(n[0] + 1, n[1] - 5), (n[0] + 10, n[1] - 5), (n[0] + 22, n[1] + 1), (n[0] + 20, n[1] + 16), (n[0] + 13, bot), (n[0] + 1, bot)],
            STEEL, tone=3, sep=False, ao=0)
    b.tone_line((n[0] + 1, n[1] - 4), (n[0] + 1, bot - 1), 5)
    # Faulds: three bands round the waist.
    for k in range(3):
        y = bot - 7 + k * 4
        b.plate([(n[0] - 15 - k, y), (n[0] + 15 + k, y), (n[0] + 16 + k, y + 4), (n[0] - 16 - k, y + 4)], STEEL, tone=3 - k % 2, bevel=1, ao=1)
    for q in ((n[0] - 16, n[1] + 4), (n[0] + 18, n[1] + 4), (n[0] - 14, n[1] + 14), (n[0] + 16, n[1] + 14)):
        b.rivet(q)
    b.dent((n[0] + 13, n[1] + 9), 2.0)
    b.scratch((n[0] - 15, n[1] + 9), (n[0] - 9, n[1] + 13))
    # The keyhole wound, cold light inside.
    c = (n[0] - 5, n[1] + 11)
    hole = [(c[0] - 4, c[1] - 6), (c[0] + 1, c[1] - 9), (c[0] + 6, c[1] - 6), (c[0] + 5, c[1] - 1), (c[0] + 4, c[1] + 9), (c[0] - 3, c[1] + 9),
            (c[0] - 4, c[1] - 1)]
    b.facet(hole, DARK, normal=(0.4, 0.8), up=0.4, sep=False, ao=0)
    inner = [(x + (c[0] - x) * 0.25, y + (c[1] - y) * 0.2) for x, y in hole]
    core = p["core"]
    b.facet(inner, FROST if core > 0.3 else HOLLOW, normal=(-0.3, -0.6), up=0.4, bias=0.4 * core - 0.2, sep=False, ao=0)
    if core > 0:
        b.glow((c[0] + 1, c[1] - 1), MID, spill=26 * core, strength=0.45 * core)
        for dy in range(-3, 4):
            b.glow((c[0] + 1, c[1] + dy / K), HI if abs(dy) < 2 else MID)
    # The sword through his chest: the hilt standing out in front.
    a = (n[0] + 6, n[1] + 14)
    g = (n[0] + 17, n[1] + 6)
    b.slab(a, g, 3.0, 3.0, OLD, ao=1)
    gd = (g[0] - a[0], g[1] - a[1])
    L = math.hypot(*gd)
    u = (gd[0] / L, gd[1] / L)
    nn = (-u[1], u[0])
    b.slab((g[0] + nn[0] * 7, g[1] + nn[1] * 7), (g[0] - nn[0] * 7, g[1] - nn[1] * 7), 2.6, 2.6, DARK, ao=1)
    e = (g[0] + u[0] * 10, g[1] + u[1] * 10)
    b.slab(g, e, 2.6, 2.6, GRIP, ao=0)
    b.plate([(e[0] - 2.4, e[1] - 2.4), (e[0] + 2.4, e[1] - 2.4), (e[0] + 2.4, e[1] + 2.4), (e[0] - 2.4, e[1] + 2.4)], DARK, tone=3, bevel=1)
    b.streak((a[0] - 1, a[1] + 2), 9, BLOOD, width=2)
    # A gilt rim on the collar.
    b.tone_line((n[0] - 18, n[1] + 1), (n[0] - 8, n[1] - 4), 6)


def _pauldron(b, J, near):
    s0 = J["sh_n"] if near else J["sh_f"]
    st = STEEL
    o = 1 if near else -1
    c = (s0[0] + 2 * o, s0[1] - 2)

    def X(dx, dy):
        return (c[0] + dx * o, c[1] + dy)

    base = X(2, -8)
    cone(b, base, (base[0] + 14 * o, base[1] - 22), 6.5, BLADE if near else BLADE.far(1))
    for k in range(3):
        y = -6 + k * 7
        w = 15 + k * 3
        lame = [X(-12 + k, y - 5), X(2, y - 9 + k), X(w, y - 4), X(w + 3, y + 3), X(w - 2, y + 7), X(-10 + k, y + 5)]
        if o < 0:
            lame = lame[::-1]
        b.plate(lame, st, tone=3 if (near and k == 0) else 2)
        b.tone_line(X(-9 + k, y - 4), X(w - 1, y - 3), 6 if k == 0 else 5)
    for q in (X(-6, -4), X(8, -6), X(4, 3), X(12, 10)):
        b.rivet(q)
    b.ember([X(-8, 9), X(-4, 12)], HI, DEEP)


def _arm(b, J, near, p, part="all"):
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    st = STEEL if near else STEEL_F
    if part in ("all", "upper"):
        b.slab(sh, el, 13.0, 12.0, st)
        for f in (0.35, 0.6):
            q = lerp2(sh, el, f)
            b.slab((q[0] - 7, q[1] - 1), (q[0] + 7, q[1] + 1), 2.0, 2.0, MAIL.far(0 if near else 1), ao=0, sep=False)
    if part == "upper":
        return
    b.slab(el, hd, 12.0, 15.0, st)
    ax, ay = el[0] - sh[0], el[1] - sh[1]
    la = max(1e-3, math.hypot(ax, ay))
    bx, by = el[0] - hd[0], el[1] - hd[1]
    lb = max(1e-3, math.hypot(bx, by))
    cone(b, el, (el[0] + (ax / la + bx / lb) * 7, el[1] + (ay / la + by / lb) * 7), 4.0, DARK if near else DARK_F)
    b.plate([(el[0] - 5, el[1] - 4), (el[0] + 1, el[1] - 6), (el[0] + 6, el[1] - 3), (el[0] + 5, el[1] + 4), (el[0] - 2, el[1] + 5),
             (el[0] - 6, el[1] + 2)], st, tone=3 if near else 2, bevel=1)
    cuff = lerp2(el, hd, 0.7)
    b.tone_line((cuff[0] - 7, cuff[1] - 1), (cuff[0] + 7, cuff[1] - 3), 6)
    f = hd
    b.plate([(f[0] - 7, f[1] - 5), (f[0] + 2, f[1] - 8), (f[0] + 8, f[1] - 4), (f[0] + 8, f[1] + 4), (f[0] + 1, f[1] + 7),
             (f[0] - 7, f[1] + 4)], st, tone=3 if near else 2, bevel=1)
    for k in range(4):
        b.tone_px((f[0] - 4 + k * 2.8, f[1] - 3.5), 6)


def _head(b, J, p):
    h = J["head"]
    jaw = p["jaw"]
    # The crown of broken blade points round the helm.
    for dx, tall, lean in ((-10, 12, -0.35), (-5, 17, -0.15), (1, 21, 0.0), (7, 16, 0.2), (12, 11, 0.4)):
        base = (h[0] + dx, h[1] - 13)
        tip = (base[0] + tall * lean, base[1] - tall)
        b.facet([(base[0] - 2.2, base[1] + 2), tip, (base[0] + 0.2, base[1] + 2)], BLADE, normal=(-1, -0.3), bias=0.1)
        b.facet([(base[0] + 0.2, base[1] + 2), tip, (base[0] + 2.2, base[1] + 2)], BLADE, normal=(1, 0.2), sep=False, ao=0)
    # The great helm, its face turned to you.
    helm = [(h[0] - 12, h[1] + 13), (h[0] - 13, h[1] - 3), (h[0] - 11, h[1] - 13), (h[0] - 4, h[1] - 17), (h[0] + 7, h[1] - 17),
            (h[0] + 13, h[1] - 13), (h[0] + 14, h[1] - 3), (h[0] + 13, h[1] + 13), (h[0] + 1, h[1] + 16)]
    b.plate(helm, STEEL, tone=3)
    b.facet([(h[0] - 12, h[1] + 13), (h[0] - 13, h[1] - 3), (h[0] - 11, h[1] - 13), (h[0] - 4, h[1] - 17), (h[0] - 3, h[1] + 15)],
            STEEL, normal=(-0.6, 0.5), up=0.3, sep=False, ao=0)
    b.tone_line((h[0] + 2, h[1] - 16), (h[0] + 2, h[1] + 15), 5)
    b.plate([(h[0] - 13, h[1] - 14), (h[0] + 14, h[1] - 14), (h[0] + 14, h[1] - 10), (h[0] - 13, h[1] - 10)], GILT, tone=3, bevel=1)
    # The T of the visor: a slit across, and down to the mouth.
    b.facet([(h[0] - 10, h[1] - 6), (h[0] + 12, h[1] - 6.5), (h[0] + 12, h[1] - 3), (h[0] - 10, h[1] - 2.5)], HOLLOW, normal=(1, 1), up=0,
            bias=-1, sep=False, ao=0)
    mw = 1.6 + jaw * 1.4
    b.facet([(h[0] + 2 - mw, h[1] - 3), (h[0] + 2 + mw, h[1] - 3), (h[0] + 2 + mw + jaw, h[1] + 9 + jaw * 2.5),
             (h[0] + 2 - mw - jaw, h[1] + 9 + jaw * 2.5)], HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    if jaw > 0.7:
        for k in range(3):
            y = h[1] + 1 + k * 3
            b.tone_line((h[0] + 2 - mw - 0.3, y), (h[0] + 2 - mw + 1.4, y), 5)
            b.tone_line((h[0] + 2 + mw - 1.4, y), (h[0] + 2 + mw + 0.3, y), 5)
        b.glow((h[0] + 2, h[1] + 4), MID, spill=10 * p["eye"], strength=0.4)
    e = p["eye"]
    if e > 0.2:
        b.facet([(h[0] - 9, h[1] - 5.3), (h[0] + 11, h[1] - 5.8), (h[0] + 11, h[1] - 3.8), (h[0] - 9, h[1] - 3.4)], FROST,
                normal=(0, -1), bias=0.6 * e - 0.4, sep=False, ao=0)
        for x in range(-8, 11, 3):
            b.glow((h[0] + x, h[1] - 4.6), MID if x < 4 else HI)
        b.glow((h[0] + 2, h[1] - 4.6), MID, spill=26 * e, strength=0.5 * e)
    for k in range(3):
        for j in range(2):
            b.tone_px((h[0] + 7 + k * 2, h[1] + 3 + j * 3), 0)
    b.rivet((h[0] - 9, h[1] + 8))
    b.scratch((h[0] + 6, h[1] - 9), (h[0] + 11, h[1] + 1))
    e = p["eye"]
    H.eye(b, (h[0] + 6, h[1] - 4.8), e, HI, MID, DEEP, K)
    if e > 0.3:
        b.glow((h[0] - 5, h[1] - 4.5), DEEP)
        b.glow((h[0] - 4, h[1] - 4.5), MID)


def _sword(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = H.reach(b, g, d, R.blade, side=13.0, past=2.0)
    w = 8.0
    edge_a = [at(10, w), at(L * 0.82, w * 0.92), at(L, 0.0)]
    edge_b = [at(L, 0.0), at(L * 0.82, -w * 0.92), at(10, -w)]
    b.facet(edge_a + [at(L * 0.82, 0), at(10, 0)], BLADE, normal=n, up=0.55)
    b.facet([at(10, 0), at(L * 0.82, 0)] + edge_b, BLADE, normal=(-n[0], -n[1]), up=0.55, sep=False, ao=0)
    b.tone_line(at(11, 0.5), at(L - 2, 0.2), 6)
    b.tone_line(at(13, -2.4), at(L * 0.72, -2.4), 1)
    b.tone_line(at(13, 2.4), at(L * 0.72, 2.4), 1)
    for k in range(7):
        q = at(16 + k * 8.5, 0)
        b.glow(q, HI if k % 3 == 0 else MID)
        b.glow((q[0] + n[0] / K, q[1] + n[1] / K), DEEP)
    b.glow(at(L * 0.45, 0), HI, spill=8, strength=0.35)
    b.scratch(at(L * 0.5, -6), at(L * 0.58, -4))
    b.stain(*at(L * 0.62, 5), 4.5, 2.2, BLOOD, seed=9)
    # A wide down-swept guard with a blue stone, a long grip, a heavy pommel.
    b.plate([at(4, 16), at(9.5, 16), at(9.5, -16), at(4, -16)], DARK, tone=3, bevel=1)
    b.tone_line(at(5, 14), at(5, -14), 5)
    for s in (16, -16):
        cone(b, at(6.7, s * 0.95), at(6.7, s * 1.4), 4.6, GILT)
    b.chisel(at(6.5, 0), [at(4, -3), at(6.5, -4.5), at(9.5, -2.5), at(9.5, 2.5), at(6.5, 4.5), at(4, 3)], FROST, bias=0.4, ao=0)
    b.slab(at(-17, 0), at(4, 0), 5.5, 5.5, GRIP)
    for k in range(6):
        b.tone_line(at(-15 + k * 3.3, -2.5), at(-13.6 + k * 3.3, 2.5), 1)
    b.plate([at(-17, -4), at(-21, -6), at(-26, -4), at(-26, 4), at(-21, 6), at(-17, 4)], GILT, tone=3, bevel=1)
    b.tone_px(at(-21.5, 0), 6)


def _chains(b, J, near):
    sh, el = (J["sh_n"], J["el_n"]) if near else (J["sh_f"], J["el_f"])
    for f in (0.5, 0.8):
        q = lerp2(sh, el, f)
        for i in range(4):
            x = q[0] - 6 + i * 4
            b.slab((x, q[1] - 1 + i % 2), (x + 3.5, q[1] + 1 - i % 2), 2.2 if i % 2 == 0 else 1.4, 2.0, MAIL, ao=0)


def draw(p):
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (DEEP, 0.3)
    J = H.fallen(H.skeleton(p, R), p)
    b.shadow(J["hip"][0] + p["fall"] * 24, 44 + p["fall"] * 20, ry=7, alpha=80)
    _halo(b, J, p)
    H.cape(b, J, p, MANTLE, BLOOD)
    _pierce_back(b, J, p)
    _leg(b, J, False)
    raised = J["hand_f"][1] < J["sh_f"][1] - 6 and not p["two"]
    if not raised:
        _arm(b, J, False, p, "upper" if p["two"] else "all")
    _pauldron(b, J, False)
    if raised:
        _arm(b, J, False, p)
    if p["sword_behind"]:
        _sword(b, J, p)
    _skirt(b, J, p)
    _leg(b, J, True)
    _torso(b, J, p)
    _tabard(b, J, p)
    if p["two"]:
        _arm(b, J, False, p, "lower")
    _arm(b, J, True, p, "upper")
    _chains(b, J, True)
    _pauldron(b, J, True)
    _head(b, J, p)
    if p["smear"]:
        H.smear(b, J, p, FROST, HI, MID, DEEP, K)
    if not p["sword_behind"]:
        _sword(b, J, p)
    _arm(b, J, True, p, "lower")
    if p["flame"]:
        H.flame(b, J["hand_f"], p, FROST, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9, ((200, 214, 230, 255), (140, 156, 180, 255), (236, 244, 255, 255)))
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return b.finish()


ANIMS = H.anims()
