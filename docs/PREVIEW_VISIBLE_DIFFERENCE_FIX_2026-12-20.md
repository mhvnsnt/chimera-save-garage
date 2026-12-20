# Visible-difference preview fix — 2026-12-20

## Why it looked unchanged (audit)
1. Outfit hid the body (bustier/cargos/boots over torso/hips/legs).
2. bodyPose girth cap 1.34 ate the max build: hip raw 1.61, thigh 1.54,
   chest 1.49 all clamped, so max vs default read near-identical.
3. bodyPose ignores Chest height, Chest lift, Hip height (rest pose).
4. Muscle/fat LEVELS (Bodybuilder 5/5 etc.) have no preview asset at all.
5. Hair recoloured Intense Dark Brown from the stale Dec 18 colour row;
   in game she is Pastel Lilac. Visor covered eyes/head.
6. Prepped base GLB is hide-region culled for the outfit — base-only
   renders were missing torso/legs until raw unculled base was used.

## Fix
- Uncapped girth 0.60–1.85 (same coefficients), base/nudist + outfit,
  visor removed, Pastel Lilac fc93c855 #b49bd6 (deepened ×[0.50,0.38,0.72]
  so it reads lilac under preview lights; RGB approximate, game has no RGB).
- Before/after: V26 all-max vs V29 hip .21 butt .23 thigh .31 rest default,
  front/back/side, base + outfit. Girths before→after: hip 1.61→1.077,
  thigh 1.54→1.066, chest 1.49→1.00, shoulder 1.32→1.00, arm 1.34→1.00,
  neck 1.13→1.00, waist 1.138→1.00, calf 1.29→1.00.
- Min-vs-max pairs all 32 named sliders, base only, large labeled sheets
  sheet_pairs_01..08 (front; shape6 also side individuals). Chest
  height/lift + hip height via gc delta pose at −1/+1 (actually move now).
- Zoom crops head_neck / bust_torso_arms / hips_thighs; silhouette overlay.

## Still cannot show (named)
Levels/body-shape label, tattoos (no overlay textures), exact hair RGB,
head size (held at 1 by bodyPose; neck girth does move), hair is unskinned
ribbons (sparse, stays at rest), camera auto-frames per variant so
silhouette heights differ — girth numbers are the measurement, not pixels.
Approximate, never exact in-game.
