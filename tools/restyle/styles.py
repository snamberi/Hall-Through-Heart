"""The same Gloomwood test scene in five candidate styles, for the user to
choose from (the cute look of test_screen.py was turned down):

  1 moody     moody dark fantasy: muted colours, night, light pools from the
              window, a lantern, fireflies and the goblin's eyes
  2 classic   classic 16-bit RPG: saturated, one dark outline round
              everything, a hero about 3 heads tall
  3 rich      rich modern pixel: warm natural colours, more hand-placed
              detail (fence, crates, logs, flowers), a 4-head hero, dappled sun
  4 flat      bold flat: no outlines, few tones, a strong cool palette with
              glowing accents
  5 retro     limited retro palette: the whole view in 16 fixed colours
              (DawnBringer's DB16), dark outlines, a 3-head hero

    python3 tools/restyle/styles.py OUT_DIR [name ...]

writes OUT_DIR/style_<n>_<name>.png at the game's 2x, and style_all.png
(all five at 1x in a grid). Shapes and layout are shared with
test_screen.py; each style changes colour, outline, proportions, detail and
light. Nothing in assets/ is written.
"""
import colorsys
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_screen as T  # noqa: E402


def hls(h):
    r, g, b = T.hexrgb(h)
    return colorsys.rgb_to_hls(r / 255, g / 255, b / 255)


def tohex(hh, l, s):
    r, g, b = colorsys.hls_to_rgb(hh % 1.0, min(1, max(0, l)), min(1, max(0, s)))
    return "%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def toward(hh, target, k):
    """Move hue hh a share k of the short way toward target (both 0..1)."""
    d = (target - hh + 0.5) % 1.0 - 0.5
    return hh + d * k


# A figure about 3 heads tall (classic, flat, retro): smaller eyes, a real neck.
PLAYER_3 = """
.....hhhh.....
...hhHHHHh....
..hHHHhhhhh...
..hHhhhhhhhh..
.hhhhhhhdhhh..
.hhhhhhdSSdS..
.hhhhhdSSSSS..
.dhhhkdSoSSo..
.dhhhkSSoSSoS.
..dhhkkSSSSSs.
...dhkkSSSSS..
....d.kkkss...
......kkk.....
....xxcCCcc...
...xxxcCCccc..
..xxxccCcccCc.
..xxxcccccccC.
..kxxccccccCc.
..k.tTTyttt.s.
....ccccxcc.s.
....cccxxccc..
....ccxxxccc..
.....pP..pP...
.....pP..pP...
.....pP..pP...
.....pp..pp...
.....pp..pp...
....fFf..fFf..
....fff..ffFf.
"""

# A figure about 4 heads tall (moody, rich): a cloak, a narrow face in profile.
PLAYER_4 = """
.....hhhh....
....hHHHhh...
...hHHhhhhh..
...hHhhdSSh..
...hhhdSSoS..
...hhhkSSSSs.
....hhkSSSb..
.....hkkSS...
......kkk....
....xxcCCcc..
...xxxcCCccc.
...xxxcCcccc.
..xxxxccccCc.
..xxxcccccCc.
..xxxcccccCc.
..kxxtTTyttCs
..k.xcccccc.s
....xcccxcc..
....xccxxccc.
....xccx.ccc.
.....pp..pP..
.....pp..pP..
.....pp..pP..
.....pp..pP..
.....pp..pP..
.....pp..pP..
.....pp..pp..
....fFf..fFf.
....fff..ffFf
"""


class Moody(T.Style):
    name = "moody"
    outline = "own"
    player = PLAYER_4
    lantern = True

    def colour(self, h, kind):
        hh, l, s = hls(h)
        if kind == "glow":
            return tohex(toward(hh, 0.14, 0.5), l, s)
        if kind in ("ground", "world"):
            if 0.2 < hh < 0.7:
                hh = toward(hh, 0.55, 0.25)
            s, l = s * 0.55, l * 0.78
            if kind == "ground" and l > 0.45:  # the path and clearing stay dim at night
                l = 0.45 + (l - 0.45) * 0.4
        elif kind == "char":
            hh, s, l = hh, s * 0.7, l * 0.9
            if 0.5 < hh < 0.75:                # the blue tunic becomes a dull green-grey cloak
                hh, s = 0.33, s * 0.6
        elif kind == "monster":
            s, l = s * 0.75, l * 0.85
            if hh < 0.05 or hh > 0.95:         # the red eyes stay hot
                s, l = 1.0, max(l, 0.55)
        elif kind == "dark":
            pass
        return tohex(hh, l, s)

    def post(self, img):
        """Night: the view is dimmed toward blue, then lit by stepped pools
        of light (three bands each, no smooth gradient)."""
        a = np.asarray(img).astype(float)
        H, W = a.shape[:2]
        yy, xx = np.mgrid[0:H, 0:W]
        light = np.zeros((H, W, 3))
        lights = [((255, 137), 60, (1.0, 0.7, 0.35), 1.0),    # the window
                  ((262, 166), 52, (1.0, 0.75, 0.4), 1.0),    # the lantern
                  ((372, 196), 14, (1.0, 0.25, 0.15), 0.7)]   # the goblin's eyes
        for (x, y), _ in [((210, 110), 0), ((350, 140), 0), ((470, 210), 0), ((110, 200), 0),
                          ((540, 250), 0), ((260, 300), 0)]:
            lights.append(((x, y), 13, (0.6, 1.0, 0.55), 0.6))
        for (x, y), r, col, k in lights:
            d = np.hypot(xx - x, (yy - y) * 1.25) / r
            band = np.where(d < 0.35, 1.0, np.where(d < 0.6, 0.7, np.where(d < 0.82, 0.42, np.where(d < 1.0, 0.18, 0.0)))) * k
            light += band[..., None] * np.array(col)
        ambient = np.array([0.42, 0.48, 0.72])
        mult = ambient + light * 0.85
        a[..., :3] = np.clip(a[..., :3] * mult, 0, 255)
        return Image.fromarray(a.astype(np.uint8), "RGBA")


class Classic(T.Style):
    name = "classic"
    outline = "dark"
    dark = "1a1226"
    player = PLAYER_3

    def colour(self, h, kind):
        if kind == "dark":
            return h
        hh, l, s = hls(h)
        if kind in ("ground", "world"):
            if 0.3 < hh < 0.55:                # greens: toward a saturated grass green
                hh = toward(hh, 0.33, 0.6)
                l = l * 0.92
            s = s * (1.1 if kind == "ground" else 1.3)
        else:
            s = s * 1.2
            if 0.5 < hh < 0.75:                # a bright royal-blue tunic
                s = min(1, s * 1.2)
        return tohex(hh, l * 1.02, s)


class Rich(T.Style):
    name = "rich"
    outline = "own"
    player = PLAYER_4
    detail = 2

    def colour(self, h, kind):
        hh, l, s = hls(h)
        if kind in ("ground", "world"):
            if 0.3 < hh < 0.55:                # greens: warm, natural, a little olive
                hh = toward(hh, 0.26, 0.55)
            s, l = s * 0.8, l * 0.95
        elif kind == "char":
            if 0.5 < hh < 0.75:                # a moss-green travelling coat
                hh, s = 0.3, s * 0.55
            if hh < 0.03 or hh > 0.95:         # auburn rather than red hair
                hh, s = 0.04, s * 0.75
        elif kind == "glow":
            hh = toward(hh, 0.14, 0.7)
        return tohex(toward(hh, 0.12, 0.05), l, s)

    def post(self, img):
        """Dappled afternoon sun: a few soft-edged warm patches through the
        canopy and a cool shade under the forest edge, both stepped."""
        a = np.asarray(img).astype(float)
        H, W = a.shape[:2]
        yy, xx = np.mgrid[0:H, 0:W]
        warm = np.zeros((H, W))
        for k in range(9):
            x, y = 60 + T.rnd("sun", k) * 520, 80 + T.rnd("sun", k, 1) * 260
            r = 14 + T.rnd("sun", k, 2) * 16
            d = np.hypot(xx - x, (yy - y) * 1.6) / r
            warm = np.maximum(warm, np.where(d < 0.7, 1.0, np.where(d < 1.0, 0.5, 0.0)))
        mult = 1 + warm[..., None] * np.array([0.10, 0.08, 0.0])
        a[..., :3] = np.clip(a[..., :3] * mult, 0, 255)
        return Image.fromarray(a.astype(np.uint8), "RGBA")


class Flat(T.Style):
    name = "flat"
    outline = "none"
    player = PLAYER_3

    def colour(self, h, kind):
        hh, l, s = hls(h)
        if kind == "glow":
            return tohex(0.86, max(l, 0.7), 1.0)                 # magenta-pink light
        # few tones: snap lightness to three bands per hue
        bands = (0.22, 0.42, 0.66) if kind in ("ground", "world") else (0.25, 0.5, 0.75)
        l = min(bands, key=lambda b: abs(b - l))
        if kind in ("ground", "world"):
            if 0.25 < hh < 0.6:                 # all greens to one deep teal-cyan family
                hh = toward(hh, 0.5, 0.8)
                l = l * 0.75
            elif 0.0 <= hh < 0.12 or hh > 0.9:  # warm browns and roof to a rose-magenta
                hh = toward(hh, 0.95, 0.7)
            s = min(1, s * (0.95 if kind == "ground" else 1.2))
        else:
            if 0.5 < hh < 0.75:                 # a deep red cloak on the hero
                hh, s = 0.98, 0.75
            s = min(1, s * 1.25)
        return tohex(hh, l, s)


DB16 = ["140c1c", "442434", "30346d", "4e4a4e", "854c30", "346524", "d04648", "757161",
        "597dce", "d27d2c", "8595a1", "6daa2c", "d2aa99", "6dc2ca", "dad45e", "deeed6"]


class Retro(T.Style):
    name = "retro"
    outline = "dark"
    dark = "140c1c"
    player = PLAYER_3

    def colour(self, h, kind):
        c = Classic().colour(h, kind)
        if kind == "ground":
            hh, l, s = hls(c)
            c = tohex(hh, l * 0.82, s)
        r, g, b = T.hexrgb(c)
        best = min(DB16, key=lambda c: _dist((r, g, b), T.hexrgb(c)))
        return best


def _dist(a, b):
    # weighted RGB distance (roughly perceptual)
    rm = (a[0] + b[0]) / 2
    dr, dg, db = a[0] - b[0], a[1] - b[1], a[2] - b[2]
    return (2 + rm / 256) * dr * dr + 4 * dg * dg + (2 + (255 - rm) / 256) * db * db


STYLES = [Moody, Classic, Rich, Flat, Retro]
TITLES = {"moody": "1  Moody dark fantasy", "classic": "2  Classic 16-bit RPG", "rich": "3  Rich modern pixel",
          "flat": "4  Bold flat, no outlines", "retro": "5  Limited retro palette (16 colours)"}


def render(style_cls):
    T.STYLE = style_cls()
    try:
        return T.scene()
    finally:
        T.STYLE = T.Style()


def main(out, names):
    os.makedirs(out, exist_ok=True)
    shots = []
    for n, cls in enumerate(STYLES, 1):
        if names and cls.name not in names:
            continue
        img = render(cls)
        img.resize((img.width * 2, img.height * 2), Image.NEAREST).save(
            os.path.join(out, "style_%d_%s.png" % (n, cls.name)))
        shots.append((cls.name, img))
        print("drawn:", cls.name)
    if len(shots) > 1:
        W, H = 640, 360
        grid = Image.new("RGBA", (2 * W + 12, 3 * (H + 24) + 4), (24, 22, 30, 255))
        d = ImageDraw.Draw(grid)
        for k, (name, img) in enumerate(shots):
            x, y = (k % 2) * (W + 12), (k // 2) * (H + 24)
            d.text((x + 6, y + 6), TITLES[name], fill=(235, 230, 220))
            grid.alpha_composite(img, (x, y + 22))
        grid.save(os.path.join(out, "style_all.png"))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".", sys.argv[2:])
