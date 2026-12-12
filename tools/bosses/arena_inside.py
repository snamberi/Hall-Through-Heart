"""The colosseum seen from inside: the curved podium wall round the sand,
the walkway on top of it, tiers of seats rising away and the attic wall at
the top. Drawn in our own code, in whole pixels.

    python3 tools/bosses/arena_inside.py [--preview OUT.png]

Writes, in assets/sprites/bosses/:

    arena_inside.png   the stone (the sand and the gate passage are left clear
                       so the room's own floor tiles show through)
    arena_banners.png  banners, pale so the game can tint them in the
                       master's colour
    arena_court.png    the Hollow King's dead court in the seats

The picture is centred on the middle of the sand: that point is at pixel
(CX, CY) of every sheet (scripts/world/boss_arena.gd places them).

Geometry: the sand is an ellipse A0 x B0 (the floor cells of
boss_arena.gd, RX = 11 and RY = 8 tiles, to their outer edges). Everything
round it is a ring at ground distance d beyond that ellipse and height z.
A point projects to (x, y - z * v), where v is 1 at the far (north) side
and falls to 0 at the near side: the far stands rise up the screen, the
near ones lie flat below the sand so they never hide the fight.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "assets", "sprites", "bosses")

TILE = 44
RX, RY = 11, 8
A0, B0 = (RX + 0.5) * TILE, (RY + 0.5) * TILE
W_IMG, H_IMG = 1520, 1500
CX, CY = 760, 860

H_POD = 58          # the podium wall over the sand
PARAPET = (6, 8)    # depth, height of the parapet on its rim
WALK = 34           # the walkway behind it
BACK = 16           # the wall from the walkway up to the first tier
TIERS = 9
SEAT = 22           # depth of a tier
STEP = 13           # rise of a tier
ATTIC = 48
GATES = [(-90.0, 30), (-45.0, 21), (-135.0, 21)]       # angle, half width (px)
AISLES = [i * 22.5 + 11.25 for i in range(16)]
PASS_HALF = 1.5 * TILE
PASS_END = (RY + 3.5) * TILE


def H(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# Weathered travertine: warm lights, violet shadows.
STONE = [H("2a2230"), H("40363f"), H("5a4f55"), H("776a69"), H("968776"), H("b4a387"), H("cdbd9c")]
FLAG = [H("2c2532"), H("3f3842"), H("564c52"), H("6e6262"), H("8a7c6e"), H("a6977f"), H("bcae92")]
LINE = H("2a2034")
DARK = [H("0c0a10"), H("141018"), H("1c1622"), H("261e2c")]
IRON = [H("2e3038"), H("4a4c58"), H("6e7180"), H("9a9cac")]
BLOOD = [H("3c0e16"), H("5e1620"), H("7c2228")]
MOSS = [H("2c3428"), H("3e4834")]


def v_of(theta):
    s = np.sin(theta)
    return ((1.0 - s) / 2.0) ** 1.15


def ring(d, z, n=1440):
    t = np.linspace(0, math.tau, n, endpoint=False)
    x = (A0 + d) * np.cos(t)
    y = (B0 + d) * np.sin(t) - z * v_of(t)
    return [(float(a + CX), float(b + CY)) for a, b in zip(x, y)]


def inside(d, z):
    im = Image.new("L", (W_IMG, H_IMG), 0)
    ImageDraw.Draw(im).polygon(ring(d, z), fill=255)
    return np.array(im) > 0


def hsh(a, b, c=0):
    """A scrambled hash of integer arrays (no stripes)."""
    h = (a.astype(np.int64) * 73856093) ^ (b.astype(np.int64) * 19349663) ^ (c * 83492791)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


class Arena:
    def __init__(self):
        self.YY, self.XX = np.mgrid[0:H_IMG, 0:W_IMG]
        self.X = self.XX - CX + 0.5
        self.Y = self.YY - CY + 0.5
        self.surf = np.full((H_IMG, W_IMG), -1, np.int16)
        self.surfaces = []
        self.tone = np.full((H_IMG, W_IMG), -1, np.int16)      # index into the surface's ramp
        self.rgb = np.zeros((H_IMG, W_IMG, 3), np.uint8)
        self.alpha = np.zeros((H_IMG, W_IMG), np.uint8)

    def add(self, kind, d, z, **kw):
        """Surfaces are added front to back; each takes the pixels inside its
        outline that nothing nearer has taken."""
        m = inside(d, z) & (self.surf < 0)
        i = len(self.surfaces)
        self.surf[m] = i
        self.surfaces.append(dict(kind=kind, d=d, z=z, **kw))
        return m

    # ---------------------------------------------------------- coordinates
    def face_coords(self, m, d, z0, z1):
        """For a wall face at distance d from z0 up to z1: the angle, the
        distance along the wall and the height above its foot."""
        X, Y = self.X[m], self.Y[m]
        c = np.clip(X / (A0 + d), -1, 1)
        th = -np.arccos(c)              # the far half
        v = v_of(th)
        ybot = (B0 + d) * np.sin(th) - z0 * v
        hgt = (ybot - Y) / np.maximum(v, 1e-3) + z0
        return th, th * (A0 + B0 + 2 * d) / 2.0, hgt

    def top_coords(self, m, d0, d1, z):
        """For a flat ring from d0 to d1 at height z: the ground distance and
        the angle of each pixel (solved by bisection)."""
        X, Y = self.X[m].astype(float), self.Y[m].astype(float)
        lo = np.full(X.shape, d0 - 8.0)
        hi = np.full(X.shape, d1 + 8.0)
        for _ in range(18):
            mid = (lo + hi) / 2
            # angle on that ring, lifted
            th = np.arctan2(Y / (B0 + mid), X / (A0 + mid))
            for _ in range(2):
                th = np.arctan2((Y + z * v_of(th)) / (B0 + mid), X / (A0 + mid))
            yy = (Y + z * v_of(th)) / (B0 + mid)
            r = (X / (A0 + mid)) ** 2 + yy ** 2
            out = r > 1.0
            lo = np.where(out, mid, lo)
            hi = np.where(out, hi, mid)
        dd = (lo + hi) / 2
        th = np.arctan2(Y / (B0 + dd), X / (A0 + dd))
        for _ in range(4):
            th = np.arctan2((Y + z * v_of(th)) / (B0 + dd), X / (A0 + dd))
        # distance along the ring measured at a fixed radius, so joints run
        # straight across a tier
        return dd, th, th * (A0 + B0 + 2 * d1) / 2.0

    # --------------------------------------------------------------- build
    def build(self):
        # The sand and the gate passage stay clear.
        self.add("sand", 0, 0)
        pas = (np.abs(self.X) < PASS_HALF) & (self.Y > 0) & (self.Y < PASS_END) & (self.surf < 0)
        self.surf[pas] = len(self.surfaces)
        self.surfaces.append(dict(kind="sand"))
        mouth = (np.abs(self.X) < PASS_HALF) & (self.Y >= PASS_END) & (self.Y < PASS_END + 52) & (self.surf < 0)
        self.surf[mouth] = len(self.surfaces)
        self.surfaces.append(dict(kind="mouth"))
        cut = (np.abs(self.X) < PASS_HALF + 6) & (self.Y > B0 - 30) & (self.Y < PASS_END + 52) & (self.surf < 0)
        self.surf[cut] = len(self.surfaces)
        self.surfaces.append(dict(kind="cut"))
        self.add("podium", 0, H_POD, z0=0, z1=H_POD)
        self.add("parapet", 0, H_POD + PARAPET[1], z0=H_POD, z1=H_POD + PARAPET[1])
        self.add("ptop", PARAPET[0], H_POD + PARAPET[1], d0=0, d1=PARAPET[0])
        self.add("walk", WALK, H_POD, d0=PARAPET[0], d1=WALK)
        z = H_POD + BACK
        self.add("back", WALK, z, z0=H_POD, z1=z)
        d = WALK
        for k in range(TIERS):
            self.add("seat", d + SEAT, z, d0=d, d1=d + SEAT, k=k)
            d += SEAT
            if k < TIERS - 1:
                self.add("riser", d, z + STEP, z0=z, z1=z + STEP, k=k)
                z += STEP
        self.add("attic", d, z + ATTIC, z0=z, z1=z + ATTIC)
        self.add("cap", d + 10, z + ATTIC, d0=d, d1=d + 10)
        self.top_z = z + ATTIC
        self.end_d = d + 10
        self.paint()
        self.lines()
        return self

    # --------------------------------------------------------------- paint
    def put(self, m, cols, idx):
        idx = np.clip(np.asarray(idx), 0, len(cols) - 1)
        pal = np.array(cols, np.uint8)
        self.rgb[m] = pal[idx]
        self.alpha[m] = 255

    def paint(self):
        for i, s in enumerate(self.surfaces):
            m = self.surf == i
            if not m.any():
                continue
            k = s["kind"]
            if k == "sand":
                continue
            if k == "mouth":
                depth = (self.Y[m] - PASS_END) / 52.0
                self.put(m, DARK, (3 - depth * 4).astype(int))
                continue
            if k == "cut":
                self.put(m, STONE, np.full(m.sum(), 1))
                continue
            if k in ("podium", "parapet", "back", "riser", "attic"):
                self.paint_face(m, s)
            else:
                self.paint_top(m, s)

    def light_of(self, th):
        # The wall's face looks towards the middle; light from the upper left.
        nx, ny = -np.cos(th), -np.sin(th)
        return nx * -0.62 + ny * -0.78

    def paint_face(self, m, s):
        k = s["kind"]
        th, arc, hgt = self.face_coords(m, s["d"], s["z0"], s["z1"])
        f = (hgt - s["z0"]) / (s["z1"] - s["z0"])
        lit = self.light_of(th)
        base = 3.0 + lit * 1.4
        col = STONE
        if k == "podium":
            course = np.floor(hgt / 14.0).astype(int)
            off = (course % 2) * 17
            block = np.floor((arc + off) / 34.0).astype(int)
            n = hsh(block, course, 1)
            t = base + (n - 0.5) * 0.9 - (1 - f) * 0.5
            # joints: the course line darker, the block's top edge lighter
            jy = (hgt % 14.0) < 1.0
            jx = ((arc + off) % 34.0) < 1.0
            top = ((hgt % 14.0) > 12.6)
            t = np.where(top, t + 1, t)
            t = np.where(jy | jx, 1.0, t)
            # a footing of big blocks, darker and stained near the sand
            t = np.where(hgt < 6, np.minimum(t, 2.0), t)
            idx = np.clip(np.round(t), 0, 6).astype(int)
            self.put(m, col, idx)
            self.gates(m, th, arc, hgt)
            self.wear(m, arc, hgt)
            return
        if k == "parapet":
            # A moulded band: a bright lip on top, a shadow under it.
            t = np.where(f > 0.7, base + 1.6, np.where(f < 0.3, base - 1.2, base + 0.4))
            self.put(m, col, np.clip(np.round(t), 0, 6).astype(int))
            return
        if k == "back":
            course = np.floor((hgt - s["z0"]) / 8.0).astype(int)
            block = np.floor((arc + (course % 2) * 11) / 22.0).astype(int)
            t = base - 0.6 + (hsh(block, course, 3) - 0.5) * 0.8
            t = np.where(((arc + (course % 2) * 11) % 22.0) < 1.0, 1.0, t)
            self.put(m, col, np.clip(np.round(t), 0, 6).astype(int))
            self.doors(m, th, arc, hgt, s)
            return
        if k == "riser":
            aisle = self.in_aisle(th, s["d"])
            t = base - 1.0 + np.where(f > 0.8, 0.8, 0.0)
            t = np.where(aisle, base - 0.2 + np.where(((hgt - s["z0"]) % 6.5) < 1.2, -1.2, 0.4), t)
            self.put(m, col, np.clip(np.round(t), 0, 6).astype(int))
            return
        if k == "attic":
            hh = hgt - s["z0"]
            t = base - 0.4 + np.where(hh > ATTIC - 6, 1.0, 0.0) + np.where(hh < 4, -0.8, 0.0)
            # arched windows into the dark
            u = (arc % 46.0) - 23.0
            win = (np.abs(u) < 8) & (hh > 10) & (hh < 30 + np.sqrt(np.maximum(0, 64 - u * u)) * 0.9)
            rim = (np.abs(u) < 10) & (hh > 8) & (hh < 32 + np.sqrt(np.maximum(0, 100 - u * u)) * 0.9) & ~win
            t = np.where(rim, base + 0.9, t)
            idx = np.clip(np.round(t), 0, 6).astype(int)
            self.put(m, col, idx)
            w = np.zeros_like(m)
            w[m] = win
            self.put(w, DARK, np.full(w.sum(), 1))
            return

    def in_aisle(self, th, d):
        deg = np.degrees(th) % 360.0
        arc_per_deg = math.pi / 180.0 * (A0 + B0 + 2 * d) / 2.0
        hit = np.zeros(deg.shape, bool)
        for a in AISLES:
            diff = (deg - a + 180.0) % 360.0 - 180.0
            hit |= np.abs(diff * arc_per_deg) < 9.0
        return hit

    def gates(self, m, th, arc, hgt):
        """Beast gates in the podium wall: a dark arch with iron bars and a
        ring of voussoirs."""
        for ang, half in GATES:
            ga = math.radians(ang) * (A0 + B0) / 2.0
            u = arc - ga
            tall = H_POD - 14
            spring = tall - half * 0.8
            open_ = (np.abs(u) < half) & ((hgt < spring) | (hgt < spring + np.sqrt(np.maximum(0, half * half - u * u)) * 0.8))
            ring_ = (np.abs(u) < half + 5) & ((hgt < spring + 4) | (hgt < spring + 4 + np.sqrt(np.maximum(0, (half + 5) ** 2 - u * u)) * 0.8)) & ~open_
            keystone = (np.abs(u) < 4) & ring_ & (hgt > spring + half * 0.6)
            voussoir = (np.round(np.degrees(np.arctan2(hgt - spring, u)) / 18) % 2 == 0)
            sel = np.zeros_like(m)
            sel[m] = ring_
            idx = np.where(voussoir, 5, 4)[ring_]
            idx = np.where(keystone[ring_], 6, idx)
            self.put(sel, STONE, idx)
            sel = np.zeros_like(m)
            sel[m] = open_
            depth = np.clip((hgt[open_]) / (spring + half), 0, 1)
            self.put(sel, DARK, (depth * 2.5).astype(int))
            bars = open_ & (np.abs(((u + 300) % 7.0) - 3.5) < 1.0)
            cross = open_ & (np.abs((hgt % 13.0) - 6) < 0.8)
            sel = np.zeros_like(m)
            sel[m] = bars | cross
            shade = np.where(((u + 300) % 7.0)[bars | cross] < 3.5, 2, 1)
            self.put(sel, IRON, shade)
            # rust and blood dragged out under the bars
            drag = (np.abs(u) < half - 2) & (hgt < 4) & (hsh(np.floor(u).astype(int), np.floor(hgt).astype(int), 9) > 0.45)
            sel = np.zeros_like(m)
            sel[m] = drag
            self.put(sel, BLOOD, np.full(sel.sum(), 1))

    def doors(self, m, th, arc, hgt, s):
        """Doorways in the wall behind the walkway, where the stairs start."""
        hh = hgt - s["z0"]
        sel_door = np.zeros(arc.shape, bool)
        for a in AISLES:
            if not (190 < a < 350):
                continue
            ga = math.radians(a - 360) * (A0 + B0 + 2 * s["d"]) / 2.0
            u = arc - ga
            sel_door |= (np.abs(u) < 7) & (hh < BACK - 3)
        sel = np.zeros_like(m)
        sel[m] = sel_door
        self.put(sel, DARK, np.full(sel.sum(), 2))

    def wear(self, m, arc, hgt):
        """Blood splashed up the podium, streaks down it, moss in the
        joints near the sand, cracks."""
        a = np.floor(arc / 4.0).astype(int)
        h = np.floor(hgt / 4.0).astype(int)
        n = hsh(a, h, 21)
        zone = np.floor(arc / 40.0).astype(int)
        splash_zone = hsh(zone, np.zeros_like(a), 22) > 0.55
        # one splash per zone: a ragged fan up from the foot
        centre = (zone + 0.3 + 0.4 * hsh(zone, np.ones_like(a), 25)) * 40.0
        reach = 10 + 12 * hsh(zone, np.full_like(a, 2), 26)
        du = np.abs(arc - centre)
        splash = splash_zone & (hgt < reach - du * 0.9 + n * 4) & (du < 12 + n * 3)
        streak_col = hsh(np.floor(arc).astype(int), np.zeros_like(a), 23) > 0.93
        streak = streak_col & splash_zone & (hgt < 30 * hsh(np.floor(arc).astype(int), np.ones_like(a), 24) + 6)
        moss = (hgt < 5) & (n > 0.6) & ~splash_zone
        for mask, cols, t in ((splash, BLOOD, 1), (streak, BLOOD, 0), (moss, MOSS, 1)):
            sel = np.zeros_like(m)
            sel[m] = mask
            # keep the gates' own pixels
            sel &= ~np.isin(self.rgb[..., 0], [c[0] for c in DARK + IRON]) | ~sel
            self.put(sel, cols, np.full(sel.sum(), t))

    def paint_top(self, m, s):
        k = s["kind"]
        dd, th, arc = self.top_coords(m, s["d0"], s["d1"], s["z"])
        depth = (dd - s["d0"]) / max(1.0, s["d1"] - s["d0"])
        if k == "ptop":
            t = np.where(depth < 0.35, 6, 5)
            self.put(m, STONE, t)
            return
        if k == "cap":
            self.put(m, STONE, np.where(depth < 0.3, 5, 3))
            return
        if k == "walk":
            row = np.floor((dd - s["d0"]) / 14.0).astype(int)
            slab = np.floor((arc + row * 13) / 26.0).astype(int)
            n = hsh(slab, row, 5)
            t = 3.4 + (n - 0.5) * 1.2 - np.where(depth > 0.82, 1.4, 0.0) + np.where(depth < 0.12, -1.0, 0.0)
            j = (((arc + row * 13) % 26.0) < 1.0) | (((dd - s["d0"]) % 14.0) < 1.0)
            t = np.where(j, 1.5, t)
            self.put(m, FLAG, np.clip(np.round(t), 0, 6).astype(int))
            return
        # A tier of seats: a bright front lip, a long slab, a shadow at the
        # back under the riser of the tier above. Aisles are stairs.
        aisle = self.in_aisle(th, dd)
        slab = np.floor((arc + s["k"] * 17) / 30.0).astype(int)
        n = hsh(slab, np.full(slab.shape, s["k"]), 7)
        t = 3.6 + (n - 0.5) * 0.9
        t = np.where(depth < 0.14, 5.2, t)
        t = np.where(depth > 0.78, 2.2, t)
        t = np.where(((arc + s["k"] * 17) % 30.0) < 1.0, 2.0, t)
        st = np.where(((dd - s["d0"]) % (SEAT / 2.0)) < 2.2, 5.0, 3.0)
        t = np.where(aisle, st, t)
        # aisle edges
        edge = self.in_aisle(th, dd) & ~self._aisle_core(th, dd)
        t = np.where(edge, 1.5, t)
        self.put(m, STONE, np.clip(np.round(t), 0, 6).astype(int))

    def _aisle_core(self, th, d):
        deg = np.degrees(th) % 360.0
        arc_per_deg = math.pi / 180.0 * (A0 + B0 + 2 * d) / 2.0
        hit = np.zeros(deg.shape, bool)
        for a in AISLES:
            diff = (deg - a + 180.0) % 360.0 - 180.0
            hit |= np.abs(diff * arc_per_deg) < 8.0
        return hit

    def lines(self):
        """A 1 px coloured line where one surface meets another below it
        (under each lip), round the attic's top and round the sand."""
        s = self.surf
        kinds = np.array([x["kind"] for x in self.surfaces] + ["none"])
        k = kinds[s]
        clear = (k == "sand") | (s < 0)
        up = np.zeros_like(s)
        up[1:] = s[:-1]
        up[0] = -1
        face = np.isin(k, ["podium", "parapet", "back", "riser", "attic"])
        edge = face & (up != s) & ~clear
        self.rgb[edge] = LINE
        # the outer silhouette and the rim round the sand
        solid = ~clear
        n = np.zeros_like(solid)
        n[1:] |= clear[:-1]
        n[:-1] |= clear[1:]
        n[:, 1:] |= clear[:, :-1]
        n[:, :-1] |= clear[:, 1:]
        rim = solid & n
        self.rgb[rim] = LINE
        self.alpha[rim] = 255

    def image(self):
        a = np.dstack([self.rgb, self.alpha])
        return Image.fromarray(a, "RGBA")

    # ------------------------------------------------------------- overlays
    def seat_point(self, k, deg):
        th = math.radians(deg)
        d = WALK + k * SEAT + SEAT * 0.55
        z = H_POD + BACK + k * STEP
        x = (A0 + d) * math.cos(th)
        y = (B0 + d) * math.sin(th) - z * float(v_of(np.array(th)))
        return int(round(x + CX)), int(round(y + CY))

    def court(self):
        """Hooded dead in the seats, eyes lit green."""
        im = Image.new("RGBA", (W_IMG, H_IMG))
        px = im.load()
        robe = [H("1a1424"), H("2a2138"), H("3b304e"), H("514468")]
        line = H("120c18")
        eye, eye_hi = H("5ee89a"), H("c8ffdc")
        rnd = np.random.default_rng(7)
        for k in range(TIERS):
            steps = 70 + k * 6
            for i in range(steps):
                deg = 360.0 * (i + 0.5) / steps
                if rnd.random() > 0.38:
                    continue
                if any(abs((deg - a + 180) % 360 - 180) * math.pi / 180 * (A0 + B0) / 2 < 12 for a in AISLES):
                    continue
                gx, gy = self.seat_point(k, deg)
                if abs(gx - CX) < PASS_HALF + 14 and gy > CY:
                    continue        # the gate passage and its tunnel
                x, y = self.seat_point(k, deg)
                far = math.sin(math.radians(deg)) < 0.25
                self._ghost(px, x, y, robe, line, eye, eye_hi, far, rnd)
        return im

    def _ghost(self, px, x, y, robe, line, eye, eye_hi, far, rnd):
        # a hood over a slumped robe, 9 wide and 12 tall (from behind on the
        # near side: no face, just the hood)
        rows = ["   ###   ", "  #####  ", " ####### ", " ##...## ", " ##...## ", "  #####  ",
                " ####### ", "#########", "#########", "#########", " ####### ", "  #####  "]
        w = len(rows[0])
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c == " ":
                    continue
                X, Y = x - w // 2 + i, y - len(rows) + j
                if not (0 <= X < W_IMG and 0 <= Y < H_IMG):
                    continue
                if c == "." and far:
                    col = robe[0]
                else:
                    shade = 3 if i < 3 and j < 7 else (2 if i < 6 else 1)
                    if j > 8:
                        shade -= 1
                    col = robe[max(0, shade)]
                px[X, Y] = col + (255,)
        # outline
        pts = []
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c != " ":
                    pts.append((i, j))
        solid = set(pts)
        for i, j in pts:
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (i + di, j + dj) not in solid and 0 <= i + di < w + 1:
                    X, Y = x - w // 2 + i + di, y - len(rows) + j + dj
                    if 0 <= X < W_IMG and 0 <= Y < H_IMG and px[X, Y][3] == 0:
                        px[X, Y] = line + (255,)
        if far:
            ey = y - len(rows) + 4
            for ex in (x - 1, x + 1):
                px[ex, ey] = eye_hi + (255,)
                px[ex, ey + 1] = eye + (255,)

    def banners(self):
        """Long banners down the attic over the far stands, and two on the
        podium wall between the gates. Pale: the game tints them."""
        im = Image.new("RGBA", (W_IMG, H_IMG))
        dr = ImageDraw.Draw(im)
        cloth = [(92, 92, 98), (138, 138, 144), (184, 184, 188), (226, 226, 228)]
        line = (52, 50, 60)
        pole = [(70, 58, 52), (118, 98, 80)]
        z_top = self.top_z
        for deg in range(-170, -5, 20):
            th = math.radians(deg)
            d = self.end_d - 10
            x = (A0 + d) * math.cos(th) + CX
            y = (B0 + d) * math.sin(th) - z_top * float(v_of(np.array(th))) + CY
            self._banner(dr, int(x), int(y) - 4, 14, 56, cloth, line, pole)
        for deg in (-67.5, -112.5):
            th = math.radians(deg)
            x = A0 * math.cos(th) + CX
            y = B0 * math.sin(th) - (H_POD + 4) * float(v_of(np.array(th))) + CY
            self._banner(dr, int(x), int(y), 16, 46, cloth, line, pole)
        return im

    def _banner(self, dr, x, y, w, h, cloth, line, pole):
        left = x - w // 2
        # the cloth with a torn foot of three points
        pts = [(left, y), (left + w, y), (left + w, y + h - 6), (left + w * 5 // 6, y + h - 2),
               (left + w * 2 // 3, y + h - 7), (left + w // 2, y + h), (left + w // 3, y + h - 7),
               (left + w // 6, y + h - 3), (left, y + h - 6)]
        dr.polygon(pts, fill=cloth[2] + (255,), outline=line + (255,))
        dr.rectangle([left + 1, y + 1, left + 3, y + h - 8], fill=cloth[3] + (255,))
        dr.rectangle([left + w - 4, y + 1, left + w - 2, y + h - 8], fill=cloth[1] + (255,))
        # a fold down the middle
        dr.line([(x + 2, y + 3), (x + 2, y + h - 6)], fill=cloth[1] + (255,))
        # the sigil: a crown over a skull
        cy = y + h // 3
        dr.polygon([(x - 4, cy), (x - 4, cy - 5), (x - 2, cy - 3), (x, cy - 6), (x + 2, cy - 3), (x + 4, cy - 5), (x + 4, cy)],
                   fill=cloth[0] + (255,))
        dr.rectangle([x - 3, cy + 2, x + 3, cy + 7], fill=cloth[0] + (255,))
        dr.point([(x - 1, cy + 4), (x + 1, cy + 4)], fill=cloth[3] + (255,))
        # the pole
        dr.rectangle([left - 3, y - 2, left + w + 2, y], fill=pole[0] + (255,))
        dr.line([(left - 2, y - 2), (left + w + 1, y - 2)], fill=pole[1] + (255,))


def main():
    a = Arena().build()
    if len(sys.argv) > 2 and sys.argv[1] == "--preview":
        im = Image.new("RGBA", (W_IMG, H_IMG), (196, 170, 120, 255))
        im.alpha_composite(a.image())
        im.alpha_composite(a.banners())
        im.alpha_composite(a.court())
        im.save(sys.argv[2])
        print("preview:", sys.argv[2])
        return
    os.makedirs(OUT, exist_ok=True)
    a.image().save(os.path.join(OUT, "arena_inside.png"), optimize=True)
    a.banners().save(os.path.join(OUT, "arena_banners.png"), optimize=True)
    a.court().save(os.path.join(OUT, "arena_court.png"), optimize=True)
    print("centre", CX, CY, "size", W_IMG, H_IMG)


if __name__ == "__main__":
    main()
