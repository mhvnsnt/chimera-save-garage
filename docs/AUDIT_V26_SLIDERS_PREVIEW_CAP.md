# V26 uploaded slider audit + why preview hips look smaller

Source: edit-package-v26-rebased-lucia-2026-12-20/slider_table.json (uploaded, UPLOAD_VERIFIED run 50600993368).

## Exact uploaded values (Lucia)
- Levels: Muscle Max (strength 3/4 in-game max, not Max Enhanced), Body Fat Max (weight 3/3), body 15 Overweight Strong, look muscle 90 / weight 100. Cardio 2/3, Focus 3/3 preserved.
- Weight hip 1.0 MAX, Weight butt (#23) 1.0 MAX, Weight thigh (#31) 1.0 MAX — already 1.0 in newest manual save, kept max.
- Muscle hip 1.0, Muscle butt 1.0, Muscle thigh 1.0; all 14 Muscle sliders 1.0.
- Butt shape 1.0, Thigh upper width 1.0, Hip height 1.0.
- Other weight: calf/chest/forearm/shoulder/upper arm 1.0, obliques 0.6, back 0.2, belly 0.0, neck 0.0.
- Chest volume 0.4, height -0.2, lift 0.2. Other controls 0.2 each.

So the numbers ARE at max in the save. The preview is what shrinks them.

## Why preview hips look smaller (measured)
Save Garage bodyPose girth formula, cap 1.34:
- Hip raw = 1 + .16(weight hip) + .10(muscle hip) + .13(butt shape) + .13(weight butt) + .09(muscle butt) = 1.610 → capped 1.340. Cap eats 0.270 = 44% of the increase.
- Thigh raw = 1 + .16(weight thigh) + .15(muscle thigh) + .13(thigh width) + .05(butt shape) + .05(weight butt) = 1.540 → capped 1.340. Cap eats 0.200 = 37%.
- Chest raw 1.490 → capped 1.340.
- Without weight hip/butt/thigh, preview hip would be 1.320 / thigh 1.330; adding all three max sliders moves preview only +0.020 hip / +0.010 thigh instead of raw +0.290 / +0.210.
- Body Fat Max level itself has no preview asset at all, so fat level adds nothing in preview.

In game she will read wider/fatter than every preview image. Preview is approximate, never exact; exact needs in-game Photo Studio capture or SixNG with readable install.

## Defects named
Tattoos absent (not in preview assets), hair sparse/pale vs in-game, visor covers eyes in face view, girth cap understates hip/thigh/chest, fat level not represented, shape-label sheets are girth presets not game levels.
