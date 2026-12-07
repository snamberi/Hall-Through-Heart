"""The web spinner: a smaller, pale ash-grey spider with brown chevrons down
its abdomen and banded legs, and dark glassy eyes. It rears and draws silk
from its spinnerets, then spits a web; struck, it pulls its legs in; it
dies with its legs curling under it. Seen as the world is, from the side and
a little above (spider_body.py).
"""
import monster_paint as P
from monsters import spider_body as B

SIZE = 96
BODY = P.ramp("e2d6c0", "b8aa90", "857862")
LEGS = P.ramp("a8967a", "7a6852", "52463a")
BAND = P.ramp("e6dccb", "c4b69e", "948670")
FANG = P.ramp("4a3a30", "34281f", "201812")
CHEV = P.ramp("7a5a40", "5a402c", "3c2a1e")
EYE = P.H("b8e0ff")


def _mark(pic, A, ar, p):
    """Brown chevrons down the top of the abdomen, tail-ward."""
    for k in range(3):
        x = A[0] + ar[0] * (0.35 - k * 0.38)
        y = A[1] - ar[1] * (0.55 - k * 0.1)
        w = 2.6 - k * 0.4
        pic.poly([(x + 1.5, y - w), (x - 1.0, y), (x + 1.5, y + w), (x + 0.2, y)], CHEV, sep=False, lo=1, hi=3)


SPEC = dict(size=1.0, body=BODY, legs=LEGS, fang=FANG, eye=EYE, mark=_mark, leg_w=2.2, legs_banded=True, band=BAND,
            silk=P.H("e8f2ff"), eye_dark=P.H("1a1420"))
ANIMS = B.anims(ranged=True)


def draw(p):
    return B.draw(SPEC, p)
