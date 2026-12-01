"""The giant spider: a hulking night hunter, a heavy round abdomen marked
with a blood-red hourglass, a hairy body on eight banded legs whose knees
stand high above it. A cluster of red eyes glints on its brow over two
hooked fangs. It sinks low and raises its front legs before it pounces,
lands fangs first, curls its legs when struck, and dies on its back with
its legs folding up.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
HIDE = ramp("8a7464", "6a5648", "4c3c32", "332822", "1e1614")
FAR = K.darker(HIDE, 0.72)
BAND = ramp("c8a47a", "a4825c", "7a5c40", "54402c", "362818")
MARK = C("c02a2a")
MARK_LIGHT = C("f05a4a")
EYE = C("ff4a3a")
FANG = ramp("e8dcc4", "c4b49a", "8a7a64", "5a4c3e", "3a3028")
OUT = C("0c0808")

# Where each leg's foot rests, from front to back, near side; the far side
# is the same a little behind and higher (further away).
FEET = [(26, 0), (15, 1), (-4, 1), (-16, 0)]
HIPS = [(5, -1), (2, 0), (-1, 0), (-4, -1)]


def pose(**kw):
    p = dict(bx=0.0, by=0.0, low=0.0, rear=0.0, steps=[(0, 0)] * 8, fang=0.0, curl=0.0, flip=0.0, abdomen=0.0, shadow=1.0, eye=1.0)
    p.update(kw)
    return p


def _gait():
    out = []
    for i in range(8):
        steps = []
        for leg in range(8):
            # Alternating sets of four legs, as spiders walk.
            phase = i / 8 * math.tau + (math.pi if (leg % 2) ^ (leg // 4) else 0)
            steps.append((3.5 * math.sin(phase), max(0.0, math.cos(phase)) * 3.0))
        out.append(pose(by=-0.5 * (i % 2), steps=steps, abdomen=math.sin(i / 8 * math.tau) * 0.6))
    return out


ANIMS = {
    "idle": [pose(), pose(by=0.5, abdomen=0.4), pose(by=1, abdomen=0.8), pose(by=0.5, abdomen=0.4)],
    "walk": _gait(),
    "windup": [pose(low=k * 0.8, rear=k * 0.25, bx=-k * 0.5, fang=k * 0.2, abdomen=-k * 0.3) for k in (0, 1, 2, 3, 3.6, 4)],
    "lunge": [pose(by=-6, bx=6, rear=0.6, fang=1.0, steps=[(6, 6)] * 2 + [(4, 4)] * 2 + [(0, 3)] * 4),
              pose(by=-4, bx=10, rear=0.2, fang=1.0, steps=[(8, 2)] * 2 + [(6, 2)] * 2 + [(2, 1)] * 4),
              pose(by=0, bx=11, rear=-0.2, fang=0.8),
              pose(by=1, bx=9, low=1, fang=0.5),
              pose(bx=4, fang=0.2),
              pose()],
    "hurt": [pose(bx=-3, by=-1, curl=0.5, rear=0.3, eye=0.0), pose(bx=-3, curl=0.3, eye=0.0), pose(bx=-1, curl=0.1)],
    "death": [pose(bx=-2, curl=0.4, rear=0.4, eye=0.0), pose(bx=-2, by=-3, curl=0.6, flip=0.25, eye=0.0), pose(bx=-2, by=-2, curl=0.8, flip=0.55, eye=0.0),
              pose(bx=-2, curl=0.9, flip=0.8, eye=0.0, shadow=1.1), pose(bx=-2, curl=1.0, flip=1.0, eye=0.0, shadow=1.2),
              pose(bx=-2, curl=1.1, flip=1.0, eye=0.0, shadow=1.2), pose(bx=-2, curl=1.2, flip=1.0, eye=0.0, shadow=1.2),
              pose(bx=-2, curl=1.2, flip=1.0, eye=0.0, shadow=1.2)],
    "rest": [pose(low=4, curl=0.25, eye=0.5), pose(low=4, curl=0.25, abdomen=0.4, eye=0.5), pose(low=4, curl=0.25, abdomen=0.7, eye=0.2), pose(low=4, curl=0.25, abdomen=0.4, eye=0.5)],
    "scratch": [pose(steps=[(4, 6)] + [(0, 0)] * 7), pose(steps=[(6, 3)] + [(0, 0)] * 7), pose(steps=[(4, 6)] + [(0, 0)] * 7), pose()],
    "stretch": [pose(), pose(rear=0.4, steps=[(6, 4), (4, 2)] + [(0, 0)] * 6), pose(rear=0.7, low=-1, steps=[(8, 8), (5, 4)] + [(0, 0)] * 6), pose(rear=0.2)],
}


def _leg(cv, hip, foot, tones, band, bend, thick, curl, seam=None):
    """A spider leg: up from the hip to a high knee, down to the foot, its
    joints banded and its length bristling with short hairs."""
    if curl > 0:
        # Folding in towards the body.
        foot = (K.lerp(foot[0], hip[0] + (foot[0] - hip[0]) * 0.45, min(curl, 1) * 0.7), K.lerp(foot[1], hip[1] + 2, min(curl, 1) * 0.7))
    l1, l2 = 15.0, 17.0
    knee = K.ik(hip, foot, l1, l2, bend)
    shape = union(capsule(hip[0], hip[1], knee[0], knee[1], thick, thick * 0.8), capsule(knee[0], knee[1], foot[0], foot[1], thick * 0.8, 0.7))
    cv.paint(shape, tones, seam=seam, only=cv.body if seam else None)
    cv.paint(ellipse(knee[0], knee[1], thick * 0.95, thick * 0.95), band)
    mid = (K.lerp(knee[0], foot[0], 0.55), K.lerp(knee[1], foot[1], 0.55))
    cv.paint(ellipse(mid[0], mid[1], thick * 0.7, thick * 0.7), band)
    # Bristles along the outer edge.
    for t in (0.25, 0.5, 0.75):
        for a, b in ((hip, knee), (knee, foot)):
            x, y = K.lerp(a[0], b[0], t), K.lerp(a[1], b[1], t)
            cv.put(x, y - thick - 0.5, tones[3])
    return knee


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    flip = p["flip"]
    cx = 44 + p["bx"]
    body_y = G - 19 + p["by"] + p["low"] * 1.5 + flip * 9
    cv.shadow(cx + 1, 22 * p["shadow"], alpha=70)
    rear = p["rear"]
    ceph = (cx + 9, body_y - 1 - rear * 4)
    abd = (cx - 9 - p["abdomen"] * 0.3, body_y - 4 + p["abdomen"] * 0.5 + rear * 2)
    curl = p["curl"]
    if flip > 0.5:
        # On its back: the legs folded up into the air.
        curl = max(curl, 1.0)

    def foot_of(k, far):
        fx, fy = FEET[k]
        sx, lift = p["steps"][k + (4 if far else 0)]
        ground = G - 1 - (2.5 if far else 0)
        if k == 0 and rear > 0:
            # Front legs raised to strike.
            return (cx + fx + 4 + rear * 6, ground - lift - rear * 22)
        if k == 1 and rear > 0.3:
            return (cx + fx + 2 + rear * 4, ground - lift - rear * 12)
        if flip > 0.5:
            return (cx + fx * 0.45, body_y - 22 - (3 if far else 0) - abs(fx) * 0.2)
        return (cx + fx + sx - (2 if far else 0), ground - lift)

    # Far legs, darker, behind everything.
    for k in range(4):
        hip = (ceph[0] + HIPS[k][0] - 2, ceph[1] + HIPS[k][1] - 1)
        foot = foot_of(k, True)
        _leg(cv, hip, foot, FAR, K.darker(BAND, 0.7), -1 if foot[0] >= hip[0] else 1, 1.7, curl)
    # The abdomen: heavy and round, an hourglass on its back, hairs.
    belly = ellipse(abd[0], abd[1], 12, 9.5 - flip * 1.5, tufts=(math.pi * 0.9, math.pi * 1.9, 9, 0.08))
    cv.paint(belly, HIDE)
    cv.body = belly[0].copy()
    if flip < 0.5:
        hx, hy = abd[0] - 1, abd[1] - 5
        cv.paint(polygon([(hx - 3, hy - 2), (hx + 3, hy - 2), (hx + 0.5, hy + 1), (hx + 3, hy + 4), (hx - 3, hy + 4), (hx - 0.5, hy + 1)]), [MARK_LIGHT, MARK, MARK, MARK, C("801818")])
        for k in range(6):
            cv.put(abd[0] - 8 + k * 3, abd[1] - 8 + abs(k - 2.5) * 1.2, HIDE[0])
    else:
        cv.paint(ellipse(abd[0] + 1, abd[1] - 1, 8, 6), K.darker(BAND, 0.8))
    # Spinnerets at the back.
    cv.paint(ellipse(abd[0] - 12, abd[1] + 3, 2.2, 1.8), BAND)
    # The front body: narrower, a ridge of hair, eyes and fangs.
    ceph_shape = union(ellipse(ceph[0], ceph[1], 8.5, 6.5), ellipse(ceph[0] + 5, ceph[1] + 0.5, 4.5, 4.2))
    cv.paint(ceph_shape, HIDE, seam=HIDE[4], only=cv.body)
    cv.body |= ceph_shape[0]
    if flip < 0.5:
        ex, ey = ceph[0] + 6, ceph[1] - 2.5
        for dx, dy, big in ((0, 0, True), (2.5, 0.5, True), (-1.5, -1, False), (1.2, -1.8, False), (3.6, -0.8, False)):
            if p["eye"] > 0.3:
                cv.put(ex + dx, ey + dy, EYE, glow=True)
                if big:
                    cv.put(ex + dx + 0.6, ey + dy - 0.6, C("ffc0a0"), glow=True)
            else:
                cv.put(ex + dx, ey + dy, HIDE[4])
    # Fangs: two hooked chelicerae, opening wider to strike.
    f = p["fang"]
    for dx, tone in ((0, FANG), (-1.5, K.darker(FANG, 0.8))):
        root = (ceph[0] + 9 + dx, ceph[1] + 2)
        tip = (root[0] + 2 + f * 2, root[1] + 5 - f)
        cv.paint(capsule(root[0], root[1], tip[0], tip[1], 1.6, 0.6), tone)
        cv.put(tip[0] - 0.5, tip[1] + 1, tone[2])
    # Near legs over the body.
    for k in range(4):
        hip = (ceph[0] + HIPS[k][0], ceph[1] + HIPS[k][1] + 1)
        foot = foot_of(k, False)
        _leg(cv, hip, foot, HIDE, BAND, -1 if foot[0] >= hip[0] else 1, 2.0, curl, seam=HIDE[4])
    cv.outline(OUT)
    return cv.image()
