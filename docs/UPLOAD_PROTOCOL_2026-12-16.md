# Xbox Connected Storage send-back (Linux) — protocol notes, 2026-12-16

Status: **dry-run only.** `xbox_linux_upload.py` builds and prints the full
request plan offline; no network write has been made. Execute path exists
behind `--execute --confirm "SEND <container>"` for a future user-approved
test and has never run.

## Sources

- Save Garage source (GPL-3.0), `engine/xbox_cloud/storage.py` and
  `uploads.py`, read as raw text 2026-12-16:
  https://raw.githubusercontent.com/NotHGM/save-garage/HEAD/engine/xbox_cloud/storage.py
  https://raw.githubusercontent.com/NotHGM/save-garage/HEAD/engine/xbox_cloud/uploads.py
  (repo: https://github.com/NotHGM/save-garage)
- Independent description of the same sequence (lock → new atoms → index
  update with If-Match → read-back → unlock; Azure blob upload host):
  https://github.com/Mrsalai/kalinka/issues/2324
- Microsoft GDK docs (generic Title Storage PUT, If-Match/If-None-Match,
  clientFileTime/displayName query params, multi-block upload):
  https://learn.microsoft.com/en-us/gaming/gdk/docs/reference/live/rest/uri/storage/uri-sessionssessionidscidssciddatapathandfilenametype-put?view=gdk-2610
- Microsoft traffic-troubleshooting doc showing the Connected Storage lock
  request shape (`PUT .../connectedstorage/users/xuid(...)/scids/{scid}/lock`):
  https://learn.microsoft.com/da-dk/gaming/gdk/docs/gdk-dev/pc-dev/overviews/troubleshooting-xbox-services-traffic
- Local proven download side: `xbox_linux_download.py` (auth, signing,
  contract 107, PFN header, identity encoding, Range resume).

Note: a shallow clone of save-garage failed an execution-risk check, so
nothing from it was checked out, run, or imported; the two files above were
read as plain text via raw URLs and the clone was deleted. The uploader is
an independent implementation of the observed wire protocol, not copied code.

## Wire protocol (root = https://titlestorage.xboxlive.com/connectedstorage/users/xuid({xuid})/scids/{scid})

Common headers on every Connected Storage call: `Authorization: XBL3.0
x=<uhs>;<xsts>`, `Signature` (ECDSA P-256 PoP over method, path+query, auth,
body — fresh per attempt), `x-xbl-contract-version: 107`, `x-xbl-pfn:
RockstarGamesInc.28872443D20A7_k2ss7vbb13xte`, `Accept: application/json,
*/*`, `Accept-Language: en-US`, `Accept-Encoding: identity`, `MS-CV:
<correlation>`, `Content-Type: application/json` when a JSON body is sent,
and `x-xbl-lock-ext: <base64 uuid>` on every call once the lock is held
(including the acquire itself). No sandbox header on writes; sandbox
RETAIL is inside the XSTS token. (`x-xbl-sandbox-id: RETAIL` is only for
Range-resume reads, per the downloader.)

Sequence (Save Garage `uploads.execute` + `storage.Storage`):

1. **Pre-flight reads.** `GET {root}?maxItems=100` (container list; each
   blob has fileName/displayName/etag/clientFileTime/size) and
   `GET {root}/{fileName}` (manifest: atom name → GUID map, etag response
   header). Abort unless cloud etag == etag captured at download and the
   atom name set matches. Save Garage also takes a full fresh cloud backup
   here; our equivalent is the sealed untouched backup + expected-etag.
2. **Acquire lock.** `PUT {root}/lock?friendlyName=Xbox+Save+Transfer`,
   extra header `x-xbl-lock-ver: 1`, lock id in `x-xbl-lock-ext`.
   HTTP 409 / service code 2019 = locked by another client (game/console
   syncing): wait (30/30/60/60 s, or Retry-After) and retry with the SAME
   lock id. Persist the lock id before the PUT so a lost answer can still
   be released next run; forget after 7 days.
3. **Re-verify under lock.** Repeat list + manifest; etag/manifest must be
   unchanged, else release lock and abort before uploading anything.
4. **Upload each changed atom as a NEW GUID** (unchanged atoms keep their
   existing GUID in the manifest; new GUIDs must not collide with existing
   cloud atom ids):
   - `POST {root}/atoms/{newGuid}` body `{"size": N}` → `{"blobUri": ...}`
     (Azure SAS URL; host must be `*.blob.core.windows.net`).
   - `PUT {blobUri}&comp=block&blockid={base64(u32le block index)}` per
     ≤4 MiB block, headers `Content-Type: application/octet-stream`,
     `x-ms-blob-type: BlockBlob`. SAS query preserved byte-for-byte.
     (Our 728,864 B data atom = 1 block; header = 1 block.)
   - `POST {root}/atoms/{newGuid}?commit=true` body
     `{"blockIds": [...], "size": N}`.
5. **Pre-update check.** `GET {root}/{fileName}` again; manifest/etag must
   still match, else abort (uploaded atoms are orphaned, index untouched —
   the save the console sees is still the original).
6. **Index update (the commit point).**
   `PUT {root}/savedgames/{name-without-,savedgame}?clientFileTime={ISO8601 UTC}&displayName={displayName}`
   header `If-Match: {etag}`, body
   `{"atoms": [{"name": "Save Game Data", "atom": "<guid>"}, {"name": "Save Game Header", "atom": "<guid>"}]}`
   (bare GUIDs, no `,binary` suffix; list form even though GET returns a map).
7. **Read-back verification.** `GET {root}/{fileName}` — returned atom refs
   must equal intended; then `GET {root}/{guid},binary` per atom — size and
   SHA-256 must match the local files (Range-resume if truncated).
8. **Release lock (always, incl. failure).**
   `DELETE {root}/lock?newSavesUploaded=true|false` (true once the index
   update was attempted/confirmed). Retry once if no answer; keep the lock
   id remembered until the service answers.

**Restore-original** is the identical sequence with the sealed original
files and `--expected-etag` set to the cloud etag after the edit (read from
a fresh list call), so If-Match still guards against clobbering a newer
console save.

## Verified vs assumed

Verified locally (download side, 2026-12-16): auth chain, signing, contract
107 + PFN headers, list/manifest/atom GET shapes, etag format
(`"<cloud-etag>"` for SARC0015), atom sizes (data 728,864 + header 296
= blob size 729,160), identity-encoding and Range-resume behaviour.

From Save Garage source (player-tested on Xbox per its docs, not by us):
lock endpoints/headers, GetBlobUri → Azure block PUT → commit, savedgames
PUT with If-Match, read-back, unlock, 409/2019 lock refusal.

Assumed in our implementation: our device-bound XSTS token (Minecraft
client id, Win32 device type) is accepted for writes exactly as for reads —
Save Garage signs inside the Xbox app package instead, so this is the main
untested difference. Also assumed: MS-CV header is accepted/ignored,
clientFileTime ISO-8601 with offset is accepted (Save Garage sends
`datetime.now(timezone.utc).isoformat()`), and uploading both atoms as new
GUIDs (rather than keeping the unchanged header's GUID, which we don't have
recorded) is accepted.

## Remaining unknowns only a real, user-approved test send can settle

1. Whether write calls accept our token/signature (403 NoAccess was the
   read-side failure before the PFN header; writes may demand more).
2. Lock acquire/release acceptance and how long an unreleased lock lasts.
3. GetBlobUri response shape and whether the Azure block PUT needs any
   extra headers from this network (truncation behaviour on upload).
4. Whether the index PUT returns 200/201/204 and a new etag, and whether
   the console then syncs the edited save down and loads it.
5. Header-atom handling: whether an edited data atom requires a rebuilt
   296 B header (checksum/size inside it) — editor-side question; our
   pre-flight warns when data changed but header is byte-identical.
6. Whether `Player,savedgame` must also be updated for an edit to stick,
   or SARC slot alone suffices (Save Garage edits selected containers;
   autosave slot is overwritten by the game on next save, so a manual-save
   slot is the safer test target).

## Dry-run proof (2026-12-16, offline)

- `py_compile` OK; `--mock-selftest` OK (17 steps, order/If-Match/lock
  headers asserted, no sockets).
- `--dry-run` against a /tmp copy of sealed SARC0015 (data sha256
  <data-sha256>, header <header-sha256>, expected etag `"<cloud-etag>"`):
  printed the 17-step plan with redacted xuid/tokens, body sizes/hashes.
- `--execute` without `--confirm` refused with exit 2 before any network.
- Sealed backup hashes re-verified unchanged after all tests.
