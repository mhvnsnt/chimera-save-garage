# Linux route: Xbox GTA VI cloud save (dry-tested 2026-12-16, no credentials used)

## Verdict
Linux CAN download the owner's Xbox GTA VI cloud save today, no Windows, no Wine.
Linux upload/send-back is not yet proven by an existing ready tool; the protocol pieces exist and Save Garage's Windows engine shows the write sequence, so it is a build/port job, not impossible.

## Working download route (proven pattern, multiple open tools)
1. Microsoft OAuth device-code flow: tool shows 8-char code, owner enters it at microsoft.com/link signed into his Xbox account. No password in chat, ever.
2. Local ECDSA P-256 keypair, Proof-of-Possession signed requests to device.auth / user.auth / xsts.auth.xboxlive.com -> XSTS token bound to DeviceToken (user-only XSTS is rejected by Connected Storage 403).
3. Title Hub history -> GTA VI TitleId 2035456122 (7952987A), SCID 00000000-0000-0000-0000-00007952987a.
4. GET titlestorage.xboxlive.com/connectedstorage/users/xuid({xuid})/scids/{scid} with x-xbl-contract-version 107, enumerate containers/atoms, download Save Game Data + Save Game Header.
Tools: Mika-Diavola/xbox-to-larp (Linux Python 3.10+, tkinter, cryptography; GTA VI-specific, download+import to PC ports), ardax12/xbox-cloud-save-downloader (Python, read-only, Windows-labelled but protocol is plain HTTPS), mc-xbox-dl (Linux, Minecraft proof of same stack).
Local dry test: this machine Python 3.12.3, tkinter OK, cryptography not installed (pip venv install), endpoints resolve. Cloned xbox-to-larp failed execution-risk check; not run. Owner yes needed to run that cloned code, or reimplement auth+GET from protocol docs (cleaner).

## Edit route on Linux
Save Garage Linux x64 build and Vice Custom Linux bundle both edit Xbox saves locally (Advanced > Open a save on this computer). Xbox cloud sync in both is Windows-Xbox-app only. Save Garage Xbox write engine is a PowerShell script inside Xbox app package signing requests with app sign-in, title 7952987A only.

## Upload/send-back gap
No ready Linux uploader found. Write side needs Connected Storage lock/atom PUT sequence with ETag/version handling; Save Garage Windows engine + xbox-save-sync (Windows, testing mode default, push not yet enabled) are reference implementations. Porting that sequence to the Linux device-code auth stack is the build. Backup-first, small-edit-first, restore path mandatory. Experimental, Microsoft unsupported, account risk plain.

## Dead routes
Wine/Proton Xbox app: no. Xbox app is UWP/Gaming Services/MSIXVC, no Linux package, Wine does not supply that stack. Xodus (Heroic) auth library is emerging alternative, not needed for saves.
GDK XblConnectedStorage: developer account + Tools Access permission, not owner route.

## Next step for owner
Manual save on Xbox, quit fully, cloud sync. Then device-code pairing here (code entered by owner at microsoft.com/link), download + backup + edit on Linux. Send-back after Linux uploader built and dry-run verified, or Windows PC fallback.
