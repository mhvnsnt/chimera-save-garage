# Can body shapes be selectable in game (outfit slots / look presets)?

Research 2026-12-17, from Save Garage source (engine/outfits.py,
engine/charlooks.py, engine/outfitdata.py, engine/bodysliders.json).
User question: put body shapes/morphs as selectable things in game, like
attires, without loading/reloading the save each time. Not building yet.

## How the save stores it (two separate systems)

1. **Body shape sliders live in the look records**, not outfits.
   Each slider amount is a kit on its own control layer (bodysliders.json:
   35 controls, one kit per amount). Save Garage writes picked slider kits
   into every look record of the character, after the last body-shape kit
   (charlooks.py body_shape). One kit per control; the amounts add to the
   build's own. There is exactly one active shape per character — no list
   of alternate shapes anywhere in the save layout Save Garage knows.

2. **Saved outfits are garment lists only.**
   PlayerSavedOutfits: 31 slot records per character, 11 outfit slots
   (game lists 10; slot a1205245 hidden). A record is
   IncludedKits [{KitName: garment, StateName: how worn}],
   KitPedDefinitions (empty in every save checked), WardrobeName label,
   flag. Equipping an outfit applies its garment kits; the look record's
   body-shape kits are untouched, so shape stays whatever the save says.

## Evidence shape kits don't belong in outfits

- All 443 bundled outfits in outfitdata.py (2,272 kits, 770 unique):
  zero overlap with body-shape kits, zero overlap with slider kits.
- The game empties a saved outfit it rejects (other character's piece,
  unknown piece): drops every garment, keeps only the name (outfits.py,
  game-written save evidence). A shape kit in IncludedKits is an unknown
  garment to the wardrobe — expected outcome is rejection/emptying, or at
  best ignored. Untested on console; no source save shows it working.
- KitPedDefinitions is the one empty field that sounds body-related, but
  it is empty in every save and nothing documents its format. Speculative,
  not a route.

## Look presets (play-as Mandy/Vicki/etc.)

Whole-look presets carry their own body (build + shape controls) and are
written into the look records by the editor. The game itself has no
in-game selector for them — swapping look = save edit + reload, same as
sliders. Gym/eating change build/weight levels in game, but that is the
game's own level system, not the slider layer.

## Verdict

No known save-side route makes body shapes selectable in game like
attires. Shape is one active set of kits in the look records; outfits
carry garments only. Options that exist today:

- Named presets in this repo (Fat Lucia, BBL Skinny Waist Lucia) restored
  by body code + upload — reload required, ~one upload run.
- Multiple manual save slots, each with a different shape, switched by
  loading that slot in game (no upload, but world progress differs per
  slot — only clean if slots are copies of the same point).
- Untested experiment, only if user orders it: one outfit slot with a
  shape kit in IncludedKits on a throwaway slot, load and see if game
  keeps/applies/drops it. Risk is bounded (that outfit record), backup
  first. Expected result per evidence: dropped or ignored.
