# Owner direction verbatim — mod/tool architecture, Save Garage, Chimera (2026-12-16)

## Verbatim (12:56 CST)
"And then you said you're doing this in Blender right what are some other things you can add into this like do some studies. Obviously seeing a lot of things on YouTube and TikTok that always talk about different apps and softwares and things you can add to Blender or things you can add into the stacks and all the different CSS stacks and all the other different stacks we can have. All the things that'll help with all this stuff even stuff from industry standard and commercial games because this is a mirror building mod. We can literally pull anything from anything safely because this is being built as a tool and a mod that can be added on top of anything that's how all of my stuff is built. So any commercial stuff that I name and say hey pull in stuff from that we can do it. Because it's being created as a tool add on tool to build on top of for modding communities and for other people even if it becomes its own standalone game you'll be able to attach it as a mod onto any of the other things I mentioned."

## Verbatim (12:58 CST)
"And you gotta put all of that in verbatim into the repo and documentation and conversation and all of that and keep working and what else are we missing from like WWE 2K26 Grand Theft Auto 6 all that. Also I want to start doing the thing I've been seeing people saying open garage or I don't know what it's called. It's called like garage tool or some shit they're using to mod their Grand Theft Auto 6 save on their Xbox and then putting it back on their Xbox and playing it like I pretty much want to bring that into the Chimera build of this so if I ever want to put this all the stuff I'm making into Grand Theft Auto 6 on my Xbox as a mod like how they're doing with that I can do it and with anything I'm building. And so like pretty much we need to pull in everything for that. Also what are we working on again? What is this conversation about? And um How would I do all that stuff explain how all of this done and go start doing it. Like through your browser and through whatever ways you can do all that stuff."

## What this conversation is about (plain)
So Real 3D show (Kiriko/Adri/Megami Ep1 rough cut done), Pond clothing-fit system (shell-of-body method, bikini options), Cape Jones 2D, and now: everything built as a mod/tool layer (Chimera) that attaches on top of named commercial bases, standalone possible, plus Save Garage route to put save-level edits into GTA VI on his Xbox Series X.

## Save Garage — researched facts (2026-12-16)
- Real name: **Save Garage** by NotHGM, free open-source (GPLv3) GTA VI story-mode save editor. Official only: github.com/NotHGM/save-garage releases or savegarage.dev/download. Current ~1.63.0 (Dec 15, 2026).
- It edits saves only; not GTA VI PC, does not run game, no game files.
- PS5: Data Transfer + GarlicSaves decrypt/re-encrypt, no jailbreak.
- **Xbox Series X|S: experimental, Windows-only** (send-back since 1.50.0). Windows PC Xbox app signed in with his account → Save Garage downloads GTA VI cloud save → edit → send back to Xbox cloud storage → console syncs → Load Game. Borrows Xbox app sign-in; no password/token to Save Garage. Microsoft does not support this; may stop; own risk; keep backup. Save Garage backs up, restore option, refuses overwrite if cloud changed. Close GTA VI fully on Xbox first (not Quick Resume), manual save slot, wait sync.
- Edits: money, ammo/guns, cars/parts, Lucia/Jason clothes/looks, body sliders, stats/levels, 100% checklist, play-as character swap (Mandy/Vicki etc, experimental), wardrobe preview, 3D car editor.
- Xbox tested by players (Series X money/levels worked; some edits failed). Keys not included; key file loaded/downloaded by user click.
- Companion: SenjuWoo/GTA6-Save-Forge (free, CLI/JSON for AI agents, outfits, 1306 NPC swaps, Xbox cloud install through Save Garage, dry-run + --yes gate). xbox-cloud-save-downloader ardax12 MIT linked.
- **This machine is Linux**: Xbox send-back cannot run here. Needs Windows PC in loop (his PC or Windows environment) with Xbox app. Editing/prep/agent automation can be built here; final send step Windows.
- Limit plain: save editing changes what save data controls (money, outfits that exist in game, character swap to in-game characters, cars, stats). It does NOT inject custom models/meshes/scripts into GTA VI Xbox — no PC version, console closed. Chimera custom content goes in only as far as save fields allow (outfit/look/car/stat presets mapped to in-game IDs). Full custom-content modding needs PC/console homebrew routes if/when they exist.

## Chimera attach plan
1. Chimera = mod/tool layer: character/clothing/physics/animation systems built once, exporters per target base (Godot standalone, WWE 2K parts format, GTA save presets via Save Garage/Forge JSON, FiveM/GTA V PC, Spawn).
2. Save Garage lane: pull Save Garage + GTA6-Save-Forge (free), build preset packs (outfits/looks/cars/stats) as JSON, dry-run validation here, Windows send-back step documented for his PC/Xbox app.
3. Every build (XXXSL, Bannon, M-Endorphin, So Real) gets a target exporter slot in repo registry; nothing hand-rebuilt per target.
4. Backups always: untouched cloud copy + timestamped backup before any send; restore path tested first with a harmless edit (money +1) before big presets.

## Missing from WWE 2K26 / GTA 6 systems (audit)
Held/wired: 2K26 move bank partial bound, arena GLBs, Thea/Alexa attire parts fitted, creator taxonomy doc, spring/cloth/jiggle physics, liquid sim, ragdoll/IK, shell clothing fitter, complete-models pipeline.
Missing/owed: full 15k move binding + paired tracks, CAS catalogue complete (CakeView/Oracle CAK), entrance/presentation system, commentary/audio, match rules/referee, career/hub free-roam, vehicle system, city/world streaming, NPC AI/traffic, wanted/police, weapons/shooting, driving physics, save system parity, online/multiplayer, photo mode, replay editor, mod loader/exporters per target, GTA VI save preset packs, Windows send-back station.
Ranked next: 1) Save Garage+Forge pulled + preset JSON + backup/restore drill doc. 2) CAS catalogue complete. 3) Move bank binding waves with video. 4) Hub free-roam playable. 5) Vehicle/NPC/wanted systems from FiveM/GTA bases.

## How owner does Xbox part (when ready)
Xbox: GTA VI online, manual save, quit fully, wait 1 min. Windows PC: Xbox app sign in his account, Save Garage official release, Connect → Xbox Series X|S, tick experimental acknowledgement, Check Xbox account, Download saves, backup, edit small first, Send to Xbox, Xbox Load Game. Restore backup if wrong. Agent prepares presets/JSON and walks each click; agent cannot run Windows Xbox app from Linux VM.
