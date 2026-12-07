"""The giant spider: a night hunter the size of a dog, glossy violet-black
with a blood-red mark on its abdomen, eight red eyes and ivory fangs. It
rears up on its back legs, front legs raised, then pounces and stabs down;
struck, it pulls its legs in; it dies with its legs curling under it.
Seen as the world is, from the side and a little above (spider_body.py).
"""
import monster_paint as P
from monsters import spider_body as B

SIZE = 96
BODY = P.ramp("6a5680", "40304e", "281e32")
LEGS = P.ramp("5c4a6c", "382a44", "22182a")
FANG = P.ramp("f4ecdc", "d0c4ac", "988a74")
RED = P.ramp("f05a4a", "c0303a", "801c28")
EYE = P.H("ff5a40")


def _mark(pic, A, ar, p):
    """A red hourglass on the top of the abdomen, and its glossy sheen."""
    cx, cy = A[0] + ar[0] * 0.05, A[1] - ar[1] * 0.35
    pic.poly([(cx - 3.5, cy - 2.5), (cx + 3.5, cy - 2.5), (cx + 0.8, cy), (cx + 3.5, cy + 2.5), (cx - 3.5, cy + 2.5), (cx - 0.8, cy)], RED,
             sep=False, lo=1, hi=3)
    pic.px(cx - ar[0] * 0.5, A[1] - ar[1] * 0.62, BODY.r[4])
    pic.px(cx - ar[0] * 0.5 + 1, A[1] - ar[1] * 0.62, BODY.r[4])
    pic.px(cx - ar[0] * 0.62, A[1] - ar[1] * 0.45, BODY.r[3])


SPEC = dict(size=1.2, body=BODY, legs=LEGS, fang=FANG, eye=EYE, mark=_mark, leg_w=2.6, glow_eyes=True)
ANIMS = B.anims(ranged=False)


def draw(p):
    return B.draw(SPEC, p)
