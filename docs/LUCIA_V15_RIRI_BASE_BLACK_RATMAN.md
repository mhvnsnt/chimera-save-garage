# V15 Lucia RiRi base lower body reset (prepped, NO upload)
Base: fresh download xbox-save-backup/gta6-xbox-20261217-234642, newest manual
SARC0014 clientFileTime 2026-12-17T23:44:09.978Z (17:44 CST), title "The End of the Road",
data 791344 B SHA-256 c3ab7ef08c53a03755f9f9db67dc5a8088d024ad5bb5d22697d4db4a476da2f1, etag 0x8DF5C97C6D0E5C6.
Autosave SARC0015 23:42:26Z not used. Progress/outfits preserved, only Lucia shape edited.
Decode-back "The End of the Road" JSAV identical True checksum True header True
- Data 771824 B SHA-256 7ecd9a4e706822bf9662e9de06824a57e135ba954ad0338e13fcec78766b3a3e
- Header 296 B SHA-256 6deba9ac189f82f17c3d363b9229480f15a1d39147e56faf63c63279bf4aa90a

## Slider table, hip/leg/butt/thigh/calf
RiRi = Zaria Luckett exact decoded kits. Go back before Strong hip/leg stack:
| Slider | Before (fresh save) | V15 RiRi base |
|---|---|---|
| Butt: shape | 1.0 | 1.0 RiRi exact |
| Muscle: butt | 0.4 | 0.4 RiRi exact |
| Muscle: calf | 0.2 | 0.2 RiRi exact |
| Muscle: hip | 1.0 | unset (RiRi unset, kit removed) |
| Muscle: thigh | 1.0 | unset (RiRi unset, kit removed) |
| Hip: height | 1.0 | unset (RiRi unset, kit removed) |
| Thigh: upper width | 1.0 | unset (RiRi unset, kit removed) |
| Weight: butt | 1.0 | 1.0 RiRi exact |
| Weight: hip | 1.0 | 1.0 RiRi exact |
| Weight: thigh | 0.9 | 0.9 RiRi exact |
| Weight: calf | 0.5 | 0.5 RiRi exact |
Rest of Lucia unchanged verified slider-by-slider. Jason sliders unchanged {}.
Levels muscle 4/4 cardio 3/3 focus 3/3 weight 0 body 16.

Note plain: RiRi weight butt/hip/thigh is her own base shape; fat-leg look came from
stacking that on Strong extras (muscle hip/thigh 1.0, thigh width/hip height 1.0 in V13,
muscle butt/calf/hip/thigh 1.0 in V14). V15 removes the stack, pure RiRi lower body.

## Black Ratman/Ratface research
No black Ratface variant in catalogue. Only Jason Costume Party j-fefd631d
(purple/pink bodysuit, black cape bdfb6b05, black gloves fc317d49, black boots e8b80b13,
yellow waist bag bb95c020, pieces 72909e34/b01fda7c/8175868d state 9a169951)
and Lucia Colossus l-b8a05664 sharing pieces, black thigh boots 5fbc5b9f/black gloves e91b96f1.
Black Batman-looking suit seen online is likely Jason Mascot black animal/fursuit
j-9dc7a0b3: mask b6f2da7a, gloves ecd49679, animal suit 6df7e091, novelty shoes 37d14207
(state 1e2f0834), tail/belt 918a3c27; Jason only, black only, save-editor outfit, not sold/unlocked.
Not added: no free Jason slot in fresh save, replacing a user outfit needs his pick of which slot.
Jason free/inUse before 0/10, Lucia 0/10.
Script work-inventory/make_edit_v15_riri_base.py
Upload: parent only, game fully closed; refresh etag/chunks if user saves again.
