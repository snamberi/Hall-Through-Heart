"""Held weapons and tools, drawn in our own code from their part shapes
(generate_art.WEAPONS, graded by generate_people.graded).

Each part is filled from its own three tones by where it lies across the
weapon, not by its bounding box: whatever the weapon's angle, the side
facing the light (top left) is light, the middle mid, the far side dark.
Metal and gems catch one glint part way along their lit edge. Where one
part sits on another it is edged in the darker of the two, and the outline
round the whole weapon is the colour it edges darkened, never black.
"""
import math

from PIL import Image, ImageDraw

import generate_art as GA

FRAME = GA.FRAME
LIGHT = (-0.7071, -0.7071)
# Parts that shine: a glint on their lit edge.
SHINY = {"blade", "edge", "frost", "holy", "crystal", "storm", "obsidian", "dark", "dark_edge", "sapphire", "ruby",
         "gold_m", "guard", "fire", "fire_core", "poison", "glow_cyan", "plate"}


def _hex(colour):
    return tuple(int(colour[i:i + 2], 16) for i in (0, 2, 4))


def _shade(rgb, by):
    return tuple(max(0, min(255, int(c * by))) for c in rgb)


def _lift(rgb, by):
    return tuple(int(c + (255 - c) * by) for c in rgb)


def _lum(rgb):
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def draw_weapon(parts, grip, shift, degrees):
    """The weapon rotated `degrees` about `grip` and moved by `shift`, as a
    96x96 frame (FRAME_OFFSET applied like every layer)."""
    ox, oy = GA.FRAME_OFFSET
    a = math.radians(degrees)
    cos, sin = math.cos(a), math.sin(a)
    gx, gy = grip
    up = (sin, -cos)                      # the weapon's own "up" on screen
    side = (-cos, -sin)                   # its own left on screen
    if side[0] * LIGHT[0] + side[1] * LIGHT[1] < 0:
        side = (-side[0], -side[1])       # measure across from the lit side

    def place(point):
        x, y = point[0] - gx, point[1] - gy
        return (gx + x * cos - y * sin + shift[0] + ox, gy + x * sin + y * cos + shift[1] + oy)

    colour = {}
    material = {}
    for name, polygon in parts:
        mask = Image.new("L", (FRAME, FRAME), 0)
        ImageDraw.Draw(mask).polygon([place(p) for p in polygon], fill=255, outline=255)
        box = mask.getbbox()
        if not box:
            continue
        cells = [(x, y) for y in range(box[1], box[3]) for x in range(box[0], box[2]) if mask.getpixel((x, y))]
        shades = [_hex(c) for c in GA.PALETTE[name]]
        across = {p: -(p[0] * side[0] + p[1] * side[1]) for p in cells}
        along = {p: p[0] * up[0] + p[1] * up[1] for p in cells}
        lo, hi = min(across.values()), max(across.values())
        a0, a1 = min(along.values()), max(along.values())
        wide = hi - lo
        for p in cells:
            t = (across[p] - lo) / wide if wide > 0.9 else 0.5
            tone = shades[0] if t < 0.34 else shades[1] if t < 0.72 else shades[2]
            if name in SHINY and t < 0.34 and a1 - a0 >= 3:
                u = (along[p] - a0) / (a1 - a0)
                if 0.58 <= u <= 0.72:
                    tone = _lift(shades[0], 0.55)
            colour[p] = tone
            material[p] = name
    # Seams: a part's edge against a different part takes the darker of
    # the two materials' darkest tone, so pieces read as separate.
    seam = {}
    for (x, y), name in material.items():
        for dx, dy in ((1, 0), (0, 1)):
            q = (x + dx, y + dy)
            other = material.get(q)
            if other and other != name and abs(_lum(colour[(x, y)]) - _lum(colour[q])) < 28:
                darker = min(((x, y), q), key=lambda c: _lum(colour[c]))
                # Only inside the silhouette: its edge is the outline's.
                if all((darker[0] + ex, darker[1] + ey) in colour for ex, ey in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    seam[darker] = _line(material[darker])
    colour.update(seam)
    img = Image.new("RGBA", (FRAME, FRAME), (0, 0, 0, 0))
    # The outline: the lightest material it edges, darkened (darker than
    # all it wraps, and never black round a light part).
    line = {}
    for y in range(FRAME):
        for x in range(FRAME):
            if (x, y) in colour:
                continue
            near = [q for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q in colour]
            if near:
                line[(x, y)] = max((_line(material[q]) for q in near), key=_lum)
    colour.update(line)
    colour = _within_budget(colour, keep=set(line.values()) | set(seam.values()))
    for (x, y), rgb in colour.items():
        if 0 <= x < FRAME and 0 <= y < FRAME:
            img.putpixel((x, y), rgb + (255,))
    return img


def _line(name):
    """A material's outline and seam tone: its darkest, darkened, but
    never so far it reads as black (dark steel, obsidian, shadow)."""
    dark = _hex(GA.PALETTE[name][2])
    line = _shade(dark, 0.5)
    if _lum(line) < 30 and _lum(dark) > 0:
        line = _shade(dark, min(1.0, 30 / _lum(dark)) * 0.97)
    return line


def _within_budget(colour, budget=24, keep=()):
    """Folds the rarest fill tones into their nearest until the frame keeps
    the style's colour budget; outline and seam tones (`keep`) stay."""
    while True:
        used = {}
        for rgb in colour.values():
            used[rgb] = used.get(rgb, 0) + 1
        if len(used) <= budget:
            return colour
        rare = min((c for c in used if c not in keep), key=lambda c: (used[c], c))
        near = min((c for c in used if c != rare), key=lambda c: sum((a - b) ** 2 for a, b in zip(c, rare)))
        colour = {p: near if c == rare else c for p, c in colour.items()}
