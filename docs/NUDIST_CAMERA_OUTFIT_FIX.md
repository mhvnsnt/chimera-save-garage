# Nudist camera outfit fix — standalone (2026-12-17)

Works with any Lucia body version/shape. Attached to the outfit, not model.

## Root cause
Photo Studio zoom/orbit lock is label-keyed: outfits labelled Nudist
(`e4cdbfa1`) or Stripper (`fb4c383c`) lock the camera. No
sensed-as-clothed flag exists; outfit record is kits + label + number.

Earlier generic-label variant was placed in hidden slot `a1205245`
(wardrobe does not list it) so it could never be equipped — placement error.

## Fix
Listed slot `fd375f91`: nudist kits `c0c41438` + `de83cfed`, label changed
Nudist -> generic "Outfit" (`cbe62f7c`), plus owned necklace `c3a087dc`
so outfit contains a normal garment piece. Hidden slot cleared.
Equip: Wardrobe > Saved Outfits > "Outfit 1".

## Open tests
- Photo Studio zoom/orbit with Outfit 1 (if still locked, lock is
  kit-keyed and no save-side variant exists).
- Death respawn / gym change reverting to clothes: game script behaviour,
  no save flag. Next test if still reverts: PreferredActiveOutfitSlot ->
  `fd375f91` (untested, not written blind).
