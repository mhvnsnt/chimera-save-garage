# Clean preview like in-game load — route + fix
Muse Fringe, 2027-01-01

## Why waist triangle / squash / proportion shift
1. Waist triangle (Jason V34 front): base skin showing through jacket opening.
   Cause: hide-culling was disabled wholesale to fix waist holes, so base mesh
   renders under/through garments. Game does opposite: garment hide masks cull
   base skin under opaque clothing, garment itself refits to body shape.
2. Jacket split / pinch: chest girth >> waist girth, rigid garment skinning
   follows spine bones only; no cloth refit. Game blendshapes distribute
   cross-section change over garment vertices weighted to region.
3. Squash/proportion shift: bone-scale girth (even cross-section-only) scales
   every vertex weighted to bone, incl. joints; game uses blendshape/pose
   assets changing cross-section only, length/height/head/hands/feet held.
4. Slide/foot poke: foot counter-scale vs footwear transform mismatch.

## Researched routes (named)
- Save Garage 1.64 bodyPose: scale estimate, labelled approximate.
  PR #464 (romeroej2): exported rig changes relative to neutral pose,
  chest-weight transfer to fitted tops, feet fit, clipping reduction.
  Still estimated clothing fit, console validation needed.
  https://github.com/NotHGM/save-garage/pull/464
- d3n4c3 fork: game own body-shape data experimental (not merged).
- Astra XO Character Studio / Body Sliders: real Lucia/Jason 35 sliders live
  3D, clothes move with body, skin-through fixed 2.3.0; Trial, PC-tested,
  game may differ. https://github.com/jazzbuzz/astraxo-gta6-save-editor
- SixNG: outfit/body sliders/tattoos/barber, rigged GLB, hide/twin culling,
  tattoo bake; needs readable own install ~224GB + keys, no console export.
  https://gta6modx.com/tools/sixng
- In-game Photo Studio capture: only exact.

## Implemented clean gate (preview/clean_preview_gate.py)
- Restore hide-culling for BASE skin only, under opaque garments (game masks);
  never cull garments. Kills waist triangle + skin poke, no waist holes
  because garment mesh covers culled region.
- Girth chain gradient cap: neighbour ratio <=1.12, smooths pinch/split.
- Garment girth floor: garment region girth = max(body regions covered),
  jacket follows chest, does not split at waist.
- Length/height/head/hands/feet held; footwear shares foot transform.
- Proof gate: render current+V34 front/back/side, zoom waist/feet crops,
  reject on skin-through, hole, height change >1cm, proportion shift.
- Residual named: tattoos/levels not in assets3d, Police shirt/beard
  stand-ins, flat light. Exact only Photo Studio.
