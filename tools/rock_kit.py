"""Hand-lit stone, pixel by pixel (texture pass, phase 5).

A rock here is a few rounded masses (ellipsoids) that overlap. Each mass is
broken into facets: the surface is split into cells and every cell takes
the light of its own centre, so the stone reads as chipped planes rather
than a smooth ball, the way hand-drawn boulders do. On top of that:

- light from the top-left on a five-tone ramp whose shadows lean violet and
  whose highlights lean warm;
- a crisp rim of light along the upper edges and a darker outline below;
- fine cracks along some cell borders, each with a lit lower lip;
- moss and lichen lying only where the surface faces up;
- strata: faint level bands on the side faces of tall stones.

Used by tools/generate_rocks.py (boulders, ore rocks, standing stones).
"""
import colorsys
import math
import random


def hexc(h, a=255):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def shift(c, dh=0.0, ds=0.0, k=1.0):
    h, s, v = colorsys.rgb_to_hsv(*(x / 255.0 for x in c[:3]))
    r, g, b = colorsys.hsv_to_rgb((h + dh) % 1.0, max(0.0, min(1.0, s + ds)), max(0.0, min(1.0, v * k)))
    return (int(r * 255), int(g * 255), int(b * 255), 255)


def stone_ramp(base):
    """Seven tones from a mid stone colour: outline, deep shade, shade,
    base, lit, highlight, rim."""
    b = hexc(base) if isinstance(base, str) else base
    return [
        shift(b, dh=0.03, ds=0.10, k=0.30),
        shift(b, dh=0.025, ds=0.08, k=0.55),
        shift(b, dh=0.012, ds=0.04, k=0.76),
        b,
        shift(b, dh=-0.01, ds=-0.03, k=1.18),
        shift(b, dh=-0.02, ds=-0.06, k=1.36),
        shift(b, dh=-0.025, ds=-0.10, k=1.52),
    ]


LIGHT = (-0.55, -0.62, 0.56)
_l = math.sqrt(sum(x * x for x in LIGHT))
LIGHT = tuple(x / _l for x in LIGHT)


class Rock:
    """Masses: (cx, cy, rx, ry, depth) ellipsoids in pixel space."""

    def __init__(self, w, h, seed, base="6a6672", moss=None, facets=7.0, strata=False):
        self.w, self.h = w, h
        self.r = random.Random(seed)
        self.tones = stone_ramp(base)
        self.moss = moss
        self.facet = facets
        self.strata = strata
        self.masses = []
        self.rims = []
        self.points = []

    def mass(self, cx, cy, rx, ry, depth=1.0, corners=8):
        """A rounded mass with a chipped outline: its rim runs straight
        between `corners` points set at slightly different distances, so the
        silhouette is a rough polygon, not an ellipse."""
        rim = []
        start = self.r.uniform(0, math.tau)
        for k in range(corners):
            a = start + k * math.tau / corners + self.r.uniform(-0.25, 0.25)
            rim.append((a % math.tau, self.r.uniform(0.86, 1.04)))
        rim.sort()
        self.rims.append(rim)
        self.masses.append((cx, cy, rx, ry, depth))
        # Facet seeds over this mass.
        n = max(3, int(rx * ry / (self.facet * self.facet)))
        for _ in range(n):
            a = self.r.uniform(0, math.tau)
            d = math.sqrt(self.r.random())
            self.points.append((cx + math.cos(a) * d * rx, cy + math.sin(a) * d * ry, len(self.masses) - 1))
        return self

    def _surface(self, x, y):
        """(mass index, normal) of the front-most mass at this pixel."""
        best = None
        for k, (cx, cy, rx, ry, depth) in enumerate(self.masses):
            u, v = (x + 0.5 - cx) / rx, (y + 0.5 - cy) / ry
            q = (u * u + v * v) / (self._reach(k, math.atan2(v, u)) ** 2)
            if q > 1.0:
                continue
            z = math.sqrt(1.0 - q) * depth
            # Lower masses (larger cy + ry) are in front.
            front = cy + ry
            if best is None or front > best[0]:
                best = (front, k, (u, v * 1.15, z))
        if best is None:
            return None
        u, v, z = best[2]
        n = math.sqrt(u * u + v * v + z * z) or 1.0
        return best[1], (u / n, v / n, z / n)

    def _reach(self, k, angle):
        """How far the rim of mass k reaches at this angle (1 = its radii),
        along straight edges between its corners."""
        rim = self.rims[k]
        a = angle % math.tau
        for i in range(len(rim)):
            a0, r0 = rim[i - 1]
            a1, r1 = rim[i]
            if i == 0:
                a0 -= math.tau
            if a0 <= a <= a1 or (i == 0 and a >= rim[-1][0]):
                if i == 0 and a >= rim[-1][0]:
                    a -= math.tau
                # Straight edge between the two corners, in the plane.
                p0 = (math.cos(a0) * r0, math.sin(a0) * r0)
                p1 = (math.cos(a1) * r1, math.sin(a1) * r1)
                d = (math.cos(a), math.sin(a))
                ex, ey = p1[0] - p0[0], p1[1] - p0[1]
                den = d[0] * ey - d[1] * ex
                if abs(den) < 1e-9:
                    return r0
                return (p0[0] * ey - p0[1] * ex) / den
        return 1.0

    def _cell(self, x, y, mass):
        best, second, which = 1e9, 1e9, None
        for k, (px, py, m) in enumerate(self.points):
            if m != mass:
                continue
            d = math.hypot(x + 0.5 - px, (y + 0.5 - py) * 1.2)
            if d < best:
                best, second, which = d, best, k
            elif d < second:
                second = d
        return which, second - best

    def draw(self, img, ox=0, oy=0):
        w, h = self.w, self.h
        info = {}
        for y in range(h):
            for x in range(w):
                s = self._surface(x, y)
                if s is not None:
                    info[(x, y)] = s
        cells = {}
        for (x, y), (m, n) in info.items():
            cells[(x, y)] = self._cell(x, y, m)
        # Each facet's light: the mean normal of its pixels.
        sums = {}
        for (x, y), (m, n) in info.items():
            c = cells[(x, y)][0]
            s = sums.setdefault(c, [0.0, 0.0, 0.0, 0])
            s[0] += n[0]
            s[1] += n[1]
            s[2] += n[2]
            s[3] += 1
        facet_light = {}
        for c, (a, b, z, k) in sums.items():
            l = math.sqrt(a * a + b * b + z * z) or 1.0
            facet_light[c] = (a * LIGHT[0] + b * LIGHT[1] + z * LIGHT[2]) / l
        t = self.tones
        out = {}
        for (x, y), (m, n) in info.items():
            c, gap = cells[(x, y)]
            own = n[0] * LIGHT[0] + n[1] * LIGHT[1] + n[2] * LIGHT[2]
            lit = facet_light[c] * 0.88 + own * 0.12
            # Ordered dither only right at a band's border.
            k = 1 if lit < 0.0 else 2 if lit < 0.25 else 3 if lit < 0.5 else 4 if lit < 0.72 else 5
            if self.strata and n[1] > -0.2 and abs(n[2]) < 0.85 and (y + int(x * 0.15)) % 6 == 0:
                k = max(1, k - 1)
            col = t[k]
            # A crack along some facet borders: dark, with a lit lip below.
            if gap < 1.0 and (c * 7919) % 5 < 2:
                col = t[1] if k > 2 else t[0]
            # Moss and lichen where the stone faces up.
            if self.moss and n[1] < -0.5:
                # In soft clumps (judged on a coarse grid), lit on their tops.
                clump = ((x // 2) * 73856093 ^ (y // 2) * 19349663 ^ m * 83492791) & 1023
                edge = ((x * 2654435761) ^ (y * 40503)) & 255
                if clump < 520 or (clump < 700 and edge < 90):
                    col = self.moss[2] if n[1] < -0.8 and (x + y) % 3 else self.moss[0] if lit > 0.4 else self.moss[1]
            out[(x, y)] = col
        # The lit lip under each crack.
        for (x, y), col in list(out.items()):
            if col in (t[0], t[1]) and (x, y + 1) in out and out[(x, y + 1)] not in (t[0], t[1]):
                c, gap = cells[(x, y)]
                if gap < 1.0:
                    out[(x, y + 1)] = t[min(6, 5)]
        # Outline: dark below and to the right, a lighter rim of stone above.
        for (x, y) in list(info):
            for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                p = (x + dx, y + dy)
                if p in info:
                    continue
                if dy == -1 or dx == -1:
                    if out[(x, y)] not in (t[0],):
                        out[(x, y)] = t[6] if (info[(x, y)][1][1] < -0.3 and dy == -1) else t[5] if out[(x, y)] != t[1] else t[3]
        for (x, y) in list(info):
            for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
                p = (x + dx, y + dy)
                if p not in info and 0 <= p[0] < w and 0 <= p[1] < h:
                    out.setdefault(("o",) + p, t[0])
        for key, col in out.items():
            if key[0] == "o":
                img.putpixel((ox + key[1], oy + key[2]), col)
        for key, col in out.items():
            if key[0] != "o":
                img.putpixel((ox + key[0], oy + key[1]), col)
        return info


def pebble(img, x, y, w, h, tones):
    """A small stone at the foot of a rock."""
    for dy in range(h):
        for dx in range(w):
            u, v = (dx + 0.5 - w / 2) / (w / 2), (dy + 0.5 - h / 2) / (h / 2)
            if u * u + v * v > 1.0:
                continue
            lit = -u - v
            col = tones[5] if lit > 0.9 else tones[4] if lit > 0.2 else tones[3] if lit > -0.6 else tones[2]
            img.putpixel((x + dx, y + dy), col)
    for dx in range(w):
        if img.getpixel((x + dx, y + h))[3] == 0:
            img.putpixel((x + dx, y + h), tones[0])
