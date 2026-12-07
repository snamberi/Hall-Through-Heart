"""The void eye: a great floating eye wrapped in a fleshy violet mantle,
heavy lids above and below, a ring of short horns round its crown and a
fringe of tentacles trailing beneath that curl as it drifts. The eye looks
ahead, so it is seen turned: an oval of white, a swirling violet iris and a
slit pupil. It narrows the pupil and gathers light before it fires a beam;
struck, it squeezes shut; it dies as the iris goes dark and it sinks to
the ground, tentacles limp. Seen as the world is, from the side.
"""
import math

import monster_paint as P

SIZE = 96
G = P.GROUND
FLESH = P.ramp("c27a9c", "86406c", "4a2242")
FAR_FLESH = P.far(FLESH)
HORN = P.ramp("e8dcc8", "b0a088", "6e6050")
WHITE = P.ramp("fffaf4", "e8dcd8", "b4a4b0")
IRIS = P.H("c070ff")
IRIS2 = P.H("7a30d0")
IRIS_DEAD = P.H("4a3a5a")
PUPIL = P.H("180a24")
BEAM = P.H("f4e0ff")
BEAM2 = P.H("c070ff")
BEAM3 = P.H("8040e0")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, open=1.0, slit=0.5, gather=0.0, beam=0.0, dead=0.0, sink=0.0, look=0.0)
    p.update(kw)
    return p


def _drift(n):
    return [pose(t=k / n, by=-math.sin(k / n * math.tau) * 1.5, look=math.sin(k / n * math.tau) * 0.4) for k in range(n)]


ANIMS = {
    "idle": _drift(4),
    "walk": _drift(8),
    "windup": [pose(t=k / 6, slit=0.5 - k * 0.08, gather=k / 5, open=1.0 + k * 0.04) for k in range(6)],
    "lunge": [pose(t=0.0, slit=0.1, beam=1.0, open=1.15), pose(t=0.2, slit=0.1, beam=1.0, open=1.15), pose(t=0.4, slit=0.12, beam=0.7, open=1.1),
              pose(t=0.6, slit=0.2, beam=0.35, open=1.0), pose(t=0.8, slit=0.35), pose(t=1.0)],
    "hurt": [pose(t=0.1, open=0.0, bx=-3), pose(t=0.4, open=0.2, bx=-2), pose(t=0.7, open=0.7, bx=-1)],
    "death": [pose(t=0.1, open=0.3), pose(t=0.25, open=0.6, dead=0.4, sink=0.1), pose(t=0.4, open=0.6, dead=0.8, sink=0.3),
              pose(t=0.55, open=0.5, dead=1.0, sink=0.5), pose(t=0.7, open=0.4, dead=1.0, sink=0.7), pose(t=0.85, open=0.3, dead=1.0, sink=0.9),
              pose(t=0.95, open=0.25, dead=1.0, sink=1.0), pose(t=1.0, open=0.2, dead=1.0, sink=1.0)],
    "rest": [pose(t=k / 4, open=(0.35 if k < 2 else 0.0), sink=0.4) for k in range(4)],
    "scratch": [pose(look=-1.0), pose(look=1.0), pose(look=-1.0, t=0.5), pose()],
    "stretch": [pose(), pose(open=1.15, slit=0.8), pose(open=1.2, slit=0.9, t=0.5), pose(open=0.9)],
}


def draw(p):
    pic = P.Pic()
    t = p["t"]
    sink = p["sink"]
    cx = 46 + p["bx"]
    cy = G - 18 + p["by"] + sink * 10
    r = 8.0
    pic.shadow(46 + p["bx"] * 0.5, 7, alpha=int(45 + sink * 20))
    limp = p["dead"]
    # Tentacles: far ones first, curling under it.
    for k, (x0, ln, far) in enumerate(((-4, 10, True), (1, 9, True), (-6, 8, False), (-1.5, 11, False), (3, 8, False))):
        pts = []
        for j in range(5):
            s = j / 4
            curl = math.sin(t * math.tau + k * 1.4 + s * 3.2) * 2.2 * s * (1 - limp)
            dx = x0 - s * 2.5 + curl
            dy = r * 0.6 + s * ln * (1 - limp * 0.75)
            if limp:
                dx += s * (ln * 0.6 * limp) * (1 if k % 2 else -1)
            pts.append((cx + dx, min(G - 1, cy + dy)))
        pic.tube(pts, 2.2, 0.8, FAR_FLESH if far else FLESH, bias=0.1)
    # The mantle: a round fleshy mass.
    pic.blob(cx, cy, r, r * 0.92, FLESH, bias=0.1)
    # Horns round its crown, leaning back.
    for k in range(5):
        a = math.radians(-160 + k * 28)
        bx, by = cx - 1 + math.cos(a) * r * 0.85, cy + math.sin(a) * r * 0.85
        tip = (cx - 1 + math.cos(a - 0.25) * (r + 4), cy + math.sin(a - 0.25) * (r + 3.5))
        pic.poly([(bx - 1.2, by + 0.6), tip, (bx + 1.2, by - 0.4)], HORN if k > 1 else P.far(HORN))
    # The eye, turned to look ahead: an oval of white in its lids.
    ex, ey = cx + 3.5 + p["look"], cy + 0.5
    erx, ery = 4.3, 5.8 * min(1.0, p["open"])
    if p["open"] > 0.05:
        pic.blob(ex, ey, erx, max(0.8, ery), WHITE, bias=0.3, sep=False)
        if ery > 1.5:
            iris = IRIS_DEAD if limp > 0.7 else IRIS
            ix = ex + 1.3 + p["look"] * 0.6
            for dy in range(-3, 4):
                for dx in range(-2, 3):
                    if (dx / 2.6) ** 2 + (dy / 3.6) ** 2 <= 1 and abs(dy) <= ery - 0.5:
                        swirl = (dx + dy + int(t * 4)) % 3 == 0
                        pic.px(ix + dx, ey + dy, IRIS2 if swirl and limp < 0.7 else iris)
            slit = max(0.0, p["slit"]) * (1 - limp)
            for dy in range(-2, 3):
                if abs(dy) <= ery - 1:
                    pic.px(ix, ey + dy, PUPIL)
                    if slit > 0.45 and abs(dy) < 2:
                        pic.px(ix - 1, ey + dy, PUPIL)
            if limp < 0.5:
                pic.px(ix - 1, ey - 2, WHITE.r[4])
    # Heavy lids above and below.
    lid = max(0.0, 1.0 - p["open"])
    pic.tube([(ex - 3.5, ey - 5.5 + lid * 3.5), (ex + 0.5, ey - 6.3 + lid * 4.6), (ex + 4.0, ey - 4.0 + lid * 3.8)], 2.6, 2.0, FLESH, bias=0.2)
    pic.tube([(ex - 3.5, ey + 5.5 - lid * 2.5), (ex + 0.5, ey + 6.3 - lid * 3.6), (ex + 4.0, ey + 4.0 - lid * 3.0)], 2.4, 1.8, FLESH, bias=-0.1)
    # The light it gathers, then the beam.
    if p["gather"]:
        for k in range(8):
            a = k / 8 * math.tau + t * 3
            rr = 9 - p["gather"] * 6
            pic.glow(ex + 6 + math.cos(a) * rr * 0.5, ey + math.sin(a) * rr * 0.6, BEAM2 if k % 2 else BEAM)
        pic.glow(ex + 6, ey, BEAM)
    if p["beam"]:
        x0 = ex + 5
        w = p["beam"]
        for x in range(int(x0), P.F - 2):
            pic.glow(x, ey, BEAM)
            if w > 0.5:
                pic.glow(x, ey - 1, BEAM2)
                pic.glow(x, ey + 1, BEAM2)
            if w > 0.9 and (x + int(t * 10)) % 3:
                pic.glow(x, ey - 2, BEAM3)
                pic.glow(x, ey + 2, BEAM3)
    return pic.finish()
