"""The rot cultist: a stooped figure in a long hooded robe of mouldy green
and brown, frayed at the hem and stained, rope belted, two sickly green
points of light under the hood. Pale, spotted hands grip a crooked staff
hung with a glass jar of glowing rot. It lifts the staff while a ball of
green blight swells at its head, then casts it forward; struck, it reels;
it dies sinking into an empty heap of robes that breathes out green mist.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
ROBE = ramp("8a7a6a", "6a5c4e", "4e4238", "362e28", "221c18")
TRIM = C("6a9a3a")
FAR = K.darker(ROBE, 0.74)
STAIN = ramp("8a6a44", "6a4e30", "4c3820", "342614", "22180c")
SKIN = ramp("c8c8a0", "a4a47c", "80805c", "5c5c40", "3c3c28")
STAFF = ramp("7a5a3a", "5a4028", "402c1a", "2c1e12", "1c140a")
ROT = ramp("e0ffa0", "a8f060", "6ac030", "3c8a1c", "1e5a0e")
ROPE = C("b49a6a")
OUT = C("0e120a")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, sway=0.0, staff_up=0.0, orb=0.0, cast=0.0, eye=1.0, reel=0.0, sink=0.0, hand_out=0.0)
    p.update(kw)
    return p


ANIMS = {
    "idle": [pose(sway=s) for s in (0, 0.5, 1, 0.5)],
    "walk": [pose(sway=math.sin(k / 8 * math.tau) * 1.5, by=-abs(math.sin(k / 8 * math.tau)) * 0.8, lean=0.6) for k in range(8)],
    "windup": [pose(staff_up=k / 5, orb=k / 5, lean=-k * 0.25, hand_out=k / 5) for k in range(6)],
    "lunge": [pose(staff_up=0.6, cast=0.3, lean=1.5, hand_out=1), pose(staff_up=0.3, cast=0.65, lean=2, hand_out=1), pose(staff_up=0.1, cast=1.0, lean=1.5, hand_out=0.6),
              pose(lean=0.8, hand_out=0.3), pose(lean=0.3), pose()],
    "hurt": [pose(reel=1.0, bx=-3, eye=0.0), pose(reel=0.5, bx=-2, eye=0.0), pose(reel=0.1, bx=-1)],
    "death": [pose(reel=1.0, eye=0.0), pose(reel=0.5, sink=0.2, eye=0.0), pose(sink=0.4, eye=0.0), pose(sink=0.6, eye=0.0), pose(sink=0.8, eye=0.0),
              pose(sink=1.0, eye=0.0), pose(sink=1.0, eye=0.0, sway=1), pose(sink=1.0, eye=0.0, sway=2)],
    "rest": [pose(by=3, lean=2, eye=0.4), pose(by=3, lean=2.2, eye=0.4), pose(by=3, lean=2.4, eye=0.1), pose(by=3, lean=2.2, eye=0.4)],
    "scratch": [pose(lean=1), pose(lean=-1), pose(lean=1), pose()],
    "stretch": [pose(), pose(staff_up=0.5, lean=-1), pose(staff_up=0.8, lean=-1.5, orb=0.3), pose()],
}


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 44 + p["bx"] - p["reel"] * 2
    sink = p["sink"]
    cv.shadow(cx + 1, 12 + sink * 4, alpha=65)
    lean = p["lean"] - p["reel"] * 2
    h = 30 * (1 - sink * 0.8)
    top = G - h + p["by"]
    sway = p["sway"]
    # Far hand on the staff, the staff behind the robe.
    up = p["staff_up"]
    staff_x = cx + 13 + up * 2 - p["reel"] * 2
    staff_top = (staff_x - 1 + up * 1, G - 30 - up * 8)
    if sink >= 0.5:
        # An empty heap of robes, the hood fallen on top, the staff beside.
        cv.paint(capsule(cx - 14, G - 1, cx + 16, G - 3, 1.1, 1.0), STAFF)
        heap = union(ellipse(cx, G - 4, 12, 5), ellipse(cx - 4, G - 6, 7, 4))
        cv.paint(heap, ROBE)
        cv.paint(union(ellipse(cx + 7, G - 7, 4.5, 3.5), polygon([(cx + 4, G - 9), (cx - 1, G - 7), (cx + 4, G - 5)])), ROBE)
        cv.line((cx - 10, G - 1), (cx + 10, G - 1), TRIM)
        for k in range(6):
            x = cx - 6 + k * 2.5 + math.sin(k + sway) * 1.5
            y = G - 8 - (k * 3 + sink * 8) % 14
            cv.put(x, y, ROT[2][:3] + (150,))
        cv.outline(OUT)
        return cv.image()
    # The robe: narrow at the shoulders, belling to a frayed hem.
    sh = (cx + 1 + lean, top + 9)
    hem_l, hem_r = cx - 10 - sway * 0.5, cx + 9 + sway * 0.5
    robe_pts = [(sh[0] - 5, sh[1]), (sh[0] + 5, sh[1]), (hem_r, G - 1)]
    for k in range(7):
        x = K.lerp(hem_r, hem_l, k / 6)
        robe_pts.append((x, G - 1 + (2 if k % 2 else 0) - (0 if k % 2 else 1)))
    robe_pts.append((hem_l, G - 1))
    robe = polygon(robe_pts, nx=-0.2)
    cv.paint(union(robe, ellipse(sh[0], sh[1] + 1, 6, 4)), ROBE, bands=(0.9, 0.6, 0.15, -0.35))
    cv.body = robe[0].copy()
    for k in range(len(robe_pts) - 3):
        a, b = robe_pts[2 + k], robe_pts[3 + k]
        cv.line((a[0], a[1] - 1), (b[0], b[1] - 1), TRIM)
    cv.line((sh[0] - 5, sh[1]), (hem_l + 1, G - 3), TRIM)
    # Folds and stains on the robe; a rope belt.
    for k, dx in enumerate((-4, 0, 4)):
        cv.line((sh[0] + dx * 0.4, sh[1] + 4), (cx + dx * 1.6 + sway * 0.3, G - 3), ROBE[3] if k else ROBE[2])
    for (dx, dy) in ((-6, -4), (-5, -3), (3, -6), (4, -5), (-2, -8)):
        x, y = cx + dx, G + dy
        if 0 <= int(y) < K.F and cv.body[int(y), int(x)]:
            cv.put(x, y, STAIN[2])
    belt_y = sh[1] + 9
    cv.line((sh[0] - 5, belt_y), (sh[0] + 6, belt_y + 0.5), ROPE)
    cv.line((sh[0] + 3, belt_y + 1), (sh[0] + 2, belt_y + 6), ROPE)
    if sink < 0.5:
        cv.paint(capsule(staff_x, G - 1, staff_top[0], staff_top[1], 1.1, 1.0), STAFF)
        # The crook at its head and the jar hanging from it.
        hook = [(staff_top[0], staff_top[1]), (staff_top[0] - 2, staff_top[1] - 3), (staff_top[0] - 5, staff_top[1] - 3), (staff_top[0] - 6, staff_top[1] - 1)]
        for a, b in zip(hook, hook[1:]):
            cv.paint(capsule(a[0], a[1], b[0], b[1], 1.0, 1.0), STAFF)
        jar = (staff_top[0] - 6, staff_top[1] + 3 + math.sin(sway) * 0.5)
        cv.line((jar[0], staff_top[1] - 1), (jar[0], jar[1] - 2), ROPE)
        cv.paint(ellipse(jar[0], jar[1], 2.2, 2.6), [C("c8e8d0"), C("a0c8b0"), C("789c88"), C("506c5c"), C("304440")])
        cv.flat(ellipse(jar[0], jar[1] + 0.5, 1.3, 1.6)[0], ROT[1], glow=True)
    # The hood: deep, its point drooping back, the face lost in shadow.
    hd = (sh[0] + 2 + lean * 0.3, sh[1] - 5)
    hood = union(ellipse(hd[0], hd[1], 5.5, 5.5), polygon([(hd[0] - 4, hd[1] - 3), (hd[0] - 9, hd[1] + 1), (hd[0] - 4, hd[1] + 2)]))
    cv.paint(hood, ROBE)
    cv.flat(ellipse(hd[0] + 2.2, hd[1] + 0.8, 3, 3.5)[0], C("0a0c08"))
    if p["eye"] > 0.3:
        for dx in (1.2, 3.4):
            cv.put(hd[0] + dx, hd[1] + 0.3, ROT[1], glow=True)
    # Near arm: the sleeve out to a pale spotted hand on the staff, or
    # thrust forward as it casts.
    out = p["hand_out"]
    hand = (staff_x - 0.5, G - 18 - up * 6) if out < 0.5 else (sh[0] + 9 + out * 2, sh[1] + 3 - out * 2)
    s = (sh[0] + 1, sh[1] + 2)
    cv.paint(union(capsule(s[0], s[1], hand[0] - 1.5, hand[1], 2.6, 2.2), ellipse(hand[0] - 2, hand[1] + 0.5, 2.6, 2.4)), ROBE, seam=ROBE[4], only=cv.body)
    cv.paint(ellipse(hand[0], hand[1], 1.6, 1.5), SKIN)
    cv.put(hand[0] + 0.5, hand[1] - 0.5, C("6a7a40"))
    # The blight gathering, then cast.
    if p["orb"] > 0:
        r = 1 + p["orb"] * 3
        o = (staff_top[0] - 2, staff_top[1] - 4 - r)
        cv.flat(ellipse(o[0], o[1], r, r)[0], ROT[2], glow=True)
        cv.flat(ellipse(o[0] - r * 0.3, o[1] - r * 0.3, r * 0.5, r * 0.5)[0], ROT[0], glow=True)
        for k in range(5):
            a = k / 5 * math.tau + p["orb"] * 3
            cv.put(o[0] + math.cos(a) * (r + 3), o[1] + math.sin(a) * (r + 3), ROT[1], glow=True)
    if p["cast"] > 0:
        bx = hand[0] + 3 + p["cast"] * 28
        by = hand[1] - 1
        cv.flat(ellipse(bx, by, 3.5, 3)[0], ROT[2], glow=True)
        cv.flat(ellipse(bx + 0.5, by - 0.5, 1.8, 1.5)[0], ROT[0], glow=True)
        for k in range(6):
            cv.put(bx - 4 - k * 2, by + math.sin(k * 1.4) * 2, ROT[min(1 + k // 2, 4)], glow=True)
    # Dying, a breath of green mist rises from the empty robes.
    if sink > 0.5:
        for k in range(6):
            x = cx - 6 + k * 2.5 + math.sin(k + sway) * 1.5
            y = G - 6 - (k * 3 + sink * 8) % 14
            cv.put(x, y, ROT[2][:3] + (150,))
    cv.outline(OUT)
    cv.halo(ROT[3], alpha=70, reach=1)
    return cv.image()
