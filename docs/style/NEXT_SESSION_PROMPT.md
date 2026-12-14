# Prompt for a new Claude Code session on your PC

Start the session in the Claude desktop app's Code tab, on your computer, in
the Hall-Through-Heart folder, so your Aseprite and Godot MCP servers load.
Then paste everything below the line.

---

We're redoing all of Hall Through Heart's art to match one reference picture, 1:1.

**Setup**
1. Run `git fetch origin && git checkout claude/upbeat-archimedes-qhoajy && git pull`.
   - Work, commit and push only on that branch. No pull request unless I ask.
2. Load the skill `hth-dusk-forest-style` and follow it exactly.
   - It holds the style, the sizes, the colours measured from the picture, and the workflow.
   - It overrides the older cute-style skills and `docs/STYLE_GUIDE.md`.
3. Open `docs/style/target.png` and look at it closely. That picture is the target.
4. Check which MCP tools you have.
   - For Aseprite, run `live_status` (see the `aseprite-live` skill). If Aseprite isn't connected, tell me and wait until I open it.
   - Also tell me if a Godot MCP is available.
5. Install the Python packages the guide tools need: `pip install pillow numpy scipy scikit-image`.
   - Only for a new or moved object box: `pip install "rembg[cpu]" opencv-python-headless`.

**The one rule I care about most**
- Draw every object yourself, by hand, one at a time, so it looks exactly like the same object in my picture.
- Do NOT cut objects out of the picture, auto-downscale or quantize it, or generate trees, textures or scenes with code (no noise, no random scatter, no loops stamping leaves or stones).
- I rejected all of that already.
- Draw in my open Aseprite window through the Aseprite MCP. Work in visible passes, one small step per call:
  1. silhouette and outline
  2. flat colours
  3. shadows
  4. highlights
  5. details
  6. clean-up
- If Aseprite isn't available, typed pixel grids (rows of palette letters written by hand) are the only other allowed way.

**For each object**
1. Make the guide: `python3 tools/refkit/guide.py NAME build/guide_NAME.png`.
   - It shows my picture at the sprite's real game size with a pixel grid, and prints the size to draw.
   - Look at it, but never copy pixels from it.
2. Make a new Aseprite file at that size. Save it as `assets/sprites/dusk/NAME.aseprite`, and export `assets/sprites/dusk/NAME.png`.
3. Draw it in passes, using the colour ramps in the skill.
4. Compare it with the original and fix every difference in shape, colours, number of shades and detail:
   1. `python3 tools/refkit/cut.py build/refkit NAME`
   2. `python3 tools/refkit/compare.py assets/sprites/dusk/NAME.png NAME build/refkit build/cmp_NAME.png`
5. Show me the comparison image, wait for my OK or my fixes, then commit and push before moving on.

**Order**
1. `fir_a`, then the cottage (`house`).
2. Then the trees:
   - The crimson-leaved trees. Add their boxes to `tools/refkit/pieces.py`; the picture cuts them off at the top corners, so draw the hidden parts in the same manner.
   - `gnarl_s1` and `gnarl_s2`, plus the big gnarled trees at the left, right and bottom edges.
   - `leafy`, then `fir_b`.
3. Then `ruin`, the stumps, the stones, `barrels`, `sign`, the mushrooms and `skull`.
4. Then the smoke (animated), the flowers and grass tufts, then the `hero` and the `goblin`.
5. Last, ground tiles that repeat (grass and flagstone path), drawn by hand from the picture's ground.

**Decisions already made**
- The picture equals one game screen: 640 x 360 at the current camera zoom 2. 1 art pixel = 2.6125 picture pixels.
  - Keep camera zoom 2 and the 44-px tile grid.
  - New sprites are drawn at the picture's scale: hero about 55 px tall, cottage 159 x 136, fir 68 x 82. The skill has a table of sizes.
- New art goes in `assets/sprites/dusk/` and does not replace old files yet, so the game keeps working.
- Once every object is approved, we swap the art into the game in a separate step. At that point:
  - Characters' collision stays at their feet.
  - Sprite offsets are set so each object stands on its foot point (`pieces.py`).
  - Ask me before changing any scene or script.
- After the hero and goblin stills are approved, draw their idle, walk and attack frames in the same style. Use the `pixel-animation` skill.

Start with the setup, tell me what MCP tools you found, then draw the fir.
