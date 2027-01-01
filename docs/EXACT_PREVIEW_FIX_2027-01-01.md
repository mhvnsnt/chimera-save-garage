# Exact preview: why renders differed, fix, limits — Muse Fringe (2027-01-01)

## Plain answer
You were right. The V34 preview outfit was **not your current outfit**. It was
the outfit from 2026-12-18, reused silently. Hair was patched current by hand,
outfit/body profile was not. That is why they weren't dressed like in game.

## Proven root causes (audited newest manual save vs preview profile)
- Preview profile `preview-route/current-save/profile.json` = download
  `gta6-xbox-20261218-160723`. Lucia: Zip Cropped Bustier / Cuffed Utility
  Cargos / Beach Visor. Jason: Ahol Sweatshirt / Eris Leggings / Cape / waist bag.
- Newest manual save (2027-01-01) worn, zero overlap:
  - Lucia: Police shirt, Eris Basics Shorts, Combat Boots, Eris Elite Cap,
    Raul's Sunglasses, Police duty belt. Hair Pixie Cut Pastel Lilac.
  - Jason: Badges Jungle Jacket, Confetti Crew Neck, Slim Stretch Chinos,
    Santo Capra Slides, 3 Hole Ski Mask Green, Cuban chain, gold watch/ring/
    bracelet/hoops. Hair Skinny Box Braids Jet Black, Light Growth beard.
- Code cause 1: `render_all_hairstyles.bake_body()` hardcoded
  `current-save/{who}_spec.json` + `current-save/profile.json`.
- Code cause 2: bake cache key was sliders only, so a new outfit with same
  sliders reused the old baked outfit.
- Body cause: preview girth is bone-scale maths (Save Garage `ui/body3d.js`
  bodyPose, itself labelled APPROXIMATE: game uses blend shapes on its rig).
  Level look (muscle/weight look values) and tattoo overlays are not in
  Save Garage assets3d, so neither was shown. Flat raster light, strand-hair
  ribbons, hide-region culling and garment fit weights add the glitched look
  at extreme sliders (Jason V34 shoe/skin poke-through remains, named).

## Fix landed
- `preview-route/exact_preview.py`: reads worn outfit, hair, beard, sliders,
  levels, tattoos fresh from the save file given, every run. No stale profile.
  Pieces with no model are named, never faked silently.
- `bake_body(who, spec_path, profile, out_dir)`: parameters, cache key now
  includes worn file labels/paths + hair (v5).
- `preview-route/audit_exact_preview.py`: read-only save audit.
- Proof sheet current vs V34, both in the real worn outfit/hair:
  `preview-route/options-2027-01-01/exact-preview/sheet_exact_preview_current_vs_v34.png`
  (workspace; renders not committed, scripts/docs are).

## Named missing/stand-ins in proof
- Lucia Police shirt `a1f3e038`: no model in Save Garage assets3d manifest
  (generated 2026-12-13, re-fetched 2027-01-01, same). Police vest `24fa27f3`
  shown as labelled stand-in so she is not topless/glitched.
- Jason Light Growth `bd527351`: no model; `d1259691` beard stand-in labelled.
- Tattoos: Lucia 31 / Jason 30 worn, listed in profile json, not drawn
  (overlay textures not in assets3d).
- Body: capped bodyPose girth (0.80–1.34, Save Garage official), still an
  approximation of game blendshapes; chest height/lift, hip height at rest.

## What exact route exists / limits (studied tools)
1. **In-game Photo Studio / wardrobe capture after upload = only exact.**
   Ground truth for outfit, body, tattoos, hair colour, lighting.
2. **Save Garage 1.70 Wardrobe + Body sliders View in 3D**: real base +
   garments, idle animation, HD textures; bodyPose approximate by its own
   banner, clothing fit estimated, console-capture validation still needed
   (PR #464). Best offline route if its viewer is driven with the fresh save.
3. **Astra XO Character Studio/Custom Build**: one 3D figure, clothes/hair/
   tattoos/body sliders, 3,815 NPCs, 13,000+ outfits; Trial = PC-tested,
   not proven console; own note: game may show body a little differently.
   Xbox fork is VODKA-emulator only, not retail.
4. **SixNG**: People outfit + Customize Outfit (clothing/tattoos/barber),
   body sliders, rigged GLB export, hide-mask/tattoo/hair-underpaint recompute.
   Needs readable own install RPF9 (~224 GB) + keys; user has no PC, console
   install not exportable. Exact-assets route, blocked on install access.
5. **Xeno**: outfit codes into Save Garage, no character preview of its own.
6. Our raster pipeline: now outfit/hair-exact from save, body approximate.

## Gate going forward
No preview shown unless: profile read from the same save being previewed,
worn list printed and matched, missing models named, body labelled
approximate, current-vs-new side by side. Stale profile = fail, do not show.
— Muse Fringe
