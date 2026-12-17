# Lucia full-nude (Nudist) outfit route — saved for reuse

Prep only as of 2026-12-17: applied to the local v3 edit package, NOT uploaded.
Nothing changes in game until that package is sent and the outfit is equipped.

## Exact outfit (Save Garage bundled saved outfit, PS5-tested 4 Dec 2026)
- Outfit id: `l-fd375f91`, who: lucia, name: Nudist
- Slot: `fd375f91`, WardrobeName label: `e4cdbfa1`, flag: 1
- Kits (garment, state): `[["c0c41438","44e21c90"],["de83cfed","44e21c90"]]`
  - `c0c41438` = Nudist costume piece, `de83cfed` = Nudist costume piece
  - No top garment, no bottom garment: full nude state, both at once.
- Save Garage note: undresses the character; anatomy stays covered and the game
  may put underwear back after a load or cutscene. Re-equip the saved outfit to restore.
- Not this one: `l-e251a9c6` (flag 0, slot e251a9c6) kits
  `[["c0c41438","44e21c90"],["cea5ad51","44e21c90"]]` — `cea5ad51` is a G-string,
  so that variant keeps a bottom.

## Route (shipped Save Garage code only, no hand writes)
1. Decode Xbox ASAV container to JSAV (`xboxsave.decode` with the local keys file).
2. `savedit.apply(jsav, {"outfits": {"lucia": {"add": ["l-fd375f91"],
   "clear": ["fd375f91"], "place": {"l-fd375f91": "fd375f91"}}}})`
   - Clear+place was required because Lucia's saved-outfit slots were 10/10 full;
     the generic "Outfit" in slot fd375f91 was replaced. With a free slot, plain
     `{"outfits": {"lucia": ["l-fd375f91"]}}` is enough.
3. Re-encode with the original container as template (`xboxsave.encode`),
   rebuild the 296-byte header (`xboxsave.save_game_header`).
4. Verify: header check true, decode-back JSAV identical, title unchanged,
   outfit slot reads Nudist / 2 pieces, Lucia body sliders equal before/after.

## Body shape
Outfit edit does not touch body sliders. Current Lucia build (body code +
max muscle/weight, 33 sliders) verified unchanged by this edit, so the nude
outfit wears on the current body shape. Saved outfit is not auto-worn:
equip it from Wardrobe > Saved Outfits in game.

## Proven result (2026-12-17, local v3 package)
- Log: Saved outfits added (Lucia) 1, names [Nudist], slots [fd375f91],
  garments 2, itemsAdded 0, notItems 2.
- Save_Game_Data 784112 B, sha256 ac87a09e63794a4ed1919f05b223e67dd5230531db70ec61ca48b792b30027c7
- Save_Game_Header 296 B, sha256 06345198196f3f4b678de4b9387c3546e45693836698f54ffec660383c2452d9
- Save files themselves are never committed; this doc is the reusable route.
