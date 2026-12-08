"""Hand-placed painting for item icons: every area of light and shadow is
chosen by the drawing itself, not by the kit's automatic shading.

A drawing is built from parts. `part()` registers a set of pixels as one
material (its outline and seams come from that material's ramp, see
icon_kit.py) and colours each pixel from a function or a fixed colour.

Weapons and tools lie on the diagonal from the grip at the lower left to
the tip at the upper right. `run()` lays a straight piece along it as rows
of the same short run of pixels, each row shifted one pixel: the clean
45-degree staircase pixel artists draw by hand. The colour of each pixel
in a run comes from its place across the piece (`across()`): lit plane,
bright ridge, shaded plane, dark edge.
"""
import math

from PIL import Image, ImageDraw

from icon_kit import ramp, hex_rgb

N = 32
AXIS = 31  # the diagonal x + y = 31, grip at the lower left, tip upper right


def H(c):
    return hex_rgb(c) if isinstance(c, str) else tuple(c)


def part(icon, pixels, base, tone):
    """Registers `pixels` as one material part painted with `tone`: a hex
    colour, a dict of pixel -> colour, or a function (x, y) -> colour."""
    pixels = {p for p in pixels if 0 <= p[0] < icon.size and 0 <= p[1] < icon.size}
    if not pixels:
        return pixels
    icon.shade(pixels, ramp(base), flat=True, rim=False)
    for p in pixels:
        c = tone if isinstance(tone, str) or isinstance(tone, tuple) else tone[p] if isinstance(tone, dict) else tone(*p)
        icon.colour[p] = H(c)
    return pixels


def paint(icon, pixels, tone):
    """Recolours pixels already drawn (detail on a part), keeping its part."""
    for p in pixels:
        if p in icon.colour:
            c = tone if isinstance(tone, (str, tuple)) else tone[p] if isinstance(tone, dict) else tone(*p)
            icon.colour[p] = H(c)


def rows(icon, base, spec, legend):
    """Pixels written as rows, spec {y: (x0, "chars")}, '.' empty; legend
    maps each char to a colour. One part."""
    pix = {}
    for y, (x0, s) in spec.items():
        for i, ch in enumerate(s):
            if ch != ".":
                pix[(x0 + i, y)] = legend[ch]
    return part(icon, set(pix), base, pix)


def ell(cx, cy, rx, ry):
    return {(x, y) for y in range(N) for x in range(N) if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0}


def poly(points):
    m = Image.new("L", (N, N), 0)
    ImageDraw.Draw(m).polygon(points, fill=255, outline=255)
    return {(x, y) for y in range(N) for x in range(N) if m.getpixel((x, y))}


def line(a, b):
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]


def edge(pixels, side):
    """The pixels of a shape on one side: 'ul' (facing the light, upper or
    left neighbour missing), 'lr' (lower or right missing)."""
    if side == "ul":
        return {(x, y) for (x, y) in pixels if (x - 1, y) not in pixels or (x, y - 1) not in pixels}
    return {(x, y) for (x, y) in pixels if (x + 1, y) not in pixels or (x, y + 1) not in pixels}


def lit(x, y, cx, cy, rx, ry):
    """How much a point on a rounded shape faces the upper-left light,
    about -1 (away) to 1 (toward)."""
    nx, ny = (x - cx) / max(rx, 0.5), (y - cy) / max(ry, 0.5)
    return -0.62 * nx - 0.78 * ny


# ------------------------------------------------------------ diagonal runs

def run(y0, y1, width, shift=0):
    """A straight piece along the diagonal from row y0 down to row y1 (y0 <
    y1, upper right to lower left). `width` is the run length in pixels, a
    number or a function of y. `shift` moves it across (+ right). Returns
    {pixel: (offset in run, run width)}."""
    out = {}
    for y in range(y0, y1 + 1):
        w = width(y) if callable(width) else width
        if w <= 0:
            continue
        c = AXIS - y + shift
        x0 = c - w // 2
        for o in range(w):
            out[(x0 + o, y)] = (o, w)
    return out


def across(o, w, cols):
    """The colour of place `o` in a run of `w`: cols = (lit, ridge, shade,
    dark) for a two-plane blade, the ridge just left of the middle."""
    lit_c, ridge, shade, dark = cols
    if w == 1:
        return ridge
    r = max(w // 2 - 1, 0)
    if o == w - 1:
        return dark
    if o == r:
        return ridge
    return lit_c if o < r else shade


def runpart(icon, base, pieces, cols, tweak=None):
    """Paints a run made by run() with across() colours; tweak(x, y, o, w,
    colour) may return another colour."""
    def tone(x, y):
        o, w = pieces[(x, y)]
        c = across(o, w, cols)
        return tweak(x, y, o, w, c) if tweak else c
    return part(icon, set(pieces), base, tone)


def axis_at(y, shift=0):
    return (AXIS - y + shift, y)


def guard(icon, base, y, half, cols, thick=2, shift=0, curl=1):
    """A crossguard across the diagonal at row y: a bar along (1, 1),
    `half` pixels each way, its ends turned `curl` pixels up toward the
    blade. cols = (lit, base, dark): the upper line lit, the lower line in
    shade, the lower-right end darkest."""
    cx, cy = axis_at(y, shift)
    pix = {}
    for t in range(-half, half + 1):
        for j in range(thick):
            p = (cx + t + j, cy + t)
            if j == 0:
                pix[p] = cols[0] if t < 1 else cols[1]
            else:
                pix[p] = cols[1] if t < 0 else cols[2]
    for i in range(1, curl + 1):
        # the ends bend toward the blade (up and to the right)
        pix[(cx - half + i, cy - half - i + 1)] = cols[0]
        pix[(cx + half + thick - 1 + i, cy + half - i)] = cols[2]
    return part(icon, set(pix), base, pix)


def blob(icon, base, cx, cy, r, cols):
    """A small round knob (pommel, rivet, orb): cols = (shine, lit, base,
    dark)."""
    pix = ell(cx, cy, r, r)

    def tone(x, y):
        v = lit(x, y, cx, cy, r, r)
        return cols[1] if v > 0.35 else cols[2] if v > -0.35 else cols[3]
    part(icon, pix, base, tone)
    hi = min(pix, key=lambda p: (p[0] + p[1], p[0]))
    if r >= 1.6:
        icon.colour[(hi[0] + 1, hi[1] + 1) if (hi[0] + 1, hi[1] + 1) in pix else hi] = H(cols[0])
    return pix


# ------------------------------------------------------------------ colours
# Hand-picked four-tone sets (lit, ridge or shine, shade, dark) per metal,
# used across the drawings so the same metal looks the same everywhere.
STEEL = ("c8d2e0", "f4f8ff", "93a0b4", "65708a")
IRON = ("a8b0bc", "dce2ea", "7a8292", "525a6a")
DARKSTEEL = ("6e6684", "a89cc8", "4c4462", "2e2840")
GOLDC = ("f6d870", "fff0b0", "e0a838", "a86a20")
BRONZEC = ("e0a868", "f8d8a0", "b87a3a", "7e4c22")
MITHRILC = ("a8ecf2", "f0ffff", "68c0d0", "3a8496")
ADAMC = ("ec7a70", "ffc0b0", "c04a46", "7e2430")
WOODC = ("b8864e", "d8a66a", "8e6036", "5e3c20")
DARKWOODC = ("7a5236", "9a6a46", "5a3a24", "3a2416")
PALEWOODC = ("e6d6aa", "f6ecd0", "c8b282", "8e7a52")
LEATHERC = ("b07a4a", "c8925a", "8a5a32", "5e3a20")
REDC = ("ff8a94", "ffd0d4", "e03048", "9a1830")


def grip_tone(cols, wrap=None):
    """A wrapped grip: rows alternate lit and shaded, or the wrap colour."""
    def tweak(x, y, o, w, c):
        if y % 2 == 0:
            return cols[2] if o == 0 else cols[3]
        if wrap and o == w - 1:
            return wrap
        return c
    return tweak


# ---------------------------------------------------- weapon and tool pieces

def _blade(icon, base, cols, y_tip, y_base, w, tipn=3, shift=0, tweak=None):
    """A straight blade from its point at row y_tip down to y_base, `w`
    wide, narrowing to the point over `tipn` rows."""
    def width(y):
        k = y - y_tip
        return w if k >= tipn else max(1, round((k + 1) * w / (tipn + 1)))
    pieces = run(y_tip, y_base, width, shift)
    runpart(icon, base, pieces, cols, tweak)
    return pieces


def _grip(icon, y0, y1, cols=LEATHERC, base="8e5e3a", wrap=None, w=2):
    pieces = run(y0, y1, w)
    runpart(icon, base, pieces, cols, grip_tone(cols, wrap))
    return pieces


def _haft(icon, y0, y1, cols=WOODC, base="9a6a40", grain=True):
    """A two-pixel wooden haft: the left pixel lit, the right in shade, a
    darker knot of grain every few rows."""
    pieces = run(y0, y1, 2)

    def tone(x, y):
        o, w = pieces[(x, y)]
        if grain and y % 7 == 3:
            return cols[2] if o == 0 else cols[3]
        return cols[0] if o == 0 else cols[2]
    part(icon, set(pieces), base, tone)
    return pieces


def _uv(px, py):
    """Local frame at a point on the haft: u out to the upper left (away
    from the haft), v along the haft toward the tip."""
    return (px, py), (-0.7071, -0.7071), (0.7071, -0.7071)


def _at(p, u, v, s, t):
    return (p[0] + u[0] * s + v[0] * t, p[1] + u[1] * s + v[1] * t)


def _local(p, u, v, x, y):
    dx, dy = x - p[0], y - p[1]
    return dx * u[0] + dy * u[1], dx * v[0] + dy * v[1]


def _axe_head(icon, base, cols, y, reach, half_edge, neck, beard=0.0, side=1, edge_c=None):
    """An axe bit fixed to the haft at row y, reaching `reach` pixels out
    (side 1 upper left, -1 lower right), its cutting edge `half_edge` each
    way along the haft, `neck` wide where it meets the haft, the lower
    corner dropped `beard` toward the grip. Shaded as a wedge: the honed
    edge bright, the upper cheek lit, the lower cheek in shade."""
    p, u, v = _uv(*axis_at(y))
    u = (u[0] * side, u[1] * side)
    pts = [_at(p, u, v, 0, neck), _at(p, u, v, reach * 0.55, half_edge * 0.75), _at(p, u, v, reach, half_edge),
           _at(p, u, v, reach + 1.2, 0), _at(p, u, v, reach, -half_edge - beard),
           _at(p, u, v, reach * 0.5, -neck - beard * 0.6), _at(p, u, v, 0, -neck)]
    pix = poly(pts)

    def tone(x, y):
        s, t = _local(p, u, v, x, y)
        if s >= reach - 1.3:
            return edge_c or cols[1]
        if (x + 1, y) not in pix and (x, y + 1) not in pix:
            return cols[3]
        if s < 2.0:
            return cols[3]
        return cols[0] if t > (0.6 if side > 0 else -0.6) else cols[2]
    part(icon, pix, base, tone)
    return pix


# ------------------------------------------------------- rounded bodies
# Four-tone sets for these are (shine, lit, shade, dark).

def cyl(cols, x0, x1, shine=True):
    """Tone by column across an upright rounded body from x0 to x1, lit
    from the left: a lit edge, a shine streak, the lit face, the shaded
    face, a dark turn on the right."""
    def tone(x, y):
        t = (x - x0) / max(x1 - x0, 1)
        if t < 0.09:
            return cols[1]
        if t < 0.24 and shine:
            return cols[0]
        if t < 0.58:
            return cols[1]
        if t < 0.88:
            return cols[2]
        return cols[3]
    return tone


def dome(cols, cx, cy, rx, ry, hi=0.62, mid=0.08, lo=-0.5):
    """Tone a round form by how much it faces the upper-left light."""
    def tone(x, y):
        v = lit(x, y, cx, cy, rx, ry)
        return cols[0] if v > hi else cols[1] if v > mid else cols[2] if v > lo else cols[3]
    return tone


def bezier(p0, p1, p2, n=40):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


def lr(pixels):
    """The pixels of a shape with no neighbour to the right or below."""
    return {(x, y) for (x, y) in pixels if (x + 1, y) not in pixels or (x, y + 1) not in pixels}


def crystal(icon, cols, x0, w, ytip, ybase, lean=0):
    """A six-sided crystal point standing on its base: a lit left face, a
    bright front face, a shaded right face, a pyramid tip."""
    pix = {}
    tip_h = max(2, w // 2 + 1)
    for y in range(ytip, ybase + 1):
        shift = round(lean * (ybase - y) / max(ybase - ytip, 1))
        if y < ytip + tip_h:
            k = (y - ytip + 1) / tip_h
            half = max(0.5, w / 2 * k)
            c = x0 + w / 2 + shift
            for x in range(int(c - half), int(math.ceil(c + half))):
                pix[(x, y)] = cols[1] if x < c - 0.5 else cols[3] if x < c + 0.5 else cols[4]
        else:
            for i in range(w):
                x = x0 + i + shift
                f = i / max(w - 1, 1)
                pix[(x, y)] = cols[2] if f < 0.25 else cols[1] if f < 0.5 else cols[3] if f < 0.8 else cols[5]
    part(icon, set(pix), cols[3], pix)
    return pix


def tube(icon, pts, r0, r1, cols, base=None, tip=None, tip_from=0.85, ring=None):
    """A round tapering tube along a path (bone, horn, tusk, tongue): each
    pixel lit by which way it faces from the nearest point of the path.
    cols = (shine, lit, shade, dark); `tip` colours the last stretch;
    ring(i, n) may return a colour to band the tube (ridges)."""
    n = len(pts)
    pix = {}
    for y in range(N):
        for x in range(N):
            best = None
            for i, (cx, cy) in enumerate(pts):
                r = r0 + (r1 - r0) * i / max(n - 1, 1)
                d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
                if d <= r and (best is None or d / r < best[0]):
                    best = (d / r, i, cx, cy, r)
            if best is None:
                continue
            _, i, cx, cy, r = best
            v = lit(x + 0.5, y + 0.5, cx, cy, r, r)
            c = cols[0] if v > 0.55 else cols[1] if v > -0.05 else cols[2] if v > -0.6 else cols[3]
            if tip and i >= n * tip_from:
                c = tip if v > -0.4 else cols[3]
            if ring:
                c = ring(i, n, c) or c
            pix[(x, y)] = c
    part(icon, set(pix), base or cols[2], pix)
    return pix


def lumps(icon, centres, r, cols, base=None, squash=1.0, tilt=0.03, cx0=16):
    """Soft round lumps (fleece, fur, moss, foam): each pixel belongs to
    its nearest lump and is lit by how it faces within that lump; lumps to
    the right fall a little darker. cols = (shine, lit, shade, dark)."""
    pix = {}
    for y in range(N):
        for x in range(N):
            c = min(centres, key=lambda q: (x - q[0]) ** 2 + ((y - q[1]) / squash) ** 2)
            if (x - c[0]) ** 2 + ((y - c[1]) / squash) ** 2 <= r * r + 0.3:
                v = lit(x, y, c[0], c[1], r, r * squash) - (x - cx0) * tilt
                pix[(x, y)] = cols[0] if v > 0.6 else cols[1] if v > -0.1 else cols[2] if v > -0.6 else cols[3]
    part(icon, set(pix), base or cols[2], pix)
    return pix


# ------------------------------------------------------------------ leaves

LEAFG = ("c0ec80", "7cc04a", "4a9030", "2c5c22")
DEEPG = ("a0d868", "5ea838", "3a7a28", "22501c")


def leaf(icon, a, b, w, cols=LEAFG, bend=0.0, vein=True, root=None, tip=None,
          peak=0.42, blunt=False):
    """A pointed leaf or petal from a (stem end) to b (tip), w its half
    width at the widest, bent sideways by `bend` pixels. The half facing
    the light is cols[1] with a cols[0] rim, the other half cols[2] with a
    cols[3] rim; a pale midrib down the middle. `root` and `tip` recolour
    the first and last stretch (petal throats, frosted or flaming tips)."""
    (x0, y0), (x1, y1) = a, b
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    L = math.hypot(x1 - x0, y1 - y0) or 1
    nx, ny = -(y1 - y0) / L, (x1 - x0) / L
    pts = bezier(a, (mx + nx * bend, my + ny * bend), b, 48)
    pix = {}
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys) - w - 2)), min(32, int(max(ys) + w + 3))):
        for x in range(max(0, int(min(xs) - w - 2)), min(32, int(max(xs) + w + 3))):
            px, py = x + 0.5, y + 0.5
            i = min(range(len(pts)), key=lambda k: (px - pts[k][0]) ** 2 + (py - pts[k][1]) ** 2)
            t = i / (len(pts) - 1)
            j = min(i + 1, len(pts) - 1)
            k0 = max(i - 1, 0)
            tx, ty = pts[j][0] - pts[k0][0], pts[j][1] - pts[k0][1]
            tl = math.hypot(tx, ty) or 1
            tx, ty = tx / tl, ty / tl
            d = (px - pts[i][0]) * -ty + (py - pts[i][1]) * tx
            along = (px - pts[i][0]) * tx + (py - pts[i][1]) * ty
            if (i == len(pts) - 1 and along > 0.2) or (i == 0 and along < -0.2):
                continue
            if blunt:
                prof = (t / peak) ** 0.6 if t < peak else 1.0
            else:
                prof = (t / peak) ** 0.6 if t < peak else ((1 - t) / (1 - peak)) ** 0.75
            wt = w * prof
            if abs(d) > wt + 0.3:
                continue
            facing = -ty * -0.62 + tx * -0.78  # normal (positive d side) toward the light
            lit_side = (d * facing) > 0 or (abs(facing) < 0.15 and d < 0)
            rim = abs(d) > wt - 0.9 and wt >= 2.0
            if vein and abs(d) < 0.55 and 0.06 < t < 0.88:
                c = cols[0] if lit_side or facing == 0 else cols[1]
            elif lit_side:
                c = cols[0] if rim and wt >= 2.2 else cols[1]
            else:
                c = cols[3] if rim else cols[2]
            if root and t < 0.22:
                c = root if lit_side or not rim else c
            if tip and t > 0.76:
                c = tip[0] if lit_side else tip[1]
            pix[(x, y)] = c
    return part(icon, set(pix), cols[2], pix)


# ------------------------------------------------------------- glow, fire

def halo(icon, pts, colour):
    """Loose light pixels with no outline (glows, sparks, motes)."""
    for (x, y) in pts:
        if 0 <= x < N and 0 <= y < N and (x, y) not in icon.colour:
            icon.put(x, y, H(colour), part=False)
            icon.no_outline.add((x, y))


FIRE = ("fff8d0", "ffd860", "ff9a30", "e85a28", "a82a18")


def flame(icon, x, yb, h, w=3.0):
    """A tongue of fire standing on row yb: a white-gold core in orange in
    red, its tip leaning a little to the right, a spark above."""
    pts = bezier((x, yb), (x - 0.5, yb - h * 0.6), (x + 0.8, yb - h), 20)
    pix = {}
    for y in range(max(0, yb - h - 1), yb + 1):
        for px in range(int(x - w - 1), int(x + w + 2)):
            t = (yb - y) / h
            if t > 1.0:
                continue
            cx = pts[min(int(t * 20), 20)][0]
            half = w * (1 - t) ** 0.8 * min(1.0, 0.45 + t * 2.2)
            d = abs(px + 0.5 - cx - 0.5)
            if d <= half + 0.2:
                r = d / max(half, 0.6)
                c = FIRE[0] if r < 0.35 and t < 0.55 else FIRE[1] if r < 0.6 and t < 0.75 else FIRE[2] if r < 0.85 else FIRE[3]
                pix[(px, y)] = c
    part(icon, set(pix), FIRE[2], pix)
    halo(icon, [(round(x + 1), yb - h - 2), (round(x - 1), yb - h - 4)], "ffc070")
    return pix


def feather(icon, y0, y1, maxw, cols, shaft="f4f0e8", quill=4, band=None, notch=4):
    """A feather on the diagonal from its tip at row y0 to its quill at row
    y1: two vanes either side of the shaft, the upper-left vane lit, the
    lower-right in shade, a split between barbs every `notch` rows.
    band(y) may return a cols set for barred feathers."""
    vane_end = y1 - quill
    pix = {}
    for y in range(y0, y1 + 1):
        c = 31 - y
        pix[(c, y)] = shaft if y <= vane_end else "e8dcc0"
        if y > vane_end:
            continue
        t = (y - y0) / max(vane_end - y0, 1)
        w = max(1, round(maxw * math.sin(math.pi * min(1.0, 0.15 + t ** 0.75 * 0.85))))
        cs = band(y) if band else cols
        for k in range(1, w + 1):
            if k == w and y % notch == 0:
                continue
            pix[(c - k, y)] = cs[0] if k == w else cs[1]
            pix[(c + k, y)] = cs[3] if k == w else cs[2]
    part(icon, set(pix), cols[2], pix)
    return pix
