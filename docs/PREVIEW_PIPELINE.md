# Preview pipeline — see outfits/masks before the save loads (2026-12-18)

User direction: pull in everything industry-standard from Save Garage so edits
can be shown as they will look in game BEFORE loading the save.

## Wired and proven this session

`preview/preview.py` + `preview/render_preview.py` + `preview/decode_glb.py`
(local working copies in `chimera-save-garage/preview-route/`, meshoptimizer
in `preview-route/pylibs/`, asset cache in `preview-route/cache/` — game GLBs
and renders are never committed).

Route: Save Garage's own hosted 3D models at `savegarage.dev/assets3d/`
(SixNG exports from game files; manifest generated 2026-12-13, held locally:
6,129 garment variants, 24 mask-slot pieces, Lucia+Jason HD+ bases, hair,
70 slider poses). Fetch with curl (Cloudflare blocks Python urllib — same
reason Save Garage `engine/assetgrant.py` uses curl; official releases use a
relay grant, direct reads currently work in grace mode). Meshopt-decode,
assemble in Blender 4.0.2 Eevee: HD+ base + hair + each garment/mask piece
rebound to the base skeleton by bone name (manifest skinning convention),
render front/back/side/face 900px.

    preview.py --char jason --items 0703d646 --out <dir>
    preview.py --char lucia --items 644087ce,315c9c28,e7055eb5,daf6ac13 --out <dir>

Proof renders (local `preview-route/proof-jason-mask/`,
`proof-lucia-outfit/`, eye-checked): Jason gas mask exact on face, eyes
visible, clean body, no squash. Lucia saved biker outfit exact pieces —
Andy's Biker Jacket with back print, cuffed denim shorts, knee-high boots,
hoop bandeau — front/back clean.

## Exact vs not yet (named defects, next wiring)

- EXACT: garment/mask/hair meshes and textures (HD+ tier, native textures),
  piece fit on the base skeleton.
- Tint not applied: bandeau/boots render white instead of black/almond
  snakeskin. Manifest carries per-item `tint {palette, rows}`; viewer3d.js
  `setTint/tintTree` is the reference implementation to port.
- COLOR_1 hide regions not applied: feet poke through boot fronts.
  Manifest `conventions.regions` + per-item `hides` masks define the rule
  (viewer3d.js `cull()`).
- Strand hair does not render in Eevee import (bald in proofs); hair GLB is
  strand curves — needs curve/bevel conversion or the web-tier hair mesh.
- Body-slider shape NOT applied: base body only. 70 pose JSONs are single
  absolute poses; multi-slider kit-blend weights are game data not exported
  (see EXACT_LUCIA_PREVIEW_ROUTE.md). Slider preview stays approximate until
  SixNG with a readable install copy, Modmee on a PC runner, or in-game
  Photo Studio capture (ground truth).
- Tattoos/pink hair colour: not in wardrobe export; same routes as above.

## Gate before showing the user

Front/back/side/face, eye-checked, defects named in the same message.
Outfit/mask previews may be shown as exact-piece; never present base-body
renders as his slider-shaped Lucia/Jason.
