"""The cinder imp: a small hovering devil of the Heartbound, skin charred
black as a coal and split by glowing seams, its belly molten, stubby horns, long pointed
ears, a wide toothy grin, leather bat wings beating hard to hold it up,
dangling clawed legs and a thin tail tipped with a flame. It cups a
fireball in its claws, then hurls it; struck, it tumbles in the air; it
dies bursting in a puff of ash and drops as a smouldering heap. Seen as
the world is, from the side and a little above, facing right.
"""
import math

import monster_paint as P

SIZE = 96
G = P.GROUND
SKIN = P.ramp("6a5250", "3e2c2e", "201416")      # charred black
LAVA = P.ramp("ffe08a", "ff8a2a", "c0401c")
WING = P.ramp("b84a3c", "7e2a2c", "4a161c")
HORN = P.ramp("e8d6b8", "a48e78", "5e4c44")
ASH = P.ramp("8a8486", "5e585c", "3a3438")
SEAM = P.H("ffa030")
FIRE_HI = P.H("fff2a0")
FIRE = P.H("ffb030")
FIRE_LO = P.H("e8501c")
EYE = P.H("fff2a0")
DARK = P.H("200a0e")
TOOTH = P.H("f4ead6")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, flap=0.0, tilt=0.0, arm=0.0, ball=0.0, shot=0.0, eye=1.0, tumble=0.0, puff=0.0, heap=0.0, sit=0.0,
             grin=0.0)
    p.update(kw)
    return p


def _hover(n, fast=False):
    return [pose(t=k / n, flap=math.sin(k / n * math.tau * (2 if fast else 1)), by=-math.sin(k / n * math.tau) * 1.5, tilt=1.0 if fast else 0.0)
            for k in range(n)]


ANIMS = {
    "idle": _hover(4),
    "walk": _hover(8, True),
    "windup": [pose(t=k / 6, flap=math.sin(k * 1.4), arm=-k / 5, ball=k / 5, by=-k * 0.5, grin=k / 5) for k in range(6)],
    "lunge": [pose(t=0.1, flap=1, tilt=1.5, arm=1.0, shot=0.15, bx=1, grin=1), pose(t=0.3, flap=-1, tilt=1.0, arm=0.8, shot=0.45, bx=1, grin=1),
              pose(t=0.5, flap=0.6, arm=0.5, shot=0.8, grin=0.5), pose(t=0.7, flap=-0.4, arm=0.2), pose(t=0.85, flap=0.5), pose(t=1.0)],
    "hurt": [pose(tumble=1.0, bx=-3, by=-1, eye=0.0, flap=-0.8), pose(tumble=0.5, bx=-2, eye=0.0), pose(tumble=0.15, bx=-1)],
    "death": [pose(tumble=1.0, eye=0.0, flap=-1), pose(tumble=1.5, eye=0.0, by=3, flap=-1), pose(puff=0.3, tumble=1.8, by=6, eye=0.0),
              pose(puff=0.7), pose(puff=1.0, heap=1.0), pose(heap=1.0, puff=0.6, t=0.25), pose(heap=1.0, puff=0.3, t=0.5),
              pose(heap=1.0, t=0.75)],
    "rest": [pose(t=k / 4, sit=1.0, flap=-1.0, eye=(0.0 if k in (2, 3) else 1.0)) for k in range(4)],
    "scratch": [pose(arm=0.5, tilt=-0.5), pose(arm=0.2), pose(arm=0.5, tilt=-0.5), pose()],
    "stretch": [pose(), pose(flap=1.3, arm=-0.5), pose(flap=1.6, arm=-1.0, grin=1), pose(flap=0.5)],
}


def _wing(pic, root, flap, far):
    """A leather bat wing: three bony fingers fanned up and back, webbing
    between them scalloped along the trailing edge."""
    mat = P.far(WING) if far else WING
    turn = flap * 28 + (12 if far else 0)
    tips = []
    for ang, ln in ((-160, 11.0), (-125, 13.0), (-92, 11.5)):
        a = math.radians(ang + turn)
        tips.append((root[0] + math.cos(a) * ln, root[1] + math.sin(a) * ln))
    pts = [root, (root[0] - 3.0, root[1] + 1.5), tips[0]]
    for k in range(2):
        m = P.lerp2(tips[k], tips[k + 1], 0.5)
        pts.append(P.lerp2(m, root, 0.3))
        pts.append(tips[k + 1])
    pts.append((root[0] + 1.5, root[1] - 0.5))
    pic.poly(pts, mat, sep=True, bias=0.25)
    bone = HORN.r[2] if not far else HORN.r[3]
    for t in tips:
        pic.line(root, t, HORN.r[2] if not far else HORN.r[1])
    pic.px(tips[2][0], tips[2][1], bone)


def _fireball(pic, x, y, r):
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            d = math.hypot(dx, dy)
            if d <= r:
                c = FIRE_HI if d <= r * 0.4 else FIRE if d <= r * 0.75 else FIRE_LO
                pic.glow(x + dx, y + dy, c)


def _heap(pic, p):
    cx = 46
    pic.shadow(cx, 9, alpha=50)
    pic.blob(cx, G - 2.5, 7.5, 3.0, ASH, bias=0.1)
    pic.blob(cx - 3, G - 4.0, 2.8, 2.0, SKIN, sep=False)
    # Stubs of horn and a crumpled wing in the ash.
    pic.poly([(cx + 2, G - 4.5), (cx + 4, G - 8), (cx + 5, G - 4.5)], HORN)
    pic.poly([(cx - 8, G - 3), (cx - 12, G - 7), (cx - 9, G - 6), (cx - 7, G - 9), (cx - 5, G - 4)], P.far(WING))
    for k, (dx, dy) in enumerate(((-4, -3), (0, -2), (3, -3), (5, -2), (-1, -4))):
        if (k + int(p["t"] * 4)) % 3:
            pic.glow(cx + dx, G + dy, SEAM)
    # A thread of smoke rising.
    for k in range(4):
        y = G - 8 - k * 3 - p["t"] * 3
        x = cx + 1 + math.sin(k * 1.3 + p["t"] * math.tau) * 1.5
        pic.px(x, y, ASH.r[1 + k % 2])


def draw(p):
    pic = P.Pic()
    if p["heap"]:
        _heap(pic, p)
    if p["puff"] and not p["heap"] or p["heap"] and p["puff"]:
        # The ash cloud as it bursts.
        cy = G - 18 + p["heap"] * 10
        for k in range(int(4 + p["puff"] * 3)):
            pic.blob(46 + math.cos(k * 2.3) * p["puff"] * 3, cy + math.sin(k * 2.3) * p["puff"] * 2, 3.0, 2.4, ASH, sep=False)
        for k in range(14):
            a = k / 14 * math.tau
            rr = 3 + p["puff"] * 7 * (0.6 + 0.4 * ((k * 7) % 5) / 4)
            x, y = 46 + math.cos(a) * rr, cy + math.sin(a) * rr * 0.6
            pic.blob(x, y, 1.8, 1.6, ASH, sep=False)
        if not p["heap"]:
            for k in range(5):
                pic.glow(46 + math.cos(k * 1.7) * 4, cy + math.sin(k * 1.7) * 3, SEAM)
        if p["puff"] >= 0.7 or p["heap"]:
            return pic.finish()
    if p["heap"]:
        return pic.finish()
    cx = 46 + p["bx"]
    cy = G - 24 + p["by"] + p["sit"] * 14
    tilt = p["tilt"] - p["tumble"] * 3
    pic.shadow(46 + p["bx"] * 0.5, 7, alpha=50)
    _wing(pic, (cx - 1, cy - 4), p["flap"], True)
    # The tail, tipped with a flame.
    tail = [(cx - 4, cy + 3)]
    for k in range(1, 5):
        t = k / 4
        tail.append((cx - 4 - t * 9, cy + 3 + t * 2 - t * t * 8 + math.sin(t * 3 + p["t"] * math.tau) * 1.5))
    pic.tube(tail, 1.8, 0.8, SKIN)
    tx, ty = tail[-1]
    for dx, dy, c in ((0, 0, FIRE_HI), (0, -1, FIRE), (-1, -1, FIRE), (0, -2, FIRE_LO), (1, 0, FIRE), (-1, 0, FIRE_LO)):
        pic.glow(tx + dx, ty + dy, c)
    # Dangling legs: thigh forward, shin hanging, clawed toes.
    for dx, near in ((-1.5, False), (1.0, True)):
        m = SKIN if near else P.far(SKIN)
        hip = (cx + dx, cy + 4)
        kn = (hip[0] + 3 - p["sit"] * 0, hip[1] + 3.5 - p["sit"] * 1.5)
        ft = (kn[0] - 1.0 + p["sit"] * 2.5, kn[1] + 4.0 - p["sit"] * 3.5)
        pic.bone([hip, kn, ft], [2.6, 2.0, 1.6], m)
        pic.line(ft, (ft[0] + 2, ft[1] + 0.5), HORN.r[2] if near else HORN.r[3], False)
    # Body: a hunched little torso of coal, the belly molten and glowing,
    # seams of fire running from it.
    pic.form([(cx - 4.6, cy + 3.5), (cx - 5.0, cy - 2.0), (cx - 2.0, cy - 5.4), (cx + 2.6, cy - 5.0), (cx + 5.0, cy - 1.0),
              (cx + 5.0, cy + 3.5), (cx + 1.6, cy + 5.6), (cx - 2.4, cy + 5.4)], SKIN, bias=0.1)
    pic.form([(cx + 0.4, cy - 1.0), (cx + 4.4, cy - 0.6), (cx + 4.4, cy + 3.4), (cx + 1.6, cy + 5.0), (cx - 0.4, cy + 2.6)], LAVA,
             bias=0.4, sep=False, lo=2)
    for a, b in (((cx - 3, cy - 3), (cx - 0.5, cy)), ((cx - 1, cy - 4), (cx + 1.5, cy - 2)), ((cx - 3.5, cy + 2), (cx - 0.5, cy + 2.5))):
        pic.line(a, b, SEAM)
    _wing(pic, (cx + 0.5, cy - 3.5), p["flap"], False)
    # Head: big and round, a short snout, curved horns, a long ear, two
    # burning eyes and a grin full of white teeth.
    hx, hy = cx + 4.0 + tilt * 0.6, cy - 7.5 + abs(tilt) * 0.3
    for dx, near in ((-2.5, False), (0.5, True)):
        m = HORN if near else P.far(HORN)
        b = (hx + dx, hy - 3.6)
        pic.tube([b, (b[0] - 1.6, b[1] - 3.0), (b[0] - 0.4, b[1] - 5.6), (b[0] + 1.6, b[1] - 6.4)], 2.4, 0.8, m, bias=0.2)
    pic.form([(hx - 3, hy - 1.5), (hx - 10, hy - 4.5), (hx - 7, hy - 1.0), (hx - 3, hy + 1.0)], P.far(SKIN), bias=0.1)
    head = [(hx - 4.4, hy + 1.6), (hx - 4.6, hy - 2.0), (hx - 2.0, hy - 4.6), (hx + 2.2, hy - 4.4), (hx + 4.4, hy - 2.0),
            (hx + 6.0, hy + 0.2), (hx + 5.8, hy + 2.4), (hx + 3.6, hy + 4.4), (hx - 0.6, hy + 4.4), (hx - 3.4, hy + 3.6)]
    pic.form(head, SKIN, bias=0.15)
    pic.form([(hx - 2, hy - 1.0), (hx - 9.5, hy - 3.2 + p["tumble"]), (hx - 6.5, hy - 0.2), (hx - 2, hy + 1.4)], SKIN, bias=0.2, sep=False)
    # Glowing cracks over the skull.
    pic.line((hx - 1.5, hy - 3.6), (hx, hy - 1.8), SEAM)
    pic.line((hx, hy - 1.8), (hx - 0.5, hy - 0.5), SEAM)
    ex, ey = hx + 2.4, hy - 1.4
    if p["eye"] > 0.5:
        for dx, dy, c in ((0, 0, FIRE), (1, 0, EYE), (0, 1, FIRE_LO), (1, 1, FIRE)):
            pic.glow(ex + dx, ey + dy, c)
    else:
        pic.line((ex - 0.5, ey + 1), (ex + 1.5, ey + 1), SEAM)
    pic.line((ex - 0.5, ey - 1), (ex + 2.5, ey - 0.5), SKIN.r[0])
    # The grin: wide, splitting back toward the ear, white teeth along it.
    mx, my = hx + 0.4, hy + 2.0
    pic.line((mx, my - 0.5), (mx + 5.0, my - 0.5), DARK)
    pic.line((mx + 0.5, my + 0.5 + p["grin"]), (mx + 4.6, my + 0.5 + p["grin"]), DARK)
    for k in range(5):
        pic.px(mx + 0.6 + k, my - 0.5 + (k % 2), TOOTH if k % 2 == 0 else P.H("d8ccb4"))
    # Near arm, cupping or hurling the fireball.
    sh = (cx + 1.5, cy - 2.5)
    arm = p["arm"]
    hand = (sh[0] + 4.5 + arm * 2.5, sh[1] + 4.0 - abs(arm) * 1.5 + (-arm * 4 if arm < 0 else -arm * 2))
    el = (sh[0] + 1.0, sh[1] + 3.5)
    pic.bone([sh, el, hand], [2.2, 1.8, 1.6], SKIN)
    pic.line(hand, (hand[0] + 1.5, hand[1] - 0.5), HORN.r[2], False)
    if p["ball"] and not p["shot"]:
        _fireball(pic, hand[0] + 1, hand[1] - 3, 1.2 + p["ball"] * 1.8)
    if p["shot"]:
        x = cx + 10 + p["shot"] * 24
        y = cy - 3 + p["shot"] * 2
        if x + 3 < P.F - 2:
            _fireball(pic, x, y, 2.6)
            for k in range(4):
                pic.glow(x - 4 - k * 2, y - (k % 2), FIRE_LO if k % 2 else FIRE)
    return pic.finish()
