---
name: hth-boss-design
description: Design a unique Hall Through Heart boss before any sprite exists - its slot in the game, the one question it asks the player, its one core action, body and motif, a silhouette that reads at the top-down game camera, an 8-colour slot plan that avoids the player's and the UI's reserved colours, and a full boss sheet for art and combat. Use when inventing, drafting, reviewing or reworking a boss or mini-boss concept, its look or its sheet.
---

# Boss visual and identity design

A boss is the game's thesis in one creature: it asks the player one question with its body, its moves and its room. This skill produces the **boss sheet**; abilities live in `hth-boss-combat`, the room in `hth-boss-arena`, motion and effects in `hth-boss-animation-vfx`.

**Load `hth-pixel-art-style` first.** No game edits unless asked; no numbers in the sheet that the project hasn't set (write where the number will live instead).

## Read first

- `hth-pixel-art-style` § Read first (player sprite = scale ruler; palette; outline treatment).
- Design docs: pillars, story so far, where in the game this boss sits, what the player can do at that point (abilities, items, typical upgrades).
- Existing enemies and bosses: roles, shapes, colours already used, so the new boss is told apart from all of them.
- Reserved colours: the player's identity colours, the UI's danger/interactable/heal colours, telegraph colours. A boss must not use them for its body.
- How existing enemies are built in Godot (scene layout, state machine, data files), so the sheet's hand-off matches.

## 0. Weight

| Weight | Use | Steps |
| --- | --- | --- |
| Mini-boss | mid-area gate, one gimmick | 1-4, 6, 9-11 |
| Boss | area finale | all |
| Story boss | a boss with a will the player meets before the fight | all, then `references/story-boss.md` |

## The method

1. **Slot.** Which place in the game calls for it: area end, story beat, or a skill the player must have learned by now. No slot, no boss. If an existing enemy could do the job scaled up, say so first.
2. **The question.** One sentence: what must the player change about how they move or fight? ("Can you stay close to something that punishes standing still?") Two questions mean two bosses.
3. **Core action.** The single strong act that *is* this boss, written as a moment a camera could hold. Its attack verbs, its biggest telegraph, its key pose and its sprite all grow out of it. If the core action could belong to any monster, rewrite it.
4. **Behaviour loop and telegraph.** Whom it watches, how it moves, what it does when hurt. Its biggest attack gets a tell (pose, sound, timing) no other enemy in the game uses. Details and numbers go to `hth-boss-combat`.
5. **Body reason.** Why it has this shape: function, habitat, how it moves, how it senses. Form follows these. A body part the player must target gets a reason to exist and a readable shape.
6. **Motif and family.** Mine the game's own world: its places, materials, myths, the "heart" theme if the story supports it. Same family as its area's enemies → same family mark on the body. Name what you borrowed from other works and what you changed; it must not resemble a famous boss.
7. **Nature.** Weakness the player can exploit with their actual kit; strength that pressures them; what you never show.
8. **Person or instinct.** Bosses with a will: want, wound, belief, contradiction, voice, one line or cry. Monsters: instinct and the trace of what they were. Three habits: while waiting, just before attacking, when falling.
9. **Lore paragraph.** What a first witness would see, hear and feel, core action at the centre. Someone who doesn't know the game should picture it from the words.
10. **Locks.** 3-5 elements every version must keep (shape, accent, signature part, motion).
11. **To art (top-down pixel).** See below.

## Top-down pixel-art visual rules

- **Size in tiles and player-heights.** State the footprint and sprite size relative to the player. Big enough to read as a boss and to have hittable parts; small enough that the arena (with the camera the game uses) shows boss, player and telegraphs at once.
- **Silhouette from above.** Top-down view flattens; readability comes from the outline shape seen from the game's projection, not from a side view. Thumbnail 15-30 flat silhouettes at 1:1 game size, keep 3-5, then rough colour inside the kept ones.
- **One read per state.** Idle, wind-up, vulnerable and enraged states must differ in shape or pose, not only colour.
- **Facing.** Decide how many directions the sprite needs (match the project: 4, 8, or mirrored) and whether the design survives mirroring with the light direction.
- **Weak points** read by shape and value first (an exposed core, a cracked plate), colour accent second.
- **8 colours for the body sheet.** Slot plan: outline · deep shadow · body mid · body light · secondary material mid · secondary light · signature accent · highlight (see `hth-pixel-art-style/references/palette-budget.md`). Effects and telegraphs are separate assets. Phase changes are palette swaps or swapped parts within the same 8 slots, unless the project already splits bodies into separately coloured parts.
- **Coloured outline** tied to the boss's material or the game's outline colour; never black. Danger reads from shape, motion and telegraph, not from making the boss darker than everything.
- **Contrast budget.** The boss is high-contrast against its arena floor, but its telegraphs must stay brighter/more distinct than its body, and the player must stay readable when overlapping it.
- **Detail coherence.** Same pixel density and detail level as the player; size is what makes it impressive, not finer pixels.

## Checks before showing anyone

A fail goes back to the step in brackets.

- **Slot and question**: slot named, one question. (1, 2)
- **Core action**: one act; verbs, telegraph, key pose come out of it. (3)
- **Read**: at 1:1 game size, black-filled next to the player and the area's enemies, it is told apart by shape and motion. (6, 11)
- **Colour**: no reserved colours; 8-slot plan written; coloured outline. (11)
- **Pillars**: names the game verb and emotion it serves. (2)
- **Not someone else's**: borrowings named. (6)

## Boss sheet (deliverable)

See `references/boss-sheet.md`. End the sheet with the branches you dropped, one line each, so the user can pick another direction. Names stay provisional until the user picks.

## References

- `references/boss-sheet.md`: the fields, in order.
- `references/story-boss.md`: extra steps for a boss with a will.
- `NOTICE.md`: sources.
