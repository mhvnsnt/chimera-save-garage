# V9 Lucia — PARTIAL, NOT UPLOADED YET (2026-12-17)

Boss order 2026-12-17 15:51 CST: push corrected spec to the manual
save we've been editing (current V8, uploaded/read-back verified
2026-12-17), so he can load it and see her. Renders separate lane.
This doc is the V9 preset + handoff record. Upload success is ONLY
UPLOAD_VERIFIED + both READBACK_OK + LOCK_RELEASED. Until that
marker sequence is seen, V9 is NOT in the game; V8 remains loadable.

## Corrected spec (boss 2026-12-17 15:49, overrides V8 chest)
- Belly depth 0.0 flat, not round (V7 0.5 obese/pregnant rejected)
- Biggest ass/legs, muscular jiggly ass: butt shape/muscle/weight,
  hip height/muscle/weight, thigh width/muscle/weight, calf
  muscle/weight max, jiggle physics kept
- CHEST: max IN-GAME weight + max IN-GAME muscle only (game's own
  caps), NOT Save Garage editor weight beyond in-game cap. Torso
  close to default, not blown out.
- ARMS: as big as possible, Save Garage muscular max (editor max
  said for arms specifically; rule = in-game cap unless editor
  max said)
- Overall as muscular as possible without torso far from default;
  muscular abs, waist width obliques (V8: weight obliques 0.6,
  muscle belly 0.4, muscle obliques 0.6)
- Identity untouched: 31 tattoos, Long High-Volume Center Part
  Pastel Lilac pink hair, piercings, 11 outfit slots, camera
  outfit fix Outfit 1 standalone, Jason sliders removed, manual
  slot only never autosave

## Slider table vs V8 (exact values to confirm at edit time)
V8 recorded: weight belly 0.0; weight obliques 0.6; muscle belly
0.4; muscle obliques 0.6; chest volume/weight/muscle 1.0, height
-0.4, lift 0.0; arm muscle+weight all 1.0; butt/hip/thigh/calf
all 1.0; other controls 1.0 x3; weight back 0.0; weight neck -0.2.
V8 doc says "in-game max levels only" — whether chest 1.0 IS the
in-game cap, and whether arm editor max exceeds 1.0 in Save
Garage, must be read from Save Garage's own slider data at edit
time and recorded here with source. Do not invent values. If
chest 1.0 = in-game cap and arms 1.0 = editor max, V9 = V8 values
with corrected intent recorded; state that plainly, still
re-verify by fresh download + slider readback from his save.

## Upload route (proven 2026-12-17, docs/FAST_ROUTE_WINDOWS_UPLOAD.md)
Fresh download current cloud manual save; sealed untouched backup
SHA-256; etag capture secret-store only; edit via Save Garage
built routes only; prepare payload secrets; Windows broker upload;
etag changed = abort, re-download, never force. Persistent
MS_EMAIL/MS_PASS secrets; boss never taps/enters codes/password.
Repo writes via already-signed-in browser session; connector
reads only.

## Load / restore
Load: close GTA VI fully if in Quick Resume, reopen, Load Game ->
manual save (not autosave), Wardrobe -> Saved Outfits -> Outfit 1.
Restore: re-upload sealed pre-V9 backup (V8 state) same broker
route, or re-apply V8 slider table to manual save.

## Communication law
Everything boss/Muse say on this work goes into handoff docs +
repo + other agents. Full handoff:
HANDOFF_2026-12-17_BOSS_ORDERS.md (land alongside this doc).
Default/base Lucia is NOT his Lucia; never show default as his.

## Update 2026-12-17 15:56 CST (Lucia lane)
- Save Garage bodysliders.json: every slider caps at 1.0, nothing
  exceeds it. Arms Save Garage muscular max = 1.0 = already V8.
  Chest weight/muscle in-game max = 1.0 = already V8 (volume 1.0
  kept, height -0.4, lift 0.0; torso unchanged from V8).
- Only delta vs V8 under "overall as muscular as possible /
  muscular abs": Muscle belly 0.4 -> 1.0, Muscle obliques
  0.6 -> 1.0. Belly weight 0.0, butt/hip/thigh/calf/arms 1.0.
- Local token cache / edit-package-v8 not on this VM; route is
  one Windows broker run: download current SARC0014, verify
  slider table = V8, apply delta via Save Garage built routes,
  upload under lock with in-run etag guard, readback verify.
  Abort before upload if current table differs from V8.

## Update 2026-12-17 16:52 CST — current save is NOT V8 table
Check run 3 read current manual save sliders: muscle ALL 1.0
(incl belly/obliques), chest volume 0.4 weight 0.2 height -0.2
lift 0.2, belly weight -0.2, obliques weight 0.0, butt shape
0.8 weight 0.6, hip weight 0.8, thigh weight 0.6, calf weight
0.4, arm weights 0.4, plastic/spacing/roundness 0.2, back
weight 0.2, neck weight 0.0. Strong-style table, not V8 doc.
V9 therefore applies boss spec in full: belly weight 0,
obliques weight 0.6, chest weight+muscle 1.0 (volume kept
0.4 = torso close to default), arms muscle+weight 1.0,
butt/hip/thigh/calf shape/muscle/weight 1.0, abs/obliques
muscle 1.0. Unnamed controls kept current.
