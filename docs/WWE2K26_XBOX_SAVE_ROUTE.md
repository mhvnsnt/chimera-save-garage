# WWE 2K26 Xbox save route — feasibility (2026-12-17)

Goal: unlock all Persona Cards the user can get (DLC owned), incl. King Booker.
No save upload done. Research only.

## Persona facts
- Persona Cards unlock primarily through MyFACTION; once unlocked usable game-wide.
  Routes: World Tour, Live Events, Oddities sets, card packs (random pull),
  Card Market purchase with VC/MFP, Ringside Pass tiers, locker codes.
- King Booker: MyFACTION Persona, "SummerSlam Vol 1" pack possible pull
  (also reported Oddities / Iced Out collection-set routes). Not DLC-entitlement gated.
- Matt Hardy '00 does NOT exist. Season 4 premium: Matt + Jeff Hardy (modern)
  Tier 1 instant; Personas are Jeff Hardy '00 (Tier 40) and Lita '00 only.
- Ringside Pass requires internet + 2K account; RXP earned online.
- MyFACTION inventory/progress is widely reported server-side on 2K servers tied
  to the 2K account (restores after reinstall/sign-in), unlike local creations.
  => Editing the Xbox local/cloud save likely cannot grant MyFACTION pack-pull
  personas (King Booker) permanently; server inventory would overwrite/ignore.
  Ringside tier personas may likewise be server-tracked.

## What local save editing could plausibly do
- PC trainer (CodesPrince) "Unlock Everything" + savable version: all characters,
  outfits, moves, CAW parts; still requires owning related DLC. PS5 modded saves
  advertise same unlock-everything. => Local unlock flags exist for roster/
  Showcase/MyRISE/Ringside content at least on PC/PS5 save format.
- Unknown whether savable unlock covers MyFACTION pack personas on console,
  or whether server sync re-locks them. Must test, not assume.

## Xbox download route (same as GTA, adapted)
- Product: WWE 2K26 Standard Edition, Xbox store id 9NHGLR8C8NMW (US).
- Next: displaycatalog lookup for XboxTitleId, PackageIdentityName (PFN),
  PublisherCertificateName; SCID = title id hex zero-padded GUID form.
- Reuse xbox_linux_download.py protocol (device-code pairing, PoP signing,
  device-bound XSTS, titlestorage.xboxlive.com Connected Storage) with
  WWE SCID/TITLE_ID/PFN swapped in. Read-only list/download first.
- Inspect containers/atoms: names, sizes, format magic, checksum structure.
  WWE save format is proprietary; no public Xbox editor found. PC save lives in
  Steam userdata remote folder; format research needed before any edit.
- Upload route if edit proves viable: same Windows-runner Xbox-app broker
  pattern as GTA (windows_upload.py), container name will differ from SARC0014.
  Token-write from Linux remains platform-restricted (403/2016) generally.

## Risks / gates
- Online modes (MyFACTION/Island/Ringside) are server-tracked; unlock edits
  touching online currency/cards carry higher ban risk than GTA story save.
  Keep any test to offline roster unlock flags, sealed backup first.
- DLC owned helps: trainer-style unlock requires DLC entitlement present.

## Next steps in order
1. Displaycatalog IDs for 9NHGLR8C8NMW.
2. Read-only Connected Storage list/download of WWE save, sealed backup.
3. Format inspection vs PC save structure; find unlock flag region by
   diffing against known PC unlock-everything behaviour if possible.
4. Small test edit + broker upload only on user go, game closed, read-back verify.
5. King Booker specifically: if server-side, legitimate route is pack pull /
   Card Market / collection set in MyFACTION, not save edit.
