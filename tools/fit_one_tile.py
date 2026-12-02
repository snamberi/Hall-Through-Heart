#!/usr/bin/env python3
"""One tile wide at most: every decoration, piece of furniture and prop is
at most one 44 px tile wide (docs/STYLE_GUIDE.md, section 2); it may be as
tall as it is. Flat things lying on the ground fit their tile both ways.
Trees, houses and structures are the only things allowed to be wider.

A frame already within that is left exactly as drawn. A larger one is
shrunk to fit: its old outline is taken off, each new pixel takes the
colour most of its area has (so colours stay clean, never averaged into
mud), and a fresh outline is drawn round it in the ink. Standing things
keep their foot where it was, centred on the tile; flat things (soil,
rugs, rubble, traps) are centred on the tile itself, which the game shows
them over (Prop.create_decor). Burning props and their fire frames
(fire_props.png) get exactly the same change, so the flames stay put.

Run after the decor, props, chests, banners, turned and fire sheets are
drawn (it is the last step of generate_flora.write_decor_sheet()):

    python3 tools/fit_one_tile.py
"""
import os
import re
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from style.palette import INK, rgb  # noqa: E402

ROOT = os.path.join(HERE, "..")
SPRITES = os.path.join(ROOT, "assets", "sprites")
TILE = 44
F = 64
CENTRE = 32

PROP_GD = open(os.path.join(ROOT, "scripts", "world", "prop.gd")).read()


def _enum(name):
    m = re.search(r"enum %s \{(.*?)\}" % name, PROP_GD, re.S)
    return [x.strip() for x in m.group(1).replace("\n", " ").split(",") if x.strip()]


DECOR = _enum("Decor")
ART = _enum("Art")
TURNED = _enum("Turned")
# Buildings and structures: allowed to be larger than a tile.
BIG_DECOR = {"MANOR", "FARMHOUSE", "STALL", "TENT", "RUINED_TOWER", "CARRIAGE", "BALLISTA", "WAYGATE", "IRON_GATE"}
BIG_ART = {"HOUSE", "CAVE", "PORTAL"}
# Lie on the ground (Prop.FLAT_DECOR): centred on their tile.
FLAT_DECOR = {"FLOOR", "RUBBLE", "BONES", "RUG", "SOIL", "SPIKE_TRAP", "PELT_RUG"}
# Cover their whole tile, so neighbours join into one field (or floor).
FILL_TILE = {"SOIL", "FLOOR"}
DECOR_FIRE_ROWS = {"BRAZIER": 0, "LANTERN": 1, "CANDLES": 2, "TORCH": 3, "WALL_TORCH": 4, "FIREPLACE": 5}
ART_FIRE_ROWS = {"CAMPFIRE": 6, "ALTAR": 7}
TURNED_BASE = {"FENCE_NS": "FENCE", "FENCE_POST": "FENCE", "PALISADE_NS": "PALISADE", "PALISADE_POST": "PALISADE",
               "BENCH_N": "BENCH", "BENCH_E": "BENCH", "CHAIR_N": "CHAIR", "CHAIR_E": "CHAIR"}


def _solid(a):
    return a[..., 3] >= 200


def plan(frame, flat, fill=False):
    """How a frame is changed: None if it already fits, else
    (scale, source anchor, target anchor) mapping old pixels to new."""
    a = np.array(frame)
    solid = _solid(a)
    if not solid.any():
        return None
    ys, xs = np.nonzero(solid)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    w, h = x1 - x0, y1 - y0
    if fill:
        # Stretched to the tile exactly (each way on its own).
        if w == TILE and h == TILE:
            return None
        s = ((TILE - 2) / (w - 2), (TILE - 2) / (h - 2))
        return s, ((x0 + x1) / 2.0, (y0 + y1) / 2.0), (CENTRE, CENTRE)
    # Standing things only need to fit the tile's width: they may rise as
    # tall as they are. Flat things lie on the tile and fit it both ways.
    if w <= TILE and (h <= TILE or not flat):
        return None
    # The outline goes back on outside, so the inside gets two pixels less.
    s = (TILE - 2) / (w - 2) if not flat else min((TILE - 2) / (w - 2), (TILE - 2) / (h - 2))
    s = (s, s)
    src = ((x0 + x1) / 2.0, (y0 + y1) / 2.0 if flat else float(y1))
    dst = (CENTRE, CENTRE if flat else float(min(y1, F - 1)))
    return s, src, dst


def _strip_outline(a):
    """The frame without its old outline: dark pixels on the silhouette's edge."""
    a = a.copy()
    solid = _solid(a)
    edge = solid & ~ndimage.binary_erosion(solid)
    dark = a[..., :3].astype(int).sum(axis=2) < 150
    a[edge & dark] = 0
    return a


def fitted(frame, how, flat=False, **kw):
    """transform(), shrinking a little more while rounding leaves the result
    a pixel over the tile."""
    s, src, dst = how
    for _ in range(8):
        out = transform(frame, (s, src, dst), **kw)
        a = np.array(out)
        solid = _solid(a)
        if not solid.any():
            return out, (s, src, dst)
        ys, xs = np.nonzero(solid)
        if xs.max() - xs.min() + 1 <= TILE and (not flat or ys.max() - ys.min() + 1 <= TILE):
            return out, (s, src, dst)
        s = (s[0] * 0.97, s[1] * 0.97)
    return out, (s, src, dst)


def transform(frame, how, outline=True, ring_from=None):
    """The frame shrunk as `how` says. `ring_from`: draw the outline of that
    (already shrunk) frame instead of round this one (for fire frames, whose
    flames have no outline)."""
    s, (sx, sy), (dx, dy) = how
    a = np.array(frame)
    src = _strip_outline(a) if outline else a
    out = np.zeros((F, F, 4), np.uint8)
    step_x, step_y = 1.0 / s[0], 1.0 / s[1]
    for ty in range(F):
        for tx in range(F):
            fx0 = sx + (tx - dx) * step_x
            fy0 = sy + (ty - dy) * step_y
            x0, y0 = int(np.floor(fx0)), int(np.floor(fy0))
            x1, y1 = int(np.ceil(fx0 + step_x)), int(np.ceil(fy0 + step_y))
            if x1 <= 0 or y1 <= 0 or x0 >= F or y0 >= F:
                continue
            block = src[max(0, y0):min(F, y1), max(0, x0):min(F, x1)].reshape(-1, 4)
            if block.size == 0:
                continue
            opaque = block[block[:, 3] >= 200]
            soft = block[(block[:, 3] > 0) & (block[:, 3] < 200)]
            if len(opaque) * 2 >= len(block):
                vals, counts = np.unique(opaque, axis=0, return_counts=True)
                out[ty, tx] = vals[counts.argmax()]
            elif len(soft) * 2 >= len(block):
                # The soft ground shadow (and glows) shrink with it.
                vals, counts = np.unique(soft, axis=0, return_counts=True)
                out[ty, tx] = vals[counts.argmax()]
    if outline or ring_from is not None:
        base = np.array(ring_from) if ring_from is not None else out
        filled = _solid(base)
        ring = ndimage.binary_dilation(filled) & ~filled & ~_solid(out)
        out[ring] = rgb(INK) + (255,)
    return Image.fromarray(out, "RGBA")


def _frames(sheet, cols, rows=1):
    return [[sheet.crop((c * F, r * F, c * F + F, r * F + F)) for c in range(cols)] for r in range(rows)]


PLANS = os.path.join(HERE, "style", "fit_plans.json")
MARK = "hth_fitted"


def _open(name):
    img = Image.open(os.path.join(SPRITES, name))
    fresh = img.info.get(MARK) != "1"
    return img.convert("RGBA"), fresh


def _save(img, name):
    from PIL.PngImagePlugin import PngInfo
    info = PngInfo()
    info.add_text(MARK, "1")
    img.save(os.path.join(SPRITES, name), pnginfo=info)


def main():
    """Each sheet is fitted once: a fitted sheet carries a mark (a PNG text
    chunk the game ignores; a generator writing the sheet afresh drops it).
    The change made to each decoration and prop is kept in
    tools/style/fit_plans.json, so its lit and burning frames get exactly
    the same change even when only one of the sheets was drawn afresh."""
    import json
    plans = json.load(open(PLANS)) if os.path.exists(PLANS) else {}
    decor, decor_fresh = _open("decor.png")
    lit, lit_fresh = _open("decor_lit.png")
    props, props_fresh = _open("props.png")
    chests, chests_fresh = _open("chests.png")
    turned, turned_fresh = _open("decor_turned.png")
    banners, banners_fresh = _open("banners.png")
    fire, fire_fresh = _open("fire_props.png")
    changed = []

    def put(sheet, img, c, r=0):
        sheet.paste((0, 0, 0, 0), (c * F, r * F, c * F + F, r * F + F))
        sheet.paste(img, (c * F, r * F))

    def fire_row(row, how, new):
        for k in range(fire.width // F):
            ff = fire.crop((k * F, row * F, k * F + F, row * F + F))
            put(fire, transform(ff, how, outline=False, ring_from=new), k, row)

    def as_how(v):
        return None if v is None else (tuple(v[0]), tuple(v[1]), tuple(v[2]))

    # Decorations, their lit versions and their fire frames.
    for i, name in enumerate(DECOR):
        if name in BIG_DECOR or name in ("BANNER", "ELF_HANGING"):
            continue
        key = "decor:" + name
        fr = decor.crop((i * F, 0, i * F + F, F))
        if decor_fresh:
            how = plan(fr, name in FLAT_DECOR, name in FILL_TILE)
            new = None
            if how is not None:
                new, how = fitted(fr, how, flat=name in FLAT_DECOR)
                put(decor, new, i)
                changed.append(name.lower())
            plans[key] = how
        how = as_how(plans.get(key))
        if how is None:
            continue
        if new is None if decor_fresh else True:
            new = decor.crop((i * F, 0, i * F + F, F))
        lit_fr = lit.crop((i * F, 0, i * F + F, F))
        if lit_fresh and np.array(lit_fr)[..., 3].any():
            put(lit, transform(lit_fr, how), i)
        if fire_fresh and name in DECOR_FIRE_ROWS:
            fire_row(DECOR_FIRE_ROWS[name], how, new)
    # World props and their fire.
    for i, name in enumerate(ART):
        if name in BIG_ART:
            continue
        key = "art:" + name
        fr = props.crop((i * F, 0, i * F + F, F))
        new = None
        if props_fresh:
            how = plan(fr, False)
            if how is not None:
                new, how = fitted(fr, how)
                put(props, new, i)
                changed.append(name.lower())
            plans[key] = how
        how = as_how(plans.get(key))
        if how is not None and fire_fresh and name in ART_FIRE_ROWS:
            fire_row(ART_FIRE_ROWS[name], how, new if new is not None else props.crop((i * F, 0, i * F + F, F)))
    # Turned views (fences running north-south, posts, benches and chairs turned).
    if turned_fresh:
        for i, name in enumerate(TURNED):
            fr = turned.crop((i * F, 0, i * F + F, F))
            how = plan(fr, False)
            if how is not None:
                put(turned, fitted(fr, how)[0], i)
                changed.append(name.lower())
    # Chests by grade.
    if chests_fresh:
        for i in range(chests.width // F):
            fr = chests.crop((i * F, 0, i * F + F, F))
            how = plan(fr, False)
            if how is not None:
                put(chests, fitted(fr, how)[0], i)
                changed.append("chest grade %d" % i)
    # Banners and elf hangings: one scale for a whole row, so the cloth
    # does not change size as it flaps.
    if banners_fresh:
        for r in range(banners.height // F):
            frames = [banners.crop((c * F, r * F, c * F + F, r * F + F)) for c in range(banners.width // F)]
            hows = [plan(f, False) for f in frames]
            if all(h is None for h in hows):
                continue
            s = min(h[0][0] for h in hows if h)
            for c, f in enumerate(frames):
                a = np.array(f)
                if not _solid(a).any():
                    continue
                ys, xs = np.nonzero(_solid(a))
                how = ((s, s), ((xs.min() + xs.max() + 1) / 2.0, float(ys.max() + 1)), (CENTRE, float(min(ys.max() + 1, F - 1))))
                put(banners, fitted(f, how)[0], c, r)
            changed.append("banner row %d" % r)
    for img, name in ((decor, "decor.png"), (lit, "decor_lit.png"), (props, "props.png"), (chests, "chests.png"),
                      (turned, "decor_turned.png"), (banners, "banners.png"), (fire, "fire_props.png")):
        _save(img, name)
    json.dump({k: (None if v is None else [list(v[0]), list(v[1]), list(v[2])]) for k, v in plans.items()},
              open(PLANS, "w"), indent=0, sort_keys=True)
    print("fitted to one tile:", len(changed), "-", ", ".join(changed))


if __name__ == "__main__":
    main()
