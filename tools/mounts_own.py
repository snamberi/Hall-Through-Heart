#!/usr/bin/env python3
"""The mounts, painted in our own code in the animals' look
(tools/animals_own.py): each beast edged 1 px in a dark tone of its own
coat, lit from the upper left; then its tack laid over it, every strap and
pad edged in a dark tone of its own leather or cloth, never black.

Each fits one tile (44 px) like every other creature: a pony, a horse, the
striped sand strider, the nightmare with its violet mane and burning eyes,
and the frost elk with ice antlers.

Two sheets per mount (scripts/player/mount.gd):
  <name>.png        the whole beast in its tack, under the rider;
  <name>_front.png  its near side from the seat down (barrel, blanket,
                    saddle flap) with the rider's near leg in the stirrup,
                    drawn over the rider so they sit in the saddle. The leg
                    is in the body sheet's own trouser colours
                    (Appearance.SOURCE), which the game swaps for the
                    rider's.

Seven rows: idle, walk, windup, lunge, hurt, death, gallop.
SEAT (below) is how high the rider sits on each, for mount.gd.

Run from the project folder:  python3 tools/mounts_own.py [--preview OUT.png]
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animals_own as AO  # noqa: E402
import generate_beasts as GB  # noqa: E402

F = AO.F
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sprites", "mounts")
# The animals stand on row 73; the mounts on row 71, where the rider's
# sheets expect them (mount.gd places the sheet, the seat lifts the rider).
LIFT = 3
# The saddle's middle sits on this column, under the rider.
SADDLE_X = 46
# The columns the rider's body covers in a mount's frame.
RIDER = (37, 55)


def C(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def _mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3)) + (255,)


def _dark(c, k):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k), 255)


def mat(light, mid, dark):
    """Four tones (deep, dark, mid, light) and an outline a dark tone of
    the same colour."""
    light, mid, dark = C(light), C(mid), C(dark)
    deep = _mix(_dark(dark, 0.78), (34, 30, 58), 0.15)
    out = _dark(dark, 0.55)
    if sum(out[:3]) < 90:
        out = _mix(out, dark, 0.4)
    return {"r": [deep, dark, mid, light], "out": out}


LEATHER = mat("8a5a36", "6a4228", "4a2c1a")
SEAT_LEATHER = mat("a06c42", "7a4e2e", "54341e")
IRON = mat("c8ccd4", "8e949e", "5e6470")
BLANKETS = {
    "blue": (mat("5a7ec0", "3e5e9a", "2a4070"), C("e8d8a8")),
    "red": (mat("c04a50", "92323a", "642028"), C("e8c060")),
    "teal": (mat("48a8a4", "2e807e", "1e5a58"), C("f0e0b0")),
    "black": (mat("6a3448", "4a2232", "301420"), C("c84050")),
    "frost": (mat("6a96c8", "4a72a4", "30507a"), C("e8f4ff")),
}


def beast(**kw):
    spec = GB.beast(**kw)
    return spec


# The beasts: sizes chosen so each, ears and tail included, fits 44 px.
MOUNTS = {
    "pony": dict(spec=beast(fur=("e4c89a", "c0a070", "8e7448"), belly="f0dcb8", length=21, height=10, legs=9, leg_w=3,
                            neck=(3, 7), head=(9, 7), snout=(5, 4), ears="neat", tail="horse", mane="f4eee0",
                            feet_col="8e7448", seed=11),
                 blanket="blue"),
    "horse": dict(spec=beast(fur=("a8704a", "7e5032", "52321e"), length=25, height=12, legs=13, leg_w=3,
                             neck=(4, 9), head=(10, 8), snout=(6, 4), ears="neat", tail="horse", mane="3a2a22",
                             marks=("blaze",), feet_col="3a2a22", seed=12),
                  blanket="red"),
    "sand_strider": dict(spec=beast(fur=("e8be74", "bc8e48", "86602c"), belly="f4e0b0", length=24, height=11, legs=15, leg_w=2,
                                    neck=(4, 9), head=(10, 8), snout=(6, 4), ears="neat", tail="horse", mane="8a5a2c",
                                    marks=("stripes",), feet_col="6a421e", seed=13),
                         blanket="teal"),
    "nightmare": dict(spec=beast(fur=("564a68", "3a3048", "241c30"), length=26, height=12, legs=13, leg_w=3,
                                 neck=(4, 10), head=(10, 8), snout=(6, 4), ears="neat", tail="horse", mane="b070f0",
                                 eye="ff4a3a", glow="c890ff", feet_col="8a50d8", seed=14),
                      blanket="black"),
    "frost_elk": dict(spec=beast(fur=("eef2f6", "c4d0dc", "8a98a8"), belly="ffffff", length=25, height=12, legs=12, leg_w=3,
                                 neck=(4, 7), head=(10, 8), snout=(5, 4), ears="pointy", horns="antlers", horn_col="a8e4ff",
                                 tail="fluffy", mane="dce8f4", seed=15),
                      blanket="frost"),
}


# ------------------------------------------------------------------ poses
P = GB.pose


def gallop():
    """Six frames: the forelegs reach, the hind drive under, a moment with
    every hoof off the ground; the head rocks and the tail streams."""
    legs = [
        [(4, 0, 0), (3, 1, 0), (-3, 0, 0), (-4, 1, 0)],
        [(2, 2, 0), (1, 3, 0), (-1, 0, 0), (-2, 0, 0)],
        [(-1, 2, 0), (-2, 1, 0), (2, 2, 0), (1, 1, 0)],
        [(-2, 0, 0), (-1, 0, 0), (3, 1, 0), (4, 2, 0)],
        [(0, 0, 0), (1, 0, 0), (0, 0, 0), (-1, 0, 0)],
        [(3, 1, 0), (2, 0, 0), (-2, 0, 0), (-3, 0, 0)],
    ]
    bob = [0, -1, -2, -1, 0, 0]
    head = [1, 0, -1, 0, 1, 1]
    return [P(by=b, hy=h, legs=l, tail=(-1, -1 if b < 0 else 0)) for l, b, h in zip(legs, bob, head)]


ROWS = [("idle", GB.ANIMS["idle"]), ("walk", GB.ANIMS["walk"]), ("windup", GB.ANIMS["windup"]), ("lunge", GB.ANIMS["lunge"]),
        ("hurt", GB.ANIMS["hurt"]), ("death", GB.ANIMS["death"]), ("gallop", gallop())]


def placed(p):
    """The pose moved so the saddle lands on SADDLE_X."""
    q = dict(p)
    q["bx"] = p["bx"] + (SADDLE_X + 1 - 46)
    return q


# ------------------------------------------------------------------ geometry
def geometry(spec, p):
    """Where the body and head are in a frame, as animals_own.draw puts
    them (before the lift)."""
    L, H, LL = spec["length"], spec["height"], spec["legs"]
    cx = 46 + p["bx"]
    reach = cx + L // 2 + spec["neck"][0] + p["hx"] + spec["head"][0] // 2 + spec["snout"][0] + 5
    if reach > F - 2:
        cx -= reach - (F - 2)
    lying = p["lying"]
    bottom = AO.GROUND - LL + p["by"] if not lying else AO.GROUND - 1
    top = bottom - H
    x0, x1 = cx - L // 2, cx + L // 2
    nx, ny = spec["neck"]
    hw, hh = spec["head"]
    hx = x1 + nx + p["hx"] - (2 if lying else 0)
    hy = top - ny + p["hy"] + hh // 2 + (2 if lying else 0)
    return dict(cx=cx, top=top, bottom=bottom, x0=x0, x1=x1, L=L, H=H, hx=hx, hy=hy, hw=hw, hh=hh,
                sl=spec["snout"][0], sh=spec["snout"][1])


# ------------------------------------------------------------------ painting
YY, XX = np.mgrid[0:F, 0:F]


def poly(pts):
    from PIL import ImageDraw
    img = Image.new("L", (F, F), 0)
    ImageDraw.Draw(img).polygon([(float(x), float(y)) for x, y in pts], fill=255)
    return np.array(img) > 0


def box(x0, y0, x1, y1):
    return (XX >= x0) & (XX < x1) & (YY >= y0) & (YY < y1)


def _grow(m):
    g = m.copy()
    g[1:, :] |= m[:-1, :]
    g[:-1, :] |= m[1:, :]
    g[:, 1:] |= m[:, :-1]
    g[:, :-1] |= m[:, 1:]
    return g


def lay(a, mask, m, tones, edge=True):
    """Paints mask in material m with a tone per pixel (0 deep .. 3 light)
    and, with edge, a 1-px rim of its own outline just outside it."""
    if not mask.any():
        return
    if edge:
        rim = _grow(mask) & ~mask
        a[rim] = m["out"]
    for k in range(4):
        a[mask & (tones == k)] = m["r"][k]


def lit(mask, top_light=3, base=2, low=1):
    """Tones for a strap or pad: its top row and left column catch the
    light, its lower edge falls into shade."""
    t = np.full((F, F), base)
    upper = mask & ~np.roll(mask, 1, axis=0)
    left = mask & ~np.roll(mask, 1, axis=1)
    lower = mask & ~np.roll(mask, -1, axis=0)
    t[lower] = low
    t[left] = top_light
    t[upper] = top_light
    return t


def line(a, p0, p1, colour, solid_only=False):
    n = int(max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1]))) + 1
    for i in range(n):
        t = i / max(n - 1, 1)
        x, y = int(round(p0[0] + (p1[0] - p0[0]) * t)), int(round(p0[1] + (p1[1] - p0[1]) * t))
        if 0 <= x < F and 0 <= y < F and (not solid_only or a[y, x, 3] >= 200):
            a[y, x] = colour


def tack(img, spec, p, blanket):
    """The saddle, blanket, girth, stirrup, bridle and reins over the beast.
    Returns the frame and the seat row (where the rider sits)."""
    a = np.array(img)
    solid = a[..., 3] >= 200
    g = geometry(spec, p)
    top, bottom, L, H = g["top"], g["bottom"], g["L"], g["H"]
    sx = g["cx"] - 1
    half = max(4, round(L * 0.19))
    cloth, trim = BLANKETS[blanket]
    hx, hy, hw, hh, sl, sh = g["hx"], g["hy"], g["hw"], g["hh"], g["sl"], g["sh"]
    x0h, y0h = hx - hw // 2, hy - hh // 2
    if spec["mane"] is not None and not p["lying"]:
        # The mane: a crest along the back of the neck from the withers to
        # the poll, ragged where it falls, and a forelock between the ears.
        c = spec["mane"]
        mane = {"r": [_mix(_dark(c, 0.62), (34, 30, 58), 0.15), _dark(c, 0.78), c[:3] + (255,), _mix(c, (255, 250, 230), 0.3)],
                "out": _dark(c, 0.5) if sum(c[:3]) > 200 else _mix(_dark(c, 0.55), c, 0.35)}
        root_x = g["x1"] - max(4, L // 4)
        neck_w = max(4, int(hh * 0.65))
        wx, wy = root_x + neck_w - 3, top + 0.5
        px_, py_ = x0h + 2.5, y0h + 1.5
        m = np.zeros((F, F), bool)
        steps = 10
        for k in range(steps + 1):
            t = k / steps
            x, y = wx + (px_ - wx) * t - 1.0, wy + (py_ - wy) * t
            m |= (XX - x) ** 2 / 1.4 + (YY - y) ** 2 / 1.4 <= 1.0
            if k % 3 == 1:
                m |= (XX == int(round(x - 1.6))) & (YY == int(round(y + 1)))
        m |= box(x0h + 2, y0h - 1, x0h + 4, y0h + 1)
        lay(a, m, mane, np.where(lit(m) == 3, 3, np.where(XX % 2 == YY % 2, 2, 1)))
    # The blanket: a pad over the back, hugging the body's own line, one
    # row proud of it, its lower edge trimmed.
    over = solid | np.roll(solid, -1, axis=0)
    deep = round(H * 0.55)
    pad = box(sx - half - 2, top - 2, sx + half + 2, top + deep) & over
    lay(a, pad, cloth, lit(pad))
    a[pad & (YY == top + deep - 1)] = trim
    # The girth: a strap under the barrel from the pad down to the belly.
    girth = box(sx + half - 2, top + deep, sx + half, bottom + 1) & solid
    lay(a, girth, LEATHER, np.full((F, F), 1), edge=False)
    # The saddle: cantle behind, pommel in front, the seat dipping between,
    # and the flap hanging over the pad.
    s = [(sx - half, top + 1), (sx - half - 1, top - 3), (sx - half + 1.2, top - 3.6), (sx - half + 2.4, top - 1.6),
         (sx + half - 2.6, top - 1.6), (sx + half - 0.8, top - 3.4), (sx + half + 0.8, top - 2.6), (sx + half, top + 1)]
    seat = poly(s)
    flap = box(sx - half + 1, top + 1, sx + half - 1, top + round(H * 0.42)) & over
    lay(a, seat | flap, SEAT_LEATHER, np.where(flap & ~seat, 1, lit(seat)))
    # A stitched seam where the flap meets the seat.
    a[flap & ~seat & (YY == top + 1) & ((XX + sx) % 2 == 0)] = SEAT_LEATHER["r"][2]
    # The stirrup: a leather from the flap, an iron at its foot.
    st_x = sx + 1
    st_y = top + round(H * 0.42)
    foot = st_y + max(3, round(H * 0.3))
    line(a, (st_x, st_y), (st_x, foot - 1), LEATHER["r"][1])
    iron = box(st_x - 1, foot, st_x + 2, foot + 2)
    lay(a, iron, IRON, np.where(YY == foot, 3, 2))
    a[(YY == foot + 1) & (XX == st_x)] = IRON["out"]
    # The bridle: a headstall behind the eye, a noseband, a bit, and reins
    # back to the pommel.
    sx0 = x0h + hw - 3
    head_solid = solid & (XX >= x0h) & (YY < y0h + hh + 1)
    stall_x = x0h + hw // 2 - 1
    for y in range(int(y0h), int(y0h + hh)):
        if head_solid[y, stall_x]:
            a[y, stall_x] = LEATHER["r"][1]
    band_x = sx0 + 2
    for y in range(int(y0h + hh - sh - 1), int(y0h + hh)):
        if 0 <= y < F and head_solid[y, band_x]:
            a[y, band_x] = LEATHER["r"][2]
    bit = (sx0 + 1, y0h + hh - 1)
    if not p["lying"]:
        line(a, bit, (sx + half - 1, top - 3), LEATHER["r"][2])
        a[int(bit[1]), int(bit[0])] = IRON["r"][3]
    return Image.fromarray(a, "RGBA"), top - 2, _grow(seat | pad)


def lifted(img, rows):
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.paste(img.crop((0, rows, F, F)), (0, 0))
    return out


# ------------------------------------------------------------------ the rider's leg
TROUSERS = [C("4c4a5e"), C("383648"), C("272633")]
TROUSER_LINE = C("1f1e29")
BOOT = mat("6a4a34", "4e3426", "34221a")


def _nearest(c, palette):
    return min(palette, key=lambda p: 2 * (p[0] - c[0]) ** 2 + 4 * (p[1] - c[1]) ** 2 + 3 * (p[2] - c[2]) ** 2)


def rider_leg(seat_x, seat_y, palette):
    """The near leg in the stirrup: the thigh forward over the flap to a
    bent knee, the shin down to the iron in a riding boot."""
    a = np.zeros((F, F, 4), np.uint8)
    thigh = poly([(seat_x - 2, seat_y), (seat_x + 2, seat_y), (seat_x + 5, seat_y + 2), (seat_x + 5, seat_y + 4.5),
                  (seat_x + 1.5, seat_y + 4.5), (seat_x - 2, seat_y + 3.5)])
    shin = poly([(seat_x + 1.5, seat_y + 4), (seat_x + 5, seat_y + 4), (seat_x + 4.2, seat_y + 8), (seat_x + 1.6, seat_y + 8)])
    boot = poly([(seat_x + 1.4, seat_y + 7.5), (seat_x + 4.4, seat_y + 7.5), (seat_x + 4.6, seat_y + 9), (seat_x + 6, seat_y + 9.4),
                 (seat_x + 6, seat_y + 10.5), (seat_x + 1.2, seat_y + 10.5)])
    leg = thigh | shin
    rim = _grow(leg | boot) & ~(leg | boot)
    a[rim] = TROUSER_LINE
    boot_r = [_nearest(c, palette) for c in BOOT["r"]]
    a[rim & (YY >= seat_y + 8)] = _nearest(BOOT["out"], palette)
    t = lit(leg)
    a[leg & (t <= 1)] = TROUSERS[2]
    a[leg & (t == 2)] = TROUSERS[1]
    a[leg & (t >= 3)] = TROUSERS[0]
    # The knee catches the light.
    a[leg & (YY == int(seat_y + 4)) & (XX == int(seat_x + 4))] = TROUSERS[0]
    bt = lit(boot)
    for k in range(4):
        a[boot & (bt == k)] = boot_r[k]
    # Seen from the side the leg's top is the seat: open there.
    a[(YY < seat_y) & (a[..., 3] > 0)] = 0
    return Image.fromarray(a, "RGBA")


# ------------------------------------------------------------------ sheets
SEAT = {}


def sheets(name):
    m = MOUNTS[name]
    spec = m["spec"]
    frames, seats, poses = [], [], []
    for _row, row_poses in ROWS:
        for p in row_poses:
            q = placed(p)
            img, seat_y, saddle = tack(AO.draw(spec, q), spec, q, m["blanket"])
            frames.append(lifted(img, LIFT))
            seats.append(seat_y - LIFT)
            poses.append((q, np.roll(saddle, -LIFT, axis=0)))
    # Eighteen, so the near side with the rider's trousers and the eyes
    # stays in budget.
    frames = AO.reduce_sheet(frames, limit=18)
    # The eyes are a pixel or two, the first a merge would take: set again.
    for f, (q, _s) in zip(frames, poses):
        if q["lying"] or q["eye"] != "open":
            continue
        g = geometry(spec, q)
        ex = g["hx"] - g["hw"] // 2 + g["hw"] // 2 + 1
        ey = g["hy"] - g["hh"] // 2 + g["hh"] // 2 - 1 - LIFT
        eye = spec["eye"]
        shine = (255, 255, 255, 255) if eye[0] < 120 else _mix(eye, (255, 255, 255), 0.6)
        if f.getpixel((ex, ey))[3] >= 200:
            f.putpixel((ex, ey), shine)
            f.putpixel((ex, ey + 1), eye)
    every = np.concatenate([np.array(f).reshape(-1, 4) for f in frames])
    palette = [tuple(int(v) for v in c) for c in np.unique(every[every[:, 3] >= 200], axis=0)]
    base = Image.new("RGBA", (8 * F, len(ROWS) * F), (0, 0, 0, 0))
    near = Image.new("RGBA", base.size, (0, 0, 0, 0))
    i = 0
    for row, (_n, row_poses) in enumerate(ROWS):
        for col in range(len(row_poses)):
            img, seat_y, (q, saddle) = frames[i], seats[i], poses[i]
            i += 1
            base.paste(img, (col * F, row * F))
            a = np.array(img)
            # The near side: the whole saddle and pad, everything from the
            # seat down (which hides the rider's own legs), and all of the
            # beast clear of the rider either side, so it is only ever cut
            # along its own edges.
            keep = (YY >= seat_y + 1) | saddle | (XX < RIDER[0]) | (XX > RIDER[1])
            a[~keep] = 0
            front = Image.fromarray(a, "RGBA")
            if not q["lying"]:
                front.alpha_composite(rider_leg(SADDLE_X, seat_y + 1, palette))
            near.paste(front, (col * F, row * F))
    # The rider's hips (row 63 of the body sheet, drawn 23 px over the
    # player, the mount 19 px over them) land on the seat.
    SEAT[name] = 63 - 4 - seats[0]
    return base, near


def main(only=None):
    os.makedirs(ROOT, exist_ok=True)
    for name in MOUNTS:
        if only and name not in only:
            continue
        base, near = sheets(name)
        base.save(os.path.join(ROOT, name + ".png"))
        near.save(os.path.join(ROOT, name + "_front.png"))
    print("mounts drawn:", ", ".join(n for n in MOUNTS if not only or n in only), "seats:", SEAT)


def preview(out, zoom=4):
    cells = []
    body = Image.open(os.path.join(ROOT, "..", "player_sheet.png")).crop((0, 0, F, F))
    for name in MOUNTS:
        base, near = sheets(name)
        f = base.crop((0, 0, F, F))
        r = f.copy()
        rider = Image.new("RGBA", (F, F), (0, 0, 0, 0))
        rider.paste(body, (-2, -4 - SEAT[name]))
        r.alpha_composite(rider)
        r.alpha_composite(near.crop((0, 0, F, F)))
        cells.append((f, r, base.crop((0, 6 * F, F * 6, 7 * F))))
    w = F * 2 * len(cells)
    sheet = Image.new("RGBA", (w, F * 2), (120, 140, 110, 255))
    for i, (f, r, _g) in enumerate(cells):
        sheet.alpha_composite(f, (i * 2 * F, 0))
        sheet.alpha_composite(r, (i * 2 * F + F, 0))
    for i, (_f, _r, g) in enumerate(cells[:2]):
        sheet.alpha_composite(g.crop((0, 0, min(g.width, F * 5), F)), (i * F * 5, F))
    sheet.resize((sheet.width * zoom, sheet.height * zoom), Image.NEAREST).save(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--preview":
        preview(args[1])
    else:
        main(args or None)
