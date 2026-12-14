---
name: pixelorama-live
description: Use when drawing or editing Hall Through Heart art live in the user's open Pixelorama window through the `pixelorama` MCP server (tools/pixelorama_bridge), when the user mentions Pixelorama, or when the pixelorama tools say Pixelorama is not connected. This is the user's chosen replacement for the Aseprite live window.
---

# Drawing live in Pixelorama

The user draws in Pixelorama (v1.2.4, portable, in their Downloads folder), not
Aseprite. The `pixelorama` MCP server talks to the *Claude Bridge* extension
inside their window. Setup and internals are in `tools/pixelorama_bridge/README.md`.

## Start every session with `status`

- **It answers:** note the open project and its layers.
- **"Pixelorama is not connected":** tell the user and wait.
  - If Pixelorama isn't open, ask them to open it.
  - If the extension isn't listed or enabled, run `tools/pixelorama_bridge/install.py`, then ask them to restart Pixelorama.
  - Never kill the process: Pixelorama treats that as a crash and turns extensions off.
- **The tools are missing from the session:** the server loads from `.mcp.json`, so a new session in the project folder is needed.

## Rules while drawing

- **One object per project:** `new_sprite(NAME, w, h)` at the size `guide.py` prints, then `save_pxo` to `assets/sprites/dusk/NAME.pxo` straight away.
- **Show the ramps:** `set_palette` with the object's ramps from `hth-dusk-forest-style`, so the user sees them.
- **One visible pass per call:** silhouette and outline, flats, shadows, highlights, details, clean-up.
  - Use `draw_rows`: hand-typed letter rows, `.` leaves a pixel, `~` erases it.
  - Use `set_pixels` for single fixes.
  - Each call is one Ctrl+Z step for the user.
  - Never generate rows with loops, noise or random scatter: type them.
- **`view` after every pass** (`region` zooms in). Compare it with `build/guide_NAME.png`, and never copy pixels from the guide.
- **The user may edit too:** run `read_rows` on an area before redrawing it, and don't overwrite their changes without asking.
- **Finish:** `save_pxo`, then `export_png` to `assets/sprites/dusk/NAME.png` and `export_aseprite` to `assets/sprites/dusk/NAME.aseprite`, then run `tools/refkit/compare.py`.
- **Don't change their view:** avoid switching tabs, layers or frames unless the task needs it.
