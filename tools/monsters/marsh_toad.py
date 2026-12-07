"""The marsh toad: a big squat warty toad the green-brown of bog water, a
pale speckled belly, big golden eyes with a dark bar of a pupil set high
on its head, and a wide mouth. It sits on folded hind legs, its throat
pulsing; it hops in long bounds; it crouches, swells its throat and springs
mouth agape; struck, it squashes flat; it dies rolled on its back, legs
splayed. Seen as the world is, from the side and a little above.
"""
import math

import monster_paint as P

SIZE = 96
G = P.GROUND
SKIN = P.ramp("948c52", "62602e", "363618")
BELLY = P.ramp("f0e8c0", "d0c49a", "9a8e6a")
WART = P.H("c8c47a")
WART2 = P.H("4e5a2c")
EYE = P.H("f0c040")
PUPIL = P.H("1a1408")
MOUTH = P.H("2a2014")
TONGUE = P.H("d0605a")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, tilt=0.0, stretch=0.0, throat=0.0, mouth=0.0, eye=1.0, squash=0.0, back=0.0, crouch=0.0, tongue=0.0)
    p.update(kw)
    return p


def _hop(n):
    out = []
    for k in range(n):
        f = k / n
        air = math.sin(f * math.pi) if f < 1 else 0
        out.append(pose(t=f, bx=-4 + f * 8, by=-air * 7, tilt=(0.5 - f) * 0.6 * (1 if air > 0.1 else 0), stretch=air * (1.0 if f < 0.5 else 0.4),
                        crouch=(0.6 if k in (0, n - 1) else 0.0)))
    return out


ANIMS = {
    "idle": [pose(t=k / 4, throat=[0.2, 0.6, 1.0, 0.5][k], by=[0, -0.2, -0.3, -0.1][k]) for k in range(4)],
    "walk": _hop(8),
    "windup": [pose(t=k / 6, crouch=min(1.0, k / 4), throat=k / 5, mouth=0.0, bx=-k * 0.3) for k in range(6)],
    "lunge": [pose(bx=2, by=-5, tilt=0.4, stretch=1.0, mouth=1.0), pose(bx=6, by=-7, tilt=0.15, stretch=0.9, mouth=1.0, tongue=1.0),
              pose(bx=9, by=-4, tilt=-0.15, stretch=0.6, mouth=1.0, tongue=0.6), pose(bx=10, by=0, crouch=0.7, mouth=0.5),
              pose(bx=8, crouch=0.3), pose(bx=4)],
    "hurt": [pose(squash=1.0, eye=0.0, bx=-2), pose(squash=0.5, eye=0.0, bx=-1), pose(squash=0.1)],
    "death": [pose(squash=0.8, eye=0.0), pose(by=-3, tilt=-0.6, eye=0.0), pose(by=-4, tilt=-1.4, eye=0.0), pose(back=1.0, eye=0.0, by=-1),
              pose(back=1.0, eye=0.0), pose(back=1.0, eye=0.0), pose(back=1.0, eye=0.0), pose(back=1.0, eye=0.0)],
    "rest": [pose(t=k / 4, crouch=0.5, throat=0.3, eye=(0.0 if k in (2, 3) else 1.0)) for k in range(4)],
    "scratch": [pose(throat=0.8, mouth=0.4), pose(throat=0.3), pose(throat=0.8, mouth=0.4, tongue=0.3), pose()],
    "stretch": [pose(), pose(stretch=0.4, by=-1), pose(stretch=0.7, by=-2, mouth=0.6), pose(crouch=0.3)],
}


def draw(p):
    pic = P.Pic()
    cx = 46 + p["bx"]
    sq = p["squash"]
    cr = p["crouch"]
    st = p["stretch"]
    base = G + p["by"]
    pic.shadow(46 + p["bx"] * 0.6, 11 if p["by"] > -3 else 8, alpha=60)
    if p["back"]:
        # Rolled on its back: pale belly up, legs splayed in the air.
        cy = G - 5
        for dx, near in ((-6, False), (-3, True)):
            m = SKIN if near else P.far(SKIN)
            pic.bone([(cx + dx, cy - 2), (cx + dx - 3, cy - 8), (cx + dx - 7, cy - 7)], [2.6, 2.0, 1.4], m)
        for dx, near in ((5, False), (7, True)):
            m = SKIN if near else P.far(SKIN)
            pic.bone([(cx + dx, cy - 2), (cx + dx + 2, cy - 6), (cx + dx + 4, cy - 6.5)], [1.8, 1.4, 1.0], m)
        pic.blob(cx, cy, 10.5, 4.8, BELLY, bias=0.2)
        for dx, dy in ((-4, -1), (-1, -2.5), (2, -1.5), (5, -0.5), (-6, 0.5)):
            pic.px(cx + dx, cy + dy, BELLY.r[1])
        pic.blob(cx + 9, cy + 1.5, 4.0, 2.8, SKIN, bias=0.1)
        pic.line((cx + 10, cy + 3), (cx + 12, cy + 2.5), MOUTH)
        return pic.finish()
    # Body shape: a squat dome, flattened when struck, crouched low before a
    # spring, long and lean in the air.
    rx = 9.5 * (1 + sq * 0.35 + st * 0.15)
    ry = 6.0 * (1 - sq * 0.45 - cr * 0.12 - st * 0.1)
    cy = base - ry - 1.5 + cr * 1.2
    tilt = p["tilt"]
    # Far hind leg and far front leg.
    hip = (cx - 6, cy + 1.5)
    if st > 0.2:
        far_hind = [hip, (hip[0] - 6 * st, hip[1] + 3 * st), (hip[0] - 11 * st, hip[1] + 5 * st)]
    else:
        far_hind = [(hip[0] + 1, hip[1]), (hip[0] + 4, hip[1] + 3), (hip[0] + 1, base - 0.5)]
    pic.bone(far_hind, [2.8, 2.0, 1.6], P.far(SKIN))
    pic.bone([(cx + 4, cy + 3), (cx + 6.5, base - 1.5 if st < 0.3 else cy + 6), (cx + 8, base - 0.5 if st < 0.3 else cy + 7.5)], [1.8, 1.4, 1.2],
             P.far(SKIN))
    # The body, the pale belly along its underside.
    bx = cx - tilt * 1.5
    pic.blob(bx, cy - tilt * 2, rx, ry, SKIN, bias=0.15)
    pic.blob(bx + 1.5, cy + ry * 0.55, rx * 0.75, ry * 0.4, BELLY, sep=False, lo=1, hi=3)
    # The throat, swelling.
    th = p["throat"]
    if th > 0.1:
        pic.blob(bx + rx * 0.62, cy + ry * 0.45, 2.0 + th * 1.6, 1.4 + th * 1.4, BELLY, bias=0.2)
    # Warts.
    for dx, dy in ((-5, -3), (-2, -4.5), (1, -3), (-6.5, -0.5), (3.5, -2), (-3, -1.5)):
        x, y = bx + dx * rx / 9.5, cy - tilt * 2 + dy * ry / 6
        pic.px(x, y, WART)
        pic.px(x + 1, y + 1, WART2)
    # Head: the front of the dome, eyes standing up on top.
    hx, hy = bx + rx * 0.7, cy - ry * 0.45 - tilt * 3
    for dx, near in ((-1.5, False), (1.5, True)):
        ex, ey = hx + dx, hy - 1.5
        m = SKIN if near else P.far(SKIN)
        pic.blob(ex, ey, 2.2, 2.0, m, bias=0.2)
        if p["eye"] > 0.5:
            pic.px(ex, ey - 0.5, EYE)
            pic.px(ex + 1, ey - 0.5, EYE)
            pic.px(ex, ey + 0.5, PUPIL)
            pic.px(ex + 1, ey - 0.5, PUPIL if near else EYE)
        else:
            pic.line((ex - 1, ey), (ex + 1, ey), SKIN.r[0])
    # The wide mouth, agape when it springs.
    m = p["mouth"]
    mx0, my = bx + rx * 0.25, cy + ry * 0.05 - tilt * 2
    pic.line((mx0, my), (bx + rx + 0.5, my - 0.5), MOUTH)
    if m > 0.3:
        for k in range(int(1 + m * 2.5)):
            pic.line((mx0 + 2 + k, my + 1 + k), (bx + rx + 0.5 - k * 0.5, my + k), MOUTH)
        if p["tongue"]:
            tip = (bx + rx + 3 + p["tongue"] * 9, my + 1)
            pic.line((bx + rx - 1, my + 1), tip, TONGUE, False)
            pic.px(tip[0], tip[1] - 1, TONGUE, False)
            pic.px(tip[0] + 1, tip[1], TONGUE, False)
    # Near hind leg folded under, or kicked out behind in a leap.
    hip = (bx - 5, cy + 2.5)
    if st > 0.2:
        leg = [hip, (hip[0] - 5 * st, hip[1] + 3.5 * st), (hip[0] - 10 * st, hip[1] + 5.5 * st)]
        pic.bone(leg, [3.6, 2.4, 1.8], SKIN)
        pic.tube([leg[-1], (leg[-1][0] - 3, leg[-1][1] + 1)], 1.8, 1.0, SKIN)
    else:
        pic.blob(hip[0] + 0.5, hip[1] - 0.5, 4.2, 3.4 * (1 - sq * 0.3), SKIN, bias=0.2)
        pic.tube([(hip[0] + 1, base - 1), (hip[0] + 7, base - 0.8)], 2.0, 1.4, SKIN)
    # Near front leg.
    if st > 0.3:
        pic.bone([(bx + 5, cy + 3), (bx + 8, cy + 5), (bx + 10, cy + 6)], [2.0, 1.6, 1.2], SKIN)
    else:
        pic.bone([(bx + 5, cy + 2.5), (bx + 7.5, base - 2.5), (bx + 9.5, base - 0.6)], [2.0, 1.6, 1.2], SKIN)
    return pic.finish()
