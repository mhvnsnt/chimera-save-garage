# Experiments feasibility — offline tests 2026-12-17

No save uploaded, no outfit slot replaced. Structure checks against Save
Garage source/catalogue and prior verified findings.

## 1. Shape kit in outfit slot
Outfits = garment IncludedKits only; 443 bundled outfits, zero shape/slider
kits. Shape lives in look records, one active set. Game empties outfits with
unknown pieces. Verdict: expected dropped/ignored, untested on console.
Bounded test only on a throwaway/hidden slot if user orders, backup first.
User's own outfit slots never used for this.

## 2. NPC look part mix-match
Look records are kit lists (head/hair/body/shape/tattoo layers). Play-as
presets (Mandy/Vicki/Sexyy Red/Valentina/Nicole/Andrea) prove whole-look
swap works via editor+reload. Part-level mixing (NPC head/hair/tattoo kits
on Lucia body) is structurally the same kit write; risk is mismatched skin
tone/neck seam/missing matching skin. Feasible offline prep, console test
needed per combination. No in-game selector.

## 3. Tattoo kit transplant
Parlour tattoos: 772 ids, additive kits, worn max seen 17, all-at-once
renders none. NPC tattoo kits: zero overlap with parlour ids, skin-drawn,
need matching skin; no NPC look carries tattoo kit in cross-reference.
Mandy 3 kits, Vicki 1. Transplant = experimental kit write, placement not
guaranteed. Safer: parlour stack swap (preview first, replace not add past
~17 worn).

## 4. Vehicle standout mixing
Standout variants are preset vehicle records (e.g. Blazin' Phoenix,
'95 Cheetah plate 10 10 granted in garages). Granting standouts into owned
garage spots works (proven v5). Mixing parts across standouts = garage mod
rows; editor sells mod slots (engine/transmission/boost/rims/steering/
paint), no suspension/hydraulics slot. Paint/wheels/interior mixing
feasible; body-kit transplant unproven.

## 5. Cheat combos
62 cheats in catalogue. Already unlocked in v5: Infinite Ammo, No Fall
Damage, Unlimited Focus, Body Armor, Max Ammo, No Reload, All Explosive
Weapons, Hauners H-AT, Parachute, Super Jump. Full list includes vehicle
spawns (Rhino Tank, P-996 LAZER, Sea Sparrow, Thrax...), weather/time,
visual filters (Neon Jungle, Bubblegum, Fisheye...), Attack/Vehicle Force,
Exploding Balls/Bottles, Incendiary Ammo. Activate phone up, hold LB+RB,
D-pad sequence. Cheats disable saving until reload. No invincibility cheat.
Fun combos: Super Jump+No Fall Damage+Parachute; Infinite Ammo+No Reload+
Explosive Shotgun; Golden Hour+Neon Jungle photo mode.

## 6. Photo outfit label trick
Root cause: Photo Studio zoom/rotate greyed while outfit labelled Nudist
or Stripper worn. V5 put same nudist kits in hidden slot under generic
"Outfit" label, original kept fallback. Awaiting user in-game verdict:
if generic-label slot frees camera, lock is label-keyed and solved; if
still locked, kit-keyed, no save-side variant.

## What else
- Multiple manual slots, different Lucia shape per slot.
- Named presets restore by body code (Fat Lucia, BBL Skinny Waist).
- Magazine tattoo pairing unknown (~80 parlour locked that way).
- Barber pools not save-gated per shop; no global all-styles flag.
- Emote/twerk: PC DLL mods only, clips exist in files, no Xbox save route.
- Hydraulics: myth, no part in catalogue.
