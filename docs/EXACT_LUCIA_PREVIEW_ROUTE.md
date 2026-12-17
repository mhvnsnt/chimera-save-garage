# Exact Lucia preview route (2026-12-17)
User rule: no default-model examples, no broken/squashed renders. Preview must match in-game Lucia (tattoos, pink hair, body, nudist outfit) or not be shown.

## Why current renders fail
- Save Garage viewer3d.js setPose: ONE absolute pose {bones:{t,r,s}} over rest; app.js w3dPose offers only 5 named poses (thin/regular/midmuscle/muscle/heavy). No multi-slider combiner in source.
- body3d.js slider preview: procedural mannequin, header says APPROXIMATE/NOT EXACT, game blend shapes only in game.
- 70 pose JSONs local (gc* slider endpoints + named_*): additive undamped stack explodes (shared bones, up to 4 contributors), averaged blend compresses butt/legs, chest tears at volume max. Game kit blend weights/order not exported.
- Textures: n1 512px, HD+ lucia_base_hdp.glb 1.66MB full-size textures exist (Save Garage 1.57 HD+), meshopt decode segfaults locally; nipples/areolas flat in export vs in-game HD/normal detail.
- Tattoo/hair: parlour tattoo kits + Pastel Lilac hair assets absent from wardrobe export; viewer cannot composite his 31 tattoos/pink hair.

## Exact routes, ranked
1. IN-GAME (exact, available now): upload candidate, load manual save, Photo Studio generic-Outfit nude slot, Xbox capture. Capture is ground truth; compare slider changes one at a time (belly depth vs obliques width lesson v7).
2. SixNG v0.50.3 (GPL, Linux/Win/Mac): People section outfit list + body sliders, skin tattoo melanin blending/per-record compositing, hair colour export, rigged GLB. Needs readable own install copy (~224GB Xbox build RPF9 + keys from own executable); Xbox console install has no file export. Day a dump/copy lands: export Lucia outfit+sliders+tattoos+hair, render Blender, gate eye-check.
3. Modmee character editor (VISE plugin, PC translation layer): in-game sliders/tattoos/hair exact, needs PC run of Xbox build.
4. Vice Custom live 3D slider preview: procedural mannequin fallback, not exact; do not present as his Lucia.

## Gate
No Lucia picture shown unless: his sliders, tattoos, pink hair, clean waist-back-ass, HD textures, eye-checked zoom. Until route 1 capture or route 2 export, describe changes in words + slider table only.

## Update 2026-12-17 evening: HD decode fixed, best route implemented
- Meshopt segfault was local tooling, not data. Python meshoptimizer decode of
  EXT_meshopt_compression bufferViews (ATTRIBUTES/TRIANGLES + filters) writes
  uncompressed GLB; Blender 4.0.2 imports lucia_base_hdp.glb clean: 10 objects,
  17 images up to 1024x1024. Script: chimera-save-garage/preview-route/decode_glb.py
  (local only, game GLBs never committed).
- Remaining exactness gaps are data, not decode: kit-blend weights/order for
  33 sliders, 31 tattoo assets, Pastel Lilac hair, in-game HD normal detail.
  Averaged blend = compressed, additive = tears. No honest offline exact yet.
- Industry standard routes: SixNG v0.50.3 People outfit+sliders+tattoo
  compositing+hair colour rigged GLB (needs readable own install copy);
  Modmee F5 in-game editor (VISE, PC translation layer). Both exact because
  game data/code does blending.
- Implemented best here: HD decode pipeline + gate. Next: SixNG day a readable
  copy lands; until then in-game capture is ground truth preview.
