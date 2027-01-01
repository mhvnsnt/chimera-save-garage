# Game-menu decomp study — viewer rebuild rules (2027-01-01)

Owner correction: first viewer was built without studying named game menus.
This rebuild is from the sources below. Evidence graded plainly.

## Named sources
- GTA VI wardrobe (observation, no public menu decomp found): GTA Playbook
  changing-clothes guide — tabs Outfits > Tops > Bottoms > Footwear >
  Accessories, 10 saved outfits, 5 trunk, Wear Style (n/N), footer
  A Wear / X Add to Trunk / Y Preview Under. https://gtaplaybook.com/gta6/guides/changing-clothes-and-masks/
- GTA V clothing shop (decomp): `clothes_shop_sp`/`clothes_shop_mp` in
  YimMenu/GTA-V-Decompiled-Scripts (.ysc decomp, build 2628); Scaleform
  shop = header+category (index/total), list left, character centre,
  cash top-right, footer X Edit Saved Outfits / LT Zoom / R Camera / B Back / A Select.
  Fonts Chalet London/Comprime in font_lib gfx + fontmap.xml (GTAMods Wiki);
  Pricedown display only. GTA VI menu font unverified.
- Save Garage (save-data RE + own web UI, not Rockstar UI): NotHGM/save-garage
  GPL-3.0, 1.70 Wardrobe studio cards/3D/worn-stack. Borrow data model,
  worn stack, codes; not web chrome. https://github.com/NotHGM/save-garage
- Tekken 8 customization (official Bandai Namco page + patch 1.11):
  character grid > dedicated/shared outfit slots > part categories,
  bright slot outline, footer Confirm/Back/Copy/Favourite.
  https://tk8.tekken-official.jp/en/mode/customize.php
- WWE 2K creation suite (2K manual/guides): Creations > Superstar >
  Attire slots (Ring+Entrance) > Clothing Head/Upper/Lower, left rail,
  right full-body preview, fixed footer Select/Back/Camera/Rotate/Zoom/Save,
  drill-down back one level.

## Layout rules applied
1. Character Select cards (Jason/Lucia) -> 10 Outfit Slots (5 trunk-ready)
   -> Wardrobe editor. Tekken entry, WWE drill-down.
2. Editor tabs exact GTA VI order, LB/RB (Q/E) cycle; Chains/Xeno/NPC/
   Tattoos are labelled extensions after Accessories, not GTA canon.
3. List left with CATEGORY (index/total), preview stage centre-right,
   worn stack right (Save Garage), highlight=preview, Enter/A=Wear,
   Esc/B=back one level, search secondary.
4. Footer fixed bottom-right glyph+verb, Back before Wear:
   X Add to Trunk, Y Preview Under, B Back, A Wear.
5. Dark translucent panels, white text, one accent, condensed sans
   (Barlow Semi Condensed as Chalet stand-in), uppercase headers.
   Original CSS/art only; no game assets, fonts, logos copied.
6. Xbox route unchanged: export code -> Save Garage Outfit Editor /
   Astra XO Xbox trial -> game fully closed -> upload -> read-back verify.
   Small-test first, modded pieces under ~23/character, no ban promise.

— Muse Fringe

## Deeper pass (owner: still not enough like source; clothing GTA VI only,
## layout/presentation from other games)
- GTA V decomp pulled directly: YimMenu/GTA-V-Decompiled-Scripts
  `decompiled_scripts/clothes_shop_sp.c` (319,794 lines). Evidence:
  `instructional_buttons` Scaleform movie requested by name;
  `SET_DATA_SLOT`/`CLEAR_ALL`/`SET_MAX_WIDTH`/`TOGGLE_MOUSE_BUTTONS`
  footer construction; `PAD::GET_CONTROL_INSTRUCTIONAL_BUTTON` glyph+verb
  slots; CSHOP_* text labels (CSHOP_BUY/HAVE/LOCK/ITEMON...).
  Applied: footer bottom-right with NO bar, glyph circles + verbs,
  list rows translucent black, selected row solid white/black text,
  header banner category + (index/total), description strip under list,
  cash/counter top-right, preview character centre-right over stage,
  worn chips bottom-left.
- Tekken 8 customization: portrait outfit-slot cards, big slot numerals,
  clipped corner, bright pink/amber selection outline, character cards.
- WWE 2K Creations: breadcrumb top-left, title, counters top-right,
  left rail + right full-body preview, drill-down back-one-level.
- GTA VI: clothing/assets/tabs only (Outfits>Tops>Bottoms>Footwear>
  Accessories, 10 slots, 5 trunk, A Wear/X Trunk/Y Preview Under).
  No GTA VI menu decomp/assets/fonts copied; figure is placeholder icon,
  tiles are names not photos (Astra pics are hashes, Xeno not scraped).
- Proof: viewer/preview.png = annotated source-layout schematic vs ours,
  PIL layout proof from real catalogue data; no browser screenshot tool
  on this machine, labelled as such, not claimed as game screenshot.
