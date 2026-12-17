# Expansion plan — making this the best GTA VI Xbox save tool

Ranked by value to the actual job: safest-possible story-save edits from
Linux, repeatable in ~5 minutes. Researched 2026-12-16.

## Pulled in now (submodules, see DEPENDENCIES.md)

1. **NotHGM/save-garage** (GPL-3.0) — the editor base. Everything edits
   through it. Next: drive its engine headlessly as a library/CLI so an edit
   package is one command, with old→new value report.
2. **NexusRisen/Vice-Custom** (GPL-3.0) — Save Garage fork with dated
   automatic backups, signed builds, streamer mode, faster workflow.
   Evaluate as the everyday UI; cherry-pick workflow ideas, not code copies.
3. **spk-c/ViceHex** (GPL-3.0) — offline workspace, Xbox ASAV v2 editing,
   PS5→Xbox-compatible conversion, weapon/vehicle presets. Evaluate as the
   converter/preset layer and second opinion on save integrity.
4. **SenjuWoo/GTA6-Save-Forge** (MIT) — outfit/preset layer; wire its share
   codes into edit packages.
5. **ardax12/xbox-cloud-save-downloader** (MIT) + **mc-xbox-dl** (MIT) —
   independent Connected Storage/auth implementations to diff against ours
   whenever Xbox changes behaviour.

## Candidates next

6. **D3FEKT/XBsync** (GPL-3.0, verified HEAD `2783009b`) — Windows cloud-save
   browser/downloader with device-code fallback. Value: container listing UX
   and 403-handling patterns. Route: reference/submodule if we build a GUI.
7. **AlphaBs/XboxAuthNet** (MIT, verified HEAD `6a631b4c`) — mature Xbox Live
   auth library (.NET). Value: SISU/title-token flows if our device-bound
   XSTS ever stops being accepted for writes. Route: protocol reference.
8. **billynothingelse/xbcsmgr** (no license stated, archived .NET) — original
   Connected Storage endpoint research ardax12 built on. Reference only.
9. **alfizari/GTA-6-Save-decrypt** (no license stated) — save-format key
   tooling Vice Custom fetches fingerprint-checked. Reference only; never
   bundle keys.
10. **Microsoft GDK XblConnectedStorage tool** (official, developer-account
    gated) — protocol ground truth in docs; not usable for retail accounts.
11. **GarlicSaves alternatives** — PS5-side decryption service; irrelevant to
    the Xbox route (our saves arrive as plain ASAV atoms), listed so nobody
    re-adds it. If PS5 support is ever wanted, evaluate then.
12. **Industry-standard sync/backup patterns** — restic-style content-addressed
    snapshot store for sealed backups (hash manifest already; add dedupe +
    retention), and SQLite edit-history log so every package is replayable
    and reversible. Build on our side, no new dependency needed initially.

## Build list (ours, on top of the bases)

- One-command pipeline: download manual slot → sealed backup → edit package
  via Save Garage routes → verify read-back → dry-run plan → approved send →
  cloud read-back verify. Target ≤5 minutes repeat runs.
- Edit-package presets (JSON) with safety lint: reject completion-flag,
  out-of-limit, or achievement-avalanche edits automatically.
- Save inventory/exploration report generator (what's left worth doing,
  ranked by fun, not percentage).
- Restore command (same upload sequence, sealed originals).
- Mock Connected Storage server for offline upload tests in CI.
