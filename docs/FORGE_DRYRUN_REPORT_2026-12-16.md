# GTA6 Save Forge dry-run validation (2026-12-16)

Owner yes-check given 12:59 CST: "Yes, go ahead running GTA6 Save Forge". Ran cloned tool locally on Linux, dry-run only. No save read, no save written, no Xbox cloud send, no payment.

## Tool
- SenjuWoo/GTA6-Save-Forge clone at `~/workspace/chimera-save-garage/forge`, version **0.9.1**, Python 3.12.3, MIT.
- Entry: `PYTHONPATH=src python3 -m gta6forge <cmd> --json`, workspace redirected to /tmp (nothing private committed).

## Results
- `--version`: 0.9.1 OK.
- `guide --json`: OK, 7 categories (outfits, playermodels/sliders, salon, gear, garage, world, power).
- `capabilities --json`: OK, Save Garage not detected (expected on Linux, Windows-only engine), counts empty until Save Garage installed.
- `presets --json`: OK, 1 preset, default `lucia-curated`, 10 outfits.
- `show --json`: OK, all 10 curated outfits resolve with named pieces and kit IDs:
  1. Black bandeau/short sarong/gold hoops/stilettos (6 kits)
  2. Bigness bra top/black pleated mini/stilettos (5)
  3. Black sequin blazer/stilettos (4)
  4. Stage corset/choker/fishnet sleeves/thigh-high boots (6)
  5. Pullover hoodie hood up/white high-tops (4)
  6. White twist halter/white pleated mini/socks/sneakers (6)
  7. Street biker racer jacket/helmet/black sarong/gloves/thigh-high boots (8)
  8. Beach glitter bikini top/body chains/zipped hoodie/visor/aviators (9)
  9. Fishnet tights set (4)
  10. Base layer (2)
- `share --json`: OK, wrote Save Garage outfit file + SG1 share codes to workspace share folder (dry export, importable any platform via Save Garage Outfit editor > Import).
- `plan "make lucia thicc" --json`: OK, routes to `looks apply --who lucia --preset andrea --body thicc --fat 2 --dry-run`, warns Load Game not Continue.
- `doctor --json`: exit 1, exactly one required failure: Save Garage not installed (fix: savegarage.dev/download or SAVEGARAGE_HOME). Presets, default preset, knowledge, workspace writable all OK. Warnings: no Edge/Chrome for previews, wardrobe not read yet.
- `install --dry-run --json`: correctly refused, `code: no_save_garage`, nothing written/sent. Dry-run gate works as designed.
- Test suite `python3 tests/run_tests.py`: **68 tests ran, OK, skipped=1**, 11.7s, no Save Garage/browser/network needed.

## Plain state
Forge itself is healthy and preset-validated on this machine. The only missing piece is Save Garage engine, which is Windows-only for the Xbox send-back route. Next real step stays: Windows PC, Xbox app signed in, Save Garage official release, backup first, harmless small edit, send, Load Game on Xbox. Chimera presets export as Forge/Save Garage JSON + SG1 codes from here; custom models/scripts cannot be injected into GTA VI Xbox through save editing.
