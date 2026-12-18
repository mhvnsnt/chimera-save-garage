# Deeper GTA VI mods beyond Save Garage — gameplay systems, Xbox save routes

Researched 2026-12-18. Plain split: **save edits** (work on Xbox through our
cloud route) vs **runtime mods** (need the game running under a PC
compatibility layer; cannot go into an Xbox save).

## The deeper gameplay stuff that IS save-feasible on Xbox

These are fields other editors (NinjaSaves PS5 catalogue, Astra XO, Save
Forge raw patch) already write, so the save structure holds them. Same JSAV
format on Xbox; each needs a small test on a manual slot first, backup sealed.

1. **Criminal empire reset** — reset all 17 Criminal Enterprise raid/restock
   timers and looted safes, revive exhausted ambient world events. Repeatable
   money/content loop refreshed on demand.
2. **Gang heat reset** — clear rival gang retaliation targets/sources/
   escalation timers across all 15 Leonida gangs.
3. **Ghost protocol** — lower Criminal Profile, scrub police precinct BOLO /
   jurisdiction heat, wipe store robbery + alarm history, keypad code
   revisions, death/arrest rap-sheet counters, cheat flags.
4. **Fence / chop-shop cooldown reset** — black-market fence and chop-shop
   lockouts cleared, so loot selling never waits.
5. **Phone summon fleet** — My Vehicles phone list holds 40; register
   aircraft, military, police, hypercars directly with no garage bay used
   (tank route generalised; names may show as a donor model, open-area call).
6. **Vehicle state** — refuel all, repair bodywork/glass, release impounds,
   reset delivery cooldowns, waive repair bills.
7. **Heist / burglary tech** — all 8 electronic heist tools, bolt cutters,
   breaching tools, cable ties, tracker jammers, lockpicks stocked past
   normal pouch counts; non-lethal ammo (rubber, beanbag, stun, coil shocker).
8. **Secret unlocks** — hidden/endgame radio stations (Vault Radio, Sniper
   of La Perle, story-locked songs), 9 hidden phone apps, metal detector,
   parachute/vape/explorer kit, podcasts, arcade cabinets, gallery albums,
   mystery documents, compendium mastery.
9. **World state** — clock time, weather season (endless summer), teleport
   load-in position incl. high-altitude skyfall, map fog reveal, relationship
   score, health/armour fortified tiers (240 HP / 150 armour).
10. **Completion systems** — 25 completion modules, collectibles, stunt
    hoops, challenges, activities, fishing records, WAiNK scans. Higher
    account-risk than the rest; only on explicit order, never bundled.
11. **Astra XO "Testing" (Trial, unconfirmed)** — claims mission replay,
    New Game Plus, game modes, mask on item wheel, alien/demon/ghost
    characters, ride height/wraps/stickers. PS5-only tool, features marked
    Trial = not confirmed on a real console. Treat as leads to verify in the
    raw save, not promises.
12. **Raw save patching** — Save Forge / After Hours expose raw sections and
    atomic multi-domain patches. That is the route to port any field above
    into our Xbox pipeline once identified in our own save.

## Runtime mods — real, deeper, but NOT Xbox-saveable

These run inside the game on a PC compatibility layer (VIctory, larp,
darner, VODKA, Ocean Drive) with the Xbox Series 1.0.2.1 build. No PC =
no route today; nothing here can be written into a save file.

- **Kerosene / splitpath-kerosene / Project Genesis** (ViceHook mod menus):
  god mode, noclip, wanted/heat lock, bodyguards and squads, NPC duels,
  riot mode, gravity, traffic/ped density, police traffic multiplier,
  increased vehicle mass, spawn any of 327 vehicles / 2,540 peds, play as
  animals, freecam/director mode, slow-mo, 1,424 animations, spooner
  object placement, sandbox toys.
- **VI-Emotes**: 129-emote Fortnite-style wheel, party mode syncing up to
  500 NPCs, prop emotes. Custom skeletal pose engine — runtime only.
- **VISF**: adult paired-scene framework, strip-club job. Runtime only.
- **ViceHook / ScriptHook VI**: script hook + .asi loader the menus sit on.
- **vicerpf / SixNG / gta6mod MDK**: RPF9 archive extract/repack, asset
  redirector, zip mod packages. Rebuilt archives only load through a mod
  loader that disables signature checks — console will never accept them.
- **Wrestling moves**: already in the base game (Rock Bottom, Spear, German
  Suplex, Attitude Adjustment, Swanton, etc. as contextual finishers).
  Adding new moves = animation injection = runtime/archive mod, not save.

## Ranked next steps (save route, safest first)

1. Criminal empire + gang heat + fence cooldown reset pack (repeatable
   gameplay, normal-looking values).
2. Phone summon fleet expansion (aircraft/military/police, 40 cap aware).
3. Secret unlocks pack (radio, phone apps, metal detector, kits).
4. Heist tech + non-lethal arsenal stock.
5. Verify Astra XO Testing claims in raw save before promising replay/NG+.
