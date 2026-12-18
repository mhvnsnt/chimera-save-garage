# Render crushing audit + Lucia in-game Max fat/muscle V26 (2026-12-18)

Owner direction: Lucia body fat in-game Max whole body + muscle in-game Max
whole body (not editor/slider max, not Max Enhanced), enhanced max arms kept,
enhanced max butt/legs fitness, abs/stomach, stronger neck. Audit why renders
crush/deform vs in game, research/pull everything that makes exact preview
possible, perfect it, stop making him repeat it.

## Other saves checked (Lucia body history)
All distinct manual SARC0014 downloads decoded (16 unique):
- Original untouched: strength index 1, weight 0, body 4, no sliders.
- Every edited save Dec 17-18 morning: strength 4 (Max Enhanced), weight 0,
  body 16. Neck muscle was 1.0 in all of them; weight neck varied -0.2..1.0.
- Newest user save (20261218-160723): strength dropped to 3, weight 0,
  body 12 (Shredded), lower-body sliders reset, buff arms/abs/neck kept.
- No save ever held weight above 0 beside top strength: that combination is
  not a game-written state (below).

## V26 edit (prepped, NO upload by this lane)
Package local `chimera-save-garage/edit-package-v26-lucia-ingame-max-2026-12-18/`
(report + slider_table.json there; save binaries never committed).
- Levels: strength index 3 = Muscle **Max**, weight 3 = Body Fat **Max**,
  body 15 = **Overweight Strong**, cardio/focus 3/3. Look slots muscle 90 /
  weight 100 written by Save Garage levels route.
- Why not Max Enhanced + Max fat: strength 4 forces weight 0 in every
  game-written record (Save Garage `engine/levels.py` TOP OF THE SCALE,
  186 records checked; Making Gainz story set strength 0->4 and weight
  1->0). Body values 17-19 are past the scale and draw low/stuck. The
  in-game Max + Max combination the game itself writes is strength 3 +
  weight 3 (body 15).
- Sliders 1.0: all 14 Muscle (arms biceps/triceps/forearm/upper arm/
  shoulder kept; butt/hip/thigh/calf added; belly/obliques abs; neck;
  chest/back), Butt shape 1.0, Thigh upper width 1.0.
- Weight sliders NOT maxed (fat comes from the in-game level, per owner):
  kept back 0.2, belly -0.2, chest 0.2, forearm 0.4, neck 0, obliques 0,
  shoulder 0.4, upper arm 0.4. Chest volume 0.4 / height -0.2 / lift 0.2 kept.
- Decode-back verified: title, JSAV identical, checksum/header true.
  Parent: fresh-download newest manual save before upload, rebase if he
  saved since V25, refresh etag, game fully closed, clear stale chunks.

## Why the renders crush her (root causes, measured in our code)
1. **Our pose stack damped and clipped everything.**
   `preview-route/current_save_preview.py combined_pose()` summed absolute
   per-slider pose deltas, then multiplied by `0.75/sqrt(n-1)` per bone
   (more sliders touching a bone = more shrink), clipped translation to
   +/-0.05 and scale to 0.7-1.4, and averaged quaternions. That is a
   compression filter by construction: waist/butt/legs shared by many
   sliders came out smaller than any single slider, torso shortened.
2. **Pose assets are absolute bone TRS endpoints, not blend shapes.**
   Save Garage manifest holds 70 poses (gc* slider endpoints + named_*).
   Its own viewer (`ui/viewer3d.js setPose`) applies ONE pose absolutely
   over rest; the Wardrobe offers only 5 named shapes and labels them
   approximate. There is no multi-slider combiner in Save Garage because
   the game's kit-blend weights/order are game data, not exported.
3. **Local Save Garage was stale (1.63.1).** 1.64.0 replaced the
   procedural mannequin: body sliders now shape the real base body via
   `ui/body3d.js bodyPose()` — uniform bone scale, local = world girth /
   parent girth down the RAGE skeleton, head/hands/feet held at own size,
   girth capped 0.80-1.34, no shear, no damping, no clipping. Still
   labelled APPROXIMATE by its authors: game sliders are blend shapes,
   bone scale is the honest approximation. Chest height/lift and hip
   height are left at rest there (no bone to scale), never faked.
4. **Fat/muscle LEVELS are not in any preview asset.** Body value 15 and
   look slots (muscle 90 / weight 100) change the in-game body through
   game blend data; neither bodyPose nor the gc poses include the level
   layer. A slider-only preview understates Max fat (V26 bodyPose
   lowBelly girth 1.024 while in game weight look is 100). The closest
   single game pose asset is `named_muscleheavy` (whole-body, absolute,
   no stacking) — shown beside bodyPose, neither called exact.
5. **Tattoos/hair colour still absent from assets** (31 Lucia tattoos
   listed not drawn; strand colour is style-file, not save colour).
   Camera/lens in our Blender render (55mm, dist 2.1x height, square)
   also reads flatter than in-game Photo Studio; framing is not the
   crush, the pose maths was.

## Fix wired this session
- Pulled Save Garage 1.64.0 source (local `preview-route/tools/
  save-garage-latest/`, GPL, not vendored) and ported `bodyPose()` into
  `preview-route/render_v26.py`: V26 sliders -> world girths hip 1.32,
  chest 1.34 (cap), thigh 1.33, upperArm 1.244, shoulder 1.224,
  forearm 1.21, calf 1.14, neck 1.13, waist 1.036, lowBelly 1.024;
  rendered on her current worn outfit/hair front/back, plus
  `named_muscleheavy` single-pose render for whole-body comparison.
  Old damped `combined_pose` is retired for slider previews: never
  stack gc poses again.
- Second crusher found eye-checking: applying scaled bone globals via
  Blender pose-bone `pb.matrix` stretches boots/arms into spikes.
  Fix: bake the pose into vertices with numpy skinning
  (`preview-route/bake_v26.py`, deform() in current_save_preview.py)
  and render pose-free, matching viewer3d bone-scale semantics.
  Remaining defects in baked render: skin shading mottled (normal
  transform), waist pinched vs hips/chest because the Max-fat LEVEL
  layer is not in preview assets (above), tattoos/hair colour absent.
- Gate: slider previews use bodyPose (approximate, defects named) or one
  named pose asset; never present either as exact in-game Lucia.

## Exact route (ranked, researched 2026-12-18)
1. **In-game Photo Studio capture** after V26 upload: ground truth for
   body 15 + slider stack + tattoos + hair colour. Compare against
   bodyPose/named renders and calibrate girth coefficients from it.
2. **SixNG** (v0.51.0 Dec 18): People section outfit list + body
   sliders, skin tattoo melanin blending/per-record compositing,
   customize-outfit wardrobe (clothing/tattoos/barbershop), rigged GLB
   export. Exact because it reads game archives — needs a readable own
   install copy (RPF9, ~224 GB Xbox build + keys from own executable);
   console install has no file export, no PC here. Pipeline ready the
   day a readable copy lands (docs/SIXNG_MODMEE_PREVIEW_IMPLEMENTATION.md).
3. **Modmee character editor** (VISE plugin, in-game F5): game's own
   slider names/blend, tattoos/hair exact — needs GTA VI running on a
   Windows PC runner; none available.
4. Save Garage 1.64 bodyPose on real base (wired now) — best offline
   approximation; Vice Custom live preview is the same class.
No offline exact exists without game archives or the running game:
the save holds IDs/slider values only, blend weights and tattoo
textures live in the install. That is a data boundary, not a tooling
gap left unresearched.
