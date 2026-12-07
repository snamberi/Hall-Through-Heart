"""The spiders' body, seen as the world is (from the side and a little
above, facing right): a round abdomen behind, the head-chest in front with
its eyes on top and fangs below, four legs a side. Each leg rises from the
body to a high knee and comes down to its foot; the far legs stand a little
higher (further back) and a tone darker, the near ones lower and over the
body, so the spider has a near and a far side instead of reading as an ant
or a squashed star.

Used by giant_spider.py and web_spider.py, which give it colours, size and
markings.
"""
import math

import monster_paint as P
from monster_paint import lerp, lerp2

G = P.GROUND


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, walk=0.0, rear=0.0, strike=0.0, fang=0.0, curl=0.0, low=0.0, flat=0.0, eye=1.0, spray=0.0,
             rub=0.0, reach=0.0, hurt=0.0, tilt=0.0)
    p.update(kw)
    return p


def anims(ranged=False):
    walk = [pose(t=k / 8, walk=1.0, by=-0.6 * abs(math.sin(k / 8 * math.tau * 2))) for k in range(8)]
    idle = [pose(by=[0, -0.4, -0.8, -0.4][k], fang=[0, 0.2, 0, 0][k], t=k / 4, walk=0.15) for k in range(4)]
    windup = [pose(rear=k / 5, fang=k / 5 * 0.8, bx=-k * 0.5, spray=(k / 5 if ranged else 0)) for k in range(6)]
    if ranged:
        lunge = [pose(rear=0.7, fang=1.0, spray=1.0, bx=-2), pose(rear=0.5, fang=1.0, spray=0.7, bx=-1, by=-1), pose(rear=0.3, fang=0.6, spray=0.3),
                 pose(rear=0.15, fang=0.3), pose(rear=0.05), pose()]
    else:
        lunge = [pose(rear=0.6, strike=0.3, fang=1.0, bx=4, by=-3), pose(strike=1.0, fang=1.0, bx=9, by=-1), pose(strike=1.0, fang=0.8, bx=10),
                 pose(strike=0.6, fang=0.4, bx=7), pose(strike=0.2, bx=3), pose(bx=1)]
    hurt = [pose(hurt=1.0, bx=-4, by=-2, eye=0.0, fang=0.6), pose(hurt=0.6, bx=-3, eye=0.0), pose(hurt=0.2, bx=-1)]
    death = [pose(hurt=1.0, bx=-2, by=-2, fang=1.0), pose(curl=0.25, by=0, eye=0.0), pose(curl=0.5, low=0.4, eye=0.0),
             pose(curl=0.7, low=0.8, eye=0.0), pose(curl=0.85, flat=1.0, eye=0.0), pose(curl=1.0, flat=1.0, eye=0.0),
             pose(curl=1.0, flat=1.0, eye=0.0), pose(curl=1.0, flat=1.0, eye=0.0)]
    rest = [pose(low=1.0, eye=e, t=k / 4) for k, e in enumerate((1.0, 1.0, 0.0, 1.0))]
    scratch = [pose(rub=1.0), pose(rub=0.5, fang=0.3), pose(rub=1.0), pose(rub=0.2)]
    stretch = [pose(), pose(reach=0.6, by=-1), pose(reach=1.0, by=-2, fang=0.5), pose(reach=0.4)]
    return {"idle": idle, "walk": walk, "windup": windup, "lunge": lunge, "hurt": hurt, "death": death, "rest": rest,
            "scratch": scratch, "stretch": stretch}


def draw(spec, p):
    """spec: size (1.0 = the web spinner), body / leg / mark materials,
    eye colour, mark(pic, abdomen centre, rx, ry, p), legs_banded."""
    pic = P.Pic()
    s = spec["size"]
    body, legm, fangm = spec["body"], spec["legs"], spec["fang"]
    farleg = P.far(legm)
    farbody = P.far(body)
    cx = 44 + p["bx"]
    low = max(p["low"], p["flat"])
    rear = p["rear"]
    hurt = p["hurt"]
    lift = (8.5 * s) * (1 - low * 0.75) - p["by"] + rear * 2.0 * s
    # The head-chest and the abdomen.
    cr = (6.4 * s, 4.9 * s)
    ar = (9.6 * s, 7.8 * s)
    C = (cx + 6.5 * s - hurt * 1.5, G - lift - cr[1] * 0.55 - rear * 4.5 * s + hurt * 1.0)
    A = (cx - 7.0 * s - hurt * 1.0, G - lift - ar[1] * 0.75 + rear * 2.5 * s - hurt * 1.0 + low * 1.0)
    pic.shadow(cx + 1, 16 * s, ry=3.0, alpha=60)

    # ---- the legs: where each meets the body, its knee and its foot.
    def leg(i, near):
        k = i                                   # 0 front .. 3 back
        side = 1 if near else 0
        bxs = [3.2, 1.2, -1.0, -3.0][k] * s
        base = (C[0] + bxs, C[1] + (1.8 if near else -0.8) * s)
        reach_x = [27, 15, -9, -25][k] if near else [22, 12, -5, -19][k]
        foot = [cx + reach_x * s * (1 + p["reach"] * 0.12), G - (0.0 if near else 4.0 * s)]
        knee_h = [7.0, 8.5, 8.5, 7.0][k] * s
        # Walking: legs in two sets of four step in turn.
        if p["walk"]:
            group = (k + side) % 2
            ph = p["t"] * math.tau + (0 if group else math.pi)
            foot[0] += math.sin(ph) * 3.2 * s * p["walk"]
            foot[1] -= max(0.0, math.cos(ph)) * 3.0 * s * p["walk"]
        # Rearing (wind-up): the front two pairs come up off the ground.
        if rear and k < 2:
            up = rear * ([13, 6][k]) * s
            foot = [foot[0] + rear * (2 - k) * 2 * s, foot[1] - up]
        # Striking: the front legs stab down ahead.
        if p["strike"] and k < 2:
            foot = [foot[0] + p["strike"] * (6 - k * 3) * s, foot[1]]
        # Rubbing the fangs (scratch): the near front leg comes to the mouth.
        if p["rub"] and k == 0 and near:
            foot = [lerp(foot[0], C[0] + cr[0] + 2, p["rub"]), lerp(foot[1], C[1] + 2, p["rub"])]
        # Hurt: legs drawn in.
        if hurt:
            foot = [lerp(foot[0], base[0] + (foot[0] - base[0]) * 0.6, hurt), foot[1] - hurt * 2 * s]
        knee = (lerp(base[0], foot[0], 0.5), min(base[1], foot[1]) - knee_h * (1 - low * 0.55))
        if p["walk"] or rear:
            knee = (knee[0], knee[1] - (G - foot[1] - (0 if near else 4 * s)) * 0.3)
        # Dying: the legs curl in under the body.
        cu = p["curl"]
        if cu:
            # Folded tight like a closing hand: knees up, feet hooked in.
            d = 1 if foot[0] > base[0] else -1
            knee = lerp2(knee, (base[0] + d * (2.5 + (k % 2)) * s, base[1] - (6.5 - abs(1.5 - k) * 1.2) * s), cu)
            foot = lerp2(foot, (base[0] + d * (4.5 - k * 0.3) * s, base[1] - 1.0 * s), cu)
        ankle = lerp2(knee, foot, 0.5)
        ankle = (ankle[0] + (2.5 if foot[0] > base[0] else -2.5) * s * (1 - cu), ankle[1] - 1.5 * s * (1 - cu))
        mat = legm if near else farleg
        w = spec["leg_w"] * (1.0 if near else 0.9)
        pic.bone([base, knee, ankle, foot], [w * 1.15, w, w * 0.8, w * 0.5], mat)
        if spec.get("legs_banded"):
            band = spec["band"] if near else P.far(spec["band"])
            for j in (knee, ankle):
                pic.blob(j[0], j[1], max(1.0, w * 0.55), max(1.0, w * 0.55), band, sep=False)

    for i in (3, 2, 1, 0):
        leg(i, False)
    # Abdomen, with its markings, behind the head-chest.
    pic.blob(A[0], A[1], ar[0], ar[1], body, bias=0.05)
    spec["mark"](pic, A, ar, p)
    # Spinnerets at the tail end.
    tip = (A[0] - ar[0] + 1, A[1] + ar[1] * 0.35)
    pic.blob(tip[0], tip[1], 1.6 * s, 1.4 * s, farbody, sep=True)
    if p["spray"] and spec.get("silk"):
        sk = spec["silk"]
        for k in range(int(3 + p["spray"] * 4)):
            pic.glow(tip[0] - 2 - k % 3, tip[1] + 1 + k // 2, sk if k % 2 else P.H("ffffff"))
    # The waist and the head-chest.
    pic.tube([(A[0] + ar[0] * 0.7, A[1] + ar[1] * 0.2), (C[0] - cr[0] * 0.6, C[1] + 0.5)], 3.5 * s, 3.0 * s, farbody)
    pic.blob(C[0], C[1], cr[0], cr[1], body, bias=0.1)
    # Fangs (chelicerae) under the front, ivory tips; open when it bites.
    fx, fy = C[0] + cr[0] * 0.7, C[1] + cr[1] * 0.55
    f = p["fang"]
    pic.blob(fx, fy, 2.2 * s, 2.6 * s, body, sep=True)
    for dx, spread in ((-1.0, -1), (1.2, 1)):
        root = (fx + dx * s, fy + 2.0 * s)
        tipf = (root[0] + spread * f * 1.8 * s + 0.6 * s, root[1] + 3.2 * s - f * 0.6 * s)
        pic.tube([root, tipf], 1.4 * s, 0.8, fangm, sep=True)
    # Feelers (pedipalps) either side of the fangs.
    for near in (False, True):
        base = (C[0] + cr[0] * 0.5, C[1] + (1.5 if near else -0.5) * s)
        mid = (base[0] + 3.2 * s, base[1] - 1.5 * s - p["rub"] * 1.0)
        end = (mid[0] + 1.6 * s, mid[1] + 3.0 * s)
        pic.bone([base, mid, end], [2.0 * s, 1.6 * s, 1.2 * s], legm if near else farleg)
    # Eyes on the top front: two big, a row of small, glinting.
    ex, ey = C[0] + cr[0] * 0.45, C[1] - cr[1] * 0.75
    eye_c = spec["eye"]
    dark = spec.get("eye_dark", P.H("140c14"))
    if p["eye"] > 0.5:
        for (dx, dy, big) in ((0, 0, True), (2.4, 0.6, True), (-1.8, 0.8, False), (4.2, 1.6, False)):
            x, y = ex + dx * s * 0.8, ey + dy
            pic.px(x, y, dark)
            if big:
                pic.px(x + 1, y, dark)
                pic.px(x, y + 1, dark)
                pic.px(x + 1, y + 1, dark)
                pic.glow(x, y, eye_c)
            else:
                pic.glow(x, y, P.darker(eye_c, 0.75) if spec.get("glow_eyes") else eye_c)
    else:
        pic.line((ex - 1, ey + 1), (ex + 3, ey + 1.5), dark)
    for i in (3, 2, 1, 0):
        leg(i, True)
    return pic.finish()
