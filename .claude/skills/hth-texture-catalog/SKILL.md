---
name: hth-texture-catalog
description: Build or update Hall Through Heart's texture catalog, the numbered, searchable page of every texture in the game that the user picks reference targets from. Use when art is added, removed or redrawn, when the user asks for "the list of textures", or to look up what a catalog number (#214) refers to.
---

# Texture catalog

`tools/style/catalog.py` walks the game's art and names every texture from
the game's own tables: terrain names, `Flora.Tall`, enemy names in
`enemy_db.gd`, item names in `item_db.gd` with `item_icons.gd`, `Prop.Decor`
and `Prop.Art`, house and structure frames, ability and map icon tables,
then every remaining PNG file. It writes thumbnail atlases (`atlas0.png`...)
and `textures.json` (id, category, group, name, file, where in the file).

## Rebuild

```
python3 tools/style/catalog.py "$PWD" OUT_DIR
cp tools/style/catalog_page.html OUT_DIR/index.html
```

Then publish `OUT_DIR/index.html` as an Artifact with every `atlas*.png` and
`textures.json` as supporting `files`. Republish to the same URL the user
already has: it is in the conversation, or find it with the Artifact tool's
`list` action ("Hall Through Heart Textures").

## Numbers must stay stable

The user refers to textures by number. Numbers come from the order of the
walk, so:

* Add new textures **at the end of their group's walk** and never reorder the
  sections of `catalog.py`.
* If a texture is removed, keep its slot (comment why) rather than shifting
  everything after it.
* After a rebuild, check that a few known numbers still name the same thing,
  for example the first item and the first creature.

## Looking up a number

Load `textures.json` and find the entry with that `id`: `file` and `where`
point at the source sheet and frame; `hth-art-pipeline` says which tool draws it.
