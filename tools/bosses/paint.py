"""The bosses' painter (hth-boss-design).

A boss is drawn bigger, darker and busier than a monster, with more colour:

- every material has SEVEN tones (deep, dark, shade, mid, light, high, glint),
  hue-shifted: shadows go cool and violet, lights go warm;
- each part is lit from the upper left as a real form (an ellipsoid, a
  cylinder, a gently curved plate), and casts a short shadow down and to the
  right onto the parts already laid behind it (`ao`), so the masses read
  chunky and stacked, not flat;
- marks are drawn IN the material under them (`tone_line`, `rivet`, `crack`,
  `scratch`, `dent`): a crack on iron is iron's deep tone, a crack on bone
  is bone's, so details never bring stray colours;
- glowing things (eyes, a burning heart, runes) are light sources: their
  colour spills onto everything near them in two hard steps (`glow(...,
  spill=r)`), lighting the face from below the way a fire would;
- every part is edged 1 px in a dark tone of its own material, never black,
  and where a part lies over another the edge is laid there too.

Geometry is given in design units and scaled by `k` about the feet
(ox, oy), as tools/bosses/kit.Scaled did: a boss is designed once in small
numbers and drawn at full size, nothing resampled. Marks stay 1 px.
"""
import math

import numpy as np
from PIL import Image, ImageDraw


# ---------------------------------------------------------------- colour
def H(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3)) + (255,)


def darker(c, k):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k), 255)


WARM = (255, 236, 196, 255)
COOL = (34, 22, 52, 255)
TONES = 7


class Mat:
    """Seven tones, 0 the deepest, 6 the glint, and an outline colour."""

    def __init__(self, tones, out):
        self.r = tones
        self.out = out

    def far(self, k=1):
        """The same material a tone or two darker (the far side, far limbs)."""
        r = [darker(self.r[0], 0.86 ** k)] * k + self.r[:TONES - k]
        return Mat(r, self.out)


def mat(light, mid, dark, out=None, glint=None):
    """Seven hue-shifted tones from three hex colours."""
    L, M, D = H(light), H(mid), H(dark)
    deep = mix(darker(D, 0.62), COOL, 0.3)
    tones = [deep, D, mix(M, D, 0.5), M, mix(L, M, 0.42), L, H(glint) if glint else mix(L, WARM, 0.45)]
    o = H(out) if out else mix(darker(D, 0.42), COOL, 0.35)
    return Mat(tones, coloured_line(o, D))


def _lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


LINE_FLOOR = 30


def coloured_line(o, d):
    """An outline is a dark tone of its own colour, never near-black: below the
    floor it is lifted along the material's dark tone's hue (style guide 5)."""
    lo = _lum(o)
    if lo >= LINE_FLOOR:
        return o
    base = mix(d, COOL, 0.3)
    k = LINE_FLOOR / max(_lum(base), 1.0)
    return tuple(min(255, int(round(v * k))) for v in base[:3]) + (255,)


def _quant(lit):
    return np.select([lit > 1.02, lit > 0.74, lit > 0.46, lit > 0.14, lit > -0.22, lit > -0.58], [6, 5, 4, 3, 2, 1], 0)


# ---------------------------------------------------------------- painter
class Boss:
    def __init__(self, size, foot, k=1.0, ox=None, oy=None):
        self.w = self.h = size
        self.foot = foot
        self.k = k
        self.ox = size / 2 if ox is None else ox
        self.oy = foot if oy is None else oy
        self.rgba = np.zeros((size, size, 4), np.uint8)
        self.tone = np.full((size, size), -1, np.int16)
        self.mid = np.full((size, size), -1, np.int16)      # material index per pixel
        self.mats = []
        self.out = np.zeros((size, size, 4), np.uint8)
        self.lights = []
        self.glows = []
        self.after = []
        self.YY, self.XX = np.mgrid[0:size, 0:size].astype(float) + 0.5
        # A second, coloured light from behind on the right: every edge
        # facing it gets a 1 px rim (set rim = (colour, strength)).
        self.rim = None

    # -------------------------------------------------------------- space
    def P(self, pt):
        return (self.ox + (pt[0] - self.ox) * self.k, self.oy + (pt[1] - self.oy) * self.k)

    def S(self, v):
        return v * self.k

    def _mid(self, m):
        for i, x in enumerate(self.mats):
            if x is m:
                return i
        self.mats.append(m)
        return len(self.mats) - 1

    # -------------------------------------------------------------- laying
    def lay(self, mask, lit, m, sep=True, ao=2, lo=0, hi=6):
        mask = mask & (self.YY <= self.foot + 0.5)
        if not mask.any():
            return mask
        solid = self.tone >= 0
        if ao:
            # A short shadow cast down and right onto what is already there.
            cast = np.zeros_like(mask)
            for s in range(1, ao + 1):
                sh = np.zeros_like(mask)
                sh[s:, s:] = mask[:-s, :-s]
                cast |= sh
                if s == 1:
                    sh2 = np.zeros_like(mask)
                    sh2[s:, :] = mask[:-s, :]
                    cast |= sh2
            cast &= ~mask & solid
            self.tone[cast] = np.maximum(self.tone[cast] - 1, 0)
        if sep:
            ring = np.zeros_like(mask)
            ring[1:, :] |= mask[:-1, :]
            ring[:-1, :] |= mask[1:, :]
            ring[:, 1:] |= mask[:, :-1]
            ring[:, :-1] |= mask[:, 1:]
            ring &= ~mask & solid
            # An edge, drawn in the front part's outline colour.
            self.tone[ring] = -2
            self.out[ring] = m.out
        t = np.clip(_quant(lit), lo, hi)
        self.tone[mask] = t[mask]
        self.mid[mask] = self._mid(m)
        self.out[mask] = m.out
        return mask

    # -------------------------------------------------------------- forms
    def blob(self, cx, cy, rx, ry, m, bias=0.0, gloss=0.3, **kw):
        """A rounded mass. `gloss` is how much it bulges toward you: low
        for plate (lit in broad planes), high for bone and flesh."""
        cx, cy = self.P((cx, cy))
        rx, ry = self.S(rx), self.S(ry)
        dx, dy = (self.XX - cx) / rx, (self.YY - cy) / ry
        d = dx * dx + dy * dy
        nz = np.sqrt(np.clip(1 - d, 0, 1))
        lit = -0.62 * dx - 0.78 * dy + gloss * nz - 0.12 + bias - (0.5 - gloss) * 0.4
        return self.lay(d <= 1.0, lit, m, **kw)

    def tube(self, pts, w0, w1, m, bias=0.0, **kw):
        pts = [self.P(p) for p in pts]
        w0, w1 = self.S(w0), self.S(w1)
        n = max(6, int(sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) * 1.5))
        path = _bezier(pts, n) if len(pts) > 2 else [(pts[0][0] + (pts[1][0] - pts[0][0]) * i / (n - 1),
                                                       pts[0][1] + (pts[1][1] - pts[0][1]) * i / (n - 1)) for i in range(n)]
        best = np.full((self.h, self.w), np.inf)
        ox = np.zeros((self.h, self.w))
        oy = np.zeros_like(ox)
        for i, (px, py) in enumerate(path):
            r = max(0.7, (w0 + (w1 - w0) * i / max(n - 1, 1)) / 2)
            ddx, ddy = (self.XX - px) / r, (self.YY - py) / r
            d = ddx * ddx + ddy * ddy
            b = d < best
            best = np.where(b, d, best)
            ox = np.where(b, ddx, ox)
            oy = np.where(b, ddy, oy)
        nz = np.sqrt(np.clip(1 - best, 0, 1))
        lit = -0.8 * ox - 0.6 * oy + 0.4 * nz - 0.18 + bias
        return self.lay(best <= 1.0, lit, m, **kw)

    def bone(self, pts, widths, m, bias=0.0, **kw):
        mask = None
        for i in range(len(pts) - 1):
            mm = self.tube([pts[i], pts[i + 1]], widths[i], widths[i + 1], m, bias, **kw)
            mask = mm if mask is None else mask | mm
        return mask

    def poly(self, pts, m, bias=0.0, flat=None, curve=1.0, **kw):
        """A plate. `flat` gives every pixel one tone; otherwise it is lit as
        a gentle curve over its own box (`curve` 0 is flat-lit)."""
        pts = [self.P(p) for p in pts]
        mask = self._polym(pts)
        if flat is not None:
            lit = np.full((self.h, self.w), [-0.8, -0.45, -0.15, 0.15, 0.45, 0.72, 1.0][flat])
            return self.lay(mask, lit, m, **kw)
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        rx, ry = max(2.0, (max(xs) - min(xs)) * 0.7 + 1), max(2.0, (max(ys) - min(ys)) * 0.7 + 1)
        dx, dy = (self.XX - cx) / rx, (self.YY - cy) / ry
        nz = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
        lit = (-0.55 * dx - 0.7 * dy) * curve + 0.4 * nz - 0.1 + bias
        return self.lay(mask, lit, m, **kw)

    # -------------------------------------------------------------- angular forms
    # Bosses are built from flat, chiselled faces, not round masses: each
    # face takes ONE tone from the way it faces the light (upper left).
    @staticmethod
    def _face_lit(nx, ny, up=0.0):
        """Lit value of a face whose outward direction on screen is (nx, ny)
        and which tilts toward the viewer by `up` (0 side-on, 1 facing you)."""
        d = math.hypot(nx, ny) or 1.0
        nx, ny = nx / d, ny / d
        return -(nx * 0.62 + ny * 0.78) * (1.0 - 0.5 * up) + 0.25 * up

    def facet(self, pts, m, normal=(0.0, 0.0), up=0.6, bias=0.0, **kw):
        """One flat face, one tone."""
        lit = self._face_lit(normal[0], normal[1], up) + bias
        mask = self._polym([self.P(q) for q in pts])
        return self.lay(mask, np.full((self.h, self.w), lit), m, **kw)

    def chisel(self, centre, outer, m, bias=0.0, up=0.45, ridge=True, **kw):
        """A chiselled mass: the outline `outer` cut into faces that meet at
        `centre` (a ridge or peak), each lit by the way it faces. Seams
        between faces are left as the tone change itself; `ridge` lays the
        glint along the edges that face the light."""
        c = self.P(centre)
        pts = [self.P(q) for q in outer]
        whole = self._polym(pts)
        lit = np.full((self.h, self.w), -9.0)
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            tri = self._polym([c, a, b])
            mx, my = (a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1]
            lit[tri] = self._face_lit(mx, my, up) + bias
        lit[whole & (lit < -8)] = bias
        mask = self.lay(whole, lit, m, **kw)
        if ridge:
            for i in range(n):
                a = pts[i]
                mx, my = a[0] - c[0], a[1] - c[1]
                if self._face_lit(mx, my, up) > 0.2:
                    self.tone_line(self._unP(c), self._unP(a), 5, rel=False)
        return mask

    def plate(self, pts, m, tone=2, bevel=2, band=True, **kw):
        """A flat armour plate: one base tone, the lower part a tone darker,
        a bright bevel along the edges that face the light (upper left) and
        a dark one along those turned away. Reads as forged metal, not as a
        round mass or a rock."""
        mask = self._polym([self.P(q) for q in pts])
        if not mask.any():
            return mask
        t = np.full((self.h, self.w), float(tone))
        if band:
            ys = np.where(mask.any(axis=1))[0]
            y0, y1 = ys.min(), ys.max()
            t[int(y0 + (y1 - y0) * 0.62):, :] -= 1
        def shift(mk, dx, dy):
            o = np.zeros_like(mk)
            ys0, ys1 = max(0, dy), self.h + min(0, dy)
            xs0, xs1 = max(0, dx), self.w + min(0, dx)
            o[ys0:ys1, xs0:xs1] = mk[ys0 - dy:ys1 - dy, xs0 - dx:xs1 - dx]
            return o
        for k in range(1, bevel + 1):
            lit_edge = mask & ~(shift(mask, k, 0) & shift(mask, 0, k))
            dark_edge = mask & ~(shift(mask, -k, 0) & shift(mask, 0, -k))
            t[dark_edge] = np.minimum(t[dark_edge], tone - 1 - (1 if k == 1 else 0))
            t[lit_edge & ~dark_edge] = tone + (3 if k == 1 else 2)
        lit = np.array([-0.8, -0.45, -0.1, 0.3, 0.6, 0.88, 1.2])[np.clip(t, 0, 6).astype(int)]
        return self.lay(mask, lit, m, **kw)

    def _unP(self, pt):
        return (self.ox + (pt[0] - self.ox) / self.k, self.oy + (pt[1] - self.oy) / self.k)

    def slab(self, a, b, w0, w1, m, bias=0.0, up=0.5, **kw):
        """A limb plate from a to b, w0 wide at a and w1 at b: two long faces
        either side of a central ridge, the one toward the light brighter,
        and squared ends (no rounding)."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        a1 = (a[0] + nx * w0 / 2, a[1] + ny * w0 / 2)
        a2 = (a[0] - nx * w0 / 2, a[1] - ny * w0 / 2)
        b1 = (b[0] + nx * w1 / 2, b[1] + ny * w1 / 2)
        b2 = (b[0] - nx * w1 / 2, b[1] - ny * w1 / 2)
        # Bevel the corners a little so ends read as cut plate.
        cut0, cut1 = min(w0 * 0.22, L * 0.2), min(w1 * 0.22, L * 0.2)
        ux, uy = dx / L, dy / L
        outer = [(a1[0] + ux * cut0, a1[1] + uy * cut0), (b1[0] - ux * cut1, b1[1] - uy * cut1), (b[0] + ux * cut1 * 0.6, b[1] + uy * cut1 * 0.6),
                 (b2[0] - ux * cut1, b2[1] - uy * cut1), (a2[0] + ux * cut0, a2[1] + uy * cut0), (a[0] - ux * cut0 * 0.6, a[1] - uy * cut0 * 0.6)]
        whole = self._polym([self.P(q) for q in outer])
        side1 = self._polym([self.P(q) for q in (outer[0], outer[1], outer[2], b, a, outer[5])])
        l1 = self._face_lit(nx, ny, up) + bias
        l2 = self._face_lit(-nx, -ny, up) + bias
        lit = np.where(side1, l1, l2)
        return self.lay(whole, lit, m, **kw)

    def _polym(self, pts):
        img = Image.new("L", (self.w, self.h), 0)
        ImageDraw.Draw(img).polygon([(float(x), float(y)) for x, y in pts], fill=255)
        return np.array(img) > 0

    # -------------------------------------------------------------- marks
    def _at(self, x, y):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < self.w and 0 <= y < self.h and self.tone[y, x] >= 0:
            return x, y
        return None

    def tone_px(self, pt, t, scaled=True, rel=False):
        x, y = self.P(pt) if scaled else pt
        at = self._at(x, y)
        if at:
            x, y = at
            self.tone[y, x] = max(0, min(6, self.tone[y, x] + t)) if rel else t

    def tone_line(self, a, b, t, rel=False):
        a, b = self.P(a), self.P(b)
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
        for i in range(n + 1):
            f = i / max(n, 1)
            self.tone_px((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), t, scaled=False, rel=rel)

    def tone_path(self, pts, t, rel=False):
        for a, b in zip(pts, pts[1:]):
            self.tone_line(a, b, t, rel)

    def rivet(self, pt):
        """A round rivet head: a glint on its lit side, a shadow under it."""
        x, y = self.P(pt)
        self.tone_px((x, y), 5, scaled=False)
        self.tone_px((x - 1, y), 6, scaled=False)
        self.tone_px((x, y + 1), 1, scaled=False)
        self.tone_px((x + 1, y + 1), 0, scaled=False)

    def crack(self, pts):
        """A crack: a dark line with a lit lip just under it."""
        self.tone_path(pts, 0)
        self.tone_path([(x + 0.0, y + 1.0 / self.k) for x, y in pts], 4)
        self.tone_path(pts, 0)

    def scratch(self, a, b):
        """A bright gouge with its shadow under it."""
        self.tone_line((a[0], a[1] + 1.0 / self.k), (b[0], b[1] + 1.0 / self.k), 1)
        self.tone_line(a, b, 6)

    def dent(self, pt, r=2.0):
        """A dent: dark on its upper-left wall, lit on the lower right."""
        x, y = self.P(pt)
        rr = self.S(r)
        for yy in range(int(y - rr), int(y + rr) + 1):
            for xx in range(int(x - rr), int(x + rr) + 1):
                d = (xx - x) ** 2 + (yy - y) ** 2
                if d <= rr * rr:
                    up = (xx - x) + (yy - y) < 0
                    self.tone_px((xx, yy), -2 if up else 1, scaled=False, rel=True)

    def recolour(self, mask, m, keep_tone=True, shift=0):
        """Pixels in `mask` that are already painted change material (rust on
        iron, blood on steel), keeping their light."""
        mask = mask & (self.tone >= 0)
        if shift:
            self.tone[mask] = np.clip(self.tone[mask] + shift, 0, 6)
        self.mid[mask] = self._mid(m)

    def stain(self, cx, cy, rx, ry, m, seed=0, ragged=0.35, shift=0):
        """A ragged patch of another material laid into what is there
        (rust, soot, dried blood)."""
        cx, cy = self.P((cx, cy))
        rx, ry = self.S(rx), self.S(ry)
        ang = np.arctan2(self.YY - cy, self.XX - cx)
        wob = 1 + ragged * (np.sin(ang * 3 + seed) * 0.6 + np.sin(ang * 7 + seed * 2.3) * 0.4)
        d = ((self.XX - cx) / rx) ** 2 + ((self.YY - cy) / ry) ** 2
        self.recolour(d <= wob * wob, m, shift=shift)

    def streak(self, top, length, m, width=1):
        """A run of rust or blood down from a point."""
        x, y = self.P(top)
        L = self.S(length)
        mask = np.zeros((self.h, self.w), bool)
        for i in range(int(L)):
            wob = int(round(math.sin(i * 0.5 + x) * 0.6))
            for j in range(width if i < L * 0.7 else 1):
                xx, yy = int(x) + j + wob, int(y) + i
                if 0 <= xx < self.w and 0 <= yy < self.h:
                    mask[yy, xx] = True
        self.recolour(mask, m)

    def ember(self, pts, hot, dim):
        """A crack in armour with fire showing through it: a dark split with
        glowing pixels in its middle stretch."""
        self.tone_path(pts, 0)
        seg = []
        for a, b in zip(pts, pts[1:]):
            A, Bp = self.P(a), self.P(b)
            n = int(max(abs(Bp[0] - A[0]), abs(Bp[1] - A[1]))) + 1
            for i in range(n):
                f = i / n
                seg.append((A[0] + (Bp[0] - A[0]) * f, A[1] + (Bp[1] - A[1]) * f))
        L = len(seg)
        for i, (x, y) in enumerate(seg):
            at = self._at(x, y)
            if at is None or L < 3:
                continue
            f = i / (L - 1)
            if 0.15 < f < 0.85:
                self.after.append((at[0], at[1], hot if 0.35 < f < 0.65 else dim))

    def px(self, pt, colour, scaled=True):
        """A raw pixel laid after the outline (sparks, motes)."""
        x, y = self.P(pt) if scaled else pt
        self.after.append((int(math.floor(x)), int(math.floor(y)), colour))

    def glow(self, pt, colour, spill=0.0, strength=0.5):
        """A glowing pixel; with `spill` (design units) it lights what is
        near it, in two hard steps."""
        x, y = self.P(pt)
        self.glows.append((int(math.floor(x)), int(math.floor(y)), colour))
        if spill:
            self.lights.append((x, y, self.S(spill), colour, strength))

    def shadow(self, cx, half, ry=4.0, alpha=80):
        """The flat shadow on the ground under the boss."""
        cx = self.P((cx, 0))[0]
        half, ry = self.S(half), self.S(ry)
        cy = self.foot
        d = ((self.XX - cx) / half) ** 2 + ((self.YY - cy) / ry) ** 2
        self.shadow_mask = (d <= 1.0, alpha)
        d2 = ((self.XX - cx - 1) / (half * 0.62)) ** 2 + ((self.YY - cy) / max(1.5, ry * 0.5)) ** 2
        self.shadow_core = (d2 <= 1.0, min(160, alpha + 50))

    # -------------------------------------------------------------- done
    def finish(self):
        h, w = self.h, self.w
        rgba = np.zeros((h, w, 4), np.uint8)
        for i, m in enumerate(self.mats):
            sel = self.mid == i
            for t in range(TONES):
                rgba[sel & (self.tone == t)] = m.r[t]
        edge = self.tone == -2
        rgba[edge] = self.out[edge]
        solid = (self.tone >= 0) | edge
        # Light from glowing things: the faces near a glow step up a tone
        # in their own material and take some of its colour. The reach is
        # ragged (never a clean circle) and fades in two steps.
        if self.lights:
            tint = np.zeros((h, w, 3))
            amt = np.zeros((h, w))
            for x, y, r, col, s in self.lights:
                ang = np.arctan2(self.YY - y, self.XX - x)
                rr = r * (1 + 0.18 * np.sin(ang * 5 + x) + 0.12 * np.sin(ang * 9 + y))
                d = np.hypot(self.XX - x, self.YY - y)
                k = np.where(d <= rr * 0.45, s, np.where(d <= rr, s * 0.45, 0.0))
                better = k > amt
                amt = np.where(better, k, amt)
                tint[better] = np.array(col[:3], float)
            lit = solid & (amt > 0) & (self.tone >= 0)
            up = lit & (amt >= 0.3)
            for i, m in enumerate(self.mats):
                sel = up & (self.mid == i)
                t2 = np.clip(self.tone[sel] + 1, 0, 6)
                rgba[sel] = np.array([m.r[t] for t in t2]) if sel.any() else rgba[sel]
            base = rgba[..., :3].astype(float)
            a = (amt[lit] * 0.7)[:, None]
            rgba[..., :3][lit] = np.clip(base[lit] * (1 - a) + tint[lit] * a * 0.85 + base[lit] * a * 0.3, 0, 255).astype(np.uint8)
        if self.rim:
            col, st = self.rim
            edge_r = solid.copy()
            edge_r[:, :-1] &= ~solid[:, 1:]
            edge_r[:, -1] = False
            edge_r &= self.tone >= 2
            base = rgba[..., :3].astype(float)
            rgba[..., :3][edge_r] = np.clip(base[edge_r] + (np.array(col[:3]) - base[edge_r]) * st, 0, 255).astype(np.uint8)
        # One pixel round the silhouette in the material's outline colour.
        ring_col = np.zeros_like(rgba)
        ring = np.zeros((h, w), bool)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            src = np.zeros((h, w), bool)
            src_col = np.zeros_like(rgba)
            ys = slice(max(0, -dy), h - max(0, dy))
            yd = slice(max(0, dy), h - max(0, -dy))
            xs = slice(max(0, -dx), w - max(0, dx))
            xd = slice(max(0, dx), w - max(0, -dx))
            src[yd, xd] = solid[ys, xs]
            src_col[yd, xd] = self.out[ys, xs]
            new = src & ~solid & ~ring
            ring_col[new] = src_col[new]
            ring |= new
        rgba[ring] = ring_col[ring]
        rgba[ring, 3] = 255
        # The deepest tones never sit against the outline: there they would
        # be darker than the line and the line would read as a pale halo.
        line = (rgba[..., :3].astype(float) @ np.array([0.299, 0.587, 0.114])) * (ring | edge)
        nl = np.zeros((h, w))
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sh = np.zeros((h, w))
            ys = slice(max(0, -dy), h - max(0, dy))
            yd = slice(max(0, dy), h - max(0, -dy))
            xs = slice(max(0, -dx), w - max(0, dx))
            xd = slice(max(0, dx), w - max(0, -dx))
            sh[yd, xd] = line[ys, xs]
            nl = np.maximum(nl, sh)
        lum_px = rgba[..., :3].astype(float) @ np.array([0.299, 0.587, 0.114])
        dark = (self.tone >= 0) & (nl > 0) & (lum_px * 0.92 + 4 < nl)
        for y, x in zip(*np.nonzero(dark)):
            m = self.mats[self.mid[y, x]]
            for t in range(TONES):
                if _lum(m.r[t]) * 0.92 + 4 >= nl[y, x]:
                    rgba[y, x, :3] = m.r[t][:3]
                    break
        rgba[solid, 3] = 255
        # The ground shadow under everything.
        sm = getattr(self, "shadow_mask", None)
        if sm is not None:
            for mask, a in (sm, self.shadow_core):
                free = mask & (rgba[..., 3] < a)
                rgba[free] = (0, 0, 0, a)
        for x, y, c in self.glows + self.after:
            if 0 <= x < w and 0 <= y < h:
                rgba[y, x] = c
        return Image.fromarray(rgba, "RGBA")


def _bezier(pts, n):
    out = []
    for i in range(n):
        t = i / (n - 1)
        p = list(pts)
        while len(p) > 1:
            p = [(p[j][0] + (p[j + 1][0] - p[j][0]) * t, p[j][1] + (p[j + 1][1] - p[j][1]) * t) for j in range(len(p) - 1)]
        out.append(p[0])
    return out
