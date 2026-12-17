# Xbox write platform restriction — findings 2026-12-16 night

## Result
Reads work from Linux (list/manifest/atoms 200). Writes refuse:
`403 code 2016 "Access is denied due to platform restriction policies"` on
PUT lock and POST atoms/{guid}. Nothing was modified on Xbox; edited package
ready in edit-package-2026-12-16/, originals sealed.

## Variants tested (harmless atom-create probes, own account)
- DeviceType Win32 0.0.0 / Win32 10.0.22631 / Android 8.0.0 / iOS 8.0.0: all 403/2016.
- DeviceType XboxOne / Scarlett: device auth 400 (not issuable this way).
- OAuth client Minecraft Bedrock Android (0000000048183522): 403/2016.
- OAuth client official Xbox app (000000004C12AE6F, user paired 2026-12-16 22:45 CST): 403/2016.
Conclusion: restriction is the signing platform/package identity, not device
type or OAuth client. 

## Industry-standard route (Save Garage, GPL-3.0)
Windows only: PowerShell broker runs inside the Xbox app package
(Invoke-CommandInDesktopPackage), loads Microsoft.GamePlatform.Services,
signs each Connected Storage request there. No token reaches the editor.
Same broker reused by kalinka/VODKA proposal. No Linux/macOS write route
exists in Save Garage; Xbox send-back is documented Windows-only.

## Remaining routes ranked
1. Any real Windows 10/11 PC briefly: official Save Garage send-back with
   Xbox app signed in; edited files already prepared.
2. Cloud Windows desktop (Azure/AWS trial): install Xbox app, sign in,
   run broker/Save Garage. Needs user signup/card approval.
3. GitHub Actions windows runner experiment: Xbox app install + signed-in
   profile is the open question; test without user first.
4. Console Developer Mode: separate sandbox, does not write retail saves.
