# Pixelorama bridge

Lets Claude draw live in your open Pixelorama window, like the Aseprite live
plugin does. There are two parts:

- **`extension/`**: a Pixelorama extension, *Claude Bridge*. It listens on
  `127.0.0.1:47821`, never on the network. It writes a random token to
  `%APPDATA%\pixelorama\claude_bridge_token.txt` each time Pixelorama starts,
  and only requests that carry that token are accepted.
- **`pixelorama_mcp.py`**: an MCP server (stdio, Python standard library only)
  that Claude Code starts from `.mcp.json` as `pixelorama`.

Every drawing call is **one undo step** in Pixelorama, so Ctrl+Z takes back
exactly one of Claude's steps. The tools only place the pixels they are given:
there is no noise, scatter or generated fill (see `hth-dusk-forest-style`).

## Setup (once)

1. Install the extension: run `python tools/pixelorama_bridge/install.py`.
   - It copies `ClaudeBridge.zip` into `%APPDATA%\pixelorama\extensions\`.
   - If Pixelorama is closed, it also turns the extension on in Pixelorama's `config.ini`.
   - Otherwise tick *Claude Bridge* in Edit > Preferences > Extensions.
2. Restart Pixelorama after every install. The log (`%APPDATA%\pixelorama\logs\godot.log`)
   should say `ClaudeBridge: listening on 127.0.0.1:47821`.
3. Close Pixelorama normally, never by killing the process. After a crash,
   Pixelorama turns every extension off as a precaution, and you have to tick
   it on again.
4. `.mcp.json` runs the server with `uv run --no-project --python 3.12 ...`.
   Start a new Claude session in this folder to load its tools.

Tested with Pixelorama v1.2.4 (extension API 10, Godot 4.7.1).

## Tools

| Tool | What it does |
|---|---|
| `status` | Connection check: the open project, its layers and tabs |
| `new_sprite`, `open_file`, `save_pxo` | Tabs and `.pxo` files |
| `add_layer`, `add_frame`, `select` | Layers and frames |
| `set_palette` | Shows the ramps in Pixelorama's palette panel |
| `draw_rows` | A hand-typed grid of palette letters (`.` = leave, `~` = erase) |
| `set_pixels`, `clear_layer`, `undo` | Single pixels, wipe a cel, Ctrl+Z |
| `view`, `read_rows` | See the canvas (upscaled, gridded) or read it back as letters |
| `export_png`, `export_aseprite` | Write `NAME.png` (1x) and `NAME.aseprite` (all layers and frames) |

Pixelorama can't save `.aseprite` itself, so `export_aseprite` writes the file
from the layers. Test it outside the game with
`python tools/pixelorama_bridge/pixelorama_mcp.py call TOOL '{json}'`.

## How it works inside Pixelorama 1.2

Pixelorama pauses itself whenever its window loses focus. The extension's
node uses `PROCESS_MODE_ALWAYS`, so it keeps answering while you look at
Claude.

Each cel stores only its used area plus an offset. The extension does what
Pixelorama's pencil does: it grows the cel to cover the pixels it paints and
shrinks it after erasing. It records undo data with `serialize_cel_undo_data`,
so undo restores both the pixels and the offset.
