# Astra XO + Xeno catalogue viewer — 2027-01-01

Owner direction: pull Astra XO / Xeno pieces, chains, NPCs, NPC outfits and
tattoos, make it work on Xbox, show it in a clean organised game-like menu /
viewer — real menus and submenus, not a text dump or terminal screen.

## Pulled legitimately
- Astra XO `jazzbuzz/astraxo-gta6-save-editor` GPL-3.0: catalogue JSON data
  only (clothes_items, clothes, people, tattoos, named/preset outfits,
  customs note, chain/custom code records). No Astra code executed.
- XENO Custom Build author-owned: codes + credit only, no catalogue scrape.
  Permission to Astra recorded in `engine/rims/customs.json` (2026-12-27).
- Save Garage GPL-3.0: named outfits source + proven Xbox upload route.

## Counts in viewer/data.json
Wardrobe 4,976 · chain codes 1,207 · Xeno custom codes 3,931 ·
NPC looks 3,635 · named outfits 50 · preset outfits 34 · tattoos 588.

## Viewer
`viewer/index.html` + `viewer/data.json`, rebuilt by
`tools/build_viewer_data.py`. Layout studied from real game wardrobe /
creation-suite menus: character toggle, left category rail with counts,
submenu chips, search, tile grid, detail panel, outfit tray with ~23-piece
warning, builder-code export.

## Xbox route
Export builder code → Save Garage Outfit Editor (Xeno/Astra codes paste in)
or Astra XO Xbox trial → game fully closed → broker upload → read-back
verify → load manual save, switch character / reload if a look does not show.
Small-test first; trial pieces untested on retail Xbox; no ban-risk promise.

— Muse Fringe

## Rebuild 2027-01-01 (owner correction)
First layout had no named game-menu source. Rebuilt from
docs/MENU_DECOMP_STUDY_2027-01-01.md: Character Select -> 10 Outfit Slots
-> GTA VI 5-tab Wardrobe editor, list left / preview stage / worn stack,
fixed Xbox footer prompts. Preview.png is a rendered layout proof from real
catalogue data (no browser screenshot tool here), not a browser capture.
— Muse Fringe
