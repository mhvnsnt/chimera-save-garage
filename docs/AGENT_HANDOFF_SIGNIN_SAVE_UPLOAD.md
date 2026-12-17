# Agent Handoff — Sign-in Session, Save Packages, Upload, WWE Route

For any Muse agent working GTA VI / WWE 2K26 Xbox save work. No secrets in this doc, ever. Passwords, codes, tokens, XUID, etags, email stay out of repos.

## Machine / session access
- Work runs on this VM: `~/workspace/chimera-save-garage/` (working dir, saves, edit packages, token caches mode 600 — never print/copy/commit), `~/workspace/chimera-save-garage-repo/` (public repo mhvnsnt/chimera-save-garage), `~/workspace/chimera-windows-probe/` (upload workflow repo mhvnsnt/chimera-windows-probe), private `mhvnsnt/chimera-female-models`.
- Sign-in session is NOT transferable as a file. It lives as: (1) Linux token caches for download reads, (2) GitHub Actions secrets on probe repo for upload (`MS_PASS`, `MS_EMAIL` kept permanently per user order 2026-12-17 — never ask user for password again, never delete, never reveal), (3) saved browser logins in Secure Vault.
- Other agents on this machine use the same workspace/repos/secrets. Agents elsewhere need their own sign-in; do not export credentials.

## GTA VI save target
- Manual slot SARC0014, "The End of the Road", in-game timestamp 12/16/26 21:40. Not autosave SARC0015. Upload does not change in-game timestamp.
- Sealed backups: `xbox-save-backup/UNTOUCHED-*` — never edit/delete.
- Edit packages: `edit-package-v*/Save_Game_Data` + `Save_Game_Header` + `EDIT_REPORT_*.md`. Latest lineage: v5 BBL Skinny Waist (in game), v7 Obese Pregnant rejected, v8 Less Pregnant rejected, v9 camera outfit fix, v10 Strong Lucia.
- Presets in repo docs: Fat Lucia, BBL Skinny Waist, V7/V8 rejected, Strong V10, nudist camera fix standalone.

## Download (Linux, proven)
- `python3 xbox_linux_download.py` in chimera-save-garage. Device-code pairing cached; refresh token avoids repeat pairing for reads. Creates timestamped `xbox-save-backup/gta6-xbox-*/` with containers.json (etag source).
- Token write from Linux/Windows = 403/2016 platform restriction. Closed route.

## Upload (proven, repeatable)
1. User closes GTA fully (open game = HTTP 409 lock).
2. Download fresh, read current SARC0014 etag from containers.json.
3. Chunk package: base64 Save_Game_Data split 40,000 chars into secrets SAVE_DATA_00..26 on probe repo; SAVE_HEADER_B64; EXPECTED_DATA_SHA, EXPECTED_HEADER_SHA, EXPECTED_ETAG. Never touch MS_PASS/MS_EMAIL.
4. `gh workflow run probe.yml --repo mhvnsnt/chimera-windows-probe`
5. Workflow: Windows runner installs Xbox app + Gaming Services, password sign-in click sequence (Sign in → Continue → email → Next → security sliver → Use my password → secret → Sign in → Microsoft apps only → Let's go), broker upload inside Xbox app package, etag guard, lock, upload, read-back SHA verify.
6. Verify log markers BROKER_SIGNED_IN True, CLOUD_ETAG_MATCH True, READBACK_OK, UPLOAD_VERIFIED. Ping user immediately when verified — late pings anger user.
- Dead routes, do not retry: passkey QR, approve tap, email code (limit hit), SMS, Google sign-in (new account), token write 403.

## Rules
- "Max" = in-game cap max, not editor slider max, unless user says editor max.
- No broken/default Lucia renders presented; exact preview gate in EXACT_LUCIA_PREVIEW_ROUTE.md.
- Preview tattoos/outfits before applying; user outfits untouched unless ordered.
- Safe/clean: sealed backup, manual slot, game closed, read-back verify, normal values where possible, flag experimental.

## WWE 2K26 route
- Detail: docs/WWE2K26_XBOX_SAVE_ROUTE.md.
- Matt Hardy '00 exists: MyFACTION Persona, Eras Series set reward. Jeff '00/Lita '00 Ringside Pass S4. King Booker MyFACTION persona.
- MyFACTION inventory server-side on 2K account; save edit likely overwritten for pack personas. Local roster unlock flags plausible, user owns DLC.
- Xbox route same pattern: displaycatalog TitleId/PFN, SCID, Linux Connected Storage download read-only + sealed backup first, broker upload. Higher ban risk online modes; small offline test only on user go.
