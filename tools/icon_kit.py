"""A small pixel-art kit for 32x32 item icons.

Shapes are rasterised straight onto the 32x32 grid (no drawing at a larger
size and shrinking, no rotating finished pictures), each pixel decided once.
Every shape is a "part": it is shaded from a five-tone ramp with light from
the upper left (a highlight on edges that face the light, a deep tone on
edges that face away), and where one part meets another below or to the
right a seam in the darker part's deep tone keeps them apart. A 1 px
outline goes round the whole, coloured: each outline pixel is a darkened
deep tone of the part it edges (docs/STYLE_GUIDE.md, section 5), never
black. Then the picture's colours are merged down to the item budget.

Weapons and tools lie on the diagonal from the lower left (the grip) to the
upper right (the tip). For those, a shape is given in (k, m): k = x - y runs
along the diagonal and m = x + y across it, so a blade is simply the pixels
with k in a range and m near the middle line, a true pixel staircase of
even width.
"""
import colorsys
import math
import random

from PIL import Image, ImageDraw

SIZE = 32
OUTLINE = (26, 20, 32)
# One dark coloured outline all round reads cleaner at 32 px than a lit
# upper-left edge in the material's deep tone (tried, too rough).
LIT_OUTLINE = False
BUDGET = 16  # opaque colours in one item picture (docs/STYLE_GUIDE.md, section 6)
MID = 31  # the diagonal x + y = 31 runs from the lower left to the upper right


def hex_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def _old_ramp(base, spread=1.0, floor=True):
    """Five tones from one colour: highlight, light, base, shade, deep. The
    light ones lean warm and the dark ones cool, as pixel artists shade."""
    r, g, b = [c / 255.0 for c in (hex_rgb(base) if isinstance(base, str) else base)]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)

    def shift(dv, ds, dh):
        hh = (h + dh) % 1.0
        # A dark colour's shade tones keep some of its own value instead of
        # falling to black.
        vv = max(v + dv, v * 0.38) if dv < 0 and floor else v + dv
        return tuple(int(round(c * 255)) for c in colorsys.hsv_to_rgb(hh, min(max(s + ds, 0.0), 1.0), min(max(vv, 0.0), 1.0)))

    warm = 0.03 if 0.15 < h < 0.65 else -0.02
    cool = -warm
    return [
        shift(0.28 * spread, -0.22 * spread, warm),
        shift(0.13 * spread, -0.1 * spread, warm * 0.5),
        shift(0.0, 0.0, 0.0),
        shift(-0.18 * spread, 0.08 * spread, cool * 0.6),
        shift(-0.34 * spread, 0.12 * spread, cool),
    ]


def ramp(base, spread=0.92, floor=True):
    """Five tones from one colour: highlight, light, base, shade, deep.
    Lights lean toward warm yellow and grow paler; shadows lean toward cool
    blue-violet and grow richer, as in the reference pack's painted light."""
    r, g, b = [c / 255.0 for c in (hex_rgb(base) if isinstance(base, str) else base)]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)

    def toward(target, amount):
        d = ((target - h + 0.5) % 1.0) - 0.5
        return (h + d * amount * min(s * 2.5, 1.0)) % 1.0

    def tone(dv, ds, hh):
        vv = v + dv
        if dv < 0 and floor:
            vv = max(vv, v * 0.36)
        ss = min(max(s + ds, 0.0), 1.0)
        out = tuple(int(round(c * 255)) for c in colorsys.hsv_to_rgb(hh, ss, min(max(vv, 0.0), 1.0)))
        # shadow tones never sink to near-black: the outline must stay
        # darker than them
        while dv < 0 and floor and _lum(out) < 32 and vv < 1.0:
            vv += 0.02
            out = tuple(int(round(c * 255)) for c in colorsys.hsv_to_rgb(hh, ss, min(vv, 1.0)))
        return out

    k = spread
    return [
        tone(0.32 * k, -0.24 * k, toward(0.14, 0.22)),
        tone(0.15 * k, -0.1 * k, toward(0.14, 0.1)),
        tone(0.0, 0.0, h),
        tone(-0.2 * k, 0.1 * k, toward(0.7, 0.1)),
        tone(-0.38 * k, 0.16 * k, toward(0.7, 0.2)),
    ]


def _volume(pixels, x0, x1, y0, y1):
    """Tones for a part lit as a rounded form from the upper left, in a few
    clean clusters: a light side, the base, a shadow side, one small
    highlight spot and a deep core only where the form turns fully away.
    Each pixel's height rises with its distance from the part's edge (a
    dome that flattens a few pixels in); lone pixels take the tone round
    them, so the shading reads as shapes, not noise. None for thin parts."""
    from collections import deque, Counter
    dist = {}
    q = deque()
    for (x, y) in pixels:
        if any((x + dx, y + dy) not in pixels for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            dist[(x, y)] = 1
            q.append((x, y))
    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n in pixels and n not in dist:
                dist[n] = dist[(x, y)] + 1
                q.append(n)
    dmax = max(dist.values())
    if dmax < 2:
        return None
    r = min(dmax, 6) + 1.0

    def h(p):
        return math.sqrt(min(dist.get(p, 0) / r, 1.0))
    w, ht = max(x1 - x0, 1), max(y1 - y0, 1)
    lx, ly, lz = -0.6, -0.6, 0.53
    light = {}
    for (x, y) in pixels:
        # slope over two pixels each way: smoother than one
        nx = (h((x - 1, y)) + h((x - 2, y)) - h((x + 1, y)) - h((x + 2, y))) * 0.8
        ny = (h((x, y - 1)) + h((x, y - 2)) - h((x, y + 1)) - h((x, y + 2))) * 0.8
        k = math.sqrt(nx * nx + ny * ny + 1.0)
        i = (nx * lx + ny * ly + lz) / k
        i -= 0.2 * ((x - x0) / w + (y - y0) / ht - 1.0)
        light[(x, y)] = i
    # mostly light, base and shade; the deep tone only along the edge that
    # turns fully away from the light
    out = {p: (1 if i > 0.6 else 2 if i > 0.3 else 3 if (i > 0.05 or dist[p] > 1) else 4) for p, i in light.items()}
    # lone pixels and one-pixel slivers take the tone most of their
    # neighbours have
    for _ in range(2):
        changed = {}
        for (x, y), t in out.items():
            ns = [out[n] for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if n in out]
            if len(ns) >= 3 and ns.count(t) <= 1:
                changed[(x, y)] = Counter(ns).most_common(1)[0][0]
        out.update(changed)
    # one small highlight where the light falls fullest, away from the edge
    inner = sorted((p for p in out if dist[p] >= 2 and out[p] == 1), key=lambda p: -light[p])
    spot = max(1, min(4, len(pixels) // 40))
    for p in inner[:spot]:
        out[p] = 0
    return out


def legacy_ramp(base, spread=1.0):
    """The ramp as it was before the item pass (dark tones may reach
    black): the interface's touch icons keep it until the interface is
    redone."""
    return _old_ramp(base, spread, floor=False)


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


class Icon:
    def __init__(self, size=SIZE):
        # 32 for the item pictures; 16 for the hand-drawn small versions.
        self.size = size
        self.colour = {}
        self.part = {}
        self.parts = 0
        self.no_outline = set()
        self.tones = {}
        # Round forms lit from the upper left (see _volume); False keeps the
        # old flat diagonal gradient (the touch icons).
        self.volume = True

    # --- placing shaded parts

    def _mask(self, draw_fn):
        n = self.size
        mask = Image.new("L", (n, n), 0)
        draw_fn(ImageDraw.Draw(mask))
        return {(x, y) for y in range(n) for x in range(n) if mask.getpixel((x, y))}

    def shade(self, pixels, tones, flat=False, gradient=1.0, rim=True, under=False):
        """Paints a part. `tones` is a ramp of five. `under` places it behind
        what is already there."""
        pixels = {p for p in pixels if 0 <= p[0] < self.size and 0 <= p[1] < self.size}
        if not pixels:
            return set()
        self.parts += 1
        pid = self.parts
        self.tones[pid] = [tuple(t) for t in tones]
        xs = [p[0] for p in pixels]
        ys = [p[1] for p in pixels]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        w, h = max(x1 - x0, 1), max(y1 - y0, 1)
        volume = None
        if not flat and gradient == 1.0 and self.volume:
            volume = _volume(pixels, x0, x1, y0, y1)
        for (x, y) in pixels:
            if under and (x, y) in self.colour:
                continue
            if volume is not None and (x, y) in volume:
                tone = volume[(x, y)]
                if not rim and tone in (0, 4):
                    tone = 1 if tone == 0 else 3
            elif flat:
                tone = 2
            else:
                t = gradient * (0.55 * (x - x0) / w + 0.45 * (y - y0) / h) + (1 - gradient) * 0.5
                tone = 1 if t < 0.3 else 2 if t < 0.66 else 3
            if rim:
                if (x - 1, y) not in pixels or (x, y - 1) not in pixels:
                    tone = 0 if tone <= 1 else 1
                elif (x + 1, y) not in pixels or (x, y + 1) not in pixels:
                    tone = 4 if tone >= 2 else 3
            self.colour[(x, y)] = tones[tone]
            self.part[(x, y)] = pid
        return pixels

    def poly(self, points, tones, **kw):
        return self.shade(self._mask(lambda d: d.polygon(points, fill=255, outline=255)), tones, **kw)

    def ellipse(self, box, tones, **kw):
        return self.shade(self._mask(lambda d: d.ellipse(box, fill=255)), tones, **kw)

    def rect(self, box, tones, **kw):
        return self.shade(self._mask(lambda d: d.rectangle(box, fill=255)), tones, **kw)

    def line(self, points, width, tones, **kw):
        return self.shade(self._mask(lambda d: d.line(points, fill=255, width=width)), tones, **kw)

    def ring(self, box, width, tones, **kw):
        return self.shade(self._mask(lambda d: d.ellipse(box, outline=255, width=width)), tones, **kw)

    def km(self, test, tones, **kw):
        """A part given in diagonal coordinates: test(k, d) where k = x - y
        runs along the weapon and d = x + y - MID is the distance across it
        (negative toward the upper left)."""
        return self.shade({(x, y) for y in range(SIZE) for x in range(SIZE) if test(x - y, x + y - MID)}, tones, **kw)

    # --- single pixels and touches

    def put(self, x, y, colour, part=True):
        if 0 <= x < self.size and 0 <= y < self.size:
            self.colour[(x, y)] = colour if isinstance(colour, tuple) else hex_rgb(colour)
            if part and (x, y) not in self.part:
                self.parts += 1
                self.part[(x, y)] = self.parts

    def dots(self, points, colour):
        for x, y in points:
            if (x, y) in self.colour:
                self.colour[(x, y)] = colour if isinstance(colour, tuple) else hex_rgb(colour)

    def scatter(self, pixels, colour, chance, seed):
        r = random.Random(seed)
        for p in sorted(pixels):
            if r.random() < chance and p in self.colour:
                self.colour[p] = colour if isinstance(colour, tuple) else hex_rgb(colour)

    def sparkle(self, x, y, colour=(255, 255, 255)):
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            self.put(x + dx, y + dy, colour if (dx, dy) == (0, 0) else mix(colour, (255, 240, 200), 0.3), part=False)
            self.no_outline.add((x + dx, y + dy))

    # --- finishing

    def deep(self, x, y, colour):
        """The deep tone of the part at x, y (its ramp's darkest), or a
        darkened copy of a loose pixel's own colour."""
        tones = self.tones.get(self.part.get((x, y)))
        if tones:
            return tones[4]
        return tuple(int(c * 0.62) for c in colour)

    def lit_edge(self, x, y, colour):
        """The outline on the side facing the light: the material's deep
        tone, or its shade tone where the deep one is nearly black."""
        tones = self.tones.get(self.part.get((x, y)))
        if not tones:
            return edge_tone(colour)
        return tones[4] if _lum(tones[4]) >= 30 else tones[3] if _lum(tones[3]) >= 30 else edge_tone(tones[2])

    def base(self, x, y, colour):
        tones = self.tones.get(self.part.get((x, y)))
        return tones[2] if tones else colour

    def _room(self):
        """Leaves room for the outline: a picture that touches a side of
        the frame moves one pixel away from it when the other side has
        room, and a picture one pixel too wide or tall loses one repeated
        middle column or row (never resampled)."""
        n = self.size
        for axis in (0, 1):
            vals = [p[axis] for p in self.colour]
            lo, hi = min(vals), max(vals)
            if hi - lo + 1 > n - 2:
                self._drop(axis, lo, hi)
                vals = [p[axis] for p in self.colour]
                lo, hi = min(vals), max(vals)
            shift = 0
            if lo == 0 and hi < n - 2:
                shift = 1
            elif hi == n - 1 and lo > 1 and axis == 0:
                shift = -1
            if shift:
                self._move(axis, shift)

    def _move(self, axis, d):
        f = (lambda p: (p[0] + d, p[1])) if axis == 0 else (lambda p: (p[0], p[1] + d))
        self.colour = {f(p): c for p, c in self.colour.items()}
        self.part = {f(p): c for p, c in self.part.items()}
        self.no_outline = {f(p) for p in self.no_outline}

    def _drop(self, axis, lo, hi):
        """Removes the middle column (axis 0) or row (axis 1) that is most
        like its neighbour, closing the gap toward the centre."""
        mid = (lo + hi) / 2.0

        def line(i):
            return [self.colour.get((i, j) if axis == 0 else (j, i)) for j in range(self.size)]
        best = None
        for i in range(lo + 3, hi - 2):
            a, b = line(i), line(i + 1)
            same = sum(1 for u, v in zip(a, b) if u == v)
            score = (same, -abs(i - mid))
            if best is None or score > best[0]:
                best = (score, i)
        if best is None:
            return
        cut = best[1]
        while True:
            vals = [p[axis] for p in self.colour]
            if max(vals) - min(vals) + 1 <= self.size - 2:
                break
            def f(p):
                v = p[axis]
                if v < cut:
                    return p
                return (p[0] - 1, p[1]) if axis == 0 else (p[0], p[1] - 1)
            for name in ("colour", "part"):
                m = getattr(self, name)
                setattr(self, name, {f(p): c for p, c in m.items() if p[axis] != cut})
            self.no_outline = {f(p) for p in self.no_outline if p[axis] != cut}

    def image(self, seams=True, legacy=False, budget=None):
        """The finished picture. `legacy` keeps the old near-black outline
        and seams (the interface's touch icons, until the interface is
        redone)."""
        n = self.size
        if budget is None:
            budget = BUDGET if n >= 32 else 10
        img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        if not legacy:
            self._room()
        colours = dict(self.colour)
        if seams:
            for (x, y), pid in self.part.items():
                below = self.part.get((x, y + 1))
                right = self.part.get((x + 1, y))
                other = None
                if below is not None and below > pid and (x, y + 1) in colours:
                    other = (x, y + 1)
                elif right is not None and right > pid and (x + 1, y) in colours:
                    other = (x + 1, y)
                if other is None:
                    continue
                if legacy:
                    colours[(x, y)] = mix(colours[(x, y)], (20, 14, 30), 0.38)
                else:
                    # The darker material's deep tone, a step darker than
                    # this pixel so the seam always reads.
                    a, b = self.deep(x, y, colours[(x, y)]), self.deep(*other, colours[other])
                    seam = min(a, b, key=_lum)
                    if _lum(seam) >= _lum(colours[(x, y)]) - 12:
                        seam = edge_tone(seam)
                    colours[(x, y)] = seam
        filled = set(colours)
        edge = {}
        for y in range(n):
            for x in range(n):
                if (x, y) in filled:
                    continue
                touching = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                            if (x + dx, y + dy) in filled and (x + dx, y + dy) not in self.no_outline]
                if not touching:
                    continue
                if legacy:
                    edge[(x, y)] = OUTLINE
                else:
                    # Grouped round overlapping parts: the darkest of the
                    # neighbours' outlines wins.
                    # The side facing the light (the shape lies to the right
                    # of or below this pixel) is edged in the material's own
                    # deep tone; the shadow side keeps the dark edge.
                    lit = LIT_OUTLINE and all(p[0] > x or p[1] > y for p in touching)
                    if lit:
                        out = min((self.lit_edge(*p, colours[p]) for p in touching), key=_lum)
                    else:
                        out = min((edge_tone(self.base(*p, colours[p])) for p in touching), key=_lum)
                    # Always darker than what it edges (a dark grip, a
                    # seam): near-black only round near-black material.
                    darkest = min(_lum(colours[p]) for p in touching)
                    target = max(darkest * 0.82, 27.0)
                    if _lum(out) > target:
                        k = target / max(_lum(out), 1)
                        out = tuple(int(round(c * k)) for c in out)
                    edge[(x, y)] = out
        colours.update(edge)
        if not legacy:
            colours = limit(colours, budget, keep=set(edge))
        for (x, y), c in colours.items():
            img.putpixel((x, y), tuple(c) + (255,))
        return img



def _lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def edge_tone(colour):
    """An outline from a part's base colour: about half its value, a little
    more saturated and cooler, so it stays the material's own hue (wood
    edges in dark brown, steel in slate) and is never black."""
    r, g, b = [c / 255.0 for c in colour]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    v = min(max(v * 0.48, 0.17), 0.4)
    s = min(s * 1.15 + 0.12, 0.8)
    h = (h + (0.02 if 0.15 < h < 0.65 else -0.015)) % 1.0
    out = tuple(int(round(c * 255)) for c in colorsys.hsv_to_rgb(h, s, v))
    while _lum(out) < 27:
        out = tuple(min(255, c + 3) for c in out)
    return out


def _dist(a, b):
    dr, dg, db = a[0] - b[0], a[1] - b[1], a[2] - b[2]
    return 2 * dr * dr + 4 * dg * dg + 3 * db * db


def limit(colours, budget, keep=()):
    """Merges the picture's closest colours until at most `budget` remain:
    the rarer of the two closest becomes the commoner. Outline colours only
    merge with other outline colours, so no edge turns into a face."""
    from collections import Counter
    count = Counter(colours.values())
    edge_set = {colours[p] for p in keep}
    face_set = {colours[p] for p in colours if p not in keep}
    mapping = {}
    live = set(count)
    while len(live) > budget:
        best = None
        cols = sorted(live)
        for i, a in enumerate(cols):
            for b in cols[i + 1:]:
                # an outline colour that is also a face colour may merge either way
                if (a in edge_set and a not in face_set) != (b in edge_set and b not in face_set):
                    continue
                d = _dist(a, b)
                if best is None or d < best[0]:
                    best = (d, a, b)
        if best is None:
            break
        _, a, b = best
        keep_c, drop = (a, b) if count[a] >= count[b] else (b, a)
        count[keep_c] += count.pop(drop)
        live.discard(drop)
        mapping[drop] = keep_c
        edge_set |= {keep_c} if drop in edge_set else set()
        face_set |= {keep_c} if drop in face_set else set()
        for k, v in list(mapping.items()):
            if v == drop:
                mapping[k] = keep_c
    return {p: mapping.get(c, c) for p, c in colours.items()}


# --- diagonal weapon pieces (k along the weapon, d across it)

def across(icon, pixels, tones, centre=lambda k: 0.0):
    """Re-shades a diagonal part across its width: the upper-left edge
    catches the light, the lower-right edge falls into shade."""
    if not pixels:
        return
    width = {}
    for (x, y) in pixels:
        k = x - y
        d = x + y - MID - centre(k)
        width[k] = max(width.get(k, 0.0), abs(d))
    for (x, y) in pixels:
        k = x - y
        d = x + y - MID - centre(k)
        w = max(width[k], 0.5)
        share = d / w
        if (x - 1, y) not in pixels or (x, y - 1) not in pixels:
            tone = 0
        elif (x + 1, y) not in pixels or (x, y + 1) not in pixels:
            tone = 4
        elif share < -0.34:
            tone = 1
        elif share < 0.34:
            tone = 2
        else:
            tone = 3
        icon.colour[(x, y)] = tones[tone]

def blade(icon, tones, k0, k1, half, tip=4, curve=0.0, fuller=None, edge=None, taper=0.0):
    """A straight (or gently curved) blade from k0 to the point at k1."""
    def test(k, d):
        if k < k0 or k > k1:
            return False
        bend = curve * ((k - k0) / max(k1 - k0, 1)) ** 2 * 6.0
        width = half - taper * (k - k0) / max(k1 - k0, 1)
        if k > k1 - tip:
            width = width * (k1 - k) / tip
        return abs(d + bend) <= max(width, 0.0) + 0.01
    pixels = icon.km(test, tones)
    across(icon, pixels, tones, lambda k: -curve * ((k - k0) / max(k1 - k0, 1)) ** 2 * 6.0)
    if fuller is not None:
        for (x, y) in pixels:
            k, d = x - y, x + y - MID
            if fuller[0] <= k <= fuller[1] and abs(d + curve * ((k - k0) / max(k1 - k0, 1)) ** 2 * 6.0) < 0.6:
                icon.colour[(x, y)] = fuller[2]
    if edge is not None:
        for (x, y) in pixels:
            if (x - 1, y) not in pixels or (x, y - 1) not in pixels:
                icon.colour[(x, y)] = edge
    return pixels


def grip(icon, tones, k0, k1, half=1, wrap=None):
    pixels = icon.km(lambda k, d: k0 <= k <= k1 and abs(d) <= half, tones)
    across(icon, pixels, tones)
    if wrap is not None:
        for (x, y) in pixels:
            if (x - y) % 4 in (0, 1) and abs(x + y - MID) <= half:
                icon.colour[(x, y)] = wrap
    return pixels


def guard(icon, tones, k, length, thick=1, curl=0):
    """A crossguard across the weapon at k: `length` each side, curling
    toward the blade at its ends by `curl`."""
    def test(kk, d):
        bend = curl * (abs(d) / max(length, 1)) ** 2
        return abs(kk - k - bend) <= thick and abs(d) <= length
    return icon.km(test, tones, gradient=0.6)


def pommel(icon, tones, k, size=1.6):
    return icon.km(lambda kk, d: (kk - k) ** 2 * 0.5 + d * d * 0.5 <= size * size, tones)


def gem_dot(icon, k, colour, size=1):
    for (x, y) in [(x, y) for y in range(SIZE) for x in range(SIZE) if abs((x - y) - k) <= size and abs(x + y - MID) <= size - 1]:
        icon.put(x, y, colour)


def at(k, d):
    """The pixel at k along the diagonal and d across it, or None where no
    pixel centre falls (k + d + MID odd)."""
    if (k + d + MID) % 2:
        return None
    x = (k + d + MID) // 2
    return (x, x - k)


def near(k, d):
    """The pixel nearest k, d on the diagonal grid (always one)."""
    return at(k, d) or at(k, d + 1)
