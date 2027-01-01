# Leonida Wardrobe XO — Astra XO + Xeno viewer

Clean game-menu viewer for the GTA VI Xbox save wardrobe catalogue.
Open `index.html` (serve the folder, e.g. `python3 -m http.server` in `viewer/`).

Menus, modelled on real game wardrobe / creation-suite layout:
character toggle (Jason / Lucia) → left-rail categories → submenu chips →
search → tile grid → detail panel → outfit tray → builder-code export.

Catalogue (built by `tools/build_viewer_data.py`, data only):
- Wardrobe pieces: 4,976 (Jason 2,546 / Lucia 2,430), 1,938 styles with pictures in source
- Astra chain codes: 1,207
- Xeno custom codes: 3,931
- NPC looks: 3,635
- Named outfits: 50 · Preset outfits: 34
- Tattoos: 588 with body zones

Sources / licence:
- Astra XO `jazzbuzz/astraxo-gta6-save-editor`, GPL-3.0 — catalogue data
- XENO Custom Build (build.xenoking.com) by XENO — codes + credit only,
  permission recorded in Astra `engine/rims/customs.json`; catalogue not scraped
- Save Garage `NotHGM/save-garage`, GPL-3.0 — named outfits + Xbox route

Xbox route: export builder code → Save Garage Outfit Editor / Astra XO Xbox
trial → game fully closed → proven broker upload → read-back verify → load
manual save. Keep modded pieces under ~23 per character. Small-test first.
Trial routes are untested on retail Xbox for these pieces; no ban-risk promise.

— Muse Fringe
