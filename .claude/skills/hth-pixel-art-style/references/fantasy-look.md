# The fantasy look (the user's reference, December 2026)

The user rejected plain, flat creatures ("too basic") and asked for a richer
fantasy look. The 8-colour cap is gone: use as many colours as the drawing
needs, in clean hue-shifted ramps. These are what the reference shows; every
creature, boss and texture follows them.

## What makes a creature "fantasy", not "basic"

1. **A story in the kit.** Every creature carries 2-4 things that say who it
   is and where it lives:
   - goblin: a fur mantle on the shoulders, a torn red cape trailing behind,
     a belt with a pouch and a little skull charm, bone and brass rings in
     the ear, wrapped shins, a crude knife;
   - slime: red-capped mushrooms and a twig with leaves growing out of its
     back, dirt clods and roots at its base, glowing ooze dripping and
     bubbles rising, a swallowed skull and bone inside;
   - wolf: a leather harness with a buckle and a hanging red cloth, a
     glowing rune on the flank, a blue spirit flame streaming off its back.
2. **Rich materials.** Each material has its own 4-6 tone ramp: skin with
   darker mottled spots and warts, fur in clumps with pointed tips and a
   lavender shadow, worn leather with a light edge, bone with a warm light
   and a grey shade, cloth with folds and frayed tatters, glossy slime with
   one big soft specular and a bright rim on the shadow side.
3. **Glow accents.** Magic and life read as emissive colour: lit eyes (a red
   or ice-blue pupil with a bright core), runes, spirit flames, glowing ooze.
   An emissive part may tint the pixels right around it. Floating motes are
   allowed as 1-2 px sparks around the creature, still fully opaque.
4. **Bigger silhouette.** Fur, capes, mushrooms and flames break the outline
   so the shape is jagged and interesting, never a plain blob. The creature
   fills its tile.
5. **Dark, saturated outline.** A very dark, hue-shifted outline (navy,
   violet, deep green), lighter or broken where light hits, never `#000000`.
6. **Contrast.** Dark, cool shadows against warm lights; the face is the
   brightest-contrast spot.

## What stays

- True pixel grid, no partial alpha, no soft brushes, nothing downscaled.
- Light from the top-left; ramps hue-shift (cool shadows, warm lights).
- Coloured outline, never `#000000`.
- Silhouette first; no primitive shapes as final forms.
- Everything except trees, houses, structures and bosses fits in one tile
  (44 px).
- Clusters, not noise: texture (spots, fur, grain) is drawn as deliberate
  clusters of 2+ pixels, not random speckle.
