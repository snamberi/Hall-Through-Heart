"""The marsh toad: a big squat toad the green-brown of bog water, broad and
low, its warty back blotched darker, a pale throat and belly, a raised
gland behind each eye and big golden eyes with a dark bar of a pupil set
high on its flat head. It sits on folded hind legs, a round thigh on its
flank and a long webbed foot under it, its throat pulsing; it hops in long
bounds, hind legs flung out behind; it crouches, swells its throat and
springs mouth agape, its tongue lashing out; struck, it squashes flat; it
dies rolled on its back, legs in the air. Seen as the world is, from the
side and a little above, facing right.
"""
import math

import monster_paint as P

SIZE = 96
G = P.GROUND
SKIN = P.ramp("aaa25c", "6e6c34", "3a3a1c")
BELLY = P.ramp("e6dcae", "c0b282", "8a7e58")
GAPE = P.mono("3a2216")
TONGUE = P.ramp("f49088", "d4625c", "8c3434")
EYE = P.H("f6c83e")
EYE_LO = P.H("c48a1e")
PUPIL = P.H("201408")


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

# The toad sitting, in its own units: x forward from its middle, y up from
# the ground (negative is up).
BODY = [(-12, -1.8), (-14.2, -5.5), (-12, -10.5), (-6, -14.6), (0.5, -15), (5, -14.2), (9.5, -12.2), (12.6, -10), (14.2, -7.8),
        (12.6, -5.8), (8.5, -4.4), (4, -2.6), (-3, -2), (-9, -1.6)]
BELLY_PTS = [(13.0, -6.6), (9, -4.8), (4, -3.0), (-3, -2.4), (-7.5, -2.6), (-4, -5.4), (2, -6.6), (8, -7.6)]
WARTS = [(-9, -11), (-5.5, -13), (-1.5, -13.6), (-11, -8), (-3, -10.5), (2, -11.4), (-7, -9), (-4.5, -6)]
BLOTCHES = [[(-8, -12), (-7, -12), (-6, -12), (-8, -11), (-7, -11)], [(-2, -12), (-1, -12), (-2, -11), (-1, -11), (0, -11)],
            [(-12, -7), (-12, -6), (-11, -6)], [(3, -10), (4, -10), (3, -9)], [(-9, -5), (-8, -5)]]


def _eye(pic, c, open_):
    ex, ey = int(round(c[0])) - 1, int(round(c[1])) - 1
    if open_:
        for dx in range(3):
            pic.glow(ex + dx, ey, EYE)
            pic.glow(ex + dx, ey + 1, PUPIL)
            pic.glow(ex + dx, ey + 2, EYE_LO)
        pic.glow(ex, ey, BELLY.r[4])
    else:
        pic.line((ex - 0.5, ey + 1), (ex + 3, ey + 1), SKIN.r[0])


def _marks(pic, at):
    for bl in BLOTCHES:
        for (x, y) in bl:
            a = at(x, y)
            pic.px(a[0], a[1], SKIN.r[1])
    for (x, y) in WARTS:
        a = at(x, y)
        pic.px(a[0], a[1], SKIN.r[4])
        pic.px(a[0] + 1, a[1] + 1, SKIN.r[1])


def _done(pic):
    return P.snap(pic.finish(), [SKIN, BELLY, TONGUE, GAPE], [EYE, EYE_LO, PUPIL])


def draw(p):
    pic = P.Pic()
    if p["back"] > 0.5:
        return _belly_up(pic, p)
    s, c, q = p["stretch"], p["crouch"], p["squash"]
    cx = 46 + p["bx"]
    base = G + p["by"]
    air = max(0.0, -p["by"])
    kx = 1 + q * 0.22 + s * 0.16 - c * 0.04
    ky = (1 - q * 0.42) * (1 - c * 0.12) * (1 - s * 0.12)
    T = P.Frame(pivot=(cx, base - 6), angle=p["tilt"])

    def at(x, y):
        return T((cx + x * kx, base + y * ky))

    pic.shadow(cx + 1, 13.5 * kx - min(air, 8) * 0.5, alpha=int(70 - min(air, 8) * 4))
    # The far legs, behind the body: a front foot under the throat and the
    # tip of the far hind foot.
    pic.bone([at(9, -6), P.lerp2(at(10, -3), at(14, -5), s), P.lerp2(at(11.5, -0.8), at(17, -3), s)], [2.2, 1.8, 1.6], SKIN, hi=2)
    pic.tube([P.lerp2(at(-1, -1.4), at(-20, -6.5), s), P.lerp2(at(6.5, -0.5), at(-27, -6.5), s)], 1.9, 1.4, SKIN, hi=2)
    # The body: broad, low, the head flat on it with no neck.
    pic.form([at(x, y) for x, y in BODY], SKIN, bias=0.15)
    pic.form([at(x, y) for x, y in BELLY_PTS], BELLY, sep=False, lo=2, hi=4)
    th = p["throat"]
    tc = at(6.5, -3.4 + th * 0.5)
    pic.blob(tc[0], tc[1], (3.2 + th * 1.8) * kx, (1.5 + th * 1.5) * ky, BELLY, bias=0.2, sep=False, lo=2, hi=4)
    # The near hind leg: the shin folded under a round thigh and a long
    # webbed foot along the ground, or all of it flung out behind in a hop.
    hip = P.lerp2(at(-7, -7), at(-9, -7.5), s)
    knee = P.lerp2(at(-12.5, -3.6), at(-17, -5.5), s)
    ankle = P.lerp2(at(-3, -1.4), at(-23.5, -5.0), s)
    toe = P.lerp2(at(5.5, -0.5), at(-30.5, -5.5), s)
    pic.bone([hip, knee, ankle], [4.2, 3.0, 2.2], SKIN, bias=0.1)
    pic.blob(hip[0], hip[1], 6.2 * kx, 4.6 * ky, SKIN, bias=0.15)
    pic.tube([ankle, P.lerp2(ankle, toe, 0.5), toe], 2.4, 1.7, SKIN, bias=0.1)
    back = -1 if s > 0.5 else 1
    for k in (-1, 1):
        pic.line(toe, (toe[0] + back * 1.8, toe[1] + k * 0.9), SKIN.r[2], False)
    # The near front leg, elbow out, fingers spread on the ground.
    sh = at(5.5, -7)
    el = P.lerp2(at(4.5, -3.4), at(10, -4.5), s)
    wr = P.lerp2(at(8, -0.9), at(15.5, -2.5), s)
    pic.bone([sh, el, wr], [2.8, 2.2, 1.8], SKIN, bias=0.1)
    for ang in (-0.5, 0.2, 0.9):
        a = ang + (0.5 if s > 0.5 else 0.0)
        pic.line(wr, (wr[0] + math.cos(a) * 2.4, wr[1] + math.sin(a) * 1.2 + 0.3), SKIN.r[2], False)
    # The gland behind the eye and the eye high in its raised socket.
    gl = at(1.2, -12.6)
    pic.blob(gl[0], gl[1], 3.2 * kx, 1.7 * ky, SKIN, bias=0.2)
    ec = at(7.6, -13.4)
    pic.blob(ec[0], ec[1], 2.9 * kx, max(1.6, 2.5 * ky), SKIN, bias=0.2)
    _marks(pic, at)
    # The wide mouth: a lip line from the snout tip back under the eye, or
    # the jaw dropped open and the tongue flung out.
    m = p["mouth"]
    if m > 0.25:
        jaw = at(12.5, -7.8 + m * 4.4)
        pic.form([at(14.3, -7.9), at(3.8, -8.6), jaw], GAPE, sep=False, lo=1, hi=1)
        pic.line(at(6.5, -7.4), at(11.5, -6.0 + m * 1.6), TONGUE.r[2])
    else:
        pic.line(at(14, -7.8), at(9, -7.5), SKIN.r[0])
        pic.line(at(9, -7.5), at(3.8, -8.6), SKIN.r[0])
    if p["tongue"] > 0:
        a = at(13.5, -7.4)
        tip = (a[0] + 21 * p["tongue"], a[1] + 0.5)
        pic.tube([a, (a[0] + 10 * p["tongue"], a[1] - 1.0), tip], 1.8, 1.5, TONGUE, sep=False)
        pic.blob(tip[0], tip[1], 1.9, 1.7, TONGUE, bias=0.2, sep=False)
    _eye(pic, ec, p["eye"] > 0.5)
    return _done(pic)


def _belly_up(pic, p):
    """Dead, rolled on its back: the pale belly up, legs crooked in the air."""
    cx = 46 + p["bx"]
    base = G

    def at(x, y):
        return (cx + x, base - 15.6 - y)  # the sitting toad turned over

    pic.shadow(cx, 14, alpha=62)
    pic.bone([(cx - 3, base - 11), (cx - 9, base - 19), (cx - 5, base - 23)], [2.4, 1.8, 1.4], SKIN, hi=2)
    pic.form([at(x, y) for x, y in BODY], SKIN, bias=0.15)
    pic.form([at(x, y) for x, y in BELLY_PTS] + [at(-10, -6), at(-6, -9)], BELLY, sep=False, lo=2, hi=4)
    # Legs up in the air: the hind leg bent at the knee, the front one crooked.
    hip, knee, ankle, toe = at(-7, -9.5), (cx - 14, base - 20), (cx - 9, base - 24), (cx - 3, base - 25)
    pic.bone([hip, knee, ankle], [4.0, 2.8, 2.0], SKIN, bias=0.1)
    pic.tube([ankle, toe], 2.2, 1.6, SKIN)
    pic.blob(hip[0], hip[1] + 1, 5.5, 4.0, SKIN, bias=0.15)
    for k in (-1, 1):
        pic.line(toe, (toe[0] + 1.6, toe[1] + k * 0.8), SKIN.r[2], False)
    sh, el, wr = at(5.5, -8), (cx + 8, base - 17.5), (cx + 6, base - 21)
    pic.bone([sh, el, wr], [2.6, 2.0, 1.6], SKIN, bias=0.1)
    for ang in (-2.2, -1.6, -1.0):
        pic.line(wr, (wr[0] + math.cos(ang) * 2.2, wr[1] + math.sin(ang) * 2.0), SKIN.r[2], False)
    pic.line(at(14, -7.8), at(3.8, -8.6), SKIN.r[0])
    _eye(pic, at(7.6, -13.4), False)
    return _done(pic)
