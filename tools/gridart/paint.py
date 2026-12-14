"""Shade typed material grids into coloured parts (the fantasy look,
hth-pixel-art-style/references/fantasy-look.md; no colour cap).

A part is typed twice:
  * a material grid: one character per material ('s' skin, 'f' fur ...);
    every shape is still typed by hand, silhouette first;
  * an optional detail grid of the same size: characters that place one
    exact tone by hand (eyes, spots, stitches, rings, shine), '.' for none.

`Look.paint` lights each material region from the top-left: a pixel's tone
comes from how far it sits from the region's lit edges (top, left, top-left)
against its shadow edges (bottom, right, bottom-right), so every form turns
from a warm light to a cool core shadow. The edges that face away from the
light drop one tone more (a selective outline inside the figure, so a near
arm reads against the chest behind it). Small regions (2 px or thinner) keep
to the middle of the ramp. Then the detail grid is laid on top.

The result is a kit.Part whose characters are keys of `Look.palette`, so the
rig code (Frame.put, outline) works unchanged.
"""
import numpy as np

from gridart.kit import Part, EMPTY

_KEYS = [chr(c) for c in range(0x100, 0x400)]  # one character per colour


class Look:
    def __init__(self, outline):
        self.palette = {"o": outline}
        self._of = {}
        self.ramps = {}

    def key(self, hexa):
        hexa = hexa.lower()
        if hexa not in self._of:
            k = _KEYS[len(self._of)]
            self._of[hexa] = k
            self.palette[k] = hexa
        return self._of[hexa]

    def ramp(self, name, tones):
        """Tones from deep (cool) to shine (warm)."""
        self.ramps[name] = [self.key(t) for t in tones]
        return self

    def tone(self, name, i):
        r = self.ramps[name]
        return r[max(0, min(len(r) - 1, i))]

    def paint(self, mats, materials, detail=None, details=None, top=None, bias=None, seam=False, rim=None):
        """mats: material grid text. materials: char -> ramp name, or
        (ramp name, lo, hi) to keep to a slice of the ramp. detail: same-size
        text; details: char -> (ramp, index) or hex. bias: char -> tone shift."""
        rows = [r.rstrip() for r in mats.strip("\n").split("\n")]
        h, w = len(rows), max(len(r) for r in rows)
        g = np.full((h, w), EMPTY, dtype="<U1")
        for y, r in enumerate(rows):
            for x, c in enumerate(r):
                if c not in (" ", EMPTY):
                    g[y, x] = c
        out = np.full((h, w), EMPTY, dtype="<U1")
        filled = g != EMPTY
        for c in set(g[filled].tolist()):
            spec = materials[c]
            name, lo, hi = (spec, 0, None) if isinstance(spec, str) else spec
            ramp = self.ramps[name]
            hi = len(ramp) - 1 if hi is None else hi
            m = g == c
            for y, x in zip(*np.nonzero(m)):
                def run(dx, dy, cap=8):
                    n, xx, yy = 0, x + dx, y + dy
                    while 0 <= xx < w and 0 <= yy < h and m[yy, xx] and n < cap:
                        n, xx, yy = n + 1, xx + dx, yy + dy
                    return n
                u, d, l, r_ = run(0, -1), run(0, 1), run(-1, 0), run(1, 0)
                ul, dr = run(-1, -1), run(1, 1)
                tv = u / (u + d) if u + d else 0.5
                th = l / (l + r_) if l + r_ else 0.5
                tg = ul / (ul + dr) if ul + dr else 0.5
                t = 0.45 * tv + 0.25 * th + 0.30 * tg  # 0 lit edge .. 1 shadow edge
                thin = min(u + d, l + r_) < 2
                span = hi - lo
                if thin:
                    i = lo + int(round(span * (0.65 if t < 0.5 else 0.4)))
                else:
                    i = lo + int(round((1.0 - t) * span * 0.95 + 0.1))
                # the edges turned away from the light drop a tone
                edge_dn = y + 1 >= h or not filled[y + 1, x]
                edge_rt = x + 1 >= w or not filled[y, x + 1]
                if (edge_dn or edge_rt) and not thin:
                    i -= 1
                elif seam and not thin and (x == 0 or not filled[y, x - 1]):
                    i -= 1
                # where this material meets another one inside the part, the
                # lower/right one is shadowed by the overlap (a soft seam)
                if y > 0 and filled[y - 1, x] and g[y - 1, x] != c:
                    i -= 1
                if bias and c in bias:
                    i += bias[c]
                out[y, x] = ramp[max(lo, min(hi, i))]
                if rim and c in rim and (edge_dn or edge_rt) and t > 0.5:
                    out[y, x] = self.tone(*rim[c])
        if detail:
            drows = [r.rstrip() for r in detail.strip("\n").split("\n")]
            for y, r in enumerate(drows):
                for x, c in enumerate(r):
                    if c in (" ", EMPTY) or y >= h or x >= w:
                        continue
                    spec = details[c]
                    if isinstance(spec, str):
                        out[y, x] = self.key(spec)
                    else:
                        out[y, x] = self.tone(*spec)
        text = "\n".join("".join(row) for row in out)
        p = Part.__new__(Part)
        p.h, p.w, p.anchor = h, w, top or (0, 0)
        p.cells = [(x, y, out[y, x]) for y in range(h) for x in range(w) if out[y, x] != EMPTY]
        return p


def rimmed(part, key):
    """The part with a 1 px rim of `key` grown round it (4-neighbours), for a
    limb laid over a body of the same material: the rim is the material's
    deepest tone, an interior line, not the outer outline."""
    have = {(x, y) for x, y, _ in part.cells}
    ring = set()
    for x, y in have:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (x + dx, y + dy)
            if q not in have:
                ring.add(q)
    xs = [x for x, _ in ring] + [0]
    ys = [y for _, y in ring] + [0]
    ox, oy = -min(xs), -min(ys)
    p = Part.__new__(Part)
    p.cells = [(x + ox, y + oy, c) for x, y, c in part.cells] + [(x + ox, y + oy, key) for x, y in ring]
    p.w = max(x for x, _, _ in p.cells) + 1
    p.h = max(y for _, y, _ in p.cells) + 1
    p.anchor = (part.anchor[0] + ox, part.anchor[1] + oy)
    return p
