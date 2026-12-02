---
name: hth-reference-redraw
description: Redraw a Hall Through Heart texture from a reference image the user sends, matched by its number in the texture catalog (e.g. "#214"). Use whenever the user shares a reference picture for an asset, a group of assets, or the whole style.
---

# Redrawing from a reference

The user sends reference images with a catalog number (`#214`) or a group
("all houses", "the UI"). The catalog page lists every texture with its
number, name and source (`tools/style/catalog.py`, see `hth-texture-catalog`).

## Steps

1. **Find the target.** Rebuild or read the catalog JSON (`textures.json`) and
   look up the number: it gives the file and the frame or column. Find the tool
   that draws that file (`hth-art-pipeline`). If the user named a group, list
   every number in it and confirm the scope in one line before starting.
2. **Read the reference for what transfers**: silhouette, proportions,
   materials, palette mood, detail density, outline treatment. A reference is
   rarely the same size, viewpoint or pixel scale as the game. Translate it to
   the style guide (`docs/STYLE_GUIDE.md`): our scale table, three-quarter
   top-down view, light from the upper left, ink outline, palette ramps. Do
   not trace or downscale the reference into the sheet; redraw it at native size.
3. **If the reference contradicts the guide** (different outline, different
   light, a much richer palette), that is the user telling us the style: tell
   them in one line which rule it changes. Once they agree, update
   `docs/STYLE_GUIDE.md` and `tools/style/palette.py` first, so the rest of
   the game can follow.
4. **Map colours.** Sample the reference's main colours, then snap each to the
   nearest palette ramp, or add a ramp (five tones, hue-shifted) if the
   reference needs a material we lack.
5. **Draw in the owning tool**, keeping the frame size, frame order, pivot and
   ground line. Use `hth-pixel-art` for the craft.
6. **Check.** Look at the reference and `preview.py context` side by side.
   Check that it reads at 1x and that `check_style.py` passes. For an animated
   sheet, look at every row (`preview.py frames`).
7. **Ship** (`hth-ship`) and tell the user which numbers changed, with the
   before/after preview.

## Groups

When one reference covers many textures (all trees, all houses), do one
first, show it, and only then do the rest the same way, so a wrong reading
costs one redraw, not fifty.
