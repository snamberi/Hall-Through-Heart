# Hall Through Heart (HTH) — art style sheet

> **Edit this file to match the game.** Every hth-* skill reads it and it overrides
> their defaults. Values marked `[DEFAULT]` were chosen as sensible starting
> points and have not been confirmed for HTH yet — replace them, then delete the tag.

## Camera and scale
- View: side-view platformer / action, characters in 3/4 side facing `[DEFAULT]`
- Base tile: 16×16 px `[DEFAULT]`
- Player character: 32×32 cell, figure ~26–28 px tall, 3–3.5 heads `[DEFAULT]`
- Standard enemy: 32×32 to 48×48 cell `[DEFAULT]`
- Elite / mini-boss: 64×64 `[DEFAULT]`
- Boss: 96×96 to 128×128, may span multiple layers/parts `[DEFAULT]`
- Weapons/items (inventory icon): 16×16, on-body/held: drawn into the character cell `[DEFAULT]`
- Display scale: integer only (×3 or ×4 at 1080p) `[DEFAULT]`

## Palette
- Master palette: Resurrect 64 (Lospec) `[DEFAULT]` — load with `load_palette`
  (`source` = list of hex or a `.hex` file) / `Sprite(palette=...)`.
- Per-sprite colour budget: characters ≤ 16, enemies ≤ 16, bosses ≤ 32, tiles ≤ 8 per tile, icons ≤ 10 `[DEFAULT]`
- Ramps: 3–5 steps, hue-shifted (shadows → cool/purple, highlights → warm/yellow).
- Theme colours: "heart" accent = warm crimson/rose for the player and life/ability FX;
  "hall" = desaturated cool stone/blue-violet for environments so actors pop `[DEFAULT]`.
- Pure #000000 only for the outermost outline if at all; pure #FFFFFF only for 1-px speculars/sparks.

## Light
- Key light: top-left, slightly in front `[DEFAULT]`. Same for every asset.
- Ambient/bounce: cool, from below-right, used only as a 1-px rim on round forms.
- Emissive sources (torches, magic, eyes) may add local light; note them per asset.

## Line and finish
- Outline: selective (selout) 1 px on characters, enemies, items; no outline on
  background/parallax layers; tiles outlined only on their walkable top edge `[DEFAULT]`.
- Manual AA: allowed on curves ≥ 24 px; never on the outer silhouette against transparency.
- Dither: none on sprites; sparse ordered dither allowed on large backgrounds/skies only.

## Animation
- Base frame rate: 12 fps sprite timing (≈83 ms ticks), hold key poses with per-frame durations `[DEFAULT]`
- Pivot: bottom-centre of the feet; weapons carry a grip pivot.
- Required player set: idle (4–6), run (6–8), jump (rise/apex/fall/land), attack light (4–6), attack heavy (6–9), hurt (2–3), death (6–10) `[DEFAULT]`

## Export
- 1x master PNG per asset, spritesheet (rows per animation tag) + JSON (frame rects, durations, tags, pivots).
- File naming: `category/name_action.png` e.g. `enemies/ghoul_attack.png` `[DEFAULT]`
- Engine: unknown — record it here (Godot / Unity / GameMaker / custom) so exporters match.
