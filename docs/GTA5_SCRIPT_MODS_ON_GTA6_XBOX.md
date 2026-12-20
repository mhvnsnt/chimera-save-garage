# GTA V script mods on GTA VI Xbox — routes, ranked, plain limits

Researched 2026-12-20. Owner question: make GTA V script mods (MarleyBass
trunk-beat etc.) work for the Xbox save / GTA VI on Xbox Series X.

## Plain answer first

A GTA V script mod cannot be put in a GTA VI Xbox save, and cannot run
inside GTA VI on a retail Xbox today. That is architecture, not effort:

- **Script mods are runtime code.** MarleyBass installs into GTA V PC's
  `scripts` folder, plays its own MP3s, draws its own EQ/dB UI, and hooks
  the running game through ScriptHookV/ScriptHookVDotNet (ASI/DLL injection
  into GTA5.exe, native-function calls every frame). Nothing of it is a
  save field. GTA VI vehicle data audit (2026-12-20, this repo): 315
  models, 5,624 mod slots, zero audio/stereo/subwoofer slots.
- **A save holds state, not code.** JSAV save = numbers/choices the game
  itself reads on load (money, guns, outfits, body, vehicles, unlocks,
  timers, position). There is no script interpreter slot, no custom-code
  field, no MP3/UI payload the game would execute. Writing script bytes
  into a save would at best be ignored, at worst corrupt it.
- **Retail Xbox only runs signed code.** No public Series X|S jailbreak
  verified Dec 2026; "Collateral Damage" reached SystemOS (the app VM,
  same surface as Dev Mode), not the game partition/hypervisor. No DLL
  injection, no unsigned binary, no library load into a running retail
  game process.
- **Dev Mode does not bridge it.** Xbox Developer Mode is a separate
  sandbox: retail games/apps cannot run while it is active, sideloaded
  UWP/AppX apps are hidden in Retail Mode, and a UWP app cannot attach to,
  inject into, or read the memory of a retail title. Dev Mode is for
  owner's own games/emulators, never a ScriptHook for GTA VI.
- **No PC version / no official mod support** for GTA VI as of Dec 2026
  (console-only launch 2026-11-19; PC reported Q1 2027, unconfirmed).
  Rockstar Mod Guidelines 2026-09-10 grant nothing for consoles and ban
  cheat menus interfering with online/Creator Platform. Console "GTA 6
  mod menu" offers are scams or ban risk.

## Ranked feasible routes

### 1. Save-triggered equivalents (WORKS NOW, proven in this repo)
Rebuild the *effect* of a script mod from fields/cheats the game itself
honours. This is the only route that lands on his Xbox today.

| Script-mod effect | Save/cheat equivalent | State |
|---|---|---|
| Trainer: money/guns/ammo | Save fields, full loads | Proven uploaded |
| Infinite ammo / no reload | Cheat unlocks in save (62/62), code entered in session; activation disables saving that session | Proven unlock; session-only plainly |
| Spawn any vehicle | Garage/phone-summon registration (tank via donor slot), spawn cheats | Proven tank route |
| Play as NPC / outfits / masks | Outfit-slot kits, barber picks, play-as looks | Proven outfits/masks |
| Body sliders / stats | 35 sliders + levels | Proven |
| God mode | No invincibility cheat exists; fortified HP/armour tiers + armour cheat are closest save route | Partial, never claim god mode |
| Wanted/heat lock | Gang heat / BOLO / profile resets (deeper-mods doc) | Save-feasible, small test first |
| Teleport / skyfall | Load-in position field | Save-feasible |
| Weather/time | World-state fields + cheats | Save-feasible |
| MarleyBass trunk beat | **No equivalent.** No audio slot, no custom MP3, no EQ UI in save. Closest honest options: in-game radio loud, external speaker/phone bass while playing | Impossible in save |
| Emote wheel, bodyguards, riot, gravity, noclip, freecam, spooner | No save field; runtime only | Impossible in save |

Small test already done repeatedly: cheat-unlock + guns/ammo + outfit
kits + tank registration uploaded and read-back verified on manual slot
(V17/V23/V25/V29). That is the save-equivalent test pattern: one small
field pack, sealed backup, game closed, etag guard, read-back SHA.

### 2. Built-in cheats as the script menu (WORKS NOW)
61/62 cheats are Rockstar's own runtime toggles (infinite ammo, vehicle
force, spawns, unlimited focus/nitrous, repair). Unlocking them in the
save is done; entering codes is session-only and disables saving/
achievements that session. No god-mode/lower-wanted cheat exists.

### 3. PC compatibility layer + ViceHook/ScriptHook VI (REAL, NOT XBOX)
Community layers (VIctory/larp/darner etc.) run the Xbox build on PC with
ViceHook menus (Kerosene/Genesis: god mode, noclip, spawns, spooner).
Needs a PC the owner does not have, files we do not fetch, and results
cannot be written back into an Xbox save except where an effect maps to
a save field in route 1. Watch/research only.

### 4. Official PC release + ScriptHook VI (FUTURE)
When/if GTA VI PC ships, script mods follow the GTA V pattern within
weeks (hook, ASI loader, .NET wrapper). MarleyBass-style mods would be
ported by their authors to VI natives; GTA V scripts will not load
unchanged (different natives/build). Still PC-only, never Xbox save.

### 5. Rockstar Creator Platform / official mod support (UNANNOUNCED)
Guidelines limit multiplayer modding to Rockstar's licensed Creator
Platform. If VI ever gets console creator/mod support, that is the only
sanctioned in-game route. Nothing announced Dec 2026; do not promise.

### 6. Jailbreak / exploit (NOT FEASIBLE, NOT SAFE)
No public Series X|S jailbreak; SystemOS exploits do not reach the game
partition; retail-mode unsigned-app schemes carry account/hardware ban
risk. Rejected under safest-possible rule. Never pay for "console mod
menus", never enter account password anywhere for one.

## What we do instead, per script mod he names

1. Name the effect he wants (not the mod file).
2. Check save fields + cheat list + deeper-mods catalogue for an
   equivalent; small test pack on manual slot if found.
3. If no field exists, say so plainly with the audit (like trunk-beat),
   offer closest in-game/external alternative, record for PC-release day.
4. Re-check on every game update: new slots/cheats/creator support
   change the answer; re-run audits rather than assuming.

Sources checked Dec 2026: Rockstar Mod Guidelines summaries, Save
Garage docs/features, Microsoft Dev Mode behaviour (retail games
unavailable in Dev Mode), console-jailbreak status reports (no Series
X|S public jailbreak; Collateral Damage = SystemOS only), MarleyBass
install/UI reports (GTA V scripts folder, own MP3s, EQ/dB meter),
this repo's sound-system + deeper-mods audits.
