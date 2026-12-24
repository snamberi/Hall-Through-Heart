"""MCP server (stdio, stdlib only) that draws live in the user's open
Pixelorama window through the ClaudeBridge extension (see README.md).

Every drawing tool is one undo step in Pixelorama, so the user sees each pass
appear and can take it back with Ctrl+Z. The tools place the exact pixels they
are given: there is no fill-by-noise, scatter or generation here, on purpose.

Run:  python tools/pixelorama_bridge/pixelorama_mcp.py      (MCP over stdio)
      python tools/pixelorama_bridge/pixelorama_mcp.py call CMD '{json args}'
"""
import base64
import json
import os
import socket
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import imaging  # noqa: E402

PORT = 47821
TOKEN_FILE = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")),
                          "pixelorama", "claude_bridge_token.txt")
NOT_CONNECTED = (
    "Pixelorama is not connected. Open Pixelorama, and make sure the Claude Bridge "
    "extension is enabled (Edit > Preferences > Extensions). Run "
    "tools/pixelorama_bridge/install.py if it is not listed.")


class BridgeError(Exception):
    pass


def bridge(cmd, args=None, timeout=30):
    try:
        with open(TOKEN_FILE, encoding="utf-8") as f:
            token = f.read().strip()
    except OSError:
        raise BridgeError(NOT_CONNECTED)
    try:
        s = socket.create_connection(("127.0.0.1", PORT), timeout=timeout)
    except OSError:
        raise BridgeError(NOT_CONNECTED)
    with s:
        s.sendall((json.dumps({"id": 1, "token": token, "cmd": cmd, "args": args or {}})
                   + "\n").encode("utf-8"))
        buf = b""
        while not buf.endswith(b"\n"):
            part = s.recv(1 << 20)
            if not part:
                break
            buf += part
    if not buf:
        raise BridgeError("Pixelorama closed the connection without answering.")
    reply = json.loads(buf.decode("utf-8"))
    if not reply.get("ok"):
        raise BridgeError("Pixelorama: " + str(reply.get("error")))
    return reply["result"]


def cels(frame=None):
    args = {} if frame is None else {"frame": frame}
    r = bridge("get_cels", args)
    for c in r["cels"]:
        c["rgba"] = bytearray(base64.b64decode(c["rgba"])) if c["rgba"] else None
        if c["rgba"] is not None and len(c["rgba"]) != r["width"] * r["height"] * 4:
            raise BridgeError("layer %s came back at the wrong size; reinstall the extension "
                              "(install.py) and restart Pixelorama" % c["name"])
    return r


def write_file(path, data):
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


# --- tools -----------------------------------------------------------------

def t_view(a):
    r = cels(a.get("frame"))
    w, h = r["width"], r["height"]
    img = imaging.flatten(w, h, r["cels"], a.get("layers"))
    if a.get("region"):
        x, y, cw, ch = a["region"]
        x, y = max(0, x), max(0, y)
        cw, ch = min(cw, w - x), min(ch, h - y)
        img, w, h = imaging.crop(img, w, h, x, y, cw, ch), cw, ch
    scale = int(a.get("scale") or max(1, min(12, 900 // max(w, h))))
    W, H, rgb = imaging.view(img, w, h, scale, a.get("grid", True))
    png = imaging.png_bytes(W, H, rgb, channels=3)
    return [{"type": "image", "data": base64.b64encode(png).decode(), "mimeType": "image/png"},
            {"type": "text", "text": "%d x %d art px shown at %dx" % (w, h, scale)}]


def t_read_rows(a):
    r = cels(a.get("frame"))
    w, h = r["width"], r["height"]
    only = [a["layer"]] if a.get("layer") is not None else None
    img = imaging.flatten(w, h, r["cels"], only)
    x, y, cw, ch = a.get("region") or (0, 0, w, h)
    letters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    legend, rows = {}, []
    for j in range(y, min(h, y + ch)):
        row = ""
        for i in range(x, min(w, x + cw)):
            k = (j * w + i) * 4
            if img[k + 3] == 0:
                row += "."
                continue
            col = imaging.hexcol(img, k)
            if col not in legend:
                legend[col] = letters[len(legend)] if len(legend) < len(letters) else "?"
            row += legend[col]
        rows.append(row)
    key = "\n".join("%s = %s" % (v, k) for k, v in legend.items())
    return "origin (%d, %d)\n%s\n\nlegend:\n%s" % (x, y, "\n".join(rows), key)


def t_export_png(a):
    r = cels(a.get("frame"))
    w, h = r["width"], r["height"]
    img = imaging.flatten(w, h, r["cels"], a.get("layers"))
    write_file(a["path"], imaging.png_bytes(w, h, img))
    return "wrote %s (%d x %d)" % (a["path"], w, h)


def t_export_aseprite(a):
    st = bridge("status")
    n = st["project"]["frames"]
    frames, layers = [], None
    for f in range(n):
        r = cels(f)
        if layers is None:
            layers = [{"name": c["name"], "visible": c["visible"], "opacity": c["opacity"]}
                      for c in r["cels"]]
        frames.append([c["rgba"] for c in r["cels"]])
    data = imaging.aseprite_bytes(st["project"]["width"], st["project"]["height"], layers,
                                  frames, int(a.get("duration_ms", 100)))
    write_file(a["path"], data)
    return "wrote %s (%d layers, %d frames)" % (a["path"], len(layers), n)


def passthrough(cmd):
    return lambda a: bridge(cmd, a)


LAYER = {"description": "Layer index (0 = bottom) or exact layer name. Default: current layer.",
         "type": ["integer", "string"]}
FRAME = {"description": "Frame index, 0-based. Default: current frame.", "type": "integer"}
REGION = {"description": "[x, y, width, height] in art pixels.", "type": "array",
          "items": {"type": "integer"}}

TOOLS = [
    ("status", "Is Pixelorama connected? Returns the open project (name, size, save path, "
     "frames), its layers, and all open tabs. Call this first.", {}, [], passthrough("status")),
    ("new_sprite", "Open a new transparent project in a new Pixelorama tab, with one layer and "
     "one frame.", {"name": {"type": "string"}, "width": {"type": "integer"},
                    "height": {"type": "integer"}}, ["name", "width", "height"],
     passthrough("new_project")),
    ("open_file", "Open a .pxo (or image) in Pixelorama, in a new tab.",
     {"path": {"type": "string", "description": "Absolute path."}}, ["path"], passthrough("open")),
    ("save_pxo", "Save the current project as a Pixelorama .pxo file (keeps layers and frames).",
     {"path": {"type": "string", "description": "Absolute path ending in .pxo."}}, ["path"],
     passthrough("save")),
    ("add_layer", "Add a new empty pixel layer on top and make it current.",
     {"name": {"type": "string"}}, ["name"], passthrough("add_layer")),
    ("add_frame", "Add an empty frame after the last one.", {}, [], passthrough("add_frame")),
    ("select", "Make a frame/layer the current cel in the window.",
     {"frame": FRAME, "layer": LAYER}, [], passthrough("select")),
    ("set_palette", "Show a palette in Pixelorama's palette panel (stored in the project), so "
     "the user sees the ramps being used.",
     {"name": {"type": "string"}, "colors": {"type": "array", "items": {"type": "string"},
                                             "description": "'#rrggbb' strings."}},
     ["name", "colors"], passthrough("set_palette")),
    ("draw_rows", "Paint a hand-typed pixel grid: one string per pixel row, one letter per "
     "pixel, starting at (x, y). Letters map to colours through `palette`. '.' or ' ' leaves "
     "a pixel unchanged, '~' erases it. One call = one undo step, visible at once.",
     {"rows": {"type": "array", "items": {"type": "string"}},
      "palette": {"type": "object", "additionalProperties": {"type": "string"},
                  "description": "{\"a\": \"#20221f\", ...}"},
      "x": {"type": "integer"}, "y": {"type": "integer"}, "layer": LAYER, "frame": FRAME},
     ["rows", "palette"], passthrough("draw_rows")),
    ("set_pixels", "Set individual pixels: [[x, y, '#rrggbb'], ...]; '' erases. One undo step.",
     {"pixels": {"type": "array", "items": {"type": "array"}}, "layer": LAYER, "frame": FRAME},
     ["pixels"], passthrough("set_pixels")),
    ("clear_layer", "Erase every pixel of one cel. One undo step.",
     {"layer": LAYER, "frame": FRAME}, [], passthrough("clear")),
    ("undo", "Undo the last step in the current project (same as Ctrl+Z).", {}, [],
     passthrough("undo")),
    ("view", "See the canvas: visible layers stacked, scaled up with a pixel grid (light line "
     "every 10 px). Look after every pass.",
     {"frame": FRAME, "scale": {"type": "integer"}, "grid": {"type": "boolean"},
      "layers": {"type": "array", "items": {"type": ["integer", "string"]},
                 "description": "Only these layers (default: all visible)."},
      "region": REGION}, [], t_view),
    ("read_rows", "Read pixels back as a letter grid with a colour legend (one layer, or all "
     "visible layers stacked). Use before editing an area the user may have touched.",
     {"layer": LAYER, "frame": FRAME, "region": REGION}, [], t_read_rows),
    ("export_png", "Write the stacked visible layers of one frame to a PNG at 1x.",
     {"path": {"type": "string"}, "frame": FRAME,
      "layers": {"type": "array", "items": {"type": ["integer", "string"]}}}, ["path"],
     t_export_png),
    ("export_aseprite", "Write the whole project (all layers and frames) to an .aseprite file.",
     {"path": {"type": "string"}, "duration_ms": {"type": "integer"}}, ["path"],
     t_export_aseprite),
]
BY_NAME = {t[0]: t for t in TOOLS}

INSTRUCTIONS = (
    "Draws live in the user's open Pixelorama window. Start with `status`. Draw by hand in "
    "visible passes (silhouette, flats, shadows, highlights, details, clean-up), one small "
    "step per call, with `draw_rows` (hand-typed rows of palette letters) or `set_pixels`, "
    "and `view` after each pass. Each call is one Ctrl+Z step for the user.")


def call_tool(name, args):
    if name not in BY_NAME:
        return [{"type": "text", "text": "unknown tool " + name}], True
    try:
        out = BY_NAME[name][4](args or {})
    except BridgeError as e:
        return [{"type": "text", "text": str(e)}], True
    except (KeyError, ValueError, TypeError) as e:
        return [{"type": "text", "text": "bad arguments: %r" % (e,)}], True
    if isinstance(out, list):
        return out, False
    if not isinstance(out, str):
        out = json.dumps(out, indent=1)
    return [{"type": "text", "text": out}], False


def serve():
    inp, outp = sys.stdin.buffer, sys.stdout.buffer

    def send(msg):
        outp.write((json.dumps(msg) + "\n").encode("utf-8"))
        outp.flush()

    for raw in inp:
        raw = raw.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except ValueError:
            continue
        mid, method = msg.get("id"), msg.get("method")
        if mid is None:
            continue  # notification
        p = msg.get("params") or {}
        if method == "initialize":
            send({"jsonrpc": "2.0", "id": mid, "result": {
                "protocolVersion": p.get("protocolVersion", "2025-06-18"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "pixelorama", "version": "1.0.0"},
                "instructions": INSTRUCTIONS}})
        elif method == "ping":
            send({"jsonrpc": "2.0", "id": mid, "result": {}})
        elif method == "tools/list":
            send({"jsonrpc": "2.0", "id": mid, "result": {"tools": [
                {"name": n, "description": d,
                 "inputSchema": {"type": "object", "properties": props, "required": req}}
                for n, d, props, req, _ in TOOLS]}})
        elif method == "tools/call":
            content, err = call_tool(p.get("name"), p.get("arguments"))
            send({"jsonrpc": "2.0", "id": mid,
                  "result": {"content": content, "isError": err}})
        else:
            send({"jsonrpc": "2.0", "id": mid,
                  "error": {"code": -32601, "message": "method not found: %s" % method}})


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "call":
        content, err = call_tool(sys.argv[2], json.loads(sys.argv[3]) if len(sys.argv) > 3 else {})
        for c in content:
            if c["type"] == "text":
                print(c["text"])
            else:
                path = os.environ.get("BRIDGE_VIEW_OUT", "build/pixelorama_view.png")
                write_file(path, base64.b64decode(c["data"]))
                print("image ->", path)
        sys.exit(1 if err else 0)
    serve()
