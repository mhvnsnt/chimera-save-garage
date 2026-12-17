# Chimera Save Garage

Linux-first tooling to download, edit, and send back a GTA VI **story-mode**
save on Xbox Series X|S — no Windows PC, no Xbox app, no password ever handled
by the tool.

## How it works

1. **Pair** — Microsoft OAuth device-code sign-in (`microsoft.com/link`) on any
   phone browser. The machine gets its own token; the account password never
   touches this code.
2. **Authenticate** — ECDSA P-256 proof-of-possession device token + user token
   + device-bound XSTS token for Xbox Live.
3. **Download** — read-only Connected Storage (`titlestorage.xboxlive.com`)
   blob/atom download with fresh request signatures per retry, identity
   encoding, and partial-read resume via Range requests.
4. **Edit** — the complete [Save Garage](https://github.com/NotHGM/save-garage)
   editor (submodule, GPL-3.0) edits the save through its own built routes.
   No hand-rolled value writes.
5. **Send back** — lock → etag re-verify under lock → new atom upload
   (Azure block PUT + commit) → index PUT with `If-Match` → read-back
   size/SHA-256 verification → unlock. Dry-run by default; a real send needs
   an explicit typed confirmation.

## Status (2026-12-16)

- Download: **proven** against a real Xbox account (18 cloud blobs listed,
  newest autosave + latest manual save downloaded complete, hash-verified).
- Upload: protocol implemented from Save Garage's shipped send-back,
  dry-run and mock-selftest proven — but Xbox Connected Storage **writes
  refuse with 403 (code 2016, platform restriction) from Linux** under every
  tested identity (Win32/Android/iOS device types, Minecraft and official
  Xbox-app OAuth clients). The working send-back is Save Garage's Windows
  Xbox-app-package broker. See `docs/WRITE_PLATFORM_2026-12-16.md`.
  Nothing has been modified on the console.
- Editing: Save Garage source pulled complete; first edit package built and
  verified locally (safe-max money/ammo/stats/profile), awaiting a working
  send route (real/cloud Windows with Xbox app, or a Windows-runner route).

## Safety rules (non-negotiable)

- Safest possible edits only: values inside limits the game itself writes,
  normal-looking amounts, no completion/achievement-flag edits.
- Untouched sealed backup (with SHA-256 manifest) before any edit; restore is
  the same upload sequence with the original files.
- Edit a **manual save slot**, never the autosave (the game overwrites it).
- Game fully closed on the console (not Quick Resume) before sending.
- Small test edit first, verified in-game, before any larger package.
- Story mode only. Nothing here touches GTA Online.
- No secrets, tokens, saves, or personal identifiers in this repo, ever.
  See `.gitignore`.

Note: replacing Xbox cloud saves this way is not supported by Microsoft and
the editor is not endorsed by Rockstar/Take-Two. No bans for story-save
editing had been reported as of 2026-12-16, but that is not a guarantee.

## Layout

- `xbox_linux_download.py` — pairing, auth, Connected Storage download.
- `xbox_linux_upload.py` — send-back (dry-run default, `--execute` gated).
- `docs/` — route notes, upload protocol, wishlist, direction log.
- `vendor/` — third-party complete bases as git submodules (see
  `DEPENDENCIES.md`). Their code is never copied into our tree.
- `reference/` — small attributed reference copies for protocol comparison.
- `EXPANSION_PLAN.md` — ranked candidates to grow this into the best tool.

## Quick start

```sh
git clone --recurse-submodules <this repo>
python3 xbox_linux_download.py            # prints a pairing code
python3 xbox_linux_upload.py --mock-selftest
python3 xbox_linux_upload.py --dry-run --container SARC0014 \
  --data <edited Save_Game_Data> --header <edited Save_Game_Header> \
  --original-data <sealed original> --original-header <sealed header> \
  --expected-etag '"0x..."'
```
