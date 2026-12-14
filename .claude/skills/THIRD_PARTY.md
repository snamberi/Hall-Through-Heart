# Third-party skills

These skills were copied from public repositories, each with its own license file.

| Skills | Source | License |
|---|---|---|
| gamedev-2d-art-* (11) | github.com/claude-dev-suite/claude-dev-suite (skills/gamedev/2d-art) | MIT |
| aseprite-live, pixel-art, pixel-animation, pixel-dithering, sprite-export | github.com/OpenScaleOrg/Aseprite-Plugin | MIT |
| pixel-art-creator, pixel-art-animator, pixel-art-exporter, pixel-art-professional | github.com/willibrandon/pixel-plugin | MIT |
| codixel (with core/pixel.js) | github.com/mankidev/codixel | MIT |

The Aseprite and pixel-plugin skills drive Aseprite through an MCP server
(not installed here); without it their guidance still applies, but their
tools are not available. github.com/aldegad/sprite-gen was not installed:
it needs its own Python engine and signed-in or paid image-generation
services.

## HTH art kit and HTH skills (added from the user's zips)

| Skills | Source | License |
|---|---|---|
| pixel-art-studio | github.com/Gamezxz/pixel-art-studio (patched for Windows) | MIT, `third_party_licenses/pixel-art-studio.LICENSE` |
| pixel-art-rules | rule base of github.com/with-pebbly/aseprite-ai-artist, repackaged without Aseprite | MIT, `third_party_licenses/aseprite-ai-artist-rules.LICENSE` |
| hth-art-review, hth-character-anatomy, hth-combat-animation, hth-creature-boss-design, hth-environment-art, hth-pixel-art-fundamentals, hth-weapons-armor | custom (HTH art kit, see `HTH_ART_KIT.md`) | - |
| hth-pixel-art-style, hth-boss-design, hth-boss-combat, hth-boss-arena, hth-boss-animation-vfx, hth-building-exteriors, hth-building-interiors, hth-props-decoration | custom (HTH skills), adapted portions noted in each `NOTICE.md` | MIT / Apache-2.0 portions |

The kit's two MCP servers (`pixel-art`, `pixelart`) are not registered here.
The repository's own boss drawing pipeline skill was renamed from
`hth-boss-design` to `hth-boss-drawing` so the new concept skill could take
that name.
