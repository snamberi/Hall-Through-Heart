"""The dire boar: a massive boar, its shoulders rising in a great hump
crested with a ridge of dark bone spines, a coarse bristled coat, short
thick legs on cloven hooves, long curved tusks and a small furious red
eye. It paws the ground and drops its head before it charges, tusks low;
struck, it squeals; it dies toppling onto its side. Painted like the
approved wildlife (beast_body.py).
"""
import monster_paint as P
from monsters import beast_body as BB

SIZE = 96
SPINE = P.ramp("d8ccb4", "8e8070", "4a3e36")

SPEC = BB.species(fur=("76594a", "54402f", "30221a"), belly="86705c", length=36, height=17, legs=8, leg_w=4, neck=(0, 2), head=(13, 12),
                  snout=(7, 7), ears="floppy", horns="tusks", horn_col="f0e6d0", tail="curly", mane="22160e", marks=("shag",), eye="ff3a2a",
                  seed=14)


def _over(pic, sh, p):
    pts = BB.along_back(sh, 0.38, 0.74, 2.6)
    n = len(pts)
    for k, (x, y) in enumerate(pts):
        # Tallest over the shoulders, the crest of the hump.
        rise = 1 - abs((k / max(1, n - 1)) - 0.65) * 1.6
        BB.spike(pic, x, y + 1, 2.5 + max(0.0, rise) * 4.0, SPINE, lean=-1.0, w=1.2)


ANIMS, draw = BB.make(SPEC, over=_over)
