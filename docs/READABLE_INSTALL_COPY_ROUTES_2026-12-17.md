# Readable GTA VI install copy — legal own-copy routes (2026-12-17)

Goal: readable install folder (game_scarlett_master.exe + .rpf archives)
for SixNG exact Lucia preview / Modmee F5. Legal own-copy routes only.
No community dumps, no circumvention tools fetched.

## Checked routes

1. **Official PC / Xbox Play Anywhere copy — does not exist.**
   GTA VI launched PS5 + Xbox Series X|S only; no PC version announced,
   Xbox listing is not Play Anywhere, buying on Xbox includes no Windows
   copy. Microsoft Store APIs (DisplayCatalog) expose product metadata
   (product IDs 9P3H4968GRSM Standard, 9NNZSNHLR63L Ultimate,
   9NL3WWNZLZZN carrier) but package download/install is platform-gated:
   console XVC packages install only on Xbox consoles, PC MSIXVC only
   exists for titles with a PC package. There is no PC package to fetch.

2. **Xbox console install export — no official route.**
   Retail install is encrypted; Developer Mode is for testing own UWP
   apps, retail games/Store unavailable there, and it does not grant
   access to retail game files. External-drive copy/move on console
   keeps the encrypted package, not readable files.

3. **PC translation layers (larp/CNF, Clancy, VIctory forks) — no files.**
   They translate the Xbox Series build on Windows/Linux but ship zero
   game files; user must supply own unpacked copy containing
   game_scarlett_master.exe + .rpf. They solve running, not obtaining.

4. **Save file — IDs only.** Confirmed earlier: sliders/IDs, no meshes,
   tattoo textures, hair strands, kit-blend weights.

5. **Disk space here:** 88 GB free vs ~224 GB install + ~3.3 GB SixNG
   index. Even with a legal readable copy, this machine cannot hold it
   without freeing ~140 GB or external/remote storage.

## Implementable now (done / ready)
- SixNG v0.50.3 Linux binary runs; Lucia profile extracted from save
  (preview-route/lucia_profile.json); HD GLB decode pipeline fixed.
- Day a readable own install lands on storage with room:
  sixng --game <install> info; index; export Lucia outfit with profile
  sliders/tattoos/hair; render front/back/side; or Modmee F5 capture
  on a Windows runner running the translation layer.

## Legal routes that would unlock it
- Rockstar announces PC version (reported Q1 2027 window, unconfirmed)
  -> buy PC copy, SixNG/Modmee on readable files.
- Microsoft/Rockstar add Play Anywhere / PC package to the Xbox listing
  -> install via Microsoft Store on Windows, files readable in
  XboxGames folder (data files accessible, exe protected).
- User provides readable copy of own install obtained through an
  official export/backup function if one appears.

Until one of those exists, exact preview ground truth is in-game
Xbox Photo Studio capture; offline renders stay approximate and are
labelled as such per user direction (show fixed images only).
