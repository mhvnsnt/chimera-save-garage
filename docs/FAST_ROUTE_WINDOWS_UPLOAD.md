# Fast route: Windows broker upload (proven 2026-12-17)

This is the one-run route that actually landed an edited save. Use it first
next time. Do not re-try the dead routes at the bottom.

**Scrub rule for this doc and every log/commit about a run:** no password,
no email addresses, no sign-in codes, no XUID, no etag values, no gamertag.
Secret *names* are fine; secret *values* never leave the secret store.

## 1. Password sign-in click sequence (proven 2026-12-17)

On the Windows runner, in the Xbox app, in this exact order:

1. **Sign in**
2. **Continue**
3. Type the account email (from the secret store / owner, never written down here)
4. **Next**
5. Click the security-window sliver at **715,300** — the sign-in security
   window opens mostly off-screen/behind; that visible sliver is the click
   target that brings the password options forward. Do not wait for a
   passkey/QR prompt instead (dead route, see below).
6. **Use my password**
7. Type the password from the GitHub secret **`MS_PASS`** (value never
   printed, logged, or committed)
8. **Sign in**
9. **Microsoft apps only**
10. **Let's go**

After this the Save Garage broker comes up signed in. That signed-in broker
session is what makes the write work — the raw token write does not
(see dead routes).

## 2. Broker upload: `windows_upload.py` (verified `UPLOAD_VERIFIED`)

`windows_upload.py` at the repo root is the upload step. Secrets reach it
through environment variables only. A proven run prints, in order:

```text
PAYLOAD_OK <data bytes> <header bytes>
BROKER_SIGNED_IN True
CLOUD_ETAG_MATCH True
LOCK_OK
UPDATE_OK
READBACK_OK Save Game Data <bytes>
READBACK_OK Save Game Header <bytes>
UPLOAD_VERIFIED
LOCK_RELEASED
```

What each stage guarantees:

- **Payload check first:** the reassembled data and header are SHA-256
  checked against the expected hashes before the broker is even started.
  A mismatch aborts before any cloud contact.
- **Broker signed in:** the broker session from step 1 is confirmed signed
  in before discovery/upload.
- **Etag match:** the cloud container's current etag must equal the etag
  captured when the save was downloaded/edited. If it changed, the script
  aborts (`ABORT_ETAG_CHANGED`, and again under lock) — never force past
  this; re-download, re-check, re-edit instead.
- **Lock:** the container lock is acquired before any atom upload and
  released at the end (including on failure paths).
- **Update:** both atoms (`Save Game Data`, `Save Game Header`) are
  uploaded as new atoms, the manifest is rebuilt pointing at them, and the
  container is updated under the lock with the matched etag.
- **Readback SHA:** after the update, the manifest is re-read, its
  fingerprint compared to the intended manifest, and both atoms are
  downloaded back and SHA-256 checked byte-for-byte against the payload.
- Only then does it print **`UPLOAD_VERIFIED`**. Anything short of that
  line is not a landed upload — do not report success without it.

## 3. Getting the save onto the runner: chunk-secret transfer

The save payload travels to the Windows runner as GitHub secrets, because
a single secret cannot hold it (secret size limit):

- Base64-encode the save data and split it into **40k-character chunks**
  stored as **`SAVE_DATA_00` … `SAVE_DATA_26`** (27 chunks for the proven
  payload; chunk count follows payload size — keep the script's range and
  the secret names in sync).
- Store the header separately as **`SAVE_HEADER_B64`**.
- Also set the expected-value secrets the script reads
  (`EXPECTED_DATA_SHA`, `EXPECTED_HEADER_SHA`, `EXPECTED_ETAG`) — names
  only in docs/logs, values only in the secret store.
- On the runner, `windows_upload.py` joins the chunks in order, decodes,
  and hash-checks before use (step 2), so a truncated/misordered chunk
  fails safe instead of uploading garbage.

## 4. Secrets are PERSISTENT — never delete (owner order 2026-12-17)

`MS_PASS` and `MS_EMAIL` are set ONCE in the probe repo secret store and
kept forever; the owner must never be asked for the password again.
Payload secrets (`SAVE_DATA_*`, `SAVE_HEADER_B64`, `EXPECTED_*`) are
refreshed per edit by `prepare_upload_secrets.py <pkg-dir> <etag>` and
also left in place. Canonical permanent workflow:
`docs/permanent-upload-workflow.yml` (actions/cache for winget payloads
+ cloned tools, polling clicks, one dispatch = sign-in + upload).
GitHub-hosted runner VMs are fresh every dispatch, so Xbox app install
and in-job sign-in repeat by platform design; cache removes re-download,
polling removes fixed sleeps. Nothing else repeats.

## 5. Dead routes — do not retry

Each of these was tried and does not work for this upload:

- **Passkey QR / push approval** — never completes into a usable session
  for this route.
- **Microsoft app approve tap** — same; the tap does not get the broker
  signed in. The password sequence in step 1 replaces it.
- **Email-code sign-in** — limit-locked; repeated attempts only deepen
  the lock. Do not burn attempts on it.
- **Direct token write (403 / error 2016)** — rejected on **both Linux
  and Windows**. The write only goes through the signed-in broker
  session (steps 1–2); a bearer-token write from either OS is a dead end,
  not a fallback.

## 6. Next-time checklist (one run)

Before the run:

- [ ] Exact edit package approved by the owner; sealed untouched backup
      with hashes already stored; manual slot only; game fully closed.
- [ ] Fresh download of the current cloud save; etag captured from that
      download (value kept only in the secret store).
- [ ] Edited payload + header built; SHA-256 of both computed.
- [ ] `prepare_upload_secrets.py <pkg-dir> <current-etag>` (refreshes
      payload secrets; `MS_PASS`/`MS_EMAIL` persistent, untouched).
- [ ] Windows runner ready with `windows_upload.py` and the Save Garage
      broker route from the repo — no substitute hand-rolled write.

During the run:

- [ ] Sign in with the exact click sequence in step 1 (sliver at 715,300,
      then **Use my password** — no passkey/QR, no app tap, no email code).
- [ ] Run `windows_upload.py`; watch for the marker sequence in step 2.
- [ ] If `CLOUD_ETAG_MATCH` is false / abort fires: stop, re-download,
      re-verify — never force the update.
- [ ] Success means `UPLOAD_VERIFIED` **and** both `READBACK_OK` lines
      **and** `LOCK_RELEASED`. Anything else is a failed run.

After the run:

- [ ] Leave all secrets in place (step 4); never ask owner for password again.
- [ ] Scrub-check any log/report before sharing: no password, email,
      codes, XUID, etag values, or gamertag.
- [ ] Confirm the edited save loads on the console before calling the
      edit done.
