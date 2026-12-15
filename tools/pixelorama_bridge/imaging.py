"""Small stdlib-only image helpers for the Pixelorama bridge.

RGBA images are (width, height, bytearray) with 4 bytes per pixel, rows top
to bottom. Nothing here makes art: it only stacks the layers the user and
Claude drew, scales them up for viewing and writes them to PNG / .aseprite.
"""
import struct
import zlib


def blank(w, h, rgba=(0, 0, 0, 0)):
    return bytearray(bytes(rgba) * (w * h))


def over(dst, src, w, h, opacity=1.0):
    """Alpha-composite src onto dst in place (straight alpha)."""
    for i in range(0, w * h * 4, 4):
        sa = src[i + 3] * opacity / 255.0
        if sa <= 0:
            continue
        da = dst[i + 3] / 255.0
        oa = sa + da * (1 - sa)
        for c in range(3):
            dst[i + c] = round((src[i + c] * sa + dst[i + c] * da * (1 - sa)) / oa)
        dst[i + 3] = round(oa * 255)


def flatten(w, h, cels, only=None):
    """cels: [{index, name, visible, opacity, rgba(bytes)}], bottom layer first."""
    out = blank(w, h)
    for c in cels:
        if only is not None:
            if c["index"] not in only and c["name"] not in only:
                continue
        elif not c["visible"]:
            continue
        if c["rgba"]:
            over(out, c["rgba"], w, h, c["opacity"])
    return out


def crop(img, w, h, x, y, cw, ch):
    out = bytearray()
    for j in range(y, y + ch):
        out += img[(j * w + x) * 4:(j * w + x + cw) * 4]
    return out


def view(img, w, h, scale=8, grid=True, bg=(32, 32, 36)):
    """Upscale with nearest neighbour onto a flat background, with an optional
    1-px grid every art pixel and a lighter line every 10 art pixels."""
    W, H = w * scale, h * scale
    out = bytearray(W * H * 3)
    for y in range(h):
        for x in range(w):
            i = (y * w + x) * 4
            a = img[i + 3] / 255.0
            px = bytes(round(img[i + c] * a + bg[c] * (1 - a)) for c in range(3))
            row = px * scale
            for yy in range(y * scale, (y + 1) * scale):
                o = (yy * W + x * scale) * 3
                out[o:o + scale * 3] = row
    if grid and scale >= 4:
        for x in range(w + 1):
            col = (200, 200, 200) if x % 10 == 0 else (60, 60, 64)
            xx = min(x * scale, W - 1)
            for yy in range(H):
                o = (yy * W + xx) * 3
                out[o:o + 3] = bytes(col)
        for y in range(h + 1):
            col = (200, 200, 200) if y % 10 == 0 else (60, 60, 64)
            yy = min(y * scale, H - 1)
            out[yy * W * 3:(yy + 1) * W * 3] = bytes(col) * W
    return W, H, out


def png_bytes(w, h, data, channels=4):
    def chunk(tag, body):
        c = struct.pack(">I", len(body)) + tag + body
        return c + struct.pack(">I", zlib.crc32(tag + body) & 0xFFFFFFFF)

    stride = w * channels
    raw = b"".join(b"\x00" + bytes(data[y * stride:(y + 1) * stride]) for y in range(h))
    ctype = 6 if channels == 4 else 2
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ctype, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def hexcol(img, i):
    return "#%02x%02x%02x" % (img[i], img[i + 1], img[i + 2])


# --- .aseprite writer (RGBA, one cel per layer per frame) -------------------
# Spec: https://github.com/aseprite/aseprite/blob/main/docs/ase-file-specs.md

def _string(s):
    b = s.encode("utf-8")
    return struct.pack("<H", len(b)) + b


def _chunk(ctype, body):
    return struct.pack("<IH", len(body) + 6, ctype) + body


def aseprite_bytes(w, h, layers, frames, duration_ms=100):
    """layers: [{name, visible, opacity}] bottom first.
    frames: [[rgba bytes or None per layer]]."""
    used = []
    seen = set()
    for frame in frames:
        for rgba in frame:
            if not rgba:
                continue
            for i in range(0, len(rgba), 4):
                if rgba[i + 3] and len(used) < 256:
                    key = bytes(rgba[i:i + 3])
                    if key not in seen:
                        seen.add(key)
                        used.append(key)
    body = b""
    for f, frame in enumerate(frames):
        chunks = []
        if f == 0:
            for L in layers:
                flags = (1 if L["visible"] else 0) | 2
                chunks.append(_chunk(0x2004, struct.pack(
                    "<HHHHHHB3s", flags, 0, 0, 0, 0, 0,
                    max(0, min(255, round(L["opacity"] * 255))), b"\0\0\0") + _string(L["name"])))
            if used:
                pal = struct.pack("<III8s", len(used), 0, len(used) - 1, b"\0" * 8)
                for c in used:
                    pal += struct.pack("<H", 0) + c + b"\xff"
                chunks.append(_chunk(0x2019, pal))
        for li, rgba in enumerate(frame):
            if not rgba or not any(rgba[3::4]):
                continue
            cel = struct.pack("<HhhBHh5s", li, 0, 0, 255, 2, 0, b"\0" * 5)
            cel += struct.pack("<HH", w, h) + zlib.compress(bytes(rgba), 9)
            chunks.append(_chunk(0x2005, cel))
        data = b"".join(chunks)
        n = len(chunks)
        head = struct.pack("<IHHH2sI", 16 + len(data), 0xF1FA, min(n, 0xFFFF), duration_ms,
                           b"\0\0", n)
        body += head + data
    header = struct.pack(
        "<IHHHHHIHIIB3sHBBhhHH84s",
        128 + len(body), 0xA5E0, len(frames), w, h, 32, 1, 100, 0, 0, 0, b"\0\0\0",
        0, 1, 1, 0, 0, 16, 16, b"\0" * 84)
    assert len(header) == 128
    return header + body
