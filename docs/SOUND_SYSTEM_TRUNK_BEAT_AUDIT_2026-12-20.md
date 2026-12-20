# Enhanced stereo / trunk-beat sound system audit (2026-12-20)

Owner order: LeOn Marley "15's Beating" enhanced system (XVision Mods screenshots,
HUD `500 Degreez NEXT 50_trunk_beat 150.0`) on all personal vehicles; keep a
unique sound system where a vehicle already has one, add enhanced only to those
without.

## Finding: no such part/field exists in GTA VI save data

- Save Garage vehicle catalogue (generated from the game's own vehicle data):
  315 models, 5,624 mod slots, 201,387 options. Full slot list checked
  (bumper_f … sprocket): **zero audio/stereo/speaker/subwoofer/bass slots**.
- Part-name search across all engine data: no Subwoofer/Speaker/Stereo/Sound
  System/Amplifier/Bass Boost/Trunk Beat/Marley part. "Leonida Bass"
  (`65bfe5e1a89eca16`) is a specialty **plate design**, not audio.
- Only "sound" slot in data is police **siren sound** (slot `6bb95519`).
- The screenshot system is **MarleyBass, a GTA V script mod** (LeOn Marley:
  files into GTA V scripts folder, plays own MP3s, EQ/bass boost/dB meter,
  competition system purchase in its own UI). Runtime script, PC only; Xbox
  save cannot carry it, same class as other runtime mods. Viral "trunk beating
  GTA 6" clips are that mod / edited audio.
- In-game: Rideout Customs radio ad mentions audio/trunk work, but mod-shop
  menus (Pro Builds/Cosmetics/Bodywork/Performance/Wheels/Interior) have no
  subwoofer/audio part among known parts.

## Personal vehicles right now (fresh download 2026-12-20 18:53 UTC)

Newest manual SARC0014 = V29 upload,
clientFileTime 2026-12-20T16:29:59Z, data SHA-256
`abd43dcca0957b13784000863474285505a9bfa02fba0e0f9b15c6e787cc405c`
(V29 body/outfits/progress intact). 26 vehicles, **none has any sound-system
part** (no such part exists), so: kept-unique = none, got-enhanced = none,
unsupported = all 26 for this feature.

Rhino Tank, Kamacho, '70 Ganado, '67 Dominator Buggy, '55 Stanier,
'32 Hustler, '96 Infernus, Gauntlet Hellfire, Furia x2, Carbonizzare,
Windsor Drop, '90 Elegy, Speedo, Growler, Toros, Comet S2, Cavalcade XL,
SFB 1000, Tempesta, Schafter S, '65 Chino, '64 Coquette, '95 Cheetah,
'77 Phoenix, Thrax.

## Result

No package prepped — nothing save-writable to apply; uploading an unchanged
save would be fake progress. If a future game update / Save Garage catalogue
adds an audio slot, re-run `work-inventory/audit_sound_systems.py` and apply
per owner rule (keep unique, enhanced to the rest).
