"""The masked noble: a courtier of Saint Lull in a long embroidered coat of
plum and gold over a waistcoat, a lace ruff and cuffs, white stockings and
buckled shoes, a powdered wig tied with a ribbon, and a porcelain mask with
a painted smile where a face should be. It walks with a mincing grace and
fights with a slim court sword: a bow, a lunge, a flick. Struck, the mask
tilts; it dies as the mask drops away to show only darkness beneath, and
the coat crumples empty.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
COAT = ramp("a86aa0", "844e80", "623862", "442644", "2c182c")
FAR = K.darker(COAT, 0.74)
GOLD = ramp("fff0a8", "f0cc60", "c09a30", "8a6a1c", "5a4410")
LACE = ramp("ffffff", "eceaf0", "cdc8d4", "a49eae", "787284")
WIG = ramp("f4f0ec", "dcd6d0", "b8b0aa", "8e8680", "625a56")
MASK = ramp("fffaf4", "f0e6dc", "d4c6b8", "a8988a", "7a6c60")
HOSE = ramp("f4f2f8", "dcd8e4", "b8b4c4", "8c889c", "625e72")
SHOE = ramp("4a3a44", "342830", "241c22", "181216", "0e0a0c")
STEEL = ramp("ffffff", "dce4ec", "aab4c0", "7a8492", "4e5662")
VOID = C("060408")
OUT = C("120a12")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, step=(0.0, 0.0), blade=0.0, thrust=0.0, flick=0, tilt=0.0, unmask=0.0, empty=0.0, bow=0.0, head=0.0)
    p.update(kw)
    return p


def _mince():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        out.append(pose(by=-max(0, math.sin(a)) * 0.8, step=(math.sin(a) * 3.5, max(0, math.cos(a)) * 2.5), lean=0.4, head=math.sin(a) * 0.3))
    return out


ANIMS = {
    "idle": [pose(), pose(by=0.5, head=0.3), pose(by=0.5, head=0.6, blade=0.1), pose(head=0.3)],
    "walk": _mince(),
    "windup": [pose(bow=min(k, 3) / 3 * 0.8 if k < 4 else 0.3, blade=k / 5, lean=-k * 0.3, step=(-k * 0.6, 0)) for k in range(6)],
    "lunge": [pose(thrust=0.5, lean=3, bx=4, step=(6, 0), blade=1), pose(thrust=1.0, lean=4, bx=8, step=(9, 0), blade=1, flick=1),
              pose(thrust=0.9, lean=3.5, bx=8, step=(9, 0), blade=1, flick=2), pose(thrust=0.5, lean=2, bx=6, step=(6, 0), blade=0.6),
              pose(thrust=0.2, lean=1, bx=3, step=(3, 0), blade=0.3), pose()],
    "hurt": [pose(tilt=1.0, bx=-3, lean=-2), pose(tilt=0.6, bx=-2, lean=-1), pose(tilt=0.2, bx=-1)],
    "death": [pose(tilt=1.0, lean=-2), pose(unmask=0.3, tilt=1.0), pose(unmask=0.6, lean=1), pose(unmask=1.0, lean=2), pose(unmask=1.0, empty=0.35),
              pose(unmask=1.0, empty=0.7), pose(unmask=1.0, empty=1.0), pose(unmask=1.0, empty=1.0)],
    "rest": [pose(by=1, head=-0.6), pose(by=1, head=-0.4), pose(by=1, head=-0.6), pose(by=1, head=-0.8)],
    "scratch": [pose(bow=0.6), pose(bow=0.9), pose(bow=0.6), pose()],
    "stretch": [pose(), pose(blade=0.5, lean=-1), pose(blade=0.9, lean=-1.5), pose()],
}


def _mask_shape(cx, cy):
    return union(ellipse(cx, cy, 3.6, 4.6), ellipse(cx + 1.6, cy + 1.4, 2.4, 2.6))


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 42 + p["bx"]
    empty = p["empty"]
    cv.shadow(cx + 1, 11 + empty * 4, alpha=65)
    if empty >= 1:
        # The empty coat in a heap, the wig and the mask face up beside it.
        cv.paint(union(ellipse(cx, G - 3, 12, 4), ellipse(cx - 3, G - 5, 7, 3)), COAT)
        cv.line((cx - 10, G - 3), (cx + 10, G - 2), GOLD[2])
        cv.paint(ellipse(cx + 11, G - 3, 4, 2.6), WIG)
        cv.paint(_mask_shape(cx - 12, G - 4), MASK)
        cv.line((cx - 12, G - 3), (cx - 10, G - 2.5), C("a83040"))
        cv.paint(capsule(cx - 18, G, cx + 18, G - 2, 0.6, 0.6), STEEL)
        cv.outline(OUT)
        return cv.image()
    sink = empty * 12
    lean = p["lean"] + p["bow"] * 5
    hip = (cx, G - 17 + p["by"] + sink)
    sh = (cx + 2 + lean, hip[1] - 12 + p["bow"] * 3)
    head = (sh[0] + 2 + p["head"] * 0.3 + p["bow"] * 2, sh[1] - 5 + p["bow"] * 2)
    sx, up = p["step"]
    # Far leg in white hose and a buckled shoe.
    ff = (hip[0] - 2 - (sx * 0.3 if p["thrust"] else sx), G - 1)
    knee = K.ik((hip[0] - 1, hip[1]), ff, 8, 8, -1)
    cv.paint(union(capsule(hip[0] - 1, hip[1], knee[0], knee[1], 1.9, 1.6), capsule(knee[0], knee[1], ff[0], ff[1] - 1, 1.6, 1.3)), K.darker(HOSE, 0.8))
    cv.paint(capsule(ff[0] - 1, ff[1] - 1, ff[0] + 3, ff[1] - 0.5, 1.3, 1.1), SHOE)
    # The coat's long skirts behind, flaring as it moves.
    flare = p["thrust"] * 4 + abs(sx) * 0.4
    cv.paint(polygon([(hip[0] - 4, hip[1] - 3), (hip[0] + 1, hip[1] - 3), (hip[0] - 1, hip[1] + 9), (hip[0] - 7 - flare, hip[1] + 8)], nx=-0.3), FAR)
    # Far arm held behind the back with a lace cuff, as a duellist does.
    cv.paint(capsule(sh[0] - 3, sh[1] + 1, hip[0] - 4, hip[1] - 2, 1.8, 1.6), FAR)
    cv.paint(ellipse(hip[0] - 4.5, hip[1] - 1.5, 1.6, 1.4), LACE)
    # The body: waistcoat and coat, buttons, gold embroidery down the front.
    body = union(capsule(hip[0], hip[1] - 2, sh[0], sh[1] + 2, 4.4, 4.6), ellipse(hip[0], hip[1] - 1, 4.8, 3.2))
    cv.paint(body, COAT)
    cv.body = body[0].copy()
    cv.paint(polygon([(sh[0] + 1, sh[1] + 2), (sh[0] + 4, sh[1] + 2), (hip[0] + 4, hip[1] - 1), (hip[0] + 1, hip[1] - 1)]), GOLD, bands=(0.9, 0.5, 0.1, -0.3))
    for k in range(4):
        cv.put(K.lerp(sh[0] + 2.5, hip[0] + 2.5, k / 3.5), K.lerp(sh[1] + 3, hip[1] - 2, k / 3.5), GOLD[4])
    for k in range(5):
        y = K.lerp(sh[1] + 1, hip[1], k / 4)
        cv.put(K.lerp(sh[0] - 2, hip[0] - 3, k / 4), y, GOLD[1] if k % 2 else GOLD[2])
    cv.paint(polygon([(hip[0] + 1, hip[1] - 3), (hip[0] + 5, hip[1] - 3), (hip[0] + 6 + flare * 0.3, hip[1] + 8), (hip[0] + 1, hip[1] + 8)], nx=-0.1), COAT)
    # The ruff: a wheel of lace at the throat.
    cv.paint(ellipse(sh[0] + 1, sh[1] + 0.5, 4.5, 2.2), LACE)
    for k in range(5):
        cv.put(sh[0] - 2.5 + k * 1.8, sh[1] + 1.5, LACE[3])
    # Head: the powdered wig with its ribbon, the porcelain mask.
    cv.paint(union(ellipse(head[0] - 1, head[1] - 1, 5, 4.8), ellipse(head[0] - 4.5, head[1] + 2, 2.6, 2.4), ellipse(head[0] - 5.5, head[1] + 5, 2, 2)), WIG)
    for k in range(3):
        cv.line((head[0] - 5, head[1] - 2 + k * 2.5), (head[0] - 2, head[1] - 3 + k * 2.5), WIG[3])
    cv.paint(polygon([(head[0] - 6, head[1] + 2), (head[0] - 9, head[1] + 1), (head[0] - 8, head[1] + 4)]), [C("2a2a44")] * 5)
    um = p["unmask"]
    face = (head[0] + 1.5, head[1] + 1)
    cv.flat(_mask_shape(face[0], face[1])[0], VOID)
    if um < 1.0:
        tilt = p["tilt"]
        mx, my = face[0] + um * 3, face[1] + um * 14 - tilt * 0.5
        cv.paint(_mask_shape(mx, my), MASK)
        # The painted face: arched brows, dark lashes, rouge and a red smile.
        cv.line((mx - 1 + tilt * 0.3, my - 2), (mx + 0.5, my - 2.5), C("3a2a2a"))
        cv.line((mx + 1.5, my - 2.5), (mx + 3.2, my - 2), C("3a2a2a"))
        cv.put(mx, my - 1, C("181018"))
        cv.put(mx + 2.5, my - 1, C("181018"))
        cv.put(mx - 1, my + 1, C("f0a0a8"))
        cv.put(mx + 3.4, my + 1, C("f0a0a8"))
        cv.line((mx + 0.3, my + 2.4), (mx + 2.8, my + 2.4 - tilt * 0.5), C("a83040"))
        cv.put(mx + 0.1, my + 1.9, C("a83040"))
        cv.put(mx + 3.0, my + 1.9 - tilt * 0.5, C("a83040"))
    else:
        cv.paint(_mask_shape(cx + 10, G - 4), MASK)
        cv.line((cx + 10, G - 3), (cx + 12, G - 2.5), C("a83040"))
    # Near leg.
    nf = (hip[0] + 1 + sx, G - 1 - up)
    knee = K.ik((hip[0] + 1, hip[1] + 1), nf, 8, 8, -1)
    cv.paint(union(capsule(hip[0] + 1, hip[1] + 1, knee[0], knee[1], 2.1, 1.8), capsule(knee[0], knee[1], nf[0], nf[1] - 1, 1.8, 1.4)), HOSE, seam=HOSE[4], only=cv.body)
    cv.paint(capsule(nf[0] - 1, nf[1] - 1, nf[0] + 3, nf[1] - 0.5, 1.4, 1.2), SHOE)
    cv.put(nf[0] + 1, nf[1] - 1.5, GOLD[1])
    # Near arm and the court sword.
    ns = (sh[0] + 1, sh[1] + 1.5)
    t = p["thrust"]
    bl = p["blade"]
    if t > 0:
        hand = (ns[0] + 6 + t * 5, ns[1] + 1)
        ang = math.radians(-4 + (8 if p["flick"] == 2 else 0))
    else:
        hand = (ns[0] + 5 - bl * 6, ns[1] + 6 - bl * 9)
        ang = math.radians(60 - bl * 150)
    el = K.ik(ns, hand, 5, 5, 1)
    cv.paint(union(capsule(ns[0], ns[1], el[0], el[1], 2.0, 1.8), capsule(el[0], el[1], hand[0], hand[1], 1.8, 1.6)), COAT, seam=COAT[4], only=cv.body)
    cv.paint(ellipse(hand[0], hand[1], 1.8, 1.6), LACE)
    tip = (hand[0] + math.cos(ang) * 18, hand[1] + math.sin(ang) * 18)
    cv.line((hand[0] + math.cos(ang) * 2, hand[1] + math.sin(ang) * 2), tip, STEEL[1])
    cv.line((hand[0] + math.cos(ang) * 3, hand[1] + math.sin(ang) * 3 + 1), (K.lerp(hand[0], tip[0], 0.8), K.lerp(hand[1], tip[1], 0.8) + 1), STEEL[3])
    cv.paint(ellipse(hand[0] + math.cos(ang) * 1.5, hand[1] + math.sin(ang) * 1.5, 1.8, 1.8), GOLD)
    if p["flick"]:
        for k in range(8):
            a = ang - 0.5 + k * 0.12
            cv.put(hand[0] + math.cos(a) * 19, hand[1] + math.sin(a) * 19, STEEL[0][:3] + (220 - k * 20,))
    cv.outline(OUT)
    return cv.image()
