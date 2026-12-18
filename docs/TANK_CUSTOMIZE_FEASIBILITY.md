# Tank customize feasibility (2026-12-18)

User asked: mod shop, repaint/liveries, Thrax black/white fingerprint livery,
faster/stronger, engine/insides upgrade, smaller ATV/car size, still 2-person.

Evidence: Save Garage engine `garage.py` / `garagemods.py` in
`~/workspace/chimera-save-garage/save-garage-src/` (MODS, PAINT FINISH,
BULLETPROOF, VEHICLE STATS sections).

## What the Rhino record actually has

Rhino Tank model `2ea68690` mod slots in garagemods.MODS:
- `aerials`: one stock word
- `livery`: two words, stock `a933cdad`, alternate `b6d684d4` (unnamed)
- `transmission`: shared list, Levels 1-3 (Level 3 = `20d4dd0a`)
- `boost`: shared list, KERS `1b6f6504` / Nitrous `587b20f4`
- No `engine` slot for the Rhino (no engine family known).

Thrax model `3e3d1f59` livery slot: one word `b46c5f5e` "Mystery Paint Job"
(the fingerprint-looking black/white livery). Livery is a shared/loose slot
(723 loose livery words; partswap SLOTS includes livery), so writing the
Thrax livery word into the Rhino's livery slot is the save-feasible test.
Unproven on the Rhino body: livery texture is mapped per model, may show
stretched, partial, or not at all. Test on the tank record only; reversible
by restoring stock `a933cdad`.

## Save-feasible (experimental, small test first)

1. Transmission Level 3 + Nitrous or KERS boost: native Rhino slots,
   game-written shape (one word + shop row). This is the real speed upgrade.
2. Livery swap: Thrax Mystery Paint Job word into Rhino livery slot, or the
   Rhino's own alternate livery `b6d684d4`.
3. Paint finish (garagepaint): three paint-type words swapped in place
   (Flip, Glitter Flips, Pearlescent, colour-shift films). Finish/coat only,
   not base colour. Base colour / Pay'n'Spray respray: not mapped, not offered.
4. Bulletproof stack (Xbox-tested by players): glass `b8f23806`, tyre armour
   `814a5969`/`701436fd`, body armour `_03 f9951ee2` (+ `_04 06f8b9a9`).
   Rhino is already a tank; body grade may be redundant, glass/tyres may help.
5. Plate text/design where the record layout allows; trunk resize.
6. Remove military tracker word `6cfddd3e` (untrack route) — may affect
   mod-shop acceptance and weapon/climb limits; untested on Rhino.

## Not save-feasible

- Engine stage: no engine slot/family for Rhino. Forcing another family's
  engine word is a raw force-write, unproven, game may ignore/drop it.
- Handling/top speed/mass/acceleration numbers: no save holds a car's
  handling, so none can be set (garage.py VEHICLE STATS).
- Smaller size / ATV scale: body shell, chassis and model scale are not in
  the save. No scale field exists. Runtime mod-menu only (PC), not Xbox save.
- Brakes/suspension upgrades: game sells none; suspension is a row alone.
- Mod shop in game: military/tracked vehicles are refused; untrack may open
  it (PS5-tested on police cars), but the Rhino is oversized for garage doors
  and shop entry is unproven. Save-side mods are the reliable route.

## Smaller/faster alternatives (different vehicle, same call route)

- APC `apc`, Ridgway `ridgway`, '92 Patriot `patriot3`: smaller military,
  callable via slotModel like the Rhino, armed builds exist for APC/Patriot.
- Street Blazer `blazer4`: ATV-size, garage_seen, fully moddable, no cannon.
- A car-size "tank" = armoured/bulletproof car + boost/transmission/engine
  Stage 4; no tank cannon (vehicle weapons are not inventory/save parts).

## Recommended test order

1. Transmission L3 + Nitrous on Rhino (native slots).
2. Thrax Mystery Paint Job livery word on Rhino; check in game, revert if bad.
3. Paint finish (colour-shift film) if livery does not show.
4. Bulletproof glass/tyres.
Each on newest manual save, game closed, read-back verify, user verdict.
