# Preview crushing/deforming fix — Muse Fringe 2027-01-01

## Defects (why preview crushed, game does not)
1. Uniform bone scale `s=[local,local,local]`: girth also scaled bone LENGTH
   (local X is length axis on every SKEL bone, verified child translations).
   Spine/limbs stretched or crushed, height changed, counter-scaled
   head/hand/foot pinched joints. Game uses blendshape morphs: cross-section
   only, length/height held.
2. Sharp girth jumps (Jason V34 hip 1.329 -> waist 1.136 -> chest 1.34)
   pinched waist, split jacket/crew-neck, skin poke. Blendshapes distribute.
3. Hide-region culling deleted underlayer triangles; at extreme girth the
   culled band showed as waist holes.
4. Rigid garment skinning, no cloth/refit: fit gaps at waist/foot.
5. Bake cache key sliders+files only: girth-method change reused old bake.
6. Flat raster light, no level-look art, no tattoo overlays in assets3d:
   shading/skin still not game lighting (named limit, not deformation).

## Fix in preview/exact_preview.py
- Cross-section-only scale `s=[1,local,local]` (length axis held).
- Girth-chain smoothing hip/lowBelly/waist/chest/neck, arm, leg chains.
- No hide-culling in preview spec.
- Garment fit inflation 5mm along normals (game refit stand-in).
- Bake cache v6.

## Proof
Clean current vs V34 front/back/side rendered
preview-route/options-2027-01-01/clean-preview4/ (local, game assets not
committed). Proportions/height held, Lucia clean, Jason Bane thick.
Residual named: small waist skin triangle Jason V34 front + slide/foot fit,
Police shirt/beard stand-ins, tattoos/levels not drawn. Only in-game Photo
Studio is exact.
