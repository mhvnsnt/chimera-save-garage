# AGENTS.md — standing rules for this repo

- **Complete bases first, no hand-tooling.** Pull the whole already-built tool
  (Save Garage and friends) as submodules/dependencies and use their shipped
  routes. If a built route doesn't exist, skip and report — never hand-roll a
  substitute value write.
- **Finish first.** One locked-scope finished thing (a verified edited save
  loading on the console) before pipelines, inventories, or expansion work.
- **Safest possible, always.** Normal-looking values inside game-written
  limits; no completion/achievement-flag edits; sealed untouched backup with
  hashes before any edit; manual slot only; game fully closed before send;
  small test first. Nothing that risks the account.
- **Nothing personal in the repo.** No tokens, pairing state, saves, decrypted
  saves, keys, logs, gamertags, XUIDs, or etags. `.gitignore` is the floor,
  not the ceiling — scrub docs before commit.
- **Respect third-party licenses.** GPL-3.0 code (Save Garage, ViceHex,
  Vice Custom) stays in submodules under its own license; never vendor-copy
  it into our tree. Keep attribution files current.
- **Land everything same session.** Finished work is committed and pushed to
  main with verification on origin; nothing sits in downloads/temp/staging.
- **Dry-run before real.** Upload code defaults to dry-run; a real send needs
  explicit user approval of the exact edit package plus typed confirmation.
