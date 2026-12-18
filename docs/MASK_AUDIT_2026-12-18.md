# Mask audit 2026-12-18 (newest manual save = V23 upload, etag 0x8DF5D0CCB9E3E34)

User was right: not all masks selectable for both. Wardrobe mask items (slot 31ef8d0c, hats): Lucia 24, Jason 28 in catalogue.
Bulk unlock (V20) excluded 'itemdb' rows (never seen in a save, untested) and the game dropped story/watch rows on load/save:
clothing back to Lucia 2194/2223, Jason 2053/2089 in newest save (29/36 dropped, incl Old Person masks).

## Missing wardrobe masks in newest save (granted in V25)
### lucia
- `21d9d3de` 1 Hole Ski Mask (Gray Heather Melange) tags ['itemdb']
- `39189a55` 3 Hole Ski Mask (Green Gun Pattern) tags ['itemdb']
- `4a623ce8` 3 Hole Ski Mask (Navy Gun Pattern) tags ['itemdb']
- `7da2183b` Old Person Mask (Weathered Red, old woman) tags ['game', 'story']
- `a726766f` 3 Hole Ski Mask (Red Gun Pattern) tags ['itemdb']
### jason
- `1113520b` 3 Hole Ski Mask (Red Gun Pattern) tags ['itemdb']
- `19755ec5` Senator Mask tags ['edited']
- `ac5c6ab0` Old Person Mask (Weathered Red, old man) tags ['game', 'story']
- `e05b6c78` 1 Hole Ski Mask (Black Rib Knit) tags ['itemdb']
- `ee948d0e` 3 Hole Ski Mask (Navy Gun Pattern) tags ['itemdb']
- `ff542e8d` 3 Hole Ski Mask (Green Gun Pattern) tags ['itemdb']

## Owned wardrobe masks per character (before V25)
### lucia
- `44f79a15` 1 Hole Ski Mask (Black Rib Knit)
- `e1df5ac9` 1 Hole Ski Mask (Dollar Bills Print)
- `fbb7879a` 1 Hole Ski Mask (Paisley Pattern)
- `d27fd67a` 1 Hole Ski Mask (White Pierced Skull)
- `9f80b78e` 1 Hole Ski Mask (Yellow Smile)
- `652172d2` 3 Hole Ski Mask (Mint)
- `c781ea51` Bigness Mask (Black & White Wires)
- `6d1a3583` Bigness Mask (White & Red Wires)
- `0f9eaf68` Bigness Ski Mask (Navy & Green Tiger Camo)
- `7b4ab8f2` Creepy Woman Mask (Nude)
- `295fd6ea` Creepy Woman Mask (Putty)
- `f7016e22` Diving Mask (Yellow & Blue)
- `99aad10d` Hockey Mask (Cracked Earth)
- `3bfc95ae` Hockey Mask (Metallic Stars)
- `69bb712b` Hockey Mask (Wings of Flame)
- `222545bd` Marcus Blake Ski Mask (Blue & Purple Geometric)
- `c5f31c12` Marcus Blake Ski Mask (White & Black Geometric)
- `4746ac23` Surgical Mask (Light Blue)
- `e971e30f` Tatiana Suarez Ski Mask (Purple & Green)
### jason
- `aac3d157` 1 Hole Ski Mask (Blood Red Skull Stack)
- `e8317c28` 1 Hole Ski Mask (Gray Heather Melange)
- `3d3e0b99` 1 Hole Ski Mask (LMAO Graffiti)
- `6ebe21f1` 1 Hole Ski Mask (Navy Barbed Wire)
- `1bcde244` 1 Hole Ski Mask (Paisley Pattern)
- `4615bc13` 3 Hole Ski Mask (Mint)
- `efa389f0` Ahol Ski Mask (Black & Lime)
- `bae12188` Bigness Ski Mask (Navy & Green Tiger Camo)
- `96ca337c` Caricature Mask (Putty, smiling face)
- `52250128` Creepy Man Mask (Nude)
- `3ca5f7b6` Diving Mask (Yellow & Blue)
- `88c33563` Hockey Mask (Black & White Spikes)
- `a4e1df9b` Hockey Mask (Cracked Earth)
- `8ecbb36f` Hockey Mask (Metallic Stars)
- `779092fe` Hockey Mask (White & Red Spikes)
- `7d8410e0` Hockey Mask (Wings of Flame)
- `bd62256e` Hoxxoh Ski Mask (Black & White)
- `58cce181` Luchador Mask (Navy, Red & Silver)
- `e5ed7680` Marcus Blake Ski Mask (Blue & Purple Geometric)
- `b9371d14` Marcus Blake Ski Mask (White & Black Geometric)
- `88da602e` Senator Mask (Peach Beige)
- `a5897208` Surgical Mask (Light Blue)

## Cross-character gaps (no wardrobe item exists for the other body; items.add refuses, model is mr1/fr1-specific)
- Lucia has no: ['1 Hole Ski Mask (Blood Red Skull Stack)', '1 Hole Ski Mask (LMAO Graffiti)', '1 Hole Ski Mask (Navy Barbed Wire)', 'Ahol Ski Mask (Black & Lime)', 'Caricature Mask (Putty, smiling face)', 'Creepy Man Mask (Nude)', 'Hockey Mask (Black & White Spikes)', 'Hockey Mask (White & Red Spikes)', 'Hoxxoh Ski Mask (Black & White)', 'Luchador Mask (Navy, Red & Silver)', 'Old Person Mask (Weathered Red, old man)', 'Senator Mask', 'Senator Mask (Peach Beige)']
- Jason has no: ['1 Hole Ski Mask (Dollar Bills Print)', '1 Hole Ski Mask (White Pierced Skull)', '1 Hole Ski Mask (Yellow Smile)', 'Bigness Mask (Black & White Wires)', 'Bigness Mask (White & Red Wires)', 'Creepy Woman Mask (Nude)', 'Creepy Woman Mask (Putty)', 'Old Person Mask (Weathered Red, old woman)', 'Tatiana Suarez Ski Mask (Purple & Green)']
- Luchador Mask and Senator Mask are Jason-only items; no fr1 Lucia version in catalogue/itemdb/try-on. Cross-grant would need raw row + outfit-kit test on throwaway slot, game may drop/not show.

## Costume / try-on masks (not wardrobe items, outfit-slot only)
tryonpieces sub=masks: 111 pieces (Jason 80, Lucia 31); mascot/animal/rabbit/werewolf/demon/gas/skull/ski/diving/hockey masks other characters wear. None can be added to wardrobe; worn via outfit editor allowUnwritten into a saved outfit slot, masks stay on from car trunk, Saved Outfits takes them off (PS5-tested notes in tryonpieces.py).
Full list in save-garage-src/engine/tryonpieces.py PIECES sub='masks' + garmentnames costume labels (103 costume mask kits).

