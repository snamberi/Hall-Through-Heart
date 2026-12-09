"""The Sunless Prophet (hth-boss-design: a towering robed priest).

A preacher of the sun that went out. He stands half again a man's height
in rotted ochre robes, hunched, hood drawn deep. Where his face should be
is a sun-mask of cracked gold with a carved grin; through its near eye-hole
burns a gold light, and the grin splits wider when he preaches. Behind his
head hangs his god: a black, eclipsed sun cut from dark stone, gold rays
spiking out of it. Candles burn on his shoulders, wax running down the
mantle. His belly was cut open and stitched shut again, and gold light
leaks between the stitches. He has a second pair of arms, long and gaunt,
held out from his sides, and an eye open in each palm. He fights with a
tall staff crowned by a black sun in a gold crescent.

Moves (BossDB "sunless_prophet"): the humanoid rows (humanoid.py): cleave
(the staff swept round), slam (brought down: the ground splits), cast (gold
fire in the raised hand: meteors and volleys), charge.
"""
import math

from bosses import humanoid as H
from bosses import paint as B
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=32.0, shin=31.0, torso=34.0, upper=23.0, fore=23.0, hip_up=62.0, blade=78.0,
          head=(3.0, -14.0), shoulder=21.0, feet=13.0, hips=8.0, two_hand=14.0)
K = R.k
lerp, lerp2, pose, cone = H.lerp, H.lerp2, H.pose, H.cone

ROBE = mat("a4834c", "5e4426", "2a1c10")
ROBE_F = ROBE.far(1)
INNER = mat("7a3a2c", "4a1e1a", "240c0e")
STOLE = mat("a8302a", "6a1820", "340a12")
SKIN = mat("d2c8c4", "8a7e82", "40363e")
GOLD = mat("f4d272", "b48c34", "624418")
STONE = mat("4a3e52", "28202e", "120e16")
WOOD = mat("6a4a36", "3e2a20", "1e1410")
WAX = mat("f4ecd8", "c4b498", "7a6a52")
CLAW = mat("d8ccb8", "8a7c6a", "3e3428")
HOLLOW = mat("201418", "140c10", "0a0608")
FLAME = mat("fffbe0", "ffd06a", "d07a1c")
BLOOD = mat("7e1e1a", "501012", "280608")
HI = (255, 246, 206, 255)
MID = (255, 208, 104, 255)
DEEP = (206, 128, 38, 255)


def _halo(b, J, p):
    """The black sun behind his head: an eclipse of dark stone, rays of gold."""
    h = J["head"]
    c = (h[0] - 2, h[1] - 12)
    turn = math.radians(-p["fall"] * 90)
    rays = 12
    for i in range(rays):
        a = turn + i / rays * math.tau + 0.13
        ln = 48 if i % 2 == 0 else 37
        base = (c[0] + math.cos(a) * 22, c[1] + math.sin(a) * 22)
        tip = (c[0] + math.cos(a) * ln, c[1] + math.sin(a) * ln)
        cone(b, base, tip, 7.5 if i % 2 == 0 else 5.5, GOLD.far(1) if i % 3 else GOLD)
    disc = [(c[0] + math.cos(turn + i / 20 * math.tau) * (27 if i % 2 else 21), c[1] + math.sin(turn + i / 20 * math.tau) * (27 if i % 2 else 21))
            for i in range(20)]
    b.plate(disc, STONE, tone=2)
    inner = [(c[0] + math.cos(turn + i / 7 * math.tau + 0.2) * 15, c[1] + math.sin(turn + i / 7 * math.tau + 0.2) * 15) for i in range(7)]
    b.facet(inner, STONE, normal=(1, 1), up=0, bias=-0.6, sep=False, ao=0)
    for i in range(1, 20, 2):
        a = turn + i / 20 * math.tau
        b.tone_line((c[0] + math.cos(a) * 26, c[1] + math.sin(a) * 26), (c[0] + math.cos(a) * 21, c[1] + math.sin(a) * 21), 5)
    b.crack([(c[0] + 10, c[1] - 18), (c[0] + 6, c[1] - 10), (c[0] + 9, c[1] - 4)])
    if p["eye"] > 0.2:
        for i in range(0, 10, 2):
            a = turn + i / 10 * math.tau + 0.3
            b.glow((c[0] + math.cos(a) * 21.5, c[1] + math.sin(a) * 21.5), MID)


def _robe(b, J, p):
    """His robe to the ground, wide at the hem, the belly cut and stitched."""
    h, n = J["hip"], J["neck"]
    sw = p["cape"] * 4 + p["walk"] * math.sin(p["t"] * math.tau) * 3
    foot = G - 1 if p["fall"] < 0.5 else min(G - 1, h[1] + 26)
    hem = []
    tears = [3, 0, 6, 1, 4, 0, 7, 2, 0, 5, 1]
    for i, t in enumerate(tears):
        f = i / (len(tears) - 1)
        hem.append((lerp(h[0] + 34 + sw, h[0] - 36 + sw * 0.6, f), foot - t))
    body = [(n[0] - 18, n[1] + 6), (n[0] + 18, n[1] + 6), (h[0] + 22, h[1] - 2)] + hem + [(h[0] - 24, h[1] - 2)]
    b.facet(body, ROBE, normal=(-0.3, -0.4), up=0.8, bias=-0.05)
    b.facet([(n[0] + 3, n[1] + 6), (n[0] + 18, n[1] + 6), (h[0] + 22, h[1] - 2)] + hem[:5] + [(h[0] + 3 + sw * 0.5, foot - 2)],
            ROBE, normal=(1, 0.1), up=0.6, sep=False, ao=0, bias=-0.1)
    for x0, x1 in ((-14, -26), (-4, -9), (10, 18), (20, 30)):
        b.tone_line((h[0] + x0, h[1] + 4), (h[0] + x1 + sw * 0.6, foot - 5), 1 if x0 < 0 else 2)
    b.tone_line(hem[0], hem[-1], 5)
    # The opening down the front, dark red inside.
    b.facet([(n[0] - 2, n[1] + 8), (n[0] + 6, n[1] + 8), (h[0] + 7 + sw * 0.4, foot - 3), (h[0] - 5 + sw * 0.4, foot - 3)], INNER,
            normal=(-0.2, -0.5), up=0.5, sep=True, ao=1)
    # The stitched wound, gold light between the stitches.
    c = (lerp(n[0], h[0], 0.6) + 2, lerp(n[1], h[1], 0.6))
    core = p["core"]
    b.facet([(c[0] - 1.5, c[1] - 12), (c[0] + 2.5, c[1] - 12), (c[0] + 3, c[1] + 12), (c[0] - 1, c[1] + 12)], SKIN, normal=(-0.5, -0.5), ao=0)
    b.facet([(c[0] - 0.3, c[1] - 11), (c[0] + 1.3, c[1] - 11), (c[0] + 1.8, c[1] + 11), (c[0] + 0.2, c[1] + 11)],
            FLAME if core > 0.2 else HOLLOW, normal=(0, -1), bias=0.3 * core, sep=False, ao=0)
    for k in range(6):
        y = c[1] - 10 + k * 4
        b.slab((c[0] - 3.4, y - 0.8), (c[0] + 4.6, y + 0.8), 1.2, 1.2, WAX.far(2), ao=0, sep=False)
    if core > 0:
        b.glow((c[0] + 0.5, c[1]), MID, spill=26 * core, strength=0.45 * core)
    b.streak((c[0] + 2, c[1] + 12), 10, BLOOD, width=2)
    # A rope belt, talismans hanging off it: sun discs and finger bones.
    by = h[1] - 4
    b.slab((h[0] - 22, by + 1), (h[0] + 22, by - 1), 3.2, 3.2, WOOD, ao=1)
    for k, (dx, ln, kind) in enumerate(((-15, 12, 0), (-7, 18, 1), (12, 14, 0), (18, 9, 1))):
        top = (h[0] + dx, by + 1)
        end = (top[0] + sw * 0.3, top[1] + ln)
        b.slab(top, end, 1.0, 1.0, WOOD.far(1), ao=0, sep=False)
        if kind == 0:
            b.facet([(end[0] - 3.4, end[1]), (end[0], end[1] - 3.4), (end[0] + 3.4, end[1]), (end[0], end[1] + 3.4)], GOLD, normal=(-0.5, -0.8),
                    bias=0.15, ao=0)
            b.tone_px(end, 1)
        else:
            b.slab(end, (end[0] + 0.5, end[1] + 6), 1.8, 1.4, WAX, ao=0)
    b.stain(h[0] - 18, foot - 6, 9, 5, BLOOD, seed=4, shift=-1)
    b.stain(h[0] + 22, foot - 9, 4, 8, INNER, seed=9)
    b.plate([(h[0] - 26, h[1] + 14), (h[0] - 17, h[1] + 13), (h[0] - 17, h[1] + 22), (h[0] - 26, h[1] + 23)], ROBE.far(1), tone=2, bevel=1, ao=1)
    for k in range(3):
        b.tone_px((h[0] - 25.5 + k * 3, h[1] + 13.6), 5)
    # The feet: gaunt, clawed, out from under the hem.
    for ft, near in ((J["foot_f"], False), (J["foot_n"], True)):
        if p["fall"] > 0.4:
            break
        f = (ft[0], min(ft[1], foot))
        sk = SKIN if near else SKIN.far(1)
        b.plate([(f[0] - 6, f[1] - 6), (f[0] + 4, f[1] - 7), (f[0] + 8, f[1] - 2), (f[0] + 8, f[1]), (f[0] - 7, f[1])], sk, tone=2, bevel=1)
        for c2 in range(3):
            x = f[0] + 1 + c2 * 3.2
            b.facet([(x - 1.2, f[1] - 2), (x + 2.4, f[1] + 0.8), (x + 1.2, f[1] - 2.4)], CLAW, normal=(0, -1), ao=0)


def _stole(b, J, p):
    n = J["neck"]
    for sgn, ln in ((-1, 38), (1, 42)):
        x0 = n[0] + 7 * sgn
        pts = [(x0 - 4, n[1] + 2), (x0 + 4, n[1] + 2), (x0 + 5 + p["cape"] * 2, n[1] + ln), (x0 + 1, n[1] + ln - 4),
               (x0 - 4 + p["cape"] * 2, n[1] + ln + 1)]
        b.facet(pts, STOLE, normal=(sgn * 0.5, -0.5), up=0.7)
        q = (x0 + p["cape"], n[1] + ln - 9)
        b.facet([(q[0] - 3, q[1]), (q[0], q[1] - 3.5), (q[0] + 3, q[1]), (q[0], q[1] + 3.5)], GOLD, normal=(-0.5, -0.8), bias=0.2, ao=0)
        b.tone_line((x0 - 3.5, n[1] + 6), (x0 - 3 + p["cape"], n[1] + ln - 3), 5)


def _mantle(b, J, p):
    """The short shoulder cape over the robe, candles burning on it."""
    n, sn, sf = J["neck"], J["sh_n"], J["sh_f"]
    pts = [(sf[0] - 10, sf[1] + 10), (sf[0] - 6, sf[1] - 5), (n[0] - 6, n[1] - 8), (n[0] + 8, n[1] - 8), (sn[0] + 6, sn[1] - 5),
           (sn[0] + 11, sn[1] + 11), (sn[0] + 2, sn[1] + 16), (n[0] + 8, n[1] + 19), (n[0] - 6, n[1] + 18), (sf[0] - 2, sf[1] + 16)]
    b.plate(pts, ROBE, tone=3)
    b.tone_path([(sf[0] - 9, sf[1] + 11), (sf[0] - 2, sf[1] + 15), (n[0] - 6, n[1] + 17), (n[0] + 8, n[1] + 18), (sn[0] + 2, sn[1] + 15),
                 (sn[0] + 10, sn[1] + 10)], 6)
    for q in ((sf[0] - 4, sf[1] + 12), (n[0] + 1, n[1] + 17), (sn[0] + 5, sn[1] + 12)):
        b.facet([(q[0] - 2.5, q[1]), (q[0], q[1] - 2.5), (q[0] + 2.5, q[1]), (q[0], q[1] + 2.5)], GOLD, normal=(-0.5, -0.8), bias=0.1, ao=0)
    for base, tall in (((sn[0] + 1, sn[1] - 6), 12), ((sn[0] + 8, sn[1] - 2), 8), ((sf[0] - 2, sf[1] - 5), 10)):
        b.plate([(base[0] - 2.4, base[1] - tall), (base[0] + 2.4, base[1] - tall), (base[0] + 2.4, base[1]), (base[0] - 2.4, base[1])], WAX,
                tone=4, bevel=1, ao=1)
        b.streak((base[0] - 1.6, base[1] - tall + 2), tall + 4, WAX.far(1))
        tip = (base[0] + 0.5, base[1] - tall - 7)
        b.facet([(base[0] - 1.8, base[1] - tall - 0.5), tip, (base[0] + 1.8, base[1] - tall - 0.5)], FLAME, normal=(-0.3, -1), bias=0.5, ao=0,
                sep=False)
        b.glow((base[0], base[1] - tall - 2), HI, spill=8, strength=0.3)


def _arm(b, J, near, p, part="all"):
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    rb = ROBE if near else ROBE_F
    if part in ("all", "upper"):
        b.slab(sh, el, 13.0, 13.0, rb)
    if part == "upper":
        return
    # A wide bell sleeve, the gaunt hand out of it.
    cuff = lerp2(el, hd, 0.72)
    b.slab(el, cuff, 13.0, 22.0, rb)
    b.tone_line((cuff[0] - 10, cuff[1] + 1), (cuff[0] + 10, cuff[1] - 1), 6 if near else 5)
    _hand(b, hd, SKIN if near else SKIN.far(1), p, open_eye=False)


def _hand(b, f, sk, p, open_eye):
    b.plate([(f[0] - 5, f[1] - 4), (f[0] + 4, f[1] - 5), (f[0] + 6, f[1] + 3), (f[0] - 4, f[1] + 5)], sk, tone=3, bevel=1)
    for k in range(4):
        x = f[0] - 4 + k * 3.2
        b.facet([(x - 1.1, f[1] + 3), (x + 1.1, f[1] + 3), (x + 0.6 + (k - 1.5) * 0.8, f[1] + 11 + (k % 2) * 2)], CLAW, normal=(-0.6, -0.5), ao=0)
    if open_eye and p["eye"] > 0.2:
        b.facet([(f[0] - 3, f[1]), (f[0], f[1] - 2.2), (f[0] + 3.5, f[1]), (f[0], f[1] + 2.2)], WAX, normal=(0, -1), bias=0.4, ao=0, sep=False)
        b.glow((f[0], f[1]), DEEP)
        b.glow((f[0] + 1 / K, f[1]), MID)


def _lower_arms(b, J, p, near):
    n = J["neck"]
    o = 1 if near else -1
    s = (n[0] + 14 * o, n[1] + 19)
    sw = math.sin(p["t"] * math.tau) * 2
    e = (s[0] + 22 * o, s[1] + 4 + sw)
    hd = (e[0] + 14 * o, e[1] + 14 - p["flame"] * 6)
    sk = SKIN if near else SKIN.far(1)
    b.slab(s, e, 6.0, 5.0, sk)
    b.slab(e, hd, 5.0, 4.0, sk)
    b.chisel(e, [(e[0] - 3, e[1] - 2), (e[0], e[1] - 3.5), (e[0] + 3, e[1] - 1), (e[0] + 2, e[1] + 3), (e[0] - 2, e[1] + 3)], sk, ao=0)
    _hand(b, hd, sk, p, open_eye=True)


def _head(b, J, p):
    h = J["head"]
    jaw = p["jaw"]
    # The hood, deep and angular, its inside black.
    hood = [(h[0] - 15, h[1] + 14), (h[0] - 15, h[1] - 4), (h[0] - 9, h[1] - 16), (h[0] + 2, h[1] - 21), (h[0] + 12, h[1] - 14),
            (h[0] + 16, h[1] - 2), (h[0] + 16, h[1] + 14), (h[0], h[1] + 18)]
    b.plate(hood, ROBE, tone=3)
    b.facet([(h[0] - 10, h[1] + 13), (h[0] - 10, h[1] - 4), (h[0] - 5, h[1] - 12), (h[0] + 3, h[1] - 14), (h[0] + 10, h[1] - 9),
             (h[0] + 12, h[1]), (h[0] + 11, h[1] + 13), (h[0], h[1] + 15)], HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    b.tone_path([(h[0] - 15, h[1] - 4), (h[0] - 9, h[1] - 16), (h[0] + 2, h[1] - 21)], 6)
    # The sun-mask: cracked gold, a grin cut in it.
    m = [(h[0] - 8, h[1] - 2), (h[0] - 6, h[1] - 10), (h[0] + 2, h[1] - 12), (h[0] + 9, h[1] - 8), (h[0] + 10, h[1] + 1),
         (h[0] + 7, h[1] + 9), (h[0] + 1, h[1] + 12), (h[0] - 5, h[1] + 8)]
    b.plate(m, GOLD, tone=4)
    b.facet([(h[0] - 8, h[1] - 2), (h[0] - 6, h[1] - 10), (h[0] - 1, h[1] - 11.5), (h[0] - 2, h[1] + 10), (h[0] - 5, h[1] + 8)], GOLD,
            normal=(-0.5, 0.6), up=0.3, sep=False, ao=0)
    b.tone_line((h[0] + 1, h[1] - 11), (h[0] + 1, h[1] - 6), 6)
    for i in range(7):
        a = -2.4 + i * 0.4
        q0 = (h[0] + 1 + math.cos(a) * 14, h[1] - 1 + math.sin(a) * 15)
        q1 = (h[0] + 1 + math.cos(a) * 18, h[1] - 1 + math.sin(a) * 19)
        b.slab(q0, q1, 1.6, 0.6, GOLD, ao=0, sep=False)
    # The eye holes: the far one dark, the near one burning.
    b.facet([(h[0] - 5.5, h[1] - 5), (h[0] - 1.5, h[1] - 6), (h[0] - 1.5, h[1] - 3), (h[0] - 5, h[1] - 2.5)], HOLLOW, normal=(1, 1), up=0,
            bias=-1, sep=False, ao=0)
    b.facet([(h[0] + 2.5, h[1] - 6), (h[0] + 7.5, h[1] - 6.5), (h[0] + 7.5, h[1] - 2.5), (h[0] + 2.5, h[1] - 2.5)], HOLLOW, normal=(1, 1),
            up=0, bias=-1, sep=False, ao=0)
    # The carved grin, wider as he preaches.
    gy = h[1] + 3
    g = 1.2 + jaw * 1.6
    pts = [(h[0] - 4, gy - 1), (h[0] + 1, gy + g * 0.4), (h[0] + 8, gy - 1.5), (h[0] + 7, gy + g), (h[0] + 1, gy + g * 1.6), (h[0] - 3, gy + g * 0.8)]
    b.facet(pts, HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    for k in range(5):
        x = h[0] - 2 + k * 2.2
        b.tone_px((x, gy + g * 0.55), 5)
    if jaw > 0.8:
        b.glow((h[0] + 2, gy + g * 0.8), MID, spill=8, strength=0.35)
    b.crack([(h[0] + 6, h[1] - 11), (h[0] + 4, h[1] - 5), (h[0] + 7, h[1] + 1), (h[0] + 5, h[1] + 7)])
    b.stain(h[0] - 3, h[1] + 9, 2.5, 3.5, BLOOD, seed=2)
    H.eye(b, (h[0] + 4.6, h[1] - 4.6), p["eye"], HI, MID, DEEP, K, spill=24)


def _staff(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = H.reach(b, g, d, R.blade, side=18.0, past=22.0)
    b.slab(at(-26, 0), at(L, 0), 4.2, 3.6, WOOD)
    for k in (-20, 2, 22, 44):
        if k < L - 6:
            b.slab(at(k, 0), at(k + 3, 0), 5.4, 5.4, GOLD, ao=0)
    b.tone_line(at(-24, -1.4), at(L - 2, -1.2), 4)
    # The head: a gold crescent cradling a black sun with a gold eye.
    c = at(L + 8, 0)
    for side in (1, -1):
        horn = [at(L - 3, 0), at(L + 2, 10 * side), at(L + 12, 17 * side), at(L + 23, 15 * side), at(L + 11, 11 * side), at(L + 4, 4 * side)]
        b.facet(horn, GOLD, normal=(-0.6 * side, -0.8), bias=0.1)
    star = [at(L + 8 + math.cos(i / 8 * math.tau) * (8 if i % 2 else 12), math.sin(i / 8 * math.tau) * (8 if i % 2 else 12)) for i in range(8)]
    b.facet(star, STONE, normal=(-0.5, -0.8), up=0.4, bias=0.1)
    b.glow(c, MID)
    b.glow((c[0] + 1 / K, c[1]), HI)
    b.glow((c[0], c[1] + 1 / K), DEEP)
    b.glow(c, MID, spill=10, strength=0.35)
    # Chains and a bell hanging from the crescent.
    for side in (1, -1):
        top = at(L + 5, 12 * side)
        for i in range(3):
            q = (top[0] + i * 0.4, top[1] + 2.5 + i * 3)
            b.slab(q, (q[0], q[1] + 2.4), 1.6 if i % 2 == 0 else 1.1, 1.4, GOLD.far(1), ao=0)
    b.plate([at(-26, -3.5), at(-31, -2), at(-31, 2), at(-26, 3.5)], GOLD, tone=3, bevel=1)


def draw(p):
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (DEEP, 0.3)
    J = H.fallen(H.skeleton(p, R), p)
    b.shadow(J["hip"][0] + p["fall"] * 24, 44 + p["fall"] * 20, ry=7, alpha=80)
    H.cape(b, J, p, ROBE_F, None, holes=True)
    _halo(b, J, p)
    _lower_arms(b, J, p, False)
    raised = J["hand_f"][1] < J["sh_f"][1] - 6 and not p["two"]
    if not raised:
        _arm(b, J, False, p, "upper" if p["two"] else "all")
    if p["sword_behind"]:
        _staff(b, J, p)
    _robe(b, J, p)
    _stole(b, J, p)
    _mantle(b, J, p)
    if raised:
        _arm(b, J, False, p)
    if p["two"]:
        _arm(b, J, False, p, "lower")
    _arm(b, J, True, p, "upper")
    _head(b, J, p)
    _lower_arms(b, J, p, True)
    if p["smear"]:
        H.smear(b, J, p, FLAME, HI, MID, DEEP, K)
    if not p["sword_behind"]:
        _staff(b, J, p)
    _arm(b, J, True, p, "lower")
    if p["flame"]:
        H.flame(b, J["hand_f"], p, FLAME, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9)
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return b.finish()


ANIMS = H.anims()
# Parts laid out sideways from the body (arms, veil, skirt) reach past the
# frame as the body tips over: it falls from further left.
for fr in ANIMS["death"]:
    fr["bx"] -= 34 * fr["fall"]
