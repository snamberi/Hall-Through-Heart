#!/usr/bin/env python3
"""Check a PNG against Hall Through Heart's pixel-art rules.

Standard library only (zlib + struct). Reads non-interlaced PNGs of any
colour type at bit depth 8, and palette PNGs at 1/2/4/8 bits.

Checks
  - opaque colour count <= --max-colors when given (no cap by default), per asset or per frame
  - no pure black (#000000) anywhere, and which colours form the outline
  - no partial alpha (alpha must be 0 or 255 on a true pixel grid)
  - whether the image looks upscaled (every run a multiple of N > 1)
  - optional: every colour is in the project palette (--palette file.hex/.gpl)
  - optional: width/height are multiples of the tile or frame size

Usage
  python3 check_pixel_asset.py asset.png [more.png ...]
      [--max-colors 8] [--palette path] [--tile 16] [--frame 32x32]
      [--allow-partial-alpha] [--expect-scale 1]

Exit code 0 when every file passes, 1 when any check fails, 2 on read errors.
It never writes or changes a file.
"""
from __future__ import annotations

import argparse
import struct
import sys
import zlib
from pathlib import Path

PNG_SIG = b"\x89PNG\r\n\x1a\n"


class PngError(Exception):
    pass


def read_png(path: Path):
    data = path.read_bytes()
    if not data.startswith(PNG_SIG):
        raise PngError("not a PNG file")
    pos = 8
    ihdr = None
    plte = None
    trns = None
    idat = bytearray()
    while pos < len(data):
        if pos + 8 > len(data):
            raise PngError("truncated chunk")
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", body)
        elif ctype == b"PLTE":
            plte = [tuple(body[i:i + 3]) for i in range(0, len(body), 3)]
        elif ctype == b"tRNS":
            trns = body
        elif ctype == b"IDAT":
            idat += body
        elif ctype == b"IEND":
            break
    if ihdr is None:
        raise PngError("missing IHDR")
    width, height, depth, ctype, _comp, _filt, interlace = ihdr
    if interlace:
        raise PngError("interlaced PNGs are not supported; re-save without interlacing")
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(ctype)
    if channels is None:
        raise PngError(f"unknown colour type {ctype}")
    if ctype == 3:
        if depth not in (1, 2, 4, 8):
            raise PngError(f"unsupported palette bit depth {depth}")
        if plte is None:
            raise PngError("palette PNG without PLTE")
    elif depth != 8:
        raise PngError(f"bit depth {depth} not supported (8-bit only)")

    raw = zlib.decompress(bytes(idat))
    bits_pp = channels * depth
    stride = (width * bits_pp + 7) // 8
    bpp = max(1, bits_pp // 8)
    rows = []
    prev = bytearray(stride)
    i = 0
    for _ in range(height):
        f = raw[i]
        line = bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if f == 1:
                line[x] = (line[x] + a) & 0xFF
            elif f == 2:
                line[x] = (line[x] + b) & 0xFF
            elif f == 3:
                line[x] = (line[x] + ((a + b) >> 1)) & 0xFF
            elif f == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 0xFF
            elif f != 0:
                raise PngError(f"bad filter type {f}")
        rows.append(bytes(line))
        prev = line

    pixels = []  # rows of (r, g, b, a)
    for line in rows:
        row = []
        if ctype == 3:
            per_byte = 8 // depth
            mask = (1 << depth) - 1
            for x in range(width):
                byte = line[x // per_byte]
                shift = 8 - depth * (x % per_byte + 1)
                idx = (byte >> shift) & mask
                if idx >= len(plte):
                    raise PngError(f"palette index {idx} out of range ({len(plte)} entries)")
                r, g, b = plte[idx]
                a = trns[idx] if trns is not None and idx < len(trns) else 255
                row.append((r, g, b, a))
        else:
            for x in range(width):
                px = line[x * channels:(x + 1) * channels]
                if ctype == 0:
                    v = px[0]
                    a = 0 if trns and len(trns) >= 2 and v == struct.unpack(">H", trns[:2])[0] else 255
                    row.append((v, v, v, a))
                elif ctype == 2:
                    r, g, b = px
                    a = 255
                    if trns and len(trns) >= 6 and (r, g, b) == struct.unpack(">HHH", trns[:6]):
                        a = 0
                    row.append((r, g, b, a))
                elif ctype == 4:
                    row.append((px[0], px[0], px[0], px[1]))
                else:
                    row.append(tuple(px))
        pixels.append(row)
    return width, height, pixels


def load_palette(path: Path):
    colours = set()
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = line.strip()
        if not s or s.startswith(("GIMP", "Name", "Columns", ";", "//")) or s.startswith("#") and len(s.lstrip("#").split()[0]) != 6:
            continue
        parts = s.lstrip("#").split()
        if len(parts) >= 3 and all(p.isdigit() for p in parts[:3]):
            colours.add(tuple(int(p) for p in parts[:3]))
        elif parts and len(parts[0]) in (6, 8):
            try:
                colours.add(tuple(int(parts[0][k:k + 2], 16) for k in (0, 2, 4)))
            except ValueError:
                pass
    return colours


def hexc(c):
    return "#%02x%02x%02x" % c[:3]


def run_gcd(pixels, width, height):
    """Greatest common divisor of all same-colour run lengths, rows and columns."""
    from math import gcd
    g = 0
    for row in pixels:
        run = 1
        for x in range(1, width + 1):
            if x < width and row[x] == row[x - 1]:
                run += 1
            else:
                g = gcd(g, run)
                run = 1
                if g == 1:
                    return 1
    for x in range(width):
        run = 1
        for y in range(1, height + 1):
            if y < height and pixels[y][x] == pixels[y - 1][x]:
                run += 1
            else:
                g = gcd(g, run)
                run = 1
                if g == 1:
                    return 1
    return g or 1


def regions(width, height, frame):
    if not frame:
        yield "whole asset", 0, 0, width, height
        return
    fw, fh = frame
    n = 0
    for y in range(0, height - fh + 1, fh):
        for x in range(0, width - fw + 1, fw):
            yield f"frame {n} ({x},{y})", x, y, fw, fh
            n += 1


def check(path: Path, args) -> bool:
    width, height, px = read_png(path)
    problems, notes = [], []

    opaque = {}
    partial = 0
    for row in px:
        for r, g, b, a in row:
            if a == 255:
                opaque[(r, g, b)] = opaque.get((r, g, b), 0) + 1
            elif a != 0:
                partial += 1

    if partial and not args.allow_partial_alpha:
        problems.append(f"{partial} pixels have partial alpha (must be fully on or off)")

    if args.frame:
        for label, x0, y0, w, h in regions(width, height, args.frame):
            cs = {px[y][x][:3] for y in range(y0, y0 + h) for x in range(x0, x0 + w) if px[y][x][3] == 255}
            if args.max_colors and len(cs) > args.max_colors:
                problems.append(f"{label}: {len(cs)} colours > {args.max_colors}")
    if args.max_colors and len(opaque) > args.max_colors:
        problems.append(f"{len(opaque)} opaque colours in the asset > {args.max_colors}")

    if (0, 0, 0) in opaque:
        problems.append(f"pure black #000000 used on {opaque[(0, 0, 0)]} pixels (outlines must be coloured)")

    # Outline = opaque pixels that touch transparency or the image edge (4-neighbour).
    outline = {}
    for y in range(height):
        for x in range(width):
            if px[y][x][3] != 255:
                continue
            edge = False
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < width and 0 <= ny < height) or px[ny][nx][3] == 0:
                    edge = True
                    break
            if edge:
                c = px[y][x][:3]
                outline[c] = outline.get(c, 0) + 1
    has_transparency = any(p[3] == 0 for row in px for p in row)
    if outline and has_transparency:
        top = sorted(outline.items(), key=lambda kv: -kv[1])[:4]
        notes.append("outline colours: " + ", ".join(f"{hexc(c)} x{n}" for c, n in top))
        near_black = [c for c in outline if max(c) <= 24]
        if near_black and (0, 0, 0) not in near_black:
            notes.append("outline uses near-black " + ", ".join(hexc(c) for c in near_black)
                         + " - check it is a hue-tinted dark, not black in disguise")

    scale = run_gcd(px, width, height)
    if args.expect_scale and scale % args.expect_scale != 0:
        problems.append(f"pixel block size {scale} does not match expected scale {args.expect_scale}")
    elif scale > 1 and (not args.expect_scale or scale != args.expect_scale):
        notes.append(f"every run is a multiple of {scale}px - this looks like a {scale}x upscale; "
                     "source art should be stored at 1 art pixel = 1 image pixel unless the project says otherwise")

    if args.palette:
        pal = load_palette(args.palette)
        if not pal:
            problems.append(f"could not read any colours from palette {args.palette}")
        else:
            off = [c for c in opaque if c not in pal]
            if off:
                problems.append(f"{len(off)} colours not in project palette: " + ", ".join(hexc(c) for c in off[:8]))

    if args.tile and (width % args.tile or height % args.tile):
        problems.append(f"size {width}x{height} is not a multiple of tile {args.tile}")
    if args.frame and (width % args.frame[0] or height % args.frame[1]):
        problems.append(f"size {width}x{height} is not a multiple of frame {args.frame[0]}x{args.frame[1]}")

    status = "PASS" if not problems else "FAIL"
    print(f"[{status}] {path}  {width}x{height}, {len(opaque)} opaque colours: "
          + ", ".join(hexc(c) for c in sorted(opaque, key=lambda c: -opaque[c])[:12]))
    for p in problems:
        print(f"   x {p}")
    for n in notes:
        print(f"   - {n}")
    return not problems


def parse_frame(s):
    try:
        w, h = s.lower().split("x")
        return int(w), int(h)
    except ValueError:
        raise argparse.ArgumentTypeError("frame must look like 32x32")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--max-colors", type=int, default=0)  # 0 = no cap (the user removed it)
    ap.add_argument("--palette", type=Path)
    ap.add_argument("--tile", type=int)
    ap.add_argument("--frame", type=parse_frame)
    ap.add_argument("--allow-partial-alpha", action="store_true")
    ap.add_argument("--expect-scale", type=int, default=0)
    args = ap.parse_args(argv)

    ok, err = True, False
    for f in args.files:
        try:
            ok &= check(f, args)
        except (OSError, PngError, zlib.error) as e:
            print(f"[ERROR] {f}: {e}")
            err = True
    sys.exit(2 if err else (0 if ok else 1))


if __name__ == "__main__":
    main()
