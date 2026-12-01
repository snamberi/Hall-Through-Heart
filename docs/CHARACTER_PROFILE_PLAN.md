# Character profile: first draft

A draft to start from; it will change once the full description is in.
Nothing here is built yet.

## Today

The Character screen (`scripts/ui/character_menu.gd`, menu id
`attributes`) holds two things only: the six attributes with +/- and
Apply on the left, and a list of combat, defence and utility numbers on
the right. The name box, XP and respec sit in its header. Everything else
about the character is spread out: the look in the Wardrobe, worn gear in
the Inventory, titles in the Codex, class in Class, evolution in
Evolution.

## The idea

One screen that is the character: who they are, how far they have come
and what they wear, with the attribute work kept as one tab of it.

```
+------------------------------------------------------------------+
| [Overview] [Attributes] [Stats] [Records]                  Close |
+---------------------+--------------------------------------------+
|   (large figure,    |  NAME  ·  chosen title                     |
|    turning slowly,  |  Race · Class / Second class · Evolution   |
|    wearing all of   |  Level 312   [========-------] XP          |
|    the gear)        |                                            |
|                     |  Progress (the milestone track)            |
|  helmet   amulet    |  o--o--o--o--o--o--O--.--.--.--.   Act II  |
|  chest    ring ring |  Next: Magic at 250 (done) · Gems at 275   |
|  legs     belt      |                                            |
|  boots    trinkets  |  At a glance                               |
|  weapon   shield    |  Health  Mana  Stamina  Damage  Armour     |
|                     |  Ego     Oath rank   Road Standing         |
+---------------------+--------------------------------------------+
```

### Tabs

1. **Overview** (opens first)
   - A large figure of the character in their gear, with their race's
     look, evolution stage and worn armour. It turns between facings
     slowly, or by dragging.
   - The equipment slots round it: hover for the item card, click to
     open it in the Inventory.
   - Name and the title shown under it. Pick the title from those
     earned.
   - Race, class, second class and evolution stage, each with its icon.
     Click one to open its screen.
   - Level, XP and the milestone track from the progression plan:
     milestones passed lit, the next two named, the act you are in.
   - A row of the most important numbers.
2. **Attributes**: the current attribute screen as it is (the six
   attributes, Apply, Reset, respec).
3. **Stats**: the full list of numbers, grouped as now, each with a
   hover card saying where it comes from (gear, attributes, talents,
   buffs), from the bonus ledger.
4. **Records**:
   - Time played, days survived, deaths, kills, bosses felled.
   - Distance walked, structures found, highest land level reached.
   - Oaths kept and broken, caravans brought in, roots bound.
   - Achievements done out of all.

### Look

- The game's current interface style (book panels, the chosen skin's
  frame and metal).
- The figure stands on a small round of the ground it was last on.
- Pixel art only, whole-pixel scaling.
- Fits at phone size: the figure goes above the details, and the tabs
  become a row of icons.

## Questions for the description

- Should the figure be large and central (like a paper doll) or smaller
  beside the details?
- Can other players see your profile in multiplayer (inspect)?
- Should titles, a portrait frame or a banner be things you earn and
  show off?
- Anything that must be on the first page that is missing here?
