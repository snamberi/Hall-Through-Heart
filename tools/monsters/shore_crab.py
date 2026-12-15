"""The shore crab: a wide, ridged shell the colour of cooked coral, dotted
with barnacles, on six jointed legs that scuttle in a blur. Two eyes on
stalks; one great pincer and one small. It lifts both claws open, then
snaps the big one in three quick bites; struck, its eyes fold down; it
dies on its back with its legs curling. Seen three-quarters from the
front and a little above, wide and low, as a crab reads best.
"""
import math

import monster_paint as P

SIZE = 96
G = P.GROUND
SHELL = P.ramp("f4967a", "c8543e", "7e2a26")
LEG = P.ramp("d8705a", "9e3e32", "5e2020")
UNDER = P.ramp("f8dcc0", "e0b090", "a87a60")
BARNACLE = P.H("e8e0d0")
EYE = P.H("1a1010")
TIP = P.H("3a1a1a")
CLAW = P.ramp("e86e56", "a8362e", "5e1a1c")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, walk=0.0, lift=0.0, open=0.0, snap=0.0, stalks=1.0, back=0.0, curl=0.0, low=0.0, rub=0.0)
    p.update(kw)
    return p


ANIMS = {
    "idle": [pose(t=k / 4, by=[0, -0.3, -0.5, -0.3][k], open=[0, 0.3, 0, 0][k]) for k in range(4)],
    "walk": [pose(t=k / 8, walk=1.0, by=-0.5 * abs(math.sin(k / 8 * math.tau * 2))) for k in range(8)],
    "windup": [pose(t=k / 6, lift=k / 5, open=k / 5, by=-k * 0.2) for k in range(6)],
    "lunge": [pose(lift=0.8, open=0.0, snap=1.0, bx=3), pose(lift=0.7, open=1.0, bx=3), pose(lift=0.6, open=0.0, snap=1.0, bx=4),
              pose(lift=0.6, open=1.0, bx=4), pose(lift=0.5, open=0.0, snap=1.0, bx=5), pose(lift=0.2, open=0.3, bx=2)],
    "hurt": [pose(stalks=0.0, low=0.6, bx=-3), pose(stalks=0.3, low=0.3, bx=-2), pose(stalks=0.8, bx=-1)],
    "death": [pose(stalks=0.0, low=0.6), pose(stalks=0.0, low=1.0, curl=0.2), pose(back=1.0, curl=0.2), pose(back=1.0, curl=0.4),
              pose(back=1.0, curl=0.6), pose(back=1.0, curl=0.8), pose(back=1.0, curl=1.0), pose(back=1.0, curl=1.0, t=0.5)],
    "rest": [pose(t=k / 4, low=0.9, stalks=(0.0 if k in (2, 3) else 0.6)) for k in range(4)],
    "scratch": [pose(rub=1.0), pose(rub=0.4, open=0.6), pose(rub=1.0), pose(rub=0.2)],
    "stretch": [pose(), pose(lift=0.6, open=0.6), pose(lift=1.0, open=1.0, by=-1), pose(lift=0.3)],
}


def _claw(pic, root, size, lift, opened, mat, ahead=1.0):
    """An arm up to a pincer: a broad palm and a hooked finger above a
    fixed one, dark at the tips."""
    el = (root[0] + 3.0 * size * ahead, root[1] - 2.0 * size - lift * 3.5 * size)
    hand = (el[0] + 3.0 * size, el[1] - 0.5 - lift * 1.5 * size)
    pic.bone([root, el], [1.8 * size, 1.6 * size], mat)
    pic.blob(hand[0], hand[1], 3.2 * size, 2.4 * size, mat, bias=0.25)
    gap = 0.4 + opened * 2.4 * size
    b = (hand[0] + 2.6 * size, hand[1])
    top_tip = (b[0] + 3.6 * size, b[1] - gap - 0.2)
    low_tip = (b[0] + 3.0 * size, b[1] + 1.0 * size)
    pic.tube([(b[0], b[1] - 1.0 * size), (b[0] + 2.0 * size, b[1] - 1.4 * size - gap), top_tip], 1.8 * size, 0.6, mat)
    pic.tube([(b[0], b[1] + 0.8 * size), low_tip], 1.5 * size, 0.6, mat)
    pic.px(top_tip[0], top_tip[1], TIP, False)
    pic.px(low_tip[0], low_tip[1], TIP, False)


def _claw_front(pic, root, side, size, lift, opened, mat):
    """An arm out to one side and forward, a pincer at its end opening
    upwards: a broad palm, a hooked finger over a fixed one."""
    el = (root[0] + side * 3.0 * size, root[1] - 1.0 * size - lift * 3.0 * size)
    hand = (el[0] + side * 1.5 * size, el[1] - 2.5 * size - lift * 1.5 * size)
    pic.bone([root, el], [2.1 * size, 1.9 * size], mat)
    # A swollen palm, ridged, with a pale knob of shell.
    pic.form([(hand[0] - side * 2.4 * size, hand[1] + 2.6 * size), (hand[0] - side * 3.0 * size, hand[1] - 1.0 * size),
              (hand[0] - side * 1.0 * size, hand[1] - 3.2 * size), (hand[0] + side * 2.6 * size, hand[1] - 2.8 * size),
              (hand[0] + side * 3.2 * size, hand[1] + 0.6 * size), (hand[0] + side * 1.2 * size, hand[1] + 3.0 * size)], mat, bias=0.25)
    pic.px(hand[0] - side * 1.2 * size, hand[1] - 1.2 * size, mat.r[4], False)
    for k in range(2):
        pic.px(hand[0] + side * (0.6 + k * 1.2) * size, hand[1] + (0.4 - k * 1.0) * size, mat.r[1], False)
    gap = 0.4 + opened * 2.2 * size
    b = (hand[0], hand[1] - 2.4 * size)
    t1 = (b[0] + side * (1.2 + gap) * size - side * 0.5, b[1] - 3.8 * size)
    t2 = (b[0] - side * (1.4 * size), b[1] - 3.0 * size)
    pic.tube([(b[0] + side * 0.8 * size, b[1]), (b[0] + side * (1.0 + gap * 0.8) * size, b[1] - 2.2 * size), t1], 2.2 * size, 0.7, mat)
    pic.tube([(b[0] - side * 0.8 * size, b[1]), t2], 1.9 * size, 0.7, mat)
    # Dark tips and a row of teeth on the inner edges.
    pic.line(P.lerp2(b, t1, 0.75), t1, TIP, False)
    pic.line(P.lerp2(b, t2, 0.7), t2, TIP, False)


def draw(p):
    pic = P.Pic()
    cx = 46 + p["bx"]
    back = p["back"]
    low = p["low"]
    lift = 4.0 * (1 - low * 0.6) - p["by"]
    cy = G - lift - 3.5 if not back else G - 4.0
    pic.shadow(cx, 15, alpha=60)
    cu = p["curl"]
    t = p["t"]

    def leg(k, side):
        """Three legs a side, splayed out from under the rim."""
        base = (cx + side * (6.5 + k * 0.5), cy + 0.5 + k * 0.6)
        out = (8.5 + k * 1.2)
        foot = [cx + side * (out + 4.5), G - (2.2 - k * 0.9)]
        if p["walk"]:
            ph = t * math.tau * 2 + (0 if (k + (side > 0)) % 2 else math.pi)
            foot[0] += math.sin(ph) * 1.6 * side
            foot[1] -= max(0.0, math.cos(ph)) * 1.8
        knee = (cx + side * (out + 1.0), cy - 2.5 + k * 0.8 - (1 - low) * 0.5)
        if back:
            knee = (cx + side * (out - 1.0), cy - 5.0 - k)
            foot = [cx + side * (out - 2.0 - cu * 3.0), cy - 8.0 + cu * 3.0 - k]
        mat = CLAW if side > 0 else P.far(CLAW)
        pic.bone([base, knee, tuple(foot)], [1.7, 1.4, 0.8], mat)
        pic.px(foot[0], foot[1], TIP, False)

    if back:
        for k in (2, 1, 0):
            leg(k, -1)
            leg(k, 1)
        pic.blob(cx, cy, 10.0, 4.4, UNDER, bias=0.2)
        for j in range(3):
            pic.line((cx - 4 + j * 4, cy - 2.5), (cx - 4 + j * 4, cy + 2), UNDER.r[1])
        _claw_front(pic, (cx - 8, cy + 1), -1, 0.7, -0.6, 0.0, P.far(CLAW))
        _claw_front(pic, (cx + 8, cy + 1), 1, 1.1, -0.6, 0.4 * (1 - cu), CLAW)
        return pic.finish()

    for k in (2, 1, 0):
        leg(k, -1)
        leg(k, 1)
    # The shell: wide and low, ridged along the front, barnacled.
    # A wide shell, its front rim notched with spines at the corners.
    shell = [(cx - 12.0, cy + 0.5), (cx - 11.5, cy - 2.0), (cx - 8.0, cy - 5.0), (cx - 3.0, cy - 6.2), (cx + 3.0, cy - 6.2), (cx + 8.0, cy - 5.0),
             (cx + 11.5, cy - 2.0), (cx + 12.0, cy + 0.5), (cx + 10.5, cy + 1.2), (cx + 9.0, cy + 3.5), (cx + 4.0, cy + 4.6),
             (cx - 4.0, cy + 4.6), (cx - 9.0, cy + 3.5), (cx - 10.5, cy + 1.2)]
    pic.form(shell, SHELL, bias=0.25)
    for sx in (-1, 1):
        pic.poly([(cx + sx * 10.5, cy - 2.5), (cx + sx * 14.0, cy - 3.5), (cx + sx * 11.5, cy - 0.5)], SHELL, sep=False, lo=2)
    # The underside showing below the rim.
    pic.form([(cx - 8.5, cy + 2.4), (cx + 8.5, cy + 2.4), (cx + 6.0, cy + 4.8), (cx - 6.0, cy + 4.8)], UNDER, sep=False, lo=1, hi=2)
    # Ridges sweeping back across the shell, lit along their crests.
    for dx in (-5.5, 0.0, 5.5):
        pic.crease([(cx + dx * 0.4, cy - 5.2), (cx + dx * 0.9, cy - 2.0), (cx + dx * 1.2, cy + 1.0)], SHELL, 1)
    pic.line((cx - 9, cy + 1.2), (cx + 9, cy + 1.2), SHELL.r[1])
    # Barnacles: little pale rings in clusters.
    for dx, dy in ((-7, -2.5), (-5.5, -3.5), (6.5, -2), (7.5, -3.2), (2.5, -4.6)):
        pic.px(cx + dx, cy + dy, BARNACLE)
        pic.px(cx + dx + 0.5, cy + dy + 1, P.H("a89c88"))
    # The mouth plates under the front rim.
    pic.line((cx - 2, cy + 3.0), (cx + 2, cy + 3.0), SHELL.r[0])
    pic.line((cx - 1, cy + 4.0), (cx + 1, cy + 4.0), UNDER.r[0])
    # Eyes on stalks.
    st = p["stalks"]
    for dx in (-2.5, 2.5):
        b = (cx + dx, cy - 3.5)
        e = (b[0] + dx * 0.3, b[1] - 1.5 - st * 4.0)
        pic.tube([b, e], 1.6, 1.3, SHELL)
        if st > 0.3:
            for ox in (0, 1):
                for oy in (0, 1):
                    pic.px(e[0] - 0.5 + ox, e[1] - 1.5 + oy, EYE)
            pic.px(e[0] - 0.5, e[1] - 1.5, (240, 230, 220, 255))
        else:
            pic.px(e[0], e[1], EYE)
    # The claws: small on the left, the great one on the right.
    rub = p["rub"]
    _claw_front(pic, (cx - 9, cy + 1.5), -1, 0.8, p["lift"] * 0.7 + rub * 0.3, p["open"] * 0.7, P.far(CLAW))
    _claw_front(pic, (cx + 9, cy + 1.5), 1, 1.3, p["lift"], p["open"] * (1 - p["snap"]), CLAW)
    return pic.finish()
