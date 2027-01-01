# XENO + GTA VI tools registry — expanded Xbox save access

Owner order Jan 1, 2027: pull Xeno in, wire it up, pull other GTA6 decomps/mod
tools, study more mod access for the Xbox save. Verified Jan 1, 2027.
— Muse Fringe

## XENO identified (exact)

- **XENO Custom Build** by Xeno/XenoKing, web outfit builder:
  https://build.xenoking.com (live, HTTP 200 checked Jan 1 2027).
- What it is: catalogue/builder of in-game clothing, chains, NPC pieces and
  outfit **codes**. Flow people use: build/search in Xeno → copy item/outfit
  codes → paste into Save Garage Wardrobe > Outfit Editor (Advanced Options)
  → send save to Xbox/PS5. Keep modded pieces under ~23 per character.
- Not a mod menu, not code injection, no Xbox install. It expands *which
  in-game pieces/codes we know about*, including designer-style pieces
  (Chrome Hearts-style shirts/chains, Versace-pattern, stackable chains,
  recolors) that shops do not sell.
- License: no open-source repo found for Xeno itself; treat site content as
  the author's. Do NOT scrape/republish its catalogue wholesale. Use codes
  in our own save; credit XENO.
- **Astra XO** (jazzbuzz/astraxo-gta6-save-editor, GPL-3.0, v2.9.0 Dec 28
  2026) integrates XENO Custom Build lists/pictures/customs/chains **with
  XENO's written permission** (Dec 23 2026), redone in their own code:
  ~2,000 clothing pieces, 1,476 pictures, 1,272 cloths, 5M+ custom mixes
  each with a code, 1,207 ready chains, 50 premium sets, crosses.
  Trial = not yet worn in game by anyone; keep original save.
  Astra XO Xbox support is Trial/Windows (sign in Xbox app, edit, send
  back); the quzopl fork targets VODKA-emulator Xbox saves on PC, NOT a
  retail console. Our proven route stays Save Garage engine + broker upload;
  Astra/Xeno feed it codes and catalogues.

## Tool registry (verified licenses, Jan 1 2027)

| Tool | Repo | License | Xbox save use |
|---|---|---|---|
| Save Garage | NotHGM/save-garage | GPL-3.0 | Core engine, proven route |
| Astra XO editor | jazzbuzz/astraxo-gta6-save-editor | GPL-3.0 | Xeno customs/chains codes, NPC/outfit catalogue; Xbox Trial |
| XENO Custom Build | build.xenoking.com (web) | author-owned | Outfit/chain codes into Save Garage |
| SixNG | holdmysocks/SixNG | GPL-3.0 | RPF9 extract models/textures/hair; needs readable own install |
| ViceHook + ViceMenu | 0x000NULL/vicehook | MIT | PC compatibility-layer only, cannot run on retail Xbox |
| vicerpf | 0x000NULL/vicerpf | MIT | RPF9 repack/modloader, PC runtimes only |
| OpenVI | TheoBIET/OpenVI | GPL-3.0 | Archive explorer, SixNG decoders |
| openRAGE | Two-Play/openRAGE | NOASSERTION | Archive explorer, verify before reuse |
| awesome-gta6-reverse-engineering | Ahmet-Dedeler | NOASSERTION | Index of decomps/formats/shims, read-only reference |

Machine-readable copy: `tools/gta6_tools_registry.json`.
Validator: `tools/check_gta6_tools.py` (checks registry URLs/licenses live
via GitHub API, no downloads of game files, no keys).

## Ranked new capabilities for our Xbox save

1. **Xeno/Astra custom codes**: designer-style pieces, stackable chains
   (1,207), custom print/cloth mixes, premium sets — written as outfit-slot
   kits through our proven upload. Trial pieces small-test first, one outfit
   slot, sealed backup, read-back, in-game check before stacking.
2. **Astra NPC catalogue**: 3,815 NPCs, 13,000+ NPC outfits, 3,600+ tattoos
   per character incl. NPC tattoos, faces/heads — bigger pick lists than
   our Dec catalogue for NPC-swap hair/looks/tattoo stacks.
3. **Whole-look XO/SG codes**: paste-a-code bodies/outfits from community,
   decoded to kits before writing; never blind-write a code.
4. **SixNG/vicerpf research**: format/native knowledge (6,820 natives bound
   by ViceHook research) tells us which save fields the game validates —
   explains NPC-hair drop and how to write fields that stick.
5. **Not Xbox**: ViceHook/ViceMenu/Kerosene/VISE script mods, vicerpf
   repacks, Leonida Menu — PC compatibility layer or jailbroken PS5 only.
   Any site selling an Xbox GTA6 mod menu is a scam/malware risk.

## Safety

Story save only, sealed backup first, small test, game fully closed,
read-back verify, normal-looking where possible. No paid tools, no keys,
no game-file downloads. Zero ban risk cannot be promised.

— Muse Fringe
