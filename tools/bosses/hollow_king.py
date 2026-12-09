"""The Hollow King: a dead king grown huge in his armour. Broad as a door,
hunched under spiked pauldrons of blackened iron trimmed in tarnished gold,
a tattered royal cape of deep violet dragging behind him, a great helm with
a crown grown into it (one spike snapped), and behind its visor a skull
lit by two points of violet soul-fire. His breastplate is broken open over
the hollow where his heart was: ribs, and the violet light that keeps him
walking. He drags a notched greatsword nearly as long as he is tall.

Seen as the world is (from the side and a little above, facing right),
drawn at his own size in a 288 px cell (tools/bosses/kit.py), never a
monster blown up.

His moves (scripts/enemies/boss_brain.gd, BossDB "hollow_king"):
  cleave  the sword drawn far back, then swept round in a wide arc in front
  slam    raised over his head in both hands, brought down: the ground
          splits in a line ahead of him
  cast    the sword planted, a hand raised in soul-fire: his dead court
          climbs out of the ground
  charge  shoulder down, the sword trailing, he runs you down
"""
import math

from bosses import kit
import monster_paint as P
from monster_paint import lerp, lerp2

SIZE = 288
G = 258
CX = 144
# Designed in small numbers, drawn this much bigger (kit.Scaled).
K = 1.3
MOVES = [("cleave", 6, 6), ("slam", 6, 6), ("cast", 4, 6), ("charge", 4, 6)]
ROWS = kit.rows_for(MOVES)

IRON = P.ramp("737b94", "464c64", "24283a")
IRON_F = P.far(IRON)
GOLD = P.ramp("f0d27c", "bf9442", "7a5528")
CAPE = P.ramp("8c4ca8", "5c2c7a", "36174c")
CAPE_IN = P.ramp("4c2c5e", "31193f", "1e0f2a")
MAIL = P.ramp("5e6478", "3c4154", "22252f")
SMEAR = P.ramp("e4ccff", "a87ce8", "6c40c0")
FIRE = P.ramp("f8ecff", "c890ff", "7c48d4")
BONE = P.ramp("ece4cc", "bdb196", "7f7360")
BLADE = P.ramp("c2c8d6", "848ca2", "454b62")
GRIP = P.ramp("6c4c3c", "452f25", "291b15")
HOLLOW = (30, 14, 44, 255)
SOUL = (196, 140, 255, 255)
SOUL_HI = (246, 228, 255, 255)
SOUL_DEEP = (128, 70, 210, 255)

LEG = 37.0
TORSO = 43.0
BLADE_LEN = 84.0


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=2.0, crouch=0.0, kneel=0.0, t=0.0, walk=0.0, stance=0.0,
             grip=(4.0, 30.0), sword=153.0, two=False, far_hand=(-2.0, 30.0), head=0.0, jaw=0.0, eye=1.0,
             cape=0.0, fall=0.0, flame=0.0, smear=None, planted=False, sword_behind=False, core=1.0, dust=0.0)
    p.update(kw)
    return p


def skeleton(p):
    kneel = p["kneel"]
    hip = (CX + p["bx"] + p["lean"] * 0.3, G - LEG * (1 - kneel * 0.38) + p["by"] + p["crouch"])
    neck = (hip[0] + p["lean"], hip[1] - TORSO + p["crouch"] * 0.3)
    head = (neck[0] + 10 + p["head"] * 1.2, neck[1] - 12 + p["head"] * 1.6)
    sc = (neck[0], neck[1] + 8)
    sh_n = (neck[0] - 1, neck[1] + 9)
    sh_f = (neck[0] - 10, neck[1] + 5)
    ph = p["t"] * math.tau
    stride = 9.0 * p["walk"]
    fn = [hip[0] + 5 + p["stance"] + math.sin(ph) * stride, G]
    ff = [hip[0] - 6 - p["stance"] * 0.6 - math.sin(ph) * stride, G - 1]
    fn[1] -= max(0.0, math.cos(ph)) * 5.0 * p["walk"]
    ff[1] -= max(0.0, -math.cos(ph)) * 5.0 * p["walk"]
    hip_n = (hip[0] + 3, hip[1] + 1)
    hip_f = (hip[0] - 4, hip[1])
    kn = P.ik(hip_n, fn, 19.5, 19.5, -1)
    kf = P.ik(hip_f, ff, 19.5, 19.5, -1)
    if kneel:
        kn = lerp2(kn, (hip_n[0] + 18, hip_n[1] + 2), kneel)
        fn = list(lerp2(fn, (kn[0] + 1, G), kneel))
        kf = lerp2(kf, (hip_f[0] + 2, G - 1), kneel)
        ff = list(lerp2(ff, (hip_f[0] - 17, G - 1), kneel))
    # The sword's grip, and the hands on it.
    grip = (sc[0] + p["grip"][0], sc[1] + p["grip"][1])
    a = math.radians(p["sword"])
    d = (math.cos(a), math.sin(a))
    hn = grip
    hf = (grip[0] - d[0] * 8, grip[1] - d[1] * 8) if p["two"] else (sh_f[0] + p["far_hand"][0], sh_f[1] + p["far_hand"][1])
    en = P.ik(sh_n, hn, 20, 19, 1 if hn[0] >= sh_n[0] - 2 else -1)
    ef = P.ik(sh_f, hf, 20, 19, 1 if hf[0] >= sh_f[0] - 2 else -1)
    return dict(hip=hip, neck=neck, head=head, sc=sc, sh_n=sh_n, sh_f=sh_f, hip_n=hip_n, hip_f=hip_f, knee_n=kn, knee_f=kf,
                foot_n=tuple(fn), foot_f=tuple(ff), hand_n=hn, hand_f=hf, el_n=en, el_f=ef, grip=grip, d=d)


# ------------------------------------------------------------------ parts
def _cape(pic, J, p):
    """The cape: from his shoulders to the ground behind him, its hem torn."""
    nk, hip = J["neck"], J["hip"]
    sway = p["cape"]
    top_f = (nk[0] - 15, nk[1] + 6)
    top_n = (nk[0] + 2, nk[1] + 3)
    foot_y = G - 1 if p["fall"] < 0.5 else hip[1] + 18
    back = (hip[0] - 32 - sway * 5 - p["walk"] * 3, foot_y)
    hem = []
    x0, x1 = back[0], hip[0] + 2
    n = 9
    for k in range(n + 1):
        x = lerp(x0, x1, k / n)
        y = foot_y - (3 if k % 2 else 0) - (k / n) * 10 - (5 if k in (3, 6) else 0)
        hem.append((x, y))
    pts = [top_n, top_f, (lerp(top_f[0], back[0], 0.45) - 3 - sway * 2, lerp(top_f[1], back[1], 0.45))] + hem + [(hip[0] + 4, hip[1] - 4)]
    pic.poly(pts, CAPE, bias=-0.1)
    # The lining shows on the inside of the fall, and folds run down it.
    pic.poly([(hip[0] - 6, hip[1] - 8), (hip[0] + 3, hip[1] - 4), (x1, hem[-1][1]), (lerp(x0, x1, 0.6), hem[6][1] - 2)], CAPE_IN, sep=False)
    for k, f in enumerate((0.22, 0.5, 0.74)):
        a = lerp2(top_f, top_n, f)
        b = (lerp(x0, x1, f * 0.8) + 2, foot_y - 6 - k)
        pic.line(lerp2(a, b, 0.25), lerp2(a, b, 0.95), CAPE.r[0])


def _leg(pic, J, near):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    iron = IRON if near else IRON_F
    mail = MAIL if near else P.far(MAIL)
    pic.bone([hp, kn], [12.0, 10.0], mail)
    pic.bone([kn, ft], [10.5, 8.0], iron, bias=0.1)
    # The greave's ridge, a knee cop with a gold boss, and a heavy sabaton.
    pic.line(lerp2(kn, ft, 0.2), lerp2(kn, ft, 0.85), iron.r[3])
    pic.blob(kn[0] + 1, kn[1], 6.0, 5.5, iron, bias=0.2)
    pic.px(kn[0] + 1, kn[1] - 1, GOLD.r[3])
    pic.px(kn[0] + 2, kn[1] - 1, GOLD.r[2])
    toe = (ft[0] + 9, ft[1] - 0.5)
    pic.tube([(ft[0] - 3, ft[1] - 2), toe], 8.0, 5.0, iron, bias=0.15)
    pic.line((ft[0] - 2, ft[1] - 4), (ft[0] + 6, ft[1] - 3), iron.r[3])


def _arm(pic, J, near):
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    iron = IRON if near else IRON_F
    mail = MAIL if near else P.far(MAIL)
    pic.bone([sh, el], [11.0, 9.0], mail)
    pic.bone([el, hd], [9.0, 10.5], iron, bias=0.1)
    pic.blob(el[0], el[1], 5.0, 4.5, iron, bias=0.2)
    pic.px(el[0], el[1] - 1, GOLD.r[2])
    # The gauntlet's cuff and fist.
    cuff = lerp2(el, hd, 0.72)
    pic.blob(cuff[0], cuff[1], 6.0, 5.5, iron, bias=0.15)
    pic.blob(hd[0], hd[1], 6.0, 5.5, iron, bias=0.25)
    pic.px(hd[0] - 1, hd[1] - 3, iron.r[4])
    pic.px(hd[0] + 1, hd[1] - 3, iron.r[4])


def _pauldron(pic, J, near):
    s = J["sh_n"] if near else J["sh_f"]
    iron = IRON if near else IRON_F
    if near:
        c = (s[0] + 1, s[1] - 2)
        # Two spikes swept back off its crown.
        for k, (bx, h) in enumerate(((-6, 15), (2, 12))):
            base = (c[0] + bx, c[1] - 7)
            pic.poly([(base[0] - 3, base[1] + 3), (base[0] - 7 - k, base[1] - h), (base[0] + 3, base[1] + 1)], iron, bias=0.2)
        pic.blob(c[0], c[1], 13.0, 10.5, iron, bias=0.15)
        # Lames below it, and the gold trim along its rim.
        pic.blob(c[0] + 1, c[1] + 8, 12.0, 5.0, iron, bias=0.05, lo=1, hi=3)
        for k in range(-11, 13):
            x = c[0] + k
            y = c[1] + 10.5 * math.sqrt(max(0.0, 1 - (k / 14.5) ** 2)) - 1
            pic.px(x, y, GOLD.r[3] if k < 4 else GOLD.r[2])
        pic.px(c[0] - 4, c[1] - 6, iron.r[4])
        pic.px(c[0] - 3, c[1] - 7, iron.r[4])
    else:
        c = (s[0] - 2, s[1] - 4)
        pic.poly([(c[0] - 2, c[1] - 6), (c[0] - 12, c[1] - 19), (c[0] + 4, c[1] - 7)], iron)
        pic.blob(c[0], c[1], 12.0, 9.5, iron)


def _torso(pic, J, p):
    hip, nk = J["hip"], J["neck"]
    # Faulds: an armoured skirt of plates over the hips.
    h = hip
    pic.poly([(h[0] - 15, h[1] - 6), (h[0] + 14, h[1] - 6), (h[0] + 17, h[1] + 13), (h[0] + 4, h[1] + 16), (h[0] - 9, h[1] + 15),
              (h[0] - 18, h[1] + 11)], IRON, bias=0.05)
    for k in range(3):
        y = h[1] - 1 + k * 5.5
        pic.line((h[0] - 16 + k, y), (h[0] + 15 + k * 0.6, y), IRON.r[0])
        pic.line((h[0] - 15 + k, y + 1), (h[0] + 14, y + 1), IRON.r[3])
    # The barrel of his chest, and the broad shoulders above it.
    mid = (lerp(h[0], nk[0], 0.58) + 1, lerp(h[1], nk[1], 0.58))
    pic.blob(lerp(h[0], nk[0], 0.25) + 1, h[1] - 12, 14.0, 12.0, IRON, bias=0.0)
    pic.blob(nk[0] + 1, nk[1] + 15, 20.0, 15.0, IRON, bias=0.15)
    # His belt, its buckle.
    by = h[1] - 7
    pic.tube([(h[0] - 16, by + 1), (h[0] + 16, by - 1)], 5.0, 5.0, GRIP, sep=False)
    pic.poly([(h[0] + 2, by - 3), (h[0] + 7, by - 3), (h[0] + 7, by + 3), (h[0] + 2, by + 3)], GOLD, bias=0.3, sep=False)
    # The breastplate broken open over the hollow: ribs, and the soul-light.
    c = (nk[0] + 10, nk[1] + 17)
    hole = [(c[0] - 6, c[1] - 9), (c[0] + 1, c[1] - 11), (c[0] + 7, c[1] - 6), (c[0] + 8, c[1] + 2), (c[0] + 4, c[1] + 9),
            (c[0] - 2, c[1] + 7), (c[0] - 7, c[1] + 2)]
    pic.poly(hole, IRON, light=0, sep=False)
    inner = [(x + (c[0] - x) * 0.22, y + (c[1] - y) * 0.22) for x, y in hole]
    pic.poly(inner, P.ramp("2a1440", "1e0f30", "140a22"), light=1, sep=False)
    core = p["core"]
    if core > 0.1:
        pic.blob(c[0] + 1, c[1] - 1, 2.5 + 2.0 * core, 3.0 + 2.0 * core, FIRE, bias=0.6 * core, sep=False)
    for k in range(3):
        y = c[1] - 5 + k * 4.5
        pic.line((c[0] - 5, y + 1), (c[0] + 6, y - 1), BONE.r[3 if k else 4])
        pic.px(c[0] - 5, y + 1, BONE.r[1])
    if core > 0:
        pic.glow(c[0] + 1, c[1] - 2, SOUL_HI if core > 0.6 else SOUL)
        pic.glow(c[0], c[1] - 2, SOUL)
        pic.glow(c[0] + 1, c[1] - 3, SOUL)
        if core > 0.6:
            pic.glow(c[0] + 2, c[1] - 2, SOUL)
            pic.glow(c[0] + 1, c[1] - 1, SOUL_DEEP)
    # Gold trim down the breastplate's edge, and its lit ridge.
    pic.line((nk[0] + 10, nk[1] + 12), (h[0] + 16, h[1] - 11), GOLD.r[2])
    pic.line((nk[0] - 6, nk[1] + 11), (mid[0] - 8, mid[1] + 8), IRON.r[4])
    # A tattered tabard hanging between his legs.
    t0 = (h[0] + 1, h[1] + 12)
    pic.poly([(t0[0] - 5, t0[1] - 2), (t0[0] + 6, t0[1] - 2), (t0[0] + 7, t0[1] + 15), (t0[0] + 3, t0[1] + 12), (t0[0], t0[1] + 17),
              (t0[0] - 3, t0[1] + 12), (t0[0] - 6, t0[1] + 14)], CAPE, bias=0.05)


def _head(pic, J, p):
    h, nk = J["head"], J["neck"]
    # A heavy gorget from the shoulders up to the helm.
    pic.tube([(nk[0] + 1, nk[1] + 6), (h[0] - 1, h[1] + 6)], 11.0, 9.0, IRON_F, bias=0.1)
    # The skull's jaw, hanging below the helm's rim.
    jaw = p["jaw"] * 4
    pic.poly([(h[0] + 1, h[1] + 6 + jaw), (h[0] + 10, h[1] + 5 + jaw), (h[0] + 9, h[1] + 10 + jaw), (h[0] + 3, h[1] + 11 + jaw)], BONE, bias=0.1)
    for k in range(4):
        pic.px(h[0] + 3 + k * 2, h[1] + 6 + jaw, BONE.r[4])
        pic.px(h[0] + 3 + k * 2, h[1] + 7 + jaw, BONE.r[1])
    # The great helm: a rounded dome coming forward to a snout-like visor.
    pic.blob(h[0], h[1], 10.5, 10.0, IRON, bias=0.2)
    pic.poly([(h[0] + 2, h[1] - 6), (h[0] + 11, h[1] - 3), (h[0] + 12, h[1] + 4), (h[0] + 9, h[1] + 7), (h[0] + 1, h[1] + 7)], IRON, bias=0.25, sep=False)
    # The visor's slit, dark, with soul-fire looking out of it.
    pic.poly([(h[0] + 2, h[1] - 2), (h[0] + 12, h[1] - 1), (h[0] + 12, h[1] + 1.5), (h[0] + 2, h[1] + 1)], P.ramp("2a1440", "1e0f30", "140a22"), light=1, sep=False)
    pic.line((h[0] + 2, h[1] + 2), (h[0] + 11, h[1] + 3), IRON.r[4])
    pic.line((h[0] + 8, h[1] + 3), (h[0] + 8, h[1] + 6), IRON.r[1])
    for k in range(3):
        pic.px(h[0] + 5 + k * 2, h[1] + 5, IRON.r[0])
    e = p["eye"]
    if e > 0.05:
        pic.glow(h[0] + 9, h[1] - 1, SOUL_HI if e > 0.5 else SOUL_DEEP)
        pic.glow(h[0] + 10, h[1] - 1, SOUL if e > 0.5 else SOUL_DEEP)
        pic.glow(h[0] + 5, h[1] - 1, SOUL if e > 0.5 else SOUL_DEEP)
        if e > 0.8:
            pic.glow(h[0] + 9, h[1], SOUL_DEEP)
            pic.glow(h[0] + 6, h[1] - 1, SOUL_DEEP)
            pic.glow(h[0] + 11, h[1] - 2, SOUL_DEEP)
    # The crown grown into the helm: a gold band and five spikes, one snapped.
    band_y = h[1] - 7
    spikes = [(-8, 7), (-4, 10), (0, 13), (4, 5), (8, 9)]
    for dx, tall in spikes:
        x = h[0] + dx
        pic.poly([(x - 2.4, band_y + 1), (x - 0.4, band_y - tall), (x + 0.4, band_y - tall), (x + 2.4, band_y + 1)], GOLD, bias=0.3)
    pic.tube([(h[0] - 10, band_y + 2), (h[0] + 10, band_y)], 4.5, 4.5, GOLD, bias=0.2)
    for dx, c in ((-6, SOUL_DEEP), (0, SOUL), (6, SOUL_DEEP)):
        pic.px(h[0] + dx, band_y + 1, c)
        pic.px(h[0] + dx + 1, band_y + 1, c)


def _sword(pic, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    # Blade: broad at the guard, narrowing to a heavy point, two notches.
    L = BLADE_LEN
    edge_a = [at(8, 6), at(L * 0.35, 5.6), at(L * 0.4, 3.8), at(L * 0.45, 5.4), at(L * 0.86, 4.2), at(L + 7, 0)]
    edge_b = [at(L * 0.86, -4.2), at(L * 0.7, -4.8), at(L * 0.66, -3.0), at(L * 0.62, -5.0), at(8, -6)]
    pic.poly(edge_a + edge_b, BLADE, bias=0.15)
    pic.line(at(10, 0.5), at(L * 0.8, 0.5), BLADE.r[1])
    pic.line(at(10, 3.5), at(L * 0.84, 2.6), BLADE.r[4])
    for k in range(4):
        pic.glow(*at(18 + k * 13, 0.5), SOUL if k % 2 == 0 else SOUL_DEEP)
    # Crossguard, grip and pommel.
    pic.poly([at(4.5, 13), at(7.5, 13.5), at(8, -13.5), at(4.5, -13), at(5.5, 0)], GOLD, bias=0.2)
    pic.blob(*at(6, 0), 3.5, 3.5, GOLD, bias=0.3)
    pic.px(*at(6, 0), SOUL)
    pic.tube([at(-12, 0), at(4, 0)], 4.5, 4.5, GRIP)
    pic.blob(*at(-14, 0), 4.0, 4.0, GOLD, bias=0.3)


def _smear(pic, J, p):
    """The arc a big swing leaves in the air: a pale violet crescent, thin
    where the swing began and full behind the blade."""
    a0, a1, r0, r1 = p["smear"]
    c = J["sc"]
    n = 18
    outer, inner = [], []
    for k in range(n + 1):
        t = k / n
        a = math.radians(lerp(a0, a1, t))
        w = (r1 - r0) * (0.12 + 0.88 * t ** 0.8)
        outer.append((c[0] + math.cos(a) * r1, c[1] + math.sin(a) * r1 * 0.8))
        inner.append((c[0] + math.cos(a) * (r1 - w), c[1] + math.sin(a) * (r1 - w) * 0.8))
    pts = [(x, min(y, G - 1)) for x, y in outer + inner[::-1]]
    pic.poly(pts, SMEAR, bias=0.3, sep=False)


def _flame(pic, J, p):
    """Soul-fire in the raised far hand: tongues of violet flame."""
    hd = J["hand_f"]
    k = p["flame"]
    for i, (dx, h, w) in enumerate(((-3, 10, 4.0), (2, 16, 5.0), (5, 8, 3.0))):
        tip = (hd[0] + dx + 2, hd[1] - 4 - h * (0.5 + 0.5 * k))
        pic.poly([(hd[0] + dx - w, hd[1] - 2), (tip[0] - 1, tip[1] + 3), tip, (hd[0] + dx + w, hd[1] - 2)], FIRE, bias=0.4, sep=False)
    pic.blob(hd[0], hd[1] - 3, 6.0 + k, 4.5, FIRE, bias=0.5, sep=False)
    pic.glow(hd[0] + 2, hd[1] - 8 - 6 * k, SOUL_HI)


def _dust(pic, p):
    k = p["dust"]
    for i in range(10):
        x = CX + 38 + (i - 5) * 5 * (0.6 + k)
        y = G - 2 - abs(math.sin(i * 1.7)) * 6 * k
        pic.glow(x, y, (170, 156, 136, 255) if i % 2 else (124, 112, 98, 255))


def draw(p):
    pic = kit.Scaled(kit.BigPic(SIZE, G), K, CX, G)
    L = skeleton(p)
    # He falls forward, onto his face.
    a = -p["fall"] * math.pi / 2
    T = P.Frame(pivot=(L["hip"][0], G), angle=a, dx=-p["fall"] * 34, dy=-p["fall"] * 9)
    J = {k: (T(v) if isinstance(v, tuple) and k != "d" else v) for k, v in L.items()}
    if p["fall"]:
        ang = math.atan2(L["d"][1], L["d"][0]) - a
        J["d"] = (math.cos(ang), math.sin(ang))
    pic.shadow(J["hip"][0] + p["fall"] * 20, 30 + p["fall"] * 18, ry=4.5, alpha=70)
    _cape(pic, J, p)
    _arm(pic, J, False)
    _pauldron(pic, J, False)
    _leg(pic, J, False)
    if p["sword_behind"]:
        _sword(pic, J, p)
    _torso(pic, J, p)
    _leg(pic, J, True)
    _head(pic, J, p)
    if p["smear"]:
        _smear(pic, J, p)
    if not p["sword_behind"]:
        _sword(pic, J, p)
    _arm(pic, J, True)
    _pauldron(pic, J, True)
    if p["flame"]:
        _flame(pic, J, p)
    if p["dust"]:
        _dust(pic, p)
    return pic.finish()


# ------------------------------------------------------------------ poses
def _drag(**kw):
    """Holding the sword low at his side, its point dragging behind."""
    base = dict(grip=(4.0, 30.0), sword=154.0)
    base.update(kw)
    return pose(**base)


def _anims():
    a = {}
    a["idle"] = [_drag(by=b, cape=c, eye=e) for b, c, e in ((0, 0, 1), (0.6, 0.3, 1), (1.2, 0.5, 0.9), (0.6, 0.2, 1))]
    a["walk"] = []
    for k in range(8):
        bob = -2.0 * abs(math.sin(k / 8 * math.tau))
        a["walk"].append(_drag(t=k / 8, walk=1.0, by=bob, lean=5.0, cape=0.6 + 0.3 * math.sin(k / 8 * math.tau), sword=156 + bob,
                               grip=(4.0, 30.0 + bob * 0.5), far_hand=(4 - 6 * math.sin(k / 8 * math.tau), 28)))
    # The usual blow: chambered over his shoulder, then cut down in front.
    a["windup"] = [pose(two=True, lean=2 - k * 0.8, crouch=k * 0.6, grip=(4 - k * 2.4, 22 - k * 6.0), sword=154 + k * 12 + (60 if k > 2 else 0) * (k - 2) / 3,
                        sword_behind=k >= 3, head=-0.5 * k / 5) for k in range(6)]
    a["windup"][-1].update(grip=(-10.0, -10.0), sword=-125.0)
    a["windup"][-2].update(grip=(-8.0, -6.0), sword=-135.0)
    a["windup"][-3].update(grip=(-6.0, 0.0), sword=-150.0)
    a["lunge"] = [pose(two=True, lean=4, grip=(4, -14), sword=-60, jaw=0.5, smear=None),
                  pose(two=True, lean=7, crouch=3, grip=(10, 6), sword=-14, jaw=1, smear=(-110, -10, 40, 70)),
                  pose(two=True, lean=8, crouch=5, grip=(20, 20), sword=34, jaw=1, smear=(-80, 30, 46, 84), dust=0.6),
                  pose(two=True, lean=8, crouch=5, grip=(20, 21), sword=36, jaw=0.6, dust=1.0),
                  pose(two=True, lean=6, crouch=3, grip=(16, 24), sword=50, dust=0.5),
                  pose(two=False, lean=3, crouch=1, grip=(8, 28), sword=120)]
    a["hurt"] = [_drag(lean=-5, bx=-3, head=-2, jaw=0.8, eye=0.5, cape=-0.5), _drag(lean=-3, bx=-2, head=-1, jaw=0.4), _drag(lean=0, bx=-1)]
    a["death"] = [_drag(lean=-5, head=-2, jaw=1, eye=0.7, cape=-0.4),
                  pose(kneel=0.4, lean=4, grip=(18, 32), sword=92, planted=True, head=1, eye=0.6, core=0.8),
                  pose(kneel=1.0, lean=6, grip=(20, 30), sword=90, planted=True, head=2, eye=0.4, core=0.6),
                  pose(kneel=1.0, lean=8, grip=(20, 32), sword=90, planted=True, head=3, eye=0.2, core=0.4, jaw=0.6),
                  pose(kneel=0.6, lean=8, fall=0.3, grip=(16, 34), sword=80, head=3, eye=0.0, core=0.2, jaw=0.8),
                  pose(kneel=0.25, lean=8, fall=0.65, grip=(14, 36), sword=60, head=3, eye=0.0, core=0.0, jaw=1),
                  pose(kneel=0.0, lean=8, fall=0.92, grip=(14, 36), sword=40, head=3, eye=0.0, core=0.0, jaw=1, by=1),
                  pose(kneel=0.0, lean=8, fall=1.0, grip=(14, 36), sword=30, head=3, eye=0.0, core=0.0, jaw=1, by=2)]
    # Knelt on his planted sword, head bowed and dark; the soul-fire wakes
    # in his eyes, he rises, wrenches the sword free and roars.
    kneel = dict(planted=True, grip=(20, 8), sword=90.0, two=True)
    a["intro"] = [pose(kneel=1.0, lean=7, head=3, eye=0.0, core=0.2, **kneel),
                  pose(kneel=1.0, lean=7, head=3, eye=0.3, core=0.5, **kneel),
                  pose(kneel=1.0, lean=6, head=1.5, eye=1.0, core=1.0, **kneel),
                  pose(kneel=0.55, lean=4, head=0.5, eye=1.0, core=1.0, **kneel),
                  pose(kneel=0.1, lean=2, head=0, eye=1.0, grip=(18, 18), sword=80.0, two=True),
                  pose(lean=-2, head=-2, jaw=0.6, grip=(22, 2), sword=-20.0, far_hand=(-14, 8), cape=-0.6),
                  pose(lean=-3, head=-3, jaw=1.0, grip=(24, 0), sword=-28.0, far_hand=(-18, 4), cape=-0.9, flame=0.6),
                  pose(lean=-3, head=-3, jaw=1.0, grip=(24, 0), sword=-30.0, far_hand=(-18, 3), cape=-1.0, flame=1.0)]
    # Cleave: drawn far back and low, then swept round in front.
    a["cleave_windup"] = [pose(two=True, lean=2 - k, crouch=k * 0.8, grip=(-2 - k * 2.0, 22 - k * 1.5), sword=160 + k * 4.5,
                               head=-0.3 * k, cape=-0.2 * k) for k in range(6)]
    a["cleave"] = [pose(two=True, lean=3, crouch=3, grip=(6, 12), sword=110, smear=(175, 125, 52, 66)),
                   pose(two=True, lean=7, crouch=4, grip=(8, 12), sword=22, jaw=1, smear=(160, 15, 58, 74)),
                   pose(two=True, lean=8, crouch=4, grip=(18, 14), sword=-38, jaw=1, smear=(110, -40, 66, 84)),
                   pose(two=True, lean=6, crouch=3, grip=(16, 14), sword=-46, jaw=0.6),
                   pose(two=True, lean=4, crouch=2, grip=(12, 20), sword=-20),
                   _drag(lean=3, crouch=1)]
    # Slam: raised high in both hands, brought down onto the ground.
    a["slam_windup"] = [pose(two=True, lean=2 - k * 0.9, crouch=-k * 0.3, grip=(2 - k * 1.4, 18 - k * 7.0), sword=-20 - k * 16,
                             head=-0.6 * k, cape=-0.15 * k, sword_behind=k >= 4) for k in range(6)]
    a["slam_windup"][-1].update(grip=(-6.0, -24.0), sword=-104.0)
    a["slam"] = [pose(two=True, lean=4, grip=(6, -18), sword=-60, jaw=0.6, smear=(-120, -40, 50, 90)),
                 pose(two=True, lean=8, crouch=4, grip=(6, 6), sword=-18, jaw=1, smear=(-100, -6, 50, 82)),
                 pose(two=True, lean=10, crouch=8, grip=(22, 24), sword=38, jaw=1, dust=0.7),
                 pose(two=True, lean=10, crouch=8, grip=(22, 25), sword=39, jaw=1, dust=1.2),
                 pose(two=True, lean=8, crouch=6, grip=(20, 26), sword=40, jaw=0.5, dust=0.8),
                 pose(two=True, lean=6, crouch=3, grip=(16, 26), sword=60)]
    # Cast: the sword planted before him, his other hand raised in soul-fire.
    planted = dict(planted=True, grip=(20, 14), sword=90.0)
    a["cast_windup"] = [pose(lean=3, far_hand=(-4 + k * 4.5, 20 - k * 17), flame=0.2 * k, **planted) for k in range(4)]
    a["cast"] = [pose(lean=1 - k * 0.5, head=-1 - k * 0.3, jaw=0.4 + 0.15 * k, far_hand=(10, -34), flame=0.6 + 0.08 * k, core=1.0, **planted)
                 for k in range(6)]
    # Charge: shoulder down, the sword trailing low behind.
    a["charge_windup"] = [pose(lean=2 + k * 2, crouch=k * 1.5, grip=(0, 30), sword=160, far_hand=(6, 20), stance=k, head=0.5 * k) for k in range(4)]
    a["charge"] = [pose(t=k / 6, walk=1.4, lean=12, crouch=4, by=-2.0 * abs(math.sin(k / 6 * math.tau)), grip=(-2, 30), sword=165,
                        far_hand=(10, 16), head=2, cape=1.0, jaw=0.5) for k in range(6)]
    return a


ANIMS = _anims()
