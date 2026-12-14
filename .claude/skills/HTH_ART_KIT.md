# HTH pixel-art kit for Claude Code (Windows)

Tools and skills that make Claude draw Hall Through Heart pixel art the way a
pixel artist does (silhouette → flats → form shading → selout → critique),
instead of assembling sprites from rectangles, circles and ellipses.

## Install (Windows)

Prerequisites: Claude Code, Node.js 20+, [uv](https://docs.astral.sh/uv/), Git, Python 3.9+.

```powershell
winget install OpenJS.NodeJS.LTS astral-sh.uv Git.Git Python.Python.3.12
```

```powershell
powershell -ExecutionPolicy Bypass -File .\install-windows.ps1
```

The script:
1. Checks the prerequisites and installs Pillow for Python.
2. Copies `skills\*` into `%USERPROFILE%\.claude\skills`, backing up any folder with the same name.
3. Registers the two MCP servers at user scope (every project).
4. Self-tests the QA checker.

Then:
1. Edit `%USERPROFILE%\.claude\skills\hth-pixel-art-fundamentals\STYLE.md`. Every `[DEFAULT]` value (sizes, palette, light, outline, engine) is a placeholder until you confirm it for HTH.
2. In your HTH project, run `claude` and then `/mcp`. Both `pixel-art` and `pixelart` should show as connected.

Manual MCP registration, equivalent to what the script does:

```powershell
claude mcp add --scope user pixel-art -- cmd /c npx -y @davidkim9/pixel-art-mcp@0.2.0
```

```powershell
claude mcp add --scope user pixelart -- uvx --from git+https://github.com/light-vp/pixelart-mcp@391c5d58465067d072180ca5c4416b278a3a304f python -m pixelart_mcp
```

## What's installed

### MCP servers (both free, local, stdio, no network access at runtime)

| Server | Source | Why |
|---|---|---|
| `pixelart` | light-vp/pixelart-mcp (Python + Pillow, 39 tools), pinned to the commit reviewed | Organic drawing: Bézier curves, irregular polygons, text-grid painting, one-call form shading, hue-shifted ramps, symmetry, sub-pixel AA, lint. Also rigs one drawing into walk/run/idle cycles. |
| `pixel-art` | davidkim9/pixel-art-mcp (Node, 90 tools), npm 0.2.0 | Production: palette-locked indexed art, layers, frames and tags, layered characters with pivots, seamless tiles with seam checks and corner15/blob47 autotiling, icon atlases, spritesheet + JSON, `.aseprite` export. |

The two servers overlap only on basic drawing; their strengths are complementary.

### Skills

| Skill | Origin |
|---|---|
| `pixel-art-studio` | Gamezxz/pixel-art-studio (MIT). Python build-script studio, LPC humanoid sheets, clean-up of AI/messy art, style study. Patched for Windows (macOS paths, `python3`, `open`). |
| `pixel-art-rules` | The 62-file craft rule base and ~400 grid templates from with-pebbly/aseprite-ai-artist (MIT), repackaged so they need **no Aseprite**. It covers anatomy, creatures, colour, clusters, lighting, animation, environments, items, VFX and critique. |
| `hth-pixel-art-fundamentals` | Custom. House rules, the mandatory workflow, `STYLE.md`, and `scripts/hth_qa.py`, an objective checker for primitive shapes, flat fills, colour budget, near-duplicate colours, speckle, jaggies, perfect symmetry and upscaled masters. |
| `hth-character-anatomy` | Custom. Proportions by size, line of action, three masses, contrapposto, limbs, hands, faces, hair and clothing, turnarounds, layered rigs. |
| `hth-creature-boss-design` | Custom. One-idea rule, anatomy donors, shape language, scale tiers, multi-part bosses, telegraphs, weak points, phases, materials. |
| `hth-weapons-armor` | Custom. Functional construction, grip pivots, material ramps (steel, gold, wood, leather, gems, emissive), armour wrapping, icon sets, on-character fit. |
| `hth-environment-art` | Custom. Readability hierarchy, seamless tiles and autotiles, masonry, halls, props, foliage, parallax, sky, water, composition. |
| `hth-combat-animation` | Custom. Anticipation → contact → recovery timing tables, smears, hit reactions, death, dodge, block, hit sparks, magic/fire VFX, secondary motion. |
| `hth-art-review` | Custom. Cold critic procedure: 9-axis scores, SHIP / FIX / REDO verdict, blind before/after comparison. |

## What was evaluated and not installed

| Candidate | Decision |
|---|---|
| amrevr/libresprite-plugin | **Skipped.** Needs Docker Desktop on Windows. It is slow (~6 ms per pixel), holds one document at a time, and can't create frame tags. It duplicates what the two servers above already do better. |
| with-pebbly/aseprite-ai-artist (MCP server + workflow skills) | **Server skipped.** It requires Aseprite, a paid app ($19.99 on Steam/itch, or build it yourself from source). Its craft knowledge base *was* installed as `pixel-art-rules`. If you own Aseprite, its server is good and safe to add later: `npx @pebbly/aseprite-ai-artist install-extension`, then `/plugin marketplace add with-pebbly/aseprite-ai-artist`. |
| willibrandon/pixel-plugin | Skipped. Its skills are locked to an Aseprite MCP server. |
| xikhar/pixelcore | Skipped. It is a WebGL scene engine whose rules forbid sprite sheets, which doesn't fit game asset production. It also needs Chrome. |
| omer-metin/skills-for-antigravity (pixel-art-sprites, character-design, color-theory) | Skipped. They are short persona prompts that `pixel-art-rules` covers in far more depth. |

## Security and legitimacy notes

- All installed code was read for network, exec and eval use. Neither MCP server makes network calls or spawns processes. They only read and write image files under the project folder.
- Versions are pinned: npm `@davidkim9/pixel-art-mcp@0.2.0` (2 runtime dependencies: MCP SDK and zod), and pixelart-mcp at git commit `391c5d5` (dependencies: `mcp`, `pillow`).
- **light-vp/pixelart-mcp has no LICENSE file.** Using it locally is fine, but don't redistribute its code. Everything else here is MIT; the licences are in `third_party_licenses/`.

## Verification done

- Both servers were installed and started, `tools/list` was called (39 and 90 tools), and a real sprite was drawn, shaded, outlined, linted and exported through each one over MCP stdio.
- Both were registered with `claude mcp add`, and a headless Claude Code session called tools on both servers successfully.
- `install-windows.ps1` was run under PowerShell 7 against a throwaway home directory: skills copied, servers registered, Python server pre-fetched, QA self-test passed. The `cmd /c npx` wrapper itself is Windows-only and could not be exercised on Linux.
- `pixel-art-studio`'s example build ran successfully after the patch.
- `hth_qa.py` rejects a flat ellipse and a box sprite, and passes properly shaded sprites.
- An end-to-end headless session drew a 32×32 enemy using the skills and the `pixelart` server.

## Usage tips

- Start a request with the asset type: "Using the HTH skills, draw …". The skills trigger on their own, but naming them helps.
- Give it reference images of art you like. `pixel-art-studio` can *study* a PNG and save its palette and rules.
- Always ask for the 1x master plus an upscaled preview, and expect two or more critique passes before "done".
