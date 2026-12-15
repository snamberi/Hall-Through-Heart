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
SPINE = P.ramp("b8a890", "6a5a4c", "2e2420")
TUSK = P.ramp("fffaf0", "e0d4bc", "9a8c74")
SCAR = P.H("b08878")

SPEC = BB.species(fur=("76594a", "54402f", "30221a"), belly="86705c", length=36, height=17, legs=8, leg_w=4, neck=(0, 2), head=(13, 12),
                  snout=(7, 7), ears="floppy", horns="tusks", horn_col="f0e6d0", tail="curly", mane="22160e", marks=("shag", "hump"), eye="ff3a2a",
                  seed=14)


def _bottom(sh, x):
    col = sh["solid"][:, int(x)]
    ys = col.nonzero()[0]
    return int(ys.max()) if len(ys) else None


def _over(pic, sh, p):
    pts = BB.along_back(sh, 0.3, 0.74, 3.4)
    n = len(pts)
    for k, (x, y) in enumerate(pts):
        # Tallest over the hump, a crest of dark bone spines with pale tips.
        rise = max(0.0, 1 - abs((k / max(1, n - 1)) - 0.55) * 1.8)
        h = 3.0 + rise * 5.0
        BB.spike(pic, x, y + 1.5, h, SPINE, lean=-1.0, w=1.5)
        pic.px(x - h * 0.35, y + 1.5 - h + 0.6, SPINE.r[4], False)
    if p.get("lying"):
        return
    # Two old scars raked across the shoulder.
    w = sh["x1"] - sh["x0"]
    for k in range(2):
        x = sh["x0"] + w * (0.6 + k * 0.06)
        t = sh["top"].get(int(x))
        if t is not None:
            pic.line((x, t + 4), (x + 3, t + 8), SCAR, False)
    # Great curved tusks out of the lower jaw, curling up past the snout.
    hx, hy = sh["head"]
    fx = sh["x1"]
    by = _bottom(sh, fx - 2)
    if by is None:
        return
    root = (fx - 5, by - 1.0)
    pic.tube([root, (fx + 1.0, by - 2.0), (fx + 3.0, by - 7.5)], 2.6, 0.8, TUSK, sep=True)


ANIMS, draw = BB.make(SPEC, over=_over)
