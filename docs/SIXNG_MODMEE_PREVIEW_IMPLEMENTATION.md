# SixNG / Modmee preview implementation (2026-12-17)

User direction: show Lucia exactly as she renders in game, from his save
model (not default), fixed images. No extra strict laws beyond his words.

## Done here
- Cloned holdmysocks/SixNG and Modmee/modmee-character-editor (shallow,
  local preview-route/tools/, GPL tools not vendored into this repo).
- Downloaded SixNG v0.50.3 Linux x64 release, ran it: binary works.
  `sixng info` stops with: no game folder set, pass --game <folder with
  GTA VI install>. No .rpf archives exist on this machine (searched).
- Extracted Lucia data from save: 35 sliders (Strong Lucia), levels
  strength 4/cardio 3/focus 3, hair Long High-Volume Center Part /
  Pastel Lilac, 31 worn tattoos by name/id. Profile:
  chimera-save-garage/preview-route/lucia_profile.json (local).
- HD Lucia GLB decode pipeline exists (preview-route/decode_glb.py).

## Exact blocker
Save file contains IDs and slider values only. It does not contain
meshes, tattoo textures, hair strands, or kit-blend weights. Those live
in the game install archives (RPF9, ~224 GB Xbox Series build).
- SixNG needs: readable own install folder with .rpf archives
  (--game / SIXNG_GAME), ~3.3 GB index space. Then: index, outfit/
  ped-variations export Lucia with sliders+tattoos+hair to GLB, render.
- Modmee needs: GTA VI running on Windows PC runner (VODKA/larp/etc)
  with VISE working (F4 menu), plugin in plugins folder, F5 editor.
  This machine is Linux, no game install, no VISE.
- Xbox console install has no file-export route to this machine.

## Next step when game files land
1. sixng --game <install> info; sixng index levels textures packs data common
2. Export Lucia outfit with profile sliders/tattoos/hair (SixNG People/
   outfit route), or run Modmee F5 on PC runner and capture.
3. Render front/back/side, show user. Compare one slider change at a time.
