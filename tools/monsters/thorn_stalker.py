"""The thorn stalker: a lean, low hunter like a great cat grown over with
bramble, its hide bark-brown streaked with moss green, its back and long
tail bristling with hooked thorns, and green slit eyes. It crouches and
arches so the thorns stand on end, then whips its body and flings a volley
of them; struck, it hisses; it dies on its side as its thorns wilt.
Painted like the approved wildlife (beast_body.py).
"""
import math

import monster_paint as P
from monsters import beast_body as BB

SIZE = 96
THORN = P.ramp("d8c090", "7a5a34", "34220e")
VINE = P.ramp("6a9a40", "3e6428", "1e3416")
LEAF = P.ramp("a8d070", "6a9a40", "3a5a24")

SPEC = BB.species(fur=("806248", "5c4632", "36281c"), belly="a08868", length=32, height=10, legs=10, leg_w=3, feet="paw", neck=(2, 3),
                  head=(9, 8), snout=(4, 4), ears="pointy", tail="long_thick", marks=("moss", "faint_stripes"), eye="8aff60", seed=15)


def _hook(pic, x, y, h, mat):
    """A hooked thorn: up off the back, its tip curling back, pale at the point."""
    pic.poly([(x - 1.6, y + 1.5), (x - 0.4, y - h), (x - 2.2, y - h + 1.4), (x + 1.6, y + 1.5)], mat, bias=0.2)
    pic.px(x - 0.6, y - h + 0.5, mat.r[4], False)


def _over(pic, sh, p):
    raised = 1.0 + (0.5 if p.get("mouth") and not p.get("lying") else 0.0)
    wilt = 0.5 if p.get("lying") else 1.0
    back = BB.along_back(sh, 0.04, 0.72, 1.0)
    # A bramble vine winding along the spine, under the thorns.
    if len(back) > 3:
        vine = [(x, y + 1.2 + math.sin(i * 0.8) * 0.9) for i, (x, y) in enumerate(back[::3])]
        pic.tube(vine, 1.6, 1.4, VINE, sep=False)
    for k, (x, y) in enumerate(BB.along_back(sh, 0.06, 0.7, 5.0)):
        h = (3.2 + (k % 2) * 1.4) * raised * wilt
        _hook(pic, x, y + 1, h, THORN)
    # Bramble leaves among the thorns.
    for f in (0.22, 0.44, 0.62):
        pts = BB.along_back(sh, f, f + 0.01, 1.0)
        if pts:
            x, y = pts[0]
            pic.poly([(x - 0.5, y + 1), (x + 2.5, y - 1.5), (x + 3.5, y + 0.5), (x + 1, y + 2)], LEAF, bias=0.3)


ANIMS, _draw = BB.make(SPEC, over=_over)


def _volley(pic, k):
    """The flung thorns, flying ahead."""
    for j in range(3):
        x = 66 + k * 22 + j * 4
        y = 50 + j * 3 - k * 2
        if x + 3 < P.F - 2:
            pic.line((x, y), (x + 3, y - 0.5), THORN.r[2], False)
            pic.px(x + 3, y - 0.5, THORN.r[4], False)


def draw(p):
    img = _draw(p)
    if p.get("volley") is not None:
        from PIL import Image
        pic = P.Pic()
        _volley(pic, p["volley"])
        img = Image.alpha_composite(img, pic.finish())
    return img


for i, f in enumerate(ANIMS["lunge"][:4]):
    f["volley"] = i / 3
