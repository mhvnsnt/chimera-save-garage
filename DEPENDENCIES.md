# Dependencies — complete bases pulled in

All third-party code lives in `vendor/` as git submodules under its own
license. Nothing is vendor-copied into our tree. Pins verified 2026-12-16.

| Submodule | Upstream | License | Pinned HEAD | Role |
|---|---|---|---|---|
| `vendor/save-garage` | [NotHGM/save-garage](https://github.com/NotHGM/save-garage) | GPL-3.0 | `bdf5ee11473de15ad15945500dda6b21f650323a` | The editor. All save edits go through its shipped routes; its Xbox send-back is the protocol reference for our Linux upload. |
| `vendor/gta6-save-forge` | [SenjuWoo/GTA6-Save-Forge](https://github.com/SenjuWoo/GTA6-Save-Forge) | MIT | `06032525b97524987919ba684b3861ef569d0240` | Preset/outfit layer on top of Save Garage (dry-run validated 2026-12-16). |
| `vendor/xbox-cloud-save-downloader` | [ardax12/xbox-cloud-save-downloader](https://github.com/ardax12/xbox-cloud-save-downloader) | MIT | `22a115878fec89010f3fd988666d2f5b2bcd273b` | Read-only Connected Storage reference; its auth/header findings fixed our 403. Small attributed copies in `reference/ardax12/`. |
| `vendor/mc-xbox-dl` | [vinifreitaspaulino/mc-xbox-dl](https://github.com/vinifreitaspaulino/mc-xbox-dl) | MIT | `b6b4b8c0635ecacf4c42a86ed3a0176d55b1598e` | Independent Xbox auth/storage implementation (SISU flow) for cross-checking. |
| `vendor/xbox-to-larp` | [Mika-Diavola/xbox-to-larp](https://github.com/Mika-Diavola/xbox-to-larp) | none stated | `fdd21471606d99e0abda33be6883c9ea9a0fc12c` | GTA VI Xbox→PC save conversion; route research source. README-only at pin time; reference only, do not copy code. |
| `vendor/vice-custom` | [NexusRisen/Vice-Custom](https://github.com/NexusRisen/Vice-Custom) | GPL-3.0 | `562c78697ae6115c25792c31c80a2e4fdc68c67c` | Save Garage fork: faster/safer everyday workflow, signed builds, dated backups. Candidate UI/workflow layer. |
| `vendor/vicehex` | [spk-c/ViceHex](https://github.com/spk-c/ViceHex) | GPL-3.0 | see submodule | Save Garage fork: offline workspace, ASAV v2 editing, PS5→Xbox conversion, presets. Candidate converter layer. |

Update procedure: `git submodule update --remote vendor/<name>`, re-run the
dry-run/mock selftests, commit the new pin with a note. Never edit inside
`vendor/`.
