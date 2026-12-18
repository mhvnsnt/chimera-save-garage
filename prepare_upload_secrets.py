#!/usr/bin/env python3
"""One command per edit: refresh payload secrets on the probe repo.
MS_PASS and MS_EMAIL are PERSISTENT secrets, set once, never touched/deleted here.
Usage: prepare_upload_secrets.py <edit-package-dir> <current-cloud-etag>
Then:  gh workflow run probe.yml --repo mhvnsnt/chimera-windows-probe
"""
import base64, hashlib, pathlib, subprocess, sys
pkg = pathlib.Path(sys.argv[1]); etag = sys.argv[2].strip().strip('"')
repo = "mhvnsnt/chimera-windows-probe"
def set_secret(name, value):
    subprocess.run(["gh","secret","set",name,"--repo",repo], input=value.encode(), check=True)
    print("set", name)
data = (pkg/"Save_Game_Data").read_bytes(); header = (pkg/"Save_Game_Header").read_bytes()
b64 = base64.b64encode(data).decode()
chunks = [b64[i:i+40000] for i in range(0, len(b64), 40000)]
assert len(chunks) <= 27, f"{len(chunks)} chunks > 27, extend workflow env"
for i, c in enumerate(chunks): set_secret(f"SAVE_DATA_{i:02d}", c)
# Clear stale trailing chunks from a previous larger payload (2026-12-17
# sha-mismatch failure: old chunk 26 appended to a 26-chunk payload).
for i in range(len(chunks), 27): set_secret(f"SAVE_DATA_{i:02d}", "")
set_secret("SAVE_HEADER_B64", base64.b64encode(header).decode())
set_secret("EXPECTED_DATA_SHA", hashlib.sha256(data).hexdigest())
set_secret("EXPECTED_HEADER_SHA", hashlib.sha256(header).hexdigest())
set_secret("EXPECTED_ETAG", etag)
print(f"READY chunks={len(chunks)} data={len(data)} header={len(header)}")
print("Dispatch: gh workflow run probe.yml --repo", repo)
