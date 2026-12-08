"""Cuts the trailer together from the recorded shots, the game's title art
and the score, following timeline.py.

    python3 tools/trailer/edit.py <shots_dir> <score.wav> <out.mp4> [--from S --to S] [--every N]

Each output frame: source frame (or the vista / title drawn here) -> slow
push-in -> colour grade -> bloom -> vignette -> flashes -> text -> film
grain -> 2.39:1 letterbox. Frames go to ffmpeg as raw RGB.
"""
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T  # noqa: E402

W, H = 1920, 1080
BAR = int(round((H - W / 2.39) / 2))  # 138 px top and bottom
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(ROOT, "assets")
FONT_TITLE = os.path.join(ASSETS, "fonts", "almendra-regular.woff2")
FONT_BOLD = os.path.join(ASSETS, "fonts", "almendra-bold.woff2")
FONT_SMALL = os.path.join(ASSETS, "fonts", "alegreya.ttf")
SHOTS_DIR = ""
MONTAGE_IN = {}

# --- grades: (lift rgb, gain rgb, saturation, contrast, gamma) ---------------
GRADES = {
    "night": ((0.02, 0.03, 0.07), (0.86, 0.94, 1.10), 0.78, 1.10, 1.05),
    "warm": ((0.03, 0.02, 0.0), (1.08, 1.00, 0.86), 1.08, 1.06, 0.98),
    "dusk": ((0.04, 0.01, 0.04), (1.10, 0.92, 0.88), 1.02, 1.10, 1.02),
    "gold": ((0.03, 0.015, 0.0), (1.10, 0.98, 0.82), 1.02, 1.10, 1.02),
    "storm": ((0.01, 0.03, 0.05), (0.86, 0.95, 1.04), 0.62, 1.16, 1.06),
    "fire": ((0.04, 0.01, 0.0), (1.14, 0.92, 0.78), 1.12, 1.12, 1.0),
    "cold": ((0.02, 0.04, 0.07), (0.90, 0.98, 1.10), 0.75, 1.08, 1.0),
    "bloodnight": ((0.04, 0.005, 0.01), (1.45, 0.78, 0.80), 0.95, 1.12, 0.86),
    "blood": ((0.03, 0.0, 0.005), (1.08, 0.62, 0.64), 1.0, 1.28, 1.32),
}


def grade(img, name):
    lift, gain, sat, con, gam = GRADES.get(name, GRADES["warm"])
    x = img
    luma = x @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    x = luma[..., None] + (x - luma[..., None]) * sat
    x = (x - 0.5) * con + 0.5
    x = np.clip(x, 0, 1) ** gam
    x = x * np.array(gain, dtype=np.float32) + np.array(lift, dtype=np.float32) * (1 - x)
    return np.clip(x, 0, 1)


def bloom(img, threshold=0.72, strength=0.35):
    small = Image.fromarray((img * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR)
    s = np.asarray(small, dtype=np.float32) / 255.0
    s = np.clip((s - threshold) / (1 - threshold), 0, 1)
    glow = Image.fromarray((s * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
    glow = np.asarray(glow.resize((W, H), Image.BILINEAR), dtype=np.float32) / 255.0
    return 1 - (1 - img) * (1 - glow * strength)


_VIGNETTE = None


def vignette():
    global _VIGNETTE
    if _VIGNETTE is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2 * 0.75)
        _VIGNETTE = (1 - 0.42 * np.clip(d - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)
    return _VIGNETTE


_GRAIN = None


def grain(frame_no):
    global _GRAIN
    if _GRAIN is None:
        rng = np.random.default_rng(3)
        tiles = []
        for _ in range(6):
            g = rng.standard_normal((H // 2, W // 2)).astype(np.float32)
            g = np.asarray(Image.fromarray(((g * 0.25 + 0.5).clip(0, 1) * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), dtype=np.float32) / 255.0 - 0.5
            tiles.append(g[..., None])
        _GRAIN = tiles
    return _GRAIN[frame_no % len(_GRAIN)]


def to_img(arr):
    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8))


def load_frame(source, second):
    index = max(0, int(round(second * T.FPS)))
    folder = os.path.join(SHOTS_DIR, source)
    path = os.path.join(folder, "f%08d.png" % index)
    while not os.path.exists(path) and index > 0:
        index -= 1
        path = os.path.join(folder, "f%08d.png" % index)
    return Image.open(path).convert("RGB")


def push(im, k, amount):
    """A slow push-in: scale about the centre by 1 + amount * k."""
    s = 1 + amount * k
    w, h = W / s, H / s
    box = ((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2)
    return im.resize((W, H), Image.BICUBIC, box=box)


# --- the night vista, from the title screen's four layers ---------------------
_VISTA = None


def vista_layers():
    global _VISTA
    if _VISTA is None:
        layers = []
        for name in ["title_sky", "title_far", "title_hills", "title_woods"]:
            im = Image.open(os.path.join(ASSETS, "ui", name + ".png")).convert("RGBA")
            if im.size != (640, 240):
                im = im.resize((640, 240), Image.NEAREST)
            layers.append(im.resize((640 * 4, 240 * 4), Image.NEAREST))
        _VISTA = layers
    return _VISTA


def draw_vista(k, t):
    """k: 0..1 through the shot. Parallax push-in across the four layers."""
    layers = vista_layers()
    canvas = Image.new("RGBA", (W, H), (8, 9, 18, 255))
    # Visible picture height inside the letterbox.
    ph = H - 2 * BAR
    for depth, layer in enumerate(layers):
        # Deeper layers move less. Scale 0.86 -> 0.94 of 4x, more for near layers.
        zoom = 0.84 + (0.05 + 0.035 * depth) * k
        lw, lh = int(layer.width * zoom), int(layer.height * zoom)
        im = layer.resize((lw, lh), Image.BILINEAR)
        x = (W - lw) / 2 - (40 + 25 * depth) * k + 30
        y = BAR + ph - lh + 40 + (12 + 10 * depth) * k
        canvas.alpha_composite(im, (int(x), int(y)))
        if depth == 1:
            canvas = add_fog(canvas, t, y + lh * 0.55, 0.35)
    canvas = add_fog(canvas, t * 1.4 + 3, BAR + ph * 0.78, 0.4)
    return canvas.convert("RGB")


_FOG = None


def add_fog(canvas, t, y, alpha):
    global _FOG
    if _FOG is None:
        rng = np.random.default_rng(11)
        base = rng.random((12, 64)).astype(np.float32)
        fog = Image.fromarray((base * 255).astype(np.uint8)).resize((W * 2, 360), Image.BICUBIC)
        fog = fog.filter(ImageFilter.GaussianBlur(18))
        f = np.asarray(fog, dtype=np.float32) / 255.0
        yy = np.linspace(-1, 1, 360)[:, None]
        f = f * np.exp(-(yy ** 2) * 3.0)
        _FOG = f
    shift = int(t * 60) % W
    f = _FOG[:, shift:shift + W]
    layer = np.zeros((H, W, 4), dtype=np.float32)
    top = int(y - 180)
    a, b = max(top, 0), min(top + 360, H)
    if b <= a:
        return canvas
    layer[a:b, :, :3] = np.array([0.55, 0.6, 0.75], dtype=np.float32)
    layer[a:b, :, 3] = f[a - top:b - top] * alpha
    fog_img = Image.fromarray((layer * 255).astype(np.uint8), "RGBA")
    canvas.alpha_composite(fog_img)
    return canvas


# --- the title ------------------------------------------------------------------
_LOGO = None


def logo():
    global _LOGO
    if _LOGO is None:
        im = Image.open(os.path.join(ASSETS, "ui", "logo.png")).convert("RGBA")
        a = np.asarray(im).astype(int)
        heart = np.zeros(a.shape[:2], dtype=bool)
        heart[10:25, 162:181] = (a[10:25, 162:181, 3] > 0) & (a[10:25, 162:181, 0] > 150) & (a[10:25, 162:181, 1] < 170)
        gem = np.zeros(a.shape[:2], dtype=bool)
        gem[76:90, 118:132] = (a[76:90, 118:132, 3] > 0) & (a[76:90, 118:132, 0] > 120)
        scale = 5
        big = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        mask = Image.fromarray(((heart | gem) * 255).astype(np.uint8)).resize(big.size, Image.NEAREST)
        _LOGO = (big, mask)
    return _LOGO


class Embers:
    def __init__(self, count=140, seed=5):
        rng = np.random.default_rng(seed)
        self.x = rng.uniform(0, W, count)
        self.y0 = rng.uniform(0, H * 1.6, count)
        self.speed = rng.uniform(40, 140, count)
        self.size = rng.choice([2, 3, 3, 4, 5], count)
        self.phase = rng.uniform(0, 6.28, count)
        self.warm = rng.uniform(0, 1, count)

    def draw(self, canvas, t, alpha=1.0):
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        for i in range(len(self.x)):
            y = (self.y0[i] - self.speed[i] * t) % (H * 1.6) - H * 0.3
            x = self.x[i] + math.sin(t * 1.3 + self.phase[i]) * 18
            flick = 0.6 + 0.4 * math.sin(t * 7 + self.phase[i] * 3)
            c = (255, int(120 + 90 * self.warm[i]), int(50 + 40 * self.warm[i]), int(255 * flick * alpha))
            s = int(self.size[i])
            d.rectangle([x, y, x + s, y + s], fill=c)
        glow = layer.filter(ImageFilter.GaussianBlur(5))
        canvas.alpha_composite(glow)
        canvas.alpha_composite(glow)
        canvas.alpha_composite(layer)
        return canvas


EMBERS = Embers()


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def draw_title(t):
    """t: seconds into the title (from 38.6)."""
    canvas = Image.new("RGBA", (W, H), (6, 4, 8, 255))
    # A dim warm glow behind the logo.
    glow_a = ease((t - 0.2) / 1.6) * 0.55
    big, mask = logo()
    reveal = ease((t - 0.3) / 1.4)
    if glow_a > 0:
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([W / 2 - 700, 250, W / 2 + 700, 650], fill=(120, 30, 40, int(110 * glow_a)))
        canvas.alpha_composite(g.filter(ImageFilter.GaussianBlur(120)))
    canvas = EMBERS.draw(canvas, t + 8.0, alpha=min(1.0, t / 0.8))
    if reveal > 0:
        scale = 1.06 - 0.06 * reveal
        lw, lh = int(big.width * scale), int(big.height * scale)
        im = big.resize((lw, lh), Image.NEAREST if scale == 1.0 else Image.BILINEAR)
        blur = (1 - reveal) * 14
        if blur > 0.3:
            im = im.filter(ImageFilter.GaussianBlur(blur))
        arr = np.asarray(im).astype(np.float32)
        arr[..., 3] *= reveal
        # A light sweep across the letters.
        sweep = (t - 1.6) / 0.9
        if 0 <= sweep <= 1:
            xs = np.arange(lw)[None, :]
            ys = np.arange(lh)[:, None]
            band = np.exp(-(((xs - ys * 0.5) - sweep * (lw + lh * 0.5)) / 40.0) ** 2)
            arr[..., :3] += band[..., None] * 120 * (arr[..., 3:4] / 255.0)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        x, y = (W - lw) // 2, 250 + (big.height - lh) // 2
        canvas.alpha_composite(im, (x, y))
        # The heart beats: a red glow from the heart and the gem, on each beat.
        beat = 0.0
        for at in T.TITLE_BEATS:
            dt = (38.6 + t) - at
            if dt >= 0:
                beat = max(beat, math.exp(-dt * 3.2) + 0.6 * math.exp(-max(dt - 0.27, 0) * 3.2) * (dt > 0.27))
        beat = min(beat, 1.3) * reveal
        if beat > 0.02:
            m = mask.resize((lw, lh), Image.NEAREST)
            hl = Image.new("RGBA", (lw, lh), (255, 70, 100, 0))
            hl.putalpha(m)
            halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            halo.alpha_composite(hl, (x, y))
            wide = halo.filter(ImageFilter.GaussianBlur(26))
            tight = halo.filter(ImageFilter.GaussianBlur(7))
            for layer, k in ((wide, 1.0), (tight, 0.8)):
                a = np.asarray(layer).astype(np.float32)
                a[..., 3] = np.clip(a[..., 3] * beat * k * 2.2, 0, 255)
                canvas.alpha_composite(Image.fromarray(a.astype(np.uint8)))
    # Words.
    abs_t = 38.6 + t
    line_t, line = T.TITLE_LINE
    text(canvas, line, abs_t - line_t, 99, 52, 800, FONT_TITLE, (240, 226, 200), spacing=6)
    for at, small in T.SMALL_LINES:
        text(canvas, small, abs_t - at, 99, 30, 880 + (46 if small.startswith("Solo") else 0), FONT_SMALL, (196, 182, 164), spacing=3)
    out = canvas.convert("RGB")
    fade = ease((T.LENGTH - abs_t) / 0.7)
    if fade < 1:
        out = Image.fromarray((np.asarray(out).astype(np.float32) * fade).astype(np.uint8))
    return out


_FONTS = {}


def font(path, size):
    key = (path, size)
    if key not in _FONTS:
        _FONTS[key] = ImageFont.truetype(path, size)
    return _FONTS[key]


def text(canvas, words, t, length, size, y, path, color, spacing=4, glow=None):
    """Draws `words` centred at height y, t seconds after it starts."""
    if t < 0 or t > length:
        return canvas
    fade_in, fade_out = 0.45, 0.4
    a = ease(t / fade_in) * ease((length - t) / fade_out)
    if a <= 0:
        return canvas
    f = font(path, size)
    # Letters spread slowly apart while the line holds.
    track = spacing + t * 1.6
    widths = [f.getlength(ch) for ch in words]
    total = sum(widths) + track * (len(words) - 1)
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x = (W - total) / 2
    for ch, w in zip(words, widths):
        d.text((x, y), ch, font=f, fill=color + (255,), anchor="lm")
        x += w + track
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    shadow.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(10)))
    sa = np.asarray(shadow).astype(np.float32)
    sa[..., 3] *= 0.85 * a
    canvas.alpha_composite(Image.fromarray(sa.astype(np.uint8)))
    if glow:
        g = Image.new("RGBA", canvas.size, glow + (0,))
        g.putalpha(layer.getchannel("A").filter(ImageFilter.GaussianBlur(14)))
        ga = np.asarray(g).astype(np.float32)
        ga[..., 3] *= a * 0.9
        canvas.alpha_composite(Image.fromarray(ga.astype(np.uint8)))
    la = np.asarray(layer).astype(np.float32)
    la[..., 3] *= a
    canvas.alpha_composite(Image.fromarray(la.astype(np.uint8)))
    return canvas


def shot_at(t):
    for shot in T.SHOTS:
        if shot[0] <= t < shot[1]:
            return shot
    return T.SHOTS[-1]


def render(frame_no):
    t = frame_no / T.FPS
    start, end, source, source_in, opts = shot_at(t)
    local = t - start
    k = local / (end - start)
    if source == "title":
        return np.asarray(draw_title(local), dtype=np.uint8)
    if source == "black":
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        for a, b, words, style in T.TEXT:
            if a <= t <= b and style.startswith("card"):
                color = (236, 222, 196) if style == "card" else (240, 200, 196)
                glow = None if style == "card" else (200, 30, 50)
                text(canvas, words, t - a, b - a, 64, H // 2, FONT_TITLE, color, spacing=5, glow=glow)
        return np.asarray(canvas.convert("RGB"), dtype=np.uint8)
    if source == "vista":
        im = draw_vista(k, local)
    else:
        second = source_in + local
        if "montage" in opts:
            second = MONTAGE_IN.get(opts["montage"], 0.0) + local
        im = load_frame(source, second)
        im = push(im, k, opts.get("zoom", 1.035) - 1)
    x = np.asarray(im, dtype=np.float32) / 255.0
    x = grade(x, opts.get("grade", "warm"))
    x = bloom(x, 0.7, 0.4 if opts.get("grade") in ("fire", "blood", "night") else 0.3)
    x = x * vignette()
    # Fade in from black at the vista.
    if source == "vista":
        x = x * ease(local / 1.0)
    # Flashes.
    flash = 0.0
    if "flash_in" in opts:
        flash = max(flash, math.exp(-local / max(opts["flash_in"], 0.01) * 3.0) * (local < opts["flash_in"] * 3))
    if "flash_out" in opts:
        flash = max(flash, ease((local - (end - start - opts["flash_out"])) / opts["flash_out"]))
    if flash > 0.01:
        # A chromatic fringe rides on the flash.
        shift = int(6 * flash)
        if shift:
            x[..., 0] = np.roll(x[..., 0], shift, axis=1)
            x[..., 2] = np.roll(x[..., 2], -shift, axis=1)
        x = x + (1 - x) * flash
    # Act lines over the footage.
    canvas = None
    for a, b, words, style in T.TEXT:
        if a <= t <= b and style == "act":
            canvas = to_img(x).convert("RGBA")
            # Darken behind the words.
            band = np.zeros((H, W, 4), dtype=np.uint8)
            yy = np.arange(H)[:, None]
            dark = np.exp(-((yy - H / 2) / 120.0) ** 2) * 150 * ease((t - a) / 0.4) * ease((b - t) / 0.4)
            band[..., 3] = dark.astype(np.uint8)
            canvas.alpha_composite(Image.fromarray(band, "RGBA"))
            text(canvas, words, t - a, b - a, 60, H // 2, FONT_TITLE, (244, 232, 210), spacing=5)
    if canvas is not None:
        x = np.asarray(canvas.convert("RGB"), dtype=np.float32) / 255.0
    x = x + grain(frame_no) * 0.045
    x = np.clip(x, 0, 1)
    out = (x * 255).astype(np.uint8)
    out[:BAR] = 0
    out[H - BAR:] = 0
    return out


def main():
    global SHOTS_DIR
    args = sys.argv[1:]
    SHOTS_DIR, score, out = args[0], args[1], args[2]
    first, last, every = 0.0, T.LENGTH, 1
    if "--from" in args:
        first = float(args[args.index("--from") + 1])
    if "--to" in args:
        last = float(args[args.index("--to") + 1])
    if "--every" in args:
        every = int(args[args.index("--every") + 1])
    cues = os.path.join(SHOTS_DIR, "montage", "cues.txt")
    if os.path.exists(cues):
        for i, line in enumerate(open(cues).read().split()):
            MONTAGE_IN[i] = float(line)
    frames = list(range(int(first * T.FPS), int(last * T.FPS), every))
    if out.endswith("/"):
        os.makedirs(out, exist_ok=True)
        with Pool(4, initializer=_init, initargs=(SHOTS_DIR, MONTAGE_IN)) as pool:
            for n, arr in zip(frames, pool.imap(render, frames, chunksize=2)):
                Image.fromarray(arr).save(os.path.join(out, "e%05d.jpg" % n), quality=90)
        return
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(T.FPS), "-i", "-", "-ss", str(first), "-i", score, "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-tune", "film", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           "-c:a", "aac", "-b:a", "320k", "-shortest", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4, initializer=_init, initargs=(SHOTS_DIR, MONTAGE_IN)) as pool:
        for i, arr in enumerate(pool.imap(render, frames, chunksize=2)):
            proc.stdin.write(arr.tobytes())
            if i % 60 == 0:
                print("frame", frames[i], "/", frames[-1], flush=True)
    proc.stdin.close()
    proc.wait()
    print("wrote", out)


def _init(shots_dir, montage_in):
    global SHOTS_DIR
    SHOTS_DIR = shots_dir
    MONTAGE_IN.update(montage_in)


if __name__ == "__main__":
    main()
