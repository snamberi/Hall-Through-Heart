"""The web spinner: a lean, pale spider with a narrow body and very long,
thin legs that lift it high off the ground. A small pointed abdomen with
frost-blue chevrons trails a thread of silk. It curls its abdomen up over
its back to aim, then sprays a burst of chilling silk forward; struck, it
draws its legs in; it dies folding them over itself.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
SHELL = ramp("e4e0ea", "c4bece", "9c96ac", "726c84", "4a465a")
FAR = K.darker(SHELL, 0.7)
JOINT = ramp("8ad0f0", "5aa8d8", "3a80b0", "2a5a84", "1a3a58")
MARK = C("6ad0ff")
EYE = C("a8f0ff")
SILK = C("f4f8ff")
OUT = C("1a1828")
FEET = [(24, 0), (14, 1), (-6, 1), (-17, 0)]


def pose(**kw):
    p = dict(bx=0.0, by=0.0, curl=0.0, aim=0.0, spray=0, steps=[(0, 0)] * 8, fold=0.0, flip=0.0, shadow=1.0, eye=1.0, sway=0.0)
    p.update(kw)
    return p


def _gait():
    out = []
    for i in range(8):
        steps = []
        for leg in range(8):
            phase = i / 8 * math.tau + (math.pi if (leg % 2) ^ (leg // 4) else 0)
            steps.append((4.5 * math.sin(phase), max(0.0, math.cos(phase)) * 4.0))
        out.append(pose(by=-0.8 * (i % 2), steps=steps, sway=math.sin(i / 8 * math.tau)))
    return out


ANIMS = {
    "idle": [pose(sway=0), pose(by=0.5, sway=0.5), pose(by=1, sway=1), pose(by=0.5, sway=0.5)],
    "walk": _gait(),
    "windup": [pose(aim=k / 4, by=k * 0.4, bx=-k * 0.3) for k in (0, 1, 2, 3, 3.6, 4)],
    "lunge": [pose(aim=1, spray=1, bx=-1), pose(aim=1, spray=2, bx=-2), pose(aim=1, spray=3, bx=-2),
              pose(aim=0.7, spray=4, bx=-1), pose(aim=0.3, bx=-0.5), pose()],
    "hurt": [pose(fold=0.5, bx=-3, by=-1, eye=0), pose(fold=0.3, bx=-2, eye=0), pose(fold=0.1, bx=-1)],
    "death": [pose(fold=0.4, bx=-1, eye=0), pose(fold=0.6, by=2, eye=0), pose(fold=0.8, by=5, eye=0), pose(fold=1.0, by=8, flip=0.4, eye=0),
              pose(fold=1.1, by=10, flip=0.8, eye=0, shadow=1.1), pose(fold=1.2, by=11, flip=1.0, eye=0, shadow=1.1),
              pose(fold=1.2, by=11, flip=1.0, eye=0, shadow=1.1), pose(fold=1.2, by=11, flip=1.0, eye=0, shadow=1.1)],
    "rest": [pose(by=8, fold=0.35, eye=0.4), pose(by=8.5, fold=0.35, eye=0.4), pose(by=9, fold=0.35, eye=0.1), pose(by=8.5, fold=0.35, eye=0.4)],
    "scratch": [pose(steps=[(5, 7)] + [(0, 0)] * 7), pose(steps=[(7, 4)] + [(0, 0)] * 7), pose(steps=[(5, 7)] + [(0, 0)] * 7), pose()],
    "stretch": [pose(), pose(by=-2, steps=[(3, 0)] * 8), pose(by=-3, steps=[(5, 0)] * 8, aim=0.4), pose(by=-1)],
}


def _leg(cv, hip, foot, tones, joint, bend, seam=None):
    knee = K.ik(hip, foot, 17.0, 19.0, bend)
    cv.paint(union(capsule(hip[0], hip[1], knee[0], knee[1], 1.2, 1.0), capsule(knee[0], knee[1], foot[0], foot[1], 1.0, 0.5)),
             tones, seam=seam, only=cv.body if seam else None)
    cv.put(knee[0], knee[1] - 1, joint[0])
    cv.put(knee[0], knee[1], joint[1])
    mid = (K.lerp(knee[0], foot[0], 0.5), K.lerp(knee[1], foot[1], 0.5))
    cv.put(mid[0], mid[1], joint[2])


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 46 + p["bx"]
    fold, flip = p["fold"], p["flip"]
    body_y = G - 24 + p["by"]
    cv.shadow(cx + 2, 20 * p["shadow"], alpha=60)
    ceph = (cx + 8, body_y)
    aim = p["aim"]
    # The abdomen swings from trailing behind to curled up over the back.
    ang = math.radians(188 + aim * 78 + p["sway"] * 4)
    abd = (ceph[0] - 5 + math.cos(ang) * 6.5, ceph[1] - 1 + math.sin(ang) * 6.5)

    def foot_of(k, far):
        fx, _ = FEET[k]
        sx, lift = p["steps"][k + (4 if far else 0)]
        ground = G - 1 - (3 if far else 0)
        if flip > 0.5:
            return (ceph[0] + fx * 0.3, body_y - 16 - (3 if far else 0))
        foot = (cx + fx + sx - (2 if far else 0), ground - lift)
        if fold > 0:
            foot = (K.lerp(foot[0], ceph[0] + fx * 0.35, min(fold, 1) * 0.8), K.lerp(foot[1], body_y + 3, min(fold, 1) * 0.6))
        return foot

    for k in range(4):
        hip = (ceph[0] + 3 - k * 2 - 2, ceph[1] - 1)
        foot = foot_of(k, True)
        _leg(cv, hip, foot, FAR, K.darker(JOINT, 0.7), -1 if foot[0] >= hip[0] else 1)
    # The silk thread trailing from the spinnerets.
    tip = (abd[0] + math.cos(ang) * 7, abd[1] + math.sin(ang) * 7)
    if aim < 0.5 and flip < 0.5:
        for k in range(int(G - tip[1])):
            cv.put(tip[0] - 0.3 * k * 0.2, tip[1] + k, SILK[:3] + (150,))
    # The abdomen: a tapering teardrop with chevrons.
    abd_shape = union(ellipse(abd[0], abd[1], 7, 5.5), capsule(abd[0], abd[1], tip[0], tip[1], 4.5, 1.2),
                      capsule(ceph[0] - 4, ceph[1], abd[0], abd[1], 2.4, 3.5))
    cv.paint(abd_shape, SHELL)
    cv.body = abd_shape[0].copy()
    for k in range(3):
        t = 0.2 + k * 0.25
        mx, my = K.lerp(abd[0], tip[0], t), K.lerp(abd[1], tip[1], t)
        px, py = -math.sin(ang), math.cos(ang)
        for s in (-1, 1):
            cv.put(mx + px * s * 2.5 - math.cos(ang), my + py * s * 2.5 - math.sin(ang) - 2.5, MARK)
            cv.put(mx + px * s * 1.2, my + py * s * 1.2 - 2.5, MARK)
    cv.paint(ellipse(tip[0], tip[1], 1.4, 1.4), JOINT)
    # The front body, eyes, and small fangs.
    ceph_shape = union(ellipse(ceph[0], ceph[1], 6, 4.5), ellipse(ceph[0] + 4, ceph[1] + 0.5, 3.2, 3))
    cv.paint(ceph_shape, SHELL, seam=SHELL[4], only=cv.body)
    cv.body |= ceph_shape[0]
    if flip < 0.5:
        for dx, dy in ((5, -2), (6.8, -1.3), (3.8, -2.6)):
            cv.put(ceph[0] + dx, ceph[1] + dy, EYE if p["eye"] > 0.3 else SHELL[4], glow=p["eye"] > 0.3)
        for dx in (0, -1.2):
            cv.line((ceph[0] + 6 + dx, ceph[1] + 2), (ceph[0] + 7 + dx, ceph[1] + 4.5), SHELL[3] if dx else SHELL[2])
    for k in range(4):
        hip = (ceph[0] + 3 - k * 2, ceph[1] + 0.5)
        foot = foot_of(k, False)
        _leg(cv, hip, foot, SHELL, JOINT, -1 if foot[0] >= hip[0] else 1, seam=SHELL[4])
    # The spray of silk: a fan of threads and clots shooting forward.
    if p["spray"]:
        sx, sy = tip
        reach = 10 + p["spray"] * 9
        for k in range(3):
            a = 0.18 + k * 0.14
            for j in range(int(reach)):
                x = sx + 3 + math.cos(a) * j * 1.3
                y = sy + 1 + math.sin(a) * j * 1.3
                cv.put(x, y, SILK if j > 3 else C("c8d8ec"))
        if p["spray"] >= 2:
            for k in range(3):
                x = sx + 3 + math.cos(0.32) * reach * 1.3 - k * 3
                y = sy + 1 + math.sin(0.32) * reach * 1.3 - 2 + k * 3
                cv.paint(ellipse(x, y, 2.2, 1.8), [SILK, C("dfe8f4"), C("b8c8dc"), C("98a8c0"), C("7888a0")])
    cv.outline(OUT)
    return cv.image()
