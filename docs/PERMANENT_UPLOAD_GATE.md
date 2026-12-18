# Permanent upload gate (user order, 2026-12-17)

User: set it up = swap it in, start using it, make it the gate. No agent
reverts to the old slow workflow.

## The gate

1. **Live workflow must be the permanent cached one.**
   Canonical copy: `docs/permanent-upload-workflow.yml` in this repo.
   Live copy: `mhvnsnt/chimera-windows-probe/.github/workflows/probe.yml`.
   Before any upload dispatch, verify live file contains `actions/cache`
   and `SIGNIN_DONE`. If it does not, swap it in first (below), do not
   dispatch the old workflow.
2. **Secrets persistent, never deleted, never re-asked.**
   `MS_PASS`, `MS_EMAIL` set once. Payload secrets refreshed only via
   `prepare_upload_secrets.py <edit-package-dir> <current-cloud-etag>`,
   which also clears stale trailing `SAVE_DATA_*` chunks (stale chunk
   caused the 2026-12-17 sha-mismatch failure).
3. **One dispatch per upload.** `gh workflow run probe.yml --repo
   mhvnsnt/chimera-windows-probe`. Watch run, verify `UPLOAD_VERIFIED`
   + read-back markers, ping user immediately to load manual save.
4. **Speed test without touching the save:**
   `gh workflow run probe.yml --repo mhvnsnt/chimera-windows-probe -f dry_run=true`
   runs install+sign-in only, skips upload.
5. **Game fully closed before dispatch** or cloud lock 409. Refresh etag
   from fresh download before every upload; never reuse stale etag.

## Why sign-in still happens inside the job

GitHub-hosted Windows runners are a fresh VM every dispatch; nothing
installed or signed in survives between runs. The permanent workflow
removes the removable slow parts: cached winget/MSStore payloads and
cloned tools, install skipped if present, polling clicks instead of
fixed long sleeps, no screenshot artifact step. Eliminating in-job
sign-in entirely needs a self-hosted Windows runner left on; user has
no PC. Do not promise a permanently signed-in hosted runner.

## Swapping the live workflow

Token lacks `workflow` scope, so API/git pushes of workflow files are
rejected. Swap via GitHub web UI: open probe repo
`.github/workflows/probe.yml`, edit, replace entire contents with
`docs/permanent-upload-workflow.yml`, commit to main. Then dry-run
dispatch to prove speed/sign-in, then normal dispatch for uploads.
Changing the workflow file does not disrupt a run already in progress;
that run uses the workflow version it started with.
