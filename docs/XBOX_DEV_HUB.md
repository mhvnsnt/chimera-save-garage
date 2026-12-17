# Xbox Dev / Modding Hub — GitHub -> Xbox architecture

This repo is the hub: AI agents work in GitHub, changes go straight to the
owner's Xbox Series X. Three lanes, one repo.

## Lane 1 — GTA VI save modding (PROVEN, live)
GitHub repo -> edit package (Save Garage shipped routes only, no hand writes)
-> chunk secrets + persistent MS_PASS/MS_EMAIL secrets -> one workflow dispatch
on a Windows runner -> Xbox app sign-in (proven click sequence, FAST_ROUTE doc)
-> Save Garage broker inside Xbox app package (Invoke-CommandInDesktopPackage,
Microsoft.GamePlatform.Services) -> Connected Storage lock/etag/upload ->
read-back SHA verify. Linux lane: OAuth device-code pairing, ECDSA PoP,
Connected Storage download (titlestorage.xboxlive.com). Writes from Linux are
platform-blocked 403/2016 (proven Windows+Linux); broker is the write route.
Tools: Save Garage (vendor submodule), Vice Custom, ViceHex, GTA6 Save Forge,
ardax12 xbox-cloud-save-downloader, windows_upload.py, prepare_upload_secrets.py.

## Lane 2 — Own games on Xbox (UWP Developer Mode)
Retail Series X -> Xbox Dev Mode app -> Partner Center individual developer
account (one-time fee, owner decision, not yet bought) -> activation code at
partner.microsoft.com/xboxconfig/devices -> Switch and Restart into Dev Home.
Deploy UWP packages (x64/ARM64, x86 unsupported) from a Windows dev PC or
GitHub Actions Windows runner over LAN/Dev Portal; retail games unavailable in
Dev Mode, switching back is free and saves/games untouched.
XRAD/ID@Xbox + GDKX is the partner route for full console games (needs
ID@Xbox acceptance; public GDK is PC-only). Godot/Unity UWP export is the
practical path for owner's games until ID@Xbox.
Sources: docs.xbox.com retail-console-dev-kits; Microsoft Learn GameSaveProvider
(Windows.Gaming.XboxLive.Storage), XGameSaveFiles cloud saves (256MB/user).

## Lane 3 — Model/outfit rendering gate
Save Garage viewer (ui/viewer3d.js + assets3d) is the in-engine-style render
route: complete kits, eyes/hair/tattoos/skin, no slider-damping squash,
individual HQ zoomable images, zoom eye-check face/chest/hips/back per model.
Fail = fix or prove exact source absence; never present defective as fixed.
NPC bases ship region-cut; donor-body grafts must be named as defects.

## Rules
No secrets/passwords/saves/tokens in repo. Secrets live in GitHub Actions
secrets, persistent, never re-asked. Every edit: sealed backup, manual slot,
game closed, read-back verify, document same session.
