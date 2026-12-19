"""The Hollow King's poses: the approved animation set every walking,
weapon-holding boss plays (humanoid.anims() deep-copies it), with the pose
keys and the joint solver it is built on.

They were the king's own (hollow_king.py) and moved here unchanged, so the
king's drawing can use the shared rig (humanoid.py) like every other
humanoid boss without the two modules importing each other.
"""
import math

MOVES = [("cleave", 6, 6), ("slam", 6, 6), ("cast", 4, 6), ("charge", 4, 6)]


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=2.0, crouch=0.0, kneel=0.0, t=0.0, walk=0.0, stance=0.0,
             grip=(8.0, 36.0), sword=40.0, two=False, far_hand=(-3.0, 40.0), head=0.0, jaw=0.4, eye=1.0,
             cape=0.0, fall=0.0, flame=0.0, smear=None, planted=False, sword_behind=False, core=1.0, dust=0.0,
             motes=0.0)
    p.update(kw)
    return p


def lerp(a, b, t):
    return a + (b - a) * t


def lerp2(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t))


def _ik(a, target, l1, l2, bend):
    dx, dy = target[0] - a[0], target[1] - a[1]
    d = max(1e-3, math.hypot(dx, dy))
    d2 = min(d, l1 + l2 - 1e-3)
    x = (l1 * l1 - l2 * l2 + d2 * d2) / (2 * d2)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    ux, uy = dx / d, dy / d
    return (a[0] + ux * x - uy * h * bend, a[1] + uy * x + ux * h * bend)


def joint(a, target, l1, l2, out):
    """The middle joint, bent outward (out +1 to the right, -1 left) and a
    little down."""
    j1, j2 = _ik(a, target, l1, l2, 1), _ik(a, target, l1, l2, -1)
    s1 = (j1[0] - a[0]) * out + 0.3 * (j1[1] - a[1])
    s2 = (j2[0] - a[0]) * out + 0.3 * (j2[1] - a[1])
    return j1 if s1 >= s2 else j2


def _anims():
    a = {}
    a["idle"] = [pose(by=bb, cape=c, eye=e, jaw=j, t=k / 4, motes=1.0, core=0.85 + 0.15 * (k % 2))
                 for k, (bb, c, e, j) in enumerate(((0, 0, 1, 0.4), (0.8, 0.3, 1, 0.5), (1.4, 0.5, 0.9, 0.6), (0.8, 0.2, 1, 0.5)))]
    a["walk"] = []
    for k in range(8):
        s = math.sin(k / 8 * math.tau)
        bob = -2.4 * abs(s)
        a["walk"].append(pose(t=k / 8, walk=1.0, by=bob, lean=4.0, cape=0.6 + 0.3 * s, sword=40 + bob,
                              grip=(8.0, 36.0 + bob * 0.5), far_hand=(-3 + 5 * s, 38), motes=1.0))
    # The usual blow: hauled up over his shoulder, then chopped down in front.
    a["windup"] = [pose(two=True, lean=2 - k * 0.6, crouch=k * 0.6, grip=lerp2((6, 30), (-12, -16), (k / 5) ** 0.7),
                        sword=lerp(40, -125, (k / 5) ** 0.6), sword_behind=k >= 3, head=-0.4 * k, jaw=0.4 + k * 0.12) for k in range(6)]
    a["lunge"] = [pose(two=True, lean=4, grip=(-4, -14), sword=-70, jaw=1.0),
                  pose(two=True, lean=7, crouch=3, grip=(-2, 4), sword=-26, jaw=1.3, smear=(-120, -20, 48, 78)),
                  pose(two=True, lean=8, crouch=5, grip=(6, 26), sword=44, jaw=1.3, smear=(-90, 30, 52, 86), dust=0.6),
                  pose(two=True, lean=8, crouch=5, grip=(4, 27), sword=48, jaw=1.0, dust=1.0),
                  pose(two=True, lean=6, crouch=3, grip=(6, 30), sword=44, dust=0.5),
                  pose(lean=3, crouch=1, grip=(8, 34), sword=36)]
    a["hurt"] = [pose(lean=-5, bx=-3, head=-2, jaw=1.2, eye=0.5, cape=-0.5), pose(lean=-3, bx=-2, head=-1, jaw=0.8), pose(lean=0, bx=-1)]
    a["death"] = [pose(lean=-5, head=-2, jaw=1.4, eye=0.7, cape=-0.4),
                  pose(kneel=0.4, lean=4, grip=(4, 36), sword=88, planted=True, head=1, eye=0.6, core=0.8, jaw=1),
                  pose(kneel=1.0, lean=6, grip=(2, 32), sword=88, planted=True, head=2.5, eye=0.4, core=0.6, jaw=1.2),
                  pose(kneel=1.0, lean=8, grip=(2, 34), sword=88, planted=True, head=3.5, eye=0.2, core=0.3, jaw=1.2),
                  pose(kneel=0.7, lean=8, fall=0.3, grip=(4, 36), sword=70, head=3.5, eye=0.0, core=0.15, jaw=1.2),
                  pose(kneel=0.35, lean=8, fall=0.65, grip=(4, 38), sword=50, head=3.5, eye=0.0, core=0.0, jaw=1.2),
                  pose(kneel=0.1, lean=8, fall=0.92, grip=(4, 38), sword=30, head=3.5, eye=0.0, core=0.0, jaw=1.2, by=1),
                  pose(kneel=0.0, lean=8, fall=1.0, grip=(4, 38), sword=24, head=3.5, eye=0.0, core=0.0, jaw=1.2, by=2)]
    # Knelt over his planted sword, both hands on the pommel, dark; the
    # grave-fire wakes in his eye and his chest, he rises, hauls the sword
    # up and roars, his clawed hand raised in fire.
    kneel = dict(planted=True, grip=(-20, 12), sword=90.0, two=True)
    a["intro"] = [pose(kneel=1.0, lean=6, head=3.5, eye=0.0, core=0.15, jaw=0.3, **kneel),
                  pose(kneel=1.0, lean=6, head=3.5, eye=0.35, core=0.5, jaw=0.3, **kneel),
                  pose(kneel=1.0, lean=5, head=2, eye=1.0, core=1.0, jaw=0.6, **kneel),
                  pose(kneel=0.55, lean=3, head=1, eye=1.0, core=1.0, jaw=0.8, **kneel),
                  pose(kneel=0.1, lean=1, head=0, eye=1.0, grip=(-8, 16), sword=70.0, two=True, jaw=1.0),
                  pose(lean=-2, head=-2, jaw=1.6, grip=(-2, 28), sword=-30.0, far_hand=(-6, -20), motes=1.0),
                  pose(lean=-3, head=-3, jaw=2.0, grip=(-4, 26), sword=-38.0, far_hand=(-6, -36), flame=0.6, motes=1.0, t=0.3),
                  pose(lean=-3, head=-3, jaw=2.0, grip=(-4, 26), sword=-40.0, far_hand=(-6, -42), flame=1.0, motes=1.0, t=0.6)]
    # Cleave: drawn back across his body to the far side, then swept round
    # through the front to the near side.
    a["cleave_windup"] = [pose(two=True, lean=2 - k * 0.8, crouch=k * 1.2, stance=k * 0.8, grip=lerp2((6, 30), (-40, 24), k / 5),
                               sword=lerp(40, 192, k / 5), head=-0.3 * k, cape=0.15 * k, jaw=0.4 + k * 0.15, sword_behind=k >= 2)
                          for k in range(6)]
    # The sweep: low and wide, his feet spread, the sword level at his
    # waist as it comes round, the cape thrown out behind.
    a["cleave"] = [pose(two=True, lean=3, crouch=7, stance=5, grip=(-30, 30), sword=150, jaw=1.2, cape=-0.4, smear=(200, 150, 62, 80)),
                   pose(two=True, lean=5, crouch=8, stance=6, grip=(-22, 34), sword=70, jaw=1.5, cape=-0.8, smear=(200, 70, 64, 86)),
                   pose(two=True, lean=6, crouch=8, stance=6, grip=(-18, 32), sword=-6, jaw=1.5, cape=-1.2, smear=(200, -15, 66, 92)),
                   pose(two=True, lean=6, crouch=7, stance=6, grip=(-16, 30), sword=-12, jaw=1.1, cape=-1.0),
                   pose(two=True, lean=4, crouch=4, stance=3, grip=(-4, 30), sword=14, cape=-0.5),
                   pose(lean=3, crouch=1, grip=(6, 36), sword=36)]
    # Slam: raised high in both hands, brought down onto the ground.
    a["slam_windup"] = [pose(two=True, lean=2 - k * 0.8, crouch=-k * 0.3, grip=lerp2((6, 30), (-14, -26), (k / 5) ** 0.7), sword=lerp(40, -100, (k / 5) ** 0.6),
                             head=-0.6 * k, cape=-0.15 * k, sword_behind=k >= 3, jaw=0.4 + k * 0.18) for k in range(6)]
    a["slam"] = [pose(two=True, lean=4, grip=(-8, -18), sword=-62, jaw=1.4, smear=(-130, -50, 58, 100)),
                 pose(two=True, lean=8, crouch=4, grip=(-4, 4), sword=-28, jaw=1.8, smear=(-110, -5, 58, 92)),
                 pose(two=True, lean=10, crouch=8, grip=(4, 26), sword=56, jaw=1.8, dust=0.7),
                 pose(two=True, lean=10, crouch=8, grip=(4, 27), sword=57, jaw=1.6, dust=1.2),
                 pose(two=True, lean=8, crouch=6, grip=(4, 28), sword=58, jaw=0.9, dust=0.8),
                 pose(two=True, lean=5, crouch=3, grip=(6, 31), sword=48)]
    # Cast: the sword hefted up over his shoulder, his clawed hand raised
    # in roaring grave-fire.
    rest = dict(grip=(-4, 26), sword=-38.0)
    a["cast_windup"] = [pose(lean=3 - k, grip=lerp2((6, 36), rest["grip"], (k / 3) ** 0.6), sword=lerp(36, -38, (k / 3) ** 0.5),
                             far_hand=lerp2((-3, 40), (-6, -40), k / 3), flame=0.25 * k, jaw=0.5 + k * 0.3) for k in range(4)]
    a["cast"] = [pose(lean=0 - k * 0.3, head=-1 - k * 0.3, jaw=1.4 + 0.1 * k, far_hand=(-6, -42), flame=0.65 + 0.07 * k, core=1.0,
                      motes=1.0, t=k / 6, **rest) for k in range(6)]
    # Charge: shoulder down, the sword trailing low behind.
    a["charge_windup"] = [pose(lean=2 + k * 2.5, crouch=k * 1.5, grip=lerp2((8, 34), (-30, 30), k / 3), sword=lerp(34, 168, k / 3),
                               far_hand=(8, 28), stance=k, head=0.5 * k, jaw=0.6 + k * 0.2, sword_behind=k >= 2) for k in range(4)]
    a["charge"] = [pose(t=k / 6, walk=1.4, lean=12, crouch=4, by=-2.4 * abs(math.sin(k / 6 * math.tau)), grip=(-30, 30), sword=170,
                        far_hand=(14, 22), head=2, cape=1.0, jaw=1.3, motes=1.0, sword_behind=True) for k in range(6)]
    return a


ANIMS = _anims()
