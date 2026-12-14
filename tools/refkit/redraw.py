"""Redraw one cut-out (tools/refkit/cut.py) as real pixel art at the game's
pixel size, with the target picture as the template.

    python3 tools/refkit/redraw.py CUTS_DIR OUT_DIR name [colours]

1. The cut-out's colours are reduced to a palette of the piece's own
   (k-means in Lab, `colours` of them, default 20).
2. Each art pixel (SCALE picture pixels square) takes the palette colour
   that wins a vote of the picture pixels round its centre, the nearer the
   centre the bigger the vote (no averaging, so no blur and no invented
   colours); it is solid when most of its vote is.
3. The silhouette's edge gets the picture's near-black outline where the
   picture has it, and lone pixels that match none of their neighbours
   are folded into the colour around them.

Writes OUT_DIR/<name>.png (the sprite), OUT_DIR/<name>_palette.txt and
OUT_DIR/<name>_cmp.png (the picture's crop beside the redraw, same size).

This is a MEASURING tool, not a way to make game art: the user rejected
automatic downscales. Use its output only to check size and to borrow a
palette; the sprite itself is drawn by hand, pixel by pixel (see
.claude/skills/hth-dusk-forest-style). compare() is reused by compare.py.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pieces import REF  # noqa: E402

SCALE = 1672 / 640          # picture pixels per art pixel: the picture is one game screen, 640 x 360


def lab(rgb):
    """sRGB 0..255 (N x 3) -> CIE Lab."""
    c = rgb / 255.0
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ m.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])], 1)


def kmeans(x, k, seed=1, iters=40, weight=None):
    """Weighted k-means (k-means++ start). Returns centres and labels."""
    rng = np.random.default_rng(seed)
    wgt = np.ones(len(x)) if weight is None else weight
    cent = x[rng.choice(len(x), 1, p=wgt / wgt.sum())]
    for _ in range(1, k):
        d = ((x[:, None] - cent[None]) ** 2).sum(2).min(1) * wgt
        cent = np.vstack([cent, x[rng.choice(len(x), 1, p=d / d.sum())]])
    for _ in range(iters):
        lbl = ((x[:, None] - cent[None]) ** 2).sum(2).argmin(1)
        new = np.array([np.average(x[lbl == i], 0, wgt[lbl == i]) if (lbl == i).any() else cent[i]
                        for i in range(k)])
        if np.allclose(new, cent):
            break
        cent = new
    return cent, lbl


def palette(px, k, seed=3):
    """k colours for these pixels. Colours are binned and each bin counts by
    the square root of its size, so small bright accents (lit needles, a
    glowing window) get colours of their own instead of being averaged
    into the large dark masses."""
    q = (px // 4).astype(int)
    keys, inv, counts = np.unique(q[:, 0] * 65536 + q[:, 1] * 256 + q[:, 2], return_inverse=True,
                                  return_counts=True)
    means = np.zeros((len(keys), 3))
    np.add.at(means, inv, px)
    means /= counts[:, None]
    cent, lbl = kmeans(lab(means), k, seed, weight=np.sqrt(counts))
    pal = []
    for i in range(k):
        sel = lbl == i
        pal.append(np.average(means[sel], 0, counts[sel]) if sel.any() else [0, 0, 0])
    return np.array(pal)


def _lin(c):
    c = c / 255.0
    return np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)


def _srgb(c):
    return np.clip(np.where(c > 0.0031308, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055, 12.92 * c), 0, 1) * 255


def shrink(img, scale=SCALE, sharpen=True):
    """The cut-out averaged down to art pixels: (H x W x 3 colours, H x W solid)."""
    from PIL import ImageFilter
    src = img.filter(ImageFilter.UnsharpMask(radius=2, percent=120, threshold=2)) if sharpen else img
    a = np.asarray(src).astype(float)
    solid = np.asarray(img)[..., 3] > 127
    h, w = solid.shape
    W, H = int(round(w / scale)), int(round(h / scale))
    L = _lin(a[..., :3]) * solid[..., None]
    im = np.zeros((H, W, 3))
    cover = np.zeros((H, W))
    for j in range(H):
        y0 = int(round(j * scale))
        y1 = max(int(round((j + 1) * scale)), y0 + 1)
        for i in range(W):
            x0 = int(round(i * scale))
            x1 = max(int(round((i + 1) * scale)), x0 + 1)
            s = solid[y0:y1, x0:x1]
            cover[j, i] = s.mean() if s.size else 0
            if s.any():
                im[j, i] = L[y0:y1, x0:x1].reshape(-1, 3).sum(0) / s.sum()
    return _srgb(im), cover >= 0.5


def nearest(px, pal):
    return ((lab(px)[:, None] - lab(pal)[None]) ** 2).sum(2).argmin(1)


def redraw(img, k=20, scale=SCALE, seed=3, sigma=0.55):
    """Palette from the cut-out's own pixels; each art pixel takes the
    palette colour that wins a vote of the picture pixels around its centre
    (weighted by nearness to the centre), so strokes stay crisp."""
    full = np.asarray(img).astype(float)
    solid = full[..., 3] > 127
    px = full[..., :3][solid]
    pal = palette(px, k, seed)
    idx = np.full(solid.shape, -1)
    idx[solid] = nearest(px, pal)
    h, w = solid.shape
    H, W = int(round(h / scale)), int(round(w / scale))
    out = np.full((H, W), -1)
    for j in range(H):
        cy = (j + 0.5) * scale
        y0, y1 = max(0, int(cy - scale)), min(h, int(cy + scale) + 1)
        for i in range(W):
            cx = (i + 0.5) * scale
            x0, x1 = max(0, int(cx - scale)), min(w, int(cx + scale) + 1)
            yy, xx = np.mgrid[y0:y1, x0:x1]
            wgt = np.exp(-((xx + 0.5 - cx) ** 2 + (yy + 0.5 - cy) ** 2) / (2 * (sigma * scale) ** 2))
            cell = idx[y0:y1, x0:x1]
            on = cell >= 0
            if (wgt * on).sum() < 0.5 * wgt.sum():
                continue
            out[j, i] = np.bincount(cell[on], weights=wgt[on], minlength=k).argmax()
    return out, pal


def tidy(out, pal, outline=True):
    """Lone pixels join their neighbours; the silhouette edge is outlined
    with the palette's darkest colour wherever the picture is dark there."""
    H, W = out.shape
    lum = pal @ np.array([0.299, 0.587, 0.114])
    ink = int(lum.argmin())
    o = out.copy()
    for j in range(H):
        for i in range(W):
            c = out[j, i]
            if c < 0:
                continue
            n = [out[y, x] for y, x in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)) if 0 <= y < H and 0 <= x < W]
            n8 = n + [out[y, x] for y, x in ((j - 1, i - 1), (j - 1, i + 1), (j + 1, i - 1), (j + 1, i + 1))
                      if 0 <= y < H and 0 <= x < W]
            if c not in n8 and len([v for v in n if v >= 0]) >= 3:
                vals, counts = np.unique([v for v in n if v >= 0], return_counts=True)
                o[j, i] = vals[counts.argmax()]
    if outline:
        for j in range(H):
            for i in range(W):
                if o[j, i] < 0:
                    continue
                edge = any(not (0 <= y < H and 0 <= x < W) or o[y, x] < 0
                           for y, x in ((j - 1, i), (j + 1, i), (j, i - 1), (j, i + 1)))
                if edge and lum[o[j, i]] < lum.max() * 0.45:
                    o[j, i] = ink
    return o


def pop(pal, sat=1.15, contrast=1.08):
    """A pixel artist's lift: shrinking a picture loses local contrast, so the
    palette gets a little more saturation and contrast (hue kept)."""
    import colorsys
    out = []
    for r, g, b in pal / 255.0:
        h, l, s = colorsys.rgb_to_hls(r, g, b)
        l = min(1, max(0, 0.5 + (l - 0.5) * contrast)) if l > 0.08 else l
        out.append(colorsys.hls_to_rgb(h, l, min(1, s * sat)))
    return np.array(out) * 255


def to_image(out, pal):
    H, W = out.shape
    rgba = np.zeros((H, W, 4), np.uint8)
    m = out >= 0
    rgba[m, :3] = pal[out[m]].astype(np.uint8)
    rgba[m, 3] = 255
    return Image.fromarray(rgba, "RGBA")


def compare(name, sprite, cuts, z=6):
    """The picture's crop (scaled to the sprite's size x z) beside the sprite."""
    meta = json.load(open(os.path.join(cuts, "pieces.json")))[name]
    cut = Image.open(os.path.join(cuts, name + ".png"))
    ax, ay = meta["at"]
    ref = Image.open(REF).convert("RGB")
    pad = 6
    crop = ref.crop((ax - pad, ay - pad, ax + cut.width + pad, ay + cut.height + pad))
    W = (sprite.width + 4) * z
    H = (sprite.height + 4) * z
    left = crop.resize((W, H), Image.LANCZOS)
    bg = Image.new("RGBA", (sprite.width + 4, sprite.height + 4), (60, 62, 46, 255))
    bg.alpha_composite(sprite, (2, 2))
    right = bg.resize((W, H), Image.NEAREST)
    from PIL import ImageDraw
    both = Image.new("RGB", (W * 2 + 8, H + 22), (24, 22, 28))
    both.paste(left, (0, 22))
    both.paste(right.convert("RGB"), (W + 8, 22))
    d = ImageDraw.Draw(both)
    d.text((6, 5), "your picture", fill=(230, 225, 210))
    d.text((W + 14, 5), "drawn sprite, %d x %d px" % sprite.size, fill=(230, 225, 210))
    return both


def main(cuts, out_dir, name, k=20):
    os.makedirs(out_dir, exist_ok=True)
    img = Image.open(os.path.join(cuts, name + ".png"))
    out, pal = redraw(img, k)
    out = tidy(out, pal)
    pal = pop(pal)
    sprite = to_image(out, pal)
    sprite.save(os.path.join(out_dir, name + ".png"))
    with open(os.path.join(out_dir, name + "_palette.txt"), "w") as f:
        for i, c in enumerate(pal):
            f.write("%d %02x%02x%02x\n" % (i, *[int(v) for v in c]))
    compare(name, sprite, cuts).save(os.path.join(out_dir, name + "_cmp.png"))
    print(name, sprite.size)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 20)
